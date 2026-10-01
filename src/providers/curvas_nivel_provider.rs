//! Curvas de nível oficiais do GDF como fonte de RELEVO.
//!
//! O geoportal do DF publica, em `Publico/CURVAS_NIVEL/MapServer`, curvas de
//! 1 m de equidistância do levantamento de 2016 (camada 2; a 1 é a de 1997 e a
//! 0, de 5 m, de 2009). Sem elas o relevo vem do SRTM (~30 m de pixel, via
//! tiles Terrarium): medido no Guará contra 4.453 vértices dessas curvas, o
//! chão gerado errava 2,9 m em RMSE (p90 4,7 m, máximo 13 m) — grotas rasas,
//! prédio assentado alto ou baixo, via com degrau onde a rua é contínua.
//!
//! Aqui as curvas do bbox são baixadas (paginado: o servidor corta respostas
//! pesadas antes de `resultRecordCount`), generalizadas no próprio servidor a
//! ~1 m (`maxAllowableOffset`) e guardadas em cache
//! (`<cache_dir>/gdf_curvas/`). A superfície contínua entre elas é montada em
//! `elevation_data::contour_surface`.

use crate::coordinate_system::geographic::LLBBox;
use std::path::PathBuf;

const QUERY_URL: &str =
    "https://www.geoservicos.ide.df.gov.br/arcgis/rest/services/Publico/CURVAS_NIVEL/MapServer/2/query";
/// Tolerância de generalização pedida ao servidor (graus ≈ 1 m).
const MAX_ALLOWABLE_OFFSET_DEG: &str = "0.000009";
/// Feições por página (o servidor pode devolver menos; a paginação segue
/// pelo número realmente recebido).
const PAGE: usize = 300;

/// Uma curva de nível: cota em metros e vértices `(lat, lon)`.
#[derive(Clone, Debug)]
pub struct ContourLine {
    pub elevation_m: f64,
    pub points: Vec<(f64, f64)>,
}

pub struct CurvasNivelProvider {
    pub cache_dir: PathBuf,
    pub offline: bool,
}

impl CurvasNivelProvider {
    pub fn new(cache_dir: PathBuf, offline: bool) -> Self {
        Self { cache_dir, offline }
    }

    /// Curvas que cruzam o bbox (do cache, ou baixadas e então cacheadas).
    pub fn fetch(&self, bbox: &LLBBox) -> Result<Vec<ContourLine>, String> {
        let (s, w) = (bbox.min().lat(), bbox.min().lng());
        let (n, e) = (bbox.max().lat(), bbox.max().lng());
        let dir = self.cache_dir.join("gdf_curvas");
        let path = dir.join(format!("{w:.6}_{s:.6}_{e:.6}_{n:.6}.geojson"));
        let text = if path.exists() {
            std::fs::read_to_string(&path).map_err(|e| format!("{}: {e}", path.display()))?
        } else if self.offline {
            return Err(format!(
                "--offline e curvas de nível fora do cache: {}",
                path.display()
            ));
        } else {
            let text = download(w, s, e, n)?;
            std::fs::create_dir_all(&dir)
                .map_err(|err| format!("não foi possível criar {}: {err}", dir.display()))?;
            std::fs::write(&path, &text).map_err(|err| format!("{}: {err}", path.display()))?;
            text
        };
        let lines = parse_geojson(&text)?;
        if lines.is_empty() {
            return Err("nenhuma curva de nível no bbox".into());
        }
        Ok(lines)
    }
}

/// Baixa todas as páginas e devolve um FeatureCollection GeoJSON único.
fn download(w: f64, s: f64, e: f64, n: f64) -> Result<String, String> {
    let client = reqwest::blocking::Client::builder()
        .timeout(std::time::Duration::from_secs(300))
        .build()
        .map_err(|err| format!("cliente HTTP: {err}"))?;
    let geometry = format!("{w},{s},{e},{n}");
    let base = [
        ("where", "1=1"),
        ("geometry", geometry.as_str()),
        ("geometryType", "esriGeometryEnvelope"),
        ("inSR", "4326"),
        ("spatialRel", "esriSpatialRelIntersects"),
    ];
    let count: serde_json::Value = client
        .get(QUERY_URL)
        .query(&base)
        .query(&[("returnCountOnly", "true"), ("f", "json")])
        .send()
        .and_then(|r| r.json())
        .map_err(|err| format!("curvas de nível (contagem): {err}"))?;
    let total = count["count"].as_u64().unwrap_or(0) as usize;
    let mut features: Vec<serde_json::Value> = Vec::with_capacity(total);
    let mut offset = 0usize;
    while offset < total {
        let off = offset.to_string();
        let page = PAGE.to_string();
        let resp: serde_json::Value = client
            .get(QUERY_URL)
            .query(&base)
            .query(&[
                ("outFields", "objectid,cn_cota"),
                ("outSR", "4326"),
                ("maxAllowableOffset", MAX_ALLOWABLE_OFFSET_DEG),
                ("geometryPrecision", "7"),
                ("orderByFields", "objectid"),
                ("resultOffset", off.as_str()),
                ("resultRecordCount", page.as_str()),
                ("f", "geojson"),
            ])
            .send()
            .and_then(|r| r.json())
            .map_err(|err| format!("curvas de nível (página {offset}): {err}"))?;
        let got = resp["features"].as_array().cloned().unwrap_or_default();
        if got.is_empty() {
            break;
        }
        offset += got.len();
        features.extend(got);
    }
    if features.len() < total {
        return Err(format!(
            "curvas de nível incompletas: {} de {total}",
            features.len()
        ));
    }
    Ok(serde_json::json!({"type": "FeatureCollection", "features": features}).to_string())
}

/// Lê as curvas de um FeatureCollection GeoJSON (`LineString` ou
/// `MultiLineString`, propriedade `cn_cota` em metros).
pub fn parse_geojson(text: &str) -> Result<Vec<ContourLine>, String> {
    let v: serde_json::Value = serde_json::from_str(text)
        .map_err(|err| format!("curvas de nível: JSON inválido: {err}"))?;
    let mut out = Vec::new();
    for f in v["features"].as_array().into_iter().flatten() {
        let Some(elevation_m) = f["properties"]["cn_cota"].as_f64() else {
            continue;
        };
        let geom = &f["geometry"];
        let parts: Vec<&serde_json::Value> = match geom["type"].as_str() {
            Some("LineString") => vec![&geom["coordinates"]],
            Some("MultiLineString") => geom["coordinates"]
                .as_array()
                .into_iter()
                .flatten()
                .collect(),
            _ => continue,
        };
        for part in parts {
            let points: Vec<(f64, f64)> = part
                .as_array()
                .into_iter()
                .flatten()
                .filter_map(|c| Some((c.get(1)?.as_f64()?, c.get(0)?.as_f64()?)))
                .collect();
            if points.len() >= 2 {
                out.push(ContourLine {
                    elevation_m,
                    points,
                });
            }
        }
    }
    Ok(out)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn parses_line_and_multiline_contours() {
        let text = r#"{"type":"FeatureCollection","features":[
            {"type":"Feature","properties":{"cn_cota":1050},
             "geometry":{"type":"LineString","coordinates":[[-47.98,-15.82],[-47.97,-15.82]]}},
            {"type":"Feature","properties":{"cn_cota":1051},
             "geometry":{"type":"MultiLineString","coordinates":[
                [[-47.98,-15.83],[-47.97,-15.83]],[[-47.96,-15.83],[-47.95,-15.83]]]}},
            {"type":"Feature","properties":{},
             "geometry":{"type":"LineString","coordinates":[[-47.98,-15.84],[-47.97,-15.84]]}}
        ]}"#;
        let lines = parse_geojson(text).unwrap();
        assert_eq!(lines.len(), 3, "sem cota não entra; multilinha vira duas");
        assert_eq!(lines[0].elevation_m, 1050.0);
        assert_eq!(lines[0].points[0], (-15.82, -47.98), "(lat, lon)");
    }

    #[test]
    fn offline_without_cache_fails_cleanly() {
        let dir = std::env::temp_dir().join(format!("curvas_test_{}", std::process::id()));
        let p = CurvasNivelProvider::new(dir.clone(), true);
        let bbox = LLBBox::new(-15.83, -47.98, -15.82, -47.97).unwrap();
        assert!(p.fetch(&bbox).unwrap_err().contains("offline"));
        assert!(!dir.exists(), "offline não cria pasta");
    }
}

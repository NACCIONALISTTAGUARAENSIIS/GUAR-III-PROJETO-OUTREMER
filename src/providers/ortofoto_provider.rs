//! Ortofoto oficial do GDF como fonte de COBERTURA DO SOLO observada.
//!
//! O geoportal do DF (`www.geoservicos.ide.df.gov.br`, pasta `Imagens`) publica
//! ortofotos como ArcGIS ImageServer. A cobertura completa mais recente é a
//! `2021_50CM` (0,5 m/px, SIRGAS 2000 UTM 23S); os voos de 2023/2024 (8 cm)
//! ainda não cobrem o DF inteiro (no Guará, só a borda sudoeste). O serviço
//! reprojeta sob demanda: pedimos `exportImage` em EPSG:4326 com o bbox em
//! graus, em ladrilhos, e classificamos cada pixel com
//! `land_cover::classify_rgb`.
//!
//! Os ladrilhos ficam em cache (`<cache_dir>/gdf_ortofoto/<serviço>/`): a
//! mesma área não é baixada de novo, e `--offline` usa só o cache.
//!
//! Resolução: 1,5 m por pixel (≈ 2 blocos na escala 1,33) — o suficiente para
//! uma copa de árvore (5–10 m) ocupar vários pixels, e 4 vezes menos dados
//! que a resolução nativa.

use crate::coordinate_system::cartesian::XZBBox;
use crate::coordinate_system::geographic::LLBBox;
use crate::coordinate_system::transformation::CoordTransformer;
use crate::land_cover::{classify_rgb, CoverageGrid, PixelRaster, UNKNOWN};
use std::path::PathBuf;

/// Serviço padrão: cobertura completa do DF, 0,5 m.
pub const DEFAULT_SERVICE: &str = "2021_50CM";
const BASE_URL: &str = "https://www.geoservicos.ide.df.gov.br/arcgis/rest/services/Imagens";
/// Lado máximo de um ladrilho pedido ao servidor (px). O `maxImageHeight`
/// dos serviços do GDF é 4.100; 2.048 fica folgado e mantém cada resposta
/// em poucos MB.
const TILE_PX: usize = 2048;
/// Metros por pixel pedidos.
pub const DEFAULT_PIXEL_M: f64 = 1.5;
/// Lado da célula da grade de cobertura, em blocos (1,5 m ≈ 2 blocos).
const GRID_CELL_BLOCKS: i32 = 2;

pub struct OrtofotoProvider {
    pub service: String,
    pub cache_dir: PathBuf,
    pub pixel_m: f64,
    pub offline: bool,
}

/// Metros por grau de latitude e de longitude na latitude `lat` (série do
/// elipsoide WGS84; erro < 1 m/grau).
fn meters_per_degree(lat: f64) -> (f64, f64) {
    let phi = lat.to_radians();
    let m_lat = 111_132.954 - 559.822 * (2.0 * phi).cos() + 1.175 * (4.0 * phi).cos();
    let m_lon = 111_412.84 * phi.cos() - 93.5 * (3.0 * phi).cos();
    (m_lat, m_lon)
}

/// Tamanho do pixel pedido ao servidor, em graus (latitude, longitude).
///
/// SEMPRE quadrado em graus. Medido no serviço do GDF (`f=json` devolve a
/// extensão realmente servida): quando a razão largura/altura pedida não bate
/// com a do bbox em graus, o ImageServer EXPANDE a extensão em latitude, em
/// torno do centro, até os pixels ficarem quadrados em graus. Com pixels de
/// 1,5 m nos dois eixos (1,400e-5° × 1,356e-5° em −15,8°), um ladrilho de
/// 2.048 linhas pedido para −15,82776…−15,80000 voltava cobrindo
/// −15,82822…−15,79954 — 0,00046° (~51 m) a mais em cada ponta —, e a
/// cobertura observada saía desregistrada em até ~51 m nas bordas de cada
/// ladrilho (zero no centro). Quadrado em graus, o servidor serve exatamente o
/// bbox pedido; o pixel fica com `pixel_m` no sentido norte-sul e
/// `pixel_m × cos(lat)` (≈ 1,45 m) no leste-oeste.
fn pixel_degrees(pixel_m: f64, lat: f64) -> (f64, f64) {
    let (m_lat, _) = meters_per_degree(lat);
    let d = pixel_m / m_lat;
    (d, d)
}

impl OrtofotoProvider {
    pub fn new(cache_dir: PathBuf, offline: bool) -> Self {
        Self {
            service: DEFAULT_SERVICE.to_string(),
            cache_dir,
            pixel_m: DEFAULT_PIXEL_M,
            offline,
        }
    }

    /// Baixa (ou lê do cache) a ortofoto do bbox e devolve o raster de classes.
    pub fn fetch_raster(&self, bbox: &LLBBox) -> Result<PixelRaster, String> {
        let (south, west) = (bbox.min().lat(), bbox.min().lng());
        let (north, east) = (bbox.max().lat(), bbox.max().lng());
        let (dlat, dlon) = pixel_degrees(self.pixel_m, (south + north) / 2.0);
        let width = ((east - west) / dlon).ceil().max(1.0) as usize;
        let height = ((north - south) / dlat).ceil().max(1.0) as usize;
        let mut classes = vec![UNKNOWN; width * height];
        let mut rgb = vec![[0u8; 3]; width * height];

        let tile_dir = self.cache_dir.join("gdf_ortofoto").join(&self.service);
        let client = if self.offline {
            None
        } else {
            Some(
                reqwest::blocking::Client::builder()
                    .timeout(std::time::Duration::from_secs(120))
                    .build()
                    .map_err(|e| format!("cliente HTTP: {e}"))?,
            )
        };

        let mut known = 0usize;
        for ty in (0..height).step_by(TILE_PX) {
            for tx in (0..width).step_by(TILE_PX) {
                let tw = TILE_PX.min(width - tx);
                let th = TILE_PX.min(height - ty);
                let t_west = west + tx as f64 * dlon;
                let t_east = t_west + tw as f64 * dlon;
                let t_north = north - ty as f64 * dlat;
                let t_south = t_north - th as f64 * dlat;
                let name =
                    format!("{t_west:.7}_{t_south:.7}_{t_east:.7}_{t_north:.7}_{tw}x{th}.png");
                let path = tile_dir.join(name);
                let bytes = if path.exists() {
                    std::fs::read(&path).map_err(|e| format!("{}: {e}", path.display()))?
                } else {
                    let Some(client) = client.as_ref() else {
                        return Err(format!(
                            "--offline e ladrilho da ortofoto fora do cache: {}",
                            path.display()
                        ));
                    };
                    let url = format!("{BASE_URL}/{}/ImageServer/exportImage", self.service);
                    let bbox_param = format!("{t_west},{t_south},{t_east},{t_north}");
                    let size = format!("{tw},{th}");
                    let request = |f: &'static str| {
                        client.get(&url).query(&[
                            ("bbox", bbox_param.as_str()),
                            ("bboxSR", "4326"),
                            ("imageSR", "4326"),
                            ("size", size.as_str()),
                            // PNG: o serviço 2021 recusa JPEG ("General function
                            // failure"), e o alfa marca o que está fora da foto.
                            ("format", "png"),
                            ("f", f),
                        ])
                    };
                    // A extensão que o servidor de fato serve tem de ser a pedida
                    // (ver `pixel_degrees`): se ele a ajustasse, a cobertura
                    // sairia desregistrada em silêncio. Divergência maior que
                    // meio pixel recusa a ortofoto (o motor cai nas heurísticas).
                    let served: serde_json::Value =
                        request("json")
                            .send()
                            .and_then(|r| r.json())
                            .map_err(|e| format!("ortofoto GDF (extensão): {e}"))?;
                    let ext = &served["extent"];
                    let get = |k: &str| ext[k].as_f64().unwrap_or(f64::NAN);
                    let off = [
                        (get("xmin") - t_west).abs(),
                        (get("xmax") - t_east).abs(),
                        (get("ymin") - t_south).abs(),
                        (get("ymax") - t_north).abs(),
                    ];
                    if off.iter().any(|d| d.is_nan() || *d >= 0.5 * dlat) {
                        return Err(format!(
                            "ortofoto GDF serviu extensão diferente da pedida ({}): {ext}",
                            bbox_param
                        ));
                    }
                    let resp = request("image")
                        .send()
                        .map_err(|e| format!("ortofoto GDF: {e}"))?;
                    let body = resp.bytes().map_err(|e| format!("ortofoto GDF: {e}"))?;
                    if body.first() == Some(&b'{') {
                        return Err(format!(
                            "ortofoto GDF recusou o pedido: {}",
                            String::from_utf8_lossy(&body[..body.len().min(300)])
                        ));
                    }
                    // A pasta só é criada quando há o que gravar: `--offline` sem
                    // cache não deixa diretório vazio para trás.
                    std::fs::create_dir_all(&tile_dir).map_err(|e| {
                        format!("não foi possível criar {}: {e}", tile_dir.display())
                    })?;
                    std::fs::write(&path, &body).map_err(|e| format!("{}: {e}", path.display()))?;
                    body.to_vec()
                };
                let img = image::load_from_memory(&bytes)
                    .map_err(|e| format!("ladrilho {}: {e}", path.display()))?
                    .to_rgba8();
                for (px, py, p) in img.enumerate_pixels() {
                    let (px, py) = (px as usize, py as usize);
                    if px >= tw || py >= th || p[3] == 0 {
                        continue;
                    }
                    let class = classify_rgb(p[0], p[1], p[2]);
                    if class != UNKNOWN {
                        known += 1;
                    }
                    classes[(ty + py) * width + tx + px] = class;
                    rgb[(ty + py) * width + tx + px] = [p[0], p[1], p[2]];
                }
            }
        }
        if known == 0 {
            return Err("a ortofoto não cobre este bbox (nenhum pixel classificado)".into());
        }
        Ok(PixelRaster {
            west,
            north,
            dlon,
            dlat,
            width,
            height,
            classes,
            rgb,
        })
    }

    /// Raster classificado → grade de cobertura em espaço de blocos.
    pub fn fetch_coverage(&self, bbox: &LLBBox, scale_h: f64) -> Result<CoverageGrid, String> {
        let raster = self.fetch_raster(bbox)?;
        let (transformer, xzbbox): (CoordTransformer, XZBBox) =
            CoordTransformer::llbbox_to_xzbbox(bbox, scale_h)?;
        Ok(CoverageGrid::from_raster(
            &xzbbox,
            &transformer,
            &raster,
            GRID_CELL_BLOCKS,
        ))
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Pixels quadrados em graus: é o que faz o servidor servir exatamente o
    /// bbox pedido (ver `pixel_degrees`).
    #[test]
    fn requested_pixels_are_square_in_degrees() {
        let (dlat, dlon) = pixel_degrees(DEFAULT_PIXEL_M, -15.83);
        assert_eq!(dlat, dlon);
        assert!((dlat * 110_630.0 - DEFAULT_PIXEL_M).abs() < 0.01);
    }

    #[test]
    fn meters_per_degree_at_brasilia() {
        let (m_lat, m_lon) = meters_per_degree(-15.83);
        assert!((m_lat - 110_630.0).abs() < 100.0, "{m_lat}");
        assert!((m_lon - 107_130.0).abs() < 200.0, "{m_lon}");
    }

    /// `--offline` sem cache não tenta a rede: erro claro.
    #[test]
    fn offline_without_cache_fails_cleanly() {
        let dir = std::env::temp_dir().join(format!("orto_test_{}", std::process::id()));
        let provider = OrtofotoProvider::new(dir.clone(), true);
        let bbox = LLBBox::new(-15.8200, -47.9800, -15.8190, -47.9790).unwrap();
        let err = provider.fetch_raster(&bbox).err().unwrap();
        assert!(err.contains("offline"), "{err}");
        let _ = std::fs::remove_dir_all(dir);
    }
}

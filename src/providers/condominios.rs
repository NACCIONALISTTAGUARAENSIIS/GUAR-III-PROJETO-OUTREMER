//! Registro curado de condomínios do Guará (`data/condominios_guara.json`).
//!
//! O cadastro do GDF dá a planta e os pavimentos de cada torre (camada
//! Pavimento), mas não diz a cor da fachada, onde fica a portaria nem que
//! parte do térreo é loja. Esses fatos vêm da observação (Street View,
//! satélite, anúncio do empreendimento), registrada com fonte e data no
//! arquivo, e são ligados às feições do cadastro pelo CIU do lote e pelo
//! `objectid` de cada feição. O provedor GeoJSON (`geojson_provider.rs`)
//! aplica as tags aqui decididas sobre as que a tradução do GDF já deu.

use once_cell::sync::Lazy;
use serde::Deserialize;
use serde_json::Value;
use std::collections::HashMap;

/// Cor das faixas verticais da fachada (`buildings.rs`).
pub const BAND_COLOUR_TAG: &str = "pincelism:cor_faixas";
/// Cobertura de entrada desenhada como pórtico de concreto (`buildings.rs`).
pub const PORTICO_TAG: &str = "pincelism:portico";
/// Nome do condomínio no registro (proveniência).
pub const CONDO_TAG: &str = "pincelism:condominio";
/// Varandas empilhadas da torre: `guarda_corpo,a_cada` (`buildings.rs`).
pub const BALCONY_TAG: &str = "pincelism:varandas";

#[derive(Debug, Deserialize)]
pub struct Registry {
    pub condominios: Vec<Condo>,
}

#[derive(Debug, Deserialize)]
pub struct Condo {
    pub nome: String,
    pub ciu: String,
    #[serde(default)]
    pub fontes: Vec<String>,
    #[serde(default)]
    pub torres: Option<Towers>,
    /// `objectid` das projeções (camada Pavimento) que são lojas.
    #[serde(default)]
    pub lojas: Vec<i64>,
    #[serde(default)]
    pub portaria: Option<Portaria>,
    /// `objectid` dos jardins (camada Jardins) que são cerca viva.
    #[serde(default)]
    pub cerca_viva: Vec<i64>,
    #[serde(default)]
    pub praca: Option<Praca>,
    /// Quadras (camada Campos e Quadras) com a cor observada do piso.
    #[serde(default)]
    pub quadras: Vec<Quadra>,
}

#[derive(Debug, Deserialize)]
pub struct Quadra {
    pub objectid: i64,
    /// Cor do piso pintado (`red`, `green`, `blue`, `orange`).
    pub cor: String,
}

/// Praça do lazer entre a piscina e a quadra do cadastro (posição
/// aproximada: o vão entre as duas feições).
#[derive(Debug, Deserialize)]
pub struct Praca {
    /// `objectid` da piscina (camada Piscinas).
    pub piscina: i64,
    /// `objectid` da quadra (camada Campos e Quadras).
    pub quadra: i64,
    /// Número de palmeiras.
    pub palmeiras: usize,
}

/// Centroide `[lon, lat]` do anel externo da feição `layer`/`objectid`.
fn feature_centroid(features: &[Value], layer: &str, oid: i64) -> Option<[f64; 2]> {
    let f = features.iter().find(|f| {
        let p = f.get("properties").unwrap_or(&Value::Null);
        p.get("_gdf_layer").and_then(Value::as_str) == Some(layer)
            && p.get("objectid").and_then(Value::as_i64) == Some(oid)
    })?;
    let g = f.get("geometry")?;
    let ring = match g.get("type")?.as_str()? {
        "Polygon" => g.get("coordinates")?.get(0)?,
        "MultiPolygon" => g.get("coordinates")?.get(0)?.get(0)?,
        _ => return None,
    }
    .as_array()?;
    let pts: Vec<[f64; 2]> = ring
        .iter()
        .filter_map(|c| Some([c.get(0)?.as_f64()?, c.get(1)?.as_f64()?]))
        .collect();
    let n = pts.len().max(1) as f64;
    Some([
        pts.iter().map(|p| p[0]).sum::<f64>() / n,
        pts.iter().map(|p| p[1]).sum::<f64>() / n,
    ])
}

/// Palmeiras da praça de cada condomínio (`[lon, lat]`, nome): no vão entre
/// a piscina e a quadra, de 30% a 65% do caminho de um centroide ao outro,
/// alternando ~3 m para cada lado do eixo.
pub fn praca_palms<'a>(registry: &'a Registry, features: &[Value]) -> Vec<([f64; 2], &'a str)> {
    let mut out = Vec::new();
    for condo in &registry.condominios {
        let Some(p) = &condo.praca else { continue };
        let (Some(a), Some(b)) = (
            feature_centroid(features, "piscinas", p.piscina),
            feature_centroid(features, "campos_quadras", p.quadra),
        ) else {
            continue;
        };
        let kx = 111_320.0 * a[1].to_radians().cos();
        let ky = 110_574.0;
        let (dx, dy) = ((b[0] - a[0]) * kx, (b[1] - a[1]) * ky);
        let len = dx.hypot(dy).max(1e-9);
        let (nx, ny) = (-dy / len, dx / len);
        for k in 0..p.palmeiras {
            let t = 0.30 + 0.35 * (k as f64 + 0.5) / p.palmeiras.max(1) as f64;
            let side = if k % 2 == 0 { 3.0 } else { -3.0 };
            out.push((
                [
                    a[0] + (dx * t + nx * side) / kx,
                    a[1] + (dy * t + ny * side) / ky,
                ],
                condo.nome.as_str(),
            ));
        }
    }
    out
}

#[derive(Debug, Deserialize)]
pub struct Towers {
    /// Pavimentos a partir dos quais a projeção é torre (recebe as faixas).
    pub min_pavimentos: i32,
    /// Cor da fachada (`#rrggbb`).
    pub cor: String,
    /// Cor das faixas verticais (`#rrggbb`), se houver.
    #[serde(default)]
    pub cor_faixas: Option<String>,
    /// Varandas empilhadas, se houver.
    #[serde(default)]
    pub varandas: Option<Varandas>,
}

#[derive(Debug, Deserialize)]
pub struct Varandas {
    /// Material do guarda-corpo (`vidro` ou `grade`).
    pub guarda_corpo: String,
    /// Uma varanda a cada `a_cada` grupos de janelas da fachada.
    pub a_cada: i32,
}

#[derive(Debug, Deserialize)]
pub struct Portaria {
    /// `objectid` dos telheiros (camada Telheiro) que são o pórtico.
    pub telheiro: Vec<i64>,
    /// Altura (m) da laje do pórtico.
    pub altura_m: f64,
}

static REGISTRY: Lazy<Registry> = Lazy::new(|| {
    parse(include_str!("../../data/condominios_guara.json"))
        .expect("data/condominios_guara.json inválido")
});

pub fn parse(json: &str) -> Result<Registry, serde_json::Error> {
    serde_json::from_str(json)
}

/// O registro embutido no binário.
pub fn registry() -> &'static Registry {
    &REGISTRY
}

fn objectid(props: &Value) -> Option<i64> {
    props.get("objectid").and_then(Value::as_i64)
}

/// Aplica a `tags` o que o registro sabe da feição: `layer` é a camada do
/// GDF (`_gdf_layer`), `props` as propriedades dela e `floors` os pavimentos
/// da projeção (acima do térreo), quando é uma projeção.
pub fn apply(
    registry: &Registry,
    layer: &str,
    props: &Value,
    floors: Option<i32>,
    tags: &mut HashMap<String, String>,
) {
    let ciu = match layer {
        "pavimento" => props.get("pv_ciu"),
        "edificacao" => props.get("ed_ciu"),
        _ => None,
    }
    .and_then(Value::as_str);
    let oid = objectid(props);
    for condo in &registry.condominios {
        let in_lot = ciu == Some(condo.ciu.as_str());
        if layer == "jardins" {
            if oid.is_some_and(|o| condo.cerca_viva.contains(&o)) {
                // Canteiro que é cerca viva: a linha de arbustos
                // (`barriers.rs`, `barrier=hedge`) no lugar do gramado.
                tags.remove("landuse");
                tags.insert("barrier".to_string(), "hedge".to_string());
                tags.insert(CONDO_TAG.to_string(), condo.nome.clone());
            }
            continue;
        }
        if layer == "campos_quadras" {
            if let Some(q) = condo.quadras.iter().find(|q| Some(q.objectid) == oid) {
                tags.insert("surface".to_string(), "acrylic".to_string());
                tags.insert("surface:colour".to_string(), q.cor.clone());
                tags.insert(CONDO_TAG.to_string(), condo.nome.clone());
            }
            continue;
        }
        if layer == "telheiro" {
            if let (Some(p), Some(oid)) = (&condo.portaria, oid) {
                if p.telheiro.contains(&oid) {
                    tags.insert(PORTICO_TAG.to_string(), "sim".to_string());
                    tags.insert("height".to_string(), format!("{:.1}", p.altura_m));
                    tags.insert(CONDO_TAG.to_string(), condo.nome.clone());
                }
            }
            continue;
        }
        if !in_lot {
            continue;
        }
        tags.insert(CONDO_TAG.to_string(), condo.nome.clone());
        if layer == "pavimento" && oid.is_some_and(|o| condo.lojas.contains(&o)) {
            // Loja de rua: vitrine no térreo e laje plana (`buildings.rs`,
            // categoria comercial).
            tags.insert("building".to_string(), "retail".to_string());
            tags.insert("roof:shape".to_string(), "flat".to_string());
            if let Some(t) = &condo.torres {
                tags.insert("building:colour".to_string(), t.cor.clone());
            }
            continue;
        }
        if let Some(t) = &condo.torres {
            tags.insert("building:colour".to_string(), t.cor.clone());
            if floors.is_some_and(|f| f >= t.min_pavimentos) {
                if let Some(band) = &t.cor_faixas {
                    tags.insert(BAND_COLOUR_TAG.to_string(), band.clone());
                }
                if let Some(v) = &t.varandas {
                    tags.insert(
                        BALCONY_TAG.to_string(),
                        format!("{},{}", v.guarda_corpo, v.a_cada.max(1)),
                    );
                }
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;

    #[test]
    fn embedded_registry_parses() {
        let r = registry();
        assert!(r
            .condominios
            .iter()
            .any(|c| c.nome == "Residencial Dolce Vitta" && !c.fontes.is_empty()));
    }

    /// A cor declarada vira sempre o mesmo bloco (antes, sorteio não
    /// determinístico entre as opções da entrada).
    #[test]
    fn declared_colours_map_to_one_block() {
        use crate::block_definitions::{
            get_building_wall_block_for_color, RED_TERRACOTTA, SMOOTH_SANDSTONE,
        };
        use crate::colors::color_text_to_rgb_tuple;
        let block =
            |c: &str| get_building_wall_block_for_color(color_text_to_rgb_tuple(c).unwrap());
        for _ in 0..20 {
            assert_eq!(block("#dccab2"), SMOOTH_SANDSTONE, "bege das torres");
            assert_eq!(block("#8c4b3b"), RED_TERRACOTTA, "faixas de terracota");
        }
    }

    /// Palmeiras no vão entre a piscina e a quadra.
    #[test]
    fn palms_sit_between_pool_and_court() {
        let r = parse(
            r#"{"condominios": [{"nome": "C", "ciu": "X1",
              "praca": {"piscina": 1, "quadra": 2, "palmeiras": 4}}]}"#,
        )
        .unwrap();
        let sq = |layer: &str, oid: i64, x0: f64| {
            json!({"type": "Feature", "properties": {"_gdf_layer": layer, "objectid": oid},
                "geometry": {"type": "Polygon", "coordinates": [[
                    [x0, 0.0], [x0 + 0.0001, 0.0], [x0 + 0.0001, 0.0001], [x0, 0.0001], [x0, 0.0]]]}})
        };
        let feats = vec![sq("piscinas", 1, 0.0), sq("campos_quadras", 2, 0.0003)];
        let palms = praca_palms(&r, &feats);
        assert_eq!(palms.len(), 4);
        // Centroides em lon 0,00004 e 0,00034 (o anel fechado repete o 1º
        // vértice): palmeiras entre 30% e 65% do caminho.
        assert!(
            palms.iter().all(|(p, _)| p[0] > 0.00012 && p[0] < 0.00026),
            "{palms:?}"
        );
    }

    #[test]
    fn towers_shops_and_portico_get_their_tags() {
        let r = parse(
            r##"{"condominios": [{"nome": "C", "ciu": "X1", "fontes": ["f"],
              "torres": {"min_pavimentos": 10, "cor": "#dccab2", "cor_faixas": "#8c4b3b",
                         "varandas": {"guarda_corpo": "vidro", "a_cada": 2}},
              "lojas": [7], "portaria": {"telheiro": [9], "altura_m": 7.0},
              "cerca_viva": [11], "quadras": [{"objectid": 13, "cor": "red"}]}]}"##,
        )
        .unwrap();
        let run = |layer: &str, props: Value, floors: Option<i32>| {
            let mut t = HashMap::new();
            t.insert("building".to_string(), "yes".to_string());
            apply(&r, layer, &props, floors, &mut t);
            t
        };
        let tower = run(
            "pavimento",
            json!({"pv_ciu": "X1", "objectid": 1}),
            Some(19),
        );
        assert_eq!(tower["building:colour"], "#dccab2");
        assert_eq!(tower[BAND_COLOUR_TAG], "#8c4b3b");
        let low = run("pavimento", json!({"pv_ciu": "X1", "objectid": 2}), Some(1));
        assert_eq!(low["building:colour"], "#dccab2");
        assert!(!low.contains_key(BAND_COLOUR_TAG), "faixa só na torre");
        let shop = run("pavimento", json!({"pv_ciu": "X1", "objectid": 7}), Some(1));
        assert_eq!(shop["building"], "retail");
        assert_eq!(shop["roof:shape"], "flat");
        let portico = run("telheiro", json!({"objectid": 9}), None);
        assert_eq!(portico[PORTICO_TAG], "sim");
        assert_eq!(portico["height"], "7.0");
        assert_eq!(tower[BALCONY_TAG], "vidro,2");
        assert!(!low.contains_key(BALCONY_TAG));
        let court = run("campos_quadras", json!({"objectid": 13}), None);
        assert_eq!(court["surface"], "acrylic");
        assert_eq!(court["surface:colour"], "red");
        let mut hedge = HashMap::new();
        hedge.insert("landuse".to_string(), "grass".to_string());
        apply(&r, "jardins", &json!({"objectid": 11}), None, &mut hedge);
        assert_eq!(hedge["barrier"], "hedge");
        assert!(!hedge.contains_key("landuse"));
        let other = run("pavimento", json!({"pv_ciu": "Y", "objectid": 1}), Some(19));
        assert!(!other.contains_key("building:colour"));
    }
}

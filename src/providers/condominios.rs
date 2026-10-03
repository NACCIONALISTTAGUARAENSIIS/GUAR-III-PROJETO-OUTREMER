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
            if let Some(band) = &t.cor_faixas {
                if floors.is_some_and(|f| f >= t.min_pavimentos) {
                    tags.insert(BAND_COLOUR_TAG.to_string(), band.clone());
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

    #[test]
    fn towers_shops_and_portico_get_their_tags() {
        let r = parse(
            r##"{"condominios": [{"nome": "C", "ciu": "X1", "fontes": ["f"],
              "torres": {"min_pavimentos": 10, "cor": "#dccab2", "cor_faixas": "#8c4b3b"},
              "lojas": [7], "portaria": {"telheiro": [9], "altura_m": 7.0}}]}"##,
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
        let other = run("pavimento", json!({"pv_ciu": "Y", "objectid": 1}), Some(19));
        assert!(!other.contains_key("building:colour"));
    }
}

use crate::coordinate_system::cartesian::XZPoint;
use crate::coordinate_system::geographic::{LLBBox, LLPoint};
use crate::coordinate_system::transformation::CoordTransformer; // BESM-6: Motor ECEF Oficial
use crate::providers::{DataProvider, Feature, GeometryType, SemanticGroup};
use serde_json::Value;
use std::collections::HashMap;
use std::fs;
use std::path::PathBuf;

/// Provedor de Dados Governamentais via GeoJSON.
/// Lê arquivos locais .geojson, aplica o Rosetta Stone para traduzir atributos do GDF para OSM,
/// e projeta as geometrias (WGS84) para a malha Voxel do Minecraft com escala controlada.
pub struct GeoJsonProvider {
    pub file_path: PathBuf,
    pub scale_h: f64,
    pub priority: u8,
    pub semantic_override: Option<SemanticGroup>,
}

impl GeoJsonProvider {
    pub fn new(
        file_path: PathBuf,
        scale_h: f64,
        priority: u8,
        semantic_override: Option<SemanticGroup>,
    ) -> Self {
        Self {
            file_path,
            scale_h,
            priority,
            semantic_override,
        }
    }

    /// O "Rosetta Stone": Converte atributos JSON do GDF/SITURB para o dialeto OSM
    fn translate_attributes(properties: &Value) -> HashMap<String, String> {
        let mut tags = HashMap::new();
        tags.insert("source".to_string(), "GDF_GeoJSON".to_string());

        // 🚨 RECONEXÃO: sinal de curadoria `_gdf_layer` — não é uma coluna que o
        // ArcGIS do geoportal do GDF devolve nativamente, é anotada por quem baixa
        // o recorte (ver scripts/fetch_gdf_layers.py) para desambiguar de qual
        // camada real (Edificação, Calçadas, Estacionamentos, Jardins, Massa
        // Arbórea, Cercas e Muros, Eixo de Arruamento...) cada feição veio — algo
        // que o próprio ArcGIS não embute na resposta. Processado ANTES do loop
        // genérico de colunas para servir de valor-base, refinável pelos campos
        // reais de cada camada logo abaixo (ex.: CM_MAT refina barrier=fence→wall;
        // NRFAIXAS refina o highway= genérico). Camadas cuja mera presença no
        // dataset não garante a feição real (Calçadas: a área é mapeada mesmo onde
        // NÃO há calçada construída) não recebem valor-base aqui — ficam
        // inteiramente a cargo do campo `CALCADA` abaixo.
        if let Some(Value::String(layer)) = properties.get("_gdf_layer") {
            match layer.as_str() {
                "estacionamentos" => {
                    tags.insert("amenity".to_string(), "parking".to_string());
                }
                "jardins" => {
                    tags.insert("landuse".to_string(), "grass".to_string());
                }
                "massa_arborea" => {
                    tags.insert("natural".to_string(), "wood".to_string());
                }
                "cercas_muros" => {
                    tags.insert("barrier".to_string(), "fence".to_string());
                }
                "arruamento" => {
                    tags.insert("highway".to_string(), "unclassified".to_string());
                }
                // A camada É de edificações: cada feição é um prédio mesmo sem
                // `ED_NUM_PAV` preenchido (antes isso vinha do fallback abaixo, que
                // não vale mais para camadas curadas).
                "edificacao" => {
                    tags.insert("building".to_string(), "yes".to_string());
                }
                _ => {}
            }
        }
        let curated_layer = properties.get("_gdf_layer").is_some();

        let mut uso_raw: Option<String> = None;
        if let Some(obj) = properties.as_object() {
            for (key, value) in obj {
                if key == "_gdf_layer" {
                    continue;
                }
                let val_str = match value {
                    Value::String(s) => s.trim().to_string(),
                    Value::Number(n) => n.to_string(),
                    Value::Bool(b) => b.to_string(),
                    _ => continue, // Ignora arrays ou objetos aninhados (não padrão para atributos simples)
                };

                if val_str.is_empty() {
                    continue;
                }

                let col = key.to_uppercase();

                // Mapeamento Heurístico (Baseado no padrão SEDUH/SITURB/CODEPLAN)
                match col.as_str() {
                    // 🚨 RECONEXÃO: `ED_NUM_PAV`/`ED_ALT_APROX`/`ED_NOME` são os nomes de
                    // coluna REAIS da camada "Edificação" do CADASTRO_TERRITORIAL do
                    // GDF (www.geoservicos.ide.df.gov.br) — verificado contra a
                    // resposta real do serviço para o Guará I (187 feições), não um
                    // palpite de nome de coluna. `PAVIMENTOS`/`GABARITO`/etc. eram
                    // nomes hipotéticos que NUNCA bateram contra o dado real do GDF.
                    "PAVIMENTOS" | "GABARITO" | "N_PAV" | "LEVELS" | "ED_NUM_PAV" => {
                        tags.insert("building:levels".to_string(), val_str);
                        if !tags.contains_key("building") {
                            tags.insert("building".to_string(), "yes".to_string());
                        }
                    }
                    "ALTURA" | "COTA_TOPO" | "HEIGHT" | "ED_ALT_APROX" => {
                        tags.insert("height".to_string(), val_str);
                    }
                    // `PN_USO` é a coluna real da camada "Lotes Registrados" — valores
                    // observados incluem abreviações como "Inst EP" (institucional,
                    // equipamento público), por isso o gatilho extra `starts_with("inst")`
                    // além do `contains("institucional")` já existente (que nunca bate
                    // contra a forma abreviada real).
                    "USO" | "USO_SOLO" | "DESTINACAO" | "LANDUSE" | "TIPO" | "PN_USO" => {
                        // Decidido DEPOIS do loop (`providers::uso_to_tag`): prédio só
                        // com evidência estrutural no registro; senão é lote (landuse).
                        uso_raw = Some(val_str.clone());
                    }
                    "NOME" | "DESC" | "LOGRADOURO" | "NAME" | "ED_NOME" => {
                        tags.insert("name".to_string(), val_str.clone());
                    }
                    // `CM_MAT` (camada real "Cercas e Muros", já resolvida de código
                    // numérico para texto na curadoria — ver `fetch_gdf_layers.py`):
                    // refina o `barrier=fence` de base (posto pelo `_gdf_layer` acima)
                    // para `wall` quando o material é rígido — alvenaria/concreto real
                    // é muro, não cerca.
                    "CM_MAT" => {
                        let mat = val_str.to_lowercase();
                        if mat.contains("alvenaria") || mat.contains("concreto") {
                            tags.insert("barrier".to_string(), "wall".to_string());
                        }
                    }
                    // `NRFAIXAS` (camada real "Eixo do Trecho de Arruamento"): número de
                    // faixas é um proxy mais confiável que o texto de `tipoarruamento`
                    // (que na prática descreve o TIPO DE TRECHO — "Entroncamento",
                    // "Logradouro", "Beco" — não uma hierarquia viária) para refinar o
                    // `highway=unclassified` de base.
                    "NRFAIXAS" => {
                        if let Ok(faixas) = val_str.parse::<i32>() {
                            let refined = if faixas >= 3 {
                                "secondary"
                            } else if faixas == 2 {
                                "tertiary"
                            } else if faixas == 1 {
                                "residential"
                            } else {
                                "unclassified"
                            };
                            tags.insert("highway".to_string(), refined.to_string());
                            // Mesmo dialeto do OSM: `highways.rs` deriva a largura da
                            // pista de `lanes`, qualquer que seja a fonte da via.
                            if faixas > 0 {
                                tags.insert("lanes".to_string(), faixas.to_string());
                            }
                        }
                        tags.insert("gdf:nrfaixas".to_string(), val_str);
                    }
                    // `NRPISTAS=2`: UMA linha representa uma via de pista dupla (há
                    // canteiro entre as pistas). É o `dual_carriageway` do OSM.
                    "NRPISTAS" => {
                        if val_str == "2" {
                            tags.insert("dual_carriageway".to_string(), "yes".to_string());
                        }
                        tags.insert("gdf:nrpistas".to_string(), val_str);
                    }
                    // Revestimento do eixo. Leito natural/solto vence qualquer
                    // `TIPOPAVIMENTACAO`: as colunas chegam em ordem arbitrária, por
                    // isso a pavimentação usa `or_insert` e o revestimento, `insert`.
                    "REVESTIMENTO" => {
                        let r = val_str.to_lowercase();
                        if r.contains("leito natural") || r.starts_with("sem revestimento") {
                            tags.insert("surface".to_string(), "ground".to_string());
                        } else if r.contains("primário") || r.contains("solto") {
                            tags.insert("surface".to_string(), "gravel".to_string());
                        }
                        tags.insert("gdf:revestimento".to_string(), val_str);
                    }
                    // `TIPOPAVIMENTACAO` (arruamento) e `PAVIMENTACAO` (calçadas),
                    // valores reais do Guará: Asfalto, Paralelepípedo, Ladrilho de
                    // concreto, Placa de concreto, Pedra irregular.
                    "TIPOPAVIMENTACAO" | "PAVIMENTACAO" => {
                        let p = val_str.to_lowercase();
                        let surface = if p.contains("asfalto") {
                            Some("asphalt")
                        } else if p.contains("paralelep") {
                            Some("sett")
                        } else if p.contains("ladrilho") || p.contains("bloquete") {
                            Some("paving_stones")
                        } else if p.contains("placa de concreto") {
                            Some("concrete:plates")
                        } else if p.contains("pedra irregular") {
                            Some("unhewn_cobblestone")
                        } else {
                            None
                        };
                        if let Some(surface) = surface {
                            tags.entry("surface".to_string())
                                .or_insert_with(|| surface.to_string());
                        }
                        tags.insert(format!("gdf:{}", col.to_lowercase()), val_str);
                    }
                    "MEIOFIO" => {
                        if val_str.eq_ignore_ascii_case("não")
                            || val_str.eq_ignore_ascii_case("nao")
                        {
                            tags.insert("kerb".to_string(), "no".to_string());
                        }
                        tags.insert("gdf:meiofio".to_string(), val_str);
                    }
                    // `CALCADA` (camada real "Passeio e ou Calçadas"): a camada mapeia a
                    // faixa ao longo da via mesmo onde NÃO há calçada construída — só
                    // "Sim" garante que a feição é uma calçada real; "Não" fica sem tag
                    // (área sem calçada, não deve virar `highway=footway` fantasma).
                    // O polígono é o contorno da calçada: `area=yes` faz `highways.rs`
                    // preencher a área em vez de riscar só o contorno.
                    "CALCADA" => {
                        if val_str.eq_ignore_ascii_case("sim") {
                            tags.insert("highway".to_string(), "footway".to_string());
                            tags.insert("footway".to_string(), "sidewalk".to_string());
                            tags.insert("area".to_string(), "yes".to_string());
                        }
                        tags.insert("gdf:calcada".to_string(), val_str);
                    }
                    "TIPO_VIA" | "CLASSE_VIA" | "HIGHWAY" => {
                        // 🚨 RECONEXÃO: ver `providers::classify_highway_from_tipo_via`
                        // — antes, toda via virava `highway=residential` cego.
                        tags.insert(
                            "highway".to_string(),
                            crate::providers::classify_highway_from_tipo_via(&val_str).to_string(),
                        );
                        tags.insert("gdf:tipo_via".to_string(), val_str.clone());
                    }
                    "NATURAL" | "VEGETACAO" | "ARVORE" => {
                        tags.insert("natural".to_string(), val_str.to_lowercase());
                    }
                    _ => {
                        // Mantém atributos crus para expansão futura
                        tags.insert(format!("gdf:{}", col.to_lowercase()), val_str);
                    }
                }
            }
        }

        if let Some(uso) = uso_raw {
            let has_structure = tags.contains_key("building:levels")
                || tags.contains_key("height")
                || tags.contains_key("building");
            let (key, value) = crate::providers::uso_to_tag(&uso, has_structure);
            if !tags.contains_key(key) {
                tags.insert(key.to_string(), value.to_string());
            }
        }

        // Fallback: Se não identificou nada, assume prédio (útil para footprints brutos da Codeplan).
        // 🚨 RECONEXÃO: também respeita `landuse`/`amenity`/`barrier` — sem isso, uma
        // feição real de Estacionamento/Jardim/Cerca (identificada só pelo
        // `_gdf_layer` de base, sem nenhum campo próprio que batesse nos ramos
        // acima) tinha esse fallback cego sobrescrevendo o resultado correto,
        // virando "building=yes" por cima de um estacionamento ou jardim de verdade.
        //
        // Camada curada (`_gdf_layer`) nunca cai aqui: a camada já diz o que a
        // feição é. Sem isso, os 2.317 polígonos de "Passeio e ou Calçadas" do
        // Guará com `calcada=Não`/"A SER PREENCHIDO" (faixa de passeio SEM calçada
        // construída) viravam prédios enfileirados ao longo das ruas. Sem tag
        // primária, a feição simplesmente não é desenhada.
        if !curated_layer
            && !tags.contains_key("building")
            && !tags.contains_key("highway")
            && !tags.contains_key("natural")
            && !tags.contains_key("landuse")
            && !tags.contains_key("amenity")
            && !tags.contains_key("barrier")
        {
            tags.insert("building".to_string(), "yes".to_string());
        }

        tags.shrink_to_fit();
        tags
    }

    /// Processa uma única coordenada GeoJSON `[lon, lat]`
    #[inline(always)]
    fn parse_coord(
        coord: &Value,
        bbox: &LLBBox,
        transformer: &CoordTransformer,
        is_completely_outside: &mut bool,
    ) -> Option<XZPoint> {
        if let Some(arr) = coord.as_array() {
            if arr.len() >= 2 {
                let lon = arr[0].as_f64()?;
                let lat = arr[1].as_f64()?;

                if let Ok(llpoint) = LLPoint::new(lat, lon) {
                    if bbox.contains(&llpoint) {
                        *is_completely_outside = false;
                    }
                    return Some(transformer.transform_point(llpoint));
                }
            }
        }
        None
    }
}

impl DataProvider for GeoJsonProvider {
    fn priority(&self) -> u8 {
        self.priority
    }
    fn describe_sources(&self) -> Vec<String> {
        vec![self.file_path.display().to_string()]
    }
    fn name(&self) -> &str {
        "GDF GeoJSON (Geoportal / OpenData)"
    }

    fn fetch_features(&self, bbox: &LLBBox) -> Result<Vec<Feature>, String> {
        println!(
            "[INFO] 🌐 Carregando e parseando GeoJSON na RAM: {}",
            self.file_path.display()
        );

        let json_data = fs::read_to_string(&self.file_path).map_err(|e| {
            format!(
                "Falha ao ler o arquivo GeoJSON {}: {}",
                self.file_path.display(),
                e
            )
        })?;

        let geojson: Value = serde_json::from_str(&json_data)
            .map_err(|e| format!("JSON malformado em {}: {}", self.file_path.display(), e))?;

        let feature_array = geojson
            .get("features")
            .and_then(|f| f.as_array())
            .ok_or("GeoJSON inválido: objeto principal não contém array 'features'")?;

        // Inicializa o Transformador de Projeção Mestre do Arnis (ECEF / ENU)
        // GeoJSON nativamente usa EPSG:4326, então não precisamos do proj-sys aqui, só alinhar para a BBox XZ.
        let (transformer, _) = CoordTransformer::llbbox_to_xzbbox(bbox, self.scale_h)
            .map_err(|e| format!("Falha ao inicializar o transformador de coordenadas: {}", e))?;

        let mut features = Vec::with_capacity(feature_array.len());
        let mut next_id = 3_000_000_000; // Offset dedicado para GeoJSON para evitar colisão (Shapefile=1BI, WFS=2BI)

        for feat in feature_array {
            let properties = feat.get("properties").unwrap_or(&Value::Null);
            let geometry_json = feat.get("geometry");

            if geometry_json.is_none() || geometry_json.unwrap().is_null() {
                continue;
            }

            let geom_obj = geometry_json.unwrap();

            // 🚨 CORREÇÃO CRÍTICA: Extração pura de valor JSON para str sem tipagem forçada em inferência de closure.
            let geom_type = geom_obj.get("type").and_then(|t| t.as_str()).unwrap_or("");

            let coords = geom_obj.get("coordinates").unwrap_or(&Value::Null);

            let tags = Self::translate_attributes(properties);

            let semantic_group = self
                .semantic_override
                .unwrap_or_else(|| crate::providers::semantic_group_from_tags(&tags));

            let mut is_completely_outside = true;

            let geometry = match geom_type {
                "Point" => {
                    if let Some(pt) =
                        Self::parse_coord(coords, bbox, &transformer, &mut is_completely_outside)
                    {
                        GeometryType::Point(pt)
                    } else {
                        continue;
                    }
                }
                "LineString" => {
                    if let Some(arr) = coords.as_array() {
                        let mut line = Vec::with_capacity(arr.len());
                        for c in arr {
                            if let Some(pt) =
                                Self::parse_coord(c, bbox, &transformer, &mut is_completely_outside)
                            {
                                line.push(pt);
                            }
                        }
                        if line.len() < 2 {
                            continue;
                        }
                        GeometryType::LineString(line)
                    } else {
                        continue;
                    }
                }
                // Polígonos preservam TODOS os anéis: o 1º de cada polígono é o
                // externo, os demais são furos. Antes só o anel externo do 1º
                // polígono era lido, e no Guará 483 calçadas, 1.170 edificações
                // (pátio interno), 85 estacionamentos, 276 jardins e 60 manchas
                // de mata tinham os furos preenchidos — a rede de calçadas em
                // volta de um miolo de quadra virava uma praça de andesito do
                // tamanho da quadra (área real 1.971 m²; preenchida, 12.818 m²).
                // Com furo ou mais de um polígono, a feição vira
                // `MultiPolygon { outer, inner }` (uma relação no motor).
                "Polygon" | "MultiPolygon" => {
                    let polygons: Vec<&Vec<Value>> = if geom_type == "Polygon" {
                        coords.as_array().into_iter().collect()
                    } else {
                        coords
                            .as_array()
                            .map(|ps| ps.iter().filter_map(|p| p.as_array()).collect())
                            .unwrap_or_default()
                    };
                    let mut outer_rings: Vec<Vec<XZPoint>> = Vec::new();
                    let mut inner_rings: Vec<Vec<XZPoint>> = Vec::new();
                    for rings in polygons {
                        for (i, ring) in rings.iter().filter_map(|r| r.as_array()).enumerate() {
                            let mut pts = Vec::with_capacity(ring.len());
                            for c in ring {
                                if let Some(pt) = Self::parse_coord(
                                    c,
                                    bbox,
                                    &transformer,
                                    &mut is_completely_outside,
                                ) {
                                    pts.push(pt);
                                }
                            }
                            // Garante fechamento do anel
                            if pts.len() > 2 && pts.first() != pts.last() {
                                let first = pts[0];
                                pts.push(first);
                            }
                            if pts.len() < 4 {
                                continue;
                            }
                            if i == 0 {
                                outer_rings.push(pts);
                            } else {
                                inner_rings.push(pts);
                            }
                        }
                    }
                    if outer_rings.is_empty() {
                        continue;
                    }
                    if outer_rings.len() == 1 && inner_rings.is_empty() {
                        GeometryType::Polygon(outer_rings.remove(0))
                    } else {
                        GeometryType::MultiPolygon {
                            outer: outer_rings,
                            inner: inner_rings,
                        }
                    }
                }
                _ => continue, // FeatureCollection ou GeometryCollection aninhadas são ignoradas
            };

            // Early-Z Culling Geográfico: Não importa a feature na malha se ela estiver no Rio de Janeiro
            if is_completely_outside {
                continue;
            }

            let feature = Feature::new(
                next_id,
                semantic_group,
                tags,
                geometry,
                "GDF_GeoJSON".to_string(),
                self.priority,
            );

            features.push(feature);
            next_id += 1;
        }

        features.shrink_to_fit();
        println!(
            "[INFO] ✅ GeoJSON processado com sucesso: {} geometrias extraídas.",
            features.len()
        );
        Ok(features)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;

    /// Faixa de passeio sem calçada construída não é prédio (eram 2.317 no Guará).
    #[test]
    fn sidewalk_strip_without_sidewalk_is_not_a_building() {
        for calcada in ["Não", "A SER PREENCHIDO"] {
            let tags = GeoJsonProvider::translate_attributes(&json!({
                "_gdf_layer": "calcadas", "calcada": calcada, "pavimentacao": "Não aplicável"
            }));
            assert!(
                !tags.contains_key("building"),
                "calcada={calcada}: {tags:?}"
            );
            assert!(!tags.contains_key("highway"));
        }
    }

    #[test]
    fn built_sidewalk_is_a_filled_area_with_its_paving() {
        let tags = GeoJsonProvider::translate_attributes(&json!({
            "_gdf_layer": "calcadas", "calcada": "Sim", "pavimentacao": "Placa de concreto"
        }));
        assert_eq!(tags.get("highway").unwrap(), "footway");
        assert_eq!(tags.get("area").unwrap(), "yes");
        assert_eq!(tags.get("surface").unwrap(), "concrete:plates");
    }

    /// Furos e partes de polígono sobrevivem à leitura: a rede de calçadas em
    /// volta de um miolo de quadra (anel externo + furo) e um jardim em duas
    /// partes chegam como `MultiPolygon` completo; um anel simples segue
    /// `Polygon`.
    #[test]
    fn polygon_holes_and_parts_are_preserved() {
        let ring = |w: f64, s: f64, e: f64, n: f64| json!([[w, s], [e, s], [e, n], [w, n], [w, s]]);
        let fc = json!({"type": "FeatureCollection", "features": [
            {"type": "Feature", "properties": {"_gdf_layer": "calcadas", "calcada": "Sim"},
             "geometry": {"type": "Polygon", "coordinates": [
                ring(-47.9800, -15.8200, -47.9780, -15.8180),
                ring(-47.9795, -15.8195, -47.9785, -15.8185)]}},
            {"type": "Feature", "properties": {"_gdf_layer": "jardins"},
             "geometry": {"type": "MultiPolygon", "coordinates": [
                [ring(-47.9800, -15.8170, -47.9795, -15.8165)],
                [ring(-47.9790, -15.8170, -47.9785, -15.8165)]]}},
            {"type": "Feature", "properties": {"_gdf_layer": "edificacao"},
             "geometry": {"type": "Polygon", "coordinates": [
                ring(-47.9770, -15.8170, -47.9768, -15.8168)]}}
        ]});
        let path = std::env::temp_dir().join(format!("gj_holes_{}.geojson", std::process::id()));
        std::fs::write(&path, fc.to_string()).unwrap();
        let provider = GeoJsonProvider::new(path.clone(), 1.33, 5, None);
        let bbox = LLBBox::new(-15.8210, -47.9810, -15.8150, -47.9760).unwrap();
        let features = provider.fetch_features(&bbox).unwrap();
        let _ = std::fs::remove_file(&path);
        assert_eq!(features.len(), 3);
        let kinds: Vec<(usize, usize)> = features
            .iter()
            .map(|f| match &f.geometry {
                GeometryType::MultiPolygon { outer, inner } => (outer.len(), inner.len()),
                GeometryType::Polygon(_) => (1, 0),
                _ => (0, 0),
            })
            .collect();
        assert!(kinds.contains(&(1, 1)), "calçada com furo: {kinds:?}");
        assert!(kinds.contains(&(2, 0)), "jardim em duas partes: {kinds:?}");
        assert!(kinds.contains(&(1, 0)), "prédio simples: {kinds:?}");
    }

    /// A camada de edificações continua gerando prédio mesmo sem pavimentos.
    #[test]
    fn building_layer_without_levels_is_still_a_building() {
        let tags = GeoJsonProvider::translate_attributes(&json!({
            "_gdf_layer": "edificacao", "ed_situacao": "DESCONHECIDO"
        }));
        assert_eq!(tags.get("building").unwrap(), "yes");
    }

    /// Sem `_gdf_layer` (footprint bruto da Codeplan), o fallback de prédio vale.
    #[test]
    fn uncurated_footprint_keeps_the_building_fallback() {
        let tags = GeoJsonProvider::translate_attributes(&json!({ "objectid": 7 }));
        assert_eq!(tags.get("building").unwrap(), "yes");
    }

    #[test]
    fn road_axis_carries_lanes_surface_kerb_and_carriageways() {
        let tags = GeoJsonProvider::translate_attributes(&json!({
            "_gdf_layer": "arruamento", "nome": "RUA 11", "nrfaixas": 2, "nrpistas": 2,
            "tipopavimentacao": "Paralelepípedo", "revestimento": "Pavimentado", "meiofio": "Não"
        }));
        assert_eq!(tags.get("lanes").unwrap(), "2");
        assert_eq!(tags.get("gdf:nrfaixas").unwrap(), "2");
        assert_eq!(tags.get("dual_carriageway").unwrap(), "yes");
        assert_eq!(tags.get("surface").unwrap(), "sett");
        assert_eq!(tags.get("kerb").unwrap(), "no");

        // Leito natural vence a pavimentação declarada, qualquer que seja a ordem.
        let terra = GeoJsonProvider::translate_attributes(&json!({
            "_gdf_layer": "arruamento", "nrfaixas": 2, "tipopavimentacao": "Asfalto",
            "revestimento": "Sem revestimento (leito natural)"
        }));
        assert_eq!(terra.get("surface").unwrap(), "ground");
    }
}

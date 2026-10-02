use crate::args::Args;
use crate::block_definitions::*;
use crate::bresenham::bresenham_line;
use crate::coordinate_system::cartesian::XZPoint;
use crate::deterministic_rng::coord_rng;
use crate::element_processing::tree::{Tree, TreeType};
use crate::floodfill_cache::{BuildingFootprintBitmap, FloodFillCache};
use crate::osm_parser::{ProcessedElement, ProcessedWay};
use crate::world_editor::WorldEditor;
use rand::Rng;
use std::collections::{HashMap, HashSet};

/// Type alias for highway connectivity map
pub type HighwayConnectivityMap = HashMap<(i32, i32), Vec<i32>>;

/// Minimum terrain dip (in blocks) below max endpoint elevation to classify a bridge as valley-spanning
const VALLEY_BRIDGE_THRESHOLD: i32 = 5;

// --- OTIMIZAÇÃO: ARRAYS GLOBAIS DE BLOCOS PROTEGIDOS (Impede recriação no Heap em O(n^2)) ---
const PROTECTED_BLOCKS: &[Block] = &[
    WHITE_TERRACOTTA,
    LIGHT_GRAY_TERRACOTTA,
    YELLOW_TERRACOTTA,
    BRICK,
    MUD_BRICKS,
    SMOOTH_QUARTZ,
    WATER,
    GLASS,
    GLASS_PANE,
    OAK_DOOR,
    IRON_DOOR,
    STONE_BRICKS,
    ANDESITE_WALL,
    COBBLESTONE_WALL,
    BRICK_WALL,
    STONE_BRICK_WALL,
    OAK_PLANKS,
    WHITE_CONCRETE,
    POLISHED_BASALT,
    ACACIA_LOG,
    OAK_LOG,
    LEAVES,
    OAK_LEAVES,
    JUNGLE_LEAVES,
    IRON_BLOCK,
    IRON_BARS,
    STONE_STAIRS,
    OAK_STAIRS,
];

const SAFE_FOR_SIDEWALK: &[Block] = &[
    GRASS_BLOCK,
    POLISHED_ANDESITE, // chão urbano do passe de terreno (`city_boundaries`)
    DIRT,
    COARSE_DIRT,
    PODZOL,
    AIR,
    GRAY_CONCRETE,
    BLACK_CONCRETE,
    GRAY_TERRACOTTA,
    TALL_GRASS,
    FERN,
];

// --- SISTEMA DE TIPOLOGIA VIÁRIA DO DF ---
#[derive(PartialEq)]
enum DFRoadType {
    Eixao,                // DF-002 (Pistas separadas por canteiro)
    W3,                   // Comercial (Estacionamentos espinha de peixe)
    L2L4,                 // Residenciais Largas
    Monumental,           // Eixo Monumental (S1/N1)
    ExpressaDF,           // EPIA / EPTG / Estrutural
    Arterial,             // Primary genérica
    Coletora,             // Secondary genérica
    Tesourinha,           // Retornos e motorway_links
    Rotatoria,            // Balões
    ViaSuperquadra,       // Vias locais do Plano Piloto (MUITO verde ao redor)
    ViaComercialSatelite, // TWEAK RP: Avenidas largas de Taguatinga/Ceilândia (Hélio Prates, Comercial)
    ViaGuara,             // Vias de Cidades-Satélites (Casas coladas na rua)
    ViaLocal,             // Fallback residencial
    Ciclovia,             // Ciclovias dedicadas (asfalto vermelho, sem faixa de estacionamento)
    Generic(String),      // Fallback OSM
}

fn detect_df_road(way: &ProcessedWay, base_highway: &str) -> DFRoadType {
    let name = way
        .tags
        .get("name")
        .map(|s: &String| s.to_lowercase())
        .unwrap_or_default();
    let ref_tag = way
        .tags
        .get("ref")
        .map(|s: &String| s.to_uppercase())
        .unwrap_or_default();
    let junction = way
        .tags
        .get("junction")
        .map(|s: &String| s.as_str())
        .unwrap_or("");
    let suburb = way
        .tags
        .get("addr:suburb")
        .map(|s: &String| s.to_lowercase())
        .unwrap_or_default();
    let is_in = way
        .tags
        .get("is_in")
        .map(|s: &String| s.to_lowercase())
        .unwrap_or_default();
    let place = way
        .tags
        .get("place")
        .map(|s: &String| s.to_lowercase())
        .unwrap_or_default();

    // Ciclovia dedicada: checado antes de tudo, nomes não devem sobrepor a tipologia.
    if base_highway == "cycleway" {
        return DFRoadType::Ciclovia;
    }

    if junction == "roundabout" {
        return DFRoadType::Rotatoria;
    }

    if base_highway.contains("link") {
        return DFRoadType::Tesourinha;
    }

    if ref_tag.contains("DF-002") || name.contains("eixo rodoviário") || name.contains("eixão") {
        return DFRoadType::Eixao;
    }

    if name.contains("eixo monumental")
        || name.contains("via s1")
        || name.contains("via n1")
        || name.contains("esplanada")
    {
        return DFRoadType::Monumental;
    }

    if name.contains("w3 sul") || name.contains("w3 norte") {
        return DFRoadType::W3;
    }

    if name.contains("l2") || name.contains("l4") {
        return DFRoadType::L2L4;
    }

    if ref_tag.contains("DF-003")
        || ref_tag.contains("DF-085")
        || ref_tag.contains("DF-095")
        || name.contains("epia")
        || name.contains("eptg")
        || name.contains("estrutural")
    {
        return DFRoadType::ExpressaDF;
    }

    // HEURÍSTICA ESTRUTURAL DE FALHA DO OSM
    if base_highway == "primary" || base_highway == "trunk" {
        return DFRoadType::Arterial;
    }
    if base_highway == "secondary" {
        return DFRoadType::Coletora;
    }

    // HEURÍSTICA DE MORFOLOGIA URBANA (Aprimorada com place=suburb)
    if base_highway == "residential"
        || base_highway == "living_street"
        || base_highway == "tertiary"
    {
        let in_plano_piloto = name.contains("sqs")
            || name.contains("sqn")
            || suburb.contains("asa sul")
            || suburb.contains("asa norte")
            || is_in.contains("plano piloto");
        let in_satelite = name.contains("guará")
            || suburb.contains("guara")
            || place.contains("guará")
            || suburb.contains("ceilândia")
            || suburb.contains("taguatinga")
            || is_in.contains("guará");

        if in_plano_piloto {
            return DFRoadType::ViaSuperquadra;
        } else if in_satelite {
            // Detecção da Nova Tipologia Comercial de Satélite
            if name.contains("comercial")
                || name.contains("hélio prates")
                || name.contains("central")
                || name.contains("samdu")
                || name.contains("sandu")
            {
                return DFRoadType::ViaComercialSatelite;
            }
            return DFRoadType::ViaGuara;
        }
        return DFRoadType::ViaLocal;
    }

    DFRoadType::Generic(base_highway.to_string())
}
// -----------------------------------------

pub fn generate_highways(
    editor: &mut WorldEditor,
    element: &ProcessedElement,
    args: &Args,
    highway_connectivity: &HighwayConnectivityMap,
    flood_fill_cache: &FloodFillCache,
    building_footprints: &BuildingFootprintBitmap,
    deferred: &mut DeferredRoadWork,
) {
    generate_highways_internal(
        editor,
        element,
        args,
        highway_connectivity,
        flood_fill_cache,
        building_footprints,
        deferred,
    );
}

/// Árvore de arborização viária pedida por uma via e plantada só depois que
/// TODAS as vias da região estão no chão (`plant_street_trees`). Plantada na
/// hora, a árvore só via a própria via: numa avenida mapeada como várias pistas
/// paralelas (EPTG, EPIA: principais, marginais, faixa de ônibus), cada pista
/// punha duas fileiras a partir do SEU eixo, que caíam sobre a grama que a
/// pista vizinha — desenhada depois — asfaltava; o tronco era limpo, mas a
/// copa ficava sobre as faixas (Street View da EPTG: "floresta" no meio da
/// via).
pub struct StreetTreeRequest {
    pub x: i32,
    pub z: i32,
    pub tree_type: TreeType,
}

/// Aterro (pedra/terra) sob a rampa de uma via elevada, pedido pela via e
/// construído só depois que TODAS as vias da região estão no chão
/// (`finish_deferred_road_work`): da cota do chão + 1 até `top_y` − 1
/// (absolutas). Construído na hora, o aterro só via as vias já desenhadas; a
/// pista que passa por baixo e é desenhada DEPOIS ficava coberta (rampas da
/// Estrada Parque Guará: 54 pontos de aterro sobre pista).
pub struct EmbankmentRequest {
    pub x: i32,
    pub z: i32,
    pub top_y: i32,
}

/// Obras das vias adiadas até todas as vias da região estarem no chão:
/// arborização (`StreetTreeRequest`) e aterro de rampa (`EmbankmentRequest`).
#[derive(Default)]
pub struct DeferredRoadWork {
    pub trees: Vec<StreetTreeRequest>,
    pub embankments: Vec<EmbankmentRequest>,
}

/// Faixa observada (±blocos) para decidir se uma via local é de terra.
const UNPAVED_BAND_HALF_WIDTH: i32 = 6;
/// Fração mínima de PISO VISÍVEL (solo + pavimento) na faixa. Sob a copa e
/// no gramado da margem a foto não mostra o piso da via; exigir solo sobre a
/// faixa inteira deixava de fora a rua de terra arborizada (Quadra 1 do
/// Park Way: 32% de solo, 1% de pavimento, o resto copa).
const UNPAVED_MIN_VISIBLE: f64 = 0.20;
/// Fração mínima de solo exposto no piso visível.
const UNPAVED_MIN_BARE_SHARE: f64 = 0.85;
/// Fração máxima de pavimento na faixa para a via local ser de terra.
const UNPAVED_MAX_PAVED: f64 = 0.08;

/// Via local SEM pavimento declarado e SEM eixo do arruamento oficial do GDF
/// que, na ortofoto, corre sobre solo exposto: é de terra.
///
/// O arruamento do GDF é o inventário das vias oficiais, pavimentadas e de
/// leito natural. No merge, a via do OSM que corre junto de um eixo dele é
/// fundida a ele e sobrevive com `source=GDF_GeoJSON`; a que chega aqui sem
/// essa fonte não tem eixo oficial. Só a foto não basta: asfalto claro ou
/// empoeirado (com eixo oficial) também sai como "solo" na faixa de uma via.
/// Com os dois critérios, numa amostra de 12 das 86 vias assim no Guará,
/// todas eram de terra na foto: trilha na borda de campo, acesso em lote
/// vago, ruas das chácaras do Park Way, rua de ocupação nova, pátio
/// industrial de chão batido.
fn observed_unpaved_local_road(
    editor: &WorldEditor,
    element: &ProcessedElement,
    highway_type: &str,
) -> bool {
    if !matches!(
        highway_type,
        "residential" | "service" | "unclassified" | "living_street"
    ) || element
        .tags()
        .get("source")
        .is_some_and(|s| s == "GDF_GeoJSON")
    {
        return false;
    }
    let ProcessedElement::Way(way) = element else {
        return false;
    };
    let Some(cover) = editor.get_ground().and_then(|g| g.land_cover()) else {
        return false;
    };
    let pts: Vec<(i32, i32)> = way.nodes.iter().map(|n| (n.x, n.z)).collect();
    cover
        .band_fractions(&pts, UNPAVED_BAND_HALF_WIDTH)
        .is_some_and(|(bare, paved)| {
            let visible = bare + paved;
            visible >= UNPAVED_MIN_VISIBLE
                && bare / visible >= UNPAVED_MIN_BARE_SHARE
                && paved < UNPAVED_MAX_PAVED
        })
}

/// Separa as obras adiadas que caem numa região LATER (`is_later`, ainda não
/// processada), agrupadas por região de destino; o resto fica em `work`.
///
/// Cada elemento é processado na região do seu canto mínimo, e o que ele
/// escreve além dela vira escrita de halo, carregada pela região de destino
/// ANTES das vias dela. Uma ponte ancorada numa região anterior aterrava
/// colunas desta sem enxergar a pista que ela ainda ia desenhar (rampas da
/// Estrada Parque Guará: aterro sobre a via de baixo, longe de qualquer
/// borda — basta a ponte cruzar uma). Levada à região de destino, a obra é
/// feita lá, depois das vias dela.
pub fn split_by_region(
    work: &mut DeferredRoadWork,
    rx: i32,
    rz: i32,
    is_later: impl Fn((i32, i32)) -> bool,
) -> HashMap<(i32, i32), DeferredRoadWork> {
    let region_of = |x: i32, z: i32| (x >> 9, z >> 9);
    let mut out: HashMap<(i32, i32), DeferredRoadWork> = HashMap::new();
    let goes = |r: (i32, i32)| r != (rx, rz) && is_later(r);
    let (keep, carry): (Vec<_>, Vec<_>) = work
        .trees
        .drain(..)
        .partition(|t| !goes(region_of(t.x, t.z)));
    work.trees = keep;
    for t in carry {
        out.entry(region_of(t.x, t.z)).or_default().trees.push(t);
    }
    let (keep, carry): (Vec<_>, Vec<_>) = work
        .embankments
        .drain(..)
        .partition(|e| !goes(region_of(e.x, e.z)));
    work.embankments = keep;
    for e in carry {
        out.entry(region_of(e.x, e.z))
            .or_default()
            .embankments
            .push(e);
    }
    out
}

/// Executa as obras adiadas contra o chão final: primeiro os aterros, pulando
/// colunas que viraram leito de qualquer via e só preenchendo espaço vazio;
/// depois as árvores (`plant_street_trees`).
pub fn finish_deferred_road_work(
    editor: &mut WorldEditor,
    work: &mut DeferredRoadWork,
    building_footprints: &BuildingFootprintBitmap,
) {
    for e in work.embankments.drain(..) {
        if editor.is_carriageway_surface(e.x, e.z) {
            continue;
        }
        let ground_y = editor.get_ground_level(e.x, e.z);
        for fill_y in (ground_y + 1)..e.top_y {
            let fill_block = if fill_y % 2 == 0 { STONE } else { COARSE_DIRT };
            editor.set_block_if_absent_absolute(fill_block, e.x, fill_y, e.z);
        }
    }
    plant_street_trees(editor, &mut work.trees, building_footprints);
}

/// Distância mínima (blocos) do tronco de uma árvore viária ao leito de
/// qualquer pista. 1 = o tronco não encosta no asfalto; a copa ainda sombreia
/// a vaga junto à guia, como nas superquadras.
const STREET_TREE_KERB_CLEARANCE: i32 = 1;

/// Distância mínima (blocos) entre troncos de árvores viárias. Cada pista
/// planta uma fileira de cada lado a partir do SEU eixo; num canteiro entre
/// duas pistas, as duas fileiras caíam a poucos blocos uma da outra e viravam
/// um paredão (EPTG). A fileira ao longo da via (a cada 7 blocos) não é
/// afetada.
const STREET_TREE_MIN_SPACING: i32 = 6;

/// Planta as árvores pedidas pelas vias da região (ver `StreetTreeRequest`),
/// agora contra o chão final: semente só em solo natural (`Tree`), fora do
/// leito de todas as pistas, inclusive das desenhadas depois da via que pediu,
/// e a `STREET_TREE_MIN_SPACING` de outra árvore viária já plantada.
pub fn plant_street_trees(
    editor: &mut WorldEditor,
    requests: &mut Vec<StreetTreeRequest>,
    building_footprints: &BuildingFootprintBitmap,
) {
    let cell = |v: i32| v.div_euclid(STREET_TREE_MIN_SPACING);
    let mut planted: HashMap<(i32, i32), Vec<(i32, i32)>> = HashMap::new();
    for request in requests.drain(..) {
        let (x, z) = (request.x, request.z);
        let (cx, cz) = (cell(x), cell(z));
        let crowded = (cx - 1..=cx + 1).any(|gx| {
            (cz - 1..=cz + 1).any(|gz| {
                planted.get(&(gx, gz)).is_some_and(|trunks| {
                    trunks.iter().any(|&(px, pz)| {
                        let (dx, dz) = (px - x, pz - z);
                        dx * dx + dz * dz < STREET_TREE_MIN_SPACING * STREET_TREE_MIN_SPACING
                    })
                })
            })
        });
        if crowded {
            continue;
        }
        let on_carriageway = (-STREET_TREE_KERB_CLEARANCE..=STREET_TREE_KERB_CLEARANCE).any(|dx| {
            (-STREET_TREE_KERB_CLEARANCE..=STREET_TREE_KERB_CLEARANCE)
                .any(|dz| editor.is_carriageway_surface(x + dx, z + dz))
        });
        if on_carriageway {
            continue;
        }
        // Árvore de rua é heurística (`plant_street_trees` da via): com
        // ortofoto, só onde ela mostra copa (`land_cover::allows_heuristic_tree`).
        if !crate::land_cover::allows_heuristic_tree(
            editor.get_ground().and_then(|g| g.land_cover()),
            x,
            z,
        ) {
            continue;
        }
        let ground_y = editor.get_ground_level(x, z);
        Tree::create_of_type(
            editor,
            (x, ground_y + 1, z),
            request.tree_type,
            Some(building_footprints),
        );
        planted.entry((cx, cz)).or_default().push((x, z));
    }
}

/// Meia-largura de pista (blocos) a partir de `lanes` — a MESMA fórmula do
/// tabuleiro de pontes (`bridges.rs`: cada faixa de 3,6 m ≈ 2,7 blocos na
/// escala 1,33, mais acostamento), para uma via e a sua ponte terem a mesma
/// largura. Sem clamp aqui: cada consumidor aplica o seu.
pub fn lanes_to_half_width(lanes: f64) -> f64 {
    lanes * 1.35 + 2.8
}

/// Largura (m) de uma faixa de rua urbana.
const URBAN_LANE_M: f64 = 3.5;

/// Meia-largura de pista (blocos) de RUA URBANA a partir de `lanes`: só as
/// faixas (`URBAN_LANE_M`), sem o acostamento de `lanes_to_half_width`. Pista
/// de `2r + 1` blocos: 1 faixa → 5, 2 → 9, 3 → 13, 4 → 19. O eixo de
/// arruamento do GDF traz `nrfaixas = 2` em 216 dos 327 km do Guará (a rua de
/// conjunto, uma faixa por sentido); pela fórmula das pontes ela saía com 13
/// blocos (~9,8 m) de asfalto, e asfalto + meio-fio + passeio passavam do
/// corredor entre as frentes dos lotes (mediana 15,9 m; p25 13,0 m): o passeio
/// caía atrás do portão, dentro da garagem (SRIA II QE 17).
pub fn urban_lanes_to_half_width(lanes: f64) -> i32 {
    ((lanes * URBAN_LANE_M * 1.33 - 1.0) / 2.0).round() as i32
}

/// Tag do perfil do leito (`geojson_provider::road_profile`): amostras
/// `t,esquerda,direita` separadas por `;` — a fração do comprimento da via e
/// a distância (m) do eixo à borda do leito de cada lado.
pub const ROAD_PROFILE_TAG: &str = "pincelism:perfil_leito";

/// Perfil do leito ao longo da via: a largura não precisa ser única.
struct RoadProfile(Vec<(f64, f64, f64)>);

impl RoadProfile {
    fn parse(tag: &str) -> Option<Self> {
        let mut pts: Vec<(f64, f64, f64)> = tag
            .split(';')
            .filter_map(|s| {
                let mut it = s.split(',').map(|v| v.trim().parse::<f64>().ok());
                Some((it.next()??, it.next()??, it.next()??))
            })
            .collect();
        pts.sort_by(|a, b| a.0.total_cmp(&b.0));
        (!pts.is_empty()).then_some(Self(pts))
    }

    /// Distâncias (m) do eixo à borda de cada lado em `t`, por interpolação
    /// linear entre as amostras (constante antes da primeira e depois da
    /// última).
    fn at(&self, t: f64) -> (f64, f64) {
        let p = &self.0;
        if t <= p[0].0 {
            return (p[0].1, p[0].2);
        }
        for w in p.windows(2) {
            let (a, b) = (w[0], w[1]);
            if t <= b.0 {
                let f = if b.0 > a.0 {
                    (t - a.0) / (b.0 - a.0)
                } else {
                    0.0
                };
                return (a.1 + (b.1 - a.1) * f, a.2 + (b.2 - a.2) * f);
            }
        }
        let last = p[p.len() - 1];
        (last.1, last.2)
    }
}

/// Meia-largura (blocos) de UM lado do leito a partir da distância (m) do
/// eixo à borda: as duas metades somam `w × 1,33` blocos, como a largura
/// única (`2r + 1`).
fn side_half_blocks(m: f64) -> i32 {
    ((m * 1.33 - 0.5).round() as i32).clamp(1, 14)
}

/// Abrigo de ponto de ônibus (padrão DF: dois pilares, cobertura de laje,
/// painel de vidro e banco) — usado por `highway=bus_stop` e por nós
/// `public_transport=platform` de ônibus.
pub fn generate_bus_shelter(editor: &mut WorldEditor, x: i32, z: i32) {
    let ground_y = editor.get_ground_level(x, z);
    for dy in 1i32..=3i32 {
        editor.set_block_absolute(IRON_BARS, x, ground_y + dy, z, None, None);
        editor.set_block_absolute(IRON_BARS, x + 2, ground_y + dy, z, None, None);
    }
    for dx in 0i32..=2i32 {
        editor.set_block_absolute(SMOOTH_STONE_SLAB, x + dx, ground_y + 4, z, None, None);
        if dx == 1 {
            editor.set_block_absolute(GRAY_STAINED_GLASS, x + dx, ground_y + 3, z, None, None);
            editor.set_block_absolute(GRAY_STAINED_GLASS, x + dx, ground_y + 2, z, None, None);
        }
        // Banco
        editor.set_block_if_absent_absolute(SMOOTH_STONE_SLAB, x + dx, ground_y + 1, z + 1);
    }
}

pub fn build_highway_connectivity_map(elements: &[ProcessedElement]) -> HighwayConnectivityMap {
    let mut connectivity_map: HashMap<(i32, i32), Vec<i32>> = HashMap::new();

    for element in elements {
        if let ProcessedElement::Way(way) = element {
            if way.tags.contains_key("highway") {
                let layer_value = way
                    .tags
                    .get("layer")
                    .and_then(|layer: &String| layer.parse::<i32>().ok())
                    .unwrap_or(0);

                let layer_value = if layer_value < 0 { 0 } else { layer_value };

                if !way.nodes.is_empty() {
                    let start_node = &way.nodes[0];
                    let end_node = &way.nodes[way.nodes.len() - 1];

                    let start_coord = (start_node.x, start_node.z);
                    let end_coord = (end_node.x, end_node.z);

                    connectivity_map
                        .entry(start_coord)
                        .or_default()
                        .push(layer_value);
                    connectivity_map
                        .entry(end_coord)
                        .or_default()
                        .push(layer_value);
                }
            }
        }
    }

    connectivity_map
}

fn generate_highways_internal(
    editor: &mut WorldEditor,
    element: &ProcessedElement,
    args: &Args,
    highway_connectivity: &HashMap<(i32, i32), Vec<i32>>,
    flood_fill_cache: &FloodFillCache,
    building_footprints: &BuildingFootprintBitmap,
    deferred: &mut DeferredRoadWork,
) {
    if let Some(highway_type) = element.tags().get("highway") {
        if highway_type == "street_lamp" {
            if let ProcessedElement::Node(first_node) = element {
                let x: i32 = first_node.x;
                let z: i32 = first_node.z;
                let ground_y = editor.get_ground_level(x, z);
                crate::element_processing::amenities::place_neoenergia_pole(editor, x, ground_y, z);
            }
        } else if highway_type == "crossing" {
            if let Some(crossing_type) = element.tags().get("crossing") {
                if crossing_type == "traffic_signals" {
                    if let ProcessedElement::Node(node) = element {
                        let x: i32 = node.x;
                        let z: i32 = node.z;
                        let ground_y = editor.get_ground_level(x, z);

                        for dy in 1i32..=4i32 {
                            editor.set_block_absolute(
                                ANDESITE_WALL,
                                x,
                                ground_y + dy,
                                z,
                                None,
                                None,
                            );
                        }

                        editor.set_block_absolute(GREEN_WOOL, x, ground_y + 5, z, None, None);
                        editor.set_block_absolute(YELLOW_WOOL, x, ground_y + 6, z, None, None);
                        editor.set_block_absolute(RED_WOOL, x, ground_y + 7, z, None, None);
                    }
                }
            }
        } else if highway_type == "bus_stop" {
            if let ProcessedElement::Node(node) = element {
                generate_bus_shelter(editor, node.x, node.z);
            }
        } else if element
            .tags()
            .get("area")
            .is_some_and(|v: &String| v.as_str() == "yes")
        {
            // Via ou relação (área com furos: a rede de calçadas de uma quadra
            // do GDF é UM polígono cujos furos são os miolos da quadra).
            if matches!(element, ProcessedElement::Node(_)) {
                return;
            }

            // Calçada mapeada como área (`footway=sidewalk`, ex.: camada "Passeio e
            // ou Calçadas" do GDF) usa o mesmo andesito do passeio que as vias
            // desenham ao lado da guia; o cinza padrão é o do leito e fazia a
            // calçada se confundir com a pista.
            let is_sidewalk = element
                .tags()
                .get("footway")
                .is_some_and(|v: &String| v == "sidewalk");
            let default_block = if is_sidewalk {
                POLISHED_ANDESITE
            } else {
                GRAY_CONCRETE
            };
            let mut surface_block: Block = default_block;

            if let Some(surface) = element.tags().get("surface") {
                surface_block = match surface.as_str() {
                    "paving_stones" | "sett" => STONE_BRICKS,
                    "bricks" => BRICK,
                    "wood" => OAK_PLANKS,
                    "asphalt" => BLACK_CONCRETE,
                    "gravel" | "fine_gravel" => GRAVEL,
                    "grass" => GRASS_BLOCK,
                    "dirt" | "ground" | "earth" => DIRT,
                    "sand" => SAND,
                    // Placa de concreto (a calçada típica do DF) = mesmo cinza-claro
                    // do leito de concreto das vias lineares.
                    "concrete" | "concrete:plates" | "concrete:lanes" => LIGHT_GRAY_CONCRETE,
                    _ => default_block,
                };
            }

            let filled_area: Vec<(i32, i32)> =
                flood_fill_cache.get_or_compute_element(element, args.timeout.as_ref());

            for (x, z) in filled_area {
                let ground_y = editor.get_ground_level(x, z);
                editor.set_block_absolute(surface_block, x, ground_y, z, None, None);
            }
        } else {
            let ProcessedElement::Way(way) = element else {
                return;
            };

            let df_road_type = detect_df_road(way, highway_type);

            // 🚨 Faixas de pedestre (zebra): nós compartilhados com a via que carregam
            // highway=crossing (exceto crossing=unmarked) viram travessias pintadas.
            let crossing_points: HashSet<(i32, i32)> = way
                .nodes
                .iter()
                .filter(|n| {
                    n.tags.get("highway").map(|s: &String| s.as_str()) == Some("crossing")
                        && n.tags.get("crossing").map(|s: &String| s.as_str()) != Some("unmarked")
                })
                .map(|n| (n.x, n.z))
                .collect();

            let mut previous_node: Option<(i32, i32)> = None;
            let mut block_type: Block;
            let mut block_range: i32;
            let mut grass_buffer: i32;
            let mut parking_lane: bool = false;
            let mut add_stripe = false;
            let mut add_outline = false;

            let mut physical_median_radius: i32 = 0;
            let mut is_detached_sidewalk = false;
            let mut plant_street_trees = false;

            let scale_factor = args.scale;

            let is_indoor = element
                .tags()
                .get("indoor")
                .is_some_and(|v: &String| v.as_str() == "yes");
            let is_bridge = !is_indoor
                && element
                    .tags()
                    .get("bridge")
                    .is_some_and(|v: &String| v.as_str() != "no");

            let mut layer_value = element
                .tags()
                .get("layer")
                .and_then(|layer: &String| layer.parse::<i32>().ok())
                .unwrap_or(0);

            if layer_value < 0 || is_indoor {
                layer_value = 0;
            }

            if let Some(level) = element.tags().get("level") {
                if level.parse::<i32>().unwrap_or(0) < 0 {
                    return;
                }
            }

            // --- TIPOLOGIA VIÁRIA DF + REALISMO DE PAVIMENTO ---
            //
            // 🚨 CORREÇÃO DE QUALIDADE: todas as vias LOCAIS (residential/tertiary/
            // service/unclassified — a imensa maioria das ruas do Guará) eram pintadas
            // de GRAY_CONCRETE, o MESMO bloco das calçadas, sem guia nem faixa, e sem
            // passeio (a zona de calçada só existia se `grass_buffer > 0`, que era 0
            // nas vias locais). Na prática a rua sumia dentro do passeio — "as vias
            // não estão gerando". As ruas do DF são asfaltadas: toda via de veículo
            // recebe asfalto, guia (meio-fio), passeio de 2-3 blocos, sinalização
            // horizontal brasileira (amarelo separa sentidos opostos, branco separa
            // faixas do mesmo sentido) e iluminação pública; largura vem de
            // `width`/`lanes` quando o OSM traz.
            let is_oneway = element
                .tags()
                .get("oneway")
                .is_some_and(|v: &String| v == "yes" || v == "-1");
            let service_kind = element
                .tags()
                .get("service")
                .map(|s: &String| s.as_str())
                .unwrap_or("");
            let lanes_tag = element
                .tags()
                .get("lanes")
                .and_then(|l: &String| l.parse::<f64>().ok())
                .filter(|l| *l >= 1.0 && *l <= 12.0);
            let width_tag = element.tags().get("width").and_then(|w: &String| {
                w.trim()
                    .trim_end_matches('m')
                    .trim()
                    .replace(',', ".")
                    .parse::<f64>()
                    .ok()
            });
            // Blocos de passeio além da guia (meio-fio)
            let mut sidewalk_width: i32 = 2;
            let mut street_lamps = false;
            let mut outline_block = WHITE_CONCRETE;
            // Faixa central: amarela em mão dupla (norma brasileira), branca como
            // divisória de faixas no mesmo sentido.
            let mut stripe_block = YELLOW_CONCRETE;
            let mut continuous_center = false;
            let mut lane_divider_offset: Option<i32> = None;
            let mut is_motor_road = true;

            match df_road_type {
                DFRoadType::Eixao => {
                    block_type = BLACK_CONCRETE;
                    block_range = 18; // 3 pistas por sentido
                    add_stripe = true;
                    grass_buffer = 8;
                    physical_median_radius = 6; // Canteiro Largo do Eixão
                    is_detached_sidewalk = true;
                    plant_street_trees = true;
                    street_lamps = true;
                }
                DFRoadType::Monumental => {
                    block_type = BLACK_CONCRETE;
                    block_range = 26;
                    add_stripe = true;
                    grass_buffer = 12;
                    physical_median_radius = 10; // Gramadão Central da Esplanada
                    is_detached_sidewalk = true;
                    plant_street_trees = true;
                    street_lamps = true;
                }
                DFRoadType::ExpressaDF => {
                    block_type = BLACK_CONCRETE;
                    block_range = 12;
                    add_stripe = true;
                    add_outline = true;
                    grass_buffer = 5;
                    physical_median_radius = 1; // Barreira New Jersey (Mureta)
                    plant_street_trees = true;
                    street_lamps = true;
                }
                DFRoadType::L2L4 | DFRoadType::Arterial => {
                    block_type = BLACK_CONCRETE;
                    block_range = 9;
                    add_stripe = true;
                    add_outline = true;
                    grass_buffer = 5;
                    physical_median_radius = 1;
                    is_detached_sidewalk = true;
                    plant_street_trees = true;
                    street_lamps = true;
                }
                DFRoadType::W3 => {
                    block_type = BLACK_CONCRETE;
                    block_range = 8;
                    parking_lane = true;
                    add_stripe = true;
                    continuous_center = true;
                    grass_buffer = 3;
                    street_lamps = true;
                }
                DFRoadType::ViaComercialSatelite => {
                    block_type = BLACK_CONCRETE;
                    block_range = 7;
                    parking_lane = true;
                    add_stripe = true;
                    continuous_center = true;
                    grass_buffer = 4;
                    sidewalk_width = 3;
                    is_detached_sidewalk = false;
                    street_lamps = true;
                }
                DFRoadType::Coletora => {
                    block_type = BLACK_CONCRETE;
                    block_range = 6;
                    add_stripe = true;
                    add_outline = true;
                    grass_buffer = 3;
                    street_lamps = true;
                }
                DFRoadType::Tesourinha => {
                    block_type = BLACK_CONCRETE;
                    block_range = 4;
                    add_stripe = false;
                    grass_buffer = 2;
                    sidewalk_width = 1;
                    add_outline = true;
                }
                DFRoadType::Rotatoria => {
                    block_type = BLACK_CONCRETE;
                    block_range = 6;
                    add_stripe = false; // rotatória é mão única: sem eixo amarelo
                    grass_buffer = 2;
                    add_outline = true;
                }
                DFRoadType::ViaSuperquadra => {
                    block_type = BLACK_CONCRETE;
                    block_range = 4;
                    parking_lane = true;
                    grass_buffer = 5;
                    is_detached_sidewalk = true;
                    plant_street_trees = true; // A marca registrada da superquadra: dossel denso
                    street_lamps = true;
                }
                DFRoadType::ViaGuara | DFRoadType::ViaLocal => {
                    // Rua local de cidade-satélite: asfalto de 2 faixas (~7 m → 9
                    // blocos), meio-fio e passeio de 2 blocos de cada lado, poste a
                    // cada ~25 m. Eixo amarelo e demarcação de vaga só na coletora
                    // (`tertiary`): a rua de conjunto (`residential`/`living_street`)
                    // do Guará não tem pintura — no Street View da QE 20 o carro
                    // estaciona na guia sem vaga marcada —, e as linhas de vaga a
                    // cada 7 blocos, dos dois lados, liam como faixa de pedestre.
                    let collector = highway_type == "tertiary";
                    block_type = BLACK_CONCRETE;
                    block_range = 4;
                    parking_lane = collector;
                    add_stripe = collector;
                    grass_buffer = 3;
                    sidewalk_width = 2;
                    is_detached_sidewalk = false;
                    street_lamps = true;
                }
                DFRoadType::Ciclovia => {
                    // Asfalto avermelhado característico das ciclovias do DF: estreita,
                    // sem vaga de carro, com uma pequena faixa verde separando da calçada.
                    block_type = RED_CONCRETE;
                    block_range = 2;
                    parking_lane = false;
                    add_stripe = false;
                    add_outline = true;
                    grass_buffer = 1;
                    sidewalk_width = 0;
                    is_motor_road = false;
                }
                DFRoadType::Generic(ref t) => match t.as_str() {
                    "footway" | "pedestrian" => {
                        block_type = POLISHED_ANDESITE;
                        block_range = 1;
                        grass_buffer = 0;
                        is_motor_road = false;
                    }
                    "path" => {
                        block_type = COARSE_DIRT;
                        block_range = 1;
                        grass_buffer = 0;
                        is_motor_road = false;
                    }
                    "track" => {
                        block_type = DIRT_PATH;
                        block_range = 1;
                        grass_buffer = 0;
                        is_motor_road = false;
                    }
                    "escape" => {
                        block_type = SAND;
                        block_range = 1;
                        grass_buffer = 0;
                        is_motor_road = false;
                    }
                    "steps" => {
                        block_type = STONE_STAIRS;
                        block_range = 1;
                        grass_buffer = 0;
                        is_motor_road = false;
                    }
                    // Corredores internos de prédios (indoor): não são pavimento externo.
                    "corridor" => return,
                    "service" => match service_kind {
                        // Corredor de estacionamento / acesso a garagem: asfalto
                        // estreito, sem faixa, sem guia (o lote já tem a sua).
                        "parking_aisle" | "drive-through" => {
                            block_type = BLACK_CONCRETE;
                            block_range = 2;
                            grass_buffer = 0;
                            sidewalk_width = 0;
                        }
                        "driveway" => {
                            block_type = LIGHT_GRAY_CONCRETE;
                            block_range = 1;
                            grass_buffer = 0;
                            sidewalk_width = 0;
                        }
                        _ => {
                            block_type = BLACK_CONCRETE;
                            block_range = 3;
                            grass_buffer = 2;
                            sidewalk_width = 1;
                        }
                    },
                    "motorway" => {
                        block_type = BLACK_CONCRETE;
                        block_range = 10;
                        add_stripe = true;
                        add_outline = true;
                        grass_buffer = 4;
                        physical_median_radius = 1;
                        street_lamps = true;
                    }
                    _ => {
                        // unclassified / living_street fora das satélites / desconhecidas
                        block_type = BLACK_CONCRETE;
                        block_range = 4;
                        add_stripe = true;
                        grass_buffer = 3;
                        sidewalk_width = 2;
                        street_lamps = true;
                    }
                },
            }

            // Guia (meio-fio) elevada junto ao asfalto; `kerb=no` (OSM, ou
            // `meiofio=Não` do eixo de arruamento do GDF) deixa a borda rente.
            let mut has_raised_kerb = true;

            if is_motor_road {
                // Largura real do OSM (`width` em metros ou `lanes` × 3,3 m), quando
                // existe, vale mais que o padrão da tipologia.
                let mut width_from_data = true;
                if let Some(w) = width_tag.filter(|w| *w >= 2.5 && *w <= 40.0) {
                    // Pista de `2r + 1` blocos ≈ `w` × 1,33 (antes `w × 1,33 / 2`
                    // arredondado dava um bloco a mais).
                    block_range = ((w * 1.33 - 1.0) / 2.0).round().clamp(1.0, 14.0) as i32;
                } else if let Some(lanes) = lanes_tag {
                    // Rua urbana (meio-fio e passeio): só as faixas. Rodovia e
                    // via expressa: faixas + acostamento, como a ponte.
                    let urban_street = matches!(
                        df_road_type,
                        DFRoadType::ViaGuara
                            | DFRoadType::ViaLocal
                            | DFRoadType::ViaComercialSatelite
                            | DFRoadType::Coletora
                            | DFRoadType::ViaSuperquadra
                    );
                    block_range = if urban_street {
                        urban_lanes_to_half_width(lanes).clamp(2, 14)
                    } else {
                        lanes_to_half_width(lanes).round().clamp(2.0, 14.0) as i32
                    };
                } else {
                    width_from_data = false;
                }

                // CANTEIRO × SENTIDO. Avenidas duplicadas do DF (EPTG, EPIA, Eixão,
                // L2, marginais) estão no OSM como DUAS vias `oneway=yes`, uma por
                // pista: o canteiro real é o vão entre elas. Pintar o canteiro da
                // tipologia (ou a mureta New Jersey da expressa) dentro de cada via
                // de mão única punha grama/mureta no meio da pista. Pela mesma razão
                // a pista de mão única de uma tipologia com canteiro não ganha
                // passeio: não se sabe de que lado fica o canteiro, e o passeio de
                // um dos lados cairia dentro dele.
                let divided_typology = physical_median_radius > 0;
                let dual_carriageway = element
                    .tags()
                    .get("dual_carriageway")
                    .is_some_and(|v: &String| v == "yes");
                if is_oneway {
                    physical_median_radius = 0;
                    if divided_typology {
                        sidewalk_width = 0;
                        is_detached_sidewalk = false;
                    }
                } else if physical_median_radius == 0 && dual_carriageway {
                    // `nrpistas=2` do GDF: uma linha só para uma via de pista dupla.
                    physical_median_radius = 2;
                }
                // A largura vinda de `width`/`lanes` é só da pista de rolamento; o
                // canteiro soma a ela em vez de comer as faixas centrais.
                if width_from_data && physical_median_radius > 0 {
                    block_range += physical_median_radius;
                }

                if element
                    .tags()
                    .get("kerb")
                    .is_some_and(|v: &String| v == "no" || v == "flush")
                {
                    has_raised_kerb = false;
                }

                // Pavimento declarado
                if let Some(surface) = element.tags().get("surface") {
                    match surface.as_str() {
                        "unpaved" | "dirt" | "ground" | "earth" | "sand" | "mud" => {
                            block_type = DIRT_PATH;
                            add_stripe = false;
                            add_outline = false;
                            parking_lane = false;
                        }
                        "gravel" | "fine_gravel" | "compacted" | "pebblestone" => {
                            block_type = GRAVEL;
                            add_stripe = false;
                            add_outline = false;
                            parking_lane = false;
                        }
                        "paving_stones" | "sett" => {
                            block_type = STONE_BRICKS;
                            add_stripe = false;
                            add_outline = false;
                        }
                        "cobblestone" | "unhewn_cobblestone" => {
                            block_type = COBBLESTONE;
                            add_stripe = false;
                            add_outline = false;
                        }
                        "concrete" | "concrete:plates" | "concrete:lanes" => {
                            block_type = LIGHT_GRAY_CONCRETE;
                        }
                        _ => {}
                    }
                } else if observed_unpaved_local_road(editor, element, highway_type) {
                    // Via de terra observada (ver `observed_unpaved_local_road`).
                    block_type = DIRT_PATH;
                    add_stripe = false;
                    add_outline = false;
                    parking_lane = false;
                }

                if is_oneway {
                    // Mão única: nada de eixo amarelo; com 2+ faixas, divisória branca
                    // tracejada no meio.
                    stripe_block = WHITE_CONCRETE;
                    continuous_center = false;
                    add_stripe = add_stripe && block_range >= 4;
                } else if physical_median_radius == 0 && block_range >= 6 {
                    // Avenida de mão dupla sem canteiro: eixo amarelo contínuo e
                    // divisórias brancas tracejadas entre as faixas de cada sentido.
                    continuous_center = true;
                    lane_divider_offset = Some(block_range / 2);
                }

                if element
                    .tags()
                    .get("sidewalk")
                    .is_some_and(|v: &String| v == "no" || v == "none")
                {
                    sidewalk_width = 0;
                }
                if element
                    .tags()
                    .get("lit")
                    .is_some_and(|v: &String| v == "no")
                {
                    street_lamps = false;
                }
            } else {
                add_stripe = false;
                street_lamps = false;
                if block_type != RED_CONCRETE {
                    outline_block = LIGHT_GRAY_CONCRETE;
                }
            }
            // A zona de passeio precisa caber no pincel.
            if !is_detached_sidewalk && sidewalk_width > 0 {
                grass_buffer = grass_buffer.max(sidewalk_width + 1);
            }

            if scale_factor.unwrap_or(1.0) < 1.0 {
                block_range = ((block_range as f64) * scale_factor.unwrap_or(1.0)).floor() as i32;
            }

            const LAYER_HEIGHT_STEP: i32 = 5;
            let base_elevation = layer_value * LAYER_HEIGHT_STEP;

            let needs_start_slope =
                should_add_slope_at_node(&way.nodes[0], layer_value, highway_connectivity);
            let needs_end_slope = should_add_slope_at_node(
                &way.nodes[way.nodes.len() - 1],
                layer_value,
                highway_connectivity,
            );

            let total_way_length = calculate_way_length(way);

            let terrain_enabled = editor
                .get_ground()
                .map(|g| g.elevation_enabled)
                .unwrap_or(false);

            let (is_valley_bridge, bridge_deck_y) =
                if is_bridge && terrain_enabled && way.nodes.len() >= 2 && total_way_length >= 25 {
                    let start_node = &way.nodes[0];
                    let end_node = &way.nodes[way.nodes.len() - 1];
                    let start_y = editor.get_ground_level(start_node.x, start_node.z);
                    let end_y = editor.get_ground_level(end_node.x, end_node.z);
                    let max_endpoint_y = start_y.max(end_y);

                    let middle_nodes = &way.nodes[1..way.nodes.len().saturating_sub(1)];
                    let sampled_min = if middle_nodes.is_empty() {
                        start_y.min(end_y)
                    } else {
                        let sample_count = middle_nodes.len().min(3);
                        let step = if sample_count > 1 {
                            (middle_nodes.len() - 1) / (sample_count - 1)
                        } else {
                            1
                        };

                        middle_nodes
                            .iter()
                            .step_by(step.max(1))
                            .map(|node| editor.get_ground_level(node.x, node.z))
                            .min()
                            .unwrap_or(max_endpoint_y)
                    };

                    let min_terrain_y = sampled_min.min(start_y).min(end_y);
                    let is_valley = min_terrain_y < max_endpoint_y - VALLEY_BRIDGE_THRESHOLD;

                    if is_valley {
                        (true, max_endpoint_y)
                    } else {
                        (false, 0)
                    }
                } else {
                    (false, 0)
                };

            let is_short_isolated_elevated =
                needs_start_slope && needs_end_slope && layer_value > 0 && total_way_length <= 35;

            let (effective_elevation, effective_start_slope, effective_end_slope) =
                if is_short_isolated_elevated {
                    (0, false, false)
                } else {
                    (base_elevation, needs_start_slope, needs_end_slope)
                };

            let slope_length = (total_way_length as f32 * 0.35).clamp(15.0, 50.0) as usize;

            let mut distance_accumulator = 0;
            // Perfil do leito (largura variável, um valor por lado); sem ele, a
            // largura única `block_range` dos dois lados.
            let road_profile = if is_motor_road && physical_median_radius == 0 {
                element
                    .tags()
                    .get(ROAD_PROFILE_TAG)
                    .and_then(|t| RoadProfile::parse(t))
            } else {
                None
            };

            for node_idx in 0..way.nodes.len() {
                let node = &way.nodes[node_idx];

                if let Some(prev) = previous_node {
                    let (x1, z1) = prev;
                    let x2: i32 = node.x;
                    let z2: i32 = node.z;

                    let bresenham_points: Vec<(i32, i32, i32)> =
                        bresenham_line(x1, 0, z1, x2, 0, z2);

                    let mut stripe_length: i32 = 0;

                    let dash_length: i32 = (3.0 * scale_factor.unwrap_or(1.0)).round() as i32;
                    let gap_length: i32 = (5.0 * scale_factor.unwrap_or(1.0)).round() as i32;

                    // OTIMIZAÇÃO: Cálculo de VETOR NORMAL extraído do loop de Bresenham
                    let dx_segment = (x2 - x1) as f64;
                    let dz_segment = (z2 - z1) as f64;
                    let len_segment = (dx_segment * dx_segment + dz_segment * dz_segment).sqrt();

                    let (norm_x, norm_z) = if len_segment > 0.0 {
                        (-dz_segment / len_segment, dx_segment / len_segment)
                    } else {
                        (1.0, 0.0)
                    };

                    // Vetor ao longo da via (mesma direção do tráfego), usado para orientar
                    // as listras da faixa de pedestre e as árvores no canteiro/passeio.
                    let (dir_x, dir_z) = if len_segment > 0.0 {
                        (dx_segment / len_segment, dz_segment / len_segment)
                    } else {
                        (0.0, 1.0)
                    };

                    for (bx, _, bz) in bresenham_points.iter() {
                        distance_accumulator += 1;

                        // Meia-largura de cada lado neste ponto. O `norm` do
                        // pincel aponta para a DIREITA do sentido da via (x leste,
                        // z sul): `w > 0` é o lado direito do perfil.
                        let (half_left, half_right) = match &road_profile {
                            Some(p) => {
                                let t =
                                    distance_accumulator as f64 / (total_way_length.max(1)) as f64;
                                let (l, r) = p.at(t);
                                (side_half_blocks(l), side_half_blocks(r))
                            }
                            None => (block_range, block_range),
                        };

                        // 🚨 Pinta a faixa de pedestre quando o ponto central bate com um nó
                        // de travessia marcada. Só em vias reais (não calçadas/trilhas).
                        if block_range >= 2 && crossing_points.contains(&(*bx, *bz)) {
                            paint_zebra_crossing(
                                editor,
                                *bx,
                                *bz,
                                norm_x,
                                norm_z,
                                dir_x,
                                dir_z,
                                block_range,
                                block_type,
                            );
                        }

                        // 🚨 Arborização urbana: planta árvores esparsas no canteiro/faixa
                        // verde da via (a marca registrada das ruas de superquadra).
                        // Só em trechos ao nível do solo — sem pontes/elevados.
                        if plant_street_trees
                            && !is_bridge
                            && effective_elevation == 0
                            && grass_buffer > 0
                            && distance_accumulator % 7 == 0
                        {
                            for side in [1.0_f64, -1.0_f64] {
                                let tree_offset = if side > 0.0 { half_right } else { half_left }
                                    + (grass_buffer / 2).max(1);
                                let tx = (*bx as f64 + tree_offset as f64 * norm_x * side).round()
                                    as i32;
                                let tz = (*bz as f64 + tree_offset as f64 * norm_z * side).round()
                                    as i32;

                                let mut tree_rng = coord_rng(tx, 0, tz, way.id);
                                if tree_rng.random_bool(0.6) {
                                    let tree_type =
                                        street_tree_type_for(&df_road_type, &mut tree_rng);
                                    deferred.trees.push(StreetTreeRequest {
                                        x: tx,
                                        z: tz,
                                        tree_type,
                                    });
                                }
                            }
                        }

                        let (current_y, use_absolute_y) = if is_valley_bridge {
                            (bridge_deck_y, true)
                        } else {
                            let y = calculate_point_elevation(
                                distance_accumulator,
                                total_way_length,
                                effective_elevation,
                                effective_start_slope,
                                effective_end_slope,
                                slope_length,
                            );
                            (y, false)
                        };

                        // 🚨 `current_y` é RELATIVO ao solo local (0 = no nível da rua,
                        // >0 = rampa/elevado), exceto em ponte de vale, onde é a cota
                        // absoluta do tabuleiro. O código antigo fazia
                        // `ground.max(current_y)` misturando os dois: com o terreno real
                        // (positivo no Guará) a via era pintada NA cota do chão já
                        // preenchido e descartada; onde o terreno é negativo ela
                        // flutuava na cota 0. `paint_y_at` resolve a cota de pintura
                        // de cada coluna de forma consistente para todos os pincéis.
                        // Aterro (pedra/terra) sob a via elevada: só nas RAMPAS. No
                        // vão de uma ponte (tabuleiro já na altura cheia) quem
                        // sustenta são os pilares; o aterro ali era uma parede de 1
                        // bloco ao longo do eixo, do chão ao tabuleiro, atravessando a
                        // via de baixo — no Guará, as passarelas e o viaduto da
                        // `primary` sobre a EPIA fechavam as pistas que cruzam. E
                        // nunca sobre o leito de outra via.
                        let in_span = is_bridge && current_y >= effective_elevation;
                        if effective_elevation > 0 && !use_absolute_y && !in_span {
                            let ground_y = editor.get_ground_level(*bx, *bz);
                            deferred.embankments.push(EmbankmentRequest {
                                x: *bx,
                                z: *bz,
                                top_y: ground_y + current_y,
                            });
                        }

                        let total_brush_range = block_range + grass_buffer;

                        // TWEAK ESTRUTURAL: Brush Circular para Rotatórias
                        if df_road_type == DFRoadType::Rotatoria {
                            for wx in -total_brush_range..=total_brush_range {
                                for wz in -total_brush_range..=total_brush_range {
                                    let dist_sq = wx * wx + wz * wz;

                                    if dist_sq <= total_brush_range * total_brush_range {
                                        let set_x = bx + wx;
                                        let set_z = bz + wz;
                                        let final_paint_y = paint_y_at(
                                            editor,
                                            set_x,
                                            set_z,
                                            current_y,
                                            use_absolute_y,
                                        );

                                        if dist_sq <= block_range * block_range
                                            && !editor.check_for_block_absolute(
                                                set_x,
                                                final_paint_y,
                                                set_z,
                                                Some(PROTECTED_BLOCKS),
                                                None,
                                            )
                                        {
                                            editor.set_block_absolute(
                                                block_type,
                                                set_x,
                                                final_paint_y,
                                                set_z,
                                                None,
                                                None,
                                            );
                                        }
                                    }
                                }
                            }
                            continue; // Pula o brush ortogonal
                        }

                        // Brush Chato (Ortogonal) para Vias Normais.
                        //
                        // 🚨 Em trechos diagonais, pincéis perpendiculares saindo de
                        // pontos de Bresenham 8-conexos deixam buracos em xadrez (a
                        // célula entre duas linhas paralelas vizinhas nunca é
                        // amostrada). Antes eram invisíveis (o chão pré-preenchido
                        // tapava tudo); agora apareciam como grama no meio do asfalto.
                        // Sub-amostrar a meio bloco na largura E ao longo da via cobre
                        // toda célula do retângulo varrido (raio de cobertura do
                        // reticulado 0,5 ≈ 0,35 < 0,5). Só nas diagonais — em trechos
                        // alinhados aos eixos o pincel já é exato.
                        let diagonal = norm_x.abs() > 0.05 && norm_z.abs() > 0.05;
                        let sub_steps: &[(f64, f64)] = if diagonal {
                            &[(0.0, 0.0), (0.5, 0.0), (0.0, 0.5), (0.5, 0.5)]
                        } else {
                            &[(0.0, 0.0)]
                        };
                        for (w, &(dw, da)) in (-(half_left + grass_buffer)
                            ..=(half_right + grass_buffer))
                            .flat_map(|w| sub_steps.iter().map(move |s| (w, s)))
                        {
                            // As zonas abaixo usam a meia-largura do lado do ponto.
                            let block_range = if w >= 0 { half_right } else { half_left };
                            let total_brush_range = block_range + grass_buffer;
                            if w == total_brush_range && dw > 0.0 {
                                continue; // não alarga a borda externa
                            }
                            let wf = w as f64 + dw;
                            let set_x = (*bx as f64 + wf * norm_x + da * dir_x).round() as i32;
                            let set_z = (*bz as f64 + wf * norm_z + da * dir_z).round() as i32;
                            let dist_from_center = w.abs();

                            // OTIMIZAÇÃO: Um único lookup por Célula Local
                            let local_ground = editor.get_ground_level(set_x, set_z);
                            let final_paint_y = if use_absolute_y {
                                current_y
                            } else {
                                local_ground + current_y
                            };

                            // Copa/tronco que chegou antes (Halo, LiDAR, landuse) não fica
                            // em cima da pista nem do passeio.
                            if !is_bridge && dist_from_center <= block_range + 1 + sidewalk_width {
                                editor.clear_vegetation_above(set_x, final_paint_y, set_z, 14);
                            }

                            // ZONA 1: CANTEIRO FÍSICO CENTRAL (Impede asfalto de invadir).
                            // Só existe com raio > 0 — com raio 0 a condição `<= 0`
                            // pintava uma linha de grama no eixo de TODA via.
                            if physical_median_radius > 0
                                && dist_from_center <= physical_median_radius
                                && !is_bridge
                                && effective_elevation == 0
                            {
                                let median_block = if df_road_type == DFRoadType::ExpressaDF {
                                    ANDESITE_WALL // Mureta New Jersey
                                } else {
                                    GRASS_BLOCK // Gramadão
                                };

                                if !editor.check_for_block_absolute(
                                    set_x,
                                    final_paint_y,
                                    set_z,
                                    Some(PROTECTED_BLOCKS),
                                    None,
                                ) {
                                    editor.set_block_absolute(
                                        median_block,
                                        set_x,
                                        final_paint_y,
                                        set_z,
                                        None,
                                        None,
                                    );
                                    if median_block == GRASS_BLOCK {
                                        editor.set_block_absolute(
                                            DIRT,
                                            set_x,
                                            final_paint_y - 1,
                                            set_z,
                                            None,
                                            None,
                                        );
                                    }
                                }
                                continue; // Pula pintura de asfalto aqui
                            }

                            // ZONA 2: ASFALTO E VAGAS (Ignorando o Canteiro Central).
                            // Sem canteiro (raio 0) o eixo (dist 0) também é asfalto —
                            // `dist > 0` deixava a coluna central sem pavimento.
                            if (physical_median_radius == 0
                                || dist_from_center > physical_median_radius)
                                && dist_from_center <= block_range
                            {
                                let mut final_block = block_type;

                                // Demarcação das vagas junto à guia: uma linha branca a cada
                                // ~5,5 m (7 blocos na escala 1,33), o comprimento real de uma
                                // vaga paralela — a cada 4 virava uma zebra contínua.
                                if parking_lane && dist_from_center >= block_range - 2 {
                                    let is_parking_line = distance_accumulator % 7 == 0;
                                    final_block = if is_parking_line {
                                        WHITE_CONCRETE
                                    } else {
                                        block_type
                                    };
                                }

                                if !editor.check_for_block_absolute(
                                    set_x,
                                    final_paint_y,
                                    set_z,
                                    Some(PROTECTED_BLOCKS),
                                    None,
                                ) {
                                    editor.set_block_absolute(
                                        final_block,
                                        set_x,
                                        final_paint_y,
                                        set_z,
                                        None,
                                        None,
                                    );
                                }

                                if final_paint_y > local_ground {
                                    editor.set_block_absolute(
                                        POLISHED_ANDESITE,
                                        set_x,
                                        final_paint_y - 1,
                                        set_z,
                                        None,
                                        None,
                                    );
                                    add_highway_support_pillar_absolute(
                                        editor,
                                        set_x,
                                        final_paint_y,
                                        set_z,
                                        w,
                                        0,
                                        distance_accumulator,
                                    );
                                }
                            }
                            // ZONA 3: BORDAS E CALÇADAS
                            else if !is_bridge && effective_elevation == 0 {
                                let safe_to_build = editor.check_for_block_absolute(
                                    set_x,
                                    final_paint_y,
                                    set_z,
                                    Some(SAFE_FOR_SIDEWALK),
                                    None,
                                );

                                if safe_to_build
                                    && !editor.check_for_block_absolute(
                                        set_x,
                                        final_paint_y,
                                        set_z,
                                        Some(PROTECTED_BLOCKS),
                                        None,
                                    )
                                {
                                    editor.set_block_absolute(
                                        AIR,
                                        set_x,
                                        final_paint_y + 1,
                                        set_z,
                                        Some(&[TALL_GRASS, FERN]),
                                        None,
                                    );
                                    editor.set_block_absolute(
                                        AIR,
                                        set_x,
                                        final_paint_y + 2,
                                        set_z,
                                        Some(&[TALL_GRASS, FERN]),
                                        None,
                                    );

                                    if is_detached_sidewalk {
                                        if dist_from_center > block_range
                                            && dist_from_center < total_brush_range
                                        {
                                            editor.set_block_absolute(
                                                GRASS_BLOCK,
                                                set_x,
                                                final_paint_y,
                                                set_z,
                                                None,
                                                None,
                                            );
                                        }
                                        if dist_from_center == total_brush_range {
                                            editor.set_block_absolute(
                                                POLISHED_ANDESITE,
                                                set_x,
                                                final_paint_y,
                                                set_z,
                                                None,
                                                None,
                                            );
                                        }
                                    } else if sidewalk_width > 0 {
                                        if dist_from_center == block_range + 1 {
                                            // Meio-fio (guia): meia laje acima do asfalto
                                            // (rente quando a via não tem guia).
                                            editor.set_block_absolute(
                                                POLISHED_ANDESITE,
                                                set_x,
                                                final_paint_y,
                                                set_z,
                                                None,
                                                None,
                                            );
                                            if has_raised_kerb {
                                                editor.set_block_absolute(
                                                    SMOOTH_STONE_SLAB,
                                                    set_x,
                                                    final_paint_y + 1,
                                                    set_z,
                                                    None,
                                                    None,
                                                );
                                            }
                                        } else if dist_from_center
                                            <= block_range + 1 + sidewalk_width
                                        {
                                            editor.set_block_absolute(
                                                POLISHED_ANDESITE,
                                                set_x,
                                                final_paint_y,
                                                set_z,
                                                None,
                                                None,
                                            );
                                        }
                                    }
                                }
                            }
                        }

                        // --- ILUMINAÇÃO PÚBLICA: poste a cada ~25 m, alternando o lado,
                        // sobre o passeio, com braço e luminária sobre a pista ---
                        if street_lamps
                            && !is_bridge
                            && effective_elevation == 0
                            && distance_accumulator % 34 == 17
                        {
                            let side = if (distance_accumulator / 34) % 2 == 0 {
                                1.0_f64
                            } else {
                                -1.0_f64
                            };
                            let side_range = if side > 0.0 { half_right } else { half_left };
                            let post_off = if is_detached_sidewalk {
                                (side_range + 1) as f64
                            } else {
                                (side_range + 2) as f64
                            };
                            let lx = (*bx as f64 + post_off * norm_x * side).round() as i32;
                            let lz = (*bz as f64 + post_off * norm_z * side).round() as i32;
                            let ly = editor.get_ground_level(lx, lz);
                            let on_walkable = editor.check_for_block_absolute(
                                lx,
                                ly,
                                lz,
                                Some(&[POLISHED_ANDESITE, GRASS_BLOCK, SMOOTH_STONE, DIRT]),
                                None,
                            );
                            if on_walkable
                                && !building_footprints.contains(lx, lz)
                                && !editor.block_at_absolute(lx, ly + 1, lz)
                            {
                                // O mesmo poste padrão Neoenergia dos estacionamentos
                                crate::element_processing::amenities::place_neoenergia_pole(
                                    editor, lx, ly, lz,
                                );
                            }
                        }

                        // --- PINTURA VIÁRIA: BORDAS E FAIXAS ---
                        if add_outline {
                            let out_x1 = (*bx as f64 + half_right as f64 * norm_x).round() as i32;
                            let out_z1 = (*bz as f64 + half_right as f64 * norm_z).round() as i32;
                            let out_x2 = (*bx as f64 - half_left as f64 * norm_x).round() as i32;
                            let out_z2 = (*bz as f64 - half_left as f64 * norm_z).round() as i32;

                            let y1 = paint_y_at(editor, out_x1, out_z1, current_y, use_absolute_y);
                            let y2 = paint_y_at(editor, out_x2, out_z2, current_y, use_absolute_y);

                            paint_marking(editor, outline_block, (out_x1, y1, out_z1), block_type);
                            paint_marking(editor, outline_block, (out_x2, y2, out_z2), block_type);
                        }

                        if add_stripe {
                            stripe_length += 1;
                            let dash_on = stripe_length <= dash_length;

                            // Divisórias brancas tracejadas entre faixas do mesmo sentido
                            if let Some(off) = lane_divider_offset {
                                if dash_on {
                                    for side in [1.0_f64, -1.0_f64] {
                                        let dx = (*bx as f64 + off as f64 * norm_x * side).round()
                                            as i32;
                                        let dz = (*bz as f64 + off as f64 * norm_z * side).round()
                                            as i32;
                                        let dy =
                                            paint_y_at(editor, dx, dz, current_y, use_absolute_y);
                                        paint_marking(
                                            editor,
                                            WHITE_CONCRETE,
                                            (dx, dy, dz),
                                            block_type,
                                        );
                                    }
                                }
                            }

                            if dash_on || continuous_center {
                                // TWEAK DA DUPLICAÇÃO DE VIA
                                if physical_median_radius > 0 {
                                    // Se tem canteiro, a rua é duplicada. As faixas devem ir no meio de cada pista isolada
                                    let dist_faixa = physical_median_radius
                                        + ((block_range - physical_median_radius) / 2);

                                    let fx1 =
                                        (*bx as f64 + dist_faixa as f64 * norm_x).round() as i32;
                                    let fz1 =
                                        (*bz as f64 + dist_faixa as f64 * norm_z).round() as i32;
                                    let y_f1 =
                                        paint_y_at(editor, fx1, fz1, current_y, use_absolute_y);
                                    paint_marking(
                                        editor,
                                        WHITE_CONCRETE,
                                        (fx1, y_f1, fz1),
                                        block_type,
                                    );

                                    let fx2 =
                                        (*bx as f64 - dist_faixa as f64 * norm_x).round() as i32;
                                    let fz2 =
                                        (*bz as f64 - dist_faixa as f64 * norm_z).round() as i32;
                                    let y_f2 =
                                        paint_y_at(editor, fx2, fz2, current_y, use_absolute_y);
                                    paint_marking(
                                        editor,
                                        WHITE_CONCRETE,
                                        (fx2, y_f2, fz2),
                                        block_type,
                                    );
                                } else {
                                    // Via Simples (eixo bem no centro; amarelo em mão dupla,
                                    // branco como divisória em mão única). Só pinta sobre o
                                    // próprio pavimento — nunca sobre faixa de pedestre,
                                    // calçada ou obra que já esteja ali.
                                    let center_x = *bx;
                                    let center_z = *bz;
                                    let y_center = paint_y_at(
                                        editor,
                                        center_x,
                                        center_z,
                                        current_y,
                                        use_absolute_y,
                                    );

                                    paint_marking(
                                        editor,
                                        stripe_block,
                                        (center_x, y_center, center_z),
                                        block_type,
                                    );
                                }
                            } else if stripe_length <= dash_length + gap_length {
                                // gap
                            } else {
                                stripe_length = 0;
                            }
                        }
                    }
                }
                previous_node = Some((node.x, node.z));
            }
        }
    }
}

/// Cota ABSOLUTA de pintura da via na coluna `(x, z)`: o solo local mais o
/// deslocamento relativo da rampa/elevado (`current_y`), ou a cota absoluta do
/// tabuleiro quando a via é uma ponte de vale (`use_absolute_y`). Única fonte
/// de verdade para asfalto, bordas, faixas e divisórias — todos os pincéis
/// precisam cair na MESMA camada para as whitelists de "só sobre o próprio
/// pavimento" funcionarem.
#[inline]
fn paint_y_at(editor: &WorldEditor, x: i32, z: i32, current_y: i32, use_absolute_y: bool) -> i32 {
    if use_absolute_y {
        current_y
    } else {
        editor.get_ground_level(x, z) + current_y
    }
}

/// Sinalização horizontal (eixo, divisórias, bordos, zebra) pintada SOBRE o
/// leito da própria via. O leito é escrito antes da tinta, pelo mesmo
/// elemento e com a mesma precedência, e o editor não sobrescreve bloco já
/// escrito sem whitelist ("empate = o primeiro fica") — sem declarar que a
/// tinta pode cobrir o leito, o eixo amarelo e as divisórias nunca apareciam
/// (só a demarcação de vaga, que é escolhida como o próprio bloco do leito).
/// A whitelist restrita ao leito também impede a tinta de cair em calçada,
/// meio-fio, prédio ou via de outro revestimento.
fn paint_marking(
    editor: &mut WorldEditor,
    block: Block,
    (x, y, z): (i32, i32, i32),
    road_surface: Block,
) {
    editor.set_block_absolute(block, x, y, z, Some(&[road_surface]), None);
}

/// Pinta uma faixa de pedestre (zebra) centrada em `(cx, cz)`, com listras alternadas
/// perpendiculares à via (eixo `norm`) e alongadas na direção do tráfego (eixo `dir`).
#[allow(clippy::too_many_arguments)]
fn paint_zebra_crossing(
    editor: &mut WorldEditor,
    cx: i32,
    cz: i32,
    norm_x: f64,
    norm_z: f64,
    dir_x: f64,
    dir_z: f64,
    road_half_width: i32,
    road_surface: Block,
) {
    for w in -road_half_width..=road_half_width {
        // Listras de ~1 bloco separadas por ~1 bloco de vão, atravessando a via inteira.
        if w.rem_euclid(2) != 0 {
            continue;
        }
        for along in -1i32..=1i32 {
            let px = (cx as f64 + w as f64 * norm_x + along as f64 * dir_x).round() as i32;
            let pz = (cz as f64 + w as f64 * norm_z + along as f64 * dir_z).round() as i32;
            let py = editor.get_ground_level(px, pz);

            paint_marking(editor, WHITE_CONCRETE, (px, py, pz), road_surface);
        }
    }
}

/// Escolhe a espécie de árvore de arborização urbana conforme a tipologia da via —
/// eixos monumentais recebem espécies mais "solenes" (Pequi, Jatobá, Copaíba);
/// vias de superquadra recebem a mistura mais variada (a marca do dossel real).
fn street_tree_type_for(df_road_type: &DFRoadType, rng: &mut impl Rng) -> TreeType {
    match df_road_type {
        DFRoadType::ViaSuperquadra => match rng.random_range(0..5) {
            0 => TreeType::IpeAmarelo,
            1 => TreeType::Pequi,
            2 => TreeType::Copaiba,
            3 => TreeType::Angico,
            _ => TreeType::Sucupira,
        },
        DFRoadType::Eixao | DFRoadType::Monumental => match rng.random_range(0..3) {
            0 => TreeType::Pequi,
            1 => TreeType::Jatoba,
            _ => TreeType::Copaiba,
        },
        _ => match rng.random_range(0..4) {
            0 => TreeType::Sucupira,
            1 => TreeType::Angico,
            2 => TreeType::Aroeira,
            _ => TreeType::Baru,
        },
    }
}

fn should_add_slope_at_node(
    node: &crate::osm_parser::ProcessedNode,
    current_layer: i32,
    highway_connectivity: &HashMap<(i32, i32), Vec<i32>>,
) -> bool {
    let node_coord = (node.x, node.z);

    if highway_connectivity.is_empty() {
        return current_layer != 0;
    }

    if let Some(connected_layers) = highway_connectivity.get(&node_coord) {
        let same_layer_count = connected_layers
            .iter()
            .filter(|&&layer| layer == current_layer)
            .count();

        if same_layer_count <= 1 {
            return current_layer != 0;
        }

        false
    } else {
        current_layer != 0
    }
}

fn calculate_way_length(way: &ProcessedWay) -> usize {
    let mut total_length: f64 = 0.0;
    let mut previous_node: Option<&crate::osm_parser::ProcessedNode> = None;

    for node in &way.nodes {
        if let Some(prev) = previous_node {
            let dx = (node.x - prev.x) as f64;
            let dz = (node.z - prev.z) as f64;
            total_length += (dx * dx + dz * dz).sqrt();
        }
        previous_node = Some(node);
    }

    total_length.round() as usize
}

fn calculate_point_elevation(
    accumulated_distance: usize,
    total_way_length: usize,
    base_elevation: i32,
    needs_start_slope: bool,
    needs_end_slope: bool,
    slope_length: usize,
) -> i32 {
    if !needs_start_slope && !needs_end_slope {
        return base_elevation;
    }

    if total_way_length == 0 || slope_length == 0 {
        return base_elevation;
    }

    if needs_start_slope && accumulated_distance <= slope_length {
        let slope_progress = accumulated_distance as f32 / slope_length as f32;
        return (base_elevation as f32 * slope_progress) as i32;
    }

    if needs_end_slope && accumulated_distance >= (total_way_length.saturating_sub(slope_length)) {
        // 🚨 CORREÇÃO (crash real, achado gerando o Guará I+II inteiro): a guarda acima
        // não garante `accumulated_distance <= total_way_length` — em vias reais longas,
        // o acúmulo de `.round()` por segmento (`calculate_way_length`) e a soma
        // independente de distância percorrida podem divergir por 1 unidade, fazendo
        // `accumulated_distance` ultrapassar `total_way_length` na última amostra. Uma
        // subtração `usize - usize` crua nesse caso estoura (`attempt to subtract with
        // overflow`); `saturating_sub` trata isso como "chegou ao fim" (distância 0).
        let distance_from_end = total_way_length.saturating_sub(accumulated_distance);
        let slope_progress = distance_from_end as f32 / slope_length as f32;
        return (base_elevation as f32 * slope_progress) as i32;
    }

    base_elevation
}

/// Passo (pontos do traço da via) entre pilares de viaduto.
const BRIDGE_PILLAR_STEP: usize = 18;

/// Pilar sob o eixo do tabuleiro a cada `BRIDGE_PILLAR_STEP` pontos da via.
/// A fase vem da distância percorrida ao longo dela (`along`). Antes era
/// `(x + z) % 18`: num viaduto na direção (1, −1) essa soma é constante, e
/// saía pilar em todo ponto (uma parede maciça sob a ponte) ou em nenhum; na
/// direção (1, 1), a cada 9 pontos. O traçado do Guará é girado ~45°.
fn add_highway_support_pillar_absolute(
    editor: &mut WorldEditor,
    x: i32,
    bridge_deck_y: i32,
    z: i32,
    dx: i32,
    dz: i32,
    along: usize,
) {
    if dx == 0 && dz == 0 && along.is_multiple_of(BRIDGE_PILLAR_STEP) {
        let ground_y = editor.get_ground_level(x, z);

        // TWEAK: Previne o pilar de nascer na água e afundar até o fundo do rio/lago
        if editor.check_for_block_absolute(x, ground_y, z, Some(&[WATER]), None) {
            return;
        }

        if bridge_deck_y > ground_y {
            for y in (ground_y + 1)..bridge_deck_y {
                editor.set_block_absolute(POLISHED_ANDESITE, x, y, z, None, None);
            }
        }
    }
}

pub fn generate_siding(editor: &mut WorldEditor, element: &ProcessedWay) {
    let mut previous_node: Option<XZPoint> = None;
    let siding_block: Block = STONE_BRICK_SLAB;

    for node in &element.nodes {
        let current_node = node.xz();

        if let Some(prev_node) = previous_node {
            let bresenham_points: Vec<(i32, i32, i32)> = bresenham_line(
                prev_node.x,
                0,
                prev_node.z,
                current_node.x,
                0,
                current_node.z,
            );

            for (bx, _, bz) in bresenham_points {
                if !editor.check_for_block(bx, 0, bz, Some(&[BLACK_CONCRETE, WHITE_CONCRETE])) {
                    editor.set_block_absolute(
                        siding_block,
                        bx,
                        editor.get_ground_level(bx, bz) + 1,
                        bz,
                        None,
                        None,
                    );
                }
            }
        }

        previous_node = Some(current_node);
    }
}

pub fn generate_aeroway(editor: &mut WorldEditor, way: &ProcessedWay, args: &Args) {
    let mut previous_node: Option<(i32, i32)> = None;
    let surface_block = LIGHT_GRAY_CONCRETE;

    for node in &way.nodes {
        if let Some(prev) = previous_node {
            let (x1, z1) = prev;
            let x2 = node.x;
            let z2 = node.z;
            let points = bresenham_line(x1, 0, z1, x2, 0, z2);
            let way_width: i32 = (20.0 * args.scale.unwrap_or(1.0)).ceil() as i32;

            for (x, _, z) in points {
                for dx in -way_width..=way_width {
                    for dz in -way_width..=way_width {
                        let set_x = x + dx;
                        let set_z = z + dz;
                        editor.set_block_absolute(
                            surface_block,
                            set_x,
                            editor.get_ground_level(set_x, set_z),
                            set_z,
                            None,
                            None,
                        );
                    }
                }
            }
        }
        previous_node = Some((node.x, node.z));
    }
}

#[cfg(test)]
mod street_tree_tests {
    /// Perfil do leito: leitura da tag, interpolação entre amostras e meia-
    /// largura por lado (as duas metades somam a largura em blocos).
    #[test]
    fn road_profile_interpolates_each_side() {
        let p = RoadProfile::parse("0.5,3.4,8.2; 0.0,3.4,3.4 ;1.0,8.4,3.6;lixo").unwrap();
        assert_eq!(p.at(-1.0), (3.4, 3.4));
        let (l, r) = p.at(0.25);
        assert!((l - 3.4).abs() < 1e-9 && (r - 5.8).abs() < 1e-9);
        assert_eq!(p.at(2.0), (8.4, 3.6));
        // Rua de 7,1 m simétrica: 4 + 1 + 4 = 9 blocos ≈ 7,1 × 1,33.
        assert_eq!(side_half_blocks(3.55) * 2 + 1, 9);
        assert_eq!(side_half_blocks(0.1), 1);
        assert!(RoadProfile::parse("").is_none());
    }

    /// Rua urbana: pista só com as faixas de 3,5 m (sem acostamento).
    #[test]
    fn urban_street_width_is_only_the_lanes() {
        let width = |lanes: f64| 2 * urban_lanes_to_half_width(lanes) + 1;
        assert_eq!(width(1.0), 5);
        assert_eq!(width(2.0), 9, "rua de conjunto: ~7 m");
        assert_eq!(width(3.0), 13);
        assert_eq!(width(4.0), 19);
        // A rodovia (fórmula das pontes) continua com acostamento.
        assert_eq!(2.0 * lanes_to_half_width(2.0).round() + 1.0, 13.0);
    }

    use super::*;

    /// Obra que cai numa região posterior vai para ela; na região ativa ou
    /// numa já selada, fica (é feita agora).
    #[test]
    fn deferred_work_is_carried_to_later_regions() {
        let mut work = DeferredRoadWork::default();
        for (x, z) in [(10, 10), (600, 10), (-600, 10), (10, 700)] {
            work.embankments.push(EmbankmentRequest { x, z, top_y: 5 });
            work.trees.push(StreetTreeRequest {
                x,
                z,
                tree_type: TreeType::Oak,
            });
        }
        // Região ativa (0, 0); posterior = z maior, ou mesmo z e x maior.
        let carried = split_by_region(&mut work, 0, 0, |(ox, oz)| oz > 0 || (oz == 0 && ox > 0));
        let mut targets: Vec<_> = carried.keys().copied().collect();
        targets.sort();
        assert_eq!(targets, vec![(0, 1), (1, 0)]);
        assert!(carried
            .values()
            .all(|w| w.trees.len() == 1 && w.embankments.len() == 1));
        let kept: Vec<_> = work.embankments.iter().map(|e| (e.x, e.z)).collect();
        assert_eq!(kept, vec![(10, 10), (-600, 10)], "ativa e selada ficam");
    }
    use crate::coordinate_system::cartesian::XZBBox;
    use crate::coordinate_system::geographic::LLBBox;
    use crate::ground::Ground;
    use std::sync::Arc;

    /// Pedido de árvore feito por uma pista sobre grama que OUTRA pista
    /// asfaltou depois: no plantio adiado, não nasce; o pedido longe do leito
    /// nasce normalmente, e um segundo a 3 blocos dele (a fileira da pista do
    /// outro lado do canteiro) não.
    #[test]
    fn deferred_street_tree_skips_later_carriageway() {
        let xzbbox = XZBBox::new(0, 511, 0, 511);
        let llbbox = LLBBox::new(-15.83, -47.98, -15.82, -47.97).unwrap();
        let mut editor = WorldEditor::new(std::env::temp_dir(), &xzbbox, llbbox);
        editor.set_ground(Arc::new(Ground::new_flat(-62)));
        editor.set_active_region(0, 0);
        for x in 0..60 {
            for z in 0..60 {
                editor.set_terrain_surface_absolute(GRASS_BLOCK, x, -62, z);
            }
        }
        let footprints = BuildingFootprintBitmap::new(&xzbbox);
        let mut requests = vec![
            StreetTreeRequest {
                x: 10,
                z: 10,
                tree_type: TreeType::Oak,
            },
            StreetTreeRequest {
                x: 40,
                z: 40,
                tree_type: TreeType::Oak,
            },
            // Fileira da pista do outro lado do canteiro: 3 blocos da anterior.
            StreetTreeRequest {
                x: 43,
                z: 40,
                tree_type: TreeType::Oak,
            },
        ];
        // A "pista vizinha" chega depois do pedido, colada ao primeiro tronco.
        editor.set_write_priority(2);
        for z in 0..60 {
            editor.set_block_absolute(BLACK_CONCRETE, 11, -62, z, None, None);
        }
        editor.reset_write_priority();
        plant_street_trees(&mut editor, &mut requests, &footprints);
        assert!(requests.is_empty());
        let has_trunk = |e: &WorldEditor, x, z| {
            (-61..=-55).any(|y| e.check_for_block_absolute(x, y, z, Some(&[OAK_LOG]), None))
        };
        assert!(!has_trunk(&editor, 10, 10), "tronco colado à pista");
        assert!(has_trunk(&editor, 40, 40), "árvore longe do leito");
        assert!(
            !has_trunk(&editor, 43, 40),
            "fileira duplicada no mesmo canteiro"
        );
    }
}

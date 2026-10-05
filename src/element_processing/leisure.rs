use crate::args::Args;
use crate::block_definitions::*;
use crate::bresenham::bresenham_line;
use crate::deterministic_rng::{coord_rng, element_rng};
use crate::element_processing::oriented_frame::OrientedFrame;
use crate::element_processing::sports;
use crate::element_processing::tree::Tree;
use crate::floodfill::{scanline_fill_complex, ComplexPolygon};
use crate::floodfill_cache::{BuildingFootprintBitmap, FloodFillCache};
use crate::land_cover;
use crate::osm_parser::{ProcessedMemberRole, ProcessedRelation, ProcessedWay};
use crate::world_editor::WorldEditor;
use noise::{NoiseFn, OpenSimplex};
use once_cell::sync::Lazy;
use rand::Rng;

/// Escala vertical rigorosa (1.15) e horizontal (1.33) aplicada ao lazer e relevo
const V_SCALE: f64 = 1.15;
const H_SCALE: f64 = 1.33;

/// 🚨 RECONEXÃO: Motor de Ruído Orgânico — antes, um "pseudo-Perlin" de produto de
/// seno/cosseno (`sin(x)·cos(z) + sin(0.5x+0.3z)·0.5`), a MESMA fórmula duplicada
/// (e com o MESMO defeito) que existia em `natural.rs::organic_density_noise`. Ruído
/// trigonométrico assim tem estrutura periódica forte em diagonais — visível como
/// faixas repetidas nos "maciços florestais e canteiros fluidos de Burle Marx" que
/// esta função desenha, em vez da distribuição orgânica pretendida. Confirmado
/// comparando dois testes reais de geração do Guará I (com e sem provedores GDF):
/// as mesmas faixas diagonais apareciam em ambos, isoladas depois de corrigir
/// `natural.rs` e ver que persistiam — vinham daqui. Substituído por
/// `noise::OpenSimplex` (gradiente de verdade), no mesmo padrão já usado em
/// `tree.rs`. Duas instâncias com seeds distintas (macro/micro) em vez de uma só
/// reamostrada em escalas diferentes, para as duas camadas não ficarem
/// correlacionadas entre si.
static NOISE_LEISURE_MACRO: Lazy<OpenSimplex> = Lazy::new(|| OpenSimplex::new(6402));
static NOISE_LEISURE_MICRO: Lazy<OpenSimplex> = Lazy::new(|| OpenSimplex::new(1704));

/// Alcance (blocos acima do chão) em que se procura a laje de um
/// embasamento: térreo alto e dois pavimentos (14 blocos em
/// `buildings::floors_to_height`), mais a laje e a platibanda. O pódio do
/// Resid. Essencial (QI 31 Lote 8), com a piscina em cima, tem o topo a 15.
const LAJE_EMBASAMENTO_MAX: i32 = 16;

/// Área máxima (m²) de uma piscina de cobertura: hidromassagem ou piscina
/// privativa no terraço do último andar (na vista aérea do Prime Residence
/// Park Sul, retângulos azuis no alto das lâminas). Dentro de uma torre, sem
/// laje descoberta no embasamento, a piscina até esse tamanho vai para o
/// topo da coluna; maior que isso, é desalinhamento entre as camadas e fica
/// de fora.
const PISCINA_COBERTURA_MAX_M2: f64 = 40.0;

/// Altura máxima (blocos) em que se procura o terraço de uma cobertura.
const COBERTURA_MAX: i32 = 220;

/// Terraço da cobertura na coluna (x, z): o bloco sólido mais alto acima do
/// chão (céu aberto por definição).
fn cobertura(editor: &WorldEditor, x: i32, ground_y: i32, z: i32) -> Option<i32> {
    ((ground_y + 1)..=(ground_y + COBERTURA_MAX))
        .rev()
        .find(|&y| editor.block_at_absolute(x, y, z))
}

/// Laje descoberta de um embasamento na coluna (x, z): o bloco sólido mais
/// alto até [`LAJE_EMBASAMENTO_MAX`] acima do chão, com céu aberto (nada
/// sólido nos 6 blocos acima). `None` sob uma torre ou fora de prédio.
pub(crate) fn laje_descoberta(editor: &WorldEditor, x: i32, ground_y: i32, z: i32) -> Option<i32> {
    let topo = ((ground_y + 1)..=(ground_y + LAJE_EMBASAMENTO_MAX))
        .rev()
        .find(|&y| editor.block_at_absolute(x, y, z))?;
    if ((topo + 1)..=(topo + 6)).any(|y| editor.block_at_absolute(x, y, z)) {
        return None;
    }
    Some(topo)
}

/// Cota do piso do parquinho na coluna: a laje descoberta, se a coluna cai
/// numa planta construída, senão o chão.
fn piso_parquinho(
    editor: &WorldEditor,
    footprints: &BuildingFootprintBitmap,
    x: i32,
    z: i32,
) -> i32 {
    let ground_y = editor.get_ground_level(x, z);
    if footprints.contains(x, z) {
        if let Some(laje) = laje_descoberta(editor, x, ground_y, z) {
            return laje;
        }
    }
    ground_y
}

/// Conjunto de parquinho de condomínio no eixo do polígono: torre com
/// plataforma (postes de ferro, piso amarelo, cobertura vermelha) e
/// escorregador numa ponta; balanço de dois assentos na outra, quando o
/// parquinho tem comprimento para os dois (as fotos aéreas do Belize, do
/// Guará Master, do Renato de Sá Jr. e do Uruguaiana mostram uma torre com
/// escorregador colorida; §75).
fn parquinho_condominio(
    editor: &mut WorldEditor,
    way: &ProcessedWay,
    footprints: &BuildingFootprintBitmap,
) {
    let ring: Vec<(i32, i32)> = way.nodes.iter().map(|n| (n.x, n.z)).collect();
    let Some(frame) = OrientedFrame::from_polygon(&ring) else {
        return;
    };
    if frame.half_len < 1.5 || frame.half_wid < 1.0 {
        return;
    }
    let com_balanco = frame.half_len >= 4.0;
    let u_torre = if com_balanco {
        -frame.half_len / 2.0
    } else {
        0.0
    };
    // Torre 2 × 2: postes, plataforma e cobertura.
    for (du, dv) in [(-0.5, -0.5), (0.5, -0.5), (-0.5, 0.5), (0.5, 0.5)] {
        let (x, z) = frame.world(u_torre + du, dv);
        let y = piso_parquinho(editor, footprints, x, z);
        editor.set_block_absolute(IRON_BARS, x, y + 1, z, None, None);
        editor.set_block_absolute(YELLOW_CONCRETE, x, y + 2, z, None, None);
        editor.set_block_absolute(IRON_BARS, x, y + 3, z, None, None);
        editor.set_block_absolute(RED_CONCRETE, x, y + 4, z, None, None);
    }
    // Escorregador saindo da plataforma, no sentido da largura.
    let (x, z) = frame.world(u_torre, 1.5);
    let y = piso_parquinho(editor, footprints, x, z);
    editor.set_block_absolute(QUARTZ_STAIRS, x, y + 1, z, None, None);
    if !com_balanco {
        return;
    }
    // Balanço: dois postes, travessa e dois assentos em correntes.
    let u_b = frame.half_len / 2.0;
    for v in [-1.5, 1.5] {
        let (x, z) = frame.world(u_b, v);
        let y = piso_parquinho(editor, footprints, x, z);
        for dy in 1..=3 {
            editor.set_block_absolute(IRON_BARS, x, y + dy, z, None, None);
        }
    }
    for v in [-0.5, 0.5] {
        let (x, z) = frame.world(u_b, v);
        let y = piso_parquinho(editor, footprints, x, z);
        editor.set_block_absolute(IRON_BARS, x, y + 3, z, None, None);
        editor.set_block_absolute(CHAIN, x, y + 2, z, None, None);
        editor.set_block_absolute(DARK_OAK_SLAB, x, y + 1, z, None, None);
    }
}

/// Pérgola de madeira de condomínio (registro, polígono; §77): pilaretes
/// nos cantos e a cada 3 blocos do contorno, ripas alternadas a 4 blocos do
/// piso. A cota sai uma vez, no centro, antes de qualquer escrita: a
/// cobertura da própria pérgola esconderia a laje das colunas seguintes. Na
/// laje do pódio quando a pérgola está sobre o embasamento (terraço do Resid.
/// Essencial), em vez de pilaretes atravessando a garagem.
fn pergola_na_laje(
    editor: &mut WorldEditor,
    way: &ProcessedWay,
    flood_fill_cache: &FloodFillCache,
    args: &Args,
    footprints: &BuildingFootprintBitmap,
) {
    let area = flood_fill_cache.get_or_compute(way, args.timeout.as_ref());
    if area.is_empty() {
        return;
    }
    let n = area.len() as i64;
    let cx = (area.iter().map(|p| p.0 as i64).sum::<i64>() / n) as i32;
    let cz = (area.iter().map(|p| p.1 as i64).sum::<i64>() / n) as i32;
    let base = piso_parquinho(editor, footprints, cx, cz);
    const ALTURA: i32 = 4;
    // Ripas: uma linha sim, outra não, no sentido do maior lado.
    let (mut x0, mut x1, mut z0, mut z1) = (i32::MAX, i32::MIN, i32::MAX, i32::MIN);
    for &(x, z) in &area {
        x0 = x0.min(x);
        x1 = x1.max(x);
        z0 = z0.min(z);
        z1 = z1.max(z);
    }
    let ripas_em_x = (x1 - x0) >= (z1 - z0);
    for &(x, z) in &area {
        let ripa = if ripas_em_x {
            (x - x0) % 2 == 0
        } else {
            (z - z0) % 2 == 0
        };
        if ripa {
            editor.set_block_absolute(DARK_OAK_SLAB, x, base + ALTURA, z, None, None);
        }
    }
    let mut pilares: Vec<(i32, i32)> = Vec::new();
    for w in way.nodes.windows(2) {
        let pts = bresenham_line(w[0].x, 0, w[0].z, w[1].x, 0, w[1].z);
        for (i, &(x, _, z)) in pts.iter().enumerate() {
            if i % 3 == 0 || i + 1 == pts.len() {
                pilares.push((x, z));
            }
            editor.set_block_absolute(DARK_OAK_SLAB, x, base + ALTURA, z, None, None);
        }
    }
    for (x, z) in pilares {
        for dy in 1..ALTURA {
            editor.set_block_absolute(DARK_OAK_FENCE, x, base + dy, z, None, None);
        }
    }
}

/// Espelho d'água (`natural=water` + `water=reflecting_pool`): lâmina de
/// água de um bloco sobre fundo de concreto e cerca viva baixa no contorno
/// (Living Superquadras: dois espelhos alongados com borda de arbusto nas
/// ruas internas; §77). Sobrescreve o piso urbano do lote.
pub fn generate_espelho_dagua(
    editor: &mut WorldEditor,
    way: &ProcessedWay,
    args: &Args,
    flood_fill_cache: &FloodFillCache,
) {
    let area = flood_fill_cache.get_or_compute(way, args.timeout.as_ref());
    let piso: &[Block] = &[
        GRASS_BLOCK,
        DIRT,
        SAND,
        STONE,
        GRAVEL,
        PODZOL,
        POLISHED_ANDESITE,
        SMOOTH_STONE,
    ];
    let mut contorno: std::collections::HashSet<(i32, i32)> = std::collections::HashSet::new();
    for w in way.nodes.windows(2) {
        for (x, _, z) in bresenham_line(w[0].x, 0, w[0].z, w[1].x, 0, w[1].z) {
            contorno.insert((x, z));
        }
    }
    for &(x, z) in &area {
        let y = editor.get_ground_level(x, z);
        if contorno.contains(&(x, z)) {
            editor.set_block_absolute(GRASS_BLOCK, x, y, z, Some(piso), None);
            editor.set_block_absolute(AZALEA_LEAVES, x, y + 1, z, None, None);
        } else {
            editor.set_block_absolute(SMOOTH_STONE, x, y - 1, z, None, Some(&[]));
            editor.set_block_absolute(WATER, x, y, z, Some(piso), None);
        }
    }
}

/// Guarda-sóis de um solário de condomínio (`pincelism:guarda_sois` = n,
/// cores em `pincelism:cores_guarda_sol`, separadas por `;`): haste de
/// madeira e copa de lã 3 × 3, distribuídos ao longo do eixo do polígono
/// (terraço do Guará Master: oito guarda-sóis, seis escuros e dois laranja;
/// §76).
fn guarda_sois(editor: &mut WorldEditor, way: &ProcessedWay, footprints: &BuildingFootprintBitmap) {
    let n: usize = way
        .tags
        .get("pincelism:guarda_sois")
        .and_then(|v| v.parse().ok())
        .unwrap_or(0);
    if n == 0 {
        return;
    }
    let ring: Vec<(i32, i32)> = way.nodes.iter().map(|n| (n.x, n.z)).collect();
    let Some(frame) = OrientedFrame::from_polygon(&ring) else {
        return;
    };
    let cores: Vec<Block> = way
        .tags
        .get("pincelism:cores_guarda_sol")
        .map(|c| {
            c.split(';')
                .map(|k| match k.trim() {
                    "orange" => ORANGE_WOOL,
                    "red" => RED_WOOL,
                    "white" => WHITE_WOOL,
                    "blue" => BLUE_WOOL,
                    "green" => GREEN_WOOL,
                    "yellow" => YELLOW_WOOL,
                    _ => BROWN_WOOL,
                })
                .collect()
        })
        .filter(|v: &Vec<Block>| !v.is_empty())
        .unwrap_or_else(|| vec![WHITE_WOOL]);
    // Duas fileiras quando o solário é largo; o passo ao longo do eixo divide
    // o comprimento igualmente.
    let fileiras = if frame.half_wid >= 3.0 && n >= 4 {
        2
    } else {
        1
    };
    let por_fileira = n.div_ceil(fileiras);
    let mut k = 0;
    for f in 0..fileiras {
        let v = if fileiras == 2 {
            (f as f64 - 0.5) * frame.half_wid
        } else {
            0.0
        };
        for i in 0..por_fileira {
            if k >= n {
                break;
            }
            let u = -frame.half_len + (i as f64 + 0.5) * 2.0 * frame.half_len / por_fileira as f64;
            let (x, z) = frame.world(u, v);
            let y = piso_parquinho(editor, footprints, x, z);
            editor.set_block_absolute(OAK_FENCE, x, y + 1, z, None, None);
            editor.set_block_absolute(OAK_FENCE, x, y + 2, z, None, None);
            let copa = cores[k % cores.len()];
            for dx in -1..=1 {
                for dz in -1..=1 {
                    editor.set_block_absolute(copa, x + dx, y + 3, z + dz, None, None);
                }
            }
            k += 1;
        }
    }
}

/// Piso de parquinho em placas emborrachadas coloridas (2 × 2 blocos): a cor
/// de cada placa sai do hash da placa, estável entre gerações.
fn placa_colorida(x: i32, z: i32) -> Block {
    const CORES: [Block; 5] = [
        RED_CONCRETE,
        YELLOW_CONCRETE,
        BLUE_CONCRETE,
        GREEN_CONCRETE,
        ORANGE_CONCRETE,
    ];
    let h = (x.div_euclid(2) as i64).wrapping_mul(73_856_093)
        ^ (z.div_euclid(2) as i64).wrapping_mul(19_349_663);
    CORES[h.rem_euclid(CORES.len() as i64) as usize]
}

#[inline(always)]
fn organic_noise_layer(noise: &OpenSimplex, x: i32, z: i32, scale: f64) -> f64 {
    let raw = noise.get([x as f64 * scale, z as f64 * scale]);
    (raw + 1.0) / 2.0
}

pub fn generate_leisure(
    editor: &mut WorldEditor,
    element: &ProcessedWay,
    args: &Args,
    flood_fill_cache: &FloodFillCache,
    building_footprints: &BuildingFootprintBitmap,
) {
    generate_leisure_area(
        editor,
        element,
        args,
        flood_fill_cache,
        building_footprints,
        None,
    );
}

/// `generate_leisure` com a área já preenchida (`area`), quando ela não é o
/// interior do anel de `element`: multipolígono com furo (§75).
fn generate_leisure_area(
    editor: &mut WorldEditor,
    element: &ProcessedWay,
    args: &Args,
    flood_fill_cache: &FloodFillCache,
    building_footprints: &BuildingFootprintBitmap,
    area: Option<Vec<(i32, i32)>>,
) {
    if element.tags.get("leisure").map(String::as_str) == Some("pergola") {
        pergola_na_laje(editor, element, flood_fill_cache, args, building_footprints);
        return;
    }
    if let Some(leisure_type) = element.tags.get("leisure") {
        let name = element
            .tags
            .get("name")
            .map(|s: &String| s.to_lowercase())
            .unwrap_or_default();
        let _source = element
            .tags
            .get("source")
            .map(|s: &String| s.as_str())
            .unwrap_or("");

        // 🚨 BESM-6: Detecção de Patrimônio Cultural e Lazer do Distrito Federal
        let is_parque_da_cidade =
            name.contains("parque da cidade") || name.contains("sarah kubitschek");
        let is_ana_lidia = name.contains("ana lódia") || name.contains("ana lidia");
        // Burle Marx projetou os jardins do Itamaraty, Jaburu, TCU, Superquadras antigas e Praça dos Cristais
        let is_burle_marx = name.contains("burle marx")
            || name.contains("cristais")
            || name.contains("itamaraty")
            || name.contains("justiça")
            || name.contains("jaburu")
            || name.contains("tribunal de contas");
        let is_cristais = name.contains("cristais");
        let is_unb = name.contains("unb") || name.contains("universidade de brasília");
        let is_guara = name.contains("guará") || name.contains("guara");

        let mut previous_node: Option<(i32, i32)> = None;
        let mut corner_addup: (i32, i32, i32) = (0, 0, 0);

        // Modalidade da quadra/campo (para piso padrão e marcação — ver `sports.rs`).
        // Área estimada pelo polígono (shoelace) antes do flood-fill.
        let polygon_area_blocks = {
            let n = element.nodes.len();
            let mut twice = 0i64;
            for i in 0..n {
                let a = &element.nodes[i];
                let b = &element.nodes[(i + 1) % n];
                twice += a.x as i64 * b.z as i64 - b.x as i64 * a.z as i64;
            }
            (twice.abs() / 2) as usize
        };
        let pitch_kind = if leisure_type == "pitch" {
            Some(sports::classify(element, polygon_area_blocks))
        } else {
            None
        };

        // Definição de materiais rígida (Brasília Architectural Specs)
        let block_type: Block = match leisure_type.as_str() {
            "park" | "nature_reserve" | "garden" | "disc_golf_course" | "golf_course" => {
                GRASS_BLOCK
            }
            "schoolyard" => LIGHT_GRAY_CONCRETE,
            "track" => {
                let surface = element
                    .tags
                    .get("surface")
                    .map(|s: &String| s.as_str())
                    .unwrap_or("");
                // 🚨 TWEAK DF: O GDF pinta as ciclovias (Guará, Eixão, W3) de vermelho.
                // As pistas de cooper do Parque da Cidade também são avermelhadas (emborrachadas).
                if surface == "asphalt"
                    || surface == "paved"
                    || surface == "tartan"
                    || surface == "rubber"
                {
                    RED_CONCRETE // Ciclovias GDF e Pistas de Cooper
                } else {
                    RED_TERRACOTTA
                }
            }
            "fitness_station" => SMOOTH_STONE, // Base de concreto dos PECs do GDF
            "playground" | "recreation_ground" | "pitch" | "beach_resort" | "dog_park" => {
                if let Some(surface) = element.tags.get("surface") {
                    match surface.as_str() {
                        "clay" => COARSE_DIRT,
                        "sand" => SAND,
                        "tartan" | "rubber" => {
                            // Piso emborrachado com cor declarada (registro de
                            // condomínios): o parquinho do Dolce Vitta é cinza.
                            match element.tags.get("surface:colour").map(String::as_str) {
                                Some("gray" | "grey") => GRAY_CONCRETE,
                                Some("green") => GREEN_CONCRETE,
                                Some("blue") => BLUE_CONCRETE,
                                // Azul-esverdeado (Belize, Guará Master, §75).
                                Some("teal" | "cyan") => CYAN_CONCRETE,
                                // Placas coloridas: o bloco base; cada placa
                                // de 2 × 2 sorteia a cor no preenchimento.
                                Some("multicor") => YELLOW_CONCRETE,
                                _ => RED_CONCRETE,
                            }
                        }
                        "grass" => GRASS_BLOCK,
                        "dirt" => DIRT,
                        "asphalt" => GRAY_CONCRETE,
                        "concrete" => LIGHT_GRAY_CONCRETE,
                        // Quadra pintada (piso acrílico): a cor declarada
                        // (`surface:colour`, registro de condomínios).
                        "acrylic" | "painted" => {
                            match element.tags.get("surface:colour").map(String::as_str) {
                                Some("red") => RED_CONCRETE,
                                Some("blue") => BLUE_CONCRETE,
                                Some("light_blue") => LIGHT_BLUE_CONCRETE,
                                Some("orange") => ORANGE_CONCRETE,
                                // Concreto sem pintura (ortofoto: quadra
                                // bege-acinzentada, só com as linhas).
                                Some("gray" | "grey") => LIGHT_GRAY_CONCRETE,
                                _ => GREEN_CONCRETE,
                            }
                        }
                        _ => LIGHT_BLUE_CONCRETE,
                    }
                } else {
                    if let Some(kind) = pitch_kind {
                        sports::default_surface(kind, element)
                    } else if leisure_type == "playground" {
                        SAND
                    } else {
                        LIGHT_BLUE_CONCRETE
                    }
                }
            }
            "swimming_pool" | "swimming_area" => WATER,
            // Solário/deck de condomínio (registro, §76): deque de madeira ou
            // piso de pedra.
            "sunbathing" => match element.tags.get("surface").map(String::as_str) {
                Some("wood") => SPRUCE_PLANKS,
                _ => SMOOTH_STONE,
            },
            "bathing_place" => SMOOTH_SANDSTONE,
            "outdoor_seating" => POLISHED_ANDESITE,
            "water_park" | "slipway" => LIGHT_BLUE_TERRACOTTA,
            "ice_rink" => PACKED_ICE,
            _ => GRASS_BLOCK,
        };

        // Renderização de Bordas e Contenção
        for node in &element.nodes {
            if let Some(prev) = previous_node {
                let bresenham_points: Vec<(i32, i32, i32)> =
                    bresenham_line(prev.0, 0, prev.1, node.x, 0, node.z);

                for (bx, _, bz) in bresenham_points {
                    let ground_y = if args.terrain {
                        editor.get_ground_level(bx, bz)
                    } else {
                        0
                    };

                    let edge_block = if leisure_type == "track" {
                        WHITE_CONCRETE // Faixa lateral de segurança das ciclovias
                    } else if block_type == WATER {
                        STONE_BRICKS // Borda de piscina/espelho d'água
                    } else {
                        block_type
                    };

                    // Proteção de Malha: Não sobrepõe asfalto monumental ou calçadas de pedra
                    if !editor.check_for_block_absolute(
                        bx,
                        ground_y,
                        bz,
                        Some(&[
                            BLACK_CONCRETE,
                            POLISHED_BASALT,
                            YELLOW_CONCRETE,
                            POLISHED_ANDESITE,
                        ]),
                        None,
                    ) {
                        editor.set_block_absolute(
                            edge_block,
                            bx,
                            ground_y,
                            bz,
                            Some(&[GRASS_BLOCK, DIRT, SAND, STONE, GRAVEL]),
                            None,
                        );
                    }
                }

                corner_addup.0 += node.x;
                corner_addup.1 += node.z;
                corner_addup.2 += 1;
            }
            previous_node = Some((node.x, node.z));
        }

        // Preenchimento de Área (Flood-fill)
        if corner_addup != (0, 0, 0) {
            let filled_area: Vec<(i32, i32)> = match area {
                Some(a) => a,
                None => flood_fill_cache.get_or_compute(element, args.timeout.as_ref()),
            };

            let _rng = element_rng(element.id);

            // Centro de massa da área de lazer (útil para ancorar monumentos únicos)
            let (cx, cz) = if !filled_area.is_empty() {
                let (sum_x, sum_z) = filled_area.iter().fold((0i64, 0i64), |acc, &(x, z)| {
                    (acc.0 + x as i64, acc.1 + z as i64)
                });
                let len = filled_area.len() as i64;
                ((sum_x / len) as i32, (sum_z / len) as i32)
            } else {
                (0, 0)
            };
            let cy = if args.terrain {
                editor.get_ground_level(cx, cz)
            } else {
                0
            };

            // 🚨 MONUMENTO: O FOGUETINHO E CASTELINHO (Parque Ana Lídia - 1969)
            if is_ana_lidia && !filled_area.is_empty() {
                // Foguetinho (Ancorado no centro do polígono)
                let rocket_h = (10.0 * V_SCALE).round() as i32;
                let rocket_w = (2.0 * H_SCALE).round() as i32;

                // Base Vermelha (Os 4 pés estabilizadores do Astro City Slide)
                for lx in (cx - rocket_w)..=(cx + rocket_w) {
                    for lz in (cz - rocket_w)..=(cz + rocket_w) {
                        if (lx - cx).abs() == rocket_w && (lz - cz).abs() == rocket_w {
                            for dy in 1i32..=3i32 {
                                editor.set_block_absolute(
                                    RED_CONCRETE,
                                    lx,
                                    cy + dy,
                                    lz,
                                    None,
                                    None,
                                );
                            }
                        }
                    }
                }
                // Fuselagem e Ponta do Foguete
                for dy in 4..rocket_h {
                    let is_nose_cone = dy > rocket_h - 3;
                    let b = if is_nose_cone {
                        RED_CONCRETE
                    } else if dy % 3 == 0 {
                        YELLOW_CONCRETE
                    } else {
                        WHITE_CONCRETE
                    };

                    editor.set_block_absolute(b, cx, cy + dy, cz, None, None);

                    if !is_nose_cone {
                        editor.set_block_absolute(b, cx + 1, cy + dy, cz, None, None);
                        editor.set_block_absolute(b, cx - 1, cy + dy, cz, None, None);
                        editor.set_block_absolute(b, cx, cy + dy, cz + 1, None, None);
                        editor.set_block_absolute(b, cx, cy + dy, cz - 1, None, None);
                    }
                }
                editor.set_block_absolute(LIGHTNING_ROD, cx, cy + rocket_h, cz, None, None);

                // Castelinho (Deslocado 15 blocos a oeste)
                let cast_x = cx - (15.0 * H_SCALE) as i32;
                let cast_z = cz;
                let cast_y = if args.terrain {
                    editor.get_ground_level(cast_x, cast_z)
                } else {
                    0
                };
                let cast_radius = (4.0 * H_SCALE).round() as i32;

                for lx in (cast_x - cast_radius)..=(cast_x + cast_radius) {
                    for lz in (cast_z - cast_radius)..=(cast_z + cast_radius) {
                        let is_wall = (lx - cast_x).abs() == cast_radius
                            || (lz - cast_z).abs() == cast_radius;
                        if is_wall {
                            for dy in 1i32..=5i32 {
                                editor.set_block_absolute(BRICK, lx, cast_y + dy, lz, None, None);
                            }
                            // Ameias do castelo
                            if (lx + lz) % 2 == 0 {
                                editor.set_block_absolute(BRICK, lx, cast_y + 6, lz, None, None);
                            }
                        }
                    }
                }
            }

            // Só nos lotes do registro de condomínios a planta sob a piscina
            // é sabidamente um embasamento ou uma torre. Fora dele, pode ser a
            // casa, com a piscina do quintal desalinhada para dentro dela (12
            // piscinas do cadastro caem em edificações de até 2 pavimentos),
            // e a piscina iria para o telhado.
            let no_condominio = element
                .tags
                .contains_key(crate::providers::condominios::CONDO_TAG);
            let multicor =
                element.tags.get("surface:colour").map(String::as_str) == Some("multicor");
            for &(x, z) in &filled_area {
                let ground_y = if args.terrain {
                    editor.get_ground_level(x, z)
                } else {
                    0
                };
                let block_type = if multicor {
                    placa_colorida(x, z)
                } else {
                    block_type
                };

                // Bloqueio de colisão com asfalto monumental, rodovias e passeios
                // reais. Piscina só cede ao LEITO de via e à planta de prédio: o
                // piso de quintal (`POLISHED_ANDESITE` do chão urbano, a laje de
                // concreto em volta) é justamente onde ela fica. Com o bloqueio
                // completo, só 14% da área das piscinas do cadastro do Guará
                // virava água no mundo (o OSM tem 871 delas).
                // Quadra e parquinho de condomínio idem: o piso urbano do lote
                // (`POLISHED_ANDESITE`) é onde eles ficam; com o bloqueio
                // completo, metade da quadra 4836 do Prime ficava no piso
                // de pedra (§76).
                let blockers: &[Block] = if block_type == WATER
                    || (no_condominio && matches!(leisure_type.as_str(), "pitch" | "playground"))
                {
                    &[BLACK_CONCRETE, POLISHED_BASALT, YELLOW_CONCRETE]
                } else {
                    &[
                        BLACK_CONCRETE,
                        POLISHED_BASALT,
                        YELLOW_CONCRETE,
                        WHITE_CONCRETE,
                        POLISHED_ANDESITE,
                        SMOOTH_STONE_SLAB,
                    ]
                };
                // Piscina e quadra dentro da planta de um prédio: no cadastro
                // do GDF elas ficam, quase sempre, sobre a laje do embasamento
                // (garagem ou térreo) — 67 das 70 piscinas dos lotes do
                // registro de condomínios caem dentro de uma edificação ou
                // projeção. Vão para a laje descoberta, quando há; sob uma
                // torre, não há onde pôr (§73). Planta sem nada construído na
                // coluna (envoltória de lote substituída pelas projeções, que
                // não é desenhada) segue o caminho do chão.
                let sob_estrutura = building_footprints.contains(x, z)
                    && ((ground_y + 1)..=(ground_y + LAJE_EMBASAMENTO_MAX))
                        .any(|y| editor.block_at_absolute(x, y, z));
                if block_type == WATER && sob_estrutura && !no_condominio {
                    continue;
                }
                if (block_type == WATER
                    || matches!(leisure_type.as_str(), "pitch" | "playground" | "sunbathing"))
                    && no_condominio
                    && sob_estrutura
                {
                    let piscina_de_cobertura = block_type == WATER
                        && filled_area.len() as f64 / (H_SCALE * H_SCALE)
                            <= PISCINA_COBERTURA_MAX_M2;
                    let laje = laje_descoberta(editor, x, ground_y, z).or_else(|| {
                        piscina_de_cobertura
                            .then(|| cobertura(editor, x, ground_y, z))
                            .flatten()
                    });
                    if let Some(laje) = laje {
                        const VIZ: [(i32, i32); 4] = [(1, 0), (-1, 0), (0, 1), (0, -1)];
                        // Vizinho sem nada na cota da água nem embaixo dela: a
                        // laje acaba ali. Uma mureta nele ficaria pendurada no
                        // ar (19 blocos no v62), então a própria célula vira a
                        // borda de concreto da piscina.
                        let na_beira = VIZ.iter().any(|&(dx, dz)| {
                            !editor.block_at_absolute(x + dx, laje, z + dz)
                                && !editor.block_at_absolute(x + dx, laje - 1, z + dz)
                        });
                        if block_type == WATER && na_beira {
                            editor.set_block_absolute(WHITE_CONCRETE, x, laje, z, None, Some(&[]));
                        } else if block_type == WATER {
                            // Fundo fechado: o bloco de baixo deixa de ser o
                            // ar do último pavimento do embasamento.
                            editor.set_block_absolute(WHITE_CONCRETE, x, laje - 1, z, None, None);
                            // A laje é do prédio (escrita antes): a lista negra
                            // vazia deixa a água tomar o lugar dela.
                            editor.set_block_absolute(WATER, x, laje, z, None, Some(&[]));
                            // Vizinho vazio na cota da água, mas apoiado (laje
                            // um pouco mais baixa): a água escorreria; uma
                            // mureta de concreto a contém. Vizinho da própria
                            // piscina, processado depois, sobrescreve a mureta.
                            for (dx, dz) in VIZ {
                                if editor.block_at_absolute(x + dx, laje - 1, z + dz) {
                                    editor.set_block_absolute(
                                        WHITE_CONCRETE,
                                        x + dx,
                                        laje,
                                        z + dz,
                                        None,
                                        None,
                                    );
                                }
                            }
                        } else {
                            editor.set_block_absolute(block_type, x, laje, z, None, Some(&[]));
                        }
                    }
                    continue;
                }
                if editor.check_for_block_absolute(x, ground_y, z, Some(blockers), None) {
                    continue;
                }

                // Gramado de parque/jardim segue o solo exposto observado
                // (clareira, trilha de terra): ver `land_cover::mapped_green_ground`.
                let fill_block = land_cover::mapped_green_ground(
                    editor.get_ground().and_then(|g| g.land_cover()),
                    x,
                    z,
                    block_type,
                );
                let lazer_de_condominio = no_condominio
                    && matches!(leisure_type.as_str(), "pitch" | "playground" | "sunbathing");
                editor.set_block_absolute(
                    fill_block,
                    x,
                    ground_y,
                    z,
                    if lazer_de_condominio {
                        Some(&[
                            GRASS_BLOCK,
                            DIRT,
                            SAND,
                            STONE,
                            GRAVEL,
                            PODZOL,
                            POLISHED_ANDESITE,
                        ])
                    } else {
                        Some(&[GRASS_BLOCK, DIRT, SAND, STONE, GRAVEL, PODZOL])
                    },
                    None,
                );

                // Lógica de profundidade para Piscinas e Lagos (Impede a água de quebrar se o chão afundar)
                if block_type == WATER {
                    editor.set_block_absolute(DIRT, x, ground_y - 1, z, None, None);
                    editor.set_block_absolute(WATER, x, ground_y, z, None, None);
                    continue;
                }

                // 🚨 CICLOVIAS E PISTAS (Escala 1.33 e Rigor Governamental)
                if leisure_type == "track" {
                    let stripe_mod = (4.0 * H_SCALE).round() as i32;
                    // Faixa amarela contínua no meio (mão dupla) para ciclovias do Guará e Plano
                    let is_center_line = if is_guara {
                        (x - cx).abs() % 4 == 0
                    } else {
                        false
                    };

                    if is_center_line {
                        editor.set_block_absolute(YELLOW_CONCRETE, x, ground_y, z, None, None);
                    } else if (x % stripe_mod == 0) && (z % 5 != 0) {
                        // Tracejado branco genérico
                        editor.set_block_absolute(WHITE_CONCRETE, x, ground_y, z, None, None);
                    }
                }

                // 🚨 PEC (Ponto de Encontro Comunitário) - Padrão Literal da NOVACAP
                if leisure_type == "fitness_station" && !building_footprints.contains(x, z) {
                    let local_x = x.abs() % 14;
                    let local_z = z.abs() % 14;

                    // Aparelhos Metálicos de Ginástica GDF (Verde e Amarelo representados por Ferro/Pedra)
                    if local_x == 2 && local_z == 2 {
                        // Simulador de Caminhada
                        editor.set_block_absolute(IRON_BARS, x, ground_y + 1, z, None, None);
                        editor.set_block_absolute(IRON_BARS, x, ground_y + 2, z, None, None);
                        editor.set_block_absolute(
                            LIGHT_WEIGHTED_PRESSURE_PLATE,
                            x,
                            ground_y + 3,
                            z,
                            None,
                            None,
                        );
                    } else if local_x == 8 && local_z == 2 {
                        // Rotação Dupla Vertical (Volante)
                        editor.set_block_absolute(IRON_BARS, x, ground_y + 1, z, None, None);
                        editor.set_block_absolute(GRINDSTONE, x, ground_y + 2, z, None, None);
                    } else if local_x == 2 && local_z == 8 {
                        // Pressão de Pernas
                        editor.set_block_absolute(STONE_STAIRS, x, ground_y + 1, z, None, None);
                        editor.set_block_absolute(IRON_BARS, x + 1, ground_y + 1, z, None, None);
                    } else if local_x > 10 && local_z > 10 {
                        // Pergolado de Sombreamento e Bancos (Clássico dos PECs de Brasília)
                        if (local_x == 11 || local_x == 13) && (local_z == 11 || local_z == 13) {
                            editor.set_block_absolute(OAK_FENCE, x, ground_y + 1, z, None, None);
                            editor.set_block_absolute(OAK_FENCE, x, ground_y + 2, z, None, None);
                            editor.set_block_absolute(OAK_FENCE, x, ground_y + 3, z, None, None);
                        }
                        if (11..=13).contains(&local_x) && (11..=13).contains(&local_z) {
                            editor.set_block_absolute(OAK_SLAB, x, ground_y + 4, z, None, None);
                        }
                        if local_x == 12 && local_z == 12 {
                            editor.set_block_absolute(OAK_STAIRS, x, ground_y + 1, z, None, None);
                            // Banco embaixo da sombra
                        }
                    }
                }

                // 🚨 PAISAGISMO ORGÂNICO (Burle Marx, UnB, Parque da Cidade)
                if matches!(leisure_type.as_str(), "park" | "garden" | "nature_reserve") {
                    let bm_noise = organic_noise_layer(&NOISE_LEISURE_MACRO, x, z, 0.05); // Densidade macro (Canteiros/Bosques)
                    let micro_noise = organic_noise_layer(&NOISE_LEISURE_MICRO, x, z, 0.2); // Densidade fina (Flores/Árvores isoladas)

                    let mut tile_rng = coord_rng(x, ground_y, z, element.id);
                    // Árvore de paisagismo é heurística: com ortofoto, só onde
                    // ela mostra copa (`land_cover::allows_heuristic_tree`).
                    let tree_ok = land_cover::allows_heuristic_tree(
                        editor.get_ground().and_then(|g| g.land_cover()),
                        x,
                        z,
                    );
                    let random_roll = tile_rng.random_range(0..1000);

                    if is_cristais {
                        // Praça dos Cristais: Cactáceas, areia e lagos angulares
                        if bm_noise > 0.6 && !building_footprints.contains(x, z) {
                            editor.set_block_absolute(SAND, x, ground_y, z, None, None);
                            if micro_noise > 0.8 {
                                editor.set_block_absolute(CACTUS, x, ground_y + 1, z, None, None);
                            }
                        } else if bm_noise < 0.15 && !building_footprints.contains(x, z) {
                            editor.set_block_absolute(DIRT, x, ground_y - 1, z, None, None);
                            editor.set_block_absolute(WATER, x, ground_y, z, None, None);
                            if random_roll < 50 {
                                editor.set_block_absolute(LILY_PAD, x, ground_y + 1, z, None, None);
                                // Vitórias-régias
                            }
                        }
                    } else if is_burle_marx && bm_noise > 0.5 {
                        // Maciços de Burle Marx (Ilhas curvas de cor intensa)
                        if micro_noise > 0.4 && !building_footprints.contains(x, z) {
                            let flower = if (x ^ z) % 4 == 0 {
                                PINK_TULIP
                            } else if (x ^ z) % 4 == 1 {
                                ALLIUM
                            } else if (x ^ z) % 4 == 2 {
                                RED_TULIP
                            } else {
                                ORANGE_TULIP
                            };
                            editor.set_block_absolute(
                                flower,
                                x,
                                ground_y + 1,
                                z,
                                Some(&[AIR]),
                                None,
                            );
                        }
                    } else if is_unb {
                        // Campus da UnB: Gramados abertos (Minhocão), terra vermelha, Ipês esparsos
                        if bm_noise > 0.7
                            && micro_noise > 0.8
                            && tree_ok
                            && !building_footprints.contains(x, z)
                        {
                            Tree::create(editor, (x, ground_y + 1, z), Some(building_footprints));
                        } else if bm_noise < 0.2 {
                            editor.set_block_absolute(
                                COARSE_DIRT,
                                x,
                                ground_y,
                                z,
                                Some(&[GRASS_BLOCK]),
                                None,
                            ); // Caminhos de terra
                        }
                    } else if is_parque_da_cidade {
                        // Parque da Cidade: Bosques de pinheiros e grandes gramados
                        if bm_noise > 0.6
                            && micro_noise > 0.85
                            && tree_ok
                            && !building_footprints.contains(x, z)
                        {
                            Tree::create(editor, (x, ground_y + 1, z), Some(building_footprints));
                        }
                    } else {
                        // Parques Genéricos e Áreas Verdes de Superquadra
                        // Substitui o "random_roll < 3" antigo por uma lógica de bosque (Noise)
                        if bm_noise > 0.75 {
                            // Zona densa (Bosque)
                            if micro_noise > 0.6 && tree_ok && !building_footprints.contains(x, z) {
                                Tree::create(
                                    editor,
                                    (x, ground_y + 1, z),
                                    Some(building_footprints),
                                );
                            } else {
                                editor.set_block_absolute(
                                    PODZOL,
                                    x,
                                    ground_y,
                                    z,
                                    Some(&[GRASS_BLOCK]),
                                    None,
                                );
                                editor.set_block_absolute(
                                    TALL_GRASS,
                                    x,
                                    ground_y + 1,
                                    z,
                                    Some(&[AIR]),
                                    None,
                                );
                            }
                        } else if bm_noise < 0.3 && micro_noise > 0.9 {
                            // Árvores solitárias no gramado
                            if tree_ok && !building_footprints.contains(x, z) {
                                Tree::create(
                                    editor,
                                    (x, ground_y + 1, z),
                                    Some(building_footprints),
                                );
                            }
                        }
                    }
                }

                // 🚨 PARQUINHOS DE SUPERQUADRA E SATÉLITES
                if matches!(leisure_type.as_str(), "playground" | "recreation_ground")
                    && !is_ana_lidia
                {
                    let mut tile_rng = coord_rng(x, ground_y, z, element.id);
                    let play_roll = tile_rng.random_range(0..5000);

                    // 🚨 CORREÇÃO DOS INTERVALOS (Exclusivos para Inclusivos)
                    match play_roll {
                        0..=5 => {
                            // Gangorra clássica de madeira
                            for dx in -1i32..=1i32 {
                                editor.set_block_absolute(
                                    DARK_OAK_SLAB,
                                    x + dx,
                                    ground_y + 1,
                                    z,
                                    None,
                                    None,
                                );
                            }
                            editor.set_block_absolute(OAK_FENCE, x, ground_y, z, None, None);
                        }
                        6..=10 => {
                            // Trepa-trepa (Gaiola de Ferro clássica)
                            for dy in 1i32..=3i32 {
                                editor.set_block_absolute(
                                    IRON_BARS,
                                    x,
                                    ground_y + dy,
                                    z,
                                    None,
                                    None,
                                );
                                editor.set_block_absolute(
                                    IRON_BARS,
                                    x + 1,
                                    ground_y + dy,
                                    z,
                                    None,
                                    None,
                                );
                                editor.set_block_absolute(
                                    IRON_BARS,
                                    x,
                                    ground_y + dy,
                                    z + 1,
                                    None,
                                    None,
                                );
                            }
                        }
                        11..=12 => {
                            // Banco de concreto clássico do DF ao redor do parquinho
                            editor.set_block_absolute(
                                SMOOTH_STONE_SLAB,
                                x,
                                ground_y + 1,
                                z,
                                None,
                                None,
                            );
                            editor.set_block_absolute(
                                SMOOTH_STONE_SLAB,
                                x + 1,
                                ground_y + 1,
                                z,
                                None,
                                None,
                            );
                        }
                        _ => {}
                    }
                }
            }

            // 🚨 Quadras esportivas: marcação por modalidade, traves/cestas/redes,
            // alambrado e iluminação sobre o piso recém-preenchido (ver `sports.rs`).
            if let Some(kind) = pitch_kind {
                sports::generate_pitch(editor, element, &filled_area, kind, building_footprints);
            }
            // Parquinho de condomínio (registro, §75): o sorteio por bloco
            // acima dá ~0,3 % de brinquedo por bloco, e um parquinho de
            // 40 m² saía vazio. Este tem o conjunto que se vê nas fotos.
            if leisure_type == "playground" && no_condominio {
                parquinho_condominio(editor, element, building_footprints);
            }
            if leisure_type == "sunbathing" && no_condominio {
                guarda_sois(editor, element, building_footprints);
            }
        }
    }
}

pub fn generate_leisure_from_relation(
    editor: &mut WorldEditor,
    rel: &ProcessedRelation,
    args: &Args,
    flood_fill_cache: &FloodFillCache,
    building_footprints: &BuildingFootprintBitmap,
) {
    if let Some(leisure) = rel.tags.get("leisure") {
        // Piscina com furo: no cadastro do GDF, 3 piscinas são anéis (canal em
        // volta de uma ilha de jardim, Ilhas Maurício) e chegam como
        // multipolígono; antes a relação de piscina era ignorada e nenhuma
        // das três era desenhada (§75).
        if matches!(
            leisure.as_str(),
            "park"
                | "nature_reserve"
                | "garden"
                | "recreation_ground"
                | "pitch"
                | "track"
                | "swimming_pool"
        ) {
            // O furo (inner) fica fora: o campo dentro da pista de corrida, a
            // ilha dentro da piscina.
            let inners: Vec<Vec<(i32, i32)>> = rel
                .members
                .iter()
                .filter(|m| m.role == ProcessedMemberRole::Inner)
                .map(|m| m.way.nodes.iter().map(|n| (n.x, n.z)).collect())
                .collect();
            for member in &rel.members {
                if member.role == ProcessedMemberRole::Outer {
                    let way_with_rel_tags = ProcessedWay {
                        id: member.way.id,
                        nodes: member.way.nodes.clone(),
                        tags: rel.tags.clone(), // Repassa as tags da relação (nome do parque, etc)
                    };
                    let area = (!inners.is_empty()).then(|| {
                        scanline_fill_complex(
                            &ComplexPolygon {
                                outer: member.way.nodes.iter().map(|n| (n.x, n.z)).collect(),
                                inners: inners.clone(),
                            },
                            args.timeout.as_ref(),
                        )
                    });
                    generate_leisure_area(
                        editor,
                        &way_with_rel_tags,
                        args,
                        flood_fill_cache,
                        building_footprints,
                        area,
                    );
                }
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::coordinate_system::cartesian::XZBBox;
    use crate::coordinate_system::geographic::LLBBox;
    use crate::ground::Ground;
    use std::sync::Arc;

    /// Laje de um embasamento de 2 pavimentos: o topo dele é a laje
    /// descoberta; sob a torre que sobe da laje, e em chão livre, não há.
    #[test]
    fn laje_descoberta_acha_o_embasamento_e_recusa_a_torre() {
        let xzbbox = XZBBox::new(0, 511, 0, 511);
        let llbbox = LLBBox::new(-15.83, -47.98, -15.82, -47.97).unwrap();
        let mut editor = WorldEditor::new(std::env::temp_dir(), &xzbbox, llbbox);
        editor.set_ground(Arc::new(Ground::new_flat(-62)));
        editor.set_active_region(0, 0);
        // Embasamento: piso no chão e laje 6 blocos acima, em x 0..10.
        for x in 0..10 {
            editor.set_block_absolute(SMOOTH_STONE, x, -62, 0, None, None);
            editor.set_block_absolute(SMOOTH_STONE, x, -56, 0, None, None);
        }
        // Torre sobre a laje em x 0..3: pavimentos a cada 3 blocos.
        for x in 0..3 {
            for y in (-53..=-30).step_by(3) {
                editor.set_block_absolute(SMOOTH_STONE, x, y, 0, None, None);
            }
        }
        assert_eq!(laje_descoberta(&editor, 5, -62, 0), Some(-56));
        assert_eq!(laje_descoberta(&editor, 1, -62, 0), None, "sob a torre");
        assert_eq!(laje_descoberta(&editor, 20, -62, 0), None, "chão livre");
    }
}

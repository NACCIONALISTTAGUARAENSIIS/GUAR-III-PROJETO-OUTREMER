#![allow(unused)]

use crate::block_definitions::*;
use crate::deterministic_rng::coord_rng;
use crate::floodfill_cache::BuildingFootprintBitmap;
use crate::land_cover::{self, CoverageGrid, GalleryForest};
use crate::world_editor::WorldEditor;
use noise::{NoiseFn, OpenSimplex};
use once_cell::sync::Lazy;
use rand::rngs::SmallRng;
use rand::{Rng, SeedableRng};
use std::collections::HashMap;
use std::f64::consts::PI;
// 🚨 Ingestão do Autômato Botânico e Matrizes do Cerrado
use crate::providers::raster_provider::RasterProvider;
use crate::providers::vegetation_provider::{
    BIOME_CAMPO_RUPESTRE, BIOME_CAMPO_SUJO, BIOME_CERRADAO, BIOME_CERRADO_SS, BIOME_MATA_GALERIA,
    BIOME_NONE, BIOME_VEREDA, MASK_APP_SICAR,
};

type Coord = (i32, i32, i32);

// =====================================================
// CONSTANTES DE BLOCOS EXTRAS (Cerrado e Builder Specs)
// =====================================================
pub const SHORT_GRASS: Block = Block::new(29);
pub const POLISHED_BASALT: Block = Block::new(56); // Usado para casca podre/escura na base do tronco
pub const STRIPPED_DARK_OAK_LOG: Block = Block::new(20); // Variação de casca lisa
pub const BROWN_MUSHROOM_BLOCK: Block = Block::new(99);

// YELLOW_TERRACOTTA, WHITE_TERRACOTTA, ORANGE_TERRACOTTA e MOSS_CARPET vêm de block_definitions
// (via `use crate::block_definitions::*` acima). Não redefinir aqui — redefini-los como o
// mesmo Block::new(159) fazia Ipê Amarelo/Branco e Flamboyant renderizarem idênticos.
pub const PINK_TERRACOTTA: Block = MAGENTA_CONCRETE; // Ipê Roxo (não existe terracota rosa na paleta)
pub const YELLOW_CARPET: Block = Block::new(171); // Folhas caídas de Ipê Amarelo

// =====================================================
// ESCALAS E RUÍDO (CERRADO PROCEDURAL)
// =====================================================
const HORIZONTAL_SCALE: f64 = 1.0 / 33.0;
const VERTICAL_SCALE: f64 = 1.0 / 15.0;
const GOV_V_SCALE: f64 = 1.15; // Rigor Vertical Governamental
const GOV_H_SCALE: f64 = 1.33; // 🚨 BESM-6: Distorção Horizontal Anisotrópica

static NOISE_TERRAIN: Lazy<OpenSimplex> = Lazy::new(|| OpenSimplex::new(4242));
static NOISE_DENSITY: Lazy<OpenSimplex> = Lazy::new(|| OpenSimplex::new(8888));
static NOISE_SPECIES: Lazy<OpenSimplex> = Lazy::new(|| OpenSimplex::new(1919));
static NOISE_JITTER: Lazy<OpenSimplex> = Lazy::new(|| OpenSimplex::new(7777));
static NOISE_BARK: Lazy<OpenSimplex> = Lazy::new(|| OpenSimplex::new(3131));

// =====================================================
// 🚨 BESM-6: VOXELIZAÇÃO LOCAL DETERMINÍSTICA
// Matrizes de copa calculadas em tempo de execução via equações
// de elipsoide, respeitando matematicamente o GOV_H_SCALE e GOV_V_SCALE.
// =====================================================

struct CanopyPatterns {
    round_1: Vec<Coord>,
    round_2: Vec<Coord>,
    round_3: Vec<Coord>,
}

static CANOPY_CACHE: Lazy<CanopyPatterns> = Lazy::new(|| {
    let mut build_round = |r: f64| -> Vec<Coord> {
        let mut coords = Vec::new();
        // Os raios base originais expandidos pela matriz afim
        let rx = (r * GOV_H_SCALE).round() as i32;
        let rz = r.round() as i32;

        for x in -rx..=rx {
            for z in -rz..=rz {
                // Equação da elipse: (x^2 / a^2) + (z^2 / b^2) <= 1
                let a = rx as f64 + 0.5; // +0.5 suaviza a quantização Voxel
                let b = rz as f64 + 0.5;
                if (x as f64 * x as f64) / (a * a) + (z as f64 * z as f64) / (b * b) <= 1.0 {
                    coords.push((x, 0, z));
                }
            }
        }
        coords
    };

    CanopyPatterns {
        round_1: build_round(2.0),
        round_2: build_round(3.0),
        round_3: build_round(4.0),
    }
});

// Volumes de preenchimento do caule central
const OAK_LEAVES_FILL: [(Coord, Coord); 5] = [
    ((-1, 3, 0), (-1, 9, 0)),
    ((1, 3, 0), (1, 9, 0)),
    ((0, 3, -1), (0, 9, -1)),
    ((0, 3, 1), (0, 9, 1)),
    ((0, 9, 0), (0, 10, 0)),
];

const DARK_OAK_LEAVES_FILL: [(Coord, Coord); 5] = [
    ((-1, 3, 0), (-1, 6, 0)),
    ((1, 3, 0), (1, 6, 0)),
    ((0, 3, -1), (0, 6, -1)),
    ((0, 3, 1), (0, 6, 1)),
    ((0, 6, 0), (0, 7, 0)),
];

const ACACIA_LEAVES_FILL: [(Coord, Coord); 5] = [
    ((-1, 5, 0), (-1, 8, 0)),
    ((1, 5, 0), (1, 8, 0)),
    ((0, 5, -1), (0, 8, -1)),
    ((0, 5, 1), (0, 8, 1)),
    ((0, 8, 0), (0, 9, 0)),
];

// =====================================================
// LÓGICA DE ÁRVORE INDIVIDUAL E ORGÂNICA
// =====================================================

fn round(
    editor: &mut WorldEditor,
    material: Block,
    (x, y, z): Coord,
    block_pattern: &[Coord],
    blacklist: &[Block],
) {
    for (i, j, k) in block_pattern {
        let px = x + i;
        let py = y + j;
        let pz = z + k;

        // 🚨 Soft Canopy Check: Apenas planta a folha se não invadir os prédios
        if !editor.check_for_block_absolute(px, py, pz, Some(blacklist), None) {
            editor.set_block_absolute(material, px, py, pz, None, None);
        }
    }
}

#[derive(Clone, Copy, PartialEq)]
pub enum TreeType {
    Oak,
    DarkOak,
    Acacia,
    Birch,  // 🚨 BESM-6: Fallback para OSM parks
    Spruce, // 🚨 BESM-6: Fallback para OSM parks
    // Espécies catalogadas da NOVACAP / DF
    IpeAmarelo,
    IpeRoxo,
    IpeBranco,
    Buriti,     // Palmeira de Vereda
    Sucupira,   // Tronco muito retorcido
    Copaiba,    // Copa grande e arredondada
    Pequi,      // Casca grossa e corticeira, copa larga e densa
    Barbatimao, // Arbusto/sub-bosque, copa rala e baixa
    Angico,     // Leguminosa alta, copa esparsa e plumosa
    Jatoba,     // Tronco robusto, copa densa e escura
    Baru,       // Leguminosa de copa larga e achatada
    Aroeira,    // Perene de copa densa e compacta, madeira avermelhada
    Cagaita,    // Pequeno porte, folhagem clara
    Gameleira,  // Figueira de Mata de Galeria: gigante, copa densa e larga
}

pub struct Tree<'a> {
    log_block: Block,
    twig_block: Block, // Fences simulando galhos
    log_height: i32,
    leaves_block: Block,
    leaves_fill: &'a [(Coord, Coord)],
    round_ranges: [Vec<i32>; 3],
}

impl Tree<'_> {
    /// 🚨 BESM-6: Interceptor de Dados Reais do Provedor (NOVACAP CSV)
    pub fn create_from_provider(
        editor: &mut WorldEditor,
        (x, y, z): Coord,
        tags: &HashMap<String, String>,
        building_footprints: Option<&BuildingFootprintBitmap>,
    ) {
        let species = tags
            .get("species")
            .or_else(|| tags.get("csv:especie"))
            .map(|s: &String| s.to_lowercase())
            .unwrap_or_default();

        let tree_type = if species.contains("ipê amarelo")
            || species.contains("tabebuia alba")
            || species.contains("handroanthus albus")
        {
            TreeType::IpeAmarelo
        } else if species.contains("ipê roxo")
            || species.contains("ipê rosa")
            || species.contains("handroanthus impetiginosus")
        {
            TreeType::IpeRoxo
        } else if species.contains("ipê branco") || species.contains("tabebuia roseoalba") {
            TreeType::IpeBranco
        } else if species.contains("buriti")
            || species.contains("mauritia flexuosa")
            // Palmeira ornamental (registro de condomínios): o mesmo porte de
            // palmeira, sem modelo próprio.
            || species.contains("palmeira")
        {
            TreeType::Buriti
        } else if species.contains("sucupira") || species.contains("pterodon") {
            TreeType::Sucupira
        } else if species.contains("copaíba") || species.contains("copaifera") {
            TreeType::Copaiba
        } else if species.contains("flamboyant") {
            TreeType::Acacia
        } else if species.contains("pequi") || species.contains("caryocar") {
            TreeType::Pequi
        } else if species.contains("barbatimão")
            || species.contains("barbatimao")
            || species.contains("stryphnodendron")
        {
            TreeType::Barbatimao
        } else if species.contains("angico") || species.contains("anadenanthera") {
            TreeType::Angico
        } else if species.contains("jatobá")
            || species.contains("jatoba")
            || species.contains("hymenaea")
        {
            TreeType::Jatoba
        } else if species.contains("baru") || species.contains("dipteryx") {
            TreeType::Baru
        } else if species.contains("aroeira")
            || species.contains("myracrodruon")
            || species.contains("astronium")
        {
            TreeType::Aroeira
        } else if species.contains("cagaita") || species.contains("eugenia dysenterica") {
            TreeType::Cagaita
        } else if species.contains("gameleira") || species.contains("ficus") {
            TreeType::Gameleira
        } else {
            let mut rng = coord_rng(x, y, z, 0);
            match rng.random_range(1..=20) {
                1..=6 => TreeType::Oak,
                7..=11 => TreeType::DarkOak,
                12..=15 => TreeType::Acacia,
                16..=17 => TreeType::Pequi,
                18 => TreeType::Angico,
                19 => TreeType::Jatoba,
                _ => TreeType::Baru,
            }
        };

        let height_override = tags
            .get("height")
            .and_then(|h| h.trim_end_matches('m').trim().parse::<f64>().ok());
        Self::create_of_type_with_height(
            editor,
            (x, y, z),
            tree_type,
            height_override,
            building_footprints,
        );
    }

    pub fn create(
        editor: &mut WorldEditor,
        (x, y, z): Coord,
        building_footprints: Option<&BuildingFootprintBitmap>,
    ) {
        let mut rng = coord_rng(x, y, z, 0);
        let tree_type = match rng.random_range(1..=20) {
            1..=6 => TreeType::Oak,
            7..=11 => TreeType::DarkOak,
            12..=15 => TreeType::Acacia,
            16..=17 => TreeType::Pequi,
            18 => TreeType::Angico,
            19 => TreeType::Jatoba,
            _ => TreeType::Baru,
        };
        Self::create_of_type_with_height(editor, (x, y, z), tree_type, None, building_footprints);
    }

    pub fn create_of_type(
        editor: &mut WorldEditor,
        (x, y, z): Coord,
        tree_type: TreeType,
        building_footprints: Option<&BuildingFootprintBitmap>,
    ) {
        Self::create_of_type_with_height(editor, (x, y, z), tree_type, None, building_footprints);
    }

    pub fn create_of_type_with_height(
        editor: &mut WorldEditor,
        (x, y, z): Coord,
        tree_type: TreeType,
        height_override: Option<f64>,
        building_footprints: Option<&BuildingFootprintBitmap>,
    ) {
        if let Some(footprints) = building_footprints {
            if footprints.contains(x, z) {
                return;
            }
        }

        let ground_y = if editor.get_ground().is_some() {
            editor.get_ground_level(x, z)
        } else {
            y
        };

        // 🚨 A semente só pega em SOLO NATURAL (lista positiva), nunca sobre
        // asfalto, calçada, piso de prédio, quadra, ballast ou água. A regra
        // antiga era uma lista negativa de blocos proibidos e deixava passar
        // tudo que não estivesse nela (andesito de calçada, cascalho, laje) —
        // era por aí que as árvores de `landuse`, `natural=wood` e da nuvem
        // LiDAR (que não distingue copa de telhado) brotavam no meio da rua.
        // Coluna ainda sem bloco (região vizinha, só no Halo) é terreno por
        // vir: permitida, senão as copas de borda de região sumiam.
        if editor.block_at_absolute(x, ground_y, z)
            && !editor.check_for_block_absolute(x, ground_y, z, Some(NATURAL_GROUND), None)
        {
            return;
        }

        // Blocos de estrutura que a COPA não pode invadir ao crescer (as
        // conferências laterais/radiculares abaixo continuam usando a lista).
        let mut blacklist: Vec<Block> = Vec::new();
        blacklist.extend(Self::get_building_wall_blocks());
        blacklist.extend(Self::get_building_floor_blocks());
        blacklist.extend(Self::get_structural_blocks());
        blacklist.extend(Self::get_functional_blocks());
        blacklist.push(WATER);
        blacklist.push(BLACK_CONCRETE);
        blacklist.push(YELLOW_CONCRETE);
        blacklist.push(WHITE_CONCRETE);
        blacklist.push(RED_CONCRETE);
        blacklist.push(POLISHED_BASALT);

        let mut tree = Self::get_tree(tree_type);
        let mut rng = coord_rng(x, ground_y, z, 0);

        if let Some(h) = height_override {
            tree.log_height = (h * GOV_V_SCALE).round() as i32;
        } else {
            tree.log_height = (tree.log_height as f64 * GOV_V_SCALE).round() as i32;
            tree.log_height += rng.random_range(-2..=2);
        }

        let is_old_tree = tree.log_height > 10;
        let is_twisted = tree_type == TreeType::Sucupira
            || tree_type == TreeType::Acacia
            || tree_type == TreeType::Barbatimao
            || tree_type == TreeType::Pequi;

        if tree_type == TreeType::Buriti {
            editor.fill_column_absolute(
                JUNGLE_LOG,
                x,
                z,
                ground_y,
                ground_y + tree.log_height,
                true,
            );
            for dy in -2i32..=1i32 {
                for dx in -2i32..=2i32 {
                    for dz in -2i32..=2i32 {
                        // 🚨 Tipagem explícita pura para aniquilar ambiguidade E0689
                        let dx_i: i32 = dx;
                        let dz_i: i32 = dz;

                        let in_canopy_radius = (dx_i.abs() + dz_i.abs() <= 3 && dy != -2)
                            || (dx_i.abs() + dz_i.abs() == 1 && dy == -2);

                        if in_canopy_radius
                            && !editor.check_for_block_absolute(
                                x + dx,
                                ground_y + tree.log_height + dy,
                                z + dz,
                                Some(&blacklist),
                                None,
                            )
                        {
                            editor.set_block_absolute(
                                JUNGLE_LEAVES,
                                x + dx,
                                ground_y + tree.log_height + dy,
                                z + dz,
                                None,
                                None,
                            );
                        }
                    }
                }
            }

            // 🚨 Saia de frondes secas: buritis reais sempre têm folhas mortas
            // pendendo logo abaixo da coroa verde. Anel esparso, mais largo e
            // mais baixo que a copa, para simular o pendor natural.
            for dx in -3i32..=3i32 {
                for dz in -3i32..=3i32 {
                    let dist = dx.abs() + dz.abs();
                    if (2..=4).contains(&dist) && rng.random_bool(0.35) {
                        let fx = x + dx;
                        let fz = z + dz;
                        let fy = ground_y + tree.log_height - 3;
                        if !editor.check_for_block_absolute(fx, fy, fz, Some(&blacklist), None) {
                            editor.set_block_absolute(HAY_BALE, fx, fy, fz, None, None);
                        }
                    }
                }
            }
            return;
        }

        // Topo da copa (acima do chão, já na escala vertical). O tronco sobe
        // até `log_height - 1`; quando passa da copa — a copaíba e o jatobá
        // têm tronco de 10 (×1,15, ±2) e copa até 10, e uma altura medida
        // (`height`) pode dar mais —, o tronco e os galhos furavam o topo e,
        // de cima, a mata saía salpicada de madeira (8,7% do topo na galeria
        // do Córrego Guará). A copa sobe junto com o tronco, e galho e graveto
        // ficam abaixo do topo dela.
        let crown_top = tree
            .round_ranges
            .iter()
            .flatten()
            .copied()
            .chain(tree.leaves_fill.iter().map(|(_, (_, j2, _))| *j2))
            .map(|o| (o as f64 * GOV_V_SCALE).round() as i32)
            .max()
            .unwrap_or(0);
        let crown_lift = (tree.log_height + 1 - crown_top).max(0);
        let wood_ceiling = ground_y + crown_top + crown_lift - 1;

        // 🚨 BESM-6 TWEAK: Center of Mass Shift (Simulação Rápida de Fototropismo O(1))
        // Verifica se há paredes nos eixos cardeais num raio de 4 blocos na altura H=2.
        // Se houver, a árvore tomba todo o seu esqueleto pro lado oposto, tirando
        // a copa da colisão estúpida.
        let mut drift_offset_x = 0;
        let mut drift_offset_z = 0;

        let check_h = ground_y + 2;
        if editor.check_for_block_absolute(x + 4, check_h, z, Some(&blacklist), None) {
            drift_offset_x = -1;
        }
        if editor.check_for_block_absolute(x - 4, check_h, z, Some(&blacklist), None) {
            drift_offset_x = 1;
        }
        if editor.check_for_block_absolute(x, check_h, z + 4, Some(&blacklist), None) {
            drift_offset_z = -1;
        }
        if editor.check_for_block_absolute(x, check_h, z - 4, Some(&blacklist), None) {
            drift_offset_z = 1;
        }

        let root_radius: i32 = if is_old_tree { 2 } else { 1 };

        for dy in -2i32..=1i32 {
            for offset_x in -root_radius..=root_radius {
                for offset_z in -root_radius..=root_radius {
                    if offset_x == 0 && offset_z == 0 {
                        continue;
                    }

                    // 🚨 Tipagem estrita: declarando explicitamente como i32 para aniquilar ambiguidade do abs()
                    let dx: i32 = offset_x;
                    let dz: i32 = offset_z;
                    let dist = dx.abs() + dz.abs();

                    let radius_check = if dy < 0 { root_radius + 1 } else { root_radius };

                    if dist <= radius_check && rng.random_bool(0.65) {
                        let rx = x + dx;
                        let rz = z + dz;
                        let ry = ground_y + dy;

                        let root_block = if dy >= 0 && rng.random_bool(0.3) {
                            POLISHED_BASALT
                        } else {
                            tree.log_block
                        };

                        if dy >= 0 {
                            if !editor.check_for_block_absolute(rx, ry, rz, Some(&blacklist), None)
                            {
                                editor.set_block_absolute(root_block, rx, ry, rz, None, None);
                            }
                        } else {
                            editor.set_block_absolute(
                                root_block,
                                rx,
                                ry,
                                rz,
                                Some(&[DIRT, GRASS_BLOCK, PODZOL, COARSE_DIRT, STONE, GRAVEL]),
                                None,
                            );
                        }
                    }
                }
            }
        }

        let mut current_x = x;
        let mut current_z = z;

        for ty in 0..tree.log_height {
            let wy = ground_y + ty;

            // Entorta levemente pela Sucupira/Acacia
            if is_twisted && ty > 2 && ty < tree.log_height - 2 {
                let drift_n = NOISE_JITTER.get([x as f64 * 0.1, wy as f64 * 0.3, z as f64 * 0.1]);
                if drift_n > 0.4 {
                    current_x += 1;
                } else if drift_n < -0.4 {
                    current_x -= 1;
                }

                let drift_nz = NOISE_JITTER.get([z as f64 * 0.1, wy as f64 * 0.3, x as f64 * 0.1]);
                if drift_nz > 0.4 {
                    current_z += 1;
                } else if drift_nz < -0.4 {
                    current_z -= 1;
                }
            }

            // Aplica o Puxão de Gravidade Arquitetônico (Tira do Prédio)
            if ty > 1 {
                current_x += drift_offset_x;
                current_z += drift_offset_z;
            }

            let bark_block = if is_old_tree && ty < 4 && rng.random_bool(0.2) {
                STRIPPED_DARK_OAK_LOG
            } else {
                tree.log_block
            };
            editor.set_block_if_absent_absolute(bark_block, current_x, wy, current_z);

            if is_old_tree && ty < 3 {
                let support_b = if rng.random_bool(0.3) {
                    POLISHED_BASALT
                } else {
                    tree.log_block
                };
                if rng.random_bool(0.5)
                    && !editor.check_for_block_absolute(
                        current_x + 1,
                        wy,
                        current_z,
                        Some(&blacklist),
                        None,
                    )
                {
                    editor.set_block_if_absent_absolute(support_b, current_x + 1, wy, current_z);
                }
                if rng.random_bool(0.5)
                    && !editor.check_for_block_absolute(
                        current_x - 1,
                        wy,
                        current_z,
                        Some(&blacklist),
                        None,
                    )
                {
                    editor.set_block_if_absent_absolute(support_b, current_x - 1, wy, current_z);
                }
                if rng.random_bool(0.5)
                    && !editor.check_for_block_absolute(
                        current_x,
                        wy,
                        current_z + 1,
                        Some(&blacklist),
                        None,
                    )
                {
                    editor.set_block_if_absent_absolute(support_b, current_x, wy, current_z + 1);
                }
                if rng.random_bool(0.5)
                    && !editor.check_for_block_absolute(
                        current_x,
                        wy,
                        current_z - 1,
                        Some(&blacklist),
                        None,
                    )
                {
                    editor.set_block_if_absent_absolute(support_b, current_x, wy, current_z - 1);
                }
            }
        }

        // --- 🚨 BESM-6: L-SYSTEM COM RAYCASTING LOCAL DE OCLUSÃO ---
        if tree.log_height > 6 {
            let branch_count = rng.random_range(2..=5);
            for _ in 0..branch_count {
                let branch_y =
                    ground_y + rng.random_range((tree.log_height / 3)..tree.log_height - 1);
                let mut angle = rng.random_range(0..360) as f64 * PI / 180.0;
                let branch_len = rng.random_range(2..=5);

                let mut bx = current_x;
                let mut bz = current_z;
                let mut by = branch_y;
                let mut path_blocked = false;

                for step in 1..=branch_len {
                    // Cálculo do vetor (aplicando distorção local)
                    let next_bx =
                        current_x + (angle.cos() * step as f64 * GOV_H_SCALE).round() as i32;
                    let next_bz = current_z + (angle.sin() * step as f64).round() as i32;
                    let next_by = branch_y + (step / 2);
                    if next_by > wood_ceiling {
                        break;
                    }

                    // Raycast O(1): O galho vai bater na parede?
                    if editor.check_for_block_absolute(
                        next_bx,
                        next_by,
                        next_bz,
                        Some(&blacklist),
                        None,
                    ) {
                        // Poda orgânica: Obstáculo detectado. Aborta crescimento principal,
                        // inverte o ângulo em 180º para o lado escancarado.
                        path_blocked = true;
                        angle += PI;
                        break;
                    }

                    bx = next_bx;
                    bz = next_bz;
                    by = next_by;

                    editor.set_block_absolute(tree.log_block, bx, by, bz, None, None);

                    // Bifurcação secundária
                    if step >= branch_len - 1 || path_blocked {
                        let force_split = path_blocked;
                        if force_split || rng.random_bool(0.5) {
                            let sub_angle = angle
                                + (rng.random_range(30..60) as f64 * PI / 180.0)
                                    * if rng.random_bool(0.5) { 1.0 } else { -1.0 };
                            for sub_step in 1i32..=2i32 {
                                if by + sub_step > wood_ceiling {
                                    break;
                                }
                                let sbx = bx
                                    + (sub_angle.cos() * sub_step as f64 * GOV_H_SCALE).round()
                                        as i32;
                                let sbz = bz + (sub_angle.sin() * sub_step as f64).round() as i32;

                                if !editor.check_for_block_absolute(
                                    sbx,
                                    by + sub_step,
                                    sbz,
                                    Some(&blacklist),
                                    None,
                                ) {
                                    editor.set_block_absolute(
                                        tree.twig_block,
                                        sbx,
                                        by + sub_step,
                                        sbz,
                                        None,
                                        None,
                                    );
                                } else {
                                    break;
                                }
                            }
                        }
                    }
                }
            }
        }

        // 🚨 Ninho de João-de-barro: elemento cultural/visual comum em áreas rurais do
        // Cerrado, raro e discreto, preso ao tronco a meia-altura.
        if tree_type != TreeType::Buriti && tree.log_height > 4 && rng.random_bool(0.03) {
            let nest_y = ground_y + rng.random_range(3..tree.log_height);
            let (nest_x, nest_z) = if rng.random_bool(0.5) {
                (current_x + 1, current_z)
            } else {
                (current_x - 1, current_z)
            };
            if !editor.check_for_block_absolute(nest_x, nest_y, nest_z, Some(&blacklist), None) {
                editor.set_block_absolute(TERRACOTTA, nest_x, nest_y, nest_z, None, None);
                editor.set_block_absolute(DIRT, nest_x, nest_y - 1, nest_z, Some(&[AIR]), None);
            }
        }

        let is_ipe = tree_type == TreeType::IpeAmarelo
            || tree_type == TreeType::IpeRoxo
            || tree_type == TreeType::IpeBranco;

        // --- GERAÇÃO DA COPA (DESLOCADA DO PRÉDIO) ---
        for ((i1, j1, k1), (i2, j2, k2)) in tree.leaves_fill {
            let start_y = (*j1 as f64 * GOV_V_SCALE).round() as i32;
            let end_y = (*j2 as f64 * GOV_V_SCALE).round() as i32;

            for ly in start_y..=end_y {
                let leaf_b = if is_ipe && rng.random_bool(0.85) {
                    tree.leaves_block
                } else if is_ipe {
                    AIR
                } else {
                    tree.leaves_block
                };
                if leaf_b != AIR {
                    let dist_x = (*i1 as f64 * GOV_H_SCALE).round() as i32;
                    let px = current_x + dist_x;
                    let py = ground_y + ly + crown_lift;
                    let pz = current_z + k1;

                    if !editor.check_for_block_absolute(px, py, pz, Some(&blacklist), None) {
                        editor.set_block_if_absent_absolute(leaf_b, px, py, pz);
                    }
                }
            }
        }

        let canopy = &*CANOPY_CACHE;
        let patterns: [&[Coord]; 3] = [&canopy.round_1, &canopy.round_2, &canopy.round_3];

        for (round_range, round_pattern) in tree.round_ranges.iter().zip(patterns) {
            for offset in round_range {
                let y_scaled = (*offset as f64 * GOV_V_SCALE).round() as i32;
                let leaf_b = if is_ipe && rng.random_bool(0.85) {
                    tree.leaves_block
                } else if is_ipe {
                    AIR
                } else {
                    tree.leaves_block
                };
                if leaf_b != AIR {
                    // Copa centralizada em current_x/current_z (que já entortaram pra longe do prédio)
                    round(
                        editor,
                        leaf_b,
                        (current_x, ground_y + y_scaled + crown_lift, current_z),
                        round_pattern,
                        &blacklist,
                    );
                }
            }
        }

        // --- EFEITOS DE CHÃO (FOLHAS CAÍDAS DE IPÊ) ---
        if tree_type == TreeType::IpeAmarelo && rng.random_bool(0.6) {
            for lx in -4i32..=4i32 {
                for lz in -3i32..=3i32 {
                    // 🚨 Tipagem estrita
                    let lx_i: i32 = lx;
                    let lz_i: i32 = lz;
                    if lx_i.abs() + lz_i.abs() <= 5 && rng.random_bool(0.4) {
                        let fx = current_x + lx;
                        let fz = current_z + lz;
                        let fy = if editor.get_ground().is_some() {
                            editor.get_ground_level(fx, fz)
                        } else {
                            ground_y
                        };

                        if editor.check_for_block_absolute(
                            fx,
                            fy,
                            fz,
                            Some(&[GRASS_BLOCK, DIRT, PODZOL]),
                            None,
                        ) && editor.check_for_block_absolute(fx, fy + 1, fz, Some(&[AIR]), None)
                        {
                            editor.set_block_absolute(YELLOW_CARPET, fx, fy + 1, fz, None, None);
                        }
                    }
                }
            }
        }
    }

    fn get_tree(kind: TreeType) -> Self {
        match kind {
            TreeType::Oak | TreeType::Birch => Self {
                log_block: OAK_LOG,
                twig_block: OAK_FENCE,
                log_height: 8,
                leaves_block: OAK_LEAVES,
                leaves_fill: &OAK_LEAVES_FILL,
                round_ranges: [
                    (3..=8).rev().collect(),
                    (4..=7).rev().collect(),
                    (5..=6).rev().collect(),
                ],
            },
            TreeType::DarkOak | TreeType::Spruce => Self {
                log_block: DARK_OAK_LOG,
                twig_block: DARK_OAK_FENCE,
                log_height: 5,
                leaves_block: DARK_OAK_LEAVES,
                leaves_fill: &DARK_OAK_LEAVES_FILL,
                round_ranges: [
                    (3..=6).rev().collect(),
                    (3..=5).rev().collect(),
                    (4..=5).rev().collect(),
                ],
            },
            TreeType::Acacia | TreeType::Sucupira => Self {
                log_block: ACACIA_LOG,
                twig_block: ACACIA_FENCE,
                log_height: 6,
                leaves_block: ACACIA_LEAVES,
                leaves_fill: &ACACIA_LEAVES_FILL,
                round_ranges: [
                    (5..=8).rev().collect(),
                    (5..=7).rev().collect(),
                    (6..=7).rev().collect(),
                ],
            },
            TreeType::Copaiba => Self {
                log_block: DARK_OAK_LOG,
                twig_block: DARK_OAK_FENCE,
                log_height: 10,
                leaves_block: OAK_LEAVES,
                leaves_fill: &OAK_LEAVES_FILL,
                round_ranges: [
                    (4..=9).rev().collect(),
                    (5..=8).rev().collect(),
                    (6..=7).rev().collect(),
                ],
            },
            TreeType::IpeAmarelo => Self {
                log_block: SPRUCE_LOG,
                twig_block: SPRUCE_FENCE,
                log_height: 9,
                leaves_block: YELLOW_TERRACOTTA,
                leaves_fill: &OAK_LEAVES_FILL,
                round_ranges: [
                    (3..=8).rev().collect(),
                    (4..=7).rev().collect(),
                    (5..=6).rev().collect(),
                ],
            },
            TreeType::IpeRoxo => Self {
                log_block: SPRUCE_LOG,
                twig_block: SPRUCE_FENCE,
                log_height: 9,
                leaves_block: PINK_TERRACOTTA,
                leaves_fill: &OAK_LEAVES_FILL,
                round_ranges: [
                    (3..=8).rev().collect(),
                    (4..=7).rev().collect(),
                    (5..=6).rev().collect(),
                ],
            },
            TreeType::IpeBranco => Self {
                log_block: SPRUCE_LOG,
                twig_block: SPRUCE_FENCE,
                log_height: 8,
                leaves_block: WHITE_TERRACOTTA,
                leaves_fill: &OAK_LEAVES_FILL,
                round_ranges: [
                    (3..=8).rev().collect(),
                    (4..=7).rev().collect(),
                    (5..=6).rev().collect(),
                ],
            },
            TreeType::Buriti => Self {
                log_block: JUNGLE_LOG,
                twig_block: JUNGLE_FENCE,
                log_height: 12,
                leaves_block: JUNGLE_LEAVES,
                leaves_fill: &[],
                round_ranges: [vec![], vec![], vec![]],
            },
            TreeType::Pequi => Self {
                log_block: DARK_OAK_LOG,
                twig_block: DARK_OAK_FENCE,
                log_height: 9,
                leaves_block: OAK_LEAVES,
                leaves_fill: &OAK_LEAVES_FILL,
                round_ranges: [
                    (3..=9).rev().collect(),
                    (4..=8).rev().collect(),
                    (5..=7).rev().collect(),
                ],
            },
            TreeType::Barbatimao => Self {
                log_block: ACACIA_LOG,
                twig_block: ACACIA_FENCE,
                log_height: 4,
                leaves_block: ACACIA_LEAVES,
                leaves_fill: &DARK_OAK_LEAVES_FILL,
                round_ranges: [
                    (2..=4).rev().collect(),
                    (2..=3).rev().collect(),
                    (3..=3).rev().collect(),
                ],
            },
            TreeType::Angico => Self {
                log_block: ACACIA_LOG,
                twig_block: ACACIA_FENCE,
                log_height: 9,
                leaves_block: ACACIA_LEAVES,
                leaves_fill: &ACACIA_LEAVES_FILL,
                round_ranges: [
                    (6..=9).rev().collect(),
                    (6..=8).rev().collect(),
                    (7..=8).rev().collect(),
                ],
            },
            TreeType::Jatoba => Self {
                log_block: DARK_OAK_LOG,
                twig_block: DARK_OAK_FENCE,
                log_height: 10,
                leaves_block: DARK_OAK_LEAVES,
                leaves_fill: &OAK_LEAVES_FILL,
                round_ranges: [
                    (4..=9).rev().collect(),
                    (5..=8).rev().collect(),
                    (6..=7).rev().collect(),
                ],
            },
            TreeType::Baru => Self {
                log_block: ACACIA_LOG,
                twig_block: ACACIA_FENCE,
                log_height: 7,
                leaves_block: OAK_LEAVES,
                leaves_fill: &ACACIA_LEAVES_FILL,
                round_ranges: [
                    (5..=8).rev().collect(),
                    (5..=7).rev().collect(),
                    (6..=7).rev().collect(),
                ],
            },
            TreeType::Aroeira => Self {
                log_block: ACACIA_LOG,
                twig_block: ACACIA_FENCE,
                log_height: 7,
                leaves_block: DARK_OAK_LEAVES,
                leaves_fill: &DARK_OAK_LEAVES_FILL,
                round_ranges: [
                    (4..=7).rev().collect(),
                    (4..=6).rev().collect(),
                    (5..=6).rev().collect(),
                ],
            },
            TreeType::Cagaita => Self {
                log_block: OAK_LOG,
                twig_block: OAK_FENCE,
                log_height: 5,
                leaves_block: AZALEA_LEAVES,
                leaves_fill: &DARK_OAK_LEAVES_FILL,
                round_ranges: [
                    (3..=5).rev().collect(),
                    (3..=4).rev().collect(),
                    (4..=4).rev().collect(),
                ],
            },
            TreeType::Gameleira => Self {
                log_block: JUNGLE_LOG,
                twig_block: JUNGLE_FENCE,
                log_height: 13,
                leaves_block: JUNGLE_LEAVES,
                leaves_fill: &OAK_LEAVES_FILL,
                round_ranges: [
                    (9..=13).rev().collect(),
                    (9..=12).rev().collect(),
                    (10..=11).rev().collect(),
                ],
            },
        }
    }

    fn get_building_wall_blocks() -> Vec<Block> {
        vec![
            BLACKSTONE,
            BLACK_TERRACOTTA,
            BRICK,
            BROWN_CONCRETE,
            BROWN_TERRACOTTA,
            DEEPSLATE_BRICKS,
            END_STONE_BRICKS,
            GRAY_CONCRETE,
            GRAY_TERRACOTTA,
            LIGHT_BLUE_TERRACOTTA,
            LIGHT_GRAY_CONCRETE,
            MUD_BRICKS,
            NETHER_BRICK,
            NETHERITE_BLOCK,
            POLISHED_ANDESITE,
            POLISHED_BLACKSTONE,
            POLISHED_BLACKSTONE_BRICKS,
            POLISHED_DEEPSLATE,
            POLISHED_GRANITE,
            QUARTZ_BLOCK,
            QUARTZ_BRICKS,
            SANDSTONE,
            SMOOTH_SANDSTONE,
            SMOOTH_STONE,
            STONE_BRICKS,
            WHITE_CONCRETE,
            WHITE_TERRACOTTA,
            ORANGE_TERRACOTTA,
            BLUE_TERRACOTTA,
            YELLOW_TERRACOTTA,
            BLACK_CONCRETE,
            GRAY_CONCRETE,
            RED_CONCRETE,
            LIME_CONCRETE,
            CYAN_CONCRETE,
            LIGHT_BLUE_CONCRETE,
            BLUE_CONCRETE,
            PURPLE_CONCRETE,
            MAGENTA_CONCRETE,
            RED_TERRACOTTA,
        ]
    }

    fn get_building_floor_blocks() -> Vec<Block> {
        vec![
            GRAY_CONCRETE,
            LIGHT_GRAY_CONCRETE,
            WHITE_CONCRETE,
            SMOOTH_STONE,
            POLISHED_ANDESITE,
            STONE_BRICKS,
        ]
    }

    fn get_structural_blocks() -> Vec<Block> {
        vec![
            OAK_FENCE,
            COBBLESTONE_WALL,
            ANDESITE_WALL,
            STONE_BRICK_WALL,
            OAK_STAIRS,
            OAK_SLAB,
            STONE_BLOCK_SLAB,
            STONE_BRICK_SLAB,
            RAIL,
            RAIL_NORTH_SOUTH,
            RAIL_EAST_WEST,
            OAK_DOOR,
            OAK_TRAPDOOR,
            LADDER,
        ]
    }

    fn get_functional_blocks() -> Vec<Block> {
        vec![
            CHEST,
            CRAFTING_TABLE,
            FURNACE,
            ANVIL,
            BREWING_STAND,
            NOTE_BLOCK,
            BOOKSHELF,
            CAULDRON,
            SIGN,
            BEDROCK,
            IRON_BARS,
            IRON_BLOCK,
            SCAFFOLDING,
            GLASS,
            WHITE_STAINED_GLASS,
            GRAY_STAINED_GLASS,
            LIGHT_GRAY_STAINED_GLASS,
            BROWN_STAINED_GLASS,
            CYAN_STAINED_GLASS,
            BLUE_STAINED_GLASS,
            LIGHT_BLUE_STAINED_GLASS,
            TINTED_GLASS,
            WHITE_CARPET,
            RED_CARPET,
        ]
    }
}

// =====================================================
// GERAÇÃO PROCEDURAL DE FLORESTAS E TRONCOS CAÍDOS
// =====================================================

/// Raio (blocos) em torno de um prédio onde a mata ambiente não nasce, para a
/// copa não atravessar parede nem sombrear a fachada.
const BUILDING_CLEARANCE: i32 = 2;

/// Verdadeiro se a coluna `(x, z)` é chão NATURAL e NÃO MAPEADO — o único lugar
/// onde a floresta ambiente do Cerrado pode nascer:
///
/// * superfície de `GRASS_BLOCK` (o chão-base do mundo; qualquer gerador que já
///   passou por ali deixou outra superfície: asfalto, calçada, terra batida,
///   areia, água, farmland, podzol de cemitério, andesito urbano...);
/// * fora de qualquer área mapeada (`mapped_areas`: uso do solo, lazer,
///   amenidades, natureza, água, pátios — ver
///   `FloodFillCache::collect_mapped_area_coverage`);
/// * a mais de `BUILDING_CLEARANCE` blocos de qualquer prédio.
///
/// Antes a regra era o inverso (uma lista curta de superfícies PROIBIDAS), e a
/// mata brotava em quintais de quadra residencial, campos de futebol,
/// estacionamentos de terra, cemitérios e pátios industriais.
/// Superfícies em que uma árvore pode nascer (ver `Tree::create_of_type_with_height`).
pub const NATURAL_GROUND: &[Block] = &[GRASS_BLOCK, DIRT, COARSE_DIRT, PODZOL, SAND, MOSS_BLOCK];

pub fn is_wild_ground(
    editor: &WorldEditor,
    x: i32,
    ground_y: i32,
    z: i32,
    mapped_areas: Option<&BuildingFootprintBitmap>,
    building_footprints: Option<&BuildingFootprintBitmap>,
) -> bool {
    if let Some(areas) = mapped_areas {
        if areas.contains(x, z) {
            return false;
        }
    }
    if let Some(footprints) = building_footprints {
        for dx in -BUILDING_CLEARANCE..=BUILDING_CLEARANCE {
            for dz in -BUILDING_CLEARANCE..=BUILDING_CLEARANCE {
                if footprints.contains(x + dx, z + dz) {
                    return false;
                }
            }
        }
    }
    editor.check_for_block_absolute(x, ground_y, z, Some(&[GRASS_BLOCK]), None)
}

/// Na faixa de domínio viária (`road_verges`, ver
/// `FloodFillCache::collect_road_verge_coverage`), fração dos pontos que a
/// floresta ambiente plantaria que de fato recebem árvore: ~1 árvore a cada
/// 10 × 10 blocos, o espaçamento do plantio solto das margens do DF.
const ROAD_VERGE_TREE_CHANCE: f64 = 0.02;

/// Tudo o que a floresta ambiente consulta além do próprio mundo: bitmaps
/// pré-computados do bbox inteiro e a cobertura observada.
pub struct AmbientContext<'a> {
    pub building_footprints: Option<&'a BuildingFootprintBitmap>,
    /// Áreas mapeadas (qualquer uso): a floresta ambiente não entra, salvo o
    /// que a cobertura observada autoriza (ver `generate_chunk`).
    pub mapped_areas: Option<&'a BuildingFootprintBitmap>,
    /// Faixa de domínio das vias (margem roçada).
    pub road_verges: Option<&'a BuildingFootprintBitmap>,
    /// Parques, gramados e vegetação `natural=*` mapeados
    /// (`collect_soft_green_coverage`).
    pub soft_green: Option<&'a BuildingFootprintBitmap>,
    /// Cobertura do solo observada (ortofoto do GDF).
    pub land_cover: Option<&'a CoverageGrid>,
    /// Copa observada contínua com um córrego (`land_cover::GalleryForest`).
    pub gallery: Option<&'a GalleryForest>,
}

/// Espaçamento mínimo (blocos²) entre árvores ambientes do mesmo chunk.
const MIN_TREE_DIST2: i32 = 16;
/// Espaçamento mínimo (blocos²) entre árvores da copa OBSERVADA. A copa de
/// uma árvore do motor tem ~9 blocos de diâmetro: a 6 blocos elas ainda se
/// tocam (dossel contínuo na mata), e a mancha gerada não passa muito da real.
/// A 4 blocos (o espaçamento do Cerrado procedural), a cobertura de copa do
/// Guará saía com o dobro da medida na ortofoto (40% × 22%).
const OBSERVED_CANOPY_MIN_DIST2: i32 = 36;
/// Na copa OBSERVADA, fração das colunas candidatas a tronco (o espaçamento
/// `OBSERVED_CANOPY_MIN_DIST2` é que limita a densidade).
const OBSERVED_CANOPY_TREE_CHANCE: f64 = 0.5;
/// Profundidade mínima (blocos) do tronco dentro da mancha de copa observada
/// (`CoverageGrid::canopy_depth`): com a copa abrindo ~5 blocos, o dossel
/// gerado fecha perto do contorno real. Uma mancha de 3 × 3 células (uma
/// árvore de ~4,5 m de copa) tem profundidade 4 só no centro: um tronco.
const CANOPY_TRUNK_MIN_DEPTH: i32 = 4;
/// No campo seco observado, fração das colunas com capim/arbusto seco.
const DRY_FIELD_TUFT_CHANCE: f64 = 0.06;
/// Na savana OBSERVADA, fração dos sítios de árvore do Cerrado procedural
/// que recebem a árvore. Copa real, mesmo de arvoreta (~4,5 m),
/// aparece na foto como mata e é plantada pela regra da copa observada
/// (`CANOPY_TRUNK_MIN_DEPTH`); o pixel de savana é o capim e o arbusto entre
/// as copas. Com todas as árvores procedurais, 34% da savana da foto saía
/// coberta de copa no mundo, mesmo a mais de 20 m de qualquer copa real. A
/// fração que resta é a arvoreta esparsa que a foto de 1,5 m não resolve.
const OBSERVED_SAVANNA_TREE_CHANCE: f64 = 0.15;

/// Chão natural (grama) fora do afastamento de prédio — a parte de
/// `is_wild_ground` que não depende de a área estar mapeada.
fn is_natural_green(
    editor: &WorldEditor,
    x: i32,
    ground_y: i32,
    z: i32,
    building_footprints: Option<&BuildingFootprintBitmap>,
) -> bool {
    is_wild_ground(editor, x, ground_y, z, None, building_footprints)
}

/// Piso de pedestre (calçada, praça) onde a copa observada pode ter o tronco
/// numa cova: o GDF desenha a praça inteira como calçada ("placa de
/// concreto"), com furo só nos areais e em alguns canteiros, e as árvores de
/// copa larga saem de covas no próprio piso — a Praça da Bandeira (Guará I),
/// sob copa fechada na ortofoto e no satélite, saía careca.
const PEDESTRIAN_PAVING: &[Block] = &[LIGHT_GRAY_CONCRETE, POLISHED_ANDESITE, SMOOTH_STONE];
/// Leito de via e de estacionamento: a cova fica a mais de
/// `TREE_PIT_ROAD_CLEARANCE` blocos dele.
const ROADBED: &[Block] = &[
    BLACK_CONCRETE,
    GRAY_CONCRETE,
    YELLOW_CONCRETE,
    WHITE_CONCRETE,
];
const TREE_PIT_ROAD_CLEARANCE: i32 = 2;
/// Raio (blocos, distância de Manhattan) do chão de terra em volta do tronco.
const TREE_PIT_RADIUS: i32 = 2;

/// Cova de árvore possível em `(x, z)`: piso de pedestre, sem leito de via
/// por perto e fora do afastamento de prédio.
fn tree_pit_ok(
    editor: &WorldEditor,
    x: i32,
    ground_y: i32,
    z: i32,
    building_footprints: Option<&BuildingFootprintBitmap>,
) -> bool {
    if !editor.check_for_block_absolute(x, ground_y, z, Some(PEDESTRIAN_PAVING), None) {
        return false;
    }
    if let Some(footprints) = building_footprints {
        for dx in -BUILDING_CLEARANCE..=BUILDING_CLEARANCE {
            for dz in -BUILDING_CLEARANCE..=BUILDING_CLEARANCE {
                if footprints.contains(x + dx, z + dz) {
                    return false;
                }
            }
        }
    }
    let r = TREE_PIT_ROAD_CLEARANCE;
    !(-r..=r).any(|dx| {
        (-r..=r).any(|dz| {
            editor.check_for_block_absolute(x + dx, ground_y, z + dz, Some(ROADBED), None)
        })
    })
}

/// Já há tronco (de `natural.rs`, da árvore de via, de um nó do OSM) a até
/// `radius` blocos: a copa observada é a mesma árvore, não se planta outra.
fn trunk_nearby(editor: &WorldEditor, x: i32, ground_y: i32, z: i32, radius: i32) -> bool {
    const LOGS: &[Block] = &[
        OAK_LOG,
        DARK_OAK_LOG,
        ACACIA_LOG,
        BIRCH_LOG,
        SPRUCE_LOG,
        JUNGLE_LOG,
    ];
    (-radius..=radius).any(|dx| {
        (-radius..=radius).any(|dz| {
            (1..=3).any(|dy| {
                editor.check_for_block_absolute(x + dx, ground_y + dy, z + dz, Some(LOGS), None)
            })
        })
    })
}

/// Espécie nativa pelo ruído (a mistura de sempre do Cerrado).
fn native_species(moisture: f64, species_roll: f64) -> TreeType {
    if moisture > 0.8 && species_roll > 0.7 {
        TreeType::Buriti
    } else if species_roll > 0.6 {
        TreeType::Copaiba
    } else if species_roll > 0.35 {
        TreeType::Jatoba
    } else if species_roll > 0.15 {
        TreeType::Pequi
    } else if species_roll > -0.15 {
        TreeType::Acacia
    } else if species_roll > -0.35 {
        TreeType::Baru
    } else if species_roll > -0.6 {
        TreeType::Sucupira
    } else {
        TreeType::Aroeira
    }
}

/// Espécie da mata de galeria: sempre-verde, de copa larga e arredondada e
/// tronco alto. Entre as espécies características das matas de galeria do
/// DF estão a copaíba (*Copaifera langsdorffii*), o jatobá-da-mata
/// (*Hymenaea courbaril*) e as gameleiras (*Ficus*); o carvalho (claro e
/// escuro) faz as demais folhosas do dossel (pau-pombo, landi, breu), sem
/// modelo próprio. Antes a galeria recebia a mistura do Cerrado
/// (`native_species`): 41% da copa do Córrego Guará saía com folha de
/// acácia, a copa achatada da savana.
fn gallery_species(rng: &mut SmallRng) -> TreeType {
    match rng.random_range(0..20) {
        0..=6 => TreeType::Copaiba,
        7..=12 => TreeType::Jatoba,
        13..=14 => TreeType::Gameleira,
        15..=17 => TreeType::DarkOak,
        _ => TreeType::Oak,
    }
}

/// Espécie de arborização urbana (copa observada dentro de área mapeada que
/// não é vegetação): a mistura das vias de satélite (`highways.rs`) com ipês
/// em 1/8 — o ipê florido marca o DF, mas floresce um mês por ano; em 2/7
/// (a primeira versão) a copa urbana saía salpicada de magenta e amarelo.
fn urban_species(rng: &mut SmallRng) -> TreeType {
    match rng.random_range(0..16) {
        0 => TreeType::IpeAmarelo,
        1 => TreeType::IpeRoxo,
        2..=4 => TreeType::Sucupira,
        5..=7 => TreeType::Angico,
        8..=9 => TreeType::Aroeira,
        10..=12 => TreeType::Copaiba,
        _ => TreeType::Baru,
    }
}

/// Floresta ambiente de um chunk.
///
/// Com cobertura OBSERVADA (`ctx.land_cover`), a foto decide:
/// * **mata** (`FOREST`): árvore em qualquer chão verde natural fora do
///   afastamento de prédio — inclusive dentro de área mapeada (pátio de
///   quadra, parque, canteiro): é a árvore que está lá. Nativa no mato,
///   espécie de arborização na cidade; nunca ao lado de tronco existente.
/// * **Cerrado** (`SAVANNA`): o Cerrado procedural de sempre, em chão livre e
///   em parque, gramado ou vegetação mapeada (`soft_green`).
/// * **campo seco**: tufos esparsos de capim e arbusto seco, sem árvore.
/// * **gramado, solo, pavimento**: nada.
/// * **indefinido**: a heurística anterior (ruído), só em chão livre.
///
/// A margem de via (`road_verges`) continua roçada, salvo onde a foto mostra
/// copa.
pub fn generate_chunk(chunk_x: i32, chunk_z: i32, ctx: &AmbientContext, editor: &mut WorldEditor) {
    let building_footprints = ctx.building_footprints;
    let mapped_areas = ctx.mapped_areas;
    let mut tree_positions: Vec<(i32, i32)> = Vec::new();
    let chunk_seed =
        (chunk_x as u64).wrapping_mul(2654435761) ^ (chunk_z as u64).wrapping_mul(2246822519);
    let mut chunk_rng = SmallRng::seed_from_u64(chunk_seed);
    let in_verge = |x: i32, z: i32| ctx.road_verges.is_some_and(|v| v.contains(x, z));
    let observed = |x: i32, z: i32| ctx.land_cover.map_or(land_cover::UNKNOWN, |c| c.get(x, z));
    let mapped = |x: i32, z: i32| mapped_areas.is_some_and(|m| m.contains(x, z));
    let soft = |x: i32, z: i32| ctx.soft_green.is_some_and(|m| m.contains(x, z));
    // Onde o Cerrado procedural pode nascer, dada a classe observada.
    let cerrado_allowed = |class: u8, x: i32, z: i32| match class {
        land_cover::UNKNOWN => !mapped(x, z),
        land_cover::SAVANNA | land_cover::FOREST => !mapped(x, z) || soft(x, z),
        _ => false,
    };
    let too_close_by = |positions: &[(i32, i32)], x: i32, z: i32, min2: i32| {
        positions
            .iter()
            .any(|&(px, pz)| (x - px) * (x - px) + (z - pz) * (z - pz) < min2)
    };
    let too_close =
        |positions: &[(i32, i32)], x: i32, z: i32| too_close_by(positions, x, z, MIN_TREE_DIST2);

    // Tronco Caído Gigante (Dead Log do Cerrado) — nunca na margem roçada nem
    // onde a foto mostra gramado, solo ou pavimento.
    let (cx, cz) = (chunk_x * 16 + 8, chunk_z * 16 + 8);
    if chunk_rng.random_bool(0.02)
        && !in_verge(cx, cz)
        && matches!(
            observed(cx, cz),
            land_cover::UNKNOWN | land_cover::FOREST | land_cover::SAVANNA
        )
    {
        generate_fallen_log(
            chunk_x,
            chunk_z,
            editor,
            &mut chunk_rng,
            building_footprints,
            mapped_areas,
        );
    }

    for lx in 0..16 {
        for lz in 0..16 {
            let wx = chunk_x * 16 + lx;
            let wz = chunk_z * 16 + lz;

            // Escala o Ruído de Perlin para a grade distorcida
            let sx = wx as f64 * HORIZONTAL_SCALE * (1.0 / GOV_H_SCALE);
            let sz = wz as f64 * HORIZONTAL_SCALE;

            let topo = NOISE_TERRAIN.get([sx * 0.8, sz * 0.8]);
            let moisture = ((-topo + 0.5).clamp(0.0, 1.0));

            let base_height = if editor.get_ground().is_some() {
                editor.get_ground_level(wx, wz)
            } else {
                (topo * 40.0 * VERTICAL_SCALE) as i32 + 70
            };

            let class = observed(wx, wz);
            let seed = (wx as u64).wrapping_mul(2654435761) ^ (wz as u64).wrapping_mul(2246822519);
            let mut rng = SmallRng::seed_from_u64(seed);

            match class {
                // Copa observada: a árvore está lá, mapeado ou não.
                land_cover::FOREST => {
                    let deep = ctx
                        .land_cover
                        .is_some_and(|c| c.canopy_depth(wx, wz) >= CANOPY_TRUNK_MIN_DEPTH);
                    let green = is_natural_green(editor, wx, base_height, wz, building_footprints);
                    let pit = !green
                        && deep
                        && tree_pit_ok(editor, wx, base_height, wz, building_footprints);
                    if !green && !pit {
                        continue;
                    }
                    let wild = !mapped(wx, wz);
                    if !deep
                        || !rng.random_bool(OBSERVED_CANOPY_TREE_CHANCE)
                        || too_close_by(&tree_positions, wx, wz, OBSERVED_CANOPY_MIN_DIST2)
                        || trunk_nearby(editor, wx, base_height, wz, 2)
                    {
                        if green && wild && rng.random_bool(0.3) {
                            generate_undergrowth(wx, base_height, wz, moisture, editor);
                        }
                        continue;
                    }
                    tree_positions.push((wx, wz));
                    if pit {
                        // Chão de terra em volta do tronco: na praça, as árvores
                        // ficam em terra batida com folhiço (Street View da
                        // Praça da Bandeira, 06/2024); só os caminhos são de
                        // concreto.
                        for dx in -TREE_PIT_RADIUS..=TREE_PIT_RADIUS {
                            for dz in -TREE_PIT_RADIUS..=TREE_PIT_RADIUS {
                                if dx.abs() + dz.abs() > TREE_PIT_RADIUS {
                                    continue;
                                }
                                let (px, pz) = (wx + dx, wz + dz);
                                let soil = if (dx, dz) != (0, 0) && rng.random_bool(0.3) {
                                    PODZOL
                                } else {
                                    COARSE_DIRT
                                };
                                editor.set_block_absolute(
                                    soil,
                                    px,
                                    editor.get_ground_level(px, pz),
                                    pz,
                                    Some(PEDESTRIAN_PAVING),
                                    None,
                                );
                            }
                        }
                    }
                    let tree_type = if ctx.gallery.is_some_and(|g| g.contains(wx, wz)) {
                        gallery_species(&mut rng)
                    } else if !pit && (wild || soft(wx, wz)) {
                        // Árvore em cova no piso é plantio (arborização), não
                        // Cerrado nativo, mesmo dentro de praça mapeada como
                        // parque.
                        native_species(moisture, NOISE_SPECIES.get([sx * 1.5, sz * 1.5]))
                    } else {
                        urban_species(&mut rng)
                    };
                    Tree::create_of_type_with_height(
                        editor,
                        (wx, base_height, wz),
                        tree_type,
                        None,
                        building_footprints,
                    );
                    continue;
                }
                land_cover::DRY_FIELD => {
                    if (!mapped(wx, wz) || soft(wx, wz))
                        && is_natural_green(editor, wx, base_height, wz, building_footprints)
                        && rng.random_bool(DRY_FIELD_TUFT_CHANCE)
                    {
                        let tuft = if rng.random_bool(0.3) {
                            DEAD_BUSH
                        } else {
                            SHORT_GRASS
                        };
                        editor.set_block_if_absent_absolute(tuft, wx, base_height + 1, wz);
                    }
                    continue;
                }
                land_cover::LAWN | land_cover::BARE_SOIL | land_cover::PAVED => continue,
                _ => {}
            }

            // Cerrado procedural (classe observada SAVANNA, ou sem observação).
            if !cerrado_allowed(class, wx, wz)
                || !is_natural_green(editor, wx, base_height, wz, building_footprints)
            {
                continue;
            }

            let density = NOISE_DENSITY.get([sx * 0.6, sz * 0.6]);
            let spawn_threshold = 0.25 - (moisture * 0.4);

            // Margem de via: gramado roçado — sem sub-bosque, e só uma fração
            // das árvores (plantio solto, `ROAD_VERGE_TREE_CHANCE`).
            let verge = in_verge(wx, wz);
            if density < spawn_threshold {
                if !verge {
                    generate_undergrowth(wx, base_height, wz, moisture, editor);
                }
                continue;
            }

            if verge && !rng.random_bool(ROAD_VERGE_TREE_CHANCE) {
                continue;
            }

            let jitter_x = (NOISE_JITTER.get([sx * 3.0, sz * 3.0]) * 1.5).round() as i32;
            let jitter_z = (NOISE_JITTER.get([sz * 3.0, sx * 3.0]) * 1.5).round() as i32;

            let safe_lx = (lx + jitter_x).clamp(0, 15);
            let safe_lz = (lz + jitter_z).clamp(0, 15);

            let tx = chunk_x * 16 + safe_lx;
            let tz = chunk_z * 16 + safe_lz;

            // Root Kiss Fix: Raio mínimo entre árvores orgânicas — e nunca ao
            // lado de um tronco já plantado por `natural.rs` numa mata mapeada.
            if too_close(&tree_positions, tx, tz)
                || (mapped(tx, tz)
                    && trunk_nearby(editor, tx, editor.get_ground_level(tx, tz), tz, 2))
            {
                continue;
            }
            tree_positions.push((tx, tz));

            // Savana observada: o sítio fica reservado (o espaçamento continua
            // valendo para os vizinhos), mas só uma fração recebe a árvore. O
            // sorteio é por SÍTIO, não por coluna: numa zona densa do ruído
            // quase toda coluna é candidata, e um sorteio por coluna deixava
            // o espaçamento mínimo como único limite (a copa sobre savana mal
            // mudava, 35% → 33%).
            if class == land_cover::SAVANNA && !rng.random_bool(OBSERVED_SAVANNA_TREE_CHANCE) {
                continue;
            }

            // O jitter pode ter movido a árvore para uma coluna vizinha: confere
            // de novo no ponto final (e usa a cota real DELE).
            let tree_ground_y = editor.get_ground_level(tx, tz);
            let final_class = observed(tx, tz);
            if !cerrado_allowed(final_class, tx, tz)
                || !is_natural_green(editor, tx, tree_ground_y, tz, building_footprints)
            {
                continue;
            }

            let tree_type = native_species(moisture, NOISE_SPECIES.get([sx * 1.5, sz * 1.5]));
            Tree::create_of_type_with_height(
                editor,
                (tx, tree_ground_y, tz),
                tree_type,
                None,
                building_footprints,
            );
        }
    }
}

/// Gera um tronco tombado e podre (Fallen Log) no chão do bioma
fn generate_fallen_log(
    chunk_x: i32,
    chunk_z: i32,
    editor: &mut WorldEditor,
    rng: &mut SmallRng,
    building_footprints: Option<&BuildingFootprintBitmap>,
    mapped_areas: Option<&BuildingFootprintBitmap>,
) {
    let tx = chunk_x * 16 + rng.random_range(4..12);
    let tz = chunk_z * 16 + rng.random_range(4..12);

    let ground_y = if editor.get_ground().is_some() {
        editor.get_ground_level(tx, tz)
    } else {
        return;
    };

    if !is_wild_ground(editor, tx, ground_y, tz, mapped_areas, building_footprints) {
        return;
    }

    let len = rng.random_range(5..=12);
    let angle = rng.random_range(0..360) as f64 * PI / 180.0;

    let is_dark_oak = rng.random_bool(0.5);
    let log_type = if is_dark_oak { DARK_OAK_LOG } else { OAK_LOG };

    for step in 0..len {
        let lx = tx + (angle.cos() * step as f64 * GOV_H_SCALE).round() as i32; // Distorcido horizontalmente
        let lz = tz + (angle.sin() * step as f64).round() as i32;
        let ly = if editor.get_ground().is_some() {
            editor.get_ground_level(lx, lz) + 1
        } else {
            ground_y + 1
        };

        if let Some(footprints) = building_footprints {
            if footprints.contains(lx, lz) {
                continue;
            }
        }

        // Casca podre na base / textura
        let final_block = if rng.random_bool(0.2) {
            POLISHED_BASALT
        } else {
            log_type
        };
        editor.set_block_if_absent_absolute(final_block, lx, ly, lz);

        // Musgo ou cogumelos espalhados pelo tronco
        if rng.random_bool(0.4) {
            editor.set_block_absolute(MOSS_CARPET, lx, ly + 1, lz, Some(&[AIR]), None);
        } else if rng.random_bool(0.15) {
            editor.set_block_absolute(BROWN_MUSHROOM_BLOCK, lx, ly + 1, lz, Some(&[AIR]), None);
        }
    }
}

fn generate_undergrowth(x: i32, y: i32, z: i32, moisture: f64, editor: &mut WorldEditor) {
    let mut rng = SmallRng::seed_from_u64((x as u64).wrapping_add(z as u64));
    let wy = y + 1;

    if moisture < 0.4 {
        if rng.random_bool(0.15) {
            editor.set_block_if_absent_absolute(SHORT_GRASS, x, wy, z);
        }
        if rng.random_bool(0.1) {
            editor.set_block_if_absent_absolute(MOSS_CARPET, x, wy, z);
        }
    } else {
        if rng.random_bool(0.12) {
            editor.set_block_if_absent_absolute(FLOWERING_AZALEA, x, wy, z);
        }
        // Pequenos arbustos e mato seco
        if moisture > 0.6 && rng.random_bool(0.3) {
            editor.set_block_if_absent_absolute(DEAD_BUSH, x, wy, z);
        }
    }
}

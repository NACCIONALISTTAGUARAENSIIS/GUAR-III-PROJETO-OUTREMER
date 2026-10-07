use crate::args::Args;
use crate::block_definitions::*;
use crate::bresenham::bresenham_line;
use crate::clipping::clip_way_to_bbox;
use crate::element_processing::subprocessor::bloco_residencial::{self, Janela};
use crate::element_processing::subprocessor::buildings_interior::VITRINE_COLORS;
// 🚨 BESM-6: Importações de cores e spatial_seed corrigidas
use crate::colors::{
    apply_micro_variation, apply_weathering, color_text_to_rgb_tuple, resolve_roof_color,
    resolve_wall_color, spatial_seed, ColorContext,
};
use crate::coordinate_system::cartesian::XZPoint;
use crate::deterministic_rng::{coord_rng, element_rng};
use crate::element_processing::doors::{self, DoorFacing};
use crate::element_processing::historic;
use crate::element_processing::landmarks;
use crate::floodfill_cache::FloodFillCache;
use crate::osm_parser::{ProcessedMemberRole, ProcessedNode, ProcessedRelation, ProcessedWay};
use crate::world_editor::WorldEditor;
use fastnbt::Value;
use rand::Rng;
use std::collections::{HashMap, HashSet};
use std::time::Duration;

/// Enum representing different roof types
#[derive(Debug, Clone, Copy, PartialEq)]
pub(crate) enum RoofType {
    Gabled,    // Two sloping sides meeting at a ridge
    Hipped, // All sides slope downwards to walls (including Half-hipped, Gambrel, Mansard variations)
    Skillion, // Single sloping surface
    Pyramidal, // All sides come to a point at the top
    Dome,   // Rounded, hemispherical structure
    Flat,   // Default flat roof
}

#[derive(Clone)]
pub(crate) struct HolePolygon {
    way: ProcessedWay,
    add_walls: bool,
}

// ============================================================================
// 🚨 BESM-6: Matriz de Fachada LOD3 (Decodificador O(1))
// ============================================================================

struct Lod3FacadeElement {
    min_x: i32,
    max_x: i32,
    min_y: i32,
    max_y: i32,
    min_z: i32,
    max_z: i32,
}

impl Lod3FacadeElement {
    /// Quantização Voxel: Adiciona tolerância de 1 bloco para impedir que fachadas finas
    /// sejam engolidas pelo arredondamento
    fn contains(&self, px: i32, py: i32, pz: i32) -> bool {
        px >= self.min_x - 1
            && px <= self.max_x + 1
            && py >= self.min_y - 1
            && py <= self.max_y + 1
            && pz >= self.min_z - 1
            && pz <= self.max_z + 1
    }
}

struct Lod3FacadeMap {
    windows: Vec<Lod3FacadeElement>,
    doors: Vec<Lod3FacadeElement>,
}

impl Lod3FacadeMap {
    fn from_tags(tags: &HashMap<String, String>) -> Option<Self> {
        let num_windows = tags
            .get("lod3:windows")
            .and_then(|s: &String| s.parse::<usize>().ok())
            .unwrap_or(0);
        let num_doors = tags
            .get("lod3:doors")
            .and_then(|s: &String| s.parse::<usize>().ok())
            .unwrap_or(0);

        if num_windows == 0 && num_doors == 0 {
            return None;
        }

        let mut windows = Vec::with_capacity(num_windows);
        for i in 0..num_windows {
            if let (Some(min_x), Some(max_x), Some(min_y), Some(max_y), Some(min_z), Some(max_z)) = (
                tags.get(&format!("lod3:window_{}:min_x", i))
                    .and_then(|s: &String| s.parse::<i32>().ok()),
                tags.get(&format!("lod3:window_{}:max_x", i))
                    .and_then(|s: &String| s.parse::<i32>().ok()),
                tags.get(&format!("lod3:window_{}:min_y", i))
                    .and_then(|s: &String| s.parse::<i32>().ok()),
                tags.get(&format!("lod3:window_{}:max_y", i))
                    .and_then(|s: &String| s.parse::<i32>().ok()),
                tags.get(&format!("lod3:window_{}:min_z", i))
                    .and_then(|s: &String| s.parse::<i32>().ok()),
                tags.get(&format!("lod3:window_{}:max_z", i))
                    .and_then(|s: &String| s.parse::<i32>().ok()),
            ) {
                windows.push(Lod3FacadeElement {
                    min_x,
                    max_x,
                    min_y,
                    max_y,
                    min_z,
                    max_z,
                });
            }
        }

        let mut doors = Vec::with_capacity(num_doors);
        for i in 0..num_doors {
            if let (Some(min_x), Some(max_x), Some(min_y), Some(max_y), Some(min_z), Some(max_z)) = (
                tags.get(&format!("lod3:door_{}:min_x", i))
                    .and_then(|s: &String| s.parse::<i32>().ok()),
                tags.get(&format!("lod3:door_{}:max_x", i))
                    .and_then(|s: &String| s.parse::<i32>().ok()),
                tags.get(&format!("lod3:door_{}:min_y", i))
                    .and_then(|s: &String| s.parse::<i32>().ok()),
                tags.get(&format!("lod3:door_{}:max_y", i))
                    .and_then(|s: &String| s.parse::<i32>().ok()),
                tags.get(&format!("lod3:door_{}:min_z", i))
                    .and_then(|s: &String| s.parse::<i32>().ok()),
                tags.get(&format!("lod3:door_{}:max_z", i))
                    .and_then(|s: &String| s.parse::<i32>().ok()),
            ) {
                doors.push(Lod3FacadeElement {
                    min_x,
                    max_x,
                    min_y,
                    max_y,
                    min_z,
                    max_z,
                });
            }
        }

        Some(Self { windows, doors })
    }
}

// ============================================================================
// Building Style System
// ============================================================================

/// Accent block options for building decoration
const ACCENT_BLOCK_OPTIONS: [Block; 6] = [
    POLISHED_ANDESITE,
    SMOOTH_STONE,
    STONE_BRICKS,
    MUD_BRICKS,
    ANDESITE,
    CHISELED_STONE_BRICKS,
];

// ============================================================================
// Wall Block Palettes for Different Building Types
// ============================================================================

/// Wall blocks suitable for residential buildings (warm, homey materials)
const RESIDENTIAL_WALL_OPTIONS: [Block; 24] = [
    BRICK,
    STONE_BRICKS,
    WHITE_TERRACOTTA,
    BROWN_TERRACOTTA,
    SANDSTONE,
    SMOOTH_SANDSTONE,
    QUARTZ_BRICKS,
    MUD_BRICKS,
    POLISHED_GRANITE,
    END_STONE_BRICKS,
    BROWN_CONCRETE,
    DEEPSLATE_BRICKS,
    GRAY_CONCRETE,
    GRAY_TERRACOTTA,
    LIGHT_BLUE_TERRACOTTA,
    LIGHT_GRAY_CONCRETE,
    LIGHT_GRAY_TERRACOTTA,
    NETHER_BRICK,
    POLISHED_ANDESITE,
    POLISHED_BLACKSTONE,
    POLISHED_BLACKSTONE_BRICKS,
    POLISHED_DEEPSLATE,
    QUARTZ_BLOCK,
    WHITE_CONCRETE,
];

/// Wall blocks suitable for commercial/office buildings (modern, clean look)
const COMMERCIAL_WALL_OPTIONS: [Block; 8] = [
    WHITE_CONCRETE,
    LIGHT_GRAY_CONCRETE,
    GRAY_CONCRETE,
    POLISHED_ANDESITE,
    SMOOTH_STONE,
    QUARTZ_BLOCK,
    QUARTZ_BRICKS,
    STONE_BRICKS,
];

/// Wall blocks suitable for industrial buildings (utilitarian)
const INDUSTRIAL_WALL_OPTIONS: [Block; 7] = [
    GRAY_CONCRETE,
    LIGHT_GRAY_CONCRETE,
    STONE,
    SMOOTH_STONE,
    POLISHED_ANDESITE,
    DEEPSLATE_BRICKS,
    BLACKSTONE,
];

/// Wall blocks suitable for religious buildings (ornate, traditional)
const RELIGIOUS_WALL_OPTIONS: [Block; 8] = [
    STONE_BRICKS,
    CHISELED_STONE_BRICKS,
    QUARTZ_BLOCK,
    WHITE_CONCRETE,
    SANDSTONE,
    SMOOTH_SANDSTONE,
    POLISHED_DIORITE,
    END_STONE_BRICKS,
];

/// Wall blocks suitable for institutional buildings (formal, clean)
const INSTITUTIONAL_WALL_OPTIONS: [Block; 8] = [
    WHITE_CONCRETE,
    LIGHT_GRAY_CONCRETE,
    QUARTZ_BRICKS,
    STONE_BRICKS,
    POLISHED_ANDESITE,
    SMOOTH_STONE,
    SANDSTONE,
    END_STONE_BRICKS,
];

/// Wall blocks suitable for farm/agricultural buildings (rustic)
const FARM_WALL_OPTIONS: [Block; 6] = [
    OAK_PLANKS,
    SPRUCE_PLANKS,
    DARK_OAK_PLANKS,
    COBBLESTONE,
    STONE,
    MUD_BRICKS,
];

/// Wall blocks suitable for historic/castle buildings
const HISTORIC_WALL_OPTIONS: [Block; 10] = [
    STONE_BRICKS,
    CRACKED_STONE_BRICKS,
    CHISELED_STONE_BRICKS,
    COBBLESTONE,
    POLISHED_BLACKSTONE_BRICKS,
    DEEPSLATE_BRICKS,
    POLISHED_ANDESITE,
    ANDESITE,
    SMOOTH_STONE,
    BRICK,
];

/// Wall blocks for garages (sturdy, simple)
const GARAGE_WALL_OPTIONS: [Block; 3] = [BRICK, STONE_BRICKS, POLISHED_ANDESITE];

/// Wall blocks for sheds (wooden)
const SHED_WALL_OPTIONS: [Block; 1] = [OAK_LOG];

/// Wall blocks for greenhouses (glass variants)
const GREENHOUSE_WALL_OPTIONS: [Block; 4] = [
    GLASS,
    CYAN_STAINED_GLASS,
    WHITE_STAINED_GLASS,
    LIGHT_GRAY_STAINED_GLASS,
];

// ============================================================================
// Building Category System
// ============================================================================

/// Building category determines which preset rules to apply.
/// This is derived from OSM tags and can influence style choices.
#[derive(Debug, Clone, Copy, PartialEq)]
pub enum BuildingCategory {
    // Residential types
    Residential, // Generic residential (apartments, etc.)
    House,       // Single-family homes
    Farm,        // Farmhouses and agricultural dwellings

    // Commercial types
    Commercial, // Shops, retail, supermarkets
    Mall,       // shop=mall — shopping centers (Conjunto Nacional, ParkShopping, Pátio Brasil…):
    // massa de "caixa" grande, poucas janelas, não a grade residencial/office comum
    Office, // Office buildings
    Hotel,  // Hotels and accommodation

    // Industrial types
    Industrial, // Factories, manufacturing
    Warehouse,  // Storage and logistics

    // Institutional types
    School,     // Schools, kindergartens, colleges
    Hospital,   // Healthcare buildings
    Religious,  // Churches, mosques, temples, etc.
    Government, // Ministries, secretarias, prédios públicos/civis (pilotis + cobogó)

    // Special types
    TallBuilding,     // Tall buildings (>7 floors or >28m)
    GlassySkyscraper, // Glass-facade skyscrapers (50% of true skyscrapers)
    ModernSkyscraper, // Horizontal-window skyscrapers with stone bands (35%)
    Historic,         // Castles, ruins, historic buildings
    Tower,            // man_made=tower or building=tower (stone towers)
    Garage,           // Garages and carports
    Shed,             // Sheds, huts, simple storage
    Greenhouse,       // Greenhouses and glasshouses

    Default, // Unknown or generic buildings
}

impl BuildingCategory {
    /// Determines the building category from OSM tags and calculated properties
    fn from_element(element: &ProcessedWay, is_tall_building: bool, building_height: i32) -> Self {
        // Check for man_made=tower before anything else
        if element.tags.get("man_made").map(|s: &String| s.as_str()) == Some("tower") {
            return BuildingCategory::Tower;
        }

        // shop=mall é o sinal real e independente de nome para um shopping center —
        // antes, só um `name` contendo literalmente "shopping" ativava tratamento
        // especial (na camada de interior), e a massa exterior nunca distinguia um
        // shopping de uma loja comum. Malls reais do DF sem "shopping" no nome (Pátio
        // Brasil, Iguatemi Brasília) ficavam de fora. Checado antes de
        // `is_tall_building` porque a identidade de shopping (massa de caixa larga e
        // baixa) deve prevalecer sobre a heurística de arranha-céu.
        if element.tags.get("shop").map(|s: &String| s.as_str()) == Some("mall") {
            return BuildingCategory::Mall;
        }

        if is_tall_building {
            // Check if this qualifies as a true skyscraper:
            // Must be significantly tall AND have skyscraper proportions
            // (taller than twice its longest side dimension)
            let is_true_skyscraper = building_height >= 160
                && Self::has_skyscraper_proportions(element, building_height);

            if is_true_skyscraper {
                // Deterministic variant selection based on element ID
                let hash = element.id.wrapping_mul(2654435761); // Knuth multiplicative hash
                let roll = hash % 100;
                return if roll < 50 {
                    BuildingCategory::GlassySkyscraper
                } else if roll < 85 {
                    BuildingCategory::ModernSkyscraper
                } else {
                    // 15% use the standard TallBuilding preset
                    BuildingCategory::TallBuilding
                };
            }

            return BuildingCategory::TallBuilding;
        }

        // Check for religious buildings BEFORE the generic historic check.
        // A church/mosque/temple that also carries a heritage tag should still
        // be styled as Religious — its function defines its architecture.
        let building_type = element
            .tags
            .get("building")
            .or_else(|| element.tags.get("building:part"))
            .map(|s: &String| s.as_str())
            .unwrap_or("yes");

        let is_religious_building = matches!(
            building_type,
            "religious" | "church" | "cathedral" | "chapel" | "mosque" | "synagogue" | "temple"
        );
        let is_religious_amenity =
            element.tags.get("amenity").map(|s: &String| s.as_str()) == Some("place_of_worship");

        if is_religious_building || is_religious_amenity {
            return BuildingCategory::Religious;
        }

        // Check for historic buildings (only after ruling out religious ones)
        if element.tags.contains_key("historic") {
            return BuildingCategory::Historic;
        }

        // Check for government/civic buildings (ministérios, secretarias, prédios públicos):
        // arquitetura própria (pilotis + cobogó), não deveriam herdar o preset de Escola.
        let is_government_building = matches!(building_type, "government" | "public" | "civic");
        let is_government_amenity =
            element.tags.get("amenity").map(|s: &String| s.as_str()) == Some("townhall");
        let is_government_office =
            element.tags.get("office").map(|s: &String| s.as_str()) == Some("government");

        if is_government_building || is_government_amenity || is_government_office {
            return BuildingCategory::Government;
        }

        // 🚨 Comércio/serviço declarado por OUTRAS tags no mesmo prédio (o caso
        // real do Guará: 24.410 `building=yes` e o uso vem de `shop=*`,
        // `amenity=*`, `office=*`, `craft=*`, `healthcare=*` — no próprio way ou
        // injetado pelo pré-passe de POIs de `data_processing.rs`). Sem isto,
        // toda loja de rua virava casa genérica.
        if matches!(building_type, "yes" | "commercial" | "retail") {
            let amenity = element
                .tags
                .get("amenity")
                .map(|s: &String| s.as_str())
                .unwrap_or("");
            let healthcare = element.tags.get("healthcare").map(|s: &String| s.as_str());
            if matches!(amenity, "hospital" | "clinic" | "doctors")
                || matches!(healthcare, Some("hospital") | Some("clinic"))
            {
                return BuildingCategory::Hospital;
            }
            if matches!(
                amenity,
                "school" | "kindergarten" | "college" | "university"
            ) {
                return BuildingCategory::School;
            }
            if element.tags.contains_key("office") {
                return BuildingCategory::Office;
            }
            if element
                .tags
                .get("tourism")
                .is_some_and(|t| t == "hotel" || t == "motel")
            {
                return BuildingCategory::Hotel;
            }
            let commercial_amenity = matches!(
                amenity,
                "restaurant"
                    | "fast_food"
                    | "cafe"
                    | "bar"
                    | "pub"
                    | "bank"
                    | "pharmacy"
                    | "marketplace"
                    | "fuel"
                    | "car_wash"
                    | "car_rental"
                    | "dentist"
                    | "veterinary"
                    | "ice_cream"
                    | "food_court"
                    | "cinema"
                    | "nightclub"
            );
            if element.tags.contains_key("shop")
                || element.tags.contains_key("craft")
                || healthcare.is_some()
                || commercial_amenity
            {
                return BuildingCategory::Commercial;
            }
        }

        match building_type {
            // Single-family homes
            "house" | "detached" | "semidetached_house" | "terrace" | "bungalow" | "villa"
            | "cabin" | "hut" => BuildingCategory::House,

            // Multi-family residential
            "residential" | "apartments" | "dormitory" => BuildingCategory::Residential,

            // Farm and agricultural
            "farm" | "farm_auxiliary" | "barn" | "stable" | "cowshed" | "sty" | "sheepfold" => {
                BuildingCategory::Farm
            }

            // Commercial/retail
            "commercial" | "retail" | "supermarket" | "kiosk" | "shop" => {
                BuildingCategory::Commercial
            }

            // Office buildings
            "office" => BuildingCategory::Office,

            // Hotels and accommodation
            "hotel" => BuildingCategory::Hotel,

            // Industrial/manufacturing
            "industrial" | "factory" | "manufacture" | "hangar" => BuildingCategory::Industrial,

            // Warehouses and storage
            "warehouse" | "storage_tank" => BuildingCategory::Warehouse,

            // Schools and education
            "school" | "kindergarten" | "college" | "university" => BuildingCategory::School,

            // Healthcare
            "hospital" => BuildingCategory::Hospital,

            // Religious buildings
            "religious" | "church" | "cathedral" | "chapel" | "mosque" | "synagogue" | "temple" => {
                BuildingCategory::Religious
            }

            // Towers
            "tower" | "clock_tower" | "transformer_tower" => BuildingCategory::Tower,

            // Historic structures
            "castle" | "ruins" | "fort" | "bunker" => BuildingCategory::Historic,

            // Garages
            "garage" | "garages" | "carport" => BuildingCategory::Garage,

            // Simple storage structures
            "shed" => BuildingCategory::Shed,

            // Greenhouses
            "greenhouse" | "glasshouse" => BuildingCategory::Greenhouse,

            // Default for unknown types
            _ => BuildingCategory::Default,
        }
    }

    /// Checks if a tall building has skyscraper proportions:
    /// building height >= 40 blocks AND height >= 2× the longest side of its bounding box.
    fn has_skyscraper_proportions(element: &ProcessedWay, building_height: i32) -> bool {
        if building_height < 40 {
            return false;
        }

        if element.nodes.len() < 3 {
            return false;
        }

        let min_x = element.nodes.iter().map(|n| n.x).min().unwrap_or(0);
        let max_x = element.nodes.iter().map(|n| n.x).max().unwrap_or(0);
        let min_z = element.nodes.iter().map(|n| n.z).min().unwrap_or(0);
        let max_z = element.nodes.iter().map(|n| n.z).max().unwrap_or(0);

        let longest_side = (max_x - min_x).max(max_z - min_z).max(1);
        building_height as f64 / longest_side as f64 >= 2.0
    }
}

/// A partial style specification where `None` means "pick randomly".
/// Use this to create building presets that enforce certain properties
/// while allowing variation in others.
#[derive(Debug, Clone, Default)]
pub struct BuildingStylePreset {
    // Block palette (None = randomly chosen)
    pub wall_block: Option<Block>,
    pub floor_block: Option<Block>,
    pub window_block: Option<Block>,
    pub accent_block: Option<Block>,
    pub roof_block: Option<Block>, // Material for roof (used in gabled roofs, etc.)

    // Window style
    pub use_vertical_windows: Option<bool>,
    pub use_horizontal_windows: Option<bool>, // Full-width horizontal window bands (modern skyscrapers)
    pub has_windows: Option<bool>,            // Whether to generate windows at all

    // Accent features
    pub use_accent_roof_line: Option<bool>,
    pub use_accent_lines: Option<bool>,
    pub use_vertical_accent: Option<bool>,

    // Roof
    pub roof_type: Option<RoofType>,
    pub has_chimney: Option<bool>,
    pub generate_roof: Option<bool>,

    // Special features
    pub has_garage_door: Option<bool>, // Generate double door on front face
    pub has_single_door: Option<bool>, // Generate a single door somewhere
}

impl BuildingStylePreset {
    /// Creates an empty preset (all random)
    pub fn empty() -> Self {
        Self::default()
    }

    /// Preset for residential buildings (houses, apartments)
    pub fn residential() -> Self {
        Self {
            use_vertical_windows: Some(false),
            use_accent_lines: Some(false), // Residential buildings rarely have accent lines
            ..Default::default()
        }
    }

    /// Preset for tall buildings (>7 floors, not true skyscrapers)
    pub fn tall_building() -> Self {
        Self {
            use_vertical_windows: Some(true), // Always vertical windows
            roof_type: Some(RoofType::Flat),  // Always flat roof
            has_chimney: Some(false),         // No chimneys on tall buildings
            use_accent_roof_line: Some(true), // Usually have accent roof line
            ..Default::default()
        }
    }

    /// Preset for modern skyscrapers with horizontal window bands
    pub fn modern_skyscraper() -> Self {
        Self {
            roof_type: Some(RoofType::Flat),
            generate_roof: Some(true),
            has_chimney: Some(false),
            use_accent_roof_line: Some(true),
            use_vertical_accent: Some(false),
            // has_windows, use_accent_lines, and use_horizontal_windows
            // are resolved in BuildingStyle::resolve() with category-specific logic
            ..Default::default()
        }
    }

    /// Preset for glass-facade skyscrapers
    pub fn glassy_skyscraper() -> Self {
        Self {
            has_windows: Some(false), // The wall IS glass, no extra windows
            use_vertical_accent: Some(false),
            use_accent_roof_line: Some(true),
            roof_type: Some(RoofType::Flat), // Always flat roof
            generate_roof: Some(true),       // Generate the flat cap
            has_chimney: Some(false),
            // accent_lines, accent_block and floor_block are resolved randomly in resolve()
            // with GlassySkyscraper-specific palettes
            ..Default::default()
        }
    }

    /// Preset for industrial buildings (warehouses, factories)
    pub fn industrial() -> Self {
        Self {
            roof_type: Some(RoofType::Flat),
            has_chimney: Some(false),
            use_accent_lines: Some(false),
            use_vertical_accent: Some(false),
            ..Default::default()
        }
    }

    /// Preset for historic buildings (castles, etc.)
    pub fn historic() -> Self {
        Self {
            roof_type: Some(RoofType::Flat),
            has_chimney: Some(false),
            use_accent_lines: Some(false),
            use_vertical_accent: Some(false),
            use_accent_roof_line: Some(false),
            ..Default::default()
        }
    }

    /// Preset for single-family houses
    pub fn house() -> Self {
        Self {
            use_vertical_windows: Some(false),
            use_accent_lines: Some(false),
            use_accent_roof_line: Some(true),
            has_chimney: Some(true), // Houses often have chimneys
            ..Default::default()
        }
    }

    /// Preset for farm buildings (barns, stables, etc.)
    pub fn farm() -> Self {
        Self {
            use_vertical_windows: Some(false),
            use_accent_lines: Some(false),
            use_vertical_accent: Some(false),
            has_chimney: Some(false),
            ..Default::default()
        }
    }

    /// Preset for office buildings
    pub fn office() -> Self {
        Self {
            use_vertical_windows: Some(true), // Office buildings typically have vertical windows
            use_accent_roof_line: Some(true),
            has_chimney: Some(false),
            ..Default::default()
        }
    }

    /// Preset for hotels
    pub fn hotel() -> Self {
        Self {
            use_vertical_windows: Some(true),
            use_accent_roof_line: Some(true),
            use_accent_lines: Some(true), // Hotels often have floor-separating lines
            has_chimney: Some(false),
            ..Default::default()
        }
    }

    /// Preset for warehouses
    pub fn warehouse() -> Self {
        Self {
            roof_type: Some(RoofType::Flat),
            has_chimney: Some(false),
            use_accent_lines: Some(false),
            use_vertical_accent: Some(false),
            use_accent_roof_line: Some(false),
            use_vertical_windows: Some(false),
            ..Default::default()
        }
    }

    /// Preset for schools and educational buildings
    pub fn school() -> Self {
        Self {
            use_vertical_windows: Some(false), // Schools usually have regular windows
            use_accent_roof_line: Some(true),
            has_chimney: Some(false),
            ..Default::default()
        }
    }

    /// Preset for government/civic buildings (ministries, secretarias)
    /// Assinatura modernista de Brasília: pilotis no térreo + cobogó nas janelas,
    /// implementados em `determine_wall_block_at_position`.
    pub fn government() -> Self {
        Self {
            use_vertical_windows: Some(true),
            use_horizontal_windows: Some(false),
            use_accent_roof_line: Some(true),
            use_accent_lines: Some(true),
            use_vertical_accent: Some(false),
            roof_type: Some(RoofType::Flat),
            generate_roof: Some(true),
            has_chimney: Some(false),
            ..Default::default()
        }
    }

    /// Preset for hospitals
    pub fn hospital() -> Self {
        Self {
            use_vertical_windows: Some(true),
            use_accent_roof_line: Some(true),
            roof_type: Some(RoofType::Flat), // Hospitals typically have flat roofs
            has_chimney: Some(false),
            ..Default::default()
        }
    }

    /// Preset for religious buildings (churches, mosques, etc.)
    pub fn religious() -> Self {
        Self {
            use_vertical_windows: Some(true), // Tall stained glass windows
            use_accent_roof_line: Some(true),
            use_accent_lines: Some(false),
            has_chimney: Some(false),
            ..Default::default()
        }
    }

    /// Preset for towers (man_made=tower) — solid stone walls, no windows
    pub fn tower() -> Self {
        Self {
            has_windows: Some(false),
            use_accent_lines: Some(false),
            use_vertical_accent: Some(false),
            use_accent_roof_line: Some(false),
            roof_type: Some(RoofType::Flat),
            generate_roof: Some(true),
            has_chimney: Some(false),
            ..Default::default()
        }
    }

    /// Preset for garages and carports
    pub fn garage() -> Self {
        Self {
            roof_type: Some(RoofType::Flat),
            roof_block: Some(POLISHED_ANDESITE), // Always polished andesite roof
            has_chimney: Some(false),
            use_accent_lines: Some(false),
            use_vertical_accent: Some(false),
            use_accent_roof_line: Some(false),
            generate_roof: Some(true),
            has_windows: Some(false),    // No windows on garages
            has_garage_door: Some(true), // Generate double door on front
            ..Default::default()
        }
    }

    /// Preset for sheds and small storage structures
    pub fn shed() -> Self {
        Self {
            wall_block: Some(OAK_LOG),    // Oak logs for walls
            roof_block: Some(OAK_PLANKS), // Oak planks for roof
            has_chimney: Some(false),
            use_accent_lines: Some(false),
            use_vertical_accent: Some(false),
            use_accent_roof_line: Some(false),
            has_windows: Some(false),    // No windows on sheds
            has_single_door: Some(true), // One door somewhere
            ..Default::default()
        }
    }

    /// Preset for greenhouses
    pub fn greenhouse() -> Self {
        Self {
            // Wall block is randomly chosen from GREENHOUSE_WALL_OPTIONS
            roof_block: Some(SMOOTH_STONE_SLAB), // Smooth stone slab roof
            has_chimney: Some(false),
            use_accent_lines: Some(false),
            use_vertical_accent: Some(false),
            use_accent_roof_line: Some(false),
            roof_type: Some(RoofType::Flat),
            generate_roof: Some(true),
            has_windows: Some(false),    // The walls themselves are glass
            has_single_door: Some(true), // One entrance door
            ..Default::default()
        }
    }

    /// Preset for commercial buildings (retail, shops)
    pub fn commercial() -> Self {
        Self {
            use_vertical_windows: Some(false),
            use_accent_roof_line: Some(true),
            ..Default::default()
        }
    }

    /// Preset para shopping centers (`shop=mall`): massa de "caixa" grande e baixa —
    /// Conjunto Nacional, ParkShopping, Pátio Brasil, Iguatemi Brasília — em vez da
    /// fachada residencial/comercial comum. Sem janelas na grade regular (`has_windows:
    /// false`): a fachada real desses prédios é predominantemente cega, com vidro
    /// concentrado nas entradas — que o motor já resolve separadamente via portas —
    /// não uma grade repetida de janelas pequenas como um prédio de escritório.
    pub fn mall() -> Self {
        Self {
            has_windows: Some(false),
            use_accent_lines: Some(false),
            use_vertical_accent: Some(false),
            use_accent_roof_line: Some(true),
            roof_type: Some(RoofType::Flat),
            generate_roof: Some(true),
            has_chimney: Some(false),
            ..Default::default()
        }
    }

    /// Gets the appropriate preset for a building category
    pub fn for_category(category: BuildingCategory) -> Self {
        match category {
            BuildingCategory::House => Self::house(),
            BuildingCategory::Residential => Self::residential(),
            BuildingCategory::Farm => Self::farm(),
            BuildingCategory::Commercial => Self::commercial(),
            BuildingCategory::Mall => Self::mall(),
            BuildingCategory::Office => Self::office(),
            BuildingCategory::Hotel => Self::hotel(),
            BuildingCategory::Industrial => Self::industrial(),
            BuildingCategory::Warehouse => Self::warehouse(),
            BuildingCategory::School => Self::school(),
            BuildingCategory::Government => Self::government(),
            BuildingCategory::Hospital => Self::hospital(),
            BuildingCategory::Religious => Self::religious(),
            BuildingCategory::Historic => Self::historic(),
            BuildingCategory::Tower => Self::tower(),
            BuildingCategory::Garage => Self::garage(),
            BuildingCategory::Shed => Self::shed(),
            BuildingCategory::Greenhouse => Self::greenhouse(),
            BuildingCategory::TallBuilding => Self::tall_building(),
            BuildingCategory::GlassySkyscraper => Self::glassy_skyscraper(),
            BuildingCategory::ModernSkyscraper => Self::modern_skyscraper(),
            BuildingCategory::Default => Self::empty(),
        }
    }
}

/// Fully resolved building style with all parameters determined.
/// Created by resolving a `BuildingStylePreset` with deterministic RNG.
#[derive(Debug, Clone)]
pub struct BuildingStyle {
    // Block palette
    pub wall_block: Block,
    pub floor_block: Block,
    pub window_block: Block,
    pub accent_block: Block,
    pub roof_block: Option<Block>, // Optional specific roof material

    // Window style
    pub use_vertical_windows: bool,
    pub use_horizontal_windows: bool, // Full-width horizontal window bands
    pub has_windows: bool,            // Whether to generate windows

    // Accent features
    pub use_accent_roof_line: bool,
    pub use_accent_lines: bool,
    pub use_vertical_accent: bool,

    // Roof
    pub roof_type: RoofType,
    pub has_chimney: bool,
    pub generate_roof: bool,

    // Special features
    pub has_garage_door: bool,
    pub has_single_door: bool,
}

impl BuildingStyle {
    /// Resolves a preset into a fully determined style using deterministic RNG.
    /// Parameters not specified in the preset are randomly chosen.
    ///
    /// # Arguments
    /// * `preset` - The style preset (partial specification)
    /// * `element` - The OSM element (used for tag-based decisions)
    /// * `building_type` - The building type string from tags
    /// * `category` - The resolved building category
    /// * `has_multiple_floors` - Whether building has more than 6 height units
    /// * `footprint_size` - The building's floor area in blocks
    /// * `rng` - Deterministic RNG seeded by element ID
    #[allow(clippy::too_many_arguments)]
    pub fn resolve(
        preset: &BuildingStylePreset,
        element: &ProcessedWay,
        building_type: &str,
        category: BuildingCategory,
        has_multiple_floors: bool,
        floors: i32,
        footprint_size: usize,
        rng: &mut impl Rng,
    ) -> Self {
        // === Block Palette ===

        // 🚨 TWEAK BESM-6: Injeta ColorContext para resolver blocos coloridos e de bioma
        // Calculate building center for ColorContext
        let center_x =
            element.nodes.iter().map(|n| n.x).sum::<i32>() / element.nodes.len().max(1) as i32;
        let center_z =
            element.nodes.iter().map(|n| n.z).sum::<i32>() / element.nodes.len().max(1) as i32;

        let ctx = ColorContext {
            raw_color_tag: element.tags.get("building:colour").map(|s| s.as_str()),
            building_type: Some(building_type),
            roof_material: element.tags.get("roof:material").map(|s| s.as_str()),
            wall_material: element.tags.get("building:material").map(|s| s.as_str()),
            element_id: element.id,
            center_x,
            center_z,
            is_highway: false,
            is_pipeline: false,
            is_landmark: element.tags.contains_key("heritage")
                || element.tags.contains_key("historic"),
            building_area: Some(footprint_size as f64),
            district_seed: (element.id % 997) as u32,
            distance_to_center: 0.5,
        };

        // Wall block: from tags, preset, category palette OR COLORS.RS
        let wall_block_from_colors = resolve_wall_color(&ctx);
        // Prefixado com _ para calar o warning e não apagar lógica se usarmos no futuro.
        //
        // 🚨 CORREÇÃO: antes construía `Block::new(wall_block_from_colors.0 as u16)`
        // — tratando o canal VERMELHO (0-255) de uma cor RGB como se fosse um ID de
        // bloco Minecraft direto. `Block::name()` faz um `match` exaustivo de IDs
        // conhecidos e `panic!` no `_`; qualquer cor cujo componente R caia numa das
        // lacunas da tabela (ex.: 145-154, 147 incluso) derruba o processo assim que
        // esse bloco é escrito no mundo. `get_building_wall_block_for_color` já existe
        // e faz o casamento correto (distância de cor contra a paleta real de blocos).
        let _block_from_rgb = get_building_wall_block_for_color(wall_block_from_colors);

        let wall_block = preset
            .wall_block
            .unwrap_or_else(|| determine_wall_block(element, category, rng));

        // Floor block: from preset or random
        // For glassy/modern skyscrapers, use dark cap materials for the flat roof
        let floor_block = preset.floor_block.unwrap_or_else(|| {
            if matches!(
                category,
                BuildingCategory::GlassySkyscraper | BuildingCategory::ModernSkyscraper
            ) {
                const SKYSCRAPER_ROOF_CAP_OPTIONS: [Block; 3] =
                    [POLISHED_ANDESITE, BLACKSTONE, NETHER_BRICK];
                SKYSCRAPER_ROOF_CAP_OPTIONS[rng.random_range(0..SKYSCRAPER_ROOF_CAP_OPTIONS.len())]
            } else {
                get_floor_block_with_rng(rng)
            }
        });

        // Window block: from preset or random based on building type
        let window_block = preset
            .window_block
            .unwrap_or_else(|| get_window_block_for_building_type_with_rng(building_type, rng));

        // Accent block: from preset or random
        // For glassy skyscrapers, use white stained glass or blackstone
        // For modern skyscrapers, use stone separation band materials
        let accent_block = preset.accent_block.unwrap_or_else(|| {
            if category == BuildingCategory::GlassySkyscraper {
                const GLASSY_ACCENT_OPTIONS: [Block; 2] = [WHITE_STAINED_GLASS, BLACKSTONE];
                GLASSY_ACCENT_OPTIONS[rng.random_range(0..GLASSY_ACCENT_OPTIONS.len())]
            } else if category == BuildingCategory::ModernSkyscraper {
                const MODERN_ACCENT_OPTIONS: [Block; 5] = [
                    POLISHED_ANDESITE,
                    SMOOTH_STONE,
                    BLACKSTONE,
                    NETHER_BRICK,
                    STONE_BRICKS,
                ];
                MODERN_ACCENT_OPTIONS[rng.random_range(0..MODERN_ACCENT_OPTIONS.len())]
            } else {
                ACCENT_BLOCK_OPTIONS[rng.random_range(0..ACCENT_BLOCK_OPTIONS.len())]
            }
        });

        // === Window Style ===

        let use_vertical_windows = preset
            .use_vertical_windows
            .unwrap_or_else(|| rng.random_bool(0.7));

        // Horizontal windows: full-width bands, used by modern skyscrapers
        let use_horizontal_windows = preset
            .use_horizontal_windows
            .unwrap_or_else(|| category == BuildingCategory::ModernSkyscraper);

        // === Accent Features ===

        let use_accent_roof_line = preset
            .use_accent_roof_line
            .unwrap_or_else(|| rng.random_bool(0.25));

        // Accent lines only for multi-floor buildings
        // Glassy skyscrapers get 60% chance, Modern skyscrapers always have them
        let use_accent_lines = preset.use_accent_lines.unwrap_or_else(|| {
            if category == BuildingCategory::ModernSkyscraper {
                true // Stone bands always present on modern skyscrapers
            } else if category == BuildingCategory::GlassySkyscraper {
                rng.random_bool(0.6)
            } else {
                has_multiple_floors && rng.random_bool(0.2)
            }
        });

        // Vertical accent: only if no accent lines and multi-floor
        let use_vertical_accent = preset
            .use_vertical_accent
            .unwrap_or_else(|| has_multiple_floors && !use_accent_lines && rng.random_bool(0.1));

        // === Roof ===

        // 🚨 BESM-6 Tweak: Integração CityGML e Malhas Voxel 3D (Force Flat Roof)
        // Se o prédio foi gerado via CityGML ou Fotogrametria 3D, a forma real do telhado
        // já está codificada na geometria. Adicionar um telhado Gabled/Hipped aleatório
        // do OSM destruiria o modelo. Forçamos Flat (sem telhado gerado).
        let source = element
            .tags
            .get("source")
            .map(|s: &String| s.as_str())
            .unwrap_or("");
        let is_precise_3d_model = source == "GDF_CityGML_3D" || source == "GDF_Mesh_Voxel";

        let (roof_type, generate_roof) = if is_precise_3d_model {
            (RoofType::Flat, false) // Cancela o telhado procedimental do Arnis
        } else if let Some(roof_shape) = element.tags.get("roof:shape") {
            (parse_roof_type(roof_shape), true)
        } else if let Some(rt) = preset.roof_type {
            let should_generate = preset.generate_roof.unwrap_or(rt != RoofType::Flat);
            (rt, should_generate)
        } else if qualifies_for_auto_gabled_roof(building_type) && floors <= 2 {
            // Só casa/sobrado/loja de até 2 pavimentos: prédio de 3+ pavimentos
            // no DF é laje plana (no Guará, 30% dos de 5–9 pavimentos saíam com
            // duas águas).
            const MAX_FOOTPRINT_FOR_GABLED: usize = 800;
            if footprint_size <= MAX_FOOTPRINT_FOR_GABLED && rng.random_bool(0.9) {
                (RoofType::Gabled, true)
            } else {
                (RoofType::Flat, false)
            }
        } else {
            (RoofType::Flat, false)
        };

        // Chimney: only for residential with gabled/hipped roofs
        let has_chimney = preset.has_chimney.unwrap_or_else(|| {
            let is_residential = matches!(
                building_type,
                "house"
                    | "residential"
                    | "detached"
                    | "semidetached_house"
                    | "terrace"
                    | "farm"
                    | "cabin"
                    | "bungalow"
                    | "villa"
                    | "yes"
            );
            let suitable_roof = matches!(roof_type, RoofType::Gabled | RoofType::Hipped);
            let suitable_size = (30..=400).contains(&footprint_size);

            is_residential && suitable_roof && suitable_size && rng.random_bool(0.55)
        });

        // Roof block: specific material for roofs or resolve from COLORS.RS
        //
        // 🚨 CORREÇÃO (crash real, achado gerando o Guará I+II inteiro pela primeira
        // vez): `Block::new(roof_block_from_colors.0 as u16)` tratava o canal
        // VERMELHO (0-255) de uma `RGBTuple` como se já fosse um ID de bloco válido.
        // `Block::name()` faz `match self.id { ...conhecidos..., _ => panic!(...) }`
        // — qualquer telhado cuja cor resolvida tivesse R numa lacuna da tabela de
        // IDs (ex.: 145-154) derrubava o processo assim que o motor tentasse
        // serializar o bloco pro NBT. Nunca apareceu nos testes pequenos porque a
        // amostra de prédios era chica demais para sortear uma cor "azarada".
        // `get_building_wall_block_for_color` já existe e faz o casamento certo
        // (distância de cor contra a paleta real de blocos, não um cast cru).
        let roof_block_from_colors = resolve_roof_color(&ctx);
        let roof_block = preset.roof_block.or(Some(get_building_wall_block_for_color(
            roof_block_from_colors,
        )));

        // Windows: default to true unless explicitly disabled
        let has_windows = preset.has_windows.unwrap_or(true);

        // Special door features
        let has_garage_door = preset.has_garage_door.unwrap_or(false);
        let has_single_door = preset.has_single_door.unwrap_or(false);

        Self {
            wall_block,
            floor_block,
            window_block,
            accent_block,
            roof_block,
            use_vertical_windows,
            use_horizontal_windows,
            has_windows,
            use_accent_roof_line,
            use_accent_lines,
            use_vertical_accent,
            roof_type,
            has_chimney,
            generate_roof,
            has_garage_door,
            has_single_door,
        }
    }
}

/// Building configuration derived from OSM tags and args
struct BuildingConfig {
    min_level: i32,
    building_height: i32,
    is_tall_building: bool,
    start_y_offset: i32,
    abs_terrain_offset: i32,
    wall_block: Block,
    floor_block: Block,
    window_block: Block,
    accent_block: Block,
    roof_block: Option<Block>,
    /// Bloco do topo de prédio SEM telhado gerado (telhado plano = última
    /// laje): o telhado observado na ortofoto, se houver; senão o de piso.
    flat_top_block: Block,
    use_vertical_windows: bool,
    use_horizontal_windows: bool,
    use_accent_roof_line: bool,
    use_accent_lines: bool,
    use_vertical_accent: bool,
    is_abandoned_building: bool,
    has_windows: bool,
    has_garage_door: bool,
    has_single_door: bool,
    category: BuildingCategory,
    facade_map: Option<Lod3FacadeMap>, // 🚨 BESM-6: Injeção da Matriz de Fachada
    element_id: u64,                   // Usado para seeds do weathering
    /// Faixas verticais da fachada, do térreo ao topo (`pincelism:cor_faixas`,
    /// registro de condomínios): ver `FACADE_BAND_PERIOD`.
    band_block: Option<Block>,
    /// Faixa horizontal na laje de cada pavimento (`pincelism:cor_lajes`).
    slab_band_block: Option<Block>,
    /// Térreo aberto sobre pilares (`pincelism:pilotis`).
    pilotis: bool,
    /// Janela em faixa contínua por pavimento com peitoril de parede
    /// (`pincelism:janelas=faixa`).
    ribbon_windows: bool,
    /// Janelas pela planta (prédio de apartamentos do registro, §77): o vão de
    /// cada coluna da parede externa, do cômodo que está atrás dela. Colunas
    /// fora do mapa são parede cega.
    janelas_planta: Option<HashMap<(i32, i32), Janela>>,
    /// Térreo de lojas sob apartamentos (`pincelism:terreo_lojas`, §81): a
    /// mesma vitrine e testeira das lojas de rua, em prédio de qualquer altura.
    terreo_lojas: bool,
    /// Posição observada da faixa colorida em relação aos vãos da planta
    /// (`pincelism:faixas_em`, §78); `None` = faixa periódica.
    faixas_em: Option<FaixasEm>,
    /// Colunas da parede externa que recebem a faixa das pontas
    /// (`FaixasEm::Pontas`, §91).
    faixa_pontas: HashSet<(i32, i32)>,
    /// Colunas de parede-meia (`gdf:paredes_meias`, §84): empena cega, sem
    /// janela, vitrine nem faixa.
    paredes_meias: HashSet<(i32, i32)>,
    /// A planta vale também no térreo (torre que começa acima do térreo); no
    /// bloco baixo o térreo segue o padrão anterior (pilotis, portaria).
    planta_no_terreo: bool,
}

/// Onde a cor da faixa vai, com as janelas pela planta (§78).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum FaixasEm {
    /// Na prumada dos vãos: coluna colorida com as janelas dentro.
    Vaos,
    /// Nos panos cegos entre as baias de janela.
    Cegas,
    /// Só nas prumadas das pontas das fachadas compridas (§91): a faixa
    /// única na ponta da torre, sem repetição ao longo da fachada.
    Pontas,
}

/// Largura (blocos) da faixa das pontas (`FaixasEm::Pontas`, ≈ 2,3 m).
const FAIXA_PONTA_BLOCOS: f64 = 3.0;

/// Espaçamento (blocos, ao longo da parede) dos pilares do pilotis (~4,5 m).
const PILOTIS_SPACING: i32 = 6;

/// Bloco de vidro pela cor observada (`pincelism:vidro`).
fn glass_for(name: &str) -> Option<Block> {
    match name {
        "azul" => Some(BLUE_STAINED_GLASS),
        "escuro" | "fume" | "fumê" => Some(GRAY_STAINED_GLASS),
        "verde" => Some(CYAN_STAINED_GLASS),
        "claro" => Some(LIGHT_BLUE_STAINED_GLASS),
        _ => None,
    }
}

/// Período (colunas, ao longo da parede) e fase das faixas verticais da
/// fachada: a coluna `FACADE_BAND_PHASE` de cada ciclo de 6 é parede entre as
/// janelas (as janelas ocupam as colunas 0–2, `determine_wall_block_at_position`)
/// e vira faixa — no Dolce Vitta (Street View, 06/2026), as faixas em
/// terracota correm entre as colunas de janelas e varandas, de alto a baixo.
const FACADE_BAND_PERIOD: i32 = 6;
const FACADE_BAND_PHASE: i32 = 4;

/// Building bounds calculated from nodes
struct BuildingBounds {
    min_x: i32,
    max_x: i32,
    min_z: i32,
    max_z: i32,
}

impl BuildingBounds {
    fn from_nodes(nodes: &[crate::osm_parser::ProcessedNode]) -> Self {
        Self {
            min_x: nodes.iter().map(|n| n.x).min().unwrap_or(0),
            max_x: nodes.iter().map(|n| n.x).max().unwrap_or(0),
            min_z: nodes.iter().map(|n| n.z).min().unwrap_or(0),
            max_z: nodes.iter().map(|n| n.z).max().unwrap_or(0),
        }
    }

    fn width(&self) -> i32 {
        self.max_x - self.min_x
    }

    fn length(&self) -> i32 {
        self.max_z - self.min_z
    }
}

// ============================================================================
// Helper Functions for Building Configuration
// ============================================================================

/// Checks if a building should be skipped (underground structures)
#[inline]
fn should_skip_underground_building(element: &ProcessedWay) -> bool {
    // 🚨 BESM-6 Tweak: Infraestrutura e Galerias da CAESB DEVEM ser geradas embaixo da terra
    if element.tags.contains_key("diameter")
        || element
            .tags
            .get("min_height")
            .is_some_and(|v| v.starts_with("-"))
    {
        return false;
    }

    // Check layer tag, negative means underground
    if let Some(layer) = element.tags.get("layer") {
        if layer.parse::<i32>().unwrap_or(0) < 0 {
            return true;
        }
    }

    // Check level tag, negative means underground
    if let Some(level) = element.tags.get("level") {
        if level.parse::<i32>().unwrap_or(0) < 0 {
            return true;
        }
    }

    // Check location tag
    if let Some(location) = element.tags.get("location") {
        if location == "underground" || location == "subway" {
            return true;
        }
    }

    // Check building:levels:underground, if this is the only levels tag, it's underground
    if element.tags.contains_key("building:levels:underground")
        && !element.tags.contains_key("building:levels")
    {
        return true;
    }

    false
}

/// Calculates the starting Y offset based on terrain and min_level/min_height
fn calculate_start_y_offset(
    editor: &WorldEditor,
    element: &ProcessedWay,
    args: &Args,
    min_level_offset: i32,
) -> i32 {
    // 🚨 BESM-6 Tweak: Vãos Livres Absolutos (MASP, Catedral)
    // Se o provedor forneceu a cota exata do fundo, nós ignoramos o "min_level" abstrato
    // e cravamos no offset de ar exato, respeitando a escala vertical de 1.15.
    let explicit_min_height = element.tags.get("min_height").and_then(|mh| {
        mh.trim_end_matches('m')
            .trim()
            .parse::<f64>()
            .ok()
            .map(height_meters_to_blocks)
    });

    let final_offset = explicit_min_height.unwrap_or(min_level_offset);

    if args.terrain {
        let building_points: Vec<XZPoint> = element
            .nodes
            .iter()
            .map(|n| {
                XZPoint::new(
                    n.x - editor.get_min_coords().0,
                    n.z - editor.get_min_coords().1,
                )
            })
            .collect();

        let mut max_ground_level = args.ground_level;
        for point in &building_points {
            if let Some(ground) = editor.get_ground() {
                let level = ground.level(*point);
                max_ground_level = max_ground_level.max(level);
            }
        }
        max_ground_level + final_offset
    } else {
        final_offset
    }
}

/// Determines the wall block based on building tags
fn determine_wall_block(
    element: &ProcessedWay,
    category: BuildingCategory,
    rng: &mut impl Rng,
) -> Block {
    // Historic castles have their own special treatment
    if element.tags.get("historic") == Some(&"castle".to_string()) {
        return get_castle_wall_block_with_rng(rng);
    }

    // Try to get wall block from building:colour tag first.
    // Skip for GlassySkyscraper: its wall MUST be glass (has_windows=false relies on this).
    if category != BuildingCategory::GlassySkyscraper {
        if let Some(building_colour) = element.tags.get("building:colour") {
            if let Some(rgb) = color_text_to_rgb_tuple(building_colour) {
                return get_building_wall_block_for_color(rgb);
            }
        }
    }

    // Otherwise, select from category-specific palette
    get_wall_block_for_category(category, rng)
}

/// Selects a wall block from the appropriate category palette
fn get_wall_block_for_category(category: BuildingCategory, rng: &mut impl Rng) -> Block {
    match category {
        BuildingCategory::House | BuildingCategory::Residential => {
            RESIDENTIAL_WALL_OPTIONS[rng.random_range(0..RESIDENTIAL_WALL_OPTIONS.len())]
        }
        BuildingCategory::Commercial | BuildingCategory::Office | BuildingCategory::Hotel => {
            COMMERCIAL_WALL_OPTIONS[rng.random_range(0..COMMERCIAL_WALL_OPTIONS.len())]
        }
        BuildingCategory::Mall => {
            // Tons claros de revestimento/concreto — a "caixa" bege/branca real dos
            // shoppings do DF (Conjunto Nacional, ParkShopping, Pátio Brasil), distinta
            // da paleta de loja de rua comum.
            const MALL_WALL_OPTIONS: [Block; 5] = [
                WHITE_CONCRETE,
                LIGHT_GRAY_CONCRETE,
                SMOOTH_QUARTZ,
                SMOOTH_SANDSTONE,
                WHITE_TERRACOTTA,
            ];
            MALL_WALL_OPTIONS[rng.random_range(0..MALL_WALL_OPTIONS.len())]
        }
        BuildingCategory::Industrial | BuildingCategory::Warehouse => {
            INDUSTRIAL_WALL_OPTIONS[rng.random_range(0..INDUSTRIAL_WALL_OPTIONS.len())]
        }
        BuildingCategory::Religious => {
            RELIGIOUS_WALL_OPTIONS[rng.random_range(0..RELIGIOUS_WALL_OPTIONS.len())]
        }
        BuildingCategory::School | BuildingCategory::Hospital => {
            INSTITUTIONAL_WALL_OPTIONS[rng.random_range(0..INSTITUTIONAL_WALL_OPTIONS.len())]
        }
        BuildingCategory::Government => {
            // Concreto aparente claro: paleta institucional modernista (Niemeyer), não vidro.
            const GOVERNMENT_WALL_OPTIONS: [Block; 5] = [
                WHITE_CONCRETE,
                LIGHT_GRAY_CONCRETE,
                SMOOTH_QUARTZ,
                SMOOTH_STONE,
                POLISHED_ANDESITE,
            ];
            GOVERNMENT_WALL_OPTIONS[rng.random_range(0..GOVERNMENT_WALL_OPTIONS.len())]
        }
        BuildingCategory::Farm => FARM_WALL_OPTIONS[rng.random_range(0..FARM_WALL_OPTIONS.len())],
        BuildingCategory::Historic => {
            HISTORIC_WALL_OPTIONS[rng.random_range(0..HISTORIC_WALL_OPTIONS.len())]
        }
        BuildingCategory::Garage => {
            GARAGE_WALL_OPTIONS[rng.random_range(0..GARAGE_WALL_OPTIONS.len())]
        }
        BuildingCategory::Shed => SHED_WALL_OPTIONS[rng.random_range(0..SHED_WALL_OPTIONS.len())],
        BuildingCategory::Tower => {
            const TOWER_WALL_OPTIONS: [Block; 8] = [
                STONE_BRICKS,
                COBBLESTONE,
                CRACKED_STONE_BRICKS,
                BRICK,
                POLISHED_ANDESITE,
                ANDESITE,
                DEEPSLATE_BRICKS,
                SMOOTH_STONE,
            ];
            TOWER_WALL_OPTIONS[rng.random_range(0..TOWER_WALL_OPTIONS.len())]
        }
        BuildingCategory::Greenhouse => {
            GREENHOUSE_WALL_OPTIONS[rng.random_range(0..GREENHOUSE_WALL_OPTIONS.len())]
        }
        BuildingCategory::TallBuilding => {
            // Tall buildings use commercial palette (glass, concrete, stone)
            COMMERCIAL_WALL_OPTIONS[rng.random_range(0..COMMERCIAL_WALL_OPTIONS.len())]
        }
        BuildingCategory::ModernSkyscraper => {
            // Modern skyscrapers use clean concrete/stone wall materials
            const MODERN_SKYSCRAPER_WALL_OPTIONS: [Block; 6] = [
                GRAY_CONCRETE,
                LIGHT_GRAY_CONCRETE,
                WHITE_CONCRETE,
                POLISHED_ANDESITE,
                SMOOTH_STONE,
                QUARTZ_BLOCK,
            ];
            MODERN_SKYSCRAPER_WALL_OPTIONS
                [rng.random_range(0..MODERN_SKYSCRAPER_WALL_OPTIONS.len())]
        }
        BuildingCategory::GlassySkyscraper => {
            // Glass-facade skyscrapers use stained glass as wall material
            const GLASSY_WALL_OPTIONS: [Block; 4] = [
                GRAY_STAINED_GLASS,
                CYAN_STAINED_GLASS,
                BLUE_STAINED_GLASS,
                LIGHT_BLUE_STAINED_GLASS,
            ];
            GLASSY_WALL_OPTIONS[rng.random_range(0..GLASSY_WALL_OPTIONS.len())]
        }
        BuildingCategory::Default => get_fallback_building_block_with_rng(rng),
    }
}

/// Semente do estilo (material, janelas, acabamento) compartilhada pelas
/// partes de um mesmo prédio — ver `geojson_provider::plan_projections`.
pub const STYLE_SEED_TAG: &str = "pincelism:style_seed";

/// Prédio alto sem uso comercial declarado: `building` residencial ou
/// genérico (`yes`, o caso de todo prédio do GDF) e nenhuma tag de loja,
/// escritório, hotel ou equipamento. No Guará, os prédios de 8+ pavimentos
/// são quase todos blocos de apartamento.
fn is_residential_tower(element: &ProcessedWay) -> bool {
    let building = element
        .tags
        .get("building")
        .map(String::as_str)
        .unwrap_or("yes");
    matches!(building, "yes" | "apartments" | "residential" | "dormitory")
        && !["shop", "office", "tourism", "amenity", "healthcare"]
            .iter()
            .any(|k| element.tags.contains_key(*k))
}

/// Material de telhado pela cor OBSERVADA sobre o prédio: pixels da ortofoto
/// no miolo do piso (até ~400 amostras), classificados em
/// `land_cover::RoofTone` (ver lá a validação). Antes a cor era sorteada por
/// tipo de prédio (`resolve_roof_color`), sem relação com o telhado real.
/// `None` sem cobertura observada ou com copa sobre o telhado.
fn observed_roof_block(editor: &WorldEditor, floor_area: &[(i32, i32)]) -> Option<Block> {
    use crate::land_cover::{roof_tone, RoofTone};
    let cover = editor.get_ground()?.land_cover()?;
    // Só o miolo do piso (a 2+ blocos da borda): na borda, calçada, sombra e o
    // desalinhamento foto × polígono contaminam a cor (medido: o tom do
    // polígono inteiro difere do do miolo em 17% dos prédios do Guará).
    let area: std::collections::HashSet<(i32, i32)> = floor_area.iter().copied().collect();
    let interior: Vec<(i32, i32)> = floor_area
        .iter()
        .copied()
        .filter(|&(x, z)| {
            [(2, 0), (-2, 0), (0, 2), (0, -2)]
                .iter()
                .all(|&(dx, dz)| area.contains(&(x + dx, z + dz)))
        })
        .collect();
    let points: &[(i32, i32)] = if interior.len() >= 4 {
        &interior
    } else {
        floor_area
    };
    let step = (points.len() / 400).max(1);
    let samples: Vec<[u8; 3]> = points
        .iter()
        .step_by(step)
        .filter_map(|&(x, z)| cover.color(x, z))
        .collect();
    let tone = roof_tone(&samples)?;
    Some(match tone {
        RoofTone::CeramicLight => ACACIA_PLANKS,
        RoofTone::CeramicDark => BRICK,
        RoofTone::White => WHITE_CONCRETE,
        RoofTone::LightGray => LIGHT_GRAY_CONCRETE,
        RoofTone::MidGray => POLISHED_ANDESITE,
        RoofTone::DarkGray => GRAY_CONCRETE,
        RoofTone::Blue => LIGHT_BLUE_TERRACOTTA,
    })
}

/// Pé-direito de roleplay: laje + 3 de ar (o interior usa 2,6 m × 1,15 = 3
/// blocos livres, `buildings_interior::pe_direito_blocos`), igual ao passo de
/// `calculate_floor_levels`/`generate_floors_and_ceilings`.
const FLOOR_PITCH_BLOCKS: i32 = 4;
/// Térreo alto (pilotis, loja): 2 blocos a mais, só em PRÉDIO — ver
/// `LOW_RISE_MAX_FLOORS`.
const GROUND_FLOOR_EXTRA_BLOCKS: i32 = 2;
/// Casa e sobrado (até 2 pavimentos) têm todos os pavimentos no passo
/// uniforme de 4. Com o térreo de 6 também neles, a casa térrea do Guará saía
/// com 5 blocos de ar e 3,05 blocos por metro real, o dobro da escala das
/// torres (1,5) — a proporção casa × prédio se invertia.
const LOW_RISE_MAX_FLOORS: i32 = 2;
/// Metros por pavimento para estimar pavimentos a partir de `height`: mediana
/// medida no GDF do Guará (`ED_ALT_APROX / ED_NUM_PAV`: 2,9–3,4 m conforme a
/// faixa). 4 blocos a cada 3 m = 1,33 bloco/m, a mesma escala horizontal.
const METERS_PER_FLOOR: f64 = 3.0;

/// Altura das paredes, em blocos, de um prédio com `floors` pavimentos.
fn floors_to_height(floors: i32) -> i32 {
    let floors = floors.max(1);
    let extra = if floors > LOW_RISE_MAX_FLOORS {
        GROUND_FLOOR_EXTRA_BLOCKS
    } else {
        0
    };
    floors * FLOOR_PITCH_BLOCKS + extra
}

/// Blocos a mais do térreo para uma parede de `height_blocks`: a mesma
/// decisão de `floors_to_height`, vista pela altura (vale também para alturas
/// que não vieram dela, como os padrões por tipo).
fn ground_floor_extra(height_blocks: i32) -> i32 {
    if height_blocks > LOW_RISE_MAX_FLOORS * FLOOR_PITCH_BLOCKS {
        GROUND_FLOOR_EXTRA_BLOCKS
    } else {
        0
    }
}

/// Cota vertical (em metros, relativa ao chão) → blocos, na MESMA métrica de
/// pavimentos de `calculate_building_height`: é o que faz a parte de cima
/// (`min_height`) assentar exatamente no topo da parte de baixo (`height`) de
/// um prédio em partes. Cotas negativas (galerias da CAESB, subsolo) não têm
/// pavimento e seguem lineares a 1,15.
fn height_meters_to_blocks(meters: f64) -> i32 {
    if meters <= 0.0 {
        (meters * 1.15).round() as i32
    } else {
        floors_to_height(((meters / METERS_PER_FLOOR).round() as i32).max(1))
    }
}

/// Deslocamento, em blocos, de uma parte que começa no pavimento `min_level`:
/// o topo das `min_level` pavimentos de baixo.
pub(crate) fn min_level_to_offset(min_level: i32) -> i32 {
    if min_level > 0 {
        floors_to_height(min_level)
    } else {
        0
    }
}

/// Inverso aproximado de `floors_to_height`.
fn height_to_floors(height_blocks: i32) -> i32 {
    ((height_blocks - ground_floor_extra(height_blocks)) / FLOOR_PITCH_BLOCKS).max(1)
}

/// Altura das paredes em blocos, POR PAVIMENTO: `building:levels` (no GDF,
/// `ED_NUM_PAV`) manda; sem ele, os pavimentos são estimados de `height` a 3 m
/// cada. Antes a altura vinha de `height × 1,15`, e os pavimentos de
/// `(pav × 4 + 2) × 1,15`: nenhuma das duas casava com as lajes a cada 4
/// blocos, e a escala variava por tipo — conferindo as 26.189 edificações do
/// GDF no Guará, casa térrea saía 2,1× o real e torre de 10+ pavimentos 1,07×
/// (skyline distorcido, prédio de 5 pavimentos com 4 andares de laje). Por
/// pavimento, a escala de roleplay fica uniforme (~1,2–1,5× o real).
fn calculate_building_height(
    element: &ProcessedWay,
    min_level: i32,
    _scale_factor: f64,
    relation_levels: Option<i32>,
) -> (i32, bool) {
    let parse_m = |k: &str| {
        element.tags.get(k).and_then(|v| {
            v.trim_end_matches('m')
                .trim()
                .replace(',', ".")
                .parse::<f64>()
                .ok()
        })
    };
    let data_floors = element
        .tags
        .get("building:levels")
        .and_then(|v| v.trim().parse::<i32>().ok())
        .map(|levels| levels - min_level)
        .filter(|f| *f >= 1)
        .or(relation_levels.filter(|f| *f >= 1));
    let height_floors = parse_m("height").map(|h| {
        let base = h - parse_m("min_height").unwrap_or(0.0);
        ((base / METERS_PER_FLOOR).round() as i32).max(1)
    });

    match data_floors.or(height_floors) {
        Some(floors) => (floors_to_height(floors), floors > 7),
        None => (floors_to_height(1), false),
    }
}

/// Adjusts building height for specific building types
///
/// Os padrões por tipo só valem quando o elemento NÃO traz altura nem
/// pavimentos (`has_height_data`): antes a detecção era "altura == padrão",
/// que com a métrica por pavimento confundiria um bloco de 1 pavimento
/// declarado com um sem dado. Os padrões são em pavimentos (4 para
/// `apartments`, 6 para `hospital`), iguais aos antigos 15 m / 23 m.
fn adjust_height_for_building_type(
    building_type: &str,
    building_height: i32,
    has_height_data: bool,
) -> i32 {
    match building_type {
        "garage" | "shed" => 3,
        "apartments" if !has_height_data => floors_to_height(4),
        "hospital" if !has_height_data => floors_to_height(6),
        _ => building_height,
    }
}

/// `true` se o elemento declara altura ou pavimentos (ver
/// `calculate_building_height`).
fn has_height_data(element: &ProcessedWay, relation_levels: Option<i32>) -> bool {
    relation_levels.is_some()
        || element.tags.contains_key("height")
        || element.tags.contains_key("building:levels")
}

// ============================================================================
// Special Building Type Generators
// ============================================================================

/// Generates a shelter structure with fence posts and roof
fn generate_shelter(
    editor: &mut WorldEditor,
    element: &ProcessedWay,
    cached_floor_area: &[(i32, i32)],
    _scale_factor: f64,
) {
    let roof_block = STONE_BRICK_SLAB;
    let scale_v = 1.15;

    for node in &element.nodes {
        let x = node.x;
        let z = node.z;
        for shelter_y in 1..=multiply_scale(4, scale_v) {
            editor.set_block(OAK_FENCE, x, shelter_y, z, None, None);
        }
        editor.set_block(roof_block, x, multiply_scale(5, scale_v), z, None, None);
    }

    for &(x, z) in cached_floor_area {
        editor.set_block(roof_block, x, multiply_scale(5, scale_v), z, None, None);
    }
}

/// Generates a bicycle parking shed structure
fn generate_bicycle_parking_shed(
    editor: &mut WorldEditor,
    element: &ProcessedWay,
    cached_floor_area: &[(i32, i32)],
) {
    let ground_block = OAK_PLANKS;
    let roof_block = STONE_BLOCK_SLAB;

    // Fill the floor area
    for &(x, z) in cached_floor_area {
        editor.set_block(ground_block, x, 0, z, None, None);
    }

    // Place fences and roof slabs at each corner node
    for node in &element.nodes {
        let x = node.x;
        let z = node.z;
        for dy in 1i32..=4i32 {
            editor.set_block(OAK_FENCE, x, dy, z, None, None);
        }
        editor.set_block(roof_block, x, 5, z, None, None);
    }

    // Flood fill the roof area
    for &(x, z) in cached_floor_area {
        editor.set_block(roof_block, x, 5, z, None, None);
    }
}

/// Generates a multi-storey parking building structure
fn generate_parking_building(
    editor: &mut WorldEditor,
    element: &ProcessedWay,
    cached_floor_area: &[(i32, i32)],
    building_height: i32,
) {
    let building_height = building_height.max(16);

    for level in 0..=(building_height / 4) {
        let current_level_y = level * 4;

        // Build walls
        for node in &element.nodes {
            let x = node.x;
            let z = node.z;
            for y in (current_level_y + 1)..=(current_level_y + 4) {
                editor.set_block(STONE_BRICKS, x, y, z, None, None);
            }
        }

        // Fill the floor area for each level
        for &(x, z) in cached_floor_area {
            let floor_block = if level == 0 {
                SMOOTH_STONE
            } else {
                COBBLESTONE
            };
            editor.set_block(floor_block, x, current_level_y, z, None, None);
        }
    }

    // Outline for each level
    for level in 0..=(building_height / 4) {
        let current_level_y = level * 4;
        let mut prev_outline = None;

        for node in &element.nodes {
            let x = node.x;
            let z = node.z;

            if let Some((prev_x, prev_z)) = prev_outline {
                let outline_points =
                    bresenham_line(prev_x, current_level_y, prev_z, x, current_level_y, z);

                for (bx, _, bz) in outline_points {
                    editor.set_block(
                        SMOOTH_STONE,
                        bx,
                        current_level_y,
                        bz,
                        Some(&[COBBLESTONE, COBBLESTONE_WALL]),
                        None,
                    );
                    editor.set_block(STONE_BRICK_SLAB, bx, current_level_y + 2, bz, None, None);
                    if bx % 2 == 0 {
                        editor.set_block(COBBLESTONE_WALL, bx, current_level_y + 1, bz, None, None);
                    }
                }
            }
            prev_outline = Some((x, z));
        }
    }
}

/// Generates a roof-only structure (covered walkway, etc.)
fn generate_roof_only_structure(
    editor: &mut WorldEditor,
    element: &ProcessedWay,
    cached_floor_area: &[(i32, i32)],
    args: &Args,
) {
    let scale_v = 1.15; // Vertical scale lock
    let abs_terrain_offset = if !args.terrain { args.ground_level } else { 0 };

    // Determine where the roof structure starts vertically.
    // Priority: min_height → building:min_level → layer hint → default.
    let min_level_offset = if let Some(mh) = element.tags.get("min_height") {
        // Mesma métrica de pavimentos do corpo do prédio (ver
        // `height_meters_to_blocks`): a cobertura assenta no topo dele.
        mh.trim_end_matches('m')
            .trim()
            .parse::<f64>()
            .ok()
            .map(height_meters_to_blocks)
            .unwrap_or(0)
    } else if let Some(ml) = element.tags.get("building:min_level") {
        ml.parse::<i32>().ok().map(min_level_to_offset).unwrap_or(0)
    } else if let Some(layer) = element.tags.get("layer") {
        // For building:part=roof elements without explicit height tags, interpret
        // the layer tag as a coarse vertical-placement hint.  Each layer maps to
        // 4 blocks, producing reasonable stacking for multi-shell roof structures.
        layer
            .parse::<i32>()
            .ok()
            .filter(|&l| l > 0)
            .map(|l| multiply_scale(l * 4, scale_v))
            .unwrap_or(0)
    } else {
        0
    };

    let start_y_offset = calculate_start_y_offset(editor, element, args, min_level_offset);

    // Determine roof thickness / height.
    let roof_thickness: i32 = if let Some(h) = element.tags.get("height") {
        let total = h
            .trim_end_matches('m')
            .trim()
            .parse::<f64>()
            .ok()
            .map(height_meters_to_blocks)
            .unwrap_or(5);
        // If we already applied a min_height offset, the thickness is just
        // the difference.  Otherwise keep the parsed value.
        if element.tags.contains_key("min_height") {
            (total - min_level_offset).max(3)
        } else {
            total.max(3)
        }
    } else if let Some(levels) = element.tags.get("building:levels") {
        levels
            .parse::<i32>()
            .ok()
            .map(floors_to_height)
            .unwrap_or(5)
    } else {
        5 // Default thickness for thin roof / canopy structures
    };

    // Pick a block for the roof surface.
    let roof_block = if element
        .tags
        .get("material")
        .or_else(|| element.tags.get("roof:material"))
        .map(|s: &String| s.as_str())
        == Some("glass")
    {
        GLASS
    } else if element.tags.get("colour").map(|s: &String| s.as_str()) == Some("white")
        || element
            .tags
            .get("building:colour")
            .map(|s: &String| s.as_str())
            == Some("white")
    {
        SMOOTH_QUARTZ
    } else {
        // Telha observada na ortofoto (telheiro de cerâmica, fibrocimento),
        // como no telhado dos prédios (`observed_roof_block`).
        observed_roof_block(editor, cached_floor_area).unwrap_or(STONE_BRICK_SLAB)
    };

    // Determine the roof shape from tags.
    let roof_type = element
        .tags
        .get("roof:shape")
        .map(|s| parse_roof_type(s))
        .unwrap_or(RoofType::Flat);

    match roof_type {
        RoofType::Dome | RoofType::Hipped | RoofType::Pyramidal => {
            // Standalone roof parts with curved or sloped shapes are rendered
            // as domes.  Without supporting walls, the dome approximation
            // produces the best visual result for shell-like roof structures.
            if !cached_floor_area.is_empty() {
                let (min_x, max_x, min_z, max_z) = cached_floor_area.iter().fold(
                    (i32::MAX, i32::MIN, i32::MAX, i32::MIN),
                    |(min_x, max_x, min_z, max_z), &(x, z)| {
                        (min_x.min(x), max_x.max(x), min_z.min(z), max_z.max(z))
                    },
                );
                // For roof-only structures, base_height is the elevation where
                // the dome starts (not on top of walls as in from_roof_area),
                // since there is no building body underneath.
                let config = RoofConfig {
                    min_x,
                    max_x,
                    min_z,
                    max_z,
                    center_x: (min_x + max_x) >> 1,
                    center_z: (min_z + max_z) >> 1,
                    base_height: start_y_offset,
                    abs_terrain_offset,
                    roof_block,
                };
                generate_dome_roof(editor, cached_floor_area, &config);
            }
        }
        _ => {
            // Flat / unsupported shape: pillars at outline nodes + slab fill.
            let slab_y = start_y_offset + roof_thickness;
            // Pórtico de entrada de condomínio (registro de condomínios): pilar
            // e laje de concreto maciço, e laje de 2 blocos — no Dolce Vitta
            // (Street View, 06/2026), um quadro de concreto de ~7 m sobre os
            // portões, não a cobertura leve de garagem sobre pilaretes.
            let portico = element
                .tags
                .get(crate::providers::condominios::PORTICO_TAG)
                .is_some_and(|v| v == "sim");
            // Pérgola (registro de condomínios): pilaretes e ripas de madeira,
            // vazada — uma ripa sim, outra não —, não uma laje cheia.
            let pergola = element
                .tags
                .get(crate::providers::condominios::PERGOLA_TAG)
                .is_some_and(|v| v == "sim");
            let (pillar_block, roof_block) = if portico {
                (GRAY_CONCRETE, GRAY_CONCRETE)
            } else if pergola {
                (DARK_OAK_FENCE, DARK_OAK_PLANKS)
            } else {
                (COBBLESTONE_WALL, roof_block)
            };

            // Outline pillars and edge slabs.
            let mut previous_node: Option<(i32, i32)> = None;
            for node in &element.nodes {
                let x = node.x;
                let z = node.z;

                if let Some(prev) = previous_node {
                    let pts = bresenham_line(prev.0, slab_y, prev.1, x, slab_y, z);
                    for (bx, _, bz) in pts {
                        editor.set_block_absolute(
                            roof_block,
                            bx,
                            slab_y + abs_terrain_offset,
                            bz,
                            None,
                            None,
                        );
                    }
                }

                // Determine the pillar base in the same coordinate system as
                // slab_y.  When terrain is enabled, both values are absolute
                // world coordinates.  When terrain is disabled, both are
                // relative to ground (abs_terrain_offset is added separately).
                let pillar_base = if args.terrain {
                    editor.get_ground_level(x, z)
                } else {
                    0
                };
                for y in (pillar_base + 1)..slab_y {
                    editor.set_block_absolute(
                        pillar_block,
                        x,
                        y + abs_terrain_offset,
                        z,
                        None,
                        None,
                    );
                }

                previous_node = Some((x, z));
            }

            // Slab fill across the floor area.
            for &(x, z) in cached_floor_area {
                if pergola && (x + z).rem_euclid(2) != 0 {
                    continue;
                }
                editor.set_block_absolute(
                    roof_block,
                    x,
                    slab_y + abs_terrain_offset,
                    z,
                    None,
                    None,
                );
                if portico {
                    editor.set_block_absolute(
                        roof_block,
                        x,
                        slab_y - 1 + abs_terrain_offset,
                        z,
                        None,
                        None,
                    );
                }
            }

            // Guarita sob o pórtico, entre as faixas de entrada e de saída: no
            // Dolce Vitta (Street View, 06/2026), uma cabine envidraçada no
            // meio do vão, sob a laje do pórtico.
            if portico && !cached_floor_area.is_empty() {
                // Piso de bloquete sob o pórtico (a rampa de acesso), no
                // lugar do chão natural.
                if args.terrain {
                    for &(x, z) in cached_floor_area {
                        let gy = editor.get_ground_level(x, z);
                        editor.set_block_absolute(
                            STONE_BRICKS,
                            x,
                            gy + abs_terrain_offset,
                            z,
                            Some(&[GRASS_BLOCK, DIRT, COARSE_DIRT, PODZOL]),
                            None,
                        );
                    }
                }
                let n = cached_floor_area.len() as i64;
                let gx = (cached_floor_area.iter().map(|p| p.0 as i64).sum::<i64>() / n) as i32;
                let gz = (cached_floor_area.iter().map(|p| p.1 as i64).sum::<i64>() / n) as i32;
                let base = if args.terrain {
                    editor.get_ground_level(gx, gz)
                } else {
                    0
                };
                const BOOTH_HALF: i32 = 1;
                const BOOTH_HEIGHT: i32 = 3;
                for dx in -BOOTH_HALF..=BOOTH_HALF {
                    for dz in -BOOTH_HALF..=BOOTH_HALF {
                        let (bx, bz) = (gx + dx, gz + dz);
                        let ring = dx.abs() == BOOTH_HALF || dz.abs() == BOOTH_HALF;
                        let corner = dx.abs() == BOOTH_HALF && dz.abs() == BOOTH_HALF;
                        for dy in 1..=BOOTH_HEIGHT {
                            let block = if !ring {
                                AIR
                            } else if corner || dy == 1 {
                                WHITE_CONCRETE
                            } else {
                                GRAY_STAINED_GLASS
                            };
                            if block != AIR {
                                editor.set_block_absolute(
                                    block,
                                    bx,
                                    base + dy + abs_terrain_offset,
                                    bz,
                                    None,
                                    None,
                                );
                            }
                        }
                        editor.set_block_absolute(
                            WHITE_CONCRETE,
                            bx,
                            base + BOOTH_HEIGHT + 1 + abs_terrain_offset,
                            bz,
                            None,
                            None,
                        );
                    }
                }
            }
        }
    }
}

// ============================================================================
// Building Component Generators
// ============================================================================

/// Builds a wall ring (outer shell or inner courtyard) for a set of nodes.
#[allow(clippy::too_many_arguments)]
fn build_wall_ring(
    editor: &mut WorldEditor,
    nodes: &[ProcessedNode],
    config: &BuildingConfig,
    args: &Args,
    has_sloped_roof: bool,
) -> (Vec<(i32, i32)>, (i32, i32, i32)) {
    let mut previous_node: Option<(i32, i32)> = None;
    let mut corner_addup: (i32, i32, i32) = (0, 0, 0);
    let mut current_building: Vec<(i32, i32)> = Vec::new();

    for node in nodes {
        let x = node.x;
        let z = node.z;

        if let Some(prev) = previous_node {
            let bresenham_points = bresenham_line(
                prev.0,
                config.start_y_offset,
                prev.1,
                x,
                config.start_y_offset,
                z,
            );

            for (bx, _, bz) in bresenham_points {
                // Create foundation pillars when using terrain
                if args.terrain && config.min_level == 0 {
                    let local_ground_level = if let Some(ground) = editor.get_ground() {
                        ground.level(XZPoint::new(
                            bx - editor.get_min_coords().0,
                            bz - editor.get_min_coords().1,
                        ))
                    } else {
                        args.ground_level
                    };

                    // Embasamento: a parede desce até o chão local. O prédio assenta na
                    // cota MAIS ALTA do lote (`calculate_start_y_offset`), então num
                    // terreno inclinado o lado de baixo precisa de alvenaria até o
                    // solo. Antes, sempre que `start_y` ficava acima do chão entrava
                    // um ramo de "pilares para vão livre (MASP, Catedral)" que
                    // escrevia AR do chão até a parede, com um pilar a cada 8 blocos
                    // — mas este bloco só roda com `min_level == 0` (prédio que
                    // começa no chão), então vão livre de verdade nunca passava por
                    // ele: com o relevo real, todo prédio de encosta do Guará saía
                    // flutuando no lado de baixo, com o bloco de chão apagado
                    // (24.783 colunas de "buraco" na geração completa).
                    for y in local_ground_level..config.start_y_offset + 1 {
                        editor.set_block_absolute(
                            config.wall_block,
                            bx,
                            y + config.abs_terrain_offset,
                            bz,
                            None,
                            None,
                        );
                    }
                }

                // Generate wall blocks with windows AND WEATHERING (Colors.rs)
                for h in
                    (config.start_y_offset + 1)..=(config.start_y_offset + config.building_height)
                {
                    let s = along_wall(bx, bz, x - prev.0, z - prev.1);
                    let mut block = determine_wall_block_at_position(bx, h, bz, s, config);

                    // 🚨 INJEÇÃO DO WEATHERING (Sujeira/Mofo) NA PAREDE
                    // Evita manchar vidros (LOD3 Bypass não é sujado)
                    if block != config.window_block && block != BLACK_STAINED_GLASS {
                        let seed = spatial_seed(bx, bz, config.element_id);

                        // Fake RGB conversion para chamar o apply_weathering
                        // (O Arnis trabalha com RGBTuple no colors.rs, aqui mapeamos o bloco para um ID virtual RGB)
                        let raw_rgb = (block.id as u8, (block.id >> 8) as u8, 0);
                        let is_west_facing = bx % 2 == 0; // Aproximação de fachada exposta à chuva do cerrado

                        // Aplica o desgaste
                        let weathered_rgb =
                            apply_weathering(raw_rgb, seed, is_west_facing, h as f64);

                        // Aplica variação microscópica
                        // 🚨 RECONEXÃO/CORREÇÃO: `seed` já é um hash Murmur3 de faixa
                        // cheia (`spatial_seed`, colors.rs) — para qualquer bloco cujo
                        // (bx, bz, element_id) resulte num hash perto de `u32::MAX`,
                        // somar `h` (altura da parede) com `+` normal estoura o u32 e
                        // derruba a geração inteira (`attempt to add with overflow`,
                        // reproduzido rodando o motor contra dado real do Guará I —
                        // não uma via rara, qualquer prédio suficientemente alto tem
                        // chance real de bater nesse hash). `apply_micro_variation` só
                        // usa `seed % 7`, então um wraparound é semanticamente
                        // idêntico a uma soma exata — ainda determinístico, ainda
                        // varia por altura.
                        let final_rgb =
                            apply_micro_variation(weathered_rgb, seed.wrapping_add(h as u32));

                        // Re-encapsula o bloco (se o RGB mudou, indicamos um bloco sujo. Ex: Polished Andesite -> Andesite normal)
                        if final_rgb != raw_rgb && block == POLISHED_ANDESITE {
                            block = ANDESITE;
                        } else if final_rgb != raw_rgb && block == STONE_BRICKS {
                            block = CRACKED_STONE_BRICKS;
                        }
                    }

                    editor.set_block_absolute(
                        block,
                        bx,
                        h + config.abs_terrain_offset,
                        bz,
                        None,
                        None,
                    );
                }

                // Add roof line only for flat roofs, sloped roofs will cover this area
                if !has_sloped_roof {
                    let roof_line_block = if config.use_accent_roof_line {
                        config.accent_block
                    } else {
                        config.wall_block
                    };
                    editor.set_block_absolute(
                        roof_line_block,
                        bx,
                        config.start_y_offset
                            + config.building_height
                            + config.abs_terrain_offset
                            + 1,
                        bz,
                        None,
                        None,
                    );
                }

                current_building.push((bx, bz));
                corner_addup = (corner_addup.0 + bx, corner_addup.1 + bz, corner_addup.2 + 1);
            }
        }

        previous_node = Some((x, z));
    }

    (current_building, corner_addup)
}

/// Generates special doors for garages (double door) and sheds (single door)
fn generate_special_doors(
    editor: &mut WorldEditor,
    element: &ProcessedWay,
    config: &BuildingConfig,
    wall_outline: &[(i32, i32)],
) {
    if wall_outline.is_empty() {
        return;
    }

    // Find the front-facing wall segment (longest or first significant segment)
    // We'll use the first wall segment from the element nodes
    let nodes = &element.nodes;
    if nodes.len() < 2 {
        return;
    }

    let mut rng = element_rng(element.id);
    let door_y = config.start_y_offset + config.abs_terrain_offset + 1;

    if config.has_garage_door {
        // Place double spruce door on front face
        // Find a suitable wall segment (first one with enough length)
        for i in 0..nodes.len().saturating_sub(1) {
            let (x1, z1) = (nodes[i].x, nodes[i].z);
            let (x2, z2) = (nodes[i + 1].x, nodes[i + 1].z);

            let dx = (x2 - x1).abs();
            let dz = (z2 - z1).abs();
            let segment_len = dx.max(dz);

            // Need at least 2 blocks for double door
            // (e fora da parede-meia, §84: o portão dá para a rua)
            let (mid_x, mid_z) = ((x1 + x2) / 2, (z1 + z2) / 2);
            if segment_len >= 2 && !config.paredes_meias.contains(&(mid_x, mid_z)) {
                // Determine door offset based on wall orientation
                let (door1_x, door1_z, door2_x, door2_z) = if dx > dz {
                    // Wall runs along X axis
                    (mid_x, mid_z, mid_x + 1, mid_z)
                } else {
                    // Wall runs along Z axis
                    (mid_x, mid_z, mid_x, mid_z + 1)
                };

                // Place the double door (lower and upper parts)
                // Use empty blacklist to overwrite existing wall blocks
                editor.set_block_absolute(
                    SPRUCE_DOOR_LOWER,
                    door1_x,
                    door_y,
                    door1_z,
                    None,
                    Some(&[]),
                );
                editor.set_block_absolute(
                    SPRUCE_DOOR_UPPER,
                    door1_x,
                    door_y + 1,
                    door1_z,
                    None,
                    Some(&[]),
                );
                editor.set_block_absolute(
                    SPRUCE_DOOR_LOWER,
                    door2_x,
                    door_y,
                    door2_z,
                    None,
                    Some(&[]),
                );
                editor.set_block_absolute(
                    SPRUCE_DOOR_UPPER,
                    door2_x,
                    door_y + 1,
                    door2_z,
                    None,
                    Some(&[]),
                );

                break; // Only place one set of garage doors
            }
        }
    } else if config.has_single_door {
        // Place a single oak door somewhere on the wall
        // Pick a random position from the wall outline
        // Fora da parede-meia (§84).
        let livres: Vec<(i32, i32)> = wall_outline
            .iter()
            .copied()
            .filter(|p| !config.paredes_meias.contains(p))
            .collect();
        if !livres.is_empty() {
            let door_idx = rng.random_range(0..livres.len());
            let (door_x, door_z) = livres[door_idx];

            // Place single oak door (empty blacklist to overwrite wall blocks)
            editor.set_block_absolute(OAK_DOOR, door_x, door_y, door_z, None, Some(&[]));
            editor.set_block_absolute(OAK_DOOR_UPPER, door_x, door_y + 1, door_z, None, Some(&[]));
        }
    }
}

/// 🚨 BESM-6: Reconecta os nós `entrance=*`/`door=*` do próprio way do prédio à API completa
/// de portas em `doors.rs` (material por tag, dobradiça, rampa de acessibilidade), cobrindo
/// QUALQUER prédio do OSM com entrada mapeada — não só os presets de garagem/galpão tratados
/// por `generate_special_doors`.
fn place_entrance_doors(
    editor: &mut WorldEditor,
    element: &ProcessedWay,
    config: &BuildingConfig,
    args: &Args,
) {
    // A fachada LOD3 (CityGML) já desenha suas próprias portas milimétricas em
    // `determine_wall_block_at_position`; não sobrepor com a heurística genérica.
    if config.facade_map.is_some() {
        return;
    }

    let nodes = &element.nodes;
    let n = nodes.len();
    if n < 3 {
        return;
    }

    // Ways de building fechados no OSM repetem o primeiro nó no final: não processar
    // esse nó duplicado nem usá-lo como vizinho de si mesmo.
    let closed = nodes[0].x == nodes[n - 1].x && nodes[0].z == nodes[n - 1].z;
    let ring_len = if closed { n - 1 } else { n };
    if ring_len < 3 {
        return;
    }

    // Centroide do polígono, usado só para decidir de que lado da parede fica "fora" do prédio.
    let (mut sum_x, mut sum_z): (i64, i64) = (0, 0);
    for node in &nodes[0..ring_len] {
        sum_x += node.x as i64;
        sum_z += node.z as i64;
    }
    let centroid_x = sum_x / ring_len as i64;
    let centroid_z = sum_z / ring_len as i64;

    let y_base = config.start_y_offset + config.abs_terrain_offset;

    for i in 0..ring_len {
        let node = &nodes[i];

        let has_entrance = node.tags.get("entrance").is_some_and(|v| v != "no");
        let has_door = node.tags.get("door").is_some_and(|v| v != "no");
        if !has_entrance && !has_door {
            continue;
        }

        let prev = &nodes[(i + ring_len - 1) % ring_len];
        let next = &nodes[(i + 1) % ring_len];

        let Some(facing) = entrance_facing_from_wall(
            (node.x, node.z),
            (prev.x, prev.z),
            (next.x, next.z),
            (centroid_x, centroid_z),
        ) else {
            continue;
        };

        let width = node
            .tags
            .get("width")
            .and_then(|w| w.parse::<f64>().ok())
            .map(|w| (w * args.scale_h).round().clamp(1.0, 6.0) as i32)
            .unwrap_or(1);
        let height = node
            .tags
            .get("height")
            .and_then(|h| h.parse::<f64>().ok())
            .map(|h| (h * args.scale_v).round().clamp(2.0, 5.0) as i32)
            .unwrap_or(2);

        doors::carve_and_place_door(
            editor, node.x, y_base, node.z, width, height, facing, &node.tags,
        );
    }
}

/// Deriva o `DoorFacing` (uma das 4 direções cardeais) para um nó de entrada, a partir da
/// direção da parede naquele ponto (corda `prev -> next`) e do centroide do polígono do
/// prédio, usado para decidir qual das duas normais perpendiculares aponta para fora.
/// Retorna `None` quando `prev`/`next` coincidem (segmento degenerado, sem direção definida).
fn entrance_facing_from_wall(
    node: (i32, i32),
    prev: (i32, i32),
    next: (i32, i32),
    centroid: (i64, i64),
) -> Option<DoorFacing> {
    let dx = next.0 - prev.0;
    let dz = next.1 - prev.1;
    if dx == 0 && dz == 0 {
        return None;
    }

    // Duas normais candidatas, perpendiculares à parede.
    let (n1x, n1z) = (-dz, dx);
    let (n2x, n2z) = (dz, -dx);

    let out_ref_x = node.0 as i64 - centroid.0;
    let out_ref_z = node.1 as i64 - centroid.1;
    let dot1 = n1x as i64 * out_ref_x + n1z as i64 * out_ref_z;
    let dot2 = n2x as i64 * out_ref_x + n2z as i64 * out_ref_z;
    let (nx, nz) = if dot1 >= dot2 { (n1x, n1z) } else { (n2x, n2z) };

    // O enum DoorFacing só tem as 4 direções cardeais: normais diagonais são
    // arredondadas para a mais próxima com base no eixo dominante.
    Some(if nx.abs() >= nz.abs() {
        if nx > 0 {
            DoorFacing::East
        } else {
            DoorFacing::West
        }
    } else if nz > 0 {
        DoorFacing::South
    } else {
        DoorFacing::North
    })
}

// 🚨 Módulo de teste no meio do arquivo (não no fim) — deixado assim de propósito
// para ficar logo após `entrance_facing_from_wall`, a função que testa; mover só
// por estilo arriscaria conflito com edições concorrentes nesta área do arquivo.
#[allow(clippy::items_after_test_module)]
#[cfg(test)]
mod entrance_facing_tests {
    use super::*;

    // Prédio quadrado 0..=10 em X e Z, girando no sentido horário em coordenadas
    // Minecraft (X=leste, Z=sul): (0,0) -> (10,0) -> (10,10) -> (0,10) -> (0,0).
    // Centroide fica em (5,5).
    const CENTROID: (i64, i64) = (5, 5);

    #[test]
    fn entrance_on_north_wall_faces_north() {
        // Nó de entrada no meio da parede norte (z=0), ladeado por (0,0) e (10,0).
        let facing = entrance_facing_from_wall((5, 0), (0, 0), (10, 0), CENTROID);
        assert_eq!(facing, Some(DoorFacing::North));
    }

    #[test]
    fn entrance_on_south_wall_faces_south() {
        // Parede sul (z=10), ladeada por (10,10) e (0,10).
        let facing = entrance_facing_from_wall((5, 10), (10, 10), (0, 10), CENTROID);
        assert_eq!(facing, Some(DoorFacing::South));
    }

    #[test]
    fn entrance_on_east_wall_faces_east() {
        // Parede leste (x=10), ladeada por (10,0) e (10,10).
        let facing = entrance_facing_from_wall((10, 5), (10, 0), (10, 10), CENTROID);
        assert_eq!(facing, Some(DoorFacing::East));
    }

    #[test]
    fn entrance_on_west_wall_faces_west() {
        // Parede oeste (x=0), ladeada por (0,10) e (0,0).
        let facing = entrance_facing_from_wall((0, 5), (0, 10), (0, 0), CENTROID);
        assert_eq!(facing, Some(DoorFacing::West));
    }

    #[test]
    fn degenerate_segment_returns_none() {
        // prev == next: sem direção de parede definida.
        let facing = entrance_facing_from_wall((5, 0), (0, 0), (0, 0), CENTROID);
        assert_eq!(facing, None);
    }
}

/// Determines which block to place at a specific wall position (wall, window, or accent)
/// 🚨 BESM-6: Injeção de Detecção de Matriz de Fachada O(1)
#[inline]
/// Fileira da parede dentro do seu pavimento: 0 na cota do piso/laje
/// (`calculate_floor_levels`), 1, 2, … acima. As janelas, faixas e sacadas
/// seguiam `h % 4` na cota ABSOLUTA — sem relação com onde as lajes estão —,
/// então a faixa entre andares caía em altura arbitrária e a janela cortava a
/// laje de um prédio para o outro.
fn wall_row(config: &BuildingConfig, h: i32) -> i32 {
    wall_row_at(config.start_y_offset, config.building_height, h)
}

fn wall_row_at(start_y_offset: i32, building_height: i32, h: i32) -> i32 {
    let rel = h - start_y_offset;
    let extra = ground_floor_extra(building_height);
    if rel < extra + FLOOR_PITCH_BLOCKS {
        rel
    } else {
        (rel - extra) % FLOOR_PITCH_BLOCKS
    }
}

/// Coordenada de um ponto de parede AO LONGO dela: o eixo dominante do
/// segmento (`bx` se a parede é mais horizontal, `bz` se mais vertical). É o
/// que dá a fase das colunas de janela, pilar e veneziana.
///
/// Antes a fase era `bx + bz`. Numa parede diagonal na direção (1, −1) essa
/// soma é CONSTANTE: a parede inteira virava vidro, ou nenhuma janela; na
/// direção (1, 1), ela anda de 2 em 2, e 2/3 das colunas viravam vidro. O
/// traçado do Guará é girado ~45°, e as faixas contínuas de vidro azul nas
/// fachadas vinham daí. O traço de Bresenham avança um bloco por passo no
/// eixo dominante, então a coordenada dele alterna janela e parede em
/// qualquer direção, e é absoluta: uma parede reta em vários segmentos
/// mantém a fase.
#[inline]
fn along_wall(bx: i32, bz: i32, seg_dx: i32, seg_dz: i32) -> i32 {
    if seg_dx.abs() >= seg_dz.abs() {
        bx
    } else {
        bz
    }
}

/// Janela: da fileira 2 até o teto do pavimento — a fileira 1 é o peitoril
/// (1 bloco ≈ 0,75 m) e a 0 é a laje. Antes o vidro ia do piso ao teto em
/// todo prédio "regular", e casa térrea virava vitrine.
fn is_window_row(config: &BuildingConfig, h: i32) -> bool {
    wall_row(config, h) >= 2
}

/// Parede com as janelas da planta (§77): laje e peitoril de parede; o vão
/// nas fiadas de janela (o basculante do banheiro só na de cima). No térreo
/// do bloco baixo, o padrão regular de antes.
fn janela_pela_planta(
    config: &BuildingConfig,
    mapa: &HashMap<(i32, i32), Janela>,
    bx: i32,
    h: i32,
    bz: i32,
    s: i32,
) -> Block {
    let rel = h - config.start_y_offset;
    let extra = ground_floor_extra(config.building_height);
    let terreo = rel < extra + FLOOR_PITCH_BLOCKS;
    let row = wall_row(config, h);
    if terreo && !config.planta_no_terreo {
        return if is_window_row(config, h) && s.rem_euclid(6) < 3 {
            config.window_block
        } else {
            config.wall_block
        };
    }
    // Prumada do vão na cor da faixa observada (`cor_faixas`): na ponta da
    // torre do Guará Master (Street View, 06/2024), as varandas empilhadas
    // são colunas vermelhas recuadas com as janelas dentro, entre panos
    // brancos cegos. A coluna do vão e a vizinha de cada lado, do 1º
    // pavimento ao topo, laje incluída.
    let na_prumada = || {
        [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]
            .iter()
            .any(|&(dx, dz)| mapa.contains_key(&(bx + dx, bz + dz)))
    };
    // Riachuelo (QE 2 Bl I, Street View 06/2026): o inverso — baias brancas
    // com as janelas e panos terracota cegos entre elas.
    let parede = match (config.band_block, config.faixas_em) {
        (Some(band), Some(FaixasEm::Vaos)) if na_prumada() => band,
        (Some(band), Some(FaixasEm::Cegas)) if !na_prumada() => band,
        _ => config.wall_block,
    };
    if is_slab_row(config, h) && config.use_accent_lines && parede == config.wall_block {
        return config.accent_block;
    }
    let topo = if terreo {
        extra + FLOOR_PITCH_BLOCKS - 1
    } else {
        FLOOR_PITCH_BLOCKS - 1
    };
    match mapa.get(&(bx, bz)) {
        Some(Janela::Alta) if row == topo => config.window_block,
        Some(Janela::Alta) | None => parede,
        Some(_) if is_window_row(config, h) => config.window_block,
        Some(_) => parede,
    }
}

/// Fileira de laje (faixa entre pavimentos, peitoril externo, sacada).
fn is_slab_row(config: &BuildingConfig, h: i32) -> bool {
    h > config.start_y_offset + 1 && wall_row(config, h) == 0
}

fn determine_wall_block_at_position(
    bx: i32,
    h: i32,
    bz: i32,
    s: i32,
    config: &BuildingConfig,
) -> Block {
    // ==========================================
    // 1. LOD3 BYPASS: O DITAME DO ARQUITETO
    // ==========================================
    if let Some(ref facade) = config.facade_map {
        // Verifica Janelas Milimétricas
        for window in &facade.windows {
            if window.contains(bx, h, bz) {
                return config.window_block;
            }
        }

        // Verifica Portas Milimétricas
        for door in &facade.doors {
            if door.contains(bx, h, bz) {
                // A porta do CityGML usa a textura da janela de vidro na escala monumental
                // (porta de vidro do planalto), ou um bloco escuro dependendo da porta.
                // Mas para garantir que não pareça parede, injetamos vidro ou ar:
                return BLACK_STAINED_GLASS;
            }
        }

        // Se o prédio LOD3 tem matriz de fachada, o que não for vão é parede
        return config.wall_block;
    }

    // ==========================================
    // 2. PROCEDURAL FALLBACK (Modo Legado)
    // ==========================================

    // Parede-meia (§84): empena cega encostada no prédio do lote vizinho.
    if config.paredes_meias.contains(&(bx, bz)) {
        return config.wall_block;
    }

    // Pilotis observado (registro de condomínios): o térreo é aberto, só os
    // pilares — no bloco da QI 16 (Street View, 06/2024), carros estacionados
    // sob os três pavimentos.
    if config.pilotis {
        let rel = h - config.start_y_offset;
        if rel >= 1 && rel < ground_floor_extra(config.building_height) + FLOOR_PITCH_BLOCKS {
            return if s.rem_euclid(PILOTIS_SPACING) == 0 {
                config.wall_block
            } else {
                AIR
            };
        }
    }

    // Faixa vertical observada (registro de condomínios): do térreo ao topo,
    // por cima de janela e laje.
    // Com as janelas pela planta (§77), a cor da faixa vai para as prumadas
    // dos vãos (`janela_pela_planta`), e não a um período fixo.
    // Faixa só nas pontas (§91): a prumada da ponta da fachada comprida.
    if let (Some(FaixasEm::Pontas), Some(band)) = (config.faixas_em, config.band_block) {
        if h > config.start_y_offset && config.faixa_pontas.contains(&(bx, bz)) {
            return band;
        }
    }
    let faixa_periodica = !matches!(config.faixas_em, Some(FaixasEm::Pontas))
        && (config.janelas_planta.is_none() || config.ribbon_windows || config.faixas_em.is_none());
    if let (true, Some(band)) = (faixa_periodica, config.band_block) {
        if h > config.start_y_offset && s.rem_euclid(FACADE_BAND_PERIOD) == FACADE_BAND_PHASE {
            return band;
        }
    }

    // Faixa da laje observada: a fiada de laje de cada pavimento.
    if let Some(slab) = config.slab_band_block {
        if is_slab_row(config, h) {
            return slab;
        }
    }

    // 🚨 Pilotis: assinatura modernista de Brasília (Niemeyer). O térreo dos prédios
    // de Governo fica aberto sobre pilares espaçados em vez de parede cheia, deixando
    // o volume "flutuar" — só se aplica ao primeiro pavimento (abaixo do 1º piso real).
    if config.category == BuildingCategory::Government && h <= config.start_y_offset + 3 {
        let is_pilotis_pillar = s.rem_euclid(6) == 0;
        return if is_pilotis_pillar {
            config.wall_block
        } else {
            AIR
        };
    }

    // 🚨 Fachada de loja de rua (categoria Commercial, prédios baixos): térreo
    // em vitrine de vidro entre pilares, testeira colorida (letreiro) na fiada
    // acima da vitrine — a mesma paleta `VITRINE_COLORS` das galerias internas
    // dos shoppings, escolhida por prédio. Os andares de cima seguem a grade
    // comercial normal (uso misto: loja embaixo, escritório/apartamento em cima).
    if (config.category == BuildingCategory::Commercial && !config.is_tall_building)
        || config.terreo_lojas
    {
        let rel_h = h - config.start_y_offset;
        if (1..=3).contains(&rel_h) {
            let is_pier = s.rem_euclid(5) == 0;
            return if is_pier { config.wall_block } else { GLASS };
        }
        if rel_h == 4 {
            let idx = (config.element_id % VITRINE_COLORS.len() as u64) as usize;
            return VITRINE_COLORS[idx];
        }
    }

    if !config.has_windows {
        let use_accent_line = config.use_accent_lines && is_slab_row(config, h);
        if use_accent_line {
            return config.accent_block;
        }
        return config.wall_block;
    }

    let above_floor = h > config.start_y_offset + 1;

    let base_block = if let (false, Some(mapa)) = (config.ribbon_windows, &config.janelas_planta) {
        janela_pela_planta(config, mapa, bx, h, bz, s)
    } else if config.ribbon_windows {
        // Janela em faixa de prédio residencial (registro de condomínios):
        // laje na cor da laje, peitoril de parede e a faixa de vidro de
        // ponta a ponta — no bloco da QI 16 (Street View, 06/2024), peitoril
        // branco, faixa de vidro escuro e moldura de pastilha a cada andar.
        if is_slab_row(config, h) {
            config.accent_block
        } else if is_window_row(config, h) {
            config.window_block
        } else {
            config.wall_block
        }
    } else if config.use_horizontal_windows {
        // Modern skyscraper pattern: continuous horizontal window bands
        // with stone separation bands at floor levels (every 4th block)
        if is_slab_row(config, h) {
            // Floor-level separation band (stone/accent material)
            config.accent_block
        } else if above_floor {
            // Full-width window band
            config.window_block
        } else {
            config.wall_block
        }
    } else if config.is_tall_building && config.use_vertical_windows {
        // Tall building pattern, vertical window strips alternating with wall columns
        if above_floor && s.rem_euclid(2) == 0 {
            config.window_block
        } else {
            config.wall_block
        }
    } else {
        // Regular building pattern
        let is_window_position = is_window_row(config, h) && s.rem_euclid(6) < 3;

        if is_window_position {
            config.window_block
        } else {
            let slab_row = is_slab_row(config, h);
            let use_accent_line = config.use_accent_lines && slab_row;
            let use_vertical_accent_here =
                config.use_vertical_accent && slab_row && s.rem_euclid(6) < 3;

            if use_accent_line || use_vertical_accent_here {
                config.accent_block
            } else {
                config.wall_block
            }
        }
    };

    // 🚨 Cobogó/Brise-soleil: nos andares de Governo, a "janela" vira um bloco vazado
    // (o mesmo elemento vazado de concreto usado em muros — COPPER_GRATE), lendo como
    // tela de ventilação em vez de vidro comum.
    if config.category == BuildingCategory::Government && base_block == config.window_block {
        COPPER_GRATE
    } else {
        base_block
    }
}

// ============================================================================
// Residential Window Decorations (Shutters & Window Boxes)
// ============================================================================

/// Trapdoor base blocks available for shutters (chosen once per building).
const SHUTTER_TRAPDOOR_OPTIONS: [Block; 4] = [
    OAK_TRAPDOOR_OPEN_NORTH, // re-used just for its name "oak_trapdoor"
    DARK_OAK_TRAPDOOR,
    SPRUCE_TRAPDOOR,
    BIRCH_TRAPDOOR,
];

/// Slab base blocks available for window sills (chosen once per building).
const SILL_SLAB_OPTIONS: [Block; 5] = [
    QUARTZ_SLAB_TOP,  // quartz_slab
    STONE_BRICK_SLAB, // stone_brick_slab
    MUD_BRICK_SLAB,   // mud_brick_slab
    OAK_SLAB,         // oak_slab
    BRICK_SLAB,       // brick_slab
];

/// Potted plant options for window boxes (chosen randomly per pot).
const POTTED_PLANT_OPTIONS: [Block; 4] = [
    FLOWER_POT, // potted_poppy
    POTTED_RED_TULIP,
    POTTED_DANDELION,
    POTTED_BLUE_ORCHID,
];

/// Creates a `BlockWithProperties` for an open trapdoor with the given
/// base block and facing direction string.
fn make_open_trapdoor(base: Block, facing: &str) -> BlockWithProperties {
    let mut map: HashMap<String, Value> = HashMap::new();
    map.insert("facing".to_string(), Value::String(facing.to_string()));
    map.insert("open".to_string(), Value::String("true".to_string()));
    map.insert("half".to_string(), Value::String("top".to_string()));
    BlockWithProperties::new(base, Some(Value::Compound(map)))
}

/// Creates a `BlockWithProperties` for a top-half slab.
fn make_top_slab(base: Block) -> BlockWithProperties {
    let mut map: HashMap<String, Value> = HashMap::new();
    map.insert("type".to_string(), Value::String("top".to_string()));
    BlockWithProperties::new(base, Some(Value::Compound(map)))
}

/// Returns the facing string for the wall's outward normal.
fn facing_for_normal(nx: i32, nz: i32) -> &'static str {
    match (nx, nz) {
        (1, _) => "east",
        (-1, _) => "west",
        (_, 1) => "south",
        _ => "north",
    }
}

/// Varandas empilhadas de torre residencial (`pincelism:varandas`, registro
/// de condomínios): `guarda_corpo,a_cada`. Em todo pavimento acima do térreo,
/// diante de um grupo de janelas a cada `a_cada` (as janelas ocupam as colunas
/// 0–2 de cada ciclo de 6, `along_wall`), uma laje de 1 bloco para fora com
/// guarda-corpo de vidro (ou grade, ou alvenaria na cor da parede) — a coluna de varandas que, no Street
/// View das torres do Dolce Vitta (06/2026), marca a fachada de alto a baixo.
/// As sacadas sorteadas de `generate_residential_window_decorations` são de
/// prédio baixo (8% das janelas, com mobília) e não chegam às torres.
fn generate_tower_balconies(
    editor: &mut WorldEditor,
    element: &ProcessedWay,
    config: &BuildingConfig,
    spec: &str,
) {
    let mut it = spec.split(',');
    // `alvenaria` (§92): o parapeito cheio, na cor da fachada, das sacadas
    // em balanço dos prédios de 4 e 5 pavimentos do Polo e da QE 40.
    let rail = match it.next().map(str::trim) {
        Some("grade") => IRON_BARS,
        Some("alvenaria") => config.wall_block,
        _ => GLASS_PANE,
    };
    let every = it
        .next()
        .and_then(|v| v.trim().parse::<i32>().ok())
        .unwrap_or(2)
        .max(1);
    if element.nodes.len() < 3 {
        return;
    }
    let n = element.nodes.len() as i64;
    let cx = (element.nodes.iter().map(|p| p.x as i64).sum::<i64>() / n) as i32;
    let cz = (element.nodes.iter().map(|p| p.z as i64).sum::<i64>() / n) as i32;
    let floor_slab = make_top_slab(SMOOTH_STONE_SLAB);
    let top = config.start_y_offset + config.building_height - 3;
    for w in element.nodes.windows(2) {
        let (x1, z1, x2, z2) = (w[0].x, w[0].z, w[1].x, w[1].z);
        let (seg_dx, seg_dz) = (x2 - x1, z2 - z1);
        if seg_dx == 0 && seg_dz == 0 {
            continue;
        }
        // Normal para fora (oposta ao centroide), no eixo dominante.
        let (na_x, na_z) = (-seg_dz, seg_dx);
        let (mx, mz) = ((x1 + x2) / 2, (z1 + z2) / 2);
        let dot = (mx - cx) as i64 * na_x as i64 + (mz - cz) as i64 * na_z as i64;
        let (rx, rz) = if dot >= 0 {
            (na_x, na_z)
        } else {
            (-na_x, -na_z)
        };
        let (nx, nz) = if rx.abs() >= rz.abs() {
            (rx.signum(), 0)
        } else {
            (0, rz.signum())
        };
        for (bx, _, bz) in bresenham_line(x1, 0, z1, x2, 0, z2) {
            let s = along_wall(bx, bz, seg_dx, seg_dz);
            // Com as janelas pela planta (§78), a varanda fica na frente do
            // vão da sala (e não num período fixo, que a punha diante de
            // parede cega): no Riachuelo e no Guará Master as varandas
            // empilhadas são as das salas.
            let na_frente = match &config.janelas_planta {
                Some(mapa) => mapa.get(&(bx, bz)) == Some(&Janela::Larga),
                None => s.rem_euclid(6) < 3 && s.div_euclid(6).rem_euclid(every) == 0,
            };
            if !na_frente || config.paredes_meias.contains(&(bx, bz)) {
                continue;
            }
            let (px, pz) = (bx + nx, bz + nz);
            // Do 1º pavimento acima do térreo até 3 fileiras abaixo do topo.
            for h in (config.start_y_offset + FLOOR_PITCH_BLOCKS)..=top {
                if !is_slab_row(config, h) {
                    continue;
                }
                let y = h + config.abs_terrain_offset;
                editor.set_block_with_properties_absolute(
                    floor_slab.clone(),
                    px,
                    y,
                    pz,
                    Some(&[AIR]),
                    None,
                );
                editor.set_block_absolute(rail, px, y + 1, pz, Some(&[AIR]), None);
            }
        }
    }
}

/// Adds shutters and window sills (with occasional flower pots) to
/// **non-tall residential / house** buildings.
///
/// *Shutters* — open trapdoors placed one block outward from the wall
/// beside windows.  Both sides always appear together.  The trapdoor
/// material is chosen randomly per building.
///
/// *Window sills* — slabs spanning the full window width, one block outward
/// at the floor row below each window band.  A flower pot sits on one or
/// two of the three slab positions.  Slab material is random per building.
fn generate_residential_window_decorations(
    editor: &mut WorldEditor,
    element: &ProcessedWay,
    config: &BuildingConfig,
) {
    // Only non-tall residential / house buildings get decorations.
    if config.is_tall_building {
        return;
    }
    if !matches!(
        config.category,
        BuildingCategory::Residential | BuildingCategory::House
    ) {
        return;
    }
    if !config.has_windows {
        return;
    }

    // --- Per-building random material choices ---
    let mut rng = element_rng(element.id);
    let trapdoor_base =
        SHUTTER_TRAPDOOR_OPTIONS[rng.random_range(0..SHUTTER_TRAPDOOR_OPTIONS.len())];
    let sill_base = SILL_SLAB_OPTIONS[rng.random_range(0..SILL_SLAB_OPTIONS.len())];
    let sill_block = make_top_slab(sill_base);

    // We need the building centroid so we can figure out which side of
    // each wall segment is "outside".
    let (cx, cz) = {
        let mut sx: i64 = 0;
        let mut sz: i64 = 0;
        let n = element.nodes.len() as i64;
        for node in &element.nodes {
            sx += node.x as i64;
            sz += node.z as i64;
        }
        if n == 0 {
            return;
        }
        ((sx / n) as i32, (sz / n) as i32)
    };

    let mut previous_node: Option<(i32, i32)> = None;

    for node in &element.nodes {
        let (x2, z2) = (node.x, node.z);
        if let Some((x1, z1)) = previous_node {
            // Direction along the wall segment
            let seg_dx = x2 - x1;
            let seg_dz = z2 - z1;

            // Candidate outward normal (perpendicular to segment direction)
            let (na_x, na_z) = (-seg_dz, seg_dx);

            // Mid-point of the segment
            let mid_x = (x1 + x2) / 2;
            let mid_z = (z1 + z2) / 2;

            // Pick the normal that points AWAY from the centroid.
            let dot = (mid_x - cx) as i64 * na_x as i64 + (mid_z - cz) as i64 * na_z as i64;
            let (raw_nx, raw_nz) = if dot >= 0 {
                (na_x, na_z)
            } else {
                (-na_x, -na_z)
            };

            // Snap to the dominant axis so the normal is always one of
            // (±1, 0) or (0, ±1).
            let (out_nx, out_nz) = if raw_nx.abs() >= raw_nz.abs() {
                (raw_nx.signum(), 0)
            } else {
                (0, raw_nz.signum())
            };

            // Skip degenerate normals (zero-length segment)
            if out_nx == 0 && out_nz == 0 {
                previous_node = Some((x2, z2));
                continue;
            }

            let facing = facing_for_normal(out_nx, out_nz);
            let trapdoor_bwp = make_open_trapdoor(trapdoor_base, facing);

            // Wall tangent (axis-aligned): perpendicular to the outward
            // normal inside the XZ plane.
            let (tan_x, tan_z) = (-out_nz, out_nx);

            // Walk the bresenham points of this wall segment
            let points =
                bresenham_line(x1, config.start_y_offset, z1, x2, config.start_y_offset, z2);

            for (bx, _, bz) in &points {
                let bx = *bx;
                let bz = *bz;
                // Empena cega (parede-meia, §84): sem janela, sem veneziana
                // nem peitoril.
                if config.paredes_meias.contains(&(bx, bz)) {
                    continue;
                }

                // Mesma fase das janelas (`along_wall`).
                let s = along_wall(bx, bz, seg_dx, seg_dz);
                let mod6 = s.rem_euclid(6); // always 0..5

                // --- Shutters ---
                // mod6 == 3 or 5 are the wall blocks flanking a window strip.
                // Both sides share the same roll (seeded on window centre).
                if mod6 == 3 || mod6 == 5 {
                    let centre_sum = if mod6 == 3 { s - 2 } else { s + 2 };
                    let shutter_roll =
                        coord_rng(centre_sum, config.start_y_offset, centre_sum, element.id)
                            .random_range(0u32..100);
                    if shutter_roll < 25 {
                        for h in (config.start_y_offset + 1)
                            ..=(config.start_y_offset + config.building_height)
                        {
                            if is_window_row(config, h) {
                                editor.set_block_with_properties_absolute(
                                    trapdoor_bwp.clone(),
                                    bx + out_nx,
                                    h + config.abs_terrain_offset,
                                    bz + out_nz,
                                    Some(&[AIR]),
                                    None,
                                );
                            }
                        }
                    }
                }

                // --- Window Sills / Balconies ---
                // Window columns are mod6 ∈ {0, 1, 2}.
                // At each floor's slab row (`is_slab_row`) we decide once per window
                // whether this floor gets a sill OR a balcony (mutually
                // exclusive).  The decision is shared across all three
                // columns via a seed derived from the window centre.
                if mod6 < 3 {
                    // Stop 3 rows before the top so every sill has a
                    // full window (h+1..h+3) above it, avoids placing
                    // sills at the roof line.
                    let sill_max = config.start_y_offset + config.building_height - 3;
                    for h in (config.start_y_offset + 2)..=sill_max {
                        if is_slab_row(config, h) {
                            let floor_idx = (h - config.start_y_offset) / FLOOR_PITCH_BLOCKS;

                            // Shared roll seeded from the window centre.
                            let centre_sum = match mod6 {
                                0 => s + 1,
                                1 => s,
                                _ => s - 1,
                            };
                            let decoration_roll = coord_rng(
                                centre_sum.wrapping_add(floor_idx * 3),
                                h,
                                centre_sum.wrapping_add(floor_idx * 5),
                                element.id,
                            )
                            .random_range(0u32..100);

                            let abs_y = h + config.abs_terrain_offset;

                            if decoration_roll < 15 {
                                // --- Window sill ---
                                let lx = bx + out_nx;
                                let lz = bz + out_nz;

                                editor.set_block_with_properties_absolute(
                                    sill_block.clone(),
                                    lx,
                                    abs_y,
                                    lz,
                                    Some(&[AIR]),
                                    None,
                                );

                                let mut pot_rng =
                                    coord_rng(bx, abs_y, bz.wrapping_add(floor_idx), element.id);
                                let pot_here = if mod6 == 1 {
                                    pot_rng.random_range(0u32..100) < 70
                                } else {
                                    pot_rng.random_range(0u32..100) < 25
                                };
                                if pot_here {
                                    let plant = POTTED_PLANT_OPTIONS
                                        [pot_rng.random_range(0..POTTED_PLANT_OPTIONS.len())];
                                    editor.set_block_absolute(
                                        plant,
                                        lx,
                                        abs_y + 1,
                                        lz,
                                        Some(&[AIR]),
                                        None,
                                    );
                                }
                            } else if decoration_roll < 23 && mod6 == 1 {
                                // --- Balcony (placed once from centre col) ---
                                // A small 3-wide × 2-deep platform with
                                // open-trapdoor railing around the outer
                                // edge and occasional furniture.
                                //
                                // Top-down layout (outward = up):
                                //  depth 3:  [Tf] [Tf] [Tf]  front fence
                                //  depth 2:  [ f] [ f] [ f]  floor
                                //  depth 1:  [ f] [ f] [ f]  floor
                                //            wall wall wall
                                // Side fences at t=±2, depths 1–2.

                                let balcony_floor = make_top_slab(SMOOTH_STONE_SLAB);

                                // Facing strings for fences:
                                // Front fence faces back toward building
                                let front_facing = facing_for_normal(out_nx, out_nz);
                                // Side fences face inward along tangent
                                let left_facing = facing_for_normal(-tan_x, -tan_z);
                                let right_facing = facing_for_normal(tan_x, tan_z);

                                let front_fence = make_open_trapdoor(trapdoor_base, front_facing);
                                let left_fence = make_open_trapdoor(trapdoor_base, left_facing);
                                let right_fence = make_open_trapdoor(trapdoor_base, right_facing);

                                // Place floor slabs (3 wide × 2 deep)
                                for t in -1i32..=1 {
                                    let fx = bx + tan_x * t;
                                    let fz = bz + tan_z * t;

                                    for depth in 1i32..=2 {
                                        let px = fx + out_nx * depth;
                                        let pz = fz + out_nz * depth;

                                        editor.set_block_with_properties_absolute(
                                            balcony_floor.clone(),
                                            px,
                                            abs_y,
                                            pz,
                                            Some(&[AIR]),
                                            None,
                                        );
                                    }
                                }

                                // Front fence: trapdoors at depth 3
                                for t in -1i32..=1 {
                                    let fx = bx + tan_x * t + out_nx * 3;
                                    let fz = bz + tan_z * t + out_nz * 3;
                                    editor.set_block_with_properties_absolute(
                                        front_fence.clone(),
                                        fx,
                                        abs_y + 1,
                                        fz,
                                        Some(&[AIR]),
                                        None,
                                    );
                                }

                                // Side fences: trapdoors at t=±2, depths 1–2
                                for depth in 1i32..=2 {
                                    // Left side (t = -2)
                                    let lx = bx + tan_x * -2 + out_nx * depth;
                                    let lz = bz + tan_z * -2 + out_nz * depth;
                                    editor.set_block_with_properties_absolute(
                                        left_fence.clone(),
                                        lx,
                                        abs_y + 1,
                                        lz,
                                        Some(&[AIR]),
                                        None,
                                    );

                                    // Right side (t = +2)
                                    let rx = bx + tan_x * 2 + out_nx * depth;
                                    let rz = bz + tan_z * 2 + out_nz * depth;
                                    editor.set_block_with_properties_absolute(
                                        right_fence.clone(),
                                        rx,
                                        abs_y + 1,
                                        rz,
                                        Some(&[AIR]),
                                        None,
                                    );
                                }

                                // Occasional furniture on the balcony floor
                                let mut furn_rng = coord_rng(
                                    bx.wrapping_add(floor_idx * 11),
                                    abs_y,
                                    bz.wrapping_add(floor_idx * 17),
                                    element.id,
                                );
                                let furniture_roll = furn_rng.random_range(0u32..100);

                                if furniture_roll < 30 {
                                    // Cauldron "planter" with a leaf block
                                    // on top, placed at depth 1 on one side
                                    let side = if furn_rng.random_bool(0.5) { -1i32 } else { 1 };
                                    let cx = bx + tan_x * side + out_nx;
                                    let cz = bz + tan_z * side + out_nz;
                                    editor.set_block_absolute(
                                        CAULDRON,
                                        cx,
                                        abs_y + 1,
                                        cz,
                                        Some(&[AIR]),
                                        None,
                                    );
                                    editor.set_block_absolute(
                                        OAK_LEAVES,
                                        cx,
                                        abs_y + 2,
                                        cz,
                                        Some(&[AIR]),
                                        None,
                                    );
                                } else if furniture_roll < 55 {
                                    // Stair "chair" facing outward
                                    let side = if furn_rng.random_bool(0.5) { -1i32 } else { 1 };
                                    let sx = bx + tan_x * side + out_nx;
                                    let sz = bz + tan_z * side + out_nz;
                                    let stair_facing = match facing_for_normal(-out_nx, -out_nz) {
                                        "north" => StairFacing::North,
                                        "south" => StairFacing::South,
                                        "east" => StairFacing::East,
                                        _ => StairFacing::West,
                                    };
                                    let chair = create_stair_with_properties(
                                        OAK_STAIRS,
                                        stair_facing,
                                        StairShape::Straight,
                                    );
                                    editor.set_block_with_properties_absolute(
                                        chair,
                                        sx,
                                        abs_y + 1,
                                        sz,
                                        Some(&[AIR]),
                                        None,
                                    );
                                }
                            }
                        }
                    }
                }
            }
        }

        previous_node = Some((x2, z2));
    }
}

// ============================================================================
// Hospital Decorations
// ============================================================================

/// Generates a helipad marking on the flat roof of a hospital.
///
/// Layout (7×7 yellow concrete pad with a 5×5 "H" pattern):
/// The pad is placed near the centre of the roof surface.
fn generate_hospital_helipad(
    editor: &mut WorldEditor,
    element: &ProcessedWay,
    floor_area: &[(i32, i32)],
    config: &BuildingConfig,
) {
    if floor_area.is_empty() {
        return;
    }

    let floor_set: HashSet<(i32, i32)> = floor_area.iter().copied().collect();

    // Roof surface Y (on top of the flat roof)
    let roof_y = config.start_y_offset + config.building_height + config.abs_terrain_offset + 1;

    // Find centre of the building footprint
    let bounds = BuildingBounds::from_nodes(&element.nodes);
    let center_x = (bounds.min_x + bounds.max_x) / 2;
    let center_z = (bounds.min_z + bounds.max_z) / 2;

    let pad_half = 3; // 7×7 pad → half-size = 3

    // Verify the 7×7 area fits within the roof
    let pad_fits = (-pad_half..=pad_half).all(|dx| {
        (-pad_half..=pad_half).all(|dz| floor_set.contains(&(center_x + dx, center_z + dz)))
    });

    if !pad_fits {
        return;
    }

    let replace_any: &[Block] = &[];

    // The "H" character in a 5×5 grid (centred inside the 7×7 pad)
    // Rows/cols indexed -2..=2
    let is_h = |col: i32, row: i32| -> bool {
        let ac = col.abs();
        let ar = row.abs();
        // Two vertical bars at col ±2, plus horizontal bar at row 0
        ac == 2 || (ar == 0 && ac <= 2)
    };

    for dx in -pad_half..=pad_half {
        for dz in -pad_half..=pad_half {
            let bx = center_x + dx;
            let bz = center_z + dz;

            // Outer ring is always yellow
            let is_border = dx.abs() == pad_half || dz.abs() == pad_half;

            let block = if is_border {
                YELLOW_CONCRETE
            } else if is_h(dx, dz) {
                WHITE_CONCRETE
            } else {
                YELLOW_CONCRETE
            };

            editor.set_block_absolute(block, bx, roof_y, bz, None, Some(replace_any));
        }
    }
}

/// Generates floors and ceilings for the building interior
#[allow(clippy::too_many_arguments)]
fn generate_floors_and_ceilings(
    editor: &mut WorldEditor,
    cached_floor_area: &[(i32, i32)],
    config: &BuildingConfig,
    args: &Args,
    generate_non_flat_roof: bool,
) -> HashSet<(i32, i32)> {
    let mut processed_points: HashSet<(i32, i32)> = HashSet::new();
    let ceiling_light_block = if config.is_abandoned_building {
        COBWEB
    } else {
        GLOWSTONE
    };

    for &(x, z) in cached_floor_area {
        if !processed_points.insert((x, z)) {
            continue;
        }

        // Set ground floor
        editor.set_block_absolute(
            config.floor_block,
            x,
            config.start_y_offset + config.abs_terrain_offset,
            z,
            None,
            None,
        );

        // Set intermediate ceilings with light fixtures
        if config.building_height > 4 {
            // Lajes no passo de `calculate_floor_levels`; a última deixa ao
            // menos 3 de ar até o topo da parede.
            let first = config.start_y_offset
                + ground_floor_extra(config.building_height)
                + FLOOR_PITCH_BLOCKS;
            for h in (first..config.start_y_offset + config.building_height - 2)
                .step_by(FLOOR_PITCH_BLOCKS as usize)
            {
                let block = if x % 5 == 0 && z % 5 == 0 {
                    ceiling_light_block
                } else {
                    config.floor_block
                };
                editor.set_block_absolute(block, x, h + config.abs_terrain_offset, z, None, None);
            }
        } else if x % 5 == 0 && z % 5 == 0 {
            // Single floor building with ceiling light
            editor.set_block_absolute(
                ceiling_light_block,
                x,
                config.start_y_offset + config.building_height + config.abs_terrain_offset,
                z,
                None,
                None,
            );
        }

        // Set top ceiling (only if flat roof or no roof generation)
        // Use the resolved style flag, not just the OSM tag, since auto-gabled roofs
        // may be generated for residential buildings without a roof:shape tag
        let has_flat_roof = !args.roof || !generate_non_flat_roof;

        if has_flat_roof {
            editor.set_block_absolute(
                config.flat_top_block,
                x,
                config.start_y_offset + config.building_height + config.abs_terrain_offset + 1,
                z,
                None,
                None,
            );
        }
    }

    processed_points
}

/// Calculates floor levels for multi-story buildings
/// Cota do piso de cada pavimento: o térreo em `start_y_offset`, os demais a
/// cada `FLOOR_PITCH_BLOCKS` depois do térreo (alto só em prédio, ver
/// `ground_floor_extra`) — as mesmas lajes de `generate_floors_and_ceilings`.
fn calculate_floor_levels(start_y_offset: i32, building_height: i32) -> Vec<i32> {
    let extra = ground_floor_extra(building_height);
    let top = start_y_offset + building_height;
    let mut floor_levels = vec![start_y_offset];
    let mut level = start_y_offset + extra + FLOOR_PITCH_BLOCKS;
    while level <= top - 3 {
        floor_levels.push(level);
        level += FLOOR_PITCH_BLOCKS;
    }
    floor_levels
}

/// Calculates roof peak height for chimney placement
fn calculate_roof_peak_height(
    bounds: &BuildingBounds,
    start_y_offset: i32,
    building_height: i32,
) -> i32 {
    let building_size = bounds.width().max(bounds.length());
    let base_height = start_y_offset + building_height;
    let roof_height_boost = (3.0 + (building_size as f64 * 0.15).ln().max(1.0)) as i32;
    base_height + roof_height_boost
}

/// Parses roof:shape tag into RoofType enum
fn parse_roof_type(roof_shape: &str) -> RoofType {
    match roof_shape {
        "gabled" => RoofType::Gabled,
        "hipped" | "half-hipped" | "gambrel" | "mansard" | "round" => RoofType::Hipped,
        "skillion" => RoofType::Skillion,
        "pyramidal" => RoofType::Pyramidal,
        "dome" | "onion" | "cone" | "circular" | "spherical" => RoofType::Dome,
        _ => RoofType::Flat,
    }
}

/// Checks if building type qualifies for automatic gabled roof
fn qualifies_for_auto_gabled_roof(building_type: &str) -> bool {
    matches!(
        building_type,
        "apartments" | "residential" | "house" | "yes"
    )
}

// ============================================================================
// Main Building Generation Function
// ============================================================================

#[inline]
pub fn generate_buildings(
    editor: &mut WorldEditor,
    element: &ProcessedWay,
    args: &Args,
    relation_levels: Option<i32>,
    hole_polygons: Option<&[HolePolygon]>,
    flood_fill_cache: &FloodFillCache,
) {
    // Early return for underground buildings
    if should_skip_underground_building(element) {
        return;
    }

    // Intercept tomb=pyramid: generate a sandstone pyramid instead of a building
    if element.tags.get("tomb").map(|v: &String| v.as_str()) == Some("pyramid") {
        historic::generate_pyramid(editor, element, args, flood_fill_cache);
        return;
    }

    // 🚨 Interceptador de Monumentos Únicos: prédios com nome batendo em landmarks.rs
    // (Congresso Nacional, Palácio do Planalto, STF, Itamaraty, Catedral etc.) usam seu
    // desenho artesanal específico em vez do gerador paramétrico genérico abaixo.
    if !element.nodes.is_empty() {
        let landmark_ground_y = editor.get_ground_level(element.nodes[0].x, element.nodes[0].z);
        if landmarks::generate_unique_landmark(editor, element, landmark_ground_y) {
            return;
        }
    }

    // Parse min_level from tags
    let min_level = element
        .tags
        .get("building:min_level")
        .and_then(|s: &String| s.parse::<i32>().ok())
        .unwrap_or(0);

    let scale_factor = args.scale;
    let abs_terrain_offset = if !args.terrain { args.ground_level } else { 0 };

    // Topo dos pavimentos de baixo, na métrica de `calculate_building_height`.
    let min_level_offset = min_level_to_offset(min_level);

    // Get cached floor area
    let mut cached_floor_area: Vec<(i32, i32)> =
        flood_fill_cache.get_or_compute(element, args.timeout.as_ref());

    if let Some(holes) = hole_polygons {
        if !holes.is_empty() {
            let outer_area: HashSet<(i32, i32)> = cached_floor_area.iter().copied().collect();
            let mut hole_points: HashSet<(i32, i32)> = HashSet::new();

            for hole in holes {
                if hole.way.nodes.len() < 3 {
                    continue;
                }

                let hole_area = flood_fill_cache.get_or_compute(&hole.way, args.timeout.as_ref());
                if hole_area.is_empty() {
                    continue;
                }

                if !hole_area.iter().any(|pt| outer_area.contains(pt)) {
                    continue;
                }

                for point in hole_area {
                    hole_points.insert(point);
                }
            }

            if !hole_points.is_empty() {
                cached_floor_area.retain(|point| !hole_points.contains(point));
            }
        }
    }

    let cached_footprint_size = cached_floor_area.len();
    if cached_footprint_size == 0 {
        return;
    }

    // Calculate start Y offset (Apoia Vãos Livres)
    let start_y_offset = calculate_start_y_offset(editor, element, args, min_level_offset);

    // Calculate building bounds
    let bounds = BuildingBounds::from_nodes(&element.nodes);

    // Get building type
    let building_type = element
        .tags
        .get("building")
        .or_else(|| element.tags.get("building:part"))
        .map(|s: &String| s.as_str())
        .unwrap_or("yes");

    // Handle shelter amenity
    if element.tags.get("amenity") == Some(&"shelter".to_string()) {
        generate_shelter(
            editor,
            element,
            &cached_floor_area,
            scale_factor.unwrap_or(1.0),
        );
        return;
    }

    if element
        .tags
        .get("building:part")
        .map(|v: &String| v.as_str())
        == Some("roof")
    {
        generate_roof_only_structure(editor, element, &cached_floor_area, args);
        return;
    }

    // Handle special building types with early returns
    if let Some(btype) = element.tags.get("building") {
        match btype.as_str() {
            "shed" if element.tags.contains_key("bicycle_parking") => {
                generate_bicycle_parking_shed(editor, element, &cached_floor_area);
                return;
            }
            "parking" => {
                let (height, _) = calculate_building_height(
                    element,
                    min_level,
                    scale_factor.unwrap_or(1.0),
                    relation_levels,
                );
                generate_parking_building(editor, element, &cached_floor_area, height);
                return;
            }
            "roof" => {
                generate_roof_only_structure(editor, element, &cached_floor_area, args);
                return;
            }
            "bridge" => {
                generate_bridge(editor, element, flood_fill_cache, args.timeout.as_ref());
                return;
            }
            _ => {}
        }

        if element
            .tags
            .get("parking")
            .is_some_and(|p| p == "multi-storey")
        {
            let (height, _) = calculate_building_height(
                element,
                min_level,
                scale_factor.unwrap_or(1.0),
                relation_levels,
            );
            generate_parking_building(editor, element, &cached_floor_area, height);
            return;
        }
    }

    // Calculate building height with type-specific adjustments
    let (mut building_height, is_tall_building) = calculate_building_height(
        element,
        min_level,
        scale_factor.unwrap_or(1.0),
        relation_levels,
    );
    building_height = adjust_height_for_building_type(
        building_type,
        building_height,
        has_height_data(element, relation_levels),
    );

    // Determine building category and get appropriate style preset
    let category = BuildingCategory::from_element(element, is_tall_building, building_height);
    let mut preset = BuildingStylePreset::for_category(category);
    // Bloco residencial alto (8+ pavimentos): grade de janelas com peitoril,
    // não as faixas verticais de vidro de torre de escritório — no Guará, os
    // blocos de apartamento saíam com metade da fachada em vidro azul do chão
    // ao topo, e no 3D do Google Earth são alvenaria pintada com janelas.
    if category == BuildingCategory::TallBuilding && is_residential_tower(element) {
        preset.use_vertical_windows = Some(false);
    }

    // Resolve style with deterministic RNG. Partes de um mesmo prédio (o
    // térreo e as projeções de andares da camada Pavimento do GDF) trazem a
    // mesma `pincelism:style_seed`: sorteado pelo id de cada parte, o
    // material da fachada mudava de um pavimento para o outro.
    let style_seed = element
        .tags
        .get(STYLE_SEED_TAG)
        .and_then(|v| v.parse::<u64>().ok())
        .unwrap_or(element.id);
    let mut rng = element_rng(style_seed);
    let has_multiple_floors = building_height > 6;
    let style = BuildingStyle::resolve(
        &preset,
        element,
        building_type,
        category,
        has_multiple_floors,
        height_to_floors(building_height),
        cached_footprint_size,
        &mut rng,
    );

    // Detect abandoned buildings
    // Obra parada do registro (§83): vãos abertos, sem vidro nem interior.
    let inacabado = element
        .tags
        .get(crate::providers::condominios::UNFINISHED_TAG)
        .is_some_and(|v| v == "sim");
    let is_abandoned_building = element
        .tags
        .get("abandoned")
        .is_some_and(|value| value == "yes")
        || element.tags.contains_key("abandoned:building")
        || inacabado;

    // Telhado da cor OBSERVADA na ortofoto (ver `observed_roof_block`) quando
    // nem o dado (`roof:colour`/`roof:material`) nem o preset do tipo
    // (garagem, galpão, estufa) fixam o material.
    let observed_roof = if preset.roof_block.is_none()
        && !element.tags.contains_key("roof:colour")
        && !element.tags.contains_key("roof:material")
    {
        observed_roof_block(editor, &cached_floor_area)
    } else {
        None
    };

    // 🚨 BESM-6: Extração da Matriz LOD3 de Fachada
    let facade_map = Lod3FacadeMap::from_tags(&element.tags);

    // Create config struct for cleaner function calls
    // Observações do registro de condomínios: faixa da laje, vidro e janela
    // em faixa contínua por pavimento.
    let slab_band = element
        .tags
        .get(crate::providers::condominios::SLAB_COLOUR_TAG)
        .and_then(|c| crate::colors::color_text_to_rgb_tuple(c))
        .map(crate::block_definitions::get_building_wall_block_for_color);
    let ribbon_windows = element
        .tags
        .get(crate::providers::condominios::WINDOWS_TAG)
        .is_some_and(|v| v == "faixa");
    // Janelas pela planta: prédio de apartamentos do registro de condomínios,
    // com o mesmo andar-tipo do interior (`bloco_residencial`, §71–§72, §77).
    let planta = (element
        .tags
        .contains_key(crate::providers::condominios::CONDO_TAG)
        && element.tags.get("building").map(String::as_str) != Some("retail"))
    .then(|| {
        let cotas = calculate_floor_levels(start_y_offset, building_height).len();
        bloco_residencial::tipo_do_elemento(element, cotas)
    })
    .flatten();
    let planta_no_terreo =
        min_level > 0 || matches!(planta, Some((_, bloco_residencial::Tipo::Torre(_))));
    // Faixa das pontas (§91): colunas do contorno nas fachadas compridas, a
    // até `FAIXA_PONTA_BLOCOS` da ponta do eixo comprido.
    let faixa_pontas: HashSet<(i32, i32)> = (element
        .tags
        .get(crate::providers::condominios::BAND_MODE_TAG)
        .map(String::as_str)
        == Some("pontas"))
    .then(|| {
        let ring: Vec<(i32, i32)> = element.nodes.iter().map(|n| (n.x, n.z)).collect();
        crate::element_processing::oriented_frame::OrientedFrame::from_polygon(&ring)
    })
    .flatten()
    .map(|frame| {
        element
            .nodes
            .windows(2)
            .flat_map(|w| bresenham_line(w[0].x, 0, w[0].z, w[1].x, 0, w[1].z))
            .map(|(x, _, z)| (x, z))
            .filter(|&(x, z)| {
                let (u, _) = frame.local(x, z);
                bloco_residencial::na_fachada_longa(&frame, x, z)
                    && frame.half_len - u.abs() <= FAIXA_PONTA_BLOCOS
            })
            .collect()
    })
    .unwrap_or_default();
    // Paredes-meias (§84): os trechos do contorno colados ao prédio do lote
    // vizinho. A rasterização do trecho pode sair um bloco ao lado da parede
    // quando as pontas são do meio da aresta; a vizinhança 3×3 cobre isso.
    let paredes_meias: HashSet<(i32, i32)> = element
        .tags
        .get(crate::providers::geojson_provider::PARTY_WALL_TAG)
        .map(|v| {
            let mut set = HashSet::new();
            for trecho in v.split(';') {
                let n: Vec<i32> = trecho.split(',').filter_map(|t| t.parse().ok()).collect();
                if let [x0, z0, x1, z1] = n[..] {
                    for (x, _, z) in bresenham_line(x0, 0, z0, x1, 0, z1) {
                        for dx in -1..=1 {
                            for dz in -1..=1 {
                                set.insert((x + dx, z + dz));
                            }
                        }
                    }
                }
            }
            set
        })
        .unwrap_or_default();
    let janelas_planta = planta.and_then(|(frame, tipo)| {
        let contorno: Vec<(i32, i32)> = element
            .nodes
            .windows(2)
            .flat_map(|w| bresenham_line(w[0].x, 0, w[0].z, w[1].x, 0, w[1].z))
            .map(|(x, _, z)| (x, z))
            .collect();
        // Lote estreito com os lados compridos encostados (§88): a fachada
        // segue o padrão procedural nas paredes livres (frente e fundos), e
        // não a planta, que deixaria a frente cega.
        if bloco_residencial::lados_longos_encostados(&frame, &contorno, &paredes_meias) {
            return None;
        }
        let mut mapa = HashMap::new();
        for (x, z) in contorno {
            if paredes_meias.contains(&(x, z)) {
                continue;
            }
            if let Some(j) = bloco_residencial::janela_da_fachada(&frame, &tipo, x, z) {
                mapa.insert((x, z), j);
            }
        }
        Some(mapa)
    });
    let config = BuildingConfig {
        min_level,
        building_height,
        is_tall_building,
        start_y_offset,
        abs_terrain_offset,
        wall_block: style.wall_block,
        floor_block: style.floor_block,
        // Na obra parada o vão fica aberto: o AR não sobrescreve nada
        // (`set_block_absolute` sem lista só escreve em posição vazia).
        window_block: if inacabado {
            AIR
        } else {
            element
                .tags
                .get(crate::providers::condominios::GLASS_TAG)
                .and_then(|g| glass_for(g))
                .unwrap_or(style.window_block)
        },
        accent_block: slab_band.unwrap_or(style.accent_block),
        roof_block: observed_roof.or(style.roof_block),
        flat_top_block: observed_roof.unwrap_or(style.floor_block),
        use_vertical_windows: style.use_vertical_windows,
        use_horizontal_windows: style.use_horizontal_windows,
        use_accent_roof_line: style.use_accent_roof_line,
        use_accent_lines: style.use_accent_lines,
        use_vertical_accent: style.use_vertical_accent,
        is_abandoned_building,
        has_windows: style.has_windows,
        has_garage_door: style.has_garage_door,
        has_single_door: style.has_single_door,
        category,
        facade_map,             // Injeta a planta real no loop de desenho
        element_id: element.id, // Injeta ID para weathering determinístico
        band_block: element
            .tags
            .get(crate::providers::condominios::BAND_COLOUR_TAG)
            .and_then(|c| crate::colors::color_text_to_rgb_tuple(c))
            .map(crate::block_definitions::get_building_wall_block_for_color),
        slab_band_block: slab_band,
        pilotis: element
            .tags
            .get(crate::providers::condominios::PILOTIS_TAG)
            .is_some_and(|v| v == "sim"),
        ribbon_windows,
        janelas_planta,
        terreo_lojas: element
            .tags
            .get(crate::providers::condominios::SHOP_GROUND_TAG)
            .is_some_and(|v| v == "sim"),
        faixas_em: element
            .tags
            .get(crate::providers::condominios::BAND_MODE_TAG)
            .and_then(|v| match v.as_str() {
                "vaos" => Some(FaixasEm::Vaos),
                "cegas" => Some(FaixasEm::Cegas),
                "pontas" => Some(FaixasEm::Pontas),
                _ => None,
            }),
        planta_no_terreo,
        paredes_meias,
        faixa_pontas,
    };

    // Generate walls, pass whether this building will have a sloped roof
    let has_sloped_roof = args.roof && style.generate_roof && style.roof_type != RoofType::Flat;
    let (wall_outline, corner_addup) =
        build_wall_ring(editor, &element.nodes, &config, args, has_sloped_roof);

    if let Some(holes) = hole_polygons {
        for hole in holes {
            if hole.add_walls {
                let _ = build_wall_ring(editor, &hole.way.nodes, &config, args, has_sloped_roof);
            }
        }
    }

    // Generate special doors (garage doors, shed doors)
    // Desativa a porta aleatória se o LOD3 já tem as portas da planta real.
    if config.facade_map.is_none() && (config.has_garage_door || config.has_single_door) {
        generate_special_doors(editor, element, &config, &wall_outline);
    }

    // 🚨 BESM-6: Reconecta nós entrance=*/door=* do OSM à API completa de portas (doors.rs),
    // cobrindo qualquer prédio com entrada mapeada (não só os presets acima).
    place_entrance_doors(editor, element, &config, args);

    // Add shutters and window boxes to small residential buildings
    // Só adiciona firula se for fachada gerada proceduralmente.
    if config.facade_map.is_none() {
        generate_residential_window_decorations(editor, element, &config);
        if let Some(spec) = element.tags.get(crate::providers::condominios::BALCONY_TAG) {
            generate_tower_balconies(editor, element, &config, spec);
        }
    }

    // Create roof area = floor area + wall outline (so roof covers the walls too)
    let roof_area: Vec<(i32, i32)> = {
        let mut area: HashSet<(i32, i32)> = cached_floor_area.iter().copied().collect();
        area.extend(wall_outline.iter().copied());
        // Sort to ensure deterministic iteration order across runs/platforms
        let mut v: Vec<(i32, i32)> = area.into_iter().collect();
        v.sort_unstable();
        v
    };

    // Generate floors and ceilings
    if corner_addup != (0, 0, 0) {
        generate_floors_and_ceilings(
            editor,
            &cached_floor_area,
            &config,
            args,
            style.generate_roof,
        );

        // Generate interior features
        if args.interior {
            let skip_interior = inacabado
                || matches!(
                    building_type,
                    "garage" | "shed" | "parking" | "roof" | "bridge"
                );

            if !skip_interior && cached_floor_area.len() > 100 {
                let floor_levels = calculate_floor_levels(start_y_offset, building_height);
                // 🚨 BESM-6 RECONEXÃO: assinatura de `generate_building_interior`
                // reconciliada com o que já está disponível neste escopo (`bounds`,
                // `config`, `element`) — estava desativada por divergir da versão
                // atual da função em `buildings_interior.rs`.
                // O layout interno é calculado sobre a caixa envolvente; a
                // máscara (piso + contorno da parede) impede que ele escreva
                // fora do prédio real — ver `WorldEditor::set_write_mask`.
                editor.set_write_mask(Some(std::sync::Arc::new(
                    roof_area.iter().copied().collect(),
                )));
                crate::element_processing::subprocessor::buildings_interior::generate_building_interior(
                    editor,
                    bounds.min_x,
                    bounds.min_z,
                    bounds.max_x,
                    bounds.max_z,
                    start_y_offset,
                    building_height,
                    &floor_levels,
                    element,
                    abs_terrain_offset,
                );
                editor.set_write_mask(None);
            }
        }
    }

    // Process roof generation using style decisions
    if args.roof && style.generate_roof {
        generate_building_roof(
            editor, element, &config, &style, &bounds, &roof_area, category,
        );
    }
}

/// Handles roof generation including chimney placement and rooftop equipment
fn generate_building_roof(
    editor: &mut WorldEditor,
    element: &ProcessedWay,
    config: &BuildingConfig,
    style: &BuildingStyle,
    bounds: &BuildingBounds,
    roof_area: &[(i32, i32)],
    category: BuildingCategory,
) {
    // Generate the roof using the pre-determined roof type from style
    generate_roof(
        editor,
        element,
        config.start_y_offset,
        config.building_height,
        config.floor_block,
        config.wall_block,
        config.accent_block,
        config.roof_block,
        style.roof_type,
        roof_area,
        config.abs_terrain_offset,
    );

    // Add chimney if style says so
    if style.has_chimney {
        let roof_peak_height =
            calculate_roof_peak_height(bounds, config.start_y_offset, config.building_height);
        generate_chimney(
            editor,
            roof_area,
            bounds.min_x,
            bounds.max_x,
            bounds.min_z,
            bounds.max_z,
            roof_peak_height,
            config.abs_terrain_offset,
            element.id,
        );
    }

    // Add roof terrace on flat-roofed tall building:part elements
    if should_generate_roof_terrace(element, config, style.roof_type) {
        let roof_y = config.start_y_offset + config.building_height;
        generate_roof_terrace(
            editor,
            element,
            roof_area,
            bounds,
            roof_y,
            config.abs_terrain_offset,
        );
    }

    // Add sparse rooftop equipment on flat-roofed commercial/institutional buildings
    if should_generate_rooftop_equipment(config, style.roof_type, category) {
        let roof_y = config.start_y_offset + config.building_height;
        generate_rooftop_equipment(
            editor,
            element,
            roof_area,
            roof_y,
            config.abs_terrain_offset,
        );
    }

    // Hospital helipad on the flat roof
    if category == BuildingCategory::Hospital && style.roof_type == RoofType::Flat {
        generate_hospital_helipad(editor, element, roof_area, config);
    }
}

fn multiply_scale(value: i32, scale_factor: f64) -> i32 {
    // Use bit operations for faster multiplication when possible
    if scale_factor == 1.0 {
        value
    } else if scale_factor == 2.0 {
        value << 1
    } else if scale_factor == 4.0 {
        value << 2
    } else {
        let result = (value as f64) * scale_factor;
        result.floor() as i32
    }
}

/// Generate a chimney on a building roof
#[allow(clippy::too_many_arguments)]
fn generate_chimney(
    editor: &mut WorldEditor,
    floor_area: &[(i32, i32)],
    min_x: i32,
    max_x: i32,
    min_z: i32,
    max_z: i32,
    roof_peak_height: i32,
    abs_terrain_offset: i32,
    element_id: u64,
) {
    if floor_area.is_empty() {
        return;
    }

    let mut rng = element_rng(element_id);

    let center_x = (min_x + max_x) / 2;
    let center_z = (min_z + max_z) / 2;

    let quadrant = rng.random_range(0..4);

    let candidate_points: Vec<(i32, i32)> = floor_area
        .iter()
        .filter(|(x, z)| {
            let in_quadrant = match quadrant {
                0 => *x < center_x && *z < center_z,
                1 => *x >= center_x && *z < center_z,
                2 => *x < center_x && *z >= center_z,
                _ => *x >= center_x && *z >= center_z,
            };
            let away_from_edge = *x > min_x && *x < max_x && *z > min_z && *z < max_z;
            in_quadrant && away_from_edge
        })
        .copied()
        .collect();

    let final_candidates = if candidate_points.is_empty() {
        floor_area
            .iter()
            .filter(|(x, z)| *x > min_x + 1 && *x < max_x - 1 && *z > min_z + 1 && *z < max_z - 1)
            .copied()
            .collect::<Vec<_>>()
    } else {
        candidate_points
    };

    if final_candidates.is_empty() {
        return;
    }

    let (chimney_x, chimney_z) = final_candidates[rng.random_range(0..final_candidates.len())];

    let chimney_base = roof_peak_height - 2;
    let chimney_height = 4;

    let replace_any: &[Block] = &[];

    for y in chimney_base..(chimney_base + chimney_height) {
        editor.set_block_absolute(
            BRICK,
            chimney_x,
            y + abs_terrain_offset,
            chimney_z,
            None,
            Some(replace_any),
        );
    }

    editor.set_block_absolute(
        STONE_BRICK_SLAB,
        chimney_x,
        chimney_base + chimney_height + abs_terrain_offset,
        chimney_z,
        None,
        Some(replace_any),
    );
}

// ============================================================================
// Roof Terrace Generation
// ============================================================================

#[allow(clippy::too_many_arguments)]
fn generate_roof_terrace(
    editor: &mut WorldEditor,
    element: &ProcessedWay,
    floor_area: &[(i32, i32)],
    bounds: &BuildingBounds,
    roof_y: i32,
    abs_terrain_offset: i32,
) {
    if floor_area.is_empty() {
        return;
    }

    let replace_any: &[Block] = &[];
    let terrace_y = roof_y + abs_terrain_offset + 2;

    let floor_set: HashSet<(i32, i32)> = floor_area.iter().copied().collect();

    for &(x, z) in floor_area {
        let neighbors = [(x - 1, z), (x + 1, z), (x, z - 1), (x, z + 1)];
        let is_edge = neighbors.iter().any(|n| !floor_set.contains(n));

        if is_edge {
            editor.set_block_absolute(STONE_BRICKS, x, terrace_y, z, None, Some(replace_any));
        }
    }

    let interior: Vec<(i32, i32)> = floor_area
        .iter()
        .filter(|&&(x, z)| {
            let neighbors = [(x - 1, z), (x + 1, z), (x, z - 1), (x, z + 1)];
            neighbors.iter().all(|n| floor_set.contains(n))
        })
        .copied()
        .collect();

    if interior.is_empty() {
        return;
    }

    for &(x, z) in &interior {
        let mut rng = coord_rng(x, terrace_y, z, element.id);
        let roll: u32 = rng.random_range(0..100);

        if roll >= 15 {
            continue;
        }

        match roll {
            0..=2 => {
                editor.set_block_absolute(IRON_BLOCK, x, terrace_y, z, None, Some(replace_any));
                editor.set_block_absolute(
                    SMOOTH_STONE_SLAB,
                    x,
                    terrace_y + 1,
                    z,
                    None,
                    Some(replace_any),
                );
            }
            3..=5 => {
                editor.set_block_absolute(CAULDRON, x, terrace_y, z, None, Some(replace_any));
                let leaf = match rng.random_range(0..3) {
                    0 => OAK_LEAVES,
                    1 => BIRCH_LEAVES,
                    _ => SPRUCE_LEAVES,
                };
                editor.set_block_absolute(leaf, x, terrace_y + 1, z, None, Some(replace_any));
            }
            6..=8 => {
                editor.set_block_absolute(OAK_FENCE, x, terrace_y, z, None, Some(replace_any));
                editor.set_block_absolute(OAK_SLAB, x, terrace_y + 1, z, None, Some(replace_any));
            }
            9..=10 => {
                editor.set_block_absolute(OAK_STAIRS, x, terrace_y, z, None, Some(replace_any));
            }
            11..=12 => {
                editor.set_block_absolute(LIGHTNING_ROD, x, terrace_y, z, None, Some(replace_any));
            }
            13 => {
                editor.set_block_absolute(CAULDRON, x, terrace_y, z, None, Some(replace_any));
            }
            _ => {
                editor.set_block_absolute(SEA_LANTERN, x, terrace_y, z, None, Some(replace_any));
            }
        }
    }

    let center_x = (bounds.min_x + bounds.max_x) / 2;
    let center_z = (bounds.min_z + bounds.max_z) / 2;

    if let Some(&(cx, cz)) = interior
        .iter()
        .min_by_key(|&&(x, z)| (x - center_x).pow(2) + (z - center_z).pow(2))
    {
        for dy in 0..6 {
            editor.set_block_absolute(IRON_BARS, cx, terrace_y + dy, cz, None, Some(replace_any));
        }
        editor.set_block_absolute(
            LIGHTNING_ROD,
            cx,
            terrace_y + 6,
            cz,
            None,
            Some(replace_any),
        );
    }
}

fn should_generate_roof_terrace(
    element: &ProcessedWay,
    config: &BuildingConfig,
    roof_type: RoofType,
) -> bool {
    let is_building_part = element.tags.contains_key("building:part");
    let is_flat = roof_type == RoofType::Flat;
    let is_very_tall = config.building_height >= 28;

    is_building_part && is_flat && is_very_tall
}

fn should_generate_rooftop_equipment(
    config: &BuildingConfig,
    roof_type: RoofType,
    category: BuildingCategory,
) -> bool {
    let is_flat = roof_type == RoofType::Flat;
    let is_multi_floor = config.building_height >= 8;
    let suitable_category = matches!(
        category,
        BuildingCategory::Commercial
            | BuildingCategory::Mall
            | BuildingCategory::Office
            | BuildingCategory::Hotel
            | BuildingCategory::Industrial
            | BuildingCategory::Warehouse
            | BuildingCategory::Hospital
            | BuildingCategory::School
    );

    is_flat && is_multi_floor && suitable_category
}

fn generate_rooftop_equipment(
    editor: &mut WorldEditor,
    element: &ProcessedWay,
    floor_area: &[(i32, i32)],
    roof_y: i32,
    abs_terrain_offset: i32,
) {
    if floor_area.is_empty() {
        return;
    }

    let replace_any: &[Block] = &[];
    let equip_y = roof_y + abs_terrain_offset + 2;

    let floor_set: HashSet<(i32, i32)> = floor_area.iter().copied().collect();

    let interior: Vec<(i32, i32)> = floor_area
        .iter()
        .filter(|&&(x, z)| {
            let neighbors = [
                (x - 1, z),
                (x + 1, z),
                (x, z - 1),
                (x, z + 1),
                (x - 1, z - 1),
                (x + 1, z + 1),
                (x - 1, z + 1),
                (x + 1, z - 1),
            ];
            neighbors.iter().all(|n| floor_set.contains(n))
        })
        .copied()
        .collect();

    if interior.is_empty() {
        return;
    }

    let mut used: HashSet<(i32, i32)> = HashSet::new();

    for &(x, z) in &interior {
        if used.contains(&(x, z)) {
            continue;
        }

        let mut rng = coord_rng(x, equip_y, z, element.id);
        let roll: u32 = rng.random_range(0..1200);

        if roll >= 7 {
            continue;
        }

        match roll {
            0..=2 => {
                editor.set_block_absolute(IRON_BLOCK, x, equip_y, z, None, Some(replace_any));
                editor.set_block_absolute(
                    SMOOTH_STONE_SLAB,
                    x,
                    equip_y + 1,
                    z,
                    None,
                    Some(replace_any),
                );
                used.insert((x, z));
            }
            3..=5 => {
                let quad_offsets: [(i32, i32); 4] = [(0, 0), (6, 0), (0, 5), (6, 5)];
                let quad_panels: Vec<(i32, i32)> = quad_offsets
                    .iter()
                    .flat_map(|&(ox, oz)| {
                        (0..5).flat_map(move |dx| (0..4).map(move |dz| (x + ox + dx, z + oz + dz)))
                    })
                    .collect();
                let bbox: Vec<(i32, i32)> = (0..11)
                    .flat_map(|dx| (0..9).map(move |dz| (x + dx, z + dz)))
                    .collect();
                let quad_ok = bbox
                    .iter()
                    .all(|pos| floor_set.contains(pos) && !used.contains(pos));

                if quad_ok {
                    for &(cx, cz) in &quad_panels {
                        editor.set_block_absolute(
                            DAYLIGHT_DETECTOR,
                            cx,
                            equip_y,
                            cz,
                            None,
                            Some(replace_any),
                        );
                    }
                    for &(cx, cz) in &bbox {
                        used.insert((cx, cz));
                    }
                } else {
                    let single_field: Vec<(i32, i32)> = (0..5)
                        .flat_map(|dx| (0..4).map(move |dz| (x + dx, z + dz)))
                        .collect();
                    let single_ok = single_field
                        .iter()
                        .all(|pos| floor_set.contains(pos) && !used.contains(pos));

                    if single_ok {
                        for &(cx, cz) in &single_field {
                            editor.set_block_absolute(
                                DAYLIGHT_DETECTOR,
                                cx,
                                equip_y,
                                cz,
                                None,
                                Some(replace_any),
                            );
                            used.insert((cx, cz));
                        }
                    } else {
                        editor.set_block_absolute(
                            DAYLIGHT_DETECTOR,
                            x,
                            equip_y,
                            z,
                            None,
                            Some(replace_any),
                        );
                        used.insert((x, z));
                    }
                }
            }
            _ => {
                editor.set_block_absolute(IRON_BARS, x, equip_y, z, None, Some(replace_any));
                editor.set_block_absolute(IRON_BARS, x, equip_y + 1, z, None, Some(replace_any));
                editor.set_block_absolute(
                    LIGHTNING_ROD,
                    x,
                    equip_y + 2,
                    z,
                    None,
                    Some(replace_any),
                );
                used.insert((x, z));
            }
        }
    }
}

// ============================================================================
// Roof Generation
// ============================================================================

struct RoofConfig {
    min_x: i32,
    max_x: i32,
    min_z: i32,
    max_z: i32,
    center_x: i32,
    center_z: i32,
    base_height: i32,
    abs_terrain_offset: i32,
    roof_block: Block,
}

impl RoofConfig {
    fn from_roof_area(
        roof_area: &[(i32, i32)],
        element_id: u64,
        start_y_offset: i32,
        building_height: i32,
        wall_block: Block,
        accent_block: Block,
        abs_terrain_offset: i32,
    ) -> Self {
        let (min_x, max_x, min_z, max_z) = roof_area.iter().fold(
            (i32::MAX, i32::MIN, i32::MAX, i32::MIN),
            |(min_x, max_x, min_z, max_z), &(x, z)| {
                (min_x.min(x), max_x.max(x), min_z.min(z), max_z.max(z))
            },
        );

        let center_x = (min_x + max_x) >> 1;
        let center_z = (min_z + max_z) >> 1;

        let base_height = start_y_offset + building_height + 1;

        let mut rng = element_rng(element_id);
        let _ = rng.random::<u32>();
        let roof_block = if rng.random_bool(0.1) {
            accent_block
        } else {
            wall_block
        };

        Self {
            min_x,
            max_x,
            min_z,
            max_z,
            center_x,
            center_z,
            base_height,
            abs_terrain_offset,
            roof_block,
        }
    }

    fn width(&self) -> i32 {
        self.max_x - self.min_x
    }

    fn length(&self) -> i32 {
        self.max_z - self.min_z
    }

    fn building_size(&self) -> i32 {
        self.width().max(self.length())
    }
}

#[inline]
fn has_lower_neighbor(
    x: i32,
    z: i32,
    roof_height: i32,
    roof_heights: &HashMap<(i32, i32), i32>,
) -> bool {
    [(x - 1, z), (x + 1, z), (x, z - 1), (x, z + 1)]
        .iter()
        .any(|(nx, nz)| {
            roof_heights
                .get(&(*nx, *nz))
                .is_some_and(|&nh| nh < roof_height)
        })
}

fn place_roof_blocks_with_stairs(
    editor: &mut WorldEditor,
    floor_area: &[(i32, i32)],
    roof_heights: &HashMap<(i32, i32), i32>,
    config: &RoofConfig,
    stair_direction_fn: impl Fn(i32, i32, i32) -> BlockWithProperties,
) {
    let replace_any: &[Block] = &[];

    for &(x, z) in floor_area {
        let roof_height = roof_heights[&(x, z)];

        for y in config.base_height..=roof_height {
            if y == roof_height {
                let has_lower = has_lower_neighbor(x, z, roof_height, roof_heights);
                if has_lower {
                    let stair_block = stair_direction_fn(x, z, roof_height);
                    editor.set_block_with_properties_absolute(
                        stair_block,
                        x,
                        y + config.abs_terrain_offset,
                        z,
                        None,
                        Some(replace_any),
                    );
                } else {
                    editor.set_block_absolute(
                        config.roof_block,
                        x,
                        y + config.abs_terrain_offset,
                        z,
                        None,
                        Some(replace_any),
                    );
                }
            } else {
                editor.set_block_absolute(
                    config.roof_block,
                    x,
                    y + config.abs_terrain_offset,
                    z,
                    None,
                    Some(replace_any),
                );
            }
        }
    }
}

fn generate_flat_roof(
    editor: &mut WorldEditor,
    floor_area: &[(i32, i32)],
    floor_block: Block,
    base_height: i32,
    abs_terrain_offset: i32,
) {
    let replace_any: &[Block] = &[];
    for &(x, z) in floor_area {
        editor.set_block_absolute(
            floor_block,
            x,
            base_height + abs_terrain_offset,
            z,
            None,
            Some(replace_any),
        );
    }
}

fn generate_gabled_roof(
    editor: &mut WorldEditor,
    floor_area: &[(i32, i32)],
    config: &RoofConfig,
    roof_orientation: Option<&str>,
) {
    let footprint: HashSet<(i32, i32)> = floor_area.iter().copied().collect();

    let width_is_longer = config.width() >= config.length();
    let ridge_runs_along_x = match roof_orientation {
        Some(o) if o.eq_ignore_ascii_case("along") => width_is_longer,
        Some(o) if o.eq_ignore_ascii_case("across") => !width_is_longer,
        _ => width_is_longer,
    };

    let max_distance = if ridge_runs_along_x {
        (config.max_z - config.center_z)
            .max(config.center_z - config.min_z)
            .max(1)
    } else {
        (config.max_x - config.center_x)
            .max(config.center_x - config.min_x)
            .max(1)
    };

    let raw_roof_height_boost = (3.0 + (config.building_size() as f64 * 0.15).ln().max(1.0)) as i32;
    let roof_height_boost = raw_roof_height_boost.min(max_distance);
    let roof_peak_height = config.base_height + roof_height_boost;

    let mut roof_heights: HashMap<(i32, i32), i32> = HashMap::new();
    for &(x, z) in floor_area {
        let distance_to_ridge = if ridge_runs_along_x {
            (z - config.center_z).abs()
        } else {
            (x - config.center_x).abs()
        };

        let roof_height = if distance_to_ridge == 0 {
            roof_peak_height
        } else {
            let slope_ratio = (distance_to_ridge as f64 / max_distance as f64).min(1.0);
            (roof_peak_height as f64 - (slope_ratio * roof_height_boost as f64)) as i32
        }
        .max(config.base_height);

        roof_heights.insert((x, z), roof_height);
    }

    let stair_block_material = get_stair_block_for_material(config.roof_block);
    let replace_any: &[Block] = &[];

    let get_outer_edge_stair = |x: i32, z: i32| -> BlockWithProperties {
        if ridge_runs_along_x {
            if !footprint.contains(&(x, z - 1)) {
                create_stair_with_properties(
                    stair_block_material,
                    StairFacing::South,
                    StairShape::Straight,
                )
            } else {
                create_stair_with_properties(
                    stair_block_material,
                    StairFacing::North,
                    StairShape::Straight,
                )
            }
        } else if !footprint.contains(&(x - 1, z)) {
            create_stair_with_properties(
                stair_block_material,
                StairFacing::East,
                StairShape::Straight,
            )
        } else {
            create_stair_with_properties(
                stair_block_material,
                StairFacing::West,
                StairShape::Straight,
            )
        }
    };

    let get_slope_stair = |x: i32, z: i32| -> BlockWithProperties {
        if ridge_runs_along_x {
            if z < config.center_z {
                create_stair_with_properties(
                    stair_block_material,
                    StairFacing::South,
                    StairShape::Straight,
                )
            } else {
                create_stair_with_properties(
                    stair_block_material,
                    StairFacing::North,
                    StairShape::Straight,
                )
            }
        } else if x < config.center_x {
            create_stair_with_properties(
                stair_block_material,
                StairFacing::East,
                StairShape::Straight,
            )
        } else {
            create_stair_with_properties(
                stair_block_material,
                StairFacing::West,
                StairShape::Straight,
            )
        }
    };

    for &(x, z) in floor_area {
        let roof_height = roof_heights[&(x, z)];

        let is_outer_edge = if ridge_runs_along_x {
            !footprint.contains(&(x, z - 1)) || !footprint.contains(&(x, z + 1))
        } else {
            !footprint.contains(&(x - 1, z)) || !footprint.contains(&(x + 1, z))
        };

        if is_outer_edge {
            editor.set_block_with_properties_absolute(
                get_outer_edge_stair(x, z),
                x,
                config.base_height + config.abs_terrain_offset,
                z,
                None,
                Some(replace_any),
            );
        } else {
            let has_lower_neighbor =
                [(x - 1, z), (x + 1, z), (x, z - 1), (x, z + 1)]
                    .iter()
                    .any(|&(nx, nz)| {
                        roof_heights
                            .get(&(nx, nz))
                            .is_some_and(|&nh| nh < roof_height)
                    });

            for y in config.base_height..=roof_height {
                if y == roof_height && has_lower_neighbor {
                    editor.set_block_with_properties_absolute(
                        get_slope_stair(x, z),
                        x,
                        y + config.abs_terrain_offset,
                        z,
                        None,
                        None,
                    );
                } else {
                    editor.set_block_absolute(
                        config.roof_block,
                        x,
                        y + config.abs_terrain_offset,
                        z,
                        None,
                        None,
                    );
                }
            }
        }
    }
}

fn generate_hipped_roof_rectangular(
    editor: &mut WorldEditor,
    floor_area: &[(i32, i32)],
    config: &RoofConfig,
    ridge_axis_is_x: bool,
    roof_peak_height: i32,
) {
    let mut roof_heights = HashMap::new();

    let half_width = config.width() / 2;
    let half_length = config.length() / 2;

    for &(x, z) in floor_area {
        let dist_from_min_x = x - config.min_x;
        let dist_from_max_x = config.max_x - x;
        let dist_from_min_z = z - config.min_z;
        let dist_from_max_z = config.max_z - z;

        let min_dist_to_edge = dist_from_min_x
            .min(dist_from_max_x)
            .min(dist_from_min_z)
            .min(dist_from_max_z);

        let max_dist_to_edge = if ridge_axis_is_x {
            half_length
        } else {
            half_width
        };

        let slope_factor = if max_dist_to_edge > 0 {
            (min_dist_to_edge as f64 / max_dist_to_edge as f64).min(1.0)
        } else {
            1.0
        };

        let roof_height = config.base_height
            + (slope_factor * (roof_peak_height - config.base_height) as f64) as i32;
        roof_heights.insert((x, z), roof_height.max(config.base_height));
    }

    let stair_block_material = get_stair_block_for_material(config.roof_block);
    let min_x = config.min_x;
    let max_x = config.max_x;
    let min_z = config.min_z;
    let max_z = config.max_z;

    place_roof_blocks_with_stairs(editor, floor_area, &roof_heights, config, |x, z, _| {
        let dist_from_min_x = x - min_x;
        let dist_from_max_x = max_x - x;
        let dist_from_min_z = z - min_z;
        let dist_from_max_z = max_z - z;

        let min_dist = dist_from_min_x
            .min(dist_from_max_x)
            .min(dist_from_min_z)
            .min(dist_from_max_z);

        if dist_from_min_x == min_dist {
            create_stair_with_properties(
                stair_block_material,
                StairFacing::East,
                StairShape::Straight,
            )
        } else if dist_from_max_x == min_dist {
            create_stair_with_properties(
                stair_block_material,
                StairFacing::West,
                StairShape::Straight,
            )
        } else if dist_from_min_z == min_dist {
            create_stair_with_properties(
                stair_block_material,
                StairFacing::South,
                StairShape::Straight,
            )
        } else {
            create_stair_with_properties(
                stair_block_material,
                StairFacing::North,
                StairShape::Straight,
            )
        }
    });
}

fn generate_hipped_roof_square(
    editor: &mut WorldEditor,
    floor_area: &[(i32, i32)],
    config: &RoofConfig,
    roof_peak_height: i32,
) {
    let mut roof_heights = HashMap::new();

    let max_distance = {
        let corner_distances = [
            ((config.min_x - config.center_x).pow(2) + (config.min_z - config.center_z).pow(2))
                as f64,
            ((config.min_x - config.center_x).pow(2) + (config.max_z - config.center_z).pow(2))
                as f64,
            ((config.max_x - config.center_x).pow(2) + (config.min_z - config.center_z).pow(2))
                as f64,
            ((config.max_x - config.center_x).pow(2) + (config.max_z - config.center_z).pow(2))
                as f64,
        ];
        corner_distances
            .iter()
            .fold(0.0f64, |a, &b| a.max(b))
            .sqrt()
    };

    for &(x, z) in floor_area {
        let dx = (x - config.center_x) as f64;
        let dz = (z - config.center_z) as f64;
        let distance_from_center = (dx * dx + dz * dz).sqrt();

        let distance_factor = if max_distance > 0.0 {
            (distance_from_center / max_distance).min(1.0)
        } else {
            0.0
        };

        let roof_height = roof_peak_height
            - (distance_factor * (roof_peak_height - config.base_height) as f64) as i32;
        roof_heights.insert((x, z), roof_height.max(config.base_height));
    }

    let stair_block_material = get_stair_block_for_material(config.roof_block);
    let center_x = config.center_x;
    let center_z = config.center_z;

    place_roof_blocks_with_stairs(editor, floor_area, &roof_heights, config, |x, z, _| {
        let center_dx = x - center_x;
        let center_dz = z - center_z;

        if center_dx.abs() > center_dz.abs() {
            if center_dx > 0 {
                create_stair_with_properties(
                    stair_block_material,
                    StairFacing::West,
                    StairShape::Straight,
                )
            } else {
                create_stair_with_properties(
                    stair_block_material,
                    StairFacing::East,
                    StairShape::Straight,
                )
            }
        } else if center_dz > 0 {
            create_stair_with_properties(
                stair_block_material,
                StairFacing::North,
                StairShape::Straight,
            )
        } else {
            create_stair_with_properties(
                stair_block_material,
                StairFacing::South,
                StairShape::Straight,
            )
        }
    });
}

fn generate_skillion_roof(
    editor: &mut WorldEditor,
    floor_area: &[(i32, i32)],
    config: &RoofConfig,
) {
    let width = config.width().max(1);
    let max_roof_height = (config.building_size() / 3).clamp(4, 10);

    let mut roof_heights = HashMap::new();
    for &(x, z) in floor_area {
        let slope_progress = (x - config.min_x) as f64 / width as f64;
        let roof_height = config.base_height + (slope_progress * max_roof_height as f64) as i32;
        roof_heights.insert((x, z), roof_height);
    }

    let stair_block_material = get_stair_block_for_material(config.roof_block);

    place_roof_blocks_with_stairs(editor, floor_area, &roof_heights, config, |_, _, _| {
        create_stair_with_properties(
            stair_block_material,
            StairFacing::East,
            StairShape::Straight,
        )
    });
}

fn generate_pyramidal_roof(
    editor: &mut WorldEditor,
    floor_area: &[(i32, i32)],
    config: &RoofConfig,
) {
    let peak_height = config.base_height + (config.building_size() / 3).clamp(3, 8);
    let max_distance = (config.width() / 2).max(config.length() / 2) as f64;

    let mut roof_heights = HashMap::new();
    for &(x, z) in floor_area {
        let dx = (x - config.center_x).abs() as f64;
        let dz = (z - config.center_z).abs() as f64;
        let distance_to_edge = dx.max(dz);

        let height_factor = if max_distance > 0.0 {
            (1.0 - (distance_to_edge / max_distance)).max(0.0)
        } else {
            1.0
        };

        let roof_height =
            config.base_height + (height_factor * (peak_height - config.base_height) as f64) as i32;
        roof_heights.insert((x, z), roof_height);
    }

    let replace_any: &[Block] = &[];
    let stair_block_material = get_stair_block_for_material(config.roof_block);

    for &(x, z) in floor_area {
        let roof_height = roof_heights[&(x, z)];

        for y in config.base_height..=roof_height {
            if y == roof_height {
                let stair_block = determine_pyramidal_stair_block(
                    x,
                    z,
                    roof_height,
                    &roof_heights,
                    config,
                    stair_block_material,
                );
                editor.set_block_with_properties_absolute(
                    stair_block,
                    x,
                    y + config.abs_terrain_offset,
                    z,
                    None,
                    Some(replace_any),
                );
            } else {
                editor.set_block_absolute(
                    config.roof_block,
                    x,
                    y + config.abs_terrain_offset,
                    z,
                    None,
                    Some(replace_any),
                );
            }
        }
    }
}

fn determine_pyramidal_stair_block(
    x: i32,
    z: i32,
    roof_height: i32,
    roof_heights: &HashMap<(i32, i32), i32>,
    config: &RoofConfig,
    stair_block_material: Block,
) -> BlockWithProperties {
    let dx = x - config.center_x;
    let dz = z - config.center_z;

    let north_height = roof_heights
        .get(&(x, z - 1))
        .copied()
        .unwrap_or(config.base_height);
    let south_height = roof_heights
        .get(&(x, z + 1))
        .copied()
        .unwrap_or(config.base_height);
    let west_height = roof_heights
        .get(&(x - 1, z))
        .copied()
        .unwrap_or(config.base_height);
    let east_height = roof_heights
        .get(&(x + 1, z))
        .copied()
        .unwrap_or(config.base_height);

    let has_lower_north = north_height < roof_height;
    let has_lower_south = south_height < roof_height;
    let has_lower_west = west_height < roof_height;
    let has_lower_east = east_height < roof_height;

    if has_lower_north && has_lower_west {
        create_stair_with_properties(
            stair_block_material,
            StairFacing::East,
            StairShape::OuterRight,
        )
    } else if has_lower_north && has_lower_east {
        create_stair_with_properties(
            stair_block_material,
            StairFacing::South,
            StairShape::OuterRight,
        )
    } else if has_lower_south && has_lower_west {
        create_stair_with_properties(
            stair_block_material,
            StairFacing::East,
            StairShape::OuterLeft,
        )
    } else if has_lower_south && has_lower_east {
        create_stair_with_properties(
            stair_block_material,
            StairFacing::North,
            StairShape::OuterLeft,
        )
    } else if dx.abs() > dz.abs() {
        if dx > 0 && east_height < roof_height {
            create_stair_with_properties(
                stair_block_material,
                StairFacing::West,
                StairShape::Straight,
            )
        } else if dx < 0 && west_height < roof_height {
            create_stair_with_properties(
                stair_block_material,
                StairFacing::East,
                StairShape::Straight,
            )
        } else if dz > 0 && south_height < roof_height {
            create_stair_with_properties(
                stair_block_material,
                StairFacing::North,
                StairShape::Straight,
            )
        } else if dz < 0 && north_height < roof_height {
            create_stair_with_properties(
                stair_block_material,
                StairFacing::South,
                StairShape::Straight,
            )
        } else {
            BlockWithProperties::simple(config.roof_block)
        }
    } else {
        if dz > 0 && south_height < roof_height {
            create_stair_with_properties(
                stair_block_material,
                StairFacing::North,
                StairShape::Straight,
            )
        } else if dz < 0 && north_height < roof_height {
            create_stair_with_properties(
                stair_block_material,
                StairFacing::South,
                StairShape::Straight,
            )
        } else if dx > 0 && east_height < roof_height {
            create_stair_with_properties(
                stair_block_material,
                StairFacing::West,
                StairShape::Straight,
            )
        } else if dx < 0 && west_height < roof_height {
            create_stair_with_properties(
                stair_block_material,
                StairFacing::East,
                StairShape::Straight,
            )
        } else {
            BlockWithProperties::simple(config.roof_block)
        }
    }
}

fn generate_dome_roof(editor: &mut WorldEditor, floor_area: &[(i32, i32)], config: &RoofConfig) {
    let radius = (config.building_size() / 2) as f64;
    let replace_any: &[Block] = &[];

    for &(x, z) in floor_area {
        let distance_from_center =
            ((x - config.center_x).pow(2) + (z - config.center_z).pow(2)) as f64;
        let normalized_distance = (distance_from_center.sqrt() / radius).min(1.0);

        let height_factor = (1.0 - normalized_distance * normalized_distance).sqrt();
        let surface_height = config.base_height + (height_factor * (radius * 0.8)) as i32;

        for y in config.base_height..=surface_height {
            editor.set_block_absolute(
                config.roof_block,
                x,
                y + config.abs_terrain_offset,
                z,
                None,
                Some(replace_any),
            );
        }
    }
}

#[allow(clippy::too_many_arguments)]
#[inline]
fn generate_roof(
    editor: &mut WorldEditor,
    element: &ProcessedWay,
    start_y_offset: i32,
    building_height: i32,
    floor_block: Block,
    wall_block: Block,
    accent_block: Block,
    roof_block_override: Option<Block>,
    roof_type: RoofType,
    roof_area: &[(i32, i32)],
    abs_terrain_offset: i32,
) {
    if roof_area.is_empty() {
        return;
    }

    let mut config = RoofConfig::from_roof_area(
        roof_area,
        element.id,
        start_y_offset,
        building_height,
        wall_block,
        accent_block,
        abs_terrain_offset,
    );

    if let Some(override_block) = roof_block_override {
        config.roof_block = override_block;
    }

    let roof_orientation = element
        .tags
        .get("roof:orientation")
        .map(|s: &String| s.as_str());

    let flat_roof_block = roof_block_override.unwrap_or(floor_block);

    match roof_type {
        RoofType::Flat => {
            generate_flat_roof(
                editor,
                roof_area,
                flat_roof_block,
                config.base_height,
                abs_terrain_offset,
            );
        }
        RoofType::Gabled => {
            generate_gabled_roof(editor, roof_area, &config, roof_orientation);
        }
        RoofType::Hipped => {
            let is_rectangular = (config.width() as f64 / config.length() as f64 > 1.3)
                || (config.length() as f64 / config.width() as f64 > 1.3);
            let width_is_longer = config.width() >= config.length();
            let ridge_axis_is_x = match roof_orientation {
                Some(o) if o.eq_ignore_ascii_case("along") => width_is_longer,
                Some(o) if o.eq_ignore_ascii_case("across") => !width_is_longer,
                _ => width_is_longer,
            };
            let roof_peak_height =
                config.base_height + if config.building_size() > 20 { 7 } else { 5 };

            if is_rectangular {
                generate_hipped_roof_rectangular(
                    editor,
                    roof_area,
                    &config,
                    ridge_axis_is_x,
                    roof_peak_height,
                );
            } else {
                generate_hipped_roof_square(editor, roof_area, &config, roof_peak_height);
            }
        }
        RoofType::Skillion => {
            generate_skillion_roof(editor, roof_area, &config);
        }
        RoofType::Pyramidal => {
            generate_pyramidal_roof(editor, roof_area, &config);
        }
        RoofType::Dome => {
            generate_dome_roof(editor, roof_area, &config);
        }
    }
}

pub fn generate_building_from_relation(
    editor: &mut WorldEditor,
    relation: &ProcessedRelation,
    args: &Args,
    flood_fill_cache: &FloodFillCache,
    xzbbox: &crate::coordinate_system::cartesian::XZBBox,
) {
    if !relation.tags.contains_key("diameter")
        && relation
            .tags
            .get("min_height")
            .is_none_or(|v| !v.starts_with("-"))
    {
        if let Some(layer) = relation.tags.get("layer") {
            if layer.parse::<i32>().unwrap_or(0) < 0 {
                return;
            }
        }
        if let Some(level) = relation.tags.get("level") {
            if level.parse::<i32>().unwrap_or(0) < 0 {
                return;
            }
        }
        if let Some(location) = relation.tags.get("location") {
            if location == "underground" || location == "subway" {
                return;
            }
        }
        if relation.tags.contains_key("building:levels:underground")
            && !relation.tags.contains_key("building:levels")
        {
            return;
        }
    }

    // 🚨 Interceptador de Monumentos Únicos (multipolígonos): alguns marcos de Brasília
    // (ex: Congresso Nacional) podem vir como relação em vez de way simples.
    if let Some(outer_member) = relation
        .members
        .iter()
        .find(|m| m.role == ProcessedMemberRole::Outer && !m.way.nodes.is_empty())
    {
        let synthetic_way = ProcessedWay {
            id: outer_member.way.id,
            nodes: outer_member.way.nodes.clone(),
            tags: relation.tags.clone(),
        };
        let landmark_ground_y =
            editor.get_ground_level(synthetic_way.nodes[0].x, synthetic_way.nodes[0].z);
        if landmarks::generate_unique_landmark(editor, &synthetic_way, landmark_ground_y) {
            return;
        }
    }

    let relation_levels = relation
        .tags
        .get("building:levels")
        .and_then(|l: &String| l.parse::<i32>().ok())
        .unwrap_or(2);

    let is_building_type =
        relation.tags.get("type").map(|t: &String| t.as_str()) == Some("building");
    let has_parts = is_building_type
        && relation
            .members
            .iter()
            .any(|m| m.role == ProcessedMemberRole::Part);

    if !has_parts {
        let mut outer_rings: Vec<Vec<ProcessedNode>> = relation
            .members
            .iter()
            .filter(|m| m.role == ProcessedMemberRole::Outer)
            .map(|m| m.way.nodes.clone())
            .collect();

        super::merge_way_segments(&mut outer_rings);

        outer_rings = outer_rings
            .into_iter()
            .map(|ring| clip_way_to_bbox(&ring, xzbbox))
            .filter(|ring| ring.len() >= 4)
            .collect();

        for ring in &mut outer_rings {
            if ring.len() >= 3 {
                let first = &ring[0];
                let last = ring.last().unwrap();
                if first.id != last.id {
                    let dx = (first.x - last.x).abs();
                    let dz = (first.z - last.z).abs();
                    if dx <= 1 && dz <= 1 {
                        let close_node = ring[0].clone();
                        ring.push(close_node);
                    }
                }
            }
        }

        outer_rings.retain(|ring| {
            if ring.len() < 4 {
                return false;
            }
            let first = &ring[0];
            let last = ring.last().unwrap();
            first.id == last.id || ((first.x - last.x).abs() <= 1 && (first.z - last.z).abs() <= 1)
        });

        let mut inner_rings: Vec<Vec<ProcessedNode>> = relation
            .members
            .iter()
            .filter(|m| m.role == ProcessedMemberRole::Inner)
            .map(|m| m.way.nodes.clone())
            .collect();

        super::merge_way_segments(&mut inner_rings);

        inner_rings = inner_rings
            .into_iter()
            .map(|ring| clip_way_to_bbox(&ring, xzbbox))
            .filter(|ring| ring.len() >= 4)
            .collect();

        for ring in &mut inner_rings {
            if ring.len() >= 3 {
                let first = &ring[0];
                let last = ring.last().unwrap();
                if first.id != last.id {
                    let dx = (first.x - last.x).abs();
                    let dz = (first.z - last.z).abs();
                    if dx <= 1 && dz <= 1 {
                        let close_node = ring[0].clone();
                        ring.push(close_node);
                    }
                }
            }
        }

        inner_rings.retain(|ring| {
            if ring.len() < 4 {
                return false;
            }
            let first = &ring[0];
            let last = ring.last().unwrap();
            first.id == last.id || ((first.x - last.x).abs() <= 1 && (first.z - last.z).abs() <= 1)
        });

        let hole_polygons: Option<Vec<HolePolygon>> = if inner_rings.is_empty() {
            None
        } else {
            Some(
                inner_rings
                    .into_iter()
                    .enumerate()
                    .map(|(ring_idx, ring)| {
                        let ring_slot = 0x8000u64 | (ring_idx as u64 & 0x7FFF);
                        let synthetic_id = (1u64 << 63) | (relation.id << 16) | ring_slot;
                        HolePolygon {
                            way: ProcessedWay {
                                id: synthetic_id,
                                tags: HashMap::new(),
                                nodes: ring,
                            },
                            add_walls: true,
                        }
                    })
                    .collect(),
            )
        };

        for (ring_idx, ring) in outer_rings.into_iter().enumerate() {
            let synthetic_id = (1u64 << 63) | (relation.id << 16) | (ring_idx as u64 & 0xFFFF);
            let merged_way = ProcessedWay {
                id: synthetic_id,
                tags: relation.tags.clone(),
                nodes: ring,
            };
            generate_buildings(
                editor,
                &merged_way,
                args,
                Some(relation_levels),
                hole_polygons.as_deref(),
                flood_fill_cache,
            );
        }
    }
}

fn generate_bridge(
    editor: &mut WorldEditor,
    element: &ProcessedWay,
    flood_fill_cache: &FloodFillCache,
    floodfill_timeout: Option<&Duration>,
) {
    let floor_block: Block = STONE;
    let railing_block: Block = STONE_BRICKS;

    let bridge_y_offset = if let Some(level_str) = element.tags.get("level") {
        if let Ok(level) = level_str.parse::<i32>() {
            (level * 3) + 1
        } else {
            1
        }
    } else {
        1
    };

    if element.nodes.len() < 2 {
        return;
    }

    let start_node = &element.nodes[0];
    let end_node = &element.nodes[element.nodes.len() - 1];
    let start_y = editor.get_ground_level(start_node.x, start_node.z);
    let end_y = editor.get_ground_level(end_node.x, end_node.z);
    let bridge_deck_ground_y = start_y.max(end_y);

    let mut previous_node: Option<(i32, i32)> = None;

    for node in &element.nodes {
        let x: i32 = node.x;
        let z: i32 = node.z;

        if let Some(prev) = previous_node {
            let bridge_points: Vec<(i32, i32, i32)> = bresenham_line(prev.0, 0, prev.1, x, 0, z);

            for (bx, _, bz) in bridge_points.iter() {
                let bridge_y = bridge_deck_ground_y + bridge_y_offset;

                editor.set_block_absolute(railing_block, *bx, bridge_y + 1, *bz, None, None);
                editor.set_block_absolute(railing_block, *bx, bridge_y, *bz, None, None);
            }
        }

        previous_node = Some((x, z));
    }

    let bridge_area: Vec<(i32, i32)> = flood_fill_cache.get_or_compute(element, floodfill_timeout);
    let floor_y = bridge_deck_ground_y + bridge_y_offset;

    for (x, z) in bridge_area {
        editor.set_block_absolute(floor_block, x, floor_y, z, None, None);
    }
}

#[cfg(test)]
mod height_policy_tests {
    use super::*;

    fn way(tags: &[(&str, &str)]) -> ProcessedWay {
        ProcessedWay {
            id: 1,
            nodes: Vec::new(),
            tags: tags
                .iter()
                .map(|(k, v)| (k.to_string(), v.to_string()))
                .collect(),
        }
    }

    /// A altura sai por pavimento, no passo das lajes (térreo 6, demais 4),
    /// e `building:levels` prevalece sobre `height`.
    #[test]
    fn height_follows_floor_pitch() {
        assert_eq!(
            calculate_building_height(&way(&[]), 0, 1.0, None),
            (4, false)
        );
        let pav = |n: &str| way(&[("building:levels", n)]);
        assert_eq!(calculate_building_height(&pav("1"), 0, 1.0, None).0, 4);
        assert_eq!(calculate_building_height(&pav("2"), 0, 1.0, None).0, 8);
        assert_eq!(calculate_building_height(&pav("3"), 0, 1.0, None).0, 14);
        assert_eq!(
            calculate_building_height(&pav("6"), 0, 1.0, None),
            (26, false)
        );
        assert_eq!(
            calculate_building_height(&pav("8"), 0, 1.0, None),
            (34, true)
        );
        let both = way(&[("building:levels", "3"), ("height", "30")]);
        assert_eq!(calculate_building_height(&both, 0, 1.0, None).0, 14);
        // Relação multipolígono: pavimentos herdados.
        assert_eq!(calculate_building_height(&way(&[]), 0, 1.0, Some(2)).0, 8);
    }

    /// Só `height`: pavimentos estimados a 3 m (mediana do GDF), então uma
    /// casa de 3,3 m e uma torre de 33 m têm a MESMA escala por pavimento.
    #[test]
    fn height_only_is_estimated_in_floors() {
        let h = |m: &str| calculate_building_height(&way(&[("height", m)]), 0, 1.0, None);
        assert_eq!(h("3.3").0, 4);
        assert_eq!(h("1.2").0, 4, "no mínimo 1 pavimento");
        assert_eq!(h("6,1 m").0, 8, "vírgula decimal do GDF");
        assert_eq!(h("33"), (46, true));
        // Parte com vão livre: conta só o trecho acima de `min_height`.
        let parte = way(&[("height", "30"), ("min_height", "12")]);
        assert_eq!(calculate_building_height(&parte, 0, 1.0, None).0, 26);
    }

    /// Prédio em partes: a parte de cima começa exatamente no topo da de
    /// baixo, por `min_height` ou por `building:min_level`.
    #[test]
    fn stacked_parts_meet_exactly() {
        let base = calculate_building_height(&way(&[("height", "12")]), 0, 1.0, None).0;
        assert_eq!(height_meters_to_blocks(12.0), base);
        let base_pav = calculate_building_height(&way(&[("building:levels", "4")]), 0, 1.0, None).0;
        assert_eq!(min_level_to_offset(4), base_pav);
        assert_eq!(min_level_to_offset(0), 0);
        // Subsolo segue linear.
        assert_eq!(height_meters_to_blocks(-10.0), -12);
    }

    /// Bloco de apartamento alto é residencial; torre com escritório não.
    #[test]
    fn residential_tower_detection() {
        assert!(is_residential_tower(&way(&[
            ("building", "yes"),
            ("building:levels", "12")
        ])));
        assert!(is_residential_tower(&way(&[("building", "apartments")])));
        assert!(!is_residential_tower(&way(&[
            ("building", "yes"),
            ("office", "company")
        ])));
        assert!(!is_residential_tower(&way(&[("building", "commercial")])));
    }

    /// Padrões por tipo só sem dado; 1 pavimento declarado não vira 4.
    #[test]
    fn type_defaults_only_without_data() {
        assert_eq!(adjust_height_for_building_type("apartments", 4, false), 18);
        assert_eq!(adjust_height_for_building_type("apartments", 4, true), 4);
        assert_eq!(adjust_height_for_building_type("hospital", 4, false), 26);
        assert_eq!(adjust_height_for_building_type("shed", 14, true), 3);
        for floors in 1..=12 {
            assert_eq!(height_to_floors(floors_to_height(floors)), floors);
        }
        assert_eq!(height_to_floors(3), 1);
    }

    /// Um nível de piso por pavimento, no passo das lajes, e nenhum pavimento
    /// com menos de 3 de ar (inclusive alturas que não vieram de
    /// `floors_to_height`).
    #[test]
    fn floor_levels_match_floor_count() {
        for floors in 1..=12 {
            let h = floors_to_height(floors);
            let levels = calculate_floor_levels(100, h);
            assert_eq!(levels.len() as i32, floors, "{floors} pavimentos");
        }
        for h in 3..=60 {
            let levels = calculate_floor_levels(100, h);
            let mut tetos: Vec<i32> = levels.iter().skip(1).copied().collect();
            tetos.push(100 + h + 1);
            for (piso, teto) in levels.iter().zip(tetos) {
                let ar = teto - piso - 1;
                assert!(ar >= 3, "pé-direito em {piso} (h={h})");
            }
        }
        assert_eq!(calculate_floor_levels(0, 8), vec![0, 4]);
        assert_eq!(calculate_floor_levels(0, 14), vec![0, 6, 10]);
        assert_eq!(calculate_floor_levels(0, 6), vec![0]);
    }

    /// A fileira 0 da fachada cai exatamente em cada laje, em qualquer cota
    /// de partida (antes: `h % 4` absoluto, descasado das lajes).
    #[test]
    fn facade_rows_follow_slabs() {
        for start in [-7, 0, 13, 101] {
            for floors in 1..=10 {
                let h = floors_to_height(floors);
                let levels = calculate_floor_levels(start, h);
                for y in start..=start + h {
                    let row = wall_row_at(start, h, y);
                    // O topo da parede também é linha de laje (a do telhado).
                    let slab = levels.contains(&y) || y == start + h;
                    assert_eq!(row == 0, slab, "start={start} h={h} y={y}");
                }
            }
        }
        // Casa térrea: piso, peitoril, 2 de janela, fileira do topo (laje).
        let rows: Vec<i32> = (0..=4).map(|y| wall_row_at(0, 4, y)).collect();
        assert_eq!(rows, vec![0, 1, 2, 3, 0]);
    }
}

#[cfg(test)]
mod window_phase_tests {
    use super::*;

    /// Fração das colunas de uma parede que caem em janela (`s mod 6 < 3`),
    /// percorrendo o traço de Bresenham do segmento.
    fn window_column_fraction(x1: i32, z1: i32, x2: i32, z2: i32) -> f64 {
        let points = bresenham_line(x1, 0, z1, x2, 0, z2);
        let windows = points
            .iter()
            .filter(|&&(bx, _, bz)| along_wall(bx, bz, x2 - x1, z2 - z1).rem_euclid(6) < 3)
            .count();
        windows as f64 / points.len() as f64
    }

    /// Em qualquer direção, metade das colunas é janela. Com a fase antiga
    /// (`bx + bz`), a diagonal (1, −1) dava 0% ou 100% e a (1, 1), 67%.
    #[test]
    fn window_columns_alternate_on_diagonal_walls() {
        for (x2, z2) in [(60, 0), (0, 60), (60, 60), (60, -60), (60, -25)] {
            let f = window_column_fraction(0, 0, x2, z2);
            assert!((f - 0.5).abs() < 0.06, "direção ({x2}, {z2}): {f}");
        }
    }
}

//! Cobertura do solo OBSERVADA — o que a foto aérea mostra em cada ponto.
//!
//! Até aqui, onde o dado vetorial (OSM/GDF) não dizia nada, o motor decidia o
//! chão e a vegetação por heurística: a floresta ambiente sorteava mata,
//! Cerrado ou campo por ruído de Perlin (`tree::generate_chunk`), e o "chão
//! urbano" punha andesito em volta de qualquer grupo de construções
//! (`urban_ground.rs`). Comparando o Guará gerado com a ortofoto oficial do GDF
//! (voo 2021, 0,5 m), o resultado divergia justamente no que não está mapeado:
//! o Parque Ecológico do Guará (mata de galeria e Cerrado) saía como gramado
//! liso; as chácaras do Park Way, com jardins e pomares, saíam com nuvens de
//! andesito; e o miolo arborizado das quadras saía pelado.
//!
//! Este módulo guarda a cobertura observada numa grade densa em espaço de
//! BLOCOS (a mesma de `XZBBox`), montada a partir de uma ortofoto classificada
//! por `providers::ortofoto_provider`. Quem desenha (chão, floresta ambiente)
//! consulta `CoverageGrid::get`; onde a classe é `UNKNOWN` (sombra, fora da
//! cobertura da foto, `--offline`), vale o comportamento anterior.

use crate::block_definitions::{Block, COARSE_DIRT, GRASS_BLOCK, PODZOL};
use crate::coordinate_system::cartesian::{XZBBox, XZPoint};
use crate::coordinate_system::transformation::CoordTransformer;

/// Sem observação: sombra, pixel ambíguo, fora da foto.
pub const UNKNOWN: u8 = 0;
/// Copa densa (mata de galeria, cerradão, árvore adulta isolada).
pub const FOREST: u8 = 1;
/// Cerrado/arbustivo: vegetação oliva, escura e texturizada.
pub const SAVANNA: u8 = 2;
/// Gramado verde (parque, canteiro, campo irrigado).
pub const LAWN: u8 = 3;
/// Campo seco (capim palha).
pub const DRY_FIELD: u8 = 4;
/// Solo exposto (latossolo vermelho, obra, trilha). Telhado cerâmico tem a
/// MESMA cor: o chão de prédio é sempre decidido pelo próprio prédio.
pub const BARE_SOIL: u8 = 5;
/// Cinza/branco de baixa saturação: pavimento, pátio, laje.
pub const PAVED: u8 = 6;

/// Classifica um pixel RGB da ortofoto. Limiar calibrado em manchas
/// conhecidas da ortofoto GDF 2021 do Guará (mediana de 30 × 30 px):
///
/// | mancha                 | H (°) | S    | V    |
/// |------------------------|-------|------|------|
/// | mata de galeria        | 110   | 0,56 | 0,10 |
/// | Cerrado (sentido estr.)| 54–65 | 0,33–0,50 | 0,24–0,41 |
/// | campo seco             | 38–42 | 0,31–0,42 | 0,30–0,33 |
///
/// A ordem das regras importa (as de baixo sobrescrevem): é a mesma do
/// script de auditoria que mede a concordância mundo × foto (Parte VI de
/// `docs/QUALIDADE_GERACAO.md`).
pub fn classify_rgb(r: u8, g: u8, b: u8) -> u8 {
    let (r, g, b) = (f32::from(r), f32::from(g), f32::from(b));
    let max = r.max(g).max(b);
    let min = r.min(g).min(b);
    let v = max / 255.0;
    let s = if max > 0.0 { (max - min) / max } else { 0.0 };
    let delta = max - min;
    let h = if delta <= f32::EPSILON {
        0.0
    } else if max == r {
        (60.0 * ((g - b) / delta)).rem_euclid(360.0)
    } else if max == g {
        60.0 * ((b - r) / delta) + 120.0
    } else {
        60.0 * ((r - g) / delta) + 240.0
    };

    let mut class = UNKNOWN;
    let green = (75.0..=170.0).contains(&h) && s > 0.12;
    if green && v < 0.22 {
        class = FOREST;
    }
    if (45.0..75.0).contains(&h) && s > 0.20 {
        class = SAVANNA;
    }
    if green && v >= 0.22 {
        class = LAWN;
    }
    if (30.0..45.0).contains(&h) && s > 0.20 && s < 0.50 && v < 0.45 {
        class = DRY_FIELD;
    }
    // Vermelho também do lado de lá do círculo (H ≥ 345°).
    let red = h < 30.0 || h >= 345.0;
    if (red || (h < 45.0 && s >= 0.5)) && s > 0.35 && v > 0.30 {
        class = BARE_SOIL;
    }
    if s <= 0.14 && v > 0.30 && class == UNKNOWN {
        class = PAVED;
    }
    class
}

/// Tom de telhado observado (ver `roof_tone`).
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum RoofTone {
    /// Telha cerâmica clara (laranja).
    CeramicLight,
    /// Telha cerâmica escura/envelhecida (vermelho-tijolo, marrom).
    CeramicDark,
    /// Laje ou telha branca (impermeabilização, concreto pintado).
    White,
    /// Laje de concreto, telha metálica clara.
    LightGray,
    /// Fibrocimento — o telhado cinza que domina as casas do Guará.
    MidGray,
    /// Cinza escuro (manta asfáltica, concreto sujo).
    DarkGray,
    /// Telha metálica pintada de azul.
    Blue,
}

/// Matiz (°), saturação e brilho de um pixel.
fn hsv([r, g, b]: [u8; 3]) -> (f32, f32, f32) {
    let (rf, gf, bf) = (f32::from(r), f32::from(g), f32::from(b));
    let max = rf.max(gf).max(bf);
    let min = rf.min(gf).min(bf);
    let delta = max - min;
    let s = if max > 0.0 { delta / max } else { 0.0 };
    let h = if delta <= f32::EPSILON {
        0.0
    } else if max == rf {
        (60.0 * ((gf - bf) / delta)).rem_euclid(360.0)
    } else if max == gf {
        60.0 * ((bf - rf) / delta) + 120.0
    } else {
        60.0 * ((rf - gf) / delta) + 240.0
    };
    (h, s, max / 255.0)
}

/// Fração mínima de pixels com cor de telha cerâmica para o telhado ser de
/// cerâmica (ver `roof_tone`).
const CERAMIC_PIXEL_FRACTION: f32 = 0.35;
/// Brilho mediano a partir do qual um telhado não cerâmico é claro.
const LIGHT_ROOF_MIN_V: f32 = 0.60;

/// Tom de telhado a partir dos pixels observados sobre o prédio.
///
/// Telha cerâmica, mesmo suja, tem PIXELS laranja (matiz abaixo de 30°,
/// saturação acima de 0,35); o fibrocimento sujo tem a mesma cor MÉDIA
/// (bege-acinzentada) mas
/// nenhum pixel laranja. Por isso a regra é a fração de pixels cerâmicos, não a
/// cor mediana. Validado em 40 casas sorteadas do Guará, rotuladas na
/// ortofoto de 0,5 m (11 cerâmica, 11 claro, 16 cinza, 2 cobertas por copa),
/// amostradas a 1,5 m como no motor: a mediana acertava 50% (3 classes) e
/// 61% (cerâmica × não-cerâmica) — chamava fibrocimento de cerâmica; esta
/// regra, 82% e 97%, num platô estável para fração 0,35–0,40 e brilho
/// 0,55–0,65. `None` sem amostra ou com copa cobrindo o telhado.
pub fn roof_tone(samples: &[[u8; 3]]) -> Option<RoofTone> {
    if samples.len() < 4 {
        return None;
    }
    let n = samples.len() as f32;
    let px: Vec<(f32, f32, f32)> = samples
        .iter()
        .filter(|c| c.iter().any(|&v| v > 0))
        .map(|&c| hsv(c))
        .collect();
    if px.len() < 4 {
        return None;
    }
    let frac =
        |pred: &dyn Fn(&(f32, f32, f32)) -> bool| px.iter().filter(|p| pred(p)).count() as f32 / n;
    if frac(&|&(h, s, _)| (60.0..=170.0).contains(&h) && s > 0.15) > 0.5 {
        return None;
    }
    let ceramic = |&(h, s, v): &(f32, f32, f32)| (h < 30.0 || h >= 345.0) && s > 0.35 && v > 0.30;
    let median_v = |sel: &mut Vec<f32>| {
        sel.sort_by(|a, b| a.total_cmp(b));
        sel[sel.len() / 2]
    };
    if frac(&ceramic) >= CERAMIC_PIXEL_FRACTION {
        let mut vs: Vec<f32> = px.iter().filter(|p| ceramic(p)).map(|p| p.2).collect();
        return Some(if median_v(&mut vs) >= 0.55 {
            RoofTone::CeramicLight
        } else {
            RoofTone::CeramicDark
        });
    }
    if frac(&|&(h, s, _)| (190.0..=260.0).contains(&h) && s > 0.18) >= CERAMIC_PIXEL_FRACTION {
        return Some(RoofTone::Blue);
    }
    let mut vs: Vec<f32> = px.iter().map(|p| p.2).collect();
    let v = median_v(&mut vs);
    Some(if v >= 0.75 {
        RoofTone::White
    } else if v >= LIGHT_ROOF_MIN_V {
        RoofTone::LightGray
    } else if v >= 0.40 {
        RoofTone::MidGray
    } else {
        RoofTone::DarkGray
    })
}

/// Raster de classes em graus (plate carrée), linha 0 no norte.
pub struct PixelRaster {
    /// Longitude da borda oeste e latitude da borda norte do pixel (0, 0).
    pub west: f64,
    pub north: f64,
    /// Tamanho do pixel em graus.
    pub dlon: f64,
    pub dlat: f64,
    pub width: usize,
    pub height: usize,
    pub classes: Vec<u8>,
    /// Cor RGB de cada pixel (a mesma ordem de `classes`); usada para a cor
    /// observada de telhado (`CoverageGrid::color`).
    pub rgb: Vec<[u8; 3]>,
}

impl PixelRaster {
    fn index(&self, lat: f64, lon: f64) -> Option<usize> {
        let col = ((lon - self.west) / self.dlon).floor();
        let row = ((self.north - lat) / self.dlat).floor();
        if col < 0.0 || row < 0.0 {
            return None;
        }
        let (col, row) = (col as usize, row as usize);
        if col >= self.width || row >= self.height {
            return None;
        }
        Some(row * self.width + col)
    }

    /// Classe no ponto (lat, lon); `UNKNOWN` fora do raster.
    pub fn sample(&self, lat: f64, lon: f64) -> u8 {
        self.index(lat, lon).map_or(UNKNOWN, |i| self.classes[i])
    }

    /// Cor no ponto (lat, lon); preto fora do raster.
    pub fn sample_rgb(&self, lat: f64, lon: f64) -> [u8; 3] {
        self.index(lat, lon)
            .and_then(|i| self.rgb.get(i).copied())
            .unwrap_or([0, 0, 0])
    }
}

/// Superfície do chão decidida pela cobertura observada (ver
/// `CoverageGrid::surface`).
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum ObservedSurface {
    /// Sem observação: vale a heurística (chão urbano ou grama).
    Unknown,
    /// Vegetação (mata, Cerrado, gramado, campo seco): grama.
    Vegetated,
    /// Solo exposto: terra.
    Bare,
    /// Pavimento: andesito.
    Paved,
}

/// Raio (blocos) em que uma árvore HEURÍSTICA precisa de copa observada.
/// A copa de uma árvore do motor abre ~5 blocos; uma árvore real ali aparece
/// na foto como mata a menos de ~3 m do tronco.
pub const HEURISTIC_TREE_CANOPY_RADIUS: i32 = 4;

/// Uma árvore HEURÍSTICA — sorteada por um gerador (decoração de parque,
/// árvore de rua, cemitério, campo), não cadastrada nem observada — pode
/// nascer em `(x, z)`? Sim sem observação (fora da foto, sombra não
/// resolvida, `--no-land-cover`); com observação, só onde a foto mostra copa
/// a até `HEURISTIC_TREE_CANOPY_RADIUS` blocos.
///
/// Sem isso, sobre a savana e o gramado da foto, longe (> 10 m) de qualquer
/// copa real, nasciam copas em 1/3 da área — árvores de rua em canteiro sem
/// árvore, bosques de parque em gramado aberto. Árvore cadastrada
/// (`natural=tree`, mobiliário urbano) não passa por aqui.
pub fn allows_heuristic_tree(cover: Option<&CoverageGrid>, x: i32, z: i32) -> bool {
    let Some(c) = cover else {
        return true;
    };
    if c.get(x, z) == UNKNOWN {
        return true;
    }
    c.canopy_within(x, z, HEURISTIC_TREE_CANOPY_RADIUS)
}

/// Chão de preenchimento PAVIMENTADO de um lote mapeado (`landuse` industrial,
/// comercial, militar, educacional, religioso): onde a ortofoto mostra
/// vegetação, grama; onde mostra solo exposto, terra grossa; senão (pátio
/// observado ou sem observação), o bloco proposto.
///
/// Esses geradores pavimentavam o lote inteiro. Numa amostra de 3.000
/// pixels de núcleo de vegetação da foto (savana, gramado, campo seco) que
/// viravam pavimento no mundo, 32% estavam em `landuse=industrial` — os lotes
/// do SIA e do SOF têm gramado, mato e árvore entre os galpões.
pub fn mapped_paved_ground(cover: Option<&CoverageGrid>, x: i32, z: i32, proposed: Block) -> Block {
    match cover.map(|c| c.surface(x, z)) {
        Some(ObservedSurface::Vegetated) => GRASS_BLOCK,
        Some(ObservedSurface::Bare) => COARSE_DIRT,
        _ => proposed,
    }
}

/// Sobre GRAMADO observado (classe `LAWN`: verde e liso — canteiro, jardim,
/// área roçada), porcentagem de colunas com tufo de capim. Os geradores de
/// campo mapeado (`landuse=grass`, `natural=grassland|heath|scrub`) punham ali
/// o mato do Cerrado: 40–65% de tufo, 5–55% de arbusto seco, musgo.
pub const MOWED_LAWN_TUFT_PERCENT: i32 = 12;

/// Chão de preenchimento "verde" de uma área mapeada (gramado de parque,
/// jardim do GDF, lote institucional ou comercial sem piso definido): onde a
/// ortofoto mostra solo exposto — a superfície já suavizada, `Bare` —, terra
/// grossa; senão, o bloco proposto.
///
/// Esses geradores pintavam grama na área inteira, e o passe de chão (que
/// aplica a cobertura observada) só escreve onde nada foi escrito: medido no
/// Guará, 44% do núcleo das manchas de solo exposto da foto (lote vago de
/// latossolo, clareira e trilha de parque) virava gramado — 31% delas sob
/// `leisure=park`, 30% sob lotes do GDF. Só grama e serapilheira são
/// substituídas: piso explícito (quadra, pista, areia, concreto) vem de tag e
/// prevalece; pavimento observado não substitui nada (a classe cinza ainda
/// confunde capim seco claro com piso).
pub fn mapped_green_ground(cover: Option<&CoverageGrid>, x: i32, z: i32, proposed: Block) -> Block {
    if proposed != GRASS_BLOCK && proposed != PODZOL {
        return proposed;
    }
    match cover.map(|c| c.surface(x, z)) {
        Some(ObservedSurface::Bare) => COARSE_DIRT,
        _ => proposed,
    }
}

/// Janela (células) do preenchimento de sombra e da moda de superfície:
/// 5 × 5 células de 2 blocos ≈ 7,5 m.
const SMOOTH_RADIUS: i32 = 2;
/// Fração mínima de células conhecidas na janela para preencher uma sombra.
const FILL_MIN_KNOWN: usize = 8;

/// Cobertura observada por célula de `cell` × `cell` blocos, cobrindo o
/// `XZBBox` do mundo. Densa (1 byte por célula): o Guará inteiro com célula de
/// 2 blocos cabe em ~12 MB (mais outro tanto para a superfície suavizada).
pub struct CoverageGrid {
    min_x: i32,
    min_z: i32,
    cell: i32,
    width: usize,
    height: usize,
    data: Vec<u8>,
    surface: Vec<ObservedSurface>,
    /// Distância (em células, métrica de xadrez) de cada célula de mata até a
    /// célula não-mata mais próxima; 0 fora da mata. Ver `canopy_depth`.
    canopy_depth: Vec<u8>,
    /// Cor observada no centro de cada célula (ver `color`).
    rgb: Vec<[u8; 3]>,
}

impl CoverageGrid {
    /// Amostra `raster` no centro de cada célula, levando o centro de volta a
    /// lat/lon pela inversa da MESMA projeção do motor
    /// (`CoordTransformer::inverse_transform`) — assim a grade fica alinhada aos
    /// blocos que o resto do motor desenha, sem supor que graus e blocos sejam
    /// proporcionais.
    pub fn from_raster(
        xzbbox: &XZBBox,
        transformer: &CoordTransformer,
        raster: &PixelRaster,
        cell: i32,
    ) -> Self {
        let cell = cell.max(1);
        let width = ((xzbbox.max_x() - xzbbox.min_x()) / cell + 1) as usize;
        let height = ((xzbbox.max_z() - xzbbox.min_z()) / cell + 1) as usize;
        let mut data = vec![UNKNOWN; width * height];
        let mut rgb = vec![[0u8; 3]; width * height];
        for row in 0..height {
            for col in 0..width {
                let x = xzbbox.min_x() + col as i32 * cell + cell / 2;
                let z = xzbbox.min_z() + row as i32 * cell + cell / 2;
                if let Ok(ll) = transformer.inverse_transform(XZPoint::new(x, z)) {
                    data[row * width + col] = raster.sample(ll.lat(), ll.lng());
                    rgb[row * width + col] = raster.sample_rgb(ll.lat(), ll.lng());
                }
            }
        }
        let data = fill_shadows(&data, width, height);
        let surface = smooth_surface(&data, width, height);
        let canopy_depth = chessboard_depth(&data, width, height, FOREST);
        Self {
            min_x: xzbbox.min_x(),
            min_z: xzbbox.min_z(),
            cell,
            width,
            height,
            data,
            surface,
            canopy_depth,
            rgb,
        }
    }

    /// Cor observada no bloco `(x, z)`; `None` fora da foto.
    #[inline]
    pub fn color(&self, x: i32, z: i32) -> Option<[u8; 3]> {
        self.index(x, z)
            .map(|i| self.rgb[i])
            .filter(|c| *c != [0, 0, 0])
    }

    /// Profundidade da mancha de mata no bloco `(x, z)`, em BLOCOS: a
    /// distância até a borda da copa observada (0 fora da mata). Quem planta
    /// usa isso para pôr o tronco longe da borda — a copa de uma árvore do
    /// motor abre ~5 blocos em volta do tronco; com o tronco na borda, a mancha
    /// gerada saía ~5 blocos mais larga que a real (no Guará, o dobro da
    /// cobertura de copa da foto).
    #[inline]
    pub fn canopy_depth(&self, x: i32, z: i32) -> i32 {
        self.index(x, z)
            .map_or(0, |i| i32::from(self.canopy_depth[i]) * self.cell)
    }

    /// `true` se alguma célula de mata observada está a até `r` blocos (no
    /// quadrado) de `(x, z)`.
    pub fn canopy_within(&self, x: i32, z: i32, r: i32) -> bool {
        let step = self.cell.max(1) as usize;
        for dz in (-r..=r).step_by(step) {
            for dx in (-r..=r).step_by(step) {
                if self.get(x + dx, z + dz) == FOREST {
                    return true;
                }
            }
        }
        // As bordas do quadrado, caso o passo não caia nelas.
        [
            (-r, -r),
            (-r, r),
            (r, -r),
            (r, r),
            (0, r),
            (0, -r),
            (r, 0),
            (-r, 0),
        ]
        .iter()
        .any(|&(dx, dz)| self.get(x + dx, z + dz) == FOREST)
    }

    /// Frações (solo exposto, pavimento) observadas numa faixa de
    /// `half_width` blocos de cada lado de uma polilinha, entre as amostras
    /// com classe conhecida (a cada 2 blocos ao longo e através). `None` sem
    /// amostra observada.
    pub fn band_fractions(&self, pts: &[(i32, i32)], half_width: i32) -> Option<(f64, f64)> {
        let (mut bare, mut paved, mut known) = (0usize, 0usize, 0usize);
        for w in pts.windows(2) {
            let ((x0, z0), (x1, z1)) = (w[0], w[1]);
            let (dx, dz) = ((x1 - x0) as f64, (z1 - z0) as f64);
            let len = dx.hypot(dz);
            if len < 1.0 {
                continue;
            }
            let (nx, nz) = (-dz / len, dx / len);
            let steps = (len / 2.0).ceil() as i32;
            for s in 0..=steps {
                let t = s as f64 / steps as f64;
                let (cx, cz) = (x0 as f64 + t * dx, z0 as f64 + t * dz);
                for k in (-half_width..=half_width).step_by(2) {
                    let x = (cx + nx * k as f64).round() as i32;
                    let z = (cz + nz * k as f64).round() as i32;
                    match self.get(x, z) {
                        UNKNOWN => {}
                        BARE_SOIL => {
                            bare += 1;
                            known += 1;
                        }
                        PAVED => {
                            paved += 1;
                            known += 1;
                        }
                        _ => known += 1,
                    }
                }
            }
        }
        (known > 0).then(|| (bare as f64 / known as f64, paved as f64 / known as f64))
    }

    #[inline]
    fn index(&self, x: i32, z: i32) -> Option<usize> {
        let col = (x - self.min_x).div_euclid(self.cell);
        let row = (z - self.min_z).div_euclid(self.cell);
        if col < 0 || row < 0 || col as usize >= self.width || row as usize >= self.height {
            return None;
        }
        Some(row as usize * self.width + col as usize)
    }

    /// Superfície observada no bloco `(x, z)`: a moda da vizinhança de ~7,5 m
    /// (ver `smooth_surface`), para uma mancha de solo ou pátio real virar
    /// chão, e um pixel solto de cinza num gramado não virar andesito.
    #[inline]
    pub fn surface(&self, x: i32, z: i32) -> ObservedSurface {
        self.index(x, z)
            .map_or(ObservedSurface::Unknown, |i| self.surface[i])
    }

    /// Classe observada no bloco `(x, z)` (coordenadas absolutas); `UNKNOWN`
    /// fora da grade.
    #[inline]
    pub fn get(&self, x: i32, z: i32) -> u8 {
        self.index(x, z).map_or(UNKNOWN, |i| self.data[i])
    }

    /// Fração das células com cada classe (diagnóstico para o log).
    pub fn class_fractions(&self) -> [f64; 7] {
        let mut counts = [0usize; 7];
        for &c in &self.data {
            counts[(c as usize).min(6)] += 1;
        }
        let total = self.data.len().max(1) as f64;
        counts.map(|n| n as f64 / total)
    }
}

/// Sombras e pixels ambíguos (`UNKNOWN`) recebem a classe mais comum entre as
/// células conhecidas da janela 5 × 5, se houver ao menos `FILL_MIN_KNOWN`
/// delas. O interior da mata de galeria tem muita sombra de copa: sem isso,
/// metade dela voltaria para a heurística de ruído.
fn fill_shadows(data: &[u8], width: usize, height: usize) -> Vec<u8> {
    let mut out = data.to_vec();
    for row in 0..height {
        for col in 0..width {
            if data[row * width + col] != UNKNOWN {
                continue;
            }
            let mut counts = [0usize; 7];
            for dz in -SMOOTH_RADIUS..=SMOOTH_RADIUS {
                for dx in -SMOOTH_RADIUS..=SMOOTH_RADIUS {
                    let (r, c) = (row as i32 + dz, col as i32 + dx);
                    if r < 0 || c < 0 || r as usize >= height || c as usize >= width {
                        continue;
                    }
                    let v = data[r as usize * width + c as usize] as usize;
                    if v != UNKNOWN as usize && v < 7 {
                        counts[v] += 1;
                    }
                }
            }
            let known: usize = counts.iter().sum();
            if known >= FILL_MIN_KNOWN {
                let (best, _) = counts
                    .iter()
                    .enumerate()
                    .max_by_key(|&(_, n)| *n)
                    .unwrap_or((0, &0));
                out[row * width + col] = best as u8;
            }
        }
    }
    out
}

/// Distância de xadrez (8-vizinhança) de cada célula da classe `class` até a
/// célula de outra classe mais próxima, em duas varreduras (Rosenfeld &
/// Pfaltz). Células de outra classe valem 0; a borda da grade conta como
/// fora.
fn chessboard_depth(data: &[u8], width: usize, height: usize, class: u8) -> Vec<u8> {
    let mut d = vec![0u8; data.len()];
    let at = |d: &[u8], r: isize, c: isize| -> u8 {
        if r < 0 || c < 0 || r as usize >= height || c as usize >= width {
            0
        } else {
            d[r as usize * width + c as usize]
        }
    };
    for r in 0..height as isize {
        for c in 0..width as isize {
            let i = r as usize * width + c as usize;
            if data[i] != class {
                continue;
            }
            let m = at(&d, r - 1, c - 1)
                .min(at(&d, r - 1, c))
                .min(at(&d, r - 1, c + 1))
                .min(at(&d, r, c - 1));
            d[i] = m.saturating_add(1);
        }
    }
    for r in (0..height as isize).rev() {
        for c in (0..width as isize).rev() {
            let i = r as usize * width + c as usize;
            if data[i] != class {
                continue;
            }
            let m = at(&d, r + 1, c + 1)
                .min(at(&d, r + 1, c))
                .min(at(&d, r + 1, c - 1))
                .min(at(&d, r, c + 1));
            d[i] = d[i].min(m.saturating_add(1));
        }
    }
    d
}

fn surface_of(class: u8) -> ObservedSurface {
    match class {
        FOREST | SAVANNA | LAWN | DRY_FIELD => ObservedSurface::Vegetated,
        BARE_SOIL => ObservedSurface::Bare,
        PAVED => ObservedSurface::Paved,
        _ => ObservedSurface::Unknown,
    }
}

/// Moda da superfície na janela 5 × 5 (≈ 7,5 m). Empate ou maioria
/// desconhecida → `Unknown`.
fn smooth_surface(data: &[u8], width: usize, height: usize) -> Vec<ObservedSurface> {
    let mut out = vec![ObservedSurface::Unknown; data.len()];
    for row in 0..height {
        for col in 0..width {
            // Vegetated, Bare, Paved, Unknown
            let mut counts = [0usize; 4];
            for dz in -SMOOTH_RADIUS..=SMOOTH_RADIUS {
                for dx in -SMOOTH_RADIUS..=SMOOTH_RADIUS {
                    let (r, c) = (row as i32 + dz, col as i32 + dx);
                    if r < 0 || c < 0 || r as usize >= height || c as usize >= width {
                        continue;
                    }
                    let idx = match surface_of(data[r as usize * width + c as usize]) {
                        ObservedSurface::Vegetated => 0,
                        ObservedSurface::Bare => 1,
                        ObservedSurface::Paved => 2,
                        ObservedSurface::Unknown => 3,
                    };
                    counts[idx] += 1;
                }
            }
            let (best, n) = counts
                .iter()
                .enumerate()
                .max_by_key(|&(_, n)| *n)
                .map(|(i, n)| (i, *n))
                .unwrap_or((3, 0));
            let tie = counts.iter().filter(|&&c| c == n).count() > 1;
            out[row * width + col] = if tie {
                ObservedSurface::Unknown
            } else {
                match best {
                    0 => ObservedSurface::Vegetated,
                    1 => ObservedSurface::Bare,
                    2 => ObservedSurface::Paved,
                    _ => ObservedSurface::Unknown,
                }
            };
        }
    }
    out
}

/// Raio (blocos, ~15 m) em volta do eixo do córrego onde a copa observada é
/// semente da mata de galeria: o leito corre sob a copa, e o eixo do OSM tem
/// desvio de alguns metros.
const GALLERY_SEED_RADIUS: i32 = 20;
/// Alcance máximo (blocos, ~100 m) da mata de galeria, medido do eixo do
/// córrego PELA COPA: a faixa florestal que acompanha córregos de pequeno
/// porte raramente passa de ~100 m por margem (fitofisionomias do Cerrado,
/// Ribeiro & Walter / Embrapa Cerrados).
const GALLERY_MAX_REACH: i32 = 133;
/// Salto máximo (células) entre manchas de copa: atravessa a clareira ou a
/// sombra de uma célula sem deixar a copa "vazar" pelo gramado.
const GALLERY_GAP_CELLS: i32 = 2;

/// Mata de galeria: a copa observada (`FOREST`) contínua com um córrego,
/// até `GALLERY_MAX_REACH` blocos medidos pela copa. A grade de cobertura só
/// diz que há mata; esta máscara diz QUAL: a de galeria é sempre-verde, de
/// copas largas e arredondadas, e não o Cerrado de copa rala (ver
/// `tree::gallery_species`). Transição brusca para a vegetação aberta: o
/// alcance pára onde a copa pára.
pub struct GalleryForest {
    min_x: i32,
    min_z: i32,
    cell: i32,
    width: usize,
    height: usize,
    mask: Vec<bool>,
}

impl GalleryForest {
    /// `streams`: eixos dos córregos em blocos (`(x, z)` por vértice).
    pub fn from_streams(grid: &CoverageGrid, streams: &[Vec<(i32, i32)>]) -> Self {
        let (w, h, cell) = (grid.width, grid.height, grid.cell);
        let max_cells = (GALLERY_MAX_REACH / cell).max(1) as usize;
        let mut dist = vec![usize::MAX; w * h];
        // Fila por distância (Dial): passos de custo 1 ou 2 células.
        let mut buckets: Vec<Vec<usize>> = vec![Vec::new(); max_cells + 1];
        let r_cells = GALLERY_SEED_RADIUS / cell;
        for line in streams {
            for seg in line.windows(2) {
                let ((x0, z0), (x1, z1)) = (seg[0], seg[1]);
                let steps = (x1 - x0).abs().max((z1 - z0).abs()).max(1);
                for t in (0..=steps).step_by(cell.max(1) as usize) {
                    let x = x0 + (x1 - x0) * t / steps;
                    let z = z0 + (z1 - z0) * t / steps;
                    let c0 = (x - grid.min_x).div_euclid(cell);
                    let r0 = (z - grid.min_z).div_euclid(cell);
                    for dr in -r_cells..=r_cells {
                        for dc in -r_cells..=r_cells {
                            if dr * dr + dc * dc > r_cells * r_cells {
                                continue;
                            }
                            let (r, c) = (r0 + dr, c0 + dc);
                            if r < 0 || c < 0 || r as usize >= h || c as usize >= w {
                                continue;
                            }
                            let i = r as usize * w + c as usize;
                            // A semente já conta a distância até o eixo: o
                            // alcance é medido a partir do córrego.
                            let d0 = f64::from(dr * dr + dc * dc).sqrt().round() as usize;
                            if grid.data[i] == FOREST && d0 < dist[i] {
                                dist[i] = d0;
                                buckets[d0].push(i);
                            }
                        }
                    }
                }
            }
        }
        for d in 0..=max_cells {
            while let Some(i) = buckets[d].pop() {
                if dist[i] != d {
                    continue;
                }
                let (r, c) = ((i / w) as i32, (i % w) as i32);
                for dr in -GALLERY_GAP_CELLS..=GALLERY_GAP_CELLS {
                    for dc in -GALLERY_GAP_CELLS..=GALLERY_GAP_CELLS {
                        let step = dr.abs().max(dc.abs()) as usize;
                        let (nr, nc) = (r + dr, c + dc);
                        if step == 0
                            || d + step > max_cells
                            || nr < 0
                            || nc < 0
                            || nr as usize >= h
                            || nc as usize >= w
                        {
                            continue;
                        }
                        let j = nr as usize * w + nc as usize;
                        if grid.data[j] == FOREST && d + step < dist[j] {
                            dist[j] = d + step;
                            buckets[d + step].push(j);
                        }
                    }
                }
            }
        }
        Self {
            min_x: grid.min_x,
            min_z: grid.min_z,
            cell,
            width: w,
            height: h,
            mask: dist.iter().map(|&d| d != usize::MAX).collect(),
        }
    }

    /// `true` se `(x, z)` é copa de mata de galeria.
    #[inline]
    pub fn contains(&self, x: i32, z: i32) -> bool {
        let col = (x - self.min_x).div_euclid(self.cell);
        let row = (z - self.min_z).div_euclid(self.cell);
        col >= 0
            && row >= 0
            && (col as usize) < self.width
            && (row as usize) < self.height
            && self.mask[row as usize * self.width + col as usize]
    }

    /// Fração das células da grade que são mata de galeria (para o log).
    pub fn fraction(&self) -> f64 {
        self.mask.iter().filter(|&&m| m).count() as f64 / self.mask.len().max(1) as f64
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::coordinate_system::geographic::LLBBox;

    /// As manchas de calibração caem nas classes esperadas (RGB médio medido
    /// na ortofoto GDF 2021 do Guará).
    #[test]
    fn calibration_patches_are_classified() {
        assert_eq!(classify_rgb(13, 25, 11), FOREST, "mata de galeria");
        assert_eq!(classify_rgb(17, 31, 15), FOREST, "mata de galeria 2");
        assert_eq!(classify_rgb(67, 65, 35), SAVANNA, "Cerrado");
        assert_eq!(classify_rgb(75, 64, 43), DRY_FIELD, "campo seco");
        assert_eq!(classify_rgb(110, 160, 70), LAWN, "gramado");
        assert_eq!(classify_rgb(190, 95, 50), BARE_SOIL, "latossolo vermelho");
        assert_eq!(classify_rgb(150, 150, 152), PAVED, "concreto");
        assert_eq!(classify_rgb(0, 0, 0), UNKNOWN, "fora da foto");
        assert_eq!(classify_rgb(20, 20, 22), UNKNOWN, "sombra");
    }

    /// A grade amostra o raster pela projeção do motor: um raster com metade
    /// oeste mata e metade leste pavimento vira uma grade com a mesma divisa.
    #[test]
    fn grid_follows_the_engine_projection() {
        let llbbox = LLBBox::new(-15.8200, -47.9800, -15.8100, -47.9700).unwrap();
        let (transformer, xzbbox) = CoordTransformer::llbbox_to_xzbbox(&llbbox, 1.33).unwrap();
        let (w, h) = (100usize, 100usize);
        let mut classes = vec![PAVED; w * h];
        for row in 0..h {
            for col in 0..w / 2 {
                classes[row * w + col] = FOREST;
            }
        }
        let raster = PixelRaster {
            west: -47.98,
            north: -15.81,
            dlon: 0.01 / w as f64,
            dlat: 0.01 / h as f64,
            width: w,
            height: h,
            rgb: vec![[90, 90, 90]; w * h],
            classes,
        };
        let grid = CoverageGrid::from_raster(&xzbbox, &transformer, &raster, 2);
        let mid_lon = transformer.transform_point(
            crate::coordinate_system::geographic::LLPoint::new(-15.815, -47.975).unwrap(),
        );
        let z = mid_lon.z;
        assert_eq!(grid.get(mid_lon.x - 20, z), FOREST);
        assert_eq!(grid.get(mid_lon.x + 20, z), PAVED);
        assert_eq!(grid.get(xzbbox.max_x() + 100, z), UNKNOWN, "fora da grade");
        let f = grid.class_fractions();
        assert!((f[FOREST as usize] - 0.5).abs() < 0.05, "{f:?}");
        assert_eq!(grid.surface(mid_lon.x - 20, z), ObservedSurface::Vegetated);
        assert_eq!(grid.surface(mid_lon.x + 20, z), ObservedSurface::Paved);
    }

    /// Telha cerâmica suja (bege com pixels laranja) é cerâmica; fibrocimento
    /// da mesma cor média, sem pixel laranja, é cinza.
    #[test]
    fn roof_tones_from_pixel_samples() {
        let tile = vec![[190, 100, 60]; 50];
        let dirt = vec![[120, 112, 100]; 50];
        let mut dirty_tile = tile.clone();
        dirty_tile.extend(dirt.iter().take(40));
        assert_eq!(roof_tone(&dirty_tile), Some(RoofTone::CeramicLight));
        assert_eq!(roof_tone(&dirt), Some(RoofTone::MidGray), "fibrocimento");
        assert_eq!(roof_tone(&[[230, 228, 222]; 20]), Some(RoofTone::White));
        assert_eq!(roof_tone(&[[165, 165, 160]; 20]), Some(RoofTone::LightGray));
        assert_eq!(roof_tone(&[[60, 60, 62]; 20]), Some(RoofTone::DarkGray));
        assert_eq!(roof_tone(&[[120, 60, 40]; 20]), Some(RoofTone::CeramicDark));
        assert_eq!(roof_tone(&[[60, 110, 170]; 20]), Some(RoofTone::Blue));
        assert_eq!(roof_tone(&[[33, 60, 23]; 20]), None, "copa");
        assert_eq!(roof_tone(&[[190, 100, 60]; 3]), None, "pouca amostra");
    }

    /// Grama de área mapeada vira terra só onde a superfície observada é solo
    /// exposto; piso explícito e áreas sem observação ficam como propostos.
    #[test]
    fn mapped_green_ground_follows_observed_bare_soil() {
        let (w, h) = (20usize, 10usize);
        let mut data = vec![LAWN; w * h];
        for row in 0..h {
            for col in w / 2..w {
                data[row * w + col] = BARE_SOIL;
            }
        }
        let grid = CoverageGrid {
            min_x: 0,
            min_z: 0,
            cell: 2,
            width: w,
            height: h,
            surface: smooth_surface(&data, w, h),
            canopy_depth: vec![0; w * h],
            rgb: vec![[0, 0, 0]; w * h],
            data,
        };
        let g = Some(&grid);
        assert_eq!(mapped_green_ground(g, 4, 10, GRASS_BLOCK), GRASS_BLOCK);
        assert_eq!(mapped_green_ground(g, 34, 10, GRASS_BLOCK), COARSE_DIRT);
        assert_eq!(mapped_green_ground(g, 34, 10, PODZOL), COARSE_DIRT);
        assert_eq!(
            mapped_green_ground(g, 34, 10, crate::block_definitions::SAND),
            crate::block_definitions::SAND,
            "piso explícito prevalece"
        );
        assert_eq!(
            mapped_green_ground(g, 500, 10, GRASS_BLOCK),
            GRASS_BLOCK,
            "fora da foto"
        );
        assert_eq!(mapped_green_ground(None, 34, 10, GRASS_BLOCK), GRASS_BLOCK);
    }

    /// Árvore heurística: sem observação, sempre; com observação, só perto
    /// de copa observada.
    #[test]
    fn heuristic_trees_need_observed_canopy() {
        let (w, h) = (40usize, 10usize);
        let mut data = vec![LAWN; w * h];
        for row in 0..h {
            for col in 0..5 {
                data[row * w + col] = FOREST;
            }
            for col in 35..40 {
                data[row * w + col] = UNKNOWN;
            }
        }
        let grid = CoverageGrid {
            min_x: 0,
            min_z: 0,
            cell: 2,
            width: w,
            height: h,
            surface: smooth_surface(&data, w, h),
            canopy_depth: vec![0; w * h],
            rgb: vec![[0, 0, 0]; w * h],
            data,
        };
        let g = Some(&grid);
        assert!(allows_heuristic_tree(g, 4, 10), "na copa");
        assert!(allows_heuristic_tree(g, 12, 10), "a 3 blocos da copa");
        assert!(!allows_heuristic_tree(g, 30, 10), "gramado aberto");
        assert!(allows_heuristic_tree(g, 74, 10), "sem observação");
        assert!(allows_heuristic_tree(g, 500, 10), "fora da foto");
        assert!(allows_heuristic_tree(None, 30, 10));
    }

    /// Faixa em volta de uma linha: frações de solo e pavimento observados.
    #[test]
    fn band_fractions_along_a_line() {
        let (w, h) = (40usize, 40usize);
        let mut data = vec![LAWN; w * h];
        for row in 0..h {
            for col in 0..w {
                if (8..12).contains(&row) {
                    data[row * w + col] = BARE_SOIL; // faixa de terra em z ∈ [16, 24)
                }
                if (28..32).contains(&row) {
                    data[row * w + col] = PAVED; // faixa de asfalto em z ∈ [56, 64)
                }
            }
        }
        let grid = CoverageGrid {
            min_x: 0,
            min_z: 0,
            cell: 2,
            width: w,
            height: h,
            surface: smooth_surface(&data, w, h),
            canopy_depth: vec![0; w * h],
            rgb: vec![[0, 0, 0]; w * h],
            data,
        };
        let (bare, paved) = grid.band_fractions(&[(4, 20), (70, 20)], 3).unwrap();
        assert!(bare > 0.9 && paved == 0.0, "{bare} {paved}");
        let (bare, paved) = grid.band_fractions(&[(4, 60), (70, 60)], 3).unwrap();
        assert!(paved > 0.9 && bare == 0.0, "{bare} {paved}");
        assert!(grid.band_fractions(&[(500, 20), (600, 20)], 3).is_none());
    }

    /// Lote pavimentado: vegetação observada vira grama, solo vira terra,
    /// pátio observado e ausência de observação mantêm o piso proposto.
    #[test]
    fn mapped_paved_ground_follows_observed_surface() {
        let (w, h) = (30usize, 10usize);
        let mut data = vec![LAWN; w * h];
        for row in 0..h {
            for col in 10..20 {
                data[row * w + col] = BARE_SOIL;
            }
            for col in 20..30 {
                data[row * w + col] = PAVED;
            }
        }
        let grid = CoverageGrid {
            min_x: 0,
            min_z: 0,
            cell: 2,
            width: w,
            height: h,
            surface: smooth_surface(&data, w, h),
            canopy_depth: vec![0; w * h],
            rgb: vec![[0, 0, 0]; w * h],
            data,
        };
        let g = Some(&grid);
        let concrete = crate::block_definitions::GRAY_CONCRETE;
        assert_eq!(mapped_paved_ground(g, 6, 10, concrete), GRASS_BLOCK);
        assert_eq!(mapped_paved_ground(g, 30, 10, concrete), COARSE_DIRT);
        assert_eq!(mapped_paved_ground(g, 50, 10, concrete), concrete, "pátio");
        assert_eq!(
            mapped_paved_ground(g, 900, 10, concrete),
            concrete,
            "fora da foto"
        );
        assert_eq!(mapped_paved_ground(None, 6, 10, concrete), concrete);
    }

    /// Profundidade de xadrez: 1 na borda da mancha, crescendo para dentro.
    #[test]
    fn canopy_depth_grows_inward() {
        let (w, h) = (7usize, 7usize);
        let mut data = vec![LAWN; w * h];
        for r in 1..6 {
            for c in 1..6 {
                data[r * w + c] = FOREST;
            }
        }
        let d = chessboard_depth(&data, w, h, FOREST);
        assert_eq!(d[0], 0);
        assert_eq!(d[w + 1], 1, "borda");
        assert_eq!(d[2 * w + 2], 2);
        assert_eq!(d[3 * w + 3], 3, "centro");
    }

    /// Sombra dentro da mata vira mata; um pixel solto de pavimento no gramado
    /// não muda a superfície (moda 5 × 5).
    #[test]
    fn shadows_are_filled_and_speckles_smoothed() {
        let (w, h) = (9usize, 9usize);
        let mut data = vec![FOREST; w * h];
        data[4 * w + 4] = UNKNOWN;
        data[2 * w + 2] = PAVED;
        let filled = fill_shadows(&data, w, h);
        assert_eq!(filled[4 * w + 4], FOREST);
        let surf = smooth_surface(&filled, w, h);
        assert_eq!(surf[2 * w + 2], ObservedSurface::Vegetated);
        // Poucas células conhecidas: a sombra continua desconhecida.
        let mut sparse = vec![UNKNOWN; w * h];
        sparse[0] = FOREST;
        assert_eq!(fill_shadows(&sparse, w, h)[4 * w + 4], UNKNOWN);
    }

    /// A mata de galeria nasce no córrego, atravessa uma clareira de uma
    /// célula, pára no gramado e não passa do alcance máximo.
    #[test]
    fn gallery_forest_follows_canopy_from_the_stream() {
        let (w, h) = (100usize, 6usize);
        let grid_with = |lawn: std::ops::Range<usize>| {
            let mut data = vec![FOREST; w * h];
            for row in 0..h {
                data[row * w + 20] = LAWN; // clareira de 1 célula
                for col in lawn.clone() {
                    data[row * w + col] = LAWN;
                }
            }
            CoverageGrid {
                min_x: 0,
                min_z: 0,
                cell: 2,
                width: w,
                height: h,
                surface: smooth_surface(&data, w, h),
                canopy_depth: vec![0; w * h],
                rgb: vec![[0, 0, 0]; w * h],
                data,
            }
        };
        let stream = vec![vec![(0, 0), (0, 11)]];
        // Gramado largo (células 50..55): a copa do outro lado não é galeria.
        let g = GalleryForest::from_streams(&grid_with(50..55), &stream);
        assert!(g.contains(2, 4), "copa no córrego");
        assert!(g.contains(60, 4), "depois da clareira de uma célula");
        assert!(!g.contains(40, 4), "a clareira não vira mata");
        assert!(!g.contains(120, 4), "do outro lado do gramado");
        // Copa contínua: pára no alcance (133 blocos).
        let g = GalleryForest::from_streams(&grid_with(0..0), &stream);
        assert!(g.contains(126, 4));
        assert!(!g.contains(140, 4), "além de ~100 m");
        // Sem córrego, nada.
        let g = GalleryForest::from_streams(&grid_with(0..0), &[]);
        assert!(!g.contains(2, 4));
        assert_eq!(g.fraction(), 0.0);
    }
}

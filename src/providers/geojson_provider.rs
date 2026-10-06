use crate::coordinate_system::cartesian::XZPoint;
use crate::coordinate_system::geographic::{LLBBox, LLPoint};
use crate::coordinate_system::transformation::CoordTransformer; // BESM-6: Motor ECEF Oficial
use crate::providers::{DataProvider, Feature, GeometryType, SemanticGroup};
use serde_json::Value;
use std::collections::{HashMap, HashSet};
use std::fs;
use std::path::PathBuf;

/// Esporte de um campo/quadra do GDF pelo código `cq_tipo`, que o serviço
/// publica sem domínio. Inferido cruzando as 293 quadras do Guará com as do
/// OSM que têm `sport=*` e caem sobre elas: 5 → 16 de 17 futebol; 7 →
/// basquete/multiesporte (20 de 26); 9 → tênis (4 de 4); 10 → vôlei de areia
/// (2 de 3). Os demais códigos (0, 2, 12: 9 quadras) ficam sem esporte, e a
/// modalidade sai do tamanho (`sports::classify`).
pub fn cq_sport(code: i64) -> Option<&'static str> {
    match code {
        5 => Some("soccer"),
        7 => Some("multi"),
        9 => Some("tennis"),
        10 => Some("beachvolleyball"),
        _ => None,
    }
}

/// Marca da envoltória de lote substituída pelas projeções de andares
/// (`pavimento`): ela ainda entra no merge entre provedores, para substituir a
/// cópia da mesma envoltória que veio pelo OSM (importação do GDF), e é
/// descartada logo depois (`ProviderManager`, ver `is_replaced_envelope`).
pub const REPLACED_ENVELOPE_TAG: &str = "gdf:envoltoria_substituida";

/// Muro do cadastro (`cercas_muros` de concreto/alvenaria): sem concertina,
/// que o cadastro não registra (`cm_elet` = 0 em todo o Guará).
pub const GDF_WALL_TAG: &str = "gdf:muro";

/// Paredes-meias da edificação (`party_walls`): trechos do contorno colados
/// à edificação de outro lote, como `x0,z0,x1,z1;…` em blocos do mundo. A
/// fachada nesses trechos é cega (`buildings.rs`).
pub const PARTY_WALL_TAG: &str = "gdf:paredes_meias";
/// Distância máxima (m) entre o contorno e a edificação vizinha para o
/// trecho contar como parede-meia. No cadastro, as arestas coladas ficam a
/// 0–0,2 m da vizinha (2.755 das 10.794 arestas dos prédios de ≥ 4
/// pavimentos); de 0,2 m em diante a contagem cresce devagar, com os
/// afastamentos de verdade.
const PARTY_WALL_GAP_M: f64 = 0.5;
/// Comprimento mínimo (m) de um trecho de parede-meia.
const PARTY_WALL_MIN_M: f64 = 2.0;
/// Pegada máxima (m²) do prédio com parede-meia. As edificações de 1.500 m²
/// ou mais são, no Guará, o embasamento de torre do Guará II desenhado como
/// envoltória do lote (QI 23 Lote 12: um polígono de ~2.700 m² e 9
/// pavimentos, com a torre de verdade recuada no meio): os lados dela no
/// limite do lote não são a fachada da torre. Nos prédios do registro com
/// menos de 8 pavimentos, a maior pegada é de ~1.130 m² (bloco do Guará I).
const PARTY_WALL_MAX_FOOTPRINT_M2: f64 = 1_500.0;

/// Diferença máxima (pavimentos) entre o total empilhado das projeções e o
/// `ed_num_pav` da edificação para a substituição valer. Medido no Guará,
/// nas 6.919 edificações de geometria exata com projeções, a fórmula
/// empilhada acerta exatamente 86% (2016) e 85% (2023) dos pavimentos do
/// cadastro; fora de ±2, as projeções do lote estão incompletas (ex.: torre de
/// 28 pavimentos com só 104 m² de projeção registrada) e a envoltória fica.
const PAVIMENTO_MAX_FLOOR_MISMATCH: i32 = 2;

/// Primeiro id das feições do GeoJSON (Shapefile = 1 bi, WFS = 2 bi).
const GEOJSON_ID_BASE: u64 = 3_000_000_000;

/// (camada empilhada, pavimentos) de uma projeção da camada Pavimento do GDF.
///
/// As duas restituições usam os campos com papéis TROCADOS — conferido nos
/// dados: na de 2023 (`pv_fonte = 9`) `pv_area` = área do polígono × `pv_pav`
/// (454 de 454 casos com `pv_pav > 1`), ou seja, `pv_pav` conta pavimentos e
/// `pv_proj` é a camada; na de 2016 (`pv_fonte = 1`) `pv_area` é a área do
/// polígono (1.037 de 1.037), `pv_pav` é a camada e `pv_proj` os pavimentos.
pub fn pavimento_layer_floors(pv_pav: i32, pv_proj: i32, pv_fonte: i32) -> (i32, i32) {
    if pv_fonte == 9 {
        (pv_proj, pv_pav)
    } else {
        (pv_pav, pv_proj)
    }
}

/// Empilha as projeções de um lote: o térreo é o pavimento 0; a camada 1
/// começa no 1º pavimento, e a camada k sobre o maior número de pavimentos da
/// camada k − 1. Devolve o total de pavimentos e, para cada projeção (na mesma
/// ordem), `(building:min_level, building:levels)` — a camada 1 vai do chão
/// (min 0, térreo incluído) até 1 + seus pavimentos.
pub fn stack_plan(parts: &[(i32, i32)]) -> (i32, Vec<(i32, i32)>) {
    let mut layers: Vec<i32> = parts.iter().map(|&(l, _)| l).collect();
    layers.sort_unstable();
    layers.dedup();
    let mut start = HashMap::new();
    let mut next = 1;
    for l in &layers {
        start.insert(*l, next);
        let top = parts
            .iter()
            .filter(|&&(pl, _)| pl == *l)
            .map(|&(_, f)| f.max(1))
            .max()
            .unwrap_or(1);
        next += top;
    }
    let total = next;
    let plan = parts
        .iter()
        .map(|&(l, f)| {
            let s = start[&l];
            if s == 1 {
                (0, 1 + f.max(1))
            } else {
                (s, s + f.max(1))
            }
        })
        .collect();
    (total, plan)
}

/// Empilhamento **por coluna**: cada projeção começa sobre as projeções de
/// camada menor que a sustentam (`apoia(j, i)`: o polígono de `j` contém o
/// centroide de `i`), e não sobre o maior número de pavimentos de toda a
/// camada de baixo. Num lote com várias torres, o empilhamento global soma
/// a torre mais alta da camada 1 com a mais alta da camada 2 mesmo quando
/// elas estão lado a lado. No Prime Residence Park Sul (SGCV), isso dá 22
/// pavimentos; por coluna (embasamento de 1 + lâmina de 7 + 4 lajes de 1)
/// dá 13, o `ed_num_pav` do cadastro. E, onde o global já fechava, ele punha
/// a casa de máquinas da torre mais baixa na altura da mais alta (14 lotes do
/// Guará, até 9 pavimentos no ar). Sem apoio, a projeção fica onde o
/// empilhamento global a põe. Mesma saída de [`stack_plan`].
pub fn stack_plan_by_column(
    parts: &[(i32, i32)],
    apoia: impl Fn(usize, usize) -> bool,
) -> (i32, Vec<(i32, i32)>) {
    let (_, global) = stack_plan(parts);
    let mut order: Vec<usize> = (0..parts.len()).collect();
    order.sort_by_key(|&i| parts[i].0);
    let base = parts.iter().map(|&(l, _)| l).min().unwrap_or(1);
    let mut start = vec![1; parts.len()];
    for &i in &order {
        let (layer, _) = parts[i];
        if layer == base {
            continue;
        }
        let sobre = order
            .iter()
            .filter(|&&j| parts[j].0 < layer && apoia(j, i))
            .map(|&j| start[j] + parts[j].1.max(1))
            .max();
        start[i] = sobre.unwrap_or(match global[i] {
            (0, _) => 1,
            (s, _) => s,
        });
    }
    let total = parts
        .iter()
        .zip(&start)
        .map(|(&(_, f), &s)| s + f.max(1))
        .max()
        .unwrap_or(1);
    let plan = parts
        .iter()
        .zip(&start)
        .map(|(&(_, f), &s)| {
            if s == 1 {
                (0, 1 + f.max(1))
            } else {
                (s, s + f.max(1))
            }
        })
        .collect();
    (total, plan)
}

fn int_prop(properties: &Value, key: &str) -> Option<i32> {
    match properties.get(key)? {
        Value::Number(n) => n.as_f64().map(|v| v.round() as i32),
        Value::String(s) => s
            .trim()
            .replace(',', ".")
            .parse::<f64>()
            .ok()
            .map(|v| v.round() as i32),
        _ => None,
    }
}

fn str_prop<'a>(properties: &'a Value, key: &str) -> Option<&'a str> {
    properties
        .get(key)
        .and_then(Value::as_str)
        .map(str::trim)
        .filter(|s| !s.is_empty())
}

/// Ponto `(lon, lat)` em graus.
type LonLat = (f64, f64);
/// Anel externo de polígono em graus.
type Ring = Vec<LonLat>;

/// Anéis externos `[lon, lat]` de uma geometria GeoJSON (Polygon/MultiPolygon).
fn outer_rings_lonlat(feat: &Value) -> Vec<Ring> {
    let Some(g) = feat.get("geometry") else {
        return Vec::new();
    };
    let coords = g.get("coordinates");
    let polys: Vec<&Value> = match g.get("type").and_then(Value::as_str) {
        Some("Polygon") => coords.into_iter().collect(),
        Some("MultiPolygon") => coords
            .and_then(Value::as_array)
            .map(|ps| ps.iter().collect())
            .unwrap_or_default(),
        _ => Vec::new(),
    };
    polys
        .iter()
        .filter_map(|p| p.as_array()?.first()?.as_array())
        .map(|ring| {
            ring.iter()
                .filter_map(|c| Some((c.get(0)?.as_f64()?, c.get(1)?.as_f64()?)))
                .collect()
        })
        .collect()
}

fn ring_contains(ring: &[LonLat], x: f64, y: f64) -> bool {
    let mut inside = false;
    let n = ring.len();
    for i in 0..n {
        let (xi, yi) = ring[i];
        let (xj, yj) = ring[(i + n - 1) % n];
        if (yi > y) != (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi {
            inside = !inside;
        }
    }
    inside
}

fn centroid(rings: &[Ring]) -> Option<LonLat> {
    let pts: Vec<&LonLat> = rings.first()?.iter().collect();
    if pts.is_empty() {
        return None;
    }
    let n = pts.len() as f64;
    Some((
        pts.iter().map(|p| p.0).sum::<f64>() / n,
        pts.iter().map(|p| p.1).sum::<f64>() / n,
    ))
}

/// O que fazer com as edificações e projeções de andares do arquivo
/// (índices das feições no arquivo).
#[derive(Default)]
struct ProjectionPlan {
    /// Envoltórias de lote (`ed_geom_apr = 1`) substituídas pelas projeções.
    replaced_envelopes: HashSet<usize>,
    /// Edificações exatas que passam a ser só o TÉRREO (os andares de cima
    /// vêm das projeções).
    ground_floor_bases: HashSet<usize>,
    /// `(building:min_level, building:levels)` de cada projeção usada.
    part_tags: HashMap<usize, (i32, i32)>,
    /// Edificação dona de cada projeção usada (as tags e o estilo vêm dela).
    part_owner: HashMap<usize, usize>,
}

/// Semente de estilo das partes de um prédio (`pincelism:style_seed`): a
/// posição da edificação dona no arquivo, fora da faixa de ids do OSM.
fn style_seed_for(owner_idx: usize) -> String {
    (7_000_000_000u64 + owner_idx as u64).to_string()
}

/// Plano das projeções de andares (camada Pavimento). O código CIU é do
/// LOTE, não do prédio: um lote pode ter várias edificações. Cada projeção é
/// atribuída à edificação do mesmo CIU que contém o seu centroide.
///
/// * Envoltória de lote (`ed_geom_apr = 1`): as projeções viram os prédios
///   (a camada 1 desce até o chão) e a envoltória é substituída.
/// * Edificação exata: ela vira o térreo e as projeções, os andares de cima
///   (a partir do 1º pavimento). Nas 6.722 edificações exatas de 2+
///   pavimentos com projeções coerentes do Guará, o andar de cima tem, na
///   mediana, 72% da área do térreo (3.195 com menos de 70%): repetir o
///   térreo em todos os andares inflava o volume e apagava recuos, terraços
///   e casas de máquinas.
///
/// Nos dois casos o total empilhado tem de ficar a até
/// `PAVIMENTO_MAX_FLOOR_MISMATCH` do `ed_num_pav`; senão nada muda.
/// Índices das feições REPETIDAS no arquivo (mesma camada e `objectid` de
/// uma feição anterior). O serviço do GDF devolve algumas feições em dobro
/// (cópias idênticas: no Guará, 591 edificações, 219 lotes e 1.217 cercas);
/// a cópia de uma edificação ficava desenhada inteira ao lado do térreo em
/// que a original se transformava (`plan_projections`).
/// Paredes-meias: para cada edificação e projeção de andares (`pavimento`),
/// os trechos do contorno externo (pares de pontos `[lon, lat]`) a até
/// `PARTY_WALL_GAP_M` do contorno de uma edificação de OUTRO lote (outro
/// CIU). Os prédios do Polo de Modas e da QE 40 ocupam lotes de 10 m de
/// frente colados uns aos outros: a frente dá para a rua e os lados são
/// empenas cegas (Street View, 05/2026, §84). Antes as janelas iam para
/// todas as arestas, também as encostadas no vizinho.
fn party_walls(
    feature_array: &[Value],
    duplicates: &HashSet<usize>,
) -> HashMap<usize, Vec<[LonLat; 2]>> {
    const CELL_M: f64 = 30.0;
    let kx = 111_320.0 * (-15.83f64).to_radians().cos();
    let ky = 110_574.0;
    let m = |(lon, lat): LonLat| (lon * kx, lat * ky);
    let ciu = |props: &Value| {
        ["ed_ciu", "pv_ciu"]
            .iter()
            .find_map(|k| str_prop(props, k))
            .map(str::to_string)
    };
    // Vizinhas: os contornos das edificações (a pegada inteira do prédio).
    // Aresta da vizinha: CIU e pontas em metros.
    type Aresta = (String, (f64, f64), (f64, f64));
    let mut segs: Vec<Aresta> = Vec::new();
    let mut grid: HashMap<(i64, i64), Vec<usize>> = HashMap::new();
    for (i, feat) in feature_array.iter().enumerate() {
        let props = feat.get("properties").unwrap_or(&Value::Null);
        // Vizinha sem CIU (anexo, guarita) é do próprio lote ou de lote
        // desconhecido; a de geometria aproximada (`ed_geom_apr` = 1) é a
        // envoltória do lote, não a parede.
        if duplicates.contains(&i)
            || str_prop(props, "_gdf_layer") != Some("edificacao")
            || int_prop(props, "ed_geom_apr") == Some(1)
        {
            continue;
        }
        let Some(c) = ciu(props) else {
            continue;
        };
        for ring in outer_rings_lonlat(feat) {
            for w in ring.windows(2) {
                let (a, b) = (m(w[0]), m(w[1]));
                let k = segs.len();
                segs.push((c.clone(), a, b));
                let (x0, x1) = (a.0.min(b.0), a.0.max(b.0));
                let (y0, y1) = (a.1.min(b.1), a.1.max(b.1));
                for cx in (x0 / CELL_M).floor() as i64..=(x1 / CELL_M).floor() as i64 {
                    for cy in (y0 / CELL_M).floor() as i64..=(y1 / CELL_M).floor() as i64 {
                        grid.entry((cx, cy)).or_default().push(k);
                    }
                }
            }
        }
    }
    let dist = |p: (f64, f64), a: (f64, f64), b: (f64, f64)| {
        let (vx, vy) = (b.0 - a.0, b.1 - a.1);
        let l2 = (vx * vx + vy * vy).max(1e-12);
        let t = (((p.0 - a.0) * vx + (p.1 - a.1) * vy) / l2).clamp(0.0, 1.0);
        (p.0 - a.0 - t * vx).hypot(p.1 - a.1 - t * vy)
    };
    let colada = |p: (f64, f64), proprio: &Option<String>| {
        let (cx, cy) = ((p.0 / CELL_M).floor() as i64, (p.1 / CELL_M).floor() as i64);
        (-1..=1).any(|dx| {
            (-1..=1).any(|dy| {
                grid.get(&(cx + dx, cy + dy)).is_some_and(|ks| {
                    ks.iter().any(|&k| {
                        let (c, a, b) = &segs[k];
                        Some(c) != proprio.as_ref() && dist(p, *a, *b) <= PARTY_WALL_GAP_M
                    })
                })
            })
        })
    };
    let mut out: HashMap<usize, Vec<[LonLat; 2]>> = HashMap::new();
    for (i, feat) in feature_array.iter().enumerate() {
        let props = feat.get("properties").unwrap_or(&Value::Null);
        if duplicates.contains(&i)
            || !matches!(
                str_prop(props, "_gdf_layer"),
                Some("edificacao") | Some("pavimento")
            )
        {
            continue;
        }
        let proprio = ciu(props);
        for ring in outer_rings_lonlat(feat).into_iter().take(1) {
            let area = ring
                .windows(2)
                .map(|w| {
                    let (a, b) = (m(w[0]), m(w[1]));
                    a.0 * b.1 - b.0 * a.1
                })
                .sum::<f64>()
                .abs()
                / 2.0;
            if area >= PARTY_WALL_MAX_FOOTPRINT_M2 {
                continue;
            }
            for w in ring.windows(2) {
                let (a, b) = (m(w[0]), m(w[1]));
                let len = (b.0 - a.0).hypot(b.1 - a.1);
                if len < PARTY_WALL_MIN_M {
                    continue;
                }
                // Amostra a cada metro; os trechos contínuos colados viram
                // paredes-meias (a aresta inteira, quando toda colada, sai
                // com os próprios vértices).
                let n = len.ceil() as usize;
                let at = |t: f64| (a.0 + (b.0 - a.0) * t, a.1 + (b.1 - a.1) * t);
                let ok: Vec<bool> = (0..n)
                    .map(|k| colada(at((k as f64 + 0.5) / n as f64), &proprio))
                    .collect();
                let mut k = 0;
                while k < n {
                    if !ok[k] {
                        k += 1;
                        continue;
                    }
                    let ini = k;
                    while k < n && ok[k] {
                        k += 1;
                    }
                    if (k - ini) as f64 * len / n as f64 >= PARTY_WALL_MIN_M {
                        let lerp = |t: f64| {
                            (
                                w[0].0 + (w[1].0 - w[0].0) * t,
                                w[0].1 + (w[1].1 - w[0].1) * t,
                            )
                        };
                        let (t0, t1) = (ini as f64 / n as f64, k as f64 / n as f64);
                        out.entry(i).or_default().push([lerp(t0), lerp(t1)]);
                    }
                }
            }
        }
    }
    out
}

fn duplicate_features(feature_array: &[Value]) -> HashSet<usize> {
    let mut seen: HashSet<(String, i64)> = HashSet::new();
    let mut dup = HashSet::new();
    for (i, feat) in feature_array.iter().enumerate() {
        let props = feat.get("properties").unwrap_or(&Value::Null);
        let (Some(layer), Some(oid)) = (
            str_prop(props, "_gdf_layer"),
            props.get("objectid").and_then(Value::as_i64),
        ) else {
            continue;
        };
        if !seen.insert((layer.to_string(), oid)) {
            dup.insert(i);
        }
    }
    dup
}

fn plan_projections(feature_array: &[Value], skip: &HashSet<usize>) -> ProjectionPlan {
    struct Building {
        idx: usize,
        floors: Option<i32>,
        approximate: bool,
        rings: Vec<Ring>,
    }
    struct Part {
        idx: usize,
        layer_floors: (i32, i32),
        centroid: LonLat,
        rings: Vec<Ring>,
    }
    let mut parts_by_ciu: HashMap<&str, Vec<Part>> = HashMap::new();
    let mut buildings: HashMap<&str, Vec<Building>> = HashMap::new();
    let mut sem_ciu: Vec<Building> = Vec::new();
    let mut lotes: Vec<(&str, [f64; 4], Ring)> = Vec::new();
    for (i, feat) in feature_array.iter().enumerate() {
        if skip.contains(&i) {
            continue;
        }
        let props = feat.get("properties").unwrap_or(&Value::Null);
        match str_prop(props, "_gdf_layer") {
            Some("pavimento") => {
                let rings = outer_rings_lonlat(feat);
                if let (Some(ciu), Some(pav), Some(proj), Some(c)) = (
                    str_prop(props, "pv_ciu"),
                    int_prop(props, "pv_pav"),
                    int_prop(props, "pv_proj"),
                    centroid(&rings),
                ) {
                    let fonte = int_prop(props, "pv_fonte").unwrap_or(0);
                    parts_by_ciu.entry(ciu).or_default().push(Part {
                        idx: i,
                        layer_floors: pavimento_layer_floors(pav, proj, fonte),
                        centroid: c,
                        rings,
                    });
                }
            }
            Some("edificacao") => {
                let b = Building {
                    idx: i,
                    floors: int_prop(props, "ed_num_pav"),
                    approximate: int_prop(props, "ed_geom_apr") == Some(1),
                    rings: outer_rings_lonlat(feat),
                };
                match str_prop(props, "ed_ciu") {
                    Some(ciu) => buildings.entry(ciu).or_default().push(b),
                    None => sem_ciu.push(b),
                }
            }
            Some("lotes") => {
                if let Some(ciu) = str_prop(props, "pu_ciu") {
                    for r in outer_rings_lonlat(feat) {
                        let (mut x0, mut y0, mut x1, mut y1) =
                            (f64::MAX, f64::MAX, f64::MIN, f64::MIN);
                        for &(x, y) in &r {
                            x0 = x0.min(x);
                            y0 = y0.min(y);
                            x1 = x1.max(x);
                            y1 = y1.max(y);
                        }
                        lotes.push((ciu, [x0, y0, x1, y1], r));
                    }
                }
            }
            _ => {}
        }
    }
    // Edificação sem `ed_ciu` (338 no Guará): o CIU é o mais frequente entre
    // as projeções que caem dentro dela; sem projeção dentro, o do lote que
    // contém o centroide. Sem isso, a envoltória nunca encontrava as
    // projeções do próprio lote e ficava maciça: 4 envoltórias de 2.600 a
    // 4.200 m² (QI 25 e Guará I), duas delas por cima das quadras 3058 e
    // 6447. O centroide sozinho errava a 35251 (cai no lote do Cond.
    // Sargento Wolf; as projeções dentro dela são do lote 00152I2B0797) (§75).
    let inside_b = |rings: &[Ring], (x, y): LonLat| rings.iter().any(|r| ring_contains(r, x, y));
    for b in sem_ciu {
        let mut votos: HashMap<&str, usize> = HashMap::new();
        for (ciu, ps) in &parts_by_ciu {
            let n = ps.iter().filter(|p| inside_b(&b.rings, p.centroid)).count();
            if n > 0 {
                *votos.entry(ciu).or_default() += n;
            }
        }
        let pelo_voto = votos
            .into_iter()
            .max_by(|a, b| a.1.cmp(&b.1).then(b.0.cmp(a.0)))
            .map(|(c, _)| c);
        let pelo_lote = || {
            let (x, y) = centroid(&b.rings)?;
            lotes
                .iter()
                .find(|(_, [x0, y0, x1, y1], r)| {
                    (*x0..=*x1).contains(&x) && (*y0..=*y1).contains(&y) && ring_contains(r, x, y)
                })
                .map(|&(ciu, _, _)| ciu)
        };
        if let Some(ciu) = pelo_voto.or_else(pelo_lote) {
            buildings.entry(ciu).or_default().push(b);
        }
    }
    let inside = |rings: &[Ring], (x, y): LonLat| rings.iter().any(|r| ring_contains(r, x, y));
    let mut plan = ProjectionPlan::default();
    for (ciu, blds) in &buildings {
        let Some(parts) = parts_by_ciu.get(ciu) else {
            continue;
        };
        // Cada projeção vai para UMA edificação: a exata que a contém tem
        // precedência sobre a envoltória (que contém o lote todo).
        let mut owner: HashMap<usize, usize> = HashMap::new();
        for (pi, part) in parts.iter().enumerate() {
            let pick = blds
                .iter()
                .enumerate()
                .filter(|(_, b)| inside(&b.rings, part.centroid))
                .min_by_key(|(_, b)| b.approximate)
                .map(|(bi, _)| bi);
            if let Some(bi) = pick {
                owner.insert(pi, bi);
            }
        }
        for (bi, b) in blds.iter().enumerate() {
            let Some(floors) = b.floors else {
                continue;
            };
            if !b.approximate && floors < 2 {
                continue;
            }
            let mine: Vec<&Part> = parts
                .iter()
                .enumerate()
                .filter(|(pi, _)| owner.get(pi) == Some(&bi))
                .map(|(_, p)| p)
                .collect();
            if mine.is_empty() {
                continue;
            }
            let lf: Vec<(i32, i32)> = mine.iter().map(|p| p.layer_floors).collect();
            // Por coluna: cada peça sobre o que está embaixo dela (sem casa
            // de máquinas flutuando sobre a torre mais baixa, e com torres lado
            // a lado no mesmo lote). O empilhamento global fica de reserva.
            let (mut total, mut stack) =
                stack_plan_by_column(&lf, |j, i| inside(&mine[j].rings, mine[i].centroid));
            if (total - floors).abs() > PAVIMENTO_MAX_FLOOR_MISMATCH {
                (total, stack) = stack_plan(&lf);
            }
            if (total - floors).abs() > PAVIMENTO_MAX_FLOOR_MISMATCH {
                continue;
            }
            for (p, (min_level, levels)) in mine.iter().zip(stack) {
                // Sobre uma edificação exata, o térreo é ela: a projeção
                // começa no 1º pavimento.
                let min_level = if b.approximate {
                    min_level
                } else {
                    min_level.max(1)
                };
                plan.part_tags.insert(p.idx, (min_level, levels));
                plan.part_owner.insert(p.idx, b.idx);
            }
            if b.approximate {
                plan.replaced_envelopes.insert(b.idx);
            } else {
                plan.ground_floor_bases.insert(b.idx);
            }
        }
    }
    plan
}

/// Faixa mínima/máxima da planta FORA do lote para a frente virar garagem
/// coberta. Abaixo, é só desalinhamento entre as camadas; acima, a planta e
/// o lote não descrevem o mesmo terreno.
const FRONT_MIN_FRACTION: f64 = 0.05;
const FRONT_MAX_FRACTION: f64 = 0.45;
/// Área mínima (m²) de cada pedaço da faixa.
const FRONT_MIN_PIECE_M2: f64 = 4.0;
/// Distância (m) até a linha do lote a partir da qual uma aresta da faixa é
/// a FRENTE (portão), e não a divisa com o miolo da casa.
const FRONT_GATE_MIN_DIST_M: f64 = 0.5;
/// Célula (graus) do índice espacial dos lotes.
const FRONT_LOT_CELL_DEG: f64 = 0.0005;

/// Frente do lote (garagem coberta atrás do portão), ver `plan_front_splits`.
struct FrontSplit {
    /// Anel `[lon, lat]` da casa dentro do lote.
    core: Vec<[f64; 2]>,
    /// Anéis da faixa fora do lote (cobertura sobre pilares).
    covers: Vec<Vec<[f64; 2]>>,
    /// Linhas do portão/grade (arestas da faixa fora da linha do lote).
    gates: Vec<Vec<[f64; 2]>>,
}

/// Anel fechado sem vértices repetidos nem espigões (ida e volta de área
/// nula). As operações booleanas do `geo` deixam esses resíduos onde a faixa
/// toca a planta num vértice só, por exemplo `(0,0) → (−3,4; 9,4) → (0,0)`: o
/// anel continua com a área certa, mas o rasterizador desenha parede ao longo
/// do espigão, e a casa ganhava de novo a fachada na linha antiga da frente,
/// por cima do portão. Coordenadas em metros.
fn clean_ring(ring: &[geo::Coord<f64>]) -> Vec<geo::Coord<f64>> {
    const EPS_M: f64 = 0.01;
    let mut pts: Vec<geo::Coord<f64>> = ring.to_vec();
    if pts.len() > 1 && pts.first() == pts.last() {
        pts.pop();
    }
    loop {
        let n = pts.len();
        if n < 3 {
            break;
        }
        let mut removed = false;
        for i in 0..n {
            let (a, b, c) = (pts[(i + n - 1) % n], pts[i], pts[(i + 1) % n]);
            let (ux, uy) = (b.x - a.x, b.y - a.y);
            let (vx, vy) = (c.x - b.x, c.y - b.y);
            let dup = ux.hypot(uy) < EPS_M;
            // Espigão: volta pela mesma reta (área desprezível, sentido oposto).
            let spike = (ux * vy - uy * vx).abs() / 2.0 < EPS_M * ux.hypot(uy).max(vx.hypot(vy))
                && ux * vx + uy * vy < 0.0;
            if dup || spike {
                pts.remove(i);
                removed = true;
                break;
            }
        }
        if !removed {
            break;
        }
    }
    if let Some(&first) = pts.first() {
        pts.push(first);
    }
    pts
}

/// Frente dos lotes residenciais: a planta do GDF (restituição: projeção da
/// cobertura) passa da linha do lote do mesmo CIU em 92% das edificações
/// exatas do Guará, numa faixa de ~1,3 m voltada para a rua (frentes NE/SO
/// do traçado diagonal) — a garagem coberta e os acréscimos sobre o recuo,
/// que o satélite mostra como telhado até a calçada e o Street View como
/// portão de ~2 m com o telhado logo atrás. Desenhada como prédio, essa
/// faixa virava cômodo com parede e janela na calçada (a rua da QE 28 era um
/// corredor de paredes). Aqui ela vira cobertura sobre pilares, com grade no
/// lado da rua, e a casa fica com a parte dentro do lote.
///
/// Só casas e sobrados (`ed_num_pav ≤ 2`) de geometria exata, com um único
/// lote no CIU, polígono simples e a faixa entre `FRONT_MIN_FRACTION` e
/// `FRONT_MAX_FRACTION` da planta.
fn plan_front_splits(feature_array: &[Value], skip: &HashSet<usize>) -> HashMap<usize, FrontSplit> {
    use geo::{Area, BooleanOps, Coord, LineString as GLine, Polygon as GPoly};
    let ring_of = |feat: &Value| -> Option<Vec<[f64; 2]>> {
        let g = feat.get("geometry")?;
        if g.get("type")?.as_str()? != "Polygon" {
            return None;
        }
        let rings = g.get("coordinates")?.as_array()?;
        if rings.len() != 1 {
            return None; // com furo: fica como está
        }
        rings[0]
            .as_array()?
            .iter()
            .map(|c| Some([c.get(0)?.as_f64()?, c.get(1)?.as_f64()?]))
            .collect()
    };
    let mut lots: HashMap<&str, Vec<Vec<[f64; 2]>>> = HashMap::new();
    // Todos os lotes (CIU, anel) e um índice em grade pelo bbox de cada um.
    let mut all_lots: Vec<(&str, Vec<[f64; 2]>)> = Vec::new();
    for (i, feat) in feature_array.iter().enumerate() {
        if skip.contains(&i) {
            continue;
        }
        let props = feat.get("properties").unwrap_or(&Value::Null);
        if str_prop(props, "_gdf_layer") == Some("lotes") {
            if let (Some(ciu), Some(r)) = (str_prop(props, "pu_ciu"), ring_of(feat)) {
                lots.entry(ciu).or_default().push(r.clone());
                all_lots.push((ciu, r));
            }
        }
    }
    let cell_of = |v: f64| (v / FRONT_LOT_CELL_DEG).floor() as i64;
    let cells_of = |r: &[[f64; 2]]| {
        let (mut x0, mut y0, mut x1, mut y1) = (f64::MAX, f64::MAX, f64::MIN, f64::MIN);
        for p in r {
            x0 = x0.min(p[0]);
            y0 = y0.min(p[1]);
            x1 = x1.max(p[0]);
            y1 = y1.max(p[1]);
        }
        (cell_of(x0)..=cell_of(x1))
            .flat_map(move |cx| (cell_of(y0)..=cell_of(y1)).map(move |cy| (cx, cy)))
    };
    let mut lot_grid: HashMap<(i64, i64), Vec<usize>> = HashMap::new();
    for (k, (_, r)) in all_lots.iter().enumerate() {
        for c in cells_of(r) {
            lot_grid.entry(c).or_default().push(k);
        }
    }
    let mut out = HashMap::new();
    for (i, feat) in feature_array.iter().enumerate() {
        if skip.contains(&i) {
            continue;
        }
        let props = feat.get("properties").unwrap_or(&Value::Null);
        if str_prop(props, "_gdf_layer") != Some("edificacao")
            || int_prop(props, "ed_geom_apr") == Some(1)
            || !int_prop(props, "ed_num_pav").is_some_and(|n| (1..=2).contains(&n))
        {
            continue;
        }
        let (Some(ciu), Some(bring)) = (str_prop(props, "ed_ciu"), ring_of(feat)) else {
            continue;
        };
        let Some([lot_ring]) = lots.get(ciu).map(Vec::as_slice) else {
            continue;
        };
        // Metros locais em torno do 1º vértice (área e distâncias reais).
        let [lon0, lat0] = bring[0];
        let kx = 111_320.0 * lat0.to_radians().cos();
        let ky = 110_574.0;
        let to_m = |r: &[[f64; 2]]| -> GPoly<f64> {
            GPoly::new(
                GLine::from(
                    r.iter()
                        .map(|p| Coord {
                            x: (p[0] - lon0) * kx,
                            y: (p[1] - lat0) * ky,
                        })
                        .collect::<Vec<_>>(),
                ),
                vec![],
            )
        };
        let back = |c: &Coord<f64>| [c.x / kx + lon0, c.y / ky + lat0];
        let b = to_m(&bring);
        let l = to_m(lot_ring);
        let area = b.unsigned_area();
        if area < 10.0 {
            continue;
        }
        let strip = b.difference(&l);
        let frac = strip.unsigned_area() / area;
        if !(FRONT_MIN_FRACTION..=FRONT_MAX_FRACTION).contains(&frac) {
            continue;
        }
        let core = b.intersection(&l);
        let Some(main) = core
            .0
            .iter()
            .max_by(|a, b| a.unsigned_area().total_cmp(&b.unsigned_area()))
        else {
            continue;
        };
        if main.unsigned_area() < 0.5 * area || !main.interiors().is_empty() {
            continue;
        }
        // Distância de um ponto à borda de um anel.
        let dist_to_ring = |ring: &[Coord<f64>], p: Coord<f64>| {
            ring.windows(2)
                .map(|w| {
                    let (a, c) = (w[0], w[1]);
                    let (dx, dy) = (c.x - a.x, c.y - a.y);
                    let len2 = (dx * dx + dy * dy).max(1e-12);
                    let t = (((p.x - a.x) * dx + (p.y - a.y) * dy) / len2).clamp(0.0, 1.0);
                    ((p.x - a.x - t * dx).powi(2) + (p.y - a.y - t * dy).powi(2)).sqrt()
                })
                .fold(f64::INFINITY, f64::min)
        };
        // A frente ocupa área PÚBLICA (calçada, recuo), que não tem lote. A
        // parte da faixa que cai no lote do vizinho ou do fundo é
        // desalinhamento entre as camadas edificação × lote (ou casa sobre
        // dois lotes) e continua no prédio: 35% dos pedaços da faixa caem
        // mais da metade em lote alheio, quase sempre lote residencial
        // (< 1.000 m²), e os filetes ao longo das divisas laterais viravam
        // grade entre vizinhos.
        let mut near: Vec<usize> = cells_of(&bring)
            .filter_map(|c| lot_grid.get(&c))
            .flatten()
            .copied()
            .filter(|&k| all_lots[k].0 != ciu)
            .collect();
        near.sort_unstable();
        near.dedup();
        let foreign: Vec<GPoly<f64>> = near.iter().map(|&k| to_m(&all_lots[k].1)).collect();
        let public = foreign.iter().fold(strip, |acc, f| acc.difference(f));
        let mut covers = Vec::new();
        let mut gates = Vec::new();
        let mut kept: Vec<GPoly<f64>> = Vec::new();
        for piece in &public.0 {
            let piece = &GPoly::new(GLine::from(clean_ring(&piece.exterior().0)), vec![]);
            if piece.unsigned_area() < FRONT_MIN_PIECE_M2 {
                continue;
            }
            kept.push(piece.clone());
            covers.push(piece.exterior().0.iter().map(back).collect::<Vec<_>>());
            // Arestas da faixa longe da linha do lote e de lote alheio: o
            // lado da rua.
            let is_front = |p: Coord<f64>| {
                dist_to_ring(&l.exterior().0, p) > FRONT_GATE_MIN_DIST_M
                    && foreign
                        .iter()
                        .all(|f| dist_to_ring(&f.exterior().0, p) > FRONT_GATE_MIN_DIST_M)
            };
            let mut run: Vec<[f64; 2]> = Vec::new();
            for w in piece.exterior().0.windows(2) {
                let mid = Coord {
                    x: (w[0].x + w[1].x) / 2.0,
                    y: (w[0].y + w[1].y) / 2.0,
                };
                if is_front(mid) {
                    if run.is_empty() {
                        run.push(back(&w[0]));
                    }
                    run.push(back(&w[1]));
                } else if run.len() >= 2 {
                    gates.push(std::mem::take(&mut run));
                } else {
                    run.clear();
                }
            }
            if run.len() >= 2 {
                gates.push(run);
            }
        }
        if covers.is_empty() {
            continue;
        }
        // O prédio é a planta menos os pedaços que viraram frente (os que
        // caíam em lote alheio continuam nele).
        let core = kept
            .iter()
            .fold(geo::MultiPolygon::new(vec![b.clone()]), |acc, k| {
                acc.difference(k)
            });
        let Some(main) = core
            .0
            .iter()
            .max_by(|a, b| a.unsigned_area().total_cmp(&b.unsigned_area()))
        else {
            continue;
        };
        if main.unsigned_area() < 0.5 * area || !main.interiors().is_empty() {
            continue;
        }
        let core_ring = clean_ring(&main.exterior().0).iter().map(back).collect();
        out.insert(
            i,
            FrontSplit {
                core: core_ring,
                covers,
                gates,
            },
        );
    }
    out
}

/// Alcance (m) do raio lançado do eixo até a calçada de cada lado.
const ROAD_WIDTH_RAY_M: f64 = 15.0;
/// Espaçamento (m) entre as amostras de largura ao longo do eixo.
const ROAD_WIDTH_STEP_M: f64 = 10.0;
/// Largura (m) aceitável do leito medido; fora disso a amostra é descartada
/// (o raio passou pela calçada de outra rua ou por um vão da camada).
const ROAD_WIDTH_RANGE_M: (f64, f64) = (3.0, 20.0);
/// Amostras válidas mínimas por eixo.
const ROAD_WIDTH_MIN_SAMPLES: usize = 2;
/// Desvio (m) do eixo em relação ao meio do vão entre as calçadas a partir do
/// qual o eixo é recentrado, e o máximo aceito (acima disso, a medida não é
/// confiável: rua sem calçada de um lado, praça).
const ROAD_RECENTER_RANGE_M: (f64, f64) = (0.5, 3.0);

/// Leito medido de um eixo de arruamento (`measured_road_widths`).
struct RoadFit {
    /// Largura (m) do vão entre as calçadas.
    width: f64,
    /// Geometria do eixo deslocada para o meio do vão, quando estava fora.
    recentered: Option<Value>,
    /// Perfil do leito ao longo do eixo (`road_profile`), quando a largura
    /// varia.
    profile: Option<Vec<(f64, f64, f64)>>,
}

/// Variação mínima (m) da distância do eixo à calçada, de um dos lados, para
/// o leito ganhar perfil em vez de largura única.
const ROAD_PROFILE_MIN_VARIATION_M: f64 = 1.0;

/// Perfil do leito: para cada amostra, `(t, esquerda, direita)` — a fração
/// do comprimento do eixo e a distância (m) do eixo à borda da calçada de
/// cada lado, já com o eixo recentrado (`shift`, positivo para a esquerda).
/// Suavizado pela mediana de 3 amostras vizinhas (uma amostra que passou
/// pela boca de uma transversal não abre um dente no asfalto). `None` se
/// nenhum lado varia `ROAD_PROFILE_MIN_VARIATION_M`: largura única.
///
/// A rua de conjunto do Guará tem bolsões de estacionamento junto à guia,
/// ora de um lado, ora do outro: o eixo 78184 (SRIA II QE 17) tem 3,4 m até
/// a calçada dos dois lados no meio, e 8,2 m de um lado nas pontas.
fn road_profile(sides: &[(f64, f64, f64)], total: f64, shift: f64) -> Option<Vec<(f64, f64, f64)>> {
    if sides.len() < 3 || total <= 0.0 {
        return None;
    }
    let med3 = |k: usize, f: &dyn Fn(&(f64, f64, f64)) -> f64| {
        let lo = k.saturating_sub(1);
        let hi = (k + 1).min(sides.len() - 1);
        let mut v: Vec<f64> = sides[lo..=hi].iter().map(f).collect();
        v.sort_by(f64::total_cmp);
        v[v.len() / 2]
    };
    let profile: Vec<(f64, f64, f64)> = (0..sides.len())
        .map(|k| {
            (
                (sides[k].0 / total).clamp(0.0, 1.0),
                med3(k, &|s| s.1) - shift,
                med3(k, &|s| s.2) + shift,
            )
        })
        .collect();
    let spread = |f: fn(&(f64, f64, f64)) -> f64| {
        let (mn, mx) = profile
            .iter()
            .map(f)
            .fold((f64::MAX, f64::MIN), |(a, b), v| (a.min(v), b.max(v)));
        mx - mn
    };
    (spread(|p| p.1) >= ROAD_PROFILE_MIN_VARIATION_M
        || spread(|p| p.2) >= ROAD_PROFILE_MIN_VARIATION_M)
        .then_some(profile)
}

/// Largura do leito de cada eixo de arruamento do GDF, medida entre as
/// calçadas do próprio cadastro (camada Calçadas com `calcada = Sim`): em
/// pontos a cada `ROAD_WIDTH_STEP_M` do eixo, raios perpendiculares até a
/// borda da calçada de cada lado; a largura é a mediana das amostras em que
/// os dois lados acharam calçada. O número de faixas não dá a largura: nas
/// ruas de 2 faixas do Guará o leito entre calçadas tem mediana de 7,3 m,
/// mas p25 de 7,0 m e p75 de 11,1 m (a rua da SRIA II QE 17 tem ~9 m, com
/// estacionamento junto à guia). Pista dupla (`nrpistas = 2`) fica de fora:
/// o vão entre as calçadas inclui o canteiro.
///
/// O mesmo raio dá o desvio do eixo em relação ao meio do vão: em 14,5% dos
/// eixos medidos ele passa de 1,5 m (mediana 0,11 m). Na SRIA II QE 17 a
/// pista saía 2 blocos para um lado, a calçada do cadastro caía sobre o
/// asfalto, e a guia e o passeio da via ficavam atrás dos portões. O eixo
/// desviado entre `ROAD_RECENTER_RANGE_M` é deslocado, por inteiro, para o
/// meio do vão.
fn measured_road_widths(feature_array: &[Value], skip: &HashSet<usize>) -> HashMap<usize, RoadFit> {
    type Seg = ([f64; 2], [f64; 2]);
    let (lon0, lat0) = (-47.97, -15.83);
    let kx = 111_320.0 * f64::to_radians(lat0).cos();
    let ky = 110_574.0;
    let to_m = |c: &Value| -> Option<[f64; 2]> {
        Some([
            (c.get(0)?.as_f64()? - lon0) * kx,
            (c.get(1)?.as_f64()? - lat0) * ky,
        ])
    };
    let to_ll = |p: [f64; 2]| serde_json::json!([p[0] / kx + lon0, p[1] / ky + lat0]);
    const CELL: f64 = 30.0;
    let cell = |p: [f64; 2]| ((p[0] / CELL).floor() as i64, (p[1] / CELL).floor() as i64);
    let mut grid: HashMap<(i64, i64), Vec<Seg>> = HashMap::new();
    let polygons = |g: &Value| -> Vec<Value> {
        match g.get("type").and_then(Value::as_str) {
            Some("Polygon") => vec![g.get("coordinates").cloned().unwrap_or(Value::Null)],
            Some("MultiPolygon") => g
                .get("coordinates")
                .and_then(Value::as_array)
                .cloned()
                .unwrap_or_default(),
            _ => Vec::new(),
        }
    };
    for (i, feat) in feature_array.iter().enumerate() {
        let props = feat.get("properties").unwrap_or(&Value::Null);
        if skip.contains(&i)
            || str_prop(props, "_gdf_layer") != Some("calcadas")
            || !str_prop(props, "calcada").is_some_and(|c| c.eq_ignore_ascii_case("sim"))
        {
            continue;
        }
        for poly in polygons(feat.get("geometry").unwrap_or(&Value::Null)) {
            for ring in poly.as_array().into_iter().flatten() {
                let pts: Vec<[f64; 2]> = ring
                    .as_array()
                    .into_iter()
                    .flatten()
                    .filter_map(to_m)
                    .collect();
                for w in pts.windows(2) {
                    let (a, b) = (w[0], w[1]);
                    let (c0, c1) = (cell(a), cell(b));
                    for cx in c0.0.min(c1.0)..=c0.0.max(c1.0) {
                        for cy in c0.1.min(c1.1)..=c0.1.max(c1.1) {
                            grid.entry((cx, cy)).or_default().push((a, b));
                        }
                    }
                }
            }
        }
    }
    if grid.is_empty() {
        return HashMap::new();
    }
    // Distância ao longo do raio (p + t·d) até a borda de calçada mais próxima.
    let ray = |p: [f64; 2], d: [f64; 2]| -> Option<f64> {
        let mut best = f64::INFINITY;
        let mut seen = HashSet::new();
        let mut t = 0.0;
        while t <= ROAD_WIDTH_RAY_M + CELL {
            let c = cell([p[0] + d[0] * t, p[1] + d[1] * t]);
            if seen.insert(c) {
                for (a, b) in grid.get(&c).into_iter().flatten() {
                    let (ex, ey) = (b[0] - a[0], b[1] - a[1]);
                    let den = d[0] * ey - d[1] * ex;
                    if den.abs() < 1e-12 {
                        continue;
                    }
                    let s = ((a[0] - p[0]) * ey - (a[1] - p[1]) * ex) / den;
                    let u = ((a[0] - p[0]) * d[1] - (a[1] - p[1]) * d[0]) / den;
                    if s > 0.0 && (0.0..=1.0).contains(&u) {
                        best = best.min(s);
                    }
                }
            }
            t += CELL / 3.0;
        }
        (best <= ROAD_WIDTH_RAY_M).then_some(best)
    };
    let mut out = HashMap::new();
    for (i, feat) in feature_array.iter().enumerate() {
        let props = feat.get("properties").unwrap_or(&Value::Null);
        if skip.contains(&i)
            || str_prop(props, "_gdf_layer") != Some("arruamento")
            || int_prop(props, "nrpistas") == Some(2)
        {
            continue;
        }
        let g = feat.get("geometry").unwrap_or(&Value::Null);
        let lines: Vec<Value> = match g.get("type").and_then(Value::as_str) {
            Some("LineString") => vec![g.get("coordinates").cloned().unwrap_or(Value::Null)],
            Some("MultiLineString") => g
                .get("coordinates")
                .and_then(Value::as_array)
                .cloned()
                .unwrap_or_default(),
            _ => continue,
        };
        let mut samples = Vec::new();
        let mut offsets = Vec::new();
        // (distância ao longo do eixo, esquerda, direita), em metros — só para
        // eixo de uma linha (o perfil é indexado pela fração do comprimento).
        let mut sides: Vec<(f64, f64, f64)> = Vec::new();
        let mut along_total = 0.0;
        for line in &lines {
            let pts: Vec<[f64; 2]> = line
                .as_array()
                .into_iter()
                .flatten()
                .filter_map(to_m)
                .collect();
            for w in pts.windows(2) {
                let (a, b) = (w[0], w[1]);
                let len = (b[0] - a[0]).hypot(b[1] - a[1]);
                let along0 = along_total;
                along_total += len;
                if len < 1.0 {
                    continue;
                }
                let d = [(b[0] - a[0]) / len, (b[1] - a[1]) / len];
                let n = (len / ROAD_WIDTH_STEP_M).floor() as usize;
                for k in 0..n.max(1) {
                    let t = (k as f64 + 0.5) * len / n.max(1) as f64;
                    let p = [a[0] + d[0] * t, a[1] + d[1] * t];
                    if let (Some(l), Some(r)) = (ray(p, [-d[1], d[0]]), ray(p, [d[1], -d[0]])) {
                        let width = l + r;
                        if (ROAD_WIDTH_RANGE_M.0..=ROAD_WIDTH_RANGE_M.1).contains(&width) {
                            samples.push(width);
                            // Positivo: o meio do vão fica à esquerda do eixo.
                            offsets.push((l - r) / 2.0);
                            sides.push((along0 + t, l, r));
                        }
                    }
                }
            }
        }
        if samples.len() >= ROAD_WIDTH_MIN_SAMPLES {
            samples.sort_by(f64::total_cmp);
            offsets.sort_by(f64::total_cmp);
            let off = offsets[offsets.len() / 2];
            let recentered = (ROAD_RECENTER_RANGE_M.0..=ROAD_RECENTER_RANGE_M.1)
                .contains(&off.abs())
                .then(|| {
                    let shifted: Vec<Value> = lines
                        .iter()
                        .map(|line| {
                            let pts: Vec<[f64; 2]> = line
                                .as_array()
                                .into_iter()
                                .flatten()
                                .filter_map(to_m)
                                .collect();
                            let normal = |a: [f64; 2], b: [f64; 2]| {
                                let len = (b[0] - a[0]).hypot(b[1] - a[1]).max(1e-9);
                                [-(b[1] - a[1]) / len, (b[0] - a[0]) / len]
                            };
                            let n = pts.len();
                            Value::Array(
                                (0..n)
                                    .map(|k| {
                                        // Normal do vértice: média das normais
                                        // dos segmentos vizinhos.
                                        let mut nv = [0.0, 0.0];
                                        if k > 0 {
                                            let m = normal(pts[k - 1], pts[k]);
                                            nv = [nv[0] + m[0], nv[1] + m[1]];
                                        }
                                        if k + 1 < n {
                                            let m = normal(pts[k], pts[k + 1]);
                                            nv = [nv[0] + m[0], nv[1] + m[1]];
                                        }
                                        let len = nv[0].hypot(nv[1]).max(1e-9);
                                        to_ll([
                                            pts[k][0] + nv[0] / len * off,
                                            pts[k][1] + nv[1] / len * off,
                                        ])
                                    })
                                    .collect(),
                            )
                        })
                        .collect();
                    match g.get("type").and_then(Value::as_str) {
                        Some("LineString") => serde_json::json!({
                            "type": "LineString",
                            "coordinates": shifted.into_iter().next().unwrap_or(Value::Null)
                        }),
                        _ => serde_json::json!({"type": "MultiLineString", "coordinates": shifted}),
                    }
                });
            let shift = if recentered.is_some() { off } else { 0.0 };
            let profile = (lines.len() == 1)
                .then(|| road_profile(&sides, along_total, shift))
                .flatten();
            out.insert(
                i,
                RoadFit {
                    width: samples[samples.len() / 2],
                    recentered,
                    profile,
                },
            );
        }
    }
    out
}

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
                // Cobertura sem paredes (abrigo, garagem coberta, área de serviço)
                // e marquise de fachada: laje sobre pilares
                // (`buildings::generate_roof_only_structure`). No OSM do Guará há
                // 37 coberturas; no cadastro, 969 telheiros e 309 marquises.
                "telheiro" | "marquises" => {
                    tags.insert("building".to_string(), "roof".to_string());
                }
                "piscinas" => {
                    tags.insert("leisure".to_string(), "swimming_pool".to_string());
                }
                // Campos e quadras (293 no Guará; 89 no OSM). `cq_tipo` não tem
                // domínio publicado no serviço; o esporte vem de `cq_sport`.
                "campos_quadras" => {
                    tags.insert("leisure".to_string(), "pitch".to_string());
                    if let Some(sport) = properties
                        .get("cq_tipo")
                        .and_then(Value::as_i64)
                        .and_then(cq_sport)
                    {
                        tags.insert("sport".to_string(), sport.to_string());
                    }
                }
                // Cercas e muros: o material (`cm_mat`) decide. No Guará,
                // 28.349 trechos de CONCRETO (`cm_tipo` 4: os muros das
                // casas) e 14.467 de METAL (`cm_tipo` 2: as grades dos
                // blocos), conferidos no Street View (QI 7 e QE 2). Antes
                // tudo virava grade de ferro de 2 blocos (§79).
                "cercas_muros" => {
                    let mat = properties
                        .get("cm_mat")
                        .and_then(Value::as_str)
                        .unwrap_or("");
                    let tipo = properties.get("cm_tipo").and_then(Value::as_i64);
                    match (tipo, mat) {
                        // `cm_tipo` 5 é a cerca que não é grade nem muro (§81):
                        // OUTROS é cerca viva (Street View: sebe de 3 m no Setor
                        // de Mansões IAPI, sebe baixa na QE 2), METAL é alambrado
                        // de arame (lote vago no SOF Sul).
                        (Some(5), "OUTROS") => {
                            tags.insert("barrier".to_string(), "hedge".to_string());
                        }
                        (Some(5), "METAL") => {
                            tags.insert("barrier".to_string(), "fence".to_string());
                            tags.insert("fence_type".to_string(), "chain_link".to_string());
                            tags.insert("height".to_string(), "2.0".to_string());
                        }
                        (_, "CONCRETO" | "ALVENARIA" | "METAL E CONCRETO") => {
                            tags.insert("barrier".to_string(), "wall".to_string());
                            tags.insert("material".to_string(), "plaster".to_string());
                            tags.insert("height".to_string(), "2.0".to_string());
                            tags.insert(GDF_WALL_TAG.to_string(), "sim".to_string());
                        }
                        (_, "MADEIRA") => {
                            tags.insert("barrier".to_string(), "fence".to_string());
                            tags.insert("fence_type".to_string(), "wood".to_string());
                        }
                        (_, "METAL") => {
                            tags.insert("barrier".to_string(), "fence".to_string());
                            tags.insert("fence_type".to_string(), "railing".to_string());
                        }
                        _ => {
                            tags.insert("barrier".to_string(), "fence".to_string());
                        }
                    }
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
        // Ids estáveis: a feição do arquivo leva o id do seu índice nele
        // (offset dedicado para GeoJSON, sem colisão com Shapefile = 1 bi e
        // WFS = 2 bi), e as derivadas (frente de lote, áreas e palmeiras do
        // registro) vêm depois do fim do arquivo, contadas mesmo quando caem
        // fora da caixa. Antes o id era um contador das feições EMITIDAS, e o
        // estilo dos prédios e as árvores de `landuse`, sorteados pelo id,
        // mudavam no bairro inteiro sempre que uma feição a mais entrava (§73).
        let mut next_id = GEOJSON_ID_BASE + feature_array.len() as u64;

        // Envoltórias de lote (`ed_geom_apr = 1`) com projeções de andares
        // completas na camada Pavimento: as projeções viram os prédios (as
        // torres reais) e a envoltória, um fantasma do merge
        // (`REPLACED_ENVELOPE_TAG`). No Guará, a envoltória do Park Sul Living
        // era UM bloco maciço de 12 pavimentos sobre 6,2 ha; as 26 envoltórias
        // aproximadas de ≥ 1.500 m² e ≥ 5 pavimentos somavam 18% do volume
        // construído (área × pavimentos) do bairro.
        let duplicates = duplicate_features(feature_array);
        let plan = plan_projections(feature_array, &duplicates);
        let fronts = plan_front_splits(feature_array, &duplicates);
        let road_widths = measured_road_widths(feature_array, &duplicates);
        let condos = crate::providers::condominios::registry();
        let railings = crate::providers::condominios::railing_colours(condos, feature_array);
        let lojas_no_terreo = crate::providers::condominios::mixed_use_lots(feature_array);
        let paredes_meias = party_walls(feature_array, &duplicates);
        println!(
            "[INFO] Paredes-meias do cadastro: {} edificação(ões)/projeção(ões), {} trecho(s) de empena cega.",
            paredes_meias.len(),
            paredes_meias.values().map(Vec::len).sum::<usize>()
        );
        println!(
            "[INFO] Registro de condomínios: {} condomínio(s), {} fonte(s) documental(is), {} com posições observadas.",
            condos.condominios.len(),
            condos
                .condominios
                .iter()
                .map(|c| c.fontes.len())
                .sum::<usize>(),
            condos
                .condominios
                .iter()
                .filter(|c| c.posicionamento.is_some())
                .count()
        );
        if !road_widths.is_empty() {
            println!(
                "[INFO] Leito medido entre as calçadas do cadastro: {} eixo(s) de arruamento ({} recentrado(s) no vão, {} com largura variável).",
                road_widths.len(),
                road_widths.values().filter(|f| f.recentered.is_some()).count(),
                road_widths.values().filter(|f| f.profile.is_some()).count()
            );
        }
        let (mut envelopes_replaced, mut parts_emitted, mut bases_emitted) =
            (0usize, 0usize, 0usize);

        for (feat_idx, feat) in feature_array.iter().enumerate() {
            if duplicates.contains(&feat_idx) {
                continue;
            }
            let properties = feat.get("properties").unwrap_or(&Value::Null);
            let layer = str_prop(properties, "_gdf_layer");
            // Projeção de andares: só entra como prédio de um lote substituído.
            let part = if layer == Some("pavimento") {
                match plan.part_tags.get(&feat_idx) {
                    Some(&t) => Some(t),
                    None => continue,
                }
            } else {
                None
            };
            let geometry_json = feat.get("geometry");

            if geometry_json.is_none() || geometry_json.unwrap().is_null() {
                continue;
            }

            // Casa com frente de lote (`plan_front_splits`): o prédio é a parte
            // dentro do lote; a faixa da frente sai depois, como cobertura.
            let core_geom;
            let geom_obj = match fronts.get(&feat_idx) {
                Some(f) => {
                    core_geom = serde_json::json!({"type": "Polygon", "coordinates": [f.core]});
                    &core_geom
                }
                // Eixo recentrado entre as calçadas (`measured_road_widths`).
                None => match road_widths
                    .get(&feat_idx)
                    .and_then(|f| f.recentered.as_ref())
                {
                    Some(g) => g,
                    None => geometry_json.unwrap(),
                },
            };

            // 🚨 CORREÇÃO CRÍTICA: Extração pura de valor JSON para str sem tipagem forçada em inferência de closure.
            let geom_type = geom_obj.get("type").and_then(|t| t.as_str()).unwrap_or("");

            let coords = geom_obj.get("coordinates").unwrap_or(&Value::Null);

            let mut tags = Self::translate_attributes(properties);
            if let Some(fit) = road_widths.get(&feat_idx) {
                // Leito medido entre as calçadas do cadastro
                // (`measured_road_widths`): vale mais que o número de faixas.
                let w = fit.width;
                tags.insert("width".to_string(), format!("{w:.1}"));
                tags.insert("gdf:largura_entre_calcadas".to_string(), format!("{w:.1}"));
                if let Some(profile) = &fit.profile {
                    tags.insert(
                        crate::element_processing::highways::ROAD_PROFILE_TAG.to_string(),
                        profile
                            .iter()
                            .map(|(t, l, r)| format!("{t:.3},{l:.2},{r:.2}"))
                            .collect::<Vec<_>>()
                            .join(";"),
                    );
                }
            }
            if let Some((min_level, levels)) = part {
                // A projeção é um pedaço do prédio dono: herda as tags dele
                // (uso, categoria, nome) e a semente de estilo.
                if let Some(&owner) = plan.part_owner.get(&feat_idx) {
                    let owner_props = feature_array[owner]
                        .get("properties")
                        .unwrap_or(&Value::Null);
                    tags = Self::translate_attributes(owner_props);
                    tags.remove("height");
                    tags.remove("min_height");
                    tags.insert(
                        crate::element_processing::buildings::STYLE_SEED_TAG.to_string(),
                        style_seed_for(owner),
                    );
                }
                tags.entry("building".to_string())
                    .or_insert_with(|| "yes".to_string());
                tags.insert("building:levels".to_string(), levels.to_string());
                if min_level > 0 {
                    tags.insert("building:min_level".to_string(), min_level.to_string());
                }
                tags.insert("gdf:geometria".to_string(), "pavimento".to_string());
            } else if plan.replaced_envelopes.contains(&feat_idx) {
                tags.insert(REPLACED_ENVELOPE_TAG.to_string(), "sim".to_string());
            } else if plan.ground_floor_bases.contains(&feat_idx) {
                // Só o térreo; a laje que sobra fora dos andares de cima é
                // terraço (cobertura plana, sem telhado entrando nas projeções).
                tags.insert("building:levels".to_string(), "1".to_string());
                tags.insert("roof:shape".to_string(), "flat".to_string());
                tags.remove("height");
                tags.insert("gdf:geometria".to_string(), "terreo".to_string());
                tags.insert(
                    crate::element_processing::buildings::STYLE_SEED_TAG.to_string(),
                    style_seed_for(feat_idx),
                );
            }
            // Fatos observados do registro curado de condomínios (cor da
            // fachada, lojas, pórtico): `providers::condominios`.
            if let Some(layer) = layer {
                let floors = part.map(|(min_level, levels)| {
                    if min_level == 0 {
                        levels - 1
                    } else {
                        levels - min_level
                    }
                });
                crate::providers::condominios::apply(
                    crate::providers::condominios::registry(),
                    layer,
                    properties,
                    floors,
                    &mut tags,
                );
            }
            // Térreo de lojas do bairro de uso misto (§81), salvo observação
            // contrária no registro.
            if layer == Some("edificacao")
                && int_prop(properties, "ed_num_pav").unwrap_or(0) >= 2
                && str_prop(properties, "ed_ciu").is_some_and(|c| lojas_no_terreo.contains(c))
            {
                tags.entry(crate::providers::condominios::SHOP_GROUND_TAG.to_string())
                    .or_insert_with(|| "sim".to_string());
            }
            if let Some(cor) = railings.get(&feat_idx) {
                tags.insert(
                    crate::providers::condominios::RAILING_COLOUR_TAG.to_string(),
                    cor.to_string(),
                );
            }
            // Paredes-meias, em blocos do mundo (a casa com frente de lote
            // troca de contorno e fica de fora).
            if let (Some(trechos), false) =
                (paredes_meias.get(&feat_idx), fronts.contains_key(&feat_idx))
            {
                let mut fora = true;
                let xz = |(lon, lat): LonLat, fora: &mut bool| {
                    Self::parse_coord(&serde_json::json!([lon, lat]), bbox, &transformer, fora)
                };
                let v: Vec<String> = trechos
                    .iter()
                    .filter_map(|[a, b]| {
                        let (p, q) = (xz(*a, &mut fora)?, xz(*b, &mut fora)?);
                        Some(format!("{},{},{},{}", p.x, p.z, q.x, q.z))
                    })
                    .collect();
                if !v.is_empty() {
                    tags.insert(PARTY_WALL_TAG.to_string(), v.join(";"));
                }
            }
            let is_part = part.is_some();
            let is_base = plan.ground_floor_bases.contains(&feat_idx);
            let is_ghost = tags.contains_key(REPLACED_ENVELOPE_TAG);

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
                GEOJSON_ID_BASE + feat_idx as u64,
                semantic_group,
                tags,
                geometry,
                "GDF_GeoJSON".to_string(),
                self.priority,
            );

            features.push(feature);
            parts_emitted += usize::from(is_part);
            envelopes_replaced += usize::from(is_ghost);
            bases_emitted += usize::from(is_base);
        }

        // Frentes de lote: cobertura sobre pilares + grade no lado da rua.
        let (mut covers_emitted, mut gates_emitted) = (0usize, 0usize);
        let mut fronts_sorted: Vec<(&usize, &FrontSplit)> = fronts.iter().collect();
        fronts_sorted.sort_by_key(|(i, _)| **i);
        for (&owner, f) in fronts_sorted {
            let seed = style_seed_for(owner);
            let shapes = f
                .covers
                .iter()
                .map(|r| (true, r))
                .chain(f.gates.iter().map(|r| (false, r)));
            for (is_cover, pts_ll) in shapes {
                let id = next_id;
                next_id += 1;
                let mut is_completely_outside = true;
                let mut pts: Vec<XZPoint> = pts_ll
                    .iter()
                    .filter_map(|p| {
                        Self::parse_coord(
                            &serde_json::json!(p),
                            bbox,
                            &transformer,
                            &mut is_completely_outside,
                        )
                    })
                    .collect();
                if is_completely_outside || pts.len() < 2 {
                    continue;
                }
                let mut tags: HashMap<String, String> = HashMap::new();
                tags.insert("source".to_string(), "GDF_GeoJSON".to_string());
                let geometry = if is_cover {
                    if pts.first() != pts.last() {
                        let first = pts[0];
                        pts.push(first);
                    }
                    if pts.len() < 4 {
                        continue;
                    }
                    tags.insert("building".to_string(), "roof".to_string());
                    tags.insert("gdf:geometria".to_string(), "frente".to_string());
                    tags.insert(
                        crate::element_processing::buildings::STYLE_SEED_TAG.to_string(),
                        seed.clone(),
                    );
                    covers_emitted += 1;
                    GeometryType::Polygon(pts)
                } else {
                    tags.insert("barrier".to_string(), "fence".to_string());
                    tags.insert("fence_type".to_string(), "railing".to_string());
                    tags.insert("gdf:geometria".to_string(), "portao".to_string());
                    gates_emitted += 1;
                    GeometryType::LineString(pts)
                };
                let group = crate::providers::semantic_group_from_tags(&tags);
                features.push(Feature::new(
                    id,
                    group,
                    tags,
                    geometry,
                    "GDF_GeoJSON".to_string(),
                    self.priority,
                ));
            }
        }
        // Áreas do registro de condomínios sem feição no cadastro (parquinho,
        // pérgola, estacionamento): `providers::condominios::extra_areas`.
        for (ring, tags) in crate::providers::condominios::extra_areas(condos) {
            let id = next_id;
            next_id += 1;
            let mut is_completely_outside = true;
            let pts: Vec<XZPoint> = ring
                .iter()
                .filter_map(|p| {
                    Self::parse_coord(
                        &serde_json::json!(p),
                        bbox,
                        &transformer,
                        &mut is_completely_outside,
                    )
                })
                .collect();
            if is_completely_outside || pts.len() < 4 {
                continue;
            }
            let mut tags = tags;
            tags.insert("source".to_string(), "GDF_GeoJSON".to_string());
            let group = crate::providers::semantic_group_from_tags(&tags);
            features.push(Feature::new(
                id,
                group,
                tags,
                GeometryType::Polygon(pts),
                "GDF_GeoJSON".to_string(),
                self.priority,
            ));
        }
        // Palmeiras da praça dos condomínios do registro
        // (`providers::condominios::praca_palms`).
        // e dos jardins dos condomínios com palmeiras observadas (§80).
        let palmeiras = crate::providers::condominios::praca_palms(condos, feature_array)
            .into_iter()
            .map(|(ll, n)| (ll, n, false))
            .chain(crate::providers::condominios::garden_palms(
                condos,
                feature_array,
            ));
        for (ll, name, dentro_da_grade) in palmeiras {
            let id = next_id;
            next_id += 1;
            let mut is_completely_outside = true;
            if let Some(pt) = Self::parse_coord(
                &serde_json::json!(ll),
                bbox,
                &transformer,
                &mut is_completely_outside,
            ) {
                if is_completely_outside {
                    continue;
                }
                let mut tags: HashMap<String, String> = HashMap::new();
                tags.insert("source".to_string(), "GDF_GeoJSON".to_string());
                tags.insert("natural".to_string(), "tree".to_string());
                tags.insert("species".to_string(), "palmeira".to_string());
                if dentro_da_grade {
                    tags.insert(
                        crate::providers::condominios::INSIDE_RAILING_TAG.to_string(),
                        "sim".to_string(),
                    );
                }
                tags.insert(
                    crate::providers::condominios::CONDO_TAG.to_string(),
                    name.to_string(),
                );
                let group = crate::providers::semantic_group_from_tags(&tags);
                features.push(Feature::new(
                    id,
                    group,
                    tags,
                    GeometryType::Point(pt),
                    "GDF_GeoJSON".to_string(),
                    self.priority,
                ));
            }
        }
        if !fronts.is_empty() {
            println!(
                "[INFO] Frente de lote: {} casa(s) com garagem coberta na frente ({} cobertura(s), {} trecho(s) de portão/grade).",
                fronts.len(),
                covers_emitted,
                gates_emitted
            );
        }

        features.shrink_to_fit();
        if !duplicates.is_empty() {
            println!(
                "[INFO] {} feição(ões) repetida(s) no GeoJSON (mesma camada e objectid) ignorada(s).",
                duplicates.len()
            );
        }
        if parts_emitted > 0 {
            println!(
                "[INFO] Camada Pavimento: {} projeção(ões) de andares; {} envoltória(s) de lote substituída(s); {} edificação(ões) exata(s) reduzida(s) ao térreo.",
                parts_emitted, envelopes_replaced, bases_emitted
            );
        }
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

    /// Paredes-meias (§84): a aresta colada ao prédio de outro lote sai
    /// inteira (com os próprios vértices); a colada ao prédio do MESMO lote
    /// e a afastada 2 m não saem; a aresta colada só em parte sai só no
    /// trecho colado.
    #[test]
    fn party_walls_are_the_edges_touching_another_lot() {
        // ~1 m em graus, perto do Guará.
        let (gx, gy) = (
            1.0 / (111_320.0 * (-15.83f64).to_radians().cos()),
            1.0 / 110_574.0,
        );
        let rect = |x0: f64, y0: f64, x1: f64, y1: f64| {
            let (a, b, c, d) = (
                -47.97 + x0 * gx,
                -47.97 + x1 * gx,
                -15.85 + y0 * gy,
                -15.85 + y1 * gy,
            );
            json!({"type": "Polygon", "coordinates": [[[a, c], [b, c], [b, d], [a, d], [a, c]]]})
        };
        let ed = |ciu: &str, g: Value| json!({"properties": {"_gdf_layer": "edificacao", "ed_ciu": ciu}, "geometry": g});
        let feats = vec![
            ed("A", rect(0.0, 0.0, 10.0, 30.0)),
            ed("B", rect(10.0, 0.0, 20.0, 30.0)), // colado em A (x = 10)
            ed("A", rect(-10.0, 0.0, 0.0, 30.0)), // mesmo lote de A
            ed("C", rect(0.0, 32.0, 10.0, 40.0)), // 2 m acima de A
            ed("D", rect(20.0, 10.0, 30.0, 20.0)), // cola 10 m dos 30 de B
            json!({"properties": {"_gdf_layer": "edificacao"},  // sem CIU, colado em A
                   "geometry": rect(0.0, -5.0, 10.0, 0.0)}),
            ed("E", rect(2.0, 30.0, 8.0, 31.5)), // envoltória aproximada: cola em A e a 0,5 m de C
            ed("F", rect(30.0, 0.0, 80.0, 40.0)), // 2.000 m², colado em B fora de D
        ];
        let mut feats = feats;
        feats[6]["properties"]["ed_geom_apr"] = json!(1);
        let pm = party_walls(&feats, &HashSet::new());
        let m = |(lon, lat): LonLat| (((lon + 47.97) / gx).round(), ((lat + 15.85) / gy).round());
        let trechos = |i: usize| -> Vec<((f64, f64), (f64, f64))> {
            pm.get(&i)
                .map(|v| v.iter().map(|[a, b]| (m(*a), m(*b))).collect())
                .unwrap_or_default()
        };
        // A: só a aresta x = 10 (de (10,0) a (10,30)), inteira.
        assert_eq!(trechos(0), vec![((10.0, 0.0), (10.0, 30.0))]);
        // B: a aresta x = 10 inteira e, na x = 20, só o trecho de D.
        let b = trechos(1);
        assert_eq!(b.len(), 2, "{b:?}");
        assert!(b.contains(&((10.0, 30.0), (10.0, 0.0))), "{b:?}");
        assert!(
            b.iter().any(|&((x0, y0), (x1, y1))| x0 == 20.0
                && x1 == 20.0
                && (9.0..=11.0).contains(&y0.min(y1))
                && (19.0..=21.0).contains(&y0.max(y1))),
            "{b:?}"
        );
        // A do mesmo lote e C a 2 m: nada.
        assert!(trechos(2).is_empty() && trechos(3).is_empty());
        // F (2.000 m²) é envoltória de torre: sem parede-meia, mesmo colado.
        assert!(trechos(7).is_empty());
    }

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

    /// As duas restituições trocam os papéis de `pv_pav` e `pv_proj`.
    #[test]
    fn pavimento_fields_follow_the_restitution_convention() {
        assert_eq!(
            pavimento_layer_floors(1, 10, 1),
            (1, 10),
            "2016: camada, pavimentos"
        );
        assert_eq!(
            pavimento_layer_floors(24, 1, 9),
            (1, 24),
            "2023: pavimentos, camada"
        );
    }

    /// Park Sul: torres de 10 pavimentos na camada 1 e casas de máquinas de 1
    /// pavimento na camada 2 → 12 pavimentos, como o cadastro.
    #[test]
    fn projections_stack_over_the_ground_floor() {
        let (total, plan) = stack_plan(&[(1, 10), (1, 10), (2, 1), (1, 7)]);
        assert_eq!(total, 12);
        assert_eq!(plan, vec![(0, 11), (0, 11), (11, 12), (0, 8)]);
        let (total, plan) = stack_plan(&[(1, 1), (2, 1)]);
        assert_eq!((total, plan), (3, vec![(0, 2), (2, 3)]), "sobrado + 1");
    }

    /// Envoltória sem `ed_ciu` (QI 25: 35245, 8 pavimentos, sobre a quadra
    /// 3058): o CIU vem do lote que contém o centroide, e as projeções do lote
    /// a substituem.
    #[test]
    fn envelope_without_ciu_takes_the_lot_ciu() {
        let ring = |w: f64, s: f64, e: f64, n: f64| json!([[w, s], [e, s], [e, n], [w, n], [w, s]]);
        let poly = |r: Value| json!({"type": "Polygon", "coordinates": [r]});
        let fc = json!({"type": "FeatureCollection", "features": [
            {"type": "Feature", "geometry": poly(ring(-47.9802, -15.8202, -47.9778, -15.8178)),
             "properties": {"_gdf_layer": "lotes", "pu_ciu": "C"}},
            {"type": "Feature", "geometry": poly(ring(-47.9800, -15.8200, -47.9780, -15.8180)),
             "properties": {"_gdf_layer": "edificacao", "ed_geom_apr": 1, "ed_num_pav": 8}},
            {"type": "Feature", "geometry": poly(ring(-47.9798, -15.8198, -47.9795, -15.8195)),
             "properties": {"_gdf_layer": "pavimento", "pv_ciu": "C", "pv_pav": 1, "pv_proj": 7, "pv_fonte": 1}}
        ]});
        let path = std::env::temp_dir().join(format!("gj_semciu_{}.geojson", std::process::id()));
        std::fs::write(&path, fc.to_string()).unwrap();
        let provider = GeoJsonProvider::new(path.clone(), 1.33, 5, None);
        let bbox = LLBBox::new(-15.8210, -47.9810, -15.8150, -47.9750).unwrap();
        let features = provider.fetch_features(&bbox).unwrap();
        let _ = std::fs::remove_file(&path);
        assert!(
            features
                .iter()
                .any(|f| f.attributes.contains_key(REPLACED_ENVELOPE_TAG)),
            "a envoltória sem CIU vira fantasma"
        );
        assert!(features.iter().any(|f| {
            f.attributes.get("gdf:geometria").map(String::as_str) == Some("pavimento")
        }));
    }

    /// Envoltória sem `ed_ciu` cujo centroide cai num lote vizinho (QI 25:
    /// 35251, no lote do Sargento Wolf, com as projeções do lote 0797): vale
    /// o CIU das projeções dentro dela.
    #[test]
    fn envelope_without_ciu_follows_its_projections() {
        let ring = |w: f64, s: f64, e: f64, n: f64| json!([[w, s], [e, s], [e, n], [w, n], [w, s]]);
        let poly = |r: Value| json!({"type": "Polygon", "coordinates": [r]});
        let fc = json!({"type": "FeatureCollection", "features": [
            {"type": "Feature", "geometry": poly(ring(-47.9802, -15.8202, -47.9790, -15.8178)),
             "properties": {"_gdf_layer": "lotes", "pu_ciu": "VIZINHO"}},
            {"type": "Feature", "geometry": poly(ring(-47.9800, -15.8200, -47.9780, -15.8180)),
             "properties": {"_gdf_layer": "edificacao", "ed_geom_apr": 1, "ed_num_pav": 8}},
            {"type": "Feature", "geometry": poly(ring(-47.9786, -15.8198, -47.9783, -15.8195)),
             "properties": {"_gdf_layer": "pavimento", "pv_ciu": "D", "pv_pav": 1, "pv_proj": 7, "pv_fonte": 1}}
        ]});
        let path = std::env::temp_dir().join(format!("gj_semciu2_{}.geojson", std::process::id()));
        std::fs::write(&path, fc.to_string()).unwrap();
        let provider = GeoJsonProvider::new(path.clone(), 1.33, 5, None);
        let bbox = LLBBox::new(-15.8210, -47.9810, -15.8150, -47.9750).unwrap();
        let features = provider.fetch_features(&bbox).unwrap();
        let _ = std::fs::remove_file(&path);
        assert!(features
            .iter()
            .any(|f| f.attributes.contains_key(REPLACED_ENVELOPE_TAG)));
    }

    /// Prime Residence Park Sul: torre de 9 + 1 + 1 ao lado de um embasamento
    /// de 1 com lâmina de 7 e 4 lajes de 1 por cima. O empilhamento global
    /// soma 9 (camada 1) + 7 (camada 2) + …; por coluna, a lâmina fica sobre
    /// o embasamento, e a torre de 9 sobre o chão: 13 pavimentos.
    #[test]
    fn side_by_side_towers_stack_by_column() {
        // Coluna A: 0 (L1, 9), 1 (L2, 1), 2 (L3, 1).
        // Coluna B: 3 (L1, 1), 4 (L2, 7), 5 (L3, 1), 6 (L4, 1), 7 (L5, 1), 8 (L6, 1).
        let lf = [
            (1, 9),
            (2, 1),
            (3, 1),
            (1, 1),
            (2, 7),
            (3, 1),
            (4, 1),
            (5, 1),
            (6, 1),
        ];
        let coluna = |i: usize| i >= 3;
        let (global, _) = stack_plan(&lf);
        assert_eq!(global, 21, "1 + 9 + 7 + 4 × 1");
        let (total, plan) = stack_plan_by_column(&lf, |j, i| coluna(j) == coluna(i));
        assert_eq!(total, 13);
        assert_eq!(
            plan,
            vec![
                (0, 10),
                (10, 11),
                (11, 12),
                (0, 2),
                (2, 9),
                (9, 10),
                (10, 11),
                (11, 12),
                (12, 13)
            ]
        );
    }

    /// Envoltória de lote com projeções completas: as projeções viram os
    /// prédios e a envoltória vira fantasma do merge. Com projeções que não
    /// fecham o número de pavimentos, nada muda.
    #[test]
    fn lot_envelope_is_replaced_by_complete_projections() {
        let ring = |w: f64, s: f64, e: f64, n: f64| json!([[w, s], [e, s], [e, n], [w, n], [w, s]]);
        let poly = |r: Value| json!({"type": "Polygon", "coordinates": [r]});
        let fc = json!({"type": "FeatureCollection", "features": [
            {"type": "Feature", "geometry": poly(ring(-47.9800, -15.8200, -47.9780, -15.8180)),
             "properties": {"_gdf_layer": "edificacao", "ed_geom_apr": 1, "ed_ciu": "A", "ed_num_pav": 12}},
            {"type": "Feature", "geometry": poly(ring(-47.9798, -15.8198, -47.9795, -15.8195)),
             "properties": {"_gdf_layer": "pavimento", "pv_ciu": "A", "pv_pav": 1, "pv_proj": 10, "pv_fonte": 1}},
            {"type": "Feature", "geometry": poly(ring(-47.9790, -15.8190, -47.9787, -15.8187)),
             "properties": {"_gdf_layer": "pavimento", "pv_ciu": "A", "pv_pav": 2, "pv_proj": 1, "pv_fonte": 1}},
            {"type": "Feature", "geometry": poly(ring(-47.9784, -15.8184, -47.9782, -15.8182)),
             "properties": {"_gdf_layer": "edificacao", "ed_geom_apr": 0, "ed_ciu": "A", "ed_num_pav": 3}},
            {"type": "Feature", "geometry": poly(ring(-47.97835, -15.81835, -47.97825, -15.81825)),
             "properties": {"_gdf_layer": "pavimento", "pv_ciu": "A", "pv_pav": 1, "pv_proj": 2, "pv_fonte": 1}},
            {"type": "Feature", "geometry": poly(ring(-47.9770, -15.8200, -47.9760, -15.8190)),
             "properties": {"_gdf_layer": "edificacao", "ed_geom_apr": 1, "ed_ciu": "B", "ed_num_pav": 28}},
            {"type": "Feature", "geometry": poly(ring(-47.9768, -15.8198, -47.9767, -15.8197)),
             "properties": {"_gdf_layer": "pavimento", "pv_ciu": "B", "pv_pav": 1, "pv_proj": 1, "pv_fonte": 9}}
        ]});
        let path = std::env::temp_dir().join(format!("gj_pav_{}.geojson", std::process::id()));
        std::fs::write(&path, fc.to_string()).unwrap();
        let provider = GeoJsonProvider::new(path.clone(), 1.33, 5, None);
        let bbox = LLBBox::new(-15.8210, -47.9810, -15.8150, -47.9750).unwrap();
        let features = provider.fetch_features(&bbox).unwrap();
        let _ = std::fs::remove_file(&path);
        let tag = |f: &Feature, k: &str| f.attributes.get(k).cloned();
        // Id = índice no arquivo: a projeção de B (índice 6) não é emitida,
        // e os ids das demais não dependem disso.
        let mut ids: Vec<u64> = features.iter().map(|f| f.id - GEOJSON_ID_BASE).collect();
        ids.sort_unstable();
        assert_eq!(ids, vec![0, 1, 2, 3, 4, 5]);
        // O CIU é do lote: o prédio exato do lote A continua prédio, e a
        // projeção DELE não entra na conta da envoltória: o prédio exato vira
        // o térreo (1 pavimento, laje plana) e a projeção dele, os andares de
        // cima (do 1º ao 3º).
        assert_eq!(
            features.len(),
            6,
            "envoltória A + 2 projeções de A + térreo exato + 1 projeção dele + envoltória B"
        );
        let base: Vec<_> = features
            .iter()
            .filter(|f| tag(f, "gdf:geometria").as_deref() == Some("terreo"))
            .collect();
        assert_eq!(base.len(), 1);
        assert_eq!(tag(base[0], "building:levels").as_deref(), Some("1"));
        assert_eq!(tag(base[0], "roof:shape").as_deref(), Some("flat"));
        // A projeção do prédio exato tem o mesmo estilo (semente) do térreo.
        let seed = tag(
            base[0],
            crate::element_processing::buildings::STYLE_SEED_TAG,
        );
        assert!(seed.is_some());
        assert!(features.iter().any(|f| {
            tag(f, "gdf:geometria").as_deref() == Some("pavimento")
                && tag(f, "building:min_level").as_deref() == Some("1")
                && tag(f, crate::element_processing::buildings::STYLE_SEED_TAG) == seed
        }));
        let ghosts: Vec<_> = features
            .iter()
            .filter(|f| tag(f, REPLACED_ENVELOPE_TAG).is_some())
            .collect();
        assert_eq!(
            ghosts.len(),
            1,
            "só a envoltória de A (B: 2 de 28 pavimentos)"
        );
        let mut parts: Vec<(Option<String>, Option<String>)> = features
            .iter()
            .filter(|f| tag(f, "gdf:geometria").as_deref() == Some("pavimento"))
            .map(|f| (tag(f, "building:min_level"), tag(f, "building:levels")))
            .collect();
        parts.sort();
        assert_eq!(
            parts,
            vec![
                (None, Some("11".into())),
                (Some("1".into()), Some("3".into())),
                (Some("11".into()), Some("12".into()))
            ]
        );
    }

    /// Casa que passa 2 m da frente do lote (10 × 20 m): a casa fica com a
    /// parte dentro do lote, a faixa vira cobertura e a aresta externa da
    /// faixa, grade. Sobrado de 3+ pavimentos e lote ausente não mudam.
    #[test]
    fn front_strip_becomes_cover_and_gate() {
        // graus por metro perto de −15,83°
        let (mx, my) = (
            1.0 / (111_320.0 * 15.83f64.to_radians().cos()),
            1.0 / 110_574.0,
        );
        let (lon0, lat0) = (-47.98, -15.83);
        let rect = |x0: f64, y0: f64, x1: f64, y1: f64| {
            json!([[
                [lon0 + x0 * mx, lat0 + y0 * my],
                [lon0 + x1 * mx, lat0 + y0 * my],
                [lon0 + x1 * mx, lat0 + y1 * my],
                [lon0 + x0 * mx, lat0 + y1 * my],
                [lon0 + x0 * mx, lat0 + y0 * my]
            ]])
        };
        let feat = |props: Value, coords: Value| {
            json!({"type": "Feature", "properties": props,
            "geometry": {"type": "Polygon", "coordinates": coords}})
        };
        let arr = vec![
            feat(
                json!({"_gdf_layer": "lotes", "pu_ciu": "L"}),
                rect(0.0, 0.0, 10.0, 20.0),
            ),
            feat(
                json!({"_gdf_layer": "edificacao", "ed_ciu": "L", "ed_num_pav": 1}),
                rect(1.0, 8.0, 9.0, 22.0),
            ),
            feat(
                json!({"_gdf_layer": "edificacao", "ed_ciu": "L", "ed_num_pav": 4}),
                rect(1.0, 8.0, 9.0, 22.0),
            ),
            feat(
                json!({"_gdf_layer": "edificacao", "ed_ciu": "X", "ed_num_pav": 1}),
                rect(1.0, 8.0, 9.0, 22.0),
            ),
        ];
        let plan = plan_front_splits(&arr, &HashSet::new());
        assert_eq!(plan.len(), 1, "só a casa térrea do lote L");
        let f = &plan[&1];
        assert_eq!(f.covers.len(), 1);
        let ys: Vec<f64> = f.core.iter().map(|p| (p[1] - lat0) / my).collect();
        assert!(
            ys.iter().all(|&y| y <= 20.0 + 1e-6),
            "casa dentro do lote: {ys:?}"
        );
        // A grade corre na aresta externa (y = 22), não na linha do lote (y = 20).
        assert!(!f.gates.is_empty());
        assert!(f
            .gates
            .iter()
            .flatten()
            .any(|p| ((p[1] - lat0) / my - 22.0).abs() < 1e-3));

        // Casa que passa também da divisa lateral (x = 10) para o lote do
        // vizinho: o filete lateral é desalinhamento e fica na casa; só a
        // frente sobre área pública vira cobertura, sem grade na divisa.
        let arr = vec![
            feat(
                json!({"_gdf_layer": "lotes", "pu_ciu": "L"}),
                rect(0.0, 0.0, 10.0, 20.0),
            ),
            feat(
                json!({"_gdf_layer": "lotes", "pu_ciu": "N"}),
                rect(10.0, 0.0, 20.0, 20.0),
            ),
            feat(
                json!({"_gdf_layer": "edificacao", "ed_ciu": "L", "ed_num_pav": 1}),
                rect(1.0, 8.0, 11.0, 22.0),
            ),
        ];
        let plan = plan_front_splits(&arr, &HashSet::new());
        let f = &plan[&2];
        let core_x: Vec<f64> = f.core.iter().map(|p| (p[0] - lon0) / mx).collect();
        assert!(
            core_x.iter().any(|&x| (x - 11.0).abs() < 1e-3),
            "o filete no lote vizinho fica na casa: {core_x:?}"
        );
        let cover_y: Vec<f64> = f
            .covers
            .iter()
            .flatten()
            .map(|p| (p[1] - lat0) / my)
            .collect();
        assert!(
            cover_y.iter().all(|&y| y >= 20.0 - 1e-6),
            "cobertura só na frente: {cover_y:?}"
        );
        assert!(f
            .gates
            .iter()
            .flatten()
            .all(|p| (p[1] - lat0) / my >= 20.0 - 1e-6));
    }

    /// O espigão `(0,0) → (−3,4; 9,4) → (0,0)` que a diferença booleana deixou
    /// no núcleo da casa 00152I2B0472 (QE 28) sai, e a lasca de 1 cm junto ao
    /// canto também; a área quase não muda.
    #[test]
    fn clean_ring_drops_spikes_and_repeats() {
        let c = |x: f64, y: f64| geo::Coord { x, y };
        let ring = vec![
            c(-0.0, 0.0),
            c(-3.4, 9.4),
            c(0.0, -0.0),
            c(0.1, 0.0),
            c(10.3, 3.5),
            c(9.0, 12.0),
            c(-1.1, 10.2),
            c(1.9, 1.4),
            c(2.1, 0.7),
            c(0.1, 0.0),
            c(-0.0, 0.0),
        ];
        let out = clean_ring(&ring);
        assert_eq!(out.first(), out.last(), "anel fechado");
        assert!(
            out.iter().all(|p| p.x > -1.2),
            "o espigão até x = −3,4 sai: {out:?}"
        );
        let area = |r: &[geo::Coord<f64>]| {
            r.windows(2)
                .map(|w| w[0].x * w[1].y - w[1].x * w[0].y)
                .sum::<f64>()
                .abs()
                / 2.0
        };
        assert!(
            (area(&out) - area(&ring)).abs() < 0.1,
            "{} × {}: {out:?}",
            area(&out),
            area(&ring)
        );
    }

    /// Eixo reto entre duas calçadas: a largura é o vão entre elas; pista
    /// dupla e eixo sem calçada dos dois lados ficam sem largura.
    #[test]
    fn road_width_is_measured_between_sidewalks() {
        let (mx, my) = (
            1.0 / (111_320.0 * 15.83f64.to_radians().cos()),
            1.0 / 110_574.0,
        );
        let (lon0, lat0) = (-47.98, -15.83);
        let pt = |x: f64, y: f64| json!([lon0 + x * mx, lat0 + y * my]);
        let rect = |x0: f64, y0: f64, x1: f64, y1: f64| {
            json!([[pt(x0, y0), pt(x1, y0), pt(x1, y1), pt(x0, y1), pt(x0, y0)]])
        };
        let sidewalk = |y0: f64, y1: f64| {
            json!({"type": "Feature",
                "properties": {"_gdf_layer": "calcadas", "calcada": "Sim"},
                "geometry": {"type": "Polygon", "coordinates": rect(0.0, y0, 100.0, y1)}})
        };
        let axis = |y: f64, pistas: i32| {
            json!({"type": "Feature",
                "properties": {"_gdf_layer": "arruamento", "nrfaixas": 2, "nrpistas": pistas},
                "geometry": {"type": "LineString", "coordinates": [pt(5.0, y), pt(95.0, y)]}})
        };
        // Calçadas de 2 m com leito de 7,3 m entre elas (y = 0..7,3).
        let arr = vec![
            sidewalk(-2.0, 0.0),
            sidewalk(7.3, 9.3),
            axis(3.4, 1),
            axis(3.4, 2),
            axis(60.0, 1),
        ];
        let w = measured_road_widths(&arr, &HashSet::new());
        assert!((w[&2].width - 7.3).abs() < 0.05);
        assert!(!w.contains_key(&3), "pista dupla");
        assert!(!w.contains_key(&4), "sem calçada por perto");
        // O eixo em y = 3,4 está 0,25 m fora do meio (3,65): abaixo do limiar,
        // fica onde está.
        assert!(w[&2].recentered.is_none());
        // Eixo em y = 1,5 (2,15 m fora): vai para o meio do vão.
        let arr = vec![sidewalk(-2.0, 0.0), sidewalk(7.3, 9.3), axis(1.5, 1)];
        let w = measured_road_widths(&arr, &HashSet::new());
        let g = w[&2].recentered.as_ref().expect("recentrado");
        let ys: Vec<f64> = g["coordinates"]
            .as_array()
            .unwrap()
            .iter()
            .map(|c| (c[1].as_f64().unwrap() - lat0) / my)
            .collect();
        assert!(ys.iter().all(|y| (y - 3.65).abs() < 0.05), "{ys:?}");
    }

    /// Perfil do leito: só quando um lado varia ≥ 1 m; suavizado pela mediana
    /// de 3 (um dente isolado some) e com o recentramento descontado.
    #[test]
    fn road_profile_only_when_the_width_varies() {
        let flat: Vec<(f64, f64, f64)> = (0..10).map(|k| (k as f64 * 10.0, 3.5, 3.6)).collect();
        assert!(road_profile(&flat, 100.0, 0.0).is_none(), "largura única");
        // Um dente isolado (boca de transversal) não vira perfil.
        let mut tooth = flat.clone();
        tooth[5].2 = 9.0;
        assert!(road_profile(&tooth, 100.0, 0.0).is_none());
        // Bolsão de 3 amostras à direita no começo.
        let mut bay = flat.clone();
        for s in bay.iter_mut().take(3) {
            s.2 = 8.2;
        }
        let p = road_profile(&bay, 100.0, 0.5).expect("perfil");
        assert_eq!(p.len(), 10);
        assert!((p[0].0 - 0.0).abs() < 1e-9 && (p[9].0 - 0.9).abs() < 1e-9);
        assert!((p[1].2 - 8.7).abs() < 1e-9, "direita + recentramento");
        assert!((p[8].1 - 3.0).abs() < 1e-9, "esquerda − recentramento");
    }

    /// O serviço do GDF devolve algumas feições em dobro: a cópia (mesma
    /// camada e `objectid`) é ignorada; outra camada com o mesmo número, não.
    #[test]
    fn repeated_service_features_are_emitted_once() {
        let ring = json!([
            [-47.9800, -15.8200],
            [-47.9790, -15.8200],
            [-47.9790, -15.8190],
            [-47.9800, -15.8190],
            [-47.9800, -15.8200]
        ]);
        let feat = |layer: &str| {
            json!({"type": "Feature",
            "geometry": {"type": "Polygon", "coordinates": [ring.clone()]},
            "properties": {"_gdf_layer": layer, "objectid": 7, "ed_num_pav": 2}})
        };
        let fc = json!({"type": "FeatureCollection",
            "features": [feat("edificacao"), feat("edificacao"), feat("lotes")]});
        let path = std::env::temp_dir().join(format!("gj_dup_{}.geojson", std::process::id()));
        std::fs::write(&path, fc.to_string()).unwrap();
        let provider = GeoJsonProvider::new(path.clone(), 1.33, 5, None);
        let bbox = LLBBox::new(-15.8210, -47.9810, -15.8150, -47.9750).unwrap();
        let features = provider.fetch_features(&bbox).unwrap();
        let _ = std::fs::remove_file(&path);
        assert_eq!(features.len(), 2, "uma edificação + um lote");
    }

    /// Telheiro e marquise são coberturas sem paredes; quadra leva o esporte
    /// do código inferido; código sem evidência fica sem esporte.
    #[test]
    fn roofs_pools_and_pitches_from_cadastre() {
        let t = |v: Value| GeoJsonProvider::translate_attributes(&v);
        assert_eq!(
            t(json!({"_gdf_layer": "telheiro"}))
                .get("building")
                .map(String::as_str),
            Some("roof")
        );
        assert_eq!(
            t(json!({"_gdf_layer": "marquises"}))
                .get("building")
                .map(String::as_str),
            Some("roof")
        );
        assert_eq!(
            t(json!({"_gdf_layer": "piscinas"}))
                .get("leisure")
                .map(String::as_str),
            Some("swimming_pool")
        );
        let q = t(json!({"_gdf_layer": "campos_quadras", "cq_tipo": 9}));
        assert_eq!(q.get("leisure").map(String::as_str), Some("pitch"));
        assert_eq!(q.get("sport").map(String::as_str), Some("tennis"));
        assert!(!t(json!({"_gdf_layer": "campos_quadras", "cq_tipo": 12})).contains_key("sport"));
        // Cercas e muros pelo material (§79).
        let muro = t(json!({"_gdf_layer": "cercas_muros", "cm_tipo": 4, "cm_mat": "CONCRETO"}));
        assert_eq!(muro.get("barrier").map(String::as_str), Some("wall"));
        assert!(muro.contains_key(GDF_WALL_TAG));
        let grade = t(json!({"_gdf_layer": "cercas_muros", "cm_tipo": 2, "cm_mat": "METAL"}));
        assert_eq!(grade.get("barrier").map(String::as_str), Some("fence"));
        assert_eq!(grade.get("fence_type").map(String::as_str), Some("railing"));
        let madeira = t(json!({"_gdf_layer": "cercas_muros", "cm_tipo": 5, "cm_mat": "MADEIRA"}));
        assert_eq!(madeira.get("fence_type").map(String::as_str), Some("wood"));
        // `cm_tipo` 5 (§81): OUTROS é cerca viva, METAL é alambrado.
        let sebe = t(json!({"_gdf_layer": "cercas_muros", "cm_tipo": 5, "cm_mat": "OUTROS"}));
        assert_eq!(sebe.get("barrier").map(String::as_str), Some("hedge"));
        let arame = t(json!({"_gdf_layer": "cercas_muros", "cm_tipo": 5, "cm_mat": "METAL"}));
        assert_eq!(
            arame.get("fence_type").map(String::as_str),
            Some("chain_link")
        );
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

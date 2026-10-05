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
/// Posição da faixa em relação aos vãos (`vaos` | `cegas`), ver `Torres`.
pub const BAND_MODE_TAG: &str = "pincelism:faixas_em";
/// Cobertura de entrada desenhada como pórtico de concreto (`buildings.rs`).
pub const PORTICO_TAG: &str = "pincelism:portico";
/// Nome do condomínio no registro (proveniência).
pub const CONDO_TAG: &str = "pincelism:condominio";
/// Varandas empilhadas da torre: `guarda_corpo,a_cada` (`buildings.rs`).
pub const BALCONY_TAG: &str = "pincelism:varandas";
/// Pérgola de madeira vazada (`buildings.rs`, estrutura sem paredes).
pub const PERGOLA_TAG: &str = "pincelism:pergola";
/// Térreo aberto sobre pilares (`buildings.rs`).
pub const PILOTIS_TAG: &str = "pincelism:pilotis";
/// Cor da faixa horizontal na laje de cada pavimento (`buildings.rs`).
pub const SLAB_COLOUR_TAG: &str = "pincelism:cor_lajes";
/// Janela: `faixa` (contínua por pavimento) ou isolada (padrão).
pub const WINDOWS_TAG: &str = "pincelism:janelas";
/// Cor do vidro: `azul`, `escuro`, `verde` (ciano), `claro`.
pub const GLASS_TAG: &str = "pincelism:vidro";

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
    /// Como as posições observadas foram obtidas (georreferenciamento).
    #[serde(default)]
    pub posicionamento: Option<String>,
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
    /// Cor observada da grade (gradil) do lote (§79).
    #[serde(default)]
    pub gradil: Option<Gradil>,
    /// Itens do lazer sem feição no cadastro, posicionados por observação.
    #[serde(default)]
    pub lazer: Vec<Lazer>,
    /// Estacionamentos sem feição no cadastro (anéis `[lon, lat]`).
    #[serde(default)]
    pub estacionamentos: Vec<Vec<[f64; 2]>>,
}

/// Item de lazer posicionado por observação: `parquinho`, `quadra`, `deck`,
/// `espelho` ou `pergola` (polígono), ou `pergola` redonda (centro e
/// diâmetro).
#[derive(Debug, Deserialize)]
pub struct Lazer {
    pub tipo: String,
    #[serde(default)]
    pub poligono: Vec<[f64; 2]>,
    #[serde(default)]
    pub centro: Option<[f64; 2]>,
    #[serde(default)]
    pub diametro_m: Option<f64>,
    /// Piso (`rubber`, `sand`…) e a cor dele, para o parquinho.
    #[serde(default)]
    pub piso: Option<String>,
    #[serde(default)]
    pub cor: Option<String>,
    /// Modalidade da `quadra` sem feição no cadastro (`multi`, `tennis`…).
    #[serde(default)]
    pub esporte: Option<String>,
    /// `deck`: número de guarda-sóis e as cores das copas.
    #[serde(default)]
    pub guarda_sois: usize,
    #[serde(default)]
    pub cores: Vec<String>,
}

#[derive(Debug, Deserialize)]
pub struct Quadra {
    pub objectid: i64,
    /// Cor do piso pintado (`red`, `green`, `blue`, `light_blue`, `orange`,
    /// `gray`), ou `saibro` (terra batida).
    pub cor: String,
    /// `parquinho`: a feição do cadastro hoje é um parquinho (a quadra
    /// virou parquinho depois da restituição), com piso emborrachado `cor`.
    #[serde(default)]
    pub uso: Option<String>,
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

/// Anel `[lon, lat]` fechado e as tags de uma área do registro.
pub type ExtraArea = (Vec<[f64; 2]>, HashMap<String, String>);

/// Grade do lote: `branco`, `verde`, `vermelho`, `marrom`, `azul`, `bege`,
/// `preto` ou `cinza` (§79).
#[derive(Debug, Deserialize)]
pub struct Gradil {
    pub cor: String,
}

/// Cor observada da grade (`pincelism:cor_gradil`).
pub const RAILING_COLOUR_TAG: &str = "pincelism:cor_gradil";

/// Distância máxima (m) de uma grade do cadastro ao lote do condomínio. No
/// Guará I o "lote" do bloco é a projeção do prédio, e a grade cerca a área
/// verde em volta: no registro, mediana de 4 m e 90 % a menos de 8,7 m (§79).
const GRADIL_ALCANCE_M: f64 = 12.0;

/// Célula (graus) do índice dos lotes.
const GRADIL_CELULA: f64 = 0.0005;

/// Grades de metal do cadastro (`cercas_muros`, `cm_mat` METAL) de um lote do
/// registro com a cor da grade observada: índice da feição → cor. O cadastro
/// não liga a grade ao lote (não há CIU na camada): a grade é do lote **mais
/// próximo** do ponto médio dela, se ele for do registro, tiver a cor e
/// estiver a até 12 m. A grade de casa fica na divisa do próprio lote
/// (distância ≈ 0) e não pega a cor do condomínio vizinho (§79).
pub fn railing_colours<'a>(registry: &'a Registry, features: &[Value]) -> HashMap<usize, &'a str> {
    let ring_of = |f: &Value| -> Vec<Vec<[f64; 2]>> {
        let Some(g) = f.get("geometry") else {
            return Vec::new();
        };
        let polys: Vec<&Value> = match g.get("type").and_then(Value::as_str) {
            Some("Polygon") => vec![g.get("coordinates").unwrap_or(&Value::Null)],
            Some("MultiPolygon") => g
                .get("coordinates")
                .and_then(Value::as_array)
                .map(|a| a.iter().collect())
                .unwrap_or_default(),
            _ => Vec::new(),
        };
        polys
            .into_iter()
            .filter_map(|p| p.get(0)?.as_array())
            .map(|r| {
                r.iter()
                    .filter_map(|c| Some([c.get(0)?.as_f64()?, c.get(1)?.as_f64()?]))
                    .collect()
            })
            .collect()
    };
    let cor_por_ciu: HashMap<&str, &str> = registry
        .condominios
        .iter()
        .filter_map(|c| Some((c.ciu.as_str(), c.gradil.as_ref()?.cor.as_str())))
        .collect();
    let mut out = HashMap::new();
    if cor_por_ciu.is_empty() {
        return out;
    }
    // Todos os lotes (os de fora do registro também: são eles que seguram a
    // grade das casas), indexados numa grade de células.
    let mut lotes: Vec<(Option<&'a str>, Vec<[f64; 2]>)> = Vec::new();
    let mut grade: HashMap<(i64, i64), Vec<usize>> = HashMap::new();
    let celula = |v: f64| (v / GRADIL_CELULA).floor() as i64;
    for f in features {
        let p = f.get("properties").unwrap_or(&Value::Null);
        if p.get("_gdf_layer").and_then(Value::as_str) != Some("lotes") {
            continue;
        }
        let cor = p
            .get("pu_ciu")
            .and_then(Value::as_str)
            .and_then(|c| cor_por_ciu.get(c).copied());
        for r in ring_of(f) {
            if r.is_empty() {
                continue;
            }
            let k = lotes.len();
            let (mut x0, mut y0, mut x1, mut y1) = (f64::MAX, f64::MAX, f64::MIN, f64::MIN);
            for q in &r {
                x0 = x0.min(q[0]);
                y0 = y0.min(q[1]);
                x1 = x1.max(q[0]);
                y1 = y1.max(q[1]);
            }
            for i in celula(x0) - 1..=celula(x1) + 1 {
                for j in celula(y0) - 1..=celula(y1) + 1 {
                    grade.entry((i, j)).or_default().push(k);
                }
            }
            lotes.push((cor, r));
        }
    }
    for (i, f) in features.iter().enumerate() {
        let p = f.get("properties").unwrap_or(&Value::Null);
        if p.get("_gdf_layer").and_then(Value::as_str) != Some("cercas_muros")
            || p.get("cm_mat").and_then(Value::as_str) != Some("METAL")
        {
            continue;
        }
        let pts: Vec<[f64; 2]> = f
            .get("geometry")
            .and_then(|g| g.get("coordinates"))
            .and_then(Value::as_array)
            .map(|a| {
                a.iter()
                    .filter_map(|c| Some([c.get(0)?.as_f64()?, c.get(1)?.as_f64()?]))
                    .collect()
            })
            .unwrap_or_default();
        if pts.is_empty() {
            continue;
        }
        let n = pts.len() as f64;
        let (x, y) = (
            pts.iter().map(|q| q[0]).sum::<f64>() / n,
            pts.iter().map(|q| q[1]).sum::<f64>() / n,
        );
        let kx = 111_320.0 * y.to_radians().cos();
        let ky = 110_574.0;
        let Some(cands) = grade.get(&(celula(x), celula(y))) else {
            continue;
        };
        let mais_proximo = cands
            .iter()
            .map(|&k| {
                let (cor, r) = &lotes[k];
                let d = if dentro(r, x, y) {
                    0.0
                } else {
                    distancia_m(r, x, y, kx, ky)
                };
                (d, *cor)
            })
            .min_by(|a, b| a.0.total_cmp(&b.0));
        if let Some((d, Some(cor))) = mais_proximo {
            if d <= GRADIL_ALCANCE_M {
                out.insert(i, cor);
            }
        }
    }
    out
}

fn dentro(r: &[[f64; 2]], x: f64, y: f64) -> bool {
    let mut c = false;
    let n = r.len();
    for i in 0..n {
        let (a, b) = (r[i], r[(i + n - 1) % n]);
        if (a[1] > y) != (b[1] > y) && x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0] {
            c = !c;
        }
    }
    c
}

/// Menor distância (m) do ponto ao contorno do anel.
fn distancia_m(r: &[[f64; 2]], x: f64, y: f64, kx: f64, ky: f64) -> f64 {
    let mut best = f64::MAX;
    for w in r.windows(2) {
        let (ax, ay) = ((w[0][0] - x) * kx, (w[0][1] - y) * ky);
        let (bx, by) = ((w[1][0] - x) * kx, (w[1][1] - y) * ky);
        let (dx, dy) = (bx - ax, by - ay);
        let l2 = dx * dx + dy * dy;
        let t = if l2 > 0.0 {
            (-(ax * dx + ay * dy) / l2).clamp(0.0, 1.0)
        } else {
            0.0
        };
        let (px, py) = (ax + t * dx, ay + t * dy);
        best = best.min((px * px + py * py).sqrt());
    }
    best
}

/// Áreas do registro sem feição no cadastro: anel `[lon, lat]` (fechado) e
/// tags — parquinho, pérgola (octógono em volta do centro) e estacionamento.
pub fn extra_areas(registry: &Registry) -> Vec<ExtraArea> {
    let mut out = Vec::new();
    for condo in &registry.condominios {
        let base = |mut t: HashMap<String, String>| {
            t.insert(CONDO_TAG.to_string(), condo.nome.clone());
            t
        };
        let close = |mut r: Vec<[f64; 2]>| {
            if r.first() != r.last() {
                if let Some(&f) = r.first() {
                    r.push(f);
                }
            }
            r
        };
        for item in &condo.lazer {
            match item.tipo.as_str() {
                "parquinho" if item.poligono.len() >= 3 => {
                    let mut t = HashMap::new();
                    t.insert("leisure".to_string(), "playground".to_string());
                    if let Some(p) = &item.piso {
                        t.insert("surface".to_string(), p.clone());
                    }
                    if let Some(c) = &item.cor {
                        t.insert("surface:colour".to_string(), c.clone());
                    }
                    out.push((close(item.poligono.clone()), base(t)));
                }
                // Solário (deque de madeira ou piso de pedra) com guarda-sóis.
                "deck" if item.poligono.len() >= 3 => {
                    let mut t = HashMap::new();
                    t.insert("leisure".to_string(), "sunbathing".to_string());
                    let piso = match item.piso.as_deref() {
                        Some("madeira") => "wood",
                        _ => "stone",
                    };
                    t.insert("surface".to_string(), piso.to_string());
                    if item.guarda_sois > 0 {
                        t.insert(
                            "pincelism:guarda_sois".to_string(),
                            item.guarda_sois.to_string(),
                        );
                        t.insert(
                            "pincelism:cores_guarda_sol".to_string(),
                            item.cores.join(";"),
                        );
                    }
                    out.push((close(item.poligono.clone()), base(t)));
                }
                // Espelho d'água (tag do OSM para lago ornamental).
                "espelho" if item.poligono.len() >= 3 => {
                    let mut t = HashMap::new();
                    t.insert("natural".to_string(), "water".to_string());
                    t.insert("water".to_string(), "reflecting_pool".to_string());
                    out.push((close(item.poligono.clone()), base(t)));
                }
                // Quadra construída depois da restituição do cadastro.
                "quadra" if item.poligono.len() >= 3 => {
                    let mut t = HashMap::new();
                    t.insert("leisure".to_string(), "pitch".to_string());
                    t.insert(
                        "sport".to_string(),
                        item.esporte.clone().unwrap_or_else(|| "multi".to_string()),
                    );
                    t.insert("surface".to_string(), "acrylic".to_string());
                    if let Some(c) = &item.cor {
                        t.insert("surface:colour".to_string(), c.clone());
                    }
                    out.push((close(item.poligono.clone()), base(t)));
                }
                // Pérgola retangular desenhada pelo contorno: vai para o
                // `leisure.rs`, depois dos prédios, e assenta na laje (§77).
                "pergola" if item.poligono.len() >= 3 => {
                    let mut t = HashMap::new();
                    t.insert("leisure".to_string(), "pergola".to_string());
                    out.push((close(item.poligono.clone()), base(t)));
                }
                "pergola" => {
                    let (Some(c), Some(d)) = (item.centro, item.diametro_m) else {
                        continue;
                    };
                    let kx = 111_320.0 * c[1].to_radians().cos();
                    let ky = 110_574.0;
                    let ring: Vec<[f64; 2]> = (0..8)
                        .map(|k| {
                            let a = std::f64::consts::TAU * (k as f64 + 0.5) / 8.0;
                            [c[0] + d / 2.0 * a.cos() / kx, c[1] + d / 2.0 * a.sin() / ky]
                        })
                        .collect();
                    let mut t = HashMap::new();
                    t.insert("building".to_string(), "roof".to_string());
                    t.insert(PERGOLA_TAG.to_string(), "sim".to_string());
                    t.insert("height".to_string(), "2.7".to_string());
                    out.push((close(ring), base(t)));
                }
                _ => {}
            }
        }
        for ring in &condo.estacionamentos {
            if ring.len() < 3 {
                continue;
            }
            let mut t = HashMap::new();
            t.insert("amenity".to_string(), "parking".to_string());
            t.insert("access".to_string(), "private".to_string());
            out.push((close(ring.clone()), base(t)));
        }
    }
    out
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
    /// O que a faixa é na fachada, quando observado (§78): `vaos` (coluna
    /// colorida com as janelas dentro, varandas recuadas — Guará Master) ou
    /// `cegas` (pano colorido cego entre as baias de janela — Riachuelo).
    /// Sem observação, a faixa é periódica (§70).
    #[serde(default)]
    pub faixas_em: Option<String>,
    /// Varandas empilhadas, se houver.
    #[serde(default)]
    pub varandas: Option<Varandas>,
    /// Cor da faixa horizontal na laje de cada pavimento.
    #[serde(default)]
    pub cor_lajes: Option<String>,
    /// `faixa` para janela contínua por pavimento.
    #[serde(default)]
    pub janelas: Option<String>,
    /// Cor do vidro (`azul`, `escuro`, `verde`, `claro`).
    #[serde(default)]
    pub vidro: Option<String>,
    /// Térreo aberto sobre pilares.
    #[serde(default)]
    pub pilotis: bool,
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
        "piscinas" => props.get("pi_ciu"),
        "campos_quadras" => props.get("cq_ciu"),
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
        // Piscina e quadra do lote: só a marca do condomínio (o lazer vai para
        // a laje do embasamento, `leisure.rs`), sem as cores da fachada.
        if layer == "piscinas" {
            if in_lot {
                tags.insert(CONDO_TAG.to_string(), condo.nome.clone());
            }
            continue;
        }
        if layer == "campos_quadras" {
            if in_lot {
                tags.insert(CONDO_TAG.to_string(), condo.nome.clone());
            }
            if let Some(q) = condo.quadras.iter().find(|q| Some(q.objectid) == oid) {
                if q.uso.as_deref() == Some("parquinho") {
                    tags.insert("leisure".to_string(), "playground".to_string());
                    tags.remove("sport");
                    tags.insert("surface".to_string(), "rubber".to_string());
                    tags.insert("surface:colour".to_string(), q.cor.clone());
                } else if q.cor == "saibro" {
                    tags.insert("surface".to_string(), "clay".to_string());
                } else {
                    tags.insert("surface".to_string(), "acrylic".to_string());
                    tags.insert("surface:colour".to_string(), q.cor.clone());
                }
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
            for (key, value) in [
                (SLAB_COLOUR_TAG, &t.cor_lajes),
                (WINDOWS_TAG, &t.janelas),
                (GLASS_TAG, &t.vidro),
            ] {
                if let Some(v) = value {
                    tags.insert(key.to_string(), v.clone());
                }
            }
            // O pilotis é do térreo: a edificação (exata ou só o térreo,
            // quando há projeções de andares em cima).
            if t.pilotis && layer == "edificacao" {
                tags.insert(PILOTIS_TAG.to_string(), "sim".to_string());
            }
            // Pavimentos acima do térreo: da projeção, ou do cadastro da
            // edificação.
            let floors = floors.or_else(|| {
                (layer == "edificacao")
                    .then(|| props.get("ed_num_pav").and_then(Value::as_i64))
                    .flatten()
                    .map(|n| n as i32 - 1)
            });
            if floors.is_some_and(|f| f >= t.min_pavimentos) {
                if let Some(band) = &t.cor_faixas {
                    tags.insert(BAND_COLOUR_TAG.to_string(), band.clone());
                    if let Some(em) = &t.faixas_em {
                        tags.insert(BAND_MODE_TAG.to_string(), em.clone());
                    }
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

    /// Toda cor de quadra do registro é uma das que `leisure.rs` desenha
    /// (piso acrílico): um erro de digitação viraria o verde padrão calado.
    #[test]
    fn registry_court_colours_are_known() {
        const CORES: [&str; 7] = [
            "red",
            "blue",
            "light_blue",
            "orange",
            "gray",
            "green",
            "saibro",
        ];
        let mut n = 0;
        for c in &registry().condominios {
            for q in &c.quadras {
                assert!(CORES.contains(&q.cor.as_str()), "{}: {}", c.nome, q.cor);
                n += 1;
            }
        }
        assert!(n >= 36, "quadras com cor: {n}");
        // Itens de lazer: cor de quadra conhecida, piso de parquinho conhecido.
        const PISOS: [&str; 7] = ["gray", "green", "blue", "red", "teal", "multicor", "grey"];
        for c in &registry().condominios {
            for it in &c.lazer {
                match it.tipo.as_str() {
                    "quadra" => assert!(
                        CORES.contains(&it.cor.as_deref().unwrap_or("")),
                        "{}: quadra {:?}",
                        c.nome,
                        it.cor
                    ),
                    "deck" => assert!(
                        it.cores.iter().all(|k| {
                            ["orange", "red", "white", "blue", "green", "yellow"]
                                .contains(&k.as_str())
                        }),
                        "{}: guarda-sóis {:?}",
                        c.nome,
                        it.cores
                    ),
                    "parquinho" => assert!(
                        it.cor.as_deref().is_none_or(|k| PISOS.contains(&k)),
                        "{}: parquinho {:?}",
                        c.nome,
                        it.cor
                    ),
                    _ => {}
                }
            }
        }
    }

    /// Toda cor de grade do registro é uma das que `barriers.rs` desenha, e a
    /// grade de metal na divisa do lote recebe a cor; a de outro lote não.
    #[test]
    fn railing_colours_reach_the_lot_fences() {
        const CORES: [&str; 8] = [
            "branco", "verde", "vermelho", "marrom", "azul", "bege", "preto", "cinza",
        ];
        for c in &registry().condominios {
            if let Some(g) = &c.gradil {
                assert!(CORES.contains(&g.cor.as_str()), "{}: {}", c.nome, g.cor);
            }
        }
        let r =
            parse(r#"{"condominios": [{"nome": "G", "ciu": "L1", "gradil": {"cor": "branco"}}]}"#)
                .unwrap();
        let lote = json!({"type": "Feature", "properties": {"_gdf_layer": "lotes", "pu_ciu": "L1"},
            "geometry": {"type": "Polygon", "coordinates": [[[-47.98, -15.83], [-47.979, -15.83],
                [-47.979, -15.829], [-47.98, -15.829], [-47.98, -15.83]]]}});
        let cerca = |mat: &str, lat: f64| {
            json!({"type": "Feature",
            "properties": {"_gdf_layer": "cercas_muros", "cm_mat": mat},
            "geometry": {"type": "LineString", "coordinates": [[-47.9798, lat], [-47.9792, lat]]}})
        };
        // Casa ao sul, a ~11 m do lote (lote fora do registro).
        let casa = json!({"type": "Feature", "properties": {"_gdf_layer": "lotes", "pu_ciu": "CASA"},
            "geometry": {"type": "Polygon", "coordinates": [[[-47.98, -15.8301], [-47.979, -15.8301],
                [-47.979, -15.8302], [-47.98, -15.8302], [-47.98, -15.8301]]]}});
        // A 4 m para fora do lote (área verde do bloco), dentro, muro de
        // concreto, na divisa da casa, longe de tudo.
        let feats = vec![
            lote,
            casa,
            cerca("METAL", -15.830_036),
            cerca("METAL", -15.8295),
            cerca("CONCRETO", -15.8295),
            cerca("METAL", -15.830_15),
            cerca("METAL", -15.8335),
        ];
        let m = railing_colours(&r, &feats);
        assert_eq!(m.get(&2), Some(&"branco"), "grade da área verde do bloco");
        assert_eq!(m.get(&3), Some(&"branco"));
        assert!(!m.contains_key(&4), "muro não é grade");
        assert!(!m.contains_key(&5), "grade da casa vizinha");
        assert!(!m.contains_key(&6), "longe");
    }

    /// Nenhuma cor de fachada do registro cai numa chave técnica de chão (o
    /// marrom-escuro de sacada do Resid. Monalisa saía em bloco de grama), e
    /// toda cor declarada é legível.
    #[test]
    fn registry_colours_never_map_to_ground_blocks() {
        use crate::block_definitions::{get_building_wall_block_for_color, GRASS_BLOCK};
        use crate::colors::color_text_to_rgb_tuple;
        for c in &registry().condominios {
            let Some(t) = &c.torres else { continue };
            for cor in std::iter::once(&t.cor)
                .chain(t.cor_faixas.iter())
                .chain(t.cor_lajes.iter())
            {
                let rgb = color_text_to_rgb_tuple(cor)
                    .unwrap_or_else(|| panic!("{}: cor ilegível {cor}", c.nome));
                assert_ne!(
                    get_building_wall_block_for_color(rgb),
                    GRASS_BLOCK,
                    "{}: {cor}",
                    c.nome
                );
            }
        }
    }

    /// A cor declarada vira sempre o mesmo bloco (antes, sorteio não
    /// determinístico entre as opções da entrada).
    #[test]
    fn declared_colours_map_to_one_block() {
        use crate::block_definitions::{
            get_building_wall_block_for_color, BRICK, BROWN_TERRACOTTA, GRAY_CONCRETE,
            LIGHT_BLUE_CONCRETE, LIGHT_BLUE_TERRACOTTA, LIGHT_GRAY_CONCRETE, LIGHT_GRAY_TERRACOTTA,
            ORANGE_TERRACOTTA, POLISHED_DIORITE, PRISMARINE, RED_TERRACOTTA, SANDSTONE,
            SMOOTH_SANDSTONE, SMOOTH_STONE, TERRACOTTA, WHITE_CONCRETE, WHITE_TERRACOTTA,
        };
        use crate::colors::color_text_to_rgb_tuple;
        let block =
            |c: &str| get_building_wall_block_for_color(color_text_to_rgb_tuple(c).unwrap());
        for _ in 0..20 {
            assert_eq!(block("#dccab2"), SMOOTH_SANDSTONE, "bege das torres");
            assert_eq!(block("#8c4b3b"), RED_TERRACOTTA, "faixas de terracota");
            assert_eq!(block("#7a9e86"), PRISMARINE, "pastilha verde");
            assert_eq!(block("#9e8682"), LIGHT_GRAY_TERRACOTTA, "malva");
            assert_eq!(block("#cdbfa6"), SANDSTONE, "cerâmica bege");
            assert_eq!(block("#f0f0ec"), WHITE_CONCRETE, "branco");
            assert_eq!(block("#5a3b2e"), BROWN_TERRACOTTA, "marrom-chocolate");
            assert_eq!(block("#e8dcc4"), SMOOTH_SANDSTONE, "creme");
            // Cinzas: a 1ª opção da entrada era a terracota cinza, marrom-escura.
            assert_eq!(block("#8e9294"), LIGHT_GRAY_CONCRETE, "cinza-médio");
            assert_eq!(block("#a9abaa"), SMOOTH_STONE, "cinza");
            assert_eq!(block("#d6d6d2"), POLISHED_DIORITE, "cinza-claro");
            assert_eq!(block("#3b6fb6"), LIGHT_BLUE_CONCRETE, "pastilha azul");
            assert_eq!(block("#93ad92"), PRISMARINE, "verde-sálvia");
            assert_eq!(block("#e3dccb"), SMOOTH_SANDSTONE, "pastilha creme");
            assert_eq!(block("#b0603f"), BRICK, "tijolinho");
            assert_eq!(block("#a4473a"), ORANGE_TERRACOTTA, "tijolinho vermelho");
            assert_eq!(block("#9a5a42"), BRICK, "tijolo aparente");
            assert_eq!(
                block("#9f7663"),
                LIGHT_GRAY_TERRACOTTA,
                "salmão-amarronzado"
            );
            assert_eq!(block("#e0dfd8"), WHITE_CONCRETE, "off-white neutro");
            assert_eq!(block("#d9cdb6"), SMOOTH_SANDSTONE, "bege médio");
            assert_eq!(block("#9b9fa4"), SMOOTH_STONE, "cinza-médio de pastilha");
            assert_eq!(block("#6b5aa6"), LIGHT_BLUE_TERRACOTTA, "roxo-lilás");
            assert_eq!(block("#c97b6b"), TERRACOTTA, "salmão forte");
            assert_eq!(block("#dc9a8c"), WHITE_TERRACOTTA, "rosa");
            assert_eq!(
                block("#5b4b42"),
                BROWN_TERRACOTTA,
                "marrom-escuro de sacada"
            );
            assert_eq!(block("#4b4d51"), GRAY_CONCRETE, "cinza-escuro");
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

    /// Parquinho, pérgola e estacionamento do registro viram áreas fechadas.
    #[test]
    fn leisure_items_become_closed_areas() {
        let r = parse(
            r#"{"condominios": [{"nome": "C", "ciu": "X1",
              "lazer": [
                {"tipo": "parquinho", "poligono": [[0,0],[1,0],[1,1],[0,1]], "piso": "rubber", "cor": "gray"},
                {"tipo": "pergola", "centro": [-47.98, -15.83], "diametro_m": 6.0},
                {"tipo": "pergola", "poligono": [[0,0],[1,0],[1,1],[0,1]]},
                {"tipo": "espelho", "poligono": [[0,0],[3,0],[3,1],[0,1]]},
                {"tipo": "deck", "poligono": [[0,0],[2,0],[2,2],[0,2]], "piso": "madeira",
                 "guarda_sois": 2, "cores": ["orange", "white"]}],
              "estacionamentos": [[[0,0],[2,0],[2,2]]]}]}"#,
        )
        .unwrap();
        let areas = extra_areas(&r);
        assert_eq!(areas.len(), 6);
        // Pérgola desenhada pelo contorno vai para o lazer (assenta na laje).
        assert_eq!(areas[2].1["leisure"], "pergola");
        assert_eq!(areas[3].1["water"], "reflecting_pool");
        assert_eq!(areas[4].1["leisure"], "sunbathing");
        assert_eq!(areas[4].1["surface"], "wood");
        assert_eq!(areas[4].1["pincelism:cores_guarda_sol"], "orange;white");
        for (ring, _) in &areas {
            assert_eq!(ring.first(), ring.last(), "anel fechado");
        }
        assert_eq!(areas[0].1["leisure"], "playground");
        assert_eq!(areas[0].1["surface:colour"], "gray");
        assert_eq!(areas[1].1[PERGOLA_TAG], "sim");
        assert_eq!(areas[1].0.len(), 9, "octógono");
        assert_eq!(areas[5].1["amenity"], "parking");
    }

    /// Bloco do Guará I: pilotis só na edificação (o térreo), pavimentos do
    /// cadastro (`ed_num_pav`), faixa da laje, janela em faixa e vidro.
    #[test]
    fn block_features_reach_the_ground_floor_and_the_facade() {
        let r = parse(
            r##"{"condominios": [{"nome": "B", "ciu": "L1",
              "torres": {"min_pavimentos": 2, "cor": "#f0f0ec", "cor_faixas": "#7a9e86",
                         "cor_lajes": "#7a9e86", "janelas": "faixa", "vidro": "escuro",
                         "pilotis": true}}]}"##,
        )
        .unwrap();
        let mut t = HashMap::new();
        apply(
            &r,
            "edificacao",
            &json!({"ed_ciu": "L1", "ed_num_pav": 4}),
            None,
            &mut t,
        );
        assert_eq!(t[PILOTIS_TAG], "sim");
        assert_eq!(t[SLAB_COLOUR_TAG], "#7a9e86");
        assert_eq!(t[WINDOWS_TAG], "faixa");
        assert_eq!(t[GLASS_TAG], "escuro");
        assert_eq!(
            t[BAND_COLOUR_TAG], "#7a9e86",
            "4 pavimentos: 3 acima do térreo"
        );
        let mut p = HashMap::new();
        apply(&r, "pavimento", &json!({"pv_ciu": "L1"}), Some(3), &mut p);
        assert!(!p.contains_key(PILOTIS_TAG), "pilotis é do térreo");
        assert_eq!(p[WINDOWS_TAG], "faixa");
    }

    #[test]
    fn towers_shops_and_portico_get_their_tags() {
        let r = parse(
            r##"{"condominios": [{"nome": "C", "ciu": "X1", "fontes": ["f"],
              "torres": {"min_pavimentos": 10, "cor": "#dccab2", "cor_faixas": "#8c4b3b", "faixas_em": "cegas",
                         "varandas": {"guarda_corpo": "vidro", "a_cada": 2}},
              "lojas": [7], "portaria": {"telheiro": [9], "altura_m": 7.0},
              "cerca_viva": [11], "quadras": [{"objectid": 13, "cor": "red"},
                {"objectid": 14, "cor": "gray", "uso": "parquinho"},
                {"objectid": 15, "cor": "saibro"}]}]}"##,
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
        assert_eq!(tower[BAND_MODE_TAG], "cegas");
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
        // Piscina e quadra do lote: marca do condomínio, sem cor de fachada.
        let pool = run("piscinas", json!({"pi_ciu": "X1", "objectid": 40}), None);
        assert!(pool.contains_key(CONDO_TAG));
        assert!(!pool.contains_key("building:colour"));
        let lot_court = run(
            "campos_quadras",
            json!({"cq_ciu": "X1", "objectid": 41}),
            None,
        );
        assert!(lot_court.contains_key(CONDO_TAG));
        // Quadra que virou parquinho; quadra de saibro.
        let mut t = HashMap::new();
        t.insert("leisure".to_string(), "pitch".to_string());
        t.insert("sport".to_string(), "soccer".to_string());
        apply(&r, "campos_quadras", &json!({"objectid": 14}), None, &mut t);
        assert_eq!(t["leisure"], "playground");
        assert!(!t.contains_key("sport"));
        assert_eq!(t["surface"], "rubber");
        assert_eq!(t["surface:colour"], "gray");
        let clay = run("campos_quadras", json!({"objectid": 15}), None);
        assert_eq!(clay["surface"], "clay");
        let far_pool = run("piscinas", json!({"pi_ciu": "Y", "objectid": 42}), None);
        assert!(!far_pool.contains_key(CONDO_TAG));
    }
}

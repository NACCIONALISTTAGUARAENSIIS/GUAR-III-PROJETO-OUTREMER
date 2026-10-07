//! Andar-tipo dos prédios de apartamentos do registro de condomínios —
//! `docs/QUALIDADE_GERACAO.md` §71 (blocos baixos) e §72 (torres).
//!
//! O layout residencial genérico tratava o andar inteiro do prédio como UM
//! apartamento e punha núcleo de elevador em todo prédio com mais de dois
//! pavimentos. As fontes dizem outra coisa.
//!
//! **Blocos baixos do Guará I** (térreo + 3; §71):
//! - **sem elevador**: anúncios da QI 7 Bl H, da QI 5 Bl H e da QI 7 dizem
//!   "não possui elevador"/"sem elevador"; nenhum dos 53 anúncios das QIs
//!   coletados diz que há;
//! - **3 andares de apartamentos** sobre o térreo ("Total de andares" = 3; o
//!   cadastro do GDF dá 4 pavimentos, `ed_num_pav`);
//! - **4 apartamentos por andar em cada escada** ("Unidades no andar" = 4 em
//!   13 dos 17 anúncios que preenchem o campo);
//! - **unidades de 2 e 3 quartos com 43–72 m² de área útil** (mediana ≈ 56),
//!   com sala, cozinha, área de serviço, banheiro social e, nas mais antigas
//!   de 3 quartos, dependência (DCE);
//! - **blocos de 13–16 m de profundidade** e comprimentos-tipo de 31, 40 e
//!   70 m (cadastro, `edificacao`).
//!
//! **Torres do Guará II** (8 a 17 pavimentos; §72): elevador em todas as
//! quadras com anúncio (QIs 23, 25, 27, 29, 31, 33, QE 38); "2 elevadores
//! (capacidade: 8 pessoas / 630 kg)" num prédio de 13 pavimentos da QE 38;
//! até 8 unidades por andar; 48–104 m² úteis (3 quartos: 59–98). O contorno
//! real das torres vem da camada "Pavimento" do cadastro.
//!
//! O andar é desenhado no referencial do próprio prédio (`OrientedFrame`, eixo
//! `u` no comprimento, `v` na profundidade), porque os prédios são girados em
//! relação à grade do mundo.

use crate::block_definitions::*;
use crate::deterministic_rng::coord_rng;
use crate::element_processing::oriented_frame::OrientedFrame;
use crate::osm_parser::ProcessedWay;
use crate::world_editor::WorldEditor;
use rand::Rng;

/// Blocos por metro na horizontal (escala do motor).
const H: f64 = 1.33;
/// Espessura de uma parede (um bloco), em metros.
const ESP: f64 = 1.0 / H;

/// Comprimento de bloco servido por uma escada: 2 apartamentos de ~8,5 m de
/// frente (≈ 60 m² brutos, ≈ 52 m² úteis em 14 m de profundidade) mais a caixa
/// de escada.
pub const MODULO_PRUMADA_M: f64 = 19.8;
/// Largura da caixa de escada (um lance de subida e o retorno lado a lado).
pub const CAIXA_ESCADA_M: f64 = 2.8;
/// Profundidade da faixa da fachada (sala e quartos).
pub const FAIXA_FACHADA_M: f64 = 3.2;
/// Largura da circulação interna (sala → quartos e banheiro).
pub const CIRCULACAO_M: f64 = 1.0;
/// Largura da cozinha, do banheiro social e da área de serviço.
pub const COZINHA_M: f64 = 2.6;
pub const BANHEIRO_M: f64 = 1.6;
pub const SERVICO_M: f64 = 1.4;
/// Unidades por andar em cada escada ou núcleo (conferidas pelos testes e
/// pelas tabelas dos §71–§72).
#[allow(dead_code)]
pub const UNIDADES_POR_PRUMADA: usize = 4;

/// Núcleo de torre: escada (1,6 m de lance), hall e dois poços de elevador de
/// 630 kg (cabine de 1,10 × 1,40 m, poço de ~2,0 × 1,9 m), um atrás do outro
/// ao longo da profundidade; paredes de um bloco.
pub const NUCLEO_U_M: f64 = 6.8;
pub const NUCLEO_V_M: f64 = 4.6;
/// Área bruta-alvo de um apartamento de torre (≈ 80 m² úteis: mediana dos
/// anúncios das QIs 23–33 e da QE 38).
pub const AREA_BRUTA_TORRE_M2: f64 = 92.0;

// ---------------------------------------------------------------------------
// O que ocupa cada posição do andar
// ---------------------------------------------------------------------------

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Celula {
    /// Piso livre (cômodo, circulação, patamar, hall).
    Livre,
    Parede,
    Porta,
    /// Degrau `n` (0..=3) do lance de subida.
    Degrau(i32),
    /// Poço de elevador: vazio em toda a altura do prédio.
    Poco,
    /// Porta de elevador no hall.
    PortaElevador,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Comodo {
    Sala,
    Quarto(usize),
    Cozinha,
    Banheiro,
    Servico,
    Dependencia,
    Circulacao,
}

/// Um apartamento, no referencial dele: `a` ao longo do prédio a partir da
/// escada/núcleo (0 → `frente`), `b` do eixo da fileira até a fachada
/// (0 → `meia_prof`).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Unidade {
    pub frente: f64,
    pub meia_prof: f64,
    /// Corredor de entrada junto ao núcleo (torres: a porta abre no fundo do
    /// apartamento, longe da sala); 0 nos blocos, onde a porta abre na sala.
    pub corredor: f64,
}

impl Unidade {
    pub fn sala(&self) -> f64 {
        (self.frente * 0.42).max(3.0)
    }

    /// 3 quartos quando sobra frente para três de pelo menos 2,4 m além da
    /// sala; senão 2.
    pub fn quartos(&self) -> usize {
        if (self.frente - self.sala()) / 3.0 >= 2.4 {
            3
        } else {
            2
        }
    }

    fn divisa(&self) -> f64 {
        self.meia_prof - FAIXA_FACHADA_M
    }

    /// Limites dos cômodos de serviço, a partir de `a`, atrás da circulação:
    /// cozinha, banheiro, serviço e — quando sobram 2,2 m — dependência.
    fn limites(&self) -> [f64; 4] {
        let x0 = if self.corredor > 0.0 {
            self.corredor + ESP
        } else {
            0.0
        };
        let tem_dce = self.frente - (x0 + COZINHA_M + BANHEIRO_M + SERVICO_M) >= 2.2;
        let fim_servico = if tem_dce {
            x0 + COZINHA_M + BANHEIRO_M + SERVICO_M
        } else {
            self.frente + 1.0
        };
        [x0, x0 + COZINHA_M, x0 + COZINHA_M + BANHEIRO_M, fim_servico]
    }

    /// Classifica uma posição (`a`, `b` ≥ 0) dentro do apartamento.
    pub fn celula(&self, a: f64, b: f64) -> (Celula, Option<Comodo>) {
        let frente = self.frente;
        let divisa = self.divisa();
        let sala = self.sala();
        let q = self.quartos();
        let larg_q = (frente - sala) / q as f64;

        // Faixa da fachada: sala junto à escada/núcleo, depois os quartos.
        if b >= divisa {
            if b < divisa + ESP {
                // Parede entre a faixa da fachada e a faixa interna: vão da
                // sala e uma porta por quarto.
                if a < sala - 0.2 {
                    return (Celula::Livre, Some(Comodo::Sala));
                }
                let i = ((a - sala) / larg_q).floor().clamp(0.0, q as f64 - 1.0);
                let centro = sala + (i + 0.5) * larg_q;
                if (a - centro).abs() < 0.45 {
                    return (Celula::Porta, Some(Comodo::Quarto(i as usize)));
                }
                return (Celula::Parede, None);
            }
            if a < sala {
                return (Celula::Livre, Some(Comodo::Sala));
            }
            let rel = (a - sala) / larg_q;
            let i = rel.floor().clamp(0.0, q as f64 - 1.0);
            if (rel - rel.round()).abs() * larg_q < ESP / 2.0 {
                return (Celula::Parede, None);
            }
            return (Celula::Livre, Some(Comodo::Quarto(i as usize)));
        }

        // Faixa interna: circulação ao longo de toda a divisa.
        if b >= divisa - CIRCULACAO_M {
            return (Celula::Livre, Some(Comodo::Circulacao));
        }
        // Corredor de entrada (torres): da porta, junto ao núcleo, até a
        // circulação.
        if self.corredor > 0.0 {
            if a < self.corredor {
                return (Celula::Livre, Some(Comodo::Circulacao));
            }
            if a < self.corredor + ESP {
                return (Celula::Parede, None);
            }
        }
        let lim = self.limites();
        if b >= divisa - CIRCULACAO_M - ESP {
            // Parede da circulação, com uma porta por cômodo.
            let mut ini = lim[0];
            for fim in [lim[1], lim[2], lim[3], frente] {
                if ini >= frente {
                    break;
                }
                let fim = fim.min(frente);
                if (a - (ini + fim) / 2.0).abs() < 0.45 {
                    return (Celula::Porta, None);
                }
                ini = fim;
            }
            return (Celula::Parede, None);
        }
        for limite in &lim[1..] {
            if (a - limite).abs() < ESP / 2.0 {
                return (Celula::Parede, None);
            }
        }
        let comodo = if a < lim[1] {
            Comodo::Cozinha
        } else if a < lim[2] {
            Comodo::Banheiro
        } else if a < lim[3] {
            Comodo::Servico
        } else {
            Comodo::Dependencia
        };
        (Celula::Livre, Some(comodo))
    }
}

// ---------------------------------------------------------------------------
// Bloco baixo (§71): escadas sem elevador
// ---------------------------------------------------------------------------

/// Planta do andar-tipo de um bloco baixo.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Planta {
    pub comprimento_m: f64,
    pub profundidade_m: f64,
    pub prumadas: usize,
    /// Frente de cada apartamento (ao longo do bloco).
    pub frente_unidade_m: f64,
}

impl Planta {
    /// `None` quando a pegada não é de bloco linear de apartamentos (muito
    /// raso, muito fundo ou curto demais para uma escada com dois
    /// apartamentos de cada lado).
    pub fn de(comprimento_m: f64, profundidade_m: f64) -> Option<Planta> {
        if !(9.0..=18.0).contains(&profundidade_m) || comprimento_m < 16.0 {
            return None;
        }
        let prumadas = ((comprimento_m / MODULO_PRUMADA_M).round() as usize).max(1);
        let modulo = comprimento_m / prumadas as f64;
        let frente = (modulo - CAIXA_ESCADA_M) / 2.0;
        if frente < 5.5 {
            return None;
        }
        Some(Planta {
            comprimento_m,
            profundidade_m,
            prumadas,
            frente_unidade_m: frente,
        })
    }

    pub fn unidade(&self) -> Unidade {
        Unidade {
            frente: self.frente_unidade_m,
            meia_prof: self.profundidade_m / 2.0,
            corredor: 0.0,
        }
    }

    #[allow(dead_code)]
    pub fn unidades_por_andar(&self) -> usize {
        self.prumadas * UNIDADES_POR_PRUMADA
    }

    /// Área bruta de cada apartamento (frente × meia profundidade).
    #[allow(dead_code)]
    pub fn area_bruta_m2(&self) -> f64 {
        self.frente_unidade_m * self.profundidade_m / 2.0
    }

    /// Área útil estimada: descontadas as paredes (≈ 13 % da área bruta).
    #[allow(dead_code)]
    pub fn area_util_m2(&self) -> f64 {
        self.area_bruta_m2() * 0.87
    }
}

/// Classificação de uma posição `(um, vm)` do bloco, em metros (origem no
/// centro; `um` no comprimento, `vm` na profundidade).
pub fn celula(p: &Planta, um: f64, vm: f64) -> (Celula, Option<Comodo>) {
    let modulo = p.comprimento_m / p.prumadas as f64;
    let pos = um + p.comprimento_m / 2.0;
    let k = ((pos / modulo).floor() as i64).clamp(0, p.prumadas as i64 - 1) as f64;
    let du = pos - (k + 0.5) * modulo;
    let meia_caixa = CAIXA_ESCADA_M / 2.0;
    let u = p.unidade();

    // Caixa de escada.
    if du.abs() < meia_caixa {
        if du.abs() > meia_caixa - ESP {
            // Porta social de cada apartamento, para a sala.
            let v_porta = u.divisa() + 0.9;
            if (vm.abs() - v_porta).abs() < 0.45 {
                return (Celula::Porta, None);
            }
            return (Celula::Parede, None);
        }
        // Lance de subida no lado `du < 0`, na metade da frente (`vm < 0`),
        // subindo em direção à fachada da frente; o resto é patamar.
        if du < 0.0 && vm < -0.5 {
            let n = ((-vm - 0.5) * H).floor() as i32;
            if (0..4).contains(&n) {
                return (Celula::Degrau(n), None);
            }
        }
        return (Celula::Livre, None);
    }

    let a = du.abs() - meia_caixa;
    let b = vm.abs();
    // Parede entre apartamentos de prumadas vizinhas.
    if a > u.frente - ESP && k > 0.0 && du < 0.0 {
        return (Celula::Parede, None);
    }
    // Parede entre o apartamento de frente e o de fundos.
    if b < ESP / 2.0 {
        return (Celula::Parede, None);
    }
    u.celula(a, b)
}

// ---------------------------------------------------------------------------
// Torre (§72): núcleos com escada e dois elevadores
// ---------------------------------------------------------------------------

/// Planta do andar-tipo de uma torre.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct PlantaTorre {
    pub comprimento_m: f64,
    pub profundidade_m: f64,
    /// 1 em lâmina (até 26 m de profundidade); 2 em torre larga, com uma
    /// fileira de núcleos em cada metade.
    pub fileiras: usize,
    /// Núcleos por fileira.
    pub nucleos: usize,
    pub frente_unidade_m: f64,
}

impl PlantaTorre {
    pub fn de(comprimento_m: f64, profundidade_m: f64) -> Option<PlantaTorre> {
        if profundidade_m < 12.0 || comprimento_m < 16.0 {
            return None;
        }
        let fileiras = if profundidade_m > 26.0 { 2 } else { 1 };
        let prof = profundidade_m / fileiras as f64;
        let max = ((comprimento_m / 17.0).floor() as usize).max(1);
        let nucleos =
            ((comprimento_m * prof / (4.0 * AREA_BRUTA_TORRE_M2)).round() as usize).clamp(1, max);
        let frente = comprimento_m / nucleos as f64 / 2.0 - NUCLEO_U_M / 2.0;
        if frente < 5.0 {
            return None;
        }
        Some(PlantaTorre {
            comprimento_m,
            profundidade_m,
            fileiras,
            nucleos,
            frente_unidade_m: frente,
        })
    }

    pub fn unidade(&self) -> Unidade {
        Unidade {
            frente: self.frente_unidade_m,
            meia_prof: self.profundidade_m / self.fileiras as f64 / 2.0,
            corredor: 1.0,
        }
    }

    #[allow(dead_code)]
    pub fn unidades_por_andar(&self) -> usize {
        self.fileiras * self.nucleos * UNIDADES_POR_PRUMADA
    }

    /// Área bruta de cada apartamento (o núcleo descontado).
    #[allow(dead_code)]
    pub fn area_bruta_m2(&self) -> f64 {
        let total = self.comprimento_m * self.profundidade_m;
        let nucleos = (self.fileiras * self.nucleos) as f64 * NUCLEO_U_M * NUCLEO_V_M;
        (total - nucleos) / self.unidades_por_andar() as f64
    }

    #[allow(dead_code)]
    pub fn area_util_m2(&self) -> f64 {
        self.area_bruta_m2() * 0.87
    }

    /// Centros dos núcleos `(u, v)`, em metros.
    fn centros(&self) -> Vec<(f64, f64)> {
        let modulo = self.comprimento_m / self.nucleos as f64;
        let prof = self.profundidade_m / self.fileiras as f64;
        let mut v = Vec::new();
        for f in 0..self.fileiras {
            let cv = -self.profundidade_m / 2.0 + (f as f64 + 0.5) * prof;
            for k in 0..self.nucleos {
                v.push((-self.comprimento_m / 2.0 + (k as f64 + 0.5) * modulo, cv));
            }
        }
        v
    }
}

pub fn celula_torre(p: &PlantaTorre, um: f64, vm: f64) -> (Celula, Option<Comodo>) {
    let prof = p.profundidade_m / p.fileiras as f64;
    let fila = ((vm + p.profundidade_m / 2.0) / prof)
        .floor()
        .clamp(0.0, p.fileiras as f64 - 1.0);
    let cv = -p.profundidade_m / 2.0 + (fila + 0.5) * prof;
    let vl = vm - cv;
    // Parede entre as duas fileiras.
    if p.fileiras == 2 && vm.abs() < ESP / 2.0 {
        return (Celula::Parede, None);
    }
    let modulo = p.comprimento_m / p.nucleos as f64;
    let pos = um + p.comprimento_m / 2.0;
    let k = ((pos / modulo).floor() as i64).clamp(0, p.nucleos as i64 - 1) as f64;
    let du = pos - (k + 0.5) * modulo;
    let (nu, nv) = (NUCLEO_U_M / 2.0, NUCLEO_V_M / 2.0);

    // ----- núcleo -----
    if du.abs() < nu && vl.abs() < nv {
        if du.abs() > nu - ESP || vl.abs() > nv - ESP {
            // Paredes do núcleo; uma porta por apartamento, nos lados do
            // comprimento, perto dos cantos.
            if du.abs() > nu - ESP && (vl.abs() - (nv - 0.9)).abs() < 0.45 {
                return (Celula::Porta, None);
            }
            return (Celula::Parede, None);
        }
        // Escada no lado `du < 0`: lance junto à parede, subindo para −v.
        if du < -nu + ESP + 1.2 {
            let n = ((nv - ESP - 0.3 - vl) * H).floor() as i32;
            if (0..4).contains(&n) && vl < nv - ESP - 0.3 {
                return (Celula::Degrau(n), None);
            }
            return (Celula::Livre, None);
        }
        // Poços de elevador no lado `du > 0`, com as portas para o hall.
        let x_poco = nu - 2.0 * ESP - 2.0;
        if du > x_poco {
            if du < x_poco + ESP {
                if (vl.abs() - (nv / 2.0)).abs() < 0.45 {
                    return (Celula::PortaElevador, None);
                }
                return (Celula::Parede, None);
            }
            if vl.abs() < ESP / 2.0 {
                return (Celula::Parede, None);
            }
            return (Celula::Poco, None);
        }
        return (Celula::Livre, None);
    }

    // ----- apartamentos -----
    let u = p.unidade();
    let a = (du.abs() - nu).max(0.0);
    let b = vl.abs();
    if a > u.frente - ESP && k > 0.0 && du < 0.0 {
        return (Celula::Parede, None);
    }
    // Paredes entre os quatro apartamentos do núcleo.
    if b < ESP / 2.0 {
        return (Celula::Parede, None);
    }
    if du.abs() < ESP / 2.0 {
        return (Celula::Parede, None);
    }
    // A porta do apartamento abre do núcleo para o corredor de entrada.
    u.celula(a, b)
}

// ---------------------------------------------------------------------------
// Geração
// ---------------------------------------------------------------------------

/// Tipo do andar-tipo de um prédio.
#[derive(Debug, Clone, Copy)]
pub enum Tipo {
    Bloco(Planta),
    Torre(PlantaTorre),
}

impl Tipo {
    fn celula(&self, um: f64, vm: f64) -> (Celula, Option<Comodo>) {
        match self {
            Tipo::Bloco(p) => celula(p, um, vm),
            Tipo::Torre(p) => celula_torre(p, um, vm),
        }
    }

    /// `true` dentro da caixa de escada (bloco) ou do núcleo (torre): no
    /// térreo só isso é desenhado — o resto é pilotis, portaria ou o que a
    /// fachada define.
    pub fn no_nucleo(&self, um: f64, vm: f64) -> bool {
        match self {
            Tipo::Bloco(p) => {
                let modulo = p.comprimento_m / p.prumadas as f64;
                let pos = um + p.comprimento_m / 2.0;
                let k = (pos / modulo).floor().clamp(0.0, p.prumadas as f64 - 1.0);
                (pos - (k + 0.5) * modulo).abs() < CAIXA_ESCADA_M / 2.0
            }
            Tipo::Torre(p) => p.centros().iter().any(|&(cu, cv)| {
                (um - cu).abs() < NUCLEO_U_M / 2.0 && (vm - cv).abs() < NUCLEO_V_M / 2.0
            }),
        }
    }
}

/// Janela que a planta põe numa coluna da parede externa (§77): o vão
/// segue o cômodo que está atrás da fachada, centrado na frente dele.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Janela {
    /// Sala: vão largo (3 blocos ≈ 2,3 m).
    Larga,
    /// Quarto e cozinha: 2 blocos (≈ 1,5 m).
    Media,
    /// Serviço, dependência e escada: 1 bloco.
    Estreita,
    /// Banheiro: 1 bloco, só na fiada de cima (basculante alto).
    Alta,
}

/// O que há logo atrás de um ponto da fachada, para achar o vão do cômodo.
#[derive(Debug, Clone, Copy, PartialEq)]
enum Atras {
    Escada,
    Comodo(Comodo),
    Fechado,
}

fn atras(tipo: &Tipo, um: f64, vm: f64) -> Atras {
    if tipo.no_nucleo(um, vm) {
        return match tipo {
            Tipo::Bloco(_) => Atras::Escada,
            // Núcleo de torre (escada e elevadores) não chega à fachada.
            Tipo::Torre(_) => Atras::Fechado,
        };
    }
    match tipo.celula(um, vm) {
        (Celula::Livre, Some(c)) => Atras::Comodo(c),
        _ => Atras::Fechado,
    }
}

/// A coluna (`x`, `z`) da parede externa fica numa das fachadas compridas
/// (e não numa ponta) do prédio.
pub fn na_fachada_longa(frame: &OrientedFrame, x: i32, z: i32) -> bool {
    let (u, v) = frame.local(x, z);
    let (hl, hw) = (frame.half_len / H, frame.half_wid / H);
    hw - (v / H).abs() <= hl - (u / H).abs()
}

/// Prédio de lote estreito (Polo de Modas, QE 40; §88): mais da metade das
/// colunas das fachadas compridas são paredes-meias (§84). A planta do bloco
/// do Guará I põe os vãos nas fachadas compridas e deixa as pontas cegas;
/// aqui as compridas são cegas e a frente para a rua é a ponta, que pela
/// planta teria só a circulação e dois quartos. A fachada desse prédio não
/// segue a planta (`buildings.rs`).
pub fn lados_longos_encostados(
    frame: &OrientedFrame,
    contorno: &[(i32, i32)],
    paredes_meias: &std::collections::HashSet<(i32, i32)>,
) -> bool {
    let longas: Vec<&(i32, i32)> = contorno
        .iter()
        .filter(|&&(x, z)| na_fachada_longa(frame, x, z))
        .collect();
    !longas.is_empty()
        && longas.iter().filter(|p| paredes_meias.contains(p)).count() * 2 > longas.len()
}

/// Janela da coluna (`x`, `z`) da parede externa, ou `None` (parede cega).
/// Nos blocos baixos as empenas (testeiras) são cegas, como nos blocos do
/// Guará I; nas torres a ponta também tem cômodos.
pub fn janela_da_fachada(frame: &OrientedFrame, tipo: &Tipo, x: i32, z: i32) -> Option<Janela> {
    const PASSO: f64 = 0.2;
    const DENTRO: f64 = 0.9;
    let (u, v) = frame.local(x, z);
    let (um, vm) = (u / H, v / H);
    let (hl, hw) = (frame.half_len / H, frame.half_wid / H);
    let fachada_longa = hw - vm.abs() <= hl - um.abs();
    if !fachada_longa && matches!(tipo, Tipo::Bloco(_)) {
        return None;
    }
    // Ponto logo atrás da parede e direção ao longo da fachada.
    let (pu, pv, eu, ev) = if fachada_longa {
        (um, vm - vm.signum() * DENTRO, 1.0, 0.0)
    } else {
        (um - um.signum() * DENTRO, vm, 0.0, 1.0)
    };
    let alvo = atras(tipo, pu, pv);
    let janela = match alvo {
        Atras::Fechado => return None,
        Atras::Escada => Janela::Estreita,
        Atras::Comodo(c) => match c {
            Comodo::Sala => Janela::Larga,
            Comodo::Quarto(_) | Comodo::Cozinha => Janela::Media,
            Comodo::Servico | Comodo::Dependencia => Janela::Estreita,
            Comodo::Banheiro => Janela::Alta,
            Comodo::Circulacao => return None,
        },
    };
    // Vão do cômodo ao longo da fachada: até onde o que está atrás muda.
    let alcance = |sinal: f64| -> f64 {
        let mut t = 0.0;
        while t < 15.0 {
            let n = t + PASSO;
            let (qu, qv) = (pu + sinal * eu * n, pv + sinal * ev * n);
            // A planta é uma fórmula sem borda: o vão para na parede externa.
            if qu.abs() > hl - ESP || qv.abs() > hw - ESP || atras(tipo, qu, qv) != alvo {
                break;
            }
            t = n;
        }
        t
    };
    let (a, b) = (alcance(-1.0), alcance(1.0));
    // Deslocamento do centro do vão, em blocos.
    let d = ((b - a) / 2.0 * H).abs();
    // Largura do vão em blocos, a que cabe deixando meio bloco de parede de
    // cada lado (no bloco de 40 m os quartos têm 2 a 3 blocos de frente: a
    // janela de 1,2 m vira 1 bloco).
    let vao = (a + b + PASSO) * H;
    let desejada: f64 = match janela {
        Janela::Larga => 3.0,
        Janela::Media => 2.0,
        Janela::Estreita | Janela::Alta => 1.0,
    };
    let largura = desejada.min((vao - 0.5).floor());
    if largura < 1.0 {
        return None;
    }
    // Folga de ¼ de bloco: num cômodo de largura par, as duas colunas do meio
    // ficam a meio bloco do centro e o vão de 1 bloco sairia vazio.
    (d < largura / 2.0 + 0.25).then_some(janela)
}

/// Monta a planta a partir do contorno do prédio (coordenadas de bloco):
/// bloco baixo com até `pav_max_bloco` cotas de laje, torre acima disso.
pub fn tipo_do_elemento(element: &ProcessedWay, cotas: usize) -> Option<(OrientedFrame, Tipo)> {
    let ring: Vec<(i32, i32)> = element.nodes.iter().map(|n| (n.x, n.z)).collect();
    let frame = OrientedFrame::from_polygon(&ring)?;
    let (l, d) = (2.0 * frame.half_len / H, 2.0 * frame.half_wid / H);
    let tipo = if cotas <= 5 {
        Tipo::Bloco(Planta::de(l, d)?)
    } else {
        Tipo::Torre(PlantaTorre::de(l, d)?)
    };
    Some((frame, tipo))
}

fn parede(x: i32, y: i32, z: i32, id: u64) -> Block {
    let mut rng = coord_rng(x, y, z, id);
    let r: f64 = rng.random();
    if r < 0.06 {
        WHITE_TERRACOTTA
    } else if r < 0.12 {
        SMOOTH_QUARTZ
    } else {
        WHITE_CONCRETE
    }
}

/// Direção cardeal mais próxima de um vetor no plano (x, z).
fn cardeal(dx: f64, dz: f64) -> StairFacing {
    if dx.abs() >= dz.abs() {
        if dx > 0.0 {
            StairFacing::East
        } else {
            StairFacing::West
        }
    } else if dz > 0.0 {
        StairFacing::South
    } else {
        StairFacing::North
    }
}

/// Gera escada, elevadores, paredes, portas e mobília de todos os pavimentos.
/// `floors` são as cotas das lajes (a do térreo primeiro), `topo` a cota do
/// teto do último pavimento. Escreve só dentro da pegada (máscara do chamador)
/// e a um bloco da parede externa.
#[allow(clippy::too_many_arguments)]
pub fn gerar(
    editor: &mut WorldEditor,
    element: &ProcessedWay,
    frame: &OrientedFrame,
    tipo: &Tipo,
    min_x: i32,
    min_z: i32,
    max_x: i32,
    max_z: i32,
    floors: &[i32],
    topo: i32,
    offset: i32,
) {
    let id = element.id;
    // Direção, no mundo, de +v (do eixo para a fachada de fundos).
    let (vx, vz) = {
        let (x0, z0) = frame.world(0.0, 0.0);
        let (x1, z1) = frame.world(0.0, 100.0);
        ((x1 - x0) as f64, (z1 - z0) as f64)
    };
    // Os lances sobem em direção a −v: o degrau "olha" para onde se sobe.
    let degrau =
        create_stair_with_properties(STONE_BRICK_STAIRS, cardeal(-vx, -vz), StairShape::Straight);

    let margem = 1.0; // um bloco de folga da parede externa
                      // Projeção da camada "Pavimento": começa acima do térreo, que é outro
                      // elemento (a base do lote). O primeiro pavimento dela já é de
                      // apartamentos, e a escada e os elevadores descem até o térreo por um
                      // pavimento virtual abaixo (só o núcleo).
    let min_level = element
        .tags
        .get("building:min_level")
        .and_then(|v| v.parse::<i32>().ok())
        .unwrap_or(0);
    let projecao = min_level > 0;
    let mut cotas: Vec<i32> = floors.to_vec();
    if projecao && !floors.is_empty() {
        // A mesma conta de `buildings.rs` para a base da projeção.
        cotas.insert(
            0,
            floors[0] - crate::element_processing::buildings::min_level_to_offset(min_level),
        );
    }
    let n = cotas.len();
    for (i, &laje) in cotas.iter().enumerate() {
        let teto = if i + 1 < n { cotas[i + 1] } else { topo };
        if teto - laje < 3 {
            continue;
        }
        let tem_lance = i + 1 < n;
        let terreo = i == 0;
        for x in min_x..=max_x {
            for z in min_z..=max_z {
                let (u, v) = frame.local(x, z);
                if u.abs() > frame.half_len - margem || v.abs() > frame.half_wid - margem {
                    continue;
                }
                let (cel, _) = tipo.celula(u / H, v / H);
                // No térreo só a circulação vertical (escada, elevadores e as
                // paredes do núcleo).
                let do_nucleo = tipo.no_nucleo(u / H, v / H);
                match cel {
                    Celula::Degrau(k) if tem_lance => {
                        // Degrau `k` na altura laje+1+k, com pé-direito livre
                        // acima (o que abre o vão na laje de cima).
                        editor.set_block_with_properties_absolute(
                            degrau.clone(),
                            x,
                            laje + 1 + k + offset,
                            z,
                            None,
                            None,
                        );
                        for h in (laje + 2 + k)..=(laje + 3 + k).min(teto + 1) {
                            editor.set_block_absolute(AIR, x, h + offset, z, None, None);
                        }
                    }
                    Celula::Poco => {
                        // Vazio em toda a altura do pavimento, laje incluída
                        // (menos a do térreo, que é o fundo do poço).
                        let ini = if terreo { laje + 1 } else { laje };
                        let teto = if terreo && projecao { teto + 1 } else { teto };
                        for h in ini..teto {
                            editor.set_block_absolute(AIR, x, h + offset, z, None, None);
                        }
                    }
                    Celula::PortaElevador => {
                        editor.set_block_absolute(IRON_DOOR, x, laje + 1 + offset, z, None, None);
                        editor.set_block_absolute(AIR, x, laje + 2 + offset, z, None, None);
                        for h in (laje + 3)..teto {
                            editor.set_block_absolute(
                                parede(x, h + offset, z, id),
                                x,
                                h + offset,
                                z,
                                None,
                                None,
                            );
                        }
                    }
                    Celula::Parede if !terreo || do_nucleo => {
                        for h in (laje + 1)..teto {
                            editor.set_block_absolute(
                                parede(x, h + offset, z, id),
                                x,
                                h + offset,
                                z,
                                None,
                                None,
                            );
                        }
                    }
                    Celula::Porta if !terreo || do_nucleo => {
                        editor.set_block_absolute(OAK_DOOR, x, laje + 1 + offset, z, None, None);
                        editor.set_block_absolute(
                            OAK_DOOR_UPPER,
                            x,
                            laje + 2 + offset,
                            z,
                            None,
                            None,
                        );
                        for h in (laje + 3)..teto {
                            editor.set_block_absolute(
                                parede(x, h + offset, z, id),
                                x,
                                h + offset,
                                z,
                                None,
                                None,
                            );
                        }
                    }
                    _ => {}
                }
            }
        }
        if !terreo {
            mobiliar(editor, frame, tipo, laje, offset, (vx, vz));
        }
    }
}

/// Mobília de cada apartamento do andar: sofá e tapete na sala, cama com a
/// cabeceira na fachada em cada quarto, fogão, bancada e pia na cozinha, vaso
/// no banheiro, máquina no serviço.
fn mobiliar(
    editor: &mut WorldEditor,
    frame: &OrientedFrame,
    tipo: &Tipo,
    laje: i32,
    offset: i32,
    (vx, vz): (f64, f64),
) {
    // Centros (u, v) das escadas/núcleos, afastamento do início de cada
    // apartamento (`a = 0`) e o apartamento-tipo.
    let (centros, recuo, un): (Vec<(f64, f64)>, f64, Unidade) = match tipo {
        Tipo::Bloco(p) => {
            let modulo = p.comprimento_m / p.prumadas as f64;
            let c = (0..p.prumadas)
                .map(|k| (-p.comprimento_m / 2.0 + (k as f64 + 0.5) * modulo, 0.0))
                .collect();
            (c, CAIXA_ESCADA_M / 2.0, p.unidade())
        }
        Tipo::Torre(p) => (p.centros(), NUCLEO_U_M / 2.0, p.unidade()),
    };
    let sala = un.sala();
    let q = un.quartos();
    let larg_q = (un.frente - sala) / q as f64;
    let lim = un.limites();
    let fundo = (un.divisa() - CIRCULACAO_M - ESP) / 2.0 + 0.2;
    let y = laje + 1 + offset;
    let cama = |lado_v: f64| -> (Block, Block, i32, i32) {
        match cardeal(vx * lado_v, vz * lado_v) {
            StairFacing::North => (RED_BED_NORTH_FOOT, RED_BED_NORTH_HEAD, 0, -1),
            StairFacing::South => (RED_BED_SOUTH_FOOT, RED_BED_SOUTH_HEAD, 0, 1),
            StairFacing::East => (RED_BED_EAST_FOOT, RED_BED_EAST_HEAD, 1, 0),
            StairFacing::West => (RED_BED_WEST_FOOT, RED_BED_WEST_HEAD, -1, 0),
        }
    };
    for (cu, cv) in centros {
        for lado_u in [-1.0, 1.0] {
            for lado_v in [-1.0, 1.0] {
                let ponto = |a: f64, b: f64| -> (i32, i32) {
                    frame.world((cu + lado_u * (recuo + a)) * H, (cv + lado_v * b) * H)
                };
                let (sx, sz) = ponto(sala / 2.0, un.meia_prof - 1.2);
                editor.set_block_absolute(OAK_STAIRS, sx, y, sz, None, None);
                let (tx, tz) = ponto(sala / 2.0, un.meia_prof - 2.0);
                editor.set_block_absolute(WHITE_CARPET, tx, y, tz, None, None);
                let (pe, cab, dx, dz) = cama(lado_v);
                for i in 0..q {
                    let (bx, bz) = ponto(sala + (i as f64 + 0.5) * larg_q, un.meia_prof - 2.0);
                    editor.set_block_absolute(pe, bx, y, bz, None, None);
                    editor.set_block_absolute(cab, bx + dx, y, bz + dz, None, None);
                }
                for (j, bloco) in [FURNACE, CRAFTING_TABLE, CAULDRON].into_iter().enumerate() {
                    let (cx, cz) = ponto(lim[0] + 0.5 + j as f64 * 0.75, fundo);
                    editor.set_block_absolute(bloco, cx, y, cz, None, None);
                }
                let (wx, wz) = ponto((lim[1] + lim[2]) / 2.0, fundo);
                editor.set_block_absolute(CAULDRON, wx, y, wz, None, None);
                if lim[2] < un.frente {
                    let (mx, mz) = ponto((lim[2] + lim[3].min(un.frente)) / 2.0, fundo);
                    editor.set_block_absolute(BARREL, mx, y, mz, None, None);
                }
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn standard_blocks_get_documented_units() {
        // Comprimentos-tipo do cadastro (31, 40, 70 m) × profundidade 13,1–14,8 m.
        let p40 = Planta::de(40.0, 14.2).unwrap();
        assert_eq!(p40.prumadas, 2);
        assert_eq!(p40.unidades_por_andar(), 8);
        let util = p40.area_util_m2();
        assert!((48.0..=62.0).contains(&util), "{util}");

        let p70 = Planta::de(70.0, 14.8).unwrap();
        assert_eq!(p70.prumadas, 4);
        let util = p70.area_util_m2();
        assert!((43.0..=55.0).contains(&util), "{util}");

        // Rasos, fundos ou curtos demais não são blocos lineares.
        assert!(Planta::de(40.0, 7.0).is_none());
        assert!(Planta::de(40.0, 25.0).is_none());
        assert!(Planta::de(12.0, 13.0).is_none());
    }

    /// Varre um módulo e devolve os cômodos vistos, os degraus e as portas no
    /// núcleo (escada ou torre).
    fn varre(
        f: impl Fn(f64, f64) -> (Celula, Option<Comodo>),
        u0: f64,
        u1: f64,
        v0: f64,
        v1: f64,
        nucleo: impl Fn(f64, f64) -> bool,
    ) -> (
        std::collections::HashSet<String>,
        std::collections::HashSet<i32>,
        usize,
        usize,
        usize,
    ) {
        let mut vistos = std::collections::HashSet::new();
        let mut degraus = std::collections::HashSet::new();
        let (mut portas, mut pocos, mut portas_elev) = (0, 0, 0);
        let mut um = u0;
        while um < u1 {
            let mut vm = v0;
            while vm < v1 {
                let (c, comodo) = f(um, vm);
                if let Some(cm) = comodo {
                    vistos.insert(format!("{cm:?}"));
                }
                match c {
                    Celula::Degrau(n) => {
                        degraus.insert(n);
                    }
                    Celula::Porta if nucleo(um, vm) => portas += 1,
                    Celula::Poco => pocos += 1,
                    Celula::PortaElevador => portas_elev += 1,
                    _ => {}
                }
                vm += 0.1;
            }
            um += 0.1;
        }
        (vistos, degraus, portas, pocos, portas_elev)
    }

    #[test]
    fn every_unit_has_its_rooms_and_a_door_to_the_stair() {
        let p = Planta::de(40.0, 14.2).unwrap();
        let modulo = p.comprimento_m / p.prumadas as f64;
        let centro = -p.comprimento_m / 2.0 + 0.5 * modulo;
        let (vistos, degraus, portas, pocos, _) = varre(
            |u, v| celula(&p, u, v),
            centro - modulo / 2.0,
            centro + modulo / 2.0,
            -7.1,
            7.1,
            |u, _| (u - centro).abs() < CAIXA_ESCADA_M / 2.0,
        );
        for c in [
            "Sala",
            "Quarto(0)",
            "Quarto(1)",
            "Cozinha",
            "Banheiro",
            "Servico",
            "Circulacao",
        ] {
            assert!(vistos.contains(c), "falta {c}: {vistos:?}");
        }
        assert_eq!(degraus, (0..4).collect(), "lance de 4 degraus");
        assert!(portas > 0, "portas dos apartamentos na caixa");
        assert_eq!(pocos, 0, "bloco baixo sem elevador");
        // As paredes dos apartamentos não são do núcleo (no térreo, o pilotis
        // fica livre).
        let t = Tipo::Bloco(p);
        assert!(!t.no_nucleo(centro + 5.0, 0.0));
        assert!(t.no_nucleo(centro, 0.0));
    }

    #[test]
    fn towers_get_cores_with_two_lifts_and_documented_units() {
        // Lâmina nova (Via Verano, Jardins Life): ~40 × 19 m.
        let t = PlantaTorre::de(40.3, 19.1).unwrap();
        assert_eq!((t.fileiras, t.nucleos), (1, 2));
        assert_eq!(t.unidades_por_andar(), 8, "8 unidades por andar (QE 48)");
        let util = t.area_util_m2();
        assert!((60.0..=100.0).contains(&util), "{util}");
        // Torre antiga larga (QI 23 Lote 13): ~48 × 40 m → duas fileiras.
        let w = PlantaTorre::de(47.9, 40.1).unwrap();
        assert_eq!(w.fileiras, 2);
        let util = w.area_util_m2();
        assert!((60.0..=130.0).contains(&util), "{util}");

        let modulo = t.comprimento_m / t.nucleos as f64;
        let centro = -t.comprimento_m / 2.0 + 0.5 * modulo;
        let (vistos, degraus, portas, pocos, portas_elev) = varre(
            |u, v| celula_torre(&t, u, v),
            centro - modulo / 2.0,
            centro + modulo / 2.0,
            -9.5,
            9.5,
            |u, v| (u - centro).abs() < NUCLEO_U_M / 2.0 && v.abs() < NUCLEO_V_M / 2.0,
        );
        for c in [
            "Sala",
            "Quarto(0)",
            "Quarto(1)",
            "Cozinha",
            "Banheiro",
            "Circulacao",
        ] {
            assert!(vistos.contains(c), "falta {c}: {vistos:?}");
        }
        assert_eq!(degraus, (0..4).collect(), "lance de 4 degraus");
        assert!(portas > 0 && pocos > 0 && portas_elev > 0);
    }
}

#[cfg(test)]
mod fachada {
    use super::*;

    /// Sequência das janelas ao longo de uma parede reta de (x0, z) a (x1, z).
    fn linha(frame: &OrientedFrame, tipo: &Tipo, x0: i32, x1: i32, z: i32) -> String {
        (x0..=x1)
            .map(|x| match janela_da_fachada(frame, tipo, x, z) {
                Some(Janela::Larga) => 'L',
                Some(Janela::Media) => 'M',
                Some(Janela::Estreita) => 'e',
                Some(Janela::Alta) => 'a',
                None => '-',
            })
            .collect()
    }

    /// Bloco de 40 × 14,2 m (2 escadas, 8 apartamentos): na fachada, por
    /// escada, janela estreita da escada no eixo, a sala larga de cada lado e
    /// os quartos médios; nos fundos, cozinha, basculante do banheiro e
    /// serviço; empenas cegas; nunca vão encostado em parede interna.
    #[test]
    fn fachada_do_bloco_segue_a_planta() {
        let (l, d) = ((40.0 * H).round() as i32, (14.2 * H).round() as i32);
        let ring = vec![(0, 0), (l, 0), (l, d), (0, d), (0, 0)];
        let frame = OrientedFrame::from_polygon(&ring).unwrap();
        let tipo = Tipo::Bloco(Planta::de(40.0, 14.2).unwrap());
        let frente = linha(&frame, &tipo, 0, l, 0);
        let fundos = linha(&frame, &tipo, 0, l, d);
        println!("{frente}\n{fundos}");
        // Vãos (grupos contíguos) de cada tipo.
        let vaos = |s: &str, c: char| s.split(|x: char| x != c).filter(|g| !g.is_empty()).count();
        let (f, b) = (frente.as_str(), fundos.as_str());
        // 2 escadas e 4 unidades por fachada (2 por escada): uma sala e dois
        // quartos por unidade, a janela estreita de cada escada; cozinha,
        // banheiro e serviço ficam no miolo (planta do §71), e as duas
        // fachadas compridas são iguais.
        assert_eq!(vaos(f, 'L'), 4, "{f}");
        assert_eq!(vaos(f, 'M'), 8, "{f}");
        assert_eq!(vaos(f, 'e'), 2, "{f}");
        assert_eq!(f, b, "frente e fundos simétricos");
        // A fachada da frente é a de v < 0 ou > 0 conforme o referencial;
        // as duas compridas têm vão e as empenas não.
        for z in 1..d {
            assert!(
                janela_da_fachada(&frame, &tipo, 0, z).is_none(),
                "empena cega"
            );
            assert!(
                janela_da_fachada(&frame, &tipo, l, z).is_none(),
                "empena cega"
            );
        }
        // Proporção de vão: entre 25 % e 60 % das colunas da fachada.
        let vao = |s: &str| s.chars().filter(|&c| c != '-').count() as f64 / s.len() as f64;
        assert!((0.25..0.6).contains(&vao(f)), "{f}");
    }
}

#[cfg(test)]
mod fachada_lote_estreito {
    use super::*;
    use std::collections::HashSet;

    /// Prédio de 10 × 35 m (lote estreito do Polo, §88): com os dois lados
    /// compridos encostados, a fachada deixa a planta; com só um lado, ou
    /// nenhum (bloco solto do Guará I), segue a planta. E a ponta da planta
    /// do bloco é de fato pobre em vãos (o motivo da regra).
    #[test]
    fn lote_estreito_com_lados_encostados_deixa_a_planta() {
        let (l, d) = ((35.0 * H).round() as i32, (10.0 * H).round() as i32);
        let ring = vec![(0, 0), (l, 0), (l, d), (0, d), (0, 0)];
        let frame = OrientedFrame::from_polygon(&ring).unwrap();
        let mut contorno = Vec::new();
        for x in 0..=l {
            contorno.push((x, 0));
            contorno.push((x, d));
        }
        for z in 1..d {
            contorno.push((0, z));
            contorno.push((l, z));
        }
        let lado = |z: i32| -> HashSet<(i32, i32)> { (0..=l).map(|x| (x, z)).collect() };
        let ambos: HashSet<_> = lado(0).union(&lado(d)).copied().collect();
        assert!(lados_longos_encostados(&frame, &contorno, &ambos));
        assert!(!lados_longos_encostados(&frame, &contorno, &lado(0)));
        assert!(!lados_longos_encostados(&frame, &contorno, &HashSet::new()));
        // Pontas abertas pela planta dariam poucos vãos: só a circulação e
        // dois quartos cortam a ponta do bloco.
        let tipo = Tipo::Bloco(Planta::de(35.0, 10.0).unwrap());
        assert!((0..=d).all(|z| janela_da_fachada(&frame, &tipo, 0, z).is_none()));
    }
}

#[cfg(test)]
mod fachada_torre {
    use super::*;

    /// Lâmina de 40,3 × 19,1 m (Via Verano): vãos nas quatro faces, núcleo
    /// sem vão, proporção de vão plausível.
    #[test]
    fn fachada_da_torre_tem_vaos_nas_quatro_faces() {
        let (l, d) = ((40.3 * H).round() as i32, (19.1 * H).round() as i32);
        let ring = vec![(0, 0), (l, 0), (l, d), (0, d), (0, 0)];
        let frame = OrientedFrame::from_polygon(&ring).unwrap();
        let tipo = Tipo::Torre(PlantaTorre::de(40.3, 19.1).unwrap());
        let face = |pts: Vec<(i32, i32)>| -> String {
            pts.into_iter()
                .map(|(x, z)| match janela_da_fachada(&frame, &tipo, x, z) {
                    Some(Janela::Larga) => 'L',
                    Some(Janela::Media) => 'M',
                    Some(Janela::Estreita) => 'e',
                    Some(Janela::Alta) => 'a',
                    None => '-',
                })
                .collect()
        };
        let frente = face((0..=l).map(|x| (x, 0)).collect());
        let ponta = face((0..=d).map(|z| (0, z)).collect());
        println!("{frente}\n{ponta}");
        let vao = |s: &str| s.chars().filter(|&c| c != '-').count() as f64 / s.len() as f64;
        assert!((0.25..0.65).contains(&vao(&frente)), "{frente}");
        assert!(frente.contains('L') && frente.contains('M'), "{frente}");
        assert!(vao(&ponta) > 0.0, "a ponta da torre tem cômodos: {ponta}");
    }
}

#[cfg(test)]
mod depuracao {
    use super::*;

    fn imprime(f: impl Fn(f64, f64) -> (Celula, Option<Comodo>), hl: f64, hw: f64) {
        let mut v = -hw;
        while v <= hw {
            let mut linha = String::new();
            let mut u = -hl;
            while u <= hl {
                let (c, cm) = f(u / H, v / H);
                linha.push(match c {
                    Celula::Parede => '#',
                    Celula::Porta => 'D',
                    Celula::Degrau(n) => char::from(b'0' + n as u8),
                    Celula::Poco => 'E',
                    Celula::PortaElevador => 'P',
                    Celula::Livre => match cm {
                        Some(Comodo::Sala) => 's',
                        Some(Comodo::Quarto(_)) => 'q',
                        Some(Comodo::Cozinha) => 'k',
                        Some(Comodo::Banheiro) => 'b',
                        Some(Comodo::Servico) => 'a',
                        Some(Comodo::Dependencia) => 'e',
                        Some(Comodo::Circulacao) => '.',
                        None => '_',
                    },
                });
                u += 1.0;
            }
            println!("{linha}");
            v += 1.0;
        }
        println!();
    }

    #[test]
    #[ignore]
    fn imprime_planta() {
        let p = Planta::de(40.0, 14.2).unwrap();
        imprime(|u, v| celula(&p, u, v), 20.0 * H, 7.1 * H);
        let t = PlantaTorre::de(40.3, 19.1).unwrap();
        imprime(|u, v| celula_torre(&t, u, v), 20.15 * H, 9.55 * H);
    }
}

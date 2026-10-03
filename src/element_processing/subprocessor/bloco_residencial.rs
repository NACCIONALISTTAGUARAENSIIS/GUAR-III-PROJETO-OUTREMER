//! Andar-tipo dos blocos residenciais baixos do Guará (térreo + 3, lotes RE 3
//! das QIs, QEs e do QELC) — `docs/QUALIDADE_GERACAO.md` §71.
//!
//! O layout residencial genérico tratava o andar inteiro do bloco como UM
//! apartamento e punha núcleo de elevador em todo prédio com mais de dois
//! pavimentos. Nos blocos do Guará I as fontes dizem outra coisa:
//!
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
//! O andar é desenhado no referencial do próprio bloco (`OrientedFrame`, eixo
//! `u` no comprimento, `v` na profundidade), porque os blocos são girados em
//! relação à grade do mundo: uma prumada (caixa de escada) a cada
//! [`MODULO_PRUMADA_M`] de comprimento, com dois apartamentos de cada lado da
//! escada — um de frente e um de fundos.

use crate::block_definitions::*;
use crate::deterministic_rng::coord_rng;
use crate::element_processing::oriented_frame::OrientedFrame;
use crate::osm_parser::ProcessedWay;
use crate::world_editor::WorldEditor;
use rand::Rng;

/// Blocos por metro na horizontal (escala do motor).
const H: f64 = 1.33;

/// Comprimento de bloco servido por uma escada: 2 apartamentos de ~8,5 m de
/// frente (≈ 60 m² brutos, ≈ 52 m² úteis em 14 m de profundidade) mais a caixa
/// de escada.
pub const MODULO_PRUMADA_M: f64 = 19.8;
/// Largura da caixa de escada (dois lances lado a lado: um de subida, um de
/// retorno).
pub const CAIXA_ESCADA_M: f64 = 2.8;
/// Profundidade da faixa da fachada (sala e quartos).
pub const FAIXA_FACHADA_M: f64 = 3.2;
/// Largura da circulação interna (sala → quartos e banheiro).
pub const CIRCULACAO_M: f64 = 1.0;
/// Largura da cozinha, encostada na caixa de escada.
pub const COZINHA_M: f64 = 2.6;
/// Largura do banheiro social e da área de serviço.
pub const BANHEIRO_M: f64 = 1.6;
pub const SERVICO_M: f64 = 1.4;
/// Unidades por andar em cada escada (métricas conferidas pelos testes e
/// pela tabela do §71; o desenho usa a planta diretamente).
#[allow(dead_code)]
pub const UNIDADES_POR_PRUMADA: usize = 4;

/// Planta do andar-tipo de um bloco.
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

    /// Quartos na faixa da fachada: 3 quando sobra frente para três quartos de
    /// pelo menos 2,4 m além da sala; senão 2.
    pub fn quartos(&self) -> usize {
        let sala = self.largura_sala_m();
        if (self.frente_unidade_m - sala) / 3.0 >= 2.4 {
            3
        } else {
            2
        }
    }

    pub fn largura_sala_m(&self) -> f64 {
        (self.frente_unidade_m * 0.42).max(3.0)
    }
}

/// O que ocupa uma posição do andar, em coordenadas do bloco.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Celula {
    /// Piso livre (cômodo, circulação, patamar).
    Livre,
    Parede,
    Porta,
    /// Degrau `n` (0..=3) do lance de subida.
    Degrau(i32),
    /// Lance de retorno/patamar da caixa de escada (piso livre).
    Patamar,
}

/// Cômodos usados na mobília.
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

/// Classificação de uma posição `(um, vm)` em metros no referencial do bloco
/// (origem no centro; `um` no comprimento, `vm` na profundidade).
pub fn celula(p: &Planta, um: f64, vm: f64) -> (Celula, Option<Comodo>) {
    let modulo = p.comprimento_m / p.prumadas as f64;
    let pos = um + p.comprimento_m / 2.0;
    let k = ((pos / modulo).floor() as i64).clamp(0, p.prumadas as i64 - 1) as f64;
    let du = pos - (k + 0.5) * modulo;
    let meia_caixa = CAIXA_ESCADA_M / 2.0;
    let esp = 1.0 / H; // espessura de uma parede (um bloco)
    let meia_prof = p.profundidade_m / 2.0;

    // ----- caixa de escada -----
    if du.abs() < meia_caixa {
        // Paredes laterais da caixa, com as portas dos quatro apartamentos.
        if du.abs() > meia_caixa - esp {
            // Porta social (para a sala) na faixa da fachada, de frente e de fundos.
            let v_porta = meia_prof - FAIXA_FACHADA_M + 0.9;
            if (vm.abs() - v_porta).abs() < 0.45 {
                return (Celula::Porta, None);
            }
            return (Celula::Parede, None);
        }
        // Lance de subida no lado `du < 0`, na metade da frente (`vm < 0`),
        // subindo em direção à fachada; o resto é patamar/retorno.
        if du < 0.0 && vm < -0.5 {
            let n = ((-vm - 0.5) * H).floor() as i32;
            if (0..4).contains(&n) {
                return (Celula::Degrau(n), None);
            }
        }
        return (Celula::Patamar, None);
    }

    // ----- apartamentos -----
    let a = du.abs() - meia_caixa; // 0 junto à escada → frente da unidade
    let b = vm.abs(); // 0 no eixo do bloco → meia profundidade na fachada
    let frente = p.frente_unidade_m;

    // Parede entre apartamentos de prumadas vizinhas (não nas pontas do bloco,
    // que já são parede externa).
    if a > frente - esp && k > 0.0 && du < 0.0 {
        return (Celula::Parede, None);
    }
    // Parede entre o apartamento de frente e o de fundos.
    if b < esp / 2.0 {
        return (Celula::Parede, None);
    }

    let divisa = meia_prof - FAIXA_FACHADA_M; // faixa da fachada começa aqui
    let sala = p.largura_sala_m();

    // Faixa da fachada: sala junto à escada, depois os quartos.
    if b >= divisa {
        if b < divisa + esp {
            // Parede entre a faixa da fachada e a faixa interna, com o vão da
            // sala para a cozinha e a circulação e uma porta por quarto.
            if a < sala - 0.2 {
                return (Celula::Livre, Some(Comodo::Sala));
            }
            let q = p.quartos();
            let larg_q = (frente - sala) / q as f64;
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
        let q = p.quartos();
        let larg_q = (frente - sala) / q as f64;
        let rel = (a - sala) / larg_q;
        let i = rel.floor().clamp(0.0, q as f64 - 1.0);
        // Divisória entre a sala e o 1º quarto e entre quartos.
        if (rel - rel.round()).abs() * larg_q < esp / 2.0 && rel.round() >= 0.0 {
            return (Celula::Parede, None);
        }
        return (Celula::Livre, Some(Comodo::Quarto(i as usize)));
    }

    // Faixa interna: circulação ao longo de toda a divisa (liga a sala à
    // cozinha, aos quartos, ao banheiro, ao serviço e à dependência) e, atrás
    // dela, cozinha junto à escada, banheiro, área de serviço e dependência.
    if b >= divisa - CIRCULACAO_M {
        return (Celula::Livre, Some(Comodo::Circulacao));
    }
    // A dependência (DCE) só existe quando sobram ao menos 2,2 m depois do
    // serviço; senão a área de serviço ocupa o resto da faixa.
    let tem_dce = frente - (COZINHA_M + BANHEIRO_M + SERVICO_M) >= 2.2;
    let fim_servico = if tem_dce {
        COZINHA_M + BANHEIRO_M + SERVICO_M
    } else {
        frente + 1.0
    };
    let limites = [COZINHA_M, COZINHA_M + BANHEIRO_M, fim_servico];
    if b >= divisa - CIRCULACAO_M - esp {
        // Parede da circulação, com uma porta por cômodo.
        let mut ini = 0.0;
        for fim in limites.into_iter().chain(std::iter::once(frente)) {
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
    for limite in limites {
        if (a - limite).abs() < esp / 2.0 {
            return (Celula::Parede, None);
        }
    }
    let comodo = if a < limites[0] {
        Comodo::Cozinha
    } else if a < limites[1] {
        Comodo::Banheiro
    } else if a < limites[2] {
        Comodo::Servico
    } else {
        Comodo::Dependencia
    };
    (Celula::Livre, Some(comodo))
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

/// Monta a planta a partir do contorno do prédio (coordenadas de bloco).
pub fn planta_do_elemento(element: &ProcessedWay) -> Option<(OrientedFrame, Planta)> {
    let ring: Vec<(i32, i32)> = element.nodes.iter().map(|n| (n.x, n.z)).collect();
    let frame = OrientedFrame::from_polygon(&ring)?;
    let planta = Planta::de(2.0 * frame.half_len / H, 2.0 * frame.half_wid / H)?;
    Some((frame, planta))
}

/// Gera escada, paredes, portas e mobília de todos os pavimentos do bloco.
/// `floors` são as cotas das lajes (a do térreo primeiro), `topo` a cota do
/// teto do último pavimento. Escreve só dentro da pegada (máscara do chamador)
/// e a um bloco da parede externa.
#[allow(clippy::too_many_arguments)]
pub fn gerar(
    editor: &mut WorldEditor,
    element: &ProcessedWay,
    frame: &OrientedFrame,
    planta: &Planta,
    min_x: i32,
    min_z: i32,
    max_x: i32,
    max_z: i32,
    floors: &[i32],
    topo: i32,
    offset: i32,
) {
    let id = element.id;
    // Direções, no mundo, de +v (do eixo do bloco para a fachada de fundos)
    // e de +u (ao longo do bloco).
    let (vx, vz) = {
        let (x0, z0) = frame.world(0.0, 0.0);
        let (x1, z1) = frame.world(0.0, 100.0);
        ((x1 - x0) as f64, (z1 - z0) as f64)
    };
    // O lance sobe em direção à fachada da frente (−v): o degrau "olha" para
    // −v (o lado de onde se sobe).
    let face_degrau = cardeal(vx, vz);
    let degrau =
        create_stair_with_properties(STONE_BRICK_STAIRS, face_degrau, StairShape::Straight);

    let margem = 1.0; // um bloco de folga da parede externa
    let n = floors.len();
    for (i, &laje) in floors.iter().enumerate() {
        let teto = if i + 1 < n { floors[i + 1] } else { topo };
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
                let (cel, _) = celula(planta, u / H, v / H);
                match cel {
                    Celula::Degrau(k) if tem_lance => {
                        // Degrau `k` na altura laje+1+k; vão na laje de cima
                        // sobre os degraus 1 e 2 (pé-direito livre).
                        editor.set_block_with_properties_absolute(
                            degrau.clone(),
                            x,
                            laje + 1 + k + offset,
                            z,
                            None,
                            None,
                        );
                        for h in (laje + 2 + k)..=(laje + 3 + k).min(teto + 1) {
                            if h != laje + 1 + k {
                                editor.set_block_absolute(AIR, x, h + offset, z, None, None);
                            }
                        }
                    }
                    Celula::Parede if !terreo || caixa(planta, u / H) => {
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
                    Celula::Porta if !terreo || caixa(planta, u / H) => {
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
            mobiliar(editor, frame, planta, laje, offset, (vx, vz));
        }
    }
}

/// `true` dentro da caixa de escada (no térreo só ela tem paredes: o resto é
/// pilotis, portaria ou o que a fachada já define).
fn caixa(p: &Planta, um: f64) -> bool {
    let modulo = p.comprimento_m / p.prumadas as f64;
    let pos = um + p.comprimento_m / 2.0;
    let k = ((pos / modulo).floor()).clamp(0.0, p.prumadas as f64 - 1.0);
    (pos - (k + 0.5) * modulo).abs() < CAIXA_ESCADA_M / 2.0 + 0.01
}

/// Mobília de cada apartamento do andar (cama em cada quarto, sofá na sala,
/// fogão, bancada e pia na cozinha, vaso no banheiro, tanque e máquina na
/// área de serviço).
fn mobiliar(
    editor: &mut WorldEditor,
    frame: &OrientedFrame,
    p: &Planta,
    laje: i32,
    offset: i32,
    (vx, vz): (f64, f64),
) {
    let modulo = p.comprimento_m / p.prumadas as f64;
    let meia_caixa = CAIXA_ESCADA_M / 2.0;
    let meia_prof = p.profundidade_m / 2.0;
    let divisa = meia_prof - FAIXA_FACHADA_M;
    let sala = p.largura_sala_m();
    let q = p.quartos();
    let larg_q = (p.frente_unidade_m - sala) / q as f64;
    let y = laje + 1 + offset;
    // Cabeceira da cama encostada na fachada: o pé aponta para dentro.
    let cama = |lado_v: f64| -> (Block, Block, i32, i32) {
        match cardeal(vx * lado_v, vz * lado_v) {
            StairFacing::North => (RED_BED_NORTH_FOOT, RED_BED_NORTH_HEAD, 0, -1),
            StairFacing::South => (RED_BED_SOUTH_FOOT, RED_BED_SOUTH_HEAD, 0, 1),
            StairFacing::East => (RED_BED_EAST_FOOT, RED_BED_EAST_HEAD, 1, 0),
            StairFacing::West => (RED_BED_WEST_FOOT, RED_BED_WEST_HEAD, -1, 0),
        }
    };
    for k in 0..p.prumadas {
        let centro = -p.comprimento_m / 2.0 + (k as f64 + 0.5) * modulo;
        for lado_u in [-1.0, 1.0] {
            for lado_v in [-1.0, 1.0] {
                let ponto = |a: f64, b: f64| -> (i32, i32) {
                    let um = centro + lado_u * (meia_caixa + a);
                    let vm = lado_v * b;
                    frame.world(um * H, vm * H)
                };
                // Sala: sofá junto à fachada, tapete à frente.
                let (sx, sz) = ponto(sala / 2.0, meia_prof - 1.2);
                editor.set_block_absolute(OAK_STAIRS, sx, y, sz, None, None);
                let (tx, tz) = ponto(sala / 2.0, meia_prof - 2.0);
                editor.set_block_absolute(WHITE_CARPET, tx, y, tz, None, None);
                // Quartos: cama com a cabeceira na fachada.
                let (pe, cab, dx, dz) = cama(lado_v);
                for i in 0..q {
                    let (bx, bz) = ponto(sala + (i as f64 + 0.5) * larg_q, meia_prof - 2.0);
                    editor.set_block_absolute(pe, bx, y, bz, None, None);
                    editor.set_block_absolute(cab, bx + dx, y, bz + dz, None, None);
                }
                // Atrás da circulação: fogão, bancada e pia na cozinha; vaso no
                // banheiro; máquina no serviço.
                let fundo = (divisa - CIRCULACAO_M - 1.0 / H) / 2.0 + 0.2;
                for (j, bloco) in [FURNACE, CRAFTING_TABLE, CAULDRON].into_iter().enumerate() {
                    let (cx, cz) = ponto(0.5 + j as f64 * 0.75, fundo);
                    editor.set_block_absolute(bloco, cx, y, cz, None, None);
                }
                let (wx, wz) = ponto(COZINHA_M + BANHEIRO_M / 2.0, fundo);
                editor.set_block_absolute(CAULDRON, wx, y, wz, None, None);
                let (mx, mz) = ponto(COZINHA_M + BANHEIRO_M + SERVICO_M / 2.0, fundo);
                editor.set_block_absolute(BARREL, mx, y, mz, None, None);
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

    #[test]
    fn every_unit_has_its_rooms_and_a_door_to_the_stair() {
        let p = Planta::de(40.0, 14.2).unwrap();
        let modulo = p.comprimento_m / p.prumadas as f64;
        let centro = -p.comprimento_m / 2.0 + 0.5 * modulo;
        let mut vistos = std::collections::HashSet::new();
        let mut portas_caixa = 0;
        let mut degraus = std::collections::HashSet::new();
        let passo = 0.1;
        let mut um = centro - modulo / 2.0;
        while um < centro + modulo / 2.0 {
            let mut vm = -p.profundidade_m / 2.0;
            while vm < p.profundidade_m / 2.0 {
                let (c, comodo) = celula(&p, um, vm);
                if let Some(cm) = comodo {
                    vistos.insert(format!("{cm:?}"));
                }
                if let Celula::Degrau(n) = c {
                    degraus.insert(n);
                }
                if c == Celula::Porta && (um - centro).abs() < CAIXA_ESCADA_M / 2.0 {
                    portas_caixa += 1;
                }
                vm += passo;
            }
            um += passo;
        }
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
        assert!(portas_caixa > 0, "portas dos apartamentos na caixa");
    }
}

#[cfg(test)]
mod depuracao {
    use super::*;
    #[test]
    #[ignore]
    fn imprime_planta() {
        let p = Planta::de(40.0, 14.2).unwrap();
        let hl = 20.0 * H;
        let hw = 7.1 * H;
        let mut v = -hw;
        while v <= hw {
            let mut linha = String::new();
            let mut u = -hl;
            while u <= hl {
                let (c, cm) = celula(&p, u / H, v / H);
                linha.push(match c {
                    Celula::Parede => '#',
                    Celula::Porta => 'D',
                    Celula::Degrau(n) => char::from(b'0' + n as u8),
                    Celula::Patamar => '_',
                    Celula::Livre => match cm {
                        Some(Comodo::Sala) => 's',
                        Some(Comodo::Quarto(_)) => 'q',
                        Some(Comodo::Cozinha) => 'k',
                        Some(Comodo::Banheiro) => 'b',
                        Some(Comodo::Servico) => 'a',
                        Some(Comodo::Dependencia) => 'e',
                        Some(Comodo::Circulacao) => '.',
                        None => ' ',
                    },
                });
                u += 1.0;
            }
            println!("{linha}");
            v += 1.0;
        }
    }
}

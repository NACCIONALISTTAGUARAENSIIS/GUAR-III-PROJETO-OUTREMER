ATENÇÃO: aqui serão dispostos todos os changelogs, tudo o que foi mudado, por que, razão etc de forma extremamente documentada

## 2026-10-08 — Mais 10 prédios da QE 40

Detalhes em `docs/QUALIDADE_GERACAO.md` (§97).

1. **Registro** (783 entradas): QE 40 CJ D, F, J, M e N.
2. **Método**: com a janela do Chrome em 591 px de altura, o campo
   horizontal do Street View com `fov=100` é 140,1°, e não 136,7°.

## 2026-10-08 — Mais 22 prédios do Polo e da QE 40

Detalhes em `docs/QUALIDADE_GERACAO.md` (§96).

1. **Registro** (773 entradas): Polo de Modas Ruas 2, 3, 5, 7, 12, 15,
   17, 19, 20 e 24 (entre eles o Edifício Mirante do Parque e o Edifício
   Marta) e QE 40 CJ Q e CJ R. A Rua 15 Lote 64 foi confirmada pelo
   letreiro da pizzaria.
2. **Varandas**: dois prédios a mais com o parapeito de alvenaria do §92.

## 2026-10-08 — Mais 25 lotes residenciais; o cinza médio

Detalhes em `docs/QUALIDADE_GERACAO.md` (§95).

1. **Registro** (751 entradas): 25 lotes residenciais e mistos, a maioria
   na QE 38 e nas QE 19 a 50.
2. **Cor** (chave 8κ de `DEFINED_COLORS`): o cinza médio neutro vai para a
   pedra, e não mais para o prismarinho verde-azulado. Mudam só três cores
   do registro (dois grafites e o cinza-chumbo novo). O teste das cores
   declaradas ganhou o cinza-chumbo e o azul-marinho.
3. **Fontes**: as 16 observações feitas em 07/10 e juntadas em 08/10 levam
   a data de leitura de 07/10.

## 2026-10-07 — Mais 32 casas e prédios de lote residencial

Detalhes em `docs/QUALIDADE_GERACAO.md` (§94).

1. **Registro** (726 entradas): 32 lotes residenciais e mistos das QI e QE
   do Guará I e das QE 13 a 34 do Guará II, entre eles o Residencial
   V.M.B. (QI 7 CJ R Lote 75), confirmado pelo letreiro.
2. **Cadastro contra foto**: nas casas, a foto mostra muitas vezes um
   pavimento a menos que o cadastro; três lotes ficaram de fora por
   divergência ou ambiguidade e estão listados na seção.

## 2026-10-07 — O comércio local do Guará I e as casas que viraram prédio: mais 26

Detalhes em `docs/QUALIDADE_GERACAO.md` (§93).

1. **Registro** (694 entradas): 17 prédios do comércio local das QI do
   Guará I (QI 1, 3, 4, 10, 11, 14, 16, 18 e 22) e 9 lotes residenciais
   (RO) com prédio de 3 a 5 pavimentos, entre eles o Edifício Ampla (QE 30
   CJ T), confirmado pelo letreiro.
2. **Método**: o plano de panos passa a aceitar outra lista de alvos
   (`ALVOS=ro.json`), para os 95 lotes RO de 4 pavimentos ou mais que
   ninguém tinha olhado.
3. **Correção**: o Supermercados Veredas (QI 10 Bloco A) perdeu o
   `faixas_em = vaos`, que deixava a fachada quase toda azul-marinho.

## 2026-10-07 — Mais 54 prédios do Polo, da QE 40 e da EQ 42/44; parapeito de alvenaria; azul-marinho

Detalhes em `docs/QUALIDADE_GERACAO.md` (§92).

1. **Registro** (668 entradas): Polo de Modas Ruas 18, 10, 11, 17, 8, 24 e
   5; QE 40 CJ N, M, F, Q, I, J e Lote 1; EQ 42/44 CJ A. Sete deles eram
   observações da rodada anterior que tinham ficado fora da junção.
2. **Varandas** (`generate_tower_balconies`): novo guarda-corpo
   `alvenaria`, na cor da parede, para as sacadas de parapeito cheio.
   Teste `registry_balcony_rails_are_known`.
3. **Cor** (chave 8ι de `DEFINED_COLORS`): a pastilha azul-marinho vai para
   a terracota azul, e não mais para o concreto cinza ou o azul-royal. Só
   duas entradas mudam de bloco.
4. **Fontes**: a data de leitura das entradas do §85 ao §89 dizia
   05/10/2026; foi corrigida para 06/10 e 07/10/2026 (208 fontes).
5. **Método**: quando o link do pano cai numa foto de usuário, pedir o
   ponto 15 a 20 m adiante na rua devolve o pano do carro.

## 2026-10-07 — A faixa só na ponta; SGCV Lote 13 e AE 2 Lote E

Detalhes em `docs/QUALIDADE_GERACAO.md` (§91).

1. **Fachada** (`FaixasEm::Pontas`, `buildings.rs`): novo valor
   `faixas_em = "pontas"`, com uma só faixa vertical na prumada de cada
   ponta das fachadas compridas, 3 blocos de largura, no lugar da faixa
   periódica. Usado no Duetto e no Sports Club, cuja foto mostra uma faixa
   única na ponta (limite registrado na validação do §90).
2. **Teste** `registry_band_modes_are_known`: todo `faixas_em` do registro
   tem um valor que o gerador lê.
3. **Registro** (614 entradas): SGCV Lote 13 (torre branca com miolo de
   vidro azul, "Vista") e a torre de 24 pavimentos da AE 2 Lote E (creme
   com duas faixas vermelho-tijolo e sacadas de vidro verde, pano de
   05/2026), as duas que tinham ficado de fora no §90.

## 2026-10-07 — As torres da Avenida Contorno e do SGCV: 15 condomínios

Detalhes em `docs/QUALIDADE_GERACAO.md` (§90).

1. **Registro** (612 entradas): Isla Life Style, Olympique, Sports Club,
   Duetto, Liberté Antares, Maestri, Via Boulevard e AE 4 Lote C/D (em
   obra) na Avenida Contorno; Venice Park, Lote 11 e Jade Hotel no SGCV;
   Edifício Valentina (QE 46), Portal do Parque I (QE 48), QE 38 AE 3 (em
   obra) e Edifício Consei (QE 31). As torres já vinham separadas pela
   camada Pavimento e agora têm cor, vidro, faixas, palmeiras e o interior
   de torre com elevadores.
2. **Lazer**: as piscinas e quadras desses condomínios passam a contar nos
   lotes do registro (90/90 piscinas, 51/52 quadras).

## 2026-10-07 — Mais 16 prédios do Polo e da QE 40

Detalhes em `docs/QUALIDADE_GERACAO.md` (§89).

1. **Registro** (597 entradas): Ruas 13, 16, 14 e 7 do Polo de Modas e QE
   40 CJ D, M, C (Edifício Manancial II) e E.
2. **Método**: um letreiro ("Rua 14 Lote 01") mostrou que duas vistas
   pedidas a 3 m uma da outra foram servidas por panos diferentes. A
   posição do pano servido é lida em cada vista.

## 2026-10-07 — A frente cega dos prédios de lote estreito; mais 32 prédios; Rua 21 Lote 46

Detalhes em `docs/QUALIDADE_GERACAO.md` (§88).

1. **Correção** (`bloco_residencial::lados_longos_encostados`,
   `buildings.rs`): no prédio de lote estreito (Polo, QE 40), os lados
   compridos são paredes-meias, e a planta do bloco do Guará I deixava a
   frente para a rua cega. 4 de 20 prédios da amostra não tinham vidro
   nenhum. Quando a maior parte das fachadas compridas é parede-meia, a
   fachada usa o padrão procedural nas paredes livres. A frente desses
   prédios foi de 0% para 14–15% de vidro.
2. **Registro** (581 entradas): 32 prédios dos blocos comerciais do Guará I
   (QIs 4, 7, 9 e 16), da QELC, da QE 38, da QE 40 (CJ J, Q, R) e das Ruas
   9, 15, 19, 21 e 22 do Polo.
3. **Correção do §81**: a Rua 21 Lote 46 é o prédio branco de 8 pavimentos
   do restaurante, e não o ocre, que é o Lote 44.
4. **Cor**: verde-limão → concreto lima (chave 8θ); mudaram 2 cores.
5. **Teste**: `lote_estreito_com_lados_encostados_deixa_a_planta`.

## 2026-10-06 — EQ 42/44 e o resto da QE 40: mais 40 prédios

Detalhes em `docs/QUALIDADE_GERACAO.md` (§87).

1. **Registro** (549 entradas): os 16 prédios estreitos da EQ 42/44
   Conjunto A (Street View 06/2026), 18 da QE 40 (Conjuntos J, D, I, Q, E)
   e 6 das Ruas 12, 17 e 11 do Polo. Mais uma obra em tijolo (Rua 12 Lote
   19) e uma faixa verde de laje (Rua 11 Lote 30).
2. **Confirmações**: o número "24" pintado na fachada, o nome do pano
   ("34 QE 40 Conj. J") com o sobrado de 2 pavimentos do cadastro, e o
   letreiro "QE 40 CONJ I LOTE 16 LOJA 04", que confirma por outra fonte
   um prédio já identificado.

## 2026-10-06 — Mais 61 prédios do Polo e da QE 40; o pano servido; azul-acinzentado

Detalhes em `docs/QUALIDADE_GERACAO.md` (§86).

1. **Registro** (509 entradas): 61 prédios das Ruas 1, 3, 4, 7, 10, 14,
   16 e 22 do Polo e dos Conjuntos F, H, N e Q da QE 40, com faixas de
   laje e peles de vidro onde observadas.
2. **Método**: o Street View serve o pano mais perto do ponto pedido (até
   25 m de diferença). A identificação passou a usar a posição da URL. As
   7 vistas afetadas foram refeitas e continuaram certas.
3. **Cor**: azul-acinzentado → argila (chave 8η). Mudaram 2 cores, entre
   elas as caixas de escada do Edifício Belize (QI 23).

## 2026-10-06 — Polo de Modas: mais 59 prédios; quatro chaves de cor; obras em tijolo

Detalhes em `docs/QUALIDADE_GERACAO.md` (§85).

1. **Registro** (448 entradas): mais 59 prédios das Ruas 20, 18, 21, 5, 17
   e 11 do Polo de Modas (Street View 05/2026), com cor e térreo. 8 têm
   faixa de laje, 2 obras de tijolo aparente estão marcadas como
   inacabadas, e a pele de vidro da Rua 20 Lote 27 tem janela em faixa azul.
2. **Cores** (`block_definitions.rs`): verde-petróleo → concreto ciano;
   azul-claro → argila; verde-menta → cobre oxidado; verde-limão claro →
   tijolo de pedra do fim. Das 457 cores, mudaram 8, todas para o matiz
   descrito na fonte (entre elas o Saint Etienne, "verde-água").

## 2026-10-06 — Paredes-meias: empena cega onde o prédio encosta no do lote vizinho

Detalhes em `docs/QUALIDADE_GERACAO.md` (§84).

1. **Cadastro** (`geojson_provider::party_walls`): os trechos do contorno
   de edificações e projeções a até 0,5 m da edificação de outro lote (CIU
   diferente) viram paredes-meias (tag `gdf:paredes_meias`, em blocos do
   mundo). Ficam de fora: a vizinha sem CIU, a vizinha de geometria
   aproximada e o prédio de 1.500 m² ou mais (a envoltória das torres do
   Guará II). No Guará, 27.726 edificações e projeções, com 82.108 trechos.
2. **Desenho** (`buildings.rs`): na parede-meia não vai janela, vitrine,
   faixa, varanda, veneziana nem peitoril, e a porta e o portão vão para
   outro trecho. Base: as fotos do Polo de Modas e o art. 1.301 do Código
   Civil (nada de janela a menos de 1,5 m do terreno vizinho).
3. **Medida**: na amostra de 30 prédios, as arestas coladas foram de 12,5%
   para 2,3% de vidro; as livres ficaram em 14%.
4. **Teste**: `party_walls_are_the_edges_touching_another_lot`.

## 2026-10-05 — Faixas de cor na laje; a obra parada; mais 7 prédios da QE 40

Detalhes em `docs/QUALIDADE_GERACAO.md` (§83).

1. **Faixas** (`data/condominios_guara.json`): 10 prédios do §82 com
   faixas horizontais de outra cor (frisos vermelhos ou azuis, pastilha
   azul-escura, faixas brancas ou salmão, molduras laranja) passam a ter
   `cor_lajes`, a faixa na laje de cada pavimento.
2. **Obra parada** (`condominios.rs`, `buildings.rs`): `torres.inacabado`
   deixa os vãos abertos (o bloco de janela é AR), tira o interior e põe
   teia no lugar da luz do teto. Vale para a Rua 12 Lote 14 do Polo de
   Modas, um prédio de 7 pavimentos em reboco cru.
3. **Registro**: mais 7 prédios da QE 40 (CJ M, K e I), 389 entradas.
4. **Teste**: a marca de obra parada chega à edificação e à projeção.

## 2026-10-05 — Polo de Modas e QE 40: 97 prédios observados; a fachada da frente na tela

Detalhes em `docs/QUALIDADE_GERACAO.md` (§82).

1. **Registro** (`data/condominios_guara.json`, 382 entradas): 97 prédios
   observados no Street View, com cor e térreo e uma fonte cada (pano,
   rumo, posição na tela, data da foto). São das Ruas 24, 15 e 12 do Polo
   de Modas e dos Conjuntos D, J e R da QE 40. 85 têm loja no térreo e 8
   não têm; nestes 8, o registro desfaz a regra do bairro do §81.
2. **Correção do §81**: o prédio de pastilha azul do CJ R era o Lote 22,
   não o 23. O Lote 23 é o ocre de janelas em arco. A identificação passou
   a usar a fachada da frente na tela e a conferir os pavimentos dos
   vizinhos. Os outros 12 prédios do §81 foram conferidos e estão certos.
3. **Cores** (`block_definitions.rs`): duas chaves novas. Grafite →
   concreto cinza (antes saía em grama); laranja de pintura → terracota
   laranja (antes, tijolo). Das 425 cores do registro, só essas duas
   mudaram de bloco.

## 2026-10-05 — Cerca viva e alambrado do cadastro; palmeiras dos lotes sem grade; térreo de lojas no Polo de Modas e na QE 40

Detalhes em `docs/QUALIDADE_GERACAO.md` (§81).

1. **`cm_tipo` 5** (conferido no Street View): OUTROS → cerca viva; METAL →
   alambrado de arame (fora da cor das grades e das palmeiras).
2. **Palmeiras**: lote sem grade de frente nem jardim → ao longo da divisa
   que dá para a via (3 m para fora no lote-projeção, 2 m para dentro no
   lote de verdade). Canteiro não vai para a calçada, salvo a palmeira
   plantada dentro da grade.
3. **Polo de Modas e QE 40**: amostra de 12 prédios (10 com lojas no
   térreo); regra do bairro dá térreo de lojas aos prédios de uso misto
   (CSIIR); 15 prédios observados entram no registro (285 entradas), com cor
   e térreo.
4. **Testes**: tipo 5 em `translate_attributes`; fallback e "dentro da
   grade" em `garden_palms_follow_the_lot_gardens`.

## 2026-10-05 — Palmeiras: a que virava acácia; palmeiras na frente de 28 condomínios

Detalhes em `docs/QUALIDADE_GERACAO.md` (§80).

1. **Correção** (`natural.rs`): nó de árvore com `species=palmeira` (ou
   buriti) virava acácia, porque nenhuma regra casava; agora tem porte de
   palmeira. Corrige também a praça do Dolce Vitta (§67).
2. **Palmeiras na frente** (`condominios::garden_palms`): 38 condomínios com
   palmeiras observadas (`palmeiras_no_jardim`); plantadas a 2 m para dentro
   da grade de metal do lote que dá para uma via, a cada 8 m, e nos jardins
   do cadastro do lote. 28 condomínios, cerca de 173 palmeiras.
3. Os jardins e a massa arbórea do cadastro não têm atributo útil (todos
   iguais); fica anotado.

## 2026-10-05 — Muros e grades pelo material do cadastro; cor das grades dos condomínios

Detalhes em `docs/QUALIDADE_GERACAO.md` (§79).

1. **Material do cadastro** (`cm_mat` de `cercas_muros`, antes ignorado):
   28 mil trechos de CONCRETO/ALVENARIA viram muro (`barrier=wall`, reboco,
   2 m, sem concertina, que o cadastro não registra); METAL vira grade;
   MADEIRA, cerca de madeira. Antes tudo era grade de ferro vazada.
   Conferido no Street View (QI 7, QE 2, QE 32).
2. **Cor da grade** (`gradil.cor` no registro): 77 condomínios, extraídos
   das leituras do Street View já registradas, com regra estrita. A grade
   de metal é do lote mais próximo a até 12 m (no Guará I a grade cerca a
   área verde em volta da projeção do bloco). 75 condomínios com grade
   colorida (399 trechos).
3. **Blocos novos**: cercas de carvalho-pálido (branca), mangue (vermelha),
   distorcida (verde/azul) e bétula (bege), ids 280 a 283.
4. **Testes**: `railing_colours_reach_the_lot_fences`, muro/grade/madeira
   em `translate_attributes`.

## 2026-10-05 — Faixa colorida nos vãos ou nos panos cegos; varandas na sala

Detalhes em `docs/QUALIDADE_GERACAO.md` (§78).

1. `torres.faixas_em` (`vaos` | `cegas`) no registro: Guará Master com a cor
   nas prumadas das janelas; Riachuelo com a cor nos panos cegos entre as
   baias brancas (Street View 06/2026). Sem observação, faixa periódica
   (corrige a generalização do §77).
2. Varandas, com planta, na frente do vão da sala; Riachuelo com sacadas de
   grade.

## 2026-10-05 — Janelas pela planta; pérgola no pódio; espelhos d'água; parquinhos do Living e do Ilhas Maurício

Detalhes em `docs/QUALIDADE_GERACAO.md` (§77).

1. **Janelas pela planta** (`bloco_residencial::janela_da_fachada`,
   `buildings.rs`): nos prédios de apartamentos do registro, cada coluna da
   parede externa recebe o vão do cômodo que está atrás dela (sala larga,
   quarto e cozinha médios, serviço e escada estreitos, banheiro com
   basculante alto, circulação e empena do bloco cegas), centrado na frente
   do cômodo. Antes, um vão de 3 × 2 a cada 6 blocos em todo prédio.
2. **Faixa de cor nas prumadas**: com planta, a cor `cor_faixas` vai para a
   coluna dos vãos (varandas empilhadas), e não a um período fixo. Ponta da
   torre do Guará Master: colunas vermelhas recuadas entre panos brancos,
   como no Street View.
3. **Pérgola no pódio** (`leisure=pergola`): cota tirada uma vez no centro,
   na laje do pódio (Resid. Essencial).
4. **Espelho d'água** (`natural=water` + `water=reflecting_pool`): lâmina de
   água com cerca viva; dois no Living Superquadras.
5. **Parquinhos**: Living (27 × 14 m, zoom 21) e um segundo no Ilhas
   Maurício; o "parquinho" da Via Blanc era a piscina na sombra (retirado).
6. **Comparação com o Street View**: o `90y` da URL é o campo de visão
   vertical (129° na horizontal numa tela 1366 × 647).

## 2026-10-05 — Piso urbano sob o lazer de condomínio; SGCV e SMAS; solários com guarda-sóis

Detalhes em `docs/QUALIDADE_GERACAO.md` (§76).

1. **Quadra, parquinho e solário de condomínio** (`leisure.rs`): o piso
   urbano do lote (`POLISHED_ANDESITE`) não bloqueia mais o preenchimento e
   é sobrescrito. Metade da quadra 4836 do Prime saía em pedra. Fora dos
   lotes do registro, o bloqueio continua protegendo as calçadas. Quadras
   com a cor registrada: 38 de 38.
2. **Medidor de cor**: ignora linhas, alambrado, faixa lateral e garrafão.
3. **SGCV e SMAS**: o Google Maps trava sobre as torres do SGCV; o
   levantamento usou a ortofoto. Parquinho vermelho no Ilhas Maurício; nada
   distinguível no Prime e no Living. Via Blanc continua incerto.
4. **Solário** (`leisure=sunbathing`, item `deck` no registro): deque ou
   piso de pedra com guarda-sóis (haste e copa de lã 3 × 3 nas cores
   registradas), na laje quando sobre o embasamento. Guará Master: quatro
   guarda-sóis laranja (a primeira leitura, oito, contava as sombras).
5. **Não feito**: pérgolas sobre pódio (pilaretes atravessariam a garagem).

## 2026-10-04 — Piscinas em anel, envoltórias sem CIU, mureta na beira da laje; parquinhos e quadras dos condomínios

Detalhes em `docs/QUALIDADE_GERACAO.md` (§75).

1. **Piscinas em anel** (`data_processing.rs`, `leisure.rs`): toda relação
   `leisure` vai para o `leisure.rs`; piscina multipolígono é desenhada com
   o furo (`scanline_fill_complex`). As 3 piscinas com furo do cadastro (o
   canal do Ilhas Maurício) não eram desenhadas. Piscinas dos lotes do
   registro: 70 de 70.
2. **Envoltórias sem `ed_ciu`** (`plan_projections`): o CIU vem das
   projeções dentro da envoltória (o mais frequente) ou do lote que contém
   o centroide. Mais envoltórias maciças trocadas pelas torres reais, entre
   elas as duas da QI 25 que cobriam as quadras 3058 e 6447.
3. **Mureta da piscina**: onde a laje acaba, a própria célula vira a borda
   de concreto, em vez de uma mureta pendurada no vizinho sem apoio.
4. **Levantamento pela imagem do Google Maps** (zoom 20, cadastro
   sobreposto para medir o deslocamento): 8 parquinhos, 2 quadras novas sem
   feição no cadastro, 1 quadra que virou parquinho (Milão), 1 de saibro
   (Jornalistas) e 7 cores revistas pela imagem de 2026.
5. **Registro**: item `quadra`, `uso: parquinho`, cor `saibro`, pisos
   `teal` e `multicor`.
6. **Parquinho de condomínio** (`parquinho_condominio`): torre com
   plataforma, cobertura e escorregador, e balanço quando há comprimento,
   na laje quando o parquinho está sobre o embasamento.
7. **Testes novos**: `envelope_without_ciu_takes_the_lot_ciu`,
   `envelope_without_ciu_follows_its_projections`, asserções de
   parquinho/saibro e de cores dos itens de lazer.

## 2026-10-04 — Ids estáveis no GeoJSON; cor das quadras dos condomínios pela ortofoto

Detalhes em `docs/QUALIDADE_GERACAO.md` (§74).

1. **Ids estáveis** (`geojson_provider.rs`): a feição do GeoJSON leva o id do
   seu índice no arquivo (`GEOJSON_ID_BASE + índice`), e as derivadas
   numeram depois do fim do arquivo. Antes, o id contava as feições
   emitidas, e qualquer feição a mais ou a menos mudava o estilo dos prédios
   e as árvores sorteadas por id no bairro inteiro. Custo único: estilos e
   árvores sorteados mudam uma vez (v61). Prova: no v62, que só muda a cor
   de 36 quadras, os defeitos saem idênticos aos do v61.
2. **Cor das quadras** (`data/condominios_guara.json`): 35 quadras de 31
   condomínios (verde 16, azul 10, laranja 3, vermelha 2, concreto 3,
   azul-claro 1), lidas na ortofoto do GDF de 2021 com o contorno do
   cadastro sobreposto (o Google Maps fica ~10 m deslocado). 13 ficaram de
   fora (sombra, areia, campo sintético, contorno sobre outra coisa).
3. **`leisure.rs`:** piso acrílico `light_blue` e `gray` (quadra sem
   pintura). Teste novo: `registry_court_colours_are_known`.

## 2026-10-04 — Piscinas e quadras sobre a laje; projeções empilhadas por coluna (fim de três monólitos)

Detalhes em `docs/QUALIDADE_GERACAO.md` (§73).

1. **Lazer na laje** (`leisure.rs`): piscina ou quadra dentro da planta de
   um prédio (67 das 70 piscinas dos lotes do registro) vai para a laje
   descoberta do embasamento (`laje_descoberta`: o bloco sólido mais alto
   até 16 acima do chão, com céu aberto) e não fica mais presa sob a laje.
   A água e o piso sobrescrevem a laje (lista negra vazia), e a piscina
   ganha fundo e mureta de concreto onde a laje acaba.
2. **Quadras** (`sports.rs`): marcação, traves, tabelas, redes, rampas e
   postes usam a mesma cota (`piso`). Na laje, o alambrado é traçado na cota
   do piso (`place_fence_on_slab`), e não no chão da garagem.
3. **Projeções por coluna** (`geojson_provider::stack_plan_by_column`):
   cada projeção da camada Pavimento começa sobre as que a sustentam, e não
   sobre a mais alta da camada de baixo em todo o lote. O Prime Residence
   Park Sul (19.020 m²), o Superquadra Atlântica e o Jardins Life deixam de
   ser blocos maciços do tamanho do lote (o empilhamento global dava 22
   pavimentos contra 13 no Prime). Em 14 lotes, casas de máquinas deixam de
   flutuar até 9 pavimentos acima da torre.
4. **Piscina de cobertura:** até 40 m², dentro de torre, vai para o terraço
   do topo (vista aérea do Prime). A laje do embasamento é procurada até 16
   blocos (pódio do Resid. Essencial).
5. **Só nos lotes do registro:** piscina e quadra recebem a marca do
   condomínio por `pi_ciu`/`cq_ciu` e só elas vão para a laje. Fora, a
   piscina desalinhada para dentro de uma casa iria para o telhado.
6. **Medida** (mundo inteiro, piscinas e quadras dos 270 lotes): piscinas de
   11 para **69 de 70** e quadras de 26 para **44 de 45**. A quadra que falta
   fica sob uma torre; a piscina, uma faixa de 27 m², não foi resolvida.
   Defeitos: `buraco` 1.496 → 1.486, `piso_flutuando` +92, `tronco_em_piso`
   +3 (árvores de rua: deslocamento dos ids sequenciais do GeoJSON, que
   sorteiam estilo e vegetação; ids estáveis ficam para a próxima rodada).
7. **Blocos de 31 m (G e S):** padrão de letras do cadastro (A/O 40 m;
   E/H/P/T 70 m; G/S 31 m) e 7 anúncios (mediana 48 m²). A tipologia de
   corredor central com 6 apartamentos foi testada e rejeitada: cozinha e
   banheiro não cabem, e a escada corta o apartamento do meio. A regra
   continua 21% abaixo da mediana (anotado).
8. **Torres:** Via Verano conferida (64–90 m² nos anúncios, contra 77 no
   modelo); Via Blanc sem anúncio.
9. **Testes novos:** `laje_descoberta_acha_o_embasamento_e_recusa_a_torre`,
   `side_by_side_towers_stack_by_column` e as asserções de piscina e quadra
   em `towers_shops_and_portico_get_their_tags`.

## 2026-10-03 — Andar-tipo das torres do Guará II (núcleos com escada e dois elevadores)

Detalhes em `docs/QUALIDADE_GERACAO.md` (§72).

1. **Torres** (prédios do registro com mais de 5 cotas de laje): andar
   desenhado no eixo da torre, com núcleos de escada, hall e **dois poços de
   elevador** (630 kg, o caso documentado da QE 38), cada um servindo 4
   apartamentos; torres com mais de 26 m de profundidade têm duas fileiras de
   núcleos. O apartamento é o mesmo dos blocos, com um corredor de entrada a
   partir do núcleo.
2. **Projeção acima do térreo:** o primeiro andar da projeção (camada
   "Pavimento") passa a ter apartamentos, e a escada e os elevadores descem
   até o piso do térreo (`min_level_to_offset`, agora `pub(crate)`).
3. **Fontes:** 72 anúncios das QIs 23–33 e da QE 38 (elevador em todas as
   quadras; "2 elevadores, 8 pessoas/630 kg"; 48–104 m²) e as projeções do
   cadastro. A divisão interna das torres não vem de planta (anotado).
4. **Teste novo:** `towers_get_cores_with_two_lifts_and_documented_units`.
5. **Correção:** o degrau da escada estava virado para o lado contrário ao
   da subida.

## 2026-10-03 — Andar-tipo dos blocos do Guará I (sem elevador, 4 apartamentos por escada); 270 condomínios

Detalhes em `docs/QUALIDADE_GERACAO.md` (complemento do §70 e §71).

1. **Registro:** de 238 para 270 entradas — QI 31, QI 33, QE 38, SGCV, SMAS e
   os blocos do Guará I que faltavam, vistos de outro ponto. Chaves de cor
   novas: azul-acinzentado médio e verde-garrafa (este cairia na grama).
2. **Interior dos blocos baixos** (`subprocessor/bloco_residencial.rs`, novo):
   andar desenhado no eixo do próprio bloco, uma escada a cada 19,8 m, 4
   apartamentos por andar em cada escada, cada um com sala, 2 ou 3 quartos,
   circulação, cozinha, banheiro, serviço e (quando cabe) dependência;
   escada de um lance por andar; **sem elevador**. Antes, o andar inteiro era
   um apartamento só, com núcleo de elevador, alinhado à grade do mundo.
3. **Fontes:** 53 anúncios das QIs 1–22 (DFimóveis, 03/10/2026) — sem
   elevador (3 explícitos, nenhum contrário), 3 andares de apartamentos, 4
   unidades por andar em 13 de 17, 43–72 m² úteis — e as dimensões de 147
   blocos no cadastro (13–15 m de profundidade; 31, 40 e 70 m de
   comprimento). O modelo acerta os blocos de 40 e 70 m e subestima os de
   31 m (anotado).
4. **Testes novos:** `standard_blocks_get_documented_units` e
   `every_unit_has_its_rooms_and_a_door_to_the_stair`.

## 2026-10-03 — QELC QE 3 e QE 4, torres do Guará II (238 condomínios); a grama numa fachada

Detalhes em `docs/QUALIDADE_GERACAO.md` (§70).

1. **Registro:** de 184 para 238 entradas — QELC QE 3 e QE 4, Vila
   Tecnológica, e as torres do Guará II nas QIs 23, 25, 27 e 29. Vidro verde
   nas torres novas; varandas de vidro na Superquadra Atlântica e no Up
   Life. Quando a placa diverge do cadastro (QI 25 Lote 2: "Res Santorini" ×
   "Edifício Guará Master"), a entrada leva os dois nomes.
2. **Tabela de cores:** o marrom-escuro das sacadas do Resid. Monalisa caía
   na chave técnica da vegetação e sairia em bloco de grama. Quatro chaves
   novas (marrom-escuro, cinza-médio de pastilha, salmão forte, roxo-lilás);
   o cinza-médio corrige também o QELC QE 2 Bl B7, commitado em prismarinha.
3. **Teste novo** `registry_colours_never_map_to_ground_blocks`: percorre o
   registro e falha se alguma cor cair na grama; o teste de cores passa a
   cobrir 26.
4. **Navegador:** o Chrome travava ao capturar a tela; o QE 3 Bl A2 a A7
   foram vistos pela miniatura estática do panorama (anotado na fonte). A QI
   31 em diante fica para a próxima rodada.

## 2026-10-03 — Levantamento dos blocos RE 3 (184 condomínios); tabela de cores revista

Detalhes em `docs/QUALIDADE_GERACAO.md` (§69).

1. **Registro de condomínios** (`data/condominios_guara.json`): de 18 para
   184 entradas, cada uma observada no Street View com a fonte anotada (data,
   rótulo do panorama, ponto e rumo): QIs 1 a 22 do Guará I, QEs 1, 2, 3, 4,
   7, 18 e 20 com vista razoável, QELC QE 1 e QE 2 e o começo da QE 3. Cor de fachada em todas;
   prumadas (57), faixa de laje (29), janela em faixa (36), pilotis (42),
   vidro azul (16). Blocos sem imagem, vistos de longe, borrados ou de rótulo
   ambíguo ficaram de fora, com o motivo no §69.
2. **Tabela de cores** (`block_definitions::DEFINED_COLORS`): com a cor
   determinística do §65, as entradas 4, 5 e 9 davam blocos de textura longe
   da chave (o cinza virava terracota cinza, que é marrom-escura; o
   amarelo-pastel virava ocre). A 1ª opção agora é a de textura mais
   próxima. Entraram 15 chaves novas (cinza-claro, azul e azul-cobalto,
   verde-sálvia e verde-escuro, mostarda, tijolo aparente, off-white, bege
   médio, marrom-acinzentado, salmão e rosa, vermelho vivo, oliva, amarelo
   vivo), cada uma com o bloco de origem.
3. **Rejeitado:** casar a cor direto pela textura média (RGB, redmean,
   CIELAB) — a paleta esparsa manda a malva para o cinza e os cremes para o
   quartzo.
4. **Teste:** `declared_colours_map_to_one_block` com 20 cores.

## 2026-10-03 — Lazer do Dolce Vitta posicionado; blocos do Guará I

Detalhes em `docs/QUALIDADE_GERACAO.md` (§67–§68).

1. **Dolce Vitta:** parquinho (piso emborrachado cinza), pérgola de madeira
   vazada e estacionamento sul, posicionados na imagem aérea do Google
   georreferenciada pela quadra e pela piscina do cadastro (0,1407 m/px,
   rotação −0,65°); o estacionamento também na ortofoto do GDF de 2021.
2. **Blocos do Guará I** (Street View 06/2024 e 06/2026): QI 16 Bl E e Bl H,
   QI 20 Bl S, QI 2 Bl S, QELC QE 3 Bl B11 no registro. Recursos novos no
   motor: pilotis (térreo aberto sobre pilares), faixa de laje na cor
   observada, janela em faixa com peitoril, cor do vidro.
3. **Cores observadas na tabela:** pastilha verde-sálvia, malva, cerâmica
   bege e marrom-chocolate de moldura, que caíam em entradas erradas.
4. **Levantamento:** 284 blocos RE 3 de 3+ pavimentos listados com ponto e
   rumo de Street View, para as próximas rodadas.

## 2026-10-03 — Dolce Vitta: varandas, guarita, cerca viva, praça e quadra

Detalhes em `docs/QUALIDADE_GERACAO.md` (§66).

- Varandas empilhadas de torre com guarda-corpo de vidro
  (`pincelism:varandas`, `buildings::generate_tower_balconies`).
- Guarita envidraçada e piso de bloquete sob todo pórtico.
- Cerca viva no lugar do canteiro marcado no registro (`barrier=hedge`).
- Praça do lazer: palmeiras no vão entre a piscina e a quadra do cadastro
  (posição aproximada; `condominios::praca_palms`).
- Quadra pintada: `surface=acrylic` + `surface:colour` (vermelha no Dolce
  Vitta).
- A distância das lojas à avenida estava certa: era a perspectiva do render.

## 2026-10-03 — Condomínios: registro curado e o Dolce Vitta

Detalhes em `docs/QUALIDADE_GERACAO.md` (Parte XIV, §65).

1. **Registro curado de condomínios** (`data/condominios_guara.json`,
   `providers::condominios`): fatos observados (Street View, satélite,
   anúncio), com fonte e data, ligados ao cadastro do GDF por CIU e
   `objectid`. Primeira entrada: Residencial Dolce Vitta.
2. **Dolce Vitta:** torres bege com faixas verticais em terracota, faixa de
   lojas com vitrine e laje plana ao longo da Av. Contorno, pórtico de
   concreto de ~7 m na entrada (antes: torres cinza uniformes, lojas como
   prédio residencial de telha, sem pórtico).
3. **Motor** (`buildings.rs`): faixas verticais de fachada do térreo ao topo
   (`pincelism:cor_faixas`); pórtico de concreto maciço
   (`pincelism:portico`).
4. **Determinismo** (`block_definitions.rs`, `buildings.rs`): cor declarada
   vira sempre o mesmo bloco, e a parede `Default` e a de castelo usam o
   gerador do prédio. Antes, `rand::rng()` mudava o bloco a cada geração e
   a cada parte do prédio. Duas gerações do mesmo recorte saem idênticas.
5. **Tipologia levantada:** RE 3 (334 lotes de apartamentos: blocos de
   15,5 m no Guará I, torres de 43,5 m no Guará II) e RE 2 (36 condomínios
   horizontais no Park Way), pelo código de uso da LUOS nos lotes.

## 2026-10-02 — Via de largura variável

Detalhes em `docs/QUALIDADE_GERACAO.md` (§64).

- O motor aceita largura única (padrão) e também perfil de leito: a largura
  de cada lado varia ao longo da via (`highways::RoadProfile`, tag
  `pincelism:perfil_leito`). O perfil vem das calçadas do cadastro
  (`geojson_provider::road_profile`), em 501 eixos com bolsões ou
  estreitamentos.
- Nos pontos de bolsão, o erro da largura do asfalto cai de 4,3 m para
  1,7 m (mediana), e o descentramento de 1,40 m para 0,74 m.

## 2026-10-02 — Eixo recentrado entre as calçadas

Detalhes em `docs/QUALIDADE_GERACAO.md` (§63).

- `geojson_provider::measured_road_widths` também mede o desvio do eixo em
  relação ao meio do vão entre as calçadas do cadastro. Entre 0,5 e 3 m, o
  eixo é deslocado para o meio (369 eixos). Descentramento do asfalto no
  mundo: mediana 0,50 → 0,45 m, p90 2,40 → 2,17 m; muros do cadastro com
  barreira 89,5% → 90,5%.
- Limite: via com bolsões alternados (largura variável) continua com
  largura e eixo únicos.

## 2026-10-02 — Largura das ruas medida no cadastro; muros do cadastro sobre a calçada

Detalhes em `docs/QUALIDADE_GERACAO.md` (§62).

1. **Largura medida** (`geojson_provider::measured_road_widths`): a largura
   do leito de cada eixo do GDF é medida entre as calçadas do cadastro e
   vai para `width` (1.750 eixos). Nas ruas de 2 faixas, o erro absoluto
   mediano da largura de asfalto cai de 2,3 m para 0,9 m.
2. **`width` sem o bloco a mais** (`highways.rs`): a pista tem `w × 1,33`
   blocos. Sem medida, rua urbana usa só as faixas de 3,5 m
   (`urban_lanes_to_half_width`), sem o acostamento da fórmula das pontes.
3. **Muros do cadastro** (`barriers.rs`): barreira do GDF só é barrada pelo
   leito da via ou pela água. Muros com barreira: 86,6% → 89,5%.
4. **Tentativa rejeitada:** impedir o passeio da via dentro de lotes do GDF.
   Os lotes incluem áreas públicas: a regra cortava um caminho de praça.

## 2026-10-02 — Mata de galeria e árvores de praça

Detalhes em `docs/QUALIDADE_GERACAO.md` (Parte XIII, §60–§61).

1. **Mata de galeria** (`land_cover::GalleryForest`, `tree::gallery_species`):
   a copa observada contínua com um córrego do OSM, até ~100 m do eixo
   medidos pela copa, recebe espécies de mata (copaíba, jatobá, gameleira,
   carvalhos), e não a mistura do Cerrado. A folha de acácia no topo do
   Córrego Guará cai de 41% para 0%. A cobertura de copa não muda.
2. **Copa acompanha o tronco** (`Tree::create_of_type_with_height`): tronco
   mais alto que a copa (copaíba, jatobá, altura medida) levanta a copa; galho
   e graveto não passam do topo. Madeira no topo da galeria: 8,7% → 4,6%.
3. **Árvores de praça em chão de terra** (`tree::tree_pit_ok`): sob copa
   observada profunda, o tronco pode sair de piso de pedestre (praça que o
   GDF desenha toda como calçada), com chão de terra e folhiço em volta e
   espécie de arborização urbana. Praça da Bandeira: folhas no topo 8% →
   29%. Copa no Guará: IoU 54,6% → 55,2%, mesma precisão.
4. **Medição corrigida** (`audit/world_classes.py`, fora do repositório):
   a raiz das árvores altas apagava o marcador de chão, e a coluna saía da
   conta. A IoU de copa do v41 é 54,6%, não 51,5%.

## 2026-10-02 — Frente dos lotes: garagem coberta atrás da grade

Detalhes em `docs/QUALIDADE_GERACAO.md` (§59).

1. **Frente de lote** (`geojson_provider.rs`, `plan_front_splits`): nas casas
   e sobrados exatos do GDF cuja planta passa do lote, a faixa sobre área
   pública (calçada, recuo) deixa de ser cômodo com parede e janela na
   calçada. Vira cobertura sobre pilares (telha da casa) com grade de ferro
   na aresta da rua; a casa fica com a parte dentro do lote. O que cai em
   lote de outro CIU (35% dos pedaços da faixa: desalinhamento ou casa sobre
   dois lotes) continua no prédio, e aresta junto a lote alheio não vira
   grade. No Guará: 8.107 casas, 8.379 coberturas, 12.656 trechos de grade.
2. **Anéis limpos** (`clean_ring`): a diferença booleana deixava espigões
   de área zero no núcleo da casa, e o rasterizador desenhava a fachada
   antiga de novo, rente ao asfalto, por cima do portão. Colunas de portão
   com grade no recorte da QE 28: 46% → 71%; o maior resíduo é muro do
   cadastro já na mesma linha.
3. **Muros em quintal pavimentado** (`barriers.rs`,
   `WorldEditor::is_road_written_surface`): o andesito polido só barra
   cerca e muro quando é calçada de via, não piso de quintal. O portão da
   frente só é barrado pelo leito da via.

## 2026-10-02 — Pisos em manchas e vias de terra observadas

Detalhes em `docs/QUALIDADE_GERACAO.md` (Parte XII, §56–§57).

1. **Pisos em manchas** (`landuse.rs`, `patch_roll`): os pisos industrial,
   comercial e educacional e a serapilheira da grama passam de sorteio por
   coluna (ruído branco) a manchas de ~7 blocos com bordas deformadas, nas
   mesmas proporções. Vizinhos diferentes no pátio industrial: 41% → 7%.
2. **Vias de terra** (`highways.rs`, `land_cover::band_fractions`): via
   local sem `surface`, sem eixo oficial do GDF e com o piso visível na
   ortofoto ≥ 85% solo é desenhada como terra batida. Nas 120 vias assim, o
   eixo em terra vai de 6% para 87%; o controle não muda.

## 2026-10-02 — Coberturas, marquises, quadras e piscinas do cadastro do GDF

Detalhes em `docs/QUALIDADE_GERACAO.md` (§55).

1. **Camadas novas** (`scripts/fetch_gdf_layers.py`, `geojson_provider.rs`):
   telheiros e marquises viram coberturas sobre pilares com a telha
   observada na ortofoto; piscinas; campos e quadras com o esporte inferido
   do código `cq_tipo`. Telheiros cobertos: 2% → 78%.
2. **Piscina de quintal** (`leisure.rs`): o piso do quintal não bloqueia mais
   a água. Piscinas com água: 14% → 66% da área (o resto é a borda de pedra
   e trechos sob casas).

## 2026-10-02 — Obras adiadas das vias levadas à região de destino

Detalhes em `docs/QUALIDADE_GERACAO.md` (§50, "Aterro levado à região de
destino").

1. `highways::split_by_region` e `data_processing`: aterro e arborização
   pedidos por uma via para uma região posterior são feitos lá, depois das
   vias dela. Antes, viravam escrita de halo e cobriam a pista que a região
   de destino ainda ia desenhar. Aterro sobre pista: 39 → 0 pontos.

## 2026-10-02 — Andares de cima reais nos prédios exatos; feições repetidas do GDF

Detalhes e medição em `docs/QUALIDADE_GERACAO.md` (Parte XI, §53–§54).

1. **Térreo + projeções nos prédios exatos** (`geojson_provider::plan_projections`,
   `buildings.rs`: `STYLE_SEED_TAG`): a edificação exata com projeções
   coerentes vira o térreo (laje plana) e as projeções, os andares de cima,
   com as tags e o estilo do prédio dono. São 6.677 prédios. Planta acima do
   térreo: 98,5% → 63,7% (projeções reais: 61,4%).
2. **Feições repetidas pelo serviço** (`scripts/fetch_gdf_layers.py`,
   `geojson_provider::duplicate_features`): o serviço do GDF devolve 591
   edificações, 219 lotes e 1.217 cercas em dobro (cópias idênticas). A
   cópia sai na curadoria e é ignorada no provedor.

## 2026-10-01 — Torres reais (camada Pavimento) e polígonos de borda

Detalhes e medição em `docs/QUALIDADE_GERACAO.md` (Parte XI, §51–§52).

1. **Projeções de andares do GDF** (`scripts/fetch_gdf_layers.py` novo;
   `providers/geojson_provider.rs`, `providers/mod.rs`): envoltórias de lote
   (`ed_geom_apr = 1`) com projeções completas na camada Pavimento viram as
   torres reais, empilhadas por camada. A semântica de `pv_pav`/`pv_proj`
   troca entre as restituições de 2016 e 2023. A envoltória vira um fantasma
   do merge, que substitui a cópia dela importada no OSM. Foram 375
   envoltórias, entre elas o Park Sul Living, um bloco maciço de 12
   pavimentos sobre 6,2 ha. Área construída fora das torres: 99% → 2,7%.
2. **Recorte que fecha o anel** (`clipping.rs`): o polígono do OSM cortado
   pela borda do mundo virava linha e escapava da deduplicação com o GDF.
   O merge passa a substituir 241 feições a mais.
3. **Investigado e não implementado**: superfície da via pela ortofoto
   (asfalto empoeirado e terra batida se confundem) e a rua de terra da
   SMPW (fora das fontes). O Google Earth/Maps travou a captura do navegador.

## 2026-10-01 — Pontes sem aterro no vão e pilares nas diagonais

Detalhes e medição em `docs/QUALIDADE_GERACAO.md` (Parte X, §50).

1. **Aterro só nas rampas** (`highways.rs`): no vão das pontes (tabuleiro
   na altura cheia), não há mais aterro de pedra e terra do chão ao
   tabuleiro, e nunca sobre o leito de outra via. As passarelas e os
   viadutos sobre a EPTG e a EPIA eram muros atravessando a pista de baixo.
   Aterro no eixo: 47% → 4%; pontos sobre pista: 524 → 54.
2. **Pilares pela distância ao longo da via** (`BRIDGE_PILLAR_STEP`): a fase
   era `(x + z) % 18`, que nas diagonais nunca acerta ou acerta sempre.
   Pontes sem pilar: 13 → 5.
3. **Aterro adiado** (`DeferredRoadWork`, `finish_deferred_road_work`):
   construído depois de todas as vias da região, como a arborização viária,
   para não cobrir a pista de baixo desenhada depois. Pontos sobre pista:
   54 → 39; pontes sem pilar: 5 → 3.

## 2026-10-01 — Janelas em fachadas diagonais

Detalhes e medição em `docs/QUALIDADE_GERACAO.md` (Parte X, §49).

1. **Fase das janelas ao longo da parede** (`buildings.rs`, `along_wall`):
   a coluna de janela, pilar, vitrine, veneziana, floreira e sacada era
   decidida por `(bx + bz) mod 6`, que é constante numa parede diagonal. Com
   o traçado do Guará girado ~45°, a parede inteira virava vidro. Agora a
   fase é o eixo dominante do segmento. Paredes com vidro contínuo: 82,8% →
   0,4%. Vidro na fachada: 36–49% → 18–27%.

## 2026-10-01 — Árvores e pisos que ignoravam a foto

Detalhes e medição em `docs/QUALIDADE_GERACAO.md` (Parte X, §46–§48).

1. **Cerrado procedural sobre savana observada** (`tree.rs`,
   `OBSERVED_SAVANNA_TREE_CHANCE`): só 15% dos sítios de árvore recebem a
   árvore. A copa real, mesmo de arvoreta, já vem da regra da copa
   observada. O sorteio é por sítio, depois do espaçamento; a primeira
   versão, por coluna, quase não teve efeito. Savana da foto → copa: 35% → 17%.
2. **Árvores heurísticas** (`land_cover::allows_heuristic_tree`;
   `highways.rs`, `leisure.rs`, `landuse.rs`): árvore de rua, paisagismo de
   parque, cemitério, campo e pomar só nascem sem observação ou perto (≤ 4
   blocos) de copa observada. `landuse=forest` com observação não sorteia
   árvore. Moita do `natural=scrub` sobre savana observada: 1 em 4.
3. **Lotes pavimentados** (`land_cover::mapped_paved_ground`, `landuse.rs`):
   industrial, comercial, militar, educação e religioso viram grama onde a
   foto mostra vegetação e terra onde mostra solo. Vegetação da foto virando
   pavimento: −25%.

Copa, v22 → v25: IoU 42,4% → 51,4%; precisão 48,8% → 64,8%; recall 76,4% →
71,3% (copa real estreita sem tronco é o resíduo).

## 2026-10-01 — Solo exposto e gramado roçado observados nas áreas mapeadas

Detalhes e medição em `docs/QUALIDADE_GERACAO.md` (Parte IX, §44–§45).

1. **Solo exposto sob áreas mapeadas** (`land_cover.rs`: `mapped_green_ground`;
   `leisure.rs`, `landuse.rs`, `natural.rs`): parques, lotes e jardins
   pintavam grama por cima do latossolo que a ortofoto mostra (lote vago,
   clareira, trilha). Agora a grama de preenchimento vira terra grossa onde a
   superfície observada é solo exposto. O solo da foto que vira terra no
   mundo vai de 30,5% para 64,8%, e a terra do mundo que é solo na foto, de
   65% para 77%.
2. **Gramado roçado** (`landuse.rs`, `natural.rs`,
   `land_cover::MOWED_LAWN_TUFT_PERCENT`): `landuse=grass` e
   `natural=grassland|heath|scrub` desenhavam mato de Cerrado (tufo, arbusto
   seco, musgo, moita) também onde a foto mostra gramado. Ali agora fica só
   tufo esparso (12%). Arbusto seco sobre gramado: 6,2–6,7% → 0–0,5%. IoU
   de copa 41,6% → 42,4%, e a copa do mundo fica igual à da foto.

## 2026-10-01 — Matas mapeadas seguem a cobertura observada

Detalhes e medição em `docs/QUALIDADE_GERACAO.md` (Parte IX, §43).

1. **Mata mapeada sobre cobertura observada** (`element_processing/natural.rs`):
   com ortofoto no ponto, `natural=wood`/`tree_row` (inclusive as 3.145
   massas arbóreas do GDF) não sorteia mais árvores. As árvores são as da
   foto, plantadas pela floresta ambiente, e sobre savana ou campo seco fica
   só capim esparso. Antes, o gramado dentro das matas virava mata fechada
   (o canteiro da EPIA). Dentro das matas, a IoU de copa vai de 57,9 para
   64,8 e o gramado virando copa cai de 90% para 26%. No Guará inteiro, a
   IoU vai de 39,4% para 41,6%. Sem ortofoto, nada muda.
2. **Investigado e descartado**: plantar só no eixo das faixas estreitas de
   copa (IoU de copa 39,4% → 36,8%, e não era a causa da EPIA).

## 2026-10-01 — Relevo pelas curvas de nível oficiais do GDF

Detalhes e validação em `docs/QUALIDADE_GERACAO.md` (Parte VIII, §42).

1. **Curvas de nível de 1 m (2016)** (`providers/curvas_nivel_provider.rs`
   novo, `elevation_data.rs`, `main.rs`, `args.rs`): baixadas do geoportal do
   GDF (paginação conferida, cache em `--cache-dir`) e interpoladas pela
   solução harmônica entre as curvas (multigrade). Ligadas com `--terrain`;
   `--no-gdf-contours` desliga; LiDAR local tem precedência. Chão do Guará
   contra as curvas: RMSE 2,93 m (SRTM) → 0,34 m; validação com curvas
   retiradas: 0,56 m.
2. **Investigado e não implementado**: refino das edificações de geometria
   aproximada pela ortofoto — apagaria ou partiria prédios reais em 3 de 8
   casos aceitos.

## 2026-10-01 — Telhados observados e ortofoto bem registrada

Detalhes, validação e medições em `docs/QUALIDADE_GERACAO.md` (Parte VII,
§38–§41).

1. **Registro da ortofoto** (`providers/ortofoto_provider.rs`): o ImageServer
   do GDF expandia a extensão em latitude quando os pixels pedidos não eram
   quadrados em graus — a cobertura observada saía deslocada em até ~51 m.
   Pixels agora quadrados em graus, e a extensão servida é conferida antes de
   cada ladrilho (divergência > meio pixel recusa a ortofoto). Copa: IoU
   34,5% → 39,4%; solo exposto reproduzido 21% → 30%.
2. **Cor de telhado observada** (`land_cover.rs`, `ground.rs`,
   `buildings.rs`, `block_definitions.rs`): pela fração de pixels cerâmicos no
   miolo do telhado — cerâmica (acácia/tijolo), branco, cinza-claro,
   fibrocimento, cinza-escuro, azul. Validado em 40 casas rotuladas: 84% (3
   classes), 97% (cerâmica × não). Bloco novo `acacia_stairs`.
3. **Telhado plano** (`buildings.rs`): o topo da última laje usa o telhado
   observado.
4. **Bloco residencial alto** (`buildings.rs`): grade de janelas com
   peitoril em vez de faixas de vidro de torre de escritório.

## 2026-09-30 — Vista de cima: cobertura do solo observada na ortofoto do GDF

Detalhes, calibração e medições em `docs/QUALIDADE_GERACAO.md` (Parte VI,
§34–§37). O Guará gerado comparado pixel a pixel com a ortofoto oficial do GDF
(voo 2021, 0,5 m), com o 3D do Google Earth e o Street View de conferência.

1. **Cobertura observada** (`land_cover.rs` e `providers/ortofoto_provider.rs`
   novos; `main.rs`, `args.rs`): a ortofoto do bbox é baixada (com cache) e
   classificada em mata, Cerrado, gramado, campo seco, solo exposto e
   pavimento, numa grade em espaço de blocos. Ligada com `--terrain`;
   `--no-land-cover` desliga.
2. **Floresta ambiente guiada pela foto** (`tree.rs`, `floodfill_cache.rs`,
   `data_processing.rs`): mata onde a foto mostra mata — inclusive em pátio de
   quadra e parque mapeado —, Cerrado onde há Cerrado, nada em gramado, solo e
   pavimento; tronco longe da borda da mancha para a copa fechar no contorno
   real.
3. **Chão** (`data_processing.rs`, `urban_ground.rs`, `landuse.rs`): a
   superfície observada decide (terra, andesito, grama); a heurística urbana
   passa a usar a cobertura construída real (≥ 45% numa janela de 60 m,
   medido na foto); `landuse=residential` não pinta mais grama por cima.
4. **Furos de polígono** (`geojson_provider.rs`, `highways.rs`,
   `amenities.rs`, `data_processing.rs`): calçadas, edificações,
   estacionamentos, jardins e matas do GDF com furo ou em várias partes são
   lidos por inteiro; via-área e estacionamento preenchem respeitando os
   furos.
5. **Campo úmido** (`natural.rs`): capim com musgo, lama e poças esparsas, em
   vez de lama e água em 100% da área.

## 2026-09-30 — Street View: o gerado contra a rua real

Detalhes, metodologia e medições em `docs/QUALIDADE_GERACAO.md` (Parte V,
§28–§33). Sete pontos do Guará comparados com o Google Street View por render
em primeira pessoa do mundo gerado, mais a conferência das ~26 mil edificações
do GDF e uma varredura de todas as colunas de pista. Escala de roleplay: julga-se
estrutura e proporção, não tamanho absoluto.

1. **Gabarito da pista** (`world_editor/mod.rs`): folha, tronco e cerca de
   madeira não ficam nos 6 blocos acima do leito — barrados se chegam depois
   da via (in-core e Halo), limpos quando o leito é gravado depois deles.
2. **Margem de via roçada** (`floodfill_cache.rs`, `tree.rs`,
   `data_processing.rs`): na faixa de domínio (eixo dilatado por classe) a
   floresta ambiente é gramado com árvores soltas, sem sub-bosque nem tronco
   caído.
3. **Árvores de via** (`highways.rs`, `data_processing.rs`): plantadas depois de
   todas as vias da região, fora do leito de qualquer pista e a 6 blocos de
   outra árvore viária (avenidas com pistas paralelas deixam de ter fileiras
   sobre as faixas).
4. **Altura por pavimento** (`buildings.rs`): `building:levels` manda, `height`
   vira pavimentos a 3 m; 4 blocos por pavimento, térreo alto só em prédio de
   3+; lajes, níveis do interior e partes empilhadas na mesma métrica; telhado
   automático de duas águas só até 2 pavimentos; padrões por tipo só sem dado.
5. **Fachada alinhada às lajes** (`buildings.rs`): janelas, faixas, venezianas,
   peitoris e sacadas contados a partir da laje, com peitoril de 1 bloco (antes
   `h % 4` na cota absoluta, vidro do piso ao teto).
6. **Rua de conjunto sem pintura** (`highways.rs`): eixo amarelo e vagas
   marcadas só na coletora (`tertiary`).

## 2026-09-29 — Auditoria do Guará I+II completo: inconsistências entre módulos

Detalhes, medições e verificação em `docs/QUALIDADE_GERACAO.md` (Parte IV,
§21–§27). Com o relevo real funcionando, apareceram defeitos que o chão plano
escondia. Medido no Guará completo antes → depois: buracos na cota do chão
19.448 → 443; asfalto flutuando (amostra) 12.053 → 207.

1. **Linha aérea enterrada** (`data_processing.rs`): `power=line` deixa de
   ganhar duto de cobre subterrâneo; `is_buried_network` decide por
   `location`/túnel/`layer` e pelo tipo (cabo e adutora enterram).
2. **Equipamentos 25 blocos no ar** (`amenities.rs`): 28 escritas com cota
   absoluta passada à API relativa (Y = 2 × chão); todas para `*_absolute`.
3. **Lajes na caixa envolvente** (`world_editor/mod.rs`, `buildings.rs`):
   máscara de escrita = contorno real do prédio durante o interior.
4. **Prédio de encosta flutuando** (`buildings.rs`): embasamento sólido até o
   chão (o ramo de "vão livre" escrevia ar e apagava o chão).
5. **Merge de infraestrutura** (`providers/mod.rs`): estacionamentos, cercas e
   equipamentos deduplicados entre provedores comparando o mesmo tipo de objeto
   e de geometria, com sobreposição real de polígono; cercas com tolerância de
   4 blocos.
6. **Trilho em encosta** (`railways.rs`): aterro por célula até o leito dela.
7. **Árvore cortada pelo estacionamento** (`amenities.rs`): limpa a vegetação
   acima das vagas.

## 2026-09-29 — Vias entre provedores: conflação por linha, pistas duplicadas e sinalização

Terceira rodada, feita no servidor Oracle sobre o trabalho da nuvem. Detalhes,
números medidos e verificação em `docs/QUALIDADE_GERACAO.md` (Parte III, §16–§20).

1. **Merge de linhas** (`providers/mod.rs`): vias, trilhos, cercas e cursos
   d'água são deduplicados por comprimento coberto (≥70% a ≤6 blocos, somando
   todos os trechos aceitos), não por caixa envolvente. No Guará a regra por
   caixa descartava 1.711 vias do OSM que não eram a mesma rua (serviço,
   calçadas, trechos da EPTG/EPIA) e deixava passar 457 duplicatas. A
   duplicata empresta nome/sentido/classe só a quem ela cobre; ponte/túnel do
   OSM substitui o eixo do GDF; tags por nó nunca são herdadas.
2. **Pistas duplicadas** (`highways.rs`): via de mão única não tem canteiro
   nem mureta próprios (o canteiro é o vão entre as duas pistas mapeadas);
   `dual_carriageway` dá canteiro; canteiro soma à largura vinda de
   `lanes`; `kerb=no` deixa a guia rente.
3. **Sinalização** (`highways.rs`): eixo amarelo, divisórias, bordos e zebra
   passam a ser pintados (whitelist = leito da própria via); antes a escrita
   empatava com o leito e era descartada — nenhuma rua tinha eixo.
4. **GDF** (`geojson_provider.rs`): camada curada nunca vira prédio pelo
   fallback (2.317 faixas de passeio e 22 lotes sem uso viravam "prédios");
   `edificacao` é prédio de base; eixo de arruamento traduz faixas, pistas,
   revestimento e meio-fio; calçada construída é área preenchida, em
   andesito/concreto claro.
5. **Toolchain** (`floodfill_cache.rs`): `as_chunks` no lugar de
   `chunks_exact` com tamanho constante.

## 2026-09-29 — Escala de roleplay: metrô, vias, quadras, comércio e auditoria dos providers

Segunda rodada após a geração real do Guará I+II. Detalhes, causa e
verificação em `docs/QUALIDADE_GERACAO.md` (Parte II). Resumo:

1. **Metrô-DF** (`railways.rs`, `stations.rs` novo): túnel/viaduto/superfície
   decididos pelas tags (`tunnel`, `bridge`, `layer`) e não pelo tipo — a
   Linha Verde deixa de ser enterrada; estações e acessos (nós
   `railway=station|subway_entrance`, antes descartados) ganham plataformas
   alinhadas ao trilho, cobertura, placas e poços de acesso; terminais de
   ônibus reutilizam a Rodoviária de `landmarks.rs`; paradas usam o abrigo
   existente; o leito passa a ser contínuo (Bresenham entre os vértices da
   clotoide — antes só os vértices eram pintados e os viadutos de 2 nós da
   Feira/Shopping não existiam).
2. **Vias** (`highways.rs`): asfalto real, largura por `width`/`lanes`,
   `surface` respeitado, faixas (branca tracejada em mão única, dupla amarela
   em duas mãos), meio-fio + calçada, iluminação pública com o poste
   Neoenergia único do motor (`amenities::place_neoenergia_pole`).
3. **Quadras esportivas** (`sports.rs`, `oriented_frame.rs` novos): marcações
   por modalidade em retângulo de área mínima, traves/cestas/redes/rampas,
   alambrado via `barriers`, postes de canto.
4. **Comércio** (`retrieve_data.rs`, `poi_enrichment.rs` novo, `buildings.rs`,
   `amenities.rs`): Overpass passa a baixar `shop/office/craft/healthcare/
   public_transport/sport/playground`; POIs (nós e lojas indoor) injetam uso e
   nome no prédio que os contém antes do dispatch; categoria comercial/
   institucional correta e térreo de vitrine; pátios institucionais
   (`amenity=school|hospital|...` como área) ganham piso e alambrado
   reaproveitando `landuse` e `barriers`.
5. **Providers** (`providers/mod.rs`, `gdf/geojson/gpkg/postgis/osm/pbf`):
   tradutores de atributos preservados; Shapefile GDF passa a projetar com o
   `CoordTransformer` do mundo; `uso_to_tag` impede que lotes virem prédios
   (e substituam os prédios reais do OSM no merge); grupos semânticos
   canônicos (`semantic_group_from_tags`, `railway` → `Railway`).
8. **Merge de provedores** (`providers/mod.rs`): a feature vencedora
   (LiDAR/CityGML, contorno exato) herda as chaves semânticas que não tem da
   feature OSM que substitui (nome, pavimentos, amenity/shop, leaf_type),
   com `merged:source` para a auditoria — a fonte que não sabe o que vê
   deixa de apagar a que sabe.
7. **Árvores × estruturas** (`block_definitions.rs`, `world_editor/mod.rs`,
   `tree.rs`, `highways.rs`): vegetação existente cede a escritores
   estruturais (prédio, via, trilho...) em vez de deixar paredes com buracos;
   a semente da árvore só pega em solo natural (lista positiva); a via limpa
   a copa acima da pista e do passeio. Resolve o caso clássico do LiDAR, que
   não distingue copa de telhado.
6. **Chão × elementos** (`world_editor/mod.rs`, `data_processing.rs`,
   `highways.rs`): o passe de chão por região escrevia a superfície antes
   dos elementos e a escrita padrão é "só se vazio", então asfalto, pisos de
   quadra/pátio/landuse e água eram descartados em silêncio; e `highways`
   misturava Y relativo com absoluto (`ground.max(current_y)`), enterrando
   ruas em terreno positivo e fazendo-as flutuar em terreno negativo.
   Superfície de terreno intocada agora conta como vazia para a primeira
   escrita de elemento; a precedência do elemento (`get_priority`, escada
   refinada: prédio > via > trilho > água > cerca > piso esportivo >
   equipamento > lazer/natural > landuse > place) decide quem repinta o piso
   mesmo entre regiões (o `landuse` da QE 17 chegava pelo Halo antes do
   asfalto das ruas da região vizinha); `paint_y_at` unifica a cota de
   pintura das vias; o canteiro central só é pintado com raio > 0 (antes
   deixava uma linha de grama no eixo de toda via), o eixo recebe asfalto
   quando não há canteiro, o pincel sub-amostra as diagonais para não
   deixar buracos em xadrez no asfalto e as linhas de vaga passam a cada
   7 blocos (≈5,5 m).

## 2026-09-29 — Qualidade da geração: sete defeitos sistêmicos corrigidos

Auditoria de rigor sobre o pipeline inteiro (não sobre um gerador isolado).
Detalhes, causa exata, correção e verificação de cada item em
`docs/QUALIDADE_GERACAO.md`. Resumo:

1. **Merge de provedores** (`providers/mod.rs::resolve_collisions`): descartava
   qualquer feature cujo AABB tocasse outra do mesmo grupo semântico, mesmo da
   mesma fonte — de duas ruas que se cruzam só uma sobrevivia. Agora só
   deduplica ENTRE fontes, por prioridade estrita, com ≥50% de cobertura de
   AABB. Coordenadas negativas passam a usar buckets consistentes.
2. **Terreno plano com `--terrain`** (`ground.rs`, `data_processing.rs`):
   cache de elevação populada com chaves absolutas e consultada com chaves
   relativas ao bbox (que aqui nunca começa em zero). `Ground` agora guarda a
   origem e expõe as duas famílias de consulta; grade única para o mundo
   inteiro (sem fatiamento por região); DEM local e DSM re-baseados para o
   datum do SRTM; `elevation_enabled` só com dado real.
3. **Grade de elevação** (`elevation_data.rs`): dimensões exatas do `XZBBox`;
   amostragem bilinear dos tiles Terrarium via inversa exata do
   `CoordTransformer`; sem corte de percentis (picos reais preservados);
   preenchimento BFS O(N); teto vertical coerente com o escritor (319).
4. **Bordas de região** (`data_processing.rs`, `world_editor/mod.rs`):
   elemento executado na região do canto mínimo do AABB (com margem) em vez
   do centroide — todo vazamento passa a ser "para frente" e nada se perde em
   região já selada; features de provedor executadas uma vez; Halo virou log
   de operações com a semântica do Core (if-absent/whitelist/blacklist/force
   e propriedades preservadas), replayado em ordem após o chão existir.
   Segunda passada no fim da geração: regiões já seladas que ainda receberam
   vazamentos (copas da floresta ambiente na borda oeste/norte — 1,25 M de
   operações medidas no Guará I+II) são relidas do disco, atualizadas e
   regravadas (`flush_pending_halo`/`load_java_region_from_disk`).
5. **Floresta ambiente** (`tree.rs`, `floodfill_cache.rs`): só nasce em
   `GRASS_BLOCK` natural, fora de qualquer área mapeada (bitmap de cobertura
   de uso do solo/lazer/amenidades/natureza/água/prédios) e a >2 blocos de
   prédios — acabou a mata dentro de quadra residencial, campo e pátio.
6. **Spawn** (`main.rs`, `world_utils.rs`, `gui.rs`): Y gravado uma única
   vez, na cota real do terreno + 3, nos dois builds; removidas as duas
   funções de `gui.rs` que sobrescreviam o Y com 150 fixo.
7. **`describe_sources`** concluído (o stub anterior quebrava
   `clippy -D warnings`): todo provedor reporta arquivo/endpoint, logado ao
   iniciar e gravado em `provenance_summary.json` (`dataSources`).

Cobertura de testes nova: `providers::tests` (8), `ground::tests` (7),
`elevation_data::tests` (9), `data_processing::anchor_tests` (5),
`world_editor::halo_tests` (2), `floodfill_cache::mapped_area_tests` (4),
mais a asserção de `dataSources` em `provenance::tests`.

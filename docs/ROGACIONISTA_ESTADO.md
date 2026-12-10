# Colégio Rogacionista (Sede): estado atual

Este documento diz **o que vale hoje**: convenções, fontes, regras, ferramentas e valores em uso. Ele é normativo. Quando ele e o diário discordarem, vale este documento, e a discordância é um erro a corrigir num dos dois.

O diário cronológico, com a evidência de cada decisão, os erros e os métodos rejeitados, fica em [`ROGACIONISTA_VIRTUALIZACAO.md`](ROGACIONISTA_VIRTUALIZACAO.md). As seções do começo do diário ("Fontes", "Medidas", "Pipeline adotado") descrevem a **fase 1** (novembro de 2026: profundidade por IA, poses do Google) e estão superadas.

Última revisão: 09/12/2026 (etapa 3 do modelo celular, parte 2: paredes compartilhadas, quinas, telhado e o resto da casca, com a rodada do `aprofunda.py`; cel46).

## 1. Referencial e convenções

| Item | Valor | Onde está no código |
|---|---|---|
| Eixos do prédio | u para leste girado, v para sul girado, z para cima, em metros. É um referencial de mão esquerda | `geo.py` |
| Rumo do eixo u | 83,1° de bússola, pelo contorno do cadastro do GDF | `geo.AX` |
| Origem de z | piso do térreo no pátio, z = 0 | — |
| Piso a piso | 3,37 m, entre o térreo e o andar de cima. Fontes: pedestais, 18 espelhos de 0,187 m na escada principal, portas e parapeito | `geo.FF` |
| Ângulos da foto | az de −180 a 180, relativo à esfera; rumo de bússola = az + h, com h o rumo da esfera; el positivo para cima | `geo.az_el_de`, `geo.direcao` |
| Pixel equirretangular | x = (az + 180)/360·W, y = (90 − el)/180·H | `geo.foto_px`, `geo.px_foto` |
| Para o glTF/three.js | (leste, cima, −norte). É uma **reflexão** (determinante −1), que inverte o sentido dos triângulos | `geo.W3` |

**Inclinação das fotos.** Cada esfera tem (A, B) em graus, guardados em `data/rogacionista/inclinacao.json`.
- A correção é a rotação ω = (−A, −B, 0), aplicada **exatamente** (Rodrigues) por `geo.nivel_para_foto` e `geo.foto_para_nivel`.
- A forma linear antiga (az + tan(el)(A cos az + B sin az)) é a primeira ordem dessa rotação. Com a maior inclinação gravada, ela erra até 0,11° abaixo de 60° de elevação e até 2,2° perto dos polos.
- A esfera 46 tem valor fixado à mão (A −0,75, B 0,67), marcado `manual` no próprio arquivo, com o medido ao lado. `inclinacao.py` não sobrescreve entradas `manual`.

## 2. Regras de geometria (invariantes)

1. **Uma só biblioteca.** Toda ferramenta ativa importa `tools/rogacionista/geo.py` para:
    - o rumo do eixo;
    - a correção de inclinação, nos dois sentidos;
    - as poses;
    - a conversão de direções e pontos.

   Nenhuma ferramenta copia essas contas. `testa_geo.py` testa a biblioteca e tem uma guarda que falha se reaparecer, nas ferramentas ativas:
    - a fórmula da inclinação copiada;
    - a inclinação da 46 escrita no código;
    - `AX = 83.1`, `radians(83.1)` ou um 83.1 solto.
2. **Regra única de pose** (`geo.pose(e)` → (u, v, h, z)):
    - `poses_entrada.json`, se a esfera estiver nele;
    - senão `ajuste_patio.json` (u, v, h), com z = 5,12 para o mezanino (43 a 48) e 1,75 para o resto.

   `geo.pose_teste(e)` aceita `POSES=arquivo.json` no ambiente, só para teste de hipótese. `poses_finais.json` e `esferas.csv` são da fase 1 e nenhuma ferramenta ativa os lê.
3. **Altura de câmera.** O padrão é o tripé a 1,75 m do piso onde está, validado pelos pedestais. A tabela de poses tem exceções:

   | Esfera | z da câmera (m) | Motivo |
   |---|---|---|
   | 0 | 2,75 | — |
   | 19 | 2,44 | Auditório, degrau |
   | 20, 21 | 2,10 | Foyer e auditório a +0,35 |
   | 23, 24 | 2,13 | Salão |
   | 29, 30 | 3,2 | Ginásio, câmera alta |
   | 49 | 4,45 | — |
   | 51 | 5,45 | — |
   | 52 | 5,40 | Tripé mais alto |
   | 53 a 59 | 5,006 a 5,151 | Ajuste conjunto da ala |
   | 39 a 42, 50 | 5,12 | — |

   Conferidos em 07/12/2026:
    - **esfera 34:** o tripé estava em cima da bancada do laboratório (nadir), mas a câmera fica a cerca de 1,75 m do piso, pela linha do piso na parede leste conhecida;
    - **esfera 18 (capela):** a câmera fica 0,09 ± 0,05 m abaixo do padrão em relação ao piso do pátio. A pose não mudou; ver seção 7.
4. **Escala.** A escala vem de medidas cruzadas, nunca de um tamanho suposto sozinho:
    - piso a piso pelos pedestais e pela escada;
    - quadra pelas marcações;
    - ala de cima pela âncora das janelas do ginásio.

   Toda medida nova desconta a inclinação, é sobreposta ao modelo e é confirmada por duas fontes.
5. **Pesos e incertezas nos ajustes.**
    - Os pesos de observação entram na **perda** (soft-L1 com o peso ao quadrado), não só no resíduo.
    - O σ dos parâmetros é escalado pelo fator de variância s0² = 2·custo/(m − n).
    - Parâmetros determinados só pela prioridade, ou indeterminados, são listados à parte.
    - Os modos fracos saem por SVD da parte de observação (`ajuste_ala.py`).
6. **Divisórias entre cômodos são dados** (desde 08/12/2026). Cada parede entre dois cômodos vizinhos do mesmo plano de corredor é **uma linha** de `data/rogacionista/divisorias.csv`:
    - as duas faces (`face_a`, a que dá para `lado_a`, e `face_b`), na coordenada ao longo da parede do corredor;
    - a situação de cada face e a da espessura, que é `face_b − face_a`;
    - fonte e época.

   No gerador, o lado do cômodo que encosta numa divisória fica `None` em `SALAS`/`BANH` e é preenchido pela linha, com asserção de que nenhum lado é preenchido duas vezes e de que nenhum fica `None`. Cada cômodo gera **meia espessura** com o seu acabamento. Onde o vizinho não tem parede (profundidade ou faixa de altura diferente), a outra metade também é do cômodo (`excesso`), para a parede não ficar com meia espessura. Não há janela em divisória (asserção). Não se escreve limite de cômodo compartilhado direto em `SALAS`, `BANH` ou `MED`.
7. **CSV só pelo módulo `csv`.** Os CSV de `data/rogacionista` são escritos com `csv.writer`/`csv.DictWriter` ou, numa edição à mão, com aspas em todo texto que tenha vírgula. Duas vezes (07 e 08/12/2026) uma vírgula decimal sem aspas partiu um campo, e o leitor leu a nota truncada sem reclamar. `testa_dados.py` confere o número de campos de todo CSV.
8. **Época de cada valor.** As tabelas de dados (`medidas.csv`, `observacoes.csv`, `vaos.csv`, `placas.csv`, `divisorias.csv`) têm a coluna `epoca`, com o estado do prédio que o valor descreve. Vocabulário em `medidas.EPOCAS`:

   | Valor | Significado |
   |---|---|
   | `2024-02` | Esferas de 02/2024: o estado modelado |
   | `2016`, `2021` | Foto aérea do GDF (voo de 2016 a 10 cm; ortofoto de 2021 a 50 cm) |
   | `2026` | Street View de 2026 (só forma) |
   | `usuario` | Informação do usuário (data não registrada) |
   | `sem_data` | Cadastro do GDF (data da atualização não conhecida) |
   | `nenhuma` | Valor suposto ou convenção, que não descreve uma observação; só sozinho |
   | `desconhecida` | Origem do número não registrada |

   Vários valores se juntam com `+`. Uma medida derivada tem de declarar as épocas concretas das que ela usa (`medidas.py` falha se faltar alguma), e um valor `nenhuma` não pode depender de valor observado.
9. **Paredes e lajes são entidades; salas e banheiros são células** (modelo celular: etapa 1 e etapa 2 feitas em 08/12/2026). Em `modelo_patio.py`:
    - **Lâmina** (`lamina(n, p0, p1, s0, s1, z0, z1, cor, dono, sub)`): uma parede é uma caixa com normal em u ou v, faces em `p0 < p1`, extensão `s0..s1` e `z0..z1`, e um dono (`corredor`, `escada_E2`, `rampa`, `sala_portao`, `fachada_L` ou o id do cômodo). Todas são desenhadas de uma vez por `desenha_laminas()`, logo antes de `ITP0`; criar lâmina depois disso é erro (asserção).
    - **Acabamento** (`acab(n, p, sentido, s0, s1, z0, z1, cor, dono)`): a célula registra a cor dela no lado da parede que dá para ela (rodapé, dado e parede nas salas; azulejo e parede nos banheiros). Dois donos no mesmo trecho de face é erro (asserção). A parede do corredor (`f0`) é do corredor: a sala não desenha mais a "pele" de 5 mm na frente do pano.
    - **Principal e subordinada:** as lâminas de corredor, escada, rampa, sala do portão, fachada e divisórias são principais; fundo e laterais próprios de uma célula, e o fecho, são subordinados. Onde uma face principal está no mesmo plano e sentido de uma subordinada, a subordinada é recortada (não há duas faces no mesmo lugar).
    - **Vão** (`furo`): uma janela é furo da parede que estiver atrás, qualquer que seja o dono, e atravessa a lâmina inteira. Todo vão de `vaos.csv` atravessa a parede (`vaos_parede`): o fecho de uma célula não cobre vão de ninguém.
    - **Fecho** (`fecho`): onde a face da célula na parede do corredor não tem parede modelada atrás nem é vão, uma lâmina subordinada de 5 mm da célula, registrada como peça `fecho_<id>` (situação inferida). Hoje: as faixas de 3,0 a 3,1 m das salas E e W (acima do pano do corredor, abaixo do forro delas), a ponta da S_15 além do corredor (u 19,58 a 20,13) e a da M_S14 (u 15,55 a 19,40).
    - **Faces para fora:** as faces das lâminas saem com a normal para fora (`qo`); o GLB é de dupla face, mas a ordem importa para a sobreposição de raios.
    - **Laje** (`laje(nome, u0, u1, v0, v1, z0, z1, cor, dono, prio)`, etapa 2): toda peça horizontal de piso, forro, cobertura ou chapa é registrada e desenhada de uma vez por `desenha_lajes()`, depois de todos os pisos texturizados e lâminas, antes do passe do verso; criar laje depois disso é erro (asserção). Cada laje perde o volume (1) das lajes de prioridade maior, ou igual e registradas antes; (2) do **vazio** das células de outros donos (`VAZIOS`: sala do piso ao forro, banheiro do piso a `Z_BANH`); (3) dos **cortes** (`corte()`: viga, guarda-corpo ou parede desenhada com `caixa` que atravessa a laje) e de todas as lâminas. Prioridades: 3 piso e forro das células (lajes da própria célula); 2 cortes e lâminas; 1 lajes de piso e forros de corredor, patamar e ambientes; 0 coberturas, chapas secundárias e bases de parapeito. Dois pedaços de lajes diferentes não dividem volume (asserção). O build imprime o volume que cada laje cedeu e a quem.
    - **Face de cima que é piso:** onde um piso texturizado (`pisoq`) ou um retângulo de `cobre_piso()` está no plano da face de cima de uma laje, a face não é desenhada (o piso é a face). A laje vai até o nível do piso, sem a fresta de 2 mm de antes. Parede feita com `caixa` sob um piso para 0,2 m abaixo dele (sob a laje), nunca com o topo no plano do piso.
    - **Nenhuma peça de outra entidade dentro de uma célula** (`intrusao.py`): parede que entra mais de 0,30 m na altura da célula é falha; laje (lida dos pedaços já recortados, `LAJ_FEITA`) que entra na célula também é falha desde a etapa 2. A ponta de uma peça que para junto de uma célula fica encostada num sólido (dentro da lâmina da parede), nunca no plano da face da célula (senão é empate).
    - **Limite de célula não move face de fora.** Onde uma célula passa a terminar antes (para sair de dentro de uma parede), o trecho que ela deixa e que dava para fora fica com uma peça da fachada na face antiga (exterior congelado). Em 08/12/2026 encurtar a M_E12 inteira abriu uma fresta de 0,18 m na fachada leste, e a M_W12, um entalhe junto da rampa; achados pela classificação div2 × cel12 (diário).
    - **Chão (revestimentos)** (etapa 3, parte 1, 09/12/2026, cel33): todo revestimento horizontal fino (pintura, faixa, soleira, tapete, piso texturizado, foto aérea, asfalto) é registrado por `solo(nome, geom, z, acab, prio)` (`solo_cx` para caixa fina de até 1 cm) e desenhado de uma vez por `desenha_solo()`, antes de `desenha_lajes()`; registrar depois é erro (asserção). O chão é **repartido em planta** (shapely): ordem por z, depois prioridade, depois o registrado por último; cada um perde a área dos anteriores a menos de `SOLO_DZ` = 0,011 m e o vazio das células do mesmo nível. Dois pedaços do mesmo nível não dividem área (asserção). **Cada nível (z encadeados a menos de SOLO_DZ) é desenhado num z só:** 0 no térreo, o menor z do grupo nos outros; o z registrado só decide a ordem. Objeto apoiado no chão parte do z desenhado (0 no térreo), não do z registrado do revestimento. Não empilhar camadas a 1 a 4 mm: o `empates.py` as conta como empate (±2 mm). O visualizador usa buffer de profundidade logarítmico desde 10/12/2026 (degrau ≈ (1 + d)·ln(401)/2²⁴, 36 µm a 100 m); o linear de antes resolvia só ≈ d² × 1,2·10⁻⁶ m (2 mm a 40 m). Prioridades: −1 foto aérea (perde sempre: esfera 5); 1 granilite na boca do corredor da entrada (esfera 7); 0 o resto. Conferência: `confere_solo.py` (degraus sem face na borda, objetos acima do chão, faces no plano do mosaico; código 1 se alguma estiver à vista). O telhado do auditório é laje de 1 cm (6,19 a 6,20), e os banheiros têm laje de piso como as salas.
    - **Linhas de lote do cadastro** (10/12/2026, cel48): só se desenham os traços com as duas pontas sobre o chão desenhado (`sobre_chao`: o retângulo do terreno e a faixa da rua). Os outros (594) ficavam flutuando sobre o vazio como grades laranja tracejadas. Não usar o recorte do solo (`SOLO_PQ`) para isso, porque o chão a oeste é registrado depois e a linha de lote oeste sumia.
    - **Casca: nenhuma face no plano de outra** (etapa 3, parte 2, 09/12/2026, cel39). Peça que encosta em outra entra no sólido dela ou para antes; nunca termina com a ponta, o topo ou a face no plano da face de outra peça de outra cor. Deslocamento mínimo de 5 mm onde uma peça fica à frente de outra: `empates.py` pega a ±2 mm. Ferramentas no gerador:
      - **Parede compartilhada:** `parede_x(u0, u1, v0, v1, z0, z1, cor, dono, eixo, lado)` registra e `desenha_px()` desenha, uma vez, depois de todas registradas (asserção). Duas paredes de donos diferentes no mesmo eixo, com lados opostos (`lado` = +1: o espaço do dono fica do lado de coordenada maior), dividem o trecho comum ao meio da espessura comum, e cada face fica com a cor do dono daquele lado. Nos outros casos a registrada depois cede o trecho comum à anterior. Dois pedaços não dividem volume (asserção). `caixa_px` é a caixa adiada que perde o volume delas. O build imprime registradas, pedaços e cessões (cel39: 65, 100, 28). Toda parede que duas entidades desenham (ginásio × pátio, cantina × pátio, corredor × laboratório, biblioteca × fachada, hall × recuo em u 0,6) é `parede_x`.
      - **Quinas de lâminas em L** (`desenha_laminas`): uma lâmina cede a quina (s × z) à outra, a registrada depois, salvo `QUINA_DONO` (dono pela foto: a rampa, na quina com o corredor, pela esfera 48). Lâminas paralelas sobrepostas são erro (asserção). O build lista as quinas cedidas (cel39: 4).
      - `caixa_menos(…, *caixas)` e `caixa_sem_laminas(…)`: caixa menos as caixas dadas ou menos todas as lâminas. Use-as para parede, viga ou forro que atravessaria outra entidade.
      - **Cortes de laje** (`corte`) para toda peça que atravessa uma laje (vigas do vidro norte, pórtico L, muro do foyer). A laje cede o volume, e o build lista quanto.
      - **Faixas de telhado em L** (`faixa_tel`, `canto='mitra'` ou `'cede'`): uma corta o canto em meia-esquadria, a outra cede o quadrado. A divisão em painéis não muda com o corte (fase das listras).
      - **Fotos** (`sup`) e placas: a foto fica 5 mm ou mais à frente da parede; numa moldura, a foto fica no plano da face da frente, e a moldura não tem essa face na área da foto (`caixa_vazada(…, 'v0', r_)`). Desde 10/12/2026 as placas de `placas.csv` seguem a mesma regra (a foto ficava 2 mm à frente da placa: 70 raios).
      - **Face que é de outra entidade no mesmo plano** (10/12/2026): `caixa_sem_face(…, sem)` omite as faces dadas ('u0', 'u1', 'v0', 'v1', 'z0', 'z1'). Use-a quando a face inteira está coberta pela outra entidade (placa, telha, foto). Se a cobertura for parcial, corte a caixa nas bordas da outra: `caixa_sob_telha(…, R)` tira o topo só sob a telha R. Tirar a face da viga inteira abriu um rasgo de 5 cm fora da telha (cel47).
      - **Soleira de vão de `seg_muro` sobre um piso no mesmo plano:** o quinto elemento do furo, (A, B, C), corta a soleira pela borda A–B do piso, que contém C (`_meio_plano`). A borda do palco passa dentro da espessura da parede da porta.
      - Muro que outra peça toca é caixa (com `corte`), não `seg_muro` (que não tem topo nem pontas).
      - **Janela que entra numa parede perpendicular:** a janela termina na face da parede pelo `corte=(b0, b1)` de `caixilho` e `jan_faixa`. Os montantes ficam na divisão medida de a0..a1, e o marco vai para a ponta cortada. A parede fica inteira, até a face de fora da janela (13,15 a 13,75; PW0 − 0,05 a PW1 + 0,05). O peitoril (alvenaria) vai até a ponta medida (a0..a1), e abaixo do topo dele a parede começa na face de dentro do peitoril: a foto dá a cor do peitoril na quina (esferas 1, 3, 6, 7 e 8). Não fazer: encurtar a0/a1 (os montantes andam), nem fazer a parede ceder (abre fresta acima do peitoril) ou parar na linha de centro da janela (entalhe de 5 cm). Os três erros foram cometidos e achados pelo `aprofunda.py` (diário de 09/12/2026).
      - **Faixa acima da bandeira das `jan_faixa`** (zt a zt + 0,14): azul nas duas faces (`azul='ambos'`, padrão) e até a ponta medida, como em 13,2 (esferas 3, 6 e 8). Na portaria a foto não tem faixa (esferas 2, 3 e 7: parede branca até o forro): `azul=None` nas faces vistas e `azul='-'` na PW0, cuja face oeste ninguém vê. **Cor de peça fina (menos de ~20 cm) não se decide por amostragem** (`cor_face.py`, `foto_por_cor.py`): o registro vertical erra 1 a 2° e a amostra cai na peça vizinha. Conferir sempre no recorte da foto (erro 11 do diário de 09/12/2026).
      - **Telhado em L:** só a testeira faz a meia-esquadria. A viga azul, a faixa junto à parede e os tubos vão até a parede nas duas faixas e se cruzam no canto: pela foto há azul ali (esferas 44 e 47), e parados abriam um furo para o céu.
      - **Cobogó entre pilares** (parede norte do ginásio): o núcleo do pilar (GN − 0,2 a GN, AZ_C) existe entre os painéis, e a parede embaixo vai até o início medido do cobogó (5,65). Sem isso havia uma fresta de 5 cm e nichos vistos da gaiola.
      - Resultado no cel39: 2 231 raios de empate, todos de objetos (etapa 4), salvo 13 de aresta (linha "z-fighting" da seção 7). Em 10/12/2026 (cel47 a cel54), com pontos de vista dentro e fora do prédio, os mesmos princípios resolveram a arquibancada, a estante, as folhas de porta, as venezianas, a TV, as placas, o corrimão, a soleira do palco, a divisória do laboratório e as vigas sob telha: 21 raios nas esferas, 299 no interior, 10 no exterior (diário). Igual no cel46, plano a plano. `aprofunda.py` do cel33 ao cel46: 240 raios, todos explicados (mísulas 1 cm mais curtas, testeira em meia-esquadria, grade do vestíbulo e soleiras que entravam na parede, silhueta de 1,5 mm na ponta do parapeito L); nenhuma abertura.
    - **Etapas** (combinadas em 08/12/2026): 1) paredes e células, feita; 2) lajes e forros como entidades, feita (cel18 a cel23; diário de 08/12/2026); 3) os outros grupos de empate, feita: pisos do térreo em z ≈ 0 (parte 1, cel24 a cel33) e, na parte 2, paredes compartilhadas, quinas, telhado, faixa norte, peitoris, placas e o resto da casca (cel34 a cel39), mais a rodada do `aprofunda.py` (cel40 a cel46: frestas, entalhes, nichos e um furo achados e fechados, montantes devolvidos à divisão medida, faixa azul da portaria trocada pela cor da parede vista na foto); diário de 09/12/2026; 4) objetos: banco do pátio, arquibancada, narizes de degrau, folhas de porta abertas, TV (desenhada na face leste do pilar, medida na face sul), venezianas, corrimão e palco resolvidos em 10/12/2026 (cel47 a cel54, diário). Restam a escada oeste, o balcão, a porta da divisória do pátio, as arestas da casca e os grupos do interior (linha "z-fighting" da seção 7). Cada etapa passa por `compara_visivel.py`, `empates.py`, `aprofunda.py`, `intrusao.py`, os testes e o Chrome.

## 3. Fontes

| Fonte | Uso | Restrição |
|---|---|---|
| 60 Photo Spheres de terceiro (Higor Francis, Fotos360), 02/2024, 5952 × 2976 | Toda a geometria e as cores do interior | **Não publicar**, não pôr no repositório nem imagens derivadas, não divulgar o link do visualizador. Antes de cada commit, conferir que o endereço do servidor de trabalho não está em nenhum arquivo |
| Pintura | A de 02/2024, das esferas | A repintura vista no Street View de 2026 é desconsiderada (decisão do usuário). O Street View só serve para forma |
| Foto aérea do GDF de 2016 (10 cm), por `aerea_certa.py`, e cadastro (`cadastro_uv.json`) | Telhados e entorno | Telhados: foto = modelo + (3,4; 0). Chão: foto = modelo + (3,4; −0,7), por efeito de altura, porque não é ortofoto verdadeira. O valor antigo (3,4; −0,9) vinha de um raster distorcido e está abandonado |
| SuperPoint + LightGlue (`pontos_lg.py`, `casa_lg.py`) | Casamentos entre esferas: alturas relativas, nuvem, ajuste global | O ajuste global foi testado e **não aplicado**: piora a auditoria em 27 de 30 esferas |
| Informações do usuário | Uso de salas, portas, detalhes não fotografados | Registradas como tal no CSV de peças |

**Exterior congelado.** Não mexer sem pedido do usuário. Quando não der para ler, registrar "ilegível" em vez de supor.

## 4. Dados

| Arquivo | O que é |
|---|---|
| `data/rogacionista/poses_entrada.json` | Poses (u, v, h, z) das esferas fora do ajuste do pátio |
| `data/rogacionista/ajuste_patio.json` | Ajuste por pontos do pátio e do mezanino: esferas 10, 12 a 16 e 43 a 48, e pontos |
| `data/rogacionista/inclinacao.json` | (A, B) por esfera |
| `data/rogacionista/medidas.csv` | Tabela de medidas usada pelo gerador: valor, situação, método, fontes, incerteza, dependência de câmera (`medidas.py`, `confere_obs.py`) |
| `data/rogacionista/observacoes.csv` | Observações brutas que geram medidas |
| `data/rogacionista/divisorias.csv` | Paredes entre cômodos vizinhos: uma linha por parede, com as duas faces, a situação de cada face e da espessura, fonte, época e nota (regra 6 da seção 2). 15 linhas em 08/12/2026; faces medidas só as das salas E_12 (esfera 11), M_S17 (51) e M_S15 (50); todas as espessuras supostas |
| `data/rogacionista/vaos.csv`, `placas.csv` | Portas (vãos) e placas: parede, nível, extensão (a0, a1, z0, z1), fonte e época |
| `data/rogacionista/modelo_patio_pecas.csv` | Saída do gerador: cada peça com posição, evidência e situação (medida, estimada, inferida) |
| `data/rogacionista/alturas_lg.json` | Alturas das câmeras do mezanino pela elevação das linhas entre esferas (âncora 45 = 5,16) |
| `data/rogacionista/ajuste_ala/` | Entradas e relatórios do ajuste conjunto da ala sul de cima |
| `tools/rogacionista/arquivo/` | Ferramentas da fase 1, fora de uso (ver `LEIA.md`). As cópias `modelo_patio_vNN.py` estão na tag `rogacionista-antes-limpeza` |

## 5. Ferramentas ativas

Todas rodam da raiz do repositório, com `O=/home/ubuntu/rogacionista_trabalho` (fotos em `$O/rog/eqr`) e o Python de `$O/gv`. O Open3D entra por `PYTHONPATH=$O/o3dlib:$O/o3dstub`. O gerador usa o shapely 2.1.1 (GEOS 3.13.1, roda aarch64 do PyPI, instalada em `$O/gv` em 09/12/2026) para o chão.

| Grupo | Ferramentas |
|---|---|
| Biblioteca e testes | `geo.py`, `testa_geo.py`, `testa_modelo.py`, `testa_medidas.py`, `testa_dados.py` (todos os CSV: campos por linha, épocas, consistência de `divisorias.csv` com `vaos.csv`), `equivalencia.py` (dois GLB, malha por malha), `compara_visivel.py` (dois GLB, só o que se vê: raios das 60 esferas e de pontos extras; empates coplanares contam à parte), `empates.py` (z-fighting visível num GLB: para cada cor atingida, a cena sem essa cor; não depende da ordem dos triângulos; `--sem-esferas` usa só os `--extra`, `--visor-linear` soma o degrau do buffer linear antigo), `pontos_vista.py` (pontos de vista para o `--extra`: `dentro GLB`, grade de 2,5 m nos três níveis, 1 294 pontos no cel46; `fora`, 120 em volta e acima do prédio), `origem_empate.py` (linha do gerador e cadeia de funções de cada grupo de empate, somadas por conjunto de linhas), `cena_glb.py` (carrega um GLB para raios: triângulos em u, v, z e cor por triângulo; usado por `empates.py`, `classifica_cor.py` e `planta_chao.py`), `classifica_cor.py` (dois GLB: cada raio de cor mudada vira E/E?/P/T/L/W/D/R, empate resolvido, paralaxe de altura, face lateral de caixa fina, base de parede à vista, ponto deslocado ou mudança real a justificar), `aprofunda.py` (dois GLB: raios que em B vão mais de 5 cm além de onde paravam em A, ou perdem o acerto, agrupados por região, com o quanto e de onde; acha frestas, nichos e furos que o `classifica_cor.py` não vê quando a cor de trás é parecida; todo grupo tem de ser explicado), `planta_chao.py` (dois GLB vistos de cima por raios verticais: imagem lado a lado, diferenças e lista das transições de cor por área; o raio que começa dentro de um sólido fica de fora), `confere_solo.py` (o chão do gerador por nível: degraus sem face, objetos acima do chão, faces no plano do mosaico; requer shapely), `intrusao.py` (peças de outras entidades dentro das células; parede e laje falham; lê os pedaços recortados das lajes), `verso_fotos.py` (superfície com foto vista por trás, espelhada; lê o `superficies_foto.json` que o gerador grava ao lado do GLB) |
| Gerador | `modelo_patio.py` (GLB, peças, planta). Uso: `modelo_patio.py $O $WEB data/rogacionista/modelo_patio_pecas.csv`; lê `medidas.csv` por `medidas.py` e `divisorias.csv`, `vaos.csv`, `placas.csv` direto. Com `COMODOS=arquivo.json` no ambiente, grava também a caixa (u0, u1, v0, v1, z) de cada cômodo, para pontos de vista extras de `compara_visivel.py`; o GLB sai igual com ou sem |
| Leitura da foto | `recorte.py`, `visao_geral.py`, `vista_ret.py` (perspectiva e zênite), `retifica_plano.py` (plano vertical ou horizontal), `elevacao.py`, `planta_altura.py`, `planta_piso.py`, `planta_rumo.py`, `raio_plano.py`, `tri_vista.py` |
| Medidas específicas | `rodape_plano.py`, `altura_porta.py`, `altura_camera.py`, `altura_por_pedestal.py`, `pedestais_elev.py`, `base_pedestal.py`, `degraus_escada.py`, `rampa_faixas.py`, `aros_quadra.py`, `bloco_cobogo.py`, `piso_quadra.py`, `luminarias_ginasio.py`, `luzes_topo.py`, `nos_trelica_3d.py`, `perfil_faixa.py`, `faixas_vigas.py`, `vigas_corredor.py`, `forro_ginasio.py`, `mosaico_entrada.py` |
| Estéreo e varreduras | `varre_plano.py`, `varre_forro.py`, `varre_tela.py`, `varre_teto.py` (rejeitado para a treliça), `altura_forro.py`, `campo_piso.py`, `mapa_rede.py`, `tela_contra_parede.py` |
| Casamentos e alturas | `pontos_lg.py`, `casa_lg.py`, `alturas_lg.py` (Δz pela elevação da linha entre câmeras; só grava JSON se receber o 4º argumento), `altura_piso_lg.py`, `nuvem_lg.py`, `ajuste_global.py` |
| Ajustes | `ajuste_ala.py` (ajuste conjunto), `ajusta_pose_obs.py`, `ajusta_arestas.py`, `ajusta_piso.py`, `ajusta_render.py` (renderizar e comparar) |
| Inclinação | `inclinacao.py` (verticais; respeita `manual`), `inclinacao2.py` (pontos de fuga) |
| Conferência do modelo | `sobrepoe.py` (todas as arestas), `sobrepoe_raios.py` (arestas visíveis, por raios), `auditoria.py` (nota por esfera; z-buffer por pontos com 9 amostras por px² desde 09/12/2026: notas de antes não se comparam com as de depois), `furos.py`, `cor_face.py` (cor da foto nos raios que atingem um plano, por esfera: decide de quem é uma face e confere mudanças de cor), `foto_por_cor.py` (cor da foto em todas as faces de uma cor do modelo, por esfera e região de 0,5 m; para peça fina, confirmar no recorte), `confere_quadra.py`, `confere_obs.py`, `caminhada.py`, `corte_planta.py` |
| Foto aérea | `aerea_certa.py`, `aerea_cad.py` |

**Métrica de sobreposição** (`sobrepoe_raios.py`, desde 07/12/2026). Cada rodada dá quatro números:

| Número | O que mede |
|---|---|
| Aresta em graus | Distância da aresta do modelo até a aresta Canny mais próxima da foto (mediana e p75), com distância euclidiana exata |
| Aresta em metros | Graus × profundidade da aresta |
| Junções | Cantos do desenho do modelo até o canto Shi-Tomasi mais próximo da foto, em graus e em metros |
| Acaso | As mesmas distâncias em graus para pontos sorteados. O modelo só está bem colocado se ficar bem abaixo do acaso |

O resultado também é gravado em `<saída>_metricas.json`.

Referência em 07/12/2026:

| Esfera | Aresta (mediana) | Acaso | Junções | Acaso das junções |
|---|---|---|---|---|
| 22 | 0,27° = 0,037 m | 0,77° | 0,96° = 0,14 m | 3,7° |
| 55 | 0,85° = 0,036 m | 3,35° | 1,9° = 0,09 m | 5,4° |
| 13 | 0,17° = 0,036 m | 0,77° | 0,73° = 0,16 m | 3,6° |

O erro é quase constante em metros (cerca de 3,6 cm), e não em graus. Um pixel da imagem de teste vale de 0,6 a 2,3 cm nessas profundidades.

## 6. Rotina de revisão (toda rodada)

1. Rodar `testa_geo.py`, `testa_modelo.py`, `testa_medidas.py` e `testa_dados.py`, e o pyflakes nas ferramentas ativas.
2. Regerar o modelo e rodar `equivalencia.py` contra a versão anterior: só pode mudar o que a rodada quis mudar. Numa refatoração que troca faces escondidas (a malha muda, a vista não deveria), usar `compara_visivel.py` com as esferas e os centros dos cômodos tocados (`--extra`); cada diferença tem de ser explicada. Os empates coplanares que ele lista são z-fighting antigo e não contam.
3. `verso_fotos.py` no GLB novo, com o `superficies_foto.json` do mesmo build: nenhuma foto vista por trás. E `empates.py` no GLB novo, com os centros dos cômodos (`--extra`): nenhum plano novo na lista de z-fighting. Desde 10/12/2026 também com as malhas de `pontos_vista.py` (`--sem-esferas --res 1.0 --extra` com a interior; `--sem-esferas --extra` com a exterior): as 82 de sempre não viam 176 mil raios da arquibancada. `origem_empate.py` diz de que linha vem cada grupo. Desde 08/12/2026 o método não depende da ordem dos triângulos, então os números são comparáveis entre builds (o método antigo, por três ordens, perdeu 166 mil raios de um empate que continuava lá). `intrusao.py`: nenhuma parede dentro de célula. `confere_solo.py`: nenhuma face no plano do chão à vista; degraus e objetos listados têm de ser explicados. Se o chão mudou, `planta_chao.py` contra a versão anterior e `classifica_cor.py` nas mudanças de cor. **`aprofunda.py` contra a versão anterior e contra a base da etapa**: toda peça que encolheu, saiu ou mudou de lugar pode abrir fresta; cada grupo listado é uma peça que saiu de propósito ou uma abertura a fechar (desde 09/12/2026: o `classifica_cor.py` deixou passar frestas cuja cor de trás era a da parede).
4. Sobreposição de raios com olho nas linhas verdes, em várias esferas.
5. Visualizador no Chrome em vários ângulos, com a câmera posicionada de propósito. Ao instalar um GLB novo, trocar a versão no endereço (`modelo_patio.glb?v=AAAAMMDDx` em `visualizador.html` e na cópia servida): o servidor não manda `Cache-Control`, e o Chrome mostrou o GLB antigo em 10/12/2026. O visualizador usa `logarithmicDepthBuffer: true`. Sem ele, o buffer linear de 24 bits fazia piscar de longe o verso a 3 mm das fotos e as placas.
6. Plantas, cortes (`corte_planta.py`), auditoria em todas as esferas, furos, caminhada.
7. Procurar código engolido por comentário (o lint de `testa_modelo.py`, e nas linhas mudadas da rodada o `git diff` procurando chamada depois de `#`). Comentário só em linha própria ou no fim de uma linha que termina ali: em 08/12/2026 um comentário no meio de uma linha engoliu `;nv=...;n_c=sala(...)`, e em 10/12/2026 outro engoliu a parte alta da parede da porta do palco (`;seg_muro(MW0,MWX,…)`), achada pelo `aprofunda.py` (309 raios nas esferas 19 e 20).
8. Registrar no diário (evidência, erros, o que foi rejeitado) e atualizar este documento se algum valor ou regra mudou.
9. Commit só dos caminhos do piloto (`data/rogacionista`, `docs/ROGACIONISTA_*.md`, `tools/rogacionista`). Push só com aprovação explícita do usuário.

## 7. Valores atuais e questões em aberto

**Medidos e em uso:**
- **Escada azul da cantina** (u −13,25 a −12,06, v até 15,75): 20 espelhos de 0,167 m até 3,34 m e piso de 0,262 m, contados nas arestas horizontais de dois planos retificados. Em 07/12/2026: 19 pisos (N espelhos → N−1 pisos; o 1º bocel passa de 10,51 para 10,77), longarinas como chapas. Em 08/12/2026 a borda inferior foi ajustada pelo gradiente azul da 22 ao longo da reta: z = (v − 11,36)·tan 33,8° (nota 96 contra 8 da reta provisória de 11,10 e 32,5°, que ficava 0,14 m alta em v 12). Segunda fonte só a 26, fraca (escada atrás de um pilar), que concorda na posição: z 0,48 em v 12 e 2,95 em v 15,75, contra 0,43 e 2,94. A 25 não vê a escada; 52 e 53 a têm atrás das chapas do guarda-corpo. O afinamento da chapa (0,52 m de altura vertical em v 12, 0,40 m na cabeça) vem de uma fonte só, e a retificação de 18/11 na mesma 22 dava 32–33°. Altura do corrimão 1,0 é suposta.
- **Pátio:** as alturas relativas das câmeras (pares LightGlue robustos, âncora 13) dão o piso do pátio plano em ±0,07 m. As esferas 10 e 12, ao norte, ficam em +0,02, e as 14 e 15, ao sul, em −0,07 e −0,05, a cerca de 1,5σ: há um caimento leve para o sul, não comprovado. A entrada (1 a 9) fica no nível do pátio em ±0,05 m, como no modelo.
- **Limites que a etapa 1 do modelo celular mudou (08/12/2026):** a M_W12 termina em v −4,60, na face norte da parede da rampa (estimada pelas esferas 48 e 49); a M_E12 em v −4,35, na face norte da parede norte da escada E2 (antes −4,10 e −4,42, com as paredes entrando 0,18 m nas salas). A leste da escada (u 19,58 a 22,05) a face sul de fora continua em −3,98, e a laje e o forro em −4,10, por peças da fachada (`fachada_sul_ME12`, inferida: valores herdados da lateral antiga da sala); a parede da rampa começa em u −13,12, a face de fora do fundo da M_W12. A parede creme da cantina só sobe acima de 3,2 a partir de v 7,51; o guarda-corpo azul do recuo para em u −12,96, a face de fora da parede oeste da M_S17 (esfera 51: sala sem divisória nem guarda-corpo dentro). As paredes do poço de luz e o fundo do palco do auditório param na face de baixo da laje das salas de cima (3,23 = FF − 0,14).
- **Lousa da Sala 06 (E_12) afastada 0,045 m da parede** (`af`, inferido): na esfera 11 a folha aberta da porta fica rente à parede e passa por trás da borda da lousa.
- **Basculante S_b** (sobre S_6 e B_Mg): vão passante; a esfera 15 vê o interior do banheiro atrás das folhas.

**Em aberto, com o que falta:**

| Questão | Estado |
|---|---|
| Nível do foyer (19 a 24) | O modelo tem o piso a +0,35, pela leitura da 16, que deu de 0,24 a 0,41. O único par LightGlue que liga o grupo ao pátio (16-21, 19 casamentos) dá +0,12 ± 0,06. Teste de escala da planta do corredor: sem pico. Se a rampa tiver o comprimento das faixas lidas (cerca de 2,4 m), +0,35 dá cerca de 15%, acima do limite de 12% que a própria leitura admite. Falta triangular as faixas da rampa pelas esferas 16 e 21 juntas |
| Capela (18) | A câmera está 0,09 ± 0,05 m abaixo do padrão, por dois métodos: escala da planta do pátio vista pela porta, e o ajuste global anterior. Os pares LightGlue 16-18 e 15-18 dão −0,20 a −0,25, mas olham pela porta de vidro e são tidos como enviesados. Piso mais baixo ou tripé mais baixo: **ilegível** pelas fotos. Modelo sem mudança |
| Rumo da esfera 52 | Cerca de 351,5°; falta reler as peças com ele |
| Forro do corredor da ala de cima | Não é plano; o modelo o tem plano |
| Altura de câmera por esfera | Está só nas poses; não há tabela com a fonte de cada valor |
| Ajuste da ala | A escala SN/SS sai quase só da prioridade. Há um modo de cisalhamento fraco, que não é bem determinado pelas fotos (ver relatório v6b) |
| **z-fighting (faces coplanares de cores diferentes)** | Medido por `empates.py` (2 mm geométricos; independe da ordem dos triângulos). No modelo instalado (cel54, 10/12/2026): **21 raios** nas 60 esferas + 22 centros de cômodos (0,5°), **299** nos 1 294 pontos interiores de `pontos_vista.py` (1°) e **10** nos 120 exteriores (0,5°). No cel46 eram 2 231, 193 164 e 864 (a arquibancada sozinha tinha 176 mil raios vistos de dentro e nenhum das esferas). Histórico nas 82 de sempre: 1 319 611 antes da etapa 1 (commit 3756b77), 975 503 no cel17, 542 418 no cel23, 97 457 no cel33, 2 231 no cel39 e no cel46. **Sobra nas esferas:** escada oeste 7 (u −17,78, esfera 17), balcão 2 (u 9,54), porta da divisória do pátio 2 (u −6,25) e arestas de caixas encostadas, de 1 a 4 raios (u 24,85; v 21,54; u −15,8; u −7,8; v −29,6). **Sobra no interior** (38 planos, origem de cada um pelo `origem_empate.py`; pontos que nenhuma esfera ocupa): painéis da rampa de cima e lateral da rampa oeste contra as laterais das lajes do patamar 107, parapeito diagonal da passagem norte sem face de baixo 45, grade baixa do ginásio × parede de v 41,63 21, forro em abóbada da entrada sul × topo de pilares e parede (z 3,1) 21, e grupos de 1 a 16. Etapa 4 (objetos). O visualizador usa buffer de profundidade logarítmico: o pisca-pisca de longe que não é empate geométrico (verso a 3 mm das fotos, placas) sumiu; `--visor-linear` reproduz o buffer antigo. **Correção antiga:** até o cel17 este documento dizia que o raio a mais do cel17 (esfera 39, z = 3) era "de aresta, num par que já existia"; era a tira de cima da tampa do verso do `fundo_NO`, criada pela própria tampa. As tiras ficam 1 mm para dentro da foto. Lista completa: rodar `empates.py` | |
| **Auditoria densa (`auditoria.py`, 60 esferas)** | No modelo instalado (cel54; auditado o cel52, que dá os mesmos raios nas esferas): mediana das medianas 0,665, p90 médio 4,48, fração abaixo de 1 0,613, iguais à base do cel46 (cel33: 0,688, 4,49, 0,612). Pioras de um degrau explicadas nos diários: quinas de 13,2 e da portaria (esferas 3 e 6) e o extintor da esfera 41 (09/12/2026); esferas 6, 22 e 28 (10/12/2026), em que só some ruído de empate (quadros do corredor, nervuras e forro da abóbada) que caía às vezes perto das arestas da foto |
| Lajes dentro de células (resolvido em 08/12/2026, etapa 2, cel23) | Eram 11 avisos: a laje do mezanino entrava 1,12 m nas salas E (E_12, E_13, E_21) e 2,02 m nas W (W_12, W_13, W_20), 0,10 m abaixo do forro delas (faixa a 3,00 m junto à parede do corredor; a foto da esfera 11 dá a junção forro–parede a z ≈ 3,14, isto é, o forro a 3,10 vai até a parede); a cobertura do foyer subia 0,05 acima do piso das M_S10 e M_S15; a da cantina ficava 0,02 abaixo do forro da M_S17; o forro do corredor amarelo entrava 0,09 m no B_Fe. Agora as lajes cedem ao vazio das células (regra 9): **0**, e a classe laje de `intrusao.py` virou falha |
| Auditório × Sala 14 | A Sala 14 (profundidade 7,04, igual à da 15; interior não fotografado) e o auditório (fundo do palco medido em v 6,45, altura 4,5 sob as telhas) se sobrepõem de v 6,45 a 7,09: a laje da sala (3,23 a 3,70) aparece 0,52 m dentro do auditório, acima do topo do fundo do palco (cortado em 3,23 nesta rodada). Falta: a profundidade da Sala 14 ou a altura do palco por foto (esferas 19 e 20 olham para lá) |
| Faixa acima das janelas de 9,2 | O modelo tem a faixa azul `BAND` em z 2,62–2,76. O recorte da esfera 7 mostra, acima do caixilho, uma tira cinza-clara e uma faixa escura cinza-marrom mais alta, nem azul nem cor de parede. Ficou como era até uma medição própria de cor e altura em duas esferas pelo menos (6, 7 ou 8), conferida no recorte (09/12/2026) |
| Altura da faixa azul de 13,2 | Modelo em z 2,62–2,76 (zt da `jan_faixa`, lido nas esferas 2, 3 e 6). Pela relação elevação × altura, a foto a dá em 2,46–2,58 (esfera 3), 2,36–2,47 (6) e 2,29–2,40 (8): sempre abaixo, mas as três discordam entre si e com o forro da própria foto (registro vertical de 1 a 2°). Sem duas fontes concordantes, não muda (09/12/2026) |
| Ventilador da Sala 17 | Centro medido a 2,57 m sobre o piso alto, forro a 2,77, e gaiola de diâmetro 0,70 m medido na esfera 51 (0,77 na 11; o modelo usa raio 0,42): não cabe; uma das três medidas está errada. Objetos ficam para a etapa 4 |
| Verso das superfícies com foto (resolvido em 08/12/2026, cel17) | O GLB é doubleSided e o visualizador força as duas faces: toda superfície com foto vista por trás mostrava a foto espelhada. `verso_fotos.py` (novo) acha todas, com o lado fotografado que o gerador grava em `superficies_foto.json`; no cel14 eram 19 (14 de lado conhecido e 5 letreiros vistos pelos dois lados), fora os painéis das janelas das salas. Agora 0, de 4 078 pontos de vista (esferas, centros de cômodo e grade de 3 m em 4 alturas). Tampa opaca atrás de cada uma: **janelas das salas** 1 cm por fora do painel; as que dão para o corredor oeste com VJO (0,17; 0,23; 0,35), mediana medida nas esferas 26 e 28 (estimada), a da M_W12 vista de frente pela esfera 49 com a própria foto (medida), as outras (leste, laterais) com vidro escuro VJE (0,16; 0,19; 0,21), suposto; **demais superfícies** 3 mm atrás, fechada nas bordas por tiras 1 mm para dentro da borda da foto (desde a etapa 2: a tira na borda caía no plano do topo de uma parede), VJE em vidro e vão, cinza (0,6; 0,6; 0,58) em painel, ambos supostos; as placas de `placas.csv` não têm tampa (o verso delas é a moldura preta de 3 cm); exceções observadas: o verso do `vidro_N_oeste`, visto inteiro pelas esferas 39, 40 e 42 (por ele se vê o pátio), leva a foto delas, com visibilidade por raio na malha (os oclusores de parede inteira tapavam as janelas da biblioteca), e o do `vidro_N_leste` é cinza (0,56; 0,53; 0,51), medido nas esferas 3 e 9. Os 5 letreiros da fachada norte declaram a frente (lado da rua, esfera 0). Não modelados: caixilho branco e grade das janelas vistos de fora (esferas 22, 26, 28, 53) e o reflexo claro dos vidros de cima vistos de raspão (esfera 53) |
| Espessura das divisórias | Todas as 15 são supostas (0,12 a 0,18 m): é a folga que havia entre os limites antigos, escritos à mão em cada cômodo, e não uma medida. Medir pela esfera que vê a ponta da parede numa porta aberta, ou pelo rodapé dos dois lados |
| Próximos passos da organização do modelo (análise de 08/12/2026) | 3) trocar os 79 oclusores `ocl` por raios na própria malha (a visibilidade da textura de foto sai do modelo, não de caixas à mão); 4) separar medida de construção, começando pela ala (as fórmulas de `medidas.csv` misturam correções de pose com geometria); 5) modulação por seleção de modelo (testar se um módulo explica as medidas melhor que valores soltos). Modelo celular: etapas 1 e 2 feitas em 08/12/2026 (regra 9 da seção 2), a pedido do usuário; etapas 3 e 4 na mesma regra. Fora agora: camadas osso/acabamento, referencial por corpo |
| Faixa AZP na passagem oeste (09/12/2026) | De u −19,45 a −19,15, v −2,7 a 5,3, junto à parede oeste: o modelo tem AZP (0,16; 0,42; 0,66), azul-claro. Na foto da esfera 17 é cinza-escura neutra, (0,12; 0,11; 0,10) a 3,2 m, e a faixa azul ao lado é (0,04; 0,11; 0,15). Até o cel23 ficava escondida pelo empate a 1 mm com a faixa azul; no cel33 aparece. Uma fonte só: cor não mudada. Falta uma segunda esfera que a veja, ou a leitura do material |
| Tag `rogacionista-antes-limpeza` | Só local (= 76d6bcf). Empurrar junto no próximo push aprovado |
| Itens antigos | Lista "Erros em aberto" no fim do diário (ginásio, auditório, ala sul, corredor amarelo) |

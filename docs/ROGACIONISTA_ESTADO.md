# Colégio Rogacionista (Sede): estado atual

Este documento diz **o que vale hoje**: convenções, fontes, regras, ferramentas e valores em uso. Ele é normativo. Quando ele e o diário discordarem, vale este documento, e a discordância é um erro a corrigir num dos dois.

O diário cronológico, com a evidência de cada decisão, os erros e os métodos rejeitados, fica em [`ROGACIONISTA_VIRTUALIZACAO.md`](ROGACIONISTA_VIRTUALIZACAO.md). As seções do começo do diário ("Fontes", "Medidas", "Pipeline adotado") descrevem a **fase 1** (novembro de 2026: profundidade por IA, poses do Google) e estão superadas.

Última revisão: 07/12/2026.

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
| `data/rogacionista/modelo_patio_pecas.csv` | Saída do gerador: cada peça com posição, evidência e situação (medida, estimada, inferida) |
| `data/rogacionista/alturas_lg.json` | Alturas das câmeras do mezanino pela elevação das linhas entre esferas (âncora 45 = 5,16) |
| `data/rogacionista/ajuste_ala/` | Entradas e relatórios do ajuste conjunto da ala sul de cima |
| `tools/rogacionista/arquivo/` | Ferramentas da fase 1, fora de uso (ver `LEIA.md`). As cópias `modelo_patio_vNN.py` estão na tag `rogacionista-antes-limpeza` |

## 5. Ferramentas ativas

Todas rodam da raiz do repositório, com `O=/home/ubuntu/rogacionista_trabalho` (fotos em `$O/rog/eqr`) e o Python de `$O/gv`. O Open3D entra por `PYTHONPATH=$O/o3dlib:$O/o3dstub`.

| Grupo | Ferramentas |
|---|---|
| Biblioteca e testes | `geo.py`, `testa_geo.py`, `testa_modelo.py`, `testa_medidas.py`, `equivalencia.py` (dois GLB, malha por malha) |
| Gerador | `modelo_patio.py` (GLB, peças, planta). Uso: `modelo_patio.py $O $WEB data/rogacionista/modelo_patio_pecas.csv`; lê `medidas.csv` por `medidas.py` |
| Leitura da foto | `recorte.py`, `visao_geral.py`, `vista_ret.py` (perspectiva e zênite), `retifica_plano.py` (plano vertical ou horizontal), `elevacao.py`, `planta_altura.py`, `planta_piso.py`, `planta_rumo.py`, `raio_plano.py`, `tri_vista.py` |
| Medidas específicas | `rodape_plano.py`, `altura_porta.py`, `altura_camera.py`, `altura_por_pedestal.py`, `pedestais_elev.py`, `base_pedestal.py`, `degraus_escada.py`, `rampa_faixas.py`, `aros_quadra.py`, `bloco_cobogo.py`, `piso_quadra.py`, `luminarias_ginasio.py`, `luzes_topo.py`, `nos_trelica_3d.py`, `perfil_faixa.py`, `faixas_vigas.py`, `vigas_corredor.py`, `forro_ginasio.py`, `mosaico_entrada.py` |
| Estéreo e varreduras | `varre_plano.py`, `varre_forro.py`, `varre_tela.py`, `varre_teto.py` (rejeitado para a treliça), `altura_forro.py`, `campo_piso.py`, `mapa_rede.py`, `tela_contra_parede.py` |
| Casamentos e alturas | `pontos_lg.py`, `casa_lg.py`, `alturas_lg.py` (Δz pela elevação da linha entre câmeras; só grava JSON se receber o 4º argumento), `altura_piso_lg.py`, `nuvem_lg.py`, `ajuste_global.py` |
| Ajustes | `ajuste_ala.py` (ajuste conjunto), `ajusta_pose_obs.py`, `ajusta_arestas.py`, `ajusta_piso.py`, `ajusta_render.py` (renderizar e comparar) |
| Inclinação | `inclinacao.py` (verticais; respeita `manual`), `inclinacao2.py` (pontos de fuga) |
| Conferência do modelo | `sobrepoe.py` (todas as arestas), `sobrepoe_raios.py` (arestas visíveis, por raios), `auditoria.py` (nota por esfera), `furos.py`, `confere_quadra.py`, `confere_obs.py`, `caminhada.py`, `corte_planta.py` |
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

1. Rodar `testa_geo.py`, `testa_modelo.py` e `testa_medidas.py`, e o pyflakes nas ferramentas ativas.
2. Regerar o modelo e rodar `equivalencia.py` contra a versão anterior: só pode mudar o que a rodada quis mudar.
3. Sobreposição de raios com olho nas linhas verdes, em várias esferas.
4. Visualizador no Chrome em vários ângulos, com a câmera posicionada de propósito.
5. Plantas, cortes (`corte_planta.py`), auditoria em todas as esferas, furos, caminhada.
6. Procurar código engolido por comentário (o lint de `testa_modelo.py`).
7. Registrar no diário (evidência, erros, o que foi rejeitado) e atualizar este documento se algum valor ou regra mudou.
8. Commit só dos caminhos do piloto (`data/rogacionista`, `docs/ROGACIONISTA_*.md`, `tools/rogacionista`). Push só com aprovação explícita do usuário.

## 7. Valores atuais e questões em aberto

**Medidos e em uso:**
- **Escada azul da cantina** (u −13,25 a −12,06, v até 15,75): 20 espelhos de 0,167 m até 3,34 m e piso de 0,262 m, contados nas arestas horizontais de dois planos retificados. Em 07/12/2026: 19 pisos (N espelhos → N−1 pisos; o 1º bocel passa de 10,51 para 10,77), longarinas como chapas. Em 08/12/2026 a borda inferior foi ajustada pelo gradiente azul da 22 ao longo da reta: z = (v − 11,36)·tan 33,8° (nota 96 contra 8 da reta provisória de 11,10 e 32,5°, que ficava 0,14 m alta em v 12). Segunda fonte só a 26, fraca (escada atrás de um pilar), que concorda na posição: z 0,48 em v 12 e 2,95 em v 15,75, contra 0,43 e 2,94. A 25 não vê a escada; 52 e 53 a têm atrás das chapas do guarda-corpo. O afinamento da chapa (0,52 m de altura vertical em v 12, 0,40 m na cabeça) vem de uma fonte só, e a retificação de 18/11 na mesma 22 dava 32–33°. Altura do corrimão 1,0 é suposta.
- **Pátio:** as alturas relativas das câmeras (pares LightGlue robustos, âncora 13) dão o piso do pátio plano em ±0,07 m. As esferas 10 e 12, ao norte, ficam em +0,02, e as 14 e 15, ao sul, em −0,07 e −0,05, a cerca de 1,5σ: há um caimento leve para o sul, não comprovado. A entrada (1 a 9) fica no nível do pátio em ±0,05 m, como no modelo.

**Em aberto, com o que falta:**

| Questão | Estado |
|---|---|
| Nível do foyer (19 a 24) | O modelo tem o piso a +0,35, pela leitura da 16, que deu de 0,24 a 0,41. O único par LightGlue que liga o grupo ao pátio (16-21, 19 casamentos) dá +0,12 ± 0,06. Teste de escala da planta do corredor: sem pico. Se a rampa tiver o comprimento das faixas lidas (cerca de 2,4 m), +0,35 dá cerca de 15%, acima do limite de 12% que a própria leitura admite. Falta triangular as faixas da rampa pelas esferas 16 e 21 juntas |
| Capela (18) | A câmera está 0,09 ± 0,05 m abaixo do padrão, por dois métodos: escala da planta do pátio vista pela porta, e o ajuste global anterior. Os pares LightGlue 16-18 e 15-18 dão −0,20 a −0,25, mas olham pela porta de vidro e são tidos como enviesados. Piso mais baixo ou tripé mais baixo: **ilegível** pelas fotos. Modelo sem mudança |
| Rumo da esfera 52 | Cerca de 351,5°; falta reler as peças com ele |
| Forro do corredor da ala de cima | Não é plano; o modelo o tem plano |
| Altura de câmera por esfera | Está só nas poses; não há tabela com a fonte de cada valor |
| Ajuste da ala | A escala SN/SS sai quase só da prioridade. Há um modo de cisalhamento fraco, que não é bem determinado pelas fotos (ver relatório v6b) |
| Itens antigos | Lista "Erros em aberto" no fim do diário (ginásio, auditório, ala sul, corredor amarelo) |

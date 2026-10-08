# Qualidade da geração — auditoria e correções sistêmicas

Este documento registra uma passada de rigor sobre o **pipeline de geração**
(não sobre um módulo isolado): os defeitos encontrados atuavam sobre **todo**
elemento gerado, em **toda** região, e por isso degradavam o mundo inteiro
independentemente do capricho de cada gerador individual (prédios, vias,
Cerrado...). Cada item abaixo traz: o sintoma visível no mundo, a causa exata
no código (com o arquivo), a correção, e **como verificar** — testes unitários
novos cobrem cada um, e os testes de fumaça existentes (que rodam o binário
real com provedores locais) continuam passando.

Nenhuma flag nova foi criada: todas as correções valem para quem já roda
`pincelism --bbox ...` hoje. Comportamentos que dependiam de flags
(`--terrain`, `--no-ambient-forest`, `--city-boundaries`) continuam
respeitando-as.

---

## 1. Merge de provedores dizimava o próprio OSM

**Sintoma.** De duas ruas que se cruzam, só uma aparecia; de dois prédios
vizinhos com caixas envolventes encostadas, um sumia; polígonos de uso do solo
que se tocam eram descartados aos montes. O mundo saía "ralo" — e o efeito
crescia com a densidade da área (justamente no Guará/Plano Piloto).

**Causa.** `ProviderManager::resolve_collisions` (`src/providers/mod.rs`)
descartava **qualquer** feature cujo AABB intersectasse o AABB de outra já
aceita do mesmo `SemanticGroup`, sem olhar de onde cada uma veio. Com um único
provedor (o caso padrão: só OSM, prioridade 10 para tudo), a função — cujo
objetivo declarado era "dois provedores diferentes não devem gerar o mesmo
Building no mesmo lugar" — deduplicava o OSM contra ele mesmo. Todas as vias
são `SemanticGroup::Highway`; duas vias que se cruzam **sempre** têm AABBs que
se intersectam.

**Correção.** Uma feature só é descartada se uma feature já aceita (1) veio de
**outra fonte**, (2) tem prioridade **estritamente** maior, (3) é do mesmo
grupo semântico e (4) cobre pelo menos 50% do AABB da candidata (é "o mesmo
objeto", não um vizinho encostado — `aabb_coverage_ratio`). A mesma fonte
nunca colide consigo mesma. Buckets espaciais agora usam `div_euclid`
(coordenadas negativas — o caso normal a oeste do Marco Zero — antes caíam em
buckets inconsistentes em torno de zero).

**Verificação.** `providers::tests::*` (8 testes): ruas cruzadas mantidas,
prédios adjacentes mantidos, lote GDF (prioridade 1) substitui o prédio OSM
equivalente, sobreposição parcial (<50%) mantém ambos, grupos diferentes nunca
colidem, prioridades iguais de fontes diferentes mantêm ambos, coordenadas
negativas.

---

## 2. Terreno: cache absoluta, consulta relativa → mundo sempre plano

**Sintoma.** Com `--terrain`, os tiles SRTM eram baixados, processados,
logados ("Realistic elevation: ... stretched to N blocks") — e o mundo saía
**plano** em `ground_level`. LiDAR local idem.

**Causa.** `Ground::level(XZPoint)` (`src/ground.rs`) sempre foi consumido com
coordenadas **relativas** ao canto mínimo do `XZBBox` (`WorldEditor::
get_ground_level` subtrai `min_x`/`min_z`; `gui.rs`, `bedrock.rs` e
`buildings.rs` fazem o mesmo). A cache, porém, era populada em
`data_processing.rs` com chaves **absolutas** `(x, z)`. No Arnis original a
bbox começa em (0, 0) e as duas convenções coincidem; neste projeto o `XZBBox`
é ancorado no Marco Zero de Brasília, e o Guará fica ~15.000 blocos a oeste —
**nenhuma** consulta encontrava a chave e todas caíam no fallback plano.

**Correção.** `Ground` guarda a **origem** do grid e converte internamente:
`level`/`surface_level` seguem aceitando coordenadas relativas (contrato
legado, sem quebrar chamadores) e `level_abs`/`surface_level_abs`/`get_biome`
aceitam absolutas. `advertising.rs`, que já passava coordenadas absolutas para
`surface_level`, usa a variante absoluta explícita.

Consequências arrastadas pela mesma correção:

- **Grade única para o mundo inteiro.** O fatiamento por região (~262 mil
  inserções de hash por região de 512×512) foi eliminado: `Ground` referencia
  a grade densa inteira por `Arc`, sem cópia. Geometria que "vaza" para a
  região vizinha (pontes, avenidas, telhados) consultava um chão que não
  existia naquela fatia e ganhava degraus exatamente na borda de região;
  agora consulta a mesma grade. Fora do bbox, devolve a cota da borda mais
  próxima em vez de "plano".
- **`elevation_enabled` só quando há dado.** Antes, `--terrain` com falha de
  download deixava o `Ground` "habilitado" com cache vazia — módulos como
  `highways.rs` (pontes sobre vale) tomavam decisões de terreno sobre um chão
  chato. Agora há aviso explícito no log e o `Ground` é plano de verdade.
- **DEM local re-baseado.** `DemProvider` produz cotas em datum **absoluto**
  (`ground_level + metros × scale_v`, ~1.300 blocos para o Planalto Central);
  eram fundidas cruas sobre o SRTM (datum relativo, mínimo em `ground_level`)
  — o trecho coberto pelo DEM virava um platô acima do teto do mundo,
  truncado em Y=319. `Ground::assemble` re-baseia o DEM pelo deslocamento
  mediano nas colunas em comum com o SRTM (ou pelo próprio mínimo, sem SRTM);
  o DSM recebe o mesmo deslocamento.

**Verificação.** `ground::tests::*` (7 testes): consulta relativa e absoluta
concordam com origem não nula; clamp fora do grid; plano sem fontes; DEM
re-baseado sobre SRTM; DEM sozinho ancora o mínimo em `ground_level`; DSM;
reamostragem de grade de outra dimensão. O teste de fumaça
`terrain_providers_smoke_test` (LiDAR + DEM + MapBiomas reais, sem rede)
continua passando.

---

## 3. Grade de elevação: dimensão errada, amostragem por "salpico", picos cortados

**Causas e correções** (`src/elevation_data.rs`):

| Antes | Agora |
|---|---|
| Grade dimensionada por `geo_distance × scale_h` (Haversine), diferente da fórmula ENU do `XZBBox` — divergiam por alguns blocos, deixando uma faixa plana numa borda. | Grade com **exatamente** `width × height` do `XZBBox`. |
| Cada pixel Terrarium (~4,8 m no zoom 15) era jogado na célula mais próxima; com células de 0,75 m, >95% da grade ficava vazia e era preenchida por dilatação 3×3 iterativa (degraus), depois disfarçada por um blur cujo σ crescia com o tamanho do mapa (~22 blocos num mapa de 2 km). | **Interpolação bilinear** dos 4 pixels vizinhos (também através de bordas de tile), por célula, com a **inversa exata** do `CoordTransformer` (a mesma projeção das ruas e prédios). Blur residual pequeno e constante (σ = 6 blocos SRTM, 1,5 LiDAR). |
| Filtro de outliers descartava tudo fora dos percentis 1–99: num bbox com um único morro, o topo dele (1% da área) era achatado. | Só valores fisicamente impossíveis (`< -500 m`, `> 9.000 m` — os voids do SRTM) e picos isolados de 1 célula (> 25 m acima da mediana dos 8 vizinhos) são removidos. |
| Preenchimento de buracos O(iterações × N) (uma falha de tile de 256 px exigia centenas de passadas sobre a grade inteira). | Preenchimento pelo vizinho válido mais próximo em BFS multi-fonte, O(N). |
| Teto vertical `MAX_Y = 4064` ("datapack"), inexistente no escritor de chunks (que trunca em 319). | `ground::TERRAIN_MAX_Y = 319 − 100` (folga para edificações); a compressão vertical usa esse teto real. |
| Pontos LiDAR mapeados por interpolação linear em graus. | Projetados pela transformação direta do `CoordTransformer` para a coluna exata. |

**Verificação.** `elevation_data::tests::*` (9 testes): decode Terrarium,
continuidade bilinear através da borda de tile, tile ausente cai nos taps
disponíveis, BFS de preenchimento, spike vs. crista, saneamento de valores
implausíveis, blur normalizado, quantização (mínimo → `ground_level`,
`scale_v`), compressão sob o teto.

---

## 4. Bordas de região: metade dos vazamentos era perdida

**Sintoma.** Ruas cortadas ao meio exatamente em múltiplos de 512 blocos;
prédios com uma fatia ausente; lagos com um quadrante faltando. Elementos
grandes parcialmente fora do bbox (um lago, uma rodovia) às vezes não
apareciam **nada**.

**Causa.** O Scanline (`data_processing.rs`) executa cada elemento **uma vez**,
na região do seu **centroide**, e roteia os blocos que caem fora dela para o
Halo Cache, replayado quando a região destino vira ativa. A varredura é `rz`
crescente e, na linha, `rx` crescente — então tudo o que o elemento pintasse
em regiões "anteriores" (à esquerda/acima do centroide) ia para o Halo de uma
região **já selada em disco** e nunca mais era escrito. Centroide fora do bbox
⇒ região nunca varrida ⇒ elemento nunca executado. Além disso, `Feature`s de
provedor (CAESB, advertising) eram executadas em **toda** região que o AABB
intersectasse — um duto de 2 km era desenhado 4–5 vezes, com proveniência em
dobro.

**Correção.**

- **Região-âncora = canto mínimo do AABB** do elemento, recuado por uma margem
  de alcance (`ELEMENT_REACH_MARGIN = 64` blocos: brush do Eixo Monumental,
  copas, beirais, pilares) e **recortado** ao intervalo varrido. Prova
  simples: toda coordenada que o elemento toca tem `z ≥ min_z − margem`
  (logo `rz ≥ âncora`) e, na mesma linha, `x ≥ min_x − margem` (logo `rx ≥
  âncora`) — **todo vazamento é para frente**, para uma região que ainda vai
  replayar o Halo antes de selar. Provedores diretos usam a mesma âncora, uma
  vez só.
- **Halo como log de operações com a semântica do Core.** O Halo antigo
  guardava só "posição → bloco", sobrescrevendo incondicionalmente e
  descartando whitelists/blacklists e **propriedades** (orientação de escada,
  meia-laje): na borda de região, uma via sobrescrevia a parede de um prédio
  que dentro da região ela respeitaria, e escadas viravam blocos sem
  orientação. Agora cada escrita adiada guarda seu modo (`IfAbsent`,
  `Whitelist`, `Blacklist`, `Force`) e propriedades, e é replayada **na
  ordem**, **depois** do chão da região existir — exatamente a decisão que
  teria sido tomada in-core. Um estado "sombra" mantém as leituras
  antecipadas (`check_for_block_absolute`) coerentes.
- **Segunda passada para o que ainda vaza para trás.** A âncora cobre os
  ELEMENTOS; a floresta ambiente, porém, é gerada por chunk (não por
  elemento) e planta copas/troncos caídos na borda oeste/norte de cada região
  — que caem na região anterior, já selada. Medido na geração real do Guará
  I+II: **1,25 milhão** de operações nessa situação, antes simplesmente
  perdidas (copas cortadas em linha reta a cada 512 blocos). Agora, no fim da
  varredura, `WorldEditor::flush_pending_halo` relê cada região afetada do
  disco (`load_java_region_from_disk`: paleta + índices empacotados,
  propriedades de blockstate e `block_entities` preservados), replaya as
  operações com a semântica normal e regrava. Só no formato Java; no Bedrock
  o log avisa a quantidade não aplicada.

**Verificação.** `data_processing::anchor_tests::*` (5 testes, incluindo a
propriedade "a âncora nunca vem depois de qualquer região tocada na ordem da
varredura") e `world_editor::halo_tests::*` (replay com cada modo contra um
chão pré-existente; propriedades preservadas; estado sombra em ordem; e a
segunda passada gravando/relendo um `.mca` real e conferindo, com o parser da
`fastanvil`, que o bloco vazado apareceu e os originais — inclusive uma
escada com `facing` — sobreviveram).

---

## 5. Floresta ambiente do Cerrado nascia dentro da cidade

**Sintoma.** Árvores e sub-bosque em quintais de quadra residencial, campos
de futebol, estacionamentos de terra, cemitérios, pátios industriais,
canteiros de obra — em qualquer bloco cuja superfície não fosse uma de meia
dúzia de "proibidas" (asfalto, concreto, água).

**Causa.** `tree::generate_chunk` usava uma **lista curta de superfícies
proibidas**; qualquer outra (grama, terra, farmland, podzol, areia...) era
considerada mata. Uma quadra `landuse=residential` é pintada de grama/terra
pelo gerador de uso do solo — e virava floresta.

**Correção.** A regra foi invertida para uma **lista positiva**
(`tree::is_wild_ground`): a mata só nasce onde (a) a superfície ainda é o
`GRASS_BLOCK` base do mundo — qualquer gerador que já passou deixou outra
superfície; (b) a coluna está **fora de toda área mapeada**
(`FloodFillCache::collect_mapped_area_coverage`: um bitmap de 1 bit/coluna
com todo polígono fechado/multipolígono de `landuse`, `leisure`, `amenity`,
`natural`, `water`, `waterway`, `aeroway`, `man_made`, `power`, `military`,
`tourism`, `shop`, `historic`, `place`, `parking`, `highway`+`area=yes` e
prédios); (c) está a mais de 2 blocos de qualquer prédio (copa não atravessa
parede). O bitmap só é construído quando a floresta está ligada. A árvore
também passa a usar a cota real da coluna final (depois do jitter), não a da
coluna de origem.

**Verificação.** `floodfill_cache::mapped_area_tests::*` (4 testes: polígono
residencial cobre o interior; via aberta não é área, praça `area=yes` é;
polígono não fechado é ignorado; cerca não conta).

---

## 6. Spawn do jogador a 150 blocos de altura

**Sintoma.** O jogador nascia no ar e caía dezenas de blocos (com `--terrain`,
morria na queda).

**Causa.** `data_processing.rs` corrigia o Y do spawn para o terreno **durante**
a geração (com um `Ground` fictício plano, ainda por cima) e, logo depois,
`main.rs` chamava `set_player_spawn_in_level_dat`/`set_spawn_in_level_dat`,
que **sobrescreviam** o Y com um 150 fixo — nos dois builds (com e sem GUI).

**Correção.** Um único ponto (`main.rs`, após a geração) grava X, **Y real do
terreno + 3** e Z via `world_utils::set_spawn_in_level_dat`, usando o mesmo
`Ground` definitivo do mundo. As duas funções redundantes de `gui.rs` foram
removidas.

---

## 7. `describe_sources` (WIP que quebrava o CI)

O commit anterior deixou `DataProvider::describe_sources()` como stub sem
chamadores — `cargo clippy -D warnings` (o gate do CI) falhava com
`method describe_sources is never used`. Concluído: todos os provedores de
arquivo/endpoint reportam a fonte exata (o PostGIS omite credenciais),
`ProviderManager::fetch_all` loga cada fonte ao iniciar o provedor, e
`provenance_summary.json` ganhou a seção `dataSources` (provedor → fontes).

---

## Como reproduzir a validação

```bash
export LIBCLANG_PATH=/usr/lib/llvm-18/lib   # só neste ambiente (ver COMPILACAO_E_VALIDACAO.md)
cargo fmt -- --check
cargo clippy --all-targets --all-features -- -D warnings
cargo clippy --all-targets --no-default-features -- -D warnings
cargo test --all-targets --all-features
cargo test --all-targets --no-default-features
```

Os testes de fumaça (`tests/multi_provider_smoke.rs`) rodam o binário real,
offline, com fixtures de todos os provedores locais — inclusive
`--terrain` com LiDAR + DEM + MapBiomas — e validam que os chunks gravados são
legíveis pelo parser de produção da `fastanvil`.

## O que NÃO foi alterado (de propósito)

- Nenhum gerador individual (`buildings.rs`, `highways.rs`, ...) teve sua
  estética mudada: as correções são de infraestrutura (roteamento, terreno,
  merge, spawn). O ganho visível vem de esses geradores finalmente receberem
  os dados certos (terreno real, todas as features, blocos completos nas
  bordas).
- O modo HUD interativo (`generate_region_from_global`, só sem `gui`) continua
  com chão plano e sem floresta ambiente, como documentado em
  `data_processing.rs`.

---

# Parte II — Escala de roleplay: metrô, vias, quadras, comércio e providers

Segunda rodada, disparada pela geração real do Guará I+II (bbox
`-15.86,-47.99,-15.80,-47.95`, 341 mil elementos OSM). O bairro era
reconhecível, mas faltavam exatamente as coisas que o tornam o Guará: o
Metrô-DF e suas estações, as quadras esportivas das QE/QI, as ruas com cara de
rua e o comércio das entrequadras. A auditoria foi feita **contra os dados**
(contagem por tag do que o Overpass devolve × o que o `dispatch_element`
efetivamente desenha, via `provenance.json`), não por impressão visual.

## 8. Metrô-DF: enterrado por regra de tipo, estações nunca desenhadas

**Sintoma.** Nenhuma linha, nenhuma estação (Feira, Guará, Arniqueiras,
Shopping), nenhum acesso.

**Causa.** `railways.rs` tratava `railway=subway` como "sempre túnel" (regra
por TIPO) e cavava a via 10 blocos abaixo do chão mesmo onde o OSM marca
`tunnel` ausente, `bridge=viaduct` ou `layer=1` — no Guará a Linha Verde é
quase toda de superfície/elevada. As estações são **nós** (`railway=station`,
`railway=subway_entrance`) e o `dispatch_element` não tinha ramo para
`railway` em nós: descartados em silêncio (0 despachados na proveniência).

**Correção.**
- `railways.rs`: `is_tunnel_way`/`is_elevated_way`/`vertical_offset(layer,
  tunnel, elevated)` decidem pela TAG (`tunnel=*`, `bridge=*`, `layer`,
  `location`), não pelo tipo. Túnel: `layer.min(-1)·10` (piso ≥ −40); elevado:
  `layer.max(1)·6+1` com tabuleiro de viaduto (`LIGHT_GRAY_CONCRETE`, guarda-
  corpo `STONE_BRICK_WALL`, pares de pilares a cada 14 pontos); superfície com
  cerca de faixa de domínio (`IRON_BARS`). `subway|light_rail|monorail`
  contam como metrô para o desenho do trilho.
- `stations.rs` (novo): `RailIndex` (segmentos, entradas, estações) constrói
  a estação a partir do nó e do trilho mais próximo: plataformas laterais
  alinhadas ao eixo (`OrientedFrame`), 60 blocos de meia-extensão, faixa
  tátil amarela, bancos, pilares; caixa subterrânea iluminada quando o trilho
  está em túnel; cobertura pelo `landmarks::generate_unique_landmark` quando a
  estação tem nome conhecido (mesma lógica de marcos), cobertura genérica
  caso contrário; placas "METRÔ-DF"; acessos (`subway_entrance`) ligados por
  poço com escada + corredor até a plataforma. `buffer_stop` e `halt` também.
- **Leito contínuo.** Medido no mundo v7: o laço de `generate_railways`
  pinta um disco de leito por PONTO da polilinha, e a clotoide devolve só os
  vértices (2 pontos numa reta, amostras espaçadas nas curvas) — o metrô saía
  pontilhado e os viadutos de 2 nós da Feira e do Shopping não existiam (a
  seção transversal no meio deles era chão urbano). `densify_polyline`
  (Bresenham entre vértices) alimenta os dois laços de desenho; pilares e
  luminárias passam a ser espaçados em blocos, como o comentário já dizia.
- Terminais de ônibus (`amenity=bus_station`, `public_transport=station` em
  way/relation) reutilizam `landmarks::generate_terminal_rodoviario` (a
  Rodoviária do Plano já existia; só foi parametrizada em altura).
- Paradas (`public_transport=platform` em nó) usam o abrigo já existente,
  extraído para `highways::generate_bus_shelter`.

## 9. Vias: tudo despachado, nada parecia rua

**Sintoma.** "Parece que não gerou as vias." A proveniência mostrava 100% das
`highway=*` despachadas — o problema era o desenho: cinza uniforme, largura
fixa, sem meio-fio, sem calçada, sem faixa, sem poste.

**Correção (`highways.rs`).**
- Asfalto real (`BLACK_CONCRETE`) para toda via motorizada; `surface=*` do OSM
  respeitado (paralelepípedo, terra, cascalho, concreto).
- Largura por dado: `width=*` em metros ou `lanes=*`
  (`lanes_to_half_width`, compartilhada com `bridges.rs`); tipologias do DF
  (Via Guará, via local com faixa de estacionamento e canteiro de 3, motorway
  com acostamento); `service=parking_aisle|driveway` estreitos.
- Sinalização: `oneway` → tracejado branco; duas mãos com ≥6 de largura →
  linha dupla amarela contínua (`lane_divider_offset`); faixas laterais.
- Zona 3 de meio-fio (`POLISHED_ANDESITE` + `SMOOTH_STONE_SLAB`) e calçada de
  2 blocos, desligáveis por `sidewalk=no`.
- Iluminação pública a cada 34 blocos, lados alternados, com o poste padrão
  Neoenergia extraído de `amenities::place_neoenergia_pole` (o ÚNICO poste do
  motor — vias, estacionamentos, quadras); `lit=no` respeitado.
- `highway=corridor` (indoor) ignorado; `street_lamp` em nó usa o mesmo poste.

## 10. Quadras esportivas por modalidade

**Sintoma.** `leisure=pitch` virava um retângulo verde.

**Correção.** `sports.rs` (novo): `classify` por `sport=*` (sem tag: >3500
blocos → futebol, senão poliesportiva), `default_surface` por modalidade,
`generate_pitch` desenha marcações em coordenadas locais do
`OrientedFrame::from_polygon` (retângulo de área mínima — as quadras do Guará
raramente estão alinhadas aos eixos): futebol/society (grande área, círculo
central, traves), basquete (garrafão, cestas), vôlei/tênis (rede), futsal,
skate (rampas). Alambrado via `barriers::generate_barriers` (way sintético
`barrier=fence`+`fence_type=chain_link`, altura 3) e quatro postes de canto.
`oriented_frame.rs` também substitui a estimativa de ângulo de
`landmarks::get_oriented_bounds`.

## 11. Comércio: o uso estava nos nós, não nos prédios

**Sintoma.** "Problema com a estrutura dos negócios." Dos 24.600 prédios do
Guará, 24.410 são `building=yes` sem uso; o uso está em **nós** dentro deles
(`shop=*`, `amenity=restaurant`, `office=*`...). O Overpass nem baixava
`shop`/`office`/`craft`/`healthcare`, e o dispatcher não desenha nada para um
nó `amenity=restaurant` solto — o comércio inteiro sumia e cada loja era uma
casa genérica.

**Correção.**
- `retrieve_data.rs`: a consulta pede `shop`, `office`, `craft`,
  `healthcare`, `public_transport`, `sport`, `playground`.
- `poi_enrichment.rs` (novo, pré-passe antes do dispatch): índice espacial
  dos POIs (nós e também ÁREAS de uso sem `building` — lojas indoor do
  shopping/feira com `indoor`/`level`, pátios institucionais — pelo
  centróide); para cada prédio, o POI dominante contido no polígono (ray
  casting) injeta as chaves de uso que faltam, o `name` e `poi:count`.
  Assim a lógica que JÁ existia passa a valer sem código novo:
  `BuildingCategory::from_element`, `buildings_interior::detect_tipologia`,
  `eh_uso_misto_comercio_terreo`.
- `buildings.rs`: `building=yes|commercial|retail` com `amenity`/`shop`/
  `office`/`tourism`/`healthcare` cai na categoria certa (hospital, escola,
  escritório, hotel, comércio); prédio comercial baixo ganha térreo de
  vitrine (vidro com pilares, toldo colorido por `VITRINE_COLORS`).
- `amenities::generate_institutional_grounds` (novo): áreas `amenity=school|
  hospital|place_of_worship|police|...` sem `building` (36 escolas no Guará)
  caíam no `_ => {}` e não geravam nada; agora o piso sai de
  `landuse::generate_landuse` (estilo `education`/`religious` já existente) e
  o alambrado de `barriers` via `sports::place_fence`, que copia `amenity`/
  `landuse`/`name` para `barriers` aplicar a semântica de escola (4 m) que ele
  já conhecia. O piso pavimentado só em lotes de até 2.500 blocos (pátio);
  campi maiores (o Batalhão do Guará tem 83 mil blocos, a mediana dos 57
  terrenos é 6,5 mil) ficam gramados e só ganham a cerca — pavimentar tudo
  virava uma mancha branca do tamanho de uma quadra na geração real.

## 12. Auditoria dos providers: onde eles conflitavam

Os **tradutores de atributos** de cada provider (Shapefile GDF, GeoJSON,
GeoPackage, PostGIS, KML, CSV...) foram mantidos intactos: são conhecimento de
domínio de cada fonte e a organicidade do resultado depende deles. O que foi
corrigido é a **interface** entre eles e o merge.

| Conflito | Efeito | Correção (aditiva) |
|---|---|---|
| Shapefile GDF projetava com equirretangular própria (`project_to_minecraft_xz`), não com o `CoordTransformer` do mundo | Lotes/edificações do SITURB deslocados dezenas de blocos em relação ao OSM; culling por bbox errado | `gdf_provider.rs` usa `llbbox_to_xzbbox` + `transform_point` e descarta pelo `XZBBox` real |
| Quatro tradutores mapeavam `USO=Residencial` → `building=residential` | Camada "Lotes Registrados" virava um prédio por LOTE; com prioridade 1 e grupo `Building`, esses lotes ainda **substituíam** os prédios reais do OSM no merge | `providers::uso_to_tag(uso, has_structure)`: prédio só com evidência estrutural (pavimentos/altura) ou camada de edificações; senão `landuse=residential|retail|institutional|industrial`. Fallback `building=yes` não é mais aplicado quando há `landuse` |
| Grupos semânticos divergentes (OSM punha `railway` em `Highway`, KML em `Railway`; PBF `natural` em `Terrain`, GeoJSON em `Natural`) | `resolve_collisions` só deduplica no MESMO grupo → o dado prioritário nunca substituía o duplicado | `providers::semantic_group_from_tags` canônico; OSM/PBF `railway` → `Railway`; GeoJSON/GPKG/PostGIS usam o canônico como fallback (override explícito respeitado) |
| OSM (10) e PBF (10) com a mesma prioridade | Duplicatas quando os dois estão ativos: empate não é resolvido | Documentado; não alterado (o PBF é alternativa offline ao OSM, não complemento) |

Prioridades em vigor (`main.rs::register_providers`, menor = vence):
LiDAR, CityGML, IFC, Mesh, PostGIS, GDF Shapefile, GeoJSON, GeoPackage,
Indoor/Utility = **1**; WFS, KML, 3D Tiles = **2**; CSV, MVT = **5**;
OSM, PBF = **10**. Regra: o dado governamental/levantado vence o
crowdsourced no mesmo grupo semântico e com ≥50% de sobreposição de AABB.

## 13. O chão nascia antes dos elementos e engolia toda pintura de piso

**Sintoma.** Depois de tudo acima, a geração real do Guará v2 ainda mostrava
as ruas da QE 17 como uma faixa contínua de andesito polido — sem asfalto — e
quadras/pátios sem piso. Medido no mundo gerado (seção transversal de uma
`highway=residential`, via o endpoint `/chunk` do visualizador): 20 colunas
com a mesma cor de superfície do chão urbano; e uma rua da Candangolândia
(terreno a −11) com asfalto **flutuando na cota 0**.

**Causa (duas, anteriores a este branch).**
1. O Scanline preenche o chão de cada região (passo 2) ANTES de despachar os
   elementos (passo 4), e a escrita padrão do motor,
   `set_block(..., None, None)`, é "só se vazio". No Arnis original o chão
   nasce DEPOIS dos elementos, então toda pintura de piso vencia o terreno;
   aqui ela batia no bloco de chão e era descartada em silêncio — 19 pontos
   de escrita em 8 módulos (asfalto e faixas de `highways`, pisos de
   `landuse`/`leisure`/`sports`/`stations`, água, pátios). Enquanto o mundo
   era plano (defeito 2), o problema ficou mascarado; com terreno real ele
   apareceu em todo lugar.
2. `highways.rs` calculava a cota de pintura como `ground.max(current_y)`,
   com `current_y` RELATIVO (0 no nível da rua, >0 em rampa): com terreno
   positivo a via caía exatamente na cota do chão já preenchido (e era
   descartada pelo item 1); com terreno negativo a via ficava na cota 0,
   flutuando.

**Correção.**
- `WorldEditor` ganha um registro de **superfície de terreno intocada**
  (`terrain_surface_y`, 512×512 por região): o passe de chão escreve por
  `set_terrain_surface_absolute`, e para qualquer escrita de ELEMENTO
  (if-absent, whitelist, blacklist, com propriedades, replay do Halo) essa
  coluna conta como VAZIA até a primeira escrita consumi-la. Blocos postos por
  elementos continuam protegidos exatamente como antes. Na 2ª passada do Halo
  (região relida do disco) a superfície é reconhecida pela heurística "bloco
  de chão do passe de terreno na cota exata do `Ground`".
- `highways.rs`: `paint_y_at(x, z) = solo local + current_y` (ou a cota
  absoluta do tabuleiro em ponte de vale) é a única fonte de verdade para
  asfalto, bordas, faixas, divisórias e pilares; o aterro de rampas é
  relativo ao solo. `SAFE_FOR_SIDEWALK` inclui o andesito do chão urbano para
  meio-fio e calçada existirem também dentro da mancha urbana.
- **Precedência de piso entre regiões.** Medido de novo depois da correção
  acima: a rua da QE 17 virou GRAMA. O polígono `landuse=residential` "QE 17"
  está ancorado na região (−34, 9) e a rua na (−33, 9); o gramado do landuse
  chega à região da rua pelo Halo, que é replayado ANTES dos elementos da
  própria região — então a primeira escrita era a do landuse, e a via (que
  respeita o que já existe) perdia. A ordenação por prioridade dentro da
  região nunca valeu ENTRE regiões. Agora cada coluna guarda também a
  precedência (`osm_parser::get_priority`) de quem pintou a superfície
  (`surface_writer_priority`), a precedência viaja com cada `HaloOp`, e um
  elemento mais específico repinta o piso de um mais genérico qualquer que
  seja a ordem de chegada; empate = o primeiro fica (Arnis). A escada de
  prioridade foi refinada para isso: prédio > via > trilho > rio > lago >
  cerca > piso esportivo/estacionamento > equipamento (`amenity`,
  `man_made`, ...) > lazer e natural > `landuse` > `place` (antes toda ÁREA
  empatava em 6).
- **Dois artefatos do pincel de via que o chão pré-preenchido escondia.**
  (a) A Zona 1 ("canteiro central") era pintada com `dist <= raio` mesmo com
  raio 0 — uma linha de grama no eixo de TODA via; agora só com raio > 0.
  (b) Em trechos diagonais, pincéis perpendiculares saindo de pontos de
  Bresenham 8-conexos deixam buracos em xadrez (a célula entre duas linhas
  paralelas vizinhas nunca é amostrada), que apareciam como grama no meio do
  asfalto; o pincel agora sub-amostra a meio bloco na largura e ao longo da
  via apenas nas diagonais (raio de cobertura do reticulado 0,5 ≈ 0,35 <
  0,5, logo toda célula do retângulo varrido é atingida). (c) A Zona 2
  (asfalto) começava em `dist > raio do canteiro`, que com raio 0 exclui a
  coluna do eixo — a linha central ficava sem pavimento (grama, depois
  andesito do chão urbano); sem canteiro o eixo agora é asfalto. (d) As
  linhas de vaga junto à guia eram pintadas a cada 4 blocos (zebra contínua);
  agora a cada 7 (≈5,5 m, o comprimento de uma vaga paralela).
- Testes: `untouched_terrain_surface_is_replaceable_exactly_once` (quatro
  modos, fast-path, replay pelo Halo e o caso QE 17 landuse-via) e
  `floor_precedence_puts_specific_before_generic`.

## 14. Árvores "comendo" prédios e ruas (LiDAR, `landuse`, `natural`)

**Sintoma.** Copas atravessando telhados, troncos no meio do asfalto, paredes
com buracos onde uma árvore chegou antes — típico onde a vegetação vem da
nuvem LiDAR, que não distingue copa de telhado, mas também de `landuse` e
`natural=wood` do OSM.

**Causa.** Três mecanismos somados: (1) a árvore chega antes da estrutura
(pelo Halo de uma região vizinha, ou porque a feature de provedor é
despachada depois e o prédio do OSM "só se vazio" já não consegue ocupar o
espaço da copa); (2) a semente da árvore usava uma lista NEGATIVA de blocos
proibidos, e brotava em qualquer superfície fora dela (andesito de calçada,
laje, cascalho); (3) nada removia a copa que ficava sobre a pista.

**Correção.**
- `Block::is_vegetation` (copa, tronco, arbusto, capim) e a regra em
  `WorldEditor::existing_for_write`: para um escritor ESTRUTURAL
  (`get_priority` ≤ 8: prédio, via, trilho, água, cerca, piso esportivo,
  equipamento) a vegetação existente conta como vazia — a parede atravessa a
  copa em vez de nascer com buraco. Vegetação sobre vegetação segue "o
  primeiro fica". Vale in-core e no replay do Halo.
- `Tree::create_*`: a semente só pega em solo natural (lista positiva
  `NATURAL_GROUND`: grama, terra, podzol, areia, musgo); coluna ainda sem
  bloco (região vizinha) continua permitida para não perder copas de borda.
- `highways.rs` chama `clear_vegetation_above` sobre pista e passeio (até 14
  blocos, tolerando vãos de copa).
- Teste em `halo_tests` (copa × parede por prioridade, limpeza sobre a via).

## 15. Merge de provedores: o vencedor herda a semântica que não tem

**Sintoma (mesma família do §14).** Um prédio da nuvem LiDAR (classe 6 →
`building=yes` + `source`, prioridade 1) cobre o prédio do OSM e o substitui
no merge — levando junto nome, pavimentos, `amenity`/`shop`. A mata LiDAR
(`natural=wood`) apaga `leaf_type`/`name` da mata do OSM; a água LiDAR, o
nome do lago. A fonte que **não sabe o que vê** comia a que sabe.

**Correção.** `resolve_collisions` passa a chamar `inherit_missing_semantics`
no momento em que descarta a candidata: o vencedor mantém geometria,
prioridade e tudo que já declarava, e recebe as chaves que não tinha (nunca
`source`/`density`/ids); `merged:source` registra de onde veio a herança
para a auditoria de proveniência. Assim `BuildingCategory`, o enriquecimento
por POIs e as espécies do Cerrado continuam funcionando sobre o contorno
exato do LiDAR/CityGML. Teste
`superseded_feature_lends_its_missing_semantics_to_the_winner`.

## Validação da Parte II

Mesmos comandos da seção "Como reproduzir a validação". Testes novos:
`providers::tests` (`uso_to_tag`, `semantic_group_from_tags`),
`poi_enrichment::tests` (ponto-em-polígono com coordenadas negativas,
dominância institucional > loja, unidade indoor enriquecendo o shopping),
`sports::tests` (classificação), `oriented_frame::tests`,
`railways::tests` (offset por tag), `stations::tests` (índice de trilhos).

---

# Parte III — Vias entre provedores: conflação por linha, pistas duplicadas e sinalização

Terceira rodada, feita no servidor Oracle sobre o branch da nuvem, trazendo
para esta arquitetura o que uma auditoria paralela de vias (branch local
`vias-auditoria-oracle`) tinha encontrado e que a Parte I/II ainda não cobria.
Tudo medido no recorte `--bbox -15.825,-47.985,-15.806,-47.965` (EPTG + norte
do Guará I), gerado pelo commit da nuvem (`a8aa071`) e por esta versão sobre
os MESMOS arquivos (`--file` OSM + `--local-geojson` GDF + `--terrain`).

| | nuvem (`a8aa071`) | esta versão |
|---|---|---|
| vias do OSM desenhadas | 227 | 475 |
| "prédios" do GDF | 4.135 | 3.744 |
| prédios do OSM (antes substituídos por "prédio" falso de calçada/lote) | 4 | 78 |
| células de eixo amarelo no chão¹ | 0 | 6.368 |
| células de sinalização branca no chão¹ | 28.297 | 43.852 |

¹ Contadas lendo os `.mca` numa amostra de 1 a cada 4 chunks (1 de cada 2 em
cada eixo), no bloco logo acima da camada de terra da Scanline.

## 16. Merge de LINHAS: a caixa envolvente não diz se é a mesma rua

**Sintoma.** Ruas do Guará desenhadas duas vezes (o eixo do GDF e a mesma rua
do OSM lado a lado, com dois eixos a 1–2 blocos um do outro) e, ao mesmo
tempo, vias do OSM que sumiam sem ter duplicata: ruas de serviço, calçadas e
trechos da própria EPTG/EPIA.

**Causa.** A regra do §1 (≥50% do AABB da candidata dentro do AABB de uma
feature de outra fonte e maior prioridade) é boa para áreas, mas para linhas
falha nos dois sentidos. A caixa de uma avenida diagonal do GDF cobre o
quarteirão inteiro e "engole" tudo o que está dentro dela; e uma rua longa do
OSM quase nunca tem a caixa ≥50% dentro da de um único trecho curto do eixo do
GDF (o eixo é segmentado a cada cruzamento). Medido no Guará I+II inteiro
(`osm_highways.json` × `gdf_guara_full_merged.geojson`, amostras a cada 4
blocos): a regra descartava **1.711 vias do OSM que não eram a mesma rua**
(779 de serviço, 546 calçadas, 235 residenciais, 8 trechos de motorway e 8 de
trunk) — e cada uma doava suas tags (`footway`, `service`...) à avenida que a
"cobriu" — e deixava passar **457 duplicatas reais**. Além disso a herança de
semântica (§15) copiava `__osm_node_tags__`, as tags POR NÓ (portas,
travessias) que são posicionais: no vencedor, de outra geometria, elas caíam
nos nós errados.

**Distâncias medidas (OSM → eixo GDF mais próximo, mediana):**
residential/tertiary/secondary/primary 1,2–2,0 blocos (a mesma rua);
motorway/trunk 23–36 (EPTG, EPIA e Estrada Parque Guará não existem no eixo de
arruamento do GDF); service/footway/cycleway 20–50.

**Correção (`providers/mod.rs`).** Linhas (`LineString`) saem da regra por
AABB e passam por `LineIndex::conflate`: a candidata é a mesma via se ≥70% do
seu comprimento está a ≤6 blocos de linhas já aceitas (de outra fonte, maior
prioridade, mesmo grupo) — somando TODOS os trechos, não um só. A duplicata:
- é descartada e empresta a semântica que falta (`inherit_line_semantics`)
  só às linhas que ela cobre em ≥50% (a rua transversal não herda o nome); a
  classe `highway` que o tradutor do GDF INFERE do número de faixas
  (`gdf:nrfaixas`) é trocada pela classe curada do OSM, e a inferida fica em
  `gdf:highway_por_nrfaixas`;
- se carrega estrutura (`bridge`/`tunnel`/`layer`), é ela que fica: os eixos
  do GDF que ela cobre inteiros saem, porque o eixo não representa tabuleiro
  nem túnel.
Linha × área nunca colide; áreas e pontos seguem a regra do §1.
`NODE_TAGS_ATTR` entrou em `NON_INHERITABLE_KEYS`.

**Verificação.** `providers::line_conflation_tests` (5 testes): rua do OSM
sobre dois trechos do GDF vira uma rua só e empresta nome/sentido/classe sem
sobrescrever as faixas medidas; serviço e calçada dentro da caixa de uma
avenida diagonal sobrevivem; pista paralela a 15 blocos e rua transversal
sobrevivem sem herdar nome; ponte do OSM substitui o eixo do GDF; tags por nó
não são herdadas.

## 17. Pista de mão única de avenida duplicada ganhava canteiro próprio

**Sintoma.** Na EPTG, grama e faixas de calçada DENTRO do canteiro entre as
pistas; a mureta New Jersey da expressa, quando aparecia, cortava uma das
mãos.

**Causa.** EPTG, EPIA, Eixão, L2 e marginais estão no OSM como DUAS vias
`oneway=yes`, uma por pista; o canteiro real é o vão entre elas. `highways.rs`
aplicava o canteiro da tipologia (`physical_median_radius`: 6 no Eixão, 10 no
Monumental, mureta de 1 na expressa) e o passeio dentro de CADA via. Com
largura vinda de `lanes`, o canteiro ainda "comia" as faixas centrais.

**Correção (`highways.rs`).** Via de mão única não tem canteiro próprio; se a
tipologia é de pista dupla, também não ganha passeio (não se sabe de que lado
fica o canteiro, e o passeio de um lado cairia dentro dele). Via de mão dupla
com `dual_carriageway=yes` (`nrpistas=2` do GDF) ganha canteiro de 2. Quando a
largura vem de `width`/`lanes`, o canteiro soma a ela. `kerb=no` (OSM, ou
`meiofio=Não` do GDF) deixa a guia rente, sem a meia laje.

## 18. A sinalização horizontal nunca era pintada

**Sintoma.** Nenhuma rua com eixo amarelo nem divisória de faixa (0 células de
`YELLOW_CONCRETE` no recorte); só a demarcação de vaga aparecia.

**Causa.** O leito é escrito antes da tinta, pelo mesmo elemento e com a mesma
precedência (§13); eixo, divisórias, bordos e zebra escreviam com
`set_block_absolute(..., None, None)` — "empate = o primeiro fica" —, e o
leito já estava lá. A vaga aparecia porque é escolhida como o próprio bloco do
leito. Na EPTG o tracejado só existia por acaso, no ramo "com canteiro" (a tinta
chegava antes do asfalto naquela célula); tirar o canteiro das pistas de mão
única (§17) o fazia sumir também.

**Correção.** `paint_marking`: toda sinalização pinta com whitelist = o leito
da própria via. Aparece sobre o asfalto, e nunca cai em calçada, meio-fio,
prédio ou via de outro revestimento.

## 19. Camadas curadas do GDF caíam no fallback `building=yes`

**Sintoma.** Fileiras de "prédios" rasos ao longo das ruas do Guará e, em 22
lotes, um "prédio" do tamanho do lote inteiro (no recorte, um deles cobria
toda a margem sul da EPTG).

**Causa.** `GeoJsonProvider::translate_attributes` termina com um fallback
"sem tag primária ⇒ prédio", útil para footprints brutos da Codeplan. Mas a
camada "Passeio e ou Calçadas" mapeia a faixa de passeio mesmo onde NÃO há
calçada (`calcada=Não`: 1.263; "A SER PREENCHIDO": 1.054), e 22 lotes não têm
`PN_USO` (a correção `uso_to_tag` do §12 só vale quando há uso): 2.339 feições
sem tag primária que viravam prédio — e, com prioridade 1, ainda substituíam
prédios reais do OSM no merge.

**Correção (`geojson_provider.rs`).** Feição de camada curada (`_gdf_layer`)
nunca cai no fallback — a camada já diz o que ela é; sem tag primária, não é
desenhada. A camada `edificacao` passa a receber `building=yes` de base (antes
vinha do fallback quando `ED_NUM_PAV` faltava). Junto, o tradutor aproveita as
colunas reais do eixo de arruamento: `nrfaixas`→`lanes` (a largura sai da
mesma regra do OSM), `nrpistas=2`→`dual_carriageway=yes`,
`tipopavimentacao`/`revestimento`→`surface` (Asfalto, Paralelepípedo,
Ladrilho, Placa de concreto, Pedra irregular; leito natural e revestimento
solto vencem a pavimentação declarada), `meiofio=Não`→`kerb=no`; calçada
`Sim` ganha `area=yes` e é preenchida em vez de riscada só no contorno. Em
`highways.rs`, calçada em área usa o andesito do passeio e placa de concreto
o cinza-claro do concreto (antes caía no cinza do leito e se confundia com a
pista).

**Verificação.** `providers::geojson_provider::tests` (5 testes): faixa sem
calçada não é prédio; calçada construída é área com a pavimentação real;
edificação sem pavimentos segue sendo prédio; footprint sem camada mantém o
fallback; eixo carrega faixas, pistas, revestimento e guia.

## 20. Lint do toolchain novo (`floodfill_cache.rs`)

`chunks_exact(2)` com tamanho constante vira `as_chunks::<2>()` (estável desde
1.88; o projeto declara `rust-version = 1.89`). O nightly 1.99 do servidor já
acusa esse lint em `clippy -D warnings`; o `stable` do CI passaria a acusar
também.

## Validação da Parte III

`cargo fmt --check`; `cargo clippy --all-targets --all-features -- -D
warnings` e `--no-default-features`; `cargo test` nos dois (133 e 126
testes). Mundos do recorte gerados pelas duas versões e medidos lendo as
regiões `.mca` (material no nível do chão por coluna) e o
`provenance_summary.json`.

---

# Parte IV — Auditoria do Guará I+II completo: inconsistências entre módulos

Geração completa (`--bbox -15.86,-47.99,-15.80,-47.95`, OSM + GDF + KML de
tombamento + CSV de mobiliário + relevo real, 113 m → 130 blocos) inspecionada
de três formas: log e `provenance_summary.json`; a vista top-down em resolução
total, trecho por trecho; e uma varredura dos `.mca` coluna a coluna (1 em
cada 9 chunks) contra a cota do terreno, que a Scanline sempre grava como
terracota vermelha → terra grossa → chão. Com o relevo real funcionando (Parte
I), apareceram defeitos que o chão plano antigo escondia.

Mesmo scanner nas duas gerações (v1 = commit 466cc6c; v4 = esta rodada):

| defeito medido | v1 | v4 |
|---|---|---|
| buraco na cota do chão | 19.448 | 443 |
| piso a céu aberto sem nada embaixo (inclui telhados de térreos) | 214.142 | 33.262 |
| asfalto/eixo amarelo nessa condição (amostra de 1/36 dos chunks) | 12.053 | 207 |
| tronco de árvore sobre leito de rua | 388 | 572 |

## 21. Linha de energia aérea também enterrada

**Sintoma.** Sob cada linha de transmissão (cabos `chain` a ~19 blocos do
chão) havia um duto de `copper_block` 5–7 blocos abaixo: a proveniência
listava as 16 `power=line` do Guará como "mistas" (`power` +
`underground_infrastructure`).

**Causa.** `generate_underground_infrastructure` enterrava toda
`power=line|cable` e `man_made=pipeline`, sem olhar `location`. No OSM,
`power=line` é por definição a linha aérea; o cabo enterrado é `power=cable`.

**Correção (`data_processing.rs`).** `is_buried_network`: `location`
explícito vence (underground/underwater enterra; overground/overhead não);
túnel ou `layer<0` enterra; senão `power=cable` e adutora enterram por padrão,
`power=line|minor_line` nunca. O despacho só registra o módulo na
proveniência quando algo é de fato enterrado. Testes
`buried_network_tests` (3).

## 22. Estacionamentos, bancos, abrigos e lixeiras 25 blocos no ar

**Sintoma.** Os estacionamentos do SIA/Guará inteiros — piso, vagas e postes —
em Y≈50 com o chão em Y≈25.

**Causa.** Em `amenities.rs` toda cota vem de `get_ground_level` (absoluta) e
era escrita pela API RELATIVA (`set_block`, `get_absolute_y`,
`set_block_entity_with_items`), que soma o chão de novo: Y = 2 × chão. Com o
chão plano antigo (-62) caía abaixo do mundo e ficava invisível. Uma
varredura de todo o `src/` (chamadas da API relativa cujo argumento de altura
deriva de uma cota absoluta) achou o padrão só em `amenities.rs` (28 pontos).

**Correção.** Os 28 pontos passam para a API `*_absolute`; comentário no
módulo explica a regra.

## 23. Lajes do interior preenchendo a caixa envolvente

**Sintoma.** No SIA e no centro do Guará II, em volta de cada prédio
inclinado, um retângulo quadriculado alinhado aos eixos: lajes de andesito a
cada 4 blocos saindo ~8 blocos para fora da parede, sem cobertura.

**Causa.** `buildings_interior.rs` gera lajes, cômodos e corredores varrendo
`min..max` em X e Z (a caixa); num prédio inclinado a caixa é bem maior que o
prédio.

**Correção.** `WorldEditor::set_write_mask`: enquanto o interior é gerado, só
colunas do contorno real (piso + parede, `roof_area` em `buildings.rs`)
aceitam escrita — in-core e no Halo. Todo escritor absoluto passa por
`accepts_column`; o passe de chão da Scanline nunca é mascarado. Teste
`write_mask_tests`.

## 24. Prédios de encosta flutuando no lado de baixo

**Sintoma.** 19.448 colunas com ar na cota do chão: a parede começava 3+
blocos acima do terreno no lado baixo do lote, e o próprio bloco de grama
tinha sido apagado.

**Causa.** O prédio assenta na cota mais alta do lote; um ramo de "pilares
para vão livre (MASP, Catedral)" escrevia AR do chão até a parede (com um
pilar a cada 8 blocos) sempre que a base ficava acima do chão — mas o bloco só
roda para prédios com `min_level == 0`, que começam no chão, então vão livre
de verdade nunca passava por ele. Com relevo, todo prédio de encosta caía ali.

**Correção (`buildings.rs`).** Embasamento sólido na alvenaria da parede, do
chão local até a base, para todos.

## 25. Merge de estacionamentos, cercas e equipamentos

**Sintoma.** Estacionamentos com duas grades de vagas defasadas sobrepostas
(listras densas); 76 dos 105 estacionamentos do OSM repetiam um do GDF (62%
da área).

**Causa.** `resolve_collisions` isentava o grupo `Infrastructure`
(estacionamento, cerca/muro, poste, escola...) de deduplicação — porque, pela
regra de caixa, a caixa de um estacionamento engoliria o poste dentro dele.

**Correção (`providers/mod.rs`).** O grupo deixa de ser isento, e
`should_supersede` passa a comparar só o mesmo tipo de geometria (ponto com
ponto a ≤2 blocos; área com área) e o mesmo tipo de objeto (`same_object_kind`:
mesmo valor de `amenity`/`barrier`/`power`/`man_made`). Para áreas, a caixa é
só o filtro: a decisão é a sobreposição real dos polígonos
(`polygon_coverage`, grade de 24×24 pontos), porque lote em L ou diagonal
engana a caixa. Linhas que não são vias (cercas, muros) usam tolerância de 4
blocos — medido: o mesmo muro no OSM e no GDF fica a 0–2 blocos (mediana
2,5). Testes `same_object_merge_tests` (5).

## 26. Trilho em encosta com leito sobre o vazio

**Sintoma.** Bordas de paralelepípedo do ramal ferroviário 2 blocos acima do
chão, com ar embaixo.

**Causa.** `railways.rs` preenchia o aterro do chão do EIXO até o leito para o
disco inteiro da seção; células do lado de baixo (e a borda de curva, com
superelevação +1) ficavam sem apoio.

**Correção.** Aterro do chão de cada célula até o leito daquela célula.

## 27. Árvore cortada pelo estacionamento

**Sintoma.** Tronco e copa flutuando sobre as vagas.

**Causa.** O piso do estacionamento substitui a base do tronco (vegetação cede
a estrutura, §14), mas nada limpava o resto — as vias já chamavam
`clear_vegetation_above`, o estacionamento não.

**Correção.** O estacionamento limpa a vegetação acima de cada vaga.

## O que foi verificado e NÃO é defeito

- **Riscos diagonais cinza sobre a grama:** a camada "Cercas e Muros" do GDF
  (47 mil trechos reais), grade de ferro sobre base de pedra.
- **Linhas finas cruzando a cidade:** cabos das linhas de transmissão (`chain`).
- **Quadrilátero salpicado de azul ao sul da EPTG:** `natural=wetland` do OSM
  (musgo e poças).
- **Córrego pontilhado no Parque do Guará:** a água é contínua; a mata de
  galeria cobre trechos dela.

## Resíduos abertos (medidos, causa não isolada)

- **572 troncos sobre leito de rua/estacionamento**, concentrados junto a
  bordas de região. Hipótese não verificada: árvores escritas pela segunda
  passada do Halo depois que o piso da região já tinha sido gravado. A
  limpeza de §27 só remove a coluna da vaga; copa sobre a grama vizinha fica.
- **443 colunas com a camada de subsolo gravada duas vezes** em cotas
  diferentes, deixando a cota superior sem bloco de chão.
- **~33 mil pisos a céu aberto sem nada embaixo** restantes são telhados de
  construções térreas, abrigos e marquises (4–7 blocos acima do chão, em
  concreto claro/andesito/pedra lisa); o scanner não distingue telhado de
  piso, mas não resta asfalto nessa condição além de 207 amostras.

## Validação da Parte IV

`cargo fmt --check`; `clippy -D warnings` (`--all-targets --all-features` e
`--no-default-features`); `cargo test` (142 e 135). Quatro gerações completas
do Guará I+II (v1–v4) sobre os mesmos arquivos; o scanner usado está descrito
no começo desta parte.

---

# Parte V — Street View: o gerado contra a rua real

A Parte IV achou defeitos olhando o mundo de cima e varrendo os `.mca`. Esta
parte compara o mundo **do ponto de vista de quem anda na rua**: para cada
ponto, a foto do Google Street View e um render em primeira pessoa do mundo
gerado, na mesma posição, rumo e campo de visão. Não se espera cópia fiel (os
dados são OSM + GDF, não LiDAR de fachada, e a escala é de **roleplay**, maior
que 1:1); espera-se que a **estrutura** esteja certa: onde há pista, canteiro,
gramado, casa térrea, bloco de 4 pavimentos, pintura ou ausência dela.

## Metodologia

1. **Captura.** Street View pela URL
   `https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=LAT,LON&heading=H&pitch=0&fov=75`.
   O Street View "anda" até o panorama mais próximo, então a posição e o rumo
   finais são lidos de volta da URL da aba (`@lat,lon,…,75y,Hh,90t`) — é essa
   posição, e não a pedida, que vai para o render.
2. **Render em primeira pessoa** (`render_view.py`, fora do repositório):
   lê os `.mca` do mundo, converte lat/lon para blocos com a mesma projeção do
   motor (ENU a partir do Marco Zero, 1,33 bloco/m, norte = −Z), põe o olho a
   2,5 blocos do chão e projeta com o mesmo FOV de 75°.
3. **Conferência de todas as edificações** (`building_check.py`): para cada
   uma das ~26 mil edificações da camada `edificacao` do GDF no bbox, um ponto
   interno do polígono; na coluna do mundo, chão (camada terracota → terra
   grossa da Scanline), topo e lajes internas; comparado com `ED_NUM_PAV` e
   `ED_ALT_APROX`.
4. **Varredura de margens** (`verge_scan.py`): em todas as colunas do mundo,
   leito de pista (asfalto/concreto de via, paralelepípedo, pedra, terra
   batida, cascalho) com folha/tronco/cerca de madeira nos 6 blocos acima; e,
   na grama a até 12 blocos de uma pista, a cobertura de copa e de
   sub-bosque.
5. **Vista de cima de recortes** (`topdown_crop.py`) para achar a origem do que
   o render mostra (qual via, qual fileira).
6. O scanner de defeitos da Parte IV roda de novo em cada geração.

Pontos (posição final do panorama):

| # | lugar | lat, lon, rumo | o que o Street View mostra |
|---|---|---|---|
| p01 | Av. Contorno | −15,83284, −47,97458, 4° | avenida aberta, gramado roçado, árvores soltas |
| p02 | Polo de Moda | −15,85044, −47,97850, 314° | rua de lojas, sem pintura de eixo |
| p03 | EPTG (DF-085) | −15,81228, −47,98391, 92° | várias pistas, canteiros gramados, árvore isolada no canteiro |
| p04 | SIA | −15,80362, −47,96079, 278° | via de mão única, 2 faixas, lojas térreas |
| p05 | QE 20 (residencial) | −15,82205, −47,98183, 339° | casas térreas com gradil × bloco de 4 pavimentos de laje plana; rua sem pintura |
| p06 | SMPW Q1 | −15,85195, −47,98637, 348° | rua de bloquete, muro de concreto e grade de metal |
| p07 | EPIA (DF-003) | −15,83926, −47,95298, 17° | canteiro central gramado com fileira de árvores |

## 28. Copa e tronco dentro do gabarito da pista

**Sintoma.** Na EPTG a câmera ficava dentro de uma copa; um "tronco" no meio
da faixa; na Contorno, a avenida virava túnel de folhas a 2–3 m do asfalto. Em
todo o mundo, 4,40% das colunas de leito (566 mil) tinham folha, tronco ou
cerca de madeira nos 6 blocos acima.

**Causa.** Nada impedia vegetação de ser escrita sobre a pista depois dela: a
regra "vegetação cede a estrutura" (Parte I) só vale quando a estrutura chega
depois; e `clear_vegetation_above` desistia no primeiro vão de 3 blocos de ar
— a copa que começa 4–6 blocos acima do asfalto (a altura de um ônibus) ficava.

**Correção (`world_editor/mod.rs`).**
- `in_road_clearance` / `blocked_by_road_clearance`: escrita de material de
  árvore (`is_tree_material`: vegetação + cercas de madeira) é descartada se a
  coluna tem superfície pintada por via (precedência 2) em leito
  (`CARRIAGEWAY_SURFACES`) e a cota está até `ROAD_CLEARANCE_BLOCKS` = 6 acima
  dela. Vale nas três escritas in-core e no replay do Halo (e, em região selada
  relida do disco, pela cota do Ground). Calçada não entra: sombra sobre o
  passeio é real.
- `clear_vegetation_above`: sobre leito, vãos de ar dentro do gabarito não
  encerram a busca.
- `record_surface_write`: quando o leito é gravado, o gabarito acima dele é
  limpo na hora. Cobre o caso que sobrava: a via ancorada na região anterior
  chega pelo Halo **depois** de uma copa enfileirada para a mesma coluna —
  `clear_vegetation_above` da via não roda fora da região ativa. Era a origem
  dos 253 troncos no asfalto que restavam na v7.

Testes `road_clearance_tests` (3).

## 29. Mata do Cerrado colada às avenidas

**Sintoma.** Margens de EPTG e Contorno: paredão de mata com sub-bosque e
tronco caído, onde o Street View mostra gramado roçado com árvores soltas.

**Causa.** A floresta ambiente (`tree::generate_chunk`) preenche todo chão
não mapeado; `--city-boundaries` (andesito urbano) só cobre o entorno dos
aglomerados de prédios — as faixas de domínio das vias ficavam de fora.

**Correção.** `FloodFillCache::collect_road_verge_coverage`
(`floodfill_cache.rs`): o eixo de cada via motorizada dilatado por um raio por
classe (`road_verge_radius`: 28 blocos para via expressa/arterial, 20 para
coletora, 10 para local; nada para calçada, ciclovia, trilha, túnel ou
via-área). Dentro dessa faixa a floresta ambiente não gera sub-bosque nem
tronco caído e só planta `ROAD_VERGE_TREE_CHANCE` = 2% dos pontos (≈ 1 árvore a
cada 10 × 10 blocos). Discos a cada raio/3 ao longo do eixo: borda contínua
com ondulação < 0,4 bloco. Teste `road_verges_follow_class_radius_and_skip_paths`.

## 30. Árvores de via plantadas sobre a pista vizinha

**Sintoma.** Vista de cima da EPTG: fileiras de árvores atravessando as faixas
de rolamento; ao nível da rua, troncos entre as faixas e canteiros com duas
fileiras coladas.

**Causa.** A EPTG e a EPIA são mapeadas como várias vias paralelas (pistas
principais, marginais, faixa de ônibus). `highways.rs` plantava, na hora de
desenhar cada via, uma fileira de cada lado a partir do **seu** eixo; a semente
só conferia o chão naquele momento, e a grama onde ela caía era asfaltada
depois pela pista vizinha. O tronco era limpo pelo asfalto novo, mas a copa
ficava sobre as faixas; e num canteiro entre duas pistas nasciam duas fileiras.

**Correção (`highways.rs`, `data_processing.rs`).** A via registra
`StreetTreeRequest` em vez de plantar; `plant_street_trees` roda depois de
TODOS os elementos da região (e antes da floresta ambiente), contra o chão
final: tronco nunca a ≤ `STREET_TREE_KERB_CLEARANCE` = 1 bloco de leito
(`WorldEditor::is_carriageway_surface`), e a ≥ `STREET_TREE_MIN_SPACING` = 6
blocos de outra árvore viária (fileiras de pistas vizinhas no mesmo canteiro
viram uma). A fileira ao longo da via (a cada 7 blocos) não muda. Teste
`deferred_street_tree_skips_later_carriageway`.

## 31. Altura de prédio fora da escala dos pavimentos

**Sintoma.** Conferindo as 26 mil edificações do GDF: a casa térrea saía
2,1× o real e a torre de 10+ pavimentos 1,07× (skyline achatado); um prédio de
5 pavimentos com 4 lajes; 30–45% dos prédios de 3 a 9 pavimentos com telhado
de duas águas automático.

**Causa.** Duas métricas desencontradas em `calculate_building_height`:
`height × 1,15` (quando há altura) e `(pav × 4 + 2) × 1,15` (quando há
pavimentos) — nenhuma casava com as lajes a cada 4 blocos de
`generate_floors_and_ceilings`; o térreo de 6 blocos valia também para casa; e
o telhado automático só olhava o tipo e a área.

**Correção (`buildings.rs`).** Altura **por pavimento**:
- `building:levels` (no GDF, `ED_NUM_PAV`) manda; só com `height`, pavimentos
  = `round(height / 3 m)` (`METERS_PER_FLOOR`: mediana medida no GDF do Guará;
  4 blocos a cada 3 m = 1,33 bloco/m, a mesma escala horizontal);
- `floors_to_height`: 4 blocos por pavimento; térreo alto (+2) só em prédio
  de 3+ pavimentos (`LOW_RISE_MAX_FLOORS` = 2) — casa e sobrado ficam no
  passo uniforme;
- `calculate_floor_levels` e as lajes seguem a mesma regra
  (`ground_floor_extra`), sem pavimento com menos de 3 de ar;
- partes empilhadas (`min_height`, `building:min_level`, cobertura
  `building:part=roof`) convertidas pela mesma métrica
  (`height_meters_to_blocks`, `min_level_to_offset`): a parte de cima assenta
  exatamente no topo da de baixo; subsolo (cota negativa) segue linear a 1,15;
- padrões por tipo (`apartments` 4 pav., `hospital` 6) só quando o elemento
  não traz altura nem pavimentos (`has_height_data`) — antes a detecção era
  "altura == padrão", que confundiria 1 pavimento declarado com sem dado;
- telhado automático de duas águas só para até 2 pavimentos
  (`BuildingStyle::resolve` recebe os pavimentos).

Testes `height_policy_tests` (7).

## 32. Janela atravessando a laje

**Sintoma.** Na QE 20 a casa térrea aparecia como fachada de vidro (4 de 6
fileiras); nos prédios, a faixa entre andares caía em altura arbitrária.

**Causa.** Janelas, faixas de acento, venezianas, peitoris e sacadas usavam
`h % 4` na cota **absoluta** — sem relação com onde as lajes estão; e o vidro
ia do piso ao teto em todo prédio "regular".

**Correção (`buildings.rs`).** `wall_row`: fileira dentro do pavimento (0 =
laje, na mesma regra de `calculate_floor_levels`); `is_slab_row` para faixa,
peitoril externo e sacada; `is_window_row` (fileira ≥ 2) para janela e
veneziana — a fileira 1 é o peitoril (1 bloco ≈ 0,75 m). Faixa contínua de
vidro de fachada moderna continua contínua, só alinhada à laje. Teste
`facade_rows_follow_slabs`.

## 33. Rua de conjunto pintada como avenida

**Sintoma.** QE 20 e Polo de Moda: eixo amarelo tracejado e linhas de vaga a
cada 7 blocos dos dois lados (liam como faixa de pedestre); no Street View,
nenhuma pintura.

**Causa.** `ViaGuara`/`ViaLocal` (`residential`, `living_street`,
`tertiary`) ligavam `add_stripe` e `parking_lane` para todas.

**Correção (`highways.rs`).** Eixo e demarcação de vaga só na coletora
(`tertiary`).

## O que foi verificado e NÃO é defeito

- **Rua de bloquete da SMPW Q1 gerada como asfalto:** o GDF traz só
  `revestimento = Pavimentado`, sem o tipo; o OSM, `highway=residential` sem
  `surface`. O motor não tem como saber. Muros de concreto e grade de metal
  (`cercas_muros`) batem com o Street View.
- **Câmera ~10 m ao lado na EPIA:** a pista gerada está deslocada alguns
  metros do panorama; a estrutura (canteiro central gramado com fileira de
  árvores à esquerda) confere.
- **Casa de parede colada no passeio (QE 20):** o polígono do GDF vai até a
  divisa do lote; o gradil e o recuo reais não estão nos dados.
- **Árvores restantes nos canteiros estreitos da EPTG:** existem no real
  (p03 mostra árvore no canteiro esquerdo); agora uma fileira por canteiro,
  fora do leito.

## Resíduos abertos

- **Pavimentos pela coluna amostrada:** `building_check` acerta 96% das casas
  e ~53% dos prédios de 3+ pavimentos; os erros são quase todos "1 pavimento",
  quando o ponto amostrado cai numa divisória interna (sem lajes). A altura
  mediana por nº de pavimentos é a medida robusta (abaixo).
- **Blocos por metro ainda decrescentes** (2,45 casa → 1,50 torre): o
  `ED_ALT_APROX` da casa inclui o telhado, e 1 pavimento de 3 m vira 4 blocos
  de parede mais o telhado. A escala por pavimento é uniforme.
- **Via em degraus nas encostas** (Street View da Contorno): não avaliado
  nesta parte.
- **86 troncos sobre piso (amostra 1/9)** e **0,35% do leito ainda com
  vegetação acima**: a maioria sobre concreto cinza ao lado de cascalho e
  andesito — estacionamento e área de pedestre, que não são leito de via
  (precedência 2) e ficam fora do gabarito. Um caso em borda de região
  (z local = 0), com hipótese não verificada: replay da 2ª passada do Halo,
  que usa a cota do Ground, diferente da cota pintada da via em corte/aterro.
- **Copa na margem quase igual (16,3% → 15,3%)**: a margem de 12 blocos é
  dominada por ruas de quadra dentro da malha urbana, onde a floresta
  ambiente já não entrava (chão urbano). O efeito da faixa de domínio aparece
  onde ela existe — Contorno, EPTG, EPIA — nos renders e nas vistas de cima.

## Medições

Mesmos arquivos de entrada (OSM + GDF + KML + CSV + relevo real) nas duas
gerações; v4 = commit 886c07c, v8 = esta parte.

| medida | v4 | v8 |
|---|---|---|
| leito de pista com vegetação nos 6 blocos acima | 4,40% (566.099) | 0,35% (45.309) |
| copa na grama a ≤ 12 blocos de pista | 16,3% | 15,3% |
| sub-bosque na grama a ≤ 12 blocos de pista | 2,7% | 2,4% |
| tronco sobre leito (amostra 1/9 dos chunks) | 572 | 86 |
| buraco na cota do chão (idem) | 443 | 440 |
| prédios de 3+ pavimentos com telhado inclinado | 30–45% | 0% |
| altura mediana (chão → topo, com telhado), 1/2/3/4 pav. | 8 / 12 / 15 / 18 | 8 / 13 / 15 / 20 |
| altura mediana, 6/8/10 pav. | 24,5 / 32 / 39 | 28 / 36 / 46 |

## Validação da Parte V

`cargo fmt --check`; `clippy -D warnings` (`--all-targets --all-features` e
`--no-default-features`); `cargo test` (153 e 146). Gerações completas do
Guará I+II v5–v8 sobre os mesmos arquivos (≈ 7 min 40 s cada); renders dos 7
pontos em cada uma. Evolução intermediária dos troncos sobre piso: v4 572 →
v7 253 (gabarito na escrita) → v8 86 (leito limpa o gabarito ao ser gravado).

---

# Parte VI — Vista de cima: ortofoto oficial do GDF × mundo gerado

A Parte V comparou o mundo com a rua. Esta compara com a **foto aérea
oficial**: o geoportal do DF (`www.geoservicos.ide.df.gov.br`, pasta
`Imagens`) publica ortofotos como ArcGIS ImageServer. O voo 2021 (`2021_50CM`,
0,5 m/px) cobre o DF inteiro; os de 2023/2024 (8 cm) ainda não cobrem o
Guará. O serviço reprojeta sob demanda (`exportImage` em EPSG:4326), então a
foto sai na mesma geometria do mapa do motor (`arnis_world_map.png`, 1 px por
bloco) e as duas imagens se sobrepõem pixel a pixel. O Google Earth (3D
fotogramétrico de 2024) e o Street View entram como conferência dos volumes e
do chão.

## Metodologia

1. **Classificação da ortofoto** em cobertura do solo por matiz, saturação e
   brilho, com limiar calibrado em manchas conhecidas (mediana de 30 × 30 px):

   | mancha                  | H (°) | S         | V         | classe       |
   |-------------------------|-------|-----------|-----------|--------------|
   | mata de galeria         | 110   | 0,56      | 0,10      | mata         |
   | Cerrado                 | 54–65 | 0,33–0,50 | 0,24–0,41 | cerrado      |
   | campo seco              | 38–42 | 0,31–0,42 | 0,30–0,33 | campo seco   |
   | gramado verde           | 75–170| > 0,12    | ≥ 0,22    | gramado      |
   | latossolo / cerâmica    | < 30  | > 0,35    | > 0,30    | solo         |
   | concreto, laje, asfalto claro | — | ≤ 0,14 | > 0,30  | pavimento    |

   Telhado cerâmico e solo exposto têm a mesma cor; na comparação, os
   26.555 polígonos de edificação do GDF são mascarados (dilatados 3 m).
2. **Classes do mundo** (`world_classes.py`, fora do repositório): bloco do
   topo de cada coluna em relação à cota do chão — copa, sub-bosque, gramado,
   solo, pavimento, construído, água.
3. **Concordância** (`cover_compare.py`) fora dos prédios e dos pixels
   indefinidos da foto: recall e precisão de copa (mundo × mata da foto),
   solo exposto, pavimento, e "falso pavimento" (andesito onde a foto mostra
   vegetação).
4. **Calibração do chão urbano**: a fração do espaço SEM prédio que é
   vegetação na foto, por faixa de cobertura construída (janela de 60 m).

## 34. Vegetação decidida por ruído, não pelo que existe

**Sintoma.** O Parque Ecológico do Guará (mata de galeria na grota, Cerrado
na encosta) saía como gramado liso de dois tons; o miolo arborizado das
quadras, sem árvore; a floresta ambiente punha mata onde a foto mostra campo
e campo onde há mata. Na v8: a cobertura total de copa batia (22,8% × 23,5%),
mas o lugar não — recall 43%, precisão 42%.

**Causa.** Onde o dado vetorial não descreve a vegetação, a floresta ambiente
(`tree::generate_chunk`) sorteava mata, Cerrado ou campo por ruído de Perlin;
área mapeada (parque, `natural=scrub`, residencial) ficava de fora. O caminho
de bioma real (MapBiomas/IBGE, `vegetation_provider.rs`) existia mas nunca
alimentou a floresta ambiente, e foi desenhado para raster de 30 m guardado
por bloco num `FxHashMap` — inviável para uma fonte fina.

**Correção.**
- `providers/ortofoto_provider.rs` (novo): baixa a ortofoto `2021_50CM` do
  bbox em ladrilhos de 2.048 px a 1,5 m/px (PNG — o serviço recusa JPEG),
  com cache em `<cache_dir>/gdf_ortofoto/` (`--offline` usa só o cache), e
  classifica cada pixel.
- `land_cover.rs` (novo): `classify_rgb` (o classificador acima);
  `CoverageGrid`, grade densa em espaço de BLOCOS (célula de 2 blocos, ~12 MB
  para o Guará) amostrada pela inversa da projeção do motor
  (`CoordTransformer::inverse_transform`); sombra preenchida pela classe
  majoritária da vizinhança 5 × 5 (`fill_shadows` — o interior da mata tem
  muita sombra de copa); superfície suavizada pela moda 5 × 5
  (`ObservedSurface`); profundidade de xadrez de cada célula de mata até a
  borda da mancha (`canopy_depth`).
- `main.rs`/`args.rs`: ligada por padrão com `--terrain` (como a elevação
  SRTM), `--no-land-cover` desliga; falha de rede ou área fora da foto
  degradam para as heurísticas com aviso no log.
- `tree::generate_chunk` (`AmbientContext`): **mata observada** vira árvore
  em qualquer chão verde fora do afastamento de prédio — inclusive em pátio
  de quadra e parque mapeado —, com o tronco a ≥ 4 blocos da borda da mancha
  (`CANOPY_TRUNK_MIN_DEPTH`) e troncos a ≥ 6 blocos entre si
  (`OBSERVED_CANOPY_MIN_DIST2`), porque a copa do motor abre ~9 blocos;
  espécie nativa no mato, de arborização na cidade (ipês em 1/8), nunca ao
  lado de tronco existente. **Cerrado observado** mantém o Cerrado procedural,
  em chão livre e em vegetação mapeada (`collect_soft_green_coverage`:
  parque, reserva, gramado e `natural=*` de vegetação). **Campo seco**: tufos
  esparsos. **Gramado, solo, pavimento**: nada. **Indefinido**: a
  heurística anterior.

Testes: `land_cover::tests` (5), `ortofoto_provider::tests` (2),
`soft_green_areas_are_vegetated_mapped_areas`.

## 35. Chão: andesito em volta de qualquer grupo de casas

**Sintoma.** Nas chácaras do Park Way, nuvens de andesito de ~24 m em volta
de cada casa; nos condomínios, o jardim entre os blocos virava praça cinza.
Na v8, 20,7% da vegetação da foto estava sob pavimento no mundo.

**Causa.** `urban_ground.rs` marcava urbana toda célula de 16 blocos com UM
centroide de prédio e expandia 2 células; grupo de 3 construções = cluster
urbano. Medido na foto (janela de 60 m), o espaço sem prédio é
majoritariamente vegetação até ~45% de cobertura construída: 79% com 5–10%,
63% com 30–40%, 53% com 40–50%.

**Correção.**
- Passe de chão (`data_processing.rs`): a superfície OBSERVADA decide —
  vegetação → grama, solo exposto → terra, pavimento → andesito; a heurística
  só vale onde não há observação.
- A heurística (`compute_urban_ground_from_footprints`) passa a usar a
  cobertura construída real (footprints rasterizados, janela 5 × 5 células,
  limiar `URBAN_BUILT_COVERAGE` = 0,45). A regra por centroide fica no código
  como referência.
- `landuse=residential` deixa de pintar grama sobre o chão já decidido: o
  bloco-base era sempre grama (o ramo de "quintal" nunca rodava) e, cobrindo
  quase todo o Guará, apagava a observação.

Teste `urban_ground_follows_built_coverage`.

## 36. Polígonos do GDF perdiam os furos

**Sintoma.** No Residencial Lúcio Costa, o miolo inteiro de uma quadra virava
uma praça de andesito, onde a foto mostra blocos, estacionamento e árvores.

**Causa.** `geojson_provider.rs` lia só o anel externo do primeiro polígono.
A rede de calçadas de uma quadra é UM polígono cujos furos são os miolos:
área real 1.971 m², preenchida sem furos 12.818 m². No Guará: 483 calçadas,
1.170 edificações (pátio interno), 85 estacionamentos, 276 jardins e 60
manchas de mata com furo; 75 calçadas, 20 jardins e 5 matas em várias partes
(só a 1ª era desenhada).

**Correção.** Todos os anéis e partes são lidos; com furo ou mais de uma
parte, a feição vira `MultiPolygon { outer, inner }` (relação no motor). A
via-área (`highways.rs`) e o estacionamento (`amenities.rs`) passam a
preencher pelo polígono complexo (`get_or_compute_element`, que respeita os
furos) e o despacho de relações ganha os ramos `highway` + `area=yes` e
`amenity=parking`. O merge de provedores já tratava `MultiPolygon` como área.
Teste `polygon_holes_and_parts_are_preserved`.

## 37. Área úmida como espelho d'água

**Sintoma.** O campo úmido ao sul da EPTG era, do alto, um retângulo
cinza-azulado; na foto, capim verde com manchas escuras.

**Causa.** `natural=wetland` pintava a área toda de lama (bloco-base) e,
coluna a coluna, 40% musgo e 30% água.

**Correção (`natural.rs`).** Bloco-base grama; `wetland_mix` por subtipo:
campo úmido (sem subtipo ou `wet_meadow`) 15% musgo, 8% lama, 3% poça;
brejo/pântano (`marsh`, `reedbed`, `swamp`, `bog`, `fen`) 25/25/15%. Teste
`wetland_mix_is_grass_dominated_unless_marsh`.

## Medições

Mesmos arquivos de entrada; v8 = commit 5313623, v12 = esta parte.

| medida (fora dos prédios)                         | v8     | v12        |
|---------------------------------------------------|--------|------------|
| recall de copa (mundo copa ∣ foto mata)           | 43,4%  | 72,9%    |
| precisão de copa (foto mata ∣ mundo copa)         | 42,1%  | 40,0%   |
| IoU de copa                                       | 27,2%  | 34,8%    |
| cobertura de copa: foto × mundo                   | 22,8% × 23,5% | 22,1% × 40,3% |
| solo exposto da foto que é solo no mundo          | 3,5%   | 20,1%   |
| cinza da foto que é pavimento no mundo            | 57,9%  | 65,1%  |
| vegetação da foto sob pavimento no mundo          | 20,7%  | 17,5%  |

A comparação é pixel a pixel (1,5 m) e penaliza o deslocamento de uma copa
de poucos metros; o deslocamento que maximiza a concordância é de 2 px (3 m),
com IoU praticamente igual — o registro entre mundo e foto está correto.

**A "mata" da foto subestima a copa.** O limiar de mata (V < 0,22) só pega a
copa escura; a copa ensolarada de árvore urbana cai em "gramado". Prova: os
pixels "gramado" da foto sob copa do mundo têm textura (desvio local de
brilho, janela 5 × 5) mediana de 0,042 — a mesma da mata (0,043) —, e os sob
grama do mundo, 0,035 (gramado liso). Contando como copa também o verde
claro com textura ≥ 0,042, a copa real é ~33% da área, e:

| copa estendida (mata ou verde texturizado)   | v8     | v12    |
|----------------------------------------------|--------|--------|
| cobertura: foto × mundo                      | 33,0% × 23,5% | 32,5% × 40,3% |
| recall                                       | 38,2%  | 62,7%  |
| precisão                                     | 53,6%  | 50,6%  |
| IoU                                          | 28,7%  | 38,9%  |

O mundo fica com ~1,2× a copa real (a copa das espécies do motor tem ~9
blocos de diâmetro), aceitável na escala de roleplay.

**Varreduras da Parte IV/V na v12.** Prédios idênticos (a política de
pavimentos não mudou). "Buraco na cota do chão" 440 → 567: os novos são
cupinzeiros (`generate_termite_mound`: terracota vermelha, terra grossa e
terracota marrom), que o varredor confunde com a camada da Scanline — há mais
deles porque as matas do GDF agora entram inteiras (§36). "Leito com
vegetação acima" 0,35% → 0,59%: numa amostra de 22 regiões, 90% dessas
colunas estão sobre concreto cinza/branco, pavers, cascalho e paralelepípedo
(estacionamento, praça, pátio) — a copa observada agora cobre os
estacionamentos arborizados; sobre asfalto de via são 10%. O gabarito (§28)
vale para o leito das vias, não para esses pisos.

## O que foi verificado e NÃO é defeito

- **Rua sem pintura, poste e muro** dos novos pontos de Street View conferem.
- **Copa cobrindo o córrego** na mata de galeria: do alto a água some sob o
  dossel, como na foto.

## Resíduos abertos (próxima rodada)

- **Edificações de geometria aproximada** (`ed_geom_apr = 1`, 1.995 no
  Guará): nos blocos residenciais do Guará II o polígono é a envoltória do
  lote (≈ 2.670 m²) com dois blocos dentro; o motor desenha uma caixa maciça
  do tamanho do lote. A ortofoto mostra os telhados reais dentro da
  envoltória.
- **Cor de telhado**: no 3D do Google Earth o Guará é dominado por cerâmica
  laranja; o gerado sai marrom-escuro e cinza. A ortofoto dá a cor de cada
  telhado.
- **Fachada residencial de vidro**: os blocos de apartamento saem com
  cortina de vidro azul; no DF são alvenaria pintada com janelas.
- **Cobertura de copa ainda acima da foto** (ver tabela): a copa das
  espécies do motor é larga para uma árvore urbana isolada.

## Validação da Parte VI

`cargo fmt --check`; `clippy -D warnings` (`--all-targets --all-features` e
`--no-default-features`); `cargo test` (163 e 156). Gerações completas
v9–v12 com a ortofoto em cache (27 MB de ladrilhos para o Guará);
v12 em 9 min 54 s (v8: 7 min 38 s).

---

# Parte VII — Telhados observados e a ortofoto bem registrada

Continuação da Parte VI. Duas frentes: a cor de telhado passa a vir da
ortofoto e, ao validá-la, apareceu um defeito de registro que afetava TODA a
cobertura observada.

## 38. A ortofoto vinha desregistrada em até ~51 m

**Sintoma.** Ao validar a cor de telhado, a mesma regra de classificação dava
82% de acerto nos recortes de validação e 49% no mundo; o motor concordava
com ela, aplicada em Python à população inteira, em só 57% dos prédios. Na
mesma lat/lon, a cor dos ladrilhos em cache do motor diferia da referência
em 27,9 níveis em média, com o melhor ajuste deslocado ~3 m.

**Causa.** Medido no próprio serviço (`exportImage` com `f=json` devolve a
extensão realmente servida): quando a razão largura/altura pedida não bate
com a do bbox em graus, o ImageServer do GDF **expande a extensão em
latitude**, em torno do centro, até os pixels ficarem quadrados em graus. O
provider pedia pixels de 1,5 m nos dois eixos (1,400e-5° × 1,356e-5° em
−15,8°): um ladrilho de 2.048 linhas pedido para −15,82776…−15,80000 voltou
cobrindo −15,82822…−15,79954 — 0,00046° (~51 m) a mais em cada ponta. A
cobertura observada (mata, chão, cor) ficava deslocada em até ~51 m nas
bordas de cada ladrilho de 3 km, zero no centro. A referência em Python da
Parte VI tinha o mesmo erro (até ~53 m).

**Correção (`providers/ortofoto_provider.rs`).** Pixels sempre quadrados em
graus (`pixel_degrees`: 1,5 m norte-sul, ≈ 1,45 m leste-oeste); e, antes de
baixar cada ladrilho, a extensão servida é conferida (`f=json`) — divergência
maior que meio pixel recusa a ortofoto com erro explícito, em vez de
registrar errado em silêncio. Os ladrilhos antigos ficam órfãos no cache (o
nome inclui bbox e tamanho). Teste `requested_pixels_are_square_in_degrees`;
`inverse_undoes_forward_within_a_meter` confirma que a projeção inversa usada
pela grade (`CoordTransformer::inverse_transform`) não contribui (erro de ida
e volta < 0,4 m no Guará).

**Remedição.** A referência foi refeita com pixels quadrados (extensão
conferida: erro 0 px nas três faixas) e o mundo passou a ser reamostrado
para a grade da foto pela projeção do motor, em vez de supor que mapa e foto
têm a mesma geometria. Números da Parte VI na régua corrigida:

| medida (fora dos prédios)                 | v8 (sem foto) | v12 (foto desregistrada) | v16 (registrada) |
|-------------------------------------------|------|------|------|
| copa: recall (mundo ∣ mata da foto)       | 46,2% | 71,8% | 81,1% |
| copa: precisão                            | 44,0% | 39,9% | 43,4% |
| copa: IoU                                 | 29,1% | 34,5% | 39,4% |
| copa estendida (mata ou verde texturizado): IoU | 30,6% | 39,8% | 43,4% |
| copa estendida: foto × mundo              | 35,9% × 24,4% | 35,5% × 41,1% | 35,3% × 41,7% |
| solo exposto da foto que é solo no mundo  | 6,1%  | 21,4% | 30,3% |
| cinza da foto que é pavimento no mundo    | 73,6% | 77,1% | 83,3% |
| vegetação da foto sob pavimento           | 16,9% | 13,5% | 12,4% |

## 39. Cor de telhado sorteada

**Sintoma.** No 3D do Google Earth o Guará II mistura telha cerâmica laranja e
telhado cinza (fibrocimento, laje); o gerado saía de cores sorteadas, sem
relação com o telhado de cada casa — 14,6% de concordância de tom com a foto.

**Correção.**
- `land_cover.rs`: a grade guarda também a cor observada de cada célula
  (`CoverageGrid::color`); `roof_tone` classifica os pixels do telhado em
  cerâmica clara/escura, branco, cinza-claro, cinza médio (fibrocimento),
  cinza-escuro e azul.
- A regra é a **fração de pixels cerâmicos** (matiz < 30°, saturação > 0,35):
  telha suja tem pixels laranja; fibrocimento sujo tem a mesma cor média e
  nenhum. Validação em 40 casas sorteadas, rotuladas visualmente na
  ortofoto de 0,5 m (11 cerâmica, 11 claro, 16 cinza, 2 cobertas por copa),
  amostradas a 1,5 m: a cor mediana acertava 50% (3 classes) / 61%
  (cerâmica × não-cerâmica); a fração, 82% / 97%, num platô estável para
  fração 0,35–0,40 e brilho 0,55–0,65 (escolhidos 0,35 e 0,60).
- `ground.rs`: o `Ground` carrega a cobertura observada (`with_land_cover`,
  `land_cover()`), acessível a qualquer gerador pelo `WorldEditor`.
- `buildings.rs` (`observed_roof_block`): amostra o MIOLO do piso (a 2+
  blocos da borda; o tom do polígono inteiro difere do do miolo em 17% dos
  prédios), até 400 pontos; vale quando nem `roof:colour`/`roof:material` nem
  o preset do tipo (garagem, galpão, estufa) fixam o material. Cerâmica clara
  → acácia (escada de acácia, `ACACIA_STAIRS`, bloco novo), escura → tijolo,
  branco → concreto branco, cinza-claro → concreto cinza-claro, fibrocimento
  → andesito polido, cinza-escuro → concreto cinza, azul → terracota
  azul-clara.

## 40. Telhado plano ignorava a observação

**Causa.** Prédio de telhado plano não gera telhado (`generate_roof` falso):
o topo é a última laje, escrita com o bloco de PISO sorteado
(`FLOOR_BLOCK_OPTIONS`). **Correção:** `BuildingConfig::flat_top_block` = o
telhado observado, ou o piso de sempre sem observação. Medido: "outro" no
topo dos prédios caiu de 7–14% para 2%.

## 41. Bloco residencial alto com fachada de vidro

**Causa.** Prédio de 8+ pavimentos é `TallBuilding`, cujo preset força
faixas verticais de vidro em colunas alternadas (metade da fachada, do chão
ao topo) — padrão de torre de escritório. **Correção:** sem uso comercial
declarado (`is_residential_tower`: `building` = yes/apartments/residential/
dormitory, sem shop/office/tourism/amenity/healthcare), a grade de janelas
com peitoril (Parte V, §32). Teste `residential_tower_detection`.

## Medições de telhado

| telhado × referência                                | v12   | v14 (mediana) | v15 (fração) | v16 (registrada) |
|-----------------------------------------------------|-------|------|------|------|
| 40 rótulos visuais: 3 classes                       | 19%   | 41%  | 49%  | **84%** |
| 40 rótulos visuais: cerâmica × não-cerâmica          | 54%   | 49%  | 73%  | **97%** |
| mesma regra em Python, população (24,7 mil prédios) | —     | —    | 57%  | **93%** |

Na régua corrigida, os telhados do Guará são 42% cinza (fibrocimento/laje),
32% cerâmica, 25% claros; 938 prédios (4%) com copa cobrindo o telhado
(eram 2.551 na foto desregistrada — a árvore do vizinho).

## Resíduos abertos

- **Edificações de geometria aproximada** (`ed_geom_apr = 1`, 1.995): os
  blocos residenciais do Guará II seguem como caixas do tamanho do lote.

## Varreduras de regressão (v12 → v16)

Prédios idênticos (alturas e pavimentos). "Leito com vegetação acima" 0,59% →
0,62% e "tronco sobre piso" 109 → 121: copa observada sobre estacionamentos e
praças, agora no lugar certo (ver a Parte VI). "Buraco na cota do chão" 567 →
571 (cupinzeiros). "Piso a céu aberto sem nada embaixo" 28,2 mil → 30,1 mil:
o varredor conta como piso o andesito e o concreto que agora formam o topo
observado dos telhados planos térreos (§40).

## Validação da Parte VII

`cargo fmt --check`; `clippy -D warnings` (`--all-targets --all-features` e
`--no-default-features`); `cargo test` (167 e 160). Gerações completas
v13–v16 do Guará I+II (~10 min cada; a v14 foi refeita depois de um corte de
energia que encheu o disco no meio da escrita).

---

# Parte VIII — Relevo pelas curvas de nível oficiais do GDF

## 42. O SRTM errava ~3 m no relevo urbano

**Sintoma.** Com o chão do mundo comparado às curvas de nível de 1 m do GDF
(levantamento de 2016, `Publico/CURVAS_NIVEL/MapServer`, camada 2) em 4.453
vértices sorteados: RMSE 2,93 m, mediana 1,6 m, p90 4,7 m, máximo 13 m —
na escala vertical de 1,15, ~3,4 blocos de erro típico: grota do córrego rasa
demais, prédio assentado alto ou baixo, via com degrau onde a rua real é
contínua.

**Causa.** O relevo vinha do SRTM (tiles Terrarium, pixel de ~30 m,
suavizado com σ = 6 blocos), sem fonte mais fina no motor além de LiDAR local.

**Correção.**
- `providers/curvas_nivel_provider.rs` (novo): baixa as curvas que cruzam o
  bbox com paginação conferida contra a contagem total (o servidor corta
  respostas pesadas antes de `resultRecordCount`: a primeira página trazia 485
  de 2.704), generalizadas no servidor a ~1 m (`maxAllowableOffset`), e
  guarda em cache (`<cache_dir>/gdf_curvas/`; `--offline` usa o cache). No
  Guará: 2.704 feições, ~1 milhão de vértices, cotas 1.009–1.121 m.
- `elevation_data::contour_surface`: rasteriza as curvas numa grade de 2
  blocos (1,5 m) com a cota fixa e interpola entre elas pela solução
  **harmônica** (equação de Laplace, as curvas como contorno — a superfície
  mais lisa que passa exatamente por elas, sem os "terraços" de uma
  interpolação pela curva mais próxima). Resolvida em multigrade: nível mais
  grosso até convergir, ampliação bilinear e 80 varreduras de Jacobi por
  nível. Mistura com o SRTM só longe de qualquer curva (peso 1 até 150 m,
  zero a partir de 300 m; no Guará, 100% das colunas usam as curvas).
  Suavização final σ = 1,5 (a do LiDAR).
- `main.rs`/`args.rs`: ligado com `--terrain`; `--no-gdf-contours` desliga;
  `--local-lidar` tem precedência.

**Validação independente** (`holdout_contours_error`, manual, sobre o arquivo
baixado): retirando 1 de cada 5 cotas e interpolando com as outras, o erro
nos vértices das retiradas é RMSE 0,56 m, mediana 0,28 m, p90 0,92 m. No
mundo gerado, contra todas as curvas: RMSE 2,93 m (v16, SRTM) → **0,34 m**
(v17), o resíduo sendo essencialmente a quantização de 1 bloco (0,87 m).

Testes: `harmonic_fill_reproduces_a_ramp`, `chamfer_distance_is_near_euclidean`,
`parses_line_and_multiline_contours`, `offline_without_cache_fails_cleanly`.

**Varreduras de regressão (v16 → v17).** Prédios: pavimentos e alturas
estáveis (altura mediana por pavimento igual ±1 bloco); acerto de pavimentos
pelas lajes subiu (1 pav. 96% → 99%, 5–9 pav. 54% → 61%), porque o terreno
mais plano sob o prédio deixa o ponto amostrado sobre o piso real. Telhados:
84% / 97% contra os rótulos, iguais. Asfalto/eixo suspenso a céu aberto sem
nada embaixo: 9.796 → 8.066 colunas (os exemplos, a 5–9 blocos, são viadutos
e pontes). "Piso a céu aberto" do varredor geral 30,1 mil → 56,9 mil: são
lajes de casas térreas — com o terreno sob a casa mais plano, o piso fica na
cota do chão e o vão entre piso e laje fica vazio para o varredor (exemplo
conferido: piso de andesito na cota 0, laje na +5). Leito com vegetação acima
0,62% → 0,65%. Geração 10 min 13 s → 11 min 20 s, memória de pico igual
(8,0 GB).

## Validação da Parte VIII

`cargo fmt --check`; `clippy -D warnings` (`--all-targets --all-features` e
`--no-default-features`); `cargo test` (171 e 164, mais a validação manual
`holdout_contours_error`). Geração completa v17 do Guará I+II.

## O que foi investigado e NÃO foi implementado

**Refino das edificações de geometria aproximada pela ortofoto.** As 1.995
edificações `ed_geom_apr = 1` do Guará são, em 92%, casas de 1–2 pavimentos
com polígono razoável; o problema das "caixas do tamanho do lote" está em
~58 envoltórias ≥ 1.500 m². Protótipo: máscara de telhado (claro e pouco
saturado, ou cerâmica) dentro da envoltória, abertura morfológica,
componentes ≥ 150 m², retângulo orientado mínimo, aceito só com máscara entre
30% e 85% da envoltória, 2–4 componentes e cada um preenchendo ≥ 60% do seu
retângulo. Oito envoltórias passaram; em três o bloco longo e um bloco
quadrado foram separados corretamente, mas um terceiro bloco de telhado mais
escuro seria APAGADO; um galpão único virou três; um conjunto perdeu partes.
Com pixel de 1,5 m, sombra de prédio alto e telhados escuros, o sinal não é
confiável — trocar uma envoltória por prédios faltando ou partidos é pior que
mantê-la. Fica registrado como resíduo aberto.

# Parte IX — Matas mapeadas sobre a cobertura observada

## 43. Canteiro da EPIA virava mata fechada

**Sintoma.** No Street View da DF-003 (EPIA) junto ao Guará
(−15,83926, −47,95298, rumo 17°), o canteiro central é gramado roçado com
uma fileira de árvores altas, de tronco limpo. No mundo (v17), era um
paredão de troncos e arbustos: mata com sub-bosque, sem chão visível.

**Causa.** O ponto está dentro de uma massa arbórea do GDF (`massa_arborea`,
objectid 2419, 2.878 m², `geometriaaproximada = Sim`), que o provedor
GeoJSON traduz para `natural=wood`. O ramo `"wood" | "tree_row"` de
`natural.rs` sorteava árvores em todo o polígono (`base_tree_chance` × 2 a 4,
com capim alto de sub-bosque), sem olhar a foto. Desde a Parte VI, a floresta
ambiente (`tree::generate_chunk`) já planta as árvores onde a ortofoto mostra
copa — mapeada ou não — e o Cerrado procedural onde mostra savana dentro de
verde brando (mata mapeada inclusive). Eram duas fontes no mesmo lugar, e a
de `natural.rs` ignorava o gramado. As 3.160 matas mapeadas do Guará (3.145
do GDF, 15 do OSM; 11,3% da área) são, na foto, 55% copa, 12% savana e 23%
gramado; no mundo, 90% do gramado delas virava copa.

Antes, uma tentativa errada foi descartada (v18): restringir o tronco ao
EIXO das faixas estreitas de copa (máximo local de `canopy_depth`, faixas com
menos de 16 blocos de profundidade), supondo que a fileira da EPIA vinha da
copa observada. A IoU de copa caiu de 39,4% para 36,8% (recall de 81,1% para
73,8%, sem ganho de precisão), e a EPIA ficou igual, porque as árvores dela
não vinham dali.

**Correção.** Em `natural.rs`, quando há cobertura observada (classe ≠
UNKNOWN) no ponto, a mata mapeada não sorteia árvores: as árvores são as da
foto, plantadas pela floresta ambiente. Sobre savana ou campo seco
observados, o ramo põe só capim alto esparso (`bio_noise < 0,2`). Sem
observação (fora da ortofoto, sombra não resolvida, `--no-land-cover`), o
comportamento anterior continua igual, com as fisionomias do Cerrado.

**Medição** (mundo × ortofoto, régua da Parte VII; v17 tem o mesmo relevo da
v19 e difere só por esta correção):

| | dentro das matas, v17 | dentro, v19 | fora, v17 | fora, v19 |
|---|---|---|---|---|
| copa na foto | 57,6% | 56,9% | 16,4% | 16,4% |
| copa no mundo | 88,8% | 61,9% | 33,7% | 32,6% |
| recall / precisão | 93,3 / 60,4 | 82,0 / 75,5 | 73,9 / 35,9 | 72,8 / 36,7 |
| IoU de copa | 57,9 | 64,8 | 31,8 | 32,3 |
| gramado da foto virando copa | 90,0% | 26,0% | 26,1% | 25,0% |

No Guará inteiro, a IoU de copa vai de 39,4% para 41,6%, e a copa do mundo,
de 41,7% para 37,6% (foto: 36,5%). A "copa estendida" (copa mais gramado
texturizado, isto é, árvore isolada) cai de 43,5 para 41,9: dentro das matas,
cobrir tudo pontuava bem nela. Fora das matas, as variações (± 0,5–1 ponto)
são do tamanho da troca aleatória entre gerações (v16 → v17, sem mexer em
árvore: ~610 mil pixels de copa trocados em cada sentido). Solo e pavimento
não mudam (30,5% e 83,8%). No render da EPIA, o canteiro volta a ter chão de
gramado e troncos espaçados sob a copa, como na foto.

## Validação do §43

`cargo fmt --check`; `clippy -D warnings` (`--all-targets --all-features` e
`--no-default-features`); `cargo test` (171 e 164). Geração completa v19 do
Guará I+II. Não há teste unitário de `generate_natural` (exigiria um `Args`
completo, que não tem `Default`); a regra é validada pela medição acima.
Varredura de defeitos, v17 × v19 com o mesmo passo (11,7 e 11,9 milhões de
colunas): `piso_flutuando` 1,041% → 1,040% das colunas, `buraco` 116 → 121
por milhão (cupinzeiros, ver Parte VIII), `tronco_em_piso` 227 → 150.

## 44. Solo exposto da foto virava gramado sob áreas mapeadas

**Sintoma.** Só 30,5% do solo exposto da ortofoto (latossolo vermelho:
lote vago, clareira, trilha, pátio de terra) virava terra no mundo; 37%
virava gramado. Mesmo no núcleo das manchas (erodidas 2 px, longe de
borda), 44,5% era gramado — não era a suavização da superfície.

**Causa.** A cobertura observada entra no passe de chão, que só escreve
onde nada foi escrito (`set_terrain_surface_absolute`). Áreas mapeadas
pintam o próprio chão antes: `leisure=park|garden|nature_reserve` e o
padrão de `leisure.rs`, todo `landuse` sem piso próprio (`grass`,
`institutional`, `retail`... caem em `GRASS_BLOCK`) e o chão-base de
`natural.rs`. Atribuição numa amostra de 3.000 pixels de núcleo de solo
exposto que viraram gramado: 31% sob `leisure=park`, 30% só sob lotes do GDF
(`PN_USO` institucional/comercial → `landuse`), o resto sob jardins do GDF
(`landuse=grass`) e combinações.

**Correção.** `land_cover::mapped_green_ground`: o preenchimento de grama
(ou serapilheira, `PODZOL`) de uma área mapeada vira `COARSE_DIRT` onde a
superfície observada — a moda 5 × 5 já usada pelo passe de chão — é solo
exposto. Aplicado ao preenchimento de `leisure.rs`, de `landuse.rs` e ao
chão-base de `natural.rs`. Piso explícito (quadra, pista, areia, concreto)
vem de tag e prevalece; pavimento observado não substitui nada, porque a
classe cinza ainda confunde capim seco claro com piso (12,6% de vegetação
sob pavimento). Teste: `mapped_green_ground_follows_observed_bare_soil`.

**Medição** (v19 → v20, só esta mudança):

| | v19 | v20 |
|---|---|---|
| solo exposto da foto que vira terra | 30,5% | 60,7% |
| terra no mundo (foto: 11,0%) | 5,1% | 8,7% |
| terra do mundo que é solo na foto | 65,0% | 77,0% |
| gramado da foto virando terra | 2,1% | 2,1% |
| savana / campo seco da foto virando terra | 3,0% / 4,6% | 3,3% / 6,1% |

Copa, pavimento e vegetação sob pavimento não mudam (IoU de copa 41,6%,
cinza → pavimento 83,8%).

## 45. Gramado roçado virava mato de Cerrado

**Sintoma.** No Street View do canteiro da EQ 1/2 (Lúcio Costa,
−15,80938, −47,98694, rumo 20°), gramado roçado com árvores; no mundo, o
chão era um mosaico de tufos de capim e arbustos secos. Medido sobre o
gramado da foto (classe `LAWN`, núcleo erodido 2 px, 600 colunas
sorteadas): dentro dos gramados mapeados, 63,5% das colunas com tufo,
6,2% com arbusto seco e 3,3% com musgo; fora deles, 6,7% de arbusto seco,
7,8% de moita de folha de acácia e 4% de terra de enfeite.

**Causa.** Os campos mapeados eram desenhados como Cerrado, sem consultar a
foto: `landuse=grass` (os 4.741 gramados do Guará são quase todos jardins
do GDF) como campo sujo — 65% de tufo, 5% de arbusto seco, 15% de musgo — e
`natural=grassland|heath|scrub` com 40–70% de tufo e 25–55% de arbusto seco
ou moita. No Guará, vários `natural=scrub` do OSM nos parques (Ezechias
Heringer, "áreas semidesmatadas") cobrem hoje gramados verdes e lisos na
ortofoto. Dentro dos gramados mapeados, a foto mostra 29% de gramado, 31%
de savana, 10% de copa e 8% de solo exposto.

**Correção.** Onde a classe observada é gramado, esses geradores põem só
tufo esparso (`land_cover::MOWED_LAWN_TUFT_PERCENT`, 12% das colunas), sem
arbusto seco, musgo ou moita. Em `natural.rs`, solo exposto observado não
recebe vegetação (o chão já é terra, §44). Onde a foto mostra savana ou
campo seco, o mato do Cerrado continua; sem observação, nada muda.

**Medição** (v20 → v21 só `landuse=grass`; v21 → v22 também `natural.rs`):

| sobre gramado da foto | v20 | v21 | v22 |
|---|---|---|---|
| gramados mapeados: tufo / arbusto seco / musgo | 63,5 / 6,2 / 3,3% | 13,5 / 0,8 / 0% | 12,3 / 0 / 0% |
| fora deles: arbusto seco / moita de acácia | — | 6,7 / 7,8% | 0,5 / ~0% |
| sub-bosque (classe do mundo), gramados mapeados | 3,8% | 0,6% | 0,3% |
| sub-bosque (classe do mundo), resto | 4,3% | 4,3% | 0,8% |

Sem as moitas de folha sobre gramado, a copa do mundo fica igual à da foto
(copa estendida 36,5% × 36,5%): IoU de copa 41,6% → 42,4%, precisão
47,7% → 48,8%. O solo exposto da foto que vira terra vai de 60,7% para
64,8% (chão-base de `natural.rs`, §44). Savana e campo seco da foto não
mudam (sub-bosque 3,5% e 3,2% nos gramados mapeados). No render do p08, o
arbusto seco some do primeiro plano. O que sobra de "mosaico" é do
renderizador de conferência, que desenha tufo de capim como cubo sólido.

## Validação da Parte IX

`cargo fmt --check`; `clippy -D warnings` (`--all-targets --all-features` e
`--no-default-features`); `cargo test` (172 e 165). Gerações completas
v19–v22 do Guará I+II, cada uma medida contra a ortofoto (régua da Parte
VII) e, nos pontos afetados, contra o Street View. Varredura de defeitos
v19 → v22 (mesmo passo, 11,9 milhões de colunas): `piso_flutuando`
1,040% → 1,043%, `buraco` 121 → 124 por milhão, `tronco_em_piso` 150 → 149.

## Resíduos abertos da Parte IX

- **Rua de terra não mapeada** (Street View da SMPW Q1, −15,85195,
  −47,98637): o corredor de ~8 m entre os muros dos lotes é uma rua de
  terra que não existe no OSM nem no GDF. Na ortofoto ela é uma faixa de 3–4
  px, só em parte classificada como solo, e a moda 5 × 5 da superfície a
  apaga. Os muros estão certos (cercas e muros do cadastro do GDF).
- **Grade de ferro como parede no render** (SIA): os muros com
  `iron_bars` das cercas do GDF saem sólidos no renderizador de
  conferência; no jogo são vazados. Não é defeito de geração.

# Parte X — Árvores e pisos que ignoravam a foto

Matriz de confusão foto × mundo no v22 (linhas: classe da ortofoto;
colunas: o que o mundo tem ali). As maiores discordâncias por área eram a
savana da foto virando copa (35,3% da savana, ~9,5% da área inteira), o
gramado virando copa (24,4%) e a vegetação virando pavimento (savana 16,9%,
campo seco 30,2%). Cada uma foi atribuída a um gerador antes de ser
corrigida.

## 46. Cerrado procedural fechava dossel sobre a savana observada

**Sintoma.** A copa do mundo cobria ~34% da savana da foto em qualquer
distância da copa real, inclusive a mais de 20 m dela. Os troncos
amostrados nessas copas (acácia e carvalho-escuro, espécies de
`native_species`) estavam sobre pixels de savana, a 12–190 m de qualquer
copa da foto.

**Causa.** O Cerrado procedural da floresta ambiente planta onde um ruído
de densidade passa do limiar, com 4 blocos de espaçamento mínimo. Com a copa
abrindo ~5 blocos, o dossel fecha onde o ruído é alto. Isso faz sentido sem
ortofoto. Sobre savana observada, porém, conta duas vezes: a copa real,
mesmo de arvoreta (mancha de 3 × 3 células, ~4,5 m), já está na classe mata
e é plantada pela regra da copa observada (§VI, `CANOPY_TRUNK_MIN_DEPTH`).

**Correção.** Sobre savana observada, só `OBSERVED_SAVANNA_TREE_CHANCE`
(15%) dos sítios de árvore recebem a árvore. O sítio rejeitado continua
reservado: o espaçamento vale para os vizinhos.

**Tentativa errada (v23), corrigida no v25.** O primeiro sorteio era por
COLUNA, antes do teste de espaçamento. Numa zona densa do ruído quase toda
coluna é candidata, e 15% delas ainda bastam para ocupar todos os sítios,
então o espaçamento mínimo continuava sendo o único limite. A savana →
copa mal mudou (35,3% → 33,5%; IoU de copa 42,4% → 43,3%). Com o sorteio
por SÍTIO, depois do espaçamento, a savana → copa foi de 29,1% para 17,0%.

## 47. Árvores heurísticas onde a foto não mostra árvore

**Sintoma.** Fora do Cerrado procedural, outras fontes punham copa sobre
savana e gramado longe de qualquer copa real. Atribuição (3.000 pixels de
savana → copa a mais de 10 m de copa da foto): `natural=scrub` 26%, jardins
do GDF ~20% (árvores de rua e de paisagismo), `landuse=forest` 10%,
`natural=wetland` 5%, `leisure=park` 3–8%.

**Causa.** Vários geradores sorteiam árvore sem consultar a foto: o
plantio adiado de árvores de rua (`highways::plant_street_trees`), o
paisagismo de parque (`leisure.rs`: bosques por ruído, árvores solitárias,
UnB, Parque da Cidade), `landuse.rs` (cemitério, `forest` com 6% das
colunas, `meadow`, `orchard`) e a moita de folha do `natural=scrub` (~28%
das colunas viravam folha rente ao chão, que de cima é dossel).

**Correção.**
- `land_cover::allows_heuristic_tree`: árvore heurística (sorteada por
  gerador, não cadastrada) só nasce sem observação, ou onde a foto mostra
  copa a até `HEURISTIC_TREE_CANOPY_RADIUS` (4 blocos, ~3 m). Aplicada a
  árvores de rua, paisagismo de parque, cemitério, `meadow` e `orchard`.
  Árvore cadastrada (`natural=tree`, mobiliário urbano) não passa por aqui.
- `landuse=forest` com observação não sorteia árvore. As árvores são as da
  foto, plantadas pela floresta ambiente, como `natural=wood` (§43).
- Moita do `scrub` sobre savana ou campo seco observados: só 1 em 4.

Teste: `heuristic_trees_need_observed_canopy`.

## 48. Lote industrial pavimentado por inteiro

**Sintoma.** Núcleo de vegetação da foto (savana, gramado, campo seco)
virando pavimento: 32% da amostra estava em `landuse=industrial`. Os lotes
do SIA e do SOF têm gramado, mato e árvore entre os galpões, e o gerador
pavimentava o lote inteiro com concreto, brita e pedregulho.

**Correção.** `land_cover::mapped_paved_ground`: no preenchimento de lote
`industrial`, `commercial`, `military`, `education` e `religious`, a
vegetação observada (superfície suavizada) vira grama e o solo exposto vira
terra. Pátio observado e ausência de observação mantêm o piso. Teste:
`mapped_paved_ground_follows_observed_surface`.

O resto da vegetação → pavimento está em jardins e calçadas. São trilhas e
calçadas estreitas que a foto (pixel de 1,5 m) mostra como uma linha clara
de 1 px classificada como gramado, enquanto o mundo as desenha com 3 blocos,
o mínimo da escala de roleplay. Não foi alterado.

## Medição da Parte X

| | v22 | v23 (§46 por coluna) | v24 (+§47, §48) | v25 (§46 por sítio) |
|---|---|---|---|---|
| IoU de copa | 42,4 | 43,3 | 45,5 | **51,4** |
| precisão / recall da copa | 48,8 / 76,4 | 50,5 / 75,2 | 54,2 / 73,9 | 64,8 / 71,3 |
| IoU de copa estendida | 41,9 | 41,2 | 41,8 | 43,2 |
| savana da foto → copa | 35,3% | 33,5% | 29,1% | 17,0% |
| gramado da foto → copa | 24,4% | 20,8% | 18,0% | 12,2% |
| vegetação sob pavimento | 12,7% | 12,8% | 11,5% | 11,5% |
| cinza → pavimento | 83,8% | 84,2% | 86,1% | 86,2% |
| solo exposto → terra | 64,8% | 66,0% | 68,6% | 70,1% |

Copa do mundo × foto: dentro das matas mapeadas, 53,5% × 56,9%; fora delas,
19,5% × 16,0% (no v22: 61,8% × 56,9% e 31,3% × 16,4%). Núcleo de vegetação
virando pavimento: 104.735 → 78.101 pixels (v22 → v24).

**O preço.** O recall da copa cai de 76,4% para 71,3%. Parte das árvores
heurísticas caía, por acaso, sobre copa real; agora só a regra da copa
observada a cobre. Copa real estreita (fileira de rua com menos de 4 blocos
de profundidade) fica sem tronco. É o resíduo principal da copa.

## Validação da Parte X

`cargo fmt --check`; `clippy -D warnings` (`--all-targets --all-features` e
`--no-default-features`); `cargo test` (174 e 167). Gerações completas
v23–v25 do Guará I+II, medidas contra a ortofoto e nos 8 pontos de Street
View. O caso mais visível é a EPTG (p03), onde as fileiras contínuas de
árvores dos dois lados viraram gramado com árvores esparsas, como na foto.
Varredura de defeitos v22 → v25 (12,2 milhões de colunas): `piso_flutuando`
1,043% → 1,024%, `buraco` 124 → 126 por milhão, `tronco_em_piso` 149 → 86.

## 49. Faixas contínuas de vidro nas fachadas diagonais

**Sintoma.** No Street View, o Guará é quase todo reboco pintado com
janelas (Polo de Moda, blocos da QE 20, lojas do SIA). No mundo, as
fachadas saíam com faixas contínuas de vidro azul-claro. Medido no contorno
de 500 edificações do GDF sorteadas (`facade_glass.py`, `glass_runs.py`):
36–49% dos blocos de fachada eram vidro, e 82,8% das paredes com 12 blocos
ou mais tinham vidro em ≥ 80% do comprimento, sem interrupção. A
sequência mediana de colunas com vidro era de 14 blocos, onde uma janela tem 3.

**Causa.** A fase das colunas de janela (e de pilar, vitrine, veneziana,
floreira e sacada) era `(bx + bz) mod 6`. Numa parede diagonal na direção
(1, −1), `bx + bz` é constante, e a parede inteira vira janela ou nenhuma
coluna vira. Na direção (1, 1), a soma anda de 2 em 2 e 2/3 das colunas
viram vidro. O traçado do Guará é girado ~45° em relação ao norte, então a
maior parte das paredes é diagonal no espaço de blocos.

**Correção.** `along_wall`: a fase é a coordenada do eixo dominante do
segmento (`bx` se a parede é mais horizontal, `bz` se mais vertical). O
traço de Bresenham avança um bloco por passo nesse eixo, então a alternância
janela/parede vale em qualquer direção. A coordenada é absoluta: uma parede
reta partida em vários segmentos mantém a fase. A decoração da fachada
(venezianas, floreiras, sacadas) usa a mesma fase, então continua alinhada
às janelas. Teste: `window_columns_alternate_on_diagonal_walls`, metade das
colunas em janela nas direções (1, 0), (0, 1), (1, 1), (1, −1) e (60, −25).

**Medição** (v25 → v26):

| | v25 | v26 |
|---|---|---|
| paredes com vidro contínuo em ≥ 80% do comprimento | 82,8% | 0,4% |
| sequência mediana / p90 de colunas com vidro | 14 / 22 | 3 / 3 |
| vidro na fachada, 1 pav. | 35,7% | 18,2% |
| vidro na fachada, 2 pav. | 40,2% | 20,6% |
| vidro na fachada, 3–4 pav. | 48,5% | 25,2% |
| vidro na fachada, 5+ pav. | 49,3% | 26,6% |
| prédios com > 40% de vidro | 6,6–100% | 0% |

Fachada de reboco com janela costuma ter 15–30% de abertura. Nos renders
do SIA e do Polo de Moda, as faixas azul-claras viraram grade de janelas.
A cobertura do solo não muda (é a mesma geração em tudo o mais).
Validação: `cargo fmt --check`, `clippy -D warnings` nos dois modos,
`cargo test` (175 e 168).

## 50. Pontes: aterro maciço sob o vão e pilares sumindo nas diagonais

Achado ao procurar, nos outros geradores, o mesmo padrão degenerado do §49
(fase calculada por `x + z`).

**Sintoma.** Medido no eixo das 27 vias `bridge=*` do OSM
(`bridge_pillars.py`): em 13 pontes não havia nenhum pilar, e em 47% dos
pontos do eixo (mediana) havia aterro de pedra e terra do chão até o
tabuleiro. Em 524 desses pontos, o aterro estava sobre a pista de outra via.
Corte transversal da passarela 234707657 sobre a EPTG: pista
(`black_concrete`) na cota 33 e, por cima dela, pedra e terra alternadas até
o piso da passarela na cota 38. A passarela era um muro atravessando a via.
O mesmo valia para o viaduto da `primary` 265101701, as Estradas Parque
Guará e Taguatinga e a Via Bernardo Sayão.

**Causas.**
1. *Aterro.* Para via elevada que não é ponte de vale, `highways.rs`
   preenchia com pedra e terra, do chão ao tabuleiro, cada ponto do eixo ao
   longo de toda a via, inclusive no vão da ponte. Resultado: uma parede de
   1 bloco ao longo do eixo, cortando o que passa por baixo.
2. *Pilares.* O pilar nascia onde `(x + z) % 18 == 0` no eixo. Numa ponte
   na direção (1, 1), `x + z` anda de 2 em 2 e, com soma ímpar, nunca é
   múltipla de 18: nenhum pilar. Na direção (1, −1), a soma é constante:
   pilar em todo ponto ou em nenhum.

**Correção.**
1. Aterro só nas rampas: numa ponte, onde o tabuleiro já está na altura
   cheia (`current_y >= effective_elevation`), não há aterro. E nunca há
   aterro sobre leito de outra via já desenhado
   (`is_carriageway_surface`).
2. Pilar a cada `BRIDGE_PILLAR_STEP` (18) pontos pela distância
   percorrida ao longo da via (`distance_accumulator`), em vez de `x + z`.

**Medição** (eixo das 27 pontes):

| | v26 | v27 (pilares) | v28 (+ aterro) |
|---|---|---|---|
| pontes sem pilar | 12 | 13 | 5 |
| pilares no eixo (mediana) | 0,8% | 0,6% | 3,9% |
| aterro no eixo (mediana) | — | 47,4% | 3,9% |
| pontos de aterro sobre pista de outra via | — | 524 | 54 |

Nas EPTG, os pilares passam de 3,8–4,9% para 5,1–8,3% dos pontos (o
esperado é 1/18 ≈ 5,6%). As 5 pontes sem pilar restantes estão com o
tabuleiro no nível do chão ou sobre aterro de rampa. Os 54 pontos de aterro
sobre pista que sobravam ficavam nas rampas da Estrada Parque Guará, onde a
pista de baixo é desenhada DEPOIS da ponte e a verificação de leito ainda
não a enxergava.

**Aterro adiado (v29).** O aterro passou a ser uma obra ADIADA, como a
arborização viária (`DeferredRoadWork`, com `trees` e `embankments`). A via
registra o pedido `(x, z, topo)`, e `finish_deferred_road_work` o constrói
depois que todas as vias da região estão no chão. Colunas que viraram leito
de qualquer via são puladas, e o aterro só preenche espaço vazio, sem
sobrescrever o que outros geradores puseram no meio-tempo. Pontos de aterro
sobre pista: 54 → 39; aterro no eixo: mediana 3,9% → 2,6%; pontes sem
pilar: 5 → 3.

**Aterro levado à região de destino (v35).** A explicação dada para os
15 pontos restantes na Estrada Parque Guará ("borda de região") estava
errada no detalhe: o ponto fica a ~50 blocos da borda. O mecanismo real é
que cada elemento é processado na região do seu CANTO MÍNIMO, e o que ele
escreve além dela vira escrita de halo, que a região de destino carrega
ANTES das próprias vias. A ponte, ancorada numa região anterior, aterrava
colunas da região seguinte sem enxergar a pista que essa região ainda ia
desenhar. Basta a ponte cruzar uma borda. `highways::split_by_region`
separa as obras adiadas (aterro e arborização) que caem numa região
posterior, e `data_processing` as entrega a ela, que as executa depois das
suas vias (a varredura é linha a linha, e um elemento nunca escreve antes
do seu canto mínimo). Uma obra que caísse numa região já selada é feita na
hora, como antes. Teste: `deferred_work_is_carried_to_later_regions`.
Pontos de aterro sobre pista: 39 → **0**; aterro no eixo: mediana 2,6% →
1,3%. Varredura de defeitos estável (`tronco_em_piso` 81 → 79; árvores de
rua da borda agora também são plantadas na região certa).

Varredura de defeitos v25 → v28 (12,2 milhões de colunas): `piso_flutuando`
1,024% → 1,025%, `buraco` 126 → 127 por milhão, `tronco_em_piso` 86 → 87.
No v29: `piso_flutuando` 1,024%, `buraco` 126 por milhão, `tronco_em_piso` 87.
Validação: `cargo fmt --check`, `clippy -D warnings` nos dois modos,
`cargo test` (175 e 168).

# Parte XI — Torres reais no lugar das envoltórias de lote

## Investigado e NÃO implementado nesta rodada

- **Superfície da via pela ortofoto.** Das 1.530 vias veiculares do OSM,
  198 têm ≥ 50% do eixo classificado como solo exposto na foto. Na
  conferência visual, há de tudo: ruas de terra reais, vias planejadas que
  não existem (cruzando lote vago), traçados deslocados ao lado do asfalto
  real e muito asfalto claro ou empoeirado (uma rotatória de asfalto bege
  dava 68% de "solo"). Uma faixa de ±6 m em torno do eixo não separa os
  casos. O classificador não distingue asfalto empoeirado de terra batida
  na escala de uma via, e trocar asfalto por terra erraria muito.
- **Rua de terra da SMPW Q1.** Não existe no OSM nem no GDF (que tem 125
  trechos de arruamento sem pavimento, já traduzidos). Na foto, é uma faixa
  de 3–4 px misturando solo, campo seco e sombra.
- **Google Earth / Google Maps.** A captura de tela da extensão do navegador
  trava no WebGL dos dois, em três tentativas cada. A rodada usou a
  ortofoto do GDF, as camadas do geoportal e os Street View já capturados.

## 51. Envoltória de lote no lugar das torres

**Sintoma.** Vista de cima, o condomínio Park Sul Living (SMAS Trecho 1) é
um conjunto de torres em L com pátios, piscina e quadras. No mundo, era UM
bloco maciço de 12 pavimentos sobre 6,2 ha. A edificação do GDF ali
(`ed_ciu 0136IV5C0001`, 61.765 m², `ed_geom_apr = 1`) é a envoltória do
lote. As 26 envoltórias aproximadas com ≥ 1.500 m² e ≥ 5 pavimentos somam
350 ha·pav, 18% do volume construído (área × pavimentos) do Guará, com
blocos maciços de 1,8 ha × 28 pavimentos e 1,5 ha × 24.

**Fonte.** O geoportal tem, em `CADASTRO_TERRITORIAL/MapServer/4`
("Pavimento"), as PROJEÇÕES dos andares acima do térreo, com geometria
exata (9.555 no Guará; restituições de 2016 e 2023). Sobre a ortofoto, os
contornos batem com as torres uma a uma. A semântica dos campos não é
documentada no serviço e foi inferida dos dados:
- `pv_ciu` é o código do LOTE, não do prédio;
- as duas restituições usam os campos com papéis TROCADOS. Na de 2023
  (`pv_fonte = 9`), `pv_area` = área do polígono × `pv_pav` (454 de 454
  casos com `pv_pav > 1`), então `pv_pav` conta pavimentos e `pv_proj` é a
  camada. Na de 2016 (`pv_fonte = 1`), `pv_area` é a área do polígono
  (1.037 de 1.037), `pv_pav` é a camada e `pv_proj` são os pavimentos;
- total de pavimentos = 1 (térreo) + soma, por camada, do maior número de
  pavimentos da camada. Contra o `ed_num_pav` de 6.919 edificações de
  geometria exata, acerta exatamente 86,7% (2016) e 85,1% (2023). As
  alternativas testadas acertam 69–84%. Park Sul: 1 + 10 + 1 (casas de
  máquinas) = 12.

**Correção.**
- `scripts/fetch_gdf_layers.py` (novo no repositório; a documentação já o
  citava): a curadoria das camadas, com paginação pela contagem total, a
  camada `pavimento` e um modo de acrescentar a um GeoJSON existente.
- `geojson_provider.rs`:
  - `pavimento_layer_floors` normaliza as duas convenções;
  - `stack_plan` empilha as camadas: a camada 1 vai do chão até 1 +
    pavimentos, e a camada k começa sobre o maior topo da camada k − 1;
  - `plan_envelope_replacement` atribui cada projeção ao prédio do mesmo
    lote que contém o seu centroide. A projeção de um prédio EXATO fica com
    ele e não é redesenhada; as demais vão para a envoltória aproximada que
    as contém.
  - Uma envoltória só é substituída quando o total empilhado fica a até 2
    pavimentos do `ed_num_pav`. Fora disso, as projeções do lote estão
    incompletas (ex.: torre de 28 pavimentos com só 104 m² de projeção) e
    a envoltória fica.
  - As projeções viram prédios (`building:levels`, `building:min_level`,
    `gdf:geometria=pavimento`). A envoltória vira um FANTASMA
    (`gdf:envoltoria_substituida`): entra no merge entre provedores, para
    substituir a cópia dela importada no OSM, e é descartada logo depois
    (`ProviderManager::fetch_all`).
- Testes: `pavimento_fields_follow_the_restitution_convention`,
  `projections_stack_over_the_ground_floor` e
  `lot_envelope_is_replaced_by_complete_projections`, este com prédio exato
  no mesmo lote e envoltória de projeções incompletas.

**Tentativa errada, corrigida antes do commit.** A primeira versão decidia
por LOTE: marcava como fantasma toda edificação do CIU, inclusive as
exatas, e somava projeções de prédios diferentes (o log dizia "908
envoltórias substituídas"; o esperado eram 375). A atribuição por
centroide resolveu.

**Medição** (25 envoltórias substituídas de ≥ 1.500 m²; colunas fora do
mundo descontadas):

| | v29 | v32 |
|---|---|---|
| área das envoltórias construída | 99,4% | 46% (as projeções ocupam 43,4%) |
| dentro dos contornos das torres | 99,8% | 99,4% |
| fora dos contornos das torres | 99,1% | 2,7% (cercas, muros, prédios exatos vizinhos) |

No total, 375 envoltórias substituídas por 620 projeções. Na vista oblíqua
do Park Sul, a laje maciça de 6,2 ha virou o conjunto de torres na mesma
disposição da ortofoto.

## 52. Polígono do OSM cortado pela borda do mundo virava linha

Achado ao conferir a medição acima: em duas envoltórias substituídas
(Assaí Atacadista e hotel The Union, na borda leste do bbox), o bloco
maciço continuava lá, desenhado pela cópia da envoltória importada no OSM
(`ref:GDF_CIU`, 100% de sobreposição).

**Causa.** `clip_way_to_bbox` recorta um polígono fechado por
Sutherland-Hodgman e devolvia o anel SEM repetir o primeiro ponto no fim. O
provedor OSM decide área × linha pela distância entre o primeiro e o
último ponto (tolerância de 2 blocos), então todo polígono cortado pela
borda do mundo virava `LineString`. Como linha, ia para a conflação de
linhas do merge e nunca era comparado aos polígonos do GDF. Prédios,
lotes e estacionamentos importados do GDF ficavam em dobro na borda, e o
prédio cortado perdia a parede da aresta de fechamento.

**Correção.** O anel recortado sai fechado (primeiro nó repetido no fim).
Testes novos em `clipping.rs` (o módulo não tinha nenhum):
`clipped_closed_way_stays_closed` (falha sem a correção, conferido) e
`clipped_open_way_stays_open`.

**Medição.** O merge passa a substituir 241 feições a mais (28.407 →
28.648), as cortadas pela borda. As cópias do Assaí e do The Union somem
da proveniência.

## Validação da Parte XI

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test`
(180 e 173). Gerações v30 (descartada, versão por lote), v31 e v32.
Cobertura do solo v29 → v32: IoU de copa 51,4% → 51,5%, solo 70,1% → 70,1%,
cinza → pavimento 86,2% → 86,3%. Varredura de defeitos: `piso_flutuando`
1,024% → 1,030% das colunas (+795: tabuleiros e lajes dos prédios agora
separados), `buraco` 126 → 126 por milhão, `tronco_em_piso` 87 → 86.

## 53. Prédio exato repetia o térreo em todos os andares

**Sintoma.** Nas 6.722 edificações de geometria exata com 2 ou mais
pavimentos e projeções de andares coerentes (total a ±1 do `ed_num_pav`),
o andar de cima tem, na mediana, 72% da área do térreo, e em 3.195 delas,
menos de 70%. O mundo extrudava a planta do térreo em todos os pavimentos:
sobrado sem recuo, sem terraço, prédio de laje sem casa de máquinas. Numa
amostra de 400 delas, 98,5% da planta subia acima do térreo, enquanto as
projeções reais cobrem 62,5%.

**Correção** (`geojson_provider::plan_projections`, que generaliza o §51):
- cada projeção vai para UMA edificação do lote, a que contém o seu
  centroide; a exata tem precedência sobre a envoltória;
- uma edificação exata com projeções coerentes (mesma tolerância de ±2
  pavimentos) vira o TÉRREO (`building:levels = 1`, `roof:shape = flat`,
  `gdf:geometria = terreo`). As projeções dela são os andares de cima, a
  partir do 1º pavimento (`building:min_level ≥ 1`);
- cada projeção herda as tags traduzidas do prédio dono (uso, categoria,
  nome), menos altura e pavimentos;
- o estilo (material da fachada, janelas, acabamento) é sorteado com uma
  semente compartilhada (`pincelism:style_seed`, lida em `buildings.rs`).
  Sorteado pelo id de cada parte, o material mudava de um pavimento para o
  outro. As torres de um mesmo condomínio ficam com o mesmo estilo.

O teste `lot_envelope_is_replaced_by_complete_projections` cobre o prédio
exato com a projeção dele: térreo plano, projeção do 1º ao 3º pavimento e
mesma semente de estilo.

**Medição** (amostra de 400 prédios exatos com projeções coerentes):

| | v32 | v34 |
|---|---|---|
| planta que sobe acima do térreo (≥ 8 blocos) | 98,5% | 63,7% |
| planta coberta pelas projeções da camada 1 | 62,5% | 61,4% |

No total, 8.882 projeções de andares: 367 envoltórias substituídas e 6.677
edificações exatas reduzidas ao térreo.

## 54. O serviço do GDF devolve feições em dobro

Achado ao conferir o §53: um sobrado continuava inteiro ao lado do térreo
em que se transformara. A mesma edificação (`objectid 1154431`) estava
DUAS vezes no GeoJSON curado.

**Causa.** O próprio serviço devolve algumas feições em dobro: mesmo
`objectid`, mesma geometria e mesmos atributos, e a contagem
(`returnCountOnly`) as inclui. Refazendo a curadoria com paginação
ordenada, o resultado é o mesmo: 591 edificações, 219 lotes e 1.217 cercas
repetidos (2.027 cópias). Não falta nenhuma feição: as contagens do
servidor (26.564 edificações etc.) são as únicas mais as cópias. Antes,
cada cópia era um prédio desenhado duas vezes no mesmo lugar, o que não se
via. Com o §53, a cópia ficava inteira ao lado do térreo.

**Correção.** `scripts/fetch_gdf_layers.py` descarta a repetição de
`objectid` na curadoria. O provedor GeoJSON também ignora a feição repetida
(mesma camada e `objectid`) antes de planejar as projeções, como defesa
para arquivos curados antes da correção. Teste:
`repeated_service_features_are_emitted_once`.

## Validação dos §53–§54

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test`
(181 e 174). Geração v34 com a curadoria refeita (sem cópias). Cobertura do
solo igual ao v32 (IoU de copa 51,5%, solo 70,1%, cinza → pavimento
86,2%). Varredura de defeitos: `buraco` 126 por milhão, `tronco_em_piso`
81. `piso_flutuando` sobe de 125.863 para 203.108 colunas, mas é a laje dos
terraços: numa amostra de 1/37 das ocorrências, 98,3% (v32) e 98,9% (v34)
estão DENTRO de planta de edificação (laje sobre o vão do pavimento, com céu
em cima, que a regra da varredura não distingue de um piso suspenso). Fora
das plantas, a estimativa é a mesma nos dois (~2.180 colunas).

## 55. Coberturas, marquises, quadras e piscinas do cadastro

**Fontes.** `CADASTRO_TERRITORIAL` tem, além de Edificação e Pavimento,
camadas que o motor não usava. No Guará: 969 telheiros (coberturas sem
paredes: garagem, abrigo, área de serviço), 309 marquises de fachada, 293
campos e quadras e 922 piscinas. O OSM do Guará tem 37 coberturas, nenhuma
marquise, 89 quadras e 871 piscinas.

**Integração** (`scripts/fetch_gdf_layers.py`, `geojson_provider.rs`):
- telheiro e marquise → `building=roof`, a laje sobre pilares de
  `buildings::generate_roof_only_structure`, que passa a usar o tom de
  telhado observado na ortofoto (`observed_roof_block`) em vez de sempre
  `stone_brick_slab`;
- piscina → `leisure=swimming_pool`;
- campo/quadra → `leisure=pitch`. O código `cq_tipo` não tem domínio
  publicado no serviço; o esporte (`cq_sport`) foi inferido cruzando as
  quadras com as do OSM que têm `sport=*` sobre elas: 5 → futebol (16 de
  17), 7 → poliesportiva (basquete/multi, 20 de 26), 9 → tênis (4 de 4), 10
  → vôlei de areia (2 de 3). Os códigos 0, 2 e 12 (9 quadras) ficam sem
  esporte; a modalidade sai do tamanho (`sports::classify`).

Teste: `roofs_pools_and_pitches_from_cadastre`.

**Piscina de quintal não virava água.** Ao medir, só 14% da área das
piscinas virava água no mundo (v35, com as 871 do OSM). O preenchimento de
`leisure.rs` pulava colunas de `POLISHED_ANDESITE`, o chão urbano dos
quintais, exatamente onde a piscina fica (o azul da piscina não cai em
nenhuma classe da foto, e a heurística urbana pavimenta a célula). Agora a
piscina só cede ao leito de via (asfalto, basalto, faixa amarela) e à
planta de prédio.

**Medição** (amostras de 100–150 feições por camada, v35 → v36):

| | v35 | v36 |
|---|---|---|
| telheiros: laje a 4–7 blocos com vão livre embaixo | 2,2% | 77,7% |
| marquises: idem (parte encostada na parede do prédio) | 0,9% | 58,6% |
| piscinas: água na cota do chão | 14,3% | 66,0% |
| quadras: piso de quadra (`green_concrete`) | 3% | 24% (o resto é sobretudo campo de futebol, de grama) |

Do que falta nas piscinas, 55% é a BORDA, desenhada de propósito em pedra
(acabamento), e ~25% fica sob uma casa que se sobrepõe ao polígono, onde a
planta do prédio prevalece. O merge passa a substituir 487 feições a mais
(piscinas e quadras do OSM pelas do cadastro).

Validação: `cargo fmt --check`, `clippy -D warnings` nos dois modos,
`cargo test` (183 e 176). Cobertura do solo estável (IoU de copa 51,5%,
cinza → pavimento 86,7%, vegetação sob pavimento 11,6%). Varredura:
`buraco` 125 por milhão, `tronco_em_piso` 79; `piso_flutuando` 203.253 →
213.700, com 94,1% das ocorrências (amostra 1/37) em plantas de
edificação e 4,5% em telheiros/marquises (laje sobre pilares). Fora dos
dois, ~3.590 colunas na amostra refeita (eram ~2.180 no v32), conferidas
uma a uma por localização. 19 das 97 amostras estão a 1 bloco de um
telheiro (borda da laje por arredondamento). As novas longe deles são
coberturas sem paredes que JÁ existiam (`building=roof` do OSM, ex.: a
cobertura a 21 blocos sobre o jardim junto ao ParkShopping): com o tom
observado, a laje deixou de ser `stone_brick_slab` e passou a
`white_concrete`/cinza, que estão na lista de pisos da varredura. Nenhuma
é piso de via suspenso.
Nos Street View de comércio (Polo de Moda, SIA, QE 20), nenhuma regressão.

**Google Earth / Maps, de novo.** Numa aba nova, a captura de tela voltou a
travar no WebGL do mapa (renderizador sem resposta em 30 s). A rodada seguiu
com a ortofoto e as camadas do GDF. (Solução encontrada depois: o modo leve do Google Maps, `?force=lite`,
usa mosaico 2D sem WebGL, e a captura funciona.)

# Parte XII — Pisos em manchas e vias de terra observadas

## 56. Pátio industrial salpicado bloco a bloco

**Sintoma.** Vista de cima, os pátios do SIA aparecem salpicados de
concreto, brita e pedregulho em blocos alternados, onde a ortofoto mostra
superfícies contínuas com manchas grandes. O mesmo vale para a serapilheira
(`podzol`) em pontos soltos sobre a grama. Índice de salpicado (fração de
pares de colunas vizinhas com material diferente, só entre blocos da
mistura daquele uso, em 25 polígonos de cada uso do OSM): industrial 41,1%,
grama 19,2%, comercial 4,5%.

**Causa.** `landuse.rs` sorteava o material de cada coluna de forma
independente (industrial 60/30/10, comercial 70/30, educação 45/25/30,
serapilheira 15%).

**Correção.** `patch_roll`: o mesmo sorteio uniforme (proporções iguais em
média), mas um valor por célula de `PATCH_CELL` (7) blocos, com as bordas
deformadas por um ruído suave (`PATCH_WARP`, 4 blocos) para não ficarem
quadradas. Teste `patches_keep_proportions_and_are_coherent`: proporções a
±3 pontos e < 20% de vizinhos diferentes.

**Medição** (v36 → v37): industrial 41,1% → 7,0%; grama 19,2% → 3,5%;
comercial 4,5% → 1,2%.

## 57. Via de terra desenhada como asfalto

**Sintoma.** Ruas das chácaras do Park Way, acessos em lote vago, trilhas
de borda de campo e pátios de chão batido apareciam como asfalto preto.

**Tentativa anterior rejeitada (§XI).** Só a foto não serve: asfalto claro
ou empoeirado também sai como "solo" na faixa de uma via (uma rotatória de
asfalto bege dava 68%).

**Critério.** O arruamento do GDF é o inventário das vias oficiais, as
pavimentadas e as de leito natural. No merge, a via do OSM que corre junto
de um eixo dele é fundida a ele e sobrevive com `source=GDF_GeoJSON`. Via
local (`residential`, `service`, `unclassified`, `living_street`) **sem**
`surface` declarado e **sem** essa fonte, cuja faixa observada (±6 blocos,
`CoverageGrid::band_fractions`) tem:
- piso visível (solo + pavimento) ≥ 20%,
- solo ≥ 85% do piso visível e
- pavimento < 8%,

é desenhada como terra batida (`DIRT_PATH`, sem faixas, borda nem vaga),
como `surface=unpaved`. O piso VISÍVEL (e não a faixa inteira) é o que
importa: sob a copa e no gramado da margem a foto não mostra a via. A
primeira versão, com solo ≥ 35% da faixa inteira, deixava de fora a rua de
terra arborizada da Quadra 1 do Park Way (32% de solo, 1% de pavimento, o
resto copa).

**Validação visual** (fora do motor, mesma regra, vias sem eixo do GDF em
≥ 80% do traçado): das 86 vias pelo critério antigo, 12 sorteadas eram
todas de terra na foto. O critério do piso visível acrescenta 35 vias; de
12 sorteadas, 9 são claramente de terra e 3 ambíguas (uma rua clara num
bairro denso, a via em volta de um campo e o pátio de uma garagem de
ônibus). Teste: `band_fractions_along_a_line`.

**Medição** (superfície no eixo, amostrada a cada 3 blocos):

| | v36 | v37 (solo ≥ 35%) | v38 (piso visível) |
|---|---|---|---|
| 120 vias candidatas: terra | 6% | 70% | 87% |
| 80 vias de controle (com eixo do GDF): terra | 4% | 7% | ~4% |
| solo exposto da foto → terra (cobertura geral) | 70,1% | 72,3% | 72,6% |

As vias do controle que viraram terra no v37 (5) eram, na foto, de terra
(acesso de serviço em chão batido, pátio de transportadora, ligação curta
entre lotes, via particular de terra junto a um campo). Entraram no
controle só porque o critério da análise exigia 80% do traçado longe de um
eixo do GDF.

**Resíduo: conflito entre cadastro e imagem.** A diagonal da Quadra 1 do
Park Way (ponto 5 da vista de cima; OSM way 319313052, ~1,2 km) continua
asfalto. A primeira explicação (traçado do OSM deslocado) estava errada:
um diagnóstico no motor mostrou que a via do OSM nem chega ao gerador. No
merge, ela é fundida aos eixos do arruamento do GDF que correm por ela, e
o eixo do GDF diz **"Pavimentado, Logradouro"**. A ortofoto de 2021 e o
satélite do Google Maps (2026, conferido no modo leve, `force=lite`)
mostram terra vermelha. A imagem não pode vencer um eixo oficial
"Pavimentado": é exatamente o caso do asfalto empoeirado, que a foto
também classifica como solo. Fica o cadastro.

## Validação da Parte XII

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test`
(185 e 178). Gerações v37 e v38. Cobertura do solo: IoU de copa 51,5%,
cinza → pavimento 86,7%, vegetação sob pavimento 11,4%. Varredura: `buraco`
126 por milhão, `tronco_em_piso` 79, `piso_flutuando` 213.542 (igual ao v36).

## 58. Frente dos lotes: rua de muros e portões × corredor de paredes (investigado)

**Fonte nova.** Com o Google Maps em modo leve e o Street View pelo
navegador (que agora respondem), foi visto um ponto novo: SRIA II QE 28
Conjunto E (−15,83698, −47,98394; foto de 04/2019).

**Diferença.** Na rua real, cada lote tem na frente um muro ou portão de
~2–2,5 m (portões metálicos basculantes), e as casas térreas ficam logo
atrás, com o telhado aparecendo por cima. No mundo, a rua é um corredor de
paredes de casa com janelas encostadas na calçada.

**O que os dados dizem.** As plantas das edificações do GDF vêm da
restituição fotogramétrica (projeção da cobertura). Numa amostra de 1.498
edificações exatas com o lote do mesmo CIU, 92% saem do lote, com mediana
de 15,8% da planta fora, numa faixa de ~1,3 m (p75: 2,0 m). A parte fora
fica sobretudo do lado da rua (octantes NE e SO, as frentes de um traçado
diagonal NO–SE; 335 e 216 de 1.391), não numa direção única. Não é,
portanto, deslocamento entre camadas: é a ocupação da frente (garagem
coberta, acréscimos sobre o recuo e a área pública), que o próprio GDF
registra na camada "Ocupações Identificadas". As plantas estão certas; o
que falta é o MODELO da frente. Na realidade, essa faixa é garagem coberta
atrás de um portão; no mundo, ela vira cômodo fechado com parede e janela
na calçada.

**Não implementado.** Nenhuma fonte diz onde fica a garagem de cada lote.
Fica como próximo candidato: frente de lote com portão + cobertura,
possivelmente usando a camada de ocupações e a linha do lote voltada para
a rua.

## 59. Frente dos lotes: garagem coberta atrás da grade

Implementação do modelo proposto no §58 (`geojson_provider::plan_front_splits`).

**Modelo.** A frente é modelada só para casas e sobrados de geometria exata
(`ed_num_pav` 1–2), com um único lote no CIU, polígono simples e faixa fora
do lote entre 5% e 45% da planta. Nesses casos:

- o prédio fica com a parte dentro do lote;
- cada pedaço da faixa com pelo menos 4 m² vira cobertura sobre pilares
  (`building=roof`, `gdf:geometria=frente`, com a semente de estilo da casa,
  para a telha combinar);
- as arestas da faixa a mais de 0,5 m da linha do lote viram grade
  (`barrier=fence`, `fence_type=railing`, `gdf:geometria=portao`): mureta de
  pedra lisa, barras de ferro e mourão a cada 5 blocos.

**A frente é área pública.** Na primeira versão, toda a parte fora do lote
virava frente. A sobreposição com o mapa mostrou grades correndo no meio da
quadra, ao longo das divisas laterais e dos fundos. Entre os 11.472 pedaços
de faixa do Guará:

| Parte do pedaço em lote alheio | Pedaços |
|---|---|
| até 5% | 2.873 |
| de 5% a 50% | 4.625 |
| de 50% a 95% | 1.244 |
| mais de 95% | 2.730 |

O lote alheio é quase sempre residencial (3.914 dos 3.974 pedaços com mais
de 50% em lote alheio caem em lote de menos de 1.000 m²). Não é a calçada
nem a via. É desalinhamento entre as camadas edificação × lote, ou casa
construída sobre dois lotes. Agora:

- a frente é a faixa menos todos os lotes de outro CIU (índice em grade dos
  lotes, célula de 0,0005°), e o que cai em lote alheio continua no prédio;
- uma aresta só vira grade se também estiver a mais de 0,5 m de lote alheio.

**Espigões no anel do núcleo.** Mesmo com a frente certa, 54% das colunas
de portão do recorte da QE 28 caíam sobre parede de casa. O caso da casa
00152I2B0472:

- a diferença booleana do `geo` deixou no núcleo um espigão de área zero,
  `(0,0) → (−3,4; 9,4) → (0,0)`, exatamente na antiga linha da frente;
- o rasterizador desenha parede ao longo do espigão, e a casa ganhava de
  novo a fachada (com janelas, no estilo da casa) rente ao asfalto, com a
  cobertura entre as duas paredes;
- a fachada-fantasma ocupava justamente as colunas do portão.

Não era o prédio duplicado do OSM: a conflação o substitui (cobertura de
0,89). `clean_ring` agora tira dos anéis do núcleo e das coberturas os
vértices repetidos (< 1 cm) e os espigões (ida e volta com altura < 2 cm).

**Muros do cadastro em quintal pavimentado** (`barriers.rs`). O andesito
polido barrava toda barreira, por ser calçada de via. Mas é também o piso
do quintal (chão urbano, piso de lote), onde ficam os muros e portões.
Agora ele só barra quando a superfície foi escrita por uma via
(`WorldEditor::is_road_written_surface`). O portão da frente fica sobre a
calçada de 2 blocos da via (escala de roleplay), e só o leito o barra
(asfalto, basalto, faixa amarela, água).

**Medidas.** Colunas de portão no recorte da QE 28
(−15,8395, −47,9865, −15,8345, −47,9815), contadas pelo próprio motor com
diagnóstico temporário; fora do mundo gerado não conta:

| Versão | Colunas | Com grade |
|---|---|---|
| Faixa inteira como frente¹ | 10.783 | 41% |
| Só área pública | 5.965 | 46% |
| + `clean_ring` | 5.479 | 71% |

¹ Contagem bruta: com repetições e com as 2.014 colunas barradas pelo leito
da via. As outras linhas contam colunas distintas.

Do que ainda falha (1.572 colunas), o maior bloco (578) é muro do cadastro
já na linha da frente. Aí o muro real prevalece, como deve.

No Guará inteiro (v41): 8.107 casas com frente, 8.379 coberturas e 12.656
trechos de grade. No v40, sem o filtro de área pública e sem `clean_ring`,
eram 10.138 casas, 11.457 coberturas e 15.482 trechos.

## Validação do §59

- **Gates.** `cargo fmt --check`; `clippy -D warnings` nos dois modos;
  `cargo test` com 188 e 181 testes, mais 1 ignorado. Testes novos: casa que
  passa da frente e da divisa lateral; espigão real da casa 0472.
- **Muros e cercas do cadastro** (`walls_check`, 300 traçados): 86,4% (v40)
  → 86,6% (v41). Sobre andesito: 57,7% → 64,7%.
- **Cobertura do solo:** igual ao v38 (IoU de copa 51,5%, cinza → pavimento
  86,7%).
- **Varredura de defeitos:** `buraco` 1.554, `tronco_em_piso` 79.
- **`piso_flutuando`:** 213.542 (v38) → 243.768 (v39) → 234.695 (v41). Na
  amostra (1 a cada 37), o aumento sobre o v36/v38 é de +568 pontos; +480
  deles (85%) ficam dentro de edificação e fora de qualquer lote, isto é, nas
  faixas da frente. É a laje da cobertura sobre pilares, que o detector
  conta como piso suspenso por construção (céu aberto em cima, ar até o
  chão), e não defeito.
- **Vista de rua** (p10, QE 28, rumo 340): a fachada com janelas rente à
  calçada dá lugar à grade baixa, com a cobertura de telha logo atrás e a
  fachada recuada.

# Parte XIII — Mata de galeria e árvores de praça

## 60. Mata de galeria: espécie da mata, não do Cerrado

**Diferença.** No satélite do Google, o Parque Ecológico do Guará
(−15,8330, −47,9640) é dossel fechado e contínuo, de copas largas e
arredondadas (10–20 m) em vários tons de verde: mata de galeria do Córrego
Guará. No mundo, o topo era 41% folha de acácia (copa achatada de savana),
42% carvalho e 6% carvalho escuro, e de cima era um tapete verde-oliva.

**Causa.** Sob copa observada (`FOREST`), a floresta ambiente
(`tree::generate_chunk`) sorteava a espécie em `native_species`, a mistura
do Cerrado (pequi, baru, sucupira, acácia), pela "umidade" de um ruído
(`NOISE_TERRAIN`), e não pelo córrego. O bioma real
(`vegetation_provider`: MapBiomas, IBGE, SICAR) só existe com os arquivos
na linha de comando, que a geração do Guará não tem.

**Mata de galeria pelos dados que temos** (`land_cover::GalleryForest`):

- semente: células de copa observada a até ~15 m (20 blocos) do eixo de um
  córrego do OSM (`waterway=stream|river`; no Guará, Guará, Vereda Grande,
  Vicente Pires e Arniqueiras);
- expansão só pela copa contínua (8-vizinhança, saltando clareira ou sombra
  de uma célula), até ~100 m (133 blocos) do eixo, medidos pela copa;
- o limite segue a descrição da fitofisionomia (Ribeiro & Walter, Embrapa
  Cerrados): faixa florestal que acompanha córregos de pequeno porte, com
  transição brusca para a vegetação aberta, raramente acima de ~100 m por
  margem. A expansão pára onde a copa pára.

No protótipo sobre a ortofoto, a zona segue as matas do Guará, Vicente
Pires e Arniqueiras. O ponto do satélite fica a 0–9 m da semente.

**Espécies** (`tree::gallery_species`): copaíba 35%, jatobá 30%, gameleira
10% e carvalho escuro/claro 25% (as demais folhosas do dossel, sem modelo
próprio). Copaíba, jatobá-da-mata e gameleiras estão entre as espécies
características das matas de galeria do DF. O buriti fica de fora: é da
vereda, e nada localiza vereda dentro da galeria.

**Tronco furando a copa** (`Tree::create_of_type_with_height`). A copaíba
e o jatobá têm tronco de 10 (×1,15, ±2) e copa até 10. Uma altura medida
(`height`) pode dar ainda mais. O tronco e os galhos furavam o topo e, de
cima, a mata nova saía salpicada de madeira (8,7% do topo, contra 4,9% no
v41). Agora a copa sobe junto com o tronco (`crown_lift`), e galho e
graveto ficam abaixo do topo dela. Madeira no topo: 8,7% → 4,6% (o resto é
ponta de galho na borda da copa).

**Recorte do Córrego Guará** (raio de 60 blocos em −15,8330, −47,9640),
blocos no topo:

| | v41 | Galeria + copa erguida |
|---|---|---|
| Folha de acácia | 41,1% | 0% |
| Folha de carvalho | 42,2% | 40,5% |
| Folha de carvalho escuro | 5,7% | 28,9% |
| Folha de selva (gameleira) | 0% | 16,9% |
| Folha (total) | 89,0% | 86,3% |
| Madeira (tronco e galho) | 4,9% | 4,6% |

**Mundo inteiro (v42).** 16 trechos de córrego; mata de galeria em 5,52%
da área. Na galeria do Vicente Pires (−15,8053, −47,9811), a folha de
acácia no topo cai de 43,0% para 0%. No Arniqueiras, de 14,7% para 0%.

**Correção da medição de cobertura** (`audit/world_classes.py`). O
script acha o chão pelo par "terracota vermelha + terra grossa" da
Scanline. As raízes das árvores velhas (tronco acima de 10 blocos: raio 2,
até 2 blocos abaixo do chão) trocam essa terra por tronco ou basalto, e a
coluna caía na classe "outro", fora da conta. As espécies da galeria são
altas, então o v42 parecia perder copa (IoU 51,5% → 50,4%; na galeria,
pixels válidos −50 mil). Com o marcador aceitando tronco e basalto:

| | v41 | v42 |
|---|---|---|
| Copa: recall / precisão / IoU | 74,3 / 67,3 / 54,6% | 74,3 / 67,3 / 54,6% |
| Na zona de galeria (IoU) | 76,9% | 76,8% |
| Fora dela (IoU) | 43,0% | 43,2% |

A cobertura de copa não muda; muda a espécie. Os números de cobertura
anteriores (51,5%) subestimavam a copa porque descartavam essas colunas;
de agora em diante vale a medida corrigida.

Varredura de defeitos do v42: `buraco` 1.502, `tronco_em_piso` 79,
`piso_flutuando` 234.863 (v41: 234.695).

## 61. Praça careca: árvore no chão de terra, não só em canteiro

**Diferença.** Praça da Bandeira (Guará I, SRIA I QI 7). Na ortofoto e no
satélite, quase toda a praça está sob copas largas e escuras, com areais
(vôlei e parquinho) entre elas. No Street View (06/2024), as árvores de
sombra têm copa de 10–15 m e tronco limpo alto, plantadas em terra batida
com folhiço e manchas de grama; só os caminhos são de concreto. No mundo,
a praça era piso cinza com um quadrado de grama e duas árvores pequenas:
7% de folha no topo.

**Causa.** O GDF desenha a praça inteira como um polígono da camada
Calçadas (objectid 65413, "placa de concreto", 5.748 m²), com furo só nos
areais e em alguns canteiros. A copa observada fica sobre o piso, e a
floresta ambiente só planta tronco em chão natural.

**Regra** (`tree::tree_pit_ok`): sob copa observada profunda
(`CANOPY_TRUNK_MIN_DEPTH`), o tronco pode sair de piso de pedestre (placa
de concreto, andesito, pedra lisa). Condições:

- afastamento de prédio (`BUILDING_CLEARANCE`);
- nenhum leito de via ou de estacionamento (concreto preto, cinza, amarelo
  ou branco) a até 2 blocos;
- o chão em volta do tronco (raio de Manhattan 2) vira terra grossa com
  folhiço (podzol). Só o piso de pedestre é trocado; caminhos fora desse
  raio continuam de concreto;
- a espécie é a da arborização urbana (`urban_species`), e não a mistura do
  Cerrado: árvore em cova é plantio, mesmo em praça mapeada como parque. A
  mistura urbana inclui angico e sucupira, que no motor têm folha de
  acácia, então o topo da praça continua com ~12% dessa folha (14,5% com a
  mistura do Cerrado). As espécies plantadas na praça não estão em fonte
  nenhuma que tenhamos; o Street View só mostra copas largas de sombra.

As calçadas do GDF entram como `highway=footway` + `area=yes`, então o
critério de §59 (superfície escrita por via) não as separa do quintal. O
critério aqui é o bloco e a distância do leito.

**Recorte da praça** (raio de 28 blocos), folhas no topo: 8% (v42) → 29%
(v43). A ortofoto mostra ~60%. O espaçamento mínimo entre troncos e a profundidade
de copa exigida limitam o resto, e não os afrouxei sem medir a cidade toda.

**Mundo inteiro (v43)**, cobertura de copa com a medida corrigida do §60:

| | v42 | v43 |
|---|---|---|
| Recall | 74,3% | 75,3% |
| Precisão | 67,3% | 67,3% |
| IoU | 54,6% | 55,2% |
| Vegetação sob pavimento | 10,9% | 10,6% |

A copa cresce onde a foto tem copa, sem perder precisão.
Varredura de defeitos do v43: `buraco` 1.500, `tronco_em_piso` 78,
`piso_flutuando` 234.866.

## Validação da Parte XIII

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test`
(189 e 182, mais 1 ignorado; teste novo
`gallery_forest_follows_canopy_from_the_stream`). Gerações v42 (galeria e
copa erguida) e v43 (+ covas de praça). A troca para a espécie urbana nas
covas foi conferida só no recorte da praça, porque não muda cobertura nem
defeitos.

## 62. Largura do leito medida entre as calçadas do cadastro

**Diferença.** Street View da SRIA II QE 17, Conjunto G (−15,83357,
−47,97688): rua de conjunto asfaltada, com portões de grade e telhado de
garagem logo atrás (o modelo do §59 visto em outro bairro), e calçada
estreita entre o meio-fio e o portão. No mundo (v43), um lado tinha 5 blocos
de calçada (2 da camada Calçadas + 3 gerados pela via), e no outro o passeio
gerado pela via caía atrás do portão.

**Hipótese rejeitada: passeio fora dos lotes.** Tentei impedir que a calçada
gerada pela via (zona 3) entrasse em lote do GDF. No recorte da QE 17 ela
barraria 1,8% das pinceladas da zona 3. Mas quase todas caíam num único lote
grande, uma área verde pública atravessada por um caminho, visível na
ortofoto. Os lotes do GDF incluem praças e áreas públicas, então "lote =
terreno privado" é falso. Revertido.

**Causa real: a largura.** O eixo do GDF (`nrfaixas = 2`, 216 dos 327 km do
Guará) vira `lanes=2`, e a largura saía de `lanes_to_half_width`, a fórmula
das pontes, com acostamento: 13 blocos (~9,8 m) de asfalto. O número de
faixas não diz a largura. Medido entre as calçadas do próprio cadastro, o
leito das ruas de 2 faixas tem mediana de 7,3 m, p25 de 7,0 m e p75 de
11,1 m; a QE 17 tem ~9 m, com estacionamento junto à guia (confirmado na
ortofoto, ~12 blocos).

**Correção.**

- `geojson_provider::measured_road_widths`: em cada eixo de arruamento (fora
  pista dupla), pontos a cada 10 m, raios perpendiculares de até 15 m até a
  borda da calçada (`calcada = Sim`) de cada lado. A largura é a mediana das
  amostras com calçada dos dois lados e vão entre 3 e 20 m (pelo menos 2
  amostras) e vai para `width` (e `gdf:largura_entre_calcadas`). Medido em
  1.750 eixos.
- `highways.rs`, `width` em metros: a pista tem `2r + 1` blocos ≈ `w` × 1,33
  (`r = round((w × 1,33 − 1) / 2)`). Antes, `round(w × 1,33 / 2)` dava um
  bloco a mais.
- Sem largura medida, rua urbana com meio-fio (via do Guará, local,
  comercial, coletora, superquadra) usa só as faixas de 3,5 m
  (`urban_lanes_to_half_width`: 1 faixa → 5 blocos, 2 → 9, 3 → 13, 4 → 19).
  Rodovia e ponte continuam com acostamento.

**Medida** (`road_width_check.py`: 200 pontos de eixo sorteados, asfalto no
mundo pela perpendicular × vão entre as calçadas do GDF):

| Ruas de 2 faixas (n = 186) | v43 | v44 |
|---|---|---|
| Asfalto no mundo (mediana) | 9,0 m | 6,8 m |
| Erro (mediana) | +0,3 m | −0,6 m |
| Erro absoluto (mediana) | 2,3 m | 0,9 m |

O vão do GDF tem mediana de 7,3 m. O viés de −0,6 m vem da pista de largura
ímpar (7,3 m = 9,7 blocos → 9). As ruas de 1 faixa da amostra (n = 9) são
quase todas de leito natural ou paralelepípedo: o asfalto zero delas é o
correto.

**Efeito colateral nos muros e a correção** (`barriers.rs`). Com o leito
na largura medida, o pincel da via (meio-fio + 2 de passeio) passou a
cobrir a faixa da calçada do cadastro até a linha do lote. Pela regra do
§59, andesito escrito por via barra a barreira. No v44, os muros do
cadastro com barreira caíram de 86,6% para 85,6% no total, e sobre andesito
de 64,7% para 28,7%. A barreira do cadastro do GDF (`source=GDF_GeoJSON`:
muro e cerca de `cercas_muros`, portão da frente) é documento e agora só é
barrada pelo leito da via (asfalto, basalto, faixas branca e amarela,
ciclovia) ou pela água. As do OSM continuam com a regra anterior.

**Mundo inteiro (v44, só a largura):** IoU de copa 55,2% (igual);
vegetação sob pavimento 10,6% → 10,1%; cinza → pavimento 86,6% → 86,3%;
`buraco` 1.500 → 1.486, `tronco_em_piso` 78 → 77, `piso_flutuando`
234.866 → 234.326.

**v45 (largura + muros do cadastro):** muros e cercas do cadastro com
barreira 85,6% (v44) → 89,5% (v41: 86,6%), sobre andesito 28,7% → 88,9%.
Os 131 trechos sobre asfalto continuam barrados (8,4%). Defeitos: `buraco`
1.480, `tronco_em_piso` 77, `piso_flutuando` 234.378.

## Validação do §62

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test`
(191 e 184, mais 1 ignorado; testes novos
`road_width_is_measured_between_sidewalks` e
`urban_street_width_is_only_the_lanes`). Gerações v44 e v45.

## 63. Eixo recentrado entre as calçadas

**Diferença.** Com a largura medida (§62), a QE 17 ainda tinha a pista 2
blocos para um lado. A calçada do cadastro, desenhada depois, caía sobre o
asfalto, e a guia e o passeio da via ficavam atrás dos portões. Havia uma
única via ali (OSM e eixo do GDF conflatados). Era o eixo do GDF fora do
meio do vão entre as calçadas do próprio cadastro.

**Medida.** Os mesmos raios de `measured_road_widths` dão o desvio do eixo
em relação ao meio do vão. Nos 1.750 eixos medidos: mediana de 0,11 m, p75
de 0,61 m, p90 de 2,29 m; 14,5% dos eixos estão a 1,5 m ou mais (2 blocos).

**Correção.** Quando o desvio mediano do eixo fica entre 0,5 e 3 m
(`ROAD_RECENTER_RANGE_M`; acima disso a medida não é confiável), o eixo
inteiro é deslocado para o meio do vão, vértice a vértice, pela média das
normais dos segmentos vizinhos.

**Resultado (v46).** 369 eixos recentrados. Pelo `road_width_check.py`
(ruas de 2 faixas, n = 186), a distância entre o meio do asfalto e o meio
do vão cai de mediana 0,50 m e p90 2,40 m para mediana 0,45 m e p90
2,17 m. Muros do cadastro com barreira: 89,5% → 90,5%. Defeitos: `buraco`
1.488, `tronco_em_piso` 75, `piso_flutuando` 234.356.

**Limite.** A própria QE 17 não muda. O eixo 78184 tem 7,0 m de vão no meio
e 12 m nas pontas, com o alargamento alternando de lado (desvio −2,4 m numa
ponta, +2,4 m na outra): são bolsões junto à guia. A mediana do eixo dá
desvio quase zero. Via de largura variável pediria largura e desvio por
trecho, e o pincel da via (`highways.rs`) só desenha largura constante.

## Validação do §63

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test`
(191 e 184, mais 1 ignorado; `road_width_is_measured_between_sidewalks`
agora cobre o recentramento). Geração v46.

## 64. Via de largura variável

**Diferença.** O limite do §63: a rua de conjunto do Guará não tem largura
única. O eixo 78184 (SRIA II QE 17) tem 3,4 m até a calçada dos dois lados
no meio e 8,2–8,5 m de um lado nas pontas, um lado de cada vez (bolsões de
estacionamento junto à guia). Com largura e eixo únicos, a pista ficava
estreita no bolsão (sobrava calçada da via atrás do portão) e o asfalto não
seguia o desenho do cadastro.

**Modelo.** Largura única continua sendo o caso comum, e o motor agora
também aceita variação ao longo da via e entre os lados:

- `geojson_provider::road_profile`: as amostras de `measured_road_widths`
  (a cada 10 m) viram um perfil `(t, esquerda, direita)`, com `t` = fração
  do comprimento do eixo e a distância (m) do eixo à borda da calçada de
  cada lado, já descontado o recentramento do §63. A mediana de 3 amostras
  vizinhas tira o dente da boca de uma transversal. Só entra quando um dos
  lados varia 1 m ou mais (`ROAD_PROFILE_MIN_VARIATION_M`); sem isso, vale
  a largura única. Tag `pincelism:perfil_leito` (`t,esq,dir;…`), só em eixo
  de uma linha.
- `highways.rs` (`RoadProfile`, `side_half_blocks`): em cada ponto do eixo,
  a meia-largura de cada lado é interpolada linearmente no perfil, e as duas
  metades somam `w × 1,33` blocos, como a largura única. O pincel vai de
  `−(esquerda + faixa)` a `+(direita + faixa)`. Asfalto, vaga, guia, passeio,
  faixa de grama, borda pintada, poste e árvore de calçada usam a
  meia-largura do lado em que estão. A pintura central fica no eixo: o
  bolsão alarga um lado, as faixas de rolamento não mudam. O `norm` do
  pincel aponta para a direita do sentido da via (x leste, z sul), então
  `w > 0` é o lado direito do perfil.
- Via com canteiro central (`physical_median_radius > 0`) e rotatória ficam
  sem perfil.

No Guará, 501 dos 1.750 eixos medidos ganharam perfil.

**Medida** (`road_bay_check.py`: pontos em que o vão local difere da
mediana do próprio eixo em 1,5 m ou mais, ruas de 2 faixas, n = 138):

| | v46 (largura única) | v47 (perfil) |
|---|---|---|
| Asfalto no mundo (mediana) | 7,5 m | 10,5 m |
| Erro absoluto da largura (mediana) | 4,3 m | 1,7 m |
| Descentramento (mediana / p90) | 1,40 / 3,20 m | 0,74 / 2,64 m |

O vão do GDF nesses pontos tem mediana de 9,9 m. Na amostra geral
(`road_width_check.py`, n = 186) o erro mediano não muda (0,9 m), e o
descentramento vai de 0,45 / 2,17 m para 0,40 / 1,87 m (mediana / p90).
Muros do cadastro com barreira: 90,5% → 91,3%. Defeitos: `buraco` 1.490,
`tronco_em_piso` 77, `piso_flutuando` 234.569.

## Validação do §64

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test`
(193 e 186, mais 1 ignorado; testes novos `road_profile_interpolates_each_side`
e `road_profile_only_when_the_width_varies`). Geração v47.

# Parte XIV — Condomínios

## 65. Condomínios do Guará: tipologia no cadastro e registro curado (Dolce Vitta)

**Tipologia nos dados.** Cada lote do GDF traz o código de uso da LUOS do DF
(`pn_uso`) e a altura máxima (`pn_alt_max`); o motor não usa nenhum dos
dois. Os condomínios aparecem em dois grupos:

- **RE 3, habitação multifamiliar em apartamentos:** 334 lotes, área
  mediana de 898 m². Dentro deles há 280 edificações, 399 projeções de
  andares, 69 piscinas, 47 quadras e 160 muros. Pela altura máxima, 239 lotes
  têm 15,5 m (os blocos de 4–5 pavimentos do Guará I, QI/QE "Bloco A–T") e
  82 têm 43,5 m (as torres do Guará II).
- **RE 2, habitação multifamiliar em casas (condomínio horizontal):** 36
  lotes de ~2 ha no Setor de Mansões Park Way (Vivendas Rio D'Ouro, Casa
  Bela, Pitangueiras, Nossa Senhora de Fátima), com 256 casas, 923 trechos
  de muro e cerca e 114 piscinas.
- Há condomínios em lote de uso misto: o Dolce Vitta é CSIIR 2 NO
  (comércio, serviço, institucional e industrial, com residência).

Comparando os prédios do OSM com 5 pavimentos ou mais com a altura no
mundo, as alturas seguem o cadastro. Nos que pareciam faltar, o centro do
contorno caía no pátio ou no embasamento.

**Dolce Vitta** (Guará II, Av. Contorno, AE 2, Lotes A/B; CIU 136III5C0110).

- Cadastro: envoltória aproximada (`ed_geom_apr = 1`) de 24 pavimentos e
  15.458 m²; 14 projeções (fonte 9, 2023): 4 torres de 19–20 pavimentos
  acima do térreo, cobertura de 1 pavimento em 3 delas, casas de máquinas,
  uma faixa de 19 × 81 m ao longo da avenida (projeção 175306) e dois
  volumes de 14 × 8 m; o telheiro 43040 (8 × 10 m) na borda norte, junto à
  grade 1000764.
- Google Street View, Av. Contorno (06/2026): 4 torres de ~20 pavimentos,
  fachada bege com faixas verticais em terracota e varandas de vidro; a
  faixa da avenida é uma fileira de lojas com vitrine; na entrada norte, um
  pórtico de concreto de ~7 m sobre os portões de grade, com guarita;
  rampa de bloquete e canteiros. Não há embasamento de 2 pavimentos visível
  (o OSM descreve um, `building:part` de 2 pavimentos sobre o lote todo).
- Satélite do Google (Airbus/Maxar): 4 lâminas de cobertura branca, lazer no
  centro (piscina, quadras) e estacionamento descoberto.
- Anúncio (QuintoAndar): 4 torres, 568 apartamentos, 10 lojas voltadas para
  a rua, lazer completo.

No mundo (v47): torres cinza-azuladas de fachada uniforme; a faixa de lojas
era um prédio residencial de 2 pavimentos com telhado de telha; nenhum
pórtico (o telheiro saía como cobertura leve de garagem).

**Registro curado** (`data/condominios_guara.json`,
`providers::condominios`). Cada condomínio tem nome, endereço, CIU do lote
e fontes com data. As observações ficam ligadas às feições do cadastro pelo
CIU e pelo `objectid`, e o provedor GeoJSON aplica as tags sobre as da
tradução do GDF:

- torres (projeções do CIU com `min_pavimentos` ou mais): `building:colour`
  e `pincelism:cor_faixas`; as demais partes do lote recebem só a cor;
- lojas (`objectid` da projeção): `building=retail` e `roof:shape=flat`,
  com vitrine entre pilares e testeira de letreiro no térreo (fachada de
  loja de rua de `buildings.rs`);
- portaria (`objectid` do telheiro): `pincelism:portico` e a altura;
- `pincelism:condominio` com o nome, para proveniência.

**Motor** (`buildings.rs`):

- `pincelism:cor_faixas`: faixa vertical do térreo ao topo na coluna 4 de
  cada ciclo de 6 ao longo da parede (as janelas ocupam as colunas 0–2),
  por cima de janela e laje (`FACADE_BAND_PERIOD`, `FACADE_BAND_PHASE`);
- pórtico: pilares e laje de concreto cinza maciço, laje de 2 blocos, em vez
  de pilarete de muro e laje fina.

**Cor declarada não determinística** (`block_definitions.rs`). A cor
(`building:colour`, cor de telhado, registro) virava um bloco sorteado entre
as opções da entrada mais próxima de `DEFINED_COLORS` com `rand::rng()`,
que é não determinístico. No Dolce Vitta, uma torre bege saiu em terracota
branca e as faixas de terracota em concreto vermelho vivo; e cada geração
mudava. Agora vale o bloco principal da entrada: bege (#dccab2) → arenito
liso, terracota (#8c4b3b) → terracota vermelha. Da mesma forma, a parede
da categoria `Default` e a de castelo usam o gerador do prédio (semente
determinística), não `rand::rng()`. Duas gerações do recorte do Dolce Vitta
(raio de 120 blocos) saem idênticas: 0 blocos diferentes em 15,2 milhões.

**Não modelado:** a guarita sob o pórtico, as varandas de vidro
empilhadas, o paisagismo da frente (cerca viva, balizadores) e o lazer
detalhado do anúncio (pista de skate, churrasqueiras, parquinho). O
embasamento do OSM fica de fora: o Street View não o mostra.

**Mundo inteiro (v48).** Defeitos: `buraco` 1.497, `tronco_em_piso` 77,
`piso_flutuando` 234.569 → 231.920. A queda vem da cor declarada, que não
sorteia mais concreto branco: esse bloco conta como piso no detector.

## Validação do §65

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test`
(196 e 189, mais 1 ignorado; testes novos `embedded_registry_parses`,
`towers_shops_and_portico_get_their_tags` e
`declared_colours_map_to_one_block`). Recorte do Dolce Vitta gerado duas
vezes, idêntico. Geração v48; render no ponto do Street View (Av. Contorno,
rumo 240).

## 66. Dolce Vitta: o que faltava (varandas, guarita, cerca viva, praça)

**Distância das lojas à avenida (sem erro).** No render, as lojas pareciam
mais perto da pista do que no Street View. Medido no cadastro, na linha do
ponto do Street View: borda do lote em x = 31,6 m, calçada em 44,8–46,9 m
e eixo da pista em 52,3 m. A faixa de lojas (projeção 175306) é uma lâmina
de ~5 m ao longo da borda do lote, em diagonal; o retângulo de 19 × 81 m é
só a caixa envolvente. No mundo, as lojas estão a 24 m da câmera na direção
240, com o estacionamento (5074) e a calçada entre elas e a pista, como no
Street View. A impressão vinha da perspectiva do render.

**Varandas empilhadas** (`buildings::generate_tower_balconies`,
`pincelism:varandas`). As sacadas sorteadas de
`generate_residential_window_decorations` são de prédio baixo (8% das
janelas, guarda-corpo de alçapão, mobília) e não chegam às torres
(`is_tall_building`). Pelo registro (`torres.varandas`: guarda-corpo e
`a_cada`), em todo pavimento acima do térreo e diante de um grupo de
janelas a cada `a_cada` (colunas 0–2 do ciclo de 6), uma laje de 1 bloco
para fora com guarda-corpo de vidro (ou grade): a coluna de varandas que o
Street View mostra de alto a baixo. No Dolce Vitta: vidro, a cada 2 grupos.

**Guarita sob o pórtico.** Todo pórtico (`pincelism:portico`) ganha uma
guarita de 3 × 3 blocos no centro da área coberta (mureta e quinas de
concreto branco, vidro fumê, laje própria abaixo da laje do pórtico) e piso
de bloquete (`STONE_BRICKS`) no lugar do chão natural. No Street View, a
guarita fica entre as faixas de entrada e de saída, sob a laje, e o acesso
é uma rampa de bloquete.

**Cerca viva** (`cerca_viva` no registro). O jardim 17864 do cadastro é uma
faixa de ~0,6 m (40,8 m² em 146 m de perímetro) entre o estacionamento e a
calçada da avenida. O Street View mostra ali arbustos de ~1 m; o cadastro o
registra como "Rasteira / Ornamental / Flores", mas os 4.647 jardins do
Guará têm exatamente esses valores (padrão, sem informação). Pelo registro,
o canteiro vira `barrier=hedge` (`barriers.rs`), sem o `landuse`.

**Praça do lazer** (`praca` no registro,
`condominios::praca_palms`). Na imagem aérea do Google (Vexcel, 2026), a
praça entre a piscina e a quadra tem palmeiras e uma pérgola circular. Na
ortofoto do GDF (2021, 0,5 m; recorte baixado do `2021_50CM`, extensão
conferida), a piscina e a quadra coincidem com as feições 76066 e 11167, e
a praça cai na sombra das torres. A posição é aproximada: 6 palmeiras de 30%
a 65% do caminho entre os centroides da piscina e da quadra, alternando
~3 m para cada lado. `species=palmeira` usa o modelo de palmeira do motor
(o do buriti), sem modelo próprio.

**Continua não modelado:** o parquinho (na sombra da ortofoto e sem
feição no cadastro), a pérgola, churrasqueiras, pista de skate e salões do
anúncio, os balizadores da entrada e as áreas verdes pintadas dentro da quadra.

**Cor da quadra** (`quadras` no registro; `leisure.rs`). A poliesportiva
11167 é vermelha no satélite e saía verde (padrão da poliesportiva). No
vocabulário do OSM, quadra pintada é `surface=acrylic` com
`surface:colour`. O motor passa a ler esse par (vermelho, verde, azul,
laranja → o concreto da cor), e o registro marca a 11167 como vermelha. No
recorte, o centro da quadra é 100% concreto vermelho.

**Mundo inteiro (v49).** Defeitos idênticos ao v48 (`buraco` 1.497,
`tronco_em_piso` 77, `piso_flutuando` 231.920): as mudanças são locais.
A cor da quadra entrou depois do v49 e foi conferida no recorte.

## Validação do §66

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test`
(197 e 190, mais 1 ignorado; teste novo `palms_sit_between_pool_and_court`; `towers_shops_and_portico`
cobre varandas, cerca viva e quadra). Recortes do Dolce Vitta e geração
v49.

## 67. Dolce Vitta: parquinho, pérgola e estacionamento posicionados na imagem

**Georreferenciamento da imagem do Google.** Uma captura do satélite do
Google Maps (2026) do miolo do lote foi amarrada ao cadastro por uma
semelhança (escala, rotação, translação) pelos centroides de área da quadra
11167 e da piscina 76066. Isolei, na imagem, a quadra (vermelho e verde) e
a água da piscina por máscaras de cor dentro de uma janela em volta de cada
uma. O ajuste dá 0,1407 m/px e rotação de −0,65°. A rotação quase nula é a
verificação: a imagem do Google é norte para cima, e o ajuste não sabia
disso. Os cantos extremos das máscaras serviram só de conferência (o verde
da quadra se mistura com o da praça).

**O que foi posicionado** (`lazer` e `estacionamentos` no registro;
`condominios::extra_areas`):

| Item | Na imagem | No mundo |
|---|---|---|
| Parquinho, piso emborrachado cinza, ~12,7 × 6,3 m | ao sul da piscina, entre as torres | `leisure=playground`, `surface=rubber`, `surface:colour=gray` → concreto cinza (`leisure.rs`) |
| Pérgola circular, ~6 m | na praça entre a piscina e a quadra | octógono `building=roof` + `pincelism:pergola`: pilaretes de madeira escura e ripas alternadas, a ~2,7 m |
| Estacionamento descoberto, 640 m² | ao sul das torres | `amenity=parking` (privado) |

O estacionamento também aparece na ortofoto do GDF de 2021: área
pavimentada com carros entre a torre sudeste e a divisa sul. O polígono foi
recortado pelo lote 45624 (Sutherland–Hodgman; o lote é convexo) e a borda
norte foi baixada para y = −37 m, abaixo da torre. Nada do que foi
posicionado cai em projeção de torre. Precisão estimada em ~1 m.

O campo `posicionamento` do registro descreve como as posições foram
obtidas, e o log conta os condomínios com posições observadas.

No recorte: piso do parquinho 100% concreto cinza; pérgola com pilaretes de
madeira e ripas a 4 blocos do chão (28 de 49 colunas, uma sim, outra não);
estacionamento em concreto com as faixas brancas das vagas.

**Fora do modelo, por falta de fonte de posição:** churrasqueiras, pista de
skate e salões que o anúncio lista e que não se distinguem na imagem (os
dois volumes de 14 × 8 m do cadastro, 198058 e 198456, já saem como
edificações do lote); os balizadores da entrada, que só aparecem no Street
View, sem como amarrá-los a coordenadas.

**Mundo inteiro (v50, com o lazer posicionado).** Defeitos idênticos ao
v49 (`buraco` 1.497, `tronco_em_piso` 77, `piso_flutuando` 231.920).

## 68. Blocos de 4 pavimentos do Guará I: pilotis, pastilha, janela em faixa

**Tipologia.** Os lotes RE 3 com altura máxima de 15,5 m (239 no Guará) são
os blocos residenciais de 4 pavimentos do Guará I (QI 2, 4, 8, 16, 20 e QE
3/4). No Street View (06/2024), quatro deles:

| Bloco (CIU) | Street View | Observado |
|---|---|---|
| QI 16 Bl E (136III2C0202) | QI 16 Conj. F, rumo 200 | 3 pavimentos sobre pilotis, carros sob o prédio; branco com molduras e faixas de pastilha verde-sálvia; janela em faixa, vidro escuro |
| QI 20 Bl S (136III2C0209) | QI 20 Conj. U, rumo 270 | branco, janelas isoladas, vidro escuro, térreo com acesso recuado |
| QI 2 Bl S (136III2B0138) | rumo 230 | malva, janelas isoladas |
| QELC QE 3 Bl B11 (00136I5C0017) | EPTG QE 03, rumo 270 | cerâmica bege, janela em faixa de vidro azul, térreo fechado envidraçado |

Os quatro têm grade de ferro em volta do lote (no cadastro, `cercas_muros`
METAL a 2,5–3,6 m da rua na QI 16) e são variados: só o da QI 16 tem pilotis
claramente aberto. Não há base para uma regra geral de tipologia; cada bloco
observado entra no registro. A identificação de cada prédio na foto é pela
edificação de 3+ pavimentos mais próxima do ponto do Street View na direção
da vista.

**Distância à rua (sem erro).** Como no Dolce Vitta, o bloco parecia
encostado na câmera no render. No cadastro, o bloco da QI 16 está a 6,9 m do
ponto do Street View (rua a 0,5 m, calçada a 1,9 m, grade a 2,5–3,6 m). No
mundo, o primeiro obstáculo na direção do bloco está a 10–13 blocos
(7,5–10 m), com a grade a 4–11 blocos. É a perspectiva do render.

**Motor** (tags do registro, `buildings.rs`):

- `pincelism:pilotis` (só na edificação, que é o térreo quando há projeções
  em cima): nas fileiras do térreo (1 a 5 acima da base, com o térreo alto
  de prédio), só pilares a cada 6 blocos (`PILOTIS_SPACING`, ~4,5 m);
- `pincelism:cor_lajes`: a fiada de laje de cada pavimento na cor
  observada (a pastilha verde);
- `pincelism:janelas=faixa`: laje na cor da laje, peitoril de parede
  (fileira 1) e vidro nas fileiras de janela, de ponta a ponta. O padrão de
  janela horizontal que já existia é o de torre envidraçada (vidro em toda
  fileira que não é laje) e apagava o peitoril branco;
- `pincelism:vidro`: azul, escuro (fumê), verde (ciano) ou claro.

O registro passa a valer também para a edificação: os pavimentos acima do
térreo vêm de `ed_num_pav − 1` quando não é projeção.

**Cores novas na tabela** (`block_definitions::DEFINED_COLORS`), todas
observadas, porque as cores dos blocos caíam em entradas erradas:

| Cor observada | Antes | Agora |
|---|---|---|
| pastilha verde-sálvia #7a9e86 | terracota cinza | prismarinha |
| malva #9e8682 | terracota cinza (marrom-escura) | terracota cinza-clara |
| cerâmica bege #cdbfa6 | andesito (cinza) | arenito |

A entrada do bege cerâmico ficou em (200, 185, 160), e não na cor medida,
para não roubar o bege pintado do Dolce Vitta (#dccab2), que continua em
arenito liso. O teste `declared_colours_map_to_one_block` cobre as cinco
cores.

**Resultado** (recorte da QI 16, ponto do Street View, rumo 200): pilotis
aberto com os pilares; peitoril branco, faixa de vidro fumê e pastilha verde
na laje e nos montantes. O renderizador de validação ganhou a cor da
prismarinha (o marrom do primeiro render era a falta dela na paleta).

**QI 16 Bloco H.** Um segundo ponto do Street View (06/2026, "134 QI 16
B. E", rumo 230) mostra o bloco vizinho, o Bl H (a 17,6 m, nas direções
104–227°): creme, com montantes e faixas de laje marrom-chocolate, janelas
isoladas e pilotis com carros. Os dois blocos vizinhos da mesma rua têm
desenhos diferentes: o registro é por bloco, e cada um precisa da própria
observação. A cor marrom-chocolate (#5a3b2e) caía na terracota vermelha; a
entrada nova (85, 58, 45) a leva à terracota marrom.

**Levantamento dos condomínios verticais.** `pano_for.py` (scratchpad)
lista as edificações de 3 ou mais pavimentos em lote RE 3 (284 no Guará),
cada uma com um ponto no eixo de rua mais próximo e o rumo até o bloco,
para o Street View. É a lista a percorrer nas próximas rodadas; até aqui, 6
condomínios no registro.

**Mundo inteiro (v51; o Bl H entrou depois e foi conferido no recorte).**
Defeitos: `buraco` 1.497, `tronco_em_piso` 77, `piso_flutuando` 231.882.

## Validação dos §67–§68

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test`
(199 e 192, mais 1 ignorado; testes novos `leisure_items_become_closed_areas`
e `block_features_reach_the_ground_floor_and_the_facade`;
`declared_colours_map_to_one_block` com 7 cores). Recortes do Dolce Vitta e
da QI 16; gerações v50 e v51.


## 69. Levantamento dos blocos RE 3 pelo Street View; tabela de cores revista

**Levantamento.** A lista de `pano_for.py` (284 edificações de 3 ou mais
pavimentos em lote RE 3) foi percorrida no Street View, bloco a bloco, com o
ponto e o rumo calculados para cada um. O registro passou de 18 para **184
condomínios**: todos os blocos das QIs 1 a 22 do Guará I que tinham imagem
utilizável, as QEs 1, 2, 3, 4, 7, 18 e 20 com vista razoável, o QELC QE 1 e QE 2
inteiros e os dois primeiros blocos da QE 3. Cada entrada traz a fonte (data da imagem, rótulo do
panorama, ponto e rumo) e só o que se via:

| Atributo | Blocos |
|---|---|
| cor da fachada (`cor`) | 184 |
| prumadas de outra cor (`cor_faixas`) | 57 |
| faixa nas lajes (`cor_lajes`) | 29 |
| janela em faixa contínua (`janelas: faixa`) | 36 |
| térreo em pilotis | 42 |
| vidro azul (o resto, fumê; 1 claro) | 16 |

**Critérios.** Ficaram de fora os blocos sem imagem no ponto (QI 5 Bl O,
QI 6 Bl H, QE 7 Bl I e K — este dá numa foto de interior), os vistos de
longe ou atrás de árvores (QE 1 Bl D, QE 2 Bl B a E, QE 20 Bl D e F), os de
câmera colada na parede (QI 12 Bl O, QI 16 Bl S), o panorama de terceiros
da QI 8 Bl G, a imagem de 2014 da QI 11 Bl G (só a empena), a vista ambígua
da QI 11 Bl S e os borrados (QI 7 Bl P, QELC QE 1 Bl B7). Quando o rótulo do
panorama aponta outra quadra (QI 4 Bl S, "QI 6 Cj. I"; QI 6 Bl G e S), a
entrada vale pela geometria — o ponto fica a menos de 20 m do lote, no rumo
do bloco — e a fonte registra o rótulo. No QI 18 Bl E o panorama se chama
"Bl. G", mas o Bl G visto do seu próprio ponto é outro projeto; a entrada
anota isso. Pilotis só onde se veem pilares e o vão aberto do térreo (com
carros ou hall por trás da grade); "térreo atrás da grade" sem vão visível
não conta.

**A tabela de cores errava em série.** Com a cor determinística do §65
(sempre a 1ª opção da entrada), três entradas antigas passaram a dar blocos
de textura muito longe da sua chave:

| Entrada | Chave | 1ª opção (textura) | Efeito |
|---|---|---|---|
| 4. concreto monumental | (185,185,180) | andesito polido (132,135,134) | cinza escurecido |
| 5. concreto envelhecido | (140,140,135) | terracota cinza (57,42,35) | cinza virava chocolate; também as lajes `roof:material=concrete` |
| 9. amarelo-pastel | (240,230,150) | terracota amarela (186,133,35) | pastel virava ocre |

A 1ª opção passou a ser a de textura mais perto da chave: pedra lisa,
concreto cinza-claro e tijolo de pedra do fim. E onde cores observadas
caíam em entradas de outro matiz, entraram chaves novas, cada uma com o
bloco de origem no comentário:

| Chave | Bloco | Antes caía em |
|---|---|---|
| cinza-claro (205,205,203) | diorito polido | arenito liso (amarelo) |
| pastilha azul (60,110,180) | concreto azul-claro | prismarinha (verde) |
| verde-sálvia (150,175,145) | prismarinha | concreto cinza |
| mostarda/ocre (200,172,95) | terracota amarela | arenito pálido |
| tijolo aparente (158,95,70) | tijolo | concreto marrom-escuro |
| off-white neutro (222,224,224) | concreto branco | arenito liso |
| bege médio (218,203,180) | arenito liso | diorito (cinza) |
| marrom-acinzentado (123,94,80) | terracota cinza-clara | tijolo |
| salmão/rosa (215,150,115) e rosa de peitoril (225,165,160) | terracota branca | terracota cinza-rosada / arenito |
| azul-cobalto (45,65,145) | concreto azul | concreto azul-claro |
| vermelho vivo (198,42,47) | concreto vermelho | terracota laranja |
| verde-oliva (140,138,70) | terracota verde | concreto cinza |
| amarelo vivo (232,180,55) | concreto amarelo | terracota ocre |
| verde-escuro de pastilha (95,128,107) | prismarinha | concreto cinza-escuro |

As chaves foram postas para separar as cores já registradas, e não
exatamente na cor medida: a do tijolo, por exemplo, fica em (158,95,70)
para que o tijolo aparente da QI 3 Bl A (#9a5a42) e da QI 4 Bl E (#8f4f3e)
vá para o tijolo sem levar junto a faixa de terracota do Dolce Vitta
(#8c4b3b), e sem pegar o salmão pintado da QI 16 Bl G (#9f7663). O teste
`declared_colours_map_to_one_block` cobre 20 cores; a cada lote novo, um
script de conferência (`colmap.py`, no scratchpad) lista o bloco de cada cor
do registro, e as mudanças de mapeamento das entradas antigas foram
conferidas uma a uma.

**Tentativa rejeitada: casar pela textura.** Antes das chaves novas, foi
testado trocar a tabela por um casamento direto com a cor média da textura
de 35 blocos de fachada, em RGB, em "redmean" e em CIELAB. Os três erram de
outro jeito, porque a paleta do Minecraft é esparsa nos tons claros: a malva
da QI 2 Bl S vira andesito (cinza), os cremes viram quartzo (branco), o
cáqui da QI 20 Bl E vira pedra lisa; o CIELAB acerta o verde-sálvia, mas
manda o bege do Dolce Vitta para a terracota branca. A tabela curada, com
chaves por observação, ficou.

**Limites da paleta.** Não há bloco verde-claro: os verdes pálidos (QI 4
Bl A, QI 5 Bl A, QI 8 Bl O, QI 11 Bl T) ficam no diorito ou na pedra lisa,
que são o que há de mais perto. Os rosados claros ficam todos na terracota
branca.

**Resultado (v52, com as 131 primeiras entradas).** Renders nos pontos do
Street View: QI 11 Bl A todo verde, com os pilares do pilotis; QI 12 Bl E
branco com prumadas vermelhas; QI 22 Bl H com prumadas amarelas; QI 3 Bl S
(Ed. Paraty) com a faixa de tijolo na laje e o térreo aberto. O registro
casou com edificação do cadastro em todas as entradas (nenhum CIU sem
edificação). Defeitos do mundo inteiro iguais aos do v51 (`buraco` 1.497,
`tronco_em_piso` 77), com `piso_flutuando` 231.882 → 231.703: o registro
só mexe nos prédios.

## Validação do §69

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test` (199 e
192, mais 1 ignorado). Geração completa v52 (131 entradas); as 53 seguintes
(QELC QE 1, QE 2 e o começo da QE 3) entraram depois, conferidas pelo teste do registro e pelo
mapeamento de cor.

## 70. QELC QE 3 e QE 4, torres do Guará II; o verde-grama numa fachada

**Levantamento.** O registro passou de 184 para **238 condomínios**: o
QELC QE 3 e o QE 4 (com a Vila Tecnológica), o QE 1 Bl B7 e o QE 2 Bl A12
que faltavam, e as torres do Guará II nas QIs 23, 25, 27 e 29 (8 a 16
pavimentos). Nas torres, a fonte registra também o nome que aparece na
fachada quando difere do cadastro: no QI 25 Lote 2, o cadastro diz
"Edifício Guará Master" e a placa diz "Res Santorini" (lote 02); a entrada
leva os dois nomes.

| Atributo | Blocos (de 238) |
|---|---|
| prumadas de outra cor | 81 |
| faixa nas lajes | 39 |
| janela em faixa contínua | 65 |
| pilotis | 49 |
| vidro azul / verde | 21 / 5 |
| varandas de vidro (torres) | 4 |

O vidro verde (`vidro: verde`, vidro ciano no motor) entrou com as torres
novas do Guará II (Via Blanc, Via Verano, Superquadra Atlântica, Up Life,
Alírio Neto). Na Superquadra Atlântica e no Up Life, as varandas de vidro
seguem o modelo do Dolce Vitta (§66), a partir do 10º pavimento.

**Como as imagens foram obtidas.** O Chrome passou a travar ao capturar a
tela logo depois que o panorama carregava. Para o QE 3 Bl A2 a A7, a
captura foi feita pela miniatura estática do panorama (a mesma imagem que o
Maps usa), obtida pelo identificador do panorama; a fonte dessas seis
entradas diz "miniatura do panorama". Nas demais, o panorama completo, com
espera de 30 a 80 s e nova tentativa quando a captura estourava o tempo.

**Fora do registro:** o Sargento Wolf Bl L/N/O (sem panorama no ponto) e a
QI 31 em diante, que ficaram para a próxima rodada porque o navegador parou
de responder.

**A tabela de cores, de novo.** O teste novo
`registry_colours_never_map_to_ground_blocks` percorre o registro inteiro e
falha se alguma cor cair no bloco de grama. Ele existe porque o marrom-escuro
das sacadas do Resid. Monalisa (#5b4b42) caía na chave técnica da vegetação
(85, 95, 65) — a fachada sairia em grama. Quatro chaves novas:

| Chave | Bloco | Antes caía em |
|---|---|---|
| roxo-lilás (107,90,166) | terracota azul-clara (lavanda) | concreto azul-claro |
| cinza-médio de pastilha (155,158,160) | pedra lisa | prismarinha (verde-sálvia, 8h) |
| salmão forte (205,120,95) | terracota simples | terracota branca, pálida demais |
| marrom-escuro (98,78,66) | terracota marrom | grama |

O cinza-médio corrige também uma entrada já commitada no §69 (QELC QE 2 Bl
B7, Ed. Porto Seguro, que tinha saído em prismarinha). Uma checagem por
script lista as cores quase neutras que caem em bloco de cor forte e as de
cor forte que caem em bloco neutro; o que sobra são os salmões claros e
rosas (terracota branca) e o amarelo-pastel (tijolo de pedra do fim), por
escolha, e o verde-sálvia da QI 6 Bl E (prismarinha). O teste
`declared_colours_map_to_one_block` passa a cobrir 26 cores.

**Limite da paleta, de novo.** A pastilha verde-água clara do Ed. Saint
Etienne (#a9cfc1) cai na pedra lisa: o Minecraft não tem bloco verde-claro.

**Resultado (v53, com as 238 entradas).** Renders nos pontos do Street View:
Ed. Del Rey azul, com pilares brancos e o térreo em pilotis; Superquadra
Atlântica branca com o vidro verde; Resid. Milão branco com as alas cinza;
Resid. Garden branco com as molduras azuis; Ed. Guará Master com as
prumadas vermelhas. O primeiro render das torres saiu cinza e envidraçado,
o que parecia o motor ignorando a cor; era o renderizador de validação, sem
o concreto azul-claro, o vidro ciano e outros blocos na paleta (caíam num
cinza genérico). A paleta ganhou 16 blocos.
Defeitos do mundo inteiro: `buraco` 1.497, `tronco_em_piso` 77, iguais;
`piso_flutuando` 231.737 (231.703 no v52), dentro da variação dos prédios.

## Validação do §70

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test` (200 e
193, mais 1 ignorado; teste novo `registry_colours_never_map_to_ground_blocks`;
`declared_colours_map_to_one_block` com 26 cores). Geração completa v53.

**Complemento do §70 (rodada seguinte, 270 condomínios).** Com o navegador de
volta, entraram a QI 31 inteira (Tocantins, Uruguaiana, Rio Negro, Rio
Branco, Guarapari, Plinio Cantanhede, Jardins Life, Rio Tapajós, Montreal
Park, Renato de Sá Jr., Essencial by Victoria, Rio Verde), a QI 33 (Bela
Vista, Vila Calábria), a QE 38 (Blocos A a E), o SGCV (Prime Residence, Ilhas
Maurício) e o SMAS (Living Superquadras, de longe), além dos blocos do Guará I
que estavam sem imagem ou atrás de árvores e foram vistos de outro ponto (QI
5 Bl O, QI 6 Bl H, QI 7 Bl P, QI 11 Bl G e S, QI 12 Bl O, QI 16 Bl S, QE 2 Bl
B e D, QE 7 Bl K). Duas chaves novas na tabela: azul-acinzentado médio
(110,145,195) → concreto azul-claro (Cond. Uruguaiana) e verde-garrafa
(47,107,76) → concreto verde (QE 38 Bl A, que sem ela cairia na grama — o
teste do §70 pegaria). Ficam sem registro 8 blocos sem imagem utilizável de
nenhum lado: QE 1 Bl D, QE 2 Bl C e E, QE 7 Bl I (a foto é de interior de
loja), QE 20 Bl D e F, QI 8 Bl G e o Sargento Wolf Bl L/N/O.

# Parte XV — Estrutura dos condomínios

## 71. Andar-tipo dos blocos do Guará I: sem elevador, 4 apartamentos por escada

**O que havia.** O interior residencial genérico tratava o andar inteiro do
bloco como **um** apartamento (o bloco de 70 m da QI 16 virava um único
apartamento de 900 m² por andar) e punha núcleo de elevador em todo prédio
com mais de dois pavimentos — também nos blocos de térreo + 3 do Guará I.
Além disso, o layout era desenhado alinhado à grade do mundo, e os blocos do
Guará são girados ~20°: as divisórias cortavam os cômodos na diagonal.

**Fontes.** A lei e o regulamento do Código de Obras do DF (Lei 6.138/2018 e
Decreto 43.056/2022) não fixam um número de pavimentos a partir do qual o
elevador é obrigatório (remetem às normas da ABNT). A evidência veio dos
próprios blocos: 53 anúncios de venda e aluguel das QIs 1 a 22 do Guará I no
DFimóveis (lidos em 03/10/2026), cada um com endereço, área útil, quartos e,
quando preenchidos, "Total de andares do empreendimento", "Unidades no andar"
e "Andar do apartamento"; e o cadastro do GDF (`edificacao`) para as
dimensões.

| Dado | Amostra |
|---|---|
| elevador | 3 anúncios dizem que **não há** ("não possui elevador": QI 7 Bl H, QI 5 Bl H; "prédio sem elevador": QI 7); nenhum diz que há |
| andares de apartamentos | "Total de andares" = **3** em todos os que preenchem o campo de forma coerente (o cadastro dá 4 pavimentos: térreo + 3) |
| unidades no andar | **4** em 13 de 17; 2 em 3 (QI 10 Bl O, QI 12); 3 em 1 (QI 16 Bl H) |
| área útil | 2 quartos: 43–63 m²; 3 quartos: 49–72 m² (mediana geral ≈ 56 m²) |
| programa | sala, cozinha, área de serviço, banheiro social, 2 ou 3 quartos; DCE em parte dos de 3 quartos (QI 1, QI 6 Bl O, QI 9 Bl O, QI 4 Bl A) |
| pegada (cadastro, 147 blocos das QIs) | profundidade 13,0–14,8 m (mediana 13,6); comprimentos-tipo **31, 40 e 70 m** |

Os anúncios menores (25–38 m², quitinetes) e os maiores (82–255 m², casas e
coberturas) ficaram fora das faixas acima.

**Modelo** (`subprocessor/bloco_residencial.rs`). O andar é desenhado no
referencial do bloco (`OrientedFrame`): uma caixa de escada de 2,8 m a cada
19,8 m de comprimento, com **4 apartamentos por andar em cada escada** — dois
de cada lado, um de frente e um de fundos, separados pela parede central do
bloco. Em cada apartamento, a faixa da fachada (3,2 m) tem a sala junto à
escada e 2 ou 3 quartos; atrás dela, uma circulação de 1 m liga a sala aos
quartos, à cozinha (junto à escada), ao banheiro, à área de serviço e, quando
sobram 2,2 m, à dependência. A porta de cada apartamento abre do patamar para
a sala. A escada é um lance de 4 degraus por andar, subindo para a fachada da
frente, com o vão na laje de cima; o térreo só tem a caixa de escada (o resto
é pilotis, portaria ou o que a fachada define). **Nenhum** núcleo de elevador.
Mobília: sofá e tapete na sala, cama com a cabeceira na fachada em cada
quarto, fogão, bancada e pia na cozinha, vaso no banheiro, máquina no
serviço.

**Calibração contra a amostra.**

| Bloco-tipo | Prumadas | Unidades/andar | Área útil do modelo | Anúncios do mesmo comprimento |
|---|---|---|---|---|
| 40 × 14,2 m | 2 | 8 | 53 m² | 45–87 (mediana 56) |
| 70 × 14,8 m | 4 | 16 | 47 m² | 43–72 (mediana 52,5) |
| 31 × 13,7 m | 2 | 8 | 38 m² | 50–66 (3 anúncios) |

O modelo acerta os blocos de 40 e 70 m e **subestima os de 31 m** (38 m²
contra 50–66): esses blocos provavelmente têm uma escada com seis
apartamentos, e não duas com quatro. Com três anúncios só, a regra ficou
como está; a diferença fica anotada para quando houver planta ou foto
interna.

**Verificação.** Recorte da QI 16 e da QI 20, lido no referencial do bloco
por `planta_bloco.py` (scratchpad): o Bl E da QI 16 (72 × 16,2 m) sai com 4
prumadas, faixa de fachada, circulação, parede central e o lance de escada em
cada caixa. Testes novos: `standard_blocks_get_documented_units` (prumadas,
unidades e área útil dos blocos-tipo) e
`every_unit_has_its_rooms_and_a_door_to_the_stair` (sala, dois quartos,
cozinha, banheiro, serviço, circulação, quatro degraus e as portas na caixa).

**Guará II (para a próxima etapa).** Coleta paralela nas QIs 23 a 33 e na QE
38: há elevador ("prédio com elevador", QI 23; "3 elevadores" num condomínio
da QI 31), até 8 unidades por andar em torre de 10 andares, áreas de 48 a
104 m² (3 quartos: 59–98). As torres seguem no interior genérico, com núcleo
de elevador central; o andar-tipo delas é o próximo passo.

**Mundo inteiro (v54, 270 condomínios).** Defeitos: `buraco` 1.496,
`tronco_em_piso` 77, `piso_flutuando` 231.736 — iguais ao v53. No QI 2 Bl G
(31 m), a leitura no referencial do bloco mostra os degraus da caixa no eixo,
as camas junto às fachadas e a cozinha junto ao eixo; os "degraus" nas bordas
são os peitoris de janela da fachada. Ali os quartos saem estreitos (~1,7 m),
a mesma limitação dos blocos de 31 m apontada acima.

## Validação do §71

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test` (202 e
195, mais 2 ignorados — o segundo é `imprime_planta`, a planta em texto para
depuração). Recorte da QI 16/QI 20 e geração completa v54.

## 72. Andar-tipo das torres do Guará II: núcleos com escada e dois elevadores

**Fontes.** Mesma coleta do §71, agora nas QIs 23 a 33 e na QE 38 (91
anúncios lidos, 72 de prédios dessas quadras; DFimóveis, 03/10/2026):

| Dado | Amostra |
|---|---|
| elevador | presente em todas as quadras com menção: "prédio com elevador" (QI 23), "condomínio possui elevador" (QI 25 Lote 5/17, QI 27, QI 31), "elevadores" (QI 29, QI 33), "3 elevadores" (QI 31), e **"2 elevadores (capacidade: 8 pessoas / 630 kg) — 13 pavimentos"** (QE 38) |
| unidades por andar | 8 num prédio de 10 andares (QE 48, quadra vizinha); 2 numa cobertura de 190 m² (QI 33) |
| área útil | 48–104 m² (3 quartos: 59–98); mediana ≈ 70 |
| contorno das torres | camada "Pavimento" do cadastro: torres antigas (QIs 23, 25, 27, 31; 8–9 pav.) com 46–60 × 30–40 m, contorno recortado em H, 1.100–1.850 m² por andar; lâminas novas (Via Blanc, Via Verano, Up Life, Jardins Life, Superquadra Atlântica; 11–16 pav.) com 18–22 m de profundidade e 25–61 m de comprimento, 500–730 m² por andar |

A cabine de 630 kg (8 pessoas) da norma de elevadores tem 1,10 × 1,40 m;
com folgas, o poço tem ~1,6 × 1,9 m, aqui arredondado para 2 blocos de
largura.

**Modelo** (`bloco_residencial.rs`, `PlantaTorre`). Torre é todo prédio do
registro com mais de 5 cotas de laje. O andar é desenhado no eixo da torre,
com núcleos de 6,8 × 4,6 m ao longo do comprimento — escada de um lance por
andar, hall e **dois poços de elevador** com porta para o hall —, cada um
servindo **4 apartamentos** (dois de cada lado, um de frente e um de fundos).
O número de núcleos é o que dá ~92 m² brutos por apartamento (≈ 80 úteis), com
um núcleo a cada 17 m no máximo; torres com mais de 26 m de profundidade têm
duas fileiras de núcleos (uma em cada metade). O apartamento é o mesmo dos
blocos (§71), com um corredor de entrada: a porta abre do núcleo para um
corredor que leva à circulação, à cozinha e aos quartos. Os poços ficam
vazios em toda a altura, atravessando as lajes.

**A projeção começa acima do térreo.** As torres são a camada "Pavimento",
que começa no 1º andar; o térreo é outro elemento (a base do lote). Antes, o
primeiro andar da projeção era tratado como térreo, e a escada e os
elevadores paravam no 1º andar. Agora o primeiro andar da projeção já tem
apartamentos, e o núcleo desce até o piso do térreo por um pavimento extra,
com a mesma conta de altura que `buildings.rs` usa para a base da projeção
(`min_level_to_offset`, agora `pub(crate)`). No recorte da QI 23 (Resid.
Monalisa), as portas de elevador ficam na cota −58, sobre o piso do térreo
(−59), e em cada andar de −48 a −28.

**Calibração** (área útil do modelo; nas torres em H a área real da
projeção é menor que a do retângulo, por causa dos poços de luz):

| Torre | Planta | Núcleos | Unid./andar | Útil (modelo) |
|---|---|---|---|---|
| Via Verano (lâmina) | 40,3 × 19,1 | 2 | 8 | 77 |
| Up Life | 41,6 × 18,7 | 2 | 8 | 78 |
| Superquadra Atlântica | 61,0 × 20,6 | 3 | 12 | 84 |
| Via Blanc | 26,0 × 22,0 | 1 | 4 | 118 |
| Resid. Monalisa (H) | 47,9 × 40,1 | 2 × 2 | 16 | 98 no retângulo; ≈ 65 pela área real (1.298 m²) |
| Ed. Tocantins | 48,3 × 30,4 | 2 × 2 | 16 | 73 |

As lâminas acertam a faixa dos anúncios (59–98 m² nos de 3 quartos) e as 8
unidades por andar. A Via Blanc (uma torre curta de 26 m) sai com apartamento
de 118 m², acima da faixa. Nas torres em H, um núcleo pode cair num poço de
luz: no Monalisa, 3 dos 4 núcleos ficam dentro da planta.

**Regressão pega no render.** Na reescrita para servir aos dois tipos, o
filtro do térreo ("só o núcleo") passou a usar "posição sem cômodo", e as
paredes internas dos apartamentos também não têm cômodo: no v55, o pilotis do
Ed. Del Rey e o da QI 11 Bl A ganharam paredes brancas. O filtro voltou a ser
pela posição (`Tipo::no_nucleo`), com asserção no teste; o v55 foi descartado
e o mundo regenerado (v56).

**O que não está documentado.** A posição real dos núcleos e a divisão
interna de cada torre não vêm de planta: é o mesmo programa de apartamento
dos blocos, distribuído por regra. Isso fica explícito no código e aqui.

## Validação do §72

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test`, com o
teste novo `towers_get_cores_with_two_lifts_and_documented_units` (lâmina com
2 núcleos e 8 unidades, torre larga com duas fileiras, cômodos, 4 degraus,
portas, poços e portas de elevador) e
`every_unit_has_its_rooms_and_a_door_to_the_stair` conferindo que o bloco
baixo não tem poço e que as paredes dos apartamentos não contam como núcleo.
Recortes da QI 23 e geração completa v56. Defeitos do v56 iguais aos do v54 (`buraco` 1.496,
`tronco_em_piso` 77, `piso_flutuando` 231.736). Testes: 203 e 196, mais 2
ignorados.

## 73. Piscinas e quadras sobre a laje do embasamento; o que ficou dos blocos de 31 m

**O que havia.** Nos lotes dos condomínios, quase toda piscina e quadra do
cadastro do GDF cai dentro da planta de uma edificação ou projeção: **67 das
70 piscinas** dos 270 lotes do registro. Os prédios são desenhados antes do
lazer (`get_priority`: prédio 1, piscina e quadra 7). Assim, o
preenchimento da piscina, que procurava o chão, achava o piso da garagem ou
do térreo, e a água ficava presa sob a laje, ou nem era escrita. Nas
quadras, o piso era descartado (o chão já tinha bloco do prédio), e as
linhas, traves e alambrado saíam no chão da garagem. Na ortofoto de 2021 e
no Google Earth, as mesmas piscinas e quadras aparecem **descobertas**, no
topo do embasamento.

**Correção** (`leisure.rs`, `sports.rs`).
- **Onde vão.** Célula de piscina ou quadra dentro da planta de um prédio vai
  para a **laje descoberta** da coluna (`laje_descoberta`): o bloco sólido
  mais alto até 16 blocos acima do chão (14 na primeira versão; ver abaixo),
  com céu aberto acima (nada sólido nos 6 blocos seguintes). Sob uma torre
  não há laje descoberta, e a célula fica sem piscina ou quadra, salvo a
  piscina de cobertura (abaixo).
- **Escrita.** A laje é escrita pelo prédio, e uma escrita comum só ocupa
  posição vazia. Por isso a água e o piso usam uma lista negra vazia, que
  sobrescreve qualquer bloco. A piscina ganha um fundo de concreto branco
  (o bloco de baixo era o ar do último pavimento) e uma mureta de concreto
  onde a laje acaba. Sem a mureta, a água escorreria pela borda.
- **Quadras.** Marcação, traves, tabelas, redes, rampas e postes usam a
  mesma cota (`sports::piso`). Na laje, o alambrado é traçado na cota do
  piso (`place_fence_on_slab`). O gerador de cercas assenta no chão e o
  poria dentro da garagem.

**Medida** (`lazer_check.py`: em até 9 pontos de cada piscina e quadra dos
lotes do registro, procura água na coluna, para piscinas, ou piso de quadra
no topo da coluna, para quadras):

| Recorte | Piscinas | Quadras |
|---|---|---|
| QI 25, v56 | 1 de 3 | 4 de 9 |
| QI 25, com a correção | **3 de 3** | **8 de 9** |
| mundo inteiro, v56 | 11 de 70 | 26 de 45 |
| mundo inteiro, v57 (laje) | 25 de 70 | 40 de 45 |
| mundo inteiro, v58 (+ empilhamento por coluna, abaixo) | 39 de 70 | 44 de 45 |
| mundo inteiro, v60 (+ cobertura e laje a 16) | **69 de 70** | **44 de 45** |

Os números do mundo inteiro são da versão final do medidor, que amostra uma
grade de pontos **dentro** do polígono. A primeira versão amostrava em torno
do centro da caixa, que numa piscina curva cai fora da água (a 30595 do
Prime, de 214 m², tem 110 colunas de água e contava como ausente).

A primeira medida das quadras contava só o concreto pintado e dava 6 de 9.
Ela deixava de fora duas quadras de futebol do Cond. Mediterrâneo (grama
sobre a laje, `cq_tipo` 5) e uma amostra que caiu numa linha branca. A
métrica passou a ler o bloco do topo. A quadra que falta no recorte (6447,
QI 25) e outra fora dos lotes do registro (3058) ficam sob o telhado de
torres de 8 a 9 pavimentos: a planta da torre cobre a quadra do cadastro.

**Tentativa rejeitada.** A primeira versão escrevia a água e o piso na laje
com a escrita comum (só em posição vazia). Ficou em 1 de 3 piscinas e
**2 de 9** quadras, pior que o v56: a laje é do prédio, e a quadra também
deixava de receber o piso que antes caía fora da pegada.

### Projeções empilhadas por coluna: o fim de três monólitos

**O que a medida mostrou.** No mundo inteiro (v57), as piscinas que
continuavam sem água tinham o topo da coluna 40 a 70 blocos acima do chão.
A vista aérea do mundo mostrou o motivo: o **Prime Residence Park Sul**
(SGCV Lote 27 a 30) era **um bloco maciço de 13 pavimentos sobre o lote
inteiro** (19.020 m²), engolindo as lâminas, o miolo, as piscinas e as
quadras. No Google Maps (satélite, 2026), o lote tem lâminas em volta de um
miolo de lazer descoberto: piscinas curvas, quadras e jardim.

**Causa.** A envoltória do lote só é trocada pelas projeções da camada
Pavimento quando o empilhamento delas fecha com o `ed_num_pav` (±2, §51). O empilhamento era **global**: a camada *k* começava sobre a
projeção mais alta da camada *k − 1*, em qualquer lugar do lote. No Prime,
uma torre é L1 (9 pav.) + L2 (1) + L3 (1); ao lado dela, um embasamento L1
(1) recebe uma lâmina L2 (7 e 8) e quatro lajes de 1. A soma global dava
1 + 9 + 8 + 1 + 1 + 1 + 1 = **22** contra 13, a substituição era recusada e
a envoltória ficava.

**Correção** (`geojson_provider::stack_plan_by_column`). Cada projeção
começa sobre as projeções de camada menor que a sustentam, isto é, cujo
polígono contém o centroide dela. No Prime, isso dá 1 (térreo) + 1 + 7 +
1 + 1 + 1 + 1 = **13**, igual ao cadastro. Projeção sem apoio fica onde o
empilhamento global a põe, e o global continua de reserva quando o
empilhamento por coluna não fecha. Simulação no cadastro inteiro (script
`stack_sim.py`, mesma regra em Python):

| | lotes |
|---|---|
| fechavam pelo global | 7.044 |
| passam a fechar só por coluna | **3**: Prime Residence (envoltória de 19.020 m², 13 pav.), Cond. Superquadra Atlântica (QI 29, edificação de 10.165 m², 16 pav.) e Jardins Life (QI 31 Lote 4, 6.263 m², 15 pav.) |
| fecham pelos dois, com peças em cotas diferentes | **14**: no global, a casa de máquinas da torre mais baixa ia para a altura da mais alta (até 9 pavimentos no ar: 0136IV5C0083; 8 pavimentos nas torres de 30 pavimentos da QI 2 do Guará II) |
| não fecham | 257 (nenhuma envoltória aproximada de ≥ 1.500 m² e ≥ 5 pavimentos entre elas) |

Por isso o empilhamento por coluna é o padrão, e não só o recurso. No log
do v58: 368 envoltórias substituídas (antes, 367), 6.679 edificações
reduzidas ao térreo (antes, 6.677) e 8.956 projeções (antes, 8.882). Teste
novo: `side_by_side_towers_stack_by_column`.

### Piscinas de cobertura e lazer fora do registro

- **Piscina de cobertura.** Na vista aérea do Prime aparecem retângulos azuis
  no alto das lâminas. Dentro de uma torre, sem laje descoberta no
  embasamento, a piscina de até 40 m² (hidromassagem ou piscina privativa
  do terraço) vai para o topo da coluna. Maior que isso, é desalinhamento
  entre as camadas e fica de fora. Eram 29 pedaços de 3 a 18 m² nas torres
  do Prime e do Ilhas Maurício.
- **Laje mais alta.** O alcance da laje do embasamento passou de 14 para 16
  blocos (térreo alto e dois pavimentos dão 14 em `floors_to_height`, mais
  a laje e a platibanda). O pódio do Resid. Essencial (QI 31 Lote 8), com a
  piscina de 107 m² em cima, tem o topo a 15.
- **Só nos lotes do registro.** A piscina e a quadra recebem a marca do
  condomínio (`pi_ciu` e `cq_ciu` igual ao CIU do lote: 69 de 70 piscinas e
  44 de 45 quadras dos lotes) e só elas vão para a laje ou para a cobertura.
  Fora do registro, a planta pode ser a casa, com a piscina do quintal
  desalinhada para dentro dela: 12 piscinas do cadastro caem em edificações
  de até 2 pavimentos, e iriam para o telhado. Ali vale o comportamento
  anterior (piscina dentro da planta construída não é desenhada).
- **Planta sem construção.** Coluna dentro da planta, mas sem nada construído
  até a altura da laje, segue o caminho do chão.

**Erro de percurso.** O v59 saiu com 18 de 70 piscinas e 29 de 45 quadras,
pior que o v58: a marca do condomínio só era posta nas camadas `pavimento`
e `edificacao`, e nenhuma piscina ou quadra a tinha. A leitura de `pi_ciu`
e `cq_ciu` corrigiu isso (teste em `towers_shops_and_portico_get_their_tags`). O v59 foi
descartado.

### Os blocos de 31 m (G e S) e as torres sem amostra

**Padrão de letras.** No cadastro, todas as QIs do Guará I repetem o mesmo
projeto por letra de bloco: **A e O com 40 m**, **E, H, P e T com 70 m**,
**G e S com 31 m**, todos com 13 a 15 m de profundidade. As conclusões
sobre um bloco G ou S valem para os demais blocos da mesma letra.

**Amostra dos blocos de 31 m.** Sete anúncios no DFimóveis (04/10/2026):
QI 1 Bl S (42,4 m²), QI 1 Bl G (43), QI 3 Bl G (41,3), QI 7 Bl G (50),
QI 14 Bl G (66), QI 18 Bl G (48, 3 quartos) e QI 22 Bl S (57). A mediana é
**48 m²**, com 2 quartos em seis deles. A fachada no Street View (QI 1 Bl G e
Bl S, QI 7 Bl G, QI 14 Bl G, QI 22 Bl S) tem um volume de cada lado e um
recuo central com a janela pequena da escada no eixo. Isso sugere **uma**
escada central.

**Tentativa rejeitada: corredor central com 6 apartamentos.** Modelo: escada
no meio, corredor no eixo do bloco e 3 apartamentos de cada lado, com
~53 m² úteis estimados. Desenhado e lido pela planta em texto do teste, deu:

| | 2 escadas × 4 (atual) | corredor central × 6 |
|---|---|---|
| útil por apartamento | 38 m² | ~53 m² (estimado) |
| cozinha e banheiro | faixa de 2,65 m atrás da circulação (6,85 − 3,2 − 1,0) | faixa de **0,5 m** na planta em texto: não cabem fogão e pia |
| apartamento do meio, de fundos | inteiro | **cortado** pela caixa de escada |

A área ficaria mais próxima da amostra, mas, com o corredor tirado dos
13,7 m de profundidade e a escada no meio, os cômodos não cabem. O arquivo foi revertido. A regra continua
com 2 escadas e 4 apartamentos por escada, e o modelo segue **21% abaixo**
da mediana (38 contra 48 m²). Uma planta real de bloco G ou S resolveria a
questão.

**Torres.** Via Verano (QI 27 Lote 3/5): os anúncios do lote dão de 64 a
90 m² (64, 64, 69, 87 e 90,2), e o modelo dá 77: dentro da faixa. Via
Blanc (QI 27 Lote 1): nenhum anúncio do lote no DFimóveis. Os 118 m² do
modelo continuam sem confronto.

**O que ficou de fora.** A piscina 2361 do Ilhas Maurício, uma faixa estreita
de 27 m², sai como grama; nenhuma feição do cadastro a cobre, e a causa não
foi achada. A quadra 6447 (QI 25) e a 3058 ficam sob o telhado de torres.

## Validação do §73

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test` (205
e 198, mais 2 ignorados), com os testes novos
`laje_descoberta_acha_o_embasamento_e_recusa_a_torre`,
`side_by_side_towers_stack_by_column` e as asserções de piscina e quadra em
`towers_shops_and_portico_get_their_tags`. Recorte da QI 25 e gerações
completas v57, v58 e v60 (v59 descartado, ver acima). A geração é
determinística: o mesmo recorte gerado duas vezes deu 0 blocos diferentes
em 50 milhões.

Defeitos (`defect_scan_mat.py`):

| | v56 | v60 |
|---|---|---|
| `buraco` | 1.496 | 1.486 |
| `agua_flutuando` | 0 | 0 |
| `piso_flutuando` | 231.736 | 231.828 (+92, 0,04%) |
| `tronco_em_piso` | 77 | 80 |

Os 4 troncos novos (e 1 que sumiu) são árvores de rua sobre o leito, longe
dos lotes alterados. Comparando v56 e v58 ao redor deles, só mudam folhas,
troncos e capim, e em outros pontos mudam materiais de fachada de casas
cujo empilhamento não mudou. A causa é a numeração sequencial das feições do
GeoJSON (`next_id`): com 74 projeções a mais emitidas, os ids das feições
seguintes deslocam, e o estilo dos prédios (`element.id`) e as árvores de
`landuse` (`element_rng(element.id)`) são sorteados por id. Ids estáveis
(camada + `objectid`) ficam para a próxima rodada: tornariam as
comparações entre versões limpas.

## 74. Ids estáveis no GeoJSON; cor das quadras dos condomínios pela ortofoto

### Ids estáveis

**O problema** (achado na validação do §73). As feições do GeoJSON recebiam
id de um contador das feições **emitidas**. O estilo dos prédios
(`buildings.rs`, hash de `element.id`) e as árvores de `landuse`
(`element_rng(element.id)`) são sorteados pelo id. Sempre que uma feição
deixava de ser emitida, ou passava a ser (no §73, 74 projeções a mais), os
ids de todas as seguintes deslocavam. Mudavam então materiais de fachada e
árvores em pontos do bairro sem relação com a mudança: casas da QI 3 do
Guará I com tijolo trocado por madeira, 4 árvores de rua novas sobre o
leito. Comparar duas versões do mundo misturava a mudança real com esse
ruído.

**Correção** (`geojson_provider.rs`). A feição do arquivo leva o id
`GEOJSON_ID_BASE + índice no arquivo`. As derivadas (cobertura e portão da
frente de lote, áreas e palmeiras do registro) numeram a partir do fim do
arquivo, contadas mesmo quando caem fora da caixa. O id só muda se o
arquivo de entrada mudar. Teste: `lot_envelope_is_replaced_by_complete_projections`
confere ids = índices, com uma projeção não emitida no meio.

**Custo.** Uma única vez, todos os estilos e as árvores sorteadas por id
mudam (v61 contra v60): `tronco_em_piso` 80 → 84, `buraco` 1.486 → 1.487,
`piso_flutuando` 231.828 → 231.817; piscinas e quadras iguais (69 de 70,
44 de 45).

### Cor das quadras

**Fonte.** O Google Maps (2026) fica deslocado até ~10 m do cadastro, e
quadras vizinhas (Resid. Park 6632 e Cond. Mediterrâneo 6021, a 10 m uma da
outra) aparecem no mesmo recorte: a leitura pelo centroide era ambígua. A
ortofoto do GDF de 2021 (0,5 m, `2021_50CM/ImageServer`) tem o mesmo
georreferenciamento do cadastro. Para cada uma das 49 quadras dos lotes do
registro, um recorte de 77 × 77 m com o contorno da feição sobreposto
(`quadra_cor.py`, scratchpad) e a mediana de cor dentro dele. A mediana
sozinha erra com sombra e tinta desbotada, e a decisão final foi feita
olhando cada recorte.

| Resultado | Quadras |
|---|---|
| cor registrada | **35**: verde 16, azul 10, laranja 3, vermelha 2 (mais a do Dolce Vitta, que já estava), concreto sem pintura 3, azul-claro 1 |
| fora | 13: na sombra das torres (3542, 8610, 3556, 3545, 2647, 7517), areia (5698, 3526, 6454: o padrão de vôlei de praia já é areia), campo sintético (3605: o padrão de futebol já é grama), contorno sobre outra coisa (3048, 2652, 2650) |

A quadra 2585 (Resid. Milão) aparece marrom-avermelhada na ortofoto de
2021, em parte na sombra. No Google Maps de 2026, está repintada de
azul-claro com bordas laranja, e vale a mais recente. Duas cores novas no
piso acrílico (`leisure.rs`): `light_blue` (concreto azul-claro) e `gray`
(concreto cinza-claro, para a quadra sem pintura). Teste:
`registry_court_colours_are_known`, que garante que toda cor do registro é
uma das desenhadas (um erro de digitação viraria o verde padrão).

**No mundo (v62).** Em até 25 pontos dentro de cada quadra com cor, o bloco
do topo foi conferido contra o esperado (`quadra_cor_check.py`). A cor
registrada é a maioria em 33 das 36 quadras. Nas outras 3 (2585, 2752 e
4836) ela aparece em 8 a 11 dos pontos, mas perde a contagem para as linhas
brancas da marcação (quadras pequenas) e para a borda fora da laje.

## Validação do §74

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test` (206
e 199, mais 2 ignorados). Gerações completas v61 (ids estáveis) e v62
(cores). Os defeitos do v62 são **idênticos** aos do v61 (`buraco` 1.487,
`agua_flutuando` 0, `piso_flutuando` 231.817, `tronco_em_piso` 84):
mudar o piso de 36 quadras não mexeu em mais nada do bairro, o que antes
dos ids estáveis não acontecia. Piscinas e quadras: 69 de 70 e 44 de 45,
como no v60.

## 75. Pendências do §73–§74; parquinhos e quadras dos condomínios pela imagem aérea

### Piscinas em anel: a relação de lazer que nunca chegava ao gerador

A piscina 2361 do Ilhas Maurício saía como grama. No cadastro, ela é um
polígono **com furo**: um canal estreito de 27 m² em volta de uma ilha de
jardim. No OSM, é a relação multipolígono 21268455. O despacho de relações
(`data_processing.rs`) só mandava ao `leisure.rs` as de `leisure=park`, e o
`generate_leisure_from_relation` só tratava parque, jardim, quadra e pista.
Nenhuma piscina com furo era desenhada: são 3 no cadastro, e mais uma pista
de corrida com o campo no meio no OSM (as 4 relações de lazer com furo do
recorte).

**Correção.** Toda relação com `leisure` vai para o `leisure.rs`, que
aceita `swimming_pool` e preenche o anel externo **menos** os furos
(`scanline_fill_complex`). Antes, o furo era ignorado e a ilha virava
piscina, ou o campo virava pista. No recorte do Ilhas Maurício, piscinas de
29 para 30 de 30. No caso da pista, a vista de cima não muda: o anel já saía
pelo próprio way externo.

### Envoltórias sem CIU: mais dois monólitos sobre quadras

As quadras 3058 e 6447 (QI 25) ficavam sob o telhado de torres. A ortofoto
mostra as duas **descobertas**, entre duas lâminas; a 3058 é uma quadra
cor de areia. Por cima delas estavam as envoltórias 35245 e 35251 (8
pavimentos, geometria aproximada), que não têm `ed_ciu` no cadastro. Sem
o CIU, a envoltória nunca encontrava as projeções do próprio lote (`pv_ciu`
00152I2B0795 e 0797, duas lâminas de 7 pavimentos cada) e ficava como um
bloco maciço do tamanho do lote.

**Correção** (`plan_projections`). Edificação sem `ed_ciu` (338 no Guará)
recebe o CIU mais frequente entre as projeções que caem dentro dela. Sem
projeção dentro, recebe o do lote que contém o seu centroide (159 caem num
lote, e 51 desses lotes têm projeções). A primeira versão só usava o lote
do centroide e errou a 35251: o centroide dela cai no lote do Cond.
Sargento Wolf, mas as duas lâminas dentro dela são do lote 0797. No v63 a
quadra 6447 continuava sob o bloco maciço; com as projeções decidindo, no
v64 a torre real aparece e o chão em volta fica aberto (vista aérea antes e
depois). Envoltórias substituídas: 368 (v62) → 391 (v63, lote do centroide)
→ **394** (v64, projeções); edificações reduzidas ao térreo: 6.679 → 6.684.
Testes: `envelope_without_ciu_takes_the_lot_ciu` e
`envelope_without_ciu_follows_its_projections`.

### A mureta da piscina e o `piso_flutuando`

Entre v56 e v62, `piso_flutuando` subiu 92. Comparando as posições, 485
colunas apareceram e 404 sumiram. Das novas, 169 são de concreto branco, e
só 19 delas ficam ao lado de água: a mureta posta onde a laje acaba,
pendurada no ar. As outras ~150 são telhados brancos que mudaram com a
troca única de estilos dos ids estáveis (§74), sem defeito de geometria.

**Correção.** Se um vizinho da célula de piscina não tem nada na cota da
água nem embaixo dela, a laje acaba ali, e a **própria célula** vira a
borda de concreto. A mureta só vai onde há apoio.

### Parquinhos e quadras: levantamento pela imagem do Google Maps

O OSM não tem nenhum parquinho, churrasqueira ou salão nos 270 lotes do
registro (só as 69 piscinas e 3 quadras). O cadastro também não: 2
telheiros nos lotes. A ortofoto de 0,5 m mostra quadras e piscinas, mas não
brinquedos. A fonte foi a imagem de satélite do Google Maps (2026), mais
nítida.

**Método.**
1. Print em zoom 20 (`@lat,lon,20z`), com 156.543 × cos(lat) / 2²⁰ ≈
   0,144 m por pixel, conferido na barra de escala (10 m ≈ 68 px).
2. O cadastro (lotes do registro, piscinas, quadras) é desenhado por cima
   do print (`g_ov_all.py`), e o deslocamento da imagem é medido pelas
   quadras e piscinas do próprio lote. Ficou entre −30 e −50 px em x e
   0 a −15 px em y (4 a 7 m), variando de lote para lote.
3. Os itens são marcados em pixels e convertidos para lon/lat com o
   deslocamento local (`g_overlay.py --ll`).

Cuidado: a imagem do Google não é ortorretificada nos prédios. As torres
"deitam" sobre o miolo, e as quadras 6021 e 8610 do Mediterrâneo ficam sob
o telhado inclinado da torre na imagem. Para elas, vale a ortofoto.

**Resultado** (Guará II, QI 23 a 33, 13 condomínios alterados):

| Condomínio | Achado |
|---|---|
| QI 23 Lote 9/11 (Belize) | parquinho de piso emborrachado azul-esverdeado com brinquedo e caixa de areia |
| QI 23 Lote 3 (Milão) | a quadra 2585 do cadastro (marrom em 2021) é hoje um **parquinho** de piso cinza-escuro com escorregador; a quadra azul-clara com fundos laranja foi construída ao lado, sem feição no cadastro |
| QI 23 Lote 8 (Monte Carlo) | quadra 3590 repintada: verde e azul com garrafões vermelhos |
| QI 25 Lote 4 (Guará Master) | parquinho azul-esverdeado com brinquedo laranja ao longo da torre |
| QI 27 Lote 1 (Via Blanc) | brinquedos pequenos junto à piscina (leitura incerta, anotada) |
| QI 27 Lote 10 (Jornalistas) | a quadra verde 7931 é hoje terra vermelha com meio-fio: **saibro** |
| QI 29 (Superquadra Atlântica) | parquinho com brinquedos vermelhos entre as torres |
| QI 31 Lote 7 (Renato de Sá Jr.) | parquinho em **placas coloridas** junto à rua |
| QI 31 Lote 9 (Rio Verde) | quadra 3547 azul com borda vermelha (rosada em 2021) |
| QI 31 Lote 10 (Uruguaiana) | quadra 4740 azul (verde em 2021) e parquinho verde com brinquedos laranja |
| QI 31 Lote 11 (Rio Negro) | quadra 3545 verde; uma segunda quadra, cinza com borda vermelha, sem feição no cadastro |
| QI 31 Lotes 5 e 13 (Tapajós, Rio Branco) | quadras 2650 e 2647 verdes (na sombra em 2021) |

Sem parquinho visível: Plaza, Monalisa, Aeronáutica, Guará Nobre, Resid.
Park, Mediterrâneo, Garden, Via Verano, Jardins do Guará, Regional, Up
Life, Vila Calábria e o miolo do Prime (piscinas, quadras e uma praça
circular). Os parquinhos de casa e de quadra pública fora dos lotes não
entram no registro.

**Registro** (`condominios.rs`).
- Item de lazer `quadra` (polígono, cor, esporte), para quadra construída
  depois da restituição.
- Campo `uso: "parquinho"` na quadra do cadastro (a feição vira
  `leisure=playground` de piso emborrachado).
- Cor `saibro` (terra batida, `surface=clay`).
- Pisos de parquinho `teal` (concreto ciano) e `multicor` (placas de 2 × 2
  com cor por hash da placa, estável entre gerações).
- O teste `registry_court_colours_are_known` cobre as cores dos itens novos.

**O parquinho no mundo** (`leisure.rs`). O sorteio de brinquedo por bloco
do parquinho genérico (13 casos em 5.000) dava ~0,2 brinquedo num parquinho
de condomínio de 40 m². O parquinho do registro ganha um conjunto no eixo do
polígono (`parquinho_condominio`):
- uma torre 2 × 2 com postes de ferro, plataforma amarela, cobertura
  vermelha e escorregador;
- quando há comprimento, um balanço de dois assentos em correntes.

Como as quadras, o parquinho de condomínio dentro de uma planta construída
vai para a laje descoberta, com o conjunto na cota dela.

## Validação do §75

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test` (208
e 201, mais 2 ignorados). Recortes do Ilhas Maurício e da pista de corrida;
gerações completas v63 e v64.

| | v62 | v64 |
|---|---|---|
| piscinas dos lotes do registro | 69 de 70 | **70 de 70** |
| quadras dos lotes do registro | 44 de 45 | 44 de 45 (a que falta é a 2585, hoje parquinho, como registrado) |
| envoltórias substituídas | 368 | 394 |
| `buraco` | 1.487 | 1.487 |
| `agua_flutuando` | 0 | 0 |
| `piso_flutuando` | 231.817 | 231.882 |
| `tronco_em_piso` | 84 | 84 |

Entre v63 e v64 apareceram só 3 posições de `piso_flutuando`, todas no
lote da 35251: são a travessa da trave da quadra 6447, agora desenhada a
céu aberto (concreto branco 2 blocos acima do piso, entre os postes). O
medidor também conta como "flutuante" a laje do térreo dos lotes cuja
envoltória virou térreo mais projeções (miolo vazio sob a laje plana), o
que explica a subida de v62 para v63. As cores das quadras com registro:
32 de 38 com a cor majoritária; nas outras 6 a cor está presente, mas as
linhas brancas de quadras pequenas ganham a contagem. Os 8 parquinhos do
registro têm piso e conjunto (torre, escorregador e balanço) no mundo
(`lazer_itens_check.py`).

## 76. Pendências do §75: o piso urbano sob a quadra, SGCV e SMAS, solários com guarda-sóis

### O medidor de cor e a quadra 4836

O `quadra_cor_check.py` contava o bloco do topo, e as linhas brancas das
quadras pequenas ganhavam a contagem. Agora o piso é o bloco mais alto que
não é marcação nem equipamento (linha branca, alambrado, faixa lateral
cinza, garrafão laranja), salvo quando é a própria cor registrada: 37 de 38
quadras com a cor certa.

A que sobrou, 4836 (Prime Residence), tinha **metade do piso em pedra**.
Ali o lote tem o piso urbano (`POLISHED_ANDESITE`) no chão, e o
preenchimento da quadra trata esse piso como bloqueio (para não pintar
calçada) e só sobrescreve grama, terra, areia, pedra, cascalho e podzol.
Para a piscina isso já tinha sido resolvido (§73). Para quadra, parquinho e
solário **de condomínio** (com a marca do registro), o piso urbano do lote
agora também não bloqueia e é sobrescrito. Fora dos lotes do registro, o
bloqueio continua protegendo as calçadas. No recorte do Prime, as quadras
4836, 3043, 3549 e 3550 ficam inteiras na cor e a 7517 inteira em grama.

### SGCV e SMAS

O Google Maps trava sobre as torres do SGCV, também numa aba nova (o
navegador deixou de responder à captura de tela), e depois parou de
responder também na QI 27 e no Street View. O levantamento desses lotes foi
feito na ortofoto de 2021 (0,5 m) com o contorno do cadastro:

- **Ilhas Maurício:** piso emborrachado vermelho, de contorno curvo, ao sul
  da quadra 6259. Aparece também no recorte do Prime vizinho, na mesma
  posição. É um parquinho; os brinquedos não se veem a 0,5 m, e o conjunto
  padrão do §75 é usado.
- **Prime Residence:** piscinas, quadras e uma praça circular de pedra;
  nenhum parquinho visível na ortofoto nem na imagem do Google de antes do
  travamento.
- **Living Superquadras:** a piscina grande, a fonte circular da entrada e
  as quadras na faixa sul; nenhum parquinho distinguível.
- **Via Blanc:** a leitura do §75 continua incerta. Na ortofoto, o ponto
  cai na sombra da torre, junto à piscina, e o Google Maps não respondeu
  para um zoom 21.

### Solário com guarda-sóis

O terraço do Guará Master (QI 25 Lote 4), relido no print salvo em escala
3×, tem piso de pedra clara e **quatro guarda-sóis laranja**. A primeira
leitura contou oito: cada guarda-sol aparece com a sombra escura ao lado,
e as sombras tinham sido contadas como guarda-sóis escuros.

**Registro** (`condominios.rs`). Item `deck`: polígono, `piso` (`madeira`
ou `pedra`), `guarda_sois` e `cores`. Vira `leisure=sunbathing` (a tag de
solário do OSM), com a mesma precedência das piscinas e quadras.

**Mundo** (`leisure.rs`, `guarda_sois`).
- O piso é de abeto (deque) ou de pedra lisa, na laje quando o solário está
  sobre o embasamento.
- Os guarda-sóis têm haste de cerca de carvalho (2 blocos) e copa de lã
  3 × 3 nas cores registradas, distribuídos no eixo do polígono, em duas
  fileiras quando o solário é largo.
- No recorte da QI 25, o solário fica na laje (cota −54), com as 4 hastes e
  as 36 copas de lã laranja.

**Não feito.** As pérgolas de madeira do terraço do Resid. Essencial ficam
sobre o pódio (o topo dele está a 15 blocos). A pérgola do registro (§67)
assenta os pilaretes no chão, e uma pérgola no pódio teria os pilaretes
atravessando a garagem. Fica para quando a pérgola souber subir à laje.

## Validação do §76

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test` (208
e 201, mais 2 ignorados; o teste de cores do registro cobre as copas dos
guarda-sóis). Recortes do Prime e da QI 25; geração completa v65:

| | v64 | v65 |
|---|---|---|
| piscinas dos lotes do registro | 70 de 70 | 70 de 70 |
| quadras dos lotes do registro | 44 de 45 | 44 de 45 (a 2585 é parquinho) |
| quadras com a cor registrada | 32 de 38 (medidor antigo) | **38 de 38** |
| piso da quadra nova do Milão | 300 colunas | 425 |
| piso do parquinho do Uruguaiana | 172 colunas | 293 |
| defeitos (`buraco`, `agua_flutuando`, `piso_flutuando`, `tronco_em_piso`) | 1.487, 0, 231.882, 84 | **idênticos** |

Os 9 parquinhos do registro (com o do Ilhas Maurício) têm piso e conjunto
no mundo.

## 77. Pérgola no pódio, espelhos d'água, parquinhos do SGCV/SMAS; janelas pela planta

### Pendências do §76

**Pérgola no pódio** (`leisure.rs`, `pergola_na_laje`). A pérgola de
polígono do registro vira `leisure=pergola` e é desenhada pelo lazer, depois
dos prédios. A cota sai **uma vez**, no centro do polígono, antes de
qualquer escrita: medida coluna a coluna, a cobertura da própria pérgola
escondia a laje das colunas seguintes. Ela tem pilaretes de madeira nos
cantos e a cada 3 blocos do contorno, e ripas alternadas a 4 blocos do piso,
sobre a laje quando há embasamento. A pérgola redonda (centro e diâmetro, a
do Dolce Vitta) continua como antes. No Resid. Essencial, a pérgola de ripas
do terraço (Google Maps, print do §75 relido em 3×) fica sobre o pódio: topo
em −47, pilaretes de −46 a −44, ripas em −43, nada atravessando a garagem.

**Via Blanc.** No zoom 21 (com o navegador de volta), o "parquinho incerto"
do §75 é a **piscina** 43208 na sombra da torre, com objetos vermelho e
azuis na borda (mobiliário, boia). O item foi retirado do registro, e a
fonte ficou anotada com a revisão.

**SGCV e SMAS, de novo no Google Maps.** O Maps voltou a responder (zoom 19
e 21). Achados:
- **Living Superquadras:** um parquinho grande, de cerca de 27 × 14 m, com
  piso emborrachado verde-escuro e placas vermelhas sob três torres de
  brinquedo, no pátio a noroeste da piscina. Na ortofoto ele está na sombra,
  e por isso não tinha sido visto. Há também **dois espelhos d'água**
  alongados, com borda de cerca viva, nas ruas internas.
- **Ilhas Maurício:** um **segundo** parquinho, a nordeste da piscina: um
  caminho emborrachado vermelho ligando dois círculos amarelos, com
  brinquedos no gramado ao lado. O primeiro, ao sul da quadra 6259, foi
  confirmado no zoom 19.
- **Prime Residence:** piscinas e quadras; nenhum parquinho.

**Fontes de imagem diferentes por zoom.** O Maps troca a imagem com o zoom:
no zoom 19, Airbus/Maxar; no zoom 21, Vexcel. Cada uma tem o seu
deslocamento em relação ao cadastro. No Living, a imagem do zoom 19 está
cerca de 13 m a oeste (quadra 3605: −45 px); a do zoom 21 está cerca de 3 m
(piscina 26445 do Ilhas: −40, −8 px). Cada item foi convertido com o
deslocamento medido na própria imagem, e o parquinho do Living (sem feição
do cadastro no print) foi conferido na ortofoto: o polígono cabe no pátio
entre o gramado e a calçada curva. Os scripts de sobreposição (`g_ov_all.py`
e `g_overlay.py`) aceitam o zoom (`Z=19|20|21`).

**Espelho d'água** (`leisure.rs`, `generate_espelho_dagua`). Item `espelho`
do registro, com a tag do OSM `natural=water` + `water=reflecting_pool`. O
`natural.rs` não pinta água sobre o piso urbano do lote, então o espelho tem
um despacho próprio: lâmina de um bloco sobre fundo de pedra e cerca viva
(azaleia) no contorno. No recorte do Living, a água preenche quase todo o
polígono. Na borda leste, o leito e o meio-fio da rua interna (desenhados
antes, com precedência) ocupam o contorno e a cerca viva não sai: no mundo
a rua passa um pouco mais perto do que na imagem.

### Janelas pela planta

**O que havia.** Toda parede de prédio "regular" tinha o mesmo padrão: vão
de 3 × 2 blocks (≈ 2,3 × 1,7 m) a cada 6 blocos, nos pavimentos acima do
térreo. Nos blocos do Guará I (Street View, QI 7 Bl G, 06/2024) as janelas
são menores, aos pares ou isoladas, seguindo os cômodos, e a caixa de escada
tem uma janela estreita. O interior desses prédios já tinha o andar-tipo
documentado (`bloco_residencial`, §71–§72), mas a fachada o ignorava.

**Correção.** Para os prédios de apartamentos do registro (os mesmos que
recebem o andar-tipo), a fachada lê a planta. Para cada coluna da parede
externa (`janela_da_fachada`), olha-se o que está 0,9 m para dentro, e o
vão é centrado na frente do cômodo, limitada à parede externa:

| Atrás da fachada | Vão |
|---|---|
| sala | largo, 3 blocos |
| quarto, cozinha | médio, 2 blocos (1 quando o cômodo é estreito) |
| serviço, dependência, escada do bloco | estreito, 1 bloco |
| banheiro | basculante: 1 bloco, só na fiada de cima |
| circulação, parede interna, núcleo da torre | parede cega |
| empena do bloco baixo | cega (como nos blocos do Guará I) |

O vão deixa meio bloco de parede de cada lado. Num cômodo de largura par,
as duas colunas do meio ficam a meio bloco do centro, e por isso o teste do
centro tem uma folga de ¼ de bloco. No térreo do bloco baixo continua o
padrão anterior (pilotis, portaria, lojas). Na torre, a planta vale em
todos os pavimentos. A janela em faixa observada (`janelas=faixa`, 68
condomínios) continua com precedência.

**Testes.**
- `fachada_do_bloco_segue_a_planta`: bloco de 40 × 14,2 m, com, em cada
  fachada comprida, 4 salas, 8 quartos e as 2 janelas estreitas das
  escadas; empenas cegas; frente e fundos iguais (cada apartamento tem a sua
  faixa de fachada). A sequência é
  `--M--M--LLL--e--LLLL-MM--M--MM-MM-LLLL--e--LLL--M--M--`.
- `fachada_da_torre_tem_vaos_nas_quatro_faces`: lâmina de 40,3 × 19,1 m.

Erros de percurso, pegos pelo teste:
1. o vão de 2 blocos não cabia nos quartos de 2 a 3 blocos (ficavam sem
   janela);
2. o alcance do cômodo media um passo a menos;
3. a busca do vão passava da parede externa (a planta é uma fórmula sem
   borda), o que deslocava o centro do quarto da ponta para fora do prédio.

**Comparação com o Street View: o campo de visão.** O `render_view.py`
recebe o campo de visão **horizontal**, mas o parâmetro `y` da URL do
Street View é o **vertical**. Com 90° vertical numa tela de 1366 × 647, o
horizontal é 129°. Comparando com 90° horizontal, os prédios do mundo
pareciam 2 a 3 vezes maiores e "mais perto" do que na foto. Na QI 7, isso
chegou a sugerir um bloco fora do lugar, mas a ortofoto e o cadastro
confirmaram a posição. Com 129°, a vista da QI 25 casa com a foto: o bloco
comprido à esquerda, a ponta da torre no centro e a torre à direita, em
tamanhos comparáveis.

**A cor das faixas nas prumadas dos vãos.** Na ponta da torre do Guará
Master (QI 25), a foto mostra duas colunas largas vermelhas e recuadas (as
varandas empilhadas), com as janelas dentro, entre panos brancos cegos. O
mundo desenhava 7 faixas finas laranja, porque a faixa do registro
(`cor_faixas`, §70) é periódica (`FACADE_BAND_PERIOD`). Quando o prédio tem
janelas pela planta, a cor da faixa vai para a **prumada dos vãos**: a
coluna do vão e a vizinha de cada lado, do 1º pavimento ao topo, laje
incluída. Sem planta, ou com janela em faixa, continua periódica. No recorte
da QI 25, a ponta da torre passa a ter as colunas laranja em volta das
pilhas de janelas, entre panos brancos, como na foto. A torre vizinha tem
as colunas azuis do registro.

**O navegador.** As "travadas" do Google Maps sobre o SGCV (§76) e as do
Street View não têm a ver com o lugar: o navegador roda na máquina do
usuário (não no servidor da geração), deixa de responder à captura de tela
por alguns minutos, até em páginas simples, e volta sozinho. A primeira
hipótese, a CPU saturada pela geração, foi descartada: com o Chrome travado,
a carga do servidor estava em 0,2. O SGCV abriu normalmente depois.

## Validação do §77

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test` (210
e 203, mais 2 ignorados; novos: `fachada_do_bloco_segue_a_planta`,
`fachada_da_torre_tem_vaos_nas_quatro_faces`, e as asserções de pérgola,
espelho e solário em `extra_areas`). Recortes do Essencial, do Living, da
QI 7 e da QI 25; gerações completas v66, v67 e v68:

| | v65 | v68 |
|---|---|---|
| piscinas dos lotes do registro | 70 de 70 | 70 de 70 |
| quadras dos lotes do registro | 44 de 45 | 44 de 45 |
| quadras com a cor registrada | 38 de 38 | 38 de 38 |
| parquinhos do registro no mundo | 9 | 11 (−1 Via Blanc, +1 Living, +1 Ilhas Maurício) |
| defeitos (`buraco`, `agua_flutuando`, `piso_flutuando`, `tronco_em_piso`) | 1.487, 0, 231.882, 84 | **idênticos** |

As fachadas pela planta não mexem em geometria (só no bloco de cada coluna
da parede), e os defeitos não mudaram. A comparação visual foi feita na QI
7 (bloco do Guará I, vista aérea antes e depois) e na QI 25 (vista do
Street View com 129°, antes e depois).

## 78. A faixa colorida: nos vãos ou nos panos cegos; varandas na sala

**O erro do §77.** A regra "cor da faixa na prumada dos vãos" veio da ponta
da torre do Guará Master. No Edifício Riachuelo (QE 2 Bl I, Street View
06/2026) é o inverso: as baias brancas têm as janelas e as sacadas de
gradil, e as faixas terracota são **panos cegos** de ~3 m entre elas. Com a
regra do §77, a fachada do Riachuelo saía quase toda terracota.

**Correção.** O registro diz o que a faixa é (`torres.faixas_em`): `vaos`
(Guará Master) ou `cegas` (Riachuelo). Com planta e com a observação, a cor
vai para a prumada dos vãos ou para a parede longe deles. Sem observação, a
faixa volta a ser periódica, como antes do §77: os outros 92 condomínios
com `cor_faixas` não tiveram esse ponto conferido. Tag
`pincelism:faixas_em`; teste em `towers_shops_and_portico_get_their_tags`.

**Varandas.** `generate_tower_balconies` punha a varanda num período fixo,
que com as janelas pela planta caía diante de parede cega. Com planta, a
varanda fica na frente do vão da sala. O Riachuelo ganhou
`varandas: grade` no registro.

**Verificação.** Recortes da QI 2 e da QI 25, renderizados do ponto do
Street View com 129°: no Riachuelo, as baias brancas com janelas e sacadas
entre panos terracota; no Guará Master, as colunas vermelhas nos vãos. Os
panos cegos do Riachuelo saem mais estreitos que os ~3 m reais, porque a
planta deixa pouco trecho cego. `cargo test` 210 e 203. Geração completa v69:
piscinas 70 de 70, quadras 44 de 45, defeitos idênticos aos do v68 (1.487,
0, 231.882, 84).

**Pendências registradas.**
- Térreo dos blocos do Guará I: só muda onde houver observação (55 com
  pilotis no registro).
- Blocos de 31 m: o modelo de 2 escadas fica, ver §73. Uma escada central
  com 4 unidades daria ~96 m², longe da mediana de 48 m².
- **Grades** (próxima rodada): as fontes do registro já citam a cor da
  grade de cerca de 70 condomínios (marrom 15, vermelha 13, branca ~16,
  verde ~14, azul 9, bege 3). O `barriers.rs` desenha toda grade do cadastro
  em barras de ferro escuras. O mundo declara DataVersion 4189 (1.21.4), que
  tem `pale_oak_fence` para a grade branca.

## 79. Muros e grades: o material do cadastro e a cor observada da grade

### O cadastro já dizia o que é muro

**O que havia.** Toda feição da camada Cercas e Muros (46.026 no Guará) virava
`barrier=fence` sem tipo e era desenhada como grade de ferro de 2 blocos. O
cadastro tem o material (`cm_mat`, domínio publicado no serviço:
ALVENARIA, CONCRETO, MADEIRA, METAL, METAL E CONCRETO, NÃO APLICÁVEL,
OUTROS) e um tipo (`cm_tipo`, 1 a 5, sem domínio publicado), e nenhum dos
dois era lido. No Guará:

| `cm_tipo` | `cm_mat` | trechos | leitura |
|---|---|---|---|
| 4 | CONCRETO | 28.256 | muro (de casa, sobretudo) |
| 2 | METAL | 11.927 | grade |
| 1 | METAL | 1.743 | portão (trechos de 3 a 4 m) |
| 1 | NÃO APLICÁVEL | 2.032 | geometria aproximada (`cm_geom_apr` 1) |
| 5 | OUTROS / METAL / MADEIRA | 1.062 / 797 / 116 | outros |
| 3 | CONCRETO | 82 | concreto (não conferido) |

**Conferência no Street View.**
- Da QI 7, a grade cinza de metal na frente do Bl G é a feição 1027040
  (tipo 2, METAL, a 13 m do ponto da foto).
- Da QE 2, a grade branca do Riachuelo é a 1029286 (tipo 2, METAL, 50 m), e
  os trechos de concreto a 8–19 m são os muros de alvenaria das casas da
  esquina.
- Na QE 32 Conjunto B, um trecho tipo 1 de METAL com 3 m é o portão de
  grade da garagem de uma casa.

Ou seja, **28 mil trechos de muro** apareciam como grade vazada: as casas do
Guará ficavam "abertas" para a rua.

**Correção** (`geojson_provider.rs`).
- CONCRETO, ALVENARIA e METAL E CONCRETO viram `barrier=wall`, de reboco
  (`material=plaster`, concreto branco com o desgaste de sempre), com 2 m.
  São marcados `gdf:muro`, e esse muro não ganha a concertina que o gerador
  punha em todo muro "de segurança": o cadastro não registra cerca
  elétrica (`cm_elet` = 0 em todos os trechos).
- METAL vira `fence_type=railing`.
- MADEIRA vira `fence_type=wood`.
- O resto continua cerca genérica.

A cor do muro não está no cadastro e continua branca.

### A cor da grade dos condomínios

As leituras do Street View das rodadas anteriores (§68–§70) já registravam
nas fontes a cor da grade de muitos condomínios. Elas foram extraídas com
uma regra estrita: a cor tem de qualificar "grade" ou "gradil"
diretamente. Ficaram de fora, por exemplo, "portão de grade marrom" (só o
portão), "pilares pretos atrás da grade" (a cor é dos pilares) e "muro
branco e grade" (a cor é do muro). Mapeamento: "escura" → preto,
"marrom-avermelhada" e "vinho" → vermelho. Resultado: **77 condomínios**
com `gradil.cor`, sem conflito entre fontes (branca 16, marrom 15,
vermelha 14, verde 14, azul 9, preta 5, bege 3, cinza 1). A frase de origem
foi anotada em cada um.

**Qual grade é do condomínio.** A camada de cercas não tem CIU. No Guará I,
o "lote" do bloco é a projeção do prédio, e a grade cerca a área verde em
volta, fora do lote: a do Riachuelo fica a 5,1 m dele. Com uma tolerância
de 1,5 m da divisa, nenhuma grade do Guará I pegava a cor. A regra
(`condominios::railing_colours`) dá a grade de metal ao lote **mais
próximo** do ponto médio dela, se esse lote for do registro, tiver cor e
estiver a até 12 m. A grade de casa fica na divisa do próprio lote
(distância ≈ 0) e não pega a cor do condomínio vizinho. Simulação no
cadastro inteiro (a mesma regra em Python):
- 399 trechos de grade coloridos;
- **75 dos 77 condomínios**: Belize e QE 38 Bl A não têm grade de metal
  traçada perto;
- distância mediana de 4 m, 90 % a menos de 8,7 m.

**No mundo** (`barriers.rs`). A grade colorida tem mureta de pedra e as
barras na cor, desenhadas com cercas de madeira sem conexão: cada bloco é
um montante fino, e a fileira deles lê como as barras do gradil.
- branca: carvalho-pálido (`pale_oak_fence`, 1.21.4; o mundo declara
  DataVersion 4189);
- marrom: carvalho-escuro;
- vermelha: mangue;
- verde e azul: distorcida (aproximação: o jogo não tem cerca verde nem
  azul);
- bege: bétula;
- preta e cinza: barras de ferro.

As quatro cercas novas entraram na tabela de blocos (ids 280 a 283).

**Teste.**
- `railing_colours_reach_the_lot_fences`: grade na área verde do bloco
  (4 m fora do lote) e dentro dele recebem a cor; muro de concreto, grade
  na divisa da casa vizinha e grade longe, não; toda cor do registro é
  desenhável.
- `translate_attributes`: muro, grade e madeira.

**Verificação.** Recorte da QE 2, do ponto do Street View do Riachuelo:
- a grade da frente sai branca, como na foto;
- na rua da esquina, os muros das casas saem contínuos e claros, no lugar
  das grades vazadas.

## Validação do §79

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test` (211
e 204, mais 2 ignorados). Recorte da QE 2; geração completa v70:

| | v69 | v70 |
|---|---|---|
| piscinas / quadras dos lotes do registro | 70/70, 44/45 | 70/70, 44/45 |
| `buraco` | 1.487 | 1.477 |
| `agua_flutuando` | 0 | 0 |
| `piso_flutuando` | 231.882 | 231.873 |
| `tronco_em_piso` | 84 | 85 |

**Pendências.**
- A cor dos muros (o cadastro não a traz).
- Os trechos `cm_tipo` 5 OUTROS e 3 CONCRETO não foram conferidos no Street
  View.
- A grade verde e a azul usam a mesma cerca (distorcida), por falta de
  bloco melhor.

## 80. Jardins e palmeiras: a palmeira que era acácia, palmeiras na frente dos blocos

**O que o cadastro diz da vegetação.** A camada Jardins (4.647 feições) tem
os mesmos atributos em todas (vegetação cultivada, rasteira, ornamental,
"Flores"), e a Massa Arbórea (3.145) só tem a geometria. Fora o polígono,
não há dado de espécie ou porte. A fonte para a vegetação dos condomínios é
a observação do registro.

**Palmeiras observadas.** As leituras do Street View registram palmeiras em
39 condomínios ("palmeiras e grade", "jardim com palmeiras na frente",
"gradil e palmeiras na frente"). Em 38 elas estão na frente do lote. No
Dolce Vitta elas estão na praça central, já tratada no §67. Os 38 ganharam
`palmeiras_no_jardim`, com a frase de origem anotada.

**Onde plantar.** A primeira regra plantava as palmeiras nos jardins do
cadastro ligados ao lote (lote mais próximo a até 12 m, como nas grades,
§79). Só 5 dos 38 condomínios têm jardim do cadastro a essa distância: os
jardins da camada são sobretudo públicos (canteiros, praças), e o jardim da
frente do bloco está dentro da área verde não mapeada. As fontes, porém,
põem as palmeiras junto da grade da frente. A regra final
(`condominios::garden_palms`) planta ao longo da grade de metal do lote que
**dá para uma via** (ponto médio a até 15 m de um eixo de `arruamento`), a
2 m para dentro do lote, uma a cada 8 m nos trechos de pelo menos 6 m
(Riachuelo: palmeiras a 8–10 m umas das outras). Os jardins do cadastro do
lote também recebem as suas, no eixo comprido. Simulação no cadastro: 28
dos 38 condomínios, 173 palmeiras (1 a 21 por condomínio). Os 10 restantes
não têm grade de metal traçada de frente para uma via. A posição de cada
palmeira não é observada, só a presença e o lado da grade.

**A palmeira que era acácia.** O nó `natural=tree` com
`species=palmeira` (as palmeiras da praça do Dolce Vitta, §67, e agora
estas) passa por `natural.rs`, cuja lista de espécies não conhecia
palmeira. A lista ficava vazia e o gerador punha uma **acácia**. Agora
palmeira, buriti e *Mauritia* usam o porte de palmeira (`TreeType::Buriti`,
tronco de 12 blocos). Na vista do Street View do Riachuelo, as palmeiras
altas ficam atrás do gradil branco e chegam aos últimos pavimentos, como na
foto.

**O canteiro.** Na QELC QE 2 Bl A8 (Street View, 06/2024: gradil branco,
gramado e palmeiras entre a grade e o bloco), as palmeiras não saíam. A
muda só pega em solo natural, e a faixa entre a grade e o bloco é o piso
urbano do lote (`POLISHED_ANDESITE`) no mundo. A árvore de condomínio (com
a marca do registro) agora troca esse piso por grama na coluna do tronco
antes de plantar. No recorte da QELC, a palmeira sai atrás do gradil
branco, sobre o canteiro.

**Teste.** `garden_palms_follow_the_lot_gardens`: jardim de 32 m do lote →
4 palmeiras; jardim de casa vizinha → nenhuma; grade de 17 m de frente para
a via → 2 palmeiras, a 2 m para dentro; a mesma grade sem via perto →
nenhuma.

## Validação do §80

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test` (212
e 205, mais 2 ignorados). Recortes da QE 2 (Riachuelo) e da QELC QE 2 (Bl
A8); gerações completas v71 e v72.
- Troncos de palmeira (colunas de `jungle_log`) a até 20 m dos lotes com
  `palmeiras_no_jardim`: **33 dos 38 condomínios**, 216 colunas (a
  simulação no cadastro previa 28 condomínios pela grade, mais os jardins
  do cadastro).
- Defeitos do v72 iguais aos do v70 (`buraco` 1.477, `agua_flutuando` 0,
  `piso_flutuando` 231.873, `tronco_em_piso` 85).

## 81. Cercas do tipo 5; palmeiras dos lotes sem grade; o Polo de Modas e a QE 40

### O `cm_tipo` 5

O §79 deixou o tipo 5 sem conferir (1.062 OUTROS, 797 METAL, 116
MADEIRA). No Street View:
- OUTROS 967693 (27 m, Setor de Mansões IAPI): uma **cerca viva** de ~3 m;
- OUTROS 1065655 (15 m, QE 2): uma **sebe baixa** (~0,7 m) na frente de
  uma casa;
- METAL 1065404 (27 m, SOF Sul): **alambrado de arame**, com montante verde
  no mato de um lote vago.

Na ortofoto, numa amostra de 25 trechos de cada grupo, os de tipo 5 são os
mais verdes (METAL 0,53 da linha sobre vegetação, OUTROS 0,35; o muro de
concreto, 0,09). A amostra não separa sozinha a sebe da grade coberta de
trepadeira, mas confirma a diferença.

**Correção** (`geojson_provider.rs`): tipo 5 OUTROS vira `barrier=hedge`
(cerca viva, 1,5 m); tipo 5 METAL vira alambrado (`chain_link`, 2 m). O
alambrado não entra na cor da grade nem nas palmeiras dos condomínios
(`grade_de_metal`). O tipo 1 METAL, trechos de 3 a 4 m, é o portão (QE 32,
§79) e continua grade. O tipo 3 (82 trechos de concreto) continua muro,
sem conferir.

### Palmeiras dos lotes sem grade de frente

No v72, 5 dos 38 condomínios com palmeiras observadas não tinham nenhuma.
Na contagem por condomínio, eram 8 (QE 7 Bl L, QE 2 Bl B, QE 18 Bl I,
Ilhas Maurício, Rio Negro, Plínio Cantanhede, Jardins Life, Belize): sem
grade de metal traçada de frente para uma via e sem jardim do cadastro.
Para esses, as palmeiras vão ao longo da divisa do lote que dá para uma via
(ponto médio a até 20 m de um eixo), a cada 8 m. No lote-projeção (as
edificações cobrem ≥ 80 % do lote: o bloco do Guará I) ficam 3 m para fora,
na área verde; no lote de verdade (Guará II), 2 m para dentro.

**O canteiro e a calçada.** O canteiro do §80 trocava o piso urbano por
grama sob a palmeira. O mesmo andesito é a calçada, e uma palmeira de
fallback poderia ir parar na calçada. O canteiro passou a exigir chão que
não seja de via (`is_road_written_surface`). No v73 isso derrubou palmeiras
que existiam (QELC QE 2 A8, B11, A10, Hapoma). Na QELC a calçada do
cadastro é pintada até o prédio, então a faixa atrás da grade, que na foto
é gramado, contava como via. A palmeira plantada **dentro da grade**
(`pincelism:dentro_da_grade`) tem chão do lote por construção e faz o
canteiro de qualquer forma. Só as de fallback respeitam a calçada.

No v74, todos os condomínios com palmeiras observadas têm palmeiras,
menos 3:
- **QE 7 Bl L:** a divisa fica a 4,7 m do eixo da via, e os "3 m para
  fora" caem na calçada ou no leito, onde a muda não pega.
- **Jardins Life:** a faixa 2 m para dentro do lote é construída (pódio), e
  a palmeira não nasce na planta de prédio.
- **QE 2 Bl B:** nenhuma via a até 20 m da divisa.

Ficam anotados, sem forçar posição.

### O Polo de Modas e a QE 40: térreo de lojas

**O tamanho do que falta.** Fora do registro há 920 edificações de 4 ou
mais pavimentos (277 dentro). 482 estão em lotes de uso misto (`pn_uso`
CSIIR 1, LUOS), e 435 delas na QE 40 e no Polo de Modas: prédios estreitos
de 4 a 7 pavimentos, colados uns nos outros.

**Amostra.** 14 prédios sorteados entre os 435. Para cada um, o ponto mais
próximo do eixo da via e o rumo até o centroide da edificação, para que o
prédio fique no centro do Street View. Dois foram descartados (copa de
árvore na frente; pano de interior de loja). Dos 12 válidos, **10 têm lojas
no térreo** (portas de enrolar, vitrines, letreiros), um tem entrada
residencial (Rua 21 Lote 42) e um tem térreo gradeado de garagem (Rua 20
Lote 16). Os vizinhos nas mesmas fotos seguem o padrão.

**Regra do bairro** (`condominios::mixed_use_lots`). A edificação de 2 ou
mais pavimentos em lote CSIIR da QE 40 ou do Polo de Modas ganha térreo de
lojas (`pincelism:terreo_lojas`). É a mesma vitrine entre pilares, com
testeira colorida, das lojas de rua (`buildings.rs`), agora em prédio de
qualquer altura. Observação contrária no registro (`terreo_lojas: false`)
prevalece.

**Registro.** Os 12 prédios válidos e o da Rua 13 Lote 2 (o de pastilha
azul-marinho da primeira foto, identificado na ortofoto pelo toldo de
telha) entram no registro: cor da fachada, térreo de lojas ou não, e a
fonte (pano, rumo, data). Mais dois vizinhos identificados nas mesmas fotos
pela posição na tela (Rua 21, Lotes 46 e 38). Agora são 285 entradas. Ao entrarem, recebem
também o andar-tipo de apartamentos e as janelas pela planta (§71, §77).
A identificação pelo rumo ao centroide fica anotada em cada fonte. A
ferramenta `quem_na_foto.py` (scratchpad) lista as edificações no quadro
do Street View, com a posição na tela e a distância.

**Verificação.** Recorte do Polo de Modas, da mesma vista da primeira foto
(Rua 12, rumo 0): o prédio sai azul-marinho, com o térreo de vitrines e a
testeira, como na foto. Antes ele era cinza, com o térreo igual aos
pavimentos.

## Validação do §81

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test` (212
e 205, mais 2 ignorados). Recorte do Polo de Modas; gerações completas v73,
v74 e v75 (v75 com o registro final, 285 entradas).

| | v72 | v75 |
|---|---|---|
| piscinas / quadras dos lotes do registro | 70/70, 44/45 | 70/70, 44/45 |
| condomínios com palmeiras observadas sem nenhuma palmeira | 5 | 3 (explicados acima) |
| colunas de tronco de palmeira a até 20 m dos lotes | 216 | 265 (v74) |
| `buraco` | 1.477 | 1.477 |
| `agua_flutuando` | 0 | 0 |
| `piso_flutuando` | 231.873 | 231.880 |
| `tronco_em_piso` | 85 | 85 |

Na vista do Street View da Rua 21 do Polo de Modas (rumo 270), o prédio
escuro do Lote 42, de entrada residencial, fica entre os vizinhos com
térreo de vitrines e testeiras coloridas, como na foto.

## 82. Polo de Modas e QE 40: 97 prédios observados; a fachada da frente na tela

O §81 deixou 920 prédios de 4 ou mais pavimentos fora do registro, 482 de
uso misto (CSIIR), 435 deles no Polo de Modas e na QE 40. Esta rodada
percorreu no Street View as Ruas 24, 15 e 12 do Polo e os Conjuntos D, J e
R da QE 40: 38 panoramas, 97 prédios identificados, todos no registro com
cor e térreo.

### Que prédio está em que ponto da tela

No §81, o prédio do centro da foto era o da edificação cujo centroide
estava no rumo do pano. Nos lotes do Polo, compridos e estreitos (até 40 m
de fundo para 10 m de frente), o centroide fica longe da fachada. Por isso
o prédio do fundo e o vizinho de lado caem no mesmo rumo.
`quem_na_foto.py` passou a dar, para cada edificação do quadro, a faixa da
tela ocupada pela **fachada da frente**: os vértices até 4 m da menor
profundidade, medida ao longo do rumo, projetados com a mesma lente do
Street View (1366 px, campo vertical de 90°). Na prática essa faixa casa
com as divisas da foto, com erro de 50 a 60 px quando o rumo do pano está
uns 3° fora. Para desfazer a dúvida, conta-se os pavimentos do prédio e dos
vizinhos e compara-se com o `ed_num_pav` do cadastro.

**Erro do §81 corrigido.** Pela nova faixa, foram conferidos os 13 prédios
que o §81 tinha identificado pelo centroide. Em 12, o prédio registrado é
o mais próximo que cobre o centro da tela. O 13º era o "QE 40 CJ R
Lote 23", de pastilha azul. No pano de 06/2024, o prédio azul tem 4
pavimentos e o vizinho da direita, a loja Guaçu, 2. No cadastro, o Lote 22
tem 4 pavimentos, o 21 tem 2 e o 23 tem 5. O de 5 é o prédio ocre de janelas
em arco, à esquerda do azul. A entrada foi passada para o Lote 22, com a
fonte explicando a correção, e o Lote 23 entrou com a sua cor.

### O que se viu

| trecho | prédios | foto |
|---|---|---|
| Polo, Rua 24 | 25 | 05/2026 (as do começo da rua, 06/2024) |
| Polo, Rua 15 (e 2 da Rua 20) | 30 | 05/2026 e 06/2024 |
| Polo, Rua 12 (e 1 da Rua 11) | 21 | 05/2026 e 06/2024 |
| QE 40 CJ D | 7 | 06/2024 e 04/2019 |
| QE 40 CJ J | 9 | 02/2023 |
| QE 40 CJ R | 5 | 06/2024 |

Datas das fotos: 60 de 05/2026, 25 de 06/2024, 9 de 02/2023 e 3 de 04/2019.
A rua interna do CJ D só tem fotos de 2019. A data vai em cada fonte.

- **Térreo.** 85 têm loja no térreo (portas de enrolar, vitrines, oficinas,
  padarias, distribuidoras). 8 não têm loja para a rua: portaria
  residencial gradeada, garagem, parede cega, ou obra fechada com tapume.
  São os Lotes 23, 51, 89 e 107 da Rua 24; o Edifício Nossa Senhora
  Aparecida, o Residencial do Edifício Vitória e o Lote 46 da Rua 15; e o
  Lote 14 da Rua 12. Para esses 8, o registro desfaz a regra do bairro
  (§81), que punha loja em todo térreo CSIIR. Em 4 o térreo é dúbio
  (portões gradeados, igreja, garagem com área aberta) e fica sem
  `terreo_lojas`: vale a regra do bairro.
- **Cor.** Uma por prédio: a da maior área da fachada da frente. Os frisos
  e as faixas (o branco de frisos vermelhos da Rua 12 Lote 26, o xadrez
  preto e branco do CJ J Lote 3) ficam só na descrição da fonte. São
  sobretudo brancos e cremes (WHITE_CONCRETE e SMOOTH_SANDSTONE). Os
  destoantes são a pastilha azul do Edifício Nossa Senhora Aparecida e a
  pastilha azul-escura da Rua 15 Lote 58, o grafite da Rua 24 Lote 61, o
  vermelho-escuro do CJ D Lote 16, o mostarda do CJ J Lote 9, o laranja da
  Rua 12 Lote 52, o rosa da Rua 15 Lote 5 e o marrom do CJ J Lote 6.

### Duas chaves novas na tabela de cores

`DEFINED_COLORS` (`block_definitions.rs`) escolhe o bloco pela chave mais
próxima. Duas cores do levantamento caíam em blocos errados:

- O grafite #4b4c4f caía na chave técnica da vegetação (85,95,65) e saía
  em **grama**. O teste `registry_colours_never_map_to_ground_blocks`
  acusou. Entrou a chave 8α, (75,76,80) → `GRAY_CONCRETE`.
- O laranja de pintura #e07a4c caía na chave técnica (233,107,57) e saía em
  tijolo, que tem junta de argamassa. Entrou a chave 8β, (222,128,85) →
  `ORANGE_TERRACOTTA`.

Das 425 cores do registro, só essas duas mudaram de bloco (comparação com a
tabela anterior, `cor_bloco.py`).

### Limites

- O cadastro manda na altura. A Rua 15 Lote 44 e a Rua 12 Lote 30 têm 3
  pavimentos no cadastro e 4 ou 5 na foto, e saem com 3.
- A Rua 12 Lote 14 é uma obra parada, em reboco cru, sem esquadrias. Sai
  com a cor do reboco, mas com janelas.
- O azul-claro do CJ J Lote 12 (#c4dcea) cai no concreto branco: não há
  bloco liso azul-pálido na tabela.
- Cerca de 340 prédios de uso misto do Polo e da QE 40 seguem sem
  observação. Para eles, vale a regra do bairro, com cor padrão.

## Validação do §82

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test`
(212 e 205, mais 2 ignorados). Gerações completas: v76 (só os 76 prédios
do Polo) e v77 (as 382 entradas, com a correção do CJ R).

| | v75 | v77 |
|---|---|---|
| entradas do registro | 285 | 382 |
| piscinas / quadras dos lotes do registro | 70/70, 44/45 | 70/70, 44/45 |
| `buraco` | 1.477 | 1.477 |
| `agua_flutuando` | 0 | 0 |
| `piso_flutuando` | 231.880 | 231.880 |
| `tronco_em_piso` | 85 | 85 |

Duas vistas foram renderizadas com a lente do Street View e comparadas
com a foto:

- **Rua 24, pano de rumo 45.** O Lote 61 era branco no v75 e é grafite no
  v76, como na foto. O vizinho da esquerda (Lote 57) saiu creme e o da
  direita (Lote 65) bege; no v75 eram cinza.
- **QE 40 CJ R, pano de rumo 35.** No v75, o prédio azul estava no lugar
  do Lote 23, à esquerda. No v77, o ocre de janelas em arco (Lote 23) fica
  à esquerda e o azul (Lote 22) à direita dele, na ordem da foto. O Lote 24
  saiu branco-gelo.

## 83. Faixas de cor na laje; a obra parada; mais 7 prédios da QE 40

### Faixas observadas viram a faixa da laje

No §82, a cor de cada prédio foi a de maior área. Os frisos e as faixas de
outra cor ficaram só na descrição da fonte. O registro já tinha
`torres.cor_lajes`, uma fileira de bloco na laje de cada pavimento
(`buildings.rs`, `slab_band_block`). Ela serve para os prédios cujas
faixas de outra cor correm na horizontal, andar a andar. 10 prédios do §82
são assim e receberam a faixa:

| prédio | parede | faixa da laje |
|---|---|---|
| Rua 12 Lote 26 | branco | vermelho (frisos horizontais) |
| Rua 12 Lote 18 | branco | azul (frisos) |
| QE 40 CJ D Lote 12 | branco | azul-escuro (pastilha entre as faixas de vidro) |
| Rua 15 Lote 58 | pastilha azul-escura | branco (faixas de losangos) |
| Rua 15 Lote 56 (Ed. Arthur David) | cerâmica marrom | branco |
| Rua 15 Lote 52 | branco (antes, a média salmão) | salmão |
| QE 40 CJ D Lote 17 | pastilha cinza | branco |
| QE 40 CJ R Lote 6 | pastilha branca | laranja (molduras e frisos) |
| Rua 24 Lotes 29 e 71 | branco | azul (arremates de pastilha) |

Na Rua 15 Lote 52, as faixas de cerâmica salmão e branca se alternam. No
§82, a cor do prédio era a média das duas (#ecc0ac, arenito liso). Agora a
parede é branca e a laje, salmão.

Ficam de fora as faixas verticais e os painéis: o painel vermelho do vão
central da Rua 12 Lote 20 e os frisos escuros verticais da Rua 24 Lote 79.
O `cor_faixas` dá faixas verticais periódicas, que não caem nos mesmos
lugares da foto.

### Obra parada

A Rua 12 Lote 14 é um prédio de 7 pavimentos inacabado: reboco cru, vãos
sem esquadria, térreo fechado com tapume. No §82 ele saiu com a cor do
reboco, mas com janelas de vidro e com interior mobiliado. Agora o
registro marca `torres.inacabado` (tag `pincelism:inacabado`, na
edificação e nas projeções), e `buildings.rs` gera esse prédio assim:

- o bloco de janela é AR. Como o AR não sobrescreve nada
  (`set_block_absolute` sem lista só escreve em posição vazia), o vão fica
  aberto até as lajes de dentro;
- não há interior (`skip_interior`);
- a luz do teto é teia, como nos prédios abandonados
  (`is_abandoned_building`).

Num recorte do Polo, renderizado pelo pano da foto (rumo 180), os vãos
saem escuros e abertos, como na foto. Antes eram vidro azul-claro.

Teste: `block_features_reach_the_ground_floor_and_the_facade` (a marca
vai para a edificação e para a projeção; sem `inacabado`, não há marca).

### Mais 7 prédios

Da rodada do §82 sobraram 7 prédios observados: o Lote 1 (verde-claro,
aparência de desocupado), o 24 (ocre) e o 23 (branco, bufê) do CJ M; o
Lote 10/11 do CJ K; e os Lotes 9, 8 e 6 do CJ I. Fotos de 02/2023 e de
06/2024. Os Lotes 1 e 24 do CJ M têm térreo dúbio (porta em arco,
grades) e ficam sem `terreo_lojas`. O verde-claro do Lote 1 (#cfdfc8) cai
no diorito polido: não há bloco liso verde-pálido. Registro: 389 entradas.

Um pano do CJ I caiu numa foto 360° enviada por usuário (11/2024). Foi
descartado: o rumo e a posição dessas fotos não são confiáveis para
identificar o prédio.

## Validação do §83

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test`
(212 e 205, mais 2 ignorados). Geração completa v78 (389 entradas).

| | v77 | v78 |
|---|---|---|
| piscinas / quadras dos lotes do registro | 70/70, 44/45 | 70/70, 44/45 |
| `buraco` | 1.477 | 1.477 |
| `agua_flutuando` | 0 | 0 |
| `piso_flutuando` | 231.880 | 231.880 |
| `tronco_em_piso` | 85 | 85 |

Vistas renderizadas no v78 com a lente do Street View:

- **Rua 12, rumo 180.** A obra parada tem os vãos abertos e escuros, como
  na foto. No v77 eram vidro. O Lote 18, à esquerda, tem a faixa azul em
  cada laje.
- **Rua 15, rumo 270.** O Edifício Arthur David sai marrom com as faixas
  brancas, e o vizinho, de pastilha azul (Nossa Senhora Aparecida), sai
  azul, na ordem da foto.

## 84. Paredes-meias: empena cega onde o prédio encosta no do lote vizinho

### O erro

Os prédios do Polo de Modas e da QE 40 ocupam lotes de cerca de 10 m de
frente por até 40 m de fundo, colados uns aos outros. A frente dá para a
rua; os lados são empenas cegas encostadas no vizinho. Nas fotos do §82,
nenhum prédio tem janela na parede que encosta no do lote ao lado, nem
acima de um vizinho mais baixo. A lei diz o mesmo: o Código Civil (art.
1.301) proíbe abrir janela a menos de metro e meio do terreno vizinho.

O motor punha janelas em todas as arestas do contorno. Pela planta dos
§77/§78, os prédios do registro levavam as janelas para os lados compridos
(o andar-tipo do bloco do Guará I), justamente as paredes encostadas no
vizinho. No v78, em três prédios da Rua 24 (Lotes 61, 65 e 67), as arestas
coladas no vizinho tinham 10 a 22% de vidro, tanto quanto a frente. Numa
amostra de 30 prédios de 2 ou mais pavimentos sorteados no Guará inteiro
(`fachada_vidro.py`), as arestas a até 1,5 m de outra edificação tinham
13,0% de vidro, e as livres, 14,4%.

### O cadastro

Nos prédios de 4 ou mais pavimentos, das 10.794 arestas de 3 m ou mais,
2.755 ficam a até 0,2 m de outra edificação. São as paredes coladas, com o
mesmo traço nos dois polígonos. De 0,2 m em diante a contagem cresce
devagar (25, 21, 33, 60… por faixa de 0,2 m): já são os afastamentos.

### A regra (`geojson_provider::party_walls`)

Um trecho do contorno externo de uma edificação ou de uma projeção de
andares (`pavimento`) é **parede-meia** quando fica a até 0,5 m do
contorno de uma edificação de **outro lote** (outro CIU). O contorno é
amostrado a cada metro. Os trechos contínuos de 2 m ou mais saem com as
pontas: a aresta toda colada sai com os próprios vértices, e a aresta
colada só em parte sai só no trecho colado. As pontas vão em blocos do
mundo na tag `gdf:paredes_meias`.

Ficam de fora:

- **a vizinha sem CIU** (anexo, guarita): é do mesmo lote, ou de lote
  desconhecido;
- **a vizinha de geometria aproximada** (`ed_geom_apr` = 1): é a
  envoltória do lote, não a parede;
- **o prédio de 1.500 m² ou mais de pegada.** No Guará II, a edificação de
  várias torres é o embasamento desenhado como envoltória do lote. Na QI 23
  Lote 12, é um polígono de ~2.700 m² e 9 pavimentos, com a torre de
  verdade recuada no meio (ortofoto 2021). A camada Pavimento não tem as
  projeções das torres dessas quadras (só o térreo e pedaços de 30 a 50
  m²), então o motor desenha a envoltória com a altura toda. Os lados dela
  no limite do lote não são a fachada da torre. Nos prédios do registro
  com menos de 8 pavimentos, a maior pegada é de ~1.130 m² (bloco do Guará
  I); nos de 8 ou mais, a mediana é de ~2.400 m².
- **a casa com frente de lote** (`plan_front_splits`), que troca de
  contorno.

### No desenho (`buildings.rs`)

Os trechos são rasterizados com a mesma linha das paredes, mais a
vizinhança de 1 bloco: a ponta de um trecho parcial cai no meio da aresta,
e a linha dele pode sair um bloco ao lado. Nessas colunas:

- a parede é cega, do térreo ao topo: sem janela, sem vitrine de loja, sem
  faixa;
- a coluna sai do mapa de janelas da planta, e a varanda (que fica na
  frente do vão da sala) não vai para ela;
- sem veneziana nem peitoril (`generate_residential_window_decorations`),
  nem varanda periódica;
- o portão de garagem e a porta avulsa (`generate_special_doors`) vão para
  uma aresta ou um ponto fora da parede-meia. Sem parede-meia, a lista de
  pontos é a mesma de antes, e o sorteio da porta também.

Teste: `party_walls_are_the_edges_touching_another_lot`. Cobre a aresta
colada inteira; a colada só em parte; o prédio do mesmo lote; o prédio a
2 m; a vizinha sem CIU; a envoltória aproximada a 0,5 m; e o prédio de
2.000 m². Com o filtro do `ed_geom_apr` removido, o teste falha.

No Guará inteiro, 27.726 edificações e projeções têm parede-meia (82.108
trechos). A maioria são casas geminadas e blocos encostados: a QELC e o
Polo.

## Validação do §84

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test`
(213 e 206, mais 2 ignorados). Geração completa v79.

| | v78 | v79 |
|---|---|---|
| piscinas / quadras dos lotes do registro | 70/70, 44/45 | 70/70, 44/45 |
| `buraco` | 1.477 | 1.477 |
| `agua_flutuando` | 0 | 0 |
| `piso_flutuando` | 231.880 | 231.872 |
| `tronco_em_piso` | 85 | 85 |

**Vidro por aresta.** A medida é a fração de vidro na faixa de 3 blocos
ao longo da aresta, nos 12 blocos de cima de cada prédio
(`fachada_vidro.py`). Amostra: os mesmos 30 prédios sorteados (semente 84)
de 2 ou mais pavimentos e menos de 1.500 m², no Guará inteiro.

| arestas | n | v78 | v79 |
|---|---|---|---|
| coladas pela regra (≤ 0,5 m, outro lote) | 67 | 12,5% | 2,3% |
| a 0,5–1,5 m de outra edificação, ou fora da regra | 32 | 14,2% | 12,0% |
| livres | 130 | 14,4% | 13,9% |

Nos três prédios da Rua 24, as arestas coladas foram de 10–22% de vidro a
0%. A frente continua com 17–22%.

O que sobra nas coladas (2,3%) fica na própria linha da aresta, 6 a 10
blocos por aresta nos casos olhados. Vem de dois lugares:

- **das pontas dos trechos parciais**;
- **de vizinhas fora da regra.** São as casas com frente de lote, que
  trocam de contorno, e os prédios de 1.500 m² ou mais. Elas desenham as
  janelas delas na mesma linha; onde a parede é a mesma, fica o bloco de
  quem foi desenhado primeiro.

Na vista da Rua 24, a lateral do Lote 61, acima do vizinho de 2
pavimentos, tinha janelas até o topo no v78. No v79 é empena cega, como
nos prédios do Polo nas fotos.

## 85. Polo de Modas: mais 59 prédios; quatro chaves de cor; obras em tijolo

### Levantamento

Com o Chrome de volta, os panos de cada rua foram planejados por
`plano_panos.py`. Para cada prédio de uso misto de 4 ou mais pavimentos
ainda fora do registro, ele pega o vértice da fachada mais perto de um
eixo de `arruamento` e o rumo de lá até o prédio. Depois agrupa os pontos a
até 12 m com rumos parecidos. Foram 16 panos e 22 vistas, quase todas de
05/2026: 47 prédios em fotos de 05/2026, 9 de 06/2024 e 3 de 06/2026.

| rua | prédios |
|---|---|
| 20 | 19 |
| 18 | 14 |
| 21 | 9 |
| 5 | 8 |
| 17 | 5 |
| 11 | 4 |

46 têm loja no térreo. 6 não têm: o portão de garagem da Rua 5 Lote 22, a
portaria da Rua 5 Lotes 12 e 18 e da Rua 17 Lote 2, e as duas obras. Em 7
o térreo é dúbio (igrejas, portões gradeados, estacionamento) e fica com a
regra do bairro.

Três identificações tiveram confirmação além da posição na tela:

- **Rua 21 Lote 6.** O letreiro do restaurante diz "Rua 21 lote 6". A faixa
  estimada do prédio saía ~110 px à esquerda, porque a posição do pano
  pedido não é a do pano servido. A ordem dos prédios na foto resolve.
- **Rua 21 Lote 38**, já no registro (§81, "branco com floreiras
  vermelhas"). Aparece no lugar previsto, ao lado do Lote 34.
- **Rua 24 Lote 65**, já no registro (§82, bege, loja ALFA). Pela Rua 17,
  vê-se um prédio de faixas de pastilha verde. A ortofoto mostra que é o
  mesmo lote: o Lote 65 é ponta de fileira, com a frente curta para a Rua
  24 e o lado comprido para o estacionamento da Rua 17. As duas fachadas
  são reais e o registro guarda uma cor só (a da frente).

Dois panos caíram em fotos 360° enviadas por usuário e foram descartados.
Uma delas era o interior de um salão de beleza, a outra uma loja.

### Campos além da cor

`extra.py` acrescenta campos de `torres` às observações. `obs2reg.py` os
leva ao registro.

- **`cor_lajes`** em 8 prédios com faixas horizontais de outra cor: brancas
  no azul-violeta da Rua 20 Lote 18 e no verde-petróleo da Rua 18 Lote 21;
  azuis na Rua 18 Lote 10 e na Rua 11 Lote 14; vermelhas ou laranja na
  Rua 18 Lotes 23 e 36 e na Rua 22 Lote 8; vinho na Rua 17 Lote 8.
- **`inacabado`** nas duas obras de tijolo aparente da Rua 20 (Lotes 17 e
  29). Têm 3 pavimentos na foto (2 no cadastro), sem reboco nem esquadria.
  A cor é a do tijolo (#b8684a, bloco de tijolo).
- **`janelas` = faixa e `vidro` = azul** na pele de vidro azul da Rua 20
  Lote 27, e `vidro` = azul na Rua 5 Lote 12.

### Quatro chaves novas na tabela de cores

| chave | cor de onde veio | bloco | antes |
|---|---|---|---|
| 8γ (45,110,102) | verde-petróleo (Rua 18 Lote 21) | concreto ciano | concreto verde (verde-oliva) |
| 8δ (185,208,228) | azul-claro (Rua 5 Lote 8, CJ J Lote 12) | argila (cinza-azulado) | diorito, concreto branco |
| 8ε (155,208,185) | verde-menta (Rua 20 Lote 25) | cobre oxidado | pedra lisa |
| 8ζ (200,220,162) | verde-limão claro (Ed. Geysa Carneiro) | tijolo de pedra do fim | arenito liso |

Das 457 cores do registro e das observações, mudaram 8, todas para o matiz
da descrição:

- as 4 que motivaram as chaves;
- o **Saint Etienne** (QI 27 Lote 6, "pastilha verde-água clara"), da pedra
  lisa cinza para o cobre oxidado;
- o **CJ J Lote 12**, do concreto branco para a argila;
- a **Rua 20 Lote 16** ("verde-claro", §81), do arenito para o tijolo de
  pedra do fim;
- a **Rua 15 Lote 22** ("amarelo-esverdeado"), do arenito liso para o
  tijolo de pedra do fim.

O verde-sálvia (#b0c8a8, #b8c8a2) continua na pedra lisa. Os blocos verdes
que existem (prismarinho, cobre oxidado, concreto verde) são escuros demais
para ele.

`render_view.py` ganhou as cores da argila e do concreto ciano, que faltavam
na paleta da renderização de conferência.

Registro: 448 entradas.

## Validação do §85

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test`
(213 e 206, mais 2 ignorados). Geração completa v80 (448 entradas).
Defeitos e lazer iguais ao v79: `buraco` 1.477, `agua_flutuando` 0,
`piso_flutuando` 231.872, `tronco_em_piso` 85; piscinas 70/70, quadras
44/45.

Na vista da Rua 20 (rumo 8, lente do Street View), o v79 tinha cinzas e
bege genéricos. O v80 tem, na ordem da foto, o azul-acinzentado do Lote 19
(lojas Support e Nina), o vermelho-salmão da igreja IBCR (Lote 21), o bege
acinzentado do Lote 23 e a menta do Lote 25.

## 86. Mais 61 prédios do Polo e da QE 40; o pano servido; uma chave para o azul-acinzentado

### Levantamento

61 prédios novos: no Polo de Modas, das Ruas 1, 3, 4, 7, 10, 14, 16 e 22,
e mais 1 da Rua 5; na QE 40, dos Conjuntos F, H, N e Q. Fotos: 31 de
06/2024, 16 de 02/2023 e 14 de 05/2026. 50 têm loja no térreo e 3 não
têm, por serem portaria residencial (CJ H Lote 20, CJ N Lotes 13 e 2). Em
8 o térreo é dúbio: igrejas, um térreo em reforma, portões gradeados.

Campos além da cor:

- **faixa de laje** em 3 prédios: vermelho na Rua 22 Lote 8, preto (o
  xadrez preto e branco das lajes) na Rua 3 Lote 10 e vermelho-tijolo na
  Rua 16 Lote 11;
- **pele de vidro azul** (janela em faixa e vidro azul) em 2: Rua 3 Lote 7
  e Edifício Serra Negra (Rua 4 Lote 6).

### O pano servido não é o pedido

`map_action=pano&viewpoint=…` devolve o pano mais perto do ponto pedido,
não um pano no ponto exato. A diferença foi de até 25 m. A posição do pano
servido está na URL da página (`@lat,lon,…`). Em 7 vistas, a identificação
tinha sido feita pela posição pedida, ou pela ordem dos prédios quando a
faixa estimada não batia. Cada uma foi refeita com a posição servida
(Rua 22, Rua 3, Rua 10, CJ F, Rua 1, Rua 21 e Rua 17). Nas 7, a faixa de
fachada de cada prédio passou a bater com a foto, e as atribuições pela
ordem continuaram certas. `fix_pano.py` trocou a posição gravada nas
fontes pela do pano servido. Daqui em diante, a posição usada é sempre a
da URL.

Três panos caíram em fotos 360° de usuário, todas do interior de lojas (um
armarinho, um showroom de móveis e uma loja), e foram descartados.

### Chave 8η

A pastilha azul-acinzentada (#9eabc6) da Rua 1 Lote 15 caía na pedra lisa
cinza. A chave 8η, (155,170,198) → argila, guarda o matiz (a argila é
(160,166,179)). Das 496 cores do registro e das observações, mudaram 2:
essa e as faixas do **Edifício Belize** (QI 23, #8fa1b8), "caixas de
escada cinza-azuladas" na fonte, que saem agora em argila.

Registro: 509 entradas. A Rua 3 Lote 8 tem piscina no cadastro (objectid
73506) e passou a contar entre as piscinas dos lotes do registro.

## Validação do §86

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test`
(213 e 206, mais 2 ignorados). Geração completa v81 (509 entradas).
`buraco` 1.477, `agua_flutuando` 0, `piso_flutuando` 231.874 (v80:
231.872), `tronco_em_piso` 85. Piscinas 71/71: a nova é a da Rua 3 Lote
8. Quadras 44/45.

## 87. EQ 42/44 e o resto da QE 40: mais 40 prédios; letreiros e números que confirmam a posição

### Levantamento

40 prédios novos:

- **EQ 42/44 Conjunto A (16).** São duas fileiras de prédios estreitos de
  4 e 5 pavimentos, de costas uma para a outra, em lotes de 50 a 260 m².
  Os Lotes 15 a 25 dão para a rua do norte e os Lotes 1 a 14 para a do sul
  (ortofoto). Na foto de 06/2026, cada prédio tem uma cor: cinza, laranja,
  creme, verde-claro, rosa-salmão, branco, e uma pele de vidro azul no
  Lote 14. Quase todos têm loja no térreo.
- **QE 40, Conjuntos J, D, I, Q e E (18)**, e **Ruas 12, 17 e 11 do Polo
  (6)**.

As fotos são 18 de 06/2024, 16 de 06/2026, 3 de 02/2023 e 3 de 05/2026. 32
têm loja no térreo e 2 não têm: o Edifício Elio Moulin (Rua 12 Lote 11) e a
Rua 17 Lote 3, com portaria residencial e jardim de vasos. Em 6 o térreo é
dúbio.

Inacabado: a Rua 12 Lote 19 tem 6 pavimentos, os de cima em tijolo sem
reboco nem esquadria. A contagem de pavimentos bate com o cadastro.

### Confirmações por letreiro e número

Além da faixa de fachada na tela, três identificações têm prova escrita na
própria foto:

- **QE 40 CJ J Lote 24.** O número "24" está pintado na fachada do prédio
  salmão do salão Afrodite. Pela faixa estimada, esse prédio fica entre
  599 e 944 px, onde está na foto.
- **QE 40 CJ J Lote 34A/35.** O pano se chama "34 QE 40 Conj. J" e mostra no
  centro um sobrado de 2 pavimentos. O cadastro dá 2 pavimentos ao Lote
  34A/35. Os vizinhos de 4 e 5 pavimentos são os Lotes 36 e 34B.
- **QE 40 CJ I Lote 16.** Uma foto 360° de usuário (Higor Francis,
  11/2024), descartada para posição, mostra o letreiro da drogaria: "QE 40
  CONJ I LOTE 16 LOJA 04". O prédio é o cinza-claro de faixas de vidro e
  faixa terracota no 1º andar, já identificado pela Vitória Auto Center.
  Duas fontes independentes dão o mesmo prédio.

### Descartes

- Um pano do CJ C, coberto por copas de árvore.
- Um pano do CJ M, com os prédios a 40 m atrás de árvores.
- A Rua 3 Lote 8 já estava no registro (§86).
- O CJ E Lote 10 tem os dois pavimentos de baixo rebocados em creme e os
  dois de cima em tijolo aparente com esquadrias. Ficou fora: não há uma
  cor da fachada.

Registro: 549 entradas.

## Validação do §87

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test`
(213 e 206, mais 2 ignorados). Geração completa v82 (549 entradas). Igual
ao v81: `buraco` 1.477, `agua_flutuando` 0, `piso_flutuando` 231.874,
`tronco_em_piso` 85; piscinas 71/71, quadras 44/45.

**O que falta.** Dos 482 prédios de uso misto de 4 ou mais pavimentos, 225
estão fora do registro e das observações. 108 ficam nos Conjuntos da QE 40
e 79 nas ruas do Polo, a maioria atrás de árvores ou longe de um pano. Os
outros 38 são os blocos comerciais locais (CL) das QIs do Guará I, as
lojas da QE 38, da QELC e da QE 40 fora dos conjuntos, e um sem endereço.
Os panos deles já estão planejados (`plano_panos.py`).

## 88. A frente cega dos prédios de lote estreito; mais 32 prédios; o Lote 46 da Rua 21

### O erro: prédios sem janela para a rua

Os prédios do registro levam a fachada pela planta do andar-tipo (§77). No
bloco baixo, de até 5 pavimentos, a planta é a do Guará I (§71): as
unidades se enfileiram ao longo do eixo comprido, os vãos ficam nas
fachadas compridas e as pontas (empenas) são cegas. Isso é certo nos
blocos soltos do Guará I.

No Polo de Modas e na QE 40, o lote tem uns 10 m de frente por 30 a 40 m
de fundo. O eixo comprido é o do fundo, então os lados compridos são as
divisas com os vizinhos, cegos desde o §84 (paredes-meias). A frente para
a rua é a ponta. Com os prédios dessas quadras no registro (§82–§87) e as
paredes-meias, sobravam prédios **sem nenhuma janela**.

Numa amostra de 20 prédios do registro (§82–§87) no v82
(`fachada_vidro.py`), 4 tinham 0% de vidro nas paredes livres, a frente
inclusive: Rua 14 Lote 8, QE 40 CJ D Lote 47, Rua 3 Lote 8 e CJ H Lote 19.
A Rua 24 Lote 7 tinha 2%.

**Primeira tentativa: abrir as pontas pela planta.** Abrir as pontas da
planta para o prédio de lados encostados levou a frente de 0% para 6–7% de
vidro. A planta de 10 × 35 m mostra o motivo: a ponta corta a circulação e
dá dois quartos, uma janela média de cada lado (`--M--------M--`). Os
prédios do Polo não são assim. Os apartamentos dão para a frente e para os
fundos, e os poços de ventilação ficam nos lados. A planta não representa
isso.

**A correção.** Quando mais da metade das colunas das fachadas compridas é
parede-meia (`bloco_residencial::lados_longos_encostados`), a fachada desse
prédio deixa a planta e volta ao padrão procedural nas paredes livres
(frente e fundos), como antes do §82. As paredes-meias continuam cegas
(§84). O interior continua com a planta. Isso é um limite: os cômodos ficam
de costas para as paredes cegas.

Teste: `lote_estreito_com_lados_encostados_deixa_a_planta`. Com os dois
lados compridos encostados, a fachada deixa a planta; com um lado só ou
nenhum (bloco solto), segue a planta. O teste também mostra que a ponta do
bloco pela planta é cega.

Num recorte do Polo, a frente da Rua 14 Lote 8 foi de 0% para 15% de vidro
e a da Rua 24 Lote 7, de 0% para 14%.

### Mais 32 prédios

Com o Chrome de volta, foram levantados:

- **blocos comerciais do Guará I**: QI 9 Bloco A (3), QI 16 Bloco B (2),
  QI 4 Blocos A e B (3) e QI 7 Lote 5;
- **QELC**: o Edifício Praia dos Ingleses (QE 3);
- **QE 38 CL 1**: o Lote 8;
- **QE 40**: CJ R (6), CJ J (2) e CJ Q (2);
- **Polo de Modas**: Ruas 19 (2), 9 (4), 15 (2), 22 (1) e 21 (2).

Confirmações:

- **QE 40 CJ J Lote 28.** O letreiro da Polimotors diz "QE 40 Conj. J - Lt.
  28 Loja 02".
- **Rua 15.** Por um pano de 05/2026, de outro ângulo, a pastilha azul do
  Lote 54 e as faixas salmão e brancas do Lote 52 (§82) ficam exatamente
  nas faixas de tela previstas.
- **Rua 19 Lotes 6 e 4.** São prédios gêmeos, com garagens de portões
  diagonais, que o cadastro separa em dois lotes de 4 pavimentos. Cada
  metade tem a sua cor.

### Erro do §81 corrigido: Rua 21 Lote 46

No §81, a fonte do Lote 46 dizia "torre ocre de 8 pavimentos; térreo de
lojas (restaurante e loja de fachada laranja)". Pelo pano de 05/2026, com a
câmera inclinada para contar os pavimentos, são dois prédios. O branco, com
o restaurante Sabor de Casa, tem 8 pavimentos, como o Lote 46 do cadastro.
O ocre, com a loja laranja ZED, tem 5, como o Lote 44. O Lote 46 passou a
branco, com a fonte explicando a correção, e o Lote 44 entrou ocre.

### Chave 8θ

Verde-limão de pintura → concreto lima, para a Rua 9 Lote 2 e a Rua 3 Lote
6, que caíam no prismarinho verde-azulado. A primeira chave, (165,192,108),
pegava também o verde-oliva da Rua 10 Lote 9 e da Rua 15 Lote 17 e o cáqui
da Rua 11 Lote 12. Ela foi afastada para (145,210,90) e agora pega só os
dois limões. Das 566 cores do registro e das observações, mudaram 2.

### Descartes

- Uma foto 360° de usuário de 2020 (Rua 8).
- Um pano borrado (QE 40 AE 6A).
- A vista próxima da QI 14 Bloco A, que só mostra o térreo.
- A loja do Edifício Sabor Brasil (QELC QE 1): só a fachada da loja, sem os
  pavimentos de cima.
- Um pano da QE 38 CL 1, em que as alturas dos prédios não batiam com as do
  cadastro.

Registro: 581 entradas.

## Validação do §88

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test`
(214 e 207, mais 2 ignorados). Gerações completas: v83 (a correção de
fachada e os 11 primeiros prédios) e v84 (581 entradas).

| | v82 | v83 | v84 |
|---|---|---|---|
| `buraco` | 1.477 | 1.477 | 1.477 |
| `agua_flutuando` | 0 | 0 | 0 |
| `piso_flutuando` | 231.874 | 231.877 | 231.877 |
| `tronco_em_piso` | 85 | 85 | 85 |
| piscinas / quadras | 71/71, 44/45 | 71/71, 44/45 | 71/71, 44/45 |

**Vidro nas paredes livres**, na amostra de 20 prédios do registro dos
§82–§87 (`fachada_vidro.py`, semente 7):

- no total, de 8,7% (v82) para 15,4% (v83);
- prédios com menos de 3% de vidro: de 6 para 2.

Os dois que sobram:

- a Rua 20 Lote 29, obra de tijolo marcada como inacabada, que tem os vãos
  abertos (AR, §83);
- a Rua 3 Lote 8, cuja frente a medida não alcança: as arestas livres têm
  0 e 61 blocos sólidos na faixa medida.

Nas paredes-meias, de 0,6% para 1,3%. Na amostra geral de 30 prédios do
§84 nada mudou: 2,3% nas coladas e 13,9% nas livres. A correção só pega os
prédios de lote estreito.

Na vista da Rua 20 (rumo 185, lente do Street View), o v84 tem, na ordem
da foto, os prédios brancos dos Lotes 22 e 20 com janelas na frente e o
azul-violeta do Lote 18.

## 89. Mais 16 prédios do Polo e da QE 40; o letreiro que desfez um engano de pano

### Levantamento

16 prédios novos:

- **Polo de Modas**: Rua 13 Lotes 6 e 4; Rua 16 Lotes 5, 7 e 1; Rua 14
  Lotes 1 e 2; Rua 7 Lote 9;
- **QE 40**: CJ D Lotes 35, 34, 62 e 60; CJ M Lotes 13 e 11; CJ C Lote 11
  (Edifício Manancial II); CJ E Lote 8.

Fotos de 05/2026, 06/2024, 02/2023 e 04/2019. A do CJ E Lote 8 é a única
dessa rua; o último pavimento está em tijolo sem reboco, e a data vai na
fonte.

Destaques:

- **Edifício Manancial II.** Pastilha azul-escura com pilastras ocre e
  garagem gradeada: é residencial, sem loja (`terreo_lojas` = falso).
- **Rua 13 Lote 4.** Faixas contínuas de vidro verde; registrado com
  janela em faixa e vidro verde.
- **CJ D Lote 34.** O prédio da Minas Auto Peças; faixas contínuas de
  janelas.

### O engano e o letreiro

Na Rua 14, as vistas de rumo 38 e de rumo 218 foram pedidas em pontos a 3
m um do outro. O Street View serviu panos diferentes. A primeira análise
usou a posição do pano da vista de 218 para as duas. Por ela, o Lote 1
ficava à direita (762–1190 px), sobre um sobrado de 3 pavimentos, sem
bater com os 5 do cadastro.

O letreiro da loja Poiu Brindes, no prédio de pastilha branca e sacadas
arredondadas à esquerda, diz "Rua 14 Lote 01 Loja 01 Polo de Modas Guará
II". Com a posição do pano servido para a vista de 38 (`@-15.8487734,
-47.9796243`), o Lote 1 cai em 331–771 px, que é esse prédio, de 5
pavimentos. A regra do §86 vale para cada vista, e não por ponto pedido.
Os dois panos foram registrados separados.

Registro: 597 entradas.

## Validação do §89

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test`
(214 e 207, mais 2 ignorados). Geração completa v85 (597 entradas). Igual
ao v84: `buraco` 1.477, `agua_flutuando` 0, `piso_flutuando` 231.877,
`tronco_em_piso` 85; piscinas 71/71, quadras 44/45.

## 90. As torres da Avenida Contorno, do SGCV e as torres soltas: 15 condomínios

### O que faltava

Os blocos residenciais (RE) do cadastro estão quase todos no registro: 269
de 277 com 4 pavimentos ou mais. Faltavam as **torres de 8 pavimentos ou
mais** em lotes de uso misto (CSIIR) e comercial (CSII): 22 edificações.
Entre elas estão os grandes condomínios da Avenida Contorno (Isla Life
Style, Olympique, Sports Club, Duetto, Liberté Antares, Maestri, Via
Boulevard), as torres do SGCV (Venice Park e Lotes 11, 13 e 15) e prédios
soltos da QE 31, QE 38, QE 46 e QE 48.

**As torres já vinham separadas.** No cadastro, a edificação desses lotes
é a envoltória (8 mil a 19 mil m², com o número de pavimentos da torre
mais alta). As torres de verdade estão na camada Pavimento de 2023
(`pv_fonte` = 9), uma projeção por torre, de 450 a 730 m². Uma vista
aérea do v85 (`aerial_view.py`, rumo 300, inclinação 55°) mostrou as torres
separadas, mas todas em cinza e branco genéricos, sem a cor nem o vidro da
foto.

Todas as projeções dessas torres cabem na planta de torre do §72
(profundidade de 14 a 25 m, comprimento de 26 a 51 m;
`PlantaTorre::de`). Com a entrada no registro, o interior passa a ser o
andar-tipo de torre, com núcleo de escada e dois elevadores.

### Os 15 condomínios

Street View de 2024, com a posição do pano servido (`quem_na_foto.py`).
Exceção: o Edifício Consei, ver abaixo.

| condomínio | o que a foto mostra | campos |
|---|---|---|
| Isla Life Style (AE 4 Lote E/F) | 4 torres de 24 pavimentos bege-creme, sacadas de vidro verde, palmeiras e cerca viva | cor, vidro, varandas de vidro, palmeiras, gradil |
| Duetto (AE 4 Lote L) | torres bege-claro com faixa vertical vermelho-tijolo de janelas recuadas | cor, `cor_faixas`, palmeiras |
| Liberté Antares (AE 4 Lote K) | bloco de 6 pavimentos e 92 m em vermelho-tijolo com prumadas de vidro | cor, vidro, palmeiras |
| Sports Club (AE 4 Lote I/J) | torres creme, janelas em fita, faixa vertical marrom-avermelhada | cor, `cor_faixas`, palmeiras |
| Olympique (AE 4 Lote G/H) | torres brancas com prumadas de vidro azul-claro sobre embasamento de lojas | cor, `cor_faixas`, vidro, térreo de lojas |
| AE 4 Lote C/D | torres de 18 e 21 pavimentos **em obra** em 10/2024, com estande da Auster/Brasal | `inacabado` |
| Maestri (AE 4 Lote B) | torre branca ao fundo | cor, vidro |
| Via Boulevard (AE 2 Lote F) | blocos de 12 pavimentos bege-creme, palmeiras e cerca viva | cor, palmeiras |
| SGCV Lote 11 | torres de pastilha vermelho-tijolo com prumadas brancas | cor, `cor_faixas`, gradil |
| SGCV Lote 10 (Venice Park) | torres branco-gelo, sacadas de vidro, lojas na marquise, palmeiras | cor, `cor_lajes`, varandas, térreo de lojas, palmeiras |
| SGCV Lote 15 (Jade Hotel) | torre cinza-clara com prumada de vidro azul espelhado | cor, `cor_faixas`, palmeiras |
| QE 46 AE 3 Bl B (Ed. Valentina) | dois corpos de pastilha cinza com painéis xadrez preto e branco (foto de 09/2018, a única) | cor, janela em faixa |
| QE 48 CJ A Lote 4 (Portal do Parque I) | torre bege-creme com painéis vinho; o nome está na marquise | cor, `cor_faixas`, palmeiras |
| QE 38 AE 3 | 11 pavimentos **em obra** (Gurgel Construtora), tela verde e tapume azul | `inacabado` |
| QE 31 Lote 5 (Ed. Consei) | bloco branco de 8 pavimentos com faixas lilás nas pontas | cor, `cor_faixas`, janela em faixa |

Observações:

- **Edifício Consei.** A única foto é uma 360° de usuário, tirada do alto e
  publicada no local "Edifício Consei". Foto de usuário não serve para
  posição (§82), mas aqui o nome do local é o do cadastro. A fonte diz
  isso.
- **SGCV Lote 11.** A foto tem dominante avermelhada de fim de tarde. A cor
  foi tomada nos panos à sombra.
- **Obras.** Os dois prédios em obra, AE 4 Lote C/D e QE 38 AE 3, usam o
  modo `inacabado` do §83: vãos abertos e nenhum interior. A data da foto
  vai na fonte; quando houver foto nova, a entrada deve ser revista.

Ficaram de fora:

- a torre de 20 pavimentos da AE 2 Lote E, cuja faixa de tela se sobrepõe
  à da Via Boulevard;
- o SGCV Lote 13, que não apareceu em pano nenhum;
- a QI 25 Lote 5/17 (Cond. Sargento Wolf), sem pano: o ponto pedido devolve
  tela preta, e a rua interna não tem Street View;
- o Edifício Opus (QELC), porque o pano mostra uma loja térrea na frente.

### O Google Earth e o 3D do Maps

O 3D do Google Maps e o Google Earth web foram tentados para comparar com a
vista aérea, com espera de até 2 minutos. O Maps carregou o satélite plano
sem a inclinação pedida na URL. O Earth deixou a aba ocupada e sem captura
de tela. As vistas oblíquas de comparação continuam sendo as do
`aerial_view.py` contra as fotos do Street View.

Registro: 612 entradas.

## Validação do §90

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test`
(214 e 207, mais 2 ignorados). Geração completa v86, com os 8 primeiros
condomínios (605 entradas):

| | v85 | v86 |
|---|---|---|
| piscinas dos lotes do registro | 71/71 | **90/90** |
| quadras | 44/45 | **51/52** |
| `buraco` | 1.477 | 1.475 |
| `agua_flutuando` | 0 | 0 |
| `piso_flutuando` | 231.877 | 231.877 |
| `tronco_em_piso` | 85 | 85 |

As 19 piscinas e as 7 quadras a mais são as dos condomínios da Contorno.
Elas já existiam no cadastro e passaram a contar como lazer de lote do
registro. Todas estão no mundo (90/90).

**Vista de rua** (Av. Contorno, rumo 250, lente do Street View). Na ordem
da foto: o Duetto bege com faixas vermelho-tijolo, o Liberté Antares
vermelho-tijolo com prumadas de vidro e palmeiras na frente, e as torres
creme do Sports Club. Limite: a faixa vertical do Duetto, que na foto é uma
só na ponta, sai periódica, porque sem `faixas_em` a faixa é a periódica do
§70.

**Vista aérea** (rumo 300, inclinação 55°). As torres da Isla saem
bege-creme, a Olympique branca com vidro azul, Sports Club e Duetto creme
com faixas, e a AE 4 Lote C/D em concreto de obra. No v85 eram cinza e
branco genéricos.

**v87, com as 612 entradas.** `buraco` 1.475, `agua_flutuando` 0,
`piso_flutuando` 231.877, `tronco_em_piso` 85; piscinas **101/101** (as 11
a mais são do SGCV) e quadras 51/52. Na vista do Portal do Parque I (QE
48, rumo 276), a torre sai bege-creme com as faixas vinho sobre o
embasamento, como na foto.

## 91. A faixa só na ponta; o SGCV Lote 13 e a torre da AE 2 Lote E

### A faixa da ponta

A validação do §90 deixou um limite registrado. No Duetto e no Sports Club
(Avenida Contorno, AE 4), a foto mostra **uma só** faixa vertical
vermelho-tijolo de janelas recuadas, na prumada da ponta da torre. O
gerador fazia a faixa periódica do §70, repetida a cada
`FACADE_BAND_PERIOD` ao longo da fachada, porque nenhum dos dois modos do
§78 (`vaos`, `cegas`) descreve uma faixa única.

Novo valor de `faixas_em`: **`pontas`** (`FaixasEm::Pontas` em
`buildings.rs`). As colunas da faixa saem do contorno da edificação:

- o contorno é rasterizado aresta por aresta (`bresenham_line`);
- fica a coluna que está numa fachada comprida
  (`bloco_residencial::na_fachada_longa`, com o `OrientedFrame` da
  projeção) e a até `FAIXA_PONTA_BLOCOS` = 3 blocos (≈ 2,3 m) da ponta do
  eixo comprido (`half_len − |u|`);
- acima do térreo (`start_y_offset`), essas colunas recebem o bloco da
  faixa por cima de janela e laje, como a faixa periódica; no modo
  `pontas` a faixa periódica fica desligada.

As duas pontas de cada fachada comprida recebem a faixa. A foto só mostra a
ponta voltada para a avenida; a outra ponta não está em pano nenhum, e a
simetria é a hipótese mais simples para torres de planta simétrica.

Teste novo: `registry_band_modes_are_known`. Ele exige que todo `faixas_em`
do registro seja `vaos`, `cegas` ou `pontas`; um valor desconhecido caía em
silêncio na faixa periódica.

**Erro do caminho.** Na primeira versão, o teste novo foi inserido entre o
comentário de documentação de `registry_colours_never_map_to_ground_blocks`
e o `#[test]` dele: os dois comentários se juntariam no teste novo. Movido
antes do commit.

### Duas torres a mais

| condomínio | pano | o que a foto mostra | campos |
|---|---|---|---|
| SGCV Lote 13 (Blocos A a C) | "9 Sgcv Lt 12/15 Ae" (−15,82476, −47,95328, rumo 189), 06/2024 | torre de 14 pavimentos branca, com pilastras e molduras brancas verticais altas e o miolo de vidro azul-claro recuado; letreiro "Vista", portão laranja, palmeiras | cor, vidro, palmeiras |
| AE 2 Lote E | "Distrito Federal" (−15,83261, −47,98813, rumo 80, olhando para cima), **05/2026** | torre de 24 pavimentos (cadastro) creme-clara com duas faixas verticais vermelho-tijolo ladeando a prumada central de sacadas de vidro verde; embasamento de garagem cego, creme com painéis salmão | cor, `cor_faixas`, vidro |

- **SGCV Lote 13.** No §90 ele "não apareceu em pano nenhum". O pano acima,
  na via de serviço ao norte do lote, o pega de frente: as projeções do
  Lote 13 caem em x 516 a 703 da janela (34 a 149 m). O prédio branco com
  sacadas cor de madeira, à direita da foto, fica fora da faixa de tela do
  lote e não foi atribuído: as projeções do Lote 15 que caem ali estão a
  mais de 100 m, atrás de outras.
- **AE 2 Lote E.** O ponto alternativo anotado no §90 (−15,832577,
  −47,988145, rumo 80) devolveu um pano de 05/2026 colado ao embasamento:
  o lote ocupa a tela inteira, a 22 m, e nenhum outro lote divide a faixa.
  A torre foi lida com a câmera inclinada 35° para cima. As duas faixas
  ficam a meio caminho entre o centro e cada ponta, e não nas pontas; a
  entrada usa a faixa periódica (sem `faixas_em`), a aproximação mais
  próxima disponível (ver a validação).

Continuam fora a QI 25 Lote 5/17 (Cond. Sargento Wolf), sem pano, e o
Edifício Opus (QELC), coberto pela loja térrea.

Registro: 614 entradas.

## Validação do §91

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test`
(215 e 208, mais 2 ignorados; o teste novo é o 215.º). Geração completa
v88, com 614 entradas:

| | v87 | v88 |
|---|---|---|
| piscinas dos lotes do registro | 101/101 | **110/110** |
| quadras | 51/52 | 51/52 |
| `buraco` | 1.475 | 1.475 |
| `agua_flutuando` | 0 | 0 |
| `piso_flutuando` | 231.877 | 231.877 |
| `tronco_em_piso` | 85 | 85 |

As 9 piscinas a mais são dos dois lotes novos (SGCV Lote 13 e AE 2 Lote
E). Os defeitos não mudam: a faixa das pontas só troca o bloco da parede.

**Faixa das pontas** (recorte da Avenida Contorno, rumo 250, lente do Street
View). O Duetto e o Sports Club saem com uma faixa vertical vermelho-tijolo
só na ponta, como na foto; no v87 eram faixas periódicas ao longo da
fachada toda.

**SGCV Lote 13** (pano "9 Sgcv Lt 12/15 Ae", rumo 189). A torre sai branca,
com janelas de vidro azul, atrás do jardim e das árvores da calçada. As
pilastras brancas altas da foto não têm representação: a fachada é a
parede lisa com as janelas da planta.

**AE 2 Lote E** (pano de 05/2026, rumo 80, câmera a 35° para cima). Dois
erros na primeira leitura:

- a cor `#ece4d6` caiu em WHITE_CONCRETE (`cor_bloco.py`) e a torre saiu
  cinza-clara, ao lado da Via Boulevard creme. Na foto as duas são do mesmo
  creme; a cor passou para `#e8dcc6` (SMOOTH_SANDSTONE), que é a chave da
  Via Boulevard (corrigida depois do v88: vale a partir do próximo mundo);
- a faixa periódica dá **seis** faixas vermelhas na fachada, e a foto tem
  **duas**. Fica como limite: um modo de faixas em posição fixa (a meio
  caminho entre o centro e a ponta) só serviria a esta torre por enquanto.


## 92. Mais 54 prédios do Polo, da QE 40 e da EQ 42/44; o parapeito de alvenaria; o azul-marinho; a data de leitura

### Como chegar no pano oficial

Os pontos do `plano_panos.py` ficam no eixo da rua. Nas ruas comerciais do
Polo e da QE 40, o link `map_action=pano&viewpoint=…` muitas vezes devolve
uma **foto 360° de usuário** (interior de loja, de restaurante, de oficina)
em vez do pano do carro: o Maps escolhe o pano mais próximo do ponto, e as
fotos de usuário ficam coladas às lojas. Dos 23 pontos pedidos nesta rodada, 7
caíram em foto de usuário e 1 em ponto sem pano (tela preta, `panoid`
vazio); os outros 15 deram o pano do carro.

- **A cobertura existe.** A camada de imagens do Maps (`data=!5m1!1e5` no
  link do mapa) mostra as linhas azuis do Street View em todas as ruas do
  Polo e dos conjuntos da QE 40 (vista de 07/10/2026, zoom 17). Clicar na
  linha azul não funcionou: o mapa em 18 e 19 de zoom ficou preto (o
  satélite 3D demora) e os cliques em 17 não abriram o pano.
- **Deslocar o ponto funciona.** Pedir o mesmo pano 15 a 20 m adiante na
  rua, longe da loja da foto de usuário, devolveu o pano oficial (Polo Rua
  10: de −47,977923 para −47,97772 deu o pano de 05/2026; antes, a foto
  interna do Mania Bar).
- Se o link servido tem `!2e10` e o painel mostra o nome de uma pessoa, é
  foto de usuário; `!2e0` e "Google Street View" é o pano do carro.

### Os 54 prédios

| trecho | prédios |
|---|---|
| Polo de Modas Rua 18 | 9 (Lotes 12, 13, 14, 15, 16, 18, 28, 30, 32) |
| Polo de Modas Rua 10 | 7 (Lotes 12, 14, 15, 16, 17, 19, 21) |
| Polo de Modas Rua 11 | 6 (Lotes 4, 6, 13, 15, 17 — Edifício Luz —, 21) |
| Polo de Modas Rua 17 | 6 (Lotes 11, 13, 16, 18, 20, 22) |
| EQ 42/44 CJ A | 5 (Lotes 1, 2, 3, 20, 21) |
| QE 40 CJ N, M, F, Q, I, J e Lote 1 | 16 |
| Polo de Modas Ruas 8, 24 e 5 | 5 (Rua 8 Lotes 3, 5 e 10 — Edifício São José —; Rua 24 Lote 101; Rua 5 Lote 17) |

Fotos: 23 de 05/2026, 14 de 02/2023, 12 de 06/2024 e 5 de 06/2026. 47 têm
loja no térreo, 3 não têm e 4 ficam sem a informação (térreo atrás de
árvore ou de carro). Campos além da cor: 20 com `vidro`, 8 com janela em
fita, 4 com varandas, 4 com `cor_lajes` (as faixas de pastilha azul nas
lajes da Rua 18 Lote 16, da Rua 5 Lote 17 e as duas da rodada anterior),
3 com `cor_faixas` e 1 obra (`inacabado`, Rua 10 Lote 12, em concreto cru
em 06/2024; a foto de 2026 da rua não chega até ele).

Desses 54, **7 são da rodada anterior** (QE 40 CJ Q Lote 4 — Edifício
Branco I —, CJ F Lotes 3, 4 e 16, CJ I Lotes 22 e 24, CJ J Lote 7): foram
anotados em `obs.json` depois da junção do §90 e ficaram fora do registro.
Entram agora com a marca do §92.

Casos:

- **Confirmação por letreiro.** Uma foto 360° de usuário (11/2024) mostra a
  Drogaria Farma Souza com o endereço "QE 40 Conj I Lote 16 Loja 04". O
  Lote 16 já estava no registro (§87, pela posição na tela) como prédio
  cinza-claro de 4 pavimentos com faixas de vidro escuro e faixa terracota
  no 1º andar; a foto, da outra frente da esquina, mostra o mesmo prédio. A
  entrada ganhou a fonte e a janela em fita de vidro escuro.
- **Polo Rua 10, Lotes 15 e 17.** Do pano de frente (rumo 9), o prédio azul
  cai na faixa de tela do Lote 17 e o de tijolo vermelho fica entre ele e a
  fachada do Lote 13. Do mesmo pano olhando a rua (rumo 290), a faixa
  "frente" do quem_na_foto não bate com a foto (o Lote 17 apareceria só na
  borda), mas a faixa total bate, e a ordem dos prédios (pastilha, azul,
  tijolo) é a mesma. A atribuição ficou pela faixa total e pela ordem.
- **Pastilha cinza-oliva** (Rua 11 Lote 15): a cor lida, `#a8a490`, caía no
  prismarinho verde. Foi anotada um pouco mais cinza (`#a8a498`, pedra
  lisa), e a fonte diz isso.
- **Endereços truncados no cadastro.** "POLO DE MODAS 11 QE 40 LT 17
  EDIFÍCIO LUZ RUA" foi anotado como Rua 11 Lote 17 (Edifício Luz); "QE 40
  LT 1", sem conjunto, ganhou um caso no `obs2reg.py`.

### O parapeito de alvenaria

As sacadas em balanço da QE 40 Lote 1 (Pólo de Moda Rua 1, residencial rosa
de 4 pavimentos) têm parapeito cheio, na cor da fachada, e não grade nem
vidro. `generate_tower_balconies` só conhecia `vidro` e `grade`, e qualquer
outro valor virava vidro em silêncio. Novo valor de `varandas.guarda_corpo`:
**`alvenaria`**, com o bloco da parede (`config.wall_block`). Teste novo:
`registry_balcony_rails_are_known` (o guarda-corpo do registro é um dos
três).

### Azul-marinho (chave 8ι)

A pastilha azul-marinho da Rua 11 Lote 6 (`#2c3450`) caía no concreto
cinza. A do Rua 13 Lote 2 (`#2c3e73`, §82, também "pastilha azul-marinho")
caía no concreto azul-royal, vivo demais. Chave nova (40,48,90) →
BLUE_TERRACOTTA, a textura azul-escura e fosca. A primeira tentativa,
(45,52,85), puxava também o grafite `#3c3c40` (empate de 737 contra 730 na
distância ao quadrado); a chave foi afastada. Com (40,48,90), só as duas
pastilhas azul-marinho mudam de bloco em todo o registro (diff contra
`git show HEAD:src/block_definitions.rs`).

### A data de leitura das fontes

O `obs2reg.py` escrevia sempre "lido em 05/10/2026", e as entradas do §85
ao §89 saíram com essa data. Elas foram lidas depois: as do §85, §86 e §87
em 06/10/2026 e as do §88 e §89 em 07/10/2026 (data dos commits de cada
seção). As 208 fontes foram corrigidas, e o `obs2reg.py` passou a usar a
data do dia (ou a dada como argumento). A data da **foto** dessas entradas
estava certa: o padrão 05/2026 do `obs2reg.py` vale para as observações sem
"(foto de …)", e as contagens de cada seção (60 no §82, 47 no §85, 14 no
§86) batem com o número de observações sem data explícita.

Registro: 668 entradas.

## Validação do §92

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test`
(216 e 209, mais 2 ignorados; o teste novo é `registry_balcony_rails_are_known`).
Geração completa v89, com 668 entradas:

| | v88 | v89 |
|---|---|---|
| piscinas dos lotes do registro | 110/110 | 110/110 |
| quadras | 51/52 | 51/52 |
| `buraco` | 1.475 | 1.475 |
| `agua_flutuando` | 0 | 0 |
| `piso_flutuando` | 231.877 | 231.873 |
| `tronco_em_piso` | 85 | 85 |

Os prédios novos são de lote comercial, sem piscina nem quadra, e os
defeitos não mudam (4 blocos de piso a menos).

**Polo Rua 18** (pano "1 R. 18 (Pólo de Modas)", rumo 186). O Lote 16 sai
branco com as faixas azuis nas lajes e vidro verde-azulado, entre o creme do
Lote 18 e a pastilha cinza do Lote 14; o Lote 12, à direita, verde-claro.
Na foto, a mesma ordem.

**QE 40 Lote 1** (pano "3 SRIA II QE 40 Pólo de Moda Rua 1", rumo 337). O
prédio sai rosa, com as varandas de parapeito na cor da parede. As varandas
seguem o ciclo de janelas (`s % 6 < 3`), e não a sacada corrida da foto.

**Polo Rua 11, Lote 6 — erro do renderizador.** Na primeira vista, a
pastilha azul-marinho saiu **marrom-avermelhada**. O mundo estava certo:
nas colunas do contorno do lote há 146 blocos de `blue_terracotta`. O erro
era do `render_view.py`, que não tinha a cor desse bloco, e a busca por
pedaço do nome ("blue_terracotta" contém "terracotta") dava a cor da
terracota comum. A paleta ganhou as terracotas e os concretos que faltavam
(azul, ciano, roxo, magenta, lima, rosa, preto; laranja, magenta, rosa,
roxo, marrom e verde), mais `mud_bricks`, que caía no "mud" escuro, `tuff`
e `calcite`. Refeita a vista, o Lote 6 sai azul-escuro arroxeado, a cor da
terracota azul. As vistas anteriores não foram afetadas: até aqui nenhuma
cor do registro caía na terracota azul.

Script novo de conferência, `col_blocks.py <região> <ciu>`: conta os blocos
das colunas do contorno das edificações de um lote.

## 93. O comércio local do Guará I e as casas que viraram prédio: mais 26

### O que faltava

Depois do §92, fora do registro com 4 pavimentos ou mais (pelo cadastro,
`ed_num_pav` da edificação mais alta do lote) ficaram dois grupos:

- **comércio local do Guará I** (CSIIR das QI, os blocos A e B de lojas com
  apartamentos em cima): 15 lotes CSIIR na lista do plano, nas QI 1, 3, 4,
  10, 11, 14, 16, 18 e 22;
- **lotes residenciais (RO)** em que a casa virou prédio de kitnets ou
  sobrado de 4 pavimentos: **95 lotes**, a maior parte na QE 38 (20), QE 30
  (7), QE 34 (5) e QE 44 (6). É uma categoria que as rodadas anteriores não
  olhavam: o plano de panos (`plano_panos.py`) só listava os CSIIR. Agora
  ele lê a lista de alvos de um arquivo (`ALVOS=ro.json`).

Nas QI do Guará I, o pano costuma ficar na calçada coberta, a 4–7 m da
fachada. A leitura foi feita com a câmera 15° a 20° para cima e `fov=100`
(129° → 136,7° de campo horizontal na janela de 647 px, no
`quem_na_foto.py`).

### Os 26

| grupo | prédios |
|---|---|
| comércio local do Guará I | 17 (quatro deles de 3 pavimentos no cadastro, vizinhos dos alvos na mesma foto: QI 18 Bloco B Lotes 29, 23 e 11, QI 4 Bloco A Lote 16): QI 14 Bloco A Lotes 4/10, 16/22 e 28/36 (açougue Opa!); QI 14 Bloco B Lote 5/11/17; QI 18 Bloco A Lote 22/28; QI 18 Bloco B Lotes 29, 23, 17 e 11; QI 22 Bloco B Lote 11; QI 16 Bloco B Lote 37; QI 11 Bloco B Lote 29/37 (Giraffas); QI 3 Bloco B Lote 29/37; QI 1 Bloco A Lote 16/22; QI 10 Bloco A Lote 4/10 (Supermercados Veredas); QI 4 Bloco A Lotes 4 e 16 |
| lotes RO | 9: QI 1 CJ X Lotes 26 e 32; QE 38 CJ U Lotes 6 e 8; Q 36 CJ B Lote 15; QE 42 CJ A Lote 6; QE 34 CJ J Lote 19; QE 9 CJ I Lote 54; QE 30 CJ T Lote 1 (o Edifício Ampla, confirmado pelo letreiro da entrada) |

Fotos: 10 de 06/2026, 7 de 06/2024, 5 de 10/2018 (QI 14 e QI 18 Bloco B,
as únicas), 3 de 03/2022 e 1 de 05/2026. 10 têm loja no térreo e 15 não
têm (as casas, e os blocos B da QI 18, residenciais na frente). Campos além
da cor: 9 com `vidro`, 8 com varandas (5 de grade, 3 de vidro), 4 com
janela em fita, 1 com `cor_lajes` (a faixa de pastilha xadrez preto e
branco da QI 3 Bloco B, anotada como cinza) e 1 com `cor_faixas` (as caixas
de janela de pastilha azul-marinho do Supermercados Veredas, chave 8ι).

Casos:

- **Data da foto anotada sem ler.** Na QI 1 Bloco A, a primeira anotação
  dizia "foto sem data no painel; o pano é da série de 06/2026", porque o
  painel não aparecia na captura. Era suposição. Uma segunda captura mostrou
  06/2026, e a anotação foi refeita com a data lida.
- **Quatro formatos de endereço** que o `obs2reg.py` não conhecia: "GUARÁ I
  QI 1 CJ X LT 32" (conjunto residencial do Guará I), "GUARÁ II Q 36 CJ B
  LT 15" ("Q", sem "E"), além de "QE 40 LT 1" do §92. O caso de reserva
  aceita agora `QI|QE|EQ|Q`, com conjunto ou área especial opcional.
- **QE 9 CJ I Lote 54.** A edificação de 4 pavimentos do cadastro tem 50 m²
  e fica nos fundos do lote; da rua só aparecem os dois andares de cima,
  acima do telhado da casa da frente.
- **Ficaram de fora** dois alvos: o QE 1 (EPTG) "Edifício", escondido atrás
  do letreiro da loja da esquina; e o QI 10 Bloco A Lote 16, a 24 m, de
  trás da fachada do supermercado.

Registro: 694 entradas.

## Validação do §93

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test`
(216 e 209, mais 2 ignorados). Geração completa v90, com 694 entradas:

| | v89 | v90 |
|---|---|---|
| piscinas dos lotes do registro | 110/110 | 110/110 |
| quadras | 51/52 | 51/52 |
| `buraco` | 1.475 | 1.475 |
| `agua_flutuando` | 0 | 0 |
| `piso_flutuando` | 231.873 | 231.876 |
| `tronco_em_piso` | 85 | 85 |

**QE 38 CJ U** (pano "6 Sria II Qe 38 Conjunto A U", rumo 102). O Lote 8
sai em pastilha branca com as janelas de vidro azul, e o Lote 6, à
esquerda, verde-azulado (prismarinho) com janelas em fita, entre o salmão e
o tijolo dos vizinhos. Na foto, a mesma sequência.

**QI 10 Bloco A, Supermercados Veredas** (rumo 159, câmera 20° para cima).
Com `cor_faixas` azul-marinho e `faixas_em = vaos`, a faixa ocupou as
prumadas de janela inteiras, e a fachada saiu quase toda azul-escura; na
foto a pastilha branca domina e o azul fica só nas caixas de janela
salientes. O `faixas_em` foi tirado (depois do v90; vale a partir do
próximo mundo): a faixa volta a ser a periódica, mais estreita. Uma caixa
de janela saliente revestida de outra cor continua sem representação.

## 94. Mais 32 casas e prédios de lote residencial; os pavimentos do cadastro contra a foto

### Os 32

Continuação do levantamento dos lotes RO (residenciais) com 4 pavimentos ou
mais no cadastro (§93), pelo plano de panos com `ALVOS=ro.json`, e as duas
observações que tinham ficado da rodada anterior (QI 2 CJ I Lote 24 e QE 26
CJ L Lote 2).

| quadra | lotes |
|---|---|
| Guará I, QI 1, 2, 4, 7, 9, 10, 11, 14, 18 e 22 | QI 1 CJ Q 104/114; QI 2 CJ I 24 e CJ R 114; QI 4 CJ Q 84 e CJ R 104; QI 7 CJ R 75 (Residencial V.M.B.); QI 9 CJ Z 15; QI 10 CJ I 124; QI 11 CJ U 104 (loja Polyelle); QI 14 CJ B 5; QI 18 CJ F 54; QI 22 CJ U 75 |
| Guará I, QE 3 e QE 4 | QE 3 CJ I 4 e 14, CJ M 55; QE 4 CJ D 115, CJ F 175, CJ J 35 |
| Guará II, QE 13, 15 e 19 | QE 13 CJ J 15; QE 15 CJ B 36 e 38, CJ N 6 e 8, CJ R 46; QE 19 CJ I 38, CJ L 2 |
| Guará II, QE 26, 28, 30 e 34 | QE 26 CJ L 2; QE 28 CJ T 28 e 32; QE 30 CJ S 4; QE 34 CJ R 38, CJ S 15 |

Fotos: 12 de 06/2024, 11 de 06/2026, 3 de 05/2026, 2 de 06/2023, 2 de
10/2018 e 2 de 04/2019. 22 sem loja no térreo (as casas e os prédios de
kitnets, atrás de portão de garagem), 9 com loja e 1 sem informação. Campos
além da cor: 8 com varandas (6 de grade, 2 de vidro), 7 com `vidro`, 2 com
janela em fita, 2 com `cor_lajes` e 2 com `cor_faixas`.

Confirmações por letreiro, além da posição na tela: a distribuidora Zero
Grau ("QI 2 Conj. I Lote 24") e o Residencial V.M.B. ("QI 07 Conj. R Lote
75", na fachada).

Casos de cor:

- **Verde-oliva acinzentado** (QE 15 CJ B Lote 36). A cor lida, `#7c8064`,
  caía no prismarinho, verde-azulado. Anotada um pouco mais quente,
  `#808060`, vai para a terracota verde, oliva; a fonte diz isso.
- **Contraluz** (QI 10 CJ I Lote 124). A foto é contra o sol; a cor foi
  tomada na parte à sombra.

### Os pavimentos do cadastro contra a foto

O registro não mexe na altura: o número de pavimentos vem do cadastro
(`ed_num_pav`). Nas casas dos lotes RO, a foto mostra muitas vezes **um
pavimento a menos** que o cadastro (QE 15 CJ N Lote 6: 4 no cadastro, 3 na
foto; QE 3 CJ M Lote 55: 5 e 4; Q 36 CJ B Lote 15: 4 e 3 mais o terraço).
Parece que o cadastro conta o terraço ou a caixa-d'água coberta como
pavimento, mas três casos não bastam para mudar a altura. As entradas
dizem "N no cadastro" na descrição. Três lotes ficaram de fora:

- QI 2 CJ R Lote 85: 4 pavimentos no cadastro, e a foto de 06/2026 mostra
  uma casa de 2;
- QE 28 CJ L Lote 13: da rua só se veem o muro das garagens e uma árvore;
- QE 32 CJ U Lote 13: o prédio recuado cabe também na faixa de tela de dois
  lotes do CJ S, a 30 m.

Também ficaram de fora a QE 19 CJ C (foto tapada por um veículo colado à
câmera).

Registro: 726 entradas.

## Validação do §94

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test`
(216 e 209, mais 2 ignorados). Geração completa v91, com 726 entradas:

| | v90 | v91 |
|---|---|---|
| piscinas dos lotes do registro | 110/110 | 110/110 |
| quadras | 51/52 | 51/52 |
| `buraco` | 1.475 | 1.475 |
| `agua_flutuando` | 0 | 0 |
| `piso_flutuando` | 231.876 | 231.866 |
| `tronco_em_piso` | 85 | 85 |

**QI 18 CJ F Lote 54** (pano "64 Sria I Qi 22 Qi 18 Conjunto F U", rumo
249). O prédio sai em pastilha bege com as prumadas vermelho-escuras, como
na foto. A testeira de letreiro sobre as lojas do térreo sai roxo-escura:
é a cor sorteada por prédio da paleta das vitrines (`VITRINE_COLORS`), e
não uma cor do registro; na foto, os letreiros são pretos. A testeira
continua genérica.

## 95. Mais 25 lotes residenciais; o cinza médio (chave 8κ); os becos sem Street View

### Os 25

Continuação dos lotes RO com 4 pavimentos ou mais (§93, §94), agora na QE
38 e nas QE 19 a 50 do Guará II, mais a QE 9 do Guará I:

| quadra | lotes |
|---|---|
| QE 38 | CJ A 79 e 98; CJ J 34; CJ K 40; CJ L 21, 36 e 38; CJ N 6 (obra em 06/2024); CJ T 6B |
| QE 19, 24, 26, 28, 30 e 32 | QE 19 CJ O 13 (fachada-cortina, igreja Sara Nossa Terra); QE 24 CJ H 33; QE 26 CJ G 40 e CJ U 46; QE 28 CJ A 13; QE 30 CJ H 11 (fachada-cortina) e CJ L 20 e 22; QE 32 CJ H 11 |
| QE 42, 44, 46 e 50 | QE 42 CJ I 1 e 2; QE 44 CJ K 22; QE 46 CJ M 9 e 11; QE 50 CJ J 20 |
| Guará I | QE 9 CJ B 164 |

Fotos: 12 de 06/2024, 10 de 06/2026, 2 de 04/2019 e 1 de 05/2026. 22 sem
loja, 2 com loja, 1 sem informação. Campos além da cor: 11 com `vidro`, 8
com varandas (5 de grade, 3 de vidro), 3 com janela em fita, 2 com
`cor_lajes`, 1 com `cor_faixas` e 1 obra (`inacabado`, QE 38 CJ N Lote 6,
6 pavimentos em tijolo sob tela verde em 06/2024).

As 16 primeiras foram lidas em 07/10/2026 e juntadas em 08/10; o
`obs2reg.py` pôs a data do dia da junção, e as fontes foram corrigidas para
07/10.

Confirmações por número na fachada: a placa "QE 26 U 46" e o "33" no muro
da QE 24 CJ H. O QE 38 CJ L Lote 21 foi visto também da outra rua: a mesma
fachada branco-gelo de vidro verde.

**QE 38 CJ T Lote 6B.** Torre de kitnets de 4 a 5 pavimentos em tijolo
aparente, num lote de 64 m², com escada metálica externa. Habitada, com
janelas e vidros: entra como cor de tijolo, não como obra.

### O cinza médio neutro (chave 8κ)

A casa cinza-chumbo da QE 30 CJ L Lote 20 (`#74787c`) caía no
**prismarinho** verde-azulado. Não era só ela: todo cinza neutro entre ~95
e ~125 ia para o prismarinho, porque a chave do concreto cinza é (75,76,80)
e a do cinza-claro (140,140,135), e o prismarinho (95,128,107) ficava mais
perto do meio. Anotar a cor mais escura (`#6c7074`) não resolveu: também
caía no prismarinho.

Chave nova (100,104,108) → STONE, a pedra cinza-média. Posições testadas
(diff contra o registro e as observações):

| chave | o que mais mudaria |
|---|---|
| (118,120,122) | o malva-amarronzado da QE 40 CJ N Lote 7, o oliva da QE 15 CJ B Lote 36 e dois marrons-acinzentados |
| (104,108,112) a (114,118,122) | sempre o malva da QE 40 CJ N Lote 7 |
| **(100,104,108)** | só dois grafites: as molduras do Resid. Essencial (QI 31 Lote 8, `#5d6266`) e as fachadas-cortina da QE 19 e QE 30 (`#606870`), que passam do concreto cinza para a pedra |

Os dois grafites (93 a 112 de luminância) ficam a distância parecida dos
dois blocos; a pedra está até mais perto da cor lida. O teste
`declared_colours_map_to_one_block` ganhou o cinza-chumbo (pedra) e a
pastilha azul-marinho do §92 (terracota azul). Nenhuma cor do registro que
hoje cai no prismarinho é neutra: todas têm saturação de 0,11 ou mais.

### Os becos sem Street View

Dos 48 alvos RO que restavam depois do §94, boa parte fica nos becos de
pedestre da QE 38 e da QE 34. Cinco pontos pedidos nesta rodada voltaram
sem pano (tela preta, `panoid` vazio), e um pano conhecido aberto em
seguida carregou normalmente: o navegador estava bem, e esses becos não têm
cobertura. Esses lotes só podem vir da ortofoto (cor do telhado, não da
fachada) ou de outra fonte.

Registro: 751 entradas.

## Validação do §95

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test`
(216 e 209, mais 2 ignorados). Geração completa v92, com 751 entradas:

| | v91 | v92 |
|---|---|---|
| piscinas dos lotes do registro | 110/110 | **111/111** |
| quadras | 51/52 | 51/52 |
| `buraco` | 1.475 | 1.475 |
| `agua_flutuando` | 0 | 0 |
| `piso_flutuando` | 231.866 | 231.842 |
| `tronco_em_piso` | 85 | 85 |

A piscina a mais é de um dos lotes novos. **QE 30 CJ L** (pano "20 Sria II
Qe 30 Conjunto L", rumo 62): a casa cinza-chumbo do Lote 20 sai cinza, em
pedra (262 blocos de `stone` nas colunas do contorno, `col_blocks.py`),
entre as casas creme dos vizinhos, como na foto; no v91, com a cor da
leitura, teria saído verde-azulada.

## 96. Mais 22 prédios do Polo e da QE 40; o letreiro da pizzaria; o parapeito de alvenaria de novo

### Os 22

| trecho | prédios |
|---|---|
| Polo de Modas Rua 2, 3, 5 e 7 | Rua 2 Lote 9 (esquina); Rua 3 Lote 4; Rua 5 Lotes 7, 9 e 25; Rua 7 Lotes 11 (Edifício Mirante do Parque), 13 (Edifício Marta) e 15 |
| Polo de Modas Rua 12, 15, 17, 19, 20 e 24 | Rua 12 Lotes 31 e 33; Rua 15 Lote 64; Rua 17 Lote 4; Rua 19 Lote 10; Rua 20 Lote 11; Rua 24 Lotes 85, 87 e 113 |
| QE 40 | CJ Q Lote 13; CJ R Lotes 16, 18, 19 e 20 |

Fotos: 11 de 05/2026 e 11 de 06/2024. 16 com loja no térreo, 4 sem (os
três residenciais da Rua 7, de entrada por escadaria, e a Rua 24 Lote 85,
de garagem), 2 sem informação. Campos além da cor: 11 com `vidro`, 6 com
janela em fita, 5 com varandas (3 de grade, 2 de **alvenaria**) e 4 com
`cor_lajes`.

- **Confirmação por letreiro.** A Pizzaria Vitória traz "QE 40 Rua 15 Lote
  64 Loja 01" no letreiro, e o quem_na_foto põe o Lote 64 da Rua 15 na
  mesma faixa de tela. Torre estreita de 6 pavimentos em amarelo-creme
  desbotado, com o reboco caído numa faixa.
- **O parapeito de alvenaria do §92 em mais dois prédios.** A Rua 2 Lote 9
  (esquina) tem sacadas corridas de parapeito cheio de granilite que
  contornam a esquina; a Rua 20 Lote 11, parapeitos de pastilha xadrez.
  As duas usam `guarda_corpo = alvenaria`.
- **Vizinhos conferidos.** A Rua 5 Lote 11 (sacadas curvas verde-sálvia,
  §82), a Rua 17 Lotes 2 e 6 (§86) e a Rua 20 Lotes 13 e 15 (§86) batem
  com as fotos desta rodada.
- **Cores tomadas à sombra.** O verde-claro da Rua 20 Lote 11, ao sol
  quase branco, caía no arenito liso; o lilás da QE 40 CJ R Lote 16, ao
  sol, na argila azulada. Os dois foram lidos na parte à sombra, que é a
  cor do reboco sem o reflexo; as fontes dizem isso. O marrom das lajes do
  Edifício Mirante do Parque (`#9c7c5c`) caía na terracota verde; anotado
  `#8c6450`, vai para a terracota cinza-clara, que é marrom.
- **Ficaram de fora.** A Rua 11 Lote 32: de dois panos, o prédio de
  sacadas brancas cai entre as faixas de tela do Lote 32 e do Lote 30 (já
  no registro). E a QE 40 CJ I e CJ J: dois pontos mais deram fotos de
  usuário (uma academia), e a rua interna desses conjuntos não parece ter
  pano do carro.

O levantamento parou com a extensão do Chrome desconectada.

Registro: 773 entradas.

## Validação do §96

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test`
(216 e 209, mais 2 ignorados). Geração completa v93, com 773 entradas:

| | v92 | v93 |
|---|---|---|
| piscinas dos lotes do registro | 111/111 | 111/111 |
| quadras | 51/52 | 51/52 |
| `buraco` | 1.475 | 1.475 |
| `agua_flutuando` | 0 | 0 |
| `piso_flutuando` | 231.842 | 231.842 |
| `tronco_em_piso` | 85 | 85 |

**QE 40 CJ R** (pano "18 Sria II Qe 40 Conjunto R", rumo 37). Da esquerda
para a direita, como na foto: a pastilha azul do Lote 22 (§82), o
bege-acinzentado do Lote 20, a torre branca do Lote 19, o grafite baixo do
Lote 18 e o lilás do Lote 16, com as sacadas de grade.

Depois da junção, o Chrome voltou e o levantamento seguiu (QE 40 CJ J, M,
N e D); essas observações entram no §97.

## 97. Mais 10 prédios da QE 40 (CJ D, F, J, M e N); o campo de visão da janela menor

### Os 10

| conjunto | lotes |
|---|---|
| QE 40 CJ J | Lotes 18, 19, 22 (esquina) e 26 |
| QE 40 CJ D | Lotes 41 e 44 |
| QE 40 CJ F | Lotes 23 e 24 |
| QE 40 CJ M | Lote 20 (Ferragista 40) |
| QE 40 CJ N | Lote 11 (kitnets) |

Fotos: 5 de 06/2024, 4 de 02/2023 e 1 de 04/2019. Os vizinhos do registro
que aparecem nas mesmas fotos conferem: o Lote 17 do CJ J (branco com
sacadas de gradil, §82) e o Lote 25 do CJ J (a torre branca da Mecânica
Mineira, §86).

### O campo de visão da janela menor

A janela do Chrome passou de 647 para 591 px de altura. O `fov` da URL do
Street View é o campo **vertical**, e o horizontal depende da proporção da
janela: com `fov=100`, era 136,7° em 1366×647 e passa a 140,1° em
1366×591 (2·atan(tan(50°)·1366/591)). O `quem_na_foto.py` usa o horizontal;
as leituras desta rodada usam 140,1°.

### Onde não há pano

Dos pontos tentados no CJ C, D e F, metade voltou sem pano (tela preta,
`panoid` vazio). Um ponto do Polo a 30 m de um pano usado no §96 também
voltou preto, e o pano conhecido, aberto em seguida, deixou o navegador
travado: daqui não dá para separar falta de cobertura de falha do serviço.
A rodada parou aí.

Registro: 783 entradas.

## Validação do §97

`cargo fmt --check`; `clippy -D warnings` nos dois modos; `cargo test`
(216 e 209, mais 2 ignorados). Geração completa v94, com 783 entradas:
piscinas 111/111, quadras 51/52, `buraco` 1.475, `agua_flutuando` 0,
`piso_flutuando` 231.842 e `tronco_em_piso` 85 — iguais ao v93.

**QE 40 CJ J** (pano "24 Sria II Qe 40 Conjunto J M", rumo 333). Os
prédios brancos de sacadas de grade (Lotes 17, 18 e 19) saem lado a lado
no centro, com o creme do Lote 19 e as sacadas, entre o marrom e o rosa
dos vizinhos, como na foto.

Durante a validação o Chrome voltou e travou várias vezes. Uma observação
de método: quando o pano demora, a tela fica preta **com** o `panoid` na
URL e o título do pano carregado, e a imagem aparece depois de mais 10 a 20
s; a tela preta **sem** `panoid` na URL é falta de cobertura.

# Virtualização do Colégio Rogacionista (Sede): registro documental

Piloto experimental de virtualização de interiores. Lote `00152I6B0335` (QE 38 AE 8 Lote B, Guará II). Uso sem publicação direta nem monetização, por decisão do usuário em 02/11/2026. As fotos são de terceiro e não entram no repositório.

**Estado atual (convenções, regras, ferramentas e valores em uso): [`ROGACIONISTA_ESTADO.md`](ROGACIONISTA_ESTADO.md).** Este arquivo é o diário cronológico, com a evidência de cada decisão; as seções "Fontes", "Medidas" e "Pipeline adotado" logo abaixo são da fase 1 (01 e 02/11/2026) e estão superadas onde o estado atual disser outra coisa.

Tudo aqui foi medido ou testado em 01 e 02/11/2026. O que é estimativa está marcado como estimativa.

## Fontes

| Fonte | O que dá | Limite |
|---|---|---|
| 60 Photo Spheres de Higor Francis (Fotos360), 02/2024, 5952×2976 | Imagem, posição e rumo declarados | Posição e rumo não são medidos: há erros de metros e dezenas de graus |
| Metadados `photometa` do Google | Nível (39 no térreo, 21 no superior) e ligações (62) | O campo de profundidade dessas esferas é vazio: só separa céu e chão |
| Foto aérea do GDF, `Imagens/2021_50CM` | Telhados, posição do ginásio | Não mostra interior |
| Cadastro do GDF, `edificacao` | Contorno do prédio, eixo de 83,1° | Diz 1 pavimento e 4.308 m²; o prédio tem 2 níveis |
| DAP (Depth Any Panoramas) | Profundidade por foto, 1024×512 | Inferência de IA; subestima a câmera no ginásio (1,6 m contra 3,2 m) |
| Any3R | Poses e nuvem | Poses rejeitadas; só usada nos primeiros testes |

Lista completa das fotos e do que cada uma mostra: `data/rogacionista/catalogo.json`. Pose final de cada esfera: `data/rogacionista/poses_finais.json`; para as 12 esferas do pátio e do mezanino, vale `data/rogacionista/ajuste_patio.json`. O arquivo `esferas.csv` é anterior ao ajuste à mão e ficou só como histórico.

## Medidas

Lidas por razão de ângulos sobre as fotos, com `tools/rogacionista/recorte.py`. Numa parede vertical, `altura/câmera = 1 + tan(ângulo ao objeto)/tan(ângulo ao chão)`, sem IA e sem escala externa. Dependem do tamanho suposto da referência.

| Medida | Valor | Evidência | Situação |
|---|---|---|---|
| Altura da câmera | 1,75 m | Porta da Sala 15: razão 1,198 com folha suposta de 2,10 m. Patamar da escada na linha do horizonte, com cerca de 10 degraus de 17,5 cm. DAP, sem escala: mediana de 1,758 m | Três fontes concordam; a porta e os degraus são tamanhos supostos |
| Forro do térreo | 3,03 m | Razão 1,734 em parede sob o mezanino (esfera 13); picos de teto de 3,0 m | Estimativa |
| Entre níveis | 3,20 m (±0,10) | Escada vista de frente na esfera 10: base a −24°, topo a +8,7° até +9,7°, largura aparente de 17,5° na base e 7,8° no topo, logo lance de 4,89 m e desnível de 3,10 a 3,26 m. Substitui a estimativa anterior de 3,35 m | Medida direta, dependente da altura da câmera |
| Guarda-corpo | parapeito de 0,72 m; corrimãos a 1,25 e 1,43 m; aletas de 3,85 a 4,90 m do piso do térreo, a cada 1,5 m | Esferas 13 e 10, no plano do parapeito (substitui 1,13 m) | Estimativa |
| Telhado do corredor | Plano, a 7,15 m; só 1,8 m a partir da parede | Esfera 47: borda em 67,1° e parede em 39°, sem a inclinação da foto. Esfera 13: 7,25 m na borda e na parede. Esferas 44 e 46 ficam sob ele; esfera 45, junto à borda | Medida. Substitui beiral de 6,15 m e telhado até o parapeito, que estavam errados |
| Topo do bloco norte e faixa azul | Parede até 5,85 m; faixa de 5,80 a 7,10 m | Esfera 13: 20° e de 20,7° a 26,5° | Medida; o recuo de 50 cm da faixa é estimado |
| Portal do bloco norte | u de 6,34 a 8,20 m; lintel a 2,68 m | Esfera 10: az 119° e 153°, lintel a 14,2° em 3,7 m. Esfera 13: az −79° e −69,8° | Medida |
| Pano de vidro ao norte | v = −29,6; viga de 3,0 a 3,5 m; vidro até cerca de 8,1 m | Esfera 10: viga de 11° a 17°. Esfera 13: vidro de 5° a 19° | Medida a leste; a oeste é estimativa |
| Abertura de luz | De 7,15 a cerca de 8,1 m, nos três lados, acima do telhado do corredor | Esfera 12 a oeste (18° a 19°); esfera 45 a leste (8° a 10°); esferas 43 e 10 a sul, que triangulam a borda da cortina em v ≈ −1,3 e z ≈ 8,1 | Medida a sul; a leste e a oeste, uma leitura cada |
| Coluna | diâmetro 0,70 m, topo 8,87 m | Largura aparente na esfera 12; topo pela esfera 45, sem a inclinação | Estimativa |
| Treliça | Plana, módulo de 2,45 m, camadas a 8,7 e 10,05 m | Ver "Treliça" abaixo | Medida |
| Arco da cobertura | Apoio a 9,95 m nas calhas; cumeeira a cerca de 11,0 m | Ver "Treliça" abaixo | Cumeeira medida; forma estimada |
| Parapeito | Eixos em u = −4,25 e 12,65; v = −3,95; 21 cm | Contorno na face interna; capa na esfera 47 | Medida |
| Sala de aula | Sala 06: 7,74 × 5,70 m; Sala 15: 6,43 × 7,04 m; Sala 17: 7,13 × 7,46 m; forro 3,1 m | Ver "Tamanho das salas" | Medida; ±0,1 m na leitura e ±3% na escala |
| Câmera nas fotos do ginásio | cerca de 3,2 m acima da quadra | Trave de futsal de 2 m dá 3,27 m; aro de 3,05 m dá 3,12 m (esfera 30) | Tamanhos oficiais supostos |
| Nível da quadra | cerca de 0,2 m abaixo do corredor | Aro a +3,5° e base do poste a −6° (esfera 31) | Uma única leitura |

## Pipeline adotado

1. `sift.py`, `casa2.py`, `sfm_g2.py`: pontos SIFT e rumos relativos entre fotos.
2. DAP: profundidade por foto.
3. `alinha.py`: rumo pelos eixos do prédio (múltiplos de 90° preservados).
4. `planos.py`: piso, teto e paredes viram planos exatos; objetos mantêm a profundidade da IA. Camada de fundo atrás dos objetos.
5. `alinha_planos.py`: posição fazendo coincidir os mesmos planos de parede entre esferas vizinhas.
6. `exp_esf.py`: dados do modo Andar. `tsdf.py`, `texmesh.py`: maquete. `fase5.py`: blocos e `.schem`.

Os planos cobrem, em mediana, 90% da área de cada esfera (p10 de 73%).

## Correções, com evidência

| Correção | Evidência |
|---|---|
| Prédio tem 2 níveis, não 1 | Foto da esfera 47: mezanino com salas numeradas e guarda-corpo |
| Ginásio é o telhado ao sul, cerca de 31 × 18 m | Foto aérea; a esfera 31 fica a oeste dele, com a grade voltada para leste |
| Esferas 29 e 30 ficam cerca de 20 m entre si, não 3 m | Círculo central da quadra: a oeste na 29, a nordeste na 30 |
| Rumos de 11 esferas mudaram 15° ou mais | Nitidez das paredes nos eixos do prédio e SIFT: resíduo mediano de giro em 44 arestas caiu de 7,6° para 2,9° |
| Posições ajustadas (mediana 1,3 m, p90 3,7 m; o máximo de 22,6 m é o ginásio) | Árbitro SIFT: erro mediano de direção 6,6° contra 9,5° do Google |

O resíduo de giro não é totalmente independente, porque as arestas SIFT entram no cálculo dos rumos. O erro de direção é independente: as direções SIFT não entram no alinhamento por planos.

## Métodos testados e rejeitados

| Método | Por que foi rejeitado |
|---|---|
| Poses do Any3R em 512 px | Erro de 4,9 m e até 123° de rumo contra o Google; pé-direito impossível de 1,9 m |
| Paredes planas com foto colada | Não representa volume; rejeitado pelo usuário |
| Ajuste de feixes com SIFT | Grafo fraco: altura entre níveis de −0,35 a +1,06 m, deriva de até 13,8 m |
| Inversão de 180° da esfera 29 | **Erro meu:** os 100 pontos casados eram falsos, pela simetria das linhas da quadra; desfeita ao ver as fotos inteiras |
| Afirmação de que a quadra fica 1,4 m abaixo do corredor | **Erro meu:** as fotos 29 e 30 é que foram tiradas de um ponto alto |
| Teste de espaço livre para giros de 90° | Instável: aplicou 26 giros e contradiz ligações SIFT fortes |
| Busca fotométrica de pose | As duas direções de um par divergem 2,4 m e 19°; só 6% a 13% da imagem era comparada |
| Medidor fotométrico como árbitro | Com cobertura total, nota perto de zero para qualquer conjunto de poses |
| Altura entre níveis por projeção | Valores de 2,4 a 4,6 m, curva sem pico |
| Correlação de paredes para posição | Pior que o Google no árbitro SIFT (13,6° contra 9,5°) |

## Modelagem manual: pátio e mezanino (piloto)

Decisão de 02/11/2026: em vez de insistir na reconstrução automática, modelar peça por peça, usando fotos e medidas como referência. O modelo está em `tools/rogacionista/modelo_patio.py`, e cada peça, com sua evidência e situação (medida, estimada ou inferida), em `data/rogacionista/modelo_patio_pecas.csv`.

### Ajuste por pontos lidos à mão

Em `data/rogacionista/observacoes.csv` estão 74 leituras em 12 fotos, resolvidas juntas por `tools/rogacionista/ajuste_pontos.py`. O resultado fica em `data/rogacionista/ajuste_patio.json`.

- **Erro de azimute:** mediano de 0,1°, máximo de 0,8°.
- **Escala:** vem só do contato com o piso e da altura da câmera (1,75 m).
- **Colunas, sem impor retângulo:** fileira leste u = 11,60 / 11,59 / 11,59; oeste u = −3,21 / −3,18 / −3,21; fileiras em v = −27,8, −15,4 e −5,5.
- **Pilares do lado sul:** espaçados 4,92 e 4,99 m.
- **Erros que isso revelou:** a pose anterior da esfera 43 estava a 9,8 m do lugar, e a da 44 a 11,5 m.

Conferências independentes das leituras: o plano do parapeito, v = −3,96 (4 fotos), cai sobre os pilares em v = −4,03; a esfera 43 foi parar no topo da escada, como a foto mostra.

Ressalva antiga, já resolvida: a foto aérea colocava o telhado do pátio a leste e ao sul da grade de colunas. Ver "Foto aérea e cadastro".

### Versão 2: paredes, pisos, portas e escadas

Estado atual: 353 peças em `data/rogacionista/modelo_patio_pecas.csv`; a contagem por situação está no próprio arquivo. "Medida" vale para a posição; a aparência pode ser simplificada. As versões anteriores estão em `tools/rogacionista/modelo_patio_v1.py` e `modelo_patio_v2.py`.

**Planos pelo contorno do piso.** `contorno_piso.py` lê, em cada coluna da foto, o ângulo onde o chão termina e, com a altura da câmera, calcula a posição. Só usa a segmentação; nenhuma distância vem de IA.

| Plano | Valor |
|---|---|
| Térreo, parede sul | v = −0,45 (a IA dava −1,85, erro de 1,4 m) |
| Térreo, parede leste | u = 14,25 |
| Térreo, parede oeste | u ≈ −4,95 |
| Mezanino, parapeitos | u = −4,35 e 12,75; v = −3,85 |
| Mezanino, paredes | u = −7,15 e 15,55; v = −0,25 |

**Pisos.** Regiões lidas no mapa retificado (`piso_retificado.py`): bege no centro, granilite sob o mezanino, cerâmica branca ao norte de v = −24,9, faixa tátil em u ≈ 7,6 e v ≈ −1,35. As amostras vêm das próprias fotos e se repetem em espelho. O reflexo é um efeito de desenho do visualizador, uma cópia invertida do modelo sob o piso a 91% de opacidade; não é dado medido.

**Portas e janelas.** 28 vãos em `data/rogacionista/vaos.csv` e 8 placas em `placas.csv`, com batente em relevo e a imagem real recuada no fundo.

**Escada principal.** Pé pelo contato com o piso em 3 fotos; lance de 4,89 m e largura de 1,21 m pela razão de larguras na esfera 10; 18 degraus de 17,8 cm por conta. A sustentação que faltava foi lida na esfera 13: 5 pilares, viga a 2,45 m e intradorso inclinado. O corrimão azul interno e as aletas vêm da esfera 10, de frente.

**Segunda escada.** Fica num vão a leste, junto à parede sul, com o pé em u ≈ 15,75, e não onde a versão anterior a pôs. Esfera 14: pé a 2,8 m, lados em az 0,1° e 34°, 10 degraus contados, topo na linha do horizonte. O piso de 22,5 cm por degrau é conta aproximada, e o segundo lance não foi modelado.

**Corredor oeste.** Continua até um portão em u = −14,1 (esfera 15, base a −6,5°, 15,4 m). As paredes levam imagem real; o bebedouro e o que há junto delas ficam achatados na parede.

### Inclinação das fotos

`inclinacao.py` mede a inclinação de cada foto pelas verticais do prédio: numa panorâmica nivelada, uma vertical real é vertical na imagem. 11 das 12 fotos dão entre 0,84° e 1,15°, quase todas na mesma direção da imagem, o que sugere um desvio fixo do equipamento. A esfera 46 destoa (59° contra cerca de 140°); nela usei o valor típico das outras. Até 02/11 isso era ignorado; a 10 m, 1° vale 17 cm. O resultado está em `data/rogacionista/inclinacao.json`, e as imagens e `sobrepoe.py` já o usam. As poses de `ajuste_patio.json` foram resolvidas antes disso e não foram refeitas, porque os azimutes em contato com o piso quase não mudam.

### Treliça

`nos_trelica_3d.py` acha junções em cada foto, lança os raios e vota numa grade de 10 cm: um nó real recebe raios de muitas fotos no mesmo ponto. Os nós com apoio de 8 a 10 fotos formam duas grades, ambas planas:

| Camada | Altura | Grade (módulo de 2,45 m) |
|---|---|---|
| Superior | 10,05 m (quase todos os nós entre 9,8 e 10,3) | u = 0,45 + 2,45·i; v = −4,3 − 2,45·j |
| Inferior | 8,7 m (quase todos entre 8,5 e 9,1) | Defasada meio módulo |

Três conferências independentes:

- **Colunas:** a grade inferior passa sobre as colunas (u = −3,25 e 11,45; v = −5,5, −15,3 e −27,55, contra −3,2 e 11,6; −5,5, −15,4 e −27,8). Nenhuma coluna entrou na votação.
- **Planta retificada:** as grades aparentes de 3,06 e 2,50 m, a 10,3 m, dão exatamente 8,6 e 10,1 m com módulo de 2,45 m.
- **Estrutura:** um pé-direito de 8,87 m na coluna encaixa no nó inferior.

**Arco:** acima da treliça plana, a cobertura forma um arco. A linha vermelha dupla da cumeeira (u ≈ 3,9) dá 11,0 m nas esferas 12 e 45; a calha, 9,95 m pelas esferas 13 e 45. A parábola e o passo das terças são estimados. A sobreposição na esfera 12 confirmou os nós da treliça, com desvio de cerca de 1° (10 a 15 pixels no recorte), mas não foi conclusiva para o arco: ele se apoia só nessas leituras.

**Sobre a impressão de teto baixo:** a medição não confirma que o teto real seja mais alto que o modelo anterior. A estrutura vermelha é, na verdade, mais baixa do que eu tinha modelado (8,7 e 10,05 m, contra 9,3 e 11,0 m). O topo do arco ficou igual, cerca de 11 m. Os valores antigos vinham de paralaxe entre duas fotos sem corrigir a inclinação.

### Salas de aula, janelas, portão, rampa e banheiros

Todas as leituras abaixo descontam a inclinação da foto. Sem isso, errei a Sala 15 em 1 m de largura e o portão em 1,5 m de posição; a sobreposição mostrou o erro.

Os tamanhos e arranjos das salas foram refeitos; valem os de "Tamanho das salas", mais abaixo.

**Carteiras:** uma peça única de 340 triângulos, repetida 574 vezes por instância (`EXT_mesh_gpu_instancing`): assento e encosto azuis curvos, prancheta com recorte, pernas em tubo, travessas e cesta de arame. O passo vem das fileiras da esfera 50; a posição de cada carteira não é lida uma a uma. O script testa colisão entre carteiras e com a mesa do professor e aborta se houver alguma: resultado 0.

**Janelas:**

| Janela | Modelo | Evidência |
|---|---|---|
| Salas | Furo real na parede, marco branco, 4 folhas, peitoril, vidro; a vista de fora é foto | Elevações retificadas das esferas 11, 50 e 51: de 1,05-1,10 a 2,10-2,13 m |
| Veneziana da parede sul | 4 painéis com lâminas em relevo | Esfera 15 |
| Vidro da parede sul | Marco branco, 3 folhas, travessa | Esfera 15 |
| Basculante junto ao portão | 3 folhas abertas, presas no alto | Esfera 15: de 1,84 a 2,43 m |
| Bloco norte | Marco azul, 4 folhas, travessa | Esferas 13 e 10; a divisão em 4 foi vista, não medida |

**Portão (esfera 15):** em u = −13,0, 3,0 m de largura, 26 vãos contados, travessa a 1,25 m, topo a 2,6 m. A esfera 17, do lado de fora, dá lintel a 2,67 m. Independentes, as duas concordam.

**Rampa acima do portão:** é a transição que o usuário apontou e que eu tinha tampado com uma parede em u = −7,15. Vai de u = −7,42 a −13,0, com 1,86 m de largura, e desce 44 cm (8%): a borda do mezanino está a 3,20 m e o fim, a 2,76 m. As faixas pretas a cada 0,45 m vêm da esfera 49. Ao lado dela há um vão até o telhado, fechado sobre o portão por uma grade azul de 2,76 a 3,58 m; esferas 15 e 17 concordam. Ainda não foram modelados: a escada que a esfera 49 mostra nesse vão e a continuação da passagem para oeste (esferas 49 e 53).

**Banheiros do térreo:**

| Banheiro | Porta (u) | Evidência | Situação |
|---|---|---|---|
| Feminino, perto da capela e da escada | 9,96 a 10,74 | Pictograma vermelho nas esferas 14 e 16; texto "banheiro feminino" lido pelo usuário | Medida a posição; o texto vem do usuário |
| Masculino, perto do portão | −3,3 a −2,1 | Pictograma e placa na esfera 15 | Medida |
| Feminino, perto do portão | −6,63 a −5,65 | Placa azul na esfera 15, sem pictograma legível; por exclusão | Inferida |

A posição das portas vem das fotos. Por dentro nenhum foi fotografado: têm só paredes de azulejo, sem louças, e os limites são suposição. **Erro meu:** chamei de banheiro masculino a porta em u = 4,73 a 5,74, ao lado da capela. O gênero foi dedução minha, e o usuário informou que perto da capela só há o feminino e que a placa diz "banheiro feminino". Na resolução das fotos as letras não são legíveis (a placa tem duas linhas), então não dá para confirmar por imagem em qual das duas portas está essa placa. **Em aberto:** o modelo mantém o banheiro feminino na porta com pictograma vermelho (u = 9,96 a 10,74) e a porta colada à capela sem uso definido. O usuário havia falado em quatro banheiros e admitiu que pode ter errado; há três modelados.

**Sala junto ao portão:** a frente vem das esferas 15 e 17: vidro, banquinho, mesa e um pilar. O interior nunca foi fotografado, e os limites norte e oeste são suposição.

### Entrada, fachada, continuação para oeste e escadas

**Poses da entrada.** As poses anteriores dessas esferas estavam até 7 m erradas. Foram refeitas sem IA e estão em `data/rogacionista/poses_entrada.json`:

- **Rumo:** `lajota.py` acha o rumo exato pelo rejunte. Em relação à pose anterior, o maior ajuste foi de 4,2° (esfera 3).
- **Posição:** a coluna C3 ancora as esferas 8 e 9; a faixa tátil e a faixa preta das catracas encadeiam as outras.
- **Conferência:** `mosaico_entrada.py` monta o piso em planta única, e a faixa tátil sai contínua em u = 7,45 da entrada até o pátio, onde já estava medida em 7,6 m sem usar nada disto.
- **Escala:** o passo da lajota dá cerca de 0,42 m nas esferas 3, 6, 8 e 9. As esferas 1, 2, 7 e 9 dão valores dispersos num dos eixos, então vale como consistência da altura de câmera, não como medida absoluta.

**Fachada.** Eu supus o plano em v = −45,1, na linha do portão, e estava errado. Ela fica em v = −39,85 e é a mesma parede branca da passagem oeste: o canto oeste em u = −15,6 vem da esfera 4, a base da esfera 5, e o extremo calculado para a esfera 0 (az 60,3°) bate com o lido (61°). O topo fica a cerca de 7,8 m. A esfera 5 tinha pose 7 m errada, o que apareceu no mesmo cruzamento.

**Marquise.** A frente fica em v = −50,4, de u = 1,6 a 13,35, 5,3 m à frente do portão, e não há coluna sob ela nas fotos. A largura de 11,75 m vem de três leituras: cantos na esfera 1, sombra no chão e extremos na esfera 0. A esfera 0 tem câmera a cerca de 2,75 m e inclinação de 2,2°, maior que as outras.

**Hall.** Medidos: frente com portões, chanfros, janelas, porta com mural, portaria, pilar, canteiro, 6 catracas contadas, armários, portas de veneziana, recuo de espera e balcão de vidro. Estimados: a abóbada do forro entre os pontos lidos (3,1 m a 2,7 m), os bancos e o número de colunas de armários, lido só em parte.

**Passagem oeste e continuação.** Passagem coberta de u = −15,6 a 2,8, com bancos vermelhos, catraca e o letreiro da marquise. A parede azul em u = −15,3 tem 35 m e foi vista nas duas pontas (esferas 5 e 17), que concordam. A rampa continua até u = −16 e chega a um patamar; a escada externa desce dali. Entre as esferas 17 e 49, o lugar da escada difere cerca de 1,4 m, sem explicação. O corredor superior para o sul é só um trecho, com foto no fundo.

**Escada leste.** São dois lances em U, medidos. O lance de cima, que antes era dedução, aparece na esfera 46 com 1,52 m de largura, centrado em v = −2,54: é a faixa que eu tinha deduzido pela porta de veneziana embaixo. A posição da janela (u = 19,4) vem da conta dos lances, sem leitura independente.

**Porta corrigida.** A porta em u = 13,24 a 14,05 é o banheiro masculino do andar de cima, com placa e pictograma na esfera 46, e não a Sala 14. A Sala 14 fica ao lado, em u = 14,46 a 15,37, com degraus. Isso também mudou o desenho da parede: ela termina em v = −4,1 e a escada ocupa o vão.

**Fora do modelo:** a escada em gaiola (esfera 52), a escada metálica e o bloco ao sul (esfera 22), porque o entorno não existe. O site passou a usar as poses novas de 14 esferas, nos modos Modelo e Andar; no Andar, a malha é a mesma, só muda o lugar.

### Foto aérea e cadastro

`aereas.py` baixa as fotos do GDF (`FOTO_2016`, 10 cm; `2021_50CM`) e as camadas do cadastro para o referencial do prédio, e `aerea_grade.py` desenha a grade em metros. A sobreposição foto e cadastro já era o método do projeto (Parte VI de `QUALIDADE_GERACAO.md`). O serviço `CADASTRO_TERRITORIAL` estava fora do ar; as mesmas camadas vieram de `Publico/IDEDF`, e o resultado está em `data/rogacionista/cadastro_uv.json`. A edificação da Sede tem `ed_geom_apr=0` (geometria não aproximada), 4.308 m², mas ainda diz 1 pavimento.

**Deslocamento.** O modelo e a foto diferem em cerca de (3,4; −0,9) m, porque a origem do modelo saiu da média das posições do Google. Foto = modelo + (3,4; −0,9). **(Superado: esse valor vinha do raster distorcido; hoje telhados (3,4; 0) e chão (3,4; −0,7), ver "Erro meu: foto aérea distorcida" e `docs/ROGACIONISTA_ESTADO.md`.)**

| Conferência | Foto ou cadastro, menos o deslocamento | Modelo, medido por dentro |
|---|---|---|
| Parede azul a oeste | −15,3 | −15,3 |
| Centro da cobertura principal | 4,125 | 4,19 (colunas) |
| Borda da ala leste | 12,1 | 12,1 (esfera 0, no plano v = −36,6) |
| Borda leste da cobertura | 22,4 | Sem conferência: a parede do térreo, medida por dentro da Sala 06, fica em 20,13; a conta anterior de 22,75 somava uma sala de 7,2 m que não existe |
| Frente da marquise | −50,1 | −50,4 |

Isso resolve a ressalva antiga do telhado "3 m a leste e 6 m ao sul": era origem, não erro de medida. As duas fotos, de voos diferentes, dão os mesmos contornos, com menos de 0,5 m entre elas; isso sugere pouca inclinação de prédio nessa região, mas não mede inclinação. O dv de −0,9 tem incerteza de ±0,5 m. A conferência é por leitura da grade, sem ajuste numérico.

**O que veio da foto:** contorno da cobertura principal (25,45 m, com beiral de cerca de 1,45 m além das paredes), telhados externos, parede leste, plano da ala leste e parte alta da fachada. As alturas dos telhados não vêm da foto. O MDT dá terreno plano: de 1.079,67 a 1.080,04 m nos 5 pontos consultados.

**3D:** a foto aérea é plana. O 3D do Google Maps foi tentado de novo e abriu o satélite plano, deslocado da escola, como já registrado no §90.

**Discrepância da ponta leste da fachada:** 10,7 pela esfera 0 contra 9,1 pela foto. Sem explicação.

### Correções desta rodada

**Aletas.** Eram peças centradas no parapeito, altas demais. Na foto são chapas de 7 cm encostadas na face externa, de 0,39 a 1,26 m sobre o piso, e sobem por cima da capa. O parapeito passou a 0,76 m e os corrimãos a 0,97 e 1,15 m, lidos de perto na esfera 47. **Em aberto:** vistos de baixo (esfera 13), aletas e corrimãos aparecem de 0,2 a 0,3 m mais altos que o modelo, nos três lados. Não é inclinação, porque o sinal não muda com a direção. Também não é piso mais alto: a esfera 45, olhando a base de uma coluna, dá 3,1 m entre pisos, e a escada dá de 3,0 a 3,13 m. Fiquei com a leitura de perto.

**Escada principal.** Eu tinha lido a altura dos pilares sem descontar a inclinação, e isso errou as fileiras em cerca de 1 m. Ficam em v = −22,2 e −23,65, debaixo das bandas da escada, e batem nas esferas 12, 13, 15 e 16. O "pilar" intermediário é uma parede transversal de 25 cm, estreita de frente e larga de lado. O intradorso tem um degrau plano de u = 2,42 a 3,12, a 1,72 m, visto igual nas esferas 13 e 15. O portal fica a 2,7 m, não a 2,45 m.

**Patamar.** Termina em u = −1,6, e o vão do pátio continua a oeste dele; antes eu o levava até o corredor oeste.

**Ala norte do andar superior.** O corredor segue da escada até uma grade em v = −38,4. Poses pelas paredes e pela coluna C2, que aparece na esfera 39 exatamente onde a pose calculada a põe; o extintor dá −26,8 e −27,2 em duas fotos. Biblioteca de 10,5 × 7,1 m, com as paredes sul e oeste iguais em duas fotos e a norte em leitura fraca. Há um poço de luz com a coluna C2 dentro e cobertura translúcida, e uma passagem de 1,6 m entre o patamar e o corredor oeste. O trecho em diagonal do parapeito vem de uma só foto. A Sala 22 e as outras salas atrás do corredor não foram modeladas por dentro.

**Fachada.** A parte alta está em balanço em v = −41,2, com a parede do térreo em −39,85. A ala leste fica em v = −36,6, 8,5 m atrás de onde eu a tinha posto.

**Banheiro feminino e Sala 05.** **Erro meu:** escrevi que não dava para ler a placa. Num recorte maior da esfera 16 lê-se "FEMININO" com o pictograma, na porta de u = 9,96 a 10,74, ao lado do corredor amarelo. Isso concorda com o usuário: é a placa próxima à capela. A porta colada à capela segue sem uso identificado. A Sala 05 foi refeita conforme o usuário: lousa perto da porta, com o banheiro ocupando até u = 13,6. O interior não foi fotografado, e o limite é informação do usuário, não medida.

### Bancos, pilares, corredor leste e entorno

**Bancos.** `elevacao.py` retifica um plano vertical em metros, descontada a inclinação, e permite ler a parede inteira de uma vez. Nas paredes leste e oeste, pelas esferas 13 e 12, os bancos são contínuos entre as portas:

| Parede | Trechos (v) |
|---|---|
| Leste | −27,85 a −21,85; −20,5 a −13,85; −11,05 a −3,75 |
| Oeste | −27,0 a −20,9; −19,95 a −13,7; −11,45 a −4,6 |

**Erro meu:** eu tinha lido os trechos no mapa do chão, onde as manchas confundem. Um banco barrava a porta W_20, e dois trechos da parede oeste e parte de um da leste faltavam. Agora o script para com erro se um banco cruzar uma porta. A parede sul não tem banco. Os pedestais das colunas passaram de 1,5 para 1,7 m. As portas, murais e hidrantes já cadastrados bateram com essas elevações, dentro de 0,2 m.

**Pilares do mezanino.** Nas esferas 13 e 15 não há degrau entre pilar e viga. **Erro meu:** o contorno lê a face interna do parapeito, e eu o usava como eixo, o que deixava a viga 11 cm para dentro, com o pilar centrado à frente. Agora o parapeito tem 21 cm de eixo a eixo real (u = −4,25 e 12,65; v = −3,95), e os pilares têm a face externa alinhada a ele, em v = −4,06. A largura de 0,5 m foi lida; a profundidade de 0,5 m é suposta. A base lida na elevação não separa −4,06 de −4,5: a 13 m, 25 cm de planta são 4 pixels.

**Corredor rumo à entrada.** **Erro meu:** a parte que o usuário pedia era esta, e na rodada anterior modelei outra ala, que também existe. Vai de v = −29,6 a −36,6, em u de 12,5 a 15,4, com mureta e vidro a oeste, janela no fim, dois bancos e dois vasos (esfera 44). O fim em −36,6 sai da esfera 44 pelos ângulos e coincide com a foto aérea e com a ala leste na esfera 0, medidas sem ela. Só uma foto o vê por dentro.

**Entorno.** Modelo = foto − (3,4; −0,9) **(superado; ver nota na seção anterior)**. Conferência independente do deslocamento: a guia do canteiro cai em −57,2 pela foto e em −57,1 pela esfera 0; a guia da calçada, em −46,7 pela foto e em −46,95 pela esfera 1.

| Peça | Fonte | Situação |
|---|---|---|
| Via principal, canteiro, via de serviço, calçada | Foto de 2016 e cadastro (camadas 213 e 214) | Medida |
| Tracejado e faixa de pedestres | Foto de 2016; podem ter sido repintados | Medida |
| Vagas paralelas ao norte, a cada 4,17 m | Esfera 0, de u = −1,8 a 19,3; a oeste de −12 é extensão | Medida; em 2016 os carros estavam a cada 6 m |
| Vagas inclinadas ao sul, a cada 2,24 m, 28° | Esferas 0 e 1; a oeste de −12 é extensão | Medida |
| Faixa de embarque amarela | Esfera 1: 6 linhas; a esfera 0 a vê até 0,5 m mais longa | Medida |
| Vagas a leste | 17 carros a cada 2,54 m na foto de 2016; **a pintura não é legível** | Inferida |
| Muros | Cadastro (camada 1); altura de 2,2 m suposta | Estimada |
| Limites de lote | Cadastro (camada 11), em traço laranja que **não existe no chão** | Medida |
| Telhados do salão e do ginásio | Contorno na foto; alturas supostas, sem volume embaixo | Estimada |

Fato do cadastro: o lote registrado da Sede começa em v = −41,8. Os portões, a marquise e a frente do prédio ficam fora dele, sobre 3 a 9 m de área além do limite registrado. Isso é leitura do cadastro, sem conclusão sobre a situação legal.

A camada de estacionamentos (216) não tem nada neste trecho, então as vagas vêm das fotos. A foto colada no chão da frente saiu, junto com carros e sombras.

### Polimento: auditoria e tamanho das salas

**Auditoria (`auditoria.py`).** Renderiza o modelo do ponto de cada foto, com z-buffer, e mede a distância em graus de cada aresta do modelo à aresta mais próxima da foto. Depois ajusta só a pose da câmera, para separar as duas causas de erro: o que melhora movendo a câmera é erro de pose; o que sobra é erro do modelo. Limites: uma aresta da foto pode estar perto por acaso, e móveis e texturas contam junto, então o número compara versões e aponta setores, mas não é erro em centímetros. Resultado por foto em `data/rogacionista/auditoria.json`.

| Esfera | Antes (z-buffer) | Depois |
|---|---|---|
| 13, pátio | 0,34° | 0,25° |
| 39, corredor norte | 1,50° | 1,01° |
| 40, biblioteca | 1,11° | 0,86° |
| 42, biblioteca | 1,38° | 0,86° |
| 50, Sala 15 | 0,86° | 0,52° |
| 9, hall | 1,03° | 0,93° |
| 51, Sala 17 | 0,86° | 0,86° |
| 14, escada leste | 0,86° | 0,86° |
| 17, portão | 1,38° | 1,40° |
| 0, frente | 0,74° | 0,84° |

Mediana das 30 fotos: 0,55°. A esfera 0 piorou um pouco depois que o chão ganhou linhas e texturas, sem causa isolada; o setor da fachada segue entre 0,7° e 1,3°. A esfera 11 fica em 1,26°, puxada pelas carteiras, que nessa foto estão muito perto da câmera.

**Limite do ajuste de pose:** ele não separou bem as duas causas. A mediana é pouco sensível, e a maioria das fotos ficou sem mudar. A esfera 12, em que uma leitura à mão aponta cerca de 30 cm de erro em v, não acusou nada. As esferas 46, 17 e 49 bateram no limite de 0,6 m e merecem nova leitura. Por isso nenhuma pose foi alterada por esse ajuste.

**Inclinação conferida.** `inclinacao2.py` mede a inclinação por um caminho independente, pelos pontos de fuga das linhas horizontais, e concorda com a medida pelas verticais (esfera 13: (0,69; 0,82) contra (0,66; 0,80); as outras dentro de cerca de 0,3°, salvo as esferas 16 e 47, com até 0,4°). A correção fica como está.

**Tamanho das salas.** `mede_sala2.py` faz a planta do chão pela altura de câmera e acha o rodapé; `elevacao.py` retifica cada parede em metros.

| Sala | Tamanho | Área | Foto interna |
|---|---|---|---|
| Sala 06 | 7,74 × 5,70 m | 44 m² | Esfera 11 |
| Sala 15 | 6,43 × 7,04 m | 45 m² | Esfera 50 |
| Sala 17 | 7,13 × 7,46 m | 53 m² | Esfera 51; piso 0,33 m mais alto |
| Biblioteca | 10,90 × 7,51 m | 82 m² | Esferas 40 e 42 |

Três conferências independentes da escala:

- **Faixa de madeira:** na planta ela aparece 1,70 vez mais longe que o rodapé, exatamente o que uma faixa a 0,72 m com câmera a 1,75 m dá, nas três salas.
- **Porta vista dos dois lados:** Sala 06, 0,93 m de dentro e 0,95 m de fora. Sala 15, 1,90 m de dentro e 1,96 m de fora. A escala interna fica cerca de 3% abaixo, no máximo.
- **Linha oeste comum:** Sala 17 em −12,84, biblioteca em −12,91, portão em −13,0, medidos separadamente.

A precisão é de ±0,1 m na leitura do rodapé e ±3% na escala, ou seja, cerca de ±0,25 m na maior dimensão.

**Erros meus nas salas:**

| Erro | Era | É |
|---|---|---|
| Sala fotografada na esfera 11 | Sala 07 | Sala 06: a porta aberta é a dela |
| Tamanho dessa sala | 8,2 × 7,2 m | 7,74 × 5,70 m |
| Sala 17 | 7,44 × 7,6 m, lousa de 3,62 m | 7,13 × 7,46 m, lousa de 4,73 m |
| Ventilador da Sala 17 | Parede errada | Parede da lousa |
| Rumo da esfera 51 | 216,1° | 211,85° |
| Borda inferior das lousas das Salas 06 e 17 | Reta | Em arco: 0,54 a 0,73 m |
| Portas | 2,88 m | 2,80 m |
| Azulejo das salas | 1,05 m | 1,37 m |
| Forro das salas | 2,95 m | 3,1 m; na Sala 17, 2,77 m sobre o piso alto |

**Salas sem foto interna.** São 15, marcadas como inferidas, e o tamanho delas depende do que limita cada uma:

| Grupo | Salas | Largura | Fundo | Certeza do fundo |
|---|---|---|---|---|
| Térreo leste | 07, 08 | 8,14 e 7,73 m, por portas | 5,70 m | Boa: mesma parede externa da Sala 06 |
| Superior oeste | 18, 19 e vizinha | Cerca de 7,9 m, por portas | 5,67 m | Boa: da parede até a linha do portão, igual aos 5,70 m medidos |
| Superior sul | 16, 10 | 7,89 e 3,94 m, entre salas medidas | 7,04 m | Média: igual à Sala 15 |
| Sala 05 | | 6,53 m | 7,0 m | Média; arranjo informado pelo usuário |
| Sala 14 | | 5,15 m | 7,04 m | Fraca: limite leste suposto |
| Superior leste | 11 e vizinhas | Cerca de 8 m, por portas | 6,2 m | **Fraca: entre 4,4 e 6,2 m** (a segunda pele limita o fundo; 6,47 m a atravessava) |
| Térreo oeste | 3 salas | 4,7 a 7,65 m | 7,87 m | **Fraca: é o máximo possível** |

**Portas.** Vistas oblíquas de perto erram muito: um erro de 18 cm no plano da parede vira 80 cm na posição. **Erro meu:** na rodada anterior mudei a porta M_S10 de lugar por uma dessas vistas. Agora todas as portas superiores vêm de vistas de frente a partir do pátio, onde esse efeito quase some, e as esferas 13 e 10, 13 e 15, 12 e 16 concordam entre si.

**Parede leste.** A parede do térreo fica em u = 20,13, e não em 22,4 como eu tinha. A borda de cima, na foto aérea, está em 22,4. O trecho de 2,27 m entre elas não foi fotografado, e a parede de cima é inferida. As janelas das salas olham para uma tela azul com grade. A oeste há a mesma folga, de −13 a −15,3, onde o que chamei de parede azul não mostra janelas na esfera 5 e parece ser essa tela.

**Biblioteca e corredor norte.** As poses das esferas 39, 40 e 42 estavam cerca de 2 m erradas. **Erro meu:** a porta estava no plano do corredor; há um recuo de 1,17 m antes dela. A parede norte da biblioteca, em −41,72, moveu a parte alta da fachada para −41,92.

**Outras correções da auditoria:** painel Rogacionista de 1,81 m (era 1,45 m), viga do recuo de espera a 2,0 m (era parede de 2,4 a 2,9 m), TV do recuo de 1,18 m, aletas nas posições lidas de frente, bebedouro e tapete do térreo.

**Área externa.** Entendi "cimentar" como deixar a área definitiva, não como pavimentar algo novo. A foto colada e os cinzas supostos saíram:

- **Asfalto, calçada e canteiro:** texturas das esferas 0 e 1, com a cor medida. O asfalto era bem mais escuro que o real (0,30 contra 0,56).
- **Vagas:** linhas amareladas, como na esfera 0; eram brancas.
- **Entorno:** foto aérea de 2016 registrada no chão dos lotes vizinhos e do gramado. É foto plana: árvores e galpões não têm volume.
- **Muro leste:** cerca de 4 m pela esfera 0; era 2,2 m.
- **Placas e contêineres:** placas nas posições lidas; contêineres com distância lida de longe.

### Exterior: telhados, fachada e laterais

**Pintura de referência.** O colégio foi repintado depois das fotos internas: o Street View de 06/2026 o mostra vermelho e bege. Por decisão do usuário a repintura é desconsiderada. Vale a pintura de 02/2024 das 60 esferas, e o Street View de 2026 só serve para forma.

**Erro meu: foto aérea distorcida.** Os mapas `aerea_uv_*.png` foram baixados sem pixels quadrados em graus, armadilha que eu mesmo já tinha anotado. Em u a escala saía 3% errada, e esse raster gerou o deslocamento (3,4; −0,9), os telhados e o chão dos lotes vizinhos. `aerea_certa.py` refaz o download, com a extensão devolvida conferida; o resultado coincide com o cadastro e entre os voos de 2016 e 2021. O que foi medido dentro do prédio não dependia disso.

**Deslocamento novo, modelo → foto.**

| Referência | No cadastro | No modelo, por foto interna ou de rua | Deslocamento em v |
|---|---|---|---|
| Fachada, alto | −41,85 | −41,72 a −41,92 | Cerca de 0 |
| Ala leste, alto | −36,55 | −36,6 | Cerca de 0 |
| Guia da calçada, chão | −47,45 | −46,85 | −0,6 |
| Guia do canteiro, chão | −58,35 | −57,2 | −1,15 |

No alto o deslocamento em v é cerca de 0, e no chão cerca de −0,7: isso é o efeito de altura da foto aérea, que não é ortofoto verdadeira. Em u vale 3,4 nos dois: o centro da cobertura dá 3,38 e o portão opaco oeste, lido da esfera 5 em −21,2, cai no limite do lote (−17,7 − 3,4 = −21,1). Telhados usam (3,4; 0); o chão usa (3,4; −0,7). Mapas: `aerea_cad.py`.

**Telhados.** Todos saem da foto corrigida: frente baixa, bloco da frente, faixa com cobertura translúcida, ala leste com faixa azulada, galpão (25,25 m por 30,6 m), flancos com fitas brancas e bloco sul, até v = 9,55. Bordas por gradiente na imagem. As alturas só têm leitura na frente: de 7,2 a 7,55 m pela esfera 0; as outras são estimadas. O galpão ganhou face externa cinza, separada do forro creme.

**Fachada.** Mantive as fotos, sem relevo, e fechei o que faltava: faces leste e oeste do bloco da frente, faixa "Fundamental I e II / Ensino Médio" na cobertura da passagem, oitão azul do galpão com o painel de letras. O painel, lido na esfera 0, não cabe na altura do arco e sobra 1,3 m; o plano dele é suposição. A ponta leste do bloco segue com 1 m de diferença entre a esfera 0 (10,55) e a foto aérea (9,5).

**Lado oeste (catraca).** Vem das esferas 4, 5, 17 e 49:

- **Segunda pele:** o que eu chamava de tela é uma chapa azul de cerca de 7,8 m, com borda inferior a 1,1 m, escoras a cada 2,1 m, tampa branca no canto, tubo de descida e faixa vermelha. A curva foi desenhada. A esfera 5 lê o topo mais alto do que a frente indica, sem explicação.
- **Ala oeste:** é uma ala baixa e estreita do outro lado do corredor, com telhado vermelho em arco, visto de cima na esfera 49 e na foto de 2021. Substitui a parede em −19,5, que era suposta. Face leste entre −17,4 (esfera 17) e −18,75 (esfera 5), adotado −18. Portas e janelas só são legíveis ao sul de v = −17; a parede oeste nunca foi vista.
- **Gaiola, portão e muro:** grade com degraus sob o arco, portão azul fechado, muro branco e 3 vasos. O número de degraus é lido só em parte.

**Lado leste (estacionamento).** **Não há foto de 02/2024 desta face.** Forma e posição: borda do telhado (26,0 no cadastro), janelas da Sala 06 que olham para uma chapa azul com grade, Street View de 2026 só para a forma. Cor azul confirmada pelo usuário. As vagas foram refeitas: 17 carros a cada 2,46 m na foto corrigida; a pintura não é legível. Parede norte da ala leste em branco, vista atrás da cerca.

**Não modelados:** postes e fios, árvores e carros com volume, bloco vizinho a leste (visto na esfera 0), fachada sul, zebrado vermelho atrás da cerca (esfera 0), sala da passagem oeste por dentro.

### Letreiros, rampa oeste e corredor leste

**Letreiros (`data/rogacionista/letreiros.csv`).** Foram recompostos em alta resolução, em vez de ampliar uma foto a 15 m. Posição e tamanho vêm de elevações retificadas (`elevacao.py`), já sem a inclinação; cada texto é esticado até a largura medida.

| Letreiro | Lugar | Tamanho medido | Fonte |
|---|---|---|---|
| NOSSA VOCAÇÃO É EDUCAR | Faixa da marquise, v = −50,42 | u de 1,75 a 13,35, z de 2,90 a 3,65; letras de 0,40 m | Esfera 0 |
| 3301-5737 / 2025-0500; AE8 · MÓDULO B · GUARÁ II; www.rogacionista.com | Placa branca na mesma faixa | u de 1,9 a 3,28 | Esfera 0; **telefones em leitura difícil** |
| FUNDAMENTAL I E II / ENSINO MÉDIO | Cobertura da passagem | Letras de 0,29 m | Esfera 0; a oeste de −10,7 não é legível |
| COLÉGIO ROGACIONISTA / Nossa vocação é educar | Fachada | Entre 5,58 e 6,36 m (6,48 na foto, baixado para o acento caber) | Esfera 0 |
| Marca (cruz, trigo, anel) | Fachada | | **Desenhada** sobre as medidas |
| ROGACIONISTA | Oitão do galpão | z de 8,9 a 10,3 m | Só o R é visto em 2024; a palavra vem do Street View de 2026, usado só para o texto |
| ROGACIONISTA dourado | Corredor norte | 1,84 m | Esfera 9 |
| www.rogacionista.com etc. | Marquise oeste | z de 3,85 a 5,1 m (era 3,0 a 3,86) | Foto da esfera 5, legível, a 3 m |
| SALA 05, 06, 07, 08, 10, 11, 14 a 19, 22 | Sobre as portas | 0,26 × 0,30 m | Padrão da esfera 14; número lido ou deduzido da sequência |

**Limites:** a única família de fonte disponível aqui é DejaVu, então a forma das letras é aproximada; só tamanho, posição e cor são medidos. As portas sem número legível (corredor superior leste e M_W21) ficaram sem placa. Os padrões coloridos da faixa são recortes da foto. As portas com sala perderam a foto na bandeira, que duplicava a placa e trazia papéis colados.

**Fachada e ala leste sem foto:** agora são painéis brancos, faixa vermelha de 0,70 m e friso azul, medidos. A foto plana saiu.

**Fachada oeste:** a ponta fica em u = −13,5, e não −14,6, pela esfera 0 e pela marquise, que a esfera 5 mostra à frente dela. A foto aérea dá −15 para o telhado, 1,5 m além, sem explicação. Isso também esconderia a placa da marquise, e foi assim que o erro apareceu.

**Erro meu:** li o oitão em 11,6 m sem descontar os 2° de inclinação da esfera 0, e registrei que o painel não cabia no arco. Corrigido: topo a 10,5 m, e cabe.

**Rampa oeste.** O usuário informou que o corredor à direita da fachada é uma rampa, que sobe e vira à esquerda para entrar. Isso resolve o que eu tinha registrado como leituras que não fechavam:

| Leitura | Valor | Com a rampa |
|---|---|---|
| Inclinação | 2,52 m em 34,3 m = 7,4% | Próximo dos 8% medidos no trecho seguinte, sobre o portão |
| Topo do arco ao norte | 3,1 m (esfera 5) | Piso 0 + 3,05 m |
| Topo do arco em v = −8 | 5,4 m (esfera 5) | Piso 2,25 + 3,05 m |
| Janelas sob o piso | Sobem de 1,25 a 2,0 m | Acompanham o piso |
| Vista de cima na esfera 49 | Telhado vermelho descendo ao norte | Coerente |

Os degraus que eu tinha posto na gaiola eram **erro meu** e saíram. Entrou a laje que liga a rampa ao patamar. A face leste segue entre −17,4 e −18,75, adotado −18. A escada externa ao sul do patamar é outra peça e continua, porque aparece nas esferas 17 e 49.

**Corredor leste.** O usuário informou que a chapa azul é azul de fato e que a porta perto da escada e da Sala 05 leva a um corredor por onde se sai, com a parte azul e vermelha mais aberta. Nenhuma foto mostra esse interior. Medido: a folga de 1,9 m entre a parede da Sala 06 e a chapa. **Suposto:** o trajeto da porta até a folga, a saída sob a chapa em v = −5,4 a −2,2, a altura de 2,6 m e a chapa sem parede embaixo em toda a extensão. O Street View de 2026 não mostra a abertura, porque a cerca a esconde.

**Calçada.** O usuário achou estranha e azul demais. Medi em vários pontos da esfera 0 ao sol: de (0,53; 0,65; 0,71) a (0,55; 0,73; 0,83), com trechos gastos em (0,56; 0,60; 0,62). A cor que eu usava, (0,45; 0,65; 0,80), vinha de um ponto só, na sombra, e estava azul demais; a textura, tirada em ângulo raso, formava manchas que não existem. Agora é cor lisa (0,58; 0,68; 0,74), sem as marcas de desgaste. As fotos de 02/2024 ainda mostram um azul claro gasto. O chão da passagem oeste também foi acertado por medida, para (0,20; 0,42; 0,62).

**Exterior:** por pedido do usuário, fica como está a partir daqui; o foco volta ao colégio em si.

### Corredor até a quadra, cantina e abertura leste

**Fonte Montserrat.** Baixada do repositório google/fonts com autorização do usuário, em `tools/rogacionista/fontes/`, com a licença OFL; SHA-256 `0f7b311b…cd82f7`. É a usada na faixa principal, na placa, em FUNDAMENTAL / ENSINO MÉDIO, em ROGACIONISTA do oitão e nas placas das salas. COLÉGIO ROGACIONISTA segue com DejaVu Condensed, porque as letras da fachada são estreitas e pesadas; a fonte original não foi identificada. Parecer com a Montserrat é impressão visual.

**Conferência do corredor.** O usuário acreditava que o corredor depois da grade vai para a quadra. Conferido por dois caminhos independentes:

- **Ligações do tour:** 15-17-22-26-28-32-31-30-29. A esfera 17 fica do lado de fora do portão.
- **Fotos:** a esfera 31 mostra a abertura em arco para a quadra, com varanda azul e grade. A esfera 32 enxerga essa abertura pelo fim da alcova.

Confirmado: o corredor vai para a quadra. A quadra não é o único destino dele: segue para o sul, até um portão azul, e dá acesso a salas e ao laboratório (esferas 25, 27, 33 e 34).

**Medidas do corredor.** `planta_rumo.py` dá o rumo e a planta de cada foto.

| Esfera | Borda oeste | Borda leste | Ligação com a anterior |
|---|---|---|---|
| 26 | −19,10 | −14,88 | Fim da faixa vermelha, visto na 22 e na 26 |
| 28 | −19,15 | −14,76 | Mesmo ralo no piso, nas duas fotos |
| 32 | −18,97 | −14,86 | Quadro azul na parede, nas duas fotos |

A largura de 4,30 m se mantém nas três. As posições em v têm cerca de ±1 m. **Erro de origem:** o Google põe a esfera 26 ao sul da 28, invertido; as marcas no piso dão a ordem real, 22-26-28-32.

Auditoria das fotos do corredor, com o piso liso: 22 com 0,84°, 26 com 1,16°, 28 com 1,38°, 32 com 1,23°, 31 com 0,52°. Com textura no piso, davam 1,01°, 1,26° e 0,99° nas esferas 26, 28 e 32: a textura criava arestas que coincidiam por acaso, o que mostra o limite da métrica. Na esfera 26, as arestas do modelo caem sobre vigas, banco, janelas e faixa. A esfera 53 foi de 3,95° para 0,59° quando a posição passou a vir da escada.

**Cantina.** Confirmada no andar de cima: a esfera 53 mostra duas portas de enrolar com balcão, logotipo, cartazes e mesas ao fundo; a função é informação do usuário, sem placa lida. A posição das portas cai sobre a foto. Posição pela escada azul, vista nas esferas 22 e 53: as duas dão base em v = 10,2 e topo em v = 15,75, e a parede leste cai em −14,5, quase sobre a do térreo (−14,85), com ±1 m. **Erro meu:** a primeira posição, por estimativa, punha a escada furando o piso; a conta pela escada corrigiu. Faltam forro em arcos, hall a leste e letreiros da cantina, e a auditoria da esfera 53 ainda reflete isso.

**Pisos lisos, por decisão minha:** o piso azul do corredor e a calçada ficaram com cor medida, sem textura, porque a textura em espelho formava desenhos que não existem. Perdem-se as marcas de desgaste, bem visíveis na foto.

**Ainda não modelados:** salas e laboratório ao longo do corredor por dentro (esferas 25, 27, 33, 34), fim sul e portão azul, pátio coberto (35 a 38), auditório, foyer e salão (19 a 24), andar de cima ao sul (54 a 59), interior da quadra (29, 30). A foto na parede oeste do corredor é plana, então o quadro e o azulejo não têm relevo. Sul de v = 46,4: sem modelo.

**Abertura leste, agora com prova de 02/2024.** Pela janela da escada leste, a esfera 46 vê o estacionamento, de az 78 a 108 e el −25 a 11. Isso exige vão livre em u = 22,6 de v = −4,46 a 0,1 e de z = 1 a 6,6 m. Confirma o que o usuário disse e **corrige** a chapa contínua que eu tinha posto. O acesso foi esclarecido na seção seguinte: é uma saída ao lado da porta do armário.

### Teste de caminhada, saída leste, salas do corredor e laboratório

**Teste de caminhada (`caminhada.py`).** O usuário apontou que caminho, escadas e pisos não estavam ligados. Para medir isso, o modelo é voxelizado (10 cm em planta, 5 cm em altura) e, para cada par de fotos ligado no tour, procura-se um caminho a pé. Regras: degrau até 0,25 m, 1,7 m livres acima do piso, corpo de 0,2 m de raio. Vidro e fotos não contam como obstáculo, e carteiras também não; portas fechadas contam, então só passam as que estão abertas no modelo. Resultado em `data/rogacionista/caminhada.json`.

| Rodada | Ligações testadas | Passam | Falham | Sem pose |
|---|---|---|---|---|
| Antes | 38 | 30 | 8 | 24 |
| Depois | 43 | 43 | 0 | 19 |
| Com a quadra e o pátio coberto | 48 | 48 | 0 | 14 |

O teste só prova que o caminho existe no modelo, não que seja o caminho real, e não cobre as 19 ligações cujas fotos ainda não foram posicionadas.

| Falha encontrada | Causa | Correção |
|---|---|---|
| 11-12, 47-50, 48-51 | **Erro meu:** a parede tem 18 cm de espessura e faltava piso no vão, em todas as portas com sala | Soleira em todos os vãos |
| 48-51 e porta da Sala 14 | Travessa da porta a 2,04 m do mezanino, mas o piso da sala é 0,33 m mais alto | Travessa e folha sobem junto |
| 49-53 e 22-53 | **Erro meu:** o piso da cantina começava em v = 10,6, com uma rampa de 18% suposta | Ver "Rampa até a cantina" |
| 31-32 | Faltava piso na espessura da parede da alcova | Piso de granilite contínuo, desde u = −15,6 |
| 1-3 | Portão fechado, enquanto a esfera 1 o mostra aberto | Folhas giradas, por suposição; a esfera 0 o mostra fechado, de outro instante |
| 0-1 | Limite do próprio teste: a esfera 0 está fora da área e a 2,75 m | Corrigido no teste |

**Saída leste.** O usuário corrigiu: não é corredor, a porta é um armário e a saída fica ao lado. A esfera 14 confirma: ao lado da porta azul há um vão de v = −4,17 a −3,41 (0,76 m), com piso vermelho, barra azul até 1,15 m e lintel a 2,95 m. **Erro meu:** eu tinha tratado a porta como acesso e inventado um corredor ao longo da parede. Saiu. A porta foi corrigida para v = −2,82 a −2,04, e a parede do vestíbulo para u = 15,5 (era 15,7). Da esfera 14 só se vê o começo do vão: a continuação reta até a chapa azul é suposição. A folga de 1,9 m atrás da parede fica inacessível no modelo.

**Rampa até a cantina.** Sai do patamar em v = −2,38 e chega a v = 4,9, com 1,26 m de largura (base dos guarda-corpos, na esfera 49). Na esfera 53 o piso é plano até v = 4,9. Sobe 0,82 m em 7,3 m (11%): é a conta entre os dois pisos, sem leitura direta da inclinação, e fica acima dos 8% da rampa vizinha. O guarda-corpo leste vai de v = 5,35 a 15,55; a coluna azul, para v = 13,9. A escada azul chega ao hall em v = 15,75, com vão de pé-direito duplo a leste. O hall continua para o leste até a esfera 52, ainda sem pose.

**Fim do corredor.** **Erro meu:** eu tinha 46,4 m, por uma leitura só; depois 51,5 m. A largura do portão (3,3 m na esfera 38) dá distâncias de 21, 19 e 22 m nas esferas 28, 32 e 26, ou v = 49 a 52. Adotei 53, com ±1,5 m, porque a porta do pátio coberto, vista da esfera 37, tem de caber nele, e o pátio começa em v = 50 (ver seção seguinte). Fica acima das três leituras, e isso continua em aberto.

**Salas com foto.** Paredes por rodapé preto; portas conferidas dos dois lados, de dentro e do corredor.

| Sala | Tamanho | Área | Porta (v) | Esfera |
|---|---|---|---|---|
| Laranja | 6,54 × 6,86 m | 45 m² | 18,0 a 18,9 | 25 |
| Rosa | 6,57 × 6,29 m | 41 m² | 27,63 a 28,83 | 27 |
| Laboratório | 7,26 × 6,7 m (**corrigido** depois; antes 7,08 × 8,54 m) | 48,6 m² | 43,3, com 0,71 m | 31, 33, 34 e 37 |

As paredes levam a própria foto, então móveis, TV e estantes estão achatados nelas; no laboratório as 3 bancadas têm volume. Os forros em arco foram simplificados para plano. Nas salas, as janelas do corredor são peças reais.

**Laboratório.** O rumo do Google para a esfera 34 estava errado em 88° (353° contra 265°), medido pelas bancadas e pelo rejunte; a esfera 33, de 169° para 167°. As bancadas foram medidas, e a parede norte vem da porta. **Erro meu:** a primeira leitura da parede sul, em v = 47, usava uma bancada; o janelão visto dos dois lados (esferas 34 e 37), com altura plausível de 1 m, e o pátio coberto dão v = 50. **As paredes oeste e leste são estimadas, com ±0,5 m**, porque estantes e bancadas escondem o rodapé. A sobreposição na esfera 34 mostra bancadas, quadro e porta no lugar.

**Mais salas perto da quadra.** O usuário lembrava de um corredor com salas antes da quadra, levando ao laboratório. A esfera 31 mostra esse corredor, com 1,25 m de largura, e uma porta escura a oeste, em v = 36,6 a 37,4. A sala dessa porta é inferida e de uso desconhecido (o usuário também não sabe o que é): nunca fotografada por dentro, com janelas gradeadas no corredor principal (esfera 38). Entre o corredor e o laboratório sobra uma faixa sem foto, de u = −14,7 a −12,6, em que as janelas de v = 40,8 a 45,2 dão para algo desconhecido. A passagem para o pátio coberto (v = 47,1 a 48,8) tem só o começo.

**Alcova:** **erro meu:** as 3 mesas estavam no meio, na frente da câmera da esfera 31, e o bebedouro no lado errado. Agora: paredes em 30,6 e 36,2, mesas junto à parede sul, bebedouro na norte.

**Auditoria:** esfera 53 com 0,52°, 34 com 0,69°, 14 com 0,74°, 27 com 0,84°, 49 com 0,69°, 38 com 1,01°, 25 com 1,03°, 33 com 1,65°. **Piorou** nas esferas 26 (1,55°, era 1,16°) e 28 (1,70°, era 1,38°), depois que a foto colada na parede leste deu lugar a peças. Na sobreposição, as portas estão até 0,3 m fora na esfera 26, e o forro ondulado não modelado gera arestas falsas. Não separei as duas causas.

### Quadra por dentro e pátio coberto

**Escala da quadra.** `planta_rumo.py` retifica o piso das esferas 29 e 30, com câmera a 3,2 m. O resultado é um teste de escala independente:

| Medida | Esfera 29 | Esfera 30 | Referência |
|---|---|---|---|
| Retângulo laranja | 18,3 × 8,94 m | 18,3 × 8,84 m | Quadra de vôlei: 18 × 9 m |
| Círculo central, diâmetro | 6,1 m | 6,0 m | Futsal: 6 m |
| Quadra pintada | 27 × 20,7 m | 27,3 × 20,6 m | |
| Piso até as paredes | | 28,9 × 23,6 m | |

Isso também confirma a altura de câmera de 3,2 m, que antes vinha de trave e aro. **Corrige** a anotação antiga de quadra de 31 × 18 m.

**Posição.** O centro (u = 9,2; v = 36,5) vem do centro das 5 claraboias na foto aérea corrigida. Três conferências, sem uso nessa conta: a parede oeste cai em u = −5,07, junto ao laboratório (−5,48); a norte, em 19,9, junto à borda do telhado (19,5); a sul, em 48,1, a 2 m da borda do telhado (50), onde começa o pátio coberto. Uma ressalva: as claraboias estão no telhado, e a foto aérea desloca o alto, embora em u o deslocamento esteja fixado e em v tenha sido cerca de 0 nos telhados.

**Modelo:** o piso é a própria foto retificada, com linhas e cores reais; traves e postes ficam borrados nele. As paredes também são fotos, sobre as bases medidas, e por isso aparecem fantasmas de tabelas e grade. Com volume: arquibancada de 6 degraus e 3 escadas, 6 traves, 6 tabelas, grade e varanda, treliças e telhado.

**Estimado:** o desenho e a altura das treliças (10,4 m no meio), com os pilares medidos a cada 5,05 m. O arco do modelo fica 1 m acima do topo da parede nas bordas, e um fechamento branco cobre a diferença, que a foto não mostra. As traves de 3 × 2 m e o aro a 3,05 m são medidas oficiais supostas. Faltam tela, redes completas, ventiladores e lâmpadas. A faixa de 2,6 m a leste da quadra, sob o telhado, não tem foto.

**Pátio coberto.** Três fotos, encadeadas por norte, sul e fim dos tatames.

| Medida | Esfera 37 | Esfera 36 | Esfera 35 |
|---|---|---|---|
| Parede norte (v) | 50,0 | 50,0 | 50,0 (a foto aérea dá 50) |
| Parede sul (v) | 54,66 | 54,38 | 54,47 |

Largura de 4,35 m (±0,15 m) e 36,1 m de comprimento até o fim visto, em u = 21,4. A foto aérea continua até u = 26, sem foto. O teto cai da parede norte (3,95 m) para a sul (3,2 m). Parede sul de 2,72 m, com grade acima. Tatames: xadrez azul e preto (13 × 4 peças, contadas em parte) e bloco amarelo de 4,8 × 3,76 m, com limites iguais nas duas fotos, a 4 cm. Paredes com a própria foto, então janelão, ventiladores e armários estão achatados nelas. Mesas (6), divisória e colchões têm posição aproximada.

**Caminhada e auditoria:** as ligações passam de 43 para 48, sem falha; 14 seguem sem pose. Auditoria: 36 com 0,34°, 31 com 0,34°, 35 e 37 com 0,49°, 29 e 30 com 0,52°, 34 com 0,69°. Boa parte das paredes dessas fotos é a própria foto, então a nota fica favorecida: **comparam-se poucas peças independentes**. O teste válido aqui é o da tabela de escala, não essas notas.

### Quadra modelada: paredes, cobogó, grades, arquibancada e treliças

> **Valores substituídos:** os números desta seção e da seguinte usam a base antiga das esferas 29 e 30. Os que valem estão em "Quadra: escala corrigida, piso desenhado e portão de duas folhas".

O pedido desta rodada era trocar o que ainda era papelão na quadra, com escala e detalhe corretos. As quatro paredes-foto saíram. Da quadra, só o piso continua sendo fotografia, e só dentro das linhas externas.

**Método novo: varredura de plano.** `varre_plano.py` retifica as esferas 29 e 30 no mesmo plano vertical e procura a posição em que as duas fotos concordam. É medida em estéreo, com 13,9 m de base, e não depende de achar o rodapé no piso. Foi ela que derrubou as medidas anteriores:

| Peça | Antes | Agora | Evidência |
|---|---|---|---|
| Parede leste, face dos pilares | 23,83 | **25,3** | correlação 0,70 em 25,3; eu tinha lido a grade como parede |
| Grade alta leste | não existia | **23,95** | correlação 0,69; 1,35 m antes dos pilares |
| Grade alta oeste | −6,6 | **−5,55** | correlação 0,71 |
| Parede norte | 19,9 | **18,12 a 18,32** | arestas e cobogó entre 18,2 e 18,4; degraus terminam em 18,12 |
| Parede sul | 48,1 | **48,25 a 48,45** | de 48,3 a 48,6 na varredura |
| Parede oeste, parte alta | −8,2 | −8,2 no modelo | a varredura dá −8,3; fica em −8,2 para não invadir as salas, medidas por dentro em −8,3 |
| Topo do telhado | arco, 11,4 m | **duas águas, 10,52 m** | planos das treliças nas duas fotos |
| Aro | 3,05 (suposto) | **2,85 m** | leitura em 3 tabelas |
| Porta do laboratório | v = 41,46 | **v = 43,2** | na esfera 31, pé a −10° e topo a +2,1°: de 9,5 a 9,9 m |

**Três conferências independentes confirmam a planta.** As grades são simétricas em torno de u = 9,25, o centro da quadra já medido no piso (9,2). Os montantes dão centro em v = 36,5, o mesmo do piso. A cumeeira, em v = 33,25, cai no meio das paredes (33,3). As 10 luminárias trianguladas caem sobre os eixos dos pilares, com até 0,14 m de diferença, sem que isso tenha entrado na conta.

**Plano geral.** Módulo de pilares de 5,07 m, em u = −5, 0,05, 5,1, 10,17, 15,24, 20,3 e 25,35. O ginásio mede 33,7 m de leste a oeste (de −8,2 a 25,5) e 30,3 m de norte a sul (de 18,12 a 48,45).

**Paredes.**

| Parede | Composição medida |
|---|---|
| Sul | Barra azul até 2,86 m; junta a 5,67 m; topo a 8,05 m; 7 pilares de 0,33 m; porta em u 24,05 a 24,7; persiana azul estreita em u −5,25 a −4,8 |
| Norte | Azul-clara até 5,38 m; viga até 5,71 m; cobogó de 5,79 a 7,69 m; 7 painéis |
| Leste | Barra azul até 2,86 m; creme até 5,62 m; cobogó até 7,62 m; pilares em v 23,67, 30,8, 36, 42,8 e 48,3; porta azul de correr em v 43,6 a 45,86, com trilho; hidrante e extintor em v ≈ 29,8; 3 tubos brancos, uso desconhecido; faixa em diagonal que acompanha a arquibancada |
| Oeste | 5 persianas de 3,95 a 5,14 m; 2 basculantes de 1,81 a 2,38 m; hidrante; trilho azul em v 30,43 a 43,1; triângulo azul-claro até v ≈ 30,5; 3 trechos de balaústres em arco |
| Topo | Faixa alaranjada de 8,05 a 8,47 m, com nervuras a cada 1 m (norte e sul); empena leste em chapa alaranjada; empena oeste creme |

**Cobogó.** Autocorrelação em 9 painéis de 2 fotos dá módulo de 0,21 × 0,20 m, refinado para 0,2065 × 0,2035 m. O desenho do bloco é a média de 5 m de painel dobrada nesse módulo (`bloco_cobogo.py`), gravada como transparência em `data/rogacionista/cobogo_bloco.png`: só a forma, sem imagem da foto. Cada painel tem dois planos, para dar espessura, e a cor do bloco é lida naquele painel. **Não se sabe o que há atrás:** um fundo claro imita o céu da foto. As cores variam de painel para painel, de laranja a branco e lilás, e não sei se isso é o bloco, o sol ou o que está atrás.

**Balaústres.** Vão de 0,13 m, módulo de 0,231 m, de 5,98 a 6,62 m, com capeamento até 6,84 m. O arco virou chanfro.

**Grades.** Montantes em v = 29,5, 32,2, 34,35, 38,68, 40,85 e 43,62, lidos nas duas fotos com até 0,15 m de diferença. Travessas a 1,04 e 3,95 m, cabos a 1,76, 2,42 e 3,14 m, tela entre 1,04 e 3,95 m. Grade baixa a oeste de v = 25,64 a 43,62, e a leste com vão de 34,35 a 38,68 atrás da trave. A varanda chega à quadra pela passagem de 1,2 m ao norte da grade baixa.

**Arquibancada.** O ajuste de 10 arestas tem resíduo de 1,5 cm: espelho de 0,451 m, piso de 0,814 m, topo a 2,71 m, encontrando a parede em v = 18,12. Isso **corrige** os degraus de 0,75 m. O banco baixo da frente tem 0,445 m de altura e dois vãos, em u −2,45 a −0,12 e 18,24 a 20,6, sob as duas grades pretas. As grades pretas foram trianguladas: v ≈ 21,6, de 1,05 a 2,16 m, com base no piso de 0,90 m. Escadas contra os volumes e no meio, com meio degrau; a alternância amarela foi contada em parte.

**Traves e tabelas.** Traves com 3,2 m externos e 2 m de altura, pés lidos nas plantas. As tabelas não ficam nas paredes: a largura aparente nas duas fotos dá 1,85 m e as coloca em v = 27,1 (poste com proteção azul em v = 25 e braço), v = 46,4 (mão-francesa até o pilar) e u = −3,45 e 21,85 (braços até a grade, tirantes até a treliça, ligação estimada).

**Treliças.** Banzo de baixo reto a 8,15 m; banzo de cima de 10,4 m na cumeeira a 8,51 m na parede, caimento de 12,45%. Montantes a cada 1,95 m, emenda em ±7,8 m, painéis de 0,95 m nas pontas. As diagonais foram lidas na treliça u = 10,25, ao sul, e espelhadas ao norte. Uma correção de leitura: **não encontrei treliça transversal**; o que parecia isso são terças e treliças vistas de lado. Terças a cada 1,95 m. Sete treliças, uma em cada eixo.

**Telhas translúcidas.** 13 faixas de 0,85 m, lidas em `forro_ginasio.py`. Estão em posições diferentes das 5 da foto aérea de 2016; vale a foto de 02/2024.

**Luminárias.** `luminarias_ginasio.py` e a planta do telhado dão 10 pares com altura de 7,88 a 8,05 m, em quincunce. Três posições, (0,05; 23), (0,05; 33,2) e (20,4; 33,2), vêm de uma só foto e completam a grade.

**Laboratório corrigido.** Medir a porta pela esfera 31 mudou a parede norte de 41,46 para 43,2. O laboratório passa a ter 6,84 × 6,8 m (46,5 m²), contra 60 m² antes. As esferas 33 e 34 andaram 1,74 m para o sul, junto com as bancadas e o corredor. A parede leste foi para −5,72, encostando na face vista da quadra. **Erro meu:** a parede norte vinha só da porta vista de perto, sem conferir a distância por outra foto.

**Escala das portas:** nos planos novos, as duas portas azuis dos volumes dão 2,2 m de altura e cerca de 0,7 m de largura.

**Piso.** A foto só vale dentro das linhas (u −4,4 a 22,5; v 26,1 a 46,85), porque os borrões de traves e postes saem da câmera para fora e caem todos nas faixas externas. Elas têm cor medida por lado. No centro, a foto mantém o cabo da rede e uma mancha escrita em u 6,8 a 10,8, v 30 a 31, **ilegível**.

**O que ainda não é medida:**

- **Redes altas:** a tela de cerca de 10 cm aparece em vista oblíqua nas duas fotos, e há um cabo no piso em u ≈ 8,7. A rede ao longo da arquibancada é deduzida. Extensão e altura não foram medidas.
- **Pórtico azul na varanda:** **errado, corrigido na seção seguinte:** é o portão, no plano da grade.
- **Volume noroeste:** sem foto de dentro. O usuário informou depois que a porta é de armário e a janela, de sala de cima.
- **Volume sudoeste:** o usuário informou depois que a porta é de armário e a janela, de sala de cima; o que sobra está na seção seguinte.
- **Borda norte do telhado:** a foto aérea dá v ≈ 19, e paredes e treliça dão de 18,1 a 18,3. Mantive as paredes.
- **Câmera a 3,2 m:** o aro a 2,85 m e as tabelas baixas seriam oficiais com câmera 0,2 m mais alta, mas isso esticaria a quadra de vôlei para 19,4 m. Mantive 3,2 m.

**Caminhada e auditoria:** 48 ligações passam, nenhuma falha, 14 sem pose. A auditoria da quadra agora compara peças independentes acima do piso, porque as paredes não são mais a própria foto. O piso segue sendo foto, e isso ainda favorece a nota.

| Esfera | Rodada anterior (paredes-foto) | Agora |
|---|---|---|
| 29 | 0,52° | 0,34° |
| 30 | 0,52° | 0,42° |
| 31 | 0,34° | 0,34° |
| 34 | 0,69° | 0,67° |
| 33 | sem nota | 1,33° |

A esfera 33 tem nota alta porque quase não há arestas nas paredes lisas; a sobreposição mostra paredes, piso e laterais da porta no lugar, com uma diferença: o topo da porta do laboratório fica mais baixo na foto (cerca de 2 m) do que no modelo (2,1 m). Nas 30 esferas do pátio e da entrada, a mediana quase não mudou (0,59° para 0,60°), sem regressão causada por esta rodada. A sobreposição das esferas 29 e 30 mostrou cobogó, pilares, grades, porta de correr, traves e degraus no lugar, e a tabela leste com poucos centímetros de diferença.


### Quadra: informações do usuário, esfera 31 refeita e erro por peça

**O que o usuário informou.** As portas azuis pequenas são armários. As janelas gradeadas são de salas do andar de cima. Ele acredita que há divisão entre as quadras. A estrutura grossa é um portão. Isso entrou no modelo como informação dele, sem foto que prove o uso. Tratei como armários as 3 portas de cerca de 0,7 m: as duas dos volumes e a do canto sudeste. A porta de correr da parede leste, com 2,26 m e trilho, continua como porta; **não sei se ele a incluía**.

**A esfera 31 estava 1 m fora do lugar.** A pose antiga era (−9,9; 33,5; rumo 85). O portão não fechava: nas esferas 29 e 30 os batentes ficavam em v = 34,35 e 38,68, e a esfera 31 os lia em outro lugar, o que me fez modelar um pórtico fantasma em u = −6,8. Ajustei a pose pelos 5 montantes da grade oeste, medidos nas esferas 29 e 30, mais o pé de um deles: **(−8,91; 33,14; rumo 83,49), com resíduo de até 0,14° nos montantes e 0,61° no pé**. Três conferências que não entraram na conta:

| Conferência | Resultado |
|---|---|
| Mancha vermelha do piso, vista das esferas 31 e 32 | a menos de 0,3 m; antes, cerca de 1 m |
| Parede norte da alcova, esferas 31 e 32 | as duas leem v = 31,0 |
| Auditoria da esfera 31, sem ajuste de pose | 0,34°, igual à melhor nota de antes, e agora com as paredes modeladas |

**Portão.** Fica no plano da grade oeste: batentes em v = 34,35 e 38,68, com cerca de 0,3 m de fundo, e travessa de 2,51 a 2,67 m. O montante do meio, em v = 36,52, estava escondido pela tabela nas esferas 29 e 30; também existe na grade leste. Nas fotos o portão está fechado; **como ele abre não se vê**.

**Parede oeste com duas faces.** A parte alta está em u = −8,3 (varredura pelas persianas, correlação 0,81, muito nítida). A parte baixa está em u = −7,75 até 3,18 m. Essa segunda leitura vem da planta da esfera 31 e de uma varredura fraca pelos basculantes (0,15). O degrau fica quase na altura da câmera das esferas 29 e 30, 3,2 m, e por isso nenhuma das duas o mostra. A altura coincide com o piso de cima, e as persianas ficam 0,78 m acima dele, o que combina com a informação de que há salas em cima.

**Alcova e corredor do laboratório.** Foram lidos com a pose errada da esfera 31 e mudaram:

| Peça | Antes | Agora |
|---|---|---|
| Alcova, de norte a sul | 30,6 a 36,2 | **31,0 a 35,7** |
| Vão para a varanda | u = −9 | **soleira em u = −8,22 a −7,75**, com o trilho no piso |
| Altura do vão | 2,9 m | **2,35 m**, com viga azul até 2,46 m |
| Corredor do laboratório, u | −10,42 a −9,17 | **−9,6 a −8,37** |
| Porta do laboratório, u | −9,94 a −9,21 | **−9,12 a −8,41** |
| Esfera 33, u | −9,76 | **−8,94** |
| Mesas da alcova, centro em u | −11,4, −12,85, −14,3 | **−10,45, −12,45, −14,1** |

**Grades, com mais detalhe.** Barras a cada 0,102 m, não 0,14. Trilhos a 0,02, 0,30, 0,83 e 1,07 m. Arabesco entre 0,30 e 0,83 m, com desenho aproximado; a leste a foto não define o arabesco, e ele não foi posto. Tela com losango de cerca de 0,10 × 0,11 m por autocorrelação.

**Persianas e basculantes.** 4 folhas com aletas, em vez de bloco com barras; as aletas a cada 0,06 m vêm de uma janela só. Basculantes com 12 vãos. Balaústres com arco de meio círculo.

**Divisão entre as quadras.** Varredura de linhas finas com pico largo em u de 9,0 a 9,8, no centro da quadra. Modelada em u = 9,25, de v = 23 a 47, até o banzo. O cabo no piso em u ≈ 8,7 continua na foto. A extensão ao norte e a altura são estimadas. A rede na frente da arquibancada, em v ≈ 23, segue **inferida**: a tela aparece de frente nas duas fotos, mas o pico é fraco (0,45 contra 0,40) e o usuário não a mencionou.

**Novos objetos.** Extintor e placa na parede norte (u = 7,34; identificado em ampliação a 300 px/m; a placa está ilegível) e 4 caixinhas brancas junto aos pilares da parede sul, de uso desconhecido.

**Erro por peça: `confere_quadra.py`.** Até aqui não havia número de erro por peça. A ferramenta projeta arestas conhecidas em cada esfera, procura a aresta mais forte da foto a até ±1,2° e converte o desvio em metros. Resultado em `data/rogacionista/confere_quadra.csv`:

| Grupo | Leituras | Mediana | Máximo | Média com sinal |
|---|---|---|---|---|
| pilar S | 20 | 9,6 cm | 39,5 cm | −7,1 cm |
| pilar N | 20 | 19,1 cm | 40,0 cm | −0,5 cm |
| pilar L | 9 | 11,4 cm | 30,2 cm | −3,5 cm |
| trave | 24 | 3,8 cm | 41,8 cm | −2,3 cm |
| tabela | 24 | 3,0 cm | 8,0 cm | −0,3 cm |
| porta | 8 | 8,9 cm | 50,6 cm | −10,5 cm |
| persiana O | 20 | 5,6 cm | 37,3 cm | +7,7 cm |
| grade O | 14 | 4,0 cm | 10,3 cm | +4,0 cm |
| grade L | 14 | 5,3 cm | 9,2 cm | +3,6 cm |
| barra S | 4 | 1,8 cm | 3,4 cm | −1,5 cm |
| topo S | 4 | 1,9 cm | 4,0 cm | −1,3 cm |
| barra L | 2 | 6,3 cm | 9,2 cm | +2,8 cm |
| cobogó N base | 4 | 11,3 cm | 11,8 cm | −4,8 cm |
| cobogó N topo | 4 | 5,0 cm | 33,0 cm | +5,5 cm |
| cobogó L base | 4 | 2,8 cm | 9,1 cm | +2,2 cm |
| cobogó L topo | 4 | 4,0 cm | 12,4 cm | +2,5 cm |
| persiana topo | 4 | 7,5 cm | 12,5 cm | +7,6 cm |
| persiana base | 2 | 4,7 cm | 7,0 cm | +2,4 cm |
| trilho O | 2 | 3,7 cm | 4,8 cm | −1,1 cm |
| faixa topo | 2 | 8,2 cm | 14,5 cm | +8,2 cm |
| grade topo L | 4 | 5,4 cm | 11,7 cm | +2,0 cm |
| grade topo O | 2 | 5,1 cm | 9,3 cm | +4,2 cm |
| banzo baixo | 3 | 7,7 cm | 13,3 cm | +4,7 cm |
| **Total** | 198 de 202 | **5,1 cm** | p90 24,4 cm | |

**Como ler esses números.** A conferência serve para achar erro, não prova independente em tudo:

- **Ajustados por ela:** a parede leste (cobogó para 5,77 a 7,7 m), o banzo (8,2 m), traves e tabelas. Nessas peças a nota final está favorecida.
- **Desvios acima de 25 cm:** suspeito de aresta falsa (trave, grade ou tela na frente da peça, ou vista muito oblíqua), mas **não conferi um a um**. Não removi nenhum do cálculo, e é por isso que o p90 fica em 24 cm.
- **Pilares da parede norte:** o contraste é baixo (branco contra azul-claro, com tela na frente), e essa é a medida menos confiável da tabela.

**Caminhada e auditoria.** 48 ligações passam, nenhuma falha, 14 sem pose. Auditoria: esferas 29 e 31 com 0,34°, 30 com 0,42°, 34 com 0,69°, sem ajuste de pose. As esferas 32 (1,18°) e 38 (1,16°) pedem ajuste de até 0,54 m e 2° e **não foram refeitas**. A rodada completa das 30 esferas do pátio e da entrada é anterior a esta passada, que não mexeu nessas áreas.

**Laboratório: a planta não fecha.** A cadeia esfera 31 → corredor → porta → esfera 34 pede que a esfera 34 ande cerca de 0,8 m para leste. Com isso, a bancada leste chegaria a u ≈ −5,1 e o quadro branco, a cerca de −4,1, além da grade (−5,55) e da face do volume (−5,5). O quadro é plano, confirmado pela altura aparente nas duas pontas, e a altura da porta confirma a distância de cerca de 3,6 m. **Deixei a esfera 34, as bancadas e as paredes como estavam e só movi a porta**, de modo que por dentro a foto mostra a porta cerca de 0,8 m a oeste do vão real. Precisa de uma rodada própria. As janelas gradeadas vistas da quadra não contam mais como conflito, pois são de cima. As janelas vistas de dentro do laboratório, a cerca de 1,2 a 2 m, continuam sem correspondente na parede vista da quadra.

### Quadra: escala corrigida, piso desenhado e portão de duas folhas

**A escala da quadra estava 2,7% longa. Isso muda os números das duas seções anteriores: valem os desta.**

**Como apareceu.** Ao preparar o desenho do piso, voltei à diferença de até 0,3 m entre as plantas das esferas 29 e 30, que estava em aberto. Testei hipóteses contra o campo de deslocamento entre as duas plantas (`ajusta_piso.py`):

| Hipótese | Resíduo entre as plantas |
|---|---|
| Sem mudança | 21,3 cm |
| Câmera de altura diferente (±0,1 a ±0,2 m) | 47 a 78 cm: descartada |
| Otimização livre das inclinações, sem mover as esferas | 17,4 cm |
| Inclinações opostas de 0,2° **e** base 0,38 m menor | **5,9 cm** |

A distância entre as duas esferas passa de 13,94 para 13,56 m, e as esferas 29 e 30 ficam em u = 15,98 e 2,42. Quatro conferências que não entraram no ajuste:

| Conferência | Antes | Agora |
|---|---|---|
| Retângulo laranja, com o vôlei oficial de 18 × 9 m | 18,3 × 8,9 m | **17,96 × 8,86 m**, pelo gradiente da cor em 2 pontos de cada lado |
| Parede sul: varredura contra contato com o piso | 48,4 contra 48,05 | **48,05 nos dois** |
| Borda norte do telhado na foto aérea (v ≈ 19) | parede a 18,3 | **pilar a 18,85** |
| Beirais até a borda do telhado na foto aérea | sul 1,55 m, leste 1,1 m | **sul 1,75 m, leste 1,55 m**, mais próximos entre si |

A nova base também melhorou a esfera 31: a mancha vermelha do piso fica a cerca de 0,1 m entre as esferas 31 e 32, medida em planta a 120 px/m, contra cerca de 0,3 m antes.

**Medidas que valem agora** (u leste, v sul, em metros):

| Peça | Valor |
|---|---|
| Pilares, eixos em u | −4,62, 0,27, 5,21, 10,15, 15,09, 20,03, 24,97 (módulo de 4,94) |
| Parede norte, face / pilar | 18,7 / 18,85 |
| Parede sul, face / pilar | 48,25 / 48,05 |
| Parede leste, face / pilar | 25,05 / 24,85; pilares em v = 24, 30,95, 36, 42,65, 48,05 |
| Parede oeste | alta −7,8; baixa −7,4 até 3,18 m |
| Grades altas | u = −5,2 e 23,5; montantes em 29,6, 32,28, 34,35, 36,5, 38,68, 40,72, 43,33 |
| Ginásio por dentro | 32,85 × 29,55 m |
| Cobogó | de 5,65 a 7,58 m ao norte e de 5,67 a 7,57 m a leste, agora concordando |
| Treliça | cumeeira em v = 33,29 e 10,3 m; banzo de baixo a 8,1 m; montantes a cada 1,92 m |
| Luminárias | 13, a cerca de 7,8 m, em grade de 4,9 m sobre os eixos dos pilares |
| Esfera 31 | (−8,5; 33,17; rumo 83,74), resíduo de até 0,33° em 5 montantes |
| Corredor do laboratório | u = −9,25 a −8,02; porta em −8,77 a −8,06; esfera 33 em u = −8,59 |
| Laboratório | 7,26 × 6,7 m (48,6 m²); parede leste em −5,3 |

**Limite:** a escala em u agora tem como base o vôlei oficial. O ajuste de 0,2° e 0,38 m vem de uma varredura em poucos valores, então pode restar erro da ordem de 5 cm em cada esfera. O eixo v não mudou de forma comparável: não encontrei inclinação comum às duas esferas, porque a altura lida no travessão fica igual nas 6 traves e nas 2 fotos, de 2,01 a 2,09 m.

**Piso da quadra: agora é desenho.** `piso_quadra.py` descreve cada linha por geometria aproximada, procura o centro da linha na planta das duas fotos, refaz a reta, o arco ou a curva e redesenha tudo limpo em `data/rogacionista/piso_quadra.png`, a 100 px/m. A geometria ajustada e o resíduo de cada peça estão em `data/rogacionista/piso_quadra.json`. As retas foram alinhadas aos eixos no desenho final, o que tira uma pequena torção de cerca de 0,1 m em 20 m que restava na planta.

| Cor | Peças | Resíduo mediano | Pior peça |
|---|---|---|---|
| Branco | 34 | 2,6 cm | 14 cm |
| Preto | 17 | 0,5 cm | 8,8 cm |
| Amarelo | 32 | 0,9 cm | 11,3 cm |
| Vermelho | 20 | 0,7 cm | 1,8 cm |

O que o desenho mostra:

- **Quadra principal, no sentido leste-oeste:** de u = −4,06 a 22,48 e de v = 29,12 a 43,92 (26,5 × 14,8 m). Futsal com área de raio 5 m e linha tracejada de 7 m. Basquete em preto, com garrafão de 5,8 × 4,82 m (o oficial tem 5,8 × 4,9) e arco de 3 pontos de cerca de 6,5 m.
- **Duas quadras transversais, no sentido norte-sul:** de v = 26,26 a 46,77, em u = −4,06 a 8,39 e 9,98 a 22,48. Garrafão amarelo de 3 m de largura, 3 pontos, área branca e tracejada, faixas verdes nos fundos. A da direita é a da esquerda **deslocada** 14,03 m, não espelhada: espelhar errou até 0,4 m na primeira tentativa.
- **Vôlei:** retângulo laranja de 17,96 × 8,86 m, com linhas de ataque a 3 m do centro. Mais 2 retângulos vermelhos de cerca de 7,9 × 15,9 m nas quadras transversais, que tratei como **minivôlei por dedução**.
- **Módulo do piso:** 0,25 m, por autocorrelação; a fase não foi medida, então as juntas não coincidem com as reais.
- **Logotipo central:** recomposto em vetor; o desenho é aproximado.
- **Inscrição rosa em u 7,3 a 11,3, v 29,7 a 30,95:** **ilegível**, copiada da planta; não dá para saber se é pintura ou reflexo, embora esteja no mesmo lugar nas duas fotos.
- **Cores:** mediana de cada zona, sem o brilho. O verde foi escolhido entre os das fotos, porque o sol o clareia muito ao sul (RGB 70, 190, 80). As faixas de borda são uma cor só. **O canto sudeste, em azul-claro, pode ser só reflexo.**

**Pé da rede.** O maço escuro no piso virou um cabo 3D (u ≈ 8,9, v de 28,2 a 40,5), traçado na planta. A forma é aproximada.

**Portão de duas folhas.** Fica na grade oeste, de frente para a alcova e a varanda, entre v = 34,35 e 38,68. **Duas folhas, conforme a impressão do usuário:** o par de montantes no meio, 0,13 m somados na esfera 31, combina com isso. Batentes de 0,3 m de fundo e travessa de 2,51 a 2,67 m são medidos; dobradiças e fecho são suposição. As folhas ficam em malha à parte, que o teste de caminhada não trata como obstáculo. **Isso é necessário porque o portão é o único caminho da varanda para a quadra:** a grade baixa começa em v = 24,95 (nas esferas 29 e 30) e o volume noroeste termina em 24,6, então sobram só 0,35 m. **Corrige** a "passagem de 1,2 m" que eu tinha posto: a esfera 31 não vê esse trecho, cortada pelo batente, e li o limite da visão como início da grade. As fotos mostram o portão fechado, mas o tour liga as esferas 30 e 31.

**Armários.** O usuário informou que a folha azul da parede leste também é armário: agora são 4 no total.

**Redes visíveis** (a rede da arquibancada foi tirada depois, e a evidência da divisão foi refeita na seção seguinte). Os fios ficaram mais grossos e opacos, e o painel do site tem a opção "Realçar redes", ligada por padrão: a divisão aparece em amarelo e a da arquibancada, em rosa. **As cores são só para o usuário avaliar.** A rede da arquibancada segue inferida, e o usuário não sabe se existe.

**Traves e tabelas: triangulação, e um erro meu.** Até aqui eu ajustava traves e tabelas pela conferência de arestas, uma foto de cada vez. Isso reduzia a nota, mas **empurrou as traves para o lado errado**, para v = 25,95 e 47. Combinar os desvios das duas fotos dá a correção real de cada aresta: as traves caem em v = 26,33 e 46,63, em cima das linhas de fundo medidas (26,26 e 46,77). A correção em u é quase nula, e isso confirma a escala nova. Depois da mudança, 16 das 19 arestas com geometria aproveitável têm correção restante abaixo de 0,2 m; as outras 3 parecem aresta falsa, com correção de 0,44 a 1,5 m.

| Peça | Antes | Agora |
|---|---|---|
| Traves norte, v | 25,95 | **26,3** |
| Traves sul, v | 47 | **46,7** |
| Largura, de eixo a eixo | 3,12 m | **3,08 m** (de 3,0 a 3,13) |
| Altura do travessão | 2 m | **cerca de 2,05 m** |
| Fundo | 0,95 m | **cerca de 1,1 m** (de 0,97 a 1,3) |
| Tabelas norte, v | 26,95 | **27,3** |
| Tabelas sul, v | 46,6 | **46,65** |
| Poste das tabelas norte, v | 25 | **25,15**, proteção azul até 1,83 m |

**Os aros não têm a mesma altura.** Corrige os 2,85 m que eu tinha aplicado a todos. Lidos em elevação a 400 px/m, no plano de cada aro (`aros_quadra.py` para os de cor forte):

| Tabelas | Altura do aro | Observação |
|---|---|---|
| Norte e sul, em u ≈ 2 | **3,01 a 3,07 m** | dentro do oficial de 3,05 m |
| Norte e sul, em u ≈ 16 | **2,89 a 2,92 m** | chapa cinza entre o quadrado e o aro |
| Pontas, em u = −3,11 e 21,51 | **2,85 a 2,86 m** | fotos diferentes, mesma leitura |

Não dá para saber pela foto se o desnível é proposital. **Tamanho das tabelas:** norte 1,775 × 1,15 m, sul 1,875 × 1,22 m, pontas 1,77 × 1,185 m. A diferença entre norte e sul pode ser erro de plano; se forem iguais, as do sul ficam até 0,4 m mais perto da trave, e a triangulação não favorece isso.

**Erro por peça, medidas finais:**

| Grupo | Leituras | Mediana | Máximo |
|---|---|---|---|
| pilar S | 20 | 8,2 cm | 35,1 cm |
| pilar N | 20 | 17,5 cm | 43,3 cm |
| pilar L | 9 | 7,9 cm | 32,0 cm |
| trave | 24 | 4,4 cm | 38,6 cm |
| tabela | 24 | 3,5 cm | 34,2 cm |
| armário | 8 | 7,6 cm | 36,5 cm |
| persiana O | 20 | 1,7 cm | 31,2 cm |
| grade O | 14 | 3,2 cm | 37,6 cm |
| grade L | 14 | 4,5 cm | 14,1 cm |
| barra S | 4 | 3,9 cm | 4,3 cm |
| topo S | 4 | 10,3 cm | 36,1 cm |
| barra L | 2 | 1,0 cm | 1,3 cm |
| cobogó N base | 4 | 6,7 cm | 13,5 cm |
| cobogó N topo | 4 | 10,8 cm | 24,0 cm |
| cobogó L base | 4 | 4,3 cm | 7,2 cm |
| cobogó L topo | 4 | 3,9 cm | 44,3 cm |
| persiana topo | 4 | 1,4 cm | 1,5 cm |
| persiana base | 2 | 1,7 cm | 2,7 cm |
| trilho O | 2 | 8,1 cm | 9,8 cm |
| faixa topo | 2 | 4,1 cm | 5,3 cm |
| grade topo L | 4 | 3,9 cm | 4,5 cm |
| grade topo O | 2 | 0,8 cm | 1,1 cm |
| banzo baixo | 3 | 6,1 cm | 11,7 cm |
| **Total** | 198 de 202 | **4,5 cm** | p90 24,6 cm |

Cobogó norte, trilho e armários ainda foram ajustados por essa conferência, então a nota deles está favorecida. As demais peças vêm de elevação ou triangulação. Desvios acima de 25 cm seguem sem conferência individual.

**Caminhada e auditoria.** 48 ligações passam, nenhuma falha, 14 sem pose. Isso depende de tratar as folhas do portão como passagem. A auditoria, sem ajuste de pose, dá 0,42° nas esferas 29 e 30, 0,34° nas 31 e 36, 0,49° nas 35 e 37 e 0,69° na 34. A nota da esfera 29 subiu de 0,34° para 0,42° com a correção; **não investiguei a causa**, e a conferência por peça, mais direta, não piorou. As esferas 32 (1,16°), 33 (1,03°) e 38 (1,20°) seguem altas, e a 38 ainda pede ajuste de 0,45 m. A rodada completa das 30 esferas do pátio e da entrada dá mediana de 0,60°, contra 0,59° no último commit. A esfera 17 piorou de 1,40° para 1,62°, sem peça alterada perto dela nesta rodada: fica para investigar.

**O que ainda falta na quadra**, na ordem em que eu faria:

(lista atualizada na seção seguinte)

### Quadra: redes medidas contra as paredes, aros e juntas do piso

**O que o usuário informou.** Ele acredita que a rede na frente da arquibancada não existe, não sabe se existe a divisão entre as quadras e confirma o desnível dos aros. A rede da arquibancada foi tirada do modelo. Os aros ficam como medidos: 3,01 a 3,07 m, 2,89 a 2,92 m e 2,85 a 2,86 m.

**Erro de método: a varredura estéreo não serve no meio da quadra.** As esferas 29 e 30 ficam quase simétricas em torno de u = 9,2 (2,42 e 15,98), e o ginásio também é quase simétrico. No plano de simetria, o fundo visto pelas duas coincide mesmo sem nada ali: as janelas de 1 m dão correlação de até 0,96 em pontos onde não há objeto. Por isso a evidência que eu tinha dado para a divisão, o "pico largo de 9,0 a 9,8 m", **não vale**. Isso ficou registrado na ferramenta `mapa_rede.py`.

**Método que funciona: a tela contra uma parede lisa** (`tela_contra_parede.py`). Uma tela entre a câmera e a parede aparece na parede retificada como losango. O período é a malha vezes a razão entre a distância da parede e a distância da tela. Cada esfera mede sozinha, e a combinação das duas resolve posição e malha.

| Esfera | Parede | Período na parede | Onde aparece |
|---|---|---|---|
| 30 | leste (u = 25,05), de 4 a 5,6 m | 0,30 m | nos pontos cujo raio cruza o meio da quadra |
| 29 | oeste (u = −7,8), de 6,9 a 8 m | 0,309 m | idem |
| 30 | sul (v = 48,25) | 0,11 a 0,35 m, crescendo com a obliquidade | só em u > 11,75, onde o raio cruza u ≈ 9 |
| 29 | sul | 0,10 a 0,30 m | só em u < 6,5, idem |

Resolvidas juntas, as duas primeiras linhas dão **tela em u = 9,13, com malha de 0,089 m** entre fios paralelos. A tela aparece até a faixa de 6,9 a 8 m, então chega à treliça. Na parede sul o losango some ao mesmo tempo nas duas esferas, para raios que cruzariam o meio além de v ≈ 45,3 a 45,5: **essa é a ponta sul da divisão**. A ponta norte não pôde ser lida (ver abaixo) e foi posta em 27,6, **por simetria** em torno do meio da quadra (36,5). Conclusão: **a divisão existe**, a menos que outra tela no mesmo plano explique o mesmo período nas duas esferas, o que não vejo como.

**Parede norte: há outro losango, que não sei explicar.** Visto das duas esferas, com período constante de 0,15 m, nas faixas lisas de 2,5 a 5,5 m. Ele aparece também onde nenhum raio cruza a divisão: da esfera 30 em u = −4 a −1, e da 29 em u = 19 a 23,5. Não aparece na parede sul, que é igualmente lisa, nem sobre a arquibancada abaixo de 2,5 m. Some atrás das tabelas norte. Período constante nas duas esferas é o que se espera tanto de uma tela paralela à parede quanto de uma textura na própria parede. A varredura estéreo não separa as duas hipóteses, porque os raios da esfera 29 cruzam a divisão nessa área.

| Hipótese | Posição | Contra |
|---|---|---|
| Tela de malha 0,089 m | v ≈ 25,7 | atravessaria as traves norte (fundo até 25,2) |
| Tela de malha 0,12 m | v ≈ 22,1 | o usuário acredita que não há rede na frente da arquibancada |
| Textura ou tela presa na parede | v = 18,7 | a varredura estéreo nesse plano dá correlação perto de zero |

**Não modelei nada para esse losango.** Uma imagem com as duas paredes lado a lado, vistas da esfera 30, foi mostrada ao usuário.

**Divisão no modelo.** Tela em u = 9,13, de v = 27,6 (suposto) a 45,4 (medido), do piso até o banzo a 8,1 m, com corda no topo e no meio. O realce amarelo continua no site.

**Juntas do piso.** Na planta das duas fotos, fora das linhas pintadas, as juntas escuras ficam em u ≡ 0,125 e v ≡ 0,13 (módulo de 0,25 m), com diferença de até 0,011 m entre 4 e 6 regiões. Duas regiões com linha pintada no meio deram outra fase em v e foram descartadas. O desenho do piso agora usa essa fase.

**Conferido sem mudar:** as traves vistas de lado (esfera 29) e o portão visto da esfera 30 (montante grosso do meio até o piso, compatível com 2 folhas) concordam com o modelo.

**Caminhada e auditoria.** 48 ligações passam, nenhuma falha, 14 sem pose. Auditoria: 0,42° nas esferas 29 e 30 e 0,34° na 31. Erro por peça: 198 leituras, mediana de 4,5 cm, p90 de 24,6 cm.

**O que ainda falta na quadra:**

1. ~~Decidir o losango da parede norte~~: resolvido na seção seguinte (tela presa à parede).
2. Redes das traves: a parte de baixo ainda é simplificada.
3. Braços das tabelas das pontas, ligados a uma armação branca na grade, e estrutura sul, lida em uma tabela só.
4. Conduítes, fios e caixas nas paredes e na treliça.
5. Placas pequenas, hoje retângulos de cor e todas ilegíveis nas fotos.
6. Esferas 32 e 38 e a planta do laboratório.

### Quadra: tela na parede norte

**O que o usuário informou.** Olhando a imagem das duas paredes, ele vê na parede norte "uma espécie de rede". Sobre a divisão entre as quadras, segue sem certeza.

**Onde o losango aparece em altura** (`tela_contra_parede.py`, força do pico diagonal de 0,15 m):

| Faixa da parede norte | Esfera 30, u −4,3 a −1,2 | Esfera 30, u 4,5 a 7,8 | Esfera 29, u 11 a 14,5 | Esfera 29, u 19 a 23,5 |
|---|---|---|---|---|
| 2,7 a 3,7 m, azul-claro | 3.070 | 2.036 | 2.916 | 3.045 |
| 3,7 a 4,7 m, azul-claro | 3.255 | 1.743 | 2.707 | 4.487 |
| 4,5 a 5,3 m, azul-claro | 2.825 | 1.334 | 1.515 | 4.193 |
| 5,33 a 5,6 m, viga creme | 742 | 280 | 219 | 763 |
| 7,6 a 8,05 m, creme | 75 | 59 | 95 | 123 |
| 8,05 a 8,45 m, faixa | 111 | 92 | 44 | 82 |

O losango **acompanha a pintura azul-clara e some na viga creme logo acima**, nas quatro áreas e nas duas fotos. Uma rede pendurada à frente não respeitaria a divisão das cores. Abaixo de 2,7 m a parede fica escondida pela arquibancada. Conclusão: **é uma tela presa à parede norte**, na área azul-clara, ao longo de todo o comprimento, de acordo com o que o usuário vê. Isso também resolve a hipótese da rede na frente da arquibancada.

**Conferências:**

- Na face sul do volume noroeste, também azul-clara, a esfera 30 não vê losango (força de cerca de 100).
- No triângulo azul-claro da parede leste, a leitura fica dominada pela própria faixa diagonal pintada e não serve.

**Modelo.** Uma tela de losango com 0,15 m entre fios paralelos (módulo de 0,212 m), entre os pilares, de 2,71 a 5,33 m, a 1,2 cm da face da parede. **São suposições:** o plano exato, se a tela passa por cima dos pilares e o trecho atrás da arquibancada, que não foi posto. A peça fica de fora do teste de caminhada, como as outras telas.

**Divisão entre as quadras.** Continua no modelo pela medida da seção anterior: tela em u = 9,13, vista pelas duas esferas de lados opostos com a mesma malha. A ponta norte segue suposta.

**Caminhada e auditoria.** 48 ligações passam, nenhuma falha. Auditoria das esferas 29 e 30: 0,42°, sem mudança.

### Quadra e entorno: o que faltava

O pedido era fazer tudo o que ainda faltava na quadra. Item por item:

**1. Redes das traves.** De frente, na esfera 30, a rede tem cerca de 27 malhas na largura, o que dá 11,5 cm (antes, 13 cm). Agora tem o fundo inclinado, do travessão ao quadro de baixo, e a parte que fica deitada no piso, que aparece nas fotos. As laterais seguem como fios verticais. A rede verdadeira cai em curva, e isso não foi reproduzido.

**2. Estrutura das tabelas sul.** Antes ela vinha de uma tabela só, vista de lado, e repetida. Agora as duas foram lidas, cada uma no plano lateral retificado: a de u ≈ 2 pela esfera 29 e a de u ≈ 16 pela esfera 30. As duas mostram o mesmo desenho:

| Elemento | Valor |
|---|---|
| Montantes | v ≈ 46,65 (tabela), 47, 47,62 e na parede (48,25) |
| Banzos | cerca de 2,75 e 3,88 m |
| Diagonais | uma longa, de (47; 2,75) até a parede a 3,88 m, e uma no primeiro quadro |

Isso **corrige** os banzos de 3,05 e 4,1 m e o montante em 47,3. A espessura das barras é estimada.

**3. Tabelas das pontas.** Vistas de perto (esfera 29 para a leste, esfera 30 para a oeste), ficam presas por trás a uma armação branca na própria grade alta. Elas não ficam penduradas. Os braços e os tirantes do modelo concordam com isso; a ligação ao banzo segue estimada.

**4. Conduítes, fios e caixas.** Procurei nas paredes retificadas a 70 px/m e na treliça, junto a uma luminária, a cerca de 5 m.

| O que | Resultado |
|---|---|
| Barra azul mais clara na parede leste, v 42,75 a 47,95 | igual nas duas fotos, modelada |
| Tirantes das tabelas das pontas até a treliça | já modelados |
| Fios das luminárias | **não dá para separar** das terças e das telhas na resolução das fotos |
| Placas pequenas | verdes em v ≈ 26,4 (leste) e u ≈ 14 (sul), placa sobre o extintor norte, caixinhas brancas junto aos pilares sul; já modeladas como retângulos de cor, todas **ilegíveis** |
| Caixa escura na parede leste, v ≈ 36,9 | já modelada |

Não inventei fiação.

**5. Juntas do piso.** Medidas na seção anterior.

**6. Esferas 32 e 38, a porta para o pátio e o pátio coberto.** Aqui apareceu um erro maior.

`campo_piso.py` aceita agora janelas menores (64 px a 50 px/m). Com isso, as plantas do piso das esferas 28, 32 e 38 concordam entre si a menos de 1 cm, com resíduo de 3,6 a 9,7 cm, e a 31 com a 32, a 1 a 5 cm. A varredura de plano 32 × 38 põe a parede leste do corredor em u = −14,8 a −14,9, igual ao modelo. **As poses das esferas 32 e 38 estão certas.** A nota alta da 32 (1,16°) vem da parede oeste, que ainda é foto, e das ripas da entrada da alcova, que não estão no modelo.

A esfera 38 tinha nota alta por outro motivo: a parede leste do corredor estava errada perto do pátio. Na elevação retificada:

| Peça | Antes | Agora |
|---|---|---|
| Porta do corredor para o pátio | v 48,6 a 50,3, até 2,2 m | **48,6 a 49,38 (0,78 m), até 2,05 m**; placa SALA DE ATIVIDADES ESPORTIVAS |
| Mureta com grade ao lado | não existia | **49,42 a 51,85**: azulejo até 1,72 m, grade azul até 2,75 m |
| Janelas com grade | 42,3-43,7 e 44,7-46,7, de 1,3 a 2,3 m | **40,1-41,4, 42,6-43,8 e 45,6-47,6**, de 2,0 a 2,62 m |
| Veneziana azul | não existia | **36,75 a 38,6**, de 1,4 a 2,1 m (esfera 32) |
| Vão da alcova | 30,6 a 36,2 | **31,0 a 35,7**, até 2,35 m |

Pela porta, a esfera 38 vê o próprio pátio coberto (piso cerâmico, mesas, cadeiras vermelhas). A esfera 37 vê a mesma porta, com placa SAÍDA, quase de frente, a 3,8 m, e através dela o piso azul do corredor. **O vestíbulo que eu tinha posto entre o corredor e o pátio não existe.**

**O pátio coberto estava 1,7 m ao sul.** Com a porta fixada pela esfera 38, a esfera 37 vê o centro da porta 0,13 m ao norte da câmera e a parede norte do pátio a 0,61 m. Isso põe a parede norte do pátio em v ≈ 48,39, junto da face externa da parede sul do ginásio (48,45), que passa a ser a parede comum. Todo o pátio (paredes, telhado, tatames, divisória, mesas, colchões) e as esferas 35, 36 e 37 andaram 1,70 m para o norte. A largura de 4,35 m e o encadeamento pelos tatames não mudam: o erro estava só na âncora em v = 50, que vinha da foto aérea. **Na foto aérea de 2016, a borda sul do telhado fica em v ≈ 54,2**, cerca de 1,4 m além da parede sul. Pode ser beiral; não há foto que confirme.

**Laboratório:** a parede sul era o mesmo janelão visto da esfera 37 e vai para 48,3. O laboratório fica com 7,26 × 5 m. O canto sudeste visto da esfera 34 fica entre a previsão antiga e a nova, sem decidir. **A planta do laboratório continua sem fechar.**

**Caminhada e auditoria.** 48 ligações passam, nenhuma falha, 14 sem pose. Auditoria, sem ajuste de pose:

| Esfera | Antes desta passada | Agora |
|---|---|---|
| 38 | 1,20° (pedia 0,45 m) | **0,67°** |
| 37 | 0,49° (pedia −0,57 m em u) | 0,49° |
| 35 | 0,49° | 0,49° |
| 36 | 0,34° | 0,34° |
| 34 | 0,69° | 0,69° |
| 32 | 1,16° | 1,16°, pela razão acima |

Na rodada completa, as 30 esferas do pátio, da entrada e do mezanino têm mediana de **0,52°**, contra 0,59° no último commit. A esfera 17 piorou de 1,40° para 1,55°, sem peça alterada perto dela, e fica para investigar.

**Mais duas peças fora da quadra.** A grade entre o corredor e o pátio coberto ficou aberta, sem o fundo escuro, porque as esferas 37 e 38 veem através dela. A grade de ripas brancas na entrada da alcova, que só a esfera 32 mostra, foi posta como **estimada**, com cerca de 1 m de largura e 2,55 m de altura.

**Conferido e mantido:** o banco do corredor. Na planta das esferas 26, 28, 32 e 38, o azul do piso termina em u = −19,1 ± 0,1 em todo o comprimento, igual à face do banco no modelo (−19,15). Uma leitura visual minha, que sugeria piso até −20, estava errada: a face do banco aparece esticada na planta.

**O que continua em aberto:**

1. **Laboratório:** resolvido; o rumo da esfera 34 estava errado em 87° (ver a seção do laboratório refeito).
2. **Esfera 17:** a nota piorou sem causa conhecida.
3. **Pátio coberto:** a borda sul do telhado na foto aérea fica cerca de 1,4 m além da parede.
4. **Paredes que ainda são foto:** parede oeste do corredor e paredes do pátio coberto.
5. **Fios das luminárias:** não dá para medir nas fotos.
6. **Placas pequenas:** todas ilegíveis.

### Pátio coberto e corredor: paredes modeladas, esferas 35 e 36 corrigidas, laboratório

**1. As esferas 35 e 36 estavam 3,1 m a leste.** Ao modelar as paredes do pátio, comparei a parede sul retificada nas esferas 37 e 36. Três peças aparecem nas duas com o mesmo deslocamento em u:

| Peça | Esfera 37 | Esfera 36 (pose antiga) | Diferença |
|---|---|---|---|
| Cano vermelho vertical | −3,45 | −0,42 | 3,03 m |
| Caixinha de alarme com fio | −4,40 | −1,25 | 3,15 m |
| Pilarete | −5,71 | −2,62 | 3,09 m |

A divisória confirma por outro caminho. A esfera 37 vê a face oeste dela pela base, em u ≈ −6,6, e a esfera 36 vê a face leste com o painel em −3,05 na pose antiga, ou seja, −6,15 depois da correção. Além disso, a esfera 37 enxerga pela porta da divisória o começo do tatame a cerca de 6,3 m, em u ≈ −4,8; depois da correção, o tatame começa em −4,61.

A esfera 37 vale como âncora porque vê a porta do corredor de frente, a 4 m (largura aparente de 11,1° para 0,78 m), e essa porta foi medida pela esfera 38. As esferas 35 e 36 concordam entre si a 0,1 m nos tatames (`campo_piso.py`), por isso as duas e tudo o que vinha delas foram para oeste 3,1 m:

- tatames e bloco amarelo;
- divisória, estante e painel;
- fundo do pátio (u = 21,4 passa a 18,3);
- colchão e almofada.

**Conferência independente:** depois da correção, os pilaretes da parede sul lidos nas 3 esferas caem num módulo único de 3,07 m a partir de u = −11,87, a menos de 0,15 m.

**Ressalva:** o fundo do pátio em 18,3 deixa o telhado da foto aérea (até u ≈ 22,7) passando 4,4 m além da parede do fundo. A porta azul no fundo leva para lá. Modelei esse trecho como bloco fechado, **inferido**.

**2. Paredes do pátio deixam de ser foto.** Norte, sul, oeste e fundo foram modelados peça por peça a partir das elevações. O detalhe está nas peças `parede_N_patio`, `parede_S_patio`, `parede_O_patio` e `parede_L_patio`.

| Parede | O que tem |
|---|---|
| Norte | janelas azuis com grade; 6 pilaretes; 7 ventiladores (posição ±0,5 m); 2 extintores; armários de aço com colchonetes em cima; 2 bancos de madeira |
| Sul | azulejo até 1,45 m e pintura até 2,72 m; 9 pilaretes a cada 3,07 m; quadro branco; hidrante com cano; caixa de alarme; placas de saída |
| Oeste | porta e mureta com grade, ligadas ao corredor |
| Fundo | porta azul, 3 camas elásticas, prateleira, mesa e cadeiras, colchonetes |

A divisória ganhou 1,95 m de altura, a abertura junto à parede norte e a porta branca de vidro, aberta contra a parede, com o aviso "Por favor, retirar o calçado antes de pisar no tatame!". **As mesas foram medidas** numa planta à altura do tampo (0,75 m), em que aparecem em tamanho real (`planta_altura.py`): 5 mesas de cerca de 0,77 × 0,55 m e 4 carteiras junto à divisória. O beiral sul do telhado vai até v = 54,2, pela foto aérea. O painel de artes marciais segue como imagem, porque é um impresso plano.

**3. Parede oeste do corredor deixa de ser foto.** Lida nas 5 esferas do corredor:

- painel azul na ponta norte;
- pastilhas azuis com pintura amarela de v 6,8 a 14,8;
- azulejo branco de cerca de 0,19 m daí ao fim, sem juntas desenhadas;
- 8 pilaretes;
- mural de 3,3 m;
- 4 placas de saída.

O trecho escuro da parede é sombra, como a esfera 28 mostra de perto. O banco do corredor está certo: o piso azul termina em u = −19,1 ± 0,1 nas plantas de 4 esferas.

**4. Os testes passam a ser determinísticos.** O teste de caminhada e a auditoria sorteavam pontos nos triângulos com uma sequência aleatória única para o modelo inteiro. Assim, acrescentar peças num lugar mudava os pontos de todos os outros. Isso explica a esfera 17, que piorou sem que nada tivesse mudado perto dela, e uma falha falsa na ligação 31-33. Agora cada triângulo usa sua própria sequência de baixa discrepância. **As notas da auditoria antes e depois desta mudança não se comparam.** Novo ponto de partida:

| Grupo | Auditoria (mediana dos desvios) |
|---|---|
| 30 esferas do pátio, entrada e mezanino | 0,59° |
| Quadra (29, 30, 31) | 0,34° a 0,42° |
| Pátio coberto (35, 36, 37) | 0,59° a 0,86° |
| Corredor (22, 26, 28, 32, 38) | 0,69° a 1,62° |

Pátio e corredor pioraram porque **deixaram de comparar a foto com ela mesma**: o teto ondulado, as vigas, as claraboias e o forro do corredor não estão modelados em detalhe. Na sobreposição da esfera 26, paredes, portas e banco caem no lugar; quase todas as arestas sem par estão no teto ondulado. **O próximo ganho de conferência no corredor é modelar o forro ondulado e as vigas transversais.** A caminhada passa nas 48 ligações. Erro por peça na quadra: mediana de 4,5 cm.

**5. Laboratório: duas leituras incompatíveis.** Da esfera 34, a porta aparece no rumo 63° (az. da foto), a 3,45 m, pela altura de 2 m. As janelas da parede sul, com 0,35 m de altura vistas de fora, ficam a cerca de 1,85 m. Combinado com a porta medida de fora (u −8,77 a −8,06) e a parede sul (48,3), isso põe a esfera 34 em (−6,97; 46,41), 1,6 m a leste da pose atual. Mas aí a bancada leste, medida pela própria esfera 34, atravessaria a parede leste (u ≈ −5,3), encostada no volume sob a sala de cima. Se a porta estivesse onde estava antes da correção da esfera 31 (u ≈ −9,6), a esfera 34 iria só 0,45 m para leste e tudo caberia. Não há uma terceira foto do laboratório para decidir. **Mantive a pose atual e registro o conflito.** Para resolver, falta uma medida da porta do laboratório que não dependa da esfera 31.

### Forro do corredor e o laboratório visto da esfera 33

**1. Vigas do forro medidas.** O modelo tinha vigas a cada 3,2 m, com face de baixo a 2,75 m, sem leitura. Agora:

- **Posição:** planta retificada à altura da face de baixo, logo acima de cada esfera do corredor (22, 26, 28, 32 e 38), onde o raio é quase vertical e o erro de altura pouco pesa (`faixas_vigas.py` e leitura das faixas). São 17 vigas medidas: v = 7,1, 8,95, 10,75, 12,9, 17,3, 19, 20,8, 25,95, 27,7, 29,3, 30,6, 32,2, 33,85, 35,6, 47, 48,8 e 50,3. Largura de cerca de 0,15 m e espaçamento de 1,6 a 1,85 m, não 3,2.
- **Trechos sem leitura:** 9 vigas **estimadas** em espaçamento uniforme, nos trechos 13 a 17, 21 a 25,5 e 36 a 46,5.
- **Altura:** a face de baixo fica a cerca de 2,95 m, pelo estéreo entre as esferas 28 e 32 (`altura_forro.py`, janelas de 0,6 m: 2,92 a 2,97 nas vigas, correlação 0,41 a 0,58). Os pares 26 × 28 e 22 × 26 dão leituras mais fracas, de 2,82 a 2,95.

**2. Chapa e faixa translúcida.**

- **Chapa:** é uma chapa ondulada, com as nervuras **ao longo do corredor**. Isso foi conferido na planta: o perfil é periódico só ao longo de u, com 0,36 a 0,375 m entre nervuras, se a chapa estiver a 3,2 m. Eu tinha lido o contrário na foto panorâmica, e a planta desfaz o engano. **As nervuras não foram desenhadas:** com a fase desconhecida e a altura incerta, elas pioraram a conferência da esfera 38 de 0,74° para 1,03° num teste.
- **Faixa translúcida:** ao longo da parede oeste há uma faixa translúcida de cerca de 1,1 m (de u = −20 a −18,9), entre as vigas, em v = 14,6 a 20,4, 26,5 a 33,4 e 41,3 a 44. Foi localizada pelo brilho na mesma faixa, vista da esfera mais próxima. Ela explica a luz forte que entra junto ao mural.

**3. Pista para a altura entre andares (erro em aberto nº 10).** O estéreo 28 × 32 põe a chapa a 3,35 a 3,37 m, nas janelas entre vigas, e o par 22 × 26 dá 3,35. O modelo tem a laje a 3,2 m e o piso do corredor de cima a 3,34 m. Se a chapa estiver mesmo a 3,36 m, o piso de cima fica em cerca de 3,45 m. Isso concorda com as leituras por portas e parapeito (3,35 a 3,6) e discorda da escada (3,09 a 3,25). **Não mudei a altura entre andares**: a medida é fraca nos outros pares, e a mudança mexeria em escadas, rampa e mezanino.

**4. Laboratório visto da esfera 33.** A esfera 33 vê a porta do laboratório de frente, com a placa LABORATÓRIO, centrada em cerca de −1° de azimute, a 1,47 m. Isso dá o centro da porta em u ≈ −8,41, igual ao modelo. **Não é uma medida independente**, porque a posição da esfera 33 também vem da esfera 31. O conflito com a esfera 34 continua: ela vê a mesma porta a 63° de azimute, a 3,45 m, o que pediria a esfera 34 em (−6,95; 46,43) e poria a bancada leste além da parede do volume, vista da quadra em u = −5,1. Uma diferença de 28° de rumo não é a ambiguidade de 90° do rejunte. Sem uma terceira foto, o conflito fica registrado.

**Conferência.** As plantas do piso das esferas 26 e 28 concordam a 2 cm, e as das esferas 22 e 26, a 4 cm (`campo_piso.py`). A nota alta da esfera 26 (1,58°) vem do forro ondulado não desenhado, não da pose. Auditoria do corredor:

| Esfera | Antes do forro | Depois |
|---|---|---|
| 22 | 0,91° | 0,86° |
| 26 | 1,55° | 1,58° |
| 28 | 1,62° | 1,55° |
| 32 | 1,03° | 1,03° |
| 38 | 0,69° | 0,74° |

Nas 30 esferas do pátio, da entrada e do mezanino, a mediana fica em 0,59°. A caminhada passa nas 48 ligações.

### Altura entre andares pelos pedestais das colunas

**Método** (`base_pedestal.py`, `pedestais_elev.py`). As 6 colunas vermelhas do pátio têm posição conhecida, com erro mediano de 0,1° em 12 fotos. Retificando a face do pedestal voltada para a câmera, com a câmera suposta a ZC0, a base aparece em z' = ZC0 − zc. Cada esfera mede assim a própria altura de câmera, sem depender da escada nem das paredes.

**Controle no térreo** (ZC0 = 1,75): esfera 13, colunas C1 e C4, base em 0,00 ± 0,01. Pelas faces de C1, C6 (esfera 16) e C3 (esfera 10), lidas a olho, a base fica entre 0 e +0,05. **A altura de 1,75 m no térreo se confirma.**

**Mezanino** (ZC0 = 4,95):

| Esfera | Base aparente | Altura da câmera |
|---|---|---|
| 45 (C4, C5) | −0,205 | 5,16 |
| 47 (C1, C4) | −0,215 | 5,17 |
| 44 (C1, um lado) | −0,225 | 5,18 |
| 43 (C5, dois lados) | −0,115 | 5,07 |
| 46 (C1) | −0,11 | 5,06; a inclinação desta esfera é de valor fixado à mão |

Mediana: câmera a 5,16 m. **Com o mesmo tripé (1,75), o piso do mezanino fica a cerca de 3,37 a 3,41 m**, com faixa de 3,31 a 3,43, e não a 3,20 do modelo. Isso concorda com portas e parapeito (3,35 a 3,6), com o forro do corredor (chapa a cerca de 3,36) e com o piso do corredor de cima no modelo (3,34). Discorda só da escada vista de frente na esfera 10 (3,10 a 3,26), que foi a base dos 3,20 adotados.

**A altura entre andares ainda não foi mudada no modelo.** São 83 usos no modelo, além da escada, da rampa, das poses do mezanino nos testes e da conferência. A mudança precisa de uma rodada própria, a começar pela releitura da escada.

**Achado lateral: os pedestais têm 0,36 m, não 0,5.** No térreo, a aresta de cima da face aparece a cerca de 0,35. No mezanino, a separação entre as arestas é de 0,36 m. Corrigido no modelo.

### Altura entre andares: escada relida e valor adotado (3,37 m)

**A escada vista de frente** (esfera 10, `degraus_escada.py` e leitura das linhas de sombra sob os bocéis, inclinação de 0,79° descontada). Li 15 bocéis nítidos e ajustei o espelho e o piso de cada degrau e o pé da escada aos ângulos:

| Ajuste | Espelho | Piso | Resíduo |
|---|---|---|---|
| Livre, 15 bocéis | 0,1868 m | 0,241 m | 0,11° |
| Só os 10 primeiros | 0,1857 m | 0,251 m | 0,07° |
| Piso fixado em 0,272 m (lance do modelo) | 0,1879 m | — | 0,21° |

O espelho é **0,186 a 0,189 m em qualquer hipótese**. Com 18 espelhos, dá 3,36 a 3,39 m. Com 17, daria 3,18. Os 3,20 antigos vinham da altura aparente do topo, sem contar espelhos. Não consigo contar os últimos degraus: no topo, a luz que vem de cima clareia os pisos numa faixa inclinada, e as linhas somem.

**Valor adotado: 3,37 m.** Três medidas que não dependem umas das outras concordam:

| Medida | Piso a piso |
|---|---|
| Pedestais das colunas, câmera do mezanino a 5,16 m | 3,37 a 3,41 |
| Escada, 18 × 0,187 m | 3,36 a 3,39 |
| Portas e parapeito vistos do térreo, rodada anterior | 3,35 a 3,6 |

O forro do corredor (chapa a cerca de 3,36 m) é coerente, mas é uma medida fraca. **Corrige 3,20.**

**O que mudou no modelo e nas ferramentas:**

- **Piso do mezanino, laje e degraus:** piso FF = 3,37. Os degraus passam a 18 de 0,187 m, igual ao medido. A laje fica de 3,0 a 3,37 m: o forro de 3,03 m, medido do térreo, não muda.
- **Altura da câmera nas fotos de cima:** passa a 5,12 m (1,75 + 3,37) em `auditoria.py`, `caminhada.py`, `sobrepoe.py`, `elevacao.py` e nas poses das esferas 39 a 42 e 50. A esfera 51, na sala de piso elevado, passa a 5,45.
- **Telhado do corredor do mezanino:** de 7,15 para **7,28 m**. A leitura pela esfera 47, refeita com a câmera a 5,12, dá 7,32. A esfera 13, do térreo, dá 7,25. Usei a média.

**Conferência.** Comparei a auditoria antes e depois da mudança, sem ajuste de altura nas fotos. A esfera 42 vai de 0,86° para 0,76°; as esferas 40, 41 e 51 melhoram cerca de 0,05°; a esfera 8 melhora pouco. As demais ficam iguais, inclusive as do mezanino, que veem o pátio de cima. A mediana das 30 esferas fica em 0,59°. A caminhada passa nas 48 ligações. Erro por peça na quadra: mediana de 4,5 cm, sem mudança. A auditoria quase não distingue as duas alturas, porque as peças de cima foram desenhadas em relação ao piso. **A decisão vem das três medidas acima, não da auditoria.**

**Consequências em aberto:**

1. **Rampa sobre o portão: resolvida.** Ver o parágrafo seguinte.
2. **Lance da escada: resolvido a favor do modelo.** Na elevação retificada da banda lateral da escada (plano v = −22,12, esfera 13, com a esfera 12 de conferência), a aresta de cima da banda sobe de (u ≈ 5,7; z ≈ 1,0) a (1,0; 4,22). A inclinação é 0,687, ou 34,5°. **Em plano retificado, a inclinação não depende da distância suposta**, porque u e z escalam juntos. Com 3,37 m de altura, o lance fica em 4,9 m, igual aos 4,89 da razão de larguras. Então o piso do degrau é 0,272 m e o espelho 0,187: 2E + P = 0,65 m, dentro do usual. O ajuste de frente, que preferia 0,24, dependia dos últimos bocéis, os menos nítidos. A chegada no mezanino, em u ≈ 1,0, também confere com o modelo (0,81).
3. **Outras alturas absolutas lidas das esferas de cima:**
    - **Abertura de luz:** começa no telhado do corredor do mezanino, que agora está a 7,28 m. O topo a sul (8,1 m) vem das esferas 43 e 10 juntas e não mudou.
    - **Treliça do pátio:** refiz a votação de nós (`nos_trelica_3d.py`, agora com a câmera de cima a 5,12) e ela não distingue as duas alturas. O apoio médio fica igual (5,17 contra 5,18) e o z mediano dos nós sobe 0,1 m. As camadas de 8,7 e 10,05 m ficam como estão.
4. **Corredor de cima a oeste e cantina:** continuam a 3,34 m, uma medida própria, e concordam com o novo valor.

**Rampa sobre o portão, medida pelas faixas** (`rampa_faixas.py`). A esfera 48 vê a rampa de frente, com 15 faixas antiderrapantes. As faixas são igualmente espaçadas ao longo da rampa, então os ângulos de depressão delas **dão a declividade sem depender de escala**: **7,8%**, com resíduo de 0,08°. Isso concorda com os 8% que eu tinha calculado antes e com os 7,4% do corredor externo. A escala vem de outra fonte:

- Com a câmera 1,75 m acima do piso do mezanino no começo da rampa, a primeira faixa fica em u = −7,42, exatamente o começo da rampa no modelo, e o passo entre faixas é de 0,275 m.
- O passo de 0,45 m que eu tinha adotado vem da esfera 49, no trecho seguinte, depois do patamar, e ali não muda.
- Supor um degrau no começo, com o passo de 0,45, pediria a câmera a 2,87 m do piso, o que é impossível. **Não há degrau.**

A rampa vai de 3,37 a **2,93 m** (antes, de 3,20 a 2,76). Os 2,76 lidos nas esferas 15 e 17 eram a base da grade sobre o portão, que fica 0,17 m abaixo do piso da rampa: é a espessura da laje com a viga. O patamar oeste (fim da rampa seguinte) sobe de 2,52 para 2,70 m. A câmera da esfera 49, que está nele, passa de 4,30 para 4,45 m. A auditoria das esferas 48 e 49 não muda (0,34° e 0,69°) e a caminhada passa.

### Corredores: trechos abertos no modelo e fechados nas fotos

**Pedido do usuário.** Concentrar a rodada nos corredores. O usuário esclareceu que há partes **abertas no 3D que não estão abertas nas fotos**.

**Método novo: detector de furos** (`furos.py`, com `corte_planta.py` para conferir em planta). Para cada esfera, a ferramenta compara a renderização do modelo, vista do ponto da câmera, com a foto. Marca os pontos em que o modelo mostra o fundo vazio e a foto mostra algo que não é céu. Ficam de fora o zênite e o nadir (|el| > 50°, tripé e borda do forro) e a costura em az ±180°. Rodei em todas as 44 esferas com pose:

| Esfera | Furos | O que era |
|---|---|---|
| 0, 1, 5 (rua) | 9 a 23% | exterior não modelado (congelado por decisão do usuário) |
| 53, 49 (corredor de cima) | 5 a 6% | janelas a oeste: no modelo, só vidro transparente |
| 17 (passagem) | 1,5% | **parede oeste inexistente no modelo** |
| 28 | 1,4% | faixa translúcida do forro: correto, é translúcida |
| 3, 6, 2 | cerca de 1% | vista para fora pelas janelas e grades da entrada: correto |
| 37 | 0,4% | vão acima da parede oeste do pátio coberto |
| demais | menos de 0,3% | — |

**1. Passagem entre as esferas 17 e 22: parede oeste.** Era o trecho aberto. No modelo, de v = −4,3 a 5,3 o lado oeste da passagem não tinha nada; vista da esfera 17, aparecia a rua. Nas fotos:

- **Esfera 17:** parede com barra azul até 0,95 m, no plano u = −20,0, o mesmo da parede do corredor. A base cai em z ≈ 0 na elevação retificada nesse plano, o que confirma a distância.
- **Esfera 22, mesmo plano:**
    - portão azul de correr de v = 3,36 a 6,57, até 2,6 m, com nervuras verticais;
    - pilar amarelo de v = 2,2 a 2,8, com pastilha embaixo.
- **Corrige** o "painel azul de 5,3 a 6,6" que eu tinha posto na parede do corredor: era só a parte do portão visível de dentro do corredor.
- **Corrige** também o banco de pastilha, que passava na frente do portão: agora começa em v = 6,6, ao lado dele, como na foto.

**Nicho a noroeste da esfera 17.** Lido pelo topo da barra azul (0,95 m) em 4 rumos:

- **Parede oeste:** em u = −20 até v = −2,7; ao norte disso, recuada para −19,45. O canto fica em (−19,44; −4,31).
- **Parede norte:** em v = −4,3.
- **Poste metálico fino:** no recuo, com chapa de base a el −28°.
- **Pilar branco de base azul:** em (−18,83; −3,15), com 0,34 m, sob a borda do patamar. A distância (2,8 ± 0,3 m) vem do topo a el 14°. **Erro meu, corrigido na mesma rodada:** primeiro pus esse pilar no canto, a 4,5 m; a comparação da renderização com a foto mostrou que ele está mais perto.
- **Forro:** é a laje do patamar, a 2,38 m, já modelada. A luz forte na parede norte entra pelo lado; não modelei fresta.
- **3 vasos:** por contato com o piso (±0,3 m).

Resultado: os furos da esfera 17 caem de 1,5% para 0,07%. A auditoria vai de 1,40° para 1,20°, e a esfera 22 fica fechada.

**2. Corredor de cima, lado oeste.** No modelo havia só vidro transparente e montantes a cada 2,6 m, e por isso parecia aberto. As esferas 49 e 53 mostram mureta de azulejo, janelas com caixilho branco e **tela metálica** por trás.

- **Mureta:** estendida do patamar (v = −1,9) até 4,9, onde a esfera 49 a vê sobre a escada externa.
- **Caixilhos e tela:** do patamar até o fim do corredor (v = 44). Caixilhos a cada cerca de 2 m, com montante no meio, por uma autocorrelação **fraca** (1,9 a 2,1 m); a tela tem malha de cerca de 6 cm. São **estimados**.
- **Não modelados:** o caixote saliente de janelas (v ≈ 16 a 21,5) e o banco de azulejo, vistos na esfera 53.
- **Limite:** a varredura estéreo entre as esferas 49 e 53 não fixou bem o plano das janelas (correlações de 0,2 a 0,28, entre u = −20,5 e −19,2), então o plano ficou no da mureta já medida (u = −18,2).

**3. Pátio coberto, parede oeste.** A parede parava a 3,2 m e o telhado sobe até 3,95 m junto à parede norte; vista da esfera 37, a fresta aparecia aberta. Fechei a parede até o telhado. Furos da esfera 37: de 0,36% para 0%.

**Conferido e sem furo:** corredor do térreo (esferas 26, 28, 32, 38, 31 e 33), mezanino (43 a 48), salas, laboratório e quadra.

**Caminhada e auditoria.** 48 ligações passam, nenhuma falha. Mediana das 30 esferas do pátio, da entrada e do mezanino: 0,59°. Quadra: erro por peça com mediana de 4,5 cm.

### Janela flutuando, escada cortada e salas sem foto

**O que o usuário apontou**, com duas capturas de tela do site:

1. uma janela flutuando;
2. parte de uma escada cortada;
3. salas ainda sem modelo ou com paredes de foto ("papelão").

**1. Janela flutuando: parede leste da passagem entre as esferas 17 e 22.** O modelo tinha a parede em u = −14 com 3 janelas de grade (de "az 33 a 70", posição lida, não medida). A 3ª janela, em v 6,6 a 8,9, passava do fim da parede (v = 8) e ficava solta no ar; a parede também parava a 2,5 m, abaixo do forro.

- **Medida nova:** casei as bordas das janelas nas esferas 17 e 22 (estéreo pelas bordas, com 11,8 m de base) e as duas bordas dão o mesmo plano: u = −14,67 e −14,74.
- **Conferência:** no plano u = −14,7, as duas fotos dão as mesmas alturas: barra azul até 1,1 m, janelas de 1,12 a 2,33 m. Num plano errado, as alturas divergiriam, e divergiam em u = −14.
- **Resultado:** **2 janelas, não 3**, em v 0,5 a 4,2 e 4,62 a 7,4; parede em u = −14,7 até o forro (3,2 m). O desenho da grade decorada foi simplificado.

**2. Escada cortada: escada externa a oeste.** No modelo a escada ficava em u = −18,44 a −17,1, com o pé em v = 2,6. Vista de baixo, a passarela de cima parecia cortá-la.

- **Medida nova:** o pé do primeiro degrau pelo contato com o piso na esfera 22, nas duas laterais (az 77,5 e 91, el −12 e −12,5): **u = −19,56 a −17,64 por fora, v = 2,07**. A escada estava **1 m a leste e com o pé 0,5 m ao sul**.
- **Conferência:** a sobreposição das arestas na esfera 22 cai sobre a escada real; antes caía à direita dela.
- **O que mudou:** o patamar foi estendido para oeste até −19,6, para receber a escada.
- **A passarela de cima ficou onde estava** (u −16,56 a −15,3, largura de 1,26 m pela esfera 49). A planta do forro vista da esfera 17 sugere a passarela mais a oeste, até cerca de −17,8, mas a auditoria da esfera 49 piora com a mudança (p90 de 3,68 para 4,1°). Não há medida que resolva. Com a escada no lugar certo, as duas não se tocam.

**3. Salas laranja (esfera 25) e rosa (esfera 27): as paredes deixam de ser foto.** Fiz elevações a 60 px/m nas 4 paredes de cada sala e modelei os elementos:

| Sala | Parede | Elementos |
|---|---|---|
| Laranja | norte | vidro de 1,4 m junto à porta; pilastra preta de 1,9 m no canto nordeste; pia com bancada preta |
| Laranja | leste | ripas de madeira até v = 16,9; parede preta de 16,9 a 21,4, até 2,75 m |
| Laranja | sul | quadro branco de 2,9 m (0,8 a 2,02 m); painel de ripas com TV; ar-condicionado; ventilador |
| Laranja | oeste | vidro estreito em v 16,04 a 16,5; porta e janela do corredor, já modeladas, conferem (18,0 a 18,9 e 19,9 a 22,1) |
| Rosa | norte | ripas de madeira em toda a largura até 2,6 m; 4 arandelas a 1,4 m; ar-condicionado |
| Rosa | leste | parede preta; 2 janelas altas com grade, v 22,98 a 25,2 e 26,2 a 28,5, de 2,15 a 2,6 m |
| Rosa | sul | quadro branco de 2,95 m; prateleira de madeira a 2,05 m; TV; trecho rosa junto ao canto |

**Outros pontos:**

- **Móveis:** em posição aproximada (±0,3 m).
- **Forros:** as abóbadas laranja e rosa ficaram planas.
- **Parede invadindo a sala laranja:** a parede do recuo da escada azul entrava 0,2 m na sala; foi encurtada até v = 15,39.
- **Pendência:** na elevação oeste da sala rosa, o vão aberto da porta aparece em v 26,36 a 27,53, 1,2 m ao norte do medido pelo corredor (27,63 a 28,83). A janela do mesmo plano confere com o corredor. Fica sem explicação nesta rodada. **Resolvida depois** (ver "Salas laranja e rosa deslocadas 0,85 a 0,9 m para o sul").

**Auditoria:** sala laranja 0,86°, sala rosa 0,69°. Antes eram a foto comparada com ela mesma, então não há comparação justa com as notas antigas. A caminhada passa nas 48 ligações. Mediana das 30 esferas: 0,59°.

**Ainda com paredes de foto:**

- laboratório (esfera 34): 4 paredes;
- fundo do canto noroeste do térreo;
- parede sul do corredor oeste do mezanino;
- 2 painéis de janela do mezanino;
- armário leste e o vidro da escada leste.

**Sem modelo**, porque não têm pose:

- capela (18);
- auditório (19 e 20);
- foyer (21);
- salão (23 e 24);
- andar de cima ao sul (52 e 54 a 59: sala de música e laboratórios de informática).

### Laboratório: a orientação da foto 34; paredes de foto restantes; capela

**1. Laboratório: o conflito ficou maior e mais claro.** Fiz várias medidas novas. Nenhuma foi aplicada ao modelo, pelas razões abaixo.

**a) Profundidade pela esfera 34**, com o rumo atual (265°). Medi a base das paredes "norte" (porta e quadro) e "sul" (capela de exaustão e armários):

- parede norte a 3,0 m, em v = 43,29: confere com a porta medida pelo corredor;
- parede sul a 3,4 a 3,6 m, em v = 49,7 a 49,9.

A sala teria **6,5 m**, e a parede sul passaria 1,4 m para dentro do pátio coberto (cuja parede norte foi medida em 48,45 pelas esferas 37 e 38).

**b) Janelas da sala × janelas do corredor.** A parede "sul" do laboratório tem 3 janelas. O corredor do térreo tem 3 janelas com grade na parede leste, medidas pela esfera 38 (v 40,1 a 41,4, 42,6 a 43,8 e 45,6 a 47,6). Ajustei a pose da esfera 34 para que as 6 bordas caíssem sobre essas janelas no plano u = −14,7:

| Rumo inicial | Rumo ajustado | Resíduo |
|---|---|---|
| 265° (atual) | 256° | **até 3,8 m: não serve** |
| 355° | **351,75°** | **até 0,18 m nas 6 bordas** |

O ajuste fica em (−11,05; 43,51) e coincide quase com o rumo original do Google (353°). **A "correção de 88°" que eu tinha feito no rumo da esfera 34 parece errada:** o rejunte só dá o rumo módulo 90°, e eu escolhi pelas bancadas.

Com esse rumo, a sala muda de orientação:

- as janelas olham para o corredor, a oeste;
- o quadro branco fica na parede leste, junto da parede oeste do ginásio (u ≈ −7,9);
- a parede sul fica em v ≈ 47, antes do pátio coberto;
- a vista da esfera 33 pela porta (janelinha e esqueleto ao fundo, a cerca de 7 m) fica coerente;
- a porta vista de dentro cai em (−8,2; 41,65), **exatamente onde está a porta do corredor**, sem que ela tenha entrado no ajuste.

**c) O que não fecha.** Nessa orientação, a porta fica na parede **leste** da sala, virada para leste. Mas a esfera 33 está no fim de um corredor norte-sul e vê a porta de frente, ao sul. A posição bate; a orientação da porta, não. Além disso, o recanto das estantes (u −13,76 a −9,26, v 39,5 a 41,65) invadiria a "sala da porta escura" e o próprio corredor do laboratório.

**Decisão:** voltei o laboratório e as esferas 33 e 34 ao estado anterior. Mudar o rumo sem fechar a porta quebraria o corredor e o teste de caminhada. **Fica registrado como o problema em aberto mais importante:** a solução exige saber se a porta do laboratório é de frente para o corredor ou na lateral dele. A melhor pista que falta é o próprio usuário, ou uma foto do corredor do laboratório olhando para o norte.

**Ferramenta medida, sem uso no modelo:** um ajuste de pose pelas bordas de janelas vistas de dois lados de uma parede. Fica no registro desta seção.

**2. Paredes de foto que restavam perto do pátio:**

- **Passagem atrás do portal (parede u = 5,625):** elevação a 120 px/m da esfera 10. Barra cinza até 0,95 m, mural azul com moldura de madeira (v −28,1 a −26,52, de 1,19 a 2,32 m) e placa de saída. O letreiro ROGACIONISTA acima do mural sai cortado na foto e não foi modelado.
- **Parede sul do corredor oeste:** as esferas 15 e 17 a veem de raspão, sem detalhe legível. Ficou parede lisa com barra e um vão escuro tratado como porta, **estimado**.
- **Fundo do canto noroeste (v = −30):** **mantido como foto.** Não é uma parede, é o que se vê ao fundo; as elevações das esferas 13 e 45 mostram colunas e guarda-corpo em profundidades diferentes.

**3. Capela (esfera 18): ambiente novo.**

- **Posição:** pelo vidro S_cap (u 6,17 a 8,01), que já estava medido do pátio, e pela faixa tátil do pátio. Vista pela porta da capela, a faixa cai a 0,15 m da posição modelada. A pose fica em (7,09; 1,25), rumo 173,1. A inclinação da foto foi medida para esta e para as demais esferas sem pose (19 a 24, 52, 54 a 59).
- **Medidas:** pela planta do piso de madeira, a capela tem 2,25 × 4,07 m (u 5,95 a 8,2; v −0,45 a 3,62). As 3 paredes foram retificadas.
- **Peças:**
    - crucifixo;
    - interruptor;
    - 2 prateleiras com santos;
    - mesa redonda com estante e bíblia;
    - imagem de Maria;
    - 4 bancos vermelhos de 0,5 m;
    - folhas de vidro abertas para dentro;
    - o mural "Aprendei de mim", retificado da esfera 18 como imagem plana.
- **Estimado:** o forro em arcos, simplificado para plano a 3 m.

**Caminhada e auditoria.** Agora são **49 ligações**, com a nova 16–18, sem falha; 13 seguem sem pose. Auditoria da capela: 1,20°. Mediana das 30 esferas: 0,59°.

**Ainda sem modelo:**

- auditório (19, 20);
- foyer (21);
- salão (23, 24);
- andar de cima ao sul (52, 54 a 59).

Para cada um, o primeiro passo é a pose: a ligação de cada esfera com uma vizinha já posicionada (16–21, 53–52) e uma peça visível das duas.

### Laboratório refeito: o rumo da esfera 34 estava errado em 87°

**O que o usuário informou.** A porta do laboratório fica no fim do corredor estreito, de frente.

**O que faltava na análise anterior.** Vista de dentro, a porta aparece **na parede norte, junto ao canto nordeste**, e não na parede leste. Com o rumo ajustado pelas janelas (351,75°), a porta cai em (−8,42; 41,82). A parede leste, onde está o quadro, fica em u = −7,9, então a porta está 0,5 m a oeste do canto, na parede norte. Isso coincide com a porta do corredor (u −8,77 a −8,06). A largura aparente de 16° confere melhor com a porta vista quase de frente nessa parede. Na rodada anterior eu tinha lido a porta na elevação da parede leste, onde ela aparece projetada e deformada.

**Tudo fecha agora:**

| Conferência | Resultado |
|---|---|
| 3 janelas da sala × 3 janelas com grade do corredor (esfera 38) | 6 bordas a até 0,18 m |
| Porta vista de dentro × porta do corredor | coincide (não entrou no ajuste) |
| Porta no fim do corredor, de frente | confirma o usuário e a esfera 33 |
| Vista da esfera 33 pela porta: janelinha e esqueleto a cerca de 7 m | parede sul em 46,9 |
| Parede leste da sala | u = −7,9, junto à parede oeste do ginásio (−7,8) |
| Recanto de estantes (u −13,76 a −9,4) | encosta na parede oeste do corredor do laboratório |
| Rumo | 351,75°, contra 353° do Google; **a minha correção de 88° estava errada** (o rejunte só dá o rumo módulo 90°, e eu escolhi pelas bancadas) |

**Como ficou:**

- **Esfera 34:** (−10,9; 43,51), rumo 351,75°.
- **Esfera 33:** volta para v = 40,18 (o valor original era 40,1), 1,47 m antes da porta.
- **Sala:** 6,65 × 5,1 m (u −14,55 a −7,9; v 41,8 a 46,9), mais o recanto de estantes ao norte (v 39,5 a 41,8; forro a 2,6 m), 44,2 m² no total.
- **Vizinhos:** a "sala da porta escura" encurta para v 35,85 a 39,35. Entre a parede sul (46,9) e o pátio coberto (48,3) sobra uma faixa de 1,2 m sem foto, para onde olham as janelas da parede sul; pode ser poço de luz, **inferido**.
- **As paredes deixam de ser foto.** Peças pelas elevações com a pose nova:
    - **oeste:** as 3 janelas, a capela de exaustão, o armário de vidro, a estufa e o armário marrom;
    - **recanto:** estantes brancas, pia e armário cinza;
    - **leste:** o quadro branco;
    - **sul:** 2 janelas com veneziana e grade, a janelinha alta, o ventilador, o extintor e a bancada.
- **Bancadas:** convertidas da planta antiga para a pose nova.
- **Ficou de fora:** cartazes e modelos anatômicos; o forro em arcos ficou plano.

**Conferência.** Na auditoria, a renderização da esfera 34 mostra porta, quadro, estantes, janelas e bancadas nos lugares da foto. Nota: 1,03°, contra 0,69° quando as paredes eram a própria foto. Na esfera 33, as paredes do corredor e a porta coincidem na sobreposição, mas a nota é alta (2,9°): o corredor tem paredes lisas, quase sem arestas na foto, e as arestas do modelo no encontro com o forro ficam sem par. A caminhada passa nas 49 ligações. Mediana das 30 esferas: 0,59°.

### Mezanino conferido; foyer da estátua e corredor amarelo (esferas 16 e 21)

**Mezanino.** Rodei o detector de furos (`furos.py`) nas esferas 39 a 51. Ele marca os pontos onde a renderização do modelo mostra o fundo e a foto mostra outra coisa que não é céu.

| Esferas | Furos | Leitura |
|---|---|---|
| 39, 40, 42, 45, 50, 51 | 0% | sem furo |
| 41, 43, 44, 46, 47, 48 | 0,02 a 0,25% | vista para fora pelas portas de vidro e pelo fim do corredor, fora do lote |
| 49 (patamar da passarela) | 4,2% → 3,9% | quase tudo é céu atrás da tela da passarela (a tela tira a cor de céu da foto) e a paisagem a oeste; **havia um furo real** em az 64, el −20 |

**O furo da esfera 49.** A foto mostra a face branca ao sul da rampa contínua do chão ao telhado (az 25 a 57). No modelo havia um vão de 2,5 a 3,6 m nessa face, entre u = −14,7 e −13,1 (v = −0,4), por onde se via o céu. Fechei a faixa. O furo sumiu, e a nota da 49 ficou igual (0,69°).

**Foyer da estátua: esfera 21 posicionada.** O foyer fica no fim do corredor amarelo que sai do corredor do térreo entre a capela e o banheiro feminino. Antes, a esfera 21 não tinha pose, e o vão S_c era só uma foto.

- **Rumo:** 173,1°, a mesma convenção da esfera 18. Com ele, o eixo do corredor cai exatamente em az 180, e as paredes do piso retificado saem alinhadas aos eixos do prédio.
- **Planta (piso retificado da 21, câmera a 1,75 m):** parede norte em v = 8,51; oeste e leste a 2,5 m e 2,09 m do eixo; duas paredes diagonais até a boca do nicho (1,19 m de largura, em v = 12,82). As quatro quinas previstas caem nas quinas da foto (az 74, 113, −117 e −71).
- **Conferência de escala:** a base das duas portas corta-fogo cai em z ≈ 0 (−0,05 e +0,05). As duas janelas das diagonais dão o mesmo tamanho, 1,25 × 1,4 m, de 0,5–0,6 a 2,0 m.
- **Distância desde a esfera 16.** O corredor tem uma rampa com 11 a 12 faixas antiderrapantes perto do foyer. Da 21, as faixas estão a 0,21 m umas das outras, com a mais próxima a 1,52 m (resíduo de 1 cm). A inclinação não sai da 21 sozinha: de 0 a 12% dão resíduos parecidos.
    - O começo da rampa cai em v ≈ 5,8 pela 16 (piso ainda no nível dela) e em 5,72 pela 21.
    - A base do pedestal e a borda do foyer, vistas da 16, contra as distâncias medidas da 21, dão **desnível de 0,35 m** (0,24 a 0,41 conforme a leitura), com o foyer mais alto.
    - **Confirmação independente:** a verga da boca do corredor fica a 2,33 m vista da 16 e a 0,35 + 2,03 = 2,38 m vista da 21.
- **Pose final:** (9,08; 9,55), câmera a 2,10 m (piso do foyer a 0,35 m).

**Peças novas:**

| Peça | Situação |
|---|---|
| Corredor amarelo (v −0,45 a 6,35, teto a 2,35 m) | medida |
| Rampa de 0,35 m com faixas (v 5,75 a 8,1; cerca de 15%, alta, ±0,1 m) | estimada |
| Vestíbulo com grades brancas dos dois lados (o que fica atrás das grades não foi visto) | estimada |
| Foyer: paredes, porta simples a oeste (1,0 × 2,05 m), porta dupla a leste (1,61 × 2,0 m), janelas escuras, hidrante, rodapé preto, piso de granilite | medida |
| Nicho: faixas de LED nas quinas, painel de madeira a 1,16 m, pedestal de 0,66 m, estátua (simplificada) e vaso | estimada |
| Cobertura translúcida em abóbada e hastes radiais a partir do anel | inferida |

- **Vão S_c aberto:** deixou de ser foto. A verga ficou a 2,35 m, e o batente azul saiu, porque a foto da 16 não mostra batente.
- **Ilegível:** nas duas janelas escuras aparece uma figura de estátua. Pode ser reflexo da estátua do nicho ou objeto atrás do vidro, então os vidros ficaram escuros e sem nada atrás.
- **Ficaram de fora:** as bolas de flores penduradas e a porta na parede oeste do corredor (vista da 21, sem medida).

**Conflito em aberto: largura do corredor.**

| Fonte | Largura | Faces |
|---|---|---|
| Esfera 16 (piso retificado) | 1,66 m | oeste em 8,12 |
| Esfera 21 | 1,55 m | oeste em 8,2 |
| Vão S_c, esfera 13 | 1,53 m | 8,38 a 9,91 |
| Capela (esfera 18) e banheiro feminino | — | parede leste da capela de 8,2 a 8,35; parede do banheiro em 9,85 |

Adotei as paredes da capela e do banheiro como paredes comuns: corredor de 8,35 a 9,85, com 1,50 m. Com isso, a 21 fica 0,13 m a leste da leitura pela 16. A diferença de 0,1 a 0,2 m entre as esferas 16, 18 e 21 fica registrada.

**Conferência.** Da esfera 16, a renderização mostra o corredor, a rampa, a boca do foyer, a janela e a estátua nos lugares da foto. A boca e a base do pedestal ficam a menos de 0,5° (a quina da capela ainda está a cerca de 3°, ou 0,1 m). Notas: esfera 21 com 0,49° na primeira rodada, sem ajuste (du = dv = 0); esfera 16 com 0,52°, igual a antes. A caminhada passa a testar a ligação 16–21. Caminhada: 50 ligações passam (eram 49), nenhuma falha. Mediana das 30 esferas da lista fixa: 0,59°, sem mudança. Total: 324 peças (247 medidas, 51 estimadas, 26 inferidas).

### Auditório (esferas 19 e 20)

**Esfera 20: pela porta dupla.** A esfera 20 fica logo depois da porta dupla leste do foyer. Pelo vão ela vê o foyer inteiro: a porta oeste ao fundo, a janela da diagonal sudoeste, o hidrante da parede norte e as grades do vestíbulo. Usei 8 pontos já medidos pela 21: as quinas do vão, as 4 quinas da porta oeste e o hidrante.

- **Pose:** (12,50; 9,55), câmera a 2,10 m (piso do auditório a 0,35 m, igual ao foyer), rumo 78,55.
- **Ajuste:** resíduo de 0,37°, desvio de 1,5 cm em planta e 0,28° no rumo.
- **Porta:** na foto da 20 a porta dupla está aberta (folha norte a cerca de 35°, folha sul encostada); na foto da 21, fechada. O modelo segue a 20, para a ligação 20–21 passar.

**Esfera 19: v e rumo se compensam.** No primeiro ajuste usei a porta dupla, a janela sudeste do foyer e o hidrante. Deu (21,31; 12,83), com resíduo de 0,18°. Mas esse resultado punha o palco e os símbolos de cadeirante do piso cerca de 0,9 m ao sul da leitura da 20. O motivo: vistas de 10 m, essas peças quase não separam v do rumo. Forçar v = 11,9 custava só 0,06° a mais de resíduo.

**Ajuste conjunto.** Juntei 4 símbolos de cadeirante, vistos pelas duas esferas, como pontos de posição desconhecida no piso da frente, de altura também desconhecida.

- **Pose da 19:** (21,33; 12,46), câmera a 2,44 m, rumo 355,14.
- **Qualidade:** resíduo de 0,15° em tudo; desvio de 3 cm em v e 0,15° no rumo.
- **Piso da frente:** a 0,26 m (±0,02).
- **Símbolos:** 0,88 m de eixo a eixo em cada par (vagas de cadeira de rodas).
- **Câmera alta:** a câmera fica a 2,18 m acima do piso da frente. Ou o tripé estava mais alto, ou a esfera está num degrau da plateia (com degraus de 0,15 m, cerca de 0,6 m): **não resolvido**.

**Achado sobre o foyer.** Pela janela sudeste do foyer, a esfera 19 vê a estátua do nicho. Logo, essa janela é um vidro entre o foyer e o auditório, e a figura de estátua que a 21 vê nos vidros fica explicada para essa janela. A janela sudoeste continua ilegível.

**Medidas pelas duas esferas:**

| Peça | Pela 19 | Pela 20 | Adotado |
|---|---|---|---|
| Frente do palco | v = 8,97 | 8,8 a 9,0 | 8,95 |
| Fundo do palco | 6,48 | 6,3 a 6,7 (cerca de 2° de desvio) | 6,45 |
| Topo do palco | 0,76 m | (3 degraus de cerca de 0,14 m) | 0,76 |
| Porta de emergência (fundo do palco) | triangulada | | (30,0; 6,39) |
| Quina leste do palco | triangulada | | (31,1; 6,42) |
| Relógio na parede do fundo | triangulado | | (21,40; 17,28) |
| Quina sudoeste | triangulada | | (9,82; 17,09) |
| Parede de madeira na ponta oeste do palco | triangulada | | diagonal de (13,49; 8,44) a (15,79; 6,93), com porta da coxia |
| Hidrante da entrada | (12,49; 8,44) | (12,48; 8,44) | igual |

- **Parede oeste:** em u = 9,8, do nicho até o fundo. Ela encosta na parede leste do nicho (9,75), o que fecha com o foyer.
- **Cadastro do GDF:** põe a face norte do prédio em v = 8,02 no trecho leste, mas o fundo do palco medido fica em 6,45. O cadastro já errava 3 m na face oeste deste prédio, então não serviu de prova.
- **Peças cortadas:** a segunda pele leste (inferida por simetria), o forro do corredor leste e o piso a leste iam até v = 9,55 e atravessavam o palco; agora terminam em v = 6,3. O fecho sul da cobertura, que descia a 3,0 m em v = 9,55 e cortava o foyer e o auditório, agora começa a 5,4 m.

**Peças novas:**

| Peça | Situação |
|---|---|
| Paredes do auditório, palco, escada de 3 degraus, porta de emergência, hidrante, relógio, símbolos de cadeirante | medida |
| Plateia: 7 degraus de 0,15 m a partir de v = 11, corredor central de 1,6 m, cadeiras em blocos com cores sorteadas (não contadas) | estimada |
| Forro plano a 4,5 m com sanca e LED a 3,9 m (o topo da parede do fundo lê cerca de 3,9 m); grade de luz e tela simplificadas | inferida |

**Conferência.** A caminhada passa em 52 ligações, com nenhuma falha; 19–20 e 20–21 entram no teste. Notas: esfera 19 com 0,86°; esfera 20 com 0,86°. A esfera 21 fica em 0,52°, mas os setores que olham para a janela sudeste e para a porta dupla pioram: na foto da 21 o auditório está escuro e a porta, fechada. Mediana das 30 esferas da lista fixa: 0,59°. Total: 328 peças (249 medidas, 52 estimadas, 27 inferidas).

**Próxima área: o salão (esferas 23 e 24).** A pose da 23 já foi medida, mas ainda não entrou no modelo: (4,89; 9,97), câmera a 2,13 m (piso a 0,38), rumo 83,56, por 6 pontos das portas do foyer vistos pela porta oeste aberta, com resíduo de 0,45°. A verga da porta dupla sai cerca de 0,1 m abaixo da leitura da 21. Na planta retificada da 23, a parede leste do salão é a face externa da parede oeste do foyer (u ≈ 6,4 a 6,6, contra 6,43), e a parede sul fica em v ≈ 17,4, alinhada com o fundo do auditório (17,2).

### Salão a oeste do foyer (esferas 23 e 24)

**Esfera 23: pela porta oeste do foyer.** A porta está aberta na foto. Por ela a esfera 23 vê a porta dupla leste do foyer, fechada nessa foto, e a grade do vestíbulo.

- **Pontos:** 6 pontos das duas portas, já medidas pela 21.
- **Pose:** (4,89; 9,97), câmera a 2,13 m (piso a 0,38, praticamente no nível do foyer), rumo 83,56.
- **Ajuste:** resíduo de 0,45°. A verga da porta dupla sai cerca de 0,1 m abaixo da leitura da 21.

**Esfera 24: pelos pilares.** A 23 vê dois pilares de 0,6 m. Pela base deles, os centros ficam em (1,27; 14,58) e (1,30; 10,73), a 3,85 m um do outro. A 24 vê um pilar a 2,7 m e o outro a 4,7 m, com 55° entre eles.

- **Distância entre os pilares:** pela lei dos cossenos, 3,85 m, a mesma da 23.
- **Pose:** (3,97; 14,58), rumo 263,1, câmera a 2,13 m.

| Conferência da pose da 24 | Previsto | Lido |
|---|---|---|
| Bordas do pilar próximo | ±7,1° | ±7,25° |
| Bordas do pilar distante | 50,1° e 60,3° | 50,5° e 60,5° |
| Batentes da porta oeste do foyer | 114,8° e 119,6° | 115,2° e 119,7° |

**A parede da janela (norte).** As leituras pareciam contraditórias. Na planta retificada da 23 havia uma linha em v = 5,63, e o vidro terminava em az −50, longe da quina esperada. Resolvi olhando a parede de frente pela 24:

- **Pela 24:** base em v = 8,48, peitoril a 1,14 m do piso e topo do vidro a 2,56 m.
- **Pela 23:** com esse peitoril, a parede fica em 8,58. É a linha da parede norte do foyer (8,51).
- **Quina com a parede leste:** em u = 6,43 vista da 24, e no az −50 da 23. Fecha com a face externa do foyer.
- **A linha em v = 5,63:** é a base da parede do outro lado de um poço de luz, vista por cima do peitoril. A 23 enxerga o piso além de v ≈ 6,0.

**Medidas:**

| Peça | Medida | Fonte |
|---|---|---|
| Parede sul | v = 17,45 | 17,49 pela 24 e 17,4 pela 23; alinhada com o fundo do auditório (17,2 + parede) |
| Parede oeste com arandelas | u ≈ −2,35 | base a 6,5–6,7 m da 24 |
| Recuo com porta azul | u ≈ −2,9, v 9,1 a 9,9 | esfera 24 |
| Janelas da parede norte | u −2,89 a −0,93 e 0,54 a 6,43 (montante em 1,71) | esfera 24 |
| Forro principal | 3,8 m | esfera 24, acima do ar-condicionado |
| Trecho oeste | forro rebaixado a 2,65 m | altura da viga |
| Viga sobre os pilares e mural | z 2,65 a 3,24; v 10,47 a 16,57 | bordas na 24 |
| Tela de projeção | u = 9,64 (face oeste da parede do auditório), v 14,6 a 17,1, de 1,52 a 3,7 m | a 24 a vê de frente; a 23 em az 42–56, como previsto |

O mural "MESSINA ▸ ITÁLIA – TERRA NATAL DE SANTO ANÍBAL" fica na face leste da viga. Foi retificado da 24 como imagem plana, igual ao mural da capela.

**As janelas do foyer não são mais ilegíveis.** As duas são de vidro transparente:

- a sudeste dá para o auditório: a 19 vê por ela a estátua do nicho;
- a sudoeste dá para o salão: a 24 vê por ela a porta dupla vermelha do foyer.

Na foto da 21 os dois ambientes estavam escuros. A figura de estátua nos vidros deve ser reflexo da estátua do nicho, mas isso não foi conferido.

**Situação das peças:**

| Peça | Situação |
|---|---|
| Salão, pilares, mural | medida |
| Palco baixo e tela | estimada (altura do palco suposta) |
| Poço de luz atrás da janela (piso, parede de concreto com faixa de azulejo; laterais e janelas do outro lado não medidas; paredes só até o forro do térreo) | inferida |
| Móveis (carteiras, mesas, quadro branco, ventilador, quadros com fotos) | não modelados |

A porta oeste do foyer foi aberta no modelo, como está na foto da 23.

**Conferência.** Notas na primeira rodada, sem ajuste: esfera 23 com 0,69°; esfera 24 com 0,69°. A caminhada passa em 54 ligações, com nenhuma falha; 21–23 e 23–24 entram no teste.

**Erro meu, corrigido.** Na primeira rodada completa, a mediana subiu para 0,665°. A causa era a parede de concreto do poço, que eu tinha subido até 7,6 m: ela atravessava a sala do andar de cima (esfera 50), que fica em parte sobre o poço. A foto da 50 mostra no lugar a parede sul da sala, com janelas. Com as paredes do poço limitadas ao forro do térreo, a esfera 50 volta de 0,665° para 0,52°, e a mediana volta a 0,59°. Isso também mostra que o poço não é aberto para o céu em toda a extensão.

A esfera 21 piora de 0,52° para 0,59°. Na foto dela as portas estão fechadas e os dois ambientes estão escuros atrás dos vidros. No modelo, as portas seguem as fotos de dentro (abertas) e os vidros são transparentes.

**O térreo desta ala está fechado.** Falta a ala sul do andar de cima (esferas 52 e 54 a 59). Mediana das 30 esferas da lista fixa: 0,59°. Total: 334 peças (252 medidas, 53 estimadas, 29 inferidas).

### Ala sul do andar de cima (esferas 52 e 54 a 58)

**Onde fica.** Do corredor oeste de cima (esfera 53), uma passagem leva para leste até o hall da escada da gaiola azul (esfera 52). Do hall sai, para o sul, um corredor estreito encostado na parede oeste do ginásio:

- a oeste do corredor: salas com portas de vidro (música e informática), com janelas foscas para o corredor oeste;
- a leste: venezianas escuras, que são as janelas altas do ginásio.

As posições antigas do site para essas esferas eram grosseiras; a 56 e a 58 cairiam dentro do ginásio.

**Esfera 52.** Pela 53, a passagem tem 2,75 m de largura entre o guarda-corpo do vão da escada e a parede sul, e a gaiola aparece a cerca de 8,3 m. Pela 52, a mureta azulejada das janelas oeste (1,21 m, medida pela 53) dá a altura da câmera: cerca de 2,03 m acima do piso, num tripé mais alto, como na 19.

- **Pose:** cerca de (−8,0; 16,5), câmera a 5,40 m, rumo 344.
- **Rumo:** pelo quadrado vermelho do piso e pelo corredor sul, que saem alinhados aos eixos.

**Esferas 54, 56 e 58: ao longo do corredor pelos quadrados dos hidrantes.** Retifiquei o piso do corredor por cada esfera e casei os quadrados vermelhos dos hidrantes:

| Par | Quadrados | Resultado |
|---|---|---|
| 54 ↔ 56 | 3 quadrados; espaçamentos 6,55/7,55 contra 6,55/7,75 | 56 a 4,7 m da 54 (±0,1) |
| 56 ↔ 58 | 1 quadrado | 58 a 9,17 m da 56 |
| 52 ↔ 54 | 1 quadrado | 54 a 12,15 m da 52 |

Os rumos saem dos pontos de fuga do corredor. A largura sai de 1,4 a 1,75 m nas plantas retificadas.

**Conferência independente pelo ginásio.** A parede alta do ginásio vai de u = −8,0 a −7,8. A face do corredor fica em −8,0, e a largura em 1,45 m, contra 1,4 pela 54. As venezianas vistas do corredor são as mesmas janelas da parede oeste do ginásio, medidas pelas esferas 29 e 30. As do corredor caíam 0,38 m ao norte das do ginásio, e corrigi isso nas esferas 54, 55, 56 e 58.

- **Resíduo em aberto:** na 56 ainda sobra cerca de 0,5 m. Isso conflita com o espaçamento dos hidrantes. Ou a posição das janelas pelo lado do ginásio tem esse erro, ou as venezianas não coincidem exatamente com os caixilhos vistos do ginásio.
- **Antes da correção:** a face do corredor ficava dentro da parede do ginásio, e a renderização mostrava o bege do ginásio no lugar da parede branca.

**Poses:**

| Esfera | Posição (u; v) | Rumo | Câmera |
|---|---|---|---|
| 54 | (−8,72; 29,03) | 81,35 | 5,12 m |
| 56 | (−8,72; 33,78) | 263,1 | 5,12 m |
| 58 | (−8,72; 42,95) | 87,6 | 5,12 m |
| 55 (sala de música) | (−13,13; 29,03) | 358,1 | 5,12 m |

A 55 foi posta pelas distâncias às paredes da sala: violões a 3,0 m, quadro a 2,7 m, porta de vidro a 3,63 m, na frente da porta vista pela 54.

**Salas:**

| Sala | Limites | Como | Situação |
|---|---|---|---|
| Música (forro azul-turquesa) | v 26,0 a 31,7 | pela 55 e pela 54 | medida |
| Laboratório de informática | de 31,7 até o fim sul do corredor (porta escura em v ≈ 45,8) | fundo pelas janelas foscas vistas da 56: com peitoril de 1,1 m suposto, a parede fica a 5,45 m, em u ≈ −14,1; a primeira leitura, de 9,5 m, estava errada | estimada |
| Trecho entre o hall e a música | — | nunca fotografado por dentro | inferido |

As salas ocupam a faixa entre o corredor (u = −9,45) e a parede leste do corredor oeste (u = −14,5).

**Peça antiga removida.** Uma parede em u = −11,7, de uma rodada anterior, fechava a passagem da 53. A 53 vê a passagem seguir até a gaiola da escada, então a parede saiu, e a ligação 52–53 passa.

**Conferência.** A caminhada passa nas 59 ligações, com nenhuma falha. Notas:

| Esfera | Nota |
|---|---|
| 52 | 1,33° (a gaiola e a escada não foram modeladas) |
| 54 | 1,89° |
| 55 | 2,75° |
| 56 | 1,26° |
| 58 | 2,26° |

São mais altas que no resto, porque as salas estão sem móveis, o forro do corredor está sem as sancas e há o resíduo das venezianas. As esferas 57 e 59 (dentro do laboratório) seguem sem pose.

**Ficou de fora:** gaiola azul e escada da 52, vão da escada ao norte da passagem, móveis das salas (computadores, violões, cadeiras), divisões internas do laboratório e sancas do forro. Mediana das 30 esferas da lista fixa: 0,59°, sem mudança (a esfera 53, vizinha, segue com 0,52°). Total: 339 peças (254 medidas, 55 estimadas, 30 inferidas).

### Laboratório de informática por dentro (esferas 57 e 59) e gaiola da escada (52)

**Esfera 57.** A planta retificada enganava: as bancadas cheias de computadores pareciam paredes. Pela planta, a sala sairia com cerca de 8 m de largura, até a fachada. Mas a esfera 53 vê o corredor oeste de cima (cantina, mesas, balcão) seguir até v ≈ 42–44, então o laboratório não pode chegar à fachada.

Refiz a conta pelas bases das paredes vistas da 57:

- porta de vidro do corredor a 2,9 m;
- peitoril das janelas foscas a cerca de 2,05 m (com 1,1 m de altura suposta);
- largura de 4,95 m, contra 4,9 do modelo;
- pose: (−12,5; 36,8), rumo 333 (as fileiras de bancadas saem alinhadas aos eixos), pelo batente norte da porta do laboratório (az 57,1).

**Divisória com janela interna.** Na esfera 58, o vidro do lado oeste do corredor se divide na própria esfera, com uma sala de cada lado, e na sala sul se vê uma janela interna. A 59 vê uma parede com porta de vidro (SAÍDA), janela interna para outra sala com computadores e uma porta branca. Pus a divisória em v ≈ 42,95, com janela de 1,8 m entre 1,2 e 1,85 m do piso (estimada).

**Esfera 59: resolvida na mesma rodada.** Eu tinha deixado a 59 sem pose por um rumo ambíguo, e a ambiguidade vinha de uma suposição minha: a de que a outra sala ficava do mesmo lado da 57. A 59 fica no laboratório norte, perto da divisória, e olha para o sul. Assim tudo fecha:

- a janela interna e a porta branca ficam na divisória;
- as portas de vidro (SAÍDA) ficam a sudeste, no trecho de vidro do corredor entre v 41,6 e 42,95, visto pela 58;
- as janelas foscas ficam a oeste;
- o quadro branco fica na parede do corredor, por volta de v 36,9.

**Pose da 59:** (−12,5; 39,3), rumo 175,6.

- **Em v:** pela base da divisória, a 3,65 m.
- **Em u:** pela porta branca da divisória, que só cabe antes da parede oeste (u = −14,5) com a esfera em u ≈ −12,5.
- **Divisória, com a 59 de frente:** janela interna de u −13,48 a −11,17, entre 1,04 e 1,75 m do piso; porta branca de −14,4 a −13,6. A divisória passa a medida.

Com isso, todas as esferas do passeio têm pose: a caminhada passa em todas as 62 ligações, com nenhuma falha e nenhuma pendente. Nota da 59: 1,72° (laboratório sem bancadas).

**Gaiola azul da escada (esfera 52).** Pela 52, com a câmera a 2,03 m:

- base das grades a el −48 em az 90, logo a 1,8 m (u ≈ −6,2);
- pontas em az 22 e 153, logo de v 11,7 a 18,7;
- topo a cerca de 3,4 m do piso.

Modelei a grade de barras e o piso do hall. A nota da 52 caiu de 1,33° para 0,69°.

**Ficam faltando:**

- a escada que sobe dentro da gaiola e a que desce ao norte do hall;
- a parede com veneziana azul e extintor (a 53 e a 52 a veem, mas as duas leituras não fecham num plano);
- o vão da escada, que aparece como céu na renderização da 52.

**Conferência.** A caminhada passa em 60 ligações, com nenhuma falha (56–57 entrou). Notas: esfera 57 com 2,2° (laboratório vazio no modelo, sem bancadas nem computadores); esfera 52 com 0,69°. Mediana das 30 esferas da lista fixa: 0,59°. Total: 341 peças (255 medidas, 56 estimadas, 30 inferidas).

### Bancadas do laboratório e a frente de vidro corrigida

**A primeira tentativa não fechava.** Retifiquei a planta no plano do tampo das bancadas (câmera 1,0 m acima dele), porque no plano do piso o que está acima dele sai deslocado para fora. As frentes saíram em:

- v 35,0 e 36,85, vistas da 57;
- v 37,9 e 39,7, vistas da 59.

Entre os dois corredores de cadeiras sobraria uma bancada de 0,25 m, e as bancadas duplas têm cerca de 1 m. Uma das poses estava errada.

**A causa: a porta do laboratório.** Eu tinha posto uma porta de 1,6 m (v 32,98 a 34,58). Pela 56, a frente de vidro vai de az −66,6 a +62,1 a 0,88 m, ou seja, de v 32,12 a 35,82: 3,7 m de painéis fixos e porta dupla. O batente que a 57 lê em az 57,1 é a ponta norte desse vidro, o que leva a 57 de v 36,8 para **36,0**.

**Resultado.** Com a pose nova, as bancadas fecham num padrão regular: três bancadas duplas de cerca de 1,05 m, a cada 2,9 m (33,95–35,0, 36,85–37,9 e 39,7–40,75), e cada esfera fica no corredor entre duas delas.

| Esfera | Nota antes | Nota depois |
|---|---|---|
| 57 | 2,4° | 0,99° |
| 59 | 1,72° | 0,69° |
| 56 | 1,26° | 1,89° |

**A piora da 56 é um conflito em aberto.** Pela frente de vidro, a 56 vê o laboratório continuar para o norte, com uma mesa, além da parede norte do modelo (v 31,73). Essa parede vem da parede sul da sala de música, a 2,7 m da 55. As duas leituras não fecham. Pode haver um vão entre as salas, ou a medida da 55 estar curta.

**Medida do conflito (rodada seguinte).** Pela 56, a quina noroeste do laboratório aparece em az 40,5, com a base a el −19,1. Com a câmera a 1,75 m, isso dá 5,05 m, ou seja, a parede norte em v ≈ 30,5. A parede sul da sala de música, pela 55, fica em 31,73. As duas salas se sobrepõem cerca de 1,2 m. As duas leituras dependem de poses fracas em v:

- **Esfera 55:** posta supondo que a porta de vidro fica bem em frente à 54.
- **Esfera 56:** tem o resíduo de 0,5 m das venezianas. Com ele corrigido, a parede iria para cerca de 31,0.

Não movi nenhuma parede; falta uma terceira leitura.

**Situação das peças.** As bancadas são estimadas: extensão em u de −14,2 a −10,6, pontas curvas simplificadas, um posto a cada 0,62 m de cada lado. Caminhada: 62 ligações, nenhuma falha. Mediana das 30 esferas da lista fixa: 0,59°. Total: 342 peças (255 medidas, 57 estimadas, 30 inferidas).

### Conferência no visualizador (Chrome) das áreas novas

Nas últimas rodadas eu conferia só pela auditoria. Ela renderiza o modelo aqui e o sobrepõe à foto, mas desenha os quadros de foto em cinza e não mostra o que o usuário vê. Voltei a abrir o visualizador no Chrome, no modo Modelo, pondo a câmera nas esferas novas: foyer, auditório, salão, capela, corredor de cima e laboratório. Achei dois erros que a auditoria não mostrava.

**1. Janelas de foto da Sala 05 dentro do palco.** Na parede do fundo do palco apareciam janelas com textura de foto. São da Sala 05, do térreo, ao sul do pátio, cujo interior nunca foi fotografado; o fundo de 7,0 m dela era suposto. Com 7,0 m, a parede do fundo da sala (v ≈ 6,8) e as janelas entravam 0,4 m no palco, cuja parede do fundo foi medida em v = 6,45 pelas esferas 19 e 20. O fundo passou para 6,5 m, e a parede da sala fica atrás da do palco.

**2. Murais com as cores trocadas.** A função que amostra a foto devolve as cores na ordem da imagem lida (azul, verde, vermelho), e o painel grava a imagem sem converter. Os outros caminhos do atlas convertem; os murais não. O mural da capela estava com o vermelho e o azul trocados desde a rodada em que entrou, e o de Messina, no salão, saiu com o céu laranja. Corrigi os dois: agora o manto do mural da capela é azul e vermelho, e o céu de Messina é azul, como nas fotos.

**Conferido e sem defeito:**

- foyer: vidros transparentes para o auditório e o salão, nicho e estátua;
- auditório: plateia, palco e grade de luz;
- salão: pilares (com rodapé preto, como nas fotos), mural, porta azul;
- corredor de cima: venezianas, portas de vidro, forro turquesa da sala de música;
- laboratório: bancadas e frente de vidro.

**Total:** 342 peças (255 medidas, 57 estimadas, 30 inferidas).

### Ala sul de cima: a âncora pelas janelas do ginásio (correção de 0,55 m)

**Terceira leitura do conflito entre a sala de música e o laboratório.** Pela 59, a parede norte do laboratório depende demais da posição lateral e do rumo da esfera: sai entre v 28,2 e 30,8. Não decide.

**A âncora melhor.** As venezianas que as esferas do corredor veem são as janelas da parede oeste do ginásio, medidas por duas esferas no ginásio. Como as esferas do corredor estão a 0,72 m da parede, cada borda de veneziana dá uma posição em v. A largura confere em todas (1,52 contra 1,46 m), o que confirma a distância de 0,72 m.

| Esfera | Venezianas vistas | Em relação às janelas do ginásio | Espaçamento interno (vista / ginásio) |
|---|---|---|---|
| 54 | 2 | ±0,1 m | 3,11 / 3,24 |
| 56 | 2 | 0,55 a 0,7 m ao norte | 4,27 / 4,43 |
| 58 | 1 | 0,55 m ao norte | — |

**Conclusão.** O erro estava na distância entre a 54 e a 56. Pelos quadrados de hidrante no piso retificado, ela dava 4,75 m. Pelas janelas, dá 5,3 m. O piso retificado depende da altura da câmera de cada esfera; as janelas não. Fiquei com as janelas.

**Correções (+0,55 m):**

| Esfera | Antes (v) | Agora (v) |
|---|---|---|
| 56 | 33,78 | 34,33 |
| 57 | 36,0 | 36,55 |
| 58 | 42,95 | 43,5 |
| 59 | 39,3 | 39,85 |

A 59 vai a 39,85 pela divisória. Deslocaram-se junto as peças medidas a partir dessas esferas: frente de vidro do laboratório (32,67 a 36,37), vitrine junto à 58, divisória (43,5), bancadas e fim do corredor (46,33).

**Resultado.**

| Esfera | Nota antes | Nota agora |
|---|---|---|
| 56 | 1,89° | 1,55° |
| 57 | 0,99° | 0,93° |
| 58 | 2,26° | 2,06° |
| 59 | 0,69° | 0,69° |

A caminhada passa nas 62 ligações.

**O conflito restante.** A parede norte do laboratório vista da 56 passa a v ≈ 31,05, e a parede sul da sala de música, pela 55, fica em 31,73. Sobra 0,7 m, contra 1,2 m antes. A 55 continua posta pela suposição de que a porta fica em frente à 54, e esse é o ponto mais fraco.

### Sala de música: a esfera 55 pela veneziana do corredor (conflito resolvido)

**O ponto fraco era a pose da 55.** Eu a tinha posto supondo que a porta de vidro da sala ficava bem em frente à esfera 54. Pela porta, porém, a 55 vê a veneziana do outro lado do corredor, que é uma das janelas da parede oeste do ginásio (v 28,27 a 29,76).

- **Bordas da veneziana:** az 84,9 e 100,8, a 5,08 m da parede.
- **Largura:** 1,45 m, contra 1,49 da janela do ginásio, o que confirma a distância e o rumo.
- **Pose nova:** a 55 fica em **v = 28,30** (antes 29,03). Em u, fica em −13,23, pela base da porta de vidro a 3,63 m.

**O conflito some.** As paredes da sala, medidas da 55, passam a ficar em:

- norte (violões): 25,30;
- sul (quadro branco): **31,0**.

A parede norte do laboratório, medida pela 56 depois da correção pelas janelas do ginásio, fica em **31,05**. As duas leituras independentes fecham a 5 cm. A parede comum fica em v = 31,0. O trecho sem foto ao norte termina em 25,30.

**Janelas foscas da sala.** Vistas da 55, as bordas ficam em az −126 e −56: 4 folhas de v 27,19 a 29,12, de 1,25 a 1,90 m do piso. Na primeira tentativa os caixilhos ficaram invisíveis, por um erro meu: a face da parede oeste voltada para as salas está em u = −14,35, e não em −14,5, porque a caixa da parede do corredor oeste vai de −14,5 a −14,35. As janelas do laboratório tinham o mesmo problema; corrigi as duas.

**Conferência.** Os setores da 55 que olham para as janelas caíram de cerca de 20° para cerca de 1°. Isso confirma a pose e as janelas por uma via independente. A nota da 55 vai de 2,92° para 2,38°. O que resta vem dos violões, do ventilador e do quadro branco, que não foram modelados.

### Esfera 33: portão escondido na parede e a porta escura

**A nota alta da 33 tinha uma causa real.** Antes eu a atribuía só às paredes lisas. Recortando a foto e a renderização lado a lado, apareceram duas diferenças:

1. **Portão azul de correr.** Na foto, o portão está aberto e encostado na face leste do corredor estreito, de az 182 a 193. No modelo, ele ficava em u = −7,89 a −7,85, dentro da parede leste (−8,02 a −7,87), e a 33 não o via. Pelas plantas retificadas das duas esferas, o pé do portão vai de v ≈ 35,9 (pela 31) a 37,1 (pela 33), em u ≈ −7,9 a −8,0. O portão agora fica na face do corredor, com as barras.
2. **Posição da 33 em v.** Na planta retificada da 33, o piso cerâmico do laboratório começa 1,33 m ao sul da câmera. A soleira fica na face da parede, em 41,65. A 33 vai de 40,18 para **40,32**. A largura angular da porta (33° na foto, contra 27,5° no modelo) também pede a esfera mais perto.

**Resultado.** A nota da 33 vai de 2,71° para **1,73°**, e a da 31 fica em 0,34°. Os setores que restam altos (az 40 a 125 e −150 a −40) olham para as paredes azulejadas a 0,6 m. As juntas dos azulejos geram arestas que não existem no modelo, o que é limitação da medida, não erro de peça.

**Porta escura: em aberto.**

| Esfera | Leitura | Posição |
|---|---|---|
| 31 | azimute com a parede em u = −9,25 | v 37,85 a 38,75 (a do modelo) |
| 31 | pé no piso retificado | u ≈ −9,5, a partir de v ≈ 38,6 |
| 33 | parede sem porta | v 37,85 a 38,75 (az 161 a 170) |
| 33 | faixa escura (az 172 a 174) | v ≈ 35,4 a 36,6 |

**Resolvida na rodada seguinte, com ±0,3 m:** lidos pela distância (cantos de baixo da faixa escura na 31, el −29,4 e −25,2), e não pelo azimute com a parede suposta, os cantos ficam em v 36,23 a 36,86. Com a porta em 36,1 a 36,95, a 33 a vê em az 175 a 177, a 2 a 3° da foto, e a parede lisa de az 161 a 170 fica livre. A leitura antiga usava o azimute contra uma parede em −9,25, mas a planta retificada da 31 põe a parede em −8,98, e isso empurrava a porta 1,5 m para o sul. O que segue é o registro anterior. As duas leituras não fecham. As plantas retificadas também põem as paredes do corredor em lugares diferentes: a face oeste em −8,98 pela 31 e −9,38 pela 33, e a largura em 1,13 contra 1,21 m. A diferença é de cerca de 0,35 m em u entre as duas poses, nesse corredor. O modelo fica com as paredes em −9,25 e −8,02 (largura de 1,23 pelo rodapé) e com a porta como estava, marcada como pendência.

### Hall da esfera 52: guarda-corpo, degraus e o que a parede cheia escondia

**Erro meu, da rodada anterior.** Eu tinha fechado o lado norte da passagem entre as esferas 53 e 52 (v = 15,55, de u −14,5 a −9,0) com uma parede cheia até o forro. Essa parede tampava duas coisas: a chegada da escada metálica azul, que desce para o recuo de pé-direito duplo (peças já existentes, das esferas 22 e 53), e o guarda-corpo. As fotos mostram:

- **Esfera 53 (planta retificada):** guarda-corpo azul de cerca de 1 m em v ≈ 15,5. Atrás dele, a escada desce; o corrimão desce em az −125 a −115.
- **Esfera 52:** 3 degraus com faixas antiderrapantes descendo para oeste junto à parede norte do hall (az −58 a −28); no pé deles, um patamar com porta de vidro (az −60 a −50) na parede do recuo (u = −11,45).

**Como ficou:**

| Peça | Situação |
|---|---|
| Guarda-corpo azul (v = 15,5, de −11,45 a −9,6) | medida |
| 3 degraus de 0,27 × 0,175 m (espelho suposto) | estimada |
| Patamar e porta de vidro | estimada |
| Parede norte do hall em v ≈ 14,1 | medida |

**Detalhes da parede norte do hall:**

- **Posição:** base a el −40,5 na direção norte, com a câmera a 2,03 m.
- **Veneziana azul:** de u −11,1 a −9,12, entre 1,02 e 2,03 m.
- **Quina com o recuo:** em az −47, ou seja u = −11,57. Confere com a parede do recuo, em −11,45.
- **Quadrado vermelho e amarelo no piso:** 1,1 m de lado, centrado em (−8,3; 14,8).

**Buraco no piso.** O piso do hall não cobria a faixa junto à parede norte, e a renderização mostrava céu ali. A faixa agora está coberta.

**Janela azul no alto do recuo.** Vista da 53 em az −133 a −125 e el −10 a −2, no plano u = −11,45, ela fica em v 11,5 a 12,9 e z 3,85 a 4,8. O modelo a tinha em v 8,8 a 10,6 e z 4,2 a 5,3, e foi corrigida.

**Conferência.**

- **Esfera 52:** nota de 0,69°, a mesma de antes. Na sobreposição, a veneziana passou de 8° para menos de 1° de diferença e o quadrado, de 25° para cerca de 2°.
- **Esferas 53, 22 e 17:** notas sem mudança.
- **Caminhada:** passa nas 62 ligações.

**Pendente:** a escada que sobe dentro da gaiola continua sem degraus. A gaiola foi modelada só como grade.

**Total:** 343 peças (255 medidas, 58 estimadas, 30 inferidas).

### Gaiola da escada e canto sudeste do hall: céu visível no Chrome

No Chrome, olhando da esfera 52 para leste e sudeste, apareciam céu e o telhado do ginásio onde a foto mostra a escada azul, paredes brancas e uma porta. A auditoria só mostrava esses trechos como setores ruins. Havia três buracos:

1. **A leste da grade da gaiola**, onde não havia nada. A 52 vê ali a escada subindo para o sul (az 40 a 80), a escada vista por baixo (az 85 a 125) e paredes brancas.
2. **Na ponta sul da gaiola** (v = 18,7).
3. **No canto sudeste do hall**, entre o fim do corredor (v 17,3) e a parede norte do ginásio (18,7), a leste de u = −8,0. A foto mostra piso contínuo e uma porta azul com vidro, aberta, junto à gaiola (base do batente a el −48, cerca de (−6,6; 17,7)).

**Fechamentos, todos inferidos:**

- **Gaiola:** parede do fundo em u = −2,9 (linha da parede do recuo do salão, no térreo; não medida aqui), paredes norte e sul, piso azul, forro e um lance de 10 degraus de 0,27 × 0,175 m, estimado.
- **Hall:** piso e parede contra o ginásio.
- **Porta azul:** ficou só indicada, porque a posição dela não fecha com o corredor medido pelas esferas 54 a 58.

**Total:** 345 peças (255 medidas, 58 estimadas, 32 inferidas).

### Salas laranja e rosa deslocadas 0,85 a 0,9 m para o sul (pendência da porta da sala rosa resolvida)

**A pendência.** De dentro da sala rosa (esfera 27), o vão da porta aparecia 1,2 m ao norte do vão medido pelo corredor. A janela no mesmo plano conferia, então a pendência ficou sem explicação.

**O que mostrou a causa.** Medi as aberturas da parede leste do corredor pelas duas esferas do corredor, a 26 e a 28, cada uma pelo azimute das bordas no plano da parede (u = −14,85):

| Abertura | Pela 26 | Pela 28 | No modelo |
|---|---|---|---|
| Vidro alto ao norte | 16,7 a 17,3 | — | 15,8 a 16,4 |
| Porta da sala laranja | 18,94 a 19,85 | — | 18,0 a 18,9 |
| Janela da sala laranja | 20,9 a 23,2 | — | 20,0 a 22,2 |
| Pilar entre as janelas | 23,2 a 24,2 | — | — |
| Janela da sala rosa | 24,24 a 26,14 | ponta sul em 26,05 | 23,07 a 25,2 |
| Porta da sala rosa | — | 27,54 a 28,33 | 27,63 a 28,83 |

Pela 27 (de dentro), a janela da sala rosa fica em 23,07 a 25,2, igual ao modelo, e a porta em 26,85 a 27,75 (a porta tem um painel fixo ao lado, em 26,54 a 26,85).

**Conclusão.** As esferas do corredor concordam entre si. Elas são encadeadas à 22 pelo piso retificado, com diferença de 2 a 4 cm (`campo_piso.py`). Já as aberturas do modelo e as duas salas estavam 0,85 a 0,95 m ao norte. A explicação provável é que as aberturas foram medidas quando as esferas do corredor ainda tinham as posições antigas (±1 m em v) e não foram atualizadas depois do refinamento. As salas foram medidas a partir das esferas de dentro (25 e 27), cuja posição veio da porta, e herdaram o mesmo erro. A pendência de 1,2 m era a soma das duas leituras.

**A auditoria não decide.** Mover a 26 e a 28 0,9 m para o norte muda a nota da 26 de 1,58° para 1,45° e deixa a da 28 igual, porque forro e vigas dominam a nota. A decisão saiu das medidas diretas acima.

**Correções:**

- **Aberturas do corredor:** passam às posições medidas pela 26 e pela 28. A porta da sala rosa fica em 27,6 a 28,45, média da 28 com a 27 corrigida.
- **Sala laranja e esfera 25:** +0,9 m (v 16,44 a 23,3; esfera em 20,1).
- **Sala rosa e esfera 27:** +0,85 m (v 23,46 a 29,75; esfera em 26,95).
- **Trecho novo entre o recuo da escada (15,54) e a sala laranja:** 0,75 m sem foto, fechado como bloco inferido.
- **Bloco junto à alcova:** passa a começar em 29,75.

**Conferência.**

- **Da 26:** o vidro alto, a porta da sala laranja com a parede preta ao fundo e as duas janelas caem no lugar da foto, com diferença de menos de 1°. Antes a diferença era de 10 a 15°.
- **Da 25 (de dentro):** janela e porta continuam no lugar.
- **Notas:** 25 com 0,86°, 26 de 1,58° para 1,48°, 27 com 0,69° e 28 com 1,55°.
- **Caminhada:** passa nas 62 ligações.
- **Trecho sul do mesmo corredor:** conferido pela esfera 32. O vão largo para a área da esfera 31 (v 31 a 35,7), a grade sanfonada e a janela com veneziana (36,75 a 38,6) caem no lugar com diferença de menos de 1°. O deslocamento ficou restrito às duas salas.
- **Varredura de furos nas 59 esferas** (`furos.py`): furos grandes só nas esferas externas (0, 1 e 5: rua e prédios fora do lote) e na 53 (exterior pelas telas). Por dentro, o maior é na 28 (1,4%), na claraboia do forro do corredor, que não está modelada como cobertura.

**Total:** 346 peças (255 medidas, 58 estimadas, 33 inferidas).

### Passarela: a ambiguidade de posição resolvida pela esfera 53

A pendência vinha de duas fontes que não fechavam. A planta do forro vista da esfera 17 sugeria a passarela mais a oeste, até cerca de u = −17,8. A auditoria da esfera 49 preferia a posição modelada (u −16,56 a −15,3).

A esfera 53 vê a entrada da passarela de frente, a cerca de 10,7 m, entre dois painéis azuis de guarda-corpo, com o topo a el −3,8.

| Medida | Foto | Renderização do modelo |
|---|---|---|
| Vão entre os painéis (az) | 185,5 a 189,8 | 186,5 a 190,5 |
| Vão em u | −16,63 a −15,83 | 0,17 m mais a leste |

A diferença é de cerca de 1°, ou 0,2 m. **A passarela fica onde está, com ±0,2 m.** A leitura pelo forro da 17 está refutada por uma segunda fonte independente.

### Parede oeste do corredor: conferida pelas esferas 26, 28 e 32

Depois do deslocamento das salas, conferi a parede oeste do corredor, que poderia ter o mesmo erro de poses antigas.

- **Pilastras, fim da parede e placas de saída:** caem no lugar pelas três esferas, com até 1,5° de diferença.
- **Exceção corrigida:** a 2ª placa de saída. Pela 26 ela está em az −65 e el 0, no plano u = −20,0, ou seja v = 24,65. O modelo a tinha em 22,04 (az −48).
- **Quadro azul de avisos:** a 28 o lê em v 28,55 a 31,61, e a 32 em 29,21 a 32,04. As duas discordam 0,55 m entre si, e o modelo (28,5 a 31,8) fica entre elas. Como as duas o veem muito de lado, a diferença está dentro da incerteza; não mexi.

### Triagem por setores nas 59 esferas; janelas da ala sul de cima refeitas

**Método.** Rodei a auditoria nas 59 esferas com o modelo atual e listei os setores de 28° com erro mediano acima de 5°. Isso aponta o que ainda está errado sem depender de eu olhar cada vista.

**Setores sem defeito de peça:**

- **Paredes lisas ou azulejadas** perto da câmera. Na esfera 56 o setor chega a 67°, e na 33 a 51 e 63°: as arestas da foto não têm par no modelo (juntas de azulejo, parede vazia).
- **Móveis não modelados:** violões, quadro branco e ventilador.

**Venezianas do corredor (54 a 58).** Eu tinha copiado as alturas das janelas lidas pelo lado do ginásio (z 3,96 a 5,14). Pelo corredor elas ficam a 0,95 a 1,95 m do piso de cima, ou seja 4,32 a 5,32. A 54 já dava essa leitura, e a 56 vê o topo a el +14,5, ou z ≈ 5,32. Pelo lado do corredor a janela fica 0,18 m mais alta; corrigido.

**Janelas da parede oeste do laboratório (57 e 59).** O modelo tinha três janelas contínuas de 1,1 a 2,3 m, uma delas atravessando a divisória. As fotos mostram:

- **Esfera 57:** janela A de frente, peitoril a 1,13 m e topo a 1,92 m. Entre az −130 e −100 vê a face norte de um pilar com viga.
- **Esfera 59:** a face sul do mesmo pilar, com a TV, e a janela B de 2,10 m, com peitoril a 1,17 m e topo a 1,94 m.

As duas janelas são iguais, de 4 folhas, e isso dá uma conferência independente da pose da 57. Com a 57 em u = −12,5, a janela A sairia com 1,65 m. Com a 57 em **u = −12,02**, sai com 2,07 m (v 35,52 a 37,59), igual à B (38,21 a 40,31). Adotei −12,02; a auditoria fica indiferente entre as duas posições (1,16° e 1,20°). O pilar fica em 37,6 a 38,2, com profundidade de 0,3 m suposta. A 3ª janela, depois da divisória (44,2 a 46,2), é estimada.

**Sala de música (55).** Na foto, a janela ocupa 63°, e a quina com a parede sul fica em az −128. No modelo eram 77° e −163.

- **Pose:** pela planta retificada do piso, a base da parede da janela fica a 1,6 m da esfera, e não a 1,12 m. A 55 vai para **u = −12,78**.
- **Conferência pelas paredes:** a parede leste (porta de vidro) cai em −9,38, contra a face do corredor em −9,45. As paredes norte e sul caem em 25,2 e 30,8, contra 25,3 e 31,0 no modelo. A veneziana vista pela porta mantém a 55 em v = 28,3.
- **Janela:** v 27,32 a 29,24, peitoril a 1,15 m e topo a 2,05 m.

**Resultado.**

| Esfera | Antes | Depois | Pior setor |
|---|---|---|---|
| 54 | 1,89° | 1,38° | — |
| 55 | 2,38° | 1,72° | — |
| 56 | 1,55° | 1,38° | — |
| 57 | 1,03° | 1,20° | 22,6° → 2,2° |
| 59 | 0,69° | 0,74° | 10,1° → 0,7° |

**Setores examinados e mantidos:**

- **Esfera 31 (az 152 a 180, 34,5°):** pelo vão largo ela vê a parede oeste do corredor a 11,5 m. Quadro azul, placa de saída, grade sanfonada e o degrau entre a alcova e o corredor caem nos lugares da foto; a 11,5 m quase não há arestas para comparar.
- **Esfera 58 (az −83 a −55, 12°):** a veneziana confere com cerca de 1,5° de diferença. O erro vem da sanca do forro que atravessa o corredor nesse ponto, não modelada.
- **O "setor de az 152 a 180" era artefato da ferramenta, e não do modelo (conferido na rodada seguinte).** A auditoria dividia os 2000 px do panorama em fatias de 166 px, ou seja 29,9° (e não 27,7°, como eu vinha convertendo). Sobrava uma 13ª fatia de 8 px (1,4°) bem na emenda de ±180°, onde a distância às arestas não dá a volta na borda da imagem. Os valores de 10 a 35° nesse "setor" (esferas 25, 27, 31, 52 e 53) vinham dessa fatia. Corrigido em `auditoria.py`: 12 setores iguais de 30°. A nota mediana e o p90 não mudaram de cálculo, para manter a comparação com as rodadas anteriores. Nos setores que examinei acima, a faixa de azimute que olhei cobre a correta (−180 + 29,9·i), então as conclusões valem.

**Total:** 347 peças (256 medidas, 58 estimadas, 33 inferidas).

### Hall da 52 refeito com a esfera 54; quadro e violões da sala de música

**A segunda fonte para o hall.** A esfera 54 é ancorada pelas janelas do ginásio e olha para o norte ao longo do corredor, até o hall:

- **Quadrado vermelho:** na foto, com o extintor acima, em az −91 a −87. O centro fica em u ≈ −8,9; a 52 o punha em −8,47.
- **Veneziana da parede norte do hall:** a 54 não a vê. Ela está escondida atrás do fim da parede oeste do corredor, logo a oeste de u = −9,68. A 52 a punha em −11,1 a −9,12.
- **Poste sul da grade da gaiola:** a 54 o vê em cerca de u = −8,3 (leitura mais incerta).

As duas primeiras diferenças são o mesmo deslocamento da 52 em u. Com a **52 em u = −8,5** (antes −8,0), quadrado e veneziana fecham com a 54. A planta retificada da 52 põe o pé da grade a 0,7 m da câmera, ou seja **u ≈ −7,8**. Isso é a face externa da parede oeste do ginásio, a 0,5 m da leitura da 54.

**Erro meu.** Na rodada anterior li a grade a 1,8 m da 52. Usei a travessa de baixo, e não o pé.

**Peças movidas 0,5 m para oeste, com a 52:**

| Peça | Nova posição |
|---|---|
| Veneziana | −11,6 a −9,62 |
| Quadrado vermelho | centro (−8,9; 14,85) |
| Degraus | topo em −10,1 |
| Patamar | até −10,91 |
| Guarda-corpo da passagem | até −10,1 |

A grade foi para −7,8. O fechamento da gaiola (inferido) passa a ir de −7,8 a −2,9.

**Pendente:** o tamanho do quadrado vermelho (1,21 × 1,07 m com a câmera a 2,03 m) sugere a câmera a cerca de 1,8 m e o piso do hall uns 0,25 m acima da passagem. Isso não foi mudado.

**Sala de música.** Peças estimadas, a partir da 55:

- **Quadro branco na parede sul:** u −14,2 a −10,3, de 0,48 a 2,15 m. A quina com a parede da janela cai em az −152, como prevê a planta do piso.
- **9 violões na parede norte:** u −13,9 a −10,7.

**Resultado.**

| Esfera | Antes | Depois | Pior setor |
|---|---|---|---|
| 52 | 0,69° | 0,59° | 10,0° → 3,3° (sem deslocamento sugerido) |
| 55 | — | — | 11,5° e 7,4° → 3,5° e 1,9° |

A caminhada passa nas 62 ligações.

**Total:** 348 peças (256 medidas, 59 estimadas, 33 inferidas).

### Ligação da passarela com o colégio e buraco no fim do corredor da cantina (apontados pelo usuário)

**O que o usuário disse.** A passarela em si parece certa, mas a conexão está errada. Há também um buraco mais adiante, fora da passarela.

**1. Buraco no fim do corredor da cantina.** O corredor de cima a oeste terminava em v = 44, aberto para o céu: no Chrome, olhando para o sul, via-se o céu no fim. A foto da esfera 53 mostra o corredor seguindo além disso, sob a mesma cobertura, com mesas compridas e bancos de refeitório, parede leste com janelas e luz forte ao fundo.

- **Correção:** o corredor vai até v = 53, o fim do corredor do térreo. O fechamento tem mureta e tela, e há duas mesas compridas com bancos.
- **Situação:** inferido. O fim e as mesas não foram medidos.

**2. Cobertura da ligação.** O forro do patamar e da passarela estava a 5,75 m (estimado) e ia até v = 6,1. O do corredor da cantina, a 6,74 m, começava em v = 4,9. Entre os dois ficava um vão de cerca de 1 m aberto para o céu, visto da 53 (az 177 a 197, el −3 a +7). Na foto a cobertura é contínua.

- **Medidas:** a esfera 53 vê as vigas da passarela a el +4,5° a cerca de 16 m (≈ 6,3 m). O estéreo 49 × 53 no forro dá 6,30 m (v −2 a 1,5) e 6,15 m (v 1,5 a 4,9), com correlação fraca (0,14 a 0,22).
- **Correção:**
  - forro da passarela e do patamar a **6,3 m**, até v = 4,9;
  - testeira até o forro do corredor;
  - vigas, caixilhos e tela das janelas oeste até a nova altura.

**3. Vão de pé-direito duplo no canto entre as rampas.**

- **Esfera 49 (planta retificada no nível do patamar):**
  - a rampa do mezanino tem a borda sul em v ≈ −2,3, e a rampa da cantina fica em u −16,57 a −15,4, as duas iguais ao modelo;
  - o guarda-corpo azul curvo contorna o canto e segue para leste;
  - dentro dele há um vão aberto até o térreo, com a grade sobre o portão do corredor oeste (u = −13) lá embaixo.
- **Esfera 17 (no térreo, embaixo):** vê sobre si uma abóbada nervurada. Para leste, através de um arco (topo a el 58–62°), vê o vão aberto até o telhado, com a grade de barras sobre o portão (el 16–28°) e o guarda-corpo da rampa.
- **Parede ao sul do vão (v ≈ −0,4):** nas duas fotos sobe do chão até o telhado. Um cano vertical, triangulado pelas esferas 49 (az 55) e 17 (az 22), fica em (−13,07; −0,38). A 49 vê duas janelas altas (az 65,5–72,5 e 75–82, el +5 a +20).

**Erros do modelo nessa ligação:**

- uma laje plana a 2,15–2,3 m ia de v = −2,38 e u −17,1 a −14 e fechava o vão;
- a parede ao sul parava em 3,6 m;
- não havia guarda-corpo do lado sul da rampa do mezanino entre a rampa da cantina e o portão.

**Correções:**

- **Laje plana:** fica só ao sul da parede, sobre a passagem do térreo. Ao norte, ficam a face inferior inclinada da própria rampa (≈ 2,55 m) e a laje do patamar.
- **Parede de v = −0,4:** sobe até 6,3 m entre u −15,3 e −13, com as duas janelas e o cano.
- **Guarda-corpo:** acrescentado na borda do vão.

**Conferência.**

| Esfera | Antes | Depois | Observação |
|---|---|---|---|
| 17 | 1,23° | 1,03° | o vão, a grade sobre o portão e o guarda-corpo aparecem onde a foto mostra |
| 49 | 0,69° | 0,74° | parede com janelas altas e guarda-corpo do vão no lugar da foto |
| 53 | 0,52° | 0,59° | cobertura contínua; fim do corredor não é mais céu |
| 15 e 22 | — | — | iguais |

No Chrome, do patamar, o vão aparece aberto, com a grade do portão embaixo.

**Em aberto nesta área:**

- **Arco da abóbada:** não foi desenhado. Pela 17 o vão aparece até el ≈ 58°; no modelo, até ≈ 40°.
- **Janelas altas:** pela leitura teriam só 0,4 a 0,5 m de largura, o que sugere que a face com janelas fica mais ao sul.
- **Portão do fim do corredor oeste:** fechado na foto da 15 e aberto na da 17 (fotos de momentos diferentes). O modelo segue a 15.
- **Fim do corredor da cantina:** a posição (v = 53) não foi medida.

**Total:** 350 peças (257 medidas, 59 estimadas, 34 inferidas).

### Patamar da passarela: borda oeste, vidraça e escada externa (mesma área, rodada seguinte)

O usuário avisou que a área ainda tem problemas. Comparei a volta completa da esfera 49 e a da 17.

**4. Borda oeste do patamar.**

- **No modelo:** a oeste do patamar havia uma plataforma de u −20,5 a −18,3 (v −4,34 a −2,38, a 2,38–2,52 m), com guarda-corpos em u = −20,55 e v = −2,42.
- **Na foto da 49:** o piso termina numa mureta perto, a el −33°, e além dela é ar livre, com árvores e rua.
- **Medida:** pela planta retificada no nível do patamar, a mureta fica em u −18,4 a −18,9 (curva nas pontas); adotei −18,7. O guarda-corpo tem painel azul de 0,3 a 0,8 m, travessas a 1,0, 1,2 e 1,38 m e corrimão a 1,6 m (el −28, −20, −16, −12, −8 e −3 a 2,7 m).
- **Correção:** a plataforma saiu, e o patamar vai até −18,7, com mureta e guarda-corpo.
- **Rampa do mezanino:** a planta também mostra que ela segue para oeste até u ≈ −17,6 (faixas perpendiculares a u).

**5. Vidraça sobre a escada externa.**

- **No modelo:** a mureta e as janelas do corredor de cima, em u = −18,1, tinham sido prolongadas de v = −1,9 a 4,9, por cima da escada externa (u −19,4 a −17,8), e a vidraça do patamar ficava em u = −18,32, dentro do guarda-corpo medido.
- **Nas fotos:** a 49 vê a escada por dentro da vidraça, com o exterior ao fundo, e a 53 vê a fachada oeste dar um ressalto para fora na entrada da passarela.
- **Correção:**
  - sobre a escada (v −1,9 a 4,9), mureta e vidraça na linha da parede oeste da passagem do térreo (u = −20,06), com um trecho de parede em v = 4,9 ligando ao corredor;
  - vidro do patamar sobre o guarda-corpo (u = −18,77).
- **Situação:** estimado. A posição da vidraça sobre a escada não foi medida diretamente.

**Conferência.**

| Esfera | Antes | Depois |
|---|---|---|
| 49 | 0,74° | 0,69° |
| 53 | — | 0,52° |
| 22 | — | sem mudança |
| 17 | 1,03° | 1,18° |

No Chrome, olhando para oeste do patamar, a cena tem a estrutura da foto.

**Por que a 17 piorou.** O setor de az 120 a 150 foi de 1,1° para 1,6°. A foto da 17 mostra ali, logo acima, uma abóbada nervurada (el 35 a 55°) sobre a escada externa. No modelo aparece céu entre os montantes da vidraça; antes, a mureta em −18,1 ocupava esse lugar por acaso. Não acrescentei a abóbada, porque a 49 vê a escada descendo exatamente ali e uma laje sobre ela contradiria essa foto. **Em aberto:** altura e extensão dessa abóbada.

**Pendências desta área:**

- **Chegada da rampa oeste ao patamar (feito na mesma rodada):** a esfera 5 está a 37 m, longe demais para resolver meio metro. Usei a própria 49.
    - O guarda-corpo norte do patamar termina numa volta em (−17,2; −3,9) (az 215, el −50), e não em u = −18 como no modelo. A oeste dele fica a abertura por onde a rampa entra (mureta e faixas diagonais a az 195–215).
    - Os guarda-corpos da rampa vistos da 49 (az 219 e 241, el −10 a −30) conferem com a posição modelada da rampa.
    - **Correção:** o guarda-corpo norte começa em −17,2, e a faixa de piso na abertura foi completada. A 49 fica em 0,69°.
- **Marquise vermelha da rampa:** na foto da 49, o fim dela parece mais perto e mais alto do que no modelo, mas a distância pela largura do arco (≈ 4,9 m) e pela elevação do topo (≈ 2,4 m) se contradizem. Não mexi.
- **Arco da abóbada sobre a 17:** não desenhado.
- **Abóbada sobre a escada externa:** não desenhada.

**Total:** 351 peças (257 medidas, 60 estimadas, 34 inferidas).

### Pendências da área da passarela resolvidas (o usuário pediu para não deixar pendente o que pode ser feito)

**Marquise vermelha da rampa oeste.**

- **Posição:** vista da esfera 49, a base oeste do arco no fim da marquise fica a az 200,5° e el +5°, ou seja u −20,7, v −4,27 e z 4,88. O modelo tem −20,7, −4,34 e 4,92, então a posição confere.
- **Flecha do arco:** o topo do fim aparece a el 24,6° em az 207°, z ≈ 6,05 m, incluindo o rufo. Com os topos medidos pela esfera 5 (3,1 m ao norte e 5,4 m em v = −8), uma flecha de **0,8 m** ajusta melhor que 0,65. Corrigido.
- **A contradição anterior:** a distância que eu tinha calculado pela largura do arco estava errada, porque o arco é visto em parte, encoberto pela borda do forro do patamar.

**Abóbada sobre a escada, vista da 17.**

- **Hipótese testada:** uma laje nervurada a ≈ 2,35–2,5 m na faixa entre a escada externa e a rampa da cantina (u −17,78 a −16,66, v −1,9 a 1,0). É o único lugar em que uma laje nessa altura não tapa a escada vista de cima pela 49.
- **Resultado:** a 17 melhora de 1,18° para 1,11°, com o setor az 120–150 de 1,55° para 1,16°. A 49 e a 22 não mudam.
- **Situação:** estimada (altura, extensão para o sul e nervuras).

**Arco sobre a 17.** É uma viga curva vista de baixo (az −55° el 42°, az 0° el 60°, az 50° el 40°).

- No plano u = −15,8, ela nasce a 2,47 m (v −2,57 e −1,26) e fecha a 2,62 m, logo abaixo do piso da rampa (2,74).
- Em u = −15,6, o fecho subiria a 2,96 m e furaria o piso, por isso esse plano foi descartado.
- **Situação:** desenhado, estimado.

**Janelas altas junto ao vão.** As duas leituras empatam na auditoria (49 com 0,69°, 17 com 1,11°, 53 com 0,52°, 22 com 0,76°). Adotei a face voltada a oeste, pelas razões abaixo:

| Leitura | Onde ficam as janelas | Largura | Conferência na foto da 49 |
|---|---|---|---|
| Face norte (v = −0,4) | — | 0,4–0,5 m (incomum) | — |
| **Face oeste (u = −13,35), adotada** | v 0,78–2,1 e 2,73–4,0, a 5–6 m | 1,3 m cada | az 68–75° e 77–80° (na foto 67–74° e 76–81°); quina a 1,5–5° |

- **Quina:** fica no cano vertical, em (−13,07; −0,38).
- **Parede v = −0,4:** entre o vão e a quina, fica a 3,6 m, e a 49 vê as janelas por cima dela. A leste da quina, sobe até o telhado.

**Fim do corredor da cantina.**

- **Aresta da parede leste fechada:** a 53 a vê a az 3,5°, com a base a el −3,45°, ou seja 28,4 m, v ≈ 45,7. Isso confere a 0,6 m com o fim do laboratório de informática (46,33, esferas 58 e 59), cuja parede oeste é a mesma.
- **Correção:** a parede fechada termina em 46,48. Daí em diante, o lado é aberto, com pilares.
- **Mesas:** os tampos mais distantes (el −1,5°) ficam a ≈ 37 m, em v ≈ 54, o que sustenta o fim em v = 53.
- **Situação:** pilares e fechamento final inferidos.

**Cobertura vista do mezanino (esfera 48).** Olhando a passarela no sentido do patamar, a foto mostra a cobertura contínua: as telhas metálicas sobre a rampa encontram, numa viga branca, o forro do patamar. No modelo aparecia uma faixa de céu (el 8–12°) entre o forro do patamar (6,3 m, borda em u = −14) e o telhado da rampa (7,15 m, desde u = −14,4).

- **Correção:** testeira de 6,3 a 7,15 m ao longo de toda a borda leste do forro (v −4,44 a 4,9).
- **Resultado:** o céu sumiu, e as notas não mudaram (48 com 0,34°, 49 com 0,69°, 17 com 1,11°, 53 com 0,52°).

**Fica sem correção:**

- **Portão do fim do corredor oeste:** fechado na foto da 15 e aberto na da 17. As fotos são de momentos diferentes, então não é erro de medida. O modelo segue a 15.

**Total:** 353 peças (257 medidas, 62 estimadas, 34 inferidas).

### Passarela e passagem 17–22 refeitas depois da crítica do usuário (erros meus)

**O que o usuário mostrou no Chrome.** Duas vistas da versão anterior, que eu tinha dado como corrigida:

- **Vista de cima, a oeste:** a rampa oeste terminava sem ligação com o patamar, numa confusão de guarda-corpos.
- **Vista do térreo, ao sul da escada:** lajes soltas no ar sobre a escada e sobre a passagem.

Eu tinha conferido pela auditoria e por vistas escolhidas por mim, não pelos ângulos que mostram a ligação.

**Erros meus, encontrados ao refazer:**

1. **Plataforma a oeste do patamar.** Eu a removi porque a esfera 49 não a vê. Com isso a rampa oeste ficou sem a virada para o patamar, que o usuário já tinha informado.
2. **Marquise da rampa oeste sumida.** Ao trocar a flecha do arco, inseri um comentário no meio de uma linha de código, e o resto da linha (o desenho da marquise) virou comentário. A auditoria não acusou nada, porque a marquise pesa pouco na nota.
3. **O mesmo defeito em outras três linhas.**
   - A altura da marquise sumiu ao mexer na rampa.
   - Um trecho do piso cinza junto ao portão sumiu.
   - O portão de correr do corredor do laboratório, que eu tinha relatado como exposto, nunca entrou no modelo.
   - Uma varredura automática por código depois de comentário encontrou as linhas; as três foram corrigidas.
4. **Lajes soltas.** Duas já existiam e uma eu acrescentei:
   - a laje plana a 3,2 m sobre a escada externa (u −20,15 a −18,3, de v −2,38);
   - a "laje de arcos" plana sobre a passagem (u −17,1 a −14, v −0,55 a 4,9, a 2,15–2,3 m);
   - a faixa nervurada entre a escada e a rampa, que eu acrescentei. Interpretei errado o que a esfera 17 vê acima de si: é a face de baixo da própria ponte da rampa da cantina.

**O que as fotos mostram, de novo e com mais cuidado:**

- **Esfera 22, olhando para o norte:**
  - a abóbada nervurada da passagem termina numa viga transversal a el ≈ 11° (v ≈ 3,9);
  - ao norte dela passa só a ponte estreita da rampa da cantina, com escoras inclinadas (az 94–104), sobre a faixa vermelha;
  - a escada externa sobe a oeste, aberta para cima;
  - o vão a leste é aberto.
- **Esferas 22 e 17, planta do piso:** concordam que a faixa vermelha vai de u −17,35 a −16,3 (1,05 m). O modelo tinha 1,8 m.
- **Esfera 49, canto noroeste:**
  - a mureta curva da borda oeste do patamar passa por (−18,52; −2,64), (−18,55; −3,34), (−18,36; −3,77) e (−18,12; −4,02);
  - o guarda-corpo norte começa num poste em (−17,34; −3,94);
  - entre os dois fica a abertura, com faixas antiderrapantes curvas, e além dela vêm os guarda-corpos da rampa oeste;
  - a oeste do patamar, ao sul de v ≈ −4,3, é vazio até o chão.
- **Esferas 5 e 49:** a rampa oeste está na posição do modelo (u −20,5 a −18), com a faixa vermelha do chão e a fachada azul a leste.
- **Guarda-corpo oeste do patamar (esfera 49):** painel de 0,32 a 0,93 m, travessas a 1,04, 1,27 e 1,62 m, corrimão a 1,85 m.

**Correções:**

- **Rampa oeste:**
  - sobe até o nível do patamar (2,695 m) em v = −6,3 (8,3 por cento);
  - de −6,3 a −4,34 é patamar de virada plano, sob o fim da marquise;
  - liga-se ao patamar da passarela pela abertura noroeste (u −18,1 a −17,3), com guarda-corpos no lado leste e no norte do patamar de virada;
  - a largura até u = −17,3 é a necessária para alinhar com a abertura, não foi medida.
- **Lajes:**
  - a laje sobre a escada passa a começar em v = 3,9;
  - a laje plana sobre a passagem e a faixa nervurada saíram;
  - no lugar delas entram a viga do fim da abóbada (v 3,9 a 4,15, de 2,85 a 3,34 m) e o forro de 4,15 a 4,9, dos dois lados da ponte;
  - sob a ponte, nervuras.
- **Ponte da rampa da cantina:** de u −16,56 a −15,3 para **−17,03 a −15,77**. As quatro esferas dão o centro entre −16,9 (17), −16,55 (22), −16,23 (53) e −15,9 (49); adotei a média, com a largura medida de 1,26 m. **A dispersão de 1 m entre as esferas de cima e as do térreo fica registrada**: indica erro de cerca de 0,5 m em u na pose de 49 ou de 17.
- **Faixa vermelha da passagem:** u −17,35 a −16,3. Subiu de 6 para 12 mm acima do piso, porque estava a 2 mm do piso azul e sumia na tela.
- **Marquise:** ganhou face de cima, porque vista de cima não aparecia.
- **Mureta e guarda-corpo oeste do patamar:** trecho reto e trecho diagonal até a abertura, com as alturas medidas.

**Conferência no Chrome**, pelos dois ângulos que o usuário mostrou:

- de cima, a rampa sobe sob a marquise, chega ao patamar de virada e entra no patamar da passarela;
- do térreo, a escada aparece aberta para cima, a ponte estreita com nervuras passa sobre a faixa vermelha, e não há lajes soltas.

Notas: 17 com 1,08°, 22 com 0,76°, 49 com 0,69°, 53 com 0,52°, 5 com 0,42°. A caminhada passa nas 62 ligações.

**Lição registrada.** Conferir cada correção no Chrome pelos ângulos que mostram ligações entre peças, e não só pela auditoria. Depois de editar linhas longas, procurar código que tenha ficado depois de um comentário.

**Total:** 353 peças (257 medidas, 62 estimadas, 34 inferidas).

### Patamar da passarela pela sobreposição verde (rodada seguinte)

O usuário perguntou pelos "raios verdes" e por que eu tinha deixado de usá-los. É a sobreposição que a auditoria grava (`aud{N}.jpg`): as arestas visíveis do modelo em verde sobre a própria foto. Eu tinha trocado essa leitura por recortes lado a lado, que escondem deslocamentos de meio metro e peças a mais. Voltei a usá-la, junto com o Chrome, as plantas, os raios contra o modelo e o detector de furos.

**O que ela mostrou, e o que foi corrigido:**

- **Janela sobre o guarda-corpo oeste do patamar.** Na foto há caixilho com vidro e verga a ≈ 5,2 m (el 13 a 20° a 2,7 m), com faixa branca até o forro e, atrás, árvores nítidas, sem tela. O modelo tinha tela e caixilhos até 6,3 m.
- **Lado norte do patamar.** A foto mostra a tela (moiré, az 215 a 245), e não vidro. Trocado.
- **Poste do guarda-corpo norte.** Pela base na foto (az 219, el −50), fica em (−17,17; −4,04), e não em (−17,2; −4,32).
- **Forro sobre a escada externa.** Faltava: o detector de furos apontou céu em az 150, el 22, onde a foto mostra forro branco. Acrescentei um forro inclinado da verga da janela (5,55 m, el ≈ 11° a 5,4 m) até o forro do patamar (6,3 m), com caixilhos e vidro até a verga. Os furos da 49 caíram de 3,97% para 3,15%; o restante é céu visto pela tela.
- **Guarda-corpos da escada externa.** No modelo (0,5 a 1,0 m) caíam 5 a 8° abaixo dos da foto. Pela 22, são altos, com painel, travessas e corrimão no topo. Passaram a painel de 0,32 a 0,95 m, travessas a 1,05 e 1,25 m e corrimão a 1,45 m, com montantes.
- **Faixa vermelha vista pelo lado norte.** Aparece pela tela, no chão lá fora; a foto também a mostra, então não é defeito.
- **Mais uma linha com código engolido por comentário,** criada pela própria edição desta rodada: encontrada pela varredura e corrigida.

**Fica para a próxima rodada:**

- o poste do topo da escada, mais alto na foto (corrimão superior a el +8°);
- o tamanho do arco no fim da marquise, maior na foto.

**Notas:** 49 com 0,69°, 22 com 0,76°, 17 com 1,11°. A caminhada passa nas 62 ligações.

**Total:** 353 peças (257 medidas, 62 estimadas, 34 inferidas).

### Ferramentas novas: teste automático de geometria e poses por SuperPoint + LightGlue

O usuário perguntou se as ferramentas do piloto são de vanguarda. **Não são.** As poses eram ajustadas à mão, esfera por esfera, e encadeadas, com ±0,3 a 1 m de erro em u. A geometria é um script de mais de 2.000 linhas sem verificação automática. Vários erros, porém, foram de processo (meus), e não de ferramenta. O usuário autorizou:

1. testes automáticos, modelo como dados e ajuste global de poses;
2. baixar e rodar as ferramentas mais adequadas: SuperPoint + LightGlue, MASt3R/VGGT, profundidade e reconstrução.

**Restrições da máquina:**

- ARM, 4 núcleos, sem GPU, 23 GB de RAM e cerca de 4 GB livres em disco;
- VGGT (pesos de cerca de 5 GB) não cabe;
- SuperPoint + LightGlue é leve e roda em CPU.

**1. `testa_modelo.py` (teste automático de geometria).**

- **Código anulado por comentário:** procura `  # ` seguido de mais código na mesma linha de `modelo_patio.py`. Isso aconteceu seis vezes nas rodadas anteriores.
- **Peças soltas:** voxeliza o GLB a 0,15 m, junta os voxels vizinhos e lista os grupos que não tocam o chão por nenhuma cadeia de peças.
- **Primeiro resultado:** o letreiro do oitão norte do galpão estava solto no ar. O nome de variável `RV0` tinha sido reaproveitado em dois blocos posteriores (ginásio e foyer), e o letreiro ia parar sobre o ginásio ou o corredor amarelo, em vez de v = −29,6. Corrigido com o valor explícito.
- **Hoje:** 0 código anulado, 0 grupos soltos.
- **Limite:** lajes apoiadas só pela borda numa parede não aparecem como soltas. Para essas continua valendo a conferência no Chrome por vários ângulos.

**2. `pontos_lg.py` e `casa_lg.py` (SuperPoint + LightGlue, código oficial em github.com/cvg/LightGlue, pesos de 45 MB).**

- Cada panorama vira 8 vistas perspectivas de 90°, já sem a inclinação da foto.
- Os pares de esferas vizinhas são casados vista a vista.
- Com os rumos atuais fixos (e busca de ±3° no rumo relativo), a direção de uma esfera para a outra sai por RANSAC sobre a restrição epipolar.

**Primeiros resultados:**

| Par | Casados | Coerentes | Diferença para as poses atuais |
|---|---|---|---|
| 16–13 | 609 | 296 | 0,23° |
| 15–16 | 855 | 217 | 1,55° |
| 48–15 | 358 | 97 | 2,4° |
| 22–26 | 778 | 73 | 0,53° (confirma o encadeamento pelo piso) |
| 22–17 | 398 | 56 | 1,73° (a 17 ficaria só 0,18 m a leste) |
| 49–53 | 384 | 31 | 5,5° (53 cerca de 1,8 m a oeste em relação à 49) |
| 17–49 | 181 | 12 | inconclusivo: esferas quase uma sobre a outra |

A diferença em 49–53 é a mesma dispersão já vista na ponte da rampa da cantina.

**Rodando:** pontos das 60 esferas e casamento de 224 pares vizinhos, de 3 a 4 h em CPU. Depois vem o ajuste global de todas as poses juntas, com incerteza, para decidir quem está errado (49, 53 ou ambas) e propagar às peças medidas a partir de cada esfera.

### Primeira varredura completa: balanços, auditório e auditoria que não cobria todas as esferas

**Casamento dos 224 pares terminado** (3 h 14 min). Dos 224, 112 têm 30 ou mais casamentos coerentes; mediana de 2,5° entre a direção medida e a das poses atuais.
- **Concordam (< 1,5°):** pátio, entrada, corredor da cantina (22–26) e foyer (19–20, 20–21, 23–24).
- **Discordam bastante:** ala sul de cima (54 a 59: 10 a 35°), 16–18, 36–37, 32–38, 4–5, 10–41, 15–50/51 e 48–51.
- **Limite do primeiro cálculo:** o rumo relativo só podia variar ±3° e vários pares bateram no limite. Por isso essas diferenças ainda não são conclusivas. Vêm do ajuste global (`ajuste_global.py`), com rumos livres e todos os pares juntos.
- **Rodando agora:** novo casamento de 142 pares com os pontos casados gravados.

**`testa_modelo.py` ganhou o teste de lajes em balanço.**
- **O que acusa:** placas horizontais acima de 1 m e maiores que 1 m², cujos apoios (encosto em parede, pilar, viga ou tirante) ficam todos numa linha só enquanto a placa avança mais de 1 m para fora dela.
- **Primeira rodada, 4 candidatas:**
  - **Laje a 3,2 m de 43,6 m², erro real.** É o "bloco baixo ao fim do pátio" (estimado pela foto aérea de 2016), que ficou **dentro do auditório** modelado depois. A laje e a parede em v = 8,2 cortavam o palco. Na sobreposição verde da esfera 19, a parede aparecia na frente do fundo do palco e a borda da laje a el 5° sobre a parede leste. As duas saíram: o telhado branco da foto aérea é a cobertura do auditório.
  - **Escada azul da cantina (duas candidatas), falso alarme.** Foi acusada por ser inclinada. O teste agora só considera placas com menos de 0,6 m de desnível.
  - **Beiral de 1,0 m sobre a ala leste da entrada:** balanço real (exterior congelado).

**Achado na mesma sobreposição: o muro leste do cadastro (u = 30,25) ia até v = 8,73.** Entrava 2,3 m no auditório, que tem o fundo do palco em v = 6,45, e aparecia como um bloco cinza sobre o palco na renderização da 19. Foi cortado em v = 6,3. A quina leste do palco, em az 56,4°, agora cai sobre a quina da foto.

**Corte vertical em u = 27:** o telhado a 6,2 m (foto aérea) passava 1,65 m acima do forro do auditório, sem nada entre os dois, e de fora parecia flutuar. Foram fechadas as bordas entre 4,55 e 6,2 m (peça inferida).

**Erro de processo meu: a auditoria com `all` usava uma lista fixa de 30 esferas, escrita antes das esferas 18 a 38 e 52 a 59.**
- **Consequência:** a "auditoria completa" e sua mediana de 0,59° não incluíam o foyer, o auditório, o corredor da cantina nem a ala sul de cima. Foi por isso que o bloco no palco passou.
- **Correção:** `all` agora usa todas as esferas com pose.

**Ainda em aberto no auditório, pelas sobreposições das esferas 19 e 20:**
- **Forro:** o real tem vigas escuras curvas e linhas de LED em sancas; o do modelo é plano, a 4,5 m (peça inferida).
- **Grade de luz:** na foto fica mais baixa, cerca de 3,6 a 3,7 m pela 19; no modelo está a 4,1 m.

Esses dois pontos serão medidos pela nuvem de pontos triangulada (`nuvem_lg.py`), que dá a altura de cada ponto casado entre as esferas 19, 20 e 21.

### Ajuste global das poses: feito, testado e **não aplicado**

**`ajuste_global.py`** resolve juntas posição, altura, rumo e inclinação (dA, dB, σ 0,3°) de 59 esferas.
- **Dados:** 142 pares e até 600 casamentos SuperPoint + LightGlue por par.
- **Resíduo de cada casamento:** distância do raio ao plano epipolar.
- **Perda robusta:** Cauchy, com escala de 0,03 → 0,01 → 0,004 rad.
- **Âncoras:** 12, 13 e 16, que concordam entre si a 0,3–0,6°.
- **Demais esferas:** prioridade fraca nas poses atuais (3 m na planta, 0,3 m em z, 5° no rumo).

**Erro meu no caminho: inclinação errada na esfera 46.** A extração dos pontos lia a inclinação do `inclinacao.json`. Para a esfera 46, o projeto usa uma correção manual, (−0,75; 0,67), e a diferença de cerca de 1,3° fazia o ajuste subir a câmera 0,48 m. Corrigido; com a inclinação certa, a 46 fica a 0,11 m da pose atual.

**Outro erro meu, de novo um comentário engolindo código** (`;im=cv2.imread(...)` ficou depois de um `#` em `pontos_lg.py`). O lint de `testa_modelo.py` agora varre todos os scripts de `tools/rogacionista`, e não só `modelo_patio.py`.

**Resultado do ajuste:**

| Grupo | Mudança proposta | Incerteza |
|---|---|---|
| Âncoras e pátio (10, 12–16, 43, 44, 46, 48) | 0 a 0,3 m | 0,01–0,05 m |
| Pátio (45, 47) e mezanino norte (39–41, 50, 51) | 0,4 a 0,8 m | 0,02–0,2 m |
| Entrada (1–9) | 0,2 a 0,7 m | 0,05–0,25 m |
| Capela (18) | 0,88 m e 9 cm mais baixa | 0,02–0,03 m |
| Corredor da cantina, salão, auditório (19–38) | 0,1 a 1,7 m | 0,7 a 3 m (indeterminado) |
| Ala sul de cima (52–59) | 1 a 2,8 m, ampliando o grupo | 0,7–0,9 m |

**Teste independente:** auditoria nas poses ajustadas contra as atuais, em 30 esferas.
- **Piora em 27:** por exemplo, esfera 9 de 0,86° para 1,38°, 18 de 1,20° para 3,95°, 54 de 1,38° para 4,30°, 56 de 1,38° para 13,8° e 58 de 1,89° para 6,91°.
- **Empata em 2 e melhora em 1** (32, de 1,031° para 1,009°).
- **Ressalva:** o teste é em parte circular, porque o modelo foi medido com as poses atuais e a capela, por exemplo, só pela própria esfera 18.
- **Nuvem de pontos:** concorda com a auditoria. Com as poses atuais, 28% dos pontos ficam a mais de 0,35 m do modelo; com as ajustadas, 35%.

**Decisão: as poses não mudam.** Os motivos:
1. Fora do pátio, quase todas as esferas têm só 2 a 6 pares, vários deles através de vidro ou com poucos casamentos coerentes; o ajuste fica com incerteza de 0,7 a 3 m.
2. No pátio, as mudanças de 0,2 a 0,5 m contradizem o ajuste por 74 pontos lidos à mão (erro mediano de 0,1°), e a auditoria não as confirma.
3. **A divergência 49–53 da ponte continua indefinida:** o ajuste deixa a 49 a 0,2 m e a 53 a 0,36 m, mas com σ de 0,8 m em u.

O ajuste e os testes ficam como ferramenta (`ajuste_global.py`; a auditoria aceita `AJG=arquivo` para testar poses).

**Nuvem de pontos com as poses atuais (`nuvem_lg.py`): 9.672 pontos triangulados, distância mediana ao modelo de 0,17 m.** Os 12 blocos de pontos fora do modelo foram conferidos na foto:
- **Parede leste do pátio** (u ≈ 13,7, de 1,2 a 2 m): palmeiras em vaso e quadros de aviso, simplificados de propósito.
- **Atrás da parede oeste**, com pontos abaixo do piso: reflexos no vidro e no piso polido.
- **Entrada:** catracas, plantas e pessoas.

Nenhum desses blocos é erro de geometria. O forro do auditório quase não tem pontos, por ser liso; as vigas curvas continuam sem medida (ver a seção anterior).

### Forro do auditório medido por síntese de arestas

O forro do auditório era um plano a 4,5 m com sanca de 1,2 m a 3,9 m, **inferido**. As fotos 19 e 20 mostram outra coisa: uma faixa central rebaixada no sentido do comprimento, com cassetes de ar e difusores, ladeada por planos inclinados com luminárias embutidas e LED escondido nas bordas; sobre a frente do palco, um sanefão branco; ao fundo, sanca de LED junto à parede. As "vigas curvas" anotadas antes eram arestas retas, curvadas só pela projeção equirretangular (e, no palco, vigas escuras retas presas ao forro do palco).

**Ferramentas novas:**
- `vista_ret.py`: vista retilínea de uma esfera no referencial do prédio, com a inclinação corrigida; modo zênite com régua de razão distância/altura.
- `retifica_plano.py`: projeta a foto sobre um plano vertical conhecido (parede). O que está no plano cai no mesmo lugar em qualquer esfera; o que está à frente se desloca.
- `ajusta_arestas.py`: **ajuste por síntese**. Cada aresta do forro é uma reta 3D; amostras dela são projetadas nas fotos e comparadas com a transformada de distância das arestas Canny, com perda robusta. O modo `MAPA=1` varre (v, z) e lista os mínimos locais, para ver se a solução é única ou se há um vale ambíguo.
- `perfil_faixa.py`, `luzes_topo.py`, `tri_vista.py`, `raio_plano.py`: perfis de borda por duas esferas, luminárias pelas vistas de zênite, triangulação de pontos marcados e interseção de raios com um plano horizontal.
- `sobrepoe.py` passou a subdividir as arestas em 3D antes de projetar: peças longas que passam perto da câmera desenhavam um leque falso.

**Medidas (eixo do forro girado −1,1° em relação a u):**

| Elemento | Resultado | Como |
|---|---|---|
| Giro do forro | −1,1° | bordas da faixa nas vistas de zênite da 19 (−0,84° e −1,37°) e da 20 (−1,7° e −0,7°); faixas de LED 0,4 m deslocadas entre as paredes leste e oeste |
| Faixa central, borda sul | v 12,89, z 3,82 | mínimo único nas duas esferas (o segundo custa o dobro) |
| Faixa central, borda norte | v 11,36, z 3,91 | mínimo único, mas a 20 pode estar vendo o topo da face; fundo adotado plano a 3,86 ± 0,05 |
| Pontas da faixa | u 11,4 e 29,5 | fim da faixa contra as paredes oeste e leste, pela 19 e pela 20 (29,38 e 29,59); 1,6 m de cada parede, centrada no auditório |
| Sanefão da boca de cena | fundo 3,48, de v 8,0 a 9,42; face sul até 3,87; u 13,6 a 27,5 | borda sul 9,33 pelo ajuste 19-20 e 9,5-9,65 pela 20 sozinha (quase embaixo dela); a face oeste vista pela 20 dá 13,62 na base e 13,28 no topo projetado, a mesma face |
| Plano inclinado norte | 3,87 → 4,09, inclinação 0,088 | junção na parede leste retificada pela 19 |
| Dobras do lado sul | v 14,41 z 4,13 e v 15,62 z 4,19 | a segunda é mínimo único; a primeira é um vale ambíguo desempatado pelas junções nas paredes |
| Sanca do fundo | 3,75 | junção na parede do fundo: 3,77 pela 19 e 3,73 pela 20 |
| Grade de luz | 3,55-3,63 (**estimada**) | pontos LightGlue 19-20 em v 6,8-7,05 com z 3,5-3,9; o modelo tinha 4,1 |

**Incerteza e o que não fechou.** Olhando para leste, a 20 lê os detalhes da parede 0,13 m abaixo da 19; olhando para o sul, as duas concordam a 0,04 m. A linha entre as câmeras, pelos 1.106 casamentos LightGlue, põe a 19 só 0,03-0,06 m abaixo do valor atual, então a causa mais provável é a inclinação da 20 nessa direção (a correção é de 0,8° ali). Rumo e inclinação relativos não ficam determinados pelos casamentos (±1,2° a ±1,5°), porque eles se concentram ao longo da linha entre as câmeras. Por isso as alturas do forro valem ±0,07 m, e a borda sul do sanefão tem 0,2 m de diferença entre as duas esferas.

**Primeiro ajuste local errado.** O ajuste por mínimos quadrados a partir do chute fez arestas pularem para vizinhas (boca de cena em z 3,09, topo da face norte fora do lugar), com incertezas minúsculas e sem sentido. A varredura exaustiva (`MAPA=1`) e a sobreposição de conferência evitaram adotar esses valores.

**Resultado:** auditoria da 19 de 0,86° para 0,67° (p90 3,44° → 3,09°) e da 20 de 0,86° para 0,74° (p90 4,64° → 3,95°). Testes: 0 linhas anuladas, 0 peças soltas, 1 balanço (o beiral real da entrada). Caminhada: 62 ligações ok. Auditoria completa (60 esferas): mediana de 0,714° para 0,688°; a 21 (saguão) foi de 0,516° para 0,59° só por quantização (setores, p90, fração abaixo de 1° e mediana robusta iguais).

### Sobreposição com oclusão e ajuste por renderizar-e-comparar

**Por que.** O `sobrepoe.py` desenha todas as arestas do modelo, inclusive as escondidas atrás de outras peças, o que polui a imagem. As arestas também vêm só dos vértices, e dobras da mesma cor (forro branco) não aparecem na auditoria, que tira arestas da cor renderizada. O método padrão de vanguarda é renderizar o modelo do ponto da câmera com oclusão e comparar.

**Ferramenta pronta usada: Open3D 0.20** (`RaycastingScene`, Embree em CPU). Tem roda para ARM (aarch64) no pip, 48 MB. Foi instalada isolada, sem dependências, numa pasta de trabalho fora do repositório. O pacote importa `plotly` e `dash` ao iniciar, só para gráficos web; uma pasta de módulos vazios supre isso, sem mexer no pacote. O `pycolmap` não tem roda para ARM, e o LIMAP exige compilar o COLMAP; nenhum dos dois foi instalado. Uso: `PYTHONPATH=<open3d>:<módulos vazios>`. Velocidade: 1 milhão de raios em cerca de 0,05 s numa cena simples; uma panorâmica inteira com o modelo todo (346 mil triângulos) leva cerca de 3,6 s.

**`sobrepoe_raios.py`.**
- Cada pixel da foto vira um raio, com a inclinação desfeita; a inversão foi conferida contra a fórmula direta, com erro máximo de 0,00001° em todas as esferas.
- O raio devolve o triângulo visto e a distância.
- A aresta geométrica (verde) aparece onde muda o plano (normal > 8°), há salto de profundidade (> 3%) ou passagem para o vazio; a aresta só de cor aparece em ciano.
- Também mede a distância das arestas geométricas à aresta Canny mais próxima da foto.

Nas 60 esferas (`data/rogacionista/auditoria_raios.json`), a mediana por esfera fica em 0,38°. As piores são 27 (2,13°), 55 (1,26°), 58 (1,16°), 57, 56 e 54 (0,8-0,94°), 23 e 18. Conferi a olho: na 19, cassetes, luminárias, portas e frente do palco caem sobre a foto.

**`ajusta_render.py`.** Otimiza parâmetros de uma peça candidata (`tools/rogacionista/candidatos/*.py`), ou a pose de uma esfera (`pose_delta`), renderizando por raios a cada avaliação.
- **Custo simétrico:** média da distância das arestas do modelo às da foto mais média da distância das arestas da foto às do modelo, truncadas em 2°. O segundo termo pune peça faltando.
- **Busca:** Nelder-Mead em várias partidas.
- **Perfil de custo:** em ±1 e ±2 meios-passos por parâmetro, para distinguir mínimo nítido de parâmetro não determinado.

**Sala rosa (esfera 27).** O forro estava "simplificado para plano". A sobreposição mostrou um arco, que era uma viga reta leste-oeste vista de baixo. As vistas de zênite e retilíneas mostraram a forma completa: sanca no perímetro, viga e painéis mais altos.

| Parâmetro | Resultado | Determinação |
|---|---|---|
| Fundo da viga e da sanca | 2,94 (2,92 na 2ª melhor partida) | perfil nítido (+0,09 a +0,36 de custo) |
| Painéis | 3,20 (3,18) | nítido |
| Viga | v 25,52 a 26,33 (25,54-26,34) | nítido |
| Larguras da sanca | N 0,45, S 0,43, L 0,25, O 0,55 | **não determinadas**: perfil plano, partidas de 0,25 a 1,0 m; estimadas |

A nota da 27 continua alta (2,05°): é dominada pelas ripas do painel de madeira, milhares de arestas em espaçamento diferente do real, e não pela forma.

**Sala de música (esfera 55): inconsistência medida, não corrigida.**
- **Linhas giradas:** as linhas do forro na vista de zênite saem a +5,6° dos eixos do prédio, medido pela orientação dos gradientes, linear com o rumo (5,57 + 0,99·Δrumo). As outras esferas ficam a menos de 1,3° (54: 0,56; 27: 0,80; 56: −0,87; 19: −0,98, o giro do forro do auditório).
- **Hipóteses testadas por renderizar-e-comparar, com o mobiliário medido da própria 55 retirado:**

| Hipótese | Custo |
|---|---|
| Inicial | 2,84 |
| Só rumo | 2,64 (Δrumo −5,0 a −6,8°) |
| Só paredes norte e sul livres | 2,70 (giradas 3,5° e 4,5°) |
| Paredes e rumo | 2,61 (Δrumo −3,9°, paredes ainda giradas cerca de 3°) |

- **Por que nenhuma foi adotada:** a olho, a quina noroeste fica 12-15° fora em todas. As quinas do lado sul batem com as paredes no rumo atual (−14,39 contra −14,35; −9,70 contra −9,6) e deixam de bater com o rumo corrigido.
- **Causa provável:** a altura da câmera (abaixo). As distâncias da sala foram medidas na planta do piso supondo tripé de 1,75 m.

**Altura da câmera na ala sul de cima: evidência de tripé de cerca de 1,9-2,0 m.**
- **Largura do corredor:** com 1,45 m entre a parede das salas (u −9,45) e a do ginásio (−8,0) e os rodapés vistos perpendicularmente, a altura sai 1,98 m na 54, 1,96 na 56 e 1,85 na 58.
- **Esfera 58:** a parede da frente tem base a −71,1° e topo a 48,8°. Com 1,75 m, a parede fica a 0,60 m e o forro a 2,44 m do piso; com cerca de 2,0 m, a parede fica a 0,69 m, onde está no modelo, e o forro a cerca de 2,8 m. O modelo usa 3,0 (`ZUC = piso + 3,0`, nunca medido).
- **Contraponto:** a planta do piso da 55 aponta no sentido contrário, e a largura de 1,45 m pode depender dessas mesmas fotos.
- **Tentativa que falhou:** a triangulação LightGlue do piso não serviu (0 a 10 pontos por par: piso liso e abaixo da faixa extraída).
- **Próximo passo:** resolver juntas a altura das câmeras 52 a 59 e o forro da ala, com renderizar-e-comparar sobre várias esferas, antes de mexer nas peças medidas a partir delas.

### Modelo como dados: tabela de medidas (começando pela ala sul de cima)

**Por quê.** O modelo era só código: o `modelo_patio.py` tinha 2.398 linhas, cerca de 4.800 números escritos direto, 810 caixas, 168 cilindros e 575 laços. A tabela `modelo_patio_pecas.csv` registra só a evidência de cada peça. Quando uma base muda (pose, altura de câmera), os números derivados dela ficam espalhados e a conta só existe em comentário. A correção pendente da altura das câmeras 52 a 59 exige saber o que depende dela.

**Formato: `data/rogacionista/medidas.csv`.** Uma linha por medida, com estas colunas:

| Coluna | Conteúdo |
|---|---|
| `nome` | nome usado no código |
| `valor` | número ou expressão com outros nomes e + − × ÷ |
| `unidade` | unidade |
| `situacao` | medida, estimada, inferida, suposta ou derivada |
| `metodo` | como foi obtida |
| `fontes` | esferas e referências |
| `incerteza` | quando conhecida |
| `dep_camera` | esferas de cuja altura de câmera o valor depende |
| `observacao` | observação bruta estruturada, quando registrada |
| `nota` | observações livres |

- **`medidas.py`:** lê a tabela. Avalia as expressões por árvore sintática, sem `eval`. Acusa cabeçalho errado, nome inválido ou repetido, situação desconhecida, nome indefinido, chamada de função e ciclo.
- **`testa_medidas.py`:** testa cada um desses erros. Testa também que a expressão sai idêntica bit a bit à conta original em Python.

**Prova de que a migração não mexeu em nada (`equivalencia.py`).**
- **O que compara:** os GLB gerados antes e depois, malha por malha: índices exatos, posições, cores, instâncias, texturas e o CSV de peças.
- **Gerador:** é determinístico (duas rodadas do mesmo código dão diferença zero).
- **Teste negativo:** o comparador acusa uma mudança de 1 mm e aponta o vértice.
- **Tolerância:** 1e-9 m. Isso aceita arredondamento de ponto flutuante: só 1 de 8 contas de borda de caixilho sai idêntica bit a bit em precisão dupla, e o GLB grava em precisão simples. Qualquer mudança real a partir de 1 µm é acusada.
- **Resultado:** as cinco etapas da ala saíram equivalentes, com diferença máxima zero no GLB.

**Ala sul de cima migrada.** São 106 medidas:

| Situação | Quantidade |
|---|---|
| Medida | 63 |
| Estimada | 30 |
| Suposta | 5 |
| Inferida | 4 |
| Derivada | 4 |

Os blocos foram:
- constantes da ala;
- aberturas do corredor, porta do fim sul e venezianas;
- sala de música;
- laboratório: janelas, pilar e TV, divisória, bancadas;
- passagem, hall da 52, degraus, quadrado do piso, gaiola e escada azul.

Há 80 medidas que dependem da altura de câmera de alguma esfera entre 52 e 59; 16 delas têm a observação bruta estruturada. Ficaram no código os números construtivos (espessura de parede, folgas de caixilho, afastamentos anti-cintilação, contagens) e o mobiliário estimado (monitores, cadeiras). Ainda dependem de nomes definidos no código: `FF`, `GW` e `CU1`.

**`confere_obs.py`.** Recalcula cada medida a partir da observação bruta, com as poses atuais, e mostra a diferença para a tabela. Tipos de observação:
- distância no piso retificado, com a altura de câmera usada;
- raio até uma parede conhecida, que pode referir nomes da tabela;
- elevação a uma distância.

Com `--alt esfera=altura`, mostra o valor que sairia com outra altura de câmera. As paredes recalculadas são propagadas aos pontos sobre elas. Limitação: a pose da esfera fica fixa no cenário. Já revelou:
- **Ponta oeste do quadro (`QD_U0`):** a observação dá −14,53, além da parede (−14,35); a tabela tinha −14,2, ajustado sem registro.
- **Janelas da sala de música:** ficam 0,07 m ao norte da observação, de forma sistemática.
- **Câmera da 55 a 2,0 m:** as paredes da sala iriam para 24,87 e 31,39, e a sul passaria a conflitar com a parede norte do laboratório vista pela 56 (31,05). Por isso a altura das câmeras e as paredes precisam ser resolvidas juntas.

**Próximas etapas.**
1. Peças simples como linhas de uma tabela de peças.
2. Migrar `FF`, `GW`, `CU1` e as outras regiões, cada uma com prova de equivalência.
3. Na correção da altura das câmeras, passar as medidas observadas a serem recalculadas pela observação.

### Ala sul de cima: altura das câmeras e pé-direito medidos (e aplicados pela tabela)

**O problema.** As esferas 54 a 59 estavam com a câmera a 1,75 m do piso, valor suposto. O pé-direito da ala era 3,0 m, também suposto. Várias leituras apontavam para tripé mais alto (a 52 está a 2,03 m pela mureta) e forro mais baixo (esfera 58).

**Altura relativa entre câmeras (`alturas_lg.py`).**
- **Método:** para cada par de esferas, ajusto pelos casamentos LightGlue a elevação da linha entre as câmeras e o rumo relativo. Com as câmeras quase niveladas, Δz = L·tan(elevação) sai preciso mesmo com erro na distância L. As alturas saem por mínimos quadrados sobre o grafo, e os laços conferem.
- **Teste cego:** a partir só da 45 (z 5,16 pelos pedestais), a cadeia prevê a 43 em 5,066 (medido 5,07), a 47 em 5,167 (5,17) e a 44 em 5,236 (5,18, ±0,064). A 46 sai 0,21 acima, mas a medida dela pelos pedestais já tinha inclinação fixada à mão.
- **Resultado na ala:** 54, 55, 56, 57 e 59 estão na mesma altura, ±0,03 m. Os laços 54–55–56, 55–56–59 e 56–57–59 fecham a ±0,03.
- **Pares descartados:**
  - 56–58 não fecha o laço com a 59 (erro de 0,10 m);
  - 57–58 tem só 15 casamentos coerentes;
  - 50–51 pede rumo relativo de −80°;
  - a ligação ao mezanino por 48–49–53–52 põe a ala a 0,7 m do piso, o que é absurdo (49–53 e 52–53 são fracos).
- **Casamentos falsos achados:** há casamentos entre esferas do térreo e da ala de cima (27–54, 27–55, 27–56, 31–54, 31–56, 31–58, 32–56, 33–56, 34–57, 34–59, 36–58, 25–55), sem linha de visão entre os andares. São falsos, em padrões repetidos. Eles entraram no ajuste global rejeitado antes, o que explica parte da falha dele nessa ala.

**Altura absoluta pela razão das elevações de portas (`altura_porta.py`).** Com folha de altura H conhecida, h = H·tan(−e_base)/(tan e_topo − tan e_base), sem depender da distância. As bordas são lidas por perfil de intensidade numa vista de alta resolução e conferidas a olho. A folha de 2,10 m é a mesma validada no térreo (porta da Sala 15).

| Esfera | Porta | Distância | Altura da câmera |
|---|---|---|---|
| 58 | fim sul, de frente | 3,0 m | 1,848 pela base; 1,83 pela maçaneta |
| 59 | porta branca da divisória | 3,9 m | 1,82 a 1,85 pela maçaneta (a base fica escondida) |
| 54 | fim sul, de longe | 19 m | 1,90 |
| 56 | fim sul, de longe | 13 m | 1,76 |

De longe, 0,4° de erro de inclinação já muda a altura em cerca de 0,1 m; de perto, em cerca de 0,01 m. **Adotado: 1,84 ± 0,05 m** (`ALT_CAM_ALA`), com a incerteza vindo principalmente da folha de 2,10.

**Tentativas que não serviram.**
- **Triangulação da parede do ginásio entre 54 e 56:** só 17 pontos, muito espalhados.
- **Venezianas contra as janelas do ginásio:** pela altura, a câmera ficaria a 1,57 m, o que contradiz as outras leituras. A veneziana do lado do corredor não tem a mesma altura que o caixilho visto do ginásio. A comparação horizontal mostrou erro de rumo nas janelas distantes (até 3 m na 58).

**Pé-direito (`RAZAO_FORRO`).** A razão (forro − câmera)/(câmera − piso), lida numa parede, não depende da distância:

| Esfera | Parede | Razão |
|---|---|---|
| 54 | parede do ginásio retificada | 0,391 |
| 56 | parede do ginásio retificada | 0,442 |
| 58 | parede de frente (+48,8° e −71,1°) | 0,391 |

A média é 0,408, e o pé-direito fica em 1,84 × 1,408 = **2,59 m**. O forro passa a z 5,96, e não 6,37: o valor suposto estava 0,4 m alto. Ainda faltam no modelo a viga rebaixada que cruza o corredor e a sanca junto ao topo da parede do ginásio, vistas na 58.

**Aplicação pela tabela.** Cada medida da ala que depende da câmera virou expressão de `ESC_ALA` = `ALT_CAM_ALA`/`ALT_CAM_ANT` (1,0514). A classificação ficou registrada na nota de cada medida:
- **Alturas lidas a distâncias tiradas do piso (escalam):** venezianas, verga das portas de vidro, janelas e quadro da sala de música, janela da divisória, violões.
- **Alturas lidas a distâncias independentes (somam a mudança da câmera, +0,09):** janelas e TV do laboratório, porque a posição da 57 veio da largura das janelas.
- **Paredes tiradas do piso (escalam em torno da referência):** corredor a partir da face do ginásio, paredes da sala de música a partir da 55, fim sul a partir da 58.
- **Poses:** câmeras de 54 a 59 a 5,21; 54, 56 e 58 em u = −8,757 (distância ao ginásio escalada); 55 em u = −12,699. As posições v e as das esferas 57 e 59 ficaram como estavam.
- **Posições ao longo das paredes medidas por rumo** (quadro, primeiro violão, janelas da sala de música): valor antigo mais a variação da observação recalculada, para preservar ajustes anteriores.

**Prova da reescrita.** Com `ALT_CAM_ALA` = 1,75 e o forro antigo, o modelo saiu equivalente ao anterior (diferença zero). Só então os valores medidos foram aplicados.

**Resultado** (sobreposição por raios, mediana e p75 em graus, antes → depois):

| Esfera | Mediana | p75 |
|---|---|---|
| 54 | 0,81 → 0,73 | 3,23 → 2,31 |
| 55 | 1,26 → 1,21 | igual (2,77) |
| 56 | 0,92 → 0,81 | 2,62 → 1,85 |
| 57 | 0,94 → 0,86 | 2,66 → 2,43 |
| 58 | 1,16 → 0,92 | 3,00 → 2,54 |
| 59 | igual (0,56) | 1,50 → 1,44 |

A 52 e a 53, que não mudaram, ficaram iguais. A olho, a junção forro-parede na 58 passou de y 105 para 190, contra 175 na foto. A caminhada passa nas 62 ligações. `confere_obs.py` agora usa a altura atual de cada câmera, e as paredes e alturas observadas concordam com a tabela.

**Auditoria completa** (60 esferas): só a ala mudou, e toda ela melhorou:

| Esfera | Mediana |
|---|---|
| 54 | 1,375 → 1,031 |
| 55 | 1,719 → 1,375 |
| 56 | 1,375 → 1,083 |
| 57 | 1,203 → 1,106 |
| 58 | 1,891 → 1,450 |
| 59 | 0,739 → 0,688 |

Na sobreposição por raios das 60 esferas, só há melhoras (27, 54 a 58), nenhuma piora.

**Furo achado no Chrome e corrigido.** Olhando para o norte a partir da 56, aparecia uma lasca rosa junto ao piso, sob as portas de vidro da sala de música: era o forro da sala rosa, no térreo. Sob as aberturas da parede oeste do corredor, a espessura da parede (0,15 m) ficava sem piso, e o térreo aparecia pela fresta. O defeito era antigo. Agora cada abertura tem soleira. **O detector de furos não acusou o problema nem antes nem depois**: ele só marca onde o modelo mostra o fundo vazio, e aqui o raio passava pela fresta e achava outra superfície. Fica registrado como lacuna de cobertura do método.

**Divergência entre as auditorias.** Com a soleira, a sobreposição por raios da 56 melhora (0,81 → 0,78; p75 1,85 → 1,78), mas a auditoria antiga piora (1,08 → 1,16), num setor só (0,86 → 3,0). A auditoria antiga tira as arestas da cor renderizada em baixa resolução, e a emenda entre soleira e piso, de mesma cor, gera uma aresta falsa. Adotei a medida geométrica. Um setor da 56 com valor 65,95, igual antes e depois, é artefato da auditoria antiga (setor sem arestas).

**Em aberto.**
- **Sala de música:** o giro de +5,6° das linhas da 55 continua sem solução rígida.
- **Esfera 52:** o par 52–54 põe a 52 0,09 m abaixo dos 2,03 da mureta (2,7σ).
- **Corredor:** viga e sanca do forro ainda não estão no modelo.

### Sala de música (esfera 55): rumo errado em 8°, pose refeita e um conflito de referencial exposto

**Rumo.** As linhas da sala saíam giradas +5,6° na vista de zênite. Com a altura de câmera corrigida (1,80), a detecção automática dos quatro rodapés (`rodape_plano.py`: transição parede/piso coluna a coluna na retificação de cada parede, reta por RANSAC, conversão exata para a posição real) dá paredes giradas −8,8°, +0,8°, +7,5° e −10,8° com o rumo gravado (358,1). Com Δrumo −7,6° as quatro ficam a menos de 1,4° dos eixos, e com −9° a menos de 1,3°. Os casamentos com a 54 dão −7,6° de forma independente. O rumo de 358,1 estava errado em cerca de 8°.

**Posição.** O v da 55 (28,30) tinha sido fixado pela veneziana vista pela porta, com o rumo errado. As paredes da sala foram medidas a partir da própria 55 e andam junto com ela. Só são externas a porta, a parede do corredor e o ginásio. A pose foi refeita com essas referências e com os casamentos com a 54 (`ajusta_pose_obs.py`): **(−13,27; 28,93), rumo 350,5**. Os casamentos coerentes com a 54 sobem de 25 para 213 de 681, e a parede do ginásio vista pela porta fecha a ±0,08 m.

**A porta era maior.** Pela 54, numa vista larga com as bases dos batentes cruzadas com o piso (`tri_vista.py --piso`), o conjunto de vidro vai de v 27,70 a 30,43 (2,73 m): duas folhas, com puxadores em 28,55 e 29,73, e painéis fixos. O modelo tinha 1,5 m, que eram só as folhas. A largura angular do conjunto vista pela 55 (40°, centrada no rumo 84,7) confirma a pose nova.

**Paredes e peças medidas na pose nova** (rodapé detectado e retificação no plano real de cada parede):

| Elemento | Resultado |
|---|---|
| Parede norte (face) | 25,60 |
| Parede sul (face) | 30,62; a 56 já via a parede norte do laboratório em cerca de 30,5, conflito antigo agora resolvido |
| Parede leste (face) | −9,65, contra −9,64 do corredor |
| Quadro | u −14,02 a −10,86, de 0,69 a 1,99 m |
| Violões | 5 na parede norte (u −14,75 a −11,80) e 3 na oeste, junto à quina; corpo de 0,79 a 1,40 m, braço até 1,83 |
| Ar-condicionado | parede sul, de −12,84 a −11,86, a partir de 2,15 m |
| Armário cinza | quina nordeste, −10,68 a −9,70, 1,99 m (novo) |
| Janela oeste | v 27,62 a 30,51 pela 55; **27,66 a 30,51 pela 54, de forma independente**; de 0,95 a 2,13 m |

Antes eram 9 violões a cada 0,38 m e um quadro de 3,9 m, leituras feitas com o rumo errado.

**Conflito de referencial em aberto: a parede oeste.**

| Fonte | Parede oeste da sala de música |
|---|---|
| Esfera 55, a 2,0 m | −15,27 (face) |
| Esfera 54, pela porta, a 6,35 m | −15,09 |
| Esfera 53, parede leste do corredor oeste de cima (162 colunas, reta) | −14,55 (o modelo tem −14,5) |
| Esfera 53, parede oeste do corredor | −18,04 (o modelo tem −18,1) |
| Esfera 59, laboratório | oeste −14,4 a −14,5 (ruidoso, bancadas na frente) e leste −9,2 a −9,4, dentro do corredor; a 59 também estaria 0,3 m a leste |

O referencial da ala (54 a 59, ancorado na parede do ginásio) e o da 53 (corredor oeste, posição absoluta pela escada azul, ±1 m) divergem 0,7 a 0,85 m em u nesse trecho. Não pode ser parede grossa: a sala tem janela para o corredor. Mover a parede oeste para −15,27 a faria entrar 0,9 m no corredor que a 53 vê reto. Por isso **a parede oeste ficou em −14,35**. A 55 está na pose externamente correta, e a sobreposição dela piora (0,81° → 1,04°): o erro aparece onde está, no lado oeste, em vez de ser compensado por uma pose errada. As peças da parede oeste (janela, violões) estão no v medido, sobre a parede do modelo.

**Para resolver:** ligar os dois referenciais por pares de esferas com linha de visão comum (52–53 e 52–54 são fracos: 63 e 86 casamentos coerentes). Uma possibilidade é refazer a extração em resolução maior nessas esferas, ou ler a gaiola e o hall nas duas.

**Conferência:**
- **Sobreposição por raios:** 53 0,33 (sem mudança), 54 0,69, 55 1,04, 56 0,78.
- **Caminhada:** 62 ligações.
- **Testes do modelo:** sem peças soltas nem código anulado.
- **Chrome:** sala vista da 55.
- **Outras ferramentas:** `retifica_plano.py` ganhou plano horizontal (z=) e `DH`; `sobrepoe_raios.py` ganhou `POSES` (poses alternativas para teste); `confere_obs.py` usa a altura atual de cada câmera.

**Altura de câmera revista: 1,80, e não 1,84.** A porta do fim sul tem bandeira em arco. Os 1,848 supunham folha de 2,10 até o início do arco; com a abertura inteira, sai 1,75. A porta branca retangular da divisória (pela 59) dá 1,82 a 1,85. A sobreposição com a geometria reescalada é quase insensível à escala: a soma das medianas de 54 a 59 dá 5,10, 4,85, 4,94 e 5,09 para 1,75, 1,80, 1,84 e 1,90. Adotado **1,80 ± 0,05**: câmeras a 5,17 e forro a 1,80 × 1,408 = 2,53 m.

### Conflito da parede oeste da ala: o que foi medido e por que ainda não fecha

**A 53 e a ala concordam no hall.** Pela 53, a base da grade da gaiola, a 8,5 m, cai em u ≈ −7,84 (três pontos, de −7,80 a −7,89). O modelo, lido de perto pela 52, tem −7,8. Não há deslocamento de referencial no hall.

**A linha que a 53 vê em −14,55** (v 23,5 a 30) é de fato a parede leste do corredor oeste no trecho da sala de música: na retificação aparecem as janelas e as divisórias.

**O sistema, com k = altura real da câmera da ala / 1,80:**

| Grandeza | Expressão |
|---|---|
| 54 | u = −8,0 − 0,741·k (ginásio a 0,741·k) |
| Parede oeste da sala | −8,0 − 7,09·k, pela 54 e pela 55, que concordam para qualquer k |
| Parede leste da sala | −8,0 − 1,47·k |
| Face do corredor | −8,0 − 1,49·k − 0,15; fecha com a anterior a 0,13 m para qualquer k |
| Parede oeste pela 53 | −14,40 (face do corredor −14,55, parede de 0,15) |

Com a última igualdade, k = 0,903 (câmera a 1,63 m). Com k = 1 (1,80 m), a 53 teria de estar 0,39 m mais a oeste.

**Altura da câmera da ala, evidências independentes:**

| Evidência | Resultado |
|---|---|
| Fechamento horizontal acima | 1,63 |
| Porta do fim sul (58): h = 0,880·H | 1,80 com folha de 2,05 até o arco; 1,63 com 1,85 |
| Porta branca da divisória (59), pela maçaneta | 1,82 a 1,85, se a maçaneta estiver a 1,0–1,05 |
| Cadeia de casamentos 52 → 54 (Δz −0,10), com a 52 a 2,03 m pela mureta lida pela 53 | 1,90 |
| Quadrado de hidrante no piso (0,775 m lido a 1,75 m) | 1,58 (0,70), 1,81 (0,80) ou 2,26 (1,00); a norma do DF não foi achada, e a do RJ dá 1,00 de lado externo |

A mesma cadeia de casamentos põe a 53 a 2,13 m do piso, contra 1,71 na pose. Com 2,13, a grade da gaiola vista pela 53 cairia em −5,6, e não em −7,8, então o elo 52–53 (63 casamentos coerentes) não é confiável.

**Conclusão provisória.** São cinco incógnitas acopladas: u da 53, altura da 53, u da 55, altura da câmera da ala e face do ginásio no andar de cima. As ligações entre elas são fracas, e nenhuma leitura isolada decide. O modelo ficou como está (câmera a 1,80, parede oeste em −14,35) até o ajuste conjunto.

**Próximo passo: ajuste conjunto local** das esferas 52 a 59 e 53 (u, v, rumo, z), com:
- casamentos LightGlue entre as esferas de cima, sem os pares falsos entre andares (27–54, 31–56 etc.);
- leituras de piso e de parede com a dependência explícita da altura;
- razões de porta e a grade da gaiola;
- as paredes do corredor e o ginásio como estruturas compartilhadas.

O ajuste global anterior falhou nessa ala por incluir os pares falsos e não ter essas restrições estruturais.

### Ajuste conjunto da ala sul de cima (`ajuste_ala.py`): a escala da ala não sai das fotos

**Montagem.**
- **Incógnitas:** u, v, rumo e z das esferas 52 a 59 (inclusive a 53). Na estrutura: piso (FW), face do ginásio no corredor (G), faces do corredor da ala (Wc), sala de música (leste ME, oeste MW, norte SN, sul SS), laboratório (LE, LW), corredor oeste de cima (CE, CW), grade da gaiola (GX), fim sul (SE) e folha da porta do fim sul (HP).
- **Observações** (`data/rogacionista/ajuste_ala/observacoes.jsonl`, 798 direções brutas):
  - rodapés detectados automaticamente (`rodape_plano.py` com `OBS_SAIDA`): o raio cruza o piso e tem de cair no plano rotulado;
  - pontos marcados (`tri_vista.py --piso`);
  - a gaiola pela 52, reconstruída da observação registrada;
  - topo e base da porta do fim sul;
  - casamentos LightGlue.
- **Pesos e relações:** cada grupo (esfera, plano) vale no máximo cerca de 10 observações. Relações: espessura de parede 0,15, laboratório alinhado à sala, grade 0,2 além do ginásio e, na variante "ligada", parede oeste da sala = parede leste do corredor + 0,15.
- **Prioridades:** G = −8,0 ± 0,05 (térreo) e FW = 3,37 ± 0,05 (escada e pedestais); poses fracas.

**Tentativas descartadas.**
1. **Com todos os pares de casamentos:** os rumos saltam até 19° (57) e a 53 anda 2,6 m. Os pares 54–59, 55–56, 55–59, 56–57, 57–58 e 52–54 têm só 1 a 7 casamentos coerentes na pose atual: são falsos, de janelas e bancadas repetidas.
2. **Só com os 5 pares consistentes** (52–53, 54–55, 54–56, 56–58, 57–59, com 31 a 158 coerentes) **e a folha da porta solta:** as câmeras "descem" até 0,5–0,8 m do piso e a porta encolhe para 0,6–1,0 m.

**Achado central: a escala da ala não é determinada pela geometria das fotos.** Os casamentos dão só direções. Com as paredes livres, ampliar ou reduzir tudo em torno da parede do ginásio é igualmente compatível. Prova:

| Folha da porta fixada | Custo final | Altura das câmeras 54 a 59 | Parede oeste da sala (MW) | Corredor (CE) | u da 53 |
|---|---|---|---|---|---|
| 1,85 | 15 459 | 1,44 a 1,61 | −13,75 | −13,91 | −15,56 |
| 2,00 | 15 464 | 1,56 a 1,74 | −14,22 | −14,36 | −16,14 |
| 2,10 | 15 467 | 1,64 a 1,82 | −14,52 | −14,67 | −16,53 |

Os custos são praticamente iguais. Assim, o "1,63 m" da rodada anterior também não era independente: a 53 está na mesma bolha sem escala, e só a folha suposta, o quadrado de hidrante ou a mureta lida pela 53 (que depende da altura da própria 53) dão escala.

**Escala externa: a janela do ginásio vista de frente.** As janelas da parede oeste do ginásio foram medidas por dentro, no referencial do térreo. Pela 54, a janela bem em frente (28,19 a 29,66) mede 1,47 m, contra 1,49 por dentro, o que dá k ≈ 1,01 e câmera a cerca de 1,82 m, compatível com a folha de 2,10.
- **Janelas distantes:** servem pouco, porque vistas de lado 1° de rumo desloca a borda 0,3 a 0,8 m.
- **Janela da 56:** a 1,1 m de lado, dá 1,64 m, mas 1° de rumo muda a largura em 0,08 m.
- **Altura da janela:** 1,07 m pelo corredor, contra 1,18 pelo ginásio. Aponta para câmera mais alta, mas caixilho e vão podem ter alturas diferentes.

**Melhor estimativa: folha de 2,10 m, variante ligada** (`relatorio_porta2.10.txt`).
- **Fecha o corredor:** a 53 fica onde está (u −16,53 contra −16,40) e o corredor oeste sai em −14,67, contra −14,55 lido por ela.
- **Fecha a sala:** a parede oeste da sala de música fica sobre a do corredor (−14,52).
- **Mudanças:** 55 em u −12,68, câmeras de 54 a 56 a cerca de 1,65 m e de 57 a 59 a 1,75–1,82.
- **Relação violada:** a parede leste da sala (lado da sala) e a face do corredor saem quase no mesmo plano (+0,04, contra −0,15 esperado). As leituras pelo corredor são poucas (2 e 5 pontos pela 54 e pela 56).
- **Rumos que mudam:** 52 em +7,5°, 57 em +10,4°, 59 em −2,5° e 58 em −1,9°.

**Não aplicado.** Os rumos da 52 e da 57 precisam de conferência a olho: a 59 hoje acerta a foto a 0,46°, e uma mudança de 10° na 57 é grande demais para aceitar sem ver. Aplicar exige também passar a tabela para uma altura por esfera, e não mais uma altura única (`ALT_CAM_ALA`). Fica como próxima etapa, com equivalência e auditoria completas.

### Ajuste conjunto da ala, segunda rodada: escala independente, observações ruins identificadas e o laço que fecha

**1. Os rumos que o ajuste mudava estavam errados (conferência a olho).** Comparei a sobreposição por raios com o rumo atual e com o proposto, mantendo o resto igual:

| Esfera | Rumo atual | Proposto | O que a foto mostra |
|---|---|---|---|
| 52 | 344,0 | 351,5 | a veneziana azul do hall e a grade da gaiola coincidem só com o atual (mediana igual, 0,46, por coincidência; as imagens diferem) |
| 57 | 333,0 | 343,4 | a janela de quatro folhas e a porta de vidro coincidem só com o atual |
| 58 | 87,6 | 85,7 | a porta do fim sul coincide com o atual; com o proposto, desloca-se para a direita |

**2. As causas, identificadas e retiradas** (critérios registrados em `config_v2`, `v3` e `v5` em `data/rogacionista/ajuste_ala/`):
- **Rodapés tortos:** grupos de rodapé detectados com reta torta, quando as paredes reais são alinhadas aos eixos: laboratório oeste pela 57 (+13,6°, entre bancadas), pela 59 (−4,4°), 58 ginásio (−3,2°), 58 fim sul (+5,9°), 58 corredor (−2,5°) e 59 laboratório leste (−2,6°). Eles giravam as esferas para endireitar a reta.
- **Pares falsos:** 52–53 e 57–59 exigiam os rumos errados mesmo com prioridade de ±0,5°. São casamentos falsos coerentes entre si.
- **Perda robusta:** com perda soft-L1, uma prioridade violada em 15σ pesa pouco. Prender um parâmetro só por prioridade não funciona; é preciso retirar a observação ruim.

**3. Escala independente: largura das janelas do ginásio vistas de frente.** Observação nova no ajuste (`tipo='borda'`): dois raios às bordas do caixilho no plano do ginásio, com a largura verdadeira medida por dentro do ginásio (referencial do térreo): 1,49 m pela 54 e 1,46 m pela 56, σ 0,04.
- **Folha solta:** a folha da porta do fim sul sai **2,145 ± 0,049** (com todas as observações) e **2,059 ± 0,046** (sem os grupos ruins). As duas concordam com a folha padrão de 2,10.
- **Concordância:** duas escalas independentes (janelas do térreo e porta padrão) concordam.

**4. Solução (`relatorio_v5.txt`).**

| Grandeza | Antes | Solução v5 |
|---|---|---|
| Câmera acima do piso, 54 / 55 / 56 / 58 / 53 | 1,80 (53: 1,68) | 1,75 / 1,77 / 1,74 / 1,81 / 1,81 |
| 55 | (−13,27; rumo 350,5) | u −12,96, rumo 351,3 |
| 53 | u −16,40 | **−17,03 ± 0,20** |
| Corredor oeste de cima, face leste (CE) | −14,5 | **−15,06 ± 0,15** |
| Corredor oeste de cima, face oeste (CW) | −18,1 | **−18,80 ± 0,24** |
| Parede oeste da sala de música (face da sala) | −14,35 | −14,92 |
| Paredes norte e sul da sala | 25,60 e 30,62 | 25,85 e 30,76 |

**O laço fecha:** parede do ginásio → 54 → 55 → sala de música → parede leste do corredor oeste → 53 → grade da gaiola. A gaiola, que não foi forçada, sai a +0,194 da face do ginásio (esperado +0,20). As larguras das janelas fecham a 1–2 cm. A 53 passa a 1,81 m do piso, igual à ala, contra 1,68 suposto antes.

**Única relação violada:** as duas faces da parede leste do corredor da ala (lado da sala, ME, e lado do corredor, Wc) saem 0,07 m em vez de −0,15. As leituras do lado do corredor são poucas (2, 5 e 25 pontos) e ficam entre portas de vidro.

**Plausibilidade:** a face leste do corredor oeste de cima (−15,06) fica 0,2 m a oeste da face do corredor do térreo logo abaixo (−14,85), e não mais 0,35 m a leste.

**Em aberto na 58:** o par 56–58 ainda gira a 58 para 85,1, que a foto desmente. Só afeta a própria 58.

**5. Não aplicado ainda.** Aplicar significa:
- mover a 53 e o corredor oeste de cima (CU0 e CU1), que afetam a cantina, a ligação com a passarela (abertura noroeste), o mezanino e a rampa;
- passar a tabela para altura por esfera;
- refazer as paredes da sala de música;
- conferir tudo: sobreposição, auditoria, caminhada, Chrome e furos.

Fica como próxima rodada.

### Aplicação do ajuste conjunto: corredor oeste de cima, esferas 53 a 59 e sala de música

**Antes de aplicar: a pose nova da 53 confere com o térreo?** Na sobreposição da 53, no setor da escada azul e do recuo, a pose nova desalinha a janela do recuo e a escada (mediana 0,39 → 0,46). Mas esse teste é circular: a 53 tinha sido posta "pela escada azul, vista nas esferas 22 e 53: ±1 m". Duas evidências independentes apoiam a solução:
- **Janelas do patamar:** as janelas oeste do patamar, medidas pela 49, ficam em u −18,77. A face oeste do corredor da solução sai em −18,80 (no modelo era −18,1).
- **Empilhamento sobre o térreo:** no térreo, da face do corredor oeste (−14,85) à face do ginásio (−8,0), são 6,85 m. Na ala, da parede oeste da sala de música (−14,92) ao ginásio, a solução dá 6,92 m. As paredes de cima caem sobre as de baixo.

**O que foi aplicado** (referência salva: `modelo_patio_v48.py`, tabela, poses e GLB anteriores):

| Item | Antes | Depois | Fonte |
|---|---|---|---|
| Corredor oeste de cima, faces (CU0, CU1) | −18,1 / −14,5 | −18,80 / −15,06 | ajuste v5 |
| Esfera 53 | (−16,40; 17,35; 166,35; 5,05) | (−17,026; 17,35; 166,58; 5,151) | ajuste v5 |
| 54 / 55 / 56 | — | (−8,745; 29,102; 81,29; 5,125) / (−12,958; 29,096; 351,33; 5,136) / (−8,691; 34,252; 263,34; 5,105) | ajuste v5 |
| 57 / 59 | u −12,02 / −12,50 | −12,37 / −12,85 | posição deles era relativa à parede oeste do laboratório (rodapés: oeste a ~1,97 m da 59 e ~2,6 m da 57, leste a ~3,2 m da 59) |
| 57 a 59, z | 5,17 | 5,14 (58: 5,18, valor do ajuste) | |
| `ALT_CAM_ALA` | 1,80 | 1,77 (média de 1,74 a 1,81) | ajuste v5 |
| Paredes norte e sul da sala de música (faces) | 25,60 / 30,62 | 25,85 / 30,757 | ajuste v5 |
| Peças lidas pela 55 (quadro, violões, ar, armário, janela) | — | transformadas da pose antiga para a nova (escala 0,981) | |
| Armário | — | encostado na face leste do modelo | a leitura transformada cairia dentro da parede |
| Mesas do refeitório (lidas pela 53) | — | u transformado (escala 1,059) | |
| Peças do laboratório lidas pela 57 e pela 59 (divisória, porta, janela interna, bancadas) | — | −0,35 m em u | |
| Referência da porta da sala | v 29,03 | v 29,102 (54) | |
| Faixa de piso | — | nova, de −15,06 a −14,85 (v 4,9 a 15,55) | fechava uma fresta de 0,21 m até a borda do recuo medido pelo térreo |

**Conferência:**
- **Testes do modelo:** sem código anulado nem peças soltas; o balanço é o beiral real. Tabela carrega (123 medidas). Caminhada: 62 ligações.
- **Sobreposição por raios, 60 esferas:** mediana geral igual (0,375).

| Esfera | Mediana antes → depois |
|---|---|
| 55 | 1,16 → 0,81 (p75 2,54 → 1,50) |
| 56 | 0,78 → 0,69 |
| 59 | 0,56 → 0,46 |
| 52 | p75 1,27 → 1,16 |
| 57 | p75 2,26 → 2,08 |
| 58 | 0,92 → 1,04 (ver abaixo) |
| 53 | 0,33 → 0,35 (p75 0,86 → 1,04) |
| Térreo e mezanino (22, 26 a 28, 46 a 51) | sem mudança |

- **Esfera 53:** a piora é a escada e o recuo, posicionados pelo térreo com ±1 m. Pela solução, eles ficam cerca de 0,6 m a leste do que a 53 vê. Medir de novo a escada pela 22 é pendência registrada.
- **Esfera 58:** a piora fica toda na junção do forro com a parede do ginásio, a 0,74 m da câmera. Ali a foto põe o forro 9 cm (antes) a 14 cm (agora) acima do modelo. A razão forro/câmera nessa junção dá 0,45 pela 58 e 0,442 pela 56; pela parede de frente da 58 e pela 54 dá 0,391. O forro não é plano: são 5,81 a 5,99 m absolutos ao longo do corredor. O forro único (2,49 m acima do piso) é a média. Viga e sanca entram na rodada do forro; não ajustei o forro só para a 58.
- **Auditoria completa (cor), 60 esferas:** mediana igual (0,688).

| Esferas | Mediana |
|---|---|
| 55 | 1,375 → 1,031 |
| 52 | 0,665 → 0,59 |
| 59 | 0,688 → 0,59 |
| 26 | 1,479 → 1,33 |
| 54 / 56 / 58 / 38 | pioram de 0,15 a 0,3 |

Na 56, a piora é um único setor (0,75° → 17,9°), só a parede do ginásio a 0,74 m e a junção do forro. A olho, as duas versões coincidem com a foto: é instabilidade da auditoria por cor com poucas arestas. Vale a sobreposição por raios.

- **Furos:** 49 e 53 têm 3,2% e 3,7%, iguais antes da aplicação (rodei a auditoria de referência com as poses e o GLB antigos: 3,15% e 3,56%). São as janelas com tela, que a auditoria não desenha. As demais esferas da ala: 0%.
- **Chrome** (`?v=20261113a`): corredor oeste de cima contínuo visto da 53, com portas da cantina a leste e tela a oeste; piso contínuo do corredor até o guarda-corpo do recuo, sem fresta.

**Conferência da escada pela 22** (térreo, a 3,4 a 6,8 m): no setor da escada, mediana 0,35°, p75 1,08°. A olho, porém, os degraus do modelo passam 0,3 a 0,5 m acima e à esquerda da escada real, e a caixa da janela azul do recuo também está deslocada. A escada e o recuo são aproximados nos dois referenciais (±1 m, como registrado), então não servem para contestar a posição nova da 53. A remedição da escada é trabalho de modelagem dela.

**Pendências registradas:**
- **Escada azul e recuo:** remodelar pela 22 e pela 53 nova (degraus deslocados 0,3 a 0,5 m na própria 22).
- **Forro do corredor da ala:** viga e sanca; varia de 5,81 a 5,99 m.
- **Parede leste da sala de música:** a face vista pela 55 fica 0,24 m a leste da face do modelo, cuja posição vem do corredor (relação ME–Wc).
- **Altura por esfera na tabela:** hoje é única (1,77), com variação de ±0,04.

### Revisão independente de 16/11/2026 e roteiro das próximas rodadas

Revisão feita por outro modelo (Fable 5.2) sobre o ajuste da ala aplicado em 13/11. **Nenhuma peça foi alterada nesta revisão.** O estado aplicado fica como **provisório**.

**1. O que a revisão achou.**

- **Uma das duas "confirmações independentes" do deslocamento do corredor não vale.** As janelas do patamar em u −18,77 (esfera 49) são outro trecho da fachada, que é em degraus: −18,77 no patamar, −20,06 sobre a escada externa e só depois o corredor. Elas não dizem onde fica a face oeste do corredor.
- **Foto aérea de 2016 (10 cm) e de 2021, medidas agora.** Em u não há deslocamento por altura (o ajuste foto→modelo é 3,4 tanto no chão quanto nos telhados). Na seção v 24 a 31:

| Elemento | u (modelo) |
|---|---|
| Borda oeste do telhado do corredor | −19,5 (2016); cadastro: −19,27 |
| Borda leste do telhado metálico do corredor | −16,2 ± 0,15 |
| Faixa de outro material, presente nos dois anos | de −16,2 a −14,5 (1,7 m) |
| Beiral oeste do telhado grande (salas e ginásio) | −14,5 ± 0,15 |

  O telhado grande é um só sobre as salas, o corredor da ala e o ginásio; a parede do ginásio não aparece de cima.
- **A faixa de 1,7 m não foi identificada.** Não é sombra: tem a mesma largura nos dois anos e, em 2016, cor diferente do telhado azul. Não é telha translúcida: pela 53, o forro do corredor é opaco e uniforme de lado a lado. Na passagem da 53 vê-se céu por uma tela logo a leste da borda do forro. O mais provável é uma calha ou laje entre os dois telhados.
- **Parede única confirmada.** A janela de 4 folhas que a 53 vê na parede leste do corredor (v 27,6 a 30,8, retificação no plano da parede) é a mesma da sala de música lida pela 54 e pela 55 (27,6 a 30,5). Não há poço de luz entre corredor e sala. A relação "parede oeste da sala = parede leste do corredor + espessura" vale, e o registro em v entre a 53 e a ala fecha a cerca de 0,2 m.
- **Tensão que continua.** Com a parede em −15,06, ela fica 0,56 m a oeste do beiral do telhado grande (−14,5), sob a faixa não identificada. Na posição antiga (−14,5) ficava exatamente sob o beiral. Do beiral à face interna do ginásio (−7,8) há 6,7 m; a ala medida com câmera a 1,77 m ocupa 6,99 m de interiores mais cerca de 0,5 m de paredes. Para caber sob o telhado grande, a câmera teria de estar a cerca de 1,6 m.

**2. Escala da ala: o que cada evidência diz** (altura da câmera, 54 a 59):

| Evidência | Altura | Fraqueza |
|---|---|---|
| Largura da janela do ginásio vista de frente (1,49 por dentro; padrão comercial 1,50 × 1,20) | 1,80 a 1,82 | a altura da mesma janela dá 1,98 |
| Portas (folha de 2,10) | 1,75 a 1,85 | bandeira em arco; base escondida na outra |
| Quadro branco, se for o padrão 3,00 × 1,20 (lido 3,16 × 1,295 a 1,80) | 1,69 a 1,73 | tamanho suposto |
| Violões, se forem 4/4 de 1,00 m (lido 1,04 a 1,80) | 1,73 | 7/8 daria 1,63; 3/4, 1,57 |
| Caber sob o telhado grande | 1,57 a 1,63 | depende do que é a faixa de 1,7 m |
| Mesmo tripé do térreo (validado pelos pedestais) | 1,75 | a 52 e a 19 usaram tripé mais alto |

Estimativa honesta: **1,70 ± 0,10 m**. O valor aplicado (1,77) está dentro, mas a incerteza real é o dobro da registrada (±0,05). Em um dia o valor mudou quatro vezes dentro dessa mesma faixa.

**3. Medições que decidem, em ordem.**

1. **Altura e posição da 53 pelo térreo, pela escada azul.** O desnível entre pisos (3,34 a 3,37) é a medida vertical mais sólida do prédio. Remedir primeiro a escada pela 22 (térreo, tripé validado): base, topo e comprimento L. Depois, pela 53, ler a depressão do bocel do topo (θ1) e do pé (θ0). Com d = h/tan θ1: h + 3,34 = tan θ0 · (h/tan θ1 + L), linear em h. Isso dá a altura e o u da 53 sem depender da ala, e fixa a parede do corredor.
2. **Identificar a faixa de 1,7 m.** Procurar a junção dos telhados nas esferas 49, 52 e 53 (olhando para cima e para leste) e nas do ginásio (29 e 30, olhando para o beiral oeste).
3. **Objeto de tamanho certo visto de perto na ala.** Moldura do quadro (medir proporção 2,5:1 = 3,00 × 1,20), teclado de 61 teclas (oitava de 164 a 165 mm), extintor e abrigo de hidrante.

**4. Regras para não repetir os erros desta semana.**

- **Não aplicar ao modelo** enquanto duas fontes independentes não concordarem dentro da incerteza de cada uma. Para cada "confirmação", escrever que dados posicionaram a referência; se forem os mesmos, o teste é circular.
- **Antes de confiar num ajuste:** decompor o jacobiano e listar as combinações de parâmetros mal determinadas. Medidas só de direção com paredes livres deixam a escala solta; isso se sabe antes de rodar.
- **Incerteza:** pontos vizinhos de uma mesma reta detectada são correlacionados; valem como uma observação por reta, não por pixel. Incertezas de ±0,001 m saídas do jacobiano não são reais.
- **Triagem das observações:** retirar retas de rodapé tortas mais de 2° e pares de casamentos com menos de 30 coerentes na pose de partida. Prioridade fraca não segura parâmetro sob perda robusta.

**5. Trabalho pronto para seguir sem depender da escala.**

- Migração do modelo para a tabela, região por região, com `equivalencia.py`.
- Remodelar a escada azul e o recuo pela 22 (degraus 0,3 a 0,5 m fora na própria 22); é também o primeiro passo da medição 1.
- Viga e sanca do forro do corredor da ala (5,81 a 5,99 m).
- Altura de câmera por esfera na tabela.

### Escada azul pela 22 e elo entre o térreo e a 53 (18/11/2026)

**Dados de trabalho movidos.** Fotos, ambiente Python, Open3D e casamentos saíram da pasta temporária da sessão (que some numa reinicialização) para `/home/ubuntu/rogacionista_trabalho`, fora do repositório porque tem fotos de terceiros. O caminho antigo é um atalho para lá.

**1. Escada azul, medida pela 22** (térreo, câmera a 1,75 m, validada pelos pedestais).
- **Controle:** a base do pilar branco do recuo, cruzada com o piso, cai em (−14,84; 13,23); o modelo tem a borda do recuo em −14,85.
- **Pés das longarinas no piso** (z 0): oeste (−13,25; 11,22), leste (−12,06; 11,17). Largura de 1,19 m.
- **Borda inferior da longarina oeste** (retificação nos planos u −13,10, −13,25 e −13,40, borda azul detectada coluna a coluna e ajustada por reta, 58 a 63 pontos, desvio 0,03 m): inclinação de 32° a 33°; cruza z 0 em v 10,9 a 11,35. Com os bocéis cerca de 0,35 m acima da borda inferior, o topo dos degraus fica perto de v 15,75 e o primeiro bocel perto de 10,5.

| Elemento | Modelo | Medido pela 22 |
|---|---|---|
| Longarina oeste | u −13,7 | **−13,25** |
| Longarina leste | u −12,6 | **−12,06** |
| Topo dos degraus | v 15,75 | ~15,75 (concorda) |
| Pé | v 10,2 | ~10,5 (bocel) |
| Inclinação | 31° (piso 0,327 m) | 32° a 33° |

A escada está cerca de 0,5 m a leste do modelo, o que explica o desvio visto na sobreposição da 22 (degraus do modelo à esquerda dos reais). **Não aplicado nesta rodada** (ver abaixo).

**2. Elo entre o térreo e a 53.**
- **Piso do recuo:** a 53 não o vê (os painéis do guarda-corpo bloqueiam a vista para baixo), então a comparação das manchas do piso não é possível.
- **Guarda-corpo e parede leste do corredor são colineares no referencial da 53:** base do guarda-corpo de −14,96 a −15,10 (v 6 a 15, `rodape_plano.py`, 203 colunas) e rodapé da parede leste de −15,06 a −15,07 (v 23 a 30, 176 colunas), com a mesma pose e altura (1,81). Concordam a 0,04 m. A parede leste do corredor oeste fica, portanto, sobre a borda da laje do recuo, seja qual for a altura da câmera.
- **Pilar azul visto pela 53**, junto ao guarda-corpo, com a base cruzada com o piso de cima: (−15,15; 13,60). Pilar branco do recuo pela 22: (−14,84; 13,23). Se forem o mesmo eixo, o referencial da 53 está deslocado cerca de **+0,31 m em u** e −0,37 m em v (este dentro da incerteza já registrada de 0,3 m). A identidade dos dois pilares é provável, mas **não foi verificada**: nenhuma esfera vê os dois de uma vez.

**Onde fica a parede leste do corredor oeste de cima, por fonte:**

| Fonte | u |
|---|---|
| Ajuste conjunto da ala v5 (escala pela janela do ginásio), hoje no modelo | −15,06 |
| Elo pelo pilar (22 → 53) | −14,75 |
| Beiral do telhado grande na foto aérea, com beiral de 0,2 a 0,5 | −14,7 a −15,0 |
| Modelo antigo (53 posta pela escada, ±1 m) | −14,5 |

O elo pelo pilar e o beiral concordam (−14,75); o ajuste da ala fica 0,3 m a oeste. Com a parede em −14,75 (face da sala −14,60), a ala de −14,60 ao ginásio (−8,0) mede 6,60 m, contra 6,92 medidos pela 55 com câmera a 1,766. Isso dá **câmera da ala a cerca de 1,69 m**, de acordo com a estimativa da revisão (1,70 ± 0,10) e com o tripé do térreo (1,75) dentro de 0,06.

**Confirmação por três pares (mesma rodada).** Pela 22 há um segundo pilar branco na borda do recuo, junto à quina sul (−14,68; 15,28; centro pela média das duas faces). Pela 53, o guarda-corpo faz quina para leste nesse mesmo ponto (−15,11; 15,53, base cruzada com o piso de cima). O painel sul do guarda-corpo termina na cabeça da escada em u −13,75 (53), onde a 22 mede a longarina oeste em −13,25.

| Par | Térreo (22) | Referencial da 53 | Diferença |
|---|---|---|---|
| Pilar branco ↔ pilar azul | (−14,84; 13,23) | (−15,15; 13,60) | +0,31; −0,37 |
| Pilar da quina ↔ quina do guarda-corpo | (−14,68; 15,28) | (−15,11; 15,53) | +0,43; −0,25 |
| Longarina oeste ↔ fim do painel na escada | −13,25 | −13,75 | +0,50 (só u) |

Os três pares concordam a 0,1 m, que é o ruído de marcar pilares. A identidade está confirmada.

**Modelos para a diferença** (mínimos quadrados nos 5 números):

| Hipótese | Ajuste | Resíduo rms |
|---|---|---|
| Só translação | du +0,41, dv −0,31 | 0,072 |
| Só escala (altura errada da 53) | escala 1,139, ou seja, a 53 a 2,06 m do piso | 0,103 |
| Translação + escala | du +0,23, dv −0,10, escala 1,077 (53 a 1,95) | 0,038 |

Os pares não distinguem as hipóteses (todas dentro do ruído). Mas **a parede leste do corredor oeste de cima sai em −14,72 ± 0,07 m em todas** (−14,65, −14,79 e −14,68). Isso concorda com o beiral do telhado grande na foto aérea (−14,5; beiral de 0,2 m). O valor aplicado no dia 13 (−15,06) está 0,34 m a oeste: o ajuste da ala errou a escala.

**O que continua aberto: posição e altura da 53.** Dois testes independentes discordam:
- **Gaiola** (medida pela 52 a 0,7 m: −7,8): vista pela 53 cai em −7,96 com a altura atual (1,81), em −7,55 com só translação e em **−6,4 com só escala** (1,4 m de erro). Favorece a translação.
- **Empilhamento sobre o térreo:** com só translação, o corredor de cima teria 3,74 m de largura, com a parede oeste em −18,39. O corredor do térreo logo abaixo tem 4,30 m (−19,15 a −14,85), e o cadastro traça a fachada oeste em −19,27. Com só escala, o corredor teria 4,26 m e a parede oeste em −19,05 de face interna, cerca de −19,25 de face externa. Favorece a escala.

A fachada oeste é em degraus (janelas do patamar em −18,77, sobre a escada externa em −20,06), então o empilhamento é uma suposição, não um fato. A gaiola depende do referencial da ala (52), cujo elo com o térreo ainda é fraco. Nenhum dos dois testes é decisivo.

**Desempate da 53 pelo guarda-corpo** (razão entre as elevações do topo e da base, lida de perto pela 53, sem depender de distância): na quina, a 2,6 m, topo a −14,83° e base a −34,40°, h/H = 1,63; no meio do painel sul, h/H = 1,67. Com o guarda-corpo na altura mínima de norma (1,10 m), a câmera fica a 1,79–1,84 m, o valor atual. A hipótese de escala (2,06) exigiria guarda-corpo de 1,25 m.

**Decisão sobre a 53: translação, altura mantida.** São dois testes independentes a favor: a gaiola (0,25 m de resíduo, contra 1,4 m na hipótese de escala) e o guarda-corpo de norma. A 53 fica em **(−16,61; 17,04)**, com a câmera a 1,81 m. O corredor oeste de cima vai para **−18,39 a −14,65** (3,74 m de largura, mais estreito que o do térreo, 4,30; a fachada oeste não é empilhada, como já mostravam os degraus do patamar e da escada externa). **Ainda não aplicado:** depende da ala (abaixo).

**Consequência para a ala** (já que a parede leste do corredor fica em −14,72): com parede de 0,15 m, a face oeste da sala de música fica em −14,57, e a ala até o ginásio (−8,0) mede 6,57 m, contra 6,92 medidos pela 55 com câmera a 1,766. Isso dá **câmera da ala a cerca de 1,68 m** (1,65 com parede de 0,25). A largura da janela do ginásio vista do corredor (que dava 1,80) compara dois elementos diferentes: o caixilho com veneziana pelo corredor e o vão por dentro do ginásio. A altura da mesma janela dava 1,98, então essa referência fica rebaixada.

**Próximos passos:**
1. **Resolver a escala da ala**, o último elo. O corredor amarrado ao térreo dá câmera a cerca de 1,66 m (parede de 0,15; ala de 6,50 m); as portas dão cerca de 1,80. As causas a testar, nesta ordem:
   - a espessura real da parede entre o corredor oeste e a sala de música, lida pela 53 e pela 55 na janela comum (batentes dos dois lados);
   - a face do ginásio no andar de cima (o prior de −8,0 vem do térreo; a parede pode mudar de espessura acima da laje);
   - as alturas de folha supostas (2,10) nas duas portas.
2. **Aplicar juntos:** a 53 e o corredor (decididos acima), a parede oeste da sala encostada no corredor e a escala da ala que sair do item 1, com equivalência, sobreposição, auditoria, caminhada, furos e Chrome.
3. **Escada pela 22**, independente de tudo isso.


### Aplicação de 18/11/2026: corredor e 53 amarrados ao térreo, ala reescalada, escada pela 22

**Resolução da escala da ala.** Com a parede leste do corredor oeste presa no valor amarrado ao térreo, o ajuste conjunto v6 (`relatorio_v6.txt`) dá:
- câmeras de 54 a 56 a 1,63–1,66 m e 58 a 1,71;
- folha da porta do fim sul **1,945 ± 0,035**, solta (compatível com porta de bandeira em arco);
- parede oeste da sala de música em −14,51, sobre o corredor (−14,65 + 0,15).

O custo é praticamente o mesmo do v5 (6 049 contra 6 051): as fotos não decidem a escala; quem decide é o elo com o térreo. As referências "a 1,80" eram fracas:
- a folha de 2,10 na porta em arco;
- a maçaneta suposta a 1,0–1,05, que com h 1,66 fica a ~0,92, dentro da NBR 9050 (0,80 a 1,10);
- as janelas do ginásio, que comparavam elementos diferentes.

**Aplicado** (referência salva: `modelo_patio_v49.py`, tabela, poses e GLB):

| Item | Antes | Depois |
|---|---|---|
| Corredor oeste de cima (CU0; CU1) | −18,80; −15,06 | **−18,387; −14,647** |
| 53 | (−17,026; 17,35) | **(−16,613; 17,039)**, câmera mantida a 1,81 |
| 54 / 55 / 56 | — | v6: (−8,697; 29,179; z 5,025) / (−12,662; 29,173; 5,036) / (−8,648; 34,172; 5,006) |
| 58 | — | u −8,704, z 5,085, rumo mantido (87,6; o v6 o girava para 85,1, que a foto desmente) |
| 57 / 59 | — | u −12,287 / −12,742, z 5,034 (distâncias à parede oeste do laboratório reescaladas) |
| `ALT_CAM_ALA` | 1,77 | **1,66 ± 0,05** |
| Paredes norte e sul da sala de música (faces) | — | 26,118 / 30,736 |
| Peças da sala lidas pela 55 | — | transformadas para a pose v6 (escala 0,941) |
| Peças do laboratório lidas pela 57/59 | — | valor original − 0,15 |
| Portas da cantina e mesas do refeitório (lidas pela 53) | — | +0,413 em u, −0,311 em v |
| Fim do guarda-corpo do recuo | 15,55 | 15,24 |
| Faixa de piso de 13/11 | — | retirada |
| **Escada azul** | u −13,7 a −12,6, v 10,2, 31° | **u −13,25 a −12,06, 32,5°, 17 degraus de 0,196 × 0,308, de v 10,51 a 15,75** |

**Conferência:**
- **Testes do modelo:** sem código anulado nem peças soltas; balanço só o beiral real. Tabela carrega (123 medidas). Caminhada: 62 ligações.
- **Sobreposição por raios, antes → depois:**

| Esfera | Mediana | p75 |
|---|---|---|
| 52 | 0,45 → 0,40 | 1,16 → 1,04 |
| 53 | igual (0,35) | 1,04 → 0,97 |
| 22, 26, 49, 54, 55 | iguais | — |
| 56 | 0,69 → 0,81 | — |
| 57 | igual | 2,08 → 2,25 |
| 58 | 1,04 → 1,27 | — |
| 59 | 0,46 → 0,58 | — |

- **Escada na 22:** a olho, os degraus passam a cair dentro do corpo azul real (antes ficavam acima e à esquerda). A mediana do setor sobe de 0,35 para 0,40 por causa do corrimão modelado, que passa um pouco acima do real.
- **56 a 59:** a piora fica quase toda acima de 15° de elevação, no forro. Na 56 sobe de 1,44 para 1,85 e na 58 de 2,10 para 2,53; abaixo de 15° sobe de 0,58 para 0,69 e de 0,92 para 1,04.

**Tensão em aberto: o forro do corredor da ala.** O forro sai da razão medida forro/câmera (0,408) × altura da câmera. Com 1,66, fica a 2,34 m do piso: baixo para corredor de escola, e a 58 já via o forro acima do modelo com 1,77. Ou o forro não é plano (sanca e viga, já registradas: de 5,81 a 5,99 m absolutos), ou a câmera da ala é mais alta (~1,75, com forro a 2,46). **O estado aplicado fica provisório nesse ponto.**

**Tentativa de medir o forro pela 52** (câmera a 2,03 pela mureta lida pela 53, fora da escala da ala), olhando o corredor inteiro até a parede do fim, a cerca de 30 m:
- **O hall** tem a estrutura do telhado aparente, sem o forro do corredor: não serve.
- **Parede do fim:** a faixa clara no alto, a +0,30°, é o rebaixo (viga) sobre a porta, que a 58 vê de perto; daria um forro de 2,05 a 2,20 m, implausível. Inconclusivo.
- **Porta do fim**, perfil de intensidade em alta resolução: topo da folha a +0,10° e base a −3,58°, h/H = 0,973. Com a folha de 1,945 (ajuste v6), a câmera da 52 fica a 1,89 m do piso do corredor, contra 2,03 pela mureta (7%). A folha de 1,945 é ela mesma resultado do ajuste com a escala da ala, então isto não é independente.

**Erro meu: a conferência do rumo da 52 era circular.** O fundo do corredor, visto pela 52, cai no rumo 166,0 (ponto de fuga, porta do fim). Com a pose atual, deveria cair em 173,5. O rumo da 52 está, portanto, errado em cerca de **+7,5° (351,5)**, exatamente o que o ajuste conjunto propunha. Em 13/11 eu tinha rejeitado essa correção porque a veneziana azul do hall e a gaiola só coincidiam com 344. Mas as duas peças foram modeladas a partir da própria 52, com o rumo 344, e por isso coincidem com ele. O corredor, medido pelas esferas 54 a 58, é independente. Corrigir o rumo da 52 desloca as peças lidas por ela, girando em torno dela: a gaiola, a 0,7 m, anda cerca de 0,09 m; a veneziana e a parede norte do hall, a 2,4 m, cerca de 0,3 m; os degraus do hall e o quadrado do piso, pouco. Entra na próxima rodada, com a releitura dessas peças.

**Estado da escala da ala** (altura da câmera, 54 a 59):

| Evidência | Valor |
|---|---|
| Elo com o térreo (pilares → corredor → largura da sala) | 1,63–1,66, aplicado 1,66 |
| Folha da porta do fim sul (solta no ajuste) | 1,945, coerente com porta em arco |
| Quadro e violões de tamanho padrão | 1,69–1,73 |
| Forro com a razão medida | 2,34 m; a 58 vê o forro mais alto junto ao ginásio; o forro não é plano |

Fica aplicado 1,66 ± 0,05, provisório no forro.

**Próximos passos:**
1. Rumo da 52 para 351,5 e releitura das peças lidas por ela (veneziana e parede norte do hall, gaiola, degraus, quadrado do piso), com conferência pelo corredor.
2. Forro do corredor da ala modelado como não plano (viga sobre a porta do fim, sanca junto ao ginásio), medido pela 54, 56 e 58 de perto.
3. Altura de câmera por esfera na tabela (hoje única, 1,66; o v6 dá de 1,63 a 1,71).

### Conferência por sobreposição

`sobrepoe.py` desenha as arestas do modelo sobre a foto, do ponto de cada esfera. Foi conferido nas esferas 13, 10 e 43. Escada, janelas, portal, pilares e colunas caíram no lugar. Foi essa conferência que revelou o erro do beiral. É inspeção visual, sem número de erro por peça.

### Erros encontrados nesta versão

| Erro | Como apareceu | Correção |
|---|---|---|
| Paredes lilases | A correção de branco, calculada nos pixels mais claros, empurrava a imagem para o azul | Retirada; cores medianas da foto crua |
| Portas borradas | A tolerância de oclusão era uma fração do raio: a foto próxima era rejeitada e a distante, escolhida | Tolerância fixa de 30 cm |
| **Erro meu:** telhado do corredor inclinado, até o parapeito, com beiral a 5,57 m e depois 6,15 m | O usuário apontou; a esfera 47 mostra a borda a poucos graus do zênite e a 1,8 m da parede | Plano, a 7,15 m, com 1,8 m |
| **Erro meu:** treliça a 9,3 e 11,0 m, com módulo de 2,70 m | Paralaxe sem corrigir a inclinação | Votação em 12 fotos: 8,7 e 10,05 m, módulo de 2,45 m |
| **Erro meu:** parede em u = −7,15 tampando a rampa | O usuário apontou; esferas 48 e 49 | Retirada |
| **Erro meu:** Sala 15 com 7,4 m e portão em u = −14,57 | Leituras sem a inclinação; a sobreposição mostrou | 6,41 m e u = −13,0 |
| **Erro meu:** mesa do professor batendo em carteiras | O usuário apontou | Mesa medida; teste de colisão no script |
| **Erro meu:** três bancos na parede sul | Conferência nas esferas 14, 15 e 16 | Retirados |
| Abertura de luz só ao sul | O usuário apontou; esferas 12 e 45 | Nos três lados |
| Buracos pretos ao norte | Vidro, viga e portal não existiam | Modelados |
| Segunda escada solta no pátio | Vista da esfera 14 | Refeita no vão correto |
| **Erro meu:** fecho suposto em u = −7 | Coloquei antes de olhar a foto; a esfera 15 mostrou o corredor continuando | Retirado |
| Amostra de granilite com a base de um pilar | Manchas repetidas no piso | Amostra movida |

### Método rejeitado

Varredura de planos horizontais entre pares de fotos para achar a altura da treliça (`varre_teto.py`): em 6 das 9 faixas, nenhum par passou de correlação 0,25, e nas outras 3 as alturas discordam entre si. As barras são finas demais para os erros de pose restantes. Fica registrada; o resultado não foi usado.

### Limites deste piloto

- **Portas sem sala modelada e janelas:** a folha segue como imagem plana.
- **Imagens de fundo:** a entrada com catracas e o fim da passagem são fotos em planos próximos, sem geometria. Deformam quando vistos de outros ângulos.
- **Superfícies sem foto:** 9,6% das células das imagens não têm foto visível e levam a cor da parede.
- **Vaso e palmeira:** o lugar é medido, mas a planta é desenhada, não copiada.
- **Juntas do piso:** o passo de 1 m é lido no mapa; o desenho repetido não é o real.
- **Mísulas e fechamento:** perfil e altura estimados.
- **Lado de trás do bloco norte:** fechado, sem interior.
- **Salas:** o arranjo individual das carteiras é um padrão, não a posição real de cada uma.
- **Fotos de fundo:** saíram as duas fotos planas a oeste do portão e da rampa, que apareciam soltas vistas de fora; ficou uma parede modelada, com altura suposta.
- **Fachada:** o letreiro e a parte alta são foto plana, cortada acima do que a marquise esconde; abaixo disso a parede é lisa, e vista de cima ou de lado a foto não tem relevo.

## Erros em aberto

1. **Ginásio:** a divergência de até 0,3 m entre as plantas do piso foi **resolvida** com 0,2° de inclinação e base 0,38 m menor, e a escala caiu 2,7%. A rede na frente da arquibancada segue inferida; a planta do laboratório não fecha (ver as seções da quadra).
2. **Objetos:** móveis e colunas usam profundidade de IA, com manchas e bordas moles ao andar.
3. **Camada de fundo:** a imagem atrás dos objetos é preenchimento, não dado observado.
4. **Vãos:** ainda não há classificação de aberto, fechado e nunca fotografado.
5. **Fora do pátio e do mezanino:** a capela, o corredor amarelo, o foyer, o auditório e o salão já foram modelados, e a ala sul do andar de cima tem corredor e salas (52, 54, 55, 56 e 58). Todas as esferas têm pose. Faltam a escada dentro da gaiola da 52, a porta escura do corredor do laboratório (leituras das esferas 31 e 33 não fecham) e os móveis.
6. **Blocos do Minecraft:** voxelização da maquete antiga, ainda ruidosa, e não do modelo novo; o `.schem` nunca foi colado no jogo.
7. **Áreas sem foto:** trechos sem nenhuma esfera.
8. **Cores:** a luz muda de foto para foto (o fechamento é laranja na esfera 10 e bege na 13), então cada cor é um valor único e aproximado.
9. **Inclinação nas poses:** o ajuste por pontos ainda não incorpora a inclinação; fazer isso pode mudar poses em poucos centímetros.
10. **Altura entre andares:** **resolvida em 3,37 m** (pedestais, 18 espelhos de 0,187 m na escada, portas e parapeito). A rampa sobre o portão foi medida em 7,8% e vai de 3,37 a 2,93 m. O lance da escada (4,89 m) foi confirmado pela inclinação da banda lateral.
11. **Maquete:** é anterior ao ajuste à mão e está desatualizada.
12. **Desempenho:** testado só no navegador do usuário por este acesso, sem medir quadros por segundo.
13. **Corredor amarelo:** a largura diverge entre as esferas 16 (1,66 m), 21 (1,55 m) e 13 (1,53 m pelo vão S_c), e o lado oeste diverge até 0,2 m da parede da capela (esfera 18). A rampa ao foyer tem desnível de 0,35 ± 0,1 m, o que dá cerca de 15%: a inclinação não foi medida diretamente.
14. **Auditório:** os degraus e as fileiras da plateia e o forro em sancas são estimados. A câmera da esfera 19 fica 2,18 m acima do piso da frente: ou o tripé estava mais alto, ou a esfera está num degrau. A parede do fundo do palco pode ter cerca de 2° de desvio.
15. **Ala sul de cima:** as venezianas vistas da 56 caem cerca de 0,5 m ao norte das janelas do ginásio, mesmo depois de corrigir 0,38 m, e isso conflita com o espaçamento dos hidrantes. A câmera da 52 está a 2,03 m do piso, num tripé mais alto (inferido pela mureta). O fundo do laboratório depende de um peitoril suposto de 1,1 m. A parede norte do laboratório (v 31,73, pela sala de música) fica mais perto do que a 56 vê pelo vidro.
16. **Hall da esfera 52: resolvido na mesma rodada** (ver "Hall da 52 refeito com a esfera 54").


## 07/12/2026: geometria única, limpeza e escada azul

- Análise da crítica do Gemini; ferramentas abandonadas arquivadas em tools/rogacionista/arquivo (inclusive exp_esf.py), com LEIA.md.
- geo.py: inclinação aplicada como rotação exata (Rodrigues). A forma linear antiga erra até 0,11° com |el| ≤ 60° e cerca de 2,2° perto dos polos, além de uma costura em az ±180. A regra de pose é única (z 5,12 no mezanino; antes a amostragem de textura usava 4,95). Cerca de 55 ferramentas foram migradas; testa_geo.py guarda contra cópias locais. A dependência escondida de comum (import *) e o sala_foto morto foram removidos.
- Regressão antes/depois: todas as diferenças estão explicadas (2ª ordem, polos e costura, picos de baixa correlação, ajuste_global 50,93 → 50,90). O GLB do código de HEAD é idêntico ao publicado byte a byte. A geometria nova só muda na caixa da escada.
- alturas_lg.py sobrescrevia data/rogacionista/alturas_lg.json a cada rodada. O arquivo foi restaurado e a ferramenta agora só grava com saída explícita.
- ajuste_ala: pesos na função de perda, s0² e SVD; os parâmetros que só têm prior estão marcados.
- sobrepoe_raios: a métrica agora também sai em metros (graus × profundidade) e com o erro de junções (Shi-Tomasi + KD-tree), contra uma linha de base do acaso em graus.
- Escada azul: contados 20 espelhos. Em 18/11 eu tinha errado por um: eram 20 pisos, agora 19, e o 1º bocel passa de 10,51 para 10,77, o que a sobreposição da 22 confirma. Foram acrescentadas longarinas em chapa, com face única porque os materiais são doubleSided; com faces duplicadas o raycast dava ruído. Na 22: mediana de arestas 0,22° → 0,24°, junções 0,44° → 0,52°, com menos degraus visíveis atrás da chapa. A olho, a borda inferior parece até cerca de 1° baixa; a medida por perfil ficou pendente. **Corrigido em 08/12/2026 (seção seguinte): medida, a borda do modelo estava alta, não baixa.**
- Declive: o pátio é plano (±0,07) e a entrada está no nível do pátio (±0,05). Na 34, a câmera está a cerca de 1,75 acima do piso. A 18 está 9 cm baixa: piso ou tripé, ilegível. O nível do foyer segue aberto (+0,35 pelo modelo × +0,12 por um par fraco).

## 08/12/2026: conferências pendentes de 07/12

**Remoção das cópias de versão.** O commit dfdc85d tira 49 arquivos: modelo_patio_v1.py a v49.py, umas 86 mil linhas. A remoção é proposital e está documentada em tools/rogacionista/arquivo/LEIA.md. A tag rogacionista-antes-limpeza, que é o commit 76d6bcf, guarda as 49. Conferi por md5 a v1, a v25 e a v49 contra 76d6bcf: são idênticas. **A tag só existe localmente; ela não está no origin.** Num push futuro, é preciso empurrar a tag junto. Sem ela, a receita do LEIA.md só funciona pelo hash.

**Borda inferior das longarinas, medida.**
- **Perfil perpendicular na 22.** Fiz o perfil perpendicular à borda do modelo no canal B − R da foto, em v de 11,6 a 15,1. A borda azul da foto fica **abaixo** do modelo: +1,63° (0,113 m) em v 11,6, caindo até +0,18° (0,020 m) em v 15,1. O palpite a olho de 07/12 ("baixa") estava com o sinal trocado.
- **Ajuste da reta.** A reta z = (v − c)·tan α foi ajustada pela mediana do gradiente normal à borda ao longo dela. A busca foi em c de 10,6 a 11,6 (passo 0,02) e α de 30° a 36° (passo 0,1°); o script, de uma vez só, ficou no scratchpad.
- **Esfera 22 (forte).**
  - Na faixa inteira: c 11,36, α 33,8°, nota 95,7. A reta de 07/12 (11,10 e 32,5°) tem nota 7,8.
  - Por subfaixa de v, o resultado é estável: 11,5–13,5 → (11,36; 33,9°); 12,5–15,5 → (11,38; 34,0°); 13,5–15,6 → (11,42; 34,4°).
  - Com α fixo em 32,5°, a melhor nota é 37,2, em c 11,32.
- **Esfera 26 (fraca, escada atrás de um pilar).** Dá c 11,28 e α 33,4°, com nota 5,1 contra 2,6 do modelo. Nas subfaixas, α vai de 30,2° a 34,0°. Concorda na posição: z(v 12) 0,48 e z(v 15,75) 2,95, contra 0,43 e 2,94 da 22.
- **Fontes descartadas, conferidas na imagem.**
  - A 25 está dentro de uma sala de aula e não vê a escada. Primeiro eu a contei como concordante; era ruído, com nota 1,7.
  - Na 53, a escada fica atrás das chapas azuis do guarda-corpo do andar de cima.
  - A 52 mostra a escada cinza principal.
  - Pela parede do lado leste, a escada só se vê de oeste e pelo pé.
- **Adotado.** z = (v − 11,36)·tan 33,8° (LC, LA em modelo_patio.py).
  - A chapa afina para cima: 0,52 m de altura vertical em v 12, 0,40 m na cabeça.
  - **Isso vem de uma fonte forte só.** A retificação de 18/11 na mesma 22 dava 32–33°, e os pés medidos então ficam em v 11,22 (oeste) e 11,17 (leste) em z 0. Os pés podem ser o corte da ponta, e não o prolongamento da borda inclinada; isso fica em aberto por falta de outra esfera que veja a escada de lado.
- **Sobreposição da 22.**
  - Com a borda de 07/12: arestas 0,24°, junções 0,52°.
  - Com a borda ajustada: arestas 0,22° (0,021 m; modelo/acaso 0,32), junções 0,52° (0,049 m).
  - Na 26, no recorte da escada: arestas 0,37° → 0,36°, junções 0,66° → 0,61°.

**Testes depois da mudança.**
- testa_modelo: código anulado 0; 262 grupos, todos apoiados; o único balanço candidato é o que já existia, a marquise da entrada.
- Caminhada: 62/62 ligações, incluindo 22–53 pela escada, e 0 falhas.
- testa_geo: 0 falhas.
- testa_medidas: ok.
- Diferença de triângulos contra o build de 07/12: só os 6 triângulos das longarinas, dentro da caixa da escada.

**Chrome (modo Modelo).**
- Vista equivalente à da 22: a escada aparece fechada pelas duas chapas.
- Vista do pé, no eixo da escada: 19 pisos, duas longarinas e a chegada na laje de cima, coerentes.
- Vista do leste: dá na parede, como na foto.

**Cabeçalho do geo.py.** Dizia "cerca de 0,03°" e "até cerca de 1°", estimativas não medidas. Agora traz os valores medidos pelo teste: com |el| ≤ 60°, 0,07° com 2° num eixo, 0,14° com 2° nos dois e 0,108° na maior inclinação gravada; com |el| de 80° a 89°, até 2,21°.

## 08/12/2026: crítica do Gemini sobre organização por objetos; divisórias e época

**A crítica.** O texto do Gemini propõe trocar a organização por objetos (cada cômodo gera as próprias paredes) por um complexo de células. Também propõe:
- estratos construtivos (osso e acabamento);
- hospedagem paramétrica (porta e janela presas a uma parede);
- separar o grafo de construção do de medição;
- modulação;
- juntas;
- uma estratigrafia temporal (de que época é cada valor).

Conferi cada ponto no código e nos dados, antes de mudar qualquer coisa.

**O que estava certo, com a evidência.**
- **Paredes duplicadas entre cômodos.** Cada sala gerava a própria parede lateral (0,12 m) para fora do seu limite, e cada banheiro gerava uma de 0,06 m. A espessura da parede entre dois cômodos não existia como dado: era a folga entre dois limites escritos à mão, um em cada cômodo.
    - **11 pares sala–sala.** As duas lajes de 0,12 se sobrepunham (0,09 a 0,14 m). Em 9 pares isso ficava escondido na folga. Nos 2 com folga de 0,10 (W_13|W_12 e M_W21|M_W13), cada laje entrava 0,02 m na sala vizinha.
    - **4 encontros com banheiro** (S_6|B_Mg, B_Fe|S_15, M_S10|M_Bm e M_Bm|M_S14). Em 3 a parede de um cômodo entrava no outro. Em 2 (M_S10|M_Bm e M_Bm|M_S14) o acabamento de um aparecia dentro do outro, trocado.
- **Medida misturada com construção.**
    - `medidas.csv` tem 44 valores por fórmula, e 103 das 123 linhas dependem da câmera (ex.: `QD_Z0 = .69*ALT_CAM_ALA/1.80`).
    - As correções DV_/DV2 são correções de pose escritas como deslocamentos de arquitetura.
    - As paredes das salas vistas da 55 andam junto com a pose dela.
- **Época.** Nenhum valor dizia de que estado do prédio vinha. O modelo é o de 02/2024, mas há valores da foto aérea de 2016, do Street View de 2026 e do usuário.

**O que já existia.** A hospedagem: as salas são presas às paredes do corredor por `plano(parede, nível)`, em coordenadas locais (a ao longo da parede, d para dentro). As portas vêm de `vaos.csv` na mesma coordenada, e os itens da sala vêm de `W_` na parede.

**O que estava errado.**
- Os 79 `ocl(...)` não tratam da visibilidade do jogador. Eles decidem onde a textura de foto pode ser amostrada.
- A afirmação de falso positivo em `furos.py` não tem fundamento no código.
- A ortofoto de 2021 do GDF é de 50 cm, não de 25.
- `modelo_patio_pecas.csv` é um livro de saída do gerador, não uma entrada.

**Plano adotado, em ordem.**
1. Divisórias como dado único.
2. Coluna de época.
3. Trocar os `ocl` por raios na própria malha.
4. Separar medida de construção, começando pela ala.
5. Modulação por seleção de modelo.

Fica de fora, por ora: a reescrita em complexo de células, as camadas de osso e acabamento, e um referencial por corpo. Custam muito e não resolvem nada que as fotos mostrem hoje. Nesta rodada foram feitos 1 e 2. Os itens 3 a 5 estão na seção 7 de ROGACIONISTA_ESTADO.md.

**1. Divisórias (`data/rogacionista/divisorias.csv`, 15 linhas).**
- **O dado.** Uma linha por parede entre cômodos vizinhos, com:
    - as duas faces: `face_a`, do lado de `lado_a`, e `face_b`;
    - a situação de cada face e a da espessura;
    - a fonte e a época.

  As faces são as que se viam até agora, de modo que a vista não muda onde nada estava errado. Faces medidas: E_12 (esfera 11), M_S17 (51) e M_S15 (50). As espessuras são todas supostas.
- **No gerador.**
    - O lado compartilhado fica `None` em `SALAS`/`BANH`, e a linha o preenche. Uma asserção garante que o lado estava vazio, outra que nenhum fica vazio.
    - O cômodo gera meia espessura com o seu acabamento: `esp_a0`/`esp_a1` = espessura/2.
    - Onde o vizinho não tem parede, porque a profundidade ou a faixa de altura é outra, o cômodo gera também a outra metade (`excesso`).
    - Uma asserção proíbe janela em divisória.
    - `MED` não tem mais `lim`, `ds`, `fl` nem `zf`: a geometria fica só em `SALAS`, e `MED` guarda só o arranjo interno das salas medidas.
    - Cada divisória entra no CSV de peças como `div_<parede><nível>_<a>_<b>`, com situação `inferida`: 357 → 372 peças.
- **Mudam 6 divisórias** (5 se veem; S_6|B_Mg não, ver a verificação). A nota de cada linha guarda o antes e o depois:
    - S_6|B_Mg: os dois limites eram −4,50; ficam as faces visíveis, −4,56 e −4,44.
    - M_S10|M_Bm: os dois eram 13,00; ficam 12,94 e 13,12.
    - M_Bm|M_S14: eram 14,20 e 14,25; ficam 14,13 e 14,26.
    - W_13|W_12: eram −12,55 e −12,45; ficam −12,57 e −12,43.
    - M_W21|M_W13: eram −20,55 e −20,45; ficam −20,57 e −20,43.
    - W_20|W_13: −20,05 → −20,03. `testa_dados.py` acusou que a porta da W_20, vista de frente pela 13, vai até −20,03. A face inferida não pode cortar a porta observada.
- **Efeito nas carteiras.** As salas sem arranjo medido usam `padrao()`, que depende do limite. A M_S14 passou de 19 para 20 carteiras (total de 545 para 546), e algumas carteiras andaram de 1 a 7 cm nas salas tocadas.

**2. Época (coluna `epoca`).**
- **Onde.** Em `medidas.csv`, `observacoes.csv`, `vaos.csv`, `placas.csv` e `divisorias.csv`. O vocabulário está em `medidas.EPOCAS`.
- **Valores em `medidas.csv`.**
    - 114 linhas `2024-02`.
    - 6 `nenhuma`: ALT_PORTA, PIL_P, VIGA_H, BC_Z, ALT_CAM_ANT e ARM_MUS_P.
    - 3 `desconhecida`: SN_N, LJ3_N e LJ3_S. Nenhuma das três registra de onde veio o número.

  Os outros quatro arquivos são todos `2024-02`.
- **Regras novas em `medidas.py`.**
    - Época no vocabulário, com `nenhuma` sempre sozinha.
    - Uma derivada declara as épocas concretas de que depende.
    - Um valor `nenhuma` não depende de valor observado.
    - Número de campos conferido em cada linha.

  `testa_medidas.py` ganhou casos para cada regra (época fora do vocabulário, vazia, `nenhuma` combinada, derivada sem a época da dependência, suposta dependendo de observada, campo a mais), e cada caso exige o motivo certo do erro.

**Ferramentas novas.**
- **`testa_dados.py`.** Em todo CSV de `data/rogacionista`, confere o número de campos por linha e as épocas. Em `divisorias.csv`, confere:
    - ids e situações;
    - espessura entre 0,05 e 0,30;
    - cômodos que existem em `vaos.csv` na mesma parede e no mesmo nível;
    - cada lado de cômodo usado uma vez;
    - portas fora da divisória.
- **`compara_visivel.py`.** Equivalência do que se vê: os mesmos raios equirretangulares nos dois GLB, a partir das esferas e de pontos extras. Um raio difere se |Δt| > 2 mm ou se a cor muda mais de 0,02.
    - O empate coplanar (mesma distância, cor diferente, e cada modelo com uma face da cor do outro naquele ponto) conta à parte. A face é testada numa cena só com os triângulos daquela cor. `list_intersections` do Open3D 0.20 devolve só uma de duas faces exatamente coplanares, por isso não serviu.
    - Validação: com dois builds iguais, 0 de 60. Controle positivo (a borda das longarinas de ontem): pega a 22 e a 26, e nada na 13.
- **`empates.py`.** Z-fighting visível num GLB: a mesma cena em três ordens de triângulos. Detalhes em "z-fighting antigo", abaixo.
- **`COMODOS=arquivo.json`.** No ambiente do gerador, grava a caixa de cada cômodo, para os pontos extras. O GLB sai igual com ou sem.

**Verificação.**
- **Equivalência visível.** Base (HEAD) × final, 60 esferas + 22 centros de cômodo, 0,25°: 21 de 82 pontos com diferença, todas explicadas e todas nos cômodos das 6 divisórias mudadas.
    - **Centros de cômodo.**
        - M_S10: 10,6% dos raios.
        - M_Bm: 46,9%. O azulejo e a pintura passam para o lado certo.
        - M_S14: 12,1%.
        - W_20: 13,8%.
        - W_13: 11,1%.
        - W_12: 10,9%.
        - M_W21: 10,0%.
        - M_W13: 0,4%.
    - **Causas.**
        - (a) Acabamento corrigido.
        - (b) Itens presos à parede acompanham o limite corrigido, de 1 a 7 cm.
        - (c) Carteiras do `padrao()`.
        - (d) A ponta da W_20|W_13 andou 2 cm, vista pela porta das esferas 22 e 26 (19 e 11 raios).
    - **Esferas.** Nas outras, de 1 a 423 raios (43, 46, 44, 13 e 41 são as maiores), todos olhando para dentro dessas salas pelas portas.
    - **Centros sem mudança: 14,** com 0 raios: E_21, E_13, E_12, M_E11, M_E13, M_E12, S_6, B_Mg, B_Fe, S_15, M_S17, M_S16, M_S15 e M_W12.
        - S_6|B_Mg mudou nos dados (−4,50 → −4,56 e −4,44), mas os dois banheiros têm o mesmo acabamento e as faces visíveis já eram essas, então a vista é a mesma.
        - S_15 e M_S17 ganharam enchimento de excesso, escondido.
- **Diferença de triângulos.** Só nos cômodos envolvidos. Os pares que não mudaram têm a mesma contagem, e o enchimento de excesso soma triângulos em S_15, M_S17, M_S10 e M_S14.
- **Testes.**
    - testa_modelo: código anulado 0; 262 grupos apoiados; só o balanço que já existia, a marquise.
    - Caminhada: 62/62, 0 falhas.
    - testa_geo, testa_medidas e testa_dados: 0 falhas.
- **Chrome (modo Modelo).**
    - A parede leste da M_S10 mostra as faixas da sala: rodapé, barra e pintura.
    - O banheiro M_Bm tem azulejo e pintura nos dois lados, sem o acabamento da sala dentro.

**z-fighting antigo, medido.**
- **O defeito.** Os materiais do GLB são de dupla face, e o visualizador força `T.DoubleSide`. Então duas faces no mesmo plano com cores diferentes piscam no navegador.
- **O detector (`empates.py`).** Monta a mesma cena em ordem direta, invertida e embaralhada. Um raio com a mesma distância e cor diferente em alguma ordem é um empate visível.
    - Pode deixar escapar um empate, mas não inventa nenhum.
    - Faces coplanares escondidas não contam. Uma varredura geométrica de todas as faces coplanares sobrepostas deu 36 516 pares em 1 186 planos, quase todos escondidos (fundo de caixa apoiada noutra), por isso não serve.
- **O resultado.** No build final, a 0,5°: 39 de 60 esferas, 186 621 raios. No build de HEAD saem os mesmos planos, com contagens quase iguais. Um plano a mais apareceu só no final (z 3,2 em u −19,8, v 4,9; 24 raios), mas as faces ali são idênticas nos dois builds: a amostragem por ordem é que não o pegou no de HEAD. **As divisórias não criaram nenhum empate.**
- **O maior.** z = 3,2 no corredor oeste do térreo, com 167 mil raios: 16% da vista da 38, 14% da 32 e da 26, 13% da 28 e 11% da 22. É o fundo do deck (`caixa(UFT, CSE+.15, CS0, CS1, ZDK, ZDK+.1, …)`, cor (0,8; 0,8; 0,77)) e o fundo da laje do mezanino (`caixa(CU0, CU1, 4.9, CV1, ZC_−.14, …, COR['teto'])`), os dois começando em z 3,2 sobre u −18,39 a −14,7 e v 5,3 a 53.
- **Os outros grandes.**
    - u −14,85 e −14,7, em v 48 a 53 (8,8 mil e 2,7 mil).
    - v 39,5 e 41,8, no laboratório (34).
    - u 14,43, no corredor leste (11).
    - v −0,07, na ala sul de cima (50): a pele de 5 mm da parede `f0` das salas vai de −0,005 a 0 dentro do pano do corredor, com a face no mesmo plano da face do pano.
    - z 7,28 (10).
    - Chapas com foto coplanares com painéis.
- **Por que não corrigi.** Não corrigi nesta rodada, porque escolher a cor que fica pede leitura das fotos em cada caso (no maior, o forro do corredor nas esferas 22 a 38). Está registrado com a localização na seção 7 do estado.

**Erros meus nesta rodada, todos corrigidos.**
- **Vírgula sem aspas em `medidas.csv`.** Na linha ZU, a nota tinha "3,37" sem aspas, de 07/12: 12 campos, e o leitor lia a nota truncada. `medidas.py` não conferia o número de campos. A linha foi restaurada e posta entre aspas, e agora o número de campos é conferido.
- **A mesma falha em `divisorias.csv`.** As linhas 4 e 5 tinham 14 campos: uma troca de texto minha pôs uma vírgula sem aspas. O arquivo foi reescrito por `csv.DictWriter`, e `testa_dados.py` confere todos os CSV (regra 7 do estado).
- **Comentário que engoliu código.** Um comentário acrescentado no meio de uma linha do gerador engoliu `;nv=...;n_c=sala(...)`, e o resultado foi um NameError. Pegou na hora, mas é o tipo de erro que o lint de código anulado existe para achar.
- **`git stash -- arquivo` sem necessidade.** Usei-o para ler a versão de HEAD; o certo é `git show HEAD:caminho`. Conferi que nada se perdeu: `stash list` vazio e o arquivo com as épocas.
- **Teste que passava pelo motivo errado.** O caso "chamada" de `testa_medidas.py` passava por nome indefinido, e não pela guarda de chamada. Agora cada caso exige o motivo.
- **Portas erradas na fonte.** Na primeira versão, as fontes das divisórias W0 e E1 citavam as portas erradas; foram conferidas contra `vaos.csv`.
- **Primeira troca dos limites por `None`.** Falhava na segunda passada da E_13 (o lado já preenchido). Passei a calcular os lados de cada cômodo de uma vez.

## 08/12/2026: modelo celular, etapa 1 (paredes como entidades, salas e banheiros como células)

**Pedido e escopo.** Depois da análise do Gemini, o usuário perguntou se não era melhor já fazer o modelo celular. Propus quatro etapas, e ele mandou começar rigorosamente pela 1:
1. paredes de sala e banheiro como entidades de dois lados, com o acabamento como atributo do lado da parede (sem a pele de 5 mm);
2. lajes e forros como entidades;
3. os outros grupos de empate;
4. objetos (escadas, móveis, treliça) ficam como estão.

A regra que resultou está no estado (seção 2, regra 9). Aqui ficam a evidência, os números e os erros.

**O que mudou no gerador (`modelo_patio.py`).**
- **Lâminas.** Toda parede de sala, banheiro, corredor, escada E2, rampa, sala do portão e fachada leste é uma `lamina` com dono, desenhada num passe só (`desenha_laminas`). A parede do corredor é do corredor; a sala só registra o acabamento (`acab`) no lado dela.
- **Principal e subordinada.** Fundo e laterais próprios da célula são subordinados: onde uma face principal (corredor, fachada, divisória) está no mesmo plano e sentido, a subordinada é recortada.
- **Vãos.** Janela é `furo` da parede que estiver atrás; todo vão de `vaos.csv` atravessa a parede inteira (`vaos_parede`).
- **Fecho.** Onde a face da célula na parede do corredor não tem parede atrás nem vão: lâmina de 5 mm da célula, peça `fecho_<id>` (inferida). Ficaram 8: as faixas de 3,0 a 3,1 das E_12, E_13, E_21, W_12, W_13 e W_20 (acima do pano do corredor), a ponta da S_15 (u 19,58 a 20,13) e a da M_S14 (u 15,55 a 19,40).
- **Área de acabamento sem parede** (impressa pelo gerador): bate com a área das portas e janelas de cada célula (±0,004 m² nas portas).

**Verificação, primeira parte (div2 = commit 3756b77 × cel1).** `compara_visivel.py` nas 60 esferas e nos 22 centros de cômodo, classificando cada raio diferente:
- 148 516: acabamento da célula em `f0` onde o empate antigo mostrava o pano (z-fighting que deixou de existir);
- 32 756: banheiro, face do lado do corredor 5 mm atrás (a pele saiu da frente do pano);
- 204 + 123: empates antigos (a outra ordem dos triângulos, ou as duas faces conferidas nos dois modelos);
- 170: bordas da pele dos banheiros e fecho na basculante (este, errado; ver abaixo).

Nenhum raio sem causa.

**Erros meus na primeira parte, corrigidos.**
- **Indentação.** As linhas do fecho dos banheiros entraram no meio de um laço.
- **Ordem.** A asserção "lâmina criada depois de desenhar as paredes" pegou a fachada, que vem depois das salas no código. O passe de desenho foi para logo antes de `ITP0`.
- **Normais invertidas.** As faces p0 das lâminas saíam com o sentido trocado. A sobreposição de raios da esfera 11 foi de 0,47° para 1,85° de mediana. Corrigido com `qo` (face para fora), mais o recorte principal/subordinada e os furos hospedados: 0,44°.
- **Defeito antigo achado por isso: as janelas das salas E estavam cobertas pela fachada.** A face da fachada em u 20,13 coincidia com o fundo das salas e passava por cima dos vãos. Agora o vão é furo da fachada.

**Intrusões: peças de outras entidades dentro das células.** Um teste novo (`intrusao.py`) roda o gerador em memória e procura caixas e lâminas que entram no volume de uma célula. Achou 7 paredes, todas corrigidas:

| Onde | O que entrava | Correção e evidência |
|---|---|---|
| M_E12 | Parede norte da escada E2, 0,18 m | A sala termina na face norte dela, v −4,35 (era −4,10). A parede virou lâmina principal. Interior não fotografado |
| M_W12 | Parede da rampa, 0,18 m | A sala termina em v −4,60, face norte da parede da rampa (estimada pelas esferas 48 e 49) |
| M_S17 | Parede creme da cantina, 0,15 × 2,3 m | Acima de 3,2 só a partir de v 7,51, a face de fora do fundo da sala. A esfera 51 mostra a sala sem divisória |
| M_S17 | Guarda-corpo azul do recuo, 1,09 m em planta, 0,63 m acima do piso | Para em u −12,96, a face de fora da parede oeste da sala, onde estão as janelas medidas na 51 |
| M_S14 | Fundo do palco do auditório (v 6,30 a 6,45, até 4,5) e trecho da parede diagonal | Param na face de baixo da laje da sala (3,23 = FF − 0,14). Fica aberta a sobreposição sala × auditório (seção 7 do estado) |
| M_S15, M_S16 | Paredes do poço de luz até 3,8, 0,42 m acima do piso | Param em 3,23 sob as salas (até v 7,09), seguem a 3,8 além |
| M_S14, M_S10 | Laje plana de fechamento do auditório a 4,5 (0,8 e 1,1 m acima do piso), à vista no Chrome | Começa em v 7,09 sob as duas salas |

E 11 lajes ficaram como aviso para a etapa 2 (lista na seção 7 do estado). A regra de classificação é a entrada na altura da célula: mais de 0,30 m é parede (falha); até 0,30 m é laje (aviso).

**O detector de empates estava cego; refeito.** Depois das correções de intrusão, `empates.py` deu 17 086 raios, contra 183 893 no build anterior: as esferas 22, 26, 28 e 32 tinham sumido da lista. Não aceitei sem entender.
- **Teste.** Numa cena só com cada cor, as duas faces do empate de z = 3,2 do corredor oeste continuavam lá, em 3,2, nos dois GLB.
- **Causa.** O método antigo comparava a face devolvida em três ordens de triângulos (direta, invertida, embaralhada). Quando as três escolhem a mesma face, o empate some. No cel3, as três escolheram a mesma face num plano de 166 846 raios.
- **Método novo.** Para cada cor atingida, a cena sem os triângulos dessa cor (±0,02 por canal). Os raios que tinham batido nela são lançados de novo: se acertam uma face paralela (|cos| > 0,999) na mesma distância (±2 mm), é empate. Não depende da ordem. A exigência de face paralela tira os raios que passam rente à quina de duas faces. Leva cerca de 5,5 min por modelo.
- **O que ele mostra.**
    - Base (div2): 1 319 611 raios, 74 de 82 pontos de vista.
    - Final: 975 575.
    - Por tipo de plano: verticais de 437 593 para 93 624; horizontais de 882 018 para 881 951.
    - Faces das células (planos cujo ponto de exemplo cai numa face de célula): de 343 825 para 0.
    - Vistos dos 22 centros de cômodo: de 294 798 raios para 51, todos em planos fora da célula vistos pela porta, mais z 4,55 na M_S14 (laje, aviso).

  O grosso que sobra é horizontal: z = 3,2 do corredor oeste (363 847) e pisos em z = 0. É a etapa 2.

**Empates que a etapa 1 tinha criado ou deixado, achados pelo método novo e corrigidos.**
- **Basculante S_b (u −5,65 a −3,50, z 1,84 a 2,43), sobre os banheiros S_6 e B_Mg.** Eu a tinha fechado com o fecho de 5 mm, porque o fecho só respeitava a porta da própria célula. O caixilho termina na face interna e empatava com o fecho (399 raios).
    - Regra nova: o fecho respeita todos os vãos da parede.
    - A esfera 15 confirma que o vão é passante: atrás das folhas abertas para o corredor aparece o interior do banheiro.
    - As peças `fecho_S_6` e `fecho_B_Mg` saíram (382 → 380 peças).
- **Peitoris.** O peitoril (`BW`, de jz0 − 0,035 a jz0) entrava 1 cm na parede, e o topo dele ficava no plano do fundo do vão.
    - Já existia nas salas de cima (de 2 a 53 raios por janela) e ficou novo nas salas E (48 raios), porque a fachada agora tem o vão.
    - Agora o peitoril fica só do lado da sala.
- **Porta e lousa da Sala 06 (E_12).** A folha aberta (rente à parede a0, u 14,25 a 15,20) e a moldura da lousa (medida pela 11, começando em 14,955) ocupavam o mesmo lugar, com faces coplanares em v −12,29.
    - Na esfera 11, a folha fica rente à parede e passa por trás da borda da lousa: as venezianas da folha aparecem sob a bandeja e à direita da borda.
    - A lousa ganhou afastamento de 0,045 m (`af`, inferido).

**Peças próprias acima do forro.** As folhas de porta aberta atravessam o vão, como devem. Na M_S14 (forro a 2,77), o `padrao` punha o ar-condicionado a 2,60–2,95 e a gaiola do ventilador até 3,07, furando o forro; os dois agora descem com o forro.
- **Erro meu no caminho.** Desci também a TV, que caiu na frente da lousa (vi no Chrome). A TV cabia (topo 2,72) e voltou ao lugar.
- **Ventilador, medido de passagem.** As gaiolas têm cerca de 0,77 m de diâmetro na esfera 11 e 0,70 m na 51; o modelo usa 0,84.
    - Na E_12, o topo encosta no forro, como na foto.
    - Na M_S17, o centro medido a 2,57 sob forro a 2,77 não comporta a gaiola: uma das medidas está errada. Fica aberto para a etapa 4.

**Fresta e empate no corte do palco.** O primeiro corte do fundo do palco ia até u 19,52, a face de fora da parede leste suposta da M_S14.
- **A fresta.** Ficava uma fresta de 0,12 m entre 3,23 e 3,70, que a esfera 19 via (16 raios).
- **O empate.** Cortando em 19,40, as pontas do palco e da laje de fechamento ficaram no plano da face da sala (empate visto do centro dela).
- **Solução.** Até 19,40, o palco vai a 3,23. Entre 19,40 e 19,52 vai a 3,70, o pé da parede. Depois de 19,52 vai a 4,5. As pontas agora ficam encostadas em sólidos. Regra no estado: uma peça que para junto de uma célula termina dentro de um sólido, nunca no plano da face.

**Comentário que engoliu código (de novo).** Ao converter a parede norte da escada E2 em lâmina, pus um comentário depois do `ocl(...)`, no meio da linha. Ele engoliu o forro e o piso do patamar junto da escada (`caixa(15.55,16.,…)`, `pisoq('mez',…)` e `caixa(UE,16.,E2V0,E2V1,…)`).
- O lint de `testa_modelo.py` pegou ("código anulado: linha 470").
- Os builds intermediários cel3 a cel6 estavam sem essas peças. O cel7 as devolveu, e a diferença visível ficou só ali (z 3,37, u 15,55 a 16,0).
- É a quinta vez. A regra 7 da rotina (comentário só em linha própria ou no fim) continua valendo, e o lint continua necessário.

**Limpeza do pyflakes em `modelo_patio.py`.** Saíram o `import random` sem uso, a variável `N` sem uso em `desenha_laminas` e `sc` em `padrao`. O GLB e as peças saíram byte a byte iguais (dois builds, com e sem a limpeza).

**Verificação final (cel12, instalado).**
- **Testes.**
    - testa_modelo: código anulado 0, grupos soltos 0, o balanço candidato que já existia.
    - Caminhada: 62/62, 0 falhas.
    - testa_geo, testa_medidas e testa_dados: 0 falhas.
    - pyflakes limpo nos três arquivos tocados.
- **`intrusao.py`.** 0 paredes, 11 lajes (aviso), 4 folhas de porta aberta (próprias).
- **Sobreposição de raios.**
    - Esfera 11: 0,47° → 0,46° (p75 1,28°).
    - Esfera 50: 0,24° (p75 0,68°), igual.
    - Esfera 51: 0,36° (p75 1,09° → 1,07°).
    - Junções iguais (0,68°, 0,56 → 0,57°, 0,73°).
- **Cadeia de `compara_visivel.py` entre builds.** Cada passo tem diferenças só onde quis mudar:
    - cel3 → cel4: 2 233 raios, todos no vão da basculante;
    - cel5 → cel6: só a lousa da E_12;
    - cel6 → cel7: só o piso restaurado em z 3,37;
    - cel7 → cel8: só o interior da M_S14;
    - cel8 → cel9: M_S10, M_S14 e 7 raios da esfera 46, que olha a M_S14 pela porta;
    - cel9 → cel10: só a TV da M_S14;
    - cel10 → cel12: a fresta (16 raios na 19, 3 num ponto do auditório).
- **Chrome (modo Modelo), câmera posicionada:**
    - E_12: porta e lousa como na foto 11;
    - S_6: basculante aberta para o corredor, vista de dentro e de fora;
    - M_S17: parede oeste limpa;
    - M_S14: sem a faixa da laje, ar-condicionado sob o forro, TV acima da lousa;
    - auditório: fundo do palco;
    - poço de luz;
    - patamar da escada E2 com piso;
    - fachada leste por fora.

**Verificação, segunda parte (div2 × cel12): os raios sem causa e o que eles mostraram.** A primeira classificação (feita para o cel1) deixou 162 645 raios como "outro", porque só conhecia as causas daquele build. Refiz a classificação de todos os raios diferentes (342 670, nas 60 esferas e nos 22 centros de cômodo, 0,5°) em três grupos:
- **(a) 203 186: empate do div2 resolvido.** À mesma distância (±2 mm), e o div2 tinha ali uma face paralela de outra cor (o método de `empates.py`, aplicado ao div2 no ponto que ele mostrava). É o z-fighting das faces das células que a etapa 1 tirou.
- **(b) 18 659: a cor mudou na mesma face, sem empate antes.** Quase todo nas salas de cima (M_E12, M_W12, M_S14, M_S17): o lado da parede do corredor mostrava a cor do pano do corredor (0,67; 0,65; 0,64) e agora mostra o acabamento da sala (parede e dado), registrado por `acab`. Mais 727 raios no B_Fe, do mesmo tipo.
- **(c) 120 825: a distância mudou.** Separei por ponto de vista e plano, com amostras:
    - banheiros (S_6, B_Mg, B_Fe, M_Bm): a face do lado do corredor 5 a 7 mm atrás (a pele saiu), mesma cor;
    - E_12: a lousa 0,045 m mais perto (Δt −0,045 a −0,050, plano v −12,28), e as janelas do fundo (u 20,13) agora vazadas;
    - E_21, E_13, W_12 e E_12: as janelas do fundo vazadas (a foto da janela aparece 0,11 m atrás);
    - M_S17: a parede creme da cantina saiu de dentro da sala; M_S15 e M_S16: as paredes do poço de luz saíram (aparece o piso); M_S14 e M_S10: palco, laje de fechamento e ar-condicionado;
    - escada E2 e rampa, vistas do mezanino (esferas 46 a 49): a face que se vê passou de v −3,98 (lateral antiga da M_E12, que entrava 0,19 m na caixa da escada) para −4,17, a face medida da parede norte da escada (esfera 14); e de −4,30 para −4,42 na rampa (a lateral antiga da M_W12 entrava 0,12 m além da face sul medida da parede da rampa). As duas são correções.

**Defeito meu achado por esta classificação: fresta na fachada leste e entalhe na rampa.** Entre os raios (c), cinco da esfera 49 e dois da 47 saíam para o céu no cel12 e batiam numa parede no div2. Seguindo esses raios:
- **Fachada leste.** Ao mudar o fim da M_E12 de −4,10 para −4,35 (por causa da parede norte da escada), encurtei a sala inteira, e não só o trecho junto da escada. A leste da escada (u 19,58 a 22,05), onde a sala dava para fora, a face sul de fora recuou de −3,98 para −4,23, a laje e o forro de −4,10 para −4,35, e abriu uma fresta de 0,18 m entre a escada e a fachada, de z 4,0 a 6,5. É exterior, que está congelado.
- **Rampa.** Do mesmo jeito, com a M_W12 terminando em −4,60, ficou um entalhe de 0,12 × 0,18 m entre o fundo da sala (u −13,12 a −13,0) e o começo da parede da rampa (u −13,0). A esfera 49 via por ele o interior da sala (3 267 raios a 0,25°).
- **Bolso junto à escada.** O trecho de cima da parede leste da escada e a tampa da escada começavam em v −4,10, o fim antigo da sala; com a sala em −4,35, ficou um bolso de 7 cm entre elas e a parede norte da escada.

**Correção (cel13, e cel14 para a tampa da escada).**
- A leste da escada, peças da fachada (`fachada_L`, inferidas, `reg('fachada_sul_ME12')`) devolvem a face de fora a −3,98 de z 3,37 a 6,47, com as faixas de cor de antes (rodapé, dado e parede, que eram da sala), e a laje e o forro até −4,10. A face de −4,35 é da M_E12, que registra nela o acabamento. O canto u 19,40 a 19,58 entre a parede norte da escada e essas peças é uma lâmina própria, para não haver duas faces coplanares no mesmo sentido.
- A parede da rampa começa em u −13,12, a face de fora do fundo da M_W12.
- O trecho de cima da parede leste da escada (z 5,6 a 7,15) e a tampa da escada começam em −4,17.

Conferência do cel13:
- **Varredura da fresta** (raios para leste a partir de u 19,8, v −4,50 a −3,40, z 3,0 a 7,8): igual ao div2. Fica aberta, nos dois, a faixa z 6,55 a 7,15 acima do forro (já existia) e a janela da escada (v > −3,96, vidro fora da conta).
- **Face sul a leste da escada** (raios de v −3 para o norte em u 19,7 a 21,9): −3,98 de z 3,40 a 6,45 e −4,10 na laje e no forro, igual ao div2.
- **`compara_visivel.py` cel12 × cel13** (0,25°): 5 de 82 pontos de vista com diferença, todos nesses lugares: esferas 46, 47 e 48 (bolso e tampa da escada), 48, 49 e 53 (entalhe da rampa). Nenhuma outra.
- **Testes:** testa_geo, testa_medidas e testa_dados com 0 falhas; testa_modelo com código anulado 0 e grupos soltos 0; pyflakes limpo; caminhada 0 falhas; `intrusao.py` com 0 paredes e as mesmas 11 lajes.
- **`empates.py`** (mesmos 82 pontos de vista), plano a plano contra o cel12: caem os dois planos z = 7,6 vistos pela fresta da tampa da escada (49 e 32 raios para 4 e 4). No primeiro cel13 apareceu um plano novo, u = 15,55, com 2 raios na esfera 46: a tampa, estendida até −4,17, entrava 0,07 m no pano do corredor leste (lâmina u 15,55 a 15,73, até v −4,10 e z 7,28), e as duas pontas ficavam coplanares no mesmo sentido. Eu tinha escrito aqui que só se tocavam numa aresta; a lista das peças com face naquele ponto (gerador instrumentado) mostrou a sobreposição. A faixa −4,17 a −4,10 da tampa passou a começar em u 15,73.
- **Build final (cel14, instalado).** `empates.py`: 975 502 raios, 218 planos, os mesmos do cel12; só mudam os dois planos z = 7,6 (49 e 32 → 4 e 4); verticais 93 624, horizontais 881 878. `compara_visivel.py` cel13 × cel14: 1 raio, na aresta em u 15,55. Testes, lint, `intrusao.py` (0 paredes, 11 lajes) e caminhada (0 falhas) repetidos no cel14.
- **Chrome (modo Modelo, câmera posicionada):** a face sul vista de fora, de sudeste, contínua, com rodapé, dado e parede; o canto da rampa visto do ponto da esfera 49, sem fresta.

**Regra que sai disto** (no estado, regra 9): mudar o limite de uma célula não pode mover uma face de fora. Onde a célula deixa de ocupar um trecho que dava para fora, uma peça da fachada fica com a face antiga.

**Mudança visível por fora (para decidir com o usuário).** A fachada leste agora tem os vãos das janelas das salas E. De fora, no vão aparece o verso da foto "vista pela janela", espelhado. A fachada estava congelada, então isso fica registrado para decisão. (Resolvido na rodada seguinte, cel15 a cel17: tampa atrás de cada foto; ver "Verso das fotos".)

**Espaço em disco.** No meio da rodada o disco do servidor encheu (175 GB). Apaguei primeiro só builds intermediários meus (cel1 a cel6 e buffers de sobreposição), o que deixou cerca de 500 MB livres. Depois, com autorização do usuário para apagar o que se regenera, saíram `target/debug` do Pincelism (19 GB, refeito pelo próximo `cargo build`) e `~/.cache/pip` (1,7 GB): 21 GB livres. O código e os dados do Pincelism, `target/release`, os dados de trabalho do Rogacionista e o diretório temporário de outra sessão (11 GB) ficaram intocados.
## 08/12/2026 — Verso das fotos: a fachada leste vista de fora e tudo o que tinha o mesmo defeito (cel15 a cel17)

**Pedido.** Começar pelas pendências, pela fachada leste vista de fora: pelos vãos das janelas das salas E aparecia o verso, espelhado, da foto "vista pela janela".

**Causa.** O GLB marca todos os materiais como `doubleSided` e o visualizador força as duas faces. Toda superfície com foto ("imagem real recuada", painel de janela, letreiro) mostra a foto espelhada a quem olha por trás. Os painéis das janelas ficam 0,11 m por fora da face de dentro da parede, ou seja, dentro do vão; por fora, nada os cobria.

**Primeira correção (cel15): tampa nas janelas das salas.** Em `sala()`, um quadrilátero opaco 1 cm por fora de cada painel (`P0(q, 0.12, z)`), voltado para fora. De dentro o painel fica na frente; de fora, a tampa. Cor VJE (0,16; 0,19; 0,21), vidro neutro escuro, suposta, porque nenhuma foto mostra as janelas leste por fora.
- Conferência com o script de visibilidade dos painéis (alvos nos planos u 20,24 e 22,04, observadores a leste de u 23 em 5 alturas): no cel14, 2 287 a 2 322 pares por altura viam o verso; no cel15, 0. Os painéis seguem vistos de dentro (1 007 alvos, igual).
- `compara_visivel.py` cel14 × cel15 mostrou mais do que a fachada leste: as esferas 22, 26 e 28 (corredor oeste do térreo), 49 (rampa) e 53 (corredor oeste de cima) também viam versos, nas janelas das salas W, que dão para o corredor oeste coberto (plano u −13,12). Lá a cor **não** é suposta: as fotos mostram essas janelas por fora.

**Janelas do lado oeste (cel16).** Recortes das esferas 22, 26, 28 e 53, e medianas em caixas escolhidas sobre os vidros (sRGB/255, como `cor_foto`):
- térreo, esferas 26 e 28: caixilho branco, grade, vidro escuro azulado. Medianas de 4 caixas: R 0,10 a 0,26, G 0,18 a 0,34, B 0,28 a 0,49; mediana das medianas **VJO = (0,17; 0,23; 0,35)**, estimada (duas fontes concordam no tom; a cor fosca não traz caixilho nem grade);
- andar de cima, esfera 53, de raspão: caixilho branco e vidro claro (0,37 a 0,68), reflexo do céu que uma cor fosca não reproduz. Ficou VJO também, com o motivo registrado;
- a janela da M_W12 que a esfera 49 vê de frente, a 3,9 m (4 475 raios a 0,25°): tela mosqueteira azul-clara, travessas azuis. Recebe a **própria foto** projetada (`sup(..., [49])`), medida;
- os raios das esferas 22, 26 e 28 que atingem as tampas são fatias de 5 a 12 raios entre colunas, em ângulo rasante: a mediana da foto nesses raios cai na parede azul (pose a 20 a 50 m), por isso não foram usados para a cor.
- Regra das cores no código: normal para −u (corredor oeste) → VJO; M_W12 junto da rampa → foto; o resto → VJE.

**O mesmo defeito em outras superfícies: `verso_fotos.py` (novo).** Em vez de caçar caso a caso:
- o gerador grava `superficies_foto.json` ao lado do GLB, com o lado fotografado de cada superfície ('frente': o lado das esferas usadas, ou o dado na criação; None nos letreiros encostados em parede);
- o verificador lança raios de 4 078 pontos de vista (60 esferas, 22 centros de cômodo, grade de 3 m sobre o terreno em z 1,6, 4,5, 10 e 25) até uma grade de alvos em cada superfície; acusa se um ponto do lado de trás a atinge. Superfície de lado desconhecido é acusada se for vista pelos dois lados.
- No cel16 (com as janelas das salas já tampadas), achou 14 de lado conhecido: as bandeiras das portas de S_6, B_Mg, S_1, S_j, S_5, E_30, W_29, M_E29 e M_Bm (imagens das portas vistas do pátio; os cômodos atrás agora são modelados, e de dentro se via a foto espelhada), o pano de vidro norte (`vidro_N_leste` e `vidro_N_oeste`), a janela da escada (`vidro_E2`, que pela abertura da chapa leste aparecia do estacionamento), a placa do banheiro feminino e a faixa `marquise_rede`. E 5 letreiros da fachada norte vistos pelos dois lados (`let_faixa`, `let_ensino`, `let_colegio`, `let_marca`, `let_oitao`).

**Correção geral (cel17).** Antes do atlas, cada superfície de lado conhecido (fora os painéis das salas, que já têm tampa) recebe uma tampa opaca 3 mm atrás, voltada para trás, e 4 tiras nas bordas: sem elas, 2 superfícies ainda vazavam por raios rasantes que entravam pela fresta de 3 mm (33 e 164 pares, de pontos altos e distantes da grade). Cor: VJE em vidro e vão de porta, cinza (0,6; 0,6; 0,58) em placa e painel, supostas. Os 5 letreiros da fachada norte declaram a frente (lado da rua, onde está a esfera 0). Duas exceções, porque as fotos mostram:
- **`vidro_N_oeste`**: `compara_visivel.py` mostrou que as esferas 39 (5,8 m), 40 (7,3 m) e 42 (7,4 e 8,8 m) veem o verso inteiro (u −7,14 a −0,70, z 3,5 a 7,0). O recorte da 39 mostra, por aquele vão, o pátio (treliça, colunas vermelhas, guarda-corpos): a superfície é uma imagem recuada no meio do poço aberto. O verso leva a foto dessas três esferas, pelo mesmo método da frente. No primeiro build o verso saiu cinza-claro (o preenchimento "sem foto" do atlas): as paredes com vãos registram oclusor na parede inteira, e a projeção achava que as esferas não viam pelos vãos (janelas da biblioteca, abertura do poço). Para esta superfície a visibilidade passou a ser por raio contra a malha já desenhada, sem vidro (`visivel_raios`). O resto do atlas não mudou. Células sem foto no atlas: 13,5% (cel16) → 15,1% (a parte do verso acima de z 7 que nenhuma das três vê).
- **`vidro_N_leste`**: as esferas 3 (14 m) e 9 (3,3 m) veem o verso cinza, medianas (0,55; 0,53; 0,51) e (0,57; 0,53; 0,51) nos raios que o atingem: VNL (0,56; 0,53; 0,51), estimada. A esfera 1, a 16,5 m, dá (0,29; 0,29; 0,35) em 144 raios, mais escura, e ficou só registrada.

**Conferência do cel17 (instalado).**
- `verso_fotos.py`: 0 superfícies com verso visível, 0 vistas pelos dois lados (90 superfícies, 16 de lado desconhecido).
- Visibilidade dos painéis da fachada leste: 0 de fora, 1 007 vistos de dentro.
- `compara_visivel.py` cel14 × cel17 (0,25°): 26 de 82 pontos de vista com diferença, todas nos versos: janelas leste e oeste (esferas 20, 22, 23, 26, 28, 49, 53), pano de vidro norte (1, 3, 9, 39, 40, 42), bandeiras vistas de dentro (centros de S_6, B_Mg e M_Bm, de 3 698 a 5 325 raios cada) e letreiros. As diferenças pequenas (esferas 0, 2, 4, 5, 6, 14, 16, 21, 43, 46; de 1 a 243 raios, em grupos de 1 a 49) são raios que roçam as bordas de 3 mm das tampas, com |Δt| de 1 a 17 mm. Exceções: 2 raios da 46 e 1 da 14 mudam 0,3 a 2,1 m, porque passavam exatamente pela fresta da aresta e agora batem na tira.
- `empates.py`: 975 503 raios contra 975 502 no cel14; verticais 93 624 (iguais), horizontais 881 879. O raio a mais é um só, da esfera 39, em (−2,46; −30,0; 3,0): aresta do topo de uma parede (linha 507, z 0 a 3,0) com uma face da família do plano z = 3 que já tinha 6 066 raios. Fica para a etapa 2 (lajes). Nenhum plano das tampas.
- `intrusao.py` (0 paredes, 11 lajes), caminhada (0 falhas), testa_geo, testa_medidas, testa_dados, testa_modelo (código anulado 0, grupos soltos 0), pyflakes: limpos.
- Chrome (modo Modelo): do estacionamento a leste, pela abertura da chapa, as janelas leste em vidro escuro e a janela da escada sem a foto espelhada. Do corredor oeste do térreo, as janelas W em azul-marinho (antes, fotos espelhadas). Da esfera 49, a janela da M_W12 com a tela da foto. Da esfera 42, pelas janelas da biblioteca, o verso do pano de vidro com lâmpadas, caixilhos e coluna vermelha da própria foto.

**O que não foi modelado (sem inventar).** Caixilho branco e grade das janelas W vistos de fora (esferas 22, 26, 28, 53); o reflexo claro dos vidros de cima vistos de raspão; o interior das salas visto pelo vidro de fora. Isso exigiria faces de um lado só, e o projeto usa as duas faces de propósito: os raios das ferramentas também contam os dois lados.

## 08/12/2026 — Modelo celular, etapa 2: lajes, forros e coberturas como entidades (cel18 a cel23)

**Pedido.** "Continue rigorosamente agora com o restante da etapa dois, de forma extremamente documentada." A etapa 2 (regra 9 do ESTADO) é: lajes e forros como entidades, a começar pelo conflito deck/laje em z 3,2 do corredor oeste, lido nas esferas 22, 26, 28, 32 e 38; depois as 11 lajes que `intrusao.py` acusava dentro de células e os planos de empate horizontais de lajes, forros e pisos sobre laje. Os empates de piso sobre piso no térreo (z ≈ 0) e os de telhado, muro e faixa externa ficam na etapa 3 ("os outros grupos de empate").

### Correção de uma afirmação minha (rodada anterior, cel17)

No diário (seção do verso das fotos), no ESTADO (linha de z-fighting) e na mensagem do commit d6ef5c1 eu escrevi que o raio de empate a mais do cel17, da esfera 39 em (−2,46; −30,0; 3,0), era "de aresta, num par que já existia". **Estava errado, e eu não tinha conferido.** O `quem_tri.py` (gerador instrumentado que lista os triângulos que passam por um ponto, com a linha de origem) mostra que o triângulo é a **tira de cima da tampa do verso do `fundo_NO`** (um `qo` do passe do verso, cor VSUP), no mesmo plano do topo da parede `caixa(-4.95, -0.9, -30.18, -30.0, 0, 3.0, …)`. Ou seja, o raio a mais foi introduzido pela minha própria tampa. Correção nesta rodada: as tiras das bordas ficam 1 mm para dentro da borda da foto. No cel23 o plano z = 3 não tem mais nenhum raio de empate.

### A regra nova: laje como entidade

Em `modelo_patio.py`, logo depois de `desenha_laminas`:
- `laje(nome, u0, u1, v0, v1, z0, z1, cor, dono, prio)` registra uma caixa horizontal. `desenha_lajes()` desenha todas de uma vez, depois de todos os pisos texturizados (GP) e lâminas registrados, antes do passe do verso.
- **Recorte por prioridade.** De cada laje sai o volume (1) das lajes de prioridade maior, ou igual e registradas antes; (2) dos **vazios das células** de outros donos (sala: do piso ao forro, `zf .. zf+ZFs`; banheiro: do piso à altura das paredes, `Z_BANH`); (3) dos **cortes** (`corte()`, peça desenhada à parte que atravessa a laje: viga, guarda-corpo, parede feita com `caixa`) e de **todas as lâminas** (paredes-entidade), com prioridade 2.
- **Prioridades:** 3 piso e forro das células (agora lajes da própria sala ou banheiro, em vez de `caixa`); 2 cortes e lâminas; 1 lajes de piso e forros de corredor, patamar e ambientes; 0 coberturas, chapas secundárias e a base dos parapeitos.
- **Face de cima que é piso.** Onde um piso texturizado (`pisoq`) está no plano da face de cima de uma laje, essa face não é desenhada: o piso é a face. Antes as lajes paravam 2 mm abaixo do piso (`FF−.002`, `ZC_−.002`) e a fresta caía dentro da tolerância de 2 mm do teste de empates. Para pisos feitos de quadriláteros (o fim plano da rampa oeste), `cobre_piso()` registra o retângulo.
- **Asserção:** depois do recorte, dois pedaços de lajes diferentes não dividem volume.
- **Relatório:** o build imprime, por laje, o volume cedido a cada peça. No cel23: 83 lajes registradas, 154 pedaços desenhados, 25 cederam volume. Exemplos: `laje_mez_W` cedeu 1,55, 1,48 e 0,95 m³ às células W_20, W_13 e W_12 e 1,24, 1,19 e 0,76 m³ aos forros delas; `deck_corredor_O` cedeu 17,6 m³ à laje do corredor de cima (era a mesma laje desenhada duas vezes); `laje_E2_fundo` ficou com 0 pedaços: estava inteira dentro da laje do mezanino e do patamar da escada E2 (volume duplicado desde que foi criada).
- `intrusao.py` passou a ler os pedaços das lajes (`LAJ_FEITA`), que não são mais `caixa()`, e a classe "laje" passou de aviso a falha (código 1): com a etapa 2 ela zerou, e uma regressão deve parar a rodada.

### Leituras nas fotos antes de mudar cor

`cor_plano.py` (scratch): mediana e quartis da foto nos raios que atingem o plano z = Z dentro de uma caixa, por esfera, em sRGB/255 como `cor_foto`.
- **Corredor oeste, z 3,2, sobre a faixa onde chapa e laje se sobrepunham:** 22 (0,70; 0,53; 0,40), 26 (0,62; 0,62; 0,56), 28 (0,56; 0,55; 0,48), 32 (0,67; 0,64; 0,55), 38 (0,72; 0,68; 0,57). Nas fotos é uma laje só: chapa ondulada com vigas transversais e faixa translúcida junto à parede oeste. A 22 sai quente pela luz que entra pela passagem e ficou fora. **DECK = (0,65; 0,63; 0,56)**, mediana das outras quatro, medida. Nas faixas da chapa a oeste (u −20,15 a −18,9, entre as faixas translúcidas), as medianas (refeitas no cel17 para este registro) são 22 (0,69; 0,56; 0,43), 26 (0,56; 0,52; 0,47), 28 (0,44; 0,41; 0,38), 32 (0,61; 0,57; 0,48) e 38 (0,71; 0,66; 0,55), com p75 de 0,68 a 0,83 em R: mais espalhadas que no meio do corredor (a faixa mistura chapa e trechos translúcidos). Ficaram com DECK, porque é a mesma chapa; a mediana das cinco (0,61; 0,56; 0,47) cai dentro da variação entre esferas.
- **Alcova diante da quadra, z 3,2:** 31 (0,53; 0,51; 0,47; 72 mil raios, logo abaixo), 33 (0,50; 0,50; 0,51), 32 (0,47; 0,44; 0,38; a 5,5 m). Cor **(0,52; 0,5; 0,49)**, medida (duas fontes perto concordam). Era (0,8; 0,8; 0,76), suposta.
- **Chapa ao norte do corredor, sobre a passagem (u −20,15 a −18,3, v 3,9 a 5,3):** só a 22 vê, 192 raios, (0,88; 0,77; 0,39), amarelada. Uma fonte só: a cor **não** foi mudada. Nessa área a ponte e a viga da passagem (rosadas, estimadas) passam a vencer a chapa, por estarem registradas antes com a mesma prioridade.
- As duas cores entram na lista de peças (`forro_corredor_cor`, `forro_alcova_cor`), com as medianas.

### O que mudou, peça por peça

- **Corredor oeste (z 3,2).** A laje do corredor de cima (`laje_corredor_O`, `ZC_−0,14` a `ZC_`, prioridade 1, cor DECK na face de baixo) e a chapa (`deck_corredor_O` e faixas, prioridade 0) deixam de dividir o plano: a chapa cede à laje. A chapa da passagem (`deck_passagem`) cede à ponte, à viga e às paredes que a atravessam (`corte` da mureta oeste e da parede em v 4,9). A alcova cede 0,095 m³ à laje do corredor. O guarda-corpo azul da cantina (`caixa(CU1−.04, CU1, 4.9, 15.24, ZC_−.14, …)`) é corte da laje (o fundo dele estava no plano do fundo da laje: 200 raios).
- **Laje do mezanino (E, W, S).** `laje_mez_*` de FOR a FF. Nas salas E (E_12, E_13, E_21), W (W_12, W_13, W_20) e na S_15 a laje entrava 1,12 m, 2,02 m e 0,02 m em planta, 0,10 m abaixo do forro delas: dentro da sala aparecia uma faixa de forro a 3,00 m junto à parede do corredor. Agora a laje cede ao vazio e ao forro da célula e fica, sobre a sala, de 3,18 a 3,37 m. **Conferido na foto da esfera 11 (dentro da E_12):** a junção forro–parede do corredor fica a el 23,7° nivelada (descontada a inclinação), a 3,16 m da parede (rumo a 3,75° da perpendicular): z ≈ 1,75 + 3,16 × tan 23,7° = 3,14 m. Bate com o forro a 3,10; a faixa a 3,00 daria el ≈ 21,4°. A sobreposição de arestas (`sobrepoe_raios.py`) da 11 mostrava no cel17 uma aresta verde atravessando o forro (a borda da laje) que a foto não tem; no cel23 ela sumiu e a linha forro–parede cai sobre a junção da foto (p75 1,72° → 1,69°).
- **Parapeitos do mezanino.** A base (FOR a FF) virou laje de prioridade 0, que cede à laje onde ela existe; o corpo de FF para cima ficou como estava. Antes a metade de dentro da base ficava dentro da laje, com a face de baixo no plano da face de baixo dela (6 066 raios em z 3,0). Onde a laje é só de FF−0,2 a FF (parapeitos N e P), a base continua embaixo dela.
- **Viga do patamar da escada principal.** Subia de 2,7 m até FF, com o topo no plano do piso do patamar (50 574 raios em z 3,37) e dentro do último degrau (296). Agora vai de 2,7 m até FOR, e a laje do patamar (`laje_patamar`, FOR a FF) fica por cima.
  - **Furo achado por causa disso:** a ponta de cima das duas bandas laterais da escada (paredes de 17 cm) não tinha face em u = ub. O topo da viga em FF tapava o fundo da abertura; com a viga baixada, a esfera 43 via 1 m para dentro da banda (173 raios, `compara_visivel.py` e `raios_esf.py`). Fechei a ponta com uma face de FF até o topo da banda. No cel23 a 43 vê a ponta fechada, a poucos centímetros de onde via o topo da viga.
- **Paredes com o topo no plano do piso do mezanino** (achadas por `topo_sob_piso.py`, scratch: toda caixa cuja face de cima está no plano de um piso texturizado que a cobre): `caixa(BU0−.2, BU0, VG, VB, 0, FF)` (u −0,9 a −0,7) e o trecho da parede do bloco norte de u −0,7 a 0,42 (`caixa(BU0, PU0, VB−.2, VB, 1.05, FF)`) param em FF−0,2, sob as lajes da passagem norte e do mezanino norte; a parede `caixa(−1.14, −.99, −38.4, −28.8, 0, FF)` para em FF−0,2 só sob a `laje_mez_N_3`. Eram o resto dos raios de z 3,37 (15 277 no cel18).
- **Lajes de piso do andar de cima** (`FF−0,2` a `FF−0,002` com piso por cima, nas linhas da escada E2, do vestíbulo leste, da rampa superior, da passagem norte, do mezanino norte e do mezanino leste sul): viraram lajes até FF, com a face de cima coberta pelo piso (7 200 raios em z 3,37). O parapeito do mezanino leste sul (`caixa(12.5, 12.65, VAL, VG, FF−.2, FF+.85)`) é corte da laje dele.
- **Patamar oeste (escada externa e rampa oeste).** Seis lajes, três com o nível 2,695 escrito à mão e três com ZLP = ZR2(−16) = 2,69476 (0,24 mm abaixo), sobrepostas entre si; uma delas (u −18,7 a −18,3, v −4,5 a −4,34) inteira sob o fim plano da rampa oeste (23 raios em z 2,69 e 2,70). Agora as seis são lajes do `patamar_O`, a rampa, a mureta e os montantes usam ZLP (definida antes da rampa, conferida por asserção onde era calculada), e o fim plano da rampa cobre a face de cima das lajes (`cobre_piso`). A rampa e a mureta descem 0,24 mm.
- **Capela** (`laje_capela`): cedia 0,051 m³ à laje do mezanino S (os fundos coincidiam em z 3,0: 102 raios).
- **Laboratório:** o forro do recanto (2,6 a 2,68) cede à sanca (`corte`) que desce de 2,6 a 2,95 (1 047 raios em z 2,6); o forro principal também é laje.
- **Corredor amarelo:** o forro (2,35 a 2,47) entrava 9 cm no B_Fe, que o via de dentro como um bloco atravessando a parede oeste; agora cede ao vazio do banheiro, às lâminas e à parede do vestíbulo (`corte`; os fundos coincidiam em z 2,35: 215 e 31 raios). Do centro do B_Fe a parede oeste é contínua.
- **Coberturas:** a do vestíbulo do foyer (3,35 a 3,43) subia 5 cm acima do piso das M_S10 e M_S15 e agora cede às células e às lajes de piso delas (de dentro aparece o rodapé que ela tapava); a da cantina (6,40 a 6,45) ficava logo abaixo do forro da M_S17 e cede à célula.

### Erros e becos nesta rodada

- **cel18:** sobrou z 3,37 com 15 277 raios (piso × cor de parede). Não era laje: eram as três paredes acima. Fiz o detector em vez de caçar uma a uma.
- **cel18/19:** a viga baixada abriu a ponta da banda da escada (acima). Só apareceu porque a comparação dos raios mudou de distância, e não só de cor; a classificação (`classifica2.py`) separa os dois.
- **cel20:** a tira recuada 1 mm criou 1 raio de empate em u = 14,22 (esfera 45): nas placas de `placas.csv` a foto fica 2 mm à frente de uma moldura preta de 3 cm, e a tampa, 3 mm atrás da foto, caía 1 mm dentro da moldura. As placas saem do passe do verso: o verso delas é a moldura sólida (tampas: 36 → 28). `verso_fotos.py` segue com 0.

### Conferência do cel23 (instalado; geometria igual à do cel22)

- **`empates.py`:** **542 418 raios** (eram 975 503). Horizontais 450 676 (eram 881 879): na faixa de lajes e forros (z 2,3 a 3,4) **122** (eram 431 325: 121 em z 2,75, muro do fim do corredor, e 1 em z 3,37, que já existia); z ≈ 0 inalterado (444 983, etapa 3); outros z 5 571 (telhado e faixa norte, etapa 3). Verticais 91 743 (eram 93 624): saíram as faces laterais de lajes que se cruzavam (v 41,8 no laboratório, 764; v −0,45, v 6,35, v 3,9; v −22,1 de 282 para 14). Dos 22 centros de cômodo, 9 raios (5 centros, de 1 a 4 cada).
- **`compara_visivel.py` e `classifica2.py`, cel17 × cel23 (0,5°):** 402 314 raios de empate resolvidos; 107 902 de cor nova na mesma face (todos no forro do corredor oeste, DECK, e da alcova, esferas 22, 26, 28, 30 a 33, 36 a 38, e 57 na faixa da laje N_1 que ficou a descoberto ao lado do piso, esfera 41); 47 968 de geometria: 43 496 nas 7 salas (forro a 3,10 em vez da laje a 3,00), 1 706 no B_Fe, 936 e 147 na M_S17 (cobertura), 309 e 13 nas M_S10 e M_S15, 883 e 102 nas esferas 43 e 41 (ponta da banda e topos de parede), 120 na esfera 48 (topo de laje 2 mm mais alto fora do piso), e de 1 a 125 raios nas esferas 1, 2, 4, 5, 10, 16, 17, 22, 26, 28, 37, 40, 46, 47, 49 e 53 (patamar oeste 0,24 mm, arco vermelho sobre a rampa que segue a altura dela, topos de laje 2 mm). cel20 × cel22: 0 pontos de vista com diferença (só as tampas das placas, que ficam dentro da moldura).
- **`equivalencia.py` cel17 × cel23:** só a malha das peças mudou (e a das folhas do portão, que divide o buffer de vértices, só nos índices); fotos, pisos texturizados e malhas transparentes iguais.
- **Auditoria** (mediana, cel17 → cel23): 26 1,48 → 0,86; 28 1,60 → 1,03; 32 1,03 → 0,76; 38 2,14 → 0,69; 22 0,84 → 0,67; 11 0,99 → 0,91; 41 0,84 → 0,74; 43 igual (p90 2,41 → 2,07); 31, 49 e 51 iguais. **Furos:** nenhum novo nas 11 esferas tocadas; os grupos da 26, 28 e 32 encolheram poucos pixels.
- **Sobreposição de arestas** (26, 32, 43 iguais; 11 melhor, acima).
- **Corte em planta a z 3,05** (ala E, pátio, patamar): a laje para na face das salas E (u 14,43); a viga do patamar sai do corte; nada solto.
- `intrusao.py`: 0 paredes, **0 lajes** (eram 11). `verso_fotos.py`: 0. Caminhada: 0 falhas, 60 esferas numa região. `testa_geo`, `testa_medidas`, `testa_dados`, `testa_modelo` (código anulado 0, grupos soltos 0, lajes em balanço candidatas 1, a mesma de antes), pyflakes: limpos.
- **Chrome (modo Modelo):** do corredor oeste (esfera 26) olhando o forro: chapa uniforme entre as vigas, sem listras; da E_12 olhando a parede do corredor: forro direto até a parede, com a viga transversal à esquerda, como na foto da 11; da esfera 43: topo da escada fechado, piso do patamar até o primeiro degrau; alcova com o forro na cor medida; M_S17 com o forro limpo; pátio (lado leste) sem mudança visível na borda da laje.

### Fica para a etapa 3

Pisos do térreo em z ≈ 0 (444 983 raios): a foto aérea a z 0,003 sob os pisos internos (314 061, corredor oeste, a 1 mm), as faixas azuis empilhadas na passagem oeste (66 232, 33 671, 4 519, 354), cerâmica sobre granilite na entrada (6 809), tira × asfalto (1 978) e outros menores; telhado (z 7,28, 3 813) e faixa norte (z 3,55, 1 142); muro do fim do corredor (z 2,75 e 2,05); verticais (v 48,45, 45 567; u −14,85, 10 302; u −14,7, 3 557; v 39,5, 2 942; v −41,72; v 8,51). A cor da chapa sobre a passagem (só a esfera 22 vê) fica sem leitura de segunda fonte.

## 09/12/2026 — Modelo celular, etapa 3 (parte 1): o chão como mosaico (cel24 a cel33)

**Pedido.** "Continue rigorosamente com a terceira etapa, de maneira extremamente documental como sempre." A etapa 3 (regra 9 do ESTADO) são os outros grupos de empate. Esta parte resolve o maior deles, os pisos do térreo em z ≈ 0 (444 983 raios no cel23, 82% do total), e os casos que apareceram por causa dele. Os outros grupos (telhado em z 7,28, faixa norte em 3,55, muro, peitoris e os planos verticais) ficam para a parte 2, que começa do cel33.

### Diagnóstico de partida (cel23)

`pilha_h.py` (scratch: inventário das faces horizontais numa faixa de z, agrupadas pela linha de origem, com os pares que se sobrepõem em planta) mostrou o térreo como uma pilha de camadas finas, cada uma 1 a 4 mm acima da outra para "ganhar" da de baixo: asfalto e chão a 0,0006, foto aérea a 0,003, faixas azuis de 0,001 a 0,003 e de 0,001 a 0,004, granilite a 0,005, cerâmica a 0,006, piso do bloco norte a 0,01, juntas do piso bege a 0,004 sobre o bege a 0, soleiras de 0 a 0,003. Onde duas camadas ficavam na mesma cota, ou a 1 mm, o desenho dependia da ordem dos triângulos e da precisão de profundidade.

**Precisão de profundidade do visualizador** (para saber o que "1 mm acima" garante): câmera `PerspectiveCamera(75, 1, 0,05, 400)`, profundidade de 24 bits. A resolução em z cresce com o quadrado da distância, ≈ d² × 1,2·10⁻⁶ m: 0,5 mm a 20 m, 2 mm a 40 m, 12 mm a 100 m. Uma camada 1 mm acima da outra tremula a partir de uns 30 m, que é a distância das vistas do pátio. Empilhar não resolve: o certo é não haver duas faces no mesmo lugar.

### A regra nova: o chão é um mosaico

Em `modelo_patio.py`, logo depois de `desenha_lajes` (definição):
- `solo(nome, geom, z, acab, prio=0)` registra um revestimento horizontal: retângulo `(u0, u1, v0, v1)` ou polígono, z, acabamento (cor, ou o tipo de piso texturizado: `aereo`, `granilite`, `ceramica`, `asfalto`…) e prioridade. `solo_cx` converte uma caixa fina de pintura (no máximo 1 cm, com asserção) num revestimento no z de cima. Passam por `solo` todo `chao()`, toda `tira()` abaixo de `SOLO_DZ` = 0,011 m, todo `pisoq()` abaixo de `SOLO_DZ` (a foto aérea com prioridade −1) e as caixas finas de pintura, soleira e tapete do térreo.
- `desenha_solo()` (uma vez, antes de `desenha_lajes()`; registrar depois é erro, asserção) **reparte o chão em planta** com o shapely: ordena os revestimentos por z (maior primeiro), depois prioridade, depois o registrado por último. Cada um perde a área dos anteriores a menos de `SOLO_DZ` dele e a do vazio das células cujo piso está no nível dele. O resultado é triangulado (`constrained_delaunay_triangles`), voltado para cima, e desenhado: com cor por `tri()`, e com textura nos pisos texturizados (mesma fórmula de UV dos `pisoq`).
- **Um z por nível.** Os revestimentos encadeados a menos de `SOLO_DZ` formam um nível, e o nível inteiro é desenhado num z só: **0 no térreo** (o datum do modelo, a cota das paredes e objetos), o menor z do grupo nos outros. O z registrado só decide a ordem. No cel33 são 8 níveis: −0,001..0,010 → 0; 0,300..0,303 → 0,300; 0,353; 0,380; 2,845; 3,373..3,379 → 3,373; 6,000; 6,840.
- **Asserção:** dois pedaços do mosaico no mesmo nível não dividem área (STRtree; tolerância 10⁻⁶ m²).
- **Relatório:** o build imprime quantos revestimentos e níveis, e o que cada um cedeu a quem. No cel33: 265 registrados, 263 com área, 92 cederam área. Exemplos: a foto aérea cedeu 893,9 m² ao ginásio, 187,5 à cerâmica, 168,7 ao chão, 147,9 ao granilite, 269,1 à faixa azul oeste; o asfalto (0,0006) cedeu 8 250 m² à foto aérea (era a foto aérea sobre o asfalto, nos mesmos lugares).
- O `desenha_lajes` continua omitindo a face de cima das lajes sob os pisos texturizados; os `pisoq` que viraram revestimento entram nessa conta por `SOLO_PQ`.

**Dependência nova:** shapely 2.1.1 (GEOS 3.13.1), instalado no ambiente `$O/gv` pela roda aarch64 do PyPI (ferramenta pronta, sem compilar). Só o gerador e `confere_solo.py` a usam.

### Decisões pelas fotos (só onde dois revestimentos ficavam na mesma cota)

A regra geral mantém a ordem que já se via de perto (o mais alto ganha). As medianas de cor do piso nas fotos são ruidosas (nadir, carros, sombra), então só os empates de mesma cota foram decididos por foto:
- **Passagem oeste, faixa azul × foto aérea (ambas a 0,003).** A sobreposição da esfera 5 mostra o piso azul da faixa vermelha até a parede oeste. A foto aérea ficou com prioridade −1 (perde sempre). São os 210 m² em u −25 a −21 que, vistos de cima, passam do cinza da foto aérea ao azul.
- **Entrada, cerâmica × granilite (ambas a 0).** No recorte limpo da esfera 7, o granilite começa na boca do corredor (el −52°, az ≈ 5°, cerca de 1,4 m da câmera, u ≈ 5,5) e a cerâmica fica no saguão. O granilite de u 0,6 a 5,7, v −40,9 a −38,8 tem prioridade 1 (1,03 m² mudam de cor vistos de cima).
- **Faixa vermelha da rampa oeste:** fica toda sob a faixa azul de 0,003, como já se via; as esferas 17 e 49 mostram azul ali (comentário no código).

### Erros meus nesta rodada, na ordem em que apareceram

1. **cel24, ordem errada.** Ordenei primeiro pela prioridade e depois por z: a foto aérea (prioridade −1) perdia até para o asfalto a 0,0006, que ela devia cobrir. Corrigido: z primeiro, prioridade depois (está no comentário do código).
2. **cel25, degraus sem face.** Na primeira versão cada pedaço ficava no z dele. Entre vizinhos de alturas diferentes abria-se um degrau de 1 a 4 mm sem face, e os raios rasantes passavam por baixo da borda do mais alto e não achavam chão. Achado por `furo_dif.py` (scratch: raios que acertam em A e não em B): **2 829 raios perdidos na esfera 13**, todos em u e v inteiros, nas juntas de 12 mm do piso bege (a 0,004 sobre o bege a 0). A el −6°, um degrau de 4 mm deixa passar 38 mm por baixo, mais que a junta. Correção: um z por nível (acima). No cel26, dos 2 829 sobraram 43.
3. **cel26 a cel30, os 43 restantes eram vãos antigos.** Nenhum era do mosaico: eram lugares **sem chão nenhum** já no cel23, onde o raio rasante batia antes na face lateral de 2 a 4 mm de uma caixa fina (que saiu com a conversão). Um a um, por raios verticais e horizontais (`raio_pts.py`):
   - **Sob a chapa azul pendurada a oeste** (`parede_azul_O`, borda de baixo a 1,1 m, em UB_ = −15,45): entre a chapa e a parede do prédio (u −15,0) havia 0,45 m sem chão, de v −45,1 a −9. A faixa azul agora vai até a parede; de −9 em diante o trecho já tinha o azul da rampa. Na esfera 5 o piso azul segue sob a chapa até a base da parede. (Na primeira tentativa a extensão foi até v 14 e cobriu 2,1 m² do azul da rampa, de tom quase igual; a planta vista de cima mostrou e eu restringi.)
   - **Sob a parede baixa das janelas da frente** (u −15,6 a 0,6, face em v −39,825): a faixa azul da frente parava em −39,85, e a fresta de 2,5 cm não tinha chão. Agora entra 5 cm sob a parede.
   - **Rampa do corredor amarelo ao foyer.** Ia de 0,004 a ZF+0,004, a cota registrada dos pisos vizinhos. Com o térreo desenhado em 0 e o foyer em ZF+0,003, ficavam degraus de 4 mm no pé e 1 mm no topo (4 raios da esfera 21). Agora vai de 0 a ZF+0,003 (`ZRP`), e as faixas antiderrapantes ficam 4 mm acima dela, como antes. O piso do vestíbulo, o tapete e o piso de madeira ao lado do palco foram para ZF+0,003, e a soleira do vão da parede oeste do foyer subiu de ZF para ZF+0,003 (era um sulco de 3 mm na porta).
   - **Atrás das grades do vestíbulo** (0,45 m de cada lado, até as caixas que fecham o que não foi visto): não havia chão. Os raios da 21 rentes à borda da rampa caíam ali quando a rampa baixou 3 mm (5 raios). Raio vertical em u 8,34 não achava nada já no cel23. Chão suposto, continuando a rampa e o vestíbulo, onde a base das grades já se apoiava.
   - **Banheiros sem laje de piso.** As salas têm laje de piso (topo em zf) e piso a zf+0,012. Os banheiros só tinham o piso a z0+0,01 e, por baixo, o chão do corredor. Com o chão cortado pelo vazio da célula, o raio que entrava pela borda da porta seguia (3 raios da esfera 16 e 1 da 14, B_Fe). Agora o banheiro tem laje de piso como as salas (`laje_piso_<id>`, prioridade 3).
   - **Marquise sul:** o asfalto parava em VAL = −36,6 e a parede do bloco sul tem a face em −36,55. Faixa de 5 cm sem chão sob a marquise (1 raio da esfera 0). Agora entra 1 cm sob a parede.
4. **cel31, objetos que flutuavam.** Objetos apoiados na cota registrada de um revestimento ficaram acima do chão desenhado. Achados pelo detector de objetos flutuando (item 2 do `confere_solo.py`):
   - tatames da sala de lutas (0,006 → 0);
   - barra de baixo da grade baixa (centro de 0,02 → 0,014);
   - travessa de baixo do portão (0,03 → 0,025);
   - cabo do bloco norte (0,03 → 0,019);
   - duas caixas-guia (0,0006 → base enterrada a −0,01);
   - as duas faixas da frente da plateia, que eram quads soltos 3 mm acima do piso a 0,30 e viraram revestimentos do nível 0,30.
   
   As guias do estacionamento também passaram a ter a base enterrada (estavam a 0,0006 e abriam fresta de 0,6 mm na ponta, em u ±90).
5. **cel32, um empate antigo achado pela planta de cima.** `planta_chao.py` (raio vertical a cada 5 cm, cel23 × cel32 lado a lado e diferença) e o detector de faces coplanares acharam, a 6,2 m, as três paredes de fechamento entre o forro do auditório e o telhado com o topo no plano do telhado (5,0 m², visível de cima no visualizador; as esferas não o veem, por isso o `empates.py` não o pegava). O telhado era `chao()` de espessura zero. Agora é laje de 1 cm (6,19 a 6,20, `telhado_auditorio`), e as paredes param em 6,19.
6. **Um falso alarme meu.** Na primeira planta de cima, 416 m² "mudaram de cor". A maior parte era a sonda: começando a 0,2 m, dentro de paredes e da arquibancada, ela batia primeiro na face de baixo do objeto, que agora fica no mesmo plano do chão a 0. Essas faces não se veem de lugar nenhum. A planta passou a marcar à parte o raio que começa dentro de um sólido (primeira face voltada para baixo).

### Ferramentas

- **`confere_solo.py`** (novo, no repositório). Roda o gerador instrumentado e, por nível do mosaico, lista três coisas: (1) degraus sem face na borda da área coberta; (2) objetos com a base acima do chão desenhado; (3) faces de fora do mosaico no plano dele e sobre ele, com um raio vertical que diz se estão cobertas (base de sólido) ou à vista. Sai com código 1 se alguma estiver à vista.
- **`planta_chao.py`** (novo, no repositório). Planta do chão vista de cima, dois GLB lado a lado e a diferença, com a lista das transições de cor por área.
- **`classifica_cor.py`** (novo, no repositório; era `cor_classe.py` no scratch). Separa as mudanças de cor entre dois GLB, raio a raio:
  - E: empate em A resolvido;
  - E?: empate em A, terceira cor em B;
  - P: de cima, a planta é a mesma; a diferença oblíqua vem da altura;
  - T: de cima, era empate;
  - L: em A batia na face lateral de uma caixa fina;
  - W: em B bate na base de uma parede, agora à vista;
  - D: o ponto atingido mudou de lugar;
  - R: mudou de fato, a justificar.
- **`cena_glb.py`** (novo, no repositório): o carregamento do GLB para raios (`cena`, `monta`) saiu de `empates.py` para um módulo. As duas ferramentas novas liam esse trecho com `exec` de um pedaço do arquivo, frágil e invisível ao pyflakes. `empates.py` passou a importá-lo; a saída dele no cel33 ficou idêntica byte a byte à de antes da mudança. A de `classifica_cor.py` também foi conferida contra a versão do scratch (abaixo).
- No scratch, não versionados: `pilha_h.py`, `pilha_v.py` (todas as faces sob um ponto), `sob.py` (faces quase coplanares num ponto, com o sentido da normal), `furo_dif.py`, `cor_furo.py`, `raio_pts.py`.

### Peças novas na lista (`modelo_patio_pecas.csv`)

O cel34 regrava a lista com 5 peças a mais (389 → 394); o GLB é idêntico ao do cel33, byte a byte.

| Peça | O que é | Status |
|---|---|---|
| `granilite_boca_entrada` | granilite acima da cerâmica na boca do corredor da entrada (esfera 7) | medida |
| `chao_sob_chapa_O` | faixa azul até a parede sob a chapa pendurada (esfera 5; extensão em v inferida) | inferida |
| `laje_piso_banheiros` | laje de piso dos banheiros, como a das salas (espessura não medida) | inferida |
| `telhado_auditorio` | telhado do auditório como laje de 1 cm (espessura suposta) | suposta |
| `piso_atras_grades_vestibulo` | piso atrás das grades do vestíbulo (nenhuma foto mostra) | suposta |

### Conferência do cel33 (instalado no visualizador)

- **`empates.py`:** **97 457 raios** (eram 542 418 no cel23).
  - **z ≈ 0: 0** (eram 444 983, mais 9 911 em z 0,01).
  - Horizontais restantes, 5 693: z 7,28 3 813; 3,55 1 142; 0,95 434; 2,75 121; 1,05 55; 0,9 53; 2,05 52; 7,6 8; 0,76 8; 1,0 6; 3,37 1. Todos já existiam; são da parte 2.
  - Verticais: 91 764. Nenhum plano novo (comparação plano a plano com o cel22/23). Sete planos que já existiam subiram de 1 a 13 raios, 22 no total, porque o chão baixou 1 a 10 mm e a base das paredes ficou mais à vista: u −14,85 +13; u −9,25, u −5,9 e u 0,68 +2 cada; u −14,7, u 0,52 e v 50,3 +1 cada.
  - Conta fechada: 542 418 − 444 983 + 22 = 97 457.
- **`cor_furo.py` (scratch), cel23 × cel33, por raio, 82 pontos de vista:**
  - **Perdidos: 3.** Dois na borda do mundo (u 90 e v −110, onde o chão termina): o raio rasante raspava a borda, que baixou 0,6 mm. Um na esfera 32: um raio que raspava o topo do cabo do bloco norte, que baixou 1,1 cm.
  - **Mudança de cor: 11 150 raios**, classificados por `classifica_cor.py`:
    - E 3 570 e T 286: empates resolvidos;
    - E? 190 e L 9: o raio batia na face lateral, de 2 a 4 mm, das caixas finas azuis, que saiu;
    - P 5 816: paralaxe. As juntas do piso bege, as tiras do estacionamento e as linhas de vaga estavam 1 a 4 mm acima e agora estão no plano. De cima a planta é a mesma, e o deslocamento é para os dois lados (por exemplo, 707 raios bege → junta e 677 junta → bege na esfera 13);
    - W 956: base de parede à vista;
    - D 286: o ponto atingido mudou de lugar (as alcovas da rampa, as bordas em v −45,1 e a faixa vermelha em v −38,6);
    - **R 37**, todos onde mexi de propósito: a faixa da plateia (3 mm), o piso de madeira ao lado do palco (1 mm) e as bordas da rampa.
- **`planta_chao.py`, cel23 × cel33, u −25 a 30, v −50 a 55, células de 5 cm:**
  - Nenhum furo novo; 5 962 células de vão antigo tapadas.
  - Fora da comparação, 104 852 células em que o raio começa dentro de um sólido.
  - Transições de cor vistas de cima, todas explicadas:
    - azul a oeste, 210 m² (esfera 5);
    - vão sob a chapa, 13,7 m²;
    - azul da rampa × faixa azul, 2,1 m², antes da correção; zerou no cel33;
    - granilite da entrada, 1,03 m² (esfera 7);
    - alcovas, 0,78 m²;
    - marquise sul, 0,41 m²;
    - pé de rampa em v −38,58, 0,12 m²: antes ficava sob a faixa azul e agora aparece desde o chão;
    - bordas de 5 cm, por amostragem.
- **`confere_solo.py`:**
  - (1) Três grupos, todos explicados: as tiras da tampa das fotos, 1 mm para dentro de propósito (`verso_fotos.py` dá 0), e o tapete de 8 mm do vestíbulo, caixa fechada apoiada no piso.
  - (2) Oito grupos, nenhum flutuando de fato: a ponta da diagonal da trave fica dentro da barra de trás; as tiras da tampa; cilindros inclinados com metade da base abaixo do chão; a barra de 2 mm da grade se apoia nos montantes; o cabo pentagonal apoia num vértice ou numa aresta, conforme a orientação.
  - (3) Três grupos, todos **cobertos**: a base da escora da pele leste, a da caixa azul da porta e a de um degrau da arquibancada, voltadas para cima pela ordem dos vértices.
- `intrusao.py`: 0 paredes, 0 lajes. `verso_fotos.py`: 0 (90 superfícies, 4 078 pontos de vista). Caminhada: 0 falhas. Testes:
  - `testa_geo`, `testa_medidas` e `testa_dados`: sem falhas;
  - `testa_modelo`: código anulado 0, grupos soltos 0, 1 laje em balanço candidata, a mesma de antes;
  - pyflakes nos arquivos tocados: limpo.
- **Auditoria, e um defeito do renderizador dela.** A auditoria do cel33 nas 60 esferas, com o renderizador como estava, dá mediana das medianas de 0,688°. Comparada com o cel23 nas 14 esferas que têm as duas versões, parecia melhorar a 22 (0,665 → 0,59), a 26 (0,86 → 0,688), a 28 (1,03 → 0,86) e a 32 (0,76 → 0,69), e piorar a 17 (1,083 → 1,106). Duas coisas não batiam: o render do cel33 mostrava pontos claros no piso, e as melhoras eram em esferas onde o chão não mudou de cor.
  - O renderizador da auditoria é um z-buffer por pontos: cada triângulo vira cerca de 3 amostras por px². Cerca de 2% dos pixels do chão ficavam sem amostra e mostravam o fundo, e o Canny via ruído ali.
  - No cel23 o chão da passagem oeste tinha 2 ou 3 camadas empilhadas, e cada camada tapava os buracos da outra (esfera 17: 0,22% de buracos de el 0 a −50°). Com uma camada só, 1,37%, o nível normal (a esfera 13, que sempre teve uma camada, dá 1,9%).
  - Aumentar a subdivisão (16 níveis) e o teto de amostras (40 000) não mudou nada. Triplicar a densidade (9 por px²) zerou os buracos (0,01%). **Com a densidade 3×, cel23 e cel33 ficam iguais na 5, 22, 26, 32, 38 e 49**; a 28 e a 31 melhoram só no p90 (3,32 → 3,20; 4,62 → 4,57). As "melhoras" da primeira leitura eram ruído de amostragem.
  - Mudança real: **esfera 7, 0,762 → 0,59 (p90 7,42 → 4,47)**, o granilite na boca do corredor.
  - Piora real e pequena: **esfera 17, 1,158 → 1,181 (p90 5,04 → 5,09)**; setores de az −90° a −60° e de 0° a 30°, 120° a 180°, de 0,02 a 0,05° cada. É a faixa AZP (azul-claro, 0,004) junto à parede oeste da passagem, de u −19,45 a −19,15, que no cel23 empatava a 1 mm com a faixa azul (0,003) e agora aparece limpa, com a borda entre os dois tons. Na foto da 17 essa faixa é cinza-escura neutra, (0,12; 0,11; 0,10) a 3,2 m (619 raios), e a faixa azul ao lado é (0,04; 0,11; 0,15). A borda existe na foto, mas a cor AZP, que já estava no código antes desta etapa, não é a da foto. Só a 17 vê a faixa, e uma fonte só não muda cor (regra da etapa 2): fica como questão aberta no ESTADO.
  - `auditoria.py` passou a usar 9 amostras por px² (teto 12 000; comentário no código). As notas antigas não se comparam com as novas. Uma auditoria completa do cel33 com a densidade nova serve de referência para a parte 2.
- **Furos** (`furos.py`, o renderizador como estava), cel23 × cel33, nas esferas 5, 7, 13, 14, 16, 17, 21 e 22: nenhum furo novo. Na 5 sumiu o de el −21°, az 52° (1 125 px), o vão sob a chapa; na 14, o de az −2,4°, el −28° encolheu de 837 para 808 px. Os outros não mudaram.
- **Sobreposição verde** (recortes de `aud5`, `aud13` e `aud17`): na 5 a borda da faixa vermelha e a base da chapa azul seguem a foto. Na 13 os arcos verdes perto do nadir são as juntas do modelo, iguais nas duas versões.
- **Chrome (modo Modelo):**
  - passagem oeste: piso azul contínuo da faixa vermelha à base da chapa, sem listras;
  - corredor amarelo e vestíbulo (da esfera 21): rampa com as faixas, alcovas com piso atrás das grades;
  - telhados vistos de cima, sobre o auditório;
  - piso bege da esfera 13, em vista rasante: juntas no plano, sem frestas.
  - entrada (esfera 7): granilite na boca do corredor, com a faixa tátil e o tapete apoiados;
  - da esfera 16, olhando o B_Fe: chão contínuo junto ao banheiro.

## 09/12/2026 — Modelo celular, etapa 3 (parte 2): paredes compartilhadas, quinas, telhado e o resto da casca (cel34 a cel39)

**Pedido.** O mesmo da parte 1: "Continue rigorosamente com a terceira etapa, de maneira extremamente documental como sempre". Esta parte cuida dos grupos de empate que sobraram depois do chão: telhado, faixa norte, muro do fim do corredor, peitoris e os planos verticais. A sessão foi interrompida uma vez porque o disco encheu; depois de "Tente novamente", conferi o disco (16 GB livres, 91% usados) e continuei do cel39.

### Ponto de partida (cel33)

`empates.py` deu **97 457 raios em 124 planos**: 5 693 em planos horizontais e 91 764 em verticais. Os grandes eram:
- v 48,45 (45 567);
- u −14,85 (10 315);
- v −41,72 (6 719);
- z 7,28 (3 813);
- u −14,7 (3 712);
- v 39,5 (2 942);
- v 8,51 (2 782);
- u −9,25 (2 571);
- v −0,45 (2 162);
- u 8,2 (2 008);
- z 3,55 (1 142).

Os quatro maiores não eram defeitos de uma peça. Eram a mesma parede física desenhada duas vezes, uma por cada entidade dos dois lados, e por isso pediram regra nova, não remendo.

### Regras novas no gerador (`modelo_patio.py`)

1. **Parede compartilhada: `parede_x(u0, u1, v0, v1, z0, z1, cor, dono, eixo, lado)` e `desenha_px()`.**
   - Onde, por exemplo, o ginásio e o pátio desenhavam cada um a sua caixa de parede em v 48,45, as duas caixas se sobrepunham e as faces do mesmo lado ficavam no mesmo plano, com cores diferentes.
   - A parede passa a ser registrada uma vez por entidade e desenhada uma vez só, depois de todas registradas. Registrar depois de `desenha_px()` é erro (asserção).
   - Duas paredes de **donos diferentes, no mesmo eixo e com lados opostos** dividem o trecho comum ao meio da espessura comum. `lado` = +1 quer dizer que o espaço do dono fica do lado de coordenada maior. Cada uma fica com a metade do seu lado, e a face de cada lado é a do dono.
   - Nos outros casos, a registrada depois cede o trecho comum à anterior.
   - Asserção: dois pedaços não dividem volume.
   - `caixa_px(...)` é uma caixa adiada que perde o volume das paredes compartilhadas. Exemplo: as vigas do corredor, que iam até a face de fora (CSE + 0,15).
   - Os nomes são `PCX`, `PCX_OK`, `PCX_FEITA`, `PCX_REL` e `PCX_DEP`, e não `PX`. O nome `PX` já era a escala de pixel, e a colisão deu `TypeError` no primeiro build.
   - Relatório no build: **65 paredes registradas, 100 pedaços, 28 cederam volume**. Cada cessão aparece com o volume. Exemplo: a parede do laboratório em v 39,35 a 39,50 cede 0,066 m³ ao `corredor_lab` e divide 0,998 m³ ao meio com o `corredor_N`.
   - Planos zerados por esta regra, com os raios do cel33:
     - v 48,45 (45 567), ginásio × pátio;
     - u −14,85 (10 315) e u −14,70 (3 712), cantina × pátio;
     - v −41,72 (6 719), biblioteca × fachada. Os blocos da faixa norte, em z 3,55, passaram a `parede_x(…, 'fachada', 'v', −1)`, e z 3,55 (1 142) também zerou;
     - v 39,5 (2 942), corredor × laboratório.
   - Soma: 69 255 raios.
2. **Quinas de lâminas em L (`desenha_laminas`).**
   - Duas lâminas principais em L dividiam o quadrado da quina, com a ponta de uma no plano da face da outra. Os casos eram a rampa × corredor em u −7,15 / v −4,42 e a escada_E2 × corredor em u 15,55.
   - Raios no cel33: 478 + 335 + 84 = 897.
   - Regra: uma lâmina cede a quina (a seção s × z) à outra. Cede a registrada depois, salvo se o dicionário `QUINA_DONO` disser outra coisa (dono da quina decidido pela foto).
   - O dicionário de quinas `CQ` é calculado antes do desenho.
   - Duas lâminas paralelas sobrepostas são erro (asserção).
   - O build imprime cada quina cedida. No cel39 são 4: a escada_E2 cede ao corredor em z 3,37 a 4,42 e 4,42 a 7,15; o corredor cede à rampa nos mesmos dois trechos.
   - **Decisão pela foto (rampa × corredor):** a regra geral daria a quina ao corredor, que tem rodapé escuro. Na esfera 48, a 1,7 m, a quina em v −4,42 (u −7,33 a −7,15) é clara como a face da rampa: (0,84; 0,75; 0,67) abaixo de 4,4 m e (0,85; 0,78; 0,71) acima. Por isso `QUINA_DONO = {('rampa', 'corredor'): 'rampa'}`.
   - Na escada_E2 a quina em u 15,55 tem a cor da face do corredor: (0,77; 0,76; 0,72) na quina e (0,78; 0,75; 0,73) ao lado, na esfera 46. Ali vale a regra geral.
3. **`caixa_menos(u0, u1, v0, v1, z0, z1, cor, *caixas)` e `caixa_sem_laminas(...)`.**
   - São caixas menos outras caixas: as dadas, ou todas as lâminas registradas.
   - `caixa_sem_laminas` serve às paredes que atravessavam a lâmina do corredor: em u 15,48 / v −4,35 a −4,17 e na parede de VC − 0,18 a VC. Também serve aos pilares do pórtico.
   - `caixa_menos` serve ao forro e às paredes da sala superior do ginásio, que entravam na parede leste do corredor (`PAR_CU1` = CU1 a CU1 + 0,15, v 18,75 a 46,48) com as pontas no plano u = RW (194 raios).
4. **Telhado em L (`faixa_tel`, parâmetro `canto`).**
   - `tel_S` e `tel_E` cobriam o mesmo quadrado do canto no mesmo plano: z 7,28, 3 813 raios.
   - Agora `tel_S` corta o canto em meia-esquadria (`canto='mitra'`) e `tel_E` cede o quadrado (`canto='cede'`).
   - A divisão em painéis continua a de antes, `n = int(L/0,25)`, e só os painéis que passam do novo comprimento são cortados. Assim a fase das listras não muda (ver erro 3).
5. **`caixa_vazada(..., face, None)`** tira a face inteira. As tiras brancas do telhado a 7,6 m eram caixas apoiadas na chapa de espessura zero, com a face de baixo no plano dela, e a esfera 40 as via de baixo. Ficaram sem a face de baixo (`'bot'`).
6. **Muro do foyer: de `seg_muro` para caixa + corte.**
   - `seg_muro` desenha só duas faces, sem topo nem pontas, e deixava vazia a quina de FW − 0,15 a FW. A cobertura do vestíbulo e as grades entravam nele com as pontas no plano das faces (330 raios).
   - Agora são duas caixas, de FW − 0,15 a VU0 e de VU1 a FE + 0,15, em v FN − 0,15 a FN.
   - Cada uma tem um `corte` (`muro_foyer_N_O` e `muro_foyer_N_L`), e as lajes cedem a ele: a `cobertura_vestibulo` cede 0,007 m³ a cada um.
   - As grades e o fechamento grafite junto ao vestíbulo vão até VV1 − 0,15, a face de trás do muro, e não até VV1. Asserção: VV1 = FN.
7. **Fotos a 5 mm ou mais das paredes.** A foto do fundo NO (`fundo_NO`) e a do armário leste (`armario_E`) estavam no plano da parede e foram para 5 mm à frente. Abaixo disso, o empate a ±2 mm ainda pega.
8. **Cortes novos de laje** (uma peça que atravessa a laje faz a laje ceder):
   - `viga_<nome>` da viga do vidro norte. A `laje_mez_W` cede 0,268 m³ à viga oeste e a `laje_mez_N_1`, 0,015 m³;
   - `portico_L_sul`, entre v VAL e VAL + 0,2. A `laje_L_sul` cede 0,122 m³ a ele e 0,204 m³ ao `parapeito_L_sul`.

### Correções pontuais (plano: raios no cel33 → cel39)

Cada uma está comentada no código com "etapa 3, parte 2".
- **v 8,51 (2 782 → 0), muro do foyer:** regra 6. No cel35 sobravam 278 raios: eram as grades, que ainda iam até VV1.
- **Porta escura do laboratório (636 dos raios de u −9,25):** a porta em CNW ficava no plano da parede. Agora é `caixa(CNW, CNW+0,02, 36,1, 36,95, 0, 2,1, …)`, à frente da face.
- **v −0,45 (2 162 → 87) e u 8,2 (2 008 → 0), capela e corredor amarelo:**
  - as paredes da capela entravam na lâmina do corredor;
  - a laje do corredor amarelo entrava nas paredes da capela.
  - Os dois casos passaram a cortes (`parede_capela`). Sobram 87 raios em v −0,45: são as folhas de porta abertas (etapa 4).
- **u 0,42 (999 → 0), caixa vermelha do mezanino:** a caixa ficava dentro da parede (u 0,42 a 0,57), com a face no plano da face dela. A esfera 41 a vê do lado u < 0,42, então a caixa foi para u 0,37 a 0,42.
- **v 18,7 (875 → 0), cobogós do ginásio:**
  - as telas iam por cima dos requadros, no plano da face (126 raios). Agora ficam entre os requadros, com `q` escalado por (a1 − a0 − 0,04)/(a1 − a0) e começo deslocado 2 cm;
  - a parede sul da gaiola (GAI_S − 0,15 a GAI_S) ficava dentro da parede norte do ginásio (GN − 0,2 a GN). Saiu (241 raios);
  - o forro da gaiola vai até GN − 0,01. Asserção: GAI_S = GN;
  - a parede leste da gaiola vai até GN − 0,2.
- **v −40,95 (819), v −40,5 (58), u 0,52, 0,53 e 0,68 (236, 140, 313; entrada):**
  - a parede dupla em u 0,6 passou a duas `parede_x`. Uma é do `recuo_espera` (lado +1, v −40,9 a −38,8); a outra é do `hall_entrada` (lado −1, v −40,98 a −39,7), com o rodapé COL_B até 0,95 e a parede acima;
  - a parede da cantina em v −40,95 começa em 1,05 (abaixo é o pedestal);
  - a divisória em u 0,72 a 0,76 ia até VB e atravessava a parede de VB − 0,2 a VB (283 raios em v −24,9). Agora vai até VB − 0,2.
- **u −7,15 e v −4,42 (478 e 335), u 15,55 (84):** regra 2.
- **u −19,45 (391 → 0), quina da passagem oeste:** a parede branca ia até UJ, e a quina (UJ − 0,15 a UJ) era das duas paredes, com as pontas no plano u = UJ. A branca agora para em UJ − 0,15.
- **u −19,99 (283 → 0), tiras azuis da passagem oeste:** as tiras de 7 mm ficavam a 1 mm da faixa de 6 mm. Passaram a 11 mm (WO + 0,011).
- **v −29,6 (320 → 1), aleta da fachada:**
  - a aleta parava no plano do vidro norte (v = VG). Agora para 2 cm atrás (VG − 0,02);
  - as capas vermelhas ficavam no plano da faixa vermelha (v = VF2). Agora avançam 1 cm (de VF2 − 0,01), as duas.
  - O raio que sobra é de aresta: parapeito × verso do vidro, na esfera 44.
- **v −36,6 (37) e v −36,55 (13), pórtico e laje L:** o parapeito, o caixilho e as travessas começavam dentro do pilar; agora partem da face sul dele (VAL2 = VAL + 0,2). A `laje_L_sul` ia até VAL por dentro dos pilares e da mureta. Agora os pilares são `caixa_sem_laminas` com o corte `portico_L_sul`. O vidro do corredor L (`caixilho` de VAL a VG) também começa em VAL2, mas pelo `corte=(VAL2, VG)`: os montantes ficam na divisão medida de VAL a VG (no cel39, com a divisão de VAL2 a VG, os 5 montantes andaram cerca de 13 cm; achado no cel40 pelo `aprofunda.py`).
- **v 6,45 (142 → 0), porta vermelha do palco:** a face ficava no plano da parede. Agora a porta avança 2 cm (AUN − 0,02 a AUN + 0,02).
- **v −37,6 (104 → 0), janela de u 13,2:**
  - a janela (`jan_faixa` de −40,6 a −37,6) entrava na parede de retorno (v −37,75 a −37,6), com as pontas do caixilho, do peitoril e da soleira no plano v −37,6;
  - versão final (cel42): a janela termina na face da parede pelo `corte=(−40,6, −37,75)`, com os montantes na divisão medida de −40,6 a −37,6 e o marco na ponta cortada. A parede vai de 13,15 (face de fora da janela) a 13,75, inteira;
  - duas tentativas rejeitadas, ambas achadas pelo `aprofunda.py`: a parede começando em 13,28, com a janela inteira, abria uma fresta de 13,22 a 13,28 acima do peitoril (cel39: 204 raios, 25 até o céu); a parede em 13,2 deixava um entalhe de 5 cm no canto (cel41: 290 raios, quase todos com 5 a 7 cm a mais).
- **u 8,5 (63 → 0), forro da entrada:** o forro passava por cima da parede BU1 − 0,3..BU1 de v −27,7 a −25. Foi dividido em dois.
- **Janelas diagonais do foyer (esferas 21 e 16, v 11,4 a 12,6, z ≈ 2,4):** as molduras ficavam no plano da face (comentário no código: 720 raios). Agora ficam 1 cm à frente. O `empates.py` lista esses planos oblíquos pela coordenada u do ponto: u 10,48 a 10,5, 7,41 a 7,44, 9,79 a 9,81 e 8,18, 592 raios no cel33, zerados no cel39.
- **v −24,4 (57 → 0), faixa ondulada da fachada (FV = −24,4):** as pontas das faixas ficavam sobre os requadros azuis das bordas. Agora são recortadas a 4 cm das pontas (`a_ = max(…, FU0 + 0,04)`, `b_ = min(…, FU1 − 0,04)`).
- **Placas, 1 992 raios:** u −7,08 562; v −0,32 565; u 14,18 471; u 15,48 205; v −0,52 189. A foto da placa (cor de vértice 0,55; 0,5; 0,5) ficava no plano da frente da moldura azul. A moldura agora não tem a face da frente na área da foto (`caixa_vazada(…, 'v0', r_)`): ali a frente é a foto.
- **v −30 (232 → 0), foto do fundo NO:** a foto estava no plano da parede (regra 7). Foi para 5 mm à frente (VN + 0,005).
- **u −5,1 (866 → 0):** ponta da parede ginásio × pátio (v 48,25 a 48,45) no plano de outra face, e zerada pela regra 1.
- **u −9,25 (2 571 → 0):** 1 935 raios eram a ponta da parede corredor × laboratório (v 39,35 a 39,5, regra 1); 636 eram a porta escura (abaixo).
- **Paredes que atravessavam as lâminas do corredor** (`caixa_sem_laminas`): u 15,48 / v −4,35 a −4,17 e a parede de VC − 0,18 a VC.
- **Outros:**
  - z 0,95 (434), z 0,9 (53) e z 1,05 (45 dos 55): em `jan_faixa`, o peitoril (PED) ia até `zs` e a soleira de `zs − 0,03` a `zs` ficava dentro dele, com o topo no mesmo plano (pares 0,279 × 0,485, esferas 0, 1 e 3). O peitoril agora vai até `zs − 0,03`. Os outros 10 de z 1,05 (esfera 3) e os 6 de z 1,0 (esfera 7) eram a janela de u 5,62. O dado ia até z0, e a bancada ficava fixa em 0,95 a 1,0, dentro dele. Agora o dado vai até z0 − 0,05 e a bancada fica de z0 − 0,05 a z0;
  - z 2,75 (121) e z 2,05 (52): muro do fim do corredor, pelos cortes do pátio (`parede_x` do pátio em PU0);
  - v 49,38, 48,6 e 51,85: pátio;
  - a parede norte da ala leste, dividida em u 21,95 abaixo de 1,1 m (recuo escuro da pele);
  - a mureta da escada, que começa em 5,05;
  - o prisma da mísula, até BCOB − 0,01;
  - a veneziana, a partir de max(VH_U0, −11,45);
  - o muro bege, de SRC − 0,15 a SRC;
  - as janelas da portaria. Versão final (cel42): as duas janelas terminam na face de dentro da parede sul (`corte=(…, PS − 0,1)`), e a parede vai de PW0 − 0,05 a PW1 + 0,05, até a face de fora delas. Rejeitadas: a parede entre os peitoris (PW0 + 0,08 a PW1 − 0,08) abria frestas acima do peitoril (cel39: 433 + 371 raios nas esferas 1, 2, 3 e 6, até 2,4 m a mais); de PW0 a PW1, entalhes de 5 cm nos cantos (cel41: 108 + 26 raios).

### Erros meus nesta rodada, na ordem em que apareceram

1. **`FN` não definido** na linha dos fechamentos grafite, que vem antes de FN. Usei VV1 − 0,15, com a asserção VV1 = FN depois da linha que define FW, FE, FN e FD.
2. **`PX` já existia** (escala de pixel). `desenha_px` deu `TypeError`, e o prefixo virou `PCX`.
3. **`faixa_tel` com `n = int(Lp/0,25)` mudou a fase das listras.** `cor_furo.py` mostrou mais de 100 mil raios com mudança de cor em z 7,28, em todo o telhado sul. Voltei a `n = int(L/0,25)` e corto só os painéis que passam de Lp.
4. **"A lâmina registrada depois cede" deu a cor errada na quina da rampa.** Pela foto da esfera 48 a quina é clara como a rampa. Criei `QUINA_DONO` (regra 2).
5. **Encurtar as janelas** (`jan_faixa` até −37,75, as da portaria até PS − 0,1) mudava os montantes de lugar, porque a divisão em n painéis é do comprimento. No cel39 desfiz e fiz a parede ceder, o que abriu frestas (erro 7). A solução certa veio no cel40: o `corte` (regra 9, abaixo).
6. **`RW + 0,15` global na sala superior** abriu uma fresta em v 18,525 a 18,675, onde não há parede em 1 882. Troquei por `caixa_menos` com `PAR_CU1`, só onde a parede existe.
7. **Frestas abertas por mim ao fazer a parede ceder à janela** (cel39): na portaria, com a parede sul entre PW0 + 0,08 e PW1 − 0,08, e na janela de 13,2, com a parede de retorno a partir de 13,28. Acima do peitoril ficou um vão de 6 a 8 cm entre a ponta do caixilho e a parede, por onde se via o lado de fora. Nem o `empates.py` nem o `classifica_cor.py` acusaram: a cor de trás era quase a mesma da parede. Achei com o `aprofunda.py` (abaixo), e o diário tinha registrado um deles como "não um rasgo".
8. **Montantes do vidro do corredor L deslocados** (cel39): ao fazer o caixilho começar em VAL2, a divisão em 6 passou a ser de VAL2 a VG, e os 5 montantes andaram cerca de 13 cm. É o mesmo erro 5, repetido noutra peça.
9. **Vigas azuis do canto do telhado cortadas sem olhar a foto** (cel39): com a meia-esquadria, a viga azul (BCOB − 0,28) parava antes do canto e aparecia o forro cinza no lugar. As fotos mostram azul ali: a esfera 47 vê (0,13; 0,31; 0,47) em 26 raios na viga da tel_E, e a esfera 44 vê (0,01; 0,43; 0,79) em 7 raios na da tel_S. A faixa junto à parede (E_F_) e os tubos, parados no canto, abriram um furo de 6 × 6 cm para o céu (cel41, esfera 46: 8 raios, 5 sem acerto).
10. **Entalhes de 5 cm no cel41**: com o `corte`, as janelas passaram a terminar na face da parede, mas a parede ainda começava na linha de centro da janela (13,2; PW0 e PW1). Faltavam os 5 cm da espessura da janela no canto (290 raios em 13,2; 108 + 26 na portaria). A parede agora vai até a face de fora da janela.
11. **A faixa de 13,2 trocada pela cor da parede sem olhar a foto** (cel44): conclusão tirada só da amostragem de cor (`cor_face.py`, `foto_por_cor.py`), que numa faixa de 14 cm cai fora dela por erro de registro. A auditoria (setor 1 da esfera 3) e o recorte mostraram a faixa azul. Desfeito no cel45 (acima).

### Empates depois

`empates.py` nos 60 pontos de vista com pose e nos 22 centros de cômodo:

| build | raios | planos |
|---|---|---|
| cel33 | 97 457 | 124 |
| cel35 | 8 635 | 95 |
| cel37/38 | 2 958 | 65 |
| **cel39** | **2 231** | **51** |

- Pontos de vista com empate: 28 de 82.
- **Nenhum plano novo** do cel33 ao cel39 (comparação plano a plano). Horizontais: 8 (z 0,76, o palco). Verticais: 2 223.
- **Os 2 231 que sobram, por categoria** (todos estavam no cel33 com o mesmo número):
  - **banco do pátio:** 858 (u −5,9 502; v 50,3 224; u −6,26 110; u −6,27 20; u −6,25 2). Esferas 35 e 36; a foto do banner encostada no banco.
  - **arquibancada:** 470 (v 18,93 a 22,82, cinco degraus, e u 20,3). Esfera 29.
  - **narizes de degrau:** 293 na escada da esfera 14 (u 15,75 a 17,77) e 177 na escada de v −22,3 (u 1,08 a 5,7; esferas 10 e 44).
  - **folhas de porta abertas (`folha_aberta`):** 269 (v −0,25 147; v −0,45 87; u 14,25 35).
  - **TV:** 69 (v 38,15 48; v 37,65 21). A TV foi medida na face sul do pilar, mas está desenhada na face leste. Fica para a etapa 4, com a posição revista.
  - **venezianas:** 38 (v −36,3 29; v −31,2 9).
  - **corrimão:** 27 (u −18,41).
  - **palco:** 8 (z 0,76).
  - **escada oeste:** 7 (u −17,78).
  - **balcão:** 2 (u 9,54).
  - **contatos de aresta da casca, com normais opostas:** 13. São u 24,85 4; v 21,54 3; v 4,9 2; u −7,8 2; v −29,6 1 (parapeito × verso do vidro); u −15,8 1. Cada um tem de 1 a 4 raios na quina de duas caixas encostadas.
  - Total: 2 218 de objetos (etapa 4) e 13 de aresta.

### Conferência do cel39

- **Testes:**
  - `testa_geo`, `testa_medidas` e `testa_dados`: sem falhas;
  - `testa_modelo`: código anulado 0, 317 de 317 grupos apoiados, 1 laje em balanço candidata (a mesma de antes);
  - pyflakes em `modelo_patio.py`: limpo;
  - `verso_fotos.py`: 0;
  - `intrusao.py`: parede 0, laje 0, própria 0;
  - caminhada: 62 ligações, 0 falhas;
  - `confere_solo.py`: os três grupos "coberto" de antes.
- **Lista de peças:** `modelo_patio_pecas.csv` sai idêntica (`cmp`).
- **`classifica_cor.py` cel33 × cel39:** 74 821 raios mudam de cor; E 69 898 (empate resolvido), N 4 820, E? 103.
  - Os N, reclassificados de cima: T 268, P 515, D 3 950, R 75, W 12.
  - **D e R, muro do foyer:** quase todos são da esfera 21, mais as 20 e 23, em v 8,36 a 8,51 (`sonda_reg.py`, scratch: raios cujo ponto em B cai numa caixa, por ponto de vista e par de cores).
    - Nas ombreiras do vão do vestíbulo (u 8,32 e 9,84), os raios rasantes entravam pela ponta aberta do `seg_muro` e batiam na face de trás. Agora batem na ombreira: (0,8; 0,65; 0,4) → (0,68; 0,55; 0,34), a mesma tinta com sombreamento de face lateral.
    - Em u 10,31 a 10,42, v 8,51 (cerca de 900 raios), a face passou de grafite a bege. Era a ponta da parede grafite do vestíbulo aparecendo pela face oca do muro. A foto da esfera 21 (579 raios, a 1,6 m) dá bege (0,8; 0,67; 0,49), igual aos lados (0,81; 0,69; 0,49 e 0,78; 0,65; 0,47). A correção está certa.
  - **R na esfera 6** (u 13,28, v −37,75, z 1,0 a 2,6, 3 raios por altura): é a ponta da parede de retorno, vista no vão de 8 cm entre o caixilho e a parede. **Na primeira versão deste diário eu escrevi que era "a mesma parede, não um rasgo". Estava errado:** a cor igual escondia que o vão é um rasgo de verdade, aberto por mim (erro 7). Os raios vizinhos passavam por ele até o lado de fora (25 até o céu). O `classifica_cor.py` não vê isso porque só compara cores. Foi o que motivou o `aprofunda.py` (abaixo).
  - **E? (103 raios), um por um, com `raio_pts.py` das poses certas:**
    - caixa vermelha, esferas 41 e 43: em vez do empate vermelho × cinza, o raio vê o topo da caixa (sRGB 0,75; 0,08; 0,06) ou a face lateral (0,73), que antes estavam dentro da parede;
    - tiras de u −19,99, esfera 22: a mesma tinta azul, ora na frente (0,22; 0,36; 0,63), ora na lateral de 11 mm (0,24; 0,39; 0,68);
    - porta vermelha, esfera 20: o raio rasante pega o canto de 2 cm da folha (0,68 contra 0,73 na frente);
    - telhado em v −2,05 (esfera 46): a meia-esquadria do canto;
    - capa da aleta em v −29,6 (esfera 16): a capa avançou 1 cm;
    - cobogó em v 18,70 (esfera 29): o requadro creme, que a tela não cobre mais.
- **Chrome (modo Modelo, cel39 instalado):**
  - foyer de dentro, olhando o vestíbulo: ombreiras fechadas, grades param na face do muro, sem tremulação;
  - janela diagonal do foyer: moldura limpa;
  - quina rampa × corredor de perto: a face clara da rampa vai até a aresta, como na foto da 48;
  - aleta da fachada contra o vidro norte: o vidro cobre a aleta inteira;
  - fachada norte de fora: igual ao cel33;
  - canto do telhado do corredor de cima (corte a 8 m): as listras de cada faixa param na meia-esquadria;
  - parede norte do ginásio de dentro: cobogós entre os requadros e parede azul-clara abaixo, sem a parede da gaiola atravessando;
  - porta escura do corredor do laboratório: sólida;
  - parede de u 0,6 do lado do hall: rodapé azul e parede branca.

### Rodada do `aprofunda.py` (cel40 a cel42)

**Por que uma ferramenta nova.** O `classifica_cor.py` compara a cor de cada raio antes e depois. Uma fresta não aparece se o que se vê através dela tem a cor da parede (caso da esfera 6, acima). O `aprofunda.py` (novo, em `tools/rogacionista`) compara a **distância**: lista os raios que em B vão mais de 5 cm além de onde paravam em A, ou que perdem o acerto (céu). Ele agrupa as células de 0,1 m atingidas em A em componentes e mostra, para cada grupo, onde o raio batia em A, quanto foi além (mediana e máximo), onde bate em B e de quais pontos de vista. Uso: `aprofunda.py A.glb B.glb ["extras"] [LIM=0,05] [n_grupos]`. Todo aprofundamento tem de ser explicado: uma peça que saiu de propósito ou uma fresta.

**Rodada a rodada (cel33 como A):**

| B | raios | células | o que achou |
|---|---|---|---|
| cel39 | 1 676 | 394 | frestas da portaria (804 raios) e de 13,2 (204 + 86); fresta do cobogó (95); montantes do corredor L (19); vigas azuis do canto |
| cel41 | 695 | 216 | entalhes de 5 cm em 13,2 (290) e na portaria (134); nicho entre os painéis de cobogó (34); furo de 6 × 6 cm no canto do telhado (8, 5 sem acerto) |
| cel42 | 240 | 120 | nenhuma abertura (todos explicados abaixo) |
| **cel46** | **240** | **120** | os mesmos do cel42 (peitoril e faixa não abrem nada: 0 raios do cel42 ao cel46) |

**Correções desta rodada (cel40 a cel42):**
1. **`corte=(b0, b1)` em `caixilho` e `jan_faixa`.** A janela termina em b0..b1, mas os montantes ficam na divisão de a0..a1 (a medida das fotos), e o marco vai para a ponta cortada. Montantes que caem a menos de 1,5 marco das pontas não são desenhados. Usado na janela de 13,2 (até −37,75), nas duas da portaria (até PS − 0,1) e no vidro do corredor L (a partir de VAL2). As paredes ficam inteiras, até a face de fora da janela: 13,15 a 13,75 e PW0 − 0,05 a PW1 + 0,05.
2. **Fresta do cobogó na parede norte do ginásio.** A peça azul-clara (GN − 0,2 a GN − 0,01) e a faixa creme (GN − 0,01 a GN) iam até 5,6, mas o cobogó começa em 5,65 (medido). Havia uma fresta de 5 cm ao longo da parede, escondida pela parede sul da gaiola, que saiu na parte 2 (a saída está certa: na esfera 52 a foto dá escuro 0,24 em 38 raios, não o branco 0,91 da parede). Agora vão até 5,65. A foto mostra creme até ≈ 5,57 nas esferas 29 e 30; a parede leste já ia a 5,67.
3. **Pilares entre os painéis de cobogó.** O cobogó é "entre pilares", mas só a parte do pilar que avança para o ginásio (GN a PFN) existia. Da gaiola (esfera 52) via-se um nicho de 0,34 × 0,2 m acima de 5,65 entre cada par de painéis. Agora há um núcleo azul-claro (AZ_C) de GN − 0,2 a GN, de 5,65 a 7,58, entre os painéis.
4. **Canto do telhado.** Só a testeira (a BCOB da parede, que passa 6 cm acima do telhado) para na meia-esquadria. A viga azul, a faixa junto à parede e os dois tubos vão até p1 nas duas faixas e se cruzam no canto: estão abaixo do telhado e são verticais ou cilíndricos, então o cruzamento não dá empate (`empates.py` do cel42 igual ao do cel39).

**Os 240 raios que sobram no cel33 → cel42, grupo a grupo** (`sonda_fundo.py`, scratch: raios que aprofundam com o ponto em A numa caixa, por ponto de vista e par de cores; `tri_caixa.py`, scratch: triângulos que cortam uma caixa; `grade_z.py`, scratch: raios verticais numa linha, nos dois builds):
- **Ponta das mísulas, 1 cm (cerca de 150 raios; esferas 44, 45, 46, 47 e 48):** em A o raio batia na ponta azul inclinada (0,0; 0,14; 0,48 linear, z 7,15 a 7,07). Em B a ponta acaba 1 cm antes (BCOB − 0,01, para não ficar no plano da testeira), e o raio vê o forro do telhado logo acima (z 7,28) ou, rente à borda, a cobertura alta do pátio (z 10,3). Os pontos caem exatamente no espaçamento das mísulas: v −20,9, −24,75, −5,5 e −13,2; u 14,51, 2,66, −1,29, −5,24 e 10,56. A grade vertical dá o mesmo resultado nos dois builds a partir de 5 cm da ponta: a borda do telhado não mudou.
- **Testeira no canto (25 raios; esferas 13, 45, 46 e 47):** cor em A (0,08; 0,07; 0,06), a testeira. No cel33 a de tel_E seguia em u 13,75 de v −2,05 até −0,25, e a de tel_S em v −2,05 de u 13,75 até 15,55, as duas por baixo do telhado da outra faixa. Agora param em (13,75; −2,05). É a meia-esquadria da parte 2.
- **Grade do vestíbulo (31 raios; esferas 10, 16 e 21):** o caixilho branco de u 8,30 a 8,34 ia até v 8,51, por dentro do muro do foyer, e a metade a leste da ombreira (u 8,32) forrava o vão. Agora para na face do muro (v 8,36). O raio rasante segue pelo vão até a parede do fundo do vestíbulo (v 12,5).
- **Soleiras (15 raios; esferas 2, 3, 6, 7 e 8):** em z 0,9, a soleira escura da janela de 13,2 e as da portaria entravam na parede. Agora param na face (`corte`), e o raio bate na parede 5 a 14 cm adiante.
- **Ponta do parapeito L (9 raios, esfera 13):** a face de ponta agora está toda no plano v −22,10146 (EV + EW/2 + 0,17), contínua: parapeito, laje do patamar, viga e parede de u 0,85 a 2,42. No cel33 metade dela estava em −22,100. Os 9 raios passam rentes à aresta de u −1,705, e o deslocamento de 1,5 mm move a silhueta cerca de 1 mm. O `raio_pts.py` dá o mesmo acerto nos dois builds a 1 cm da aresta. Não há fresta.
- **Correções do cel43 e do cel44, achadas ao explicar as mudanças de cor do cel42** (`classifica_cor.py` cel33 × cel42: R subiu de 75 para 188, mais 7 L, todos nas quinas das janelas com `corte`):
  - **Peitoril na quina (cel43).** Com a parede até a face de fora da janela, a faixa de 10 cm da quina abaixo do peitoril ficou da cor da parede (0,57 linear), onde antes era a do peitoril (0,39). A foto (`cor_face.py`) dá na quina a cor do peitoril vizinho, e não a da parede da mesma faixa acima dele. Em u 13,15, nas esferas 6, 7 e 8: quina 0,45 / 0,60–0,69 / 0,63; peitoril 0,46 / 0,59–0,67 / 0,61; parede acima 0,56 / 0,96 / 0,84. Em u 5,75, nas esferas 1, 3 e 6: quina (0,49; 0,56; 0,60), (0,71; 0,74; 0,75), (0,64; 0,67; 0,64); peitoril (0,53; 0,59; 0,65), (0,73; 0,76; 0,78), (0,66; 0,70; 0,68); parede acima (0,67; 0,66; 0,60), (0,81; 0,80; 0,72), (0,62; 0,62; 0,46). O peitoril é alvenaria: agora vai sempre até a ponta medida (a0..a1), e abaixo do topo dele (zs − 0,03) a parede começa na face de dentro do peitoril (13,25; PW0 + 0,05 a PW1 − 0,05). O R caiu para 64 e o L para 0. `aprofunda.py` cel42 → cel43: 0 raios.
  - **Faixa azul das `jan_faixa` (cel44 a cel46): uma conclusão errada, desfeita em parte.** O que sobrou dos R era a faixa `BAND` (0,04; 0,38; 0,68) acima da bandeira, que no cel33 ia até a ponta e agora parava no `corte`.
    - **cel44 (errado):** para decidir a quina, medi a faixa vizinha com o `cor_face.py` e com o `foto_por_cor.py` (novo: cor da foto em todos os raios que batem numa cor do modelo, por região). Em nenhuma face deu azul: 0,74 a 0,87 na portaria e em 13,2, cinza em 9,2, e a única leitura azul (4 raios da esfera 3) contradizia a esfera 2 no mesmo ponto (0,83; 0,78; 0,72 em 100 raios). O recorte da esfera 3 na portaria mostrava faixa branca. Troquei a faixa pela cor da parede em toda face vista e deixei azul só as metades que nenhuma esfera vê.
    - **Como apareceu o erro:** a auditoria do cel44 piorou a esfera 3 no setor 1 (az −150° a −120°). A imagem desse setor mostra uma **faixa azul acima das janelas de 13,2**. Os recortes das esferas 3, 6 e 8 confirmam. Pela relação elevação × altura de cada esfera, a faixa da foto fica em z ≈ 2,46–2,58 (3), 2,36–2,47 (6) e 2,29–2,40 (8), contra 2,62–2,76 no modelo. A amostragem na altura do modelo caía na parede branca acima da faixa. As três alturas discordam entre si e com o forro da própria foto (erro de registro vertical de 1 a 2° nessas esferas), e uma faixa de 14 cm é menor que isso. **Medir cor de peça fina por amostragem só vale com o recorte da foto à vista.**
    - **Decisão final (cel45 e cel46), por imagem:**
      - **portaria:** sem faixa azul. Nas esferas 2, 3 e 7 (as duas faces, a 1 a 3 m), caixilho branco e parede branca até o forro; o azul que se vê é a coluna `COL_B`. A faixa é da cor da parede nas faces vistas (`azul=None`), e só a metade oeste da janela PW0 (u 4,15), que nenhuma esfera vê, fica azul (`azul='-'`). São 1 589 raios R no `classifica_cor.py` cel33 × cel46, todos nessa faixa;
      - **13,2:** faixa azul nas duas faces, como era (`azul='ambos'`, o padrão). Na quina a imagem é ilegível (na esfera 8 o registro desloca a faixa cerca de 6°), então a faixa volta a ir até a ponta medida (a0..a1), como o peitoril e como no cel33. A parede de retorno cede de z 2,62 a 2,76 na espessura da janela (começa em 13,25 nessa faixa) para nenhuma face ficar no plano de outra;
      - **9,2:** fica como era (azul). O recorte da esfera 7 mostra, acima do caixilho, uma tira cinza-clara e depois uma faixa **escura, cinza-marrom**, mais alta que a do modelo: nem azul nem parede. Cor e altura pedem medição própria (pendência no ESTADO);
      - as janelas em chanfro da fachada (`chanf`) não são vistas por nenhuma esfera e ficam como estavam (exterior congelado).
    - A altura da faixa de 13,2 (as três esferas a dão 4 a 33 cm abaixo do modelo, discordando entre si) fica como pendência no ESTADO. O `foto_por_cor.py` do cel46 só acha faixa azul vista em 9,2 e em 13,2. Empates: 2 231, iguais. `aprofunda.py` cel43 → cel44, cel43 → cel45 e cel45 → cel46: 0 raios.
- **cel39 → cel42 (127 raios em 95 células):** só os montantes do corredor L voltando à divisão medida (u 12,6, v −30,7 a −35,2, esfera 44; os 7 raios sem acerto passam pelo vidro onde estava o montante errado) e as soleiras. Nada novo.

### Conferência do cel42 e do cel46

Os testes abaixo são do cel42. O cel46 (versão final, com o peitoril e a faixa) passou de novo por todos; os resultados estão no fim desta seção.


- **Testes:**
  - `testa_geo`, `testa_medidas` e `testa_dados`: sem falhas;
  - `testa_modelo`: código anulado 0, 317 de 317 grupos apoiados, a mesma laje em balanço candidata;
  - pyflakes em `modelo_patio.py`, `aprofunda.py` e `cor_face.py`: limpo;
  - `verso_fotos.py`: 0 de 4 078 pontos de vista;
  - `intrusao.py`: parede 0 e laje 0. Com `--proprias`, 4 folhas de porta abertas (B_Fe, E_12, M_S15 e M_S17), que avançam 4 cm para fora da célula, em linhas que esta rodada não tocou. No cel39 rodei sem `--proprias`, e por isso o diário dizia 0;
  - caminhada: 62 ligações, 0 falhas;
  - `confere_solo.py`: os três grupos "coberto" de antes.
- **Lista de peças:** idêntica (`cmp`).
- **Empates:** 2 231 raios em 51 planos, os mesmos do cel39, plano a plano.
- **`aprofunda.py`:** acima.
- **Chrome (modo Modelo, cel42 instalado):**
  - canto sudeste da portaria por dentro: o marco da janela termina na parede, sem fresta nem entalhe;
  - ponta da janela de 13,2: o caixilho termina na parede de retorno;
  - parede norte do ginásio vista da gaiola (como a esfera 52): pilares azuis inteiros entre os painéis de cobogó, sem nicho;
  - canto do telhado de baixo (como a esfera 47): as duas vigas azuis se cruzam no canto, sem furo, e a testeira faz a meia-esquadria;
  - vidro do corredor L: montantes nas posições do cel33.
- **cel46 (versão final instalada):**
  - `testa_geo`, `testa_medidas` e `testa_dados`: sem falhas; `testa_modelo`: código anulado 0, 317 de 317 grupos apoiados, a mesma laje candidata; pyflakes limpo (`modelo_patio.py`, `aprofunda.py`, `cor_face.py`, `foto_por_cor.py`);
  - `verso_fotos.py` 0; `intrusao.py` parede 0, laje 0, própria 4 (as folhas de porta); caminhada 62 ligações, 0 falhas; `confere_solo.py` os três grupos "coberto"; lista de peças idêntica;
  - empates 2 231 raios em 51 planos, os mesmos do cel39; `aprofunda.py` cel33 → cel46: os 240 raios explicados acima, e 0 entre cel42, cel43, cel45 e cel46;
  - `classifica_cor.py` cel33 × cel46: E 69 825, E? 106, N 7 775 (T 1 587, R 1 625, D 4 135, P 416, W 12). Os R são a faixa da portaria (1 589, a correção), a ombreira do foyer na esfera 21 (22) e 14 raios isolados de sombreamento.
- **Auditoria densa** (cel42 nas 60 esferas; cel45 nas 1 e 2 e cel46 nas 3, 6, 7 e 8, que veem o que mudou depois; contra o cel33): mediana das medianas 0,688 → **0,665**, p90 médio 4,49 → 4,48, fração abaixo de 1 0,612 → 0,613. Melhoram 20 (0,762 → 0,688; p90 4,10 → 3,44), 21 (p90 3,95 → 3,44), 23 (0,688 → 0,665), 35, 39 e 48. Pioram um degrau da mediana (os valores são discretos):
  - 3 (0,590 → 0,665, setor 1) e 6 (0,516 → 0,590, setor 9): as quinas de 13,2 e da portaria, onde a parede agora vai até a face de fora da janela (5 cm);
  - 41 (setores 2 e 3: 0,69 → 1,72 e 1,2 → 3,56): no cel33 a "caixa vermelha" do extintor estava em empate com a parede, e a auditoria via um contorno serrilhado que caía por acaso sobre as etiquetas da foto. Agora o contorno é um retângulo limpo, mais largo que o extintor. A largura da caixa é da etapa 4 (objetos);
  - 33, 40 e 56: um setor cada, de 0,08 a 0,25, sem peça desta rodada no setor.
- **Chrome (cel46):** da posição da esfera 3, a portaria tem o topo branco, sem faixa, com a coluna azul na quina, como nas fotos 2, 3 e 7; as janelas de 13,2 têm a faixa azul, que vai até a quina; o peitoril cinza dá a volta embaixo; sem fresta nem entalhe.

## Inconsistências que sobraram depois da etapa 3 (10/12/2026)

O usuário viu no visualizador inconsistências que a etapa 3 não tinha corrigido. Duas coisas explicam por que elas passaram pelos testes. Primeiro, o `empates.py` só olhava de 82 pontos: as 60 esferas e os 22 centros de cômodos. Segundo, uma parte do que se via piscar não era geometria, era precisão do visualizador.

### Pontos de vista novos para o `empates.py`

Fiz duas malhas de pontos de vista, ambas no rascunho:

- **Interior** (`malha_dentro.py`): grade de 2,5 m, nos três níveis, com o piso achado por raios para baixo. Cada ponto fica a 1,6 m acima do piso e a pelo menos 0,35 m de qualquer face. Tirei os pontos que caíam dentro de sólidos fechados (bloco do palco, caixa do pátio) com 26 raios por ponto (`filtra_dentro.py`): fica de fora o ponto que vê mais da metade das faces de costas. Sobraram 1 294 pontos.
- **Exterior:** 120 pontos em volta do prédio: 16 a 1,7 m, 16 a 12 m e 88 a 30 m de altura.

As opções novas do `empates.py` são `--sem-esferas` (só os `--extra`) e `--visor-linear`. A segunda soma à tolerância de 2 mm o passo do buffer de profundidade linear de 24 bits do three.js, 3·d²/(0,05·2²⁴). Isso é cerca de 3 mm a 30 m e 36 mm a 100 m.

Os números do cel46 (raios em empate):

| Pontos de vista | Geométrico (2 mm) | Com o buffer linear |
|---|---|---|
| 82 de sempre (0,5°) | 2 231 | — |
| Interior, 1 294 (1°) | 193 164 | 194 207 |
| Exterior, 120 (0,5°) | 864 | 5 676 |

### Precisão do visualizador: o buffer de profundidade

O visualizador usa `PerspectiveCamera(75, 1, 0,05, 400)` e um buffer de 24 bits (conferido no Chrome com `gl.getParameter(DEPTH_BITS)`). No buffer linear em 1/z, o degrau de profundidade cresce com o quadrado da distância: cerca de 1 mm a 30 m e 12 mm a 100 m.

Por isso, de longe, piscavam peças que não estão no mesmo plano:

- o verso que tampa a foto, 3 mm atrás dela;
- a placa preta, com a foto a 2 mm.

Afastar as faces não resolve, porque o degrau a 100 m já é maior que a peça.

A solução pronta é o buffer logarítmico do three.js: `WebGLRenderer({logarithmicDepthBuffer: true})`. O degrau fica em (1+d)·ln(401)/2²⁴, cerca de 36 µm a 100 m. Conferi no Chrome: a placa fica nítida a 100 m, das duas posições em que piscava, e o quadro continua a 59 FPS.

Com isso, o critério do `empates.py` ficou em 2 mm geométricos. O `--visor-linear` fica para reproduzir o visor antigo.

### Correções na geometria

Todas seguem o princípio celular: um lugar, uma superfície. Os números são raios em empate antes de cada correção, somando as três malhas.

- **Arquibancada do ginásio (176 mil raios, quase tudo do interior).**
  - Antes, cada degrau eram três caixas sobrepostas, com faces nos mesmos planos. As escadas ficavam por dentro dos degraus, e por isso os meios-degraus de cota ímpar sumiam.
  - Agora cada degrau são células sem sobreposição (corpo, piso, borda), e os degraus cedem o volume às três escadas (`ESC_U`). O banco faz o mesmo.
  - Com isso as escadas aparecem. As fotos 29 e 30 confirmam as três com os meios-degraus amarelos e o corrimão, nas direções que o modelo prevê: a do meio a 7–18° na esfera 30 e a 123–135° na 29; a oeste a −33 a −40° na 30 e a 97–104° na 29; a leste a 40–47° na 30.
  - O meio-degrau 11 da escada do meio (v 18,13 a 18,53) fica além da parede norte (GN = 18,7). Cortado em GN, ele saía como caixa invertida dentro da parede, com a face no plano dela (1 403 raios quando a arquibancada deixou de cobri-lo). Agora é pulado.
- **`caixa_sem_face` (regra nova).** É uma caixa sem as faces que são de outra entidade no mesmo plano: placa, telha ou plano de foto. Foi usada:
  - nas lâminas da testeira do ginásio;
  - nas terças;
  - na peça do arco;
  - na viga sob a telha do mezanino leste sul.
- **`caixa_sob_telha` (regra nova).** A primeira versão tirava a face de cima da viga inteira. Isso abriu um rasgo de 5 cm na viga, fora da telha, de v −36,6 a −36,55 (449 raios). Agora a caixa é cortada nas bordas da telha: os pedaços sob a telha ficam sem o topo, e os de fora, com ele. Os pilares do mesmo pórtico (`caixa_sem_laminas` ganhou o parâmetro `desenha`) passam pelo mesmo corte (272 raios em z 7,2).
- **Peças que entravam no sólido de outras com a face no plano delas** (`caixa_menos` e `caixa_sem_laminas`):
  - faixa azul da parede do salão e faixa azul de GE;
  - focinhos das escadas;
  - corpo da estante do pátio, que agora cede às faixas e aos montantes (590 + 475 raios);
  - viga e lajes junto à parede da CRC;
  - viga e faixas do mezanino leste sul, que entravam 3 cm na lâmina do corredor (133);
  - a caixa de v −0,45 a −0,07 sobre a lâmina do corredor (67);
  - a viga do pilar com TV, que agora cede o volume da TV (69, nas esferas 57 e 58);
  - os montantes antigos da janela oeste do corredor de cima, cruzados pelas travessas novas (69, 27 na esfera 53);
  - as travessas da mesma janela, que cedem ao capeamento da mureta e à parede de v 4,9.
- **Pontas encurtadas:**
  - parede de u −14 a −11,6 (era −11,45);
  - calha até `VB2 − 0,01`;
  - tampas das lixeiras divididas no meio;
  - guarda-corpo da rampa em RMU1 dividido onde passa a parede.
- **Divisória do laboratório.** O trecho oeste ia de RW (face oeste da parede do corredor) a DIV_P_U0 = −14,55. Ficava todo dentro da parede de 15 cm, com a face no plano dela (114 raios). Agora começa na face leste da parede (−14,497), e como a porta medida começa em −14,55 (±0,1), não sobra trecho.
- **Placas pretas com foto.** A foto ficava a 2 mm da frente da placa. Agora está no plano dela, e a frente é vazada no retângulo da foto (`caixa_vazada`; 70 raios).
- **Venezianas.** O fundo escuro ia de ponta a ponta, com as faces das pontas nos planos das do caixilho. Agora fica por dentro do caixilho (135 raios, 38 nas esferas 7 e 18).
- **Folhas de porta abertas.** Começam 1 cm para dentro da sala, a folga da dobradiça. A borda estava no plano da parede e da foto do vão (269 raios nas esferas 13, 16 e 47).
- **Montantes da divisória do pátio.** A face leste fica no plano do banner (foto), que os cobre inteiros, e passa a ser do banner (130 raios).
- **Soleira da porta do palco.** A borda do piso do palco passa dentro da espessura da parede. A soleira agora fica só fora do piso (`_meio_plano`; 41 raios em z 0,76).

### Grades laranja tracejadas flutuando: linhas de lote

Vistas de cima, apareciam grades laranja tracejadas sobre o vazio, fora do terreno. Eram os traços das linhas de lote do cadastro do GDF desenhados onde não há chão no modelo.

Agora só ficam os traços com as duas pontas sobre o chão desenhado (`sobre_chao`): 594 traços omitidos e 454 triângulos mantidos.

A primeira tentativa usava o recorte do solo (`SOLO_PQ`) e tirava a linha de lote oeste por engano, porque o chão ali é registrado depois. Conferi no Chrome: as grades sumiram.

### Cache do visualizador

O servidor não manda `Cache-Control`, e o Chrome mostrou o GLB antigo depois da instalação. O endereço do GLB no visualizador agora tem versão (`modelo_patio.glb?v=…`), trocada a cada instalação (regra no ESTADO).

### Erros meus nesta rodada, na ordem em que apareceram

1. **Filtro de pontos dentro de sólidos rígido demais.** A primeira versão exigia 80 % de faces de frente. Isso descartava pontos bons junto a lâminas abertas, então passei a descartar quem vê mais da metade de costas.
2. **Linhas de lote pelo recorte do solo.** O `SOLO_PQ` tirou a linha de lote oeste, que é válida, porque o chão ali é registrado depois. Troquei pela extensão explícita do chão desenhado.
3. **Topo tirado da viga inteira.** `caixa_sem_face(…, ('z1',))` na viga sob a telha abriu um rasgo de 5 cm fora da telha (449 raios no cel47). Daí veio o `caixa_sob_telha`.
4. **Correção que não entrou.** Um comando foi recusado inteiro, junto com a correção da estante que estava nele. O cel49 ainda tinha 475 raios ali, e eu só vi pelo `empates.py`. Agora confiro no arquivo que a edição entrou.
5. **Comentário que engoliu código.** O comentário da soleira do palco, posto no meio da linha, engoliu a chamada seguinte, `;seg_muro(MW0,MWX,ZL14,ZAT,…)`, a parte alta da parede da porta do palco. O `aprofunda.py` achou 309 raios atravessando a parede (esferas 19 e 20, z 3,2 a 3,9). É o mesmo erro de 08/12/2026. Agora o lint também roda nas linhas mudadas do `git diff`.
6. **Painel cortado inteiro.** Interrompi o painel azul da rampa no trecho da parede de v −0,55 a −0,4. A parede só vai até 3,6 e o painel até ≈3,81, então abri uma fresta de 21 cm (7 raios das esferas 15 e 48, achados pelo `aprofunda.py` cel46 → cel52). O painel voltou acima da parede.

### Resultado

Raios em empate (2 mm geométricos) por build. O cel48 é o cel47 com as linhas de lote; o cel52 é o cel51 com a parede do palco devolvida; o cel53 é intermediário.

| Pontos de vista | cel46 | cel47 | cel49 | cel50 | cel51 | **cel54** |
|---|---|---|---|---|---|---|
| 60 esferas + 22 centros (0,5°) | 2 231 | 979 | 929 | 165 | 21 | **21** |
| Interior, 1 294 (1°) | 193 164 | 3 395 | 1 391 | 910 | 362 | **299** |
| Exterior, 120 (0,5°) | 864 | 145 | 25 | 25 | 10 | **10** |

**O que sobra nas esferas (21 raios):**
- escada oeste, 7 (u −17,78, esfera 17);
- balcão, 2 (u 9,54);
- porta da divisória do pátio, 2 (u −6,25);
- arestas de caixas encostadas, de 1 a 4 raios cada: u 24,85, v 21,54, u −15,8, u −7,8 e v −29,6.

O interior tem 299 raios em 38 planos. Os maiores são:
- os painéis azuis da rampa de cima (u −15,77 e −17,03) e a lateral branca da rampa oeste (u −18) contra as laterais das lajes do patamar (107 raios);
- o parapeito diagonal da passagem norte, que não tem face de baixo e é visto de baixo (z 4,13; 45);
- a grade baixa do ginásio contra a parede de v 41,63 (21);
- o forro em abóbada da entrada sul contra o topo dos pilares e da parede (z 3,1; 21).

Todos têm a origem localizada pelo `origem_empate.py` (novo, abaixo). São pontos de vista que nenhuma esfera ocupa, e ficam para a etapa 4 (objetos).

**Bateria do cel54** (contra o cel46, base desta rodada, e contra o cel52):
- `testa_geo`, `testa_medidas` e `testa_dados`: sem falhas;
- `testa_modelo`: código anulado 0, 122 de 122 grupos apoiados, a mesma laje candidata em balanço;
- pyflakes limpo em `modelo_patio.py`, `empates.py`, `classifica_cor.py`, `pontos_vista.py` e `origem_empate.py`;
- `verso_fotos.py`: 0 de 4 078;
- caminhada: 62 ligações, 0 falhas;
- `intrusao.py`: parede 0, laje 0, própria 4 (as folhas de porta de sempre);
- `confere_solo.py`: os mesmos grupos, só com outros números de linha. A laje do mezanino oeste e a da rampa de cima cedem 0,013 e 0,006 m³ ao parapeito de u −7,2 (corte novo);
- lista de peças idêntica (394).
- **`aprofunda.py` cel46 → cel54:** 461 raios, todos na arquitetura da arquibancada (as escadas que apareceram, conferidas nas fotos 29 e 30). O grupo da rampa (7 raios) foi achado e fechado (erro 6). Entre cel52 e cel54: 0.
- **`classifica_cor.py` cel46 → cel52:**
  - 1 280 raios mudaram: E 773 (empates desfeitos), E? 45 (bordas dos meios-degraus da arquibancada) e N 462. Os N são D 191 (escadas), T 188, P 81 e R 2;
  - os 2 R são um raio cada na borda exata de uma placa (z 1,000 e 2,300, esferas 9 e 43), onde a foto agora está no plano da face vazada;
  - entre cel52 e cel54: 0 mudanças de cor. O `classifica_cor.py` quebrava com a lista vazia e foi corrigido.
- **Auditoria densa** (cel52 nas 60 esferas, contra a base do cel46: cel42 nas 60 esferas, cel45 nas 1 e 2, cel46 nas 3, 6, 7 e 8). O cel52 e o cel54 dão os mesmos raios nas esferas (`aprofunda.py` 0 e `classifica_cor.py` 0 entre eles).
  - Os agregados não mudam: mediana das medianas 0,665, p90 médio 4,48, fração abaixo de 1 0,613.
  - Melhora a 14 (0,739 → 0,688).
  - Pioram um degrau a 6 (0,516 → 0,59), a 22 (0,59 → 0,665) e a 28 (0,86 → 0,911; p90 3,09 → 3,47). Comparei as renderizações pixel a pixel:
    - na 6 mudam só 161 pixels, nos quadros do corredor (setores 5 e 6), onde o ruído de empate entre a foto e a placa sumiu. A fração abaixo de 1 e os setores ficam iguais, e a mediana só passou de um degrau de quantização para o seguinte;
    - na 22 (381 pixels) e na 28 (1 211) são pontos soltos ao longo das nervuras e do forro da abóbada, o ruído de empate que sumiu. Não atribuí cada ponto a uma peça; nenhuma diferença forma contorno.
  - É o mesmo caso do extintor da esfera 41 (diário de 09/12/2026): o ruído caía às vezes perto das arestas da foto. Nenhuma peça mudou de lugar nessas esferas.
- **Chrome (cel52 e cel54 instalados, `?v=20261210c` e `d`):**
  - escadas da arquibancada com os meios-degraus amarelos, como nas fotos;
  - a placa nítida a 100 m;
  - sem as grades de lote flutuando;
  - a porta do palco com o piso do palco entrando no vão, e a parede acima dela inteira (depois do erro 5);
  - a veneziana sem pisca-pisca;
  - da posição da esfera 48, os painéis da rampa contínuos.

**Ferramentas novas no repositório:**
- `pontos_vista.py`: as malhas interior e exterior de pontos de vista para o `--extra` do `empates.py`. Reproduz exatamente as que usei, 1 294 e 120 pontos;
- `origem_empate.py`: a linha do gerador e a cadeia de funções de cada grupo de empate, somadas por conjunto de linhas.


### Análise de um texto do Gemini sobre técnicas de 2026 (10/12/2026)

O usuário pediu uma análise rigorosa, com nuance, de um texto do Gemini que propõe técnicas de 2026 para o piloto. Conferi cada artigo na fonte primária (arXiv, CVF, ECVA, ISTA) e cada afirmação sobre o projeto no repositório. Testei a instalação do que tem código e roda no servidor (aarch64, 4 núcleos, sem GPU).

**Os artigos existem e, no geral, estão bem descritos:**

| Artigo | Confere? | Ressalvas |
|---|---|---|
| Argus (ECCV 2026, arXiv 2606.30047) | Sim: rede de passagem única que dá pose, profundidade e nuvem em escala métrica a partir de panoramas esparsos; Realsee3D com 10 mil cenas (1 mil reais, 9 mil sintéticas) e 299 mil pontos de vista | Treinada só em **interiores**; 1,31 bilhão de parâmetros; pesos com acesso controlado e licença CC BY-NC 4.0 (uso não comercial), como o texto diz |
| PanoVGGT (CVPR 2026, arXiv 2603.17571) | Sim: pose e reconstrução conjuntas em equirretangular, com pesos públicos | Os autores dizem que a pose é sensível a mudança de domínio |
| FastPano3D (arXiv 2606.30352) | Em parte | É de **uma única** panorâmica, com a profundidade de outra rede (EGFormer) e preenchimento do que não se vê: gera cena para ver, não mede |
| TopoGS (ECCV 2026, arXiv 2607.16838) | Sim quanto ao método (planos, adjacência e arestas otimizados juntos) | **Erro do texto:** o artigo é da Universidade de Shenzhen; não achei participação da Autodesk Research. Testado no ScanNet++ (interiores com câmera comum) e exige GPU (base PGSR, CUDA) |
| BrepGaussian (CVPR 2026, arXiv 2602.21105) | Sim: B-Rep (CAD) por splatting em dois estágios | É para **peças de CAD**, não prédios; não achei código oficial |
| BuildAnyPoint (CVPR 2026) | Sim: transformador de difusão que faz malha de prédio a partir de nuvem (LiDAR aéreo ou SfM) | Gera malha plausível (generativo), não mede |
| Edges Compete for Trust (CVPR 2026) | Sim: aramado de telhados a partir de nuvem (Building3D) | Telhados vistos do alto |
| Visual-to-Executable Procedural Reconstruction of Buildings (arXiv 2611.03143, 02/11/2026) | Em parte | De **uma foto**: recupera a fachada dominante como código CGA e a põe numa massa simples. Não é "a estrutura global do edifício" |
| Fast and Exact Winding Numbers for Triangle Meshes (SIGGRAPH 2026, TOG 45(4)) | Sim: número de enrolamento exato com um raio e uma soma nas arestas de borda | O registro do ISTA diz que não há código nem dados publicados |

**O que o texto erra sobre o projeto:**

1. **"Você abandonou a profundidade por IA porque os métodos eram para câmera perspectiva e deformavam os polos."** Não foi isso. O método testado foi o DAP (*Depth Any Panoramas*), já feito para panorâmicas. O problema registrado na tabela de fontes deste diário é outro: a escala, com a câmera do ginásio a 1,6 m contra 3,2 m. A conclusão (escala não confiável) está certa; o motivo dado, não.
2. **"Alas ainda não migradas (ala norte, ginásio, capela)" e "o arranque manual de poses".** As 60 esferas já têm pose (a auditoria roda nas 60), a capela tem pose e paredes desde a rodada da esfera 18, e o ginásio está modelado. Não há "começar o `ajuste_global.py` do zero": ele parte das poses de `geo.pose` e já é por gradiente (`least_squares` com perda de Cauchy). Só o `ajusta_render.py` é Nelder-Mead, como o texto diz.
3. **"Fusão do LiDAR aéreo do GDF com nuvens internas, caso exato."** Não há LiDAR aéreo no projeto. O geoportal dá MDT de 1 m (terreno, não superfície), curvas de nível, ortofoto e cadastro. As nuvens internas são os casamentos esparsos do LightGlue (`nuvem_lg.py`), não nuvens densas.
4. **"As 357 peças."** O modelo tem 394 peças (265 medidas, 64 estimadas, 61 inferidas, 4 supostas).
5. **"O winding number entrega um critério rigoroso onde `furos.py` falha."** O `furos.py` não classifica dentro e fora. Ele compara a renderização com a foto para achar onde o modelo mostra céu e a foto não, e o número de enrolamento não faz isso.

**Teste do número de enrolamento.** O artigo de 2026 não tem código, mas o libigl (2.6.3) tem a versão exata (Jacobson 2013) e a rápida (Barill 2018), com pacote para aarch64. Instalei numa pasta de rascunho e apliquei a um problema real desta rodada: tirar, da malha de pontos de vista no ginásio, os que caíram dentro de sólidos fechados. Resultados no cel46:

- 348 403 triângulos, 1 329 pontos: exato em 12,4 s, rápido em 0,2 s, diferença máxima 0,004;
- os 4 pontos de fato dentro de sólidos (bloco do palco e caixa do pátio) dão w de 0,79 a 0,91; a minha heurística (26 raios, maioria de faces de costas) acha os mesmos 4;
- **mas o w não é inteiro, e não há limiar limpo.** O modelo é em boa parte de lâminas abertas: pisos, forros e telhas de uma face só. Só 5 859 de 23 388 componentes, com 41% dos triângulos, são fechados. Numa sala comum o w dá cerca de −1 (piso e forro de frente para o ponto), e pontos bons vão de −1,69 a 0,51. Restrito às componentes fechadas, o w não acha nem os 4 pontos, porque o corte celular da etapa 3 deixa as caixas com junções em T.

A exatidão do algoritmo de 2026 não muda isso: o limite está na representação, não no cálculo. O número de enrolamento vira um critério de dentro e fora quando as células do modelo forem sólidos fechados, que é o rumo do modelo celular. Até lá ele confirma a heurística, mas não a substitui.

**O que vale aproveitar, com nuance:**

- **Argus e PanoVGGT como chute inicial** são a ideia certa (o otimizador determinístico com a palavra final), mas chegam tarde: não há esfera sem pose. Serviriam para um conjunto novo de fotos. Mesmo assim pesam: 1,3 bilhão de parâmetros em CPU aarch64, Argus treinado só em interiores (o pátio é meio aberto) e pesos não comerciais.
- **Renderização diferenciável com topologia (TopoGS) ou B-Rep** pede GPU (CUDA) e muitas vistas densas. Aqui são 60 panorâmicas de terceiros, com 1 a 2° de erro de registro. O que falta hoje não é gradiente: são dados (faixa de 9,2 ilegível, uma foto só para várias cores). Gradiente contínuo num custo que depende de qual peça existe e de que cor ela é não resolve a ambiguidade, só a esconde.
- **Código procedural executável** é o que `modelo_patio.py` já é desde o começo. O artigo de novembro confirma a direção, mas parte de uma foto e de gramáticas CGA de fachada.
- **O que de fato serviu nesta rodada** foi uma ferramenta pronta e antiga: o buffer de profundidade logarítmico do three.js, que tirou o pisca-pisca de longe (seção anterior).

## Frestas, chão que faltava e furos vistos de dentro (13 e 14/12/2026)

O usuário pediu outra revisão rigorosa, porque a etapa 3 tinha deixado passar coisas. A pergunta desta rodada foi outra: **o que nenhum teste mede?** O `empates.py` só acha faces coplanares de cores diferentes. Uma fresta entre duas peças que não se tocam, um chão que nunca foi registrado ou um rasgo de parede não empatam com nada e passavam por todos os testes. O `aprofunda.py` só vê o que muda entre dois builds; o que já estava errado na base, ele não vê.

### Métodos novos

1. **Varredura de frestas no próprio visualizador** (`frestas_visor.js` e `frestas.py`). De cada um dos 1 496 pontos de vista (as 60 esferas, os 22 centros de cômodos e as malhas interior e exterior de `pontos_vista.py`), o visualizador desenha as 6 faces de um cubo (90°, 512 px) com o fundo magenta. Cada componente de fundo que não toca a borda da imagem está cercado de peças: é uma fresta, um rasgo ou um vão (ou céu entre barras, que é legítimo). O `frestas.py` lança os raios dos pixels logo depois do fim do fundo e mede a largura (pixels × ângulo × distância) e a diferença de profundidade entre as duas bordas. Agrupa por lugar, malhas e cores; a origem no gerador veio de um dump instrumentado de `tri()` (rascunho, o mesmo método do `origem_empate.py`).
   - O `fit()` do visualizador repõe `cam.aspect` na proporção da janela. A primeira varredura saiu achatada (2,31 : 1) e a reprojeção em Python não batia. Achei pelo Raycaster do three.js: os raios de `setFromCamera` não acertavam nada, e os explícitos acertavam. O `PREP` força fov 90 e aspect 1 antes de cada quadro.
   - Testei e descartei: com `frustumCulled = false` em todas as malhas, a contagem de pixels de fundo em cinco vistas foi idêntica (590, 4 328, 213, 9 156 e 73 870).
2. **Chão** (`furos_chao.py`). Raios verticais a cada 5 cm contra as faces horizontais abaixo de 2 m, e os componentes sem chão. Mais os raios abaixo do horizonte de todos os pontos de vista que atravessam o chão do lote sem bater em nada.
3. **Ponto cego da varredura.** Ela ignora o fundo que toca a borda da imagem, justamente os furos grandes, como um cômodo inteiro sem piso. Por isso o item 2 é parte da rotina e não um extra.
4. **Cada caso conferido na foto antes de mudar.** O `foto_ponto` (rascunho) diz quais esferas veem o ponto e recorta cada uma com uma cruz; o `sobrepoe.py` sobrepõe as arestas do modelo. Onde não havia esfera ou a foto não resolvia, a decisão está registrada abaixo.

### O que apareceu e foi corrigido

Os números são dos pontos de vista que viam cada caso no cel54.

| Caso | No modelo | Na foto | Correção |
|---|---|---|---|
| Borda sul do telhado do pavilhão oeste | Em 7,38 em toda a largura; o topo da fachada (ZF_T) desce de 7,38 a 7,08 para leste. Fresta para o céu de 0 a 30 cm (31 pontos) | Esfera 0: céu acima do friso, sem telha | `tel_rib` aceita z em função de u; a borda segue ZF_T |
| Degrau entre as telhas de 7,0 e 6,9 (v −31,95) | Aberto em toda a largura, inclusive junto à claraboia de vidro (11 pontos, 415 componentes) | Nenhuma esfera vê | Rufo vertical de 6,9 a 7,0 |
| Faixa azul 900 × telha de 6,9 | A faixa começava em 7,0: fresta de 10 cm (12 pontos) | Esfera 44: painel encostado | A faixa desce a 6,9 até u 10,55 |
| Telha oeste (7,15) × parede da claraboia (7,28) em u −7,15 | Fresta de 13 cm (26 pontos) | Esferas 45, 47, 48 e 49: fechado | Pano de 7,15 a 7,28 |
| Cobogó leste × pilares | Os painéis medidos param de 7 a 12 cm antes dos pilares (35 pontos) | Esferas 29 e 30: o cobogó encosta | Requadro creme no vão, como já havia na parede norte |
| Forro × viga sob o vidro norte (v −29,6) | O forro chega a 2,78–3,0 e a viga começa em 3,0 | Esferas 8, 9 e 10: fechado | Pano de u 10,1 a 12,55 (veja os erros) |
| Forro inclinado da escada externa em v = LS | Cunha aberta entre a borda do forro e a faixa da verga | Esferas 47 a 49: fechado | Pano até ZPAS |
| Testeira sob a faixa sul do telhado do corredor | Parava em 7,15 sob a faixa de 7,28 | Esfera 48 | Sobe a 7,28 de v −2,05 a −0,25 |
| Parede de 1419 (u −21,1 a −21,0, v −41,7) | Rasgo de 10 cm de lado a lado | Esferas 2, 3 e 4: parede contínua | Tampa de 10 cm |
| Tubos de u −14,4 (z 3,5) | Topo do tubo 1 cm abaixo das peças de 3,55 | — | Tubo a 3,51 |
| **Quina leste do corredor de cima** (u 15,55 a 15,7, v −0,45 a −0,25) | A parede sul do corredor termina em 15,55 e a da escada E2 começa em 15,7. Poço de 15 × 20 cm da laje do patamar (3,37) à faixa do telhado, aberto para o céu (esferas 46 e 13, mais 6 pontos) | Esfera 46, com sobreposição: parede contínua atrás dos tubos | Parede de 3,37 para cima; a face que coincidiria com a ponta da tampa da escada fica de fora |
| **Ponta oeste da faixa sul** (u −14,0 a −13,1) | Sem parede acima da caixa de 6,6, entre a testeira e o começo da parede sul do corredor: a esfera 48 via o céu entre o tubo e a faixa (2 401 raios) | Esfera 48: parede branca em z 6,75 e 7,1 | Parede de 6,6 a 7,28 |

**Chão.** A foto aérea exclui o lote do colégio (u −21,1 a 30,2, v −45,1 a 14), e o chão dele vem só de revestimentos registrados. Onde nada foi registrado não havia chão nenhum:

- 204 m² no térreo do pavilhão oeste (as salas atrás do corredor, que não são células);
- 159 m² no bloco norte, 42,5 m² a leste (u 13,75 a 19,4), 15,7 m² e 9,3 m² em cômodos não vistos;
- 2,5 m² sob a escada E2;
- faixas entre pisos: de u 13,2 a 13,75 junto ao hall (a esfera 6 via o fundo pela porta: 2 082 raios a el −36°; na foto o chão segue além da soleira), de 22,5 a 22,6 (piso da ala leste × asfalto) e de 5,62 a 5,7 (cerâmica × parede: esferas 9 e 14).

No total, **495 624 raios** de pontos de vista atravessavam o chão do lote (esferas 41 sob a porta de enrolar, 39, 14 sob a escada, 10 por uma porta…).

Correções:
- as três faixas foram fechadas no revestimento vizinho;
- entrou um **chão de fundo** no lote (`chao_nao_visto`, cor de cimento suposta, peça registrada como `suposta`). É o último na ordem do `solo()` (z −0,002) e cede a área a todos os revestimentos do nível e às células, então só fica onde não havia nada;
- a cessão e a asserção de `desenha_solo()` passaram a valer para o **mesmo nível desenhado** (NIV), e não só para pares a menos de `SOLO_DZ`. O fundo a −0,002 e o piso do bloco norte a 0,01 estão encadeados no mesmo nível e seriam desenhados no mesmo z, mas ficam a mais de 0,011 um do outro, e um não cederia ao outro. A troca sozinha não mudou a malha (`equivalencia.py` cel56 × cel57a: equivalente).

Depois disso, dos 1 496 pontos de vista, **6 raios** atravessam o chão do lote. Todos cruzam z = 0 exatamente em v −21, logo abaixo do ponto de vista. Testei: 505 mil raios verticais a cada 0,1 mm nessa linha acham chão, então é arredondamento numa aresta compartilhada. No cel57, o mapa de 5 cm (rascunho) dava 2 componentes de uma célula, ambos sobre arestas exatas (u −11,60 e a borda de 1,85 a 4,54); o `furos_chao.py` no cel60 e no cel62 dá 0.

### O que ficou como estava, e por quê

- **Cerca da frente, corrimãos e balaústres da rampa, guarda-corpos, tubos e diagonais da marquise, treliças do ginásio, telas das janelas:** céu entre barras. São a maior parte dos grupos médios (no cel60, a cerca, linha 688, está em 1 552 componentes médios de 107 pontos de vista). Mais 190 sementes que batem em peça: serrilhado de barras de menos de 1 pixel entre 24 e 87 m.
- **Painel azul da rampa** (5 cm acima da superfície, `fa+.05`): na esfera 17 a direção da fresta cai no prédio ao fundo; na esfera 49 o encontro do painel com a mureta tem cerca de 0,4°, abaixo do erro de registro (1 a 2°). Ilegível; não mudei.
- **Pilar de u −19 a −18,66** (para em 2,38 sob a laje de 2,49): só 2 pontos da grade interior veem o vão de 9 cm. Na esfera 17 o pilar chega a uma viga, mas não se lê a altura nem a extensão dela, e a laje só cobre 4 cm do pilar. Aberto, sem fonte.
- **Parede leste do hall** (u 13,2): na esfera 6 os pontos de z = 0 em 13,75 caem na soleira e os de 13,2 dois ladrilhos para dentro, enquanto o topo da porta bate com 13,2. É inconsistência vertical de escala numa foto só, e a regra é não deduzir escala de uma foto. Não mexi na parede; só fechei o chão.
- **Fim do terreno do modelo** (v ≈ 75 ao norte e as bordas da grade): 6,6 milhões de raios dos pontos altos (z 9 a 30) saem por ali. É o limite do modelo, não um furo.

### Erros meus nesta rodada

1. **Varredura achatada** pelo `fit()` do visualizador (acima). A primeira contagem de componentes não mudou com a correção, mas a reprojeção sim.
2. **Ponto cego da borda.** Por um dia a varredura só olhou componentes cercados, e os 204 m² sem piso não apareciam nela. Foi o raio para baixo que os achou.
3. **Pano do forro com empate novo.** O pano entre o forro e a viga (v −29,6) ia de u 9,2 a 12,55. A oeste de 10,1 o forro passa acima de 3,0 e encosta na face da viga, e o pano empatava com ela (22 raios nas esferas 6, 8 e 9, cel55). Agora ele começa onde ZFU = 3,0.
4. **Dois empates criados por correções desta rodada**, achados pela malha interior no cel57:
   - com a borda da telha em ZF_T, a telha chega a 7,0 em v −31,95, no plano do fundo do chapéu vermelho da aleta. O chapéu desce a 6,98;
   - a ponta clara da testeira que subi a 7,28 ficava no plano da testeira escura da faixa (de 7,23 para cima). A ponta para em ZTEL − 0,05.
5. **Filtro de borda no navegador.** Para achar fundo abaixo do horizonte que toca a borda, filtrei "metade de baixo da imagem". Isso pegou o céu nas faces de cima e o horizonte rebaixado dos pontos altos. O critério certo é o do `furos_chao.py`: onde o raio cruzaria z = 0, e se isso é dentro do lote.
6. **Primeira janela da ponta oeste curta demais.** Fechei só de 7,15 a 7,28, e 471 raios da esfera 48 ainda passavam por baixo do pano. A parede desceu a 6,6, o topo da caixa de baixo, que é onde a foto da 48 mostra parede.
7. **Preenchimento da quina leste descido até o chão.** A primeira versão (cel59 e cel60) ia de z = 0 a 7,28 e foi conferida só pelos escapes para o céu, sem o `empates.py`. Abaixo de 3,37, o plano v −0,45 já era a parede do térreo (`qo`, com rodapé e faixa) e a lateral da laje do patamar. A face nova empatava com as duas: 212 raios nas esferas 14, 16, 43 e 45. E a face de −0,25 cobria a parede do corredor de −0,27. Achado pela bateria do cel60; no cel62 a parede começa em 3,37 (FF). As esferas voltaram aos 21 raios do cel54, e os escapes para o céu de todas as esferas (0,25°) são idênticos aos do cel60. Lição: **toda peça nova passa pelo `empates.py` antes do próximo passo**, mesmo a que só fecha um buraco.

### Ferramentas que entraram no repositório

- `furos_chao.py`: o mapa do chão e os raios que atravessam o chão do lote (as duas medidas acima). Sai com código 1 se houver furo; raio isolado de um ponto só numa aresta não conta.
- `frestas_visor.js` e `frestas.py`. O `frestas.py pontos` gera os pontos de vista (em u, v, z e no sistema do three.js). O JS roda no console de uma cópia do visualizador com três ganchos (`window.R`, `CENA`, `TT`). O `frestas.py classifica` mede e agrupa. Validado contra o classificador de rascunho na varredura do cel57: mesmas contagens (30 finas, 1 965 médias; 6 427 com peça dos dois lados contra 6 428, um caso de borda).
- `cena_glb.cena(glb, tudo=True)` inclui vidro e telas, como o visualizador as desenha, e guarda o nome da malha de cada triângulo em `cena_glb.NOME`. O padrão não muda.

### Resultado (cel54 → cel62, o modelo instalado; `modelo_patio.glb?v=20261214c`)

| Medida | cel54 | cel62 |
|---|---|---|
| Empates nas esferas e centros (0,5°) | 21 | 21 (mesma lista) |
| Empates de dentro, 1 294 pontos (1°) | 299 | 295 |
| Empates de fora, 120 pontos (0,5°) | 10 | 6 |
| Componentes sem chão no lote (5 cm) | 204 m², 159 m², 42,5 m² e outros (medido no cel56, antes do chão de fundo) | 0 |
| Raios que atravessam o chão do lote (1 496 pontos, 0,5°) | 495 624 | 6 (aresta em v −21) |
| Componentes de fundo cercados no visualizador (cel60) | 27 618 | 26 399 |
| Frestas finas (< 3 cm) | 164 | 24 |
| Frestas médias (3 a 30 cm) | 2 151 | 1 957 |
| Células de 0,5 m com fresta | 478 | 393 (cel57 → cel60: só saíram células, nenhuma nova) |
| Verso das fotos visível (4 056 pontos) | 0 | 0 |
| Intrusão: parede, laje | 0, 0 | 0, 0 |
| `testa_modelo.py` | base | igual |
| Caminhada | 0 falhas | 0 falhas |

Conferências feitas no cel62:
- **`aprofunda.py` do cel60 para o cel62:** 0 raios.
- **`aprofunda.py` do cel54 para o cel62:** 399 raios em dois grupos, os dois planejados:
  - os tubos da pérgola, 1 cm mais altos, vistos de baixo pelas esferas 2 a 5. Os 5 raios que passam a escapar no tubo de u −14,4 estão na borda de cima dele, e os vizinhos já escapavam no cel54;
  - a borda do telhado sul vista da esfera 0, que agora deixa ver o céu acima do friso, como na foto.
- **`compara_visivel.py`:** 63 585 raios mudaram. 30 998 são do telhado sul, 14 276 dos tubos, 2 455 da faixa de 13,2 e 1 220 da tampa de 1419. Os outros 14 636 são, um a um:
  - chão novo onde o raio escapava;
  - raios que antes batiam abaixo de z = 0 pelo furo;
  - os panos fechados (v −29,6, faixa 900, claraboia, testeira, cunha do forro e cobogó leste);
  - a quina leste e a ponta oeste.
- **As duas mudanças que pediam foto:**
  - esfera 47, 238 raios na quina leste: a foto mostra parede contínua à esquerda da porta azul, onde o cel54 tinha uma fenda escura;
  - esfera 49, 249 raios na peça da ponta oeste vista de baixo: a cruz cai numa área clara abaixo da borda do arco; as esferas 46, 12 e 48 mostram parede no ponto.
- **`confere_solo.py`:** a tira de borda do verso de uma foto em (14,35; −29,8; 0,001) passou de "degrau na borda do mosaico" para "objeto 1 mm acima do chão", porque agora há chão além dela. É o mesmo caso da tira de (15,455; −2,819), que já estava na lista, e as duas ficam atrás da foto.
- **Auditoria (21 esferas, contra o cel52):**
  - mediana igual em 19;
  - a esfera 6 melhora um degrau (0,59 → 0,516);
  - a esfera 8 piora um degrau (0,837 → 0,86). O único trecho que ela vê mudar é o caimento do telhado sul, acima da parede da sala, e a foto mostra ali o forro de PVC, sem detalhe que decida;
  - o p90 sobe até 0,08 nas esferas 0, 3, 5, 9 e 46.
- **Chrome:** o cel62 instalado (o GLB servido tem o tamanho do build). Vistas da quina das esferas 14 (térreo: parede e rodapé originais) e 46 (andar de cima: parede contínua atrás dos tubos, sem fundo).
- **O cel61** (só comentários a mais que o cel60) é equivalente ao cel60 (`equivalencia.py`, diferença 0), e as peças são iguais.

## Fotoconsistência entre esferas e o que ela achou (14/12/2026)

O usuário pediu para continuar com outros métodos ou os mesmos, achar o que está gerado errado e corrigir, com documentação rigorosa. As conferências que havia medem onde as linhas caem (auditoria, sobreposição) ou a malha por dentro (empates, frestas, chão). **Nenhuma perguntava se a superfície que o modelo põe num ponto é a que as fotos veem ali.** Uma faixa de piso 0,6 m fora do lugar, um tapete 2 m ao sul ou uma veneziana meio metro alta não criam aresta nova nem empate, e passavam.

### Métodos novos

1. **`fotoconsistencia.py`.** Para cada uma das 60 esferas, um raio a cada 0,3° que bate no modelo leva a cor da foto naquela direção, já com a inclinação da esfera. Os pontos atingidos se juntam em células de 0,3 m.
   - **Amostra segura.** O registro erra 1 a 2°, e perto de uma aresta a foto mostra a cor do vizinho. Por isso só entram raios em que, numa janela de ±2°:
     - o modelo é uniforme: o mesmo plano e a mesma cor;
     - a foto é uniforme: desvio de L* abaixo de 6 e de a*, b* abaixo de 4.
   - **O que fica de fora:**
     - raios rasantes (|cos| < 0,3);
     - distância acima de 20 m;
     - el abaixo de −60° (o tripé);
     - vidro e telas, que o visualizador desenha transparentes.
   - **Duas medidas:**
     - **A, esferas que discordam:** numa célula vista por duas esferas, a diferença de croma (a*, b*) entre as medianas passa de 15;
     - **B, modelo que discorda:** as esferas concordam entre si (a menos de 8) e o croma do modelo fica a mais de 15 delas.
   - Os pisos com textura e as superfícies com foto ficam fora de B, porque a cor de vértice deles não é a que se vê.
   - **A chave da célula** é a célula 3D, o eixo e o lado da face, e a peça atingida (plano e cor). A peça entrou na chave nesta rodada, depois de um falso positivo (veja os erros).
2. **`triagem_fc.py`.** Gera uma prancha por grupo: duas esferas que o veem, cada uma com a foto e o modelo na mesma janela de nível e uma cruz no centro do grupo. **Todo grupo é olhado.** A ferramenta não tem código de falha, porque a maior parte do que ela acha é luz.
3. **`orto_piso.py`.** Faz a ortofoto de um plano horizontal pelas fotos: em cada ponto, a esfera mais próxima que o vê sem obstáculo no modelo. Desenha em verde as bordas de cor do modelo visto de cima e põe o modelo ao lado, na mesma moldura, com grade de 1 m. Mede bordas de faixas e pisos em metros, por esfera.
4. **`ret_modelo.py`.** Desenha o modelo na moldura exata do `retifica_plano.py`: plano vertical v constante, em u e z. A elevação retificada da foto e a do modelo ficam lado a lado, com a mesma escala e a mesma paralaxe.

### Triagem

Na base (cel62, versão final da ferramenta): 55 027 células com amostra segura, das quais 6 324 são vistas por duas esferas ou mais.

- **A:** 837 células em 122 grupos.
- **B:** 9 075 células em 608 grupos.

Olhei em prancha os 40 maiores grupos de A (0 a 39) e 18 grupos de B entre os 48 maiores (3, 4, 5, 7, 9, 12, 14, 16, 19, 20, 21, 24, 28, 34, 36, 44, 46 e 47), e nos recortes onde havia dúvida. Quase tudo é falso positivo, nas classes abaixo.

- **Luz.**
  - Lâmpada quente no salão (esferas 23 e 24): a tela branca de projeção lê (1; 0,8; 0,53), o mesmo croma do forro. Também no auditório e no laboratório.
  - Luz do dia azulada na parede da esfera 39.
  - Reflexo das paredes amarelas no corredor amarelo (esfera 16).
  - Sol e reflexo em piso encerado.
  - A esfera 57, pela porta de vidro do laboratório, é luz.
- **LED lilás na esfera 27.** Uma fonte só; a cor não mudou.
- **Tinta gasta:** piso do corredor oeste de v 43 a 52 (esfera 38).
- **Objetos não modelados (etapa 4):** o quadro na parede da esfera 42, vasos e carrinhos.
- **Madeira do palco** (esferas 44 e 19): o modelo está certo.

**O que era erro de verdade está na seção seguinte.** Uma regra valeu para todos os casos: **a cor de uma foto só não muda nada**. Só mudei o que tinha a borda medida em duas esferas, ou a peça conferida uma a uma.

### O que apareceu e foi corrigido

| Caso | No modelo | Nas fotos | Correção |
|---|---|---|---|
| **Faixa vermelha da passagem oeste**, de v −4,3 a 15,6 (grupos B 9 e 21) | u −17,35 a −16,3. O texto do registro dizia que se adotara o meio entre as esferas 5 e 17, mas o código seguia a 17 | Perfis transversais do chão e ortofoto do plano z = 0. Borda leste em −15,66 a −15,69 na esfera 22 (v 6,5 a 12,5) e em −15,72 a −15,77 na 17 (v 1,5 a 2,5); borda oeste em −17,16 a −17,21 e −17,1. Uma faixa vermelho-escura de 0,2 m a oeste (−17,35 a −17,17) aparece no mesmo lugar visto de 1,5 m e de 3,6 m: está no plano do chão. Canaleta ou pintura em sombra é ilegível. O −17,35 antigo era a borda de fora dessa faixa | Faixa de −17,17 a −15,70 e faixa escura de −17,35 a −17,17. Poses das esferas 17 e 22 inalteradas desde 03/11 |
| **Piso cinza da passagem** | Cinza de v −4,3 a 14 e de u −15,5 a −13 | Cinza só no vão do portão (v −4,3 a −0,4). Ao norte, piso azul gasto de −15,7 até a parede (u −14,7) e até a escada azul | Cinza só no portão. A leste da parede de −14,7 (recinto não visto) o cinza fica |
| **Veneziana azul do hall** (esfera 52; grupo B 47) | De 1,02 a 2,03 m acima do piso; o topo era a altura da câmera (el 0). Na sobreposição da auditoria a base da parede coincidia e a veneziana saía uns 7° acima | Base em el −23,3/−26,9/−28,6 nos rumos −43,1/−30/−15,7, a 3,74/3,08/2,65 m da parede: 0,42/0,47/0,59 m. Topo em el −6,8/−6,7/−7,3: 1,58/1,67/1,69 m | `VH_Z0` 0,5 (incerteza 0,07) e `VH_Z1` 1,65, em `medidas.csv` |
| **Tatames** (grupo B 16) | Cores do xadrez trocadas | Pelo centro de cada peça: a esfera 36 (colunas 0 a 7) e a 35 (colunas 8 a 11) dão azul onde i + j é par, nas 48 peças que veem. A coluna junto ao bloco amarelo (i = 12) é toda preta (esfera 35, as 4 fileiras) | Azul onde i + j é par, e a última coluna preta |
| **Quadrado sob o extintor do corredor norte** (piso de cima) | 0,45 × 0,5 m (vermelho 0,29 × 0,34), sem medida registrada | Esfera 41, a 1 m: 0,93 × 0,88 m, vermelho 0,62 × 0,58. Esfera 43, a 4 m: 1,13 m em v | 0,93 × 0,88 m pela 41 |
| **Tapete do térreo e ponta do banco leste** | Tapete em u 13,35 a 14,2 e v −6,4 a −5,7, pelo registro "el −18 a −26" na esfera 14: 2 m ao sul, em parte sob a parede leste do pátio, onde nenhuma esfera o via. Ponta sul do banco de pastilha (u 13,65 a 14,25) em v −3,75 | **Ponta do banco:** a base da face da ponta, de frente na esfera 14 a 2,9 m, fica em el −31,2 e az −73,9: v −4,58. A esfera 13 vê a ponta em az 40,4 (v −4,6) e a 16 em az 160,6 (v −4,43). A 12 olha ao longo do banco (0,8° de az por 0,55 m) e não decide. **Tapete:** logo ao sul da ponta. No chão retificado da 14, amarelo em u 13,03–13,98 e v −4,60 a −3,68, vermelho em u 13,20–13,78 e v −4,45 a −3,83. A 16 dá o amarelo de −4,45 a −3,53 em v (a menos de 0,15 m) | Banco até −4,55. Tapete pela 14, de u 13,03 a 13,98 e de v −4,55 a −3,68 (vermelho de 13,2 a 13,78 e de −4,45 a −3,83). A primeira correção estava errada (veja os erros) |
| **Fachada do bloco norte, mezanino** (plano v −24,9) | A parede branca parava em TB = 5,85, que é o forro das salas. A faixa azul ia de 5,8 a 7,1 (lido "el 20,7 a 26,5" na esfera 13, mas os 20,7° são a borda de cima da parede). As janelas `jan_N1`/`jan_N2` iam de 4,14 a 5,32, com a travessa a 62% | Elevação retificada pelas esferas 13 e 12 (11,2 e 16 m) contra o `ret_modelo.py` na mesma moldura. Parede até 6,18/6,22. Base da faixa em 6,58/6,60 no plano da parede, o que dá 6,36/6,42 na faixa, 0,5 m à frente; topo em 7,44/7,40 no plano, 7,19 na faixa. Caixilho de 4,48/4,49 a 5,63/5,66, travessas em 4,87–4,91 e 5,27–5,40 (5,31–5,43 na 12). O modelo tomava as duas travessas pelo meio e pelo topo. Em u, a 13 confere; a 12 fica 0,5 m deslocada, como no rumo dela | Parede até 6,2 com oclusor. Forro do beiral em 6,2 e aba escura até a faixa. Faixa de 6,39 a 7,1 (topo mantido). Janelas de 4,53 a 5,59, travessa em 5,33 e segunda travessa em 4,875–4,905. A laje das salas e o forro do corredor norte cedem a faixa da parede nova (VB − 0,2), para não empatar |

**Conferido depois nas outras esferas** (elevações das esferas 43, 10 e 47 contra o cel64):

- a esfera 43 (mezanino, 4,5 m) e a 47 mostram o forro escuro do beiral sob a faixa e as janelas com duas travessas, coerentes com o modelo na mesma moldura. É uma comparação visual, sem medida nova;
- a 10 mostra a faixa e o forro do beiral, cortados pela treliça.

### O que ficou como estava, e por quê

- **Faixa ao sul do portão vista pela esfera 5.** A 5 lê −18,1 a −16,7 de v −42 a −34; a 17 lê −17,4 a −15,6 (−17,3 a −15,6 de v −10 a −4). São 0,7 m de diferença e não há terceira esfera ali. **Em aberto.**
- **Porta de vidro no pé dos degraus do hall (esfera 52).** Tem bandeira de vidro: o topo do marco fica em el +3,2 e o da folha em el −2,5, de az −56,8 a −47. A inclinação da linha de base não fecha nem com o plano u = −11,45 (de frente para leste, como está no modelo) nem com o da parede norte. A esfera 53 não vê a porta: a janela de veneziana dela fica na parede de u −11,6, de v 10,2 a 11,8, e é outro objeto. `ALT_PORTA` continua 2,1, suposta. **Em aberto.** O texto do registro `degraus_hall_52` dizia que a porta "não foi modelada", e ela está no código desde que se mediram `PV_V0` e `PV_V1`; o texto foi corrigido.
- **Forro da passagem oeste visto pela esfera 22** (u −17,8 a −14,8, v 7,6 a 10,7, z 3, 101 células). Na foto é ondulado, com nervuras e uma viga, bege (0,86; 0,66; 0,46). No modelo é liso e cinza (0,65; 0,63; 0,56). Só a 22 o vê. **Em aberto:** falta uma segunda esfera para a cor e para a forma.
- **Os outros grupos da passagem oeste:**
  - sombra funda com vasos ao pé da parede oeste, na esfera 17 (u −18,8 a −17,6, v −2,5 a 1,6). Na sombra a foto dá (0,01; 0,14; 0,18), azul-escuro; os vasos são objetos da etapa 4;
  - mancha de sol no piso, na esfera 22 (u −19,1 a −17,6, v 9,8 a 13,3). Na foto: (0,88; 0,81; 0,64) ao sol e (0,20; 0,38; 0,47) na sombra ao lado.
- **Os 18 raios da esfera 10 que passam a escapar** (el 21,25°, az 95,5 a 100). Eles batiam na faixa velha, baixa. Agora passam por baixo do forro novo do beiral e saem pela abertura de luz registrada (`abertura_luz`, medida): uma fresta clara entre o telhado do corredor (z 7,28) e a cortina ondulada (8,1), que o modelo pinta de branco (`BRILHO`) até 8,3. Acima disso vê-se o céu, que é o que a abertura deixa ver. Na foto da 10 há uma linha clara no mesmo lugar, que continua à direita até a faixa: a faixa velha tapava esse trecho. Não é furo novo.
- **Nuvem de pontos (`nuvem_lg.py $O/lg/m`) no cel62:**
  - 9 786 pontos, distância mediana 0,14 m, p75 0,40, p90 0,70, 28,0% acima de 0,35 m;
  - 9 blocos de 15 pontos ou mais (o último registro no diário: 9 672 pontos, mediana 0,17 e 12 blocos);
  - os blocos são reflexos sob o piso perto de u −6, catracas e plantas da entrada, e a parede leste;
  - o bloco de u 3,1 a 4,1, v −26, z 4,6 a 5,2 (pares 12-13) é o interior visto pelas janelas do mezanino. Foi ele que levou à elevação da fachada.
- **Auditoria das 60 esferas no cel62.** Quatro esferas têm um setor acima de 5°:
  - esfera 8, az 120 a 150: 5,37;
  - esfera 12, az −150 a −120: 5,5;
  - esferas 33 e 56: paredes de azulejo ou lisas junto à câmera, iguais em todas as auditorias anteriores.

  Nenhuma é nova.

### Erros meus nesta rodada

1. **Código engolido por comentário, de novo.** Na troca da linha da faixa azul do mezanino, o comentário novo ficou no meio da linha e engoliu a tampa de cima da faixa e o oclusor (`;caixa(FU0,FU1,VB-.2,FV,FZ1,FZ1+.03,…);ocl(…)`). Achei relendo o `git diff` antes de a bateria do cel64 chegar ao lint. O lint do `testa_modelo.py` teria marcado (conferi a expressão na linha errada). O cel64 foi descartado, e o cel65 é o build corrigido. Já tinha acontecido em 11/11, 08/12 e 10/12. A lição: ao substituir o meio de uma linha longa o comentário vai no fim da linha, nunca no fim do trecho substituído.
2. **Célula de duas cores na fotoconsistência.** Na primeira versão, a cor do modelo de uma célula era a da primeira amostra. Na borda de duas cores, a célula misturava amostras das duas: a faixa vermelha, já no lugar certo no cel63, ainda dava 88 células de "foto vermelha × modelo azul" (esfera 17). A ortofoto da 17 mostrou a borda da faixa da foto em −15,7, igual à do modelo. Agora a peça atingida faz parte da chave da célula.
3. **Números de duas versões da ferramenta.** Nas minhas notas, a base tinha 837 grupos A e 9 022 células B, mas o arquivo da base dizia 1 100 e 8 899: eram duas versões da ferramenta (antes e depois de separar o lado da face). Rodei de novo a base e o build final com a versão final, e só esses números entram aqui.
4. **Caminho da nuvem.** Rodei o `nuvem_lg.py` com `$O/lg`, que não tem os `m*-*.npz`. O certo é `$O/lg/m`.
5. **Tapete pela média de três esferas, encaixado num banco errado.** A primeira correção (cel63 a cel65) pegou a média das leituras das esferas 14, 16 e 12 (u 12,84 a 13,62) e pôs a borda leste no banco do modelo. Duas falhas:
   - a média misturou direções boas e ruins: u é radial para a 16, e a 12, a 7,6 m, já tinha 0,5 m de deslocamento em u na fachada do mezanino;
   - o banco do modelo terminava 0,8 m ao sul do real, e por isso encaixei o tapete ao lado dele em vez de na frente da ponta.

   A sobreposição verde da auditoria do cel65 mostrou o contorno do tapete 7° fora na esfera 14, e a mediana dela piorou um degrau (0,688 → 0,739). Lição: cada medida vem da esfera em que aquela direção é tangencial e próxima, e uma peça vizinha do modelo não serve de referência sem ser medida também.
6. **Leitura da faixa numa ortofoto reduzida.** A primeira leitura das bordas veio de uma imagem reduzida e errava a borda leste. Os perfis linha a linha, em resolução cheia, corrigiram.

### Ferramentas que entraram no repositório

`fotoconsistencia.py`, `triagem_fc.py`, `orto_piso.py` e `ret_modelo.py`. As três últimas eram rascunho e passaram a receber `$O` como argumento. A saída do `ret_modelo.py` do repositório é idêntica, byte a byte, à do rascunho que deu as medidas.

### Resultado (cel62 → cel68, o modelo instalado; `modelo_patio.glb?v=20261214e`)

| Medida | cel62 | cel68 |
|---|---|---|
| Empates nas esferas e centros (0,5°) | 21 | 21 (mesma lista; conferido também no cel63, antes da fachada) |
| Empates de dentro, 1 294 pontos (1°) | 295 | 295 (lista idêntica) |
| Empates de fora, 120 pontos (0,5°) | 6 | 6 (lista idêntica) |
| Componentes sem chão no lote (5 cm) | 0 | 0 |
| Raios que atravessam o chão do lote (1 496 pontos) | 6 (aresta em v −21) | os mesmos 6 |
| Verso das fotos visível (4 056 pontos) | 0 | 0 |
| Intrusão: parede, laje | 0, 0 | 0, 0 |
| `testa_modelo.py` (com o lint de código anulado) | base | igual; código anulado 0 |
| Caminhada | 0 falhas | 62 ok, 0 falhas |
| Fotoconsistência A (células, grupos) | 837, 122 | 840, 123 |
| Fotoconsistência B (células, grupos) | 9 075, 608 | 8 966, 600 |
| Nuvem: pontos, mediana, fora | 9 786; 0,14 m; 28,0% | 9 786; 0,14 m; 27,9% (os mesmos 9 blocos) |

Na fotoconsistência saíram da lista de B quatro grupos:

- a faixa vermelha vista pela 22 (165 células) e pela 17 (94);
- os tatames (100);
- o trecho de v −7,3 a −2,5 visto pela 17 (66: o azul da foto onde o modelo tinha a faixa).

Os grupos novos da lista são as mesmas células, reagrupadas sem a faixa, e foram olhados em prancha:

- piso gasto e escuro sob a escada azul (esfera 22);
- faixa na sombra e faixa ao sol (esfera 17), com as bordas coincidindo;
- luz quente da esfera 34, que já existia abaixo do corte dos 40 maiores.

O único grupo A que mudou é o da base da fachada do mezanino (6 → 7 células: a parede sob a janela desceu): luz e sombra entre as esferas 13 e 44.

**Auditoria das 12 esferas que veem o que mudou** (cel62 → cel68):

- a mediana não piora em nenhuma;
- melhoram a esfera 17 (1,181 → 1,083; p90 5,1 → 4,92) e a 22 (0,665 → 0,59);
- o setor do tapete na 14 cai 0,35 (a fração abaixo de 1° vai de 0,573 a 0,582), e os setores do quadrado na 41 caem 0,86 e 2,8;
- o maior aumento é de 0,2 num setor da 17 (az −60 a −30).

**`compara_visivel.py`:**

- cel62 → cel63: 26 esferas com diferença, todas nas cinco zonas editadas (conferido por script);
- cel63 → cel68: 102 563 raios em 20 esferas, 93 906 na fachada do mezanino e 8 657 no banco e no tapete, nenhum fora dessas zonas.

**`aprofunda.py`:**

- cel62 → cel63: 0 raios;
- cel63 → cel68: 16 370 raios em 1 620 células. Os grupos são:
  - a faixa e o forro do beiral (13 761, incluindo os 18 da abertura de luz acima);
  - a ponta do banco (1 273);
  - a base e o topo das janelas e a travessa fina (o resto, de 0,05 a 0,15 m, até o vidro ou a parede);
- cel54 → cel68: os mesmos grupos mais os da rodada anterior.

As pontas da faixa e o forro foram conferidos nas esferas 43 e 13, foto ao lado do cel63 e do cel68: o cel68 coincide, o cel63 não.

**Chrome** (visualizador com `?v=20261214d` e depois `?v=20261214e`, conferido pelo tamanho do GLB servido):

- fachada do mezanino de frente (esfera 13), de baixo (mezanino) e de cima;
- passagem oeste pelas esferas 17 e 22;
- veneziana do hall;
- tatames pelas esferas 36 e 35;
- quadrado sob o extintor;
- tapete e banco pelas esferas 14 e 16 e de cima.

**Não refeito nesta rodada:** a varredura de frestas no visualizador (`frestas_visor.js`). As mudanças são locais, e o que ela acharia nelas aparece no `aprofunda.py` e no rastreio dos raios que passam a escapar (acima). A última varredura completa é a do cel60.

## As faixas de cor das paredes dos corredores e a triagem do cel68 (14 a 20/12/2026)

O usuário pediu para continuar com rigor e documentação rigorosa. Esta rodada fez três coisas:

1. Terminou a triagem da fotoconsistência do cel68.
2. Achou, por ela, um erro de cor que valia para quase todos os corredores: o dado e a faixa alta.
3. Mediu essas faixas por um método novo, a cor **relativa**.

### Triagem do cel68

**Grupos B (modelo × fotos):** olhei os 40 maiores em prancha. Quase todos são luz, piso gasto ou vidro.

| Grupo | O que é | Decisão |
|---|---|---|
| 37 | Dado do corredor de cima escuro demais | **Corrigido** (seção seguinte) |
| 36 | Vidro | A ferramenta exclui o vidro do rastreio de raios, por isso a face de trás vira grupo |
| 30 | Cadeiras na frente da parede | Mobiliário, etapa 4 |
| 35 | Face de dentro do parapeito: azulejo branco, o bege é luz refletida | Sem mudança. Medi as faces de dentro com um rascunho (`parap_cor.py`): saem mais escuras e com croma incoerente entre as esferas |
| 13, 25, 27 e 21 | Forro rosa (mediana 0,66; 0,45; 0,62) e forro laranja | Só a esfera 27 vê. Uma fonte só, sem mudança |
| 29 | Amarelo na parede da passagem W | Luz: a esfera 26 vê a mesma parede cinza. As janelas não têm as grades decoradas da foto, e a posição delas fica entre as leituras das esferas 22 e 17 |
| 17 | Porta corta-fogo | Aberta na 20 e fechada na 21, já registrado |
| 26 | Vista oblíqua | Sem mudança |

**Grupos A (esfera × esfera):** olhei os 20 maiores. São luz, vidro, a porta fechada na 21 e o vidro escuro diagonal do foyer, que o modelo desenha transparente.

O grupo A 13 ficou para olhar em ortofoto (`orto_piso.py` pelas esferas 27, 28 e 32). É uma mancha bege no chão perto de (−15,2; 30,1), e as duas esferas a põem em lugares diferentes:

- **Esfera 28:** vê um avental de granilite bege diante da soleira da sala das mesas, de v 29,55 a 31 e até u −15,73.
- **Esfera 32:** no mesmo ponto vê chão azul. Junto à parede há só uma tira clara, estreita e rasante.
- **Pilar com a placa de saída:** a 28 põe a quina dele em (−15,73; 31,0), e a 32 cerca de 0,8 m a leste.

As duas fontes discordam, então o modelo fica como está (azul, com o bege a partir de v 31, como a 32 vê). Registrado em aberto.

### Método novo: `faixas_cor.py`, a cor relativa das faixas

Ao conferir o grupo B 37, vi de onde vinham as cores das faixas. O dado (0,62; 0,59; 0,55) e a faixa alta (0,66; 0,64; 0,58) vinham da **esfera 10 em valor absoluto**: mediana de 0,53 a 0,66 numa parede à sombra, a mais de 20 m. Valiam para todas as paredes de corredor.

O valor absoluto não serve. O mesmo branco sai 0,5 numa parede à sombra e 0,85 noutra ao sol. O que a foto mede bem é a **razão** foto(faixa)/foto(parede) na mesma esfera e no mesmo trecho de 1 m, sob a mesma luz e a mesma exposição.

`faixas_cor.py GLB $O esferas [dmax]` faz isso:

1. Raios a cada 0,3° que batem em faces verticais (|nz| < 0,1) a até dmax (8 m).
2. Classe pela altura acima do piso do andar: dado de 0,10 a 0,95; parede de 1,15 a 2,25; faixa alta de 2,48 a 2,90 (só no térreo).
3. Filtro de família: só entram faces cuja cor é um múltiplo (fator 0,8 a 1,05, o sombreamento do gerador) de uma cor de parede, com resíduo abaixo de 0,015.
4. Grupos por esfera, plano (eixo e coordenada a 0,1 m), trecho de 1 m e andar. Para cada grupo, a razão da foto e a do modelo.

**Regra de leitura:** uma faixa só é real se o perfil vertical retificado mostrar uma borda nítida na altura dela. Mudança gradual de tom é luz.

Um rascunho (`agrega_faixas.py`) junta a saída por plano:

- entram as esferas com 3 trechos ou mais;
- é marcado o plano em que |razão da foto − razão do modelo| passa de 0,06.

### O que a razão mostrou, parede por parede

| Parede | Esferas | Medido | Modelo até o cel68 | Modelo no cel70 |
|---|---|---|---|---|
| **Térreo S** (v −0,45) | 14, 15, 16 e 18 | Dado: borda de 5 a 6% em 1,0 a 1,1 m, razão 0,92 a 0,96. Faixa alta: **nenhuma borda** em 2,38; o tom só esquenta aos poucos rumo ao forro | Dado 0,72, faixa alta 0,77 | Dado = parede × 0,94; sem faixa alta |
| **Pilares do térreo** (v −3,5) | 14, 15 e 16 | Razão do dado (0,98; 0,97; 0,90) | Dado 0,72 | Parede × 0,94, como a S |
| **Térreo E** (u 14,0 e 14,5) | 9, 10, 12, 14 e 16 | Dado: borda em 0,95 a 1,05, razão (0,84 a 0,90; 0,85 a 0,87; 0,80 a 0,83). Faixa alta: borda em 2,35 a 2,55 nas esferas 10 e 12, razão (0,84 a 0,86; 0,82 a 0,85; 0,79 a 0,82) | Dado 0,72, faixa alta 0,77 | Dado = parede × (0,87; 0,86; 0,815); faixa alta = parede × (0,85; 0,835; 0,80) |
| **Térreo W** | nenhuma de perto | — | Dado 0,72, faixa alta 0,77 | Igual à E, por simetria (**inferida**) |
| **Andar de cima S** (v 0,0 e −0,5) | 46, 47, 48 e 49 | Dado com borda nítida entre 4,32 e 4,42 (0,95 a 1,05 acima do piso), razão (0,90 a 0,92; 0,86 a 0,90; 0,80 a 0,82): mais quente que a parede | Dado 0,72 | Dado = parede × (0,915; 0,86; 0,815) |
| **Andar de cima E e W** (u 15,5 e −7,0) | 44 e 46; 41, 43, 45 e 48 | Razão do dado (0,90 a 0,92; 0,91 a 0,92; 0,90 a 0,94), **neutra**. A 46 e a 48 veem a S mais quente que a E/W na mesma foto | Dado 0,72 | Dado = parede × 0,915 |
| **Recuo de espera** (v −39) | 6 e 7 | Razão 0,62 a 0,72 | Dado escuro 0,72 | Sem mudança: a razão o confirma |
| **u 5,5 (térreo)** | 9 | Borda nítida em 0,85 a 0,95, razão 0,70, num perfil quase perpendicular | Dado escuro | Sem mudança (veja abaixo) |

A tabela de cores fica em `FAIXA` (`modelo_patio.py`, por andar e lado), com cada razão aplicada sobre a cor da parede (0,86; 0,85; 0,84). Os pilares P1 a P3 usam `dado_t`, a razão da parede S. As outras paredes com dado continuam com o dado escuro (0,62; 0,59; 0,55): portaria, blocos da entrada e fachada leste. Nenhuma esfera as vê de perto com parede lisa acima, e a razão só as confirma no recuo de espera e em u 5,5.

**cel69 → cel70.**

- **cel69** aplicou a primeira leitura: sem faixa alta e com o dado quente do andar de cima em todas as paredes.
- **A rodada da `faixas_cor` no prédio inteiro mostrou o exagero** (veja os erros): a parede E do térreo tem faixa alta, e o dado de cima nas alas E e W é neutro.
- **cel70** é a versão por parede.

Nos dois casos a geometria é idêntica à do cel68 (349 721 triângulos, os mesmos nomes de malha). Mudam de cor 1 032 triângulos, 343,8 m²: 219,7 no térreo e 124,1 no andar de cima.

### O que ficou como estava, e por quê

- **Dado de u 5,5 (térreo).** A primeira passada dizia que não havia dado escuro ali. As esferas 6 e 7 davam razão perto de 1, mas a 7 vê a parede de lado e a 6 a vê através do vidro. O perfil quase perpendicular da 9 mostra a borda nítida em 0,85 a 0,95 e razão 0,70. Ficou o dado escuro.
- **Altura do dado em u 5,62, no andar de cima.** A esfera 9 dá cerca de 0,9 m; o modelo usa 1,05. Uma esfera só: em aberto.
- **Hidrantes, cano vermelho e quadrados vermelhos** na parede u −8,0 do corredor de cima da ala W. As esferas 54 e 56 põem a caixa em v 31,5 a 32,1 e em v 30,1 a 30,8. As duas visadas são rasantes, com linhas de visada quase paralelas, e não fecham: não modelado, em aberto.
- **Deslocamento local da esfera 47.** Na 47, as portas M_S15 e M_S16 aparecem 0,15 a 0,3 m a leste do modelo. Três fontes confirmam o modelo:
  - a esfera 50, que vê as portas de dentro: 3,30, 4,20 e 5,14, contra 3,32, 4,16 e 5,18 no modelo;
  - as esferas 13 e 10 (`vaos.csv`);
  - a média das esferas 46 e 48.

  O erro é local da 47; a auditoria dela dá du 0. Sem mudança.
- **Sinais restantes da `faixas_cor` no cel70** (28 planos marcados, todos em paredes que o cel70 não tocou):
  - **v 35,7, térreo (esferas 31 e 32):** razão do dado 0,74 na 31 e 0,29 na 32. São três mesas com capa preta encostadas na parede, que é de azulejo branco do chão ao forro. Objetos, etapa 4;
  - **u −15, térreo (22, 25, 26, 27, 28, 32 e 38):** faixa de baixo cerca de 10% mais clara. As esferas 22, 25 e 27 dão de 0,94 a 1,03; só a 26 varia de 1,03 a 1,2, com trechos em que a "parede" é um objeto escuro. Sem borda, sem faixa;
  - **u −14,5, andar de cima:** móveis da sala de música;
  - **u −8,0, andar de cima:** visadas rasantes num corredor estreito; não se vê linha de faixa;
  - **os demais** são janelas, vidro, portas e luz dentro do trecho de 1 m (razões de 0,3 a 1,9, que nenhuma tinta dá).
  - **esfera 53**, que ficou fora da bateria por omissão minha, sem motivo registrado. Rodada à parte no cel70: 4 planos. O único com mais de 2 trechos é u −18,4,
    andar de cima (14 trechos): razão da foto 0,88 contra 0,95 no modelo, Δ −0,07. É uma esfera só, numa parede que o cel70 não tocou: sem mudança.
- **Junção parede–forro do térreo S, revelada pela cor nova.** Com a faixa alta (0,66) encostada no forro (0,62), o Canny da auditoria não via a junção. Com a parede clara até o forro, ela passa a contar, e nas esferas 14 e 15 a linha verde cai alguns graus abaixo da borda que o Canny acha na foto. Medi o perfil vertical da foto na perpendicular de cada esfera, no plano v −0,45 (rascunho `perfil_z.py`):

  | Esfera | Distância | Perfil |
  |---|---|---|
  | 14 | 1,38 m | Transição de 2,84 a 3,16 |
  | 15 | 2,09 m | Transição de 2,72 a 3,24 |
  | 16 | 1,93 m | Parede até 2,96, forro a partir de 3,04 |

  Nas três a transição é gradual e centrada em cerca de 3,0 m, que é o forro do modelo (`FOR=3.0`). A auditoria piora porque o Canny acha a borda de uma transição suave em pontos diferentes, não por erro de forma. Sem mudança.

### Erros meus nesta rodada

1. **`ret_modelo.py` lia todo plano como v.** Com `u=VAL`, ele desenhava o modelo no plano v = VAL. Por alguns minutos isso sugeriu que faltavam as portas e janelas do corredor N. Corrigido: ele aceita `u=` e `v=`, e a saída para `v=` é idêntica, byte a byte, à de antes (`cmp`).
2. **Chave de ponto flutuante na `faixas_cor`.** As chaves de cor misturavam float32 e float e nunca casavam. Passaram a ser inteiros em centésimos.
3. **Limite do andar na `faixas_cor`.** O andar de cima era z > 2,9; o certo é o piso de cima menos 0,05 (FF − 0,05).
4. **Classe pela cor exata.** Com o cel69, o dado do térreo (parede × 0,94) ficou indistinguível de parede sombreada, e a faixa alta tinha virado parede. A classe passou a ser pela altura, com o filtro de família.
5. **Correção generalizada antes da medida completa.** O cel69 tirou a faixa alta de todo o térreo e pôs o dado quente do andar de cima em todas as alas, com base nas paredes S. A rodada no prédio inteiro mostrou a borda da faixa alta na parede E (esferas 10 e 12) e o dado neutro nas alas E e W. Corrigido por parede no cel70. **Lição:** uma razão medida numa parede não vale para outra sem medir a outra.
6. **Família incompleta na `faixas_cor`.** Rodei a bateria do cel70 com a lista de cores do cel69. A faixa alta nova da parede E, (0,73; 0,71; 0,67), ficou fora, e o plano u 14 saiu com 3 trechos de janela da esfera 12, com razão do modelo 0,98 contra 0,86 na foto: um falso "erro". A lista foi completada, com o aviso no código ("nova cor de faixa = nova linha aqui"), e rodei de novo o cel68 e o cel70 com ela. Só esses números entram aqui.
7. **Texto do registro `cores`.** O texto do cel69 dizia que o dado escuro ficava "na linha v −24,9 e no recuo de espera". A linha v −24,9 vinha só da esfera 10, com ruído, e não está confirmada. O texto foi reescrito por parede.

### Ferramentas que entraram no repositório

`faixas_cor.py` (novo). `ret_modelo.py` passou a aceitar planos `u=VAL`.

### Resultado (cel68 → cel70, o modelo instalado; `modelo_patio.glb?v=20261220a`)

O GLB instalado é o do cel70. O cel71 só reescreveu o texto da peça `cores` no CSV de peças, e o GLB dele é idêntico, byte a byte, ao do cel70.

| Medida | cel68 | cel70 |
|---|---|---|
| Geometria | 349 721 triângulos | Idêntica (mesmas malhas); 1 032 triângulos mudam de cor |
| `faixas_cor.py` (59 esferas, todas menos a 53; 98 planos) | 39 planos marcados; os 11 planos recoloridos com Δ de +0,08 a +0,26 | 28 marcados; os 11 recoloridos com \|Δ\| ≤ 0,02 |
| Fotoconsistência A (células, grupos) | 840, 123 | 841, 123 |
| Fotoconsistência B (células, grupos) | 8 966, 600 | 8 937, 604 |
| Empates nas 60 esferas (0,5°) | 21 | 21 (lista idêntica) |
| Empates de dentro, 1 294 pontos (1°) | 295 | 295; a única linha diferente é o empate antigo de 4 raios no pé da parede v −0,45 (z 0,06, rodapé × dado), com a cor nova do dado |
| Empates de fora, 120 pontos (0,5°) | 6 | 6 (lista idêntica) |
| `testa_modelo.py` | base | Saída idêntica; código anulado 0 |
| `testa_geo.py`, `testa_medidas.py`, `testa_dados.py` | 0 | 0 |

**Fotoconsistência.** A célula e a janela de amostra segura dependem da cor da peça, por isso A e B mudam um pouco mesmo com a geometria igual:

- A muda em 1 célula;
- na lista dos 40 maiores grupos de B, sai o dado do corredor de cima (v −0,1, z 3,4 a 5,8; 45 células; esferas 48, 47 e 45; foto quente × modelo neutro);
- entra, por troca de posição, um grupo do foyer em v 6,5 (44 células; esferas 19 e 20), cuja cor não mudou.

**Auditoria das 9 esferas que veem as paredes recoloridas** (a auditoria usa a cor do render):

| Esfera | Mediana | p90 | Fração abaixo de 1° |
|---|---|---|---|
| 10 | 0,344 = | 2,23 → 2,06 | 0,772 → 0,778 |
| 13 | 0,246 = | 1,03 = | 0,887 = |
| 14 | 0,688 = | 4,29 → 4,27 | 0,582 → 0,573 |
| 15 | 0,516 = | 3,61 → 3,74 | 0,674 → 0,665 |
| 16 | 0,516 = | 3,27 → 3,78 | 0,674 → 0,660 |
| 18 | 1,255 → 1,203 | 9,63 → 9,99 | 0,439 → 0,454 |
| 46 | 0,418 = | 3,38 = | 0,699 → 0,700 |
| 47 | 0,344 = | 2,41 = | 0,735 → 0,734 |
| 48 | 0,344 = | 2,31 → 2,30 | 0,742 → 0,739 |

- A mediana não piora em nenhuma e melhora na 18.
- As pioras de setor são a junção parede–forro do térreo S, que passou a ter contraste (seção anterior):
  - esfera 14, az 90 a 120: 0,96 → 2,04;
  - esfera 16, az −120 a −90: 1,55 → 1,89.
- A linha da faixa alta antiga, em 2,38, sumiu da sobreposição verde da esfera 14, onde a foto não tem borda.

**Chrome** (`?v=20261220a`, câmera posicionada de propósito):

- **Térreo S:** parede clara, dado quase imperceptível e sem faixa alta, como nas fotos 14 e 15;
- **Térreo E:** dado e faixa alta mais escuros que a parede, como na 10 e na 12;
- **Andar de cima S:** dado creme com a borda visível, como na 47;
- **Andar de cima W:** dado neutro.

**Não refeito nesta rodada:** frestas, chão, verso das fotos, intrusão, nuvem e `compara_visivel.py`. Com a geometria idêntica, eles dão por construção o mesmo que no cel68.

## Partes abertas e destroçadas (20 e 21/12/2026; cel71 → cel83)

O usuário mandou uma imagem do visualizador no alto da escada externa oeste, no patamar da rampa oeste. Nela havia uma "caixa branca flutuando", céu através da cobertura e guarda-corpos que pareciam caóticos. O pedido:

> "ir atrás de partes abertas ou destroçadas, por aberto eu quero dizer buracos evidentes ou não tão evidentes, por destroçado eu quero dizer isso da imagem"

Os testes que havia não pegavam nenhum dos dois casos:

- **Peça que atravessa outra.** O `empates.py` acha faces coplanares; o `frestas.py`, vãos cercados de peças; o `aprofunda.py`, só o que mudou entre duas versões. Nenhum acha uma peça que entra numa outra e sai do outro lado.
- **Céu onde a foto mostra outra coisa.** Nenhum teste perguntava isso esfera por esfera.

### Métodos novos

1. **`base_origem.py`** (novo no repositório). Roda o gerador com `tri()` instrumentado e grava, por triângulo, os vértices em (u, v, z), a cor e a cadeia de chamadas (função e linha real do gerador). A base do cel73 tem 163 099 triângulos; leva alguns minutos.
2. **`quem_raio.py`** (novo). Para um raio de uma esfera ou de um ponto: o triângulo atingido e a linha do gerador que o fez. Imprime o texto da linha do arquivo **atual**: se o gerador mudou depois da base, a linha impressa pode ser outra (isso me enganou duas vezes).
3. **`atravessa.py`** (novo), com `vista.py` e `pranchas_atr.py`.
   - **Critério.**
     - Os triângulos A e B se cruzam: cada um tem vértices dos dois lados do plano do outro, a mais de 2 mm, e o trecho comum na reta de interseção passa de 5 mm.
     - A é **visto dos dois lados** do plano de B, a 2 cm da linha de corte: algum ponto de vista vê cada lado sem bater antes em nada.
     - Pontos de vista: as 60 esferas e as malhas interior e exterior de `pontos_vista.py`, 1 474 ao todo.
     - Triângulos consecutivos da mesma chamada não contam.
     - Uma peça só encostada ou embutida (pé de pilar na laje) não passa no critério, porque o lado de dentro fica escondido.
   - **Números.**
     - cel73 (o log do cel71 não foi guardado): 4 217 865 pares candidatos, 114 409 que se cruzam, em 19 004 grupos de 0,3 m e mesma dupla de linhas;
     - **1 654** grupos vistos dos dois lados (cel71: 1 655, em 211 pares de linhas). A diferença é um grupo, por renumeração de linhas.
   - **Triagem.** `pranchas_atr.py` desenha, por grupo, as vistas dos dois lados a partir dos pontos de vista mais próximos. Fiz 53 pranchas de 4 grupos, com uma seleção representativa por par de linhas, e vi todas.
   - **O que é legítimo:** fios de tela e barras de grade, trave, treliça e guarda-corpo que se cruzam; folhas de porta abertas; objetos (vasos, armários, ventilador).
   - **O que era defeito** está na seção seguinte. O que ficou está em "O que ficou".
4. **`ceu_foto.py`** (novo). Para cada esfera, onde o modelo (com vidro e telas) deixa ver o céu e a foto mostra outra coisa.
   - Foto "não céu certo": nem azulada nem quase branca e pouco saturada.
   - Máscaras erodidas em 3 px (cerca de 1°, o erro de pose) e componentes de pelo menos 25 px a 0,36°/px.
   - Saída: lista por esfera e um recorte foto × modelo de cada componente.
   - Opção `--sem-telas` (nova nesta rodada, com o argumento `fora` de `cena_glb.cena`): o céu atrás de uma tela só aparece sem ela.
   - **Limite.** A erosão apaga faixas de céu com menos de cerca de 2,5° de largura. A parede do ginásio sobre o laboratório, no cel71, não apareceu na esfera 29 por isso: atrás da tela da quadra, e sem telas estreita demais. Só a 30 a mostrou.
5. **`parhr.py`** (novo). Recorte da foto na resolução original × modelo por raios (com vidro e telas), na mesma moldura de az e el, com a grade marcada. Foi a ferramenta de conferência de cada achado.
6. No rascunho, sem ir para o repositório:
   - `plano.py`: ponto onde o raio de um pixel da foto corta um plano u, v ou z dado;
   - `quem_ve.py`: esferas com linha livre até um ponto, com az e el da foto;
   - `raio_esc.py`: caminho de um raio que escapa;
   - `escapes.py`: raios que saem para o céu a partir de pontos numa caixa, agrupados por onde saem;
   - `vt.py`: vistas com vidro e telas, como o visualizador;
   - `ceu_fechado.py`: céu do modelo que não se liga ao céu aberto, sem erosão, a 0,18°/px.
7. **Ferramenta pronta.** Antes de escrever o `atravessa.py`, instalei o PyMeshLab 2025.7 no ambiente (aarch64, sem GPU: instala e roda). Ele acha autointerseção, mas não diz se o trecho que fura é visível nem de que linha do gerador vem cada face, que é o que a triagem precisa.

### O que foi corrigido

| # | Onde | Defeito | Fonte | Correção |
|---|---|---|---|---|
| 1 | Patamar oeste, forro | O forro começava em u −18,35 e a faixa sobre a verga oeste (u −18,83 a −18,71, de 5,2 a ZPAS) ficava solta, com **36 cm de céu** entre as duas, de v −4,44 a LS. Era a "caixa branca flutuando" | Esfera 49: forro contínuo até a verga (az −180 a −165, el 18 a 37). Esfera 48 (12,9 m): forro e nenhum céu | Forro de −18,71 a LW − 0,05 |
| 2 | Patamar oeste, face norte entre a faixa e a tela existente (u −18,71 a −17,3) | Aberta para o céu acima da cobertura da rampa | Esfera 49: a mesma tela em moiré (az −150 a −143) e um poste em u ≈ −17,9. Esfera 48: nenhum céu | Tela em gomos que descem até a cobertura da rampa pelas mesmas cordas do arco (`malha_q`, nova: quadrilátero convexo com textura contínua) |
| 3 | Mesma face | Viga azul horizontal sob a tela, ausente | Esfera 49 em 4 pontos (az −142 a −95): z 4,84 a 4,98 no plano v −4,34. Esfera 53 (21 m): faixa azul-escura a el −0,35 a 0,1, z 5,0 a 5,2, dentro de 0,4° | Viga de 4,85 a 4,95, de u −17,8 a UB_ (altura estimada) |
| 4 | Canto noroeste do patamar | Fenda de 10 cm para o céu entre a ponta da faixa (VP0) e a tela | Vista do patamar (frestas) | A faixa vai até VP0 − 0,1 |
| 5 | Face norte do ressalto sobre a escada (v = LS, u −20,06 à faixa) | Aberta do vidro (4,3) ao forro inclinado: céu ao lado da faixa | Esfera 49 (az 163 a 171, el 0 a 13): caixilho, pilar branco e árvores por trás | Vidro, como as faces vizinhas. O pilar branco (az 166 a 169) não foi modelado: fonte única |
| 6 | Entre o patamar da rampa (até v −4,34) e o da escada (desde −2,38), a oeste de u −18,3 | Sem laje: céu | Esfera 17, por baixo: teto escuro e viga sobre as paredes de u −19,45 e −20 (az −172 a −155, el 10 a 28; `ceu_foto.py`, 25,8 graus²) | Laje `patamar_O_oeste` no nível das vizinhas (ZLP), até u −20. **Inferida:** fonte única |
| 7 | Parede sul do ginásio sobre o laboratório (u −7,8 a −5,1, z 5,46 a 8,05) | Não existia: céu | Esfera 30 (az −164 a −154, el 9,5 a 17; `ceu_foto.py`, 23,3 graus²): parede branca recuada até a testeira. Esfera 29 (az 34 a 37, el 5 a 11): a mesma parede | Parede no plano e no topo das vizinhas (inferida quanto à espessura). Começa em GW − 0,2: em GW a ponta empatava com a faixa de balaústres (`empates.py` de fora, 3 raios, cel75) |
| 8 | Lado leste da passarela sobre o `telhado_auditorio` (u CU1, v 10,75 a 18,5) | Aberto entre a laje (6,2) e o forro do corredor (ZC_ + 3,4): céu de az −165 a −55, el 27 a 34 na esfera 53 (`ceu_foto.py`, 19,1 graus²) | Esfera 53: tela em moiré sobre uma viga azul. De az −130 a −50, o topo da viga e a borda do forro caem em 6,2 e 6,7 a 6,9 no plano u = CU1 | Tela de 6,17 a ZC_ + 3,4. **Estimada:** ao norte de v 15 a viga sobe na foto e não cabe no plano; a viga não foi modelada |
| 9 | Telhados de 7,6 e 7,2 junto à pele leste | Iam a u 22,6 e passavam 2,3 cm (a 7,6 m) e 6,8 cm (a 7,2 m) para fora da pele, que curva para fora no alto. A borda cinza aparecia por fora cortando a faixa vermelha | `atravessa.py`: 120 grupos vistos dos dois lados, até 121 pontos de vista | `tel_rib` ganhou `uc_`: corta em u = uc_ sem mudar a divisão das faixas. Os telhados param na face da pele (`PEL_L`, interpolação linear entre as cotas dos quadriláteros dela). Ao norte de v 6,3 não há pele (auditório) e o beiral fica em 22,6 |
| 10 | Treliças do ginásio, metade norte | A cumeeira (v 33,29) não fica no meio das paredes (18,7 e 48,25). Com 14,85 m para os dois lados, a metade norte passava 0,16 m além da testeira de v 18,6, e os banzos e o último montante apareciam por fora como tocos marrons | `atravessa.py`: 29 grupos, até 140 pontos de vista | Ao norte a treliça para 2 cm antes da testeira; montantes e diagonais além disso saem |

### O que ficou, e por quê

- **Pele azul oeste (esferas 5 e 17).**
  - **Topo.** Na esfera 5 a pele é uma "vela": a quina sobe quase reta e curva no alto até el 80°, a 1,1–1,3 m da câmera. O modelo a mostra a el 63°. Pelos raios da borda vermelha cortados por planos horizontais de 7,5 a 9 m:
    - esfera 5 (v −41 a −26, a 6–18 m): u −16,5 a −17,0;
    - esfera 17 (silhueta da borda de v −48 a −21, a 20–46 m): u −16,5 a −16,9;
    - modelo: −15,45.
    As duas concordam em cerca de 1,25 m mais para fora, quase sem depender da altura suposta.
  - **Base** (borda de baixo da chapa, z 1,1), que as duas não fecham:
    - a 5, junto à ponta sul (v −40 a −34), dá −15,9 a −16,2;
    - a 17, junto à ponta norte (v −9 a −6), dá −15,25 a −15,3;
    - o modelo tem −15,05.
  - **Ponta sul.** No alto ela também avança cerca de 1 m em v (só a 5 vê).
  - **Decisão.** Não mudei: o exterior está congelado, a base não fecha entre as fontes e a ponta é fonte única. Fica em aberto com os números acima.
- **Tela abaixo da viga azul do patamar** (u −17,3 a −15,45, z 4,0 a 4,85).
  - Na esfera 49, a 1,1–1,6 m, abaixo da viga não há moiré: vê-se o guarda-corpo da rampa, a cobertura vermelha e as nuvens nítidas. A tela existente desce até ZLP + 1,3.
  - Uma fonte só (a 48 e a 53 não resolvem esse trecho). Não mudei; fica em aberto.
- **Esfera 22, alto da escada externa** (az 84 a 88, el 6 a 10,5).
  - O modelo deixa ver céu e a cobertura vermelha da rampa pelo alto da escada. A foto mostra guarda-corpos azuis e nenhum céu.
  - Na foto a escada vai mais alto (el 6,5 contra 5,2), é mais estreita (az 84,5 a 89,5 contra 82 a 92) e a borda do forro fica em el 8,6 contra 11.
  - Isso aponta para a pose da 22 nessa direção (ou para a escala da escada), e não para uma peça que falta. Não resolvido.
- **Esfera 17, nicho iluminado** (az −157 a −147). A foto mostra luz do sol vinda de cima num nicho com planta (abertura ou poço de luz). O modelo tem forro fechado. O modelo é mais fechado que a realidade, e a fonte é única: sem mudança.
- **Esfera 28.** A suspeita anterior (passagem coberta × escada) não se confirmou: o panorama inteiro foto × modelo bate.
- **Esfera 49, leituras de fonte única:** forro inclinado da verga (−18,77; 5,46) até cerca de (−18,26; 6,3), e borda norte do forro em arco (5,9 em u −18 a 6,23 em −16,2). O modelo segue plano em 6,3.
- **Atravessamentos pequenos**, vistos quase só de cima e sem foto:
  - mísula azul 2 cm acima do telhado de 7,2 (u 14,85, v −32,3);
  - peça avermelhada acima do mesmo telhado (u 16,5, v −36,4);
  - faixa vermelha da fachada sul acima do telhado (u −13,75, v −41,0, z 7,35);
  - tira laranja da linha de lote passando por uma caixa branca, no chão (u 28,9, v 17,4);
  - vareta preta saindo da parede azul (u 13,0, v 52,5);
  - hastes radiais do anel sobre o nicho do auditório entrando na parede (u 7,8, v 11,9, z 4,3).
- **Correção de descrição.** Na primeira versão desta lista eu tinha escrito "lâmina azul", "vareta laranja pelo chão" e "pás do ventilador". Conferi pela cor e pela linha do gerador no `atr71.txt.json` e corrigi para o que está acima.
- **Céu que sobra no `ceu_foto.py`** (cel83): 35 componentes e 1 243,3 graus² (cel71: 41 e 1 334,8). Todos ficam nas esferas 0, 1, 3, 4, 5 e 6:
  - árvores e horizonte além do fim do modelo (0, 1, 3 e 6);
  - a faixa de lona sobre a marquise (4);
  - a vela da pele oeste (5).

  Saíram os componentes das esferas 17, 30 e 49 e os dois da 53, os itens 6, 7, 1 e 8 da tabela.

### Erros meus nesta rodada

1. **Memória.** Rodei três `empates.py`, a `base_origem.py` e o `atravessa.py` ao mesmo tempo, e o `testa_modelo.py` foi morto por falta de memória (Killed, bateria do cel73). Parei a bateria e passei a rodar o `testa_modelo.py` depois dos empates.
2. **`parhr.py`.** Empilhei de novo a saída de `geo.direcao`, que já vem empilhada: o recorte saía listrado. Corrigido com `.reshape(-1, 3)`.
3. **Telhados encurtados 1 cm a mais** (cel74 a cel76).
   - Para não furar a pele, fiz os telhados pararem 1 cm antes da face dela. Isso abriu uma fenda de 1 cm para o céu entre a borda e a pele. O `aprofunda.py` contra o cel71 achou 1 993 raios que iam mais fundo, 1 345 sem acerto, em u 22,6, v 4,2 a 9,5.
   - O encurtamento também mudou a divisão das faixas do telhado. O `compara_visivel.py` mostrou 3 166 raios de cor diferente na esfera 21, e o `empates.py` de dentro, um empate novo de 5 raios numa aresta de faixa em z 7,6.
   - No cel77 a borda para na face e a divisão é a de antes.
4. **Ponta da parede nova do ginásio no plano da parede oeste** (cel75): empate com a faixa de balaústres, de fora, 3 raios. Corrigido começando em GW − 0,2.
5. **Explicação errada do furo da esfera 29.** Escrevi primeiro que o `ceu_foto.py` não o pegava por causa da tela da quadra, e criei o `--sem-telas`. Rodando sem telas no cel71, a 29 continuou sem componente: a faixa de céu tem 2,5° de largura e a erosão de 3 px a apaga. Corrigi o comentário do gerador e o cabeçalho da ferramenta.
6. **Dois laços de varredura no visualizador.** A primeira chamada ao console expirou do lado da extensão, mas continuou rodando na página. Ao chamar de novo, ficaram dois laços disputando `window.OUT2`. Recarreguei a página e passei a carregar e disparar em chamadas curtas, com guarda contra segundo disparo.
7. **Faltava `superficies_foto.json` na pasta de saída** do `intrusao.py` e do `confere_solo.py` (eles rodam o gerador). Erro na bateria do cel76; refeito no cel77 com o arquivo copiado.

### Céu fechado (cel77, depois das correções)

O `ceu_foto.py` erode as máscaras e por isso perde faixas finas. Para não deixar passar fendas, escrevi no rascunho o `ceu_fechado.py`. Ele procura céu do modelo que não se liga ao céu aberto da esfera, ou seja, céu visto por uma fenda ou por um vão cercado de peças, a 0,18°/px e sem erosão. Um componente é candidato quando a foto mostra ali, em pelo menos 60 por cento, coisa que não é céu.

- **Teste no cel71** (esferas 29, 30, 49 e 17, sem telas). Pegou a laje que faltava a oeste do patamar (esfera 17, 74,5 graus²). Não pegou a parede do ginásio sobre o laboratório: nas esferas 29 e 30 aquele céu se liga ao céu aberto. Os dois detectores se completam.
- **cel77, todas as esferas:**
  - com telas: 100 componentes, 774,3 graus²;
  - sem telas: 105 componentes, os mesmos mais três pequenos;
  - não achei buraco novo. Por onde vai o raio de cada componente:
- **A mais de 40 m.** É a maior parte das esferas 2, 4, 5, 6, 7 e 10: horizonte e árvores além do fim do modelo, entre postes e grades. A foto não mostra céu ali porque mostra árvores, e não há o que modelar.
- **Abertura de luz sobre o telhado do corredor do pátio** (z 7,28 a 8,1). Pegam a 13 (quatro trechos, 182 graus² ao todo), a 12, a 10, a 47, a 15 e a 16. A abertura é real e está registrada como medida.
  - Perfil foto × modelo na esfera 13, em az 100: a foto tem um pixel branco saturado (V 254, S 2) em el 26,4, exatamente onde o modelo vê céu.
  - Em az −35, a borda escura do telhado na foto vai até el 25,8, e a do modelo, até 25,0. Na foto a fresta fica escondida. São 0,8°, uns 18 cm a 13 m, dentro do erro de pose. Sem mudança.
- **Esfera 49, canto noroeste do patamar** (az −152 a −135, el −4 a 5; 58,7 graus²). É a abertura entre o patamar da passarela e o patamar de virada da rampa, documentada na etapa 2: mureta curva até (−18,12; −4,02), poste do guarda-corpo norte em (−17,34; −3,94).
  - Por ela o modelo deixa ver céu sob o arco da rampa.
  - A foto mostra árvores e, no meio, uma peça azul horizontal em el 1,4 a 4°. A esfera 48 (az −177, a 12 m) também mostra azul onde o modelo tem a fenda, entre z 4,2 e 4,9 em u −20,5.
  - As duas leituras concordam numa peça azul em u ≈ −20,5, z ≈ 4,6 a 4,8, perto do fim sul do arco. Ainda assim, a forma não se determina: pode ser viga de borda ou travessa alta da grade, e na leitura mais ao norte (az −125) a altura não segue a da rampa.
  - Não modelei. Fica registrada.
- **Esfera 22** (az 83 a 84, el 8 a 11). É o item da escada já registrado, de pose.
- **Pequenos (menos de 2 graus²)** nas esferas 3, 14, 17, 18, 26, 28, 48 e 53: frestas entre peças a mais de 20 m, de menos de 1°. **Correção (cel82):** dois deles, da 26 (rumo −87,4) e da 17 (rumo 89,4), eram o vão de 0,85 m no fim norte do corredor oeste (item 14 e erro 11, na segunda passada).


### Segunda passada (21/12/2026; cel77 → cel83)

A bateria do cel77 rodou inteira. A varredura de frestas no Chrome parou no ponto 300 de 1 496: o último trecho chegou às 03:39, e a extensão do Chrome deixou de responder depois disso. Para não depender dela, escrevi o `frestas_raios.py`.

#### Método novo: `frestas_raios.py`

- Faz o mesmo que o `frestas_visor.js` no Chrome, por raios do open3d em vez de WebGL. Para cada ponto de vista desenha as 6 faces de um cubo (90°, 512 px). Cada componente de fundo (raio sem acerto) que não toca a borda da face é gravado com o pixel semente e o alcance para os quatro lados. A saída tem o formato de `window.OUT2` e vai para `frestas.py classifica`.
- **Tempo.** 18 s para 100 pontos, contra cerca de 22 min no Chrome (4,6 pontos por minuto).
- **Diferenças do Chrome.**
  - As telas são planos cheios. O que só aparece pelos furos da textura da tela não entra (no Chrome eram 11 362 dos 16 417 componentes dos pontos 0 a 300).
  - Efeitos do desenho (z-fighting, plano de corte perto) também não entram.
- **Validação nos pontos 0 a 300 do cel77.**
  - Chrome: 15 grupos finos e 322 médios. Raios: 51 finos e 334 médios.
  - Dos 15 finos do Chrome, 14 têm par a menos de 0,6 m na varredura por raios.
  - Dos 322 médios, 280 têm par. Os 42 sem par ficam entre barras de guarda-corpo azul, onde o raster do Chrome fecha regiões que os raios veem ligadas à borda.
- **Limite.** Uma fenda comprida que cruza a borda da face não é "cercada" e não entra. Um exemplo: a fenda entre o friso e o telhado da faixa norte do ginásio. No cel71 os tocos das treliças a cortavam em pedaços, e eles entravam na lista. Sem os tocos ela é uma componente só e sai da lista, sem ter fechado.

#### O `compara_visivel.py` cel71 → cel77, grupo a grupo

- O `compara_visivel.py` lista 682 de 1 354 pontos de vista com diferença, em 2 773 grupos. Para não conferir um a um à mão, escrevi no rascunho o `classif.py`:
  - acha os triângulos que mudaram entre os dois GLB (por vértices arredondados a 1 mm e cor a 0,01): 388 saíram e 486 entraram, todos da malha `pecas`;
  - confere se cada grupo encosta, a 5 cm, num triângulo que saiu (ponto "antes") ou que entrou (ponto "depois").
- Resultado: os 2 773 grupos são explicados, e nenhum fica sem triângulo mudado perto.
- O `aprofunda.py` cel76 → cel77 deu 0 raios: a fenda de 1 cm do cel76 fechou.
- No cel71 → cel77, os grupos ficam nos dois lugares que encurtei de propósito:
  - os telhados de 7,2 e 7,6 junto à pele leste: mediana 0,07 a 0,14 m a mais;
  - as treliças do ginásio: 0,19 m.
- O grupo de u 24,9 tem 142 raios sem acerto no cel77. Conferi um por um:
  - 141 vêm de pontos sobre os telhados, a z 7,8 a 9,2, olhando para leste quase na horizontal. Passam rente à fachada norte do ginásio, onde antes batiam no toco da treliça, e seguem além da quina, para fora do lote;
  - o último foi o que levou à quina, a seguir.

#### O que foi corrigido

| # | Onde | Defeito | Como achei | Fonte | Correção |
|---|---|---|---|---|---|
| 11 | Os 4 cantos do ginásio, de 8,05 ao telhado | As empenas iam de v 18,7 a 48,2: o `arange` parava 5 cm antes de GS. A faixa do topo fica em v 18,6 e 48,35. Sobravam fendas para o céu de 10 cm (norte) e 15 cm (sul) | Raio sem acerto no `aprofunda.py`; sondas retas nos 4 cantos | Esferas 29 e 30: os 4 cantos fechados. No modelo, a 30 via 50 px de céu no canto nordeste (0,02°/px); no cel78, 0 nas 6 vistas | Empenas de GN − 0,1 a GS + 0,1. A cor da chapa leste segue a contagem antiga das faixas |
| 12 | Cumeeira das duas empenas | A faixa de v 33,2 a 33,45 tinha o topo reto: até 1,4 cm abaixo do telhado em VRG | Sondas logo abaixo do telhado: 44 raios passavam em cada empena | Continuidade | VRG entra como vértice das empenas |
| 13 | Paredes do nicho a noroeste da esfera 17, pilar e poste | Paravam em 2,38 (a altura do patamar antigo). A laje `patamar_O_oeste`, que pus no cel77, tem a face de baixo em ≈ 2,50: sobrava uma fenda de 11,5 cm para o céu | `frestas_raios.py`, cel78: 4 grupos novos, de 1 a 3 pontos de vista cada | Esfera 17: paredes e pilar chegam ao forro, sem fresta | Sobem até a face de baixo da laje. Dos 1 584 raios de teste, 376 saíam para o céu; depois, 0. No cel79 entravam 1 cm na laje; ver o erro 12 |
| 14 | Fim norte do corredor oeste, canto noroeste (u −20,0 a −19,15, v 53) | A parede do fundo começava em CSW. Entre a parede oeste e CSW só havia o rodapé de 0,45: **vão de 0,85 m até a laje, com céu** | `frestas_raios.py` (4 pontos de vista); par foto × modelo | Esfera 38 (a 4,6 m): parede de azulejo com dois canos no canto, sem vão. Esfera 37: o mesmo canto | Parede do fundo desde a parede oeste. Céu na janela de 0,08°/px: esfera 38 de 15 728 px para 0; esfera 37 de 2 865 para 1 206 |
| 15 | Quina nordeste do ginásio, de 5,65 a 7,58 | Depois do último painel de cobogó da parede norte (24,8) até a quina não havia nada: entalhe de 0,45 × 0,2 m, com céu visto de fora | `frestas_raios.py`: 3 grupos de 2 a 5 cm, de fora a leste; sondas retas | Nenhuma esfera vê a quina por fora | O mesmo pilar AZ_C dos vãos entre painéis. Cor inferida |
| 16 | Quina noroeste do ginásio, de 3,18 a 8,05 | A parede norte começa em GW e a oeste em GN: faltava o bloco de 0,2 × 0,2 m da quina | Sondas retas nos 4 cantos depois do item 15 | Continuidade. Visto de oeste acima de 6 m; de 3,5 a 5,5 m o volume vizinho (face em u −9,53) o esconde | Bloco na cor da parede oeste |

#### Triagem da varredura por raios (cel79)

A varredura do cel79 deu 116 grupos finos e 554 médios, em 92 e 255 pontos de vista. Separei os grupos pelas cores dos dois lados:

| Classe | Finos | Médios | O que é |
|---|---|---|---|
| azul/azul | 57 | 431 | grades e guarda-corpos: legítimo |
| azul/outra | 17 | 56 | painel e corrimão da rampa, guarda-corpo contra parede: legítimo |
| vidro | 6 | 5 | vidro dos dois lados. No visualizador o vidro é transparente e a fresta não aparece |
| escuro/escuro | 2 | 2 | treliças e banzos: legítimo |
| outras | 34 | 60 | vistas uma a uma, abaixo |

As 94 "outras":

- **Chão do pátio** (`piso_bege`, juntas, asfalto): 0,6 a 1,1 cm em v −23,01, −18,01, −13,01 e −8,01.
  - Não é furo. A faixa de junta (v −18,006 a −17,994, um quadrilátero só de u −4,95 a 12,65) e as placas de 1 m têm a mesma borda, e raios verticais acertam dos dois lados.
  - Os vértices não coincidem ao longo da borda comum (junção em T), e o raio que cai exatamente na aresta escapa por arredondamento.
  - Os 6 raios "isolado: aresta?" do `furos_chao.py`, em v −20,99, são o mesmo caso. Sem mudança.
- **Friso × telhado do ginásio** (v 18,55 a 18,73, z 8,53 a 8,56, de u −14 a −7,8 e em 25,2):
  - fenda de até 5 cm entre o friso (topo 8,53) e o telhado (8,58 em v 18,6) na faixa norte, e de menos de 1 cm na sul;
  - só aparece de pontos na altura dos telhados ou de fora, a oeste. De dentro, a z 5, os raios batem no beiral, que vai até v 18,4;
  - nenhuma esfera a vê, e uma fresta de ventilação sob a telha é plausível: **ilegível**, sem mudança.
- **Painel e corrimão da rampa oeste** (u −20,5 e −18, z 1,4 a 2,4), azul-marinho × cinza: vãos do guarda-corpo. Legítimo.
- **Vegetação** (u −19,4, v −40,8): legítimo.
- **Janela em u 9,2** (v −35,9, z 2,0): céu pelo vão da janela (`jan_faixa`, sem vidro no modelo). Legítimo.
- **Fim norte do corredor de cima** (v 53, z 4,3): a esfera 53 mostra o fim aberto para fora, com prédios e rua além do parapeito. Legítimo.
- **Abertura de luz** (u −7,06, v −0,29, z 8,28; esfera 43): a abertura já registrada.
- **Pequenos, de 1 ponto de vista cada, sem mudança:**
  - (−14,47; 52,95; 6,82) e (−8,43; 0,75; 10,34): nenhuma esfera os vê.
  - (−14,47; −39,71; 3,56), 7,2 cm. A esfera 5 vê o lugar a 4,2 m, sem céu no modelo nessa direção. É o trecho da pele oeste já registrado como aberto, onde foto e modelo diferem na forma.
  - (−3,4; −41,82; 6,55), 8 cm. A 0 o vê a 18,4 m e a 44 a 26 m, mas o recorte de ±4° não fecha com a foto.
- **Fresta de mesma cor** (−7,17; −2,17; 4,42), da esfera 46, 6,5 cm. A esfera 48, a 1,9 m, vê o lugar: poste azul e travessas do guarda-corpo, como no modelo. Entre duas peças da mesma cor, sem céu na foto. Sem mudança.

#### Uma contradição achada: a laje `patamar_O_oeste` do cel77

A linha 1466 do gerador registra uma correção antiga. Uma plataforma de u −20,5 a −18,3, a 2,38–2,52 m, tinha sido tirada porque a esfera 49 vê, pela planta retificada, o piso do patamar terminar na mureta em u −18,7, e "além dela, na foto, é ar livre (árvores e rua)". No cel77 pus de volta uma laje nessa área, pela esfera 17, sem ter lido essa linha.

- **Esfera 17, por baixo:** forro com viga sobre o pilar, e as paredes do nicho chegando a ele (rumos −172 a −155). Há cobertura sobre o nicho.
- **Altura.** O perfil no rumo −172 põe a junção parede–forro em el ≈ 14,8°, z ≈ 2,6. É fonte única.
- **Esfera 49, por cima.** Pela fresta de 3° entre a mureta (el −29,4°) e o painel do guarda-corpo (el −26,3°), a foto mostra uma faixa clara. Pode ser a laje ao sol, ou ar livre.
- **Decisão.** A laje fica, porque a 17 mostra a cobertura. A contradição fica registrada como aberta. A altura do forro do nicho (2,50 no modelo, ≈ 2,6 pela 17) também fica em aberto.

#### Erros meus

8. **Laje `patamar_O_oeste` contra a linha 1466.** Não li a correção antiga da esfera 49 antes de pôr a laje. Achei a contradição pela fenda do nicho; fica registrada.
9. **Teste diagonal dos cantos.** O primeiro teste das quinas do ginásio usou raios diagonais para alvos em volta de cada canto. Boa parte dos alvos fica fora do prédio, e os raios passarem não indicava nada. Troquei por sondas retas.
10. **Ponto cego do `ceu_foto.py`.** O classificador conta como céu o que é quase branco e pouco saturado (V > 200, S < 40). Por isso o canto do corredor da esfera 38, com azulejo branco atrás do vão, não apareceu em nenhuma rodada. Fica no cabeçalho da ferramenta.
11. **Vão do corredor descartado como fresta distante.** O `ceu_fechado.py` do cel77 já via o vão do fim norte do corredor oeste, de duas esferas:
    - esfera 26, a 33,6 m: rumo −87,4, el 0,9, 1,81 graus²;
    - esfera 17, a cerca de 55 m: rumo 89,4, el 1,8, 0,55 graus².

    Eu os juntei aos "pequenos, a mais de 20 m, de menos de 1°" sem traçar o raio. Eles somem no cel82, e o traçado no cel77 mostra raios sem acerto onde o cel82 bate na parede nova em v 53. Daqui em diante, cada componente pequeno é traçado até o fim antes de ser posto de lado.
12. **Paredes do nicho dentro da laje** (cel79 a cel82). Subi as paredes 1 cm para dentro da laje `patamar_O_oeste`. As pontas ficaram no plano das pontas da laje, em u −20 e u −18,3, e o `empates.py` achou dois planos novos: 5 raios de dentro e 1 da esfera 17. No cel83 as paredes param na face de baixo da laje. Os empates ficam abaixo do cel77 e não há plano novo.

#### Conferências do cel83

- **`aprofunda.py` cel82 → cel83:** 2 raios de um ponto exterior, em (−19,4; −4,4; 2,5), vão 0,53 m mais longe. São raios rasantes que passavam pelo topo da parede norte do nicho, agora 1 cm mais baixo. Eles seguem por cima dela até a face de baixo do piso da rampa, que fica a 2,695 nesse trecho.
- **`atravessa.py`:** 1 500 grupos vistos dos dois lados, contra 1 493 no cel77. Nenhum grupo saiu, e entraram 7, todos nas quinas das empenas.
  - A empena, que agora vai até o plano da faixa do topo (v GN − 0,1 e GS + 0,1), entra no friso de 4 cm. Há 4 grupos na empena oeste e 3 na leste, com 15 a 84 pontos de vista.
  - Nas pranchas, a empena termina dentro do friso, sem fenda e sem ponta para fora.
  - É encaixe legítimo de chapa em peça: sem mudança.
- **`compara_visivel.py` cel82 → cel83:** 4 de 1 354 pontos de vista com diferença, em 8 grupos, todos encostados num triângulo que mudou.
- **Chrome.** A extensão voltou depois de horas sem responder. Conferi no visualizador (versão `20261221d`):
  - as quinas nordeste e sudeste do ginásio, de fora, a nordeste e a sudeste;
  - a fachada norte, de noroeste;
  - a quina nordeste por dentro, onde os cobogós se encontram no pilar sob a treliça;
  - o fim norte do corredor oeste;
  - o nicho, do ponto da esfera 17.

  Não vi céu nessas vistas. A quina noroeste não ficou clara: o volume vizinho a esconde do ponto que escolhi. Para ela valem as sondas.

### Resultado (cel71 → cel83; `modelo_patio.glb?v=20261221d`)

| Medida | cel71 | cel77 | cel83 |
|---|---|---|---|
| Triângulos das peças | 161 467 | 161 565 | 161 605 |
| `empates.py`: esferas / interior / exterior (raios) | 21 / 295 / 6 | 21 / 291 / 6 | 20 / 280 / 6 |
| `frestas_raios.py` (1 496 pontos): componentes cercados | 10 940 | 10 710 | 10 557 |
| Grupos finos / médios | 119 / 605 | 116 / 567 | 114 / 552 |
| `ceu_foto.py`: componentes / graus² | 41 / 1 334,8 | 35 / 1 243,3 | 35 / 1 243,3 |
| `ceu_fechado.py`, com telas: componentes / graus² | — | 100 / 774,3 | 95 / 771,4 |
| `ceu_fechado.py`, sem telas | — | 105 / 800,5 | 100 / 797,7 |
| `atravessa.py`: grupos vistos dos dois lados | 1 655 | 1 493 | 1 500 (7 novos, legítimos) |
| `verso_fotos.py` (4 056 pontos de vista) | — | 0 | 0 |
| `intrusao.py`: parede / laje / própria | — | 0 / 0 / 0 | 0 / 0 / 0 |
| `furos_chao.py` (1 496 pontos): sem chão / raios pelo chão | 0 / 6 (cel68) | 0 / 6 | 0 / 6 (aresta em v −21) |
| Fotoconsistência A / B (células em grupos) | 841 em 123 / 8 937 em 604 (cel70) | — | igual |
| `testa_modelo.py`: código anulado / grupos soltos | 0 / 0 | 0 / 0 | 0 / 0 |
| `testa_geo`, `testa_medidas`, `testa_dados` | 0 falhas (cel70) | 0 falhas (cel76) | 0 falhas |

- O `aprofunda.py` cel77 → cel82 deu 0 raios, e cel82 → cel83 deu os 2 explicados acima.
- O `compara_visivel.py` cel71 → cel83: 766 de 1 354 pontos de vista com diferença, em 3 111 grupos, todos encostados num triângulo mudado.
- Auditoria nas esferas 17, 22, 30, 46, 47, 48, 49 e 53: medianas iguais às do cel76. O p90 da 17 passa de 4,90 a 4,93; o da 53 vai de 2,97 a 2,96.
- O `confere_solo.py` dá o mesmo que no HEAD, salvo a contagem de triângulos.

## Alto da escada externa e patamar oeste: o que estava montado errado (21/12/2026; cel83 → cel84)

**Registro histórico.** As medidas da rampa, dos vasos, do quadro alto e do patamar desta seção foram tiradas com poses erradas das esferas 5, 49 e 17 e estão **substituídas pela seção seguinte**.


O usuário mandou uma captura do visualizador tirada do alto da escada externa, olhando para o norte. Nela aparecem guarda-corpos azuis sobrepostos sem ordem e uma caixa branca pendurada no alto. Ele disse que essa era a parte principal, mas que havia outras.

### Método

Para cada peça daquele trecho, a foto foi comparada com o modelo em recortes da resolução original (`parhr.py`). Depois as medidas foram feitas em recortes só da foto, com grade de 1° (`fg.py`, no rascunho), corrigindo a inclinação da esfera (`pl.py`, agora com `foto_para_nivel`). Uma peça só foi corrigida quando duas esferas concordam.

Para medir com duas esferas, foram usados dois procedimentos:

- triangulação de um ponto (`tri.py`);
- reta 3D pela interseção dos planos formados por cada câmera e pela reta vista na foto (`linha2.py`).

Antes de procurar a segunda fonte, a visibilidade de cada peça foi conferida em todas as 60 esferas, por raios até pontos da peça. Assim se sabe quais esferas podem servir de segunda fonte.

| Peça | Esferas que a veem |
|---|---|
| Toco de guarda-corpo | 22, 26, 28, 32, 38, 46, 47, 48, 49 |
| Faixa branca | 46, 47, 48, 49 |
| Poste alto | 5, 46, 47, 48, 49, 53 |

### O que foi corrigido

1. **Guarda-corpo no meio do topo da escada.** `guarda((LW,VP1),(LW,LS),ZLP)` era um toco de 0,48 m em u −18,3, de v −2,38 a −1,9. Sobrou de quando a escada estava 1 m a leste: com a escada em u −19,42 a −17,78, ficou no meio do degrau de chegada. Nenhuma das duas fontes vê guarda-corpo ali:
   - esfera 49, a 2,9 m, rumos 158 a 168;
   - esfera 48, a 12,6 m, rumos 170 a 173.
   
   A esfera 22 não decide, porque a viga da passagem tapa tudo acima de el 8,5. **Retirado.**

2. **Guarda-corpo leste da escada: um quadro alto, no plano errado e baixo demais.** O modelo tinha travessas a 1,05, 1,25 e 1,45 m e postes de 1,47 m em u −17,71. Tinham sido ajustados antes só pela esfera 49, no plano da borda da escada. A foto mostra um quadro bem mais alto.
   - **Poste alto.** Triangulado pelas esferas 49 (az 153,5, el 9,7) e 48 (az 174,6, el −2,4): topo em (−16,99; −2,53; 4,71), com 7 cm de erro entre os raios. O pé, lido no piso pela 49, fica em (−17,13 a −17,30; −2,31 a −2,46) e está sobre uma mureta.
   - **Viga de cima.** Calculada pela interseção dos dois planos de foto:
     - na 49, pontos az 138,6/el 5,4 e 119,9/−12,8;
     - na 48, pontos 171/−2,5 e 161,6/−7,5 (ou 166/−5,1 e 161,6/−7,5).
     
     Dá o plano u −17,20 a −17,38, com inclinação 0,556 a 0,576 (a escada tem 0,68). A viga é horizontal a ≈ 4,73 até v −1,85: a 48 vê a dobra no rumo 171 e a 49 no 137. Depois, desce.
   - **Travessas junto ao poste.**
     - esfera 48: el −3,9, −4,9, −5,9 e −7,0, que dão z 4,44, 4,24, 4,04 e 3,83;
     - esfera 49: el −2,25 e −8,1, que dão 4,39 e 4,25.
     
     Adotado: 0,26, 0,44, 0,64 e 0,85 abaixo do eixo da viga.
   - **No gerador.** As travessas e os postes altos do lado leste da escada saíram. O painel da escada ficou. Entrou o `quadro_escada_O` (u −17,27).
   - **O que é estimado.** O fim do quadro no pé da escada (v = EFT) e o poste de lá até o chão: nenhuma foto vê esse trecho.
   - **Conferência com as fotos** (`parhr`, cel84): a forma bate nas duas esferas. Na 49, o poste aparece nos rumos 148 a 155, com o topo em el ≈ 10, e a dobra no 137. Na 48, o poste está no rumo ≈ 174, a dobra no 171 e há quatro travessas.

3. **"Caixa branca pendurada".** Era a face leste da faixa sobre a verga oeste do patamar: `caixa(UJW−0,06, UJW+0,06, VP0−0,1, LS, 5,2, 6,3)`, um plano vertical branco de 1,1 m.
   - **Esfera 49, a 2,9 m.** A verga aparece em el 14,5 a 17, com topo a 5,24–5,37 no plano u −18,77. Acima dela, uma superfície lisa sobe até uma dobra reta em el 36 a 39,5 (rumos 160 a −150). No forro de 6,3, essa dobra cai em u −18,06 a −18,19, de v −2,0 a −4,15.
   - **Esfera 48, a 12,9 m.** O forro ripado aparece até o topo da janela (el +1,2), sem parede vertical.
   - **Mudança.** Entrou um forro inclinado de (u −18,71; z 5,33) a (−18,10; 6,30), de v VP0 − 0,1 a LS, com a ponta sul fechada até a cunha do forro da escada. As duas faces vão afastadas 2 cm, porque `tri` só tem uma face.
   - **A faixa continua.** Por fora, as esferas 46 e 47 a veem e o exterior está congelado. Por dentro, o forro inclinado a cobre.
   - **Relação com a leitura antiga.** A linha antiga de ESTADO, "forro inclinado (fonte única)", dava (−18,77; 5,46) até (−18,26; 6,3). A medida nova corrige a inclinação da esfera e tem a 48 como segunda fonte.

### O que ficou, e por quê

- **Tela abaixo da viga azul** (u −17,3 a −15,45, z 4,0 a 4,85). Só a 49 resolve. Na 53 (21 m), o painel azul escuro translúcido dos rumos −170,5 a −168 cai em u −15,5 a −14,55, ou seja, é a pele. Abaixo da viga ela vê listras e árvores, sem como separar tela de vão. A 48 tem a ponta da pele na frente. A 5 está a 37 m. **Continua uma fonte só: sem mudança.**
- **Guarda-corpo da borda norte** (v −4,32, u −16 a −13). Na 49 é alto: travessas a ≈ 1,05, 1,32, 1,56 e 1,81 m, com a viga em ≈ 2,15. A 17 não o vê, porque a abóbada sob a rampa tapa (rumos −65 a −50, el 16 a 49). A 48 e a 53 têm a pele na frente. **Uma fonte só: sem mudança.**
- **Rampa da cantina (RM): contradição nova, em aberto.** A posição atual (u −17,03 a −15,77, subindo 11%) vem de uma correção com quatro esferas: 22, 17, 53 e 49. Duas leituras desta rodada não batem com ela:
  - Na 49, ao pé do quadro alto, há uma caixa baixa de guarda-corpo:
    - painel do poste alto até um poste de canto, com pé em (−16,56; −2,45);
    - dali para o sul, barras verticais com base em u −16,50 a −16,56, de v −2,45 a −1,43;
    - topo do painel a ≈ 0,8 m.
  - Na 48, o topo do painel azul grande (rumos 156,5 a 173) fica quase nivelado, em el −8,2 a −8,6 (≈ 3,5 m), quando um guarda-corpo da rampa em −17,03 subiria de el −7,5 para −6,2.
  
  Refazer a rampa pede um trabalho próprio, com todas as esferas que a veem. Fica registrado para a próxima rodada.

### Erros meus nesta rodada

13. **Leitura de pontos sem grade.** Na primeira leitura da 49, usei pontos tirados a olho de uma prancha sem grade fina, como (148, 20) para o topo do quadro, e sem corrigir a inclinação da esfera. Isso deu a inclinação 0,5 "em qualquer plano" e alturas de 2,7 a 3,4 m acima dos degraus, que não fazem sentido. Refeito com a grade de 1° e com `foto_para_nivel`, o topo do poste ficou em el 9,7, e não 20.
14. **Confusão de plano.** Pus o quadro, de início, no plano da borda da escada (−17,71), como na rodada que errou antes. O poste triangulado e a interseção dos planos mostram u ≈ −17,27.

### Rampa coberta oeste: obstruída, com tamanho errado e sem as grades (cel84 → cel87)

Depois da correção acima, o usuário apontou: "a rampa é obstruída", "o tamanho da rampa" estava errado, havia "uma grade azul obstruindo a planta" e faltavam grades. Ele esclareceu que falava da rampa coberta que vai de fora para dentro.

A visibilidade foi medida em todas as esferas, por raios até pontos da rampa em oito trechos de v:
- a esfera 5 vê o pé da rampa de 4 a 6 m;
- a esfera 49 vê o lado leste do patamar até v −36;
- as outras só veem o topo, de longe.

**O que as fotos mostram e o modelo não tinha:**

1. **Pé da rampa e portão** (esfera 5, recorte com grade de 1°).
   - O portal do pé, lido nos planos v −37,5 / −38,0 / −38,6, dá a base dos montantes em z −0,04 e −0,12 / +0,17 e +0,10 / +0,43 e +0,37. O plano em que a base fica no chão é v ≈ −37,5.
   - Montantes em u −18,63 e −20,51, viga do portal a 2,27–2,30, fecho do arco a 3,15 (o modelo tem 3,2).
   - O portal é fechado por um portão de barras verticais: 12 barras e um montante no meio, travessa a ≈ 1,0 m.
   - O modelo começava a rampa em v −38,6, 1,1 m mais ao norte, e a ponta encostava no vaso de (−19,8; −39,2). As barras finas do lado oeste ficavam na frente da planta. É a "grade azul obstruindo a planta".
2. **Largura: a face leste fica em −18,6, não em −18,0.**
   - Esfera 5: montante leste do portal em −18,63.
   - Esfera 49: a linha do beiral leste (rumos −115, −103 e −92) foi lida no plano −18,63. Dá z 4,91 / 4,75 / 4,20, contra o beiral do modelo em 5,01 / 4,79 / 4,19: diferenças de −0,10 a +0,01 m. No plano −18,0, a diferença ficava entre −0,2 e −0,3.
   - A leitura antiga da esfera 17 (face leste em −17,4) continua em contradição: ela vê a parede de baixo, ao sul de v −17.
3. **Grade lateral até a cobertura.**
   - Esfera 5, de fora: o lado leste tem travessas e caixilhos do painel até o beiral.
   - Esfera 49, de cima, com as telas escondidas: travessas e postes até o telhado.
   - O modelo tinha travessas só até 1,1 m, e barras finas apenas nos dois primeiros vãos do norte.
   - Entraram travessas a 1,4, 1,75 e 2,05 m nos dois lados, em todo o comprimento (alturas estimadas). As barras finas saíram.
   - Montantes intermediários foram postos no cel85 e retirados no cel86: na 49 não aparecem. Os caixilhos da 5 ficam como fonte única.

**Mudanças no gerador:**
- `AW1` −18,0 → −18,6 e `AVN` −38,6 → −37,5. Muda o piso, as paredes, o telhado, os guarda-corpos, `patamar_O_rampa` e a parede de baixo com portas e janelas. A inclinação passa de 8,3% para 8,6%.
- Portão novo.
- Grade lateral nova.
- As cordas da tela da face norte do patamar foram refeitas para o arco novo, que vai até −18,4 (`QT_`). Entre −18,4 e −17,8 a tela desce até a altura do beiral.

**Passagem.** Foram lançados raios a 0,3, 1,0 e 1,7 m acima do piso no caminho da rampa até o patamar: subida até v −5,3, virada a leste até u −17,7, entrada ao sul até v −3,0. O caminho está livre no cel83 e no cel86. O que obstruía era o pé. No eixo da rampa (u −19,55), um raio de fora para dentro, de v −40,4 a −35:
- no cel83 batia no vaso a 0,3 m e a 1,0 m de altura (v −39,24 e −39,42);
- no cel86, também no vaso (os vasos ainda estavam no lugar antigo) e, a 1,7 m, no portão novo (v −37,53).

4. **Vasos fora do lugar** (cel87). Na esfera 5, com a inclinação corrigida, o contato da frente de cada vaso com o piso cai em:
   - (az 143,5, el −37,3) → (−19,66; −40,42);
   - (168, −36,5) → (−20,11; −41,30);
   - (179,5, −39,5) → (−19,91; −41,77).
   
   Os centros ficam em (−19,88; −40,27), (−20,31; −41,27) e (−20,18; −41,82). Antes estavam em (−19,8; −39,2), (−20,2; −40,2) e (−19,9; −41,1), cerca de 1 m mais ao sul cada um: o primeiro ficava colado ao pé da rampa. Depois da mudança, na sobreposição da 5 os três vasos caem nos rumos da foto (140–150, 164–170, 172–185), e a frente do portão fica livre: raios de v −40,4 até o portão (−37,6), em u −19,55, −19,2 e −18,9, a 0,3, 1,0 e 1,7 m de altura, não batem em nada no cel87. É fonte única: só a 5 vê os vasos.

**Conferência com as fotos (cel85/86).**
- Na esfera 5, o portal, o portão e o arco caem nos mesmos rumos da foto (100 a 121), e o vaso fica fora da entrada.
- Na esfera 49, o beiral e as janelas sob a rampa batem.

## Rampa coberta oeste: não existe virada, e o erro era de pose (21 e 22/12/2026; cel87 → cel103)

**Esta seção substitui as medidas da rampa, dos vasos, do quadro alto e do patamar da seção anterior** (cel84 a cel87). Elas foram tiradas com três poses erradas.

O usuário circulou, visto de cima, o trecho saliente entre a rampa e o patamar: "ele não tem essa virada, ele vira em 90 graus direto".

### O que a foto mostra

Esfera 49, a 3 m, rumos −180 a −95:

- a mureta, o painel e as barras do lado oeste do patamar são **uma reta só**, que segue para dentro da rampa;
- a lateral leste da rampa acaba no poste de canto do guarda-corpo norte;
- as faixas antiderrapantes são transversais à rampa até a face do patamar.

Não há patamar de virada. A peça saliente (u −18,6 a −17,3, v −6,3 a −4,35) era um remendo, com largura marcada como "não medida diretamente", para ligar ao patamar uma rampa que estava no lugar errado.

### Por que a rampa estava no lugar errado

As esferas discordavam da face leste da rampa: 5 em −18,5, 17 em −17,4 e 49 em −17,1. Em vez de meio-termo, foi testada a hipótese de pose errada, com a mesma régua em cada foto: a faixa vermelha do chão.

| Esfera | Largura da faixa ao norte de v −15 | Borda oeste | Borda leste |
|---|---|---|---|
| 5 (pose antiga) | 1,46 a 1,50 m | −18,11 a −18,19 | −16,65 a −16,70 |
| 17 (rumo antigo) | 1,34 a 1,40 m | −16,77 a −16,88 | −15,49 a −15,53 |

A largura quase igual diz que a escala da 5 está certa. O deslocamento, de cerca de 1,2 m, diz que a posição está errada. Ao sul de v −15,45 a faixa é mais larga (vai até o pé da parede), e por isso a comparação antiga entre a 5 e a 17 não fechava.

**Poses novas** (`pose_esfera49.py`, `pose_esfera5.py`, `poses_entrada.json`):

| Esfera | Antes (u, v, rumo) | Depois | Incerteza | Restrições |
|---|---|---|---|---|
| 49 | −15,90; −3,30; 74,00 | −16,22; −3,48; 73,95 | 0,10; 0,18; 0,86 | faixa vermelha, 6 cantos de portas e janelas comuns com a 17, poste alto comum com a 48 |
| 17 | rumo 87,00 | rumo 86,26 | 0,49 | as mesmas |
| 5 | −17,75; −41,70; 85,0 | −16,74; −42,03; 84,19 | 0,10; 0,06; 1,11 | 8 pontos comuns com a 4 (muro, portão, vasos, torneira) e a faixa vermelha |

No ajuste da 49 e da 17 o custo cai de 79,9 para 5,4, com todos os resíduos normalizados até 1,4. O da 5 termina em 1,6.

**Conferências que não entraram no ajuste:**

- os 3 montantes da cerca da frente vistos pela 5 caem em v −45,0 a −45,3 (com u −16,58, valor da primeira rodada); a cerca está em −45,1;
- a quina do prédio vista pela 5 cai em v −40,0 a −40,3; a parede está em −39,85;
- a auditoria já sugeria dv −0,33 para a 49, e eu não tinha agido;
- a foto aérea de 2016 (10 cm) mostra a cobertura reta, com 1,7 m de largura;
- a esfera 4, sozinha, põe o muro branco em u −19,0 a −19,4, e não em −21.

**Discordâncias antigas que eram o mesmo erro:** a face leste da rampa (5 × 17), a faixa vermelha (5 × 17, "sem terceira esfera"), a ligação da rampa com o patamar ("não foi resolvida") e os cerca de 1,4 m entre a 17 e a 49 no lugar da escada.

### Medidas com as poses novas

Linhas marcadas com † foram corrigidas na segunda passada, abaixo.

| Peça | Fontes | Valor adotado |
|---|---|---|
| Face leste da rampa | 5: −17,37 a −17,41; 49: −17,39 a −17,42; 17: −17,41 a −17,47 | −17,42 |
| Lateral oeste | 49: −19,03 a −19,05; 5: −19,10 | −19,05 |
| Pé da rampa | 5: base dos montantes em z 0,00 | v −38,25 |
| Topo | 49: faixas em v −4,09, −4,33 e −4,56 | v −4,34, face norte do patamar |
| Inclinação † | conta: 2,695 m em 33,9 m | 7,9% |
| Beiral † | 5: 2,28 no pé; 49: 4,66 a 4,71 no fim | 2,28 a 4,68 |
| Guarda-corpo oeste do patamar | 49: pé da mureta em −18,77 a −18,80; viga 4,59 a 4,71 | plano −19,0 |
| Guarda-corpo norte † | 49: poste −17,46 a −17,82, montante leste −15,1, barras lidas em 4 rumos com menos de 0,1 m de variação | plano v −4,33 |
| Vão sob a rampa | 17: começo em v −15,44; 5: fim em v −29,6 | aberto de −29,5 a −15,45 |
| Muro branco e portão opaco | 5 e 4 | u −19,52 e −19,8; encontro em v −42,1 |
| Escada externa | 22: pé em v 2,55 a 2,69; 17: 2,6 (antes 2,07) | v 2,6; u −19,20 a −17,58 |

### O que mudou no gerador

1. Rampa refeita: laje, faixas, muretas, painéis, corrimão, três barras, testeira, montantes, cobertura e portão, iguais nos dois lados.
2. Saíram `patamar_O_rampa`, `patamar_O_entrada_rampa`, os dois guarda-corpos da virada, a mureta diagonal e as lajes de emenda.
3. Entraram o guarda-corpo norte alto, o oeste reto e o guarda-corpo baixo entre a escada e a rampa da cantina (49: pé em v −2,47 a −2,52).
4. Escada com o pé em v 2,6 e guarda-corpos altos dos dois lados. A inclinação passa de 0,68 a 0,60, mais perto da viga medida (0,56 a 0,58).
5. Muro, portão opaco e vasos 1,0 a 1,5 m mais a leste. O muro segue ao lado da rampa até v −30 (só a 5 o vê).
6. A tela da face norte só existe acima da viga: resolve a linha "Tela abaixo da viga azul".
7. O letreiro da marquise oeste acompanha a pose da 5: plano u −14,14, borda da marquise no cadastro.

### Passagem (cel90)

Raios a 0,25, 1,0 e 1,7 m do piso, em 40 trechos por percurso: de fora ao portão, subida pelo eixo e pelos dois lados, curva de 90° para leste, passarela e chegada da escada. **Todos livres.** O portão fechado é a única barreira.

### Erros meus nesta rodada

1. **Mexi na geometria sem testar a pose.** No cel85 levei a face leste para −18,6 e o pé para −37,5 para concordar com a esfera 5, e deixei a 17 como "contradição". A 17 estava certa. O pé certo é −38,25; o valor antigo (−38,6) era melhor que a minha correção.
2. **Mantive o remendo da virada** mesmo com a largura registrada como não medida.
3. **Afirmei que a rampa era oblíqua**, pela foto aérea de 2021. É efeito de altura numa tomada oblíqua: a de 2016 mostra a cobertura reta.
4. **Mirei a esfera 4 no rumo errado** (para a rua) na primeira conferência.
5. **Enterrei a ponta da laje da rampa 16 cm** no cel90. Isso deslocou a grade do `testa_modelo.py` e criou 4 lajes "em balanço" falsas a 40 m dali. Corrigido no cel91.
6. O texto anterior diz que a escada "confere" com a 22. O pé estava 0,5 m ao norte do que a própria 22 mede com a inclinação corrigida.

### O que fica em aberto

- **Largura da escada a oeste:** a 22 dá −19,49 por fora e a 49 vê a lateral em linha com a do patamar (−19,0). Adotado −19,20, a 0,3 m da 22.
- **Quina da pele azul vista pela 5:** no modelo aparece 8° (cerca de 0,4 m) a oeste da foto. O exterior está congelado e a base da pele tem outras fontes (4 e 17). Não mudou.
- **Fundo do vão sob a rampa, topo dos postes do pé da escada e um montante da rampa** (v −23,05): sem foto que resolva.

### Segunda passada: a passarela é uma rampa só, e o patamar estava 15 cm alto demais (cel91 → cel103)

A bateria do cel91 não acusou nada grave, mas os pares foto × modelo da esfera 49 ainda mostravam barras e viga do guarda-corpo norte fora do lugar. Medidas em 8 rumos cada uma, no plano v −4,33:

| Peça do guarda-corpo norte | z em u −17,54 | z em u −15,53 | Subida |
|---|---|---|---|
| Viga, topo | 4,765 | 4,960 | 0,195 |
| Viga, base | 4,596 | 4,789 | 0,193 |
| Barra alta | 4,372 | 4,554 | 0,182 |
| Barra do meio | 4,127 | 4,294 | 0,167 |
| Barra baixa | 3,883 | 4,033 | 0,150 |
| Corrimão | 3,617 | 3,798 | 0,181 |

Todas sobem em linha reta, e o montante leste está inclinado no mesmo sentido (face em u −15,53 no alto e −15,42 embaixo). **O guarda-corpo acompanha um piso em rampa.** O modelo tinha ali um piso plano.

**A régua: as faixas antiderrapantes.**

- A esfera 48 vê 31 faixas seguidas, da borda do piso alto até o patamar. O ajuste dá passo de 0,279 m, declividade de 8,4% e resíduo de 0,036°, sem trecho plano.
- A 49 vê as mesmas faixas dos dois lados da câmera. São 35 passos ao todo. As cinco de cima ficam escondidas no reflexo do piso, e a borda aparece em el −6,1°, onde a conta a prevê.
- `pose_conjunta_48_49.py` junta as faixas, o guarda-corpo oeste (8 alturas vistas pelas duas), a faixa vermelha do chão e os 6 cantos comuns com a 17. Resultado: última faixa em u −17,55, piso a **2,534 m**, passo 0,281 ± 0,004, declividade 8,5 ± 0,3%. A 49 fica em u −16,20 ± 0,10 (era −16,22) e z 4,43 (era 4,45): a pose da primeira passada se confirma.
- Os dois guarda-corpos, medidos de forma independente, encontram-se no poste de canto com as mesmas alturas, até 2 cm: oeste 4,33, 4,09, 3,85 e 3,60; norte 4,35, 4,11, 3,86 e 3,60.
- A esfera 17 vê o conjunto por baixo. A base da viga norte sobe de 2,51 (u −17,4) a 2,72 (u −14,7) em linha reta: 7,9%.
- As vergas do nicho sob o patamar tinham sido medidas em 2,38 m. No cel79 eu as subi porque o patamar estava alto demais.

**O que mudou:**

1. **Passarela:** 8,2% contínuos, de u −7,42 a −17,55. Antes: 7,8% até −13, 8% até −16 e plano dali em diante. O começo em −7,42 foi mantido, embora a 48 peça −7,7 ± 0,15.
2. **Patamar:** 2,695 → 2,54 m. A rampa coberta passa de 7,9% a 7,5%.
3. **Laje:** 0,20 → 0,09 m. O forro liso acaba junto da mureta sul, em vez de passar por cima da 17.
4. **Largura da passarela:** 1,86 → 1,43 m entre muretas. Pés em linha reta: norte v −4,15 a −4,17 (49) e −4,01 a −4,08 (48); sul −2,71 a −2,76 (49) e −2,60 a −2,63 (48).
5. **Guarda-corpos da passarela:** mureta branca, painel cheio, corrimão e segundo corrimão por dentro. O modelo tinha barras vazadas.
6. **Laterais da rampa coberta:** travessas a 1,26, 1,49 e 1,71 m, iguais na 5 e na 49, nos dois lados, com uma quarta a 1,92 no trecho baixo. A testeira tem 0,16 m; os 0,28 que eu tinha posto a leste escondiam a travessa de cima.
7. **Cobertura da rampa:** arco de círculo (raio 0,99, flecha 0,71), por 14 pontos da 5, no lugar da parábola. Entraram os arcos de tubo; o do pé e o do segundo montante são vistos na 5, os outros são inferidos.
8. **Portão do pé:** 12 barras iguais, sem o montante central, que a foto não tem.
9. **Montante de v −19,2, que era interpolado:** lido pela 49 em −19,7. Só o de −23,05 segue interpolado.
10. **Rampa da cantina:** pés dos guarda-corpos em u −16,87 e −15,73 (49, a 1 m); entrou o portão de barras verticais no começo do lado oeste.
11. **"Arco na borda da abóbada":** não existe. É a viga reta da ponte vista a 0,5 m: as elevações 43°, 60° e 44° cabem numa reta. Entraram as duas vigas laterais.
12. **Ressalto de 9 cm** atravessando a ponte da cantina em v 3,9 (topo da viga acima do piso): retirado.
13. **Banda da escada externa:** faltava a face de baixo, e a 17 via os degraus por dentro.

**Item antigo explicado:** a luz do sol no nicho visto pela 17 (rumos −157 a −147) entra pela faixa aberta entre a borda oeste do patamar (u −19,2) e a parede do nicho (−19,45). No modelo as paredes do nicho passam 17 cm da laje, com altura não lida.

**Rumo da 17:** a auditoria sugeria mais −0,7°. Com a média truncada por região, o mínimo fica em −0,15° na rampa, −1,4° a leste e +2° ao sul, e a curva do conjunto é plana (1,33 a 1,41). Não é erro de pose. Ficou em 86,26.

### Passagem (cel103)

`passa.py` (rascunho): nove percursos, com passos de 0,1 m, a 0,25, 1,0 e 1,7 m do piso, procurando também furos e degraus de mais de 6 cm. São eles: de fora ao portão, rampa pelo eixo e pelos dois lados, curva de 90° com a passarela, passarela pelos dois lados, ponte da cantina e chegada da escada. **Todos livres, sem furo e sem degrau.** O portão fechado é a única barreira.

### Resultado (`modelo_patio.glb?v=20261222a`)

| Medida | cel83 | cel91 | cel103 |
|---|---|---|---|
| `empates.py`: esferas / interior / exterior (raios) | 20 / 280 / 6 | 37 / 305 / 7 | 13 / 173 / 5 |
| `frestas_raios.py`: componentes cercados | 10 557 | 9 190 | 9 611 |
| Grupos finos / médios | 114 / 552 | 107 / 460 | 119 / 472 |
| `ceu_foto.py`, com telas: componentes / graus² | 35 / 1 243,3 | 35 / 1 078,3 | 35 / 1 078,3 |
| `ceu_foto.py`, sem telas | 37 / 1 262,4 | 41 / 1 165,7 | 40 / 1 178,5 |
| `ceu_fechado.py`, com telas | 95 / 771,4 | 97 / 629,7 | 98 / 637,1 |
| `ceu_fechado.py`, sem telas | 100 / 797,7 | 99 / 650,2 | 100 / 661,0 |
| `atravessa.py`: grupos vistos dos dois lados | 1 500 | 1 418 | 1 408 |
| Fotoconsistência A (células em grupos) | 841 em 123 | 829 em 121 | 830 em 121 |
| Fotoconsistência B | 8 937 em 604 | 9 039 em 613 | 9 035 em 610 |
| Auditoria, esfera 17: mediana / p90 | 1,083 / 4,93 | 1,031 / 4,47 | 1,009 / 4,89 |
| Auditoria, esfera 49 | 0,688 / 3,65 | 0,665 / 3,20 | 0,590 / 2,75 |
| Auditoria, esfera 22 | 0,590 / 2,75 | 0,590 / 2,75 | 0,590 / 2,73 |
| `verso_fotos.py`; `intrusao.py`; `testa_*` | 0 | 0 | 0 |
| `furos_chao.py`: sem chão / raios pelo chão | 0 / 6 | 0 / 6 | 0 / 6 |

- **Pioras em relação ao cel83:** 5 grupos finos a mais e B de 604 para 610 grupos. Os grupos finos do lado oeste foram listados e quase todos estão entre barras da cerca, do portão e das laterais da rampa. Os grupos novos de B não foram vistos um a um.
- A auditoria sugere −1,9° no rumo da 49. A mediana quase não muda (0,59 → 0,52) e o ajuste conjunto dá 73,6 ± 0,9. Não foi mexido.
- As outras medianas da auditoria (30, 46, 47, 48 e 53) são iguais às do cel91.
- `compara_visivel.py` cel83 → cel103: 403 de 1 354 pontos de vista com diferença, em 1 472 grupos, todos encostados num triângulo mudado.
- **Regressão achada pela bateria do cel102 e corrigida:** ao trocar a laje plana pela inclinada, o vão entre a escada e a ponte (u −17,55 a −16,96) ficou aberto. O céu fechado da 17 subiu de 17,3 para 165,8 graus². A 17 mostra concreto ali; com o fundo do vão no lugar e as paredes do nicho 17 cm acima da laje, caiu para 1,5.

### Achado que fica para uma rodada própria: o corredor de cima da ala oeste está alto demais

- A esfera 53 (corredor da cantina, z 5,151) vê as barras do guarda-corpo norte em 5,07, 4,85, 4,62 e 4,40; elas estão em 4,46, 4,22, 3,98 e 3,72. A diferença é de 0,61 a 0,68 m.
- A 17 e a 22, em sentidos opostos, põem a viga do fim da passagem de z 2,51 a 2,74 (22) ou 2,80 (17), em v ≈ 4,0. O modelo tem 2,85 a 3,34.
- A ponte da cantina é quase plana: a viga leste vista pela 17 vai de 2,56 (v −0,3) a 2,74 (v 3,6), e na 49 os guarda-corpos só ficam paralelos com declividade perto de zero até v ≈ 2,5. No modelo ela sobe 9%, por conta entre os dois pisos, sem leitura direta.

Tudo aponta para o piso daquele corredor em torno de 2,8 a 2,9 m, e não 3,34. Mudar isso mexe nas poses 53 a 59, no forro da passagem (3,20), na escada azul da cantina (20 espelhos contados até 3,34) e nas salas da ala. Não foi mexido.

### Erros meus na segunda passada

1. O perfil das barras (1,27, 1,53 e 1,78 acima de 2,695) estava 12 cm alto. O par da 48 já mostrava 0,55° de diferença e eu o tinha dado como bom.
2. Dei a testeira leste como 0,28 "medida pela 5 e pela 49". As duas dão 0,16.
3. Tratei as faixas paralelas a v, na 49, como uma faixa solta. Eram o fim da sequência da passarela, a melhor régua do trecho.
4. No cel102, uma troca de texto no roteiro da bateria alterou também o caminho de uma pasta. Empates de dentro e de fora, furos do chão, comparações, intrusão, solo e atravessamento rodaram sem os pontos extras. Os resultados foram descartados e a bateria inteira foi refeita no cel103.

## Ala oeste: a laje estava 0,30 m alta demais, e o forro do térreo com ela (22/12/2026; cel103 → cel121)

Continuação do achado que ficou registrado na seção anterior ("o corredor de cima da ala oeste está alto demais").

### A medida que decidiu

**1. Vigas no plano da parede leste, pela 17 e pela 22.** As duas esferas foram ligadas por nove pontos comuns das janelas de grade. A 22 fica 0,07 a 0,11 m abaixo da 17 (± 0,03). A posição dela ao longo do corredor **não** saiu desse ajuste: estava presa a ± 0,2 m por uma prioridade no próprio cálculo (ver a parte seguinte). No plano u −14,62:

| Peça | Esfera 17 | Esfera 22 |
|---|---|---|
| Base da primeira viga (v 2,9) | 2,62 | 2,64 |
| Base das vigas seguintes (v 4,5; 6,0; 7,5 a 7,7) | 2,62; 2,61; 2,62 | 2,64; 2,66; 2,65 |
| Chapa (topo da viga) | 2,87 | 2,89 a 2,95 |
| Friso da parede, 4 e 5 pontos | 2,52 a 2,55 | 2,57 a 2,59 |

O modelo tinha 2,95 para a base das vigas e 3,20 para a chapa.

**2. Parede como régua.** Na perpendicular da parede, a distância é a mesma para o chão e para o forro, e a altura sai de tan(forro)/tan(chão) × 1,75:

| Esfera | Base da viga | Chapa ou forro |
|---|---|---|
| 26 | 2,69 | 2,95 |
| 28 | 2,64 | 2,91 |
| 38 | 2,79 | 2,98 |
| 25 (sala, 3 paredes) | — | 2,94 a 2,97 |
| 27 (sala, 2 paredes) | — | 2,92 e 2,93 |

**3. Por que a medida antiga errou.** O estéreo 28 × 32 dava 2,95 e 3,35. As vigas são todas iguais, e casar cada uma com a vizinha errada também fecha. Pela razão entre topo e base, as esferas aceitam 0,90 ou 1,26 m acima da câmera, e o estéreo caiu na segunda. A régua da parede só aceita a primeira.

**Indícios antigos que apontavam para isto:** do ginásio, as venezianas do corredor liam 0,18 m mais baixo que pelo corredor (nota em `medidas.csv`); e a borda da longarina da escada azul chega a 2,94 m em v 15,75, quando o piso estava em 3,34.

### O que mudou

1. **Chapa do forro** do corredor oeste 3,20 → 2,90; **vigas** 2,95 → 2,64; **piso de cima** 3,34 → 3,04. Tudo relativo ao chão logo abaixo.
2. **Ala sul de cima** (`ZU`) 3,37 → 3,04, no mesmo nível do corredor. As esferas 52 e 53, ligadas por 12 pontos comuns, têm as câmeras no mesmo nível (0,02 a 0,06 m). As poses 52 a 59 descem junto.
3. **Vigas transversais** reposicionadas (30, a cada 1,4 a 1,8 m; relidas de novo na parte seguinte) e viga longitudinal junto à parede leste.
4. **Corredor de cima** começa em v 2,7, e não em 4,9. A ponte da cantina fica com 5,4 m e sobe 7,4%; painéis azuis dos dois lados dela.
5. **Parede alta com janelas:** u −13,35 → −14,75. A quina sai em (−14,78; −0,55) pela 17 e pela 49. As janelas ficam em v 0,07 a 2,75 e 3,39 a 6,05, com peitoril a 4,67.
6. **Sai** a parede solta de u −15,73 a −14,7 em v −0,55, que nenhuma foto mostra, e o guarda-corpo de v 4,9 atrás da parede alta.
7. Forros das salas 25 e 27, da alcova, do corredor e da sala ao lado do laboratório acompanham a laje.
8. Escada azul: 20 espelhos de 0,152 m.

### Segunda parte: a parede oeste estava 0,5 m longe, e duas esferas 1,4 m fora do lugar

**O sinal.** A auditoria do cel111 melhorou nas esferas 22, 27, 31, 49 e 52 e piorou nas 26 (0,688 → 0,837), 28 (0,911 → 0,934) e 54 (1,203 → 1,479). No par foto × modelo da 26 e da 28, a parede oeste aparecia maior na foto, e a leste, do tamanho certo.

**1. Parede oeste: u −20,0 → −19,5.** Ortofoto do chão e do tampo da mureta, na frente de cada câmera:

| Esfera | Frente da mureta, no chão | Frente, no tampo (z 0,38) | Face da parede |
|---|---|---|---|
| 26 | −19,12 | −19,12 | −19,46 |
| 28 | −19,08 | −19,10 | −19,46 |
| 32 | −19,06 | −19,06 | −19,42 |
| 38 | −19,22 | −19,23 | −19,61 |

A frente cai no mesmo lugar nos dois planos, o que confirma a altura de 0,38 m (era 0,45, suposta). O fundo da mureta é de 0,34 a 0,385 m; o modelo tinha 0,85. O erro vinha de só a frente ter sido medida: o fundo era suposto e a parede foi posta atrás dele. A leitura antiga "no plano u −19,99" usava esse plano como hipótese, não o media.

Ao norte de v 6,6 a passagem continua em −20,0: a 22 vê o portão azul correr por trás da parede amarela do corredor. O dente fica ali.

**2. Peças da parede, relidas no plano certo:**

| Peça | Antes | Agora |
|---|---|---|
| Mural | 3,30 m de largura, z 1,1 a 2,5 | 2,40 m, z 1,25 a 2,38 (28 e 32) |
| Pilares | 0,30 m, em posições irregulares, um deles 2,9 m fora | 0,18 m, a cada 5,7 a 6,1 m |
| Banco de pastilha | 0,45 m, como a mureta | 0,50 m (22 e 26); faixa de pastilha até 1,10 m (era 0,95) |
| Fim da mureta | ia até v 53 | v 48,4 (38) |
| Claraboia | borda interna em −18,9; três trechos | −18,6 (cinco esferas); um vão de pilares sim, outro não |
| Viga longitudinal oeste | não existia | da parede a u −19,28 |
| Cor da pastilha | azul com listras | cinza-lilás (0,68; 0,67; 0,70), 22 e 26 |

**3. Esferas 26 e 28, e as salas 25 e 27.** Com a parede certa, o mural saía em v 28,46 a 30,84 pela 28 e em 29,82 a 32,25 pela 32. As posições ao longo do corredor vinham desde o começo com "cerca de ± 1 m", e isso nunca tinha sido fechado. A testemunha que decide é a **31**: ela está presa à grade do ginásio, fica fora do corredor e vê o mural inteiro em v **29,64 a 32,11**. A 32 está certa; a 28 e a 26, encadeadas entre si, estavam ao norte do lugar.

| | Antes | Agora |
|---|---|---|
| Esfera 26 | (−17,45; 19,40) | (−17,47; 20,80) |
| Esfera 28 | (−17,50; 28,00) | (−17,55; 29,42), rumo 169,50 |
| Esfera 25 e sala laranja | v 20,10; sala 16,44 a 23,30 | v 21,30, rumo 82; sala 17,54 a 24,40 |
| Esfera 27 e sala rosa | v 26,95; sala 23,46 a 29,75 | v 28,05; sala 24,56 a 30,85 |
| Pior diferença entre esferas para a mesma peça | 1,43 m | **0,24 m** (a 31 vê o mural a 11 m) |
| Manchas do piso, 28 × 32 (6 janelas) | 1,4 m | **0,00 m** |
| Manchas do piso, 26 × 28 (6 janelas) | 0,1 a 0,2 m | **−0,02 a +0,03 m** |

O valor fino veio do **piso**. A tinta azul descascada tem manchas únicas, e a correlação das plantas da 28 e da 32 dá pico único nas seis janelas (0,40 a 0,76, contra 0,10 a 0,17 do segundo pico). É a medida mais precisa desta rodada, e não usa altura, parede nem peça modelada.

`corredor_comuns.py` (novo) faz essa conta. As leituras ficam em `data/rogacionista/corredor_comuns.csv` como ângulos na foto, que não dependem da pose. `corr_piso.py` (novo) faz a do piso.

**Confirmação que não entrou na conta:** com o deslocamento, a sala rosa encosta na parede da alcova (v 31,0), e a parede norte da laranja cai em v 17,39, onde a 26 vê acabar o recuo da escada. Os dois blocos "sem foto" que eu tinha posto para tampar os vãos (`bloco_alcova` e `bloco_laranja_N`) saíram.

**Pendência antiga resolvida:** o "avental de granilite" que só a 28 via começar em v 29,55 (20/12/2026) era a soleira da alcova. Na pose nova ele começa em 30,8 pela 28 e em 30,9 pela 32.

**Por que ninguém viu antes: erro de método.** Eu tinha escrito que as plantas do piso das esferas 28, 32 e 38 "concordam entre si a menos de 1 cm" e que "as poses das esferas 32 e 38 estão certas". O `campo_piso.py` descarta todo deslocamento maior que um quarto da janela, isto é, 0,32 m naquela rodada. Com um erro de 1,4 m ele só podia devolver coincidências perto de zero. Era um teste que não podia reprovar. A ferramenta leva agora esse aviso, e a busca larga com segundo pico fica no `corr_piso.py`. **A mesma ressalva vale para as outras conclusões tiradas do `campo_piso.py`** (22 × 26 "a 4 cm", 31 × 32 "a 1 a 5 cm"): a primeira já caiu; a segunda não se confirma nem se desmente, porque o piso de granilite não tem manchas (5 de 5 janelas ambíguas), e a 31 e a 32 ficam ligadas pelo mural e pela parede da alcova.

**4. Soleira que eu criei no corredor de cima.** Era a causa da piora da 54. A parede baixa do ginásio ia até 3,18 m, valor que só acompanhava o piso antigo; com a laje a 3,04 sobrava uma faixa de 14 cm de altura ao longo do corredor, de v 11,7 a 48,2. Desceu para 3,02, e a 54 voltou a 1,203° (p90 7,39), igual ao cel103. Uma varredura de raios sobre todo o piso da ala não achou outra sobra desse tipo.

**Isto corrige uma conclusão anterior.** O deslocamento de 0,85 a 0,9 m das duas salas (seção "Salas laranja e rosa deslocadas") estava no sentido certo e era insuficiente. Ele alinhou as salas à 26 e à 28, que também estavam erradas. Ali eu tinha escrito que o deslocamento ficava restrito às salas porque o trecho sul conferia com a 32: a contradição entre a 28 e a 32 já estava à vista.

### Posição transversal das esferas 25, 26, 28 e 32 (só poses; o GLB não muda)

**O sinal.** Do cel114 para o cel118 a auditoria da 26 foi de 0,493 para 0,739, pior que no cel103 (0,688), e a da 28 de 0,516 para 0,688. Entre os dois eu tinha levado as poses aos valores da correlação do piso, inclusive em u.

**O teste.** Auditoria do mesmo GLB com a esfera em poses vizinhas (variável AJG, sem tocar nos arquivos). Mediana, p90:

| Esfera | Pose do cel118 | Melhor | Vizinhas |
|---|---|---|---|
| 26 | u −17,37: 0,739, 3,15 | **u −17,47: 0,418, 2,96** | −17,42: 0,590; −17,52: 0,516; v 20,68: 0,590; v 20,90: 0,516; rumo 263,7: 0,493 |
| 28 | u −17,46, rumo 169,75: 0,688, 2,41 | **u −17,55, rumo 169,25: 0,344, 2,46** | u −17,52: 0,418; −17,60: 0,590; rumo 168,95: 0,493 |
| 32 | u −16,40: 0,418, 2,46 | **u −16,45: 0,344, 2,38** | −16,35: 0,418; −16,49: 0,344, 2,79 |
| 25 | v 21,2, rumo 83: 0,762, 3,61 | **v 21,3, rumo 82: 0,688, 3,09** | v 21,2: 0,688, 3,61; v 21,1: 0,860 |

- **v se confirma** na 26 (mínimo em 20,80) e, na 28, pelo piso: com v 29,34 as 11 janelas válidas pedem +7 a +10 cm; com 29,42, de −2 a +2 cm.
- **O erro era só em u.** A correlação do piso dá a posição **relativa** entre duas fotos; não diz a que distância as duas estão da parede.
- **Rumo da 28: 169,50 ± 0,25.** A auditoria prefere 169,25, e as peças da parede em comum com a 32 preferem 169,75. Ficou o meio.
- **Conferência independente.** Pela distância medida até a parede oeste, a face sai em −19,48 (26) e −19,50 (28).

`corredor_comuns.py` saía com código de erro mesmo quando aprovava (booleano do numpy no sys.exit); corrigido e testado nos dois sentidos.

### Laje do hall no forro da sala laranja (cel117)

A laje do hall de cima atravessava em 1 cm o forro da sala laranja e aparecia como mancha cinza (esfera 25, az −140 a −90). A face de baixo passou a ZC_ − 0,10. A varredura dos forros deixou só uma faixa de 5 cm a 2,90 m junto à parede oeste da sala laranja.

### Vidro sobre a escada externa (cel118)

- **Como apareceu.** No cel117 o ceu_fechado subiu de 98 pontos e 637,1 graus² para 101 e 662,5; +26,8 graus² eram da esfera 17 (az 158 a 175, el 30 a 34). Ao baixar o piso, a mureta de u −20 desceu a 3,99, mas o vidro tinha a cota escrita como número (4,34): **fresta de 30 cm, defeito desta rodada**.
- **O que a foto mostra.** Emendar os 30 cm esconderia um erro mais antigo: **a mureta não existe**. A esfera 49 vê o terreno pelo vidro, da verga até abaixo de el −20 (az 127 a 170).
- **Medida.** No plano u −20,06, três linhas da 49 saem horizontais, com amplitude de 6 a 10 cm: verga 5,49, travessa marrom 2,96 e peitoril marrom 2,05. Os montantes escuros ficam em v 3,85, 2,66, 1,48 e 0,30 (passo de 1,18 a 1,20). A horizontalidade não fixa o plano: de u −19,4 a −20,4 a amplitude fica entre 5 e 11 cm. O plano vem da parede do térreo.
- **Contradição entre as fontes.** A 17, do térreo, vê a parede inteira até cerca de 2,39 m em v −1,8, acima do peitoril da 49. O peitoril ficou em **2,45**. A diferença, de pelo menos 0,34 m, é da mesma ordem da ligação de altura entre os pisos, em aberto. Travessa e montantes são de fonte única (49).
- **De v 2,2 a 4,9** o vidro começa na travessa, porque o pilar bege e o portão azul lidos pela 22 vão até 2,9. Somado o 1,35 m que a 22 pede, o pilar cai em v 3,55 a 4,15, onde a 49 vê o batente do vidro (v ≈ 3,9): **indício independente a favor de mover a 22**, na próxima rodada. A parede de v 4,9 deve recuar junto.
- **Conferência.** Nas esferas 17, 22, 48, 49 e 53 o ceu_fechado voltou a 1 ponto na 17; a 49 segue com 6, dois a mais que no cel103.

### Superfícies coincidentes que esta rodada criou (cel120 e cel121)

A bateria do cel119 acusou empates (duas cores no mesmo plano, que piscam no visualizador): de 173 para 379 raios no interior e de 5 para 259 no exterior.

| Plano | Raios | Causa | Correção |
|---|---|---|---|
| z 3,00, sobre a escada externa | 202 dentro, 31 fora | topo da travessa marrom no plano do topo da laje da passagem | travessa até 3,01 |
| z 2,90, junto à parede oeste | 223 fora, 4 dentro | pintura, azulejo, pilares e vigas transversais subiam por dentro da viga longitudinal nova e acabavam no topo dela; vistos de cima, pela claraboia | os três primeiros param na face de baixo dela (2,52), e as vigas começam na face leste (u −19,28) |
| v −1,90 | 5 (2 no cel103) | ponta do caixilho no plano da ponta da faixa branca | caixilho 1 cm mais curto |
| z 2,515 e z 3,04 | 7 | base de duas portas no plano do piso delas, vista por baixo | portas 5 mm acima |

**Fresta de 5 cm sobre a parede oeste.** O vidro da claraboia fica em 2,95 e a parede acabava em 2,90 (`frestas_raios.py`, v 6,6 e 6,25). A parede sobe até o vidro nos vãos dele. O detalhe real desse encontro não se vê em nenhuma foto.

### Resultado: cel103 (último commit) × cel121

Auditoria (mediana em graus, p90), 24 esferas, cada modelo com as suas poses:

| Esfera | cel103 | cel121 |
|---|---|---|
| 28 | 0,911; 3,47 | **0,344; 2,41** |
| 32 | 0,688; 2,92 | **0,344; 2,41** |
| 26 | 0,688; 3,20 | **0,418; 3,07** |
| 38 | 0,665; 3,86 | **0,493; 2,11** |
| 17 | 1,009; 4,89 | **0,934**; 4,96 |
| 22 | 0,590; 2,73 | **0,516**; 2,73 |
| 37 | 0,493; 3,13 | **0,418; 3,09** |
| 49 | 0,590; 2,75 | **0,516; 2,58** |
| 25 | 0,739; 3,44 | **0,688; 3,09** |
| 27 | 0,688; 4,81 | 0,688; **3,95** |
| 31 | 0,344; 4,60 | 0,344; **3,47** |
| 53 | 0,516; 2,96 | 0,516; 3,09 |

As outras doze (29, 30, 46 a 48, 52 e 54 a 59) ficaram iguais. Nenhuma mediana piorou; o p90 subiu na 17 (0,07) e na 53 (0,13). As 54 a 58 continuam acima de 1°: o andar de cima da ala oeste ainda não foi relido.

| Verificação | cel103 | cel121 |
|---|---|---|
| Empates: esferas, interior, exterior (raios) | 13, 173, 5 | **10, 161, 5** |
| Frestas finas | 173 componentes, 119 grupos | **165, 114** |
| Frestas médias | 3 699, 472 | **3 697, 465** |
| Componentes de fundo cercados | 9 611 | **9 284** |
| Céu do modelo onde a foto não é céu (`ceu_foto`) | 35 manchas, 1 078,3 graus² | igual |
| O mesmo, sem as telas | 40, 1 178,5 | **38, 1 159,4** |
| Céu cercado (`ceu_fechado`) | 98, 637,1 | **93, 634,7** |
| O mesmo, sem as telas | 100, 661,0 | **95, 655,0** |
| Peças que atravessam outras | 1 408 de 19 358 grupos | **1 392 de 19 360** |
| Fotoconsistência A (esferas entre si) | 830 células, 121 grupos | **775, 111** |
| Fotoconsistência B (modelo × fotos) | 9 035, 610 | **8 660**, 612 |
| Furos no chão; raios que o atravessam | 0; 6 | 0; 6 |

- `verso_fotos`, `intrusao`, `testa_geo`, `testa_medidas` e `testa_dados`: 0 falhas. Nove rotas a pé livres. Todos os 122 grupos do modelo estão apoiados.
- `testa_modelo` acusa a mesma laje em balanço candidata do cel103 (6,1 m², u 13,30 a 14,35, v −43,34 a −36,74), no exterior, que não foi mexido.
- `ceu_fechado` por esfera: a 22 baixou 3,7 graus² e a 49 subiu 3,1 (fundo do ginásio, em aberto).
- **Não feito:** a conferência no Chrome. A janela respondia com tamanho 0 × 0 e depois a conexão caiu. No lugar dela, pares foto × modelo das esferas 28 e 49.

### Hipóteses testadas e descartadas

- **Passagem em rampa entre o corredor e o hall da 52.** Eu a afirmei por uma coincidência de 0,31 m. O ajuste com 12 pontos comuns deu as duas câmeras no mesmo nível: a passagem é plana, e os 3 degraus descem para um patamar com porta de vidro.
- **Chão da passagem oeste 0,3 m abaixo do pátio.** O topo do portão sai em 2,67 pela 15 (pátio) e 2,66 pela 17 (passagem).
- **Valor intermediário de 2,85 para a chapa.** Dependia da diferença entre os dois sistemas de altura, que não está resolvida. Ficou a medida local, que não depende dela.

### Em aberto, para um ajuste global do lado oeste

- **Esfera 22 e a escada azul, ao longo do corredor.** Com a 26 no lugar, a 22 está cerca de **1,35 m** ao norte de onde deveria: uma janela do piso sem ambiguidade dá 1,35, e as outras se confundem com as juntas, que se repetem; o fim da pastilha sai em 16,05 pela 22 e em 17,17 pela 26. Testei o elo com a 17 impondo à 22 de −1,5 a +2,0 m: o custo não muda (2,8 a 3,0), e só varia a escala do trecho (parede leste de −14,76 a −14,23). **A 17 não prende a 22 ao longo do corredor; quem a prende é a 26.** Com ela vão o portão azul, as duas janelas de grade, a escada azul, a 53 e a ponte da cantina. É o próximo passo, numa rodada própria.
- **Esfera 38.** O piso pede **−0,78 m** (3 de 8 janelas sem ambiguidade, −0,67 a −0,82; correlação de só 0,35) e o pilar 5, −0,5. A veneziana da parede leste pede o contrário, o que sugere também erro de rumo. Com ela vão as janelas altas, o portão do fim e a ligação com o pátio coberto.
- **Diferença de altura entre o térreo e o andar de cima.** Os seis pontos que a 17 e a 49 têm em comum na parede v −0,55 dão de 0,05 a 0,33 m, conforme a posição da parede. O portão visto pela 15 e o cano visto pela 48 pedem mais. O piso a piso de 3,37 m pode estar baixo.
- **Sala 17.** A 51 põe a face de dentro da parede oeste em u −12,84, e a face de fora está em −14,75. As janelas são as mesmas (2,71 e 2,75 m de largura por dentro, 2,68 e 2,66 por fora).
- **Posição da 53.** Entre a 49 e a 53, as larguras pedem cerca de 1 m a menos do que as poses dão.
- **Hall da 52.** O ajuste dá a 52 em (−8,6; 17,5), rumo 351,5°, contra (−8,5; 16,5), 344°. A parede norte fica em v 15,5, e não 14,1; o guarda-corpo em u −11,9 e v 16,85. O hall inteiro precisa ser relido.
- **Degrau de 15 cm** em v 15,6 (26, 28 e 32): o piso da passagem é uma plataforma, e a faixa vermelha é a rampa que o vence. A "faixa vermelho-escura" ao lado, desenhada como pintura, é a face lateral dessa rampa. O chão do modelo é plano.
- **Fundo do ginásio visto da 49** (az 91 a 95, el 4 a 5; cerca de 3 graus²). A laje das salas, 33 cm mais baixa, descobriu mais de um vão entre o telhado delas e a viga de v 48, que o cel103 já deixava ver. A foto mostra ali uma superfície marrom que não identifiquei.
- **O friso, as nervuras da chapa e a claraboia** junto à parede oeste não foram redesenhados.

### Erros meus nesta rodada

- Informei ao usuário a mediana da 26 (0,493) e da 28 (0,516) medida no cel114, e depois mexi nas duas poses sem refazer a auditoria: ela tinha piorado.
- Baixei o piso de cima sem procurar as cotas escritas como número no gerador: daí a fresta de 30 cm sobre a escada, que só o ceu_fechado acusou.
- Dei o cel118 como pronto para fechar antes da bateria completa, com 460 raios de empate novos dentro dele.
- Anunciei a parede da ala como corrigida antes de ver a auditoria, que piorou em três esferas. A piora apontava para dois erros reais e antigos.
- Anunciei três provas independentes para o piso a 3,05 m quando só duas valiam. A terceira era a coincidência do hall.
- Dei a passagem como rampa antes de testar.
- Registrei, na seção anterior, a estimativa de 2,8 a 2,9 m para o piso. No sistema do chão são 3,04; no sistema do andar de cima as fotos dão 2,75 a 2,9. Os dois números só se reconciliam no ajuste global.

## Passagem e corredor oeste: a câmera estava a 1,86 m, e não a 1,75 (22 e 23/12/2026; cel121 → cel150)

O próximo passo registrado era "mover a esfera 22 cerca de 1,35 m para o sul". **Estava errado, no tamanho e no sentido.** A 22 foi 0,55 m para o norte, e a causa não era ela.

### Como o 1,35 m caiu

1. **O piso da passagem não é um plano só.** A faixa vermelha é um rebaixo entre dois tablados azuis. Na 26 a face do degrau sul mede 0,14 a 0,15 m; na 17 a do norte mede 0,11. Comparar as plantas da 22 e da 26 no mesmo z, como eu tinha feito, desloca tudo o que está sobre o tablado.
2. **Ajuste com a altura de cada ponto livre** (`ajuste_passagem_oeste.py`): quinas, janelas, dois pilares, degrau, caixa do banco e uma grelha metálica que fica debaixo da 22 e que a 17 e a 26 veem de longe. Resíduos quase todos abaixo de 0,1°.
3. **Resultado:** entre a 17 e a 26 o modelo tinha 22,75 m, e as fotos, com a câmera a 1,75, dão cerca de 20,1.

### Qual das pontas, ou a escala?

As duas pontas têm âncora fora dessa cadeia: a 17 pela rampa, a 48 e a 49; a 32 pela 31 e pela grade do ginásio. A foto aérea de 2021 as confirma: a cobertura da rampa termina em v −4,2 (patamar do modelo em −4,34) e a borda norte do ginásio está em 18,6 (18,7). Restava a escala, isto é, a altura da câmera:

| Fonte | Câmera |
|---|---|
| Fechamento entre as âncoras, sem usar nenhuma das outras | 1,886 ± 0,018 m |
| Trecho 32 a 38 (15,02 m com 1,75, contra 15,9) | 1,86 ± 0,05 m |
| Portão a leste da 17: 2,66 m por ela e 2,67 pela 15, que está no pátio (1,75 provado pelos pedestais); a 17 está 0,11 m abaixo do piso do portão | 1,86 ± 0,04 m |
| Azulejo da parede oeste, passo aparente de 0,1472 a 0,1492 m (`passo_azulejo.py`) | 1,85 a 1,90 se for o de 15,5 cm com junta; **1,76 a 1,82 se for o de 15** |

O azulejo **não decide sozinho**: os dois formatos existem no mercado. Com o de 15 cm, as âncoras deixariam de fechar por 1,85 ± 0,45 m. Adotado **1,865 m** acima da faixa e do corredor. O ajuste final dá 1,876 ± 0,016.

O passo "0,19 m" do azulejo registrado antes vinha do plano de parede errado (u −20).

### Conferências que não entraram no ajuste

- **Pé da escada externa:** os três pares (17 × 22, 17 × 26, 22 × 26) o punham em v 2,85, 2,63 e 3,25; no primeiro ajuste, antes de o ponto entrar nele, passaram a 2,70, 2,65 e 2,80.
- **Pilares da parede oeste:** 8,5; 14,95; 21,1; 27,4; 33,55; 39,6; 45,5; 51,95. Vão médio de 6,2 m (5,9 a 6,45). Antes o primeiro vão era 7,2 e os outros de 5,8 a 6,2.
- **Topo da escada azul:** a 53, cuja posição não mudou, põe as quinas do guarda-corpo em u −14,65, −13,2 e −12,04 e v 15,2. A escada, reposicionada pela 22 e pela 26, está em u −13,3 a −12,06 e chega em v 15,3.
- **Salas laranja e rosa:** as larguras maiores encostam na parede do ginásio. O "muro" de 0,88 m de espessura que preenchia o vão (u −8,28 a −7,4) era suposto e saiu; a parede entre as salas e o ginásio ficou com 0,19 m (ver a seção das salas).

`corredor_comuns.py`, com as distâncias corrigidas pela escala: a pior diferença entre esferas para a mesma peça cai de 0,24 para **0,12 m** (0,10 antes do ajuste fino dos rumos pela auditoria). Essas leituras entram no ajuste; o ganho mostra que a escala as concilia, não é prova independente.

### Poses

| Esfera | Antes | Agora |
|---|---|---|
| 17 | (−16,3; −1,95), rumo 86,26, z 1,75 | (−16,3; −1,95), rumo 86,2, z 1,75 |
| 22 | (−16,53; 9,8), rumo 254, z 1,75 | (−16,53; 9,25), rumo 254,1, z 1,75 |
| 25 | (−11,66; 21,3), rumo 82, z 1,75 | (−11,16; 20,665), rumo 83,15, z 1,865 |
| 26 | (−17,47; 20,8), rumo 264, z 1,75 | (−17,52; 19,85), rumo 263,9, z 1,865 |
| 27 | (−11,72; 28,05), rumo 84,5, z 1,75 | (−11,144; 27,93), rumo 84,3, z 1,865 |
| 28 | (−17,55; 29,42), rumo 169,5, z 1,75 | (−17,56; 29,06), rumo 169,4, z 1,865 |
| 32 | (−16,45; 33,2), rumo 173,5, z 1,75 | (−16,46; 33,09), rumo 173,3, z 1,865 |
| 38 | (−17,28; 49), rumo 171,25, z 1,75 | (−17,17; 49), rumo 170,6, z 1,865 |
| 52 | (−8,5; 16,5), rumo 344, z 5,07 | (−8,5; 16,5), rumo 344, z 5,12 |
| 53 | (−16,613; 17,039), rumo 166,58, z 4,85 | (−16,613; 17,039), rumo 166,58, z 4,9 |
| 54 a 59 | z 4,676 a 4,755 | z 4,726 a 4,805 (acompanham o piso) |

### Níveis de piso (não desenhados)

O tablado da passagem está no nível do pátio, que é o zero do modelo. **A faixa vermelha, o corredor, as salas, a alcova e o ginásio estão cerca de 0,14 m abaixo**, sem degrau entre si. O modelo continua plano. Rebaixar só o corredor criaria soleiras que não existem; rebaixar também o ginásio é uma mudança grande, em aberto. Enquanto isso o forro fica em 3,00 m e as vigas em 2,79, entre o medido sobre a passagem (2,93 e 2,66) e sobre o piso do corredor (3,10 e 2,88). Piso de cima: 3,09, com laje de 9 cm. Testei também 2,95 e 2,71 (cel140): nas esferas 26 e 28 a fração do contorno a menos de 1° caía de 0,735 para 0,673 e de 0,704 para 0,667.

### Peças novas ou refeitas no recuo da escada azul

| Peça | Antes | Agora | Fontes |
|---|---|---|---|
| Dois pilares brancos na borda do corredor | **não existiam** | (−14,78; 12,71) e (−14,78; 14,87), 0,19 m | 22 e 26 |
| Face sul do bloco da Sala 17 | v 8,2, com uma parede solta em 7,85 e um vão na quina | v 7,58, contínua, com barra azul | 17, 22 e 26 |
| Grade de ferro entre o bloco e a parede da escada | não existia | u −11,7, v 7,6 a 9,5, topo a 2,9 | 22 e 26 |
| Parede da escada | barra azul até 1,05 m | creme até o chão | 22 e 26 |
| Portão de barras no fim do recuo | não existia | v 15,4 a 16,6, topo a 2,5 | 22; 26 por trás do vidro |
| Escada azul | pé em v 10,77, degraus vazados, sem barras | pé em 10,63, pisada de 0,246, espelhos fechados, guarda-corpo de barras | 22 e 26 |
| Portas das salas laranja e rosa | só o vão | painel de vidro, vão e painel cego branco: 18,71 a 20,73 e 28,21 a 30,16 | 26 e 28 |
| Janelas das salas | 22,1 a 24,35 e 25,4 a 27,35 | 21,49 a 23,97 e 24,57 a 26,92, com peitoril escuro | 26 e 28; a borda norte da primeira sai em 21,49 e 21,56 |
| Pilares salientes entre as salas e na quina da alcova | não existiam | v 24,01 a 24,28 e 30,69 a 31,1 | 26 e 28 |
| Painéis azuis no topo da escada | não existiam | dois | 53 e 22 |
| Piso do hall de cima, v 17,3 a 18,6 | **aberto**: via-se o teto da sala laranja | contínuo | 53 |

O corredor de serviço atrás da grade é **estimado**: só se vê o começo.

### As duas salas, refeitas (cel143 → cel146)

A bateria do cel143 mostrou a esfera 25 **pior** que no commit anterior (mediana 0,688 → 0,860). A causa era minha: eu tinha posto a câmera das salas a 1,80 m como "estimativa", e aberto a sala laranja até 7,39 m de comprimento para encostar nas peças vizinhas.

1. **Planta retificada do piso.** Juntas e rodapés saem retos. A razão entre largura e comprimento é 0,955 na foto e era 0,888 no modelo, e as juntas pedem a 25 girada 1,05°: rumo 83,05.
2. **Ressecção da 25** (`resseccao_sala_laranja.py`, `sala_laranja_pontos.csv`), só com alvos medidos por outras esferas e vistos pela porta e pelos vidros: dois pilares do recuo, duas vigas, pé do banco, porta e janela. Resultado: (−11,16 ± 0,05; 20,66 ± 0,03), rumo 83,17 ± 0,31, maior resíduo 0,8 σ. Sem porta e janela dá o mesmo: (−11,17; 20,66).
3. **Altura.** A ressecção livre dá z 1,823 ± 0,034 com o piso do corredor em −0,09, isto é, 1,91 acima dele. **Ela não fixa a altura sozinha.** Adotei 1,865, a do corredor, porque com ela a parede leste cai em −7,59, a 0,19 m da face do ginásio (−7,4, de outras esferas), e a sul em 23,97, na borda da janela lida do corredor. Com 1,92 a parede leste ficaria em −7,48, a 8 cm da face do ginásio.
4. **Esfera 27, com o mesmo 1,865:** largura de 6,81 m, contra 6,79 na 25. Porta e janela lidas de dentro: 28,23 a 29,50 e 24,63 a 26,98; pelo corredor, 28,21 a 29,51 e 24,57 a 26,92. Isto **resolve** a pendência antiga do vão da porta da sala rosa, que não batia por 0,27 a 0,59 m.

| Peça | Antes | Agora (elevações retificadas a 150 px/m) |
|---|---|---|
| Sala laranja | 6,56 × 7,39 m | 6,79 × 7,11 m |
| Sala rosa | 6,56 × 6,55 m | 6,79 × 6,53 m |
| Parede do corredor | 0,15 m em todo o comprimento | 0,35 m; 0,15 m só na copa da laranja |
| Vidro norte da laranja | **painel cego** | vão de 1,47 × 1,96 m com vidro; vê-se o recuo da escada |
| Ripas da laranja | **na parede leste** | de leste a oeste em v 18,45, fechando um nicho |
| Pilar preto da laranja | encostado na parede norte | solto, v 17,86 a 18,69, até o forro |
| Pia | 1,03 m ao longo da parede norte | 0,49 × 1,15 m, encostada na parede preta |
| Forro da laranja | plano | viga de v 20,99 a 21,48 e rebaixo sobre a copa, os dois a 2,63 m |
| Forro da rosa | rebaixo nos quatro lados (estimado) | só no lado leste, a 2,62 m, e uma viga de v 27,02 a 27,52 |
| Altura do forro | 2,91 m | 2,99 m (as fotos dão de 3,00 a 3,09; o piso de cima está a 3,09) |
| Portas | folhas perpendiculares, as duas ao norte | folhas na posição da foto: laranja com dobradiça ao norte, rosa ao sul |
| Luminárias | não existiam | quatro por sala, mais as pequenas dos rebaixos |
| Ar, TV, quadros, ventiladores, arandelas | até 0,5 m fora | relidos |

A pilastra preta da sala laranja (v 18,45 a 18,73) fica onde chega a parede norte do ginásio (v 18,5 a 18,7), medida por outras esferas.

Três pontos de vista das listas de verificação ficaram dentro da parede sul da sala laranja, que recuou, e passaram de v 24,0 para 23,7. Os números abaixo usam as listas corrigidas.

### O que a bateria do cel146 mostrou, e a escada externa (cel146 → cel150)

A bateria do cel146 deu frestas **idênticas** às do cel143, embora as salas tivessem sido refeitas. Conferi: as salas são fechadas e nenhum raio sai delas; tirando de propósito as peças acima de um ponto da sala laranja, 26 829 raios passam a sair. O teste enxerga. Mas a lista de pontos tinha pouco no corredor, e uma varredura mais densa (salas, copa e corredor, a três alturas, e as poses atuais) achou o que ela só tocava em um ponto.

| Defeito | Causa | Correção |
|---|---|---|
| Faixa aberta de 10 cm na janela oeste, z 2,90 a 3,00 (esfera 17) | 2,90 escrito à mão no vidro, o nível antigo do corredor; **criado por mim nesta rodada**, ao subir o piso | o vidro segue o nível do corredor |
| Vão de 25 cm na ponta da mesma janela, v 2,20 a 2,45 | o mesmo: 2,20 era o começo antigo da parede | vidro até 2,45 |
| Fenda de 3,7 × 19 cm no canto do forro de cima (esfera 53) | viga curta | viga até a parede |
| Ponta do forro da alcova no plano de uma parede | a parede recuou | forro até u −7,87 |

O céu novo da esfera 22 (0,81 grau²) é a vista por cima da escada, não fenda.

**A escada externa estava errada, e a faixa de céu era só o sintoma.** Na foto da 17 a mureta clara sobe cheia até o painel azul; no modelo sobrava um vão entre as duas peças. Medida por duas esferas (`degraus_escada_externa.py`):

| Medida | Antes | Fotos | Agora |
|---|---|---|---|
| Espelhos | 14 iguais, mais um rodapé de 0,28 | **16** (22), o primeiro de 0,28 e os outros de 0,156 a 0,162 | 16; 0,28 e 0,151 |
| Inclinação | 0,56 | 0,544 (22); 0,549 e 0,526 (17, topo e base da mureta) | 0,50, presa pelo patamar em 2,54 |
| Mureta, altura vertical | 0,30 m | 0,55 (17) | 0,55 |
| Topo da mureta no pé | 0,30 m | 0,49 (22) e 0,45 (17) | 0,49 |
| Painel azul | solto, 2 cm acima | apoiado na mureta, até 0,95 (17) | idem |
| No patamar | mureta e painel acabavam no último degrau | seguem até o poste alto (49) | idem |

A escada foi ajustada ao patamar que existe no modelo. Com ele em 2,7 os números das fotos se reproduzem todos; ver "Em aberto".

### Resultado (cel121 → cel150)

| Teste | cel121 | cel150 |
|---|---|---|
| Faces coincidentes (raios): esferas, interior, exterior | 10, 161, 5 | 10, 162, 5 |
| Frestas nos 1 496 pontos: componentes; grupos finos; médios | 9 284; 114; 465 | 9 350; 115; 459 |
| Céu onde a foto não tem (`ceu_foto`; sem telas) | 1 078,3; 1 159,4 graus² | iguais |
| Céu cercado por peças (`ceu_fechado`; sem telas) | 634,7; 655,0 | 634,9; 655,8 |
| Peças que atravessam outras (`atravessa`) | 1 392 de 19 360 | 1 387 de 19 421 |
| Fotoconsistência, grupos A (fotos discordam) e B (modelo discorda) | 111 e 612 | 112 e 594 |
| Células de A e de B | 775 e 8 660 | 821 e 8 895 |
| Furos no chão, peças soltas, fotos vistas por trás, falhas de `testa_*` | 0 | 0 |
| Rotas a pé (9) | livres | livres |

O raio de empate a mais é isolado, em (−19,26; 4,75; 0), longe do que mudou. Os três grupos finos novos em relação ao cel121 junto a v 52,9 são barras da cerca do fundo. As células de A e B crescem porque as poses mudaram e as esferas passaram a cobrir mais superfícies em comum; os grupos de B diminuem.

**Auditoria, 24 esferas (mediana; p90), contra o cel121.** Melhoram quatro: 25 (0,688 → 0,344), 27 (0,688 → 0,344), 38 (0,493 → 0,418) e 17 (0,934 → 0,911; p90 4,96 → 4,77). **Pioram quatro:** 26 (0,418 → 0,516, com o p90 de 3,07 para 2,75 e a fração abaixo de 1° de 0,669 para 0,725), 28 (0,344 → 0,418), 37 (0,418 → 0,493) e 49 (0,516 → 0,590). As outras dezesseis ficam iguais. Na 26 o erro típico sobe e o grosso cai; na 28, na 37 e na 49 a piora é real e pequena.

Uma varredura mais densa (289 pontos na passagem, no corredor e nas salas) achou um defeito novo: 5 cm abertos no canto oeste do patamar, entre a mureta dele e a da escada refeita. A 49 mostra mureta e painel contínuos ali. **Corrigido no cel151.** O resto são vãos entre barras.

Não conferido no Chrome (sem acesso nesta rodada); a comparação foto × modelo foi feita por raios.

### Em aberto

- **Altura do patamar oeste. É o próximo passo.** O modelo o tem em 2,54 m. Os indícios não concordam entre si:

  | Fonte | Patamar |
  |---|---|
  | Degraus da escada externa (22), com o pé entre v 2,4 e 2,67 | 2,61 a 2,72 m |
  | Mureta da escada (17): 2,95 em v −1,9, menos os 0,21 dela | 2,74 m |
  | Guarda-corpo da rampa coberta, que sobe 7,9% em 33,9 m | 2,68 m |
  | Passarela, 8,5 ± 0,3% desde 3,37 m (48, 49 e 17) | 2,53 m |
  | Ponte da cantina quase plana na 49, se o piso de cima está a 3,09 | perto de 3,0 m |

  Três fontes ficam perto de **2,7**. A da passarela depende da altura do piso alto do auditório, e a da ponte, de o corredor de cima ser plano até ela. Mexe na rampa, no patamar, na passarela e na pose da 49.
- **Janelas altas da sala rosa.** São as mesmas que o ginásio mostra. A largura confere (2,34 e 2,33 m), mas elas ficam 0,11 a 0,25 m fora em v e 0,14 a 0,20 em z. Pode ser o desnível do piso ou a altura da câmera no ginásio (1,75 m, não conferida). Cada lado está na posição lida do seu lado.
- **Portão de barras do recuo:** cerca de 1,6° mais estreito que na foto da 22 (fonte única).
- **Corrimãos de tubo com volta no pé da escada externa** e a cor clara dos degraus: só a 22 os mostra; não modelados.
- **Desnível de 0,14 m** entre o pátio e o conjunto corredor–ginásio.
- **Esfera 38:** com a escala nova, o piso a põe em v 49,1 (está em 49,0), mas o pilar 5 pede cerca de +0,4 m. A contradição é de rumo ou de leitura, não de distância.
- **Hall da 52:** a 53 mostra uma parede ao norte e uma porta que o modelo não tem.
- Rampa coberta, esferas 5 e 49: medidas com 1,75 m. A largura da faixa vermelha é igual na 5, na 17, na 22 e na 26, o que sugere a mesma altura para a 5. Não verificado.

### Erros meus nesta rodada

- Escrevi no rascunho que o patamar ficaria perto de 3,0 m porque "a rampa coberta mede 8,5 ± 0,3%". **Essa medida é da passarela.** A rampa coberta tem 7,5% no modelo. Só vi ao conferir a origem do número.
- Subi o nível do corredor sem procurar os números escritos à mão que dependiam dele. Procurei agora na passagem, no corredor e nas salas: era só aquela linha.
- Pus a câmera das duas salas a 1,80 m sem medir e estiquei a sala laranja para encostar nos vizinhos. Só a bateria final mostrou.
- Registrei, como próximo passo, um deslocamento de 1,35 m para a 22 a partir de **uma** janela de piso, comparando superfícies de alturas diferentes. O sentido estava trocado.
- Aceitei "o tripé está a 1,75 m" para a ala oeste porque valia no pátio.
- Na rodada passada baixei o piso de cima mantendo a pisada da escada azul, o que mudou a inclinação medida.
- Na primeira passada **escalei** as janelas e as portas da parede leste em vez de relê-las: ficaram 3° fora, e a auditoria da 26 e da 28 piorou até eu ler as fotos de novo.
- Datei como 23/12 textos que eram de 22/12.
- No primeiro ajuste supus a 17 e a 22 em cima do tablado; elas estão na faixa.
- Subi o piso de cima para 3,14 e desloquei o fim do guarda-corpo da cantina; a 49 e a 53 desmentiram os dois, e voltei atrás antes de fechar.

## Portal oeste, chapa azul e a prova circular do 1,75 m (23/12/2026; cel150 → cel153)

Fui medir a altura do patamar oeste e, ao pôr a foto da 17 ao lado do modelo, vi que tudo ao norte dela estava errado. A auditoria já apontava para lá: das esferas do térreo oeste, a 17 era a de pior mediana (0,911°).

As leituras estão em `tools/rogacionista/portal_oeste.py`. As correções usam as esferas 17, 15 e 5. A 22 não entrou em medida nenhuma e serviu de prova: mostra nos mesmos rumos o poste, a chapa suspensa e, atrás dela, a parede com barrado azul e janelas.

### O portal e a chapa: o que estava errado (cel150 → cel151)

| Lugar | Modelo (cel150) | Fotos | Fontes |
|---|---|---|---|
| Sob a chapa azul | mureta cheia de 1,1 m em 35 m de extensão, com escoras inclinadas a cada 2,1 m | **nada**: a chapa pende de postes a cada 4,42 m e o piso azul passa por baixo | 17, 5 (22) |
| Parede atrás da chapa, v −39,7 a −27,5 | **não existia**: o raio entrava 13 m no prédio | parede azul encostada nos postes, u −14,46, que acaba em v −27,5 | 5 |
| Forma da chapa | reta embaixo e curva para fora no alto; de v −39,85 | inclinada desde baixo (u −15,12 a 1,05 m; −15,35 a 2,6; −15,6 a 7,8); de v −40,65, com a ponta norte inclinada igual | 17 e 5; o topo bate em três leituras (−15,57, −15,59, −15,62) |
| Fim do corredor oeste | bloco de parede de 0,6 × 1,8 m que tapava metade do portão visto pela 15 | pilar solto, com recuo aberto atrás | 15 e 17 |
| Junto ao portão | parede de 1,4 m em v −3,41 | outro pilar solto, de 0,35 × 0,69 m, com mísula | 17 |
| Portão | duas folhas fechadas, montante no meio | **uma folha de correr**, de 3,09 m, num trilho em u −13,32 | 17 e 15 |
| Parede sul da sala junto ao portão | vidro de 3,3 m | parede lisa; o "vidro" da 15 era reflexo na tinta | 17 |
| Parede oeste dessa sala | branca, sem janela | barrado azul até 1,09 e janela com grade ornamental, v −4,97 a −8,2 ou mais, z 1,09 a 2,30 | 17 |
| Parede das salas, z 3,00 a 3,37 | faixa sem parede; acima, o rodapé e o barrado de dentro da Sala 18 apareciam por fora | branca e contínua | 17 |

### Por que confio nas medidas

- **Peças horizontais lidas nas duas pontas dão a mesma altura.** Topo do portão: 2,57 e 2,56 m. Barrado: 1,07 e 1,10. Janela: 2,30 e 2,31.
- **A folha mede 3,09 m e o vão que ela fecha, 3,04** (v −0,33 a −3,37 pela 15). O topo fechado, pela 15, dá 2,59 e 2,60.
- **Postes:** do primeiro (17) ao último (5) há 35,4 m, 8 vãos de 4,42. A 17, sozinha, mede 4,33.
- **Pilar do corredor:** v −3,81 a −3,08 pela 17 e −3,73 a −3,11 pela 15, que o vê do lado oposto.

### O portão: duas fotos, dois instantes

A pergunta antiga ("a 15 mostra fechado, a 17 mostra aberto") se resolve com uma folha só, de correr. Na 15 ela fecha o vão; na 17 está recolhida ao norte do pilar. O modelo adota **aberto**: a 17 está a 3 m dele, a 15 a 14 m, e o tour liga as duas por ali. Vale para a mesinha do recuo, que a 15 mostra como um banquinho mais a leste: fica a da 17.

### Sala junto ao portão

A divisa norte, suposta em v −7,6, passava no meio da janela que a 17 mostra. Foi para −8,6, e a sala W_12, cujo limite era "a sala junto ao portão", ficou com 3,68 m (eram 4,68). As duas continuam inferidas: nenhuma foi fotografada por dentro.

### Canto do patamar

A varredura densa do cel150 achou 5 cm abertos entre a mureta do patamar e a da escada que refiz na rodada anterior. Na 49 as duas são uma peça só, que vira o canto, e o painel azul também. Fechado.

### Os pedestais do pátio: 1,39 m, e não 1,70 (cel151 → cel152)

O portão só fechava com a câmera da 15 a 1,86 m do piso, e não a 1,75. Fui medir a 15 nos pedestais das colunas vermelhas, de onde vinha o 1,75, e o ajuste não fechava: resíduo de 1,3°, quase todo numa quina. Com o **lado do pedestal livre**, caiu para 0,14°.

O lado de 1,70 m nunca tinha sido medido. O registro dizia "largura 1,7 m" sem fonte, e `altura_por_pedestal.py` e `base_pedestal.py` calculavam a altura da câmera com ele. **A prova do tripé a 1,75 m era circular.**

O rumo de uma quina não depende da altura da câmera, e a posição das colunas vem de rumos de 12 fotos. Então a largura angular dá o lado, e a depressão da base dá a câmera. `patio_conjunto.py` resolve tudo junto: 161 equações, 8 esferas (12 a 16, 43, 45 e 47), resíduo de 0,16°.

| Medida | Modelo | Medido | Agora |
|---|---|---|---|
| Lado do pedestal (C1, C4, C5, C6) | 1,70 | 1,393 ± 0,008 | 1,39 |
| Altura do pedestal | 0,36 | 0,437 ± 0,007 | 0,435 |
| Diâmetro da coluna vermelha | 0,70 | 0,604 ± 0,011 | 0,604 |
| Pedestal da C3 (`pedestal_c3.py`; 9 e 10) | 1,70 × 0,36 | 0,83 ± 0,02 × 0,17 ± 0,01 | 0,83 × 0,17 |
| Pilares P1 a P3: largura | 0,50 | 0,524 ± 0,008 | 0,524 |
| Pilares P1 a P3: profundidade | 0,50, "suposta" | **0,183 ± 0,009** | 0,175 |
| Pilares: u | 9,20; 4,21; −0,71 | 9,147; 4,149; −0,873 | medidos |

Três coisas que o ajuste não recebeu como condição saíram certas: os pilares ficam a 5,00 e 5,02 m um do outro; a profundidade deles é a do parapeito que apoiam; e o diâmetro das colunas é o mesmo na C3 (0,593), medido à parte. O pedestal da C2 não é visto do térreo por nenhuma esfera; ficou com a medida dos outros, como inferido.

**Consequência: a câmera está a 1,80, e não a 1,75, na escala do pátio** (em metros, ver a seção seguinte). Pelo ajuste, 13: 1,799; 15: 1,800; 14: 1,811; 16: 1,825 (±0,01 a 0,02). A 12 dá 1,90, presa por um pedestal só. No mezanino, 45 dá 5,195 e 47 dá 5,213: o piso a piso, com o mesmo tripé, sai em **3,40 a 3,41 m**, perto dos 3,37 em uso. **Isso não foi aplicado:** as alturas de todo o térreo e as fotos coladas nas paredes foram lidas com 1,75, e trocar só a pose desalinha umas das outras. O teste com as poses novas melhorou a auditoria da 16 (0,516 → 0,418°) e da 15 (0,516 → 0,493°), não mudou a mediana das outras três e piorou o p90 da 14 (4,13 → 4,62°).

### Quanto vale isso em metros: a escala do pátio

A escala do pátio foi posta pela própria câmera ("vem só do contato com o piso e da altura da câmera (1,75 m)", no começo deste diário). Logo o 1,80 é um número **em unidades do pátio**, e faltava uma régua de fora.

**A régua que vale: as duas calhas do telhado grande** (`calhas_patio.py`). Elas aparecem na foto aérea de 2016, em metros, e por dentro, como duas faixas cinza. Com o teto retificado num plano horizontal, seis esferas (10, 12, 13, 43, 44 e 45) as leem com 0,004 de dispersão:

| | Distância entre as calhas |
|---|---|
| Por dentro, em unidades do pátio | 14,838 ± 0,057 (sem uma das esferas: 14,76 a 14,91) |
| Foto aérea de 2016, em 4 trechos | 15,127 m (15,112 a 15,135) |
| Escala do pátio | **1,020**, ou **1,013** descontando 0,6% de aproximação do telhado ao avião; ± 0,004 |

O modelo do pátio está **1,3 a 2,0% pequeno**, e a câmera a **1,82 a 1,84 m**. O gerador já anotava "calhas em −3,35 e 11,8 [aérea] contra −3,12 e 11,52 lidas por dentro", ou seja, 15,15 contra 14,64: a diferença estava escrita e foi lida como imprecisão.

**Réguas testadas que não decidem.** Todas dependem de um tamanho comercial suposto ou da inclinação de uma foto só, e discordam entre si:

| Régua | Câmera |
|---|---|
| Placa do tatame, se tiver 1,00 m (36, `regua_absoluta.py`) | 1,87 m |
| Pilares do ginásio vistos da área coberta, módulo 4,94 m (36 e 35) | 1,72 a 1,79 m, com um vão fora (1,54) |
| Peça dos pedestais, igual à do banco da passagem oeste (`peca_revestimento.py`), se a 22 estiver a 1,75 m do tablado | 1,89 m |

Com base no tatame e na peça cheguei a concluir 1,89 m e um pátio 4,7% pequeno. As calhas descartam isso por folga. A marca de solo dos extintores tem 4% de dispersão e não separa nada.

A última linha, lida ao contrário, é uma pista: a peça é a mesma nas duas áreas, e com o pátio a 1,825 ela mede 0,341 m e **a 22 fica a 1,69 m do tablado, não a 1,75**. Somados os 0,11 m do rebaixo, dá 1,80: o mesmo tripé do pátio. O 1,865 do corredor oeste pode estar uns 3% alto. O ajuste da passagem, com a câmera presa em cada valor, tem custo 37,9 a 1,876 (livre), 42,4 a 1,825 e 46,3 a 1,800: prefere o valor alto, mas sem descartar o do pátio com folga (cerca de 3σ a 1,825), e a peça de revestimento não entrou nele. Sem as duas âncoras de posição (17 e 31) nem os azulejos, dá 1,856 ± 0,044, compatível com o pátio: a margem estreita vem das âncoras, e é nelas que está a dúvida.

**Prova que o ajuste não recebeu: o patamar oeste.** Com a escala nova o piso a piso passa de 3,406 (unidades do pátio) para 3,45 a 3,47 m. Descendo a passarela medida (8,2 a 8,5% em 10,13 m, também na escala nova), o patamar cai em **2,58 a 2,63 m**. A escada externa pede 2,61 a 2,72, e o guarda-corpo da rampa coberta, 2,68. A passarela dava 2,53 e era a fonte que destoava.

### Resultado (cel150 → cel153)

A bateria completa rodou no cel152 (gerador e poses conferidos por md5 antes e depois). Ela achou dois empates novos, os dois em peças minhas, corrigidos no **cel153**: a ponta do trilho do portão dividia a face da parede em v −0,40, e o fecho da ponta sul da chapa era uma caixa reta que dividia a face dela no alto e saía até 3,5 cm dela embaixo; agora segue o perfil. No cel153 repeti os empates, as frestas, as rotas, os furos no chão e os `testa_*`. Comparados raio a raio em 1 354 pontos de vista, o cel152 e o cel153 só diferem nessas duas peças (1 810 raios, nenhum fora delas). O resto da tabela é do cel152.

| Teste | cel150 | agora |
|---|---|---|
| Faces coincidentes (raios): esferas, interior, exterior | 10, 162, 5 | 9, 154, 5 (cel153) |
| Frestas nos 1 496 pontos: componentes; grupos finos; médios | 9 350; 115; 459 | 9 328; 116; 460 (cel153) |
| Varredura densa, 340 pontos no lado oeste: grupos finos; médios | 43; 240 | 51; 257 (cel153) |
| Céu onde a foto não tem (`ceu_foto`; sem telas) | 1 078,3; 1 159,4 graus² | **968,3; 1 044,2** |
| Céu cercado por peças (`ceu_fechado`; sem telas) | 634,9; 655,8 | 638,0; 655,0 |
| Peças que atravessam outras (`atravessa`) | 1 387 de 19 421 | 1 428 de 19 292 |
| Fotoconsistência, grupos A (fotos discordam) e B (modelo discorda) | 112 e 594 | 113 e 588 |
| Células de A e de B | 821 e 8 895 | 824 e 8 838 |
| Furos no chão, peças soltas, fotos vistas por trás, falhas de `testa_*` | 0 | 0 |
| Rotas a pé (9) | livres | livres (cel153) |

- **Céu:** toda a queda vem da esfera 5 (133,8 → 23,8 graus²), onde a chapa antiga começava 0,8 m tarde demais. A 13 sobe 2 graus² nas mesmas quatro aberturas de antes.
- **Cruzamentos novos: 131, em 10 pares de peças.** 114 são a tampa da chapa sobre o topo dela, de propósito. Os outros são encontros de fecho com telhado, poste e tela. Dois eram o fecho sul corrigido no cel153.
- **Varredura densa:** passei os mesmos 340 pontos nos dois modelos, porque a lista mudou desta vez. Os 23 grupos novos são quase todos vãos entre barras do guarda-corpo da rampa coberta (u −17,45), que a mureta falsa escondia.
- **Uma laje em balanço sem apoio** (u 13,30 a 14,35, v −43,3 a −36,7) continua, como no cel150.

**Auditoria, 31 esferas (mediana; p90).** Contra o cel150, melhoram quatro e nenhuma piora: 17 (0,911 → **0,739**; 4,77 → 4,12), 49 (0,590 → 0,516), 46 (0,418 → 0,344) e 22 (0,516 → 0,493); na 5 a mediana fica em 0,344 e o p90 cai de 3,51 para 1,94. As esferas do pátio não estavam na lista do cel150; contra o cel151, antes dos pedestais, a 13 vai de 0,246 para 0,172 e o p90 da 16 cai de 3,78 para 3,27, com 10, 12, 14 e 15 de mediana igual.

Não conferido no Chrome nesta rodada; a comparação foto × modelo foi feita por raios e por recortes lado a lado.

### Em aberto

- **Escala do pátio e câmera do térreo. É o próximo passo.** Aplicar juntos, em torno das calhas: escala de 1,013 a 1,020 no bloco do pátio; câmera a 1,82–1,84; poses das esferas 12 a 16; alturas lidas do térreo (+7 a 9 cm na linha do horizonte); fotos coladas. A escala vale igual em u e em v: o ajuste é de rumos, que não esticam um eixo sem o outro. Antes, ver o que os 0,2 a 0,3 m a mais empurram: a fachada (−41,85) e o ginásio estão presos à foto aérea.
- **Câmera do corredor oeste (1,865).** Refazer o `ajuste_passagem_oeste.py` com a peça de revestimento como observação. Se cair para 1,80, a passagem encolhe uns 2 a 3%.
- **O portão visto pela 15** passa de 0,85 para 0,38 m de erro só com a pose nova; com a escala, resta conferir.
- **Altura do patamar** (rodada anterior): a borda da passarela, vista de baixo pela 17, aparece cerca de 1,5° acima da do modelo, o que pede uns 6 cm a mais. Mais um indício a favor de 2,6 a 2,7.
- **Forro do corredor visto pela 15:** cerca de 1° mais alto que no modelo. Depende do item acima.
- **Segunda pele a leste:** foi desenhada por simetria com a de oeste, mureta incluída. Não há foto de 02/2024 desse lado, e não mexi. Se a simetria valer, a mureta de lá também não existe.
- Supostos, sem foto: a volta da parede azul em v −27,5, o fecho branco acima da marquise, a ponta sul da chapa acima da cobertura da passarela e a espessura do pilar do corredor (igual à do outro).

### Tentativa que não serviu

Procurei a altura do patamar casando pontos da 17 com a 49 pelo LightGlue: 51 casamentos, só 10 coerentes, e uma direção absurda entre as câmeras (43° de elevação, contra 60° das poses). A diferença de altura entre as duas é grande demais. Descartado.

### Erros meus

- Em 21/12 usei a 17 e a 5 para refazer a rampa e a passarela e não conferi o que havia ao lado delas. As duas fotos mostram que a mureta não existe.
- Registrei o 1,80 como metros antes de perguntar de onde vinha a escala do pátio, e depois cheguei a 1,89 com réguas de tamanho suposto. Só a foto aérea, que não supõe nada, decidiu.
- Um comando de espera meu procurava o próprio nome na lista de processos e travou dez minutos.
- O vidro da sala, "visto" só pela 15, ficou registrado como evidência, embora a 17 olhe para aquela parede quase de frente.

## Câmera a 1,80 m, bloco norte, biblioteca, escada leste e patamar oeste (23/12/2026; cel153 → cel184)

Rodada pedida como "continue rigorosamente e com documentação rigorosa". Partiu da pendência do cel153, a altura da câmera do pátio, e seguiu para o que essa correção deixou à mostra.

### 1. A câmera estava a 1,80 m, e não a 1,75

O ajuste único do pátio (`patio_conjunto13.py`: 13 esferas, 597 equações, 277 casamentos automáticos de parede, sem nada do GLB) dá a câmera a **1,808 ± 0,006 m** no térreo e a **5,191 a 5,195 ± 0,015 m** em cima. Adotado: 1,80 e 5,206, com piso a piso de **3,406 m** no modelo.

O gerador e `medidas.csv` continuam em alturas de **leitura** (as que se tiram com a câmera a 1,75). `geo.z_modelo()` leva à altura do modelo ao gravar cada vértice, e `geo.z_leitura()` faz o caminho inverso. Uma altura lida do térreo sobe 5 cm; uma lida do andar de cima, 8,6 cm; o piso do térreo não muda.

**Onde a correção vale.** Só no prédio principal (`geo.no_predio`). Estendida ao resto, a soma dos erros piora de 31,732 para 32,251. A oeste de u −13 os números do gerador já são alturas do modelo.

**O que não apliquei.** A escala horizontal do pátio (1,013 a 1,020, pela foto aérea) segue fora do modelo. Aplicá-la empurra a fachada e o ginásio, que estão presos à mesma foto. É decisão, não esquecimento.

### 2. Paredes do pátio

`paredes_pares.py` casa a mesma parede entre pares de fotos e dá o plano dela.

| Parede | Antes | Medido |
|---|---|---|
| Oeste, térreo | u −4,95 | −5,761 ± 0,040 |
| Leste, térreo | u 14,25 | 14,029 ± 0,019 |
| Sul, térreo e andar de cima | v −0,45 e −0,25 | −0,314 ± 0,022, um plano só |
| Leste, andar de cima | u 15,55 | 15,635 ± 0,070 (mantido 15,55) |
| Oeste, andar de cima | u −7,15 | −7,182 ± 0,025 (mantido −7,15) |

Provas que o ajuste não recebeu: os três murais passam a medir 2,72 a 2,75 m; o barrado, 1,10 m; o beiral, 1,55 m dos dois lados; a Sala 06, 5,86 m de fundo contra 5,92 medidos por dentro. Portas, murais e hidrantes foram relidos nesses planos (`vaos.csv`, `placas.csv`). A porta "W_29" não existia. A divisa entre as Salas 08 e 07 andou 0,20 m para o sul, porque a porta da 08 passava dela.

### 3. Escada principal

É um lance só, com **19 espelhos** e um trecho em leque, e não 18 iguais. Trinta ângulos (17 na esfera 10, 13 na 43) dão resíduo de 0,07° e 0,18°: 10 espelhos de 0,1926 m e 9 de 0,1644 somam 3,406 m, o mesmo piso a piso das câmeras. Com 18 iguais o resíduo é 0,22° e 0,32°. A **esfera 43** estava um degrau acima do real: 5,206 → 5,048 m.

### 4. Bloco norte

- **Face norte do pátio: v −24,9 → −25,55.** Quatro provas: paralaxe, −25,659 ± 0,087 (custo 6,3 contra 34,4 em −24,9); contato com o piso, −25,4 e −25,6; fim da parede do corredor, −25,54; vão do corredor visto do pátio, u −0,63 a 0,65.
- **Corredor de cima:** 1,37 m de largura (três leituras: 1,37, 1,34 e 1,40), 0,3 m mais a leste. Forro a **6,35 m**, e não 5,94 (6,355 na 41; 6,37 a 6,40 na 39).
- **Biblioteca, refeita.** Eu lia o trecho norte da parede leste como se fosse a parede inteira, e isso jogava a esfera 40 0,42 m para leste. Há um nicho com chanfro, um recuo diante da porta e três vigas. Quatro mesas batem entre a 40 e a 42 a menos de 0,1 m. O "arco até 2,55" do recuo era a curva da projeção: a verga é reta, a 2,39 m. A folha da porta abre no batente sul.
- **Fim do corredor oeste e poço de luz.** O vidro que o modelo punha ali não existe. Há parede com porta de veneziana, um bloco com janela, aletas, cobogó (só na 41) e cobertura azul translúcida.
- **Fechamento norte sobre o vidro:** é um trapézio, de u −4,2 a 12,6 em cima e −2,2 a 10,7 embaixo; o painel azul antigo tapava o céu. O ajuste livre põe o plano em v −30,461 ± 0,064. Mantive −29,6, com as quinas onde as fotos as veem: a diferença é a da escala não aplicada (item 1).
- A faixa azul do beiral dá a volta nos lados leste e oeste.

### 5. Escada leste, refeita

O modelo punha uma **gaiola de grades** em volta do poço, com uma folha atravessada na passagem, e um vidro com a foto colada em u 19,4. A esfera 46 mostra outra coisa:

- grade num plano só (u 15,81), mureta de 1,01 m dos dois lados e **vão livre** de 1,29 m, com a folha do portão aberta contra a mureta norte;
- lance de cima com **9 espelhos** de 0,175 m (de leitura; 0,18 no modelo) e pisos de 0,259 ± 0,001 m, lidos em nove focinhos da 46: borda em u 15,885 ± 0,003 e pé em 17,96 (18,00 pela 14). São 19 espelhos na escada toda. Vai entre paredes inclinadas até um patamar com parapeito a 2,74 m (46) e 2,76 m (14);
- a **janela é a da segunda pele** (u 22,15), de v −4,02 a −0,01, com topo a 6,80 m. Prova: os caibros do teto caem a 3,03, 5,8 e 8,5 m, o último no plano da pele, e a janela cabe no vão que a chapa já tinha. O vidro dela é **suposição**, pelos montantes: a foto não mostra reflexo que o prove;
- os degraus da Sala 14 são dois, com a frente em diagonal até o poste da grade.

A 14, que olha a mesma escada de baixo, confirmou o parapeito e a borda norte do vão (v −1,73), e mostrou uma fenda que eu tinha deixado ao lado da porta de veneziana.

### 6. Peças que faltavam no andar de cima

Medidas no chão retificado (`chao_retificado.py`): seis vasos altos com palmeira, quatro quadrados amarelo e vermelho de extintor, uma lixeira preta e o extintor da parede oeste em v −5,01. Três vasos saem em duas esferas cada, com 0,3 a 0,5 m de diferença; os outros três, em uma só.

### 7. Peças torcidas, uma rampa dobrada e a pose da 49

**Como apareceu.** Os empates nas esferas saltaram de 9 para 5 309 raios no cel168. Parte era sobreposição nas peças novas. O maior grupo, de 1 750 raios na 49, tinha outra origem: a correção de altura acaba em u −13, e toda peça que cruzava essa linha saía com uma ponta corrigida e a outra não. Eram **29 linhas do gerador**, com até 8,6 cm de torção, entre elas a testeira, a laje do corredor oeste, as paredes do lado sul e as telhas.

**Correção.** `tri()` corta na divisa todo triângulo que a cruza. O prédio fica exato; a passagem de uma altura à outra acontece só do lado de fora. Os vizinhos cortam no mesmo plano, e não abre fresta.

**A regra do corte também estava errada.** A primeira versão olhava só os vértices. Uma telha comprida atravessa o prédio com os três vértices fora dele e passava sem corte, abrindo 2 a 3 cm no beiral oeste e em v 11,7. A regra agora testa a caixa da peça contra cada divisa (cel180).

### 8. O patamar oeste está a 2,66 m, e não a 2,54

Isto fecha a pendência "Altura do patamar oeste" e **corrige um erro meu de 21/12/2026**.

**O erro.** O `pose_conjunta_48_49.py` supunha 35 passos entre a primeira e a última faixa antiderrapante da passarela. São **30 passos, 31 faixas**. Na 49, olhando para leste, a rampa acaba em el −9,3° e dali em diante o piso é plano; o modelo tinha cinco faixas a mais. A linha escura que eu lia na 48 como a faixa 35 (el −12,85°) é a borda da mancha de sol no patamar.

**Por que passou.** Eu tinha prendido a distância da 48 ao valor do pátio. Preso assim, o ajuste rejeita a contagem certa (custo 46,7) e aceita a errada (cerca de 16). Nesta rodada cheguei a propor 30, voltei atrás por causa desse custo, e só a vista direta da 49 decidiu. Com a distância livre, 30 passos dão custo 16,9.

| Grandeza | Ajuste com 30 passos |
|---|---|
| Passo das faixas | 0,2872 ± 0,0022 m |
| Declividade | 8,55 ± 0,26% |
| Câmera da 49 acima do piso | 1,811 ± 0,015 m |
| Piso na última faixa | **2,670 m** |

Outras duas fontes dão a mesma altura: os espelhos da escada externa, pela 22 (2,66), e o guarda-corpo da rampa coberta, a 7,9% (2,68). Adotado **2,66**. Subiram juntos a rampa coberta, o patamar, a escada externa, a passarela e a câmera da 49, que vai para (−16,15; −3,58; 73,8°; 4,60).

**O guarda-corpo oeste do patamar**, por 48 e 49 num ajuste só (`guarda_oeste.py`, 32 leituras, todas a menos de 1,8 desvio), em metros acima do piso: viga 2,06 a 2,205; barras em 1,86, 1,635, 1,415 e 1,18; painel de 0,38 a 1,08; segundo corrimão a 0,85; pé dos prumos a 0,27. O plano sai em u −19,107 ± 0,045; mantive −19,0, alinhado com a rampa.

**O lado norte do patamar.** O que o modelo tinha como montante inclinado não é montante. As barras passam na frente dele e acabam num poste fino e vertical em u −15,11. O inclinado é o arremate da ponta sul da chapa azul, atrás. As janelas altas a leste do patamar subiram para 4,85 a 5,85 m, e as vergas e o forro inclinado subiram os mesmos 0,12 m da câmera que os leu.

**O que não fecha, e fica aberto.** As faixas dão uma passarela inclinada de 8,6 m (30 × 0,287), mas as duas pontas do modelo, a do pátio (u −7,42) e a do bloco oeste (u −17,55), estão a 10,13 m. A escala do pátio explica 0,2 a 0,35 m e a cobertura da rampa, na foto aérea, mais uns 0,3 m. Sobram de 0,4 a 0,8 m sem explicação. Mover o bloco oeste mexe no exterior, que está congelado. Mantive as duas pontas e distribuí as 31 faixas entre elas: no modelo o passo é de 0,338 m e a declividade de 7,4%, e **não** os 0,287 m e 8,55% medidos.

### 9. Ferramentas

- **`empates.py` ficou bem mais rápido.** Montava uma cena por cor. Agora numera as cores em binário e lança o mesmo raio contra as cores que diferem em cada bit: umas 20 cenas. Conferido no cel168: os 24 grupos do método antigo, com os mesmos 5 309 raios, mais um raio que ele escondia. As 60 esferas passam a levar 58 s num processo só. `--por-cor` refaz pelo método antigo; `--so` divide as esferas em processos.
- **Recusado:** usar `list_intersections` do Open3D. Quando duas faces caem na mesma distância, às vezes devolve só uma. Achava 5 045 dos 5 309 raios e perdia um grupo inteiro.
- **Novas:** `chao_retificado.py`, `foto_modelo.py`, `quem_desenha.py` (que linha do gerador desenha uma face), `parede_retificada.py`, `auditoria_raios.py`, `pose_arestas.py`, `alturas_arestas.py`, `alturas_acordo.py`, `patio_conjunto13.py`, `paredes_pares.py`, `colunas_rumo.py`, `aletas_parapeito.py` e `guarda_oeste.py`.
- **`compara_visivel.py` caía** com falha de segmentação quando os dois modelos diferem muito: guardava uma cena por conjunto de faces, sem limite. Agora esvazia a guarda a cada 200.


### 10. Resultado

A bateria completa rodou no **cel182**. O cel183 tira dois empates e o cel184 fecha uma fresta no nicho; neles repeti só o que está indicado.

| Verificação | cel153 | Agora |
|---|---|---|
| `testa_geo`, `testa_medidas`, `testa_dados` | 0 falhas | 0 falhas (cel184) |
| Peças apoiadas; soltas | 122; 0 | 122; 0 (cel182) |
| Balanço | 1, de 6,1 m² | o mesmo (cel182) |
| Rotas de passagem livres | 9 de 9 | 9 de 9 (cel184) |
| Empates: esferas; dentro; fora (raios) | 9; 154; 5 | 8 (cel182); 122 (cel183); 4 (cel182) |
| Frestas: componentes; finas; médias (grupos) | 9 328; 116; 460 | 8 972; 128; 532 (cel182) |
| Frestas densas: finas; médias | 51; 257 | 41; 255 (cel182) |
| Céu onde a foto não mostra céu (graus²), com telas; sem | 968,3; 1 044,2 | 969,1; 1 101,8 (cel182) |
| Céu cercado (graus²), com telas; sem | 638,0; 655,0 | 675,0; 700,9 (cel182) |
| Fotoconsistência A; B (células/grupos) | 824/113; 8 838/588 | 885/114; 9 040/592 (cel182) |
| Verso de foto visível; intrusão | 0; 0 | 0; 0 (cel182) |

**O que piorou, e por quê.** As frestas finas e médias subiram. Das finas novas que olhei, as da rampa são vãos entre barras do guarda-corpo, que mudou de lugar; as outras são cerca, folha de palmeira, rejunte e o vão real sob a empena. **As médias novas não foram triadas uma a uma**, nem os grupos novos da fotoconsistência. O céu a mais sem telas está quase todo na 49 (75,9 → 132,7) e é falso: a foto mostra nuvens atrás da tela, e o moiré engana o critério de cor. O céu cercado a mais vem da faixa do beiral (10, 14 e 43, abaixo) e da fresta do nicho (17), fechada no cel184.

**Três ferramentas estavam quebradas pelo corte de `tri()`:** `confere_solo.py`, `base_origem.py` (que alimenta o `atravessa.py`) e `origem_empate.py` guardavam uma origem por chamada, e não por triângulo gravado. Corrigidas, com asserção. **O `confere_solo.py` e o `atravessa.py` ainda não têm resultado nesta rodada:** caíram no cel182, e a repetição no cel183 não tinha terminado no fechamento.

**Não feito:** conferência no Chrome; bateria completa no cel184; auditoria das 60 esferas no modelo final. Na esfera 49 a média da auditoria subiu de 0,850 para cerca de 0,90: a geometria do patamar concorda melhor com as faixas e com o guarda-corpo, mas nem todas as arestas dela melhoraram.

### 11. Em aberto

- **Beiral oeste do pátio.** Nas esferas 10 e 14 o telhado do beiral vai até a chapa marrom do lanternim. O modelo deixa entre os dois uma faixa clara de cerca de 1,2°. Já era assim no cel153. Primeira estimativa, só pela 10: a chapa desce a 7,7 m, contra 8,4 no modelo. Falta medir pela 14; na 43 há claridade ali, e as fotos precisam ser conciliadas.
- Comprimento da passarela oeste (seção 8) e escala do pátio (seção 1).
- Triagem das frestas médias e da fotoconsistência; `confere_solo.py` e `atravessa.py`.

### 12. Erros meus nesta rodada

- A contagem de 35 passos na passarela, de 21/12/2026, e a ida e volta até corrigi-la.
- O corte de `tri()` pelos vértices, que deixou fendas de 2 a 3 cm, e as três ferramentas que ele quebrou sem eu notar até a bateria.
- Duas alturas do nicho escritas como 2,62 em vez de "patamar + 0,08": ao subir o patamar, abriu a fresta.
- O vidro da janela da escada leste, perdido no cel172 e reposto no cel181.

## Lanternim do pátio, cobertura do corredor oeste e bloco oeste 1,5 m fora (24/12/2026; cel184 → cel196)

Resumo: a treliça e a chapa do lanternim paravam um vão antes do fim em três lados; as mísulas estavam até 1,2 m fora do lugar; a cobertura do corredor oeste, a porta da Sala 17 e seis caixas de hidrante estavam erradas. **E uma segunda medida, independente das faixas da passarela, confirma que o bloco oeste está cerca de 1,5 m longe demais do pátio.** Esse último ponto não foi corrigido: mexe no exterior, que está congelado.

### 1. Treliça e chapa do lanternim (`trelica_patio.py`)

O "beiral oeste" que a rodada anterior deixou em aberto não era o beiral. **A primeira estimativa estava errada:** eu supus que a chapa marrom descia a 7,7 m. Ela não desce: está mais para fora. Ajuste conjunto da última linha de nós da treliça e do pé da chapa em 8 esferas (93 resíduos, 35 parâmetros, custo 54,0; pior resíduo 0,17°):

| Peça | Medido | Modelo até o cel184 |
|---|---|---|
| Nós, última linha oeste (u) | −8,08 ± 0,05 | um módulo a menos |
| Nós, última linha leste (u) | 16,45 ± 0,05 | um módulo a menos |
| Nós, última linha sul (v) | −0,48 ± 0,04 | um módulo a menos |
| Altura dos nós | 8,70 ± 0,02 | 8,79 |
| Chapa, oeste; leste (u) | −8,45 ± 0,17; 16,98 ± 0,29 | −6,2; 14,6 |
| Chapa, sul (v) | −0,24 ± 0,11 | −1,25 |
| Pé da chapa | 8,64 ± 0,06 | 8,19 |

- **Conferência por fora:** a borda do telhado na foto aérea de 2016 está em u −8,47 e −8,55 a oeste e 16,87 e 16,94 a leste. A chapa medida por dentro cai na mesma linha.
- **Por que as fotos pareciam se contradizer:** de longe (12, 14, 43, 45) se vê a abertura de luz sob a chapa; de perto (10, 13, 16) a borda do beiral a esconde. Com a chapa no lugar, o modelo repete as duas coisas.
- **Saiu a faixa clara `BRILHO`**, um retângulo quase branco que fingia a luz. Agora o vão é céu de verdade.
- **Suposição:** sob a chapa, o telhado das alas segue até a parede do corredor, a 7,6 m. Nenhuma foto vê essa parte.
- **Conflito que fica aberto, em v:** a foto aérea põe o galpão de −29,38 e −29,1 a +1,04 e +1,16; por dentro dá −30,46 ± 0,06 a −0,24 ± 0,11. O comprimento é o mesmo (30,4 e 30,2 m), deslocado cerca de 1,1 m. O exterior não foi movido.
- **Indício de escala:** os módulos medidos são 2,453 m em u e 2,473 m em v. Se o módulo real for 2,50 m, a escala do pátio é 1,019 em u e 1,011 em v, dentro da faixa de 1,013 a 1,020 já registrada. O 2,50 é suposição; não apliquei nada.

### 2. Mísulas, lâmpadas e tubos do corredor de cima

As mísulas eram cunhas a cada 3,85 m a leste e a oeste (a oeste "por simetria") e a cada 3,95 m ao sul, com a fase errada. Retificadas no plano da parede (oeste: 10, 12, 13, 16 e 44; leste: 9, 13, 15 e 45; sul: 10, 12, 13, 43 e 45), são caixas de 1,42 × 0,11 m, base a 6,90 m, com treliça em V. O passo é de 4,03 m a leste e a oeste e de 3,95 m ao sul. São 23: 21 no pátio (a última a leste, v −32,62, pela 10 e pela 44) e 2 no corredor oeste (u −9,33 e −13,04; 13 e 48).

- Lâmpada sob a ponta de uma mísula sim, outra não: oito trianguladas, desvio dos raios de até 0,10 m.
- O tubo vermelho da parede leste começa em v −15,02; antes corria a parede inteira.
- O do sul vira em u −7,1 e atravessa o vão até a parede oeste (13, 45, 47, 48 e 49); antes seguia para oeste.
- Saiu a viga azul-escura sob a borda do telhado: nenhuma das sete fotos que veem a borda a mostra.

### 3. Boca do corredor oeste (`boca_corredor_O.py`) e o deslocamento do bloco

Quinas lidas só em esferas do pátio (12, 13, 45, 47 e 48), cada uma presa ao plano da própria parede:

| Ponto | u | v |
|---|---|---|
| Parede norte, quina leste | −7,19 ± 0,04 | −4,18 ± 0,03 |
| Parede norte, ponta oeste | −13,61 ± 0,59 | −4,19 ± 0,06 |
| Parede sul, ponta oeste | −13,13 ± 0,17 | −0,34 ± 0,04 |
| Conduíte da parede sul | −11,81 ± 0,14 | −0,37 ± 0,04 |

- A face da parede norte estava em v −4,42. Fica em −4,20, o plano da parede do térreo.
- A ponta da parede sul (−13,13) combina com a face de dentro da Sala 17, medida pela 51 (−12,84), mais a espessura da parede.
- **A esfera 49, posta nessas mesmas quinas, vai de u −16,15 para −14,66: 1,49 m a leste, e 0,00 m em v.**
- As faixas da passarela já davam 10,13 − 8,6 = 1,53 m a menos entre o pátio e o bloco. As quinas não usam as faixas: são duas medidas independentes com o mesmo resultado.
- **Limites:** o ajuste das quinas tem custo 7,9, com a 47 puxando 0,2°, e na 49 só a posição ficou livre. A foto aérea, pela cobertura da rampa, só admite uns 0,3 m. As três fontes não fecham juntas.
- **Decisão: não movi.** Aproximar o bloco oeste mexe em fachada, rampa coberta e portal, que são exterior congelado. Fica para quem decide o projeto.

### 4. Cobertura e fechamento do corredor oeste

- A borda do telhado da ala oeste vai até o canto sudoeste (12, 13 e 47). Parava em v −4,42 e deixava um vão de céu.
- Telha nervurada ao longo de u, com terças escuras a cada 2,0 m e viga azul-escura no alto da parede norte (47, 48 e 49). Era um plano liso.
- A testeira oeste era parede cheia de 6,30 a 7,15. A 47 e a 48 mostram viga branca até 6,45, **tela vazada de 6,48 a 6,73** e viga escura acima, no mesmo plano (u −14,0 ± 0,5).
- As vigas do forro do patamar correm ao longo de v (49: três vigas, e a da borda norte). Havia uma ao longo de u.
- A parede sul é um plano só, sem o ressalto de 24 cm em u −10,7 e sem barrado a oeste do parapeito (48 e 49).
- O guarda-corpo da passarela, a leste do poste de u −13, tem painéis de película enrugada em quadro escuro (48 e 49), não chapa azul. A cor é a média das duas fotos, porque a película reflete.

### 5. Porta da Sala 17 e caixas de hidrante

- **Porta:** topo a 5,85 m e largura de u −6,70 a −5,83 (45, 47, 48 e 13), sem bandeira, com a placa na parede acima. O modelo tinha bandeira até 6,25. A esfera 51, que está dentro da sala e não foi usada, melhora com isso (tabela abaixo).
- **Hidrantes:** os seis (três embaixo, três em cima) eram quadros de 3 cm com moldura preta. São caixas vermelhas de 0,20 m de fundo (48, a 1,7 m), com o tubo ao lado.
- **Saiu um extintor que não existe** (W, v −5,01). Eu o tinha posto em 23/12 pelo quadrado do piso, na 48; o vermelho da foto é a caixa de hidrante.
- Entraram os acionadores de alarme, as placas ao lado das caixas de cima e a lixeira verde junto à Sala 17 (47 e 48).

### 6. Corredor nordeste, janela leste e muro norte

O fim do corredor de cima, a nordeste, estava quase todo errado. Medido pelas esferas 10, 44 e 46:

| Peça | Medido | Modelo até o cel188 |
|---|---|---|
| Telha clara, nervurada ao longo de u | borda sul em v −29,09 ± 0,05, z 7,30 ± 0,03 (10 e 44); sobe para 7,42 no fundo (44: 7,47; 46: 7,37) | chapa azul lisa a 7,29 do modelo, a partir de v −29,6, com céu por cima |
| Vidro lateral (u 12,55) | 5 panos, montantes em v −31,19, −32,49, −33,87 e −35,23, travessas a 4,84, 5,45, 6,08 e 6,70, topo a 7,25 (44) | 6 panos, travessas a 4,85, 5,70 e 6,30, topo a 6,90 |
| Janela do fundo | dois panos altos, montante largo no meio, bandeira de 6,76 a 7,19, topo a 7,25 (44: 7,24; 46: 7,17) | três colunas, topo a 6,77, parede em cima |
| Cor do caixilho | cinza-lilás (44, e 10 no vidro norte) | azul |

- **Prova interna:** cada travessa lateral, lida em quatro pontos ao longo de 6 m, dá a mesma altura a ±0,04 m; duas delas se repetem na janela do fundo (6,07 e 5,44).
- **Prova de fora:** o que se vê pela bandeira é o verso da faixa vermelha da fachada, que o modelo já tinha de 6,75 a 7,20. A leitura de dentro deu 6,76 a 7,19. A faixa não foi mexida; a janela é que passa por trás dela.
- **Lida só num pano:** a travessa larga de baixo (4,72 a 4,94) aparece a oeste do montante (44 e 46); a leste o vaso a tapa, e ela foi continuada.
- **Mexeu no telhado de fora, por necessidade:** a telha externa no mesmo lugar (u 11,95 a 15,55) subiu de 7,20 para 7,32 a 7,45 m, senão ficaria abaixo da de dentro. A foto aérea dá a planta desse telhado, não a altura. É a única mudança no exterior além do lanternim.
- **Janela leste da escada:** a verga vai até a telha (47). Havia céu entre as duas.
- **Muro norte (v −33,9):** o topo furava a telha em 12 cm, de u −7,15 a −0,8. O `atravessa.py` já o acusava em 37 grupos, sem que eu tivesse medido. Agora para 5 mm sob ela. A pele fina da face sul do mesmo muro (6 mm, v −33,82) tinha ficado de fora da primeira correção e furava a telha em 14 grupos novos (cel194); na cel195 o topo dela desceu para 7,12.

### 7. Conferência

Bateria completa sobre a cel195. A cel196 só fecha dois fios de céu acima da janela do fundo do corredor nordeste (mais abaixo); nela repeti os testes que poderiam mudar.

| Verificação | Antes | cel195 |
|---|---|---|
| Soma das médias foto × modelo, 60 esferas (`auditoria.py`) | 70,000 (cel184) | 69,519; melhor em 17, pior em 3 (17, +0,027; 16, +0,016; 9, +0,002), igual em 40 |
| Medianas que mudaram | 0: 0,688; 12: 0,344; 47: 0,344; 51: 0,665 | 0,665; 0,246; 0,246; 0,590 |
| Topo visto de cima (`mapa_topo.py`) | cel184 | 2 manchas: telha do canto nordeste (25,9 m²) e topo do muro norte (1,3 m²); nenhuma perda de cobertura |
| Pontos de vista com diferença (`compara_visivel.py`) | cel184 | 860 de 1 353; 2 670 grupos, todos encostados num triângulo que mudou |
| Céu cercado de peças onde a foto não mostra céu, em graus² (`ceu_fechado.py`; sem telas) | 675,0; 700,9 (cel182) | 409,0; 447,3 |
| Céu em geral onde a foto não mostra céu, em graus² (`ceu_foto.py`; sem telas) | 969,1; 1 101,8 (cel182) | 969,1; 999,3 |
| Empates: esferas, interior, exterior (raios) | 8 (cel182), 122 (cel183), 4 (cel182) | 9, 122, 4 |
| Frestas: componentes; grupos finos; médios | 8 972; 128; 532 (cel182) | 10 448; 125; 527 |
| Fotoconsistência: A; B (células / grupos) | 885 / 114; 9 040 / 592 (cel182) | 953 / 113; 9 022 / 590 |
| Grupos vistos dos dois lados (`atravessa.py`) | 1 499 de 19 736 (cel183) | 1 734 de 20 365 |
| Peças soltas; verso de foto; intrusão; chão sem piso; falhas em `testa_*` | 0 | 0 |
| Rotas de passagem | livres | as nove livres |

- **O que a tabela não diz sozinha:**
    - **Raio a mais na esfera 42:** é a base de um móvel da biblioteca no plano do piso (z 3,406), igual na cel184.
    - **Componentes de fresta:** a alta é toda do lanternim, que agora tem luz sob a chapa e barras na frente dela. Componentes cujo raio cruza o volume do lanternim: 1 025 → 2 600; por outros lugares: 7 947 → 7 848.
    - **`atravessa.py`:** 290 dos 351 grupos novos são as barras em V das mísulas encostando nas chapas delas. O resto é junta de treliça e de telha.
    - **Fotoconsistência A:** as 68 células a mais são sobretudo a parede v −0,4 do corredor oeste (u −12,4 a −9,2), que a 48 vê azulada e a 49 bege. Não é cor do modelo.
- **Abertura sob a chapa do lanternim:** o `aprofunda.py` contra a cel184 deu 95 700 raios que antes batiam na chapa antiga e agora chegam ao céu. É a faixa de luz de 7,7 a 8,6 m da seção 1. Na esfera 10 o `ceu_fechado.py` a acusou como erro (21,9 graus² em az −150). Comparei os recortes: a foto tem a mesma faixa clara, da elevação 37,5° a 41°. O teste tomou o branco estourado por parede.
- **Janela do fundo (cel196):** havia dois fios de céu, de cerca de 1 a 2 cm entre a faixa oliva e o caixilho e de 5 mm entre o caixilho e a viga azul (`frestas.py`, 44 e 50). Na 44 a faixa encosta no caixilho. A faixa subiu para 7,225 e a viga desceu para 7,24. Na cel196 os grupos médios de fresta caem de 527 para 522 (saem os cinco dali), com 10 438 componentes; topo sem mudança, empates 9 nas esferas, 122 no interior e 4 no exterior, soma das médias 69,519, intrusão 0, nenhum raio mais fundo que na cel195 (`aprofunda.py`), rotas livres.
- **Visualizador no Chrome: não conferido nesta rodada.** O servidor está desligado e só é religado com o usuário presente.

### 8. Em aberto

- **Bloco oeste a 1,5 m** (seção 3): decisão do usuário.
- Deslocamento de 1,1 m em v entre a foto aérea e o interior (seção 1).
- O detalhe novo do corredor oeste, visto de baixo pela 17, herda o 1,5 m: ali a nota piora (0,86° → 1,16° no setor de az −30 a 0), embora as peças sejam as da foto.

### 9. Erros meus nesta rodada

- **Apaguei 319 m² de telhado e a bateria passou sem falhas.** Ao mexer no telhado do canto nordeste, depois da cel190, pus um comentário no meio de uma linha do gerador. Ele engoliu as duas chamadas seguintes (`tel_rib` de v 1,0 a 9,55, u −15 a 22,6). As cel192 a cel194 ficaram sem esse telhado: de cima via-se o forro a 6,64 m no lugar da telha a 7,69. Nenhuma delas foi instalada nem entrou em commit, mas eu já tinha dado a cel194 por conferida nas verificações rápidas. A regra contra isso está no ESTADO desde 08/12/2026, e já houve dois casos iguais (08 e 10/12); eu a descumpri. Achei lendo a linha para entender outro grupo do `atravessa.py`, não por um teste. Por que cada teste não viu:
    - `testa_modelo.py` (código anulado: 0) procurava uma lista fixa de funções, sem `tel_rib`. Agora pergunta ao próprio Python se o trecho depois do `;` é uma chamada, atribuição, `for` ou `if`; no gerador da cel194 acusa as duas chamadas, no atual nenhuma.
    - A auditoria das 60 esferas e o `ceu_fechado.py` não veem telhado escondido por forro (soma das médias 69,525 sem o telhado, 69,519 com ele).
    - `compara_visivel.py` e `aprofunda.py` rodavam contra modelos antigos (cel71, cel83 e cel153). Contra a cel71 e a cel83 os 1 353 pontos de vista já diferiam todos; contra a cel153 a conta foi 1 123 tanto na cel190, com o telhado, quanto na cel194, sem ele. A referência passa a ser sempre a última versão instalada.
    - Teste novo: `mapa_topo.py ANTES DEPOIS`, um raio vertical a cada 0,1 m em todo o lote (2 s). Na cel190 → cel194 acusa "319,07 m², z 7,69 → 6,64, PERDEU COBERTURA" e sai com código 1.
- **Nivelei leituras que já estavam niveladas.** Os recortes de `bruto_m.py`, `lado.py` e `ret.py` saem com a inclinação da câmera descontada, e eu passei as leituras de novo por `geo.foto_para_nivel`. A telha clara saiu em v −29,00 e z 7,46 (cel189 e cel190) e o deslocamento do bloco oeste em 1,51 m. O que denunciou foi a mesma janela dar 7,48 pela 44 e 6,78 pela 46; com a conta certa, 7,26 e 7,17. Reli os outros usos que fiz desta função: os recortes de lá (`foto.py`, `rec.py`) são crus, e a conversão estava certa. **Regra:** leitura em recorte nivelado vai direto para `geo.direcao`.
- "A chapa desce a 7,7 m" foi escrita no diário e no ESTADO como estimativa de uma foto só. Estava errada.
- O extintor inventado e as mísulas "por simetria" eram dedução, não leitura.

## Fotos aéreas medidas borda a borda e posição das esferas no visualizador (24/12/2026)

### 1. cel196 conferido no Chrome

A seção anterior diz que o visualizador não foi conferido. Foi, depois do commit, em seis vistas: pátio e lanternim, corredor nordeste, corredor oeste, exterior por noroeste, nordeste e sudoeste. Telhado inteiro, faixa de luz sob a chapa, janelas e corredor no lugar.

### 2. Bordas de telhado nas fotos de 2016 e 2021 (`bordas_aereas.py`)

Cada borda é o máximo do gradiente no perfil mediano de faixas de 3 a 4 m em v. O valor é a mediana entre as faixas, com meia amplitude. Coordenadas do modelo (u da foto menos 3,4).

| Borda (u) | Cota | 2016 | 2021 crua | 2021 corrigida | cel196 | O modelo pede (2016; 2021) |
|---|---|---|---|---|---|---|
| Lanternim, oeste | 10,46 | −8,55 ± 0,05 | −8,42 | −8,50 | −8,49 | −0,06; −0,01 |
| Lanternim, leste | 10,46 | 16,57 ± 0,03 | 16,55 | 16,48 | 16,83 | −0,25; −0,35 |
| Telhado grande, oeste | 7,84 | −15,20 ± 0,10 | −15,62 | −15,07 | −15,67 | +0,47; +0,60 |
| Telhado grande, leste | 7,93 | 22,27 | 21,57 | 22,11 | 22,63 | −0,35; −0,52 |
| Ginásio, oeste | 9,48 | −14,40 ± 0,05 | −14,48 | −14,32 | −14,45 | +0,05; +0,13 |
| Bloco oeste, borda de fora (v 5 a 48) | 3,07 | −19,45 ± 0,30 | −19,67 | não vale | −19,85 | +0,40; não vale |
| Rampa coberta, oeste, metade norte | 2,96 | −18,77 | −20,40 | −18,67 | −19,50 | +0,73; +0,83 |
| Rampa coberta, leste, metade norte | 3,08 | −17,20 ± 0,18 | −18,25 | −16,55 | −17,29 | +0,09; +0,74 |
| Rampa coberta, oeste, metade sul | 4,14 | −18,77 ± 0,12 | −19,67 | −18,23 | −19,27 | +0,50; +1,04 |
| Rampa coberta, leste, metade sul | 4,05 | −17,07 | −17,32 | −15,86 | −17,29 | +0,22; +1,43 |

- **A foto de 2021 é inclinada em u:** 0,240 m por metro de altura e −0,28 m a 9 m, pelas cinco bordas que não são do bloco (resíduo máximo 0,17 m). A correção foi tirada entre 7,8 e 10,5 m de altura. Nas peças baixas (3 a 4 m) ela é extrapolação, e a coluna de 2021 ali só serve de sinal. No bloco oeste a cobertura branca é posterior a 2016 e nem a borda é a mesma.
- **A cobertura da rampa tem 1,57 a 1,70 m de largura na foto de 2016 e 1,98 a 2,21 m no modelo.** Fica em aberto.
- **O telhado grande é 0,8 m mais estreito em u na foto de 2016 que no modelo** (37,47 contra 38,30 m), quase igual dos dois lados. É mais um dado para a questão da escala, e aponta para o lado contrário ao das calhas do pátio.

### 3. Posição das esferas no visualizador (`poses_visualizador.py`)

O `esferas.json` servido era de 11/11/2026. **Em 37 das 60 esferas a câmera do visualizador estava a mais de 0,1 m ou 0,3° da pose em uso**: 1,14 m na 27, 1,06 m na 5 e na 28, 0,88 m e 6,8° na 55. Ao alternar foto e modelo, os dois não casavam, e o erro parecia ser do modelo. A ferramenta regrava posição e rumo a partir de `geo.pose`. Foram 54 esferas regravadas (limiar de 5 mm). Conferido no Chrome na 17 e na 49: a foto e o modelo mostram a mesma cena do mesmo ponto.

### 4. Erros meus nesta rodada

- **Li a foto de 2021 sem descontar a inclinação** e escrevi que a rampa era torta em planta e que a chapa azul fazia a borda do telhado andar 0,4 m para fora entre as duas fotos. As duas coisas são inclinação da foto. Corrigi antes de usar.
- **As posições do visualizador ficaram erradas desde novembro** em todas as conferências que alternaram foto e modelo ali. A auditoria por números não passa por esse arquivo e não foi afetada.

## Bloco oeste 0,40 m para leste, revogável (24/12/2026; cel196 → cel202)

**Decisão do usuário (24/12/2026):** "Só mova o bloco oeste se tiver certeza que deve ser feito, se não tiver, mova mas já deixe pronto para ser revogado". **Não tenho certeza da medida. Movi 0,40 m e deixei a revogação pronta.**

**Para revogar:** pôr `BLOCO_O_DU=0` em `tools/rogacionista/geo.py` (o número no fim da linha que começa com `BLOCO_O_DU=`), regerar, rodar `poses_visualizador.py --grava` e instalar. O GLB sai idêntico ao do cel196, byte a byte (conferido com `cmp`). `git revert` do commit desta seção faz o mesmo. Para testar sem editar nada: `BLOCO_O_DU=0` (ou outro valor) no ambiente.

### 1. O que as fontes dizem sobre a distância

| Fonte | Quanto o bloco deveria ir para leste |
|---|---|
| Foto aérea de 2016, seis bordas do lado oeste (telhado, bloco, rampa dos dois lados e nas duas metades) | 0,09 a 0,73 m; **média 0,40** |
| Portal oeste no térreo: portão pela 15 (pátio) contra a 17 (bloco) | 0 a 0,35 m (0,7 se o piso do corredor for 5 cm mais alto do que o modelo diz) |
| Pilar 2 do mesmo portal, 15 contra 17 | 0,7 a 1,0 m, supondo 0,35 m de espessura |
| Faixas da passarela (30 × 0,287) | 1,53 m |
| 49 posta nas quinas do corredor lidas do pátio (`boca_corredor_O.py`) | 1,49 m |
| Parede da Sala 17: por dentro pela 51 (−12,84), por fora pela 17 e pela 49 (−14,75) | 1,5 a 1,8 m, conforme a espessura |

- **Todas apontam para leste.** O sentido é seguro; o tamanho, não.
- **Contra 1,5 m:** a cobertura da rampa ficaria 0,8 a 1,4 m a leste de onde a foto de 2016 a mostra, e a borda do telhado, 1,0 m. A foto é a única fonte que vê o bloco e o ginásio juntos, e nela o ginásio está no lugar (0,05 m).
- **A base do 1,49 m é mais fraca do que escrevi antes.** Onde cada esfera, sozinha, põe cada ponto da boca do corredor (`boca_corredor_O.py`, com `BLOCO_O_DU=0`; entre parênteses, a faixa com 0,25 grau de erro):

| Ponto | 47 (pátio) | 48 (pátio) | 49 (bloco) |
|---|---|---|---|
| Quina da parede sul | −14,41 (−14,96 a −13,90) | −13,11 (−13,19 a −13,02) | −14,81 (−14,83 a −14,79) |
| Conduíte da parede sul | −13,22 (−13,70 a −12,77) | −11,83 (−11,90 a −11,77) | −12,96 (−12,99 a −12,93) |
| Quina da parede norte | −12,04 (−13,00 a −11,19) | −13,74 (−14,07 a −13,43) | −14,92 (−14,93 a −14,90) |

- Pela 48, o bloco iria 1,1 a 1,7 m para leste. Na parede sul, a 47 concorda com a 49 quase **sem** deslocamento (0,40 e −0,26 m, dentro do erro dela); na norte, pede 2,9 m.
- A 47 vê as paredes quase de lado e pesa pouco no ajuste. O 1,49 m é, na prática, a medida da 48.
- **A nota contra as fotos** piora devagar com a distância, nas 14 esferas testadas: +0,14 com 0,40 m, +0,18 com 0,80, +0,31 com 1,50, num protótipo deste mapa. As esferas do pátio quase não mudam. A nota não escolhe a medida; só diz que 0,40 custa pouco.

### 2. O que anda e onde o modelo encurta

- **Andam 0,40 m, inteiros:** rampa coberta, patamar, escada externa, vidro sobre ela, chapa azul e postes, face de fora das paredes oeste, letreiro da quina noroeste e as esferas 5, 17 e 49.
- **Encurta onde nenhuma foto mede:**
    - na espessura das paredes oeste da biblioteca e da Sala 17, que tinha 1,5 a 1,9 m;
    - nas salas W, nunca fotografadas por dentro;
    - na passarela, entre u −9 e −13, onde o passo das faixas cai de 0,338 para 0,304 m (medido nas fotos: 0,287).
- **Ao sul, para nos dentes que a parede oeste já tinha:** v 6,3 no térreo e 4,9 em cima. Dali em diante o corredor está preso ao ginásio. A faixa vermelha do chão, contínua nas fotos, inclina 1 grau em vez de quebrar.
- **Primeiro tentei mover só o bloco,** sem a fachada: as esferas 5, 17, 22, 49 e 53 pioraram com qualquer distância (+0,64 na soma com 0,40 m). Elas veem a fachada, e o encaixe entre as duas já estava certo.
- **Como é feito:** `geo.bloco_O` diz quanto cada ponto anda; `bloco_oeste.py` aplica ao GLB no fim do gerador. Os CSV, `poses_entrada.json` e as leituras continuam no quadro antigo.

### 3. Conferência

| Prova | cel196 (antes) | cel202 |
|---|---|---|
| Auditoria, 60 esferas (soma das médias) | 69,519 | 69,662; pior em 9, melhor em 5, igual em 46 (limiar 0,0005) |
| Empates: esferas; interior; exterior (raios) | 9; 122; 4 | 10; 152; 6 |
| Frestas finas e médias (grupos) | 125 e 522 | 120 e 500 |
| Frestas sem telas, finas e médias (grupos) | 41 e 251 | 69 e 253 |
| Peças atravessadas (`atravessa.py`) | 1 734 de 20 365 (cel195) | 1 616 de 20 366 |
| Céu no modelo onde a foto mostra outra coisa (`ceu_foto.py`), com e sem telas (graus²) | 969,1 e 999,3 (cel195) | 969,3 e 999,5 |
| O mesmo, só o céu cercado de peças (`ceu_fechado.py`), com e sem telas (graus²) | 408,9 e 447,3 (cel195) | 424,2 e 454,5 (a 5 soma 13,6) |
| Fotoconsistência A; B (células em grupos) | 953 em 113; 9 022 em 590 (cel195) | 954 em 115; 9 069 em 584 |
| Verso à vista; intrusão; chão sem piso | 0; 0; 0 | 0; 0; 0 |
| Solo: grupos coplanares | 3, cobertos | 3, cobertos |
| Topo (`mapa_topo.py`, contra o cel196) | | 14 manchas, 146,9 m²; 3 perderam cobertura (21,9; 12,2; 14,7 m²) |
| Fendas na divisa (1 cm, quatro planos) | | 0 |
| Rotas a pé | | as nove livres |
| `testa_geo`, `testa_dados`, `testa_medidas` | | 0 falhas; `testa_geo` também com a chave em 0 |

- **A 22 e a 17 pioram** (+0,111 e +0,037). A 22 ficou parada e vê a escada e a parede da Sala 17, que andaram. É o preço de juntar o bloco ao ginásio, e uma pista de que parte da folga está entre a 17 e a 22.
- **Esfera 5, céu cercado (22,3 → 35,9 graus²):** é o vão entre as barras da cerca da frente (v −45,1), antes e depois: 21,3 e 34,9 graus² passam por ela. A câmera andou 0,40 m e as barras caem em outro alinhamento. A cerca não mudou.
- **Frestas finas sem telas (41 → 69 grupos):** quase todas as novas são vãos de 1,5 a 3 cm entre as barras da rampa coberta (u −17,05 a −17,07 e −18,6), vistas de lado. O deslocamento mudou o ângulo dos pontos de vista fixos com a rampa. Com telas, o total cai (125 → 120).
- **Empates a mais no interior (30 raios):** quase todos no encontro do patamar com o corredor (v 4,88 a 4,90), onde duas lajes se sobrepõem 2 cm, com cores quase iguais. Nenhuma das 60 esferas vê.
- **Topo:** as 3 manchas que "perdem cobertura" são as bordas de rampa, telhado e chapa, que saíram de onde estavam. Nenhuma ficou aberta (`fendas_divisa.py`).
- **Chrome** (cel201 e cel202)**:** corredor oeste nos dois andares, rampa, passarela dos dois lados, escada, fachada por noroeste e vista de cima. Nas esferas 17 e 49, foto e modelo comparados do mesmo ponto.

### 4. Em aberto

- **O tamanho do deslocamento.** Faltam cerca de 1,1 m para as faixas da passarela. O que decidiria: uma trena na passarela ou no corredor de cima, ou uma foto entre a 48 e a 49.
- A borda de fora do bloco ao sul de v 6,3 não andou, e a foto de 2016 ainda pede 0,40 m ali (± 0,30).
- Largura da cobertura da rampa: 2,2 m no modelo, 1,6 a 1,7 m na foto de 2016.

### 5. Erros meus nesta rodada

- **A primeira versão instalada para teste (cel197) deixava a faixa vermelha com um degrau de 0,40 m.** Apareceu no Chrome; nenhum número mostrava.
- **A cel198 tinha 0,52 m² de chão faltando, pisos sobrepostos e duas faces coincidentes na quina noroeste** (1 039 raios na esfera 5). A bateria achou.
- **A cel199 ainda tinha um triângulo sem piso** na divisa, que o `furos_chao.py` (passo de 5 cm) não acusou e o Chrome mostrou como um risco claro. Daí nasceu o `fendas_divisa.py` (1 cm, quatro planos).
- **A cel201 tinha a fachada norte sobreposta em 316 raios,** por uma regra de altura que cortava a parede ao meio.
- **Atribuí as manchas da esfera 5 às barras da rampa sem conferir.** São da cerca da frente; o traçado dos raios mostrou. Os rótulos das duas linhas de céu da tabela também estavam trocados no rascunho.
- **Três números desta seção saíram primeiro de memória,** e a quina da 49 estava errada (−14,5 em vez de −14,81). Refiz a conta com as leituras guardadas antes de gravar, e a ferramenta agora a imprime.
- Escrevi antes que "o bloco oeste está cerca de 1,5 m longe demais" como fato confirmado por duas medidas independentes. As duas dependem da 48. O título e o resumo da seção anterior ficam como registro; vale o que está aqui.

## Varanda da entrada refeita, revogável, e pose da esfera 4 corrigida (24/12/2026; cel202 → cel207)

**Autorização do usuário (24/12/2026):** corrigir só a varanda (a passagem coberta com catraca e bancos vermelhos, entre a grade da rua e a parede da frente), só o que as fotos 4 e 5 mostram, num commit separado que possa ser desfeito sozinho. O resto do exterior continua congelado, pela regra dada pelo usuário em 02/11/2026: "vamos nos ater ao colégio em si, deixe o exterior como está por agora".

**Para revogar:** `VARANDA_NOVA=0` em `tools/rogacionista/geo.py`, regerar, rodar `poses_visualizador.py --grava` e instalar. O GLB e o CSV de peças saem idênticos aos do cel202, byte a byte (`cmp`). Reverter o commit tem o mesmo efeito.

### 1. O que estava errado

- **Um forro que não existe.** O modelo mostrava, sobre a varanda, um balanço bege de 2 m com viga escura. Nas fotos 4 e 5 a folha branca da cobertura vai lisa até a parede.
- **A pose da esfera 4 estava 1,36 m e 1,3° fora do lugar.** Bancos, janela, porta e portõezinhos tinham sido medidos com ela.
- **O erro entrava na biblioteca.** A parede e a cobertura antigas da varanda subiam a 3,60 e 3,63 m, e o piso da biblioteca está a 3,41: por dentro havia um estrado branco junto às estantes. As fotos 40 e 42 mostram piso plano até a parede. As auditorias anteriores não o acusaram.

### 2. Pose da esfera 4 (`pose_esfera4.py`)

Pontos de contato com o chão vistos pela 4 e por outra esfera: capachos, soleira, poste da grade e portãozinho com a 2 (que fica fixa); portãozinho, poste e seis pés do banco com a 5.

| Variante | u | v | rumo | altura | qui²/gl |
|---|---|---|---|---|---|
| Pose antiga | −5,00 | −42,40 | 267,0 | 1,80 | |
| Altura livre (±0,08) | −3,88 ± 0,17 | −43,10 ± 0,04 | 265,67 ± 0,29 | 1,83 ± 0,04 | 21,8/32 |
| **Altura presa (±0,02), adotada com z 1,80** | **−3,83 ± 0,14** | **−43,10 ± 0,04** | **265,66 ± 0,29** | 1,82 ± 0,02 | 25,5/32 |
| Sem o portãozinho | −3,92 ± 0,19 | −42,98 ± 0,09 | 264,79 ± 0,65 | 1,85 ± 0,05 | 17,2/24 |
| Sem os capachos | −3,70 ± 0,20 | −43,09 ± 0,05 | 265,70 ± 0,54 | 1,82 ± 0,05 | 13,2/26 |

A pose fica em `geo.VARANDA_POSE4`; `poses_entrada.json` guarda a antiga.

### 3. O que foi refeito

| Peça | Antes | Agora | Fotos |
|---|---|---|---|
| Face da parede | v −39,83 | v −40,38 | 4 (pé a el −33,9), 5 e 2 |
| Cobertura | folha a 3,60 m, com balanço bege | folha lisa até a parede, a cerca de 3,4 m | 4, 5 |
| Montantes da grade | a cada 2,4 m, até 2,6 m | u −12,1; −9,2; −6,1; −3,0; 0,3, até a cobertura | 4, 5 |
| Vigas | transversais a cada 2,4 m | uma por montante; terças em v −42,5 e −43,6; viga de caixa na grade | 4, 5, 2 |
| Banco leste | 4 pés, u −7,8 a −2,9 | 4 pés, u −5,88 a −1,86 | 4 |
| Banco oeste | 4 pés, u −14,03 a −8,3 | 6 pés, u −13,2 a −6,8 | 4, 5 |
| "Porta preta" | do chão a 2,3 m, u −2,82 a −2,42 | vidro alto, z 0,88 a 3,0, u −1,75 a −1,12 | 4; confere com a 2 |
| Janela | u −9,7 a −8,6, z 1,6 a 2,3 | u −9,2 a −7,8, z 1,5 a 2,4 | 4; confere com a 2 |
| Barrado azul | 0,95 m | 1,0 m | 4, em três rumos (1,00 a 1,03) |
| Catracas | uma de três braços | uma de três braços e uma acessível | 4; confere com a 2 e a 5 |
| Portõezinhos | dois, em u −8,0 e −7,9 | norte v −44,2 a −43,05 e sul de 0,54 m junto à parede, em u −6,05 | norte 2, 4 e 5; sul 4 e 5 |
| Luminárias e tubo de descida | não havia | três luminárias em v −42,5; tubo no montante de u −3,0 | cada uma em duas fotos ou mais |

Não modelados: presépio e árvore de Natal (temporários), conduíte aparente além do trecho reto, a placa branca e o vidro largo a leste de u 0,6 (só a 4 os vê inteiros).

### 4. Conferência (cel202 → cel207)

| Teste | cel202 | cel207 |
|---|---|---|
| Auditoria das 60 esferas, soma das médias | 69,662 | 69,617 (melhor em 6, pior em 5, igual em 49) |
| Esferas que mais mudam | | 0 −0,028; 4 −0,019; 2 −0,009; 40 e 42 −0,005; 5 +0,017 |
| Falhas em `testa_geo`, `testa_dados`, `testa_medidas` | 0 | 0 (`testa_geo` também com cada chave em 0) |
| `testa_modelo` | 122 grupos apoiados, 0 soltos | igual |
| Empates (esferas, dentro, fora), raios | 10, 152, 6 | 10, 152, 6 |
| Frestas finas e médias, grupos | 120 e 500 | 118 e 500 |
| O mesmo, amostra densa | 69 e 253 | 60 e 248 |
| `atravessa` | 1 616 de 20 366 | 1 607 de 20 173 |
| `ceu_foto`, com e sem telas (graus²) | 969,3 e 999,5 | 963,6 e 993,8 |
| `ceu_fechado`, com e sem telas (graus²) | 424,2 e 454,5 | 455,0 e 485,4 |
| Fotoconsistência A e B, células | 954 e 9 069 | 954 e 9 043 |
| Verso, intrusão | 0 e 0 | 0 e 0 |
| Vista de cima (`mapa_topo`) | | 0 manchas diferentes |
| Nove rotas de passagem | livres | livres |

- **`ceu_fechado` sobe 30,8 graus² sem céu novo.** A ferramenta só conta céu cercado por peças. Tracei os raios das manchas novas nos dois modelos: na esfera 0 nenhum mudou; nas três da esfera 2 mudaram 15, 12 pela grade e 3 pela boca oeste. As manchas já existiam, ligadas ao céu aberto; a cobertura e os montantes novos as cercaram.
- **A 5 piora 0,017** porque a varanda está no lugar que a 4 e a 2 pedem, e a pose da 5 não foi mexida (item 6).
- **Chrome:** cel205 em oito vistas (varanda dos dois lados, biblioteca, rua, ponta oeste, saída do hall, de cima), cel206 em duas e cel207, o instalado, em quatro (ponta oeste, saída do hall, biblioteca, rua). O servidor do visualizador ficou ligado só durante as conferências.

### 5. Conflito em aberto: altura da cobertura contra o piso da biblioteca

`cobertura_varanda.py`, eixo das vigas:

| Onde | Esfera 2 | Esfera 4 | Esfera 5 | Modelo |
|---|---|---|---|---|
| Na parede | 3,59 a 3,60 | 3,64 a 3,68 | 3,63 a 3,72 | cerca de 3,3 |
| Na grade | | 3,13 a 3,27 | 3,30 a 3,39 | cerca de 3,3 |

A cobertura real cai uns 0,3 m da parede para a grade. No modelo ela é plana e encosta por baixo no piso da biblioteca, que avança até v −41,72 a 3,41 m: do lado da parede fica 0,3 m baixa. O que testei para explicar:

- **Hall mais baixo que o pátio: não.** O fundo do pátio visto da 7 cai em −2,7° na foto e −2,6° no modelo; o pé do portão visto da 9, em −6,4° e −6,7°. Menos de 0,1 m.
- **Andar de cima do bloco da frente mais alto que a galeria: não.** A galeria do outro lado do pátio aparece na mesma elevação na foto e no modelo, da 39 (38,6 m) e da 41 (31,6 m); 0,2° seriam 0,13 e 0,11 m.
- **Varanda fora do lugar em v: não no tamanho necessário (1,3 m).** A borda da cobertura lida pela 5 cai em v −46,3; na foto de 2016 está em −46,0.

Fica registrado sem solução. O que resolveria: uma foto da junta entre a cobertura e a fachada, ou a altura da varanda medida com trena.

### 6. Consequência para a esfera 5 e o bloco oeste

A pose da 5 tinha sido amarrada à 4 antiga. O mesmo ajuste a põe em u −15,65 ± 0,41 (altura livre), v −42,32 ± 0,12, contra −16,74 e −42,03 no quadro do gerador: **1,09 m para leste**, de 1,06 a 1,34 conforme a variante. O modelo gravado já a leva 0,40. É um indício novo, por caminho diferente dos anteriores, de que o deslocamento do bloco oeste pode ser maior que 0,40 m. **Não mudei nem a pose da 5 nem `BLOCO_O_DU`:** a foto de 2016 dá 0,40, e com 1,5 m a cobertura da rampa sairia 0,8 a 1,4 m do lugar que ela mostra.

### 7. Correções a seções anteriores

- **A largura da cobertura da rampa não é uma pendência.** Os "1,98 a 2,21 m no modelo" da seção de bordas aéreas, repetidos nos itens em aberto do bloco oeste, são artefato de leitura do `bordas_aereas.py`. A cobertura do modelo tem 1,91 m e a esfera 5 mostra 1,92 m.
- **Portão da rampa coberta, em aberto:** a esfera 5 põe a face de fora do montante oeste em u −19,22, e o modelo em −19,08; o leste coincide (−17,41). Só a 5 vê, e ali o exterior está congelado.

### 8. Erros meus nesta rodada

- **O estrado falso da biblioteca passou por todas as baterias** desde que a biblioteca foi refeita, em 23/12/2026. Só apareceu ao comparar foto e modelo lado a lado por causa da varanda.
- **A primeira versão (cel203) tinha vidros coplanares com as molduras,** e a cel204 tinha 668 raios de empate, 516 a mais que a cel202. Corrigido no cel205.
- **Pus uma viga na ponta oeste que a foto 5 não mostra,** e deixei um vão de 0,6 m sobre a parede do recuo. Corrigidos no cel207 e no cel206.
- **Atribuí o céu novo da esfera 2 ao vão oeste antes de traçar os raios.** Os raios mostraram outra coisa (item 4).
- Interrompi duas baterias (cel205 e cel206) para corrigir o modelo. Os números acima são todos da bateria completa do cel207.

## Corredor norte, armários e Quadro de Luz refeitos, poses da 7 e da 8, e lajotas (24/12/2026; cel207 → cel209)

### 1. Como apareceu

O estrado falso da biblioteca, corrigido na rodada anterior, tinha passado por todas as baterias. Escrevi `ressalto_piso.py` para achar outros casos do mesmo tipo: ele lista as faces horizontais à vista entre 3 e 50 cm acima do piso, pela linha do gerador que as desenhou. No cel202 ele acusa o estrado (4,17 m²); no cel207, não.

A triagem não achou outro estrado, mas pôs lado a lado foto e modelo das esferas 8, 9 e 10. Dois defeitos saltaram: o forro do corredor norte estava uns 0,3 m baixo (usava a cota da verga do portal) e a divisória com porta de vidro não existia.

A primeira versão da ferramenta supunha todas as câmeras a 1,80 m, e no andar de cima tomava o fundo da laje como piso, porque a base de origem não traz os pisos com textura. Agora usa os níveis 0 e 3,406 m e aceita pontos avulsos. Com 655 pontos no cel207 deu 100 linhas do gerador; as que somam 0,3 m² ou mais são bancos, degraus, arquibancada, rampas, rodapés, pés de trave ou lajes vistas por janela. Nenhum defeito.

### 2. As poses do hall estavam em corrente, e a corrente estava errada

As esferas 1, 3, 6, 7 e 8 tinham sido posicionadas uma a partir da outra. `hall_conjunto.py` ajusta as cinco de uma vez por pontos do chão, com a 9 e a 10 fixas no quadro do pátio. Resíduo de 0,051 m (0,026 com a escala livre, que sai de 0,956 a 1,014).

| Esfera | du | dv | Rumo | Pose do ajuste (u; v) | Adotada |
|---|---|---|---|---|---|
| 1 | +0,13 | −0,82 | −0,30° | 8,679; −46,666 | não |
| 3 | +0,17 | −0,60 | −0,19° | 8,619; −43,602 | não |
| 6 | +0,08 | −0,39 | −0,07° | 11,175; −41,487 | não |
| 7 | +0,14 | −0,06 | +0,13° | 6,968; −40,063 | **sim** |
| 8 | −0,22 | −0,43 | −0,18° | 11,126; −35,333 | **sim** |

Retirar uma esfera por vez muda os resultados em até 0,05 m.

**Prova independente, pelas lajotas** (`lajotas.py`, passo e fase da malha do piso): o passo sai 0,42 a 0,436 m nas três esferas. As juntas em u caem em 6,215 (7), 6,215 (9) e 6,225 (8, trazida por 8 passos). Em v, trazidas ao mesmo passo: −31,68 (9), −31,60 (8) e −31,58 (7). Com a pose antiga a 8 ficaria a meia lajota das outras em u. **Limite da prova:** em v a correção da 8 (0,433 m) é uma lajota inteira, e a malha não a distingue de zero. Ali vale só o ajuste.

A 1, a 3 e a 6 pedem que a frente do hall vá para o norte. Isso mexe na linha da frente do colégio e **não foi aplicado** (item 6).

### 3. O que foi refeito

| Peça | Antes | Agora | Fotos |
|---|---|---|---|
| Forro do corredor norte | 2,97 m | 3,27 m, plano | 7 (3,25), 9 (3,27 e 3,29) |
| Parede oeste do corredor | u 5,62 | u 5,74, com duas janelas | 7, 9, 10 |
| Divisória com porta de vidro | não havia | pilar, viga, trilho, folhas de 0,83 m abertas, placa de direções, SAÍDA, extintor | 7, 9 |
| Parede entre corredor e hall | 0,5 m de espessura | 0,15 m, de v −36,3 a −31,0 | 7, 8, 9, 10 |
| Quadro de fotos na parede leste | não havia | v −33,95 a −31,98, z 1,37 a 1,87 | 9 e 7 |
| Janela do recuo | u 9,2, com faixa azul | u 8,9, sem faixa, com pano estreito no canto | 7, 8 |
| Banco sob a janela | não havia; a floreira avançava sobre ele | v −39,05 a −36,42 | 7, 9 |
| Floreira | ponta sul em v −38,2 | v −39,05 | 7 |
| Armários | 10 colunas, topo a 1,97 m | 18 colunas × 4 fileiras, topo a 1,77 m | 8, 9, 10 |
| Quadro de Luz | portas numa parede cheia | caixa de alvenaria de 0,63 m de fundo, 4 folhas de veneziana, 2,08 m | 8, 9 |
| Viga, laje e eletrodutos sobre ele | não havia | viga em u 12,5 a 12,68, fundo a 2,87 m | 8, 9 |
| Forro de PVC ao sul de v −39 | abóbada até 2,7 m | plano a 3,09 m | 8, 9 |
| Recuo de espera | forro a 2,7 m, sem verga | forro a 3,22 m, verga a 2,92 m, cartazes | 7 |
| Totem do mapa tátil e carteira | v −37,95 a −37,2 | canto sul da boca do recuo, v −39,1 | 7 |
| Faixa tátil | u 7,45 | u 7,62, ramal e placas remedidos | 1, 3, 6, 7, 9 |
| Barra das paredes | marrom | cinza neutro (0,62; 0,63; 0,64) | 7, 9, 10 |

Medido por uma foto só: totem, carteira, recuo e floreira (7). Suposto: altura do assento do banco (0,46 m). Não modelados: cones, carteiras do corredor ao sul da porta, guirlanda, texto do verso da placa.

### 4. A "cerâmica" do modelo era granitina

A amostra da textura `ceramica` era tirada em (10,0; −25,6) na esfera 10. A divisa entre a lajota e a granitina ali fica em v −26,3: a amostra inteira caía na granitina. Com isso o hall, o corredor norte, o laboratório e o pátio coberto apareciam com o piso errado no visualizador.

| Ambiente | Lajota | Fonte |
|---|---|---|
| Hall e corredor norte | 0,435 m, clara | amostra da 8, juntas em u 6,215 e v −31,62 (7, 8, 9) |
| Pátio coberto | 0,295 m, clara manchada | 37 (0,294 × 0,298), 36 (0,290 × 0,292), 35 (0,308 × 0,296) |
| Laboratório | a mesma de 0,295 m | aparência na 34; **passo não medido com segurança** (só faixas de chão entre as bancadas) |

A cor é a razão piso/parede da própria foto (0,67 a 0,69 no hall, nas esferas 7, 8 e 9). A divisa do modelo confere com as fotos: v −25,64 (9) e −25,37 (10) no corredor, −26,3 (10) a leste.

### 5. Conferência (cel207 → cel209)

| Teste | cel207 | cel209 |
|---|---|---|
| Auditoria das 60 esferas, soma das médias | 69,617 | 69,271 (melhor em 17, pior em 16, igual em 27) |
| Esferas que mais mudam | | 9 −0,159; 7 −0,136; 8 −0,080; 10 −0,029; 0 −0,024; 36 +0,044; 35 +0,036; 1 +0,020; 3 +0,014; 18 +0,010 |
| Falhas em `testa_geo`, `testa_dados`, `testa_medidas` | 0 | 0 |
| `testa_modelo` | 122 grupos apoiados, 0 soltos | igual |
| Empates (esferas, dentro, fora), raios | 10, 152, 6 | 9, 131, 6 |
| Frestas finas e médias, grupos | 118 e 500 | 119 e 499 |
| O mesmo, amostra densa | 60 e 248 | 60 e 249 |
| `atravessa` | 1 607 de 20 173 | 1 585 de 20 192 |
| `ceu_foto`, com e sem telas (graus²) | 963,6 e 993,8 | iguais |
| `ceu_fechado`, com e sem telas (graus²) | 455,0 e 485,4 | 464,0 e 494,3 |
| Fotoconsistência A e B, células | 954 e 9 043 | 950 e 9 053 |
| Verso, intrusão | 0 e 0 | 0 e 0 |
| Vista de cima (`mapa_topo`) | | 1 mancha: forro de PVC de 2,95 para 3,11 m |
| Nove rotas de passagem | livres | livres |

- **A 35 e a 36 não pioraram de fato.** A auditoria pinta cada piso com uma cor chapada, e a lajota nova é mais clara, com menos contraste contra a parede branca. Com a cor antiga as duas voltam aos valores do cel207 (1,4845 e 1,1486).
- **A 1 e a 3 pioram** porque a pose delas é a antiga, 0,82 e 0,60 m fora em v (item 2), e o que se vê dali já está no lugar novo.
- **`ceu_fechado` sobe 9 graus²** nas esferas 7, 8 e 10. Tracei o centro de cada mancha: todas cruzam a linha do portão da frente entre z 1,6 e 2,3 m, no vão das grades. É a rua.
- **Chrome:** cel208 em dez vistas e cel209, o instalado, em seis (corredor nos dois sentidos, hall, pátio coberto, laboratório, mural). `esferas.json` regravado: só a 7 e a 8 mudaram. O servidor ficou ligado só durante as conferências.

### 6. Em aberto: a linha da frente do colégio

Com as poses do ajuste, a soleira do portão fica em v −45,94, e não −45,10: **0,84 m mais ao norte**. O pé da parede leste do hall fica em u ≈ 13,9 (3, 6 e 8), e não 13,2.

O mesmo erro explica um conflito antigo. A foto aérea de 2016 punha o galpão do pátio 1,1 m mais ao sul do que o modelo, e a cerca da frente em v ≈ −44,7. Se o quadro da foto aérea está 1,1 m deslocado, a cerca real fica em −45,8, perto dos −45,94 do ajuste. O modelo escondia isso porque a corrente das poses do hall encurtava o hall em 0,84 m.

**Não apliquei.** A mudança leva junto o portão, a cerca, a varanda e a marquise, que são exterior congelado, e pode mudar a altura da cobertura da varanda e o deslocamento do bloco oeste, que dependem da pose da 2. Precisa de autorização; seria feita com chave própria em `geo.py`, para poder ser desfeita.

**Janelas da parede norte do pátio coberto, medidas e ainda não desenhadas.** A 37 mostra um nicho único, u −13,56 a −10,76, z 1,48 a 2,21, com uns 0,08 m de fundo, e nele duas janelas com venezianas abertas e grade ornamental: u −13,5 a −12,4 e −11,85 a −10,75. O modelo tem barras retas em −13,35 a −12,35 e −12,0 a −11,0.

### 7. Erros meus nesta rodada

- **A textura errada da cerâmica passou por todas as baterias.** Nenhum teste compara a textura do piso com a foto; os testes de cor usam uma cor chapada por tipo de piso. Só apareceu ao olhar o piso no Chrome.
- **O cel208 tinha 427 raios de empate nas esferas (eram 10) e 16 193 no interior (eram 152).** As letras do painel estavam no plano da parede, defeito que eu já tinha visto e deixado para depois; os forros novos tinham o topo no plano do topo das paredes. Corrigido no cel209.
- **A veneziana do Quadro de Luz saiu virada para dentro** na primeira versão, e só o fundo escuro aparecia.

## Linha da frente no lugar, hall refeito, revogável, e a rua como incógnita (24/12/2026; cel209 → cel218)

Autorizado pelo usuário em 24/12/2026: mover o portão, a cerca, a varanda, a marquise e a parede leste do hall, de modo revogável. **Chave:** `FRENTE_NOVA` em `geo.py`. Com 0, o modelo volta ao cel209 byte a byte (conferido com o código final). **Não autorizado e não movido:** rua, meio-fio, zebra, vagas, fachada de cima e o grupo a oeste medido pela esfera 5.

### 1. Poses

`frente_conjunto.py` (novo) ajusta de uma vez as esferas 0 a 8, com a 9 e a 10 fixas, por 305 leituras no chão: as de `hall_conjunto.py`, as de `pose_esfera4.py`, cantos de lajota comuns a 1, 2 e 3 e a zebra comum a 0, 1 e 3.

| Esfera | Antes (u; v) | Agora (u; v; rumo; altura) | De onde |
|---|---|---|---|
| 0 | 7,50; −56,10 | 6,555; −57,059; 167,38; 2,813 | condicionado ao hall |
| 1 | 8,55; −45,85 | 8,668; −46,530; 174,96; 1,709 | ajuste único |
| 2 | 4,70; −43,25 | 4,690; −43,986; 87,36; 1,80 | ajuste único |
| 3 | 8,45; −43,00 | 8,622; −43,595; 264,68; 1,80 | ajuste único |
| 4 | −3,83; −43,10 | −3,674; −43,562; 264,77; 1,80 | condicionado ao hall |
| 6 | 11,10; −41,10 | 11,160; −41,493; 165,18; 1,80 | ajuste único |

A 5 fica com a pose antiga: três poses alternativas contra o modelo novo saíram piores (1,135, 0,953 e 1,117 contra 0,928).

**A rua não está no nível do hall.** A primeira versão do ajuste tratava a zebra como se estivesse em z 0 e punha a 0 em v −56,14. Mas as cinco colunas do portão ficavam 5 a 7% mais abertas no modelo do que na foto, com o centro no lugar certo, e a base dos muretes dava a mesma folga. Só as colunas e os muretes põem a 0 em −57,02 ± 0,10; só o asfalto, em −56,16 ± 0,19; e a diferença é quase constante nas cinco marcas (0,59 a 0,91 m), como tem de ser se a zebra estiver mais baixa. Com o nível da rua como incógnita, tudo fecha junto: **a rua fica 0,143 ± 0,017 m abaixo do piso do hall**. A calçada fica no meio, o que explica a câmera da 1 a 1,71 m.

**A 4 também mudou.** Os montantes da cerca, vistos pela 0 e pela 4, entraram no ajuste. Antes os vãos lidos pela 4 encolhiam com a distância (2,92; 2,72; 2,6; 2,5 m).

### 2. Confirmações que não entraram no ajuste

- **Janela alta da varanda:** u −1,65 a −1,12 pela 0, de fora, e −1,64 a −1,10 pela 4, de dentro.
- **Parede da varanda:** o pé sai em v −40,96 na planta da 4, no mesmo plano da parede do recuo de espera (−40,98), medida por outras esferas.
- **Cerca a leste do portão:** montantes em u 15,48; 18,71; 21,88; 25,04; 28,92, o mesmo vão de 3,2 m da varanda. Nada no ajuste impunha isso.
- **Marquise:** os rumos da 0 e da 1 se cruzam em (12,80; −51,08) e (0,62; −51,11). A altura do fundo da viga dá 2,96 e 3,01 m pela 0 e 3,06 e 3,07 m pela 1, e as vigas laterais saem na horizontal. A 4 vê o canto oeste em az 116,4; o ponto novo cai em 118,9 e o anterior caía em 123,4.
- **Fiadas de lajota:** pouco mais de 20 fiadas de 0,435 m entre a soleira e a placa em T, nas esferas 3, 7 e 9.

### 3. O que mudou no modelo

| Peça | Antes | Agora | Fontes |
|---|---|---|---|
| Portão e cerca, eixo | v −45,10 | v −45,82 | 1, 2, 3, 6 |
| Parede leste do hall | u 13,2 | u 13,90, com janela, porta e janela de 4 folhas | 3, 6, 8 |
| Quina nordeste do hall | não existia | três faces, com banco | 1, 3, 6 |
| Parede oeste do hall | chanfro e vão aberto | um plano em u 3,62, com janela e porta | 2, 3, 4 |
| Portaria, pórtico, floreira, catracas | lugares antigos | relidos nas poses novas | 2, 3, 6, 8 |
| Forro do hall | abóbada | PVC plano a 3,08 m | 1, 2, 3, 6 |
| Montantes da cerca | a cada 2,4 m | a cada 3,2 m | 0 e 4 (varanda); só 0 (leste) |
| Parede da varanda | v −40,38 | v −40,98, um plano só até o hall | 4 e 0 |
| Barrado da varanda | 1,00 m | 1,08 m | 4 |
| Catracas e portõezinhos da varanda | | relidos | 2 e 4 |
| Marquise | u 1,60 a 13,35; frente em v −50,42 | u 0,62 a 12,80; frente em −51,09; vigas laterais cheias | 0 e 1 |
| Letreiros da marquise e da varanda | | relidos; ponta amarela da varanda por recorte da foto | 0 |
| Placas de estacionamento | u 14,8 e 17,8; 0,6 × 0,6 m | u 13,45 e 16,55; 0,66 × 0,89 m | 0 e 1 |

**Alturas.** O gerador escreve em altura de leitura e o hall novo foi medido em altura do modelo. As funções `*_z` do bloco convertem; na primeira versão (cel211) tudo saía até 5 cm alto.

### 4. Conferência (cel209 → cel218)

A bateria inteira rodou no cel217 e, depois do conserto da marquise descrito abaixo, de novo no cel218. Os números são do cel218.

| Verificação | cel209 | cel218 |
|---|---|---|
| Auditoria, soma das médias das 60 esferas | 69,271 | 66,395 (melhor em 8, pior em 2, igual em 50) |
| Empates: esferas / interior / exterior | 9 / 131 / 6 raios | 7 / 128 / 4 raios |
| Frestas: componentes, grupos finos, grupos médios | 10 276; 119; 499 | 10 078; 110; 443 |
| Frestas em grade densa: finos, médios | 60; 249 | 53; 242 |
| Furos no chão | 2 componentes, 6 raios | igual |
| Fotoconsistência A (esferas entre si) | 950 células, 120 grupos | 972, 117 |
| Fotoconsistência B (modelo × fotos) | 9 053, 578 grupos | 8 893, 573 |
| Peças que se atravessam | 1 585 de 20 192 grupos | 1 474 de 20 102 |
| Céu no modelo e não na foto, com / sem telas (graus²) | 963,6 / 993,8 | 1 002,1 / 1 032,3 |
| Céu por vão fechado, com / sem telas (graus²) | 464,0 / 494,3 | 786,6 / 817,0 |
| testa_geo, testa_medidas, testa_dados, testa_modelo | 0 falhas, 0 peças soltas | igual |
| Verso de foto à vista; intrusão em cômodos | 0; 0 | 0; 0 |
| Rotas de passagem | 9 livres | 9 livres |

- **Por esfera:** 3 −1,024; 6 −0,745; 8 −0,514; 2 −0,409; 7 −0,323; 1 −0,189; 4 −0,130; 9 −0,107; 0 **+0,476**; 5 **+0,100**. Nenhuma outra mudou mais de 0,01.
- **O aumento de céu por vão fechado não é furo.** Conferido raio a raio no cel217: nas esferas 2 a 8 as manchas são a rua vista entre as barras da cerca da frente; fora disso sobra cerca de 1 grau² na 5.
- **Defeito achado pela bateria e corrigido:** no cel217 as frestas na marquise subiram de 4 para 103. A telha começava 3 cm acima da testeira e as vigas laterais, horizontais, paravam antes da telha inclinada. A telha desceu 4 cm na frente e cada lado ganhou um friso inclinado; a foto da 1 mostra essa borda.

**Esfera 0, por região** (média das distâncias de aresta, em graus, com teto de 5):

| Região | cel209 | cel213 (pose da primeira versão) | cel216 (pose final) |
|---|---|---|---|
| Marquise e letreiro | 0,53 | 0,51 | 0,42 |
| Cerca a leste | 0,27 (só 74 px) | 0,36 | 0,31 |
| Fachada de cima, não movida | 0,37 | 0,53 | 0,41 |
| Portão, cerca e varanda | 2,12 | 2,03 | 2,20 |
| Rua e calçada, não movidas | 2,09 | 1,85 | **3,50** |

- **A 0 piora por causa da rua**, que ficou no lugar antigo. A região do portão é dominada pelo interior escuro, que a foto não deixa ver atrás do portão fechado; não serve para medir posição.
- **Parte do ganho nas esferas do hall não é geometria.** As réguas do forro tinham contraste demais na primeira versão e criavam arestas falsas. Só com a geometria (cel210) a soma ia de 69,271 para 68,606; com o tom medido do forro e as vigas da marquise (cel211), 66,120.
- **O Chrome não respondeu** em nenhuma das tentativas desta rodada. As vistas foram desenhadas por raios (`cam.py`, no rascunho) e comparadas com as fotos lado a lado. **Falta a conferência no visualizador.**

### 5. Em aberto

- **Rua, meio-fio, zebra e vagas** (autorizados depois; ver a seção seguinte). Com as poses novas a 0 e a 1 sobrepõem a zebra e põem o meio-fio em v −47,5 a −47,7; o modelo tem −46,80. A calçada do modelo ficou com 0,9 m; a real tem perto de 1,8. Há também um rebaixo do meio-fio diante do portão, com as abas pintadas de amarelo, de u 3 a 12,4, que o modelo não tem, e a rua fica 0,14 m abaixo do hall.
- **Grupo a oeste medido pela esfera 5** (boca da rampa, ponta norte da chapa azul, portão azul fechado, faixa vermelha): iria 0,8 a 1,1 m para o norte. O canto oeste da parede da varanda sai em u −13,5 pela 0 e perto de −13,2 pela 4; o modelo tem −14,46.
- **Altura da cobertura da varanda:** 3,57 a 3,60 m na parede pelas esferas 2, 4 e 5 (cobertura_varanda.py, pela planta); o modelo tem cerca de 3,34, preso ao piso da biblioteca.
- **Simplificados ou não vistos:** réguas do forro com o dobro da largura real (0,20 contra 0,097 m), cabeças das catracas, guirlanda não modelada, móveis da portaria em posição estimada, ponta leste do portão de correr.

### 6. Erros meus nesta rodada

- **Dei o ajuste das poses por fechado sem comparar a 0 com o portão.** A prova de tirar uma esfera por vez não acusava, porque o erro (rua no nível do hall) era comum a todas. Só apareceu ao pôr foto e modelo lado a lado.
- **Alturas do hall em quadro errado** no cel211 e no cel212, até 5 cm; achado ao listar as faces de um empate.
- **Matei o `testa_modelo` duas vezes** por falta de memória, rodando outra coisa pesada junto.

## Rua, meio-fio, calçada, zebra e vagas no lugar, revogável (24 e 25/12/2026; cel218 → cel222)

Autorizado pelo usuário em 24/12/2026: "te dou autorização para a rua, contanto que tenha o failsafe de sempre". **Chave:** `RUA_NOVA` em `geo.py`. Com `RUA_NOVA=0` o modelo é o cel218, byte a byte; com `FRENTE_NOVA=0` é o cel209 (a rua nova só vale com a frente nova). **Não autorizado e não movido:** fachada de cima e o grupo a oeste medido pela esfera 5.

### 1. Como foi medida

A rua não está no nível do hall e tem caimento, então nenhuma planta retificada num só nível serve para medi-la. Três passos:

1. **Varredura de planos** (`rua_varredura.py`, novo): em cada trecho, a altura é a que faz a foto 0 coincidir com a 1. Sem as bordas da sombra da marquise, que andou entre as duas fotos: −14,8 cm no meio-fio e 16,5 mm/m de caimento. Na zebra a varredura solta erra uma faixa (deu −0,62 m); por isso só vale com o plano único e a partida certa.
2. **Ajuste conjunto** (`rua_conjunto.py`, novo): 27 cruzamentos de divisórias e bordas da zebra vistos por três esferas (0, 1 e 3), 21 pontas de vagas (0 e 1), bases das duas placas, os dois meios-fios, o pé da cerca e a soleira do portão. Cada foto pode se corrigir dentro do erro dela.
3. **Interseção de raios** com as câmeras do ajuste, para a borda da calçada, o rebaixo e o canteiro.

| Resultado | Valor | Contra-prova |
|---|---|---|
| Rua junto ao meio-fio | −12,3 ± 1,2 cm do piso do hall | em v −51: −19,0 cm no ajuste e −20,2 na varredura de planos |
| Caimento para o canteiro | 20,3 ± 2,4 mm/m | 16,5 na varredura |
| 27 cruzamentos da zebra | as três fotos concordam a 0,06 m | |
| Meios-fios | v −47,70 a −47,75 e −58,04, paralelos à fachada a 0,1° | cadastro do GDF: paralelos a 0,3°, mas com 11,0 m entre eles; aqui, 10,3 |
| Divisórias das vagas paralelas | a cada 4,82 a 4,91 m | a regularidade não foi imposta no ajuste |

**Caimento ao longo da rua:** aparecia com 6 mm/m na varredura. Com 0,1 a 0,3° de correção na inclinação das fotos, some. Não foi desenhado.

### 2. O que mudou no modelo

| Peça | Antes | Agora |
|---|---|---|
| Altura da rua | igual à do hall | −0,12 m no meio-fio, −0,33 m no canteiro |
| Borda da calçada | v −46,80, com guia saliente de 0,15 m | v −47,70, rente ao piso do hall, pintada até a borda, face escura |
| Largura da calçada | 0,98 m | 1,88 m |
| Rebaixo diante do portão | não existia | faixa amarela de u 3,08 a 12,12, abas, e rampa até o portão |
| Faixa de embarque | 6 linhas finas | 5 faixas cheias de 0,37 a 0,39 m, duas divisórias |
| Vagas inclinadas | a cada 2,24 m | a cada 2,5 m a oeste e 2,6 a leste |
| Vagas paralelas | a cada 4,17 m, linha externa em v −55,2 | a cada 4,85 m, linha externa em v −55,99 |
| Zebrado a leste | 3 linhas | 5 linhas, u 22,6 a 29,5 |
| Canteiro | v −59,1 a −57,2 | v −59,42 a −58,04 |
| Rampa do canteiro | reta, u 1,3 a 2,2 | enviesada, u −0,87 a 0,72 |
| Avenida | 10,0 m, linhas em −62,1 e −65,7 | 10,8 m, linhas em −62,95 e −66,85 (só a esfera 0) |
| Placas | v −46,40 | (13,18; −47,19) e (16,14; −47,17) |

`desenha_solo` ganhou um nível próprio para a rua (`RUA_Z`): os revestimentos dela cedem área entre si como os outros e saem na altura `geo.z_rua(v)`, vértice a vértice.

### 3. Conferência

A bateria inteira rodou no cel222, que é o cel221 com o asfalto entrando 2 cm sob a calçada: um raio vertical escapava pela aresta comum, de largura zero.

| Verificação | cel218 | cel222 |
|---|---|---|
| Auditoria, soma das médias das 60 esferas | 66,395 | 65,833 (melhor em 2, pior em 1, igual em 57) |
| Empates: esferas / interior / exterior | 7 / 128 / 4 raios | 8 / 128 / 4 raios |
| Frestas: componentes, grupos finos, grupos médios | 10 078; 110; 443 | 10 143; 110; 461 |
| Frestas em grade densa: finos, médios | 53; 242 | 54; 233 |
| Furos no chão | 2 componentes, 6 raios | 0 componentes, 6 raios |
| Fotoconsistência A (esferas entre si) | 972 células, 117 grupos | 1 026, 116 |
| Fotoconsistência B (modelo × fotos) | 8 893, 573 grupos | 8 898, 572 |
| Peças que se atravessam | 1 474 de 20 102 grupos | 1 474 de 20 061 |
| Céu no modelo e não na foto, com / sem telas (graus²) | 1 002,1 / 1 032,3 | 1 027,9 / 1 058,1 |
| Céu por vão fechado, com / sem telas (graus²) | 786,6 / 817,0 | 794,3 / 824,7 |
| testa_geo, testa_medidas, testa_dados, testa_modelo | 0 falhas, 0 peças soltas | igual |
| Verso de foto à vista; intrusão em cômodos | 0; 0 | 0; 0 |
| Rotas de passagem | 9 livres | 9 livres; da rua ao hall, rampa de 7,1% e degrau de 1,3 cm |

O que subiu, e por quê:

- **Um empate a mais:** 1 raio da esfera 42 em z 3,41, junto da biblioteca, onde nenhum triângulo mudou.
- **Frestas médias:** os grupos a mais estão na cerca e no portão (291 para 310), vistos contra a rua; na rua, 1 para 0.
- **Fotoconsistência A:** todo o aumento está num grupo do piso do hall (179 para 234 células), que foi dividido em outros triângulos e recebeu mais amostras. As fotos discordam ali como antes.
- **Céu:** +23,9 graus² na 0; a rua mais baixa abaixa o horizonte do terreno desenhado.
- **Mapa de topo:** 2,0 m² de cobertura perdida, só na borda do terreno, a 90 m. Saíram também traços da avenida que flutuavam além dela.
- **Furos na varanda:** os 2 componentes de antes eram uma aresta de largura zero em v −39,775, que o arredondamento acha ou não. Conferido com raios a cada 1 mm: só essa linha. Não é conserto desta rodada.
- **Laje em balanço:** o testa_modelo lista uma candidata a mais, no auditório (v 13 a 16), onde nada mudou.

**O Chrome não respondeu** nas tentativas desta rodada; as vistas foram desenhadas por raios e postas ao lado das fotos.

**Esferas que veem a rua** (soma da auditoria por esfera): 0 de 1,915 para 1,604; 1 de 1,291 para 0,983; 3 de 0,444 para **0,495**.

**Por que a 3 sobe.** A foto dela tem a rua superexposta, e o detector da auditoria (Canny 40/110) perde boa parte da zebra. Com limiar baixo (12/35) e a rua antiga como controle, bordas do modelo a menos de 1° de uma borda da foto:

| Região e esfera | Rua antiga (cel218) | Rua nova (cel221) |
|---|---|---|
| Vagas paralelas, esfera 0 | 0,08 | 0,94 |
| Zebra e meio-fio, esfera 1 | 0,52 | 0,97 |
| Zebra e meio-fio, esfera 3 | 0,83 | 1,00 |
| Zebra e meio-fio, esfera 0 | 0,96, com só 427 px | 0,89, com 4 838 px |

Na zebra da 0, à sombra, este teste não decide: a rua antiga já passava, com poucas bordas. Lá vale a leitura direta dos 27 cruzamentos.

- **As correções das câmeras não foram adotadas.** Com elas a zebra encaixa ainda melhor na 3 (mediana de 0,34° para 0,17°), mas o hall, que foi medido com as poses de hoje, piora (média de 0,27 para 0,32).

### 4. Em aberto

- **Rampa entre a faixa amarela e o portão:** a borda é medida; o plano até o portão é inferido das juntas da calçada.
- **Ponta leste da calçada** (u acima de 25): a face do meio-fio some nas duas fotos e há uma ilha com poste e palmeira diante do vizinho; não modelado.
- **Rebaixo a oeste, diante do portão azul** (perto de u −14, só a 0): não modelado; anda junto com o grupo a oeste da esfera 5.
- **Avenida:** altura suposta igual à do pé do canteiro; guia sul com erro de 0,3 m; tracejado a cada 8,4 a 8,8 m, desenhado a cada 8,65.
- **Largura da rua:** 10,3 m aqui e 11,0 no cadastro. Resolve: trena.

### 5. Erros meus nesta rodada

- **Dei a primeira versão (cel219) por boa com duas fotos só.** Elas concordavam a 6 cm entre si, e a 3, que eu não tinha incluído, mostrou que a zebra estava 0,23 m perto demais. Com três fotos e pontos físicos, fechou.
- **Li o caimento lateral como declive** antes de testar a inclinação das fotos.
- **Variáveis com nome de globais do gerador** quebraram a primeira construção; as do bloco passaram a ter prefixo próprio.

## Grupo a oeste no lugar, letreiros no lugar, revogável (27/12/2026; cel222 → cel228)

Pedido: mover o grupo a oeste da entrada, com a possibilidade de voltar atrás. Autorizado por quem encomendou o projeto. Chave: `OESTE_NOVO` em `geo.py`. Com 0, o gerador devolve o cel222, byte a byte; conferido também que `RUA_NOVA=0 OESTE_NOVO=0` devolve o cel218 e `FRENTE_NOVA=0` o cel209. As três provas foram repetidas com o código final.

### 1. O que prova o deslocamento

A esfera 5 estava amarrada à 4 desde antes de a 4 ser corrigida, e levava junto tudo o que só ela mede. `oeste_conjunto.py` (novo) põe a 5 de novo por quatro grupos independentes de pistas: postes da cerca, pés do banco, foto aérea de 2016 e faixa vermelha. O u ficou preso, porque o deslocamento do bloco oeste é outra questão.

| Ajuste | v da câmera 5 | Portal da rampa, v | Quina de baixo da chapa, v |
|---|---|---|---|
| Antes (cel222) | −42,03 | −38,25 | −40,65 |
| Tudo | −42,72 ± 0,08 | −39,12 ± 0,10 | −41,50 ± 0,10 |
| Sem os postes | −42,84 | −39,08 | −41,50 |
| Sem o banco | −42,66 | −38,98 | −41,35 |
| Sem a foto aérea | −42,68 | −39,03 | −41,42 |
| Sem a faixa | −42,80 | −39,19 | −41,54 |
| Só os postes | −42,60 | −38,82 | −41,19 |
| Só o banco | −42,72 | −38,92 | −41,38 |
| Só a foto aérea | −42,94 | −39,20 | −41,49 |
| **Adotado** | **−42,72** | **−39,05** | **−41,39** |

- Nenhum grupo sozinho, nem a falta de nenhum, traz a câmera para menos de 0,57 m de onde estava.
- **Foto aérea de 2016:** o topo claro do muro some debaixo da cobertura da rampa em v −39,18; a quina de cima da chapa está em −42,12. O erro dela em v, nas bordas já conhecidas, vai até 0,18 m.
- **Sem forçar:** com a pose nova, o pé da cerca cai em v −45,83 na foto 5; o plano medido pelas outras esferas é −45,82.
- **Auditoria:** a pose nova é um mínimo local da 5 (0,739; com 15 cm a mais ou a menos em v, 0,917 e 0,865). É prova em parte circular, porque o modelo foi desenhado com ela.
- **Rumo:** adotado 84,45°, que deixa as bordas da faixa vermelha paralelas ao prédio (resíduo de 1 cm); o ajuste dá 85,5 ± 0,7.

### 2. O que mudou no modelo

- **Boca da rampa coberta:** portal de v −38,25 para −39,05; montantes relidos em −36,0, −31,1 e −26,6.
- **Chapa azul:** ponta norte de −40,65 para −41,39 embaixo e −42,12 no topo; dez postes a cada 4,0 m (eram nove a 4,42). A esfera 17 lia 4,33 porque está sobre a faixa vermelha, abaixo do piso dos postes.
- **Fecho branco da ponta norte:** a faixa vermelha da fachada segue até a quina da chapa (foto 0). A volta do fecho para a parede da varanda é suposta.
- **Marquise e placa lateral:** a marquise vai até u −14,21, e a placa "REDE ROGACIONISTA" fica em u −14,25, de v −46,0 a −41,5. Estava 0,6 m a leste, 0,4 m acima e era 1,2 m mais comprida.
- **Portão azul fechado, quina do muro, vasos, postes da cerca:** relidos com a pose nova.
- **Novos:** ponta arredondada da faixa vermelha com o braço para leste, duas tampas de inspeção e o motor do portão (tamanho estimado).

### 3. Letreiros fora de lugar, achados no Chrome

O Chrome voltou a responder e mostrou, na ponta da faixa "ENSINO MÉDIO", um trecho escuro: era a árvore de trás. Dois erros diferentes:

- **As fotos da entrada eram lidas com a pose antiga.** O gerador tirava as imagens dos letreiros usando `poses_entrada.json`, e não a regra única `geo.pose_gerador`. O defeito existe desde a linha da frente nova (cel210) e atingiu as pontas da faixa "NOSSA VOCAÇÃO É EDUCAR", a ponta da "ENSINO MÉDIO", a placa de direções (esfera 2) e a placa lateral (esfera 5). Corrigido; `testa_geo.py` agora falha se a leitura voltar ao arquivo.
- **A faixa "ENSINO MÉDIO" saía 0,40 m mais curta.** A ponta foi lida em u −14,10 no modelo gravado e entrou no gerador sem descontar o deslocamento do bloco oeste. Terminava no azimute 67,1° da foto 0, e a foto mostra 67,5°. Agora termina em 67,5°, e as letras deixaram de sair comprimidas.

Nenhuma das ferramentas automáticas pegou isso: elas comparam geometria e bordas, e a imagem colada numa placa não tem régua. Só olhar o visualizador mostrou. Com `OESTE_NOVO=0` os dois erros voltam, porque a chave devolve o cel222 exato.

### 4. Conferência

| Checagem | cel222 | cel228 |
|---|---|---|
| Auditoria foto × modelo, soma das 60 médias | 65,833 | **65,635** (esfera 5: 0,930 → 0,739; as outras mudam até 0,005) |
| Empates (raios): esferas / interior / exterior | 8 / 128 / 4 | 8 / 128 / 4 |
| Frestas: componentes / grupos finos / médios | 10 143 / 110 / 461 | 9 925 / 109 / 468 |
| Varredura densa: grupos finos / médios | 54 / 233 | 43 / 236 |
| Componentes sem chão | 0 | 0 (os mesmos 6 raios isolados de aresta) |
| Fotoconsistência A / B (células) | 1 026 / 8 898 | 1 032 / 8 973 |
| Peça dos dois lados do corte (`atravessa.py`) | 1 474 de 20 061 | 1 480 de 20 112 |
| Céu a mais, graus² (com / sem telas) | 1 027,9 / 1 058,1 | 1 007,5 / 1 037,7 |
| Céu fechado, graus² (com / sem telas) | 794,3 / 824,7 | 833,5 / 863,9 |
| Linhas com ressalto de piso à vista | 104 | 106 (das que passam de 0,3 m², só as três do piso da passagem mudam, com ela) |
| Verso, intrusão, `testa_*` | 0 | 0 |

A vista de cima mudou em 16 manchas, todas do grupo a oeste, e nenhuma perdeu cobertura. As nove rotas a pé seguem livres. Nas fendas da divisa oeste não apareceu mancha nova de chão.

**O que subiu, e por quê:**

- **Céu fechado:** a esfera 2 responde por 32,6 dos 39,2 graus² a mais. É o céu sobre o muro, visto pela ponta da varanda. O vão ficou **menor**, mas a aba branca nova o separou do céu aberto, e por isso passou a entrar na conta. A foto mostra árvores ali, fora do lote. A mesma foto mostra a aba branca que o cel222 não tinha.
- **Grupos médios de fresta (+7) e densos (+3):** os que mudaram ficam entre as barras da cerca, em v −45,82, e no portal. São vãos de grade.
- **`atravessa.py` (+6) e fotoconsistência B (+75 células, dois grupos a menos):** acompanham as peças movidas; os seis não foram vistos um a um.
- **Laje em balanço:** a marquise mais comprida entra como candidata (13,4 m², apoio numa linha só). Uma marquise é isso mesmo.

**Dois defeitos meus que a bateria pegou no cel227, corrigidos no cel228:** o fecho branco estava no mesmo plano da parede da fachada (v −40,98; 1 579 raios de empate, 9 deles nas esferas), e o piso da passagem entrava 0,5 m na sala ao norte (4 raios).

**Chrome (cel225 e cel226, em 27/12/2026):** frente, rua e grupo a oeste vistos de onze pontos, dentro e fora, do chão e de cima. A frente e a rua das duas rodadas anteriores, que tinham ficado sem essa conferência, estão entre eles. O cel227 e o cel228 só diferem pela ponta da faixa, conferida por raios ao lado da foto 0, e pelos dois empates acima; a ponta norte e a passagem foram olhadas de novo com o cel228 instalado.

### 5. Em aberto

- **Distância do bloco oeste em u:** os postes põem a câmera 5 uns 0,4 m mais a leste, e o banco 0,8 a 1,1 m; a foto aérea e a faixa vermelha confirmam o lugar atual. Nada mudou. Resolve: trena na passarela.
- **Faixa vermelha rebaixada:** entre v −40,8 e −29 ela está 13 a 15 cm abaixo dos lados azuis (esfera 5). O modelo segue plano.
- **Fachada de cima:** não autorizada. A ponta oeste da faixa vermelha dela está uns 0,2 m mais baixa que na foto 0; o fecho novo desce até encontrá-la.
- **Fim da parede azul sob a chapa:** entre v −27,4 (rumo) e −29,3 (elevação).
- **Cerca a oeste de u −18,95:** na foto 0 são painéis azuis cheios; no modelo, grade.
- **Não modelados:** rebaixo do meio-fio perto de u −14, ralos.
- **Montante oeste do portal da rampa:** face de fora, uma foto só.

### 6. Erros meus nesta rodada

- **Usei o passo igual dos montantes da rampa como confirmação do portal.** A 5 mostra vãos desiguais (3,0, 4,9 e 4,5 m). O argumento não vale e foi retirado; os da tabela acima não dependem dele.
- **Desenhei o fecho da ponta norte todo branco** antes de olhar a foto 0, que mostra a faixa vermelha seguindo.
- **Movi o fim da parede azul para v −28 sem prova** para fechar o piso; isso invadiu a sala. Voltou a −27,5, dentro da faixa das duas leituras.
- **Dei as rodadas cel210 a cel222 por prontas sem o Chrome.** Ficou escrito que ele não tinha respondido, mas o defeito das placas passou por todas as checagens automáticas sem aviso.

## Pátio coberto, corredor sul, alcova e laboratório refeitos, e o corredor no nível certo (27/12/2026; cel228 → cel233)

> **Substituído em parte:** o degrau é de 0,165 m em v 15,96, e não de 0,14 m em v 16,06. Ver "O degrau do corredor é de 0,165 m", adiante.

Pedido: continuar com rigor. Quatro ambientes vizinhos, ligados pelas mesmas paredes: o pátio coberto dos tatames (esferas 35, 36 e 37), o corredor sul (32 e 38), a alcova das mesas com o corredorzinho (31 e 33) e o laboratório (34). Nada foi enviado ao repositório remoto.

### 1. O que estava errado: a altura da câmera

As esferas 31, 33, 35, 36 e 37 eram lidas com a câmera a 1,75 m do piso, valor herdado. No resto do térreo ela já tinha sido medida em 1,865 m. Uma altura errada encolhe tudo na mesma proporção, e nenhuma foto sozinha acusa isso. Três ajustes, cada um com tudo solto ao mesmo tempo e com provas independentes:

| Ajuste | Ferramenta | O que prende | Resultado |
|---|---|---|---|
| Pátio coberto | `patio_coberto_conjunto.py` | linhas longas das paredes, pilares, pés de ventilador, 38 cantos do xadrez de tatame, a parede do corredor e os pilares do ginásio | altura **1,850 ± 0,024 m**, de acordo com 1,865 (adotado). Sem as duas pistas de escala, ela volta ao valor de partida: são elas que decidem |
| Corredor sul e laboratório | `patio_lab_conjunto.py` | as mesmas janelas vistas pelo corredor (38, 32) e por dentro do laboratório (34), cano de incêndio, porta e montante do pátio (37) | 38 anda 0,18 m, 32 anda 0,05 m, 34 anda 0,93 m e fica a 2,12 m do corredor |
| Alcova e corredorzinho | `alcova_conjunto.py` | porta do laboratório vista pela 31 e pela 33, janelinha e bancadas vistas através dela, mural, cano, marca vermelha do piso | 31 a **1,995 m** e 33 a **2,00 m** do corredor; 14 ajustes, cada um sem um grupo de pistas, com até 0,05 m de desvio em planta |

As três câmeras da alcova e do laboratório estão mais altas porque **o piso ali está 0,14 m acima do corredor**. Provas: a marca vermelha do piso, vista pela 31 e pela 32, só coincide com o piso entre 0,11 e 0,16 e a rampinha rosa que a 32 mostra. A 30 não entrou no ajuste e dá o pé da parede sul em −104,0° e −18,0°; o modelo novo dá −103,9° e −18,0°.

### 2. O que mudou no modelo

**Pátio coberto (cel229 a cel231).** O pátio era 6,6% pequeno.

- Parede da rua de v 52,80 para 53,18; fundo de u 18,3 para 20,35; divisória de u −6,3 para −5,71.
- A janela comprida da parede norte era a mesma janela lida duas vezes (a 36 e a 37 estavam 1,1 m fora uma em relação à outra).
- Janelas do laboratório com veneziana e grade ornamental, no fundo de um rebaixo. Estavam medidas desde 24/12 e não desenhadas.
- Paredes, telhado, vigas, tatames (38 cantos medidos, peça de 0,981 m), mesas, estante, camas elásticas e marcas de piso relidos.
- A lajota pequena passa de 0,295 para 0,316 m, pela mesma escala.

**Corredor sul (cel231 e cel232).**

- Cano vermelho de incêndio, que faltava, da alcova ao portão do fundo.
- Janelas altas da parede leste nos lugares que os dois lados confirmam: v 40,45 a 42,55; 42,93 a 44,14; 45,90 a 47,92.
- Porta do pátio em v 48,80 a 49,56. O vestíbulo que havia ali não existe.
- Portão do fundo de v 53,00 para 53,34, na face de fora do muro.
- Vigas do teto relidas na planta com a pose nova: as de v 46,25; 47,65; 49,05 e 50,43 estavam de 0,15 a 0,25 m a norte, a de 44,79 era estimada em 44,30, e as de 30,45 a 38,13 andam até 0,08 m.

**Alcova e corredorzinho (cel232).** Redesenhados: rampinha, vigas, três mesas cobertas, bebedouro, hidrante, extintor, trilho e folha do portão azul, grade sanfonada recolhida, porta escura.

**Laboratório (cel232).** Redesenhado inteiro: seis janelas verdadeiras (as mesmas do corredor e do pátio, com abertura real), duas vigas, bancadas, capela, armários, estante, quadros. Um vão que ligava o laboratório ao pátio não existe e foi retirado.

### 3. O corredor sul estava 0,14 m alto (cel233)

`ginasio_nivel.py` põe a 30 e a 31 num ajuste só. Elas veem, de lados opostos, os postes da grade, a linha lateral, uma trave e a borda da alcova.

- **Alcova e corredor azul da quadra estão no mesmo nível** (diferença de até 0,01 m em todos os 15 ajustes), e a quadra até 0,04 m acima deles.
- **O conjunto está acima do corredor sul:** 0,13 a 0,26 m, conforme a altura da câmera 30 sobre a quadra (3,4 a 3,1 m).

Em 22/12 ficou escrito que o corredor, as salas, a alcova e o ginásio estavam todos 0,14 m abaixo do tablado da passagem, "sem degrau entre si". A primeira parte vale para o corredor; a segunda era impressão, e a rampinha entre o corredor e a alcova a desmente. O certo é: **ginásio, alcova e laboratório no zero do modelo, e o corredor 0,14 m abaixo.** Quatro desacordos antigos fecham com isso:

| Leitura | Pelo corredor, menos 0,14 m | Pelo outro lado |
|---|---|---|
| Janelas altas da sala rosa (27 × ginásio) | 1,95 a 2,44 | 1,89 a 2,44 |
| Verga da alcova (31 × 30) | 2,50 a 2,51 | 2,45 a 2,55 |
| Forro do corredor, da alcova e do laboratório × forro da passagem | 2,94 a 2,96 | 2,93 |
| Degrau no fim dos tablados (26 × 22), em v | 16,03 a 16,10 | 16,02 a 16,06 |

A última linha é a prova mais forte: pela 26, topo e pé do degrau só caem no mesmo v, nos quatro pontos lidos, com 0,14 m de altura.

**O que o modelo não tinha e três fotos mostram (17, 22 e 26):**

- **Degrau azul** em v 16,06, de parede a parede, onde os tablados da passagem acabam.
- **A faixa vermelha é um rebaixo** de 1,53 m entre os dois tablados, com 0,11 m de fundo na ponta norte e 0,14 na sul, bordas pintadas e grelha de v 15,47 a 15,90. O modelo tinha uma pintura plana com uma faixa escura ao lado, anotada como "canaleta ou pintura em sombra: ilegível". Era a face do rebaixo.

**Como foi feito.** `nivel_sul.py` trabalha sobre o GLB já gravado, depois do `bloco_oeste.py`: corta os triângulos nas bordas das zonas de `geo.NIVEL_ZONAS` e desce a parte de dentro. Descem o corredor, as salas laranja e rosa e o pátio coberto (que ficam a −0,14), e também a alcova, o corredorzinho e o laboratório, que o gerador desenha a 0,14 (e ficam a 0). As poses das doze esferas desses ambientes descem junto (`geo.NIVEL_ESFERAS`). Chave: `NIVEL_SUL=0` devolve o piso plano.

**Forro.** Desenhado a 3,00 em toda parte, ficava longe demais do piso novo. Varredura de 0 a 0,12 m de descida, com a auditoria decidindo: a 28 e a 32 têm o melhor valor em 0,04 (2,96, os 3,10 medidos); a 25 e a 27 pedem a descida inteira (3,00 do próprio piso); a passagem não pede nenhuma. As vigas do corredor ficam a 2,84 m do piso dele; a 2,88, o valor medido, três das quatro esferas pioram.

### 4. Efeito por fora

O exterior está congelado. Estas rodadas são de interior, mas duas peças do fundo também aparecem por fora:

- **Telhado do pátio coberto:** 0,06 m mais alto em v 50,5 e 0,11 m em v 53,0 que no cel228 (raios verticais, u −13 a 15), porque a altura vem das fotos de dentro. Em u 19, onde a cobertura ficava a 3,95 m, desceu 0,22 a 0,59 m.
- **Muro e portão do fundo:** 0,34 m (portão) e 0,38 m (parede) para o sul.

A parede é a mesma por dentro e por fora, então não há chave só para isso. O que é **só** exterior ficou desligado, na chave `FUNDO_NOVO` de `geo.py`, à espera de autorização: telhado do pátio de u −16,2 a 26,5 (hoje −14,6 a 22,7), ala oeste de cima até v 49,7 (hoje 53) e o último vão do corredor sem laje, com grade deitada. Fontes: foto aérea de 2016 e esfera 38.

### 5. Conferência (PARCIAL: a bateria completa do cel233 não foi lida)

| Checagem do cel233 | Resultado |
|---|---|
| Auditoria foto × modelo das 15 esferas do conjunto (17, 22, 25 a 28, 30 a 38), soma das médias em graus | cel228 16,957; cel232 15,060; **cel233 14,869** |
| Esferas que pioram contra o cel228 | 38 (+0,039), 26 (+0,027), 17 (+0,004), 27 (+0,001); a 30 fica igual |
| `testa_geo`, `testa_dados` | 0 falhas; `testa_medidas` ok |
| Passagem pelos interiores refeitos | livre; um só degrau, o de v 16,1 |
| Raios que atravessam o chão, vistos de 15 esferas e 12 pontos | nenhum dentro do conjunto; restam os da rua, iguais aos do cel228 |

**Falta para fechar a rodada:** auditoria das 60 esferas, empates, frestas, furos, fotoconsistência, céu, `atravessa`, `ressalto_piso`, teste de `NIVEL_SUL=0` e conferência no Chrome. O visualizador ainda mostra o cel232.

**Achado e corrigido na conferência:** 1 cm do piso da quadra descia junto com a borda da alcova (zona até u −7,31, piso até −7,32), e faltava a face sob o portão do fundo, entre o piso de dentro e o de fora. A 38 mostrou ali também uma soleira de cimento, de v 52,93 ao portão, agora desenhada.

### 6. Em aberto

- **Nível absoluto do ginásio:** 0,13 a 0,26 m acima do corredor pelo ajuste; adotado 0,14, o da alcova. Com a escala da quadra como está, sairia 0,21 a 0,24. A trave de 2 m pede a câmera 30 a 3,27 m, e ela está a 3,20.
- **Rebaixo ao norte de v −4,2:** a faixa vermelha segue rebaixada 13 a 15 cm de v −40,8 a −29 (esfera 5); o modelo ali continua plano.
- **Junta e remendos do tablado** não desenhados.
- **Laboratório:** lajota de 0,303 m contra 0,316 da textura; móveis por uma foto só (±0,1 m); esqueletos, torsos e modelos anatômicos não desenhados; conteúdo das prateleiras simplificado.
- **`patio_lab_conjunto.py`, grupo `pilar`:** a identificação dos dois pilares da parede oeste vistos pela 32 e pela 38 não fecha. As poses adotadas são as do ajuste sem ele, e com ele mudam no máximo 0,1 m e 0,2°.
- **Porta escura do corredorzinho:** o cômodo atrás dela nunca foi fotografado.
- **Alcova:** grade sanfonada e estandarte simplificados, desenho do estandarte ilegível.
- **Pátio:** faixa clara no topo da parede na 35; último trecho além da parede do fundo, inferido.

### 7. Erros meus nesta rodada

- **Culpei a pose nova da 38 pela piora da auditoria** antes de ver que o portão, as descidas de água, as tampas e as vigas dela tinham sido medidos com a pose velha. Relidos, a nota volta ao que era (0,824 → 1,071 → 0,821, antes de o corredor descer).
- **Li como espelho de degrau a faixa escura na borda da alcova**, vista pela 30, e desenhei um degrau para a quadra. Ampliada, é a tira de granilite entre o trilho do portão e a borda, no plano do piso. Só apareceu porque os três desacordos do ginásio me fizeram medir o nível dele. Cheguei a escrever que o ginásio inteiro estava baixo, telhado incluído, antes de reler a que nível o corredor está.
- **Três leituras erradas no primeiro ajuste da alcova** (pé da parede na 33, quina na 32, piso do laboratório a 0,25 m), corrigidas nas elevações.
- **Duas variáveis minhas com nome já usado no gerador** (`EV1`, `ZA`): uma peça ia para o lugar de outra. Uma verificação de nomes repetidos entre blocos passou a rodar a cada edição.

## O degrau do corredor é de 0,165 m, em v 15,96 (27/12/2026; cel233 → cel236)

A bateria completa do cel233 mostrou empates novos no degrau, e a remedição do degrau por gradiente derrubou o valor adotado na véspera. **Esta seção substitui o 0,14 m e o v 16,06 da seção anterior.**

### 1. Altura e posição do degrau

| Leitura | Valor |
|---|---|
| 26, pé e topo pelo máximo do gradiente, 14 azimutes | 0,157 a 0,178 m; média **0,165 ± 0,003 m** |
| Forro: 3,08 a 3,10 m do corredor (26, 28, 32, 38) contra 2,93 do tablado (17, 22) | 0,15 a 0,17 m |
| Centro das janelas altas da sala rosa: 2,335 pela 27 contra 2,165 pelo ginásio | 0,17 m |
| Pé do degrau pela 26 | v 15,95 a 16,00 no lado oeste, 16,06 a 16,09 no leste |
| Topo do degrau pela 22, mais longe | v 15,86 a 15,96 |

Adotados 0,165 m (`NIVEL_SUL`) e v 15,96 (`REB_V`). O degrau pode ter cerca de 0,1 m de viés entre as pontas; o modelo o tem reto. A alcova, o corredorzinho e o laboratório continuam 0,14 m acima do corredor, medida própria deles, e ficam portanto 2,5 cm abaixo do tablado e da quadra. A faixa de granito da alcova vence esses 2,5 cm.

### 2. O que mudou no modelo

- **Zonas de nível** (`NIVEL_ZONAS`) com as bordas nas faces das paredes, e não no meio delas. A descida do forro passou a ser a de cada zona, pela altura medida: corredor a 3,10 do piso dele, alcova e laboratório a 3,07 a 3,10 do corredor, salas laranja e rosa a 3,00 do próprio piso.
- **`nivel_sul.py`:** a face que está no plano da borda desce com a peça a que pertence, pelo lado da normal. Antes ia sempre para o mesmo lado, e a face de uma parede podia ficar sem a parede.
- **Vigas, banco e mureta** partidos no degrau já no gerador. O banco de pastilha termina no degrau, com topo e face sul de azulejo; a mureta tem a frente em u −19,30 (26, 28 e 32: −19,27 a −19,31).
- **Corredorzinho (33):** viga sobre a porta do laboratório e canto recortado do reboco.
- **Três frestas da própria mudança**, achadas pela bateria do cel235 e fechadas no cel236: o ressalto de 2,4 cm da telha translúcida sobre o degrau (1,7 a 4,2 cm), o pé das paredes ao lado da faixa de granito (0,6 a 2,7 cm, vistas da 31) e um painel que parava 5 mm antes da pilastra em (−7,94; 18,45).

### 3. Checagens

| Checagem | cel228 | cel235 |
|---|---|---|
| Auditoria, soma das médias de 60 esferas (graus) | 65,635 | **63,448** (cel236: igual) |
| Empates: esferas / interior / exterior (raios) | 8 / 128 / 4 | 4 / 115 / 5 |
| Frestas nos 1 496 pontos: grupos finos / médios | 109 / 468 | 125 / 504 |
| Malha densa de 151 pontos: grupos finos / médios | 43 / 236 | 55 / 239 |
| Fotoconsistência, células A / B | 1 032 / 8 973 | 1 015 / 8 206 |
| Peças vistas de lado errado, intrusões próprias | 0 / 0 | 0 / 0 |
| Furos | 3 raios isolados | 3 raios isolados |
| `testa_geo`, `testa_dados`, `testa_medidas` | 0 falhas | 0 falhas |

- Auditoria contra o cel228: pioram a 38 (+0,047) e a 17 (+0,005); melhoram 34 (−0,509), 35 (−0,357), 33 (−0,294), 37 (−0,278), 36 (−0,245), 31 (−0,239), 32 (−0,186), 28 (−0,098) e 26 (−0,020).
- Nos 73 pontos de vista que acusavam as três frestas, o cel236 não tem mais nenhuma delas. **As frestas nos 1 496 pontos e os empates não foram refeitos no cel236**: entram na bateria da próxima versão.
- `aprofunda.py` acusa dois grupos junto à parede norte do pátio (u −3,4 a −2,8 e 6,2 a 6,8, v 48,7 a 49,0, z 2,6 a 3,3): são partes altas da parede refeita, vistas agora mais fundo.
- `NIVEL_SUL=0` devolve o piso plano, com 0 falhas em `testa_geo.py`.
- Passagem: um degrau só, de 0,16 m, em v 16,0; da alcova à quadra, nenhum.
- **Visto de fora:** o telhado do pátio coberto fica 0,04 a 0,13 m mais alto que no cel228, e 0,25 a 0,62 m mais baixo na ponta leste (u 19 a 22). O `mapa_topo.py` acusa 3,9 m² de cobertura perdida nessa mancha, quase toda na borda que mudou de lugar; descoberto de verdade fica 0,15 m².

### 4. Erros meus

- **O 0,14 m saiu de quatro pontos marcados à mão.** Por gradiente, em 14 azimutes, a mesma foto dá 0,165. Aresta se lê pelo gradiente, com vários azimutes.
- **Escrevi alturas do telhado do pátio sem conferir** na seção anterior e as corrigi depois de medir.
- **Bordas de zona no meio de paredes e peças contínuas sobre o degrau** produziram 1 933 raios de empate numa das malhas do cel233.

## Andar de cima ao sul refeito: corredor, música, informática e hall da escada (27 e 28/12/2026; cel236 → cel239)

As esferas 54, 56 e 58 estavam entre as piores da auditoria (médias de 1,97 a 2,25°). As poses delas vinham de uma escala forçada: câmera a 1,66 m do piso, para a parede das salas caber em u −14,65. Foram refeitas num ajuste conjunto, sem usar o modelo, e o andar foi redesenhado por ele.

### 1. O ajuste conjunto

`tools/rogacionista/ala_conjunto.py` segue na foto linhas compridas (piso, forro, vigas, peitoris) pelo máximo do gradiente e junta azimutes de quinas e elevações de pontos. Poses, inclinação e faces das paredes saem ao mesmo tempo. As leituras estão em `data/rogacionista/ajuste_ala/leituras_cima.json`; os resultados, em `conjunto_*.txt`, na mesma pasta.

| Rodada | Esferas | Leituras | s0 | Uso |
|---|---|---|---|---|
| v10 | 54 a 59 | 1 111 | 1,22 | Poses da ala, corredor e salas |
| v14 | 52 a 59, parede comum presa em `CU1` e a 53 presa ao térreo | 1 598 | 1,16 | Pose da 53 |
| v15 | 52 a 59, com a 52 e a 53 livres e 21 pontos do corredor | 1 618 | 1,19 | Hall e pose da 52 |

| Esfera | Pose antiga (u; v; rumo; z) | Pose nova |
|---|---|---|
| 52 | −8,500; 16,500; 344,00; 5,120 | −8,687; 17,477; 350,62; 4,969 |
| 53 | −16,613; 17,039; 166,58; 4,900 | −16,637; 16,963; 167,07; 4,959 |
| 54 | −8,697; 29,179; 81,29; 4,745 | −8,745; 29,137; 81,43; 4,989 |
| 55 | −12,662; 29,173; 351,33; 4,756 | −13,042; 29,023; 350,38; 4,950 |
| 56 | −8,648; 34,172; 263,34; 4,726 | −8,696; 34,363; 263,25; 4,975 |
| 57 | −12,287; 36,550; 333,00; 4,754 | −12,366; 35,391; 346,72; 4,918 |
| 58 | −8,704; 43,500; 87,60; 4,805 | −8,653; 43,763; 85,26; 4,986 |
| 59 | −12,742; 39,850; 175,60; 4,754 | −12,561; 41,785; 173,90; 4,949 |

O rumo da 57 estava 13,7° errado, o da 52, 6,6°; a 59 estava 1,9 m fora do lugar.

### 2. O que mudou no modelo

- **`ala_cima.py` (novo):** corredor de 1,25 m com forro a 2,62 e oito vigas; frentes de vidro com folhas de correr; sala de música de v 25,62 a 30,61; laboratório de informática de v 31,02 a 45,39, com três vigas, quatro bancadas duplas e as máquinas nas posições lidas. A peça que o modelo chamava de "TV" é um rack de rede com cabos azuis (57 e 59). O hidrante, antes sem posição, saiu do quadro no piso, lido em separado pela 54 e pela 56 com 2 a 4 cm de diferença.
- **`hall_cima.py` (novo):** hall da 52 com três degraus rebaixados até a porta de vidro, guarda-corpo, duas venezianas, extintor, quadro do piso, pilastra, grade com portão, escada em U (7 espelhos até o patamar e a volta por cima), laje com vigas, telha da passagem, viga azul inclinada e poste.
- **`medidas.csv`:** de 123 para 14 linhas. As outras descreviam peças que não existem mais no gerador.
- Guarda-corpos do recuo da escada azul passaram de 1,00 para 1,14 a 1,16 m (52 e 53), e o poste azul da 53, de v 13,90 para 12,96.

### 3. Contradição aberta: o térreo e as janelas do ginásio não dão o mesmo lugar

As salas de cima estão presas às janelas do ginásio; o corredor oeste de cima e o hall, à escada azul e ao térreo. Os dois quadros não fecham:

| Régua | Parede sul do hall (v) | Parede comum com o corredor oeste (u) |
|---|---|---|
| Térreo | 18,50 (parede norte do ginásio) | −14,647 (`CU1`) |
| Ajuste livre (v15) | 17,50 ± 0,11 | −15,19 ± 0,11 |
| Só a 52 olhando o corredor | 17,52 ± 0,11 | −15,17 ± 0,11 |
| Só a 54 olhando o hall | 17,27 ± 0,25 | −15,67 ± 0,17 |
| Tripé a 1,80 m do piso, como no térreo | 17,91 ± 0,10 | −14,88 ± 0,09 |

- **Hipótese do tripé.** O ajuste põe as câmeras da ala de 1,83 a 1,90 m do piso, e o tripé mede 1,80 no térreo. Impor 1,80 tira de 0,3 a 0,4 m das duas diferenças, mas custa ajuste (1 036 contra 1 004). E a altura das venezianas pede o contrário: 1,18 m pelo lado do ginásio, 1,10 pelo corredor. Uma escala vertical livre na foto fica em zero e não explica nada. **Não resolvido.**
- **O que foi adotado.** O conjunto do hall foi levado inteiro 1,047 m para o sul, encostado na parede do ginásio. A diferença ficou no trecho liso do corredor (v 18,7 a 23,5). A oeste, as salas foram comprimidas até `CU1`: a face dos pilares mede −14,862 ± 0,063.
- **O que resolveria.** Mover o corredor oeste de cima cerca de 0,4 m para oeste. Num modelo de teste com a parede em −15,012 a auditoria melhora nas três esferas das salas: 55 de 1,488 para 1,239, 57 de 1,419 para 1,262, 59 de 1,441 para 1,319. Aparece na fachada, e por isso espera autorização.

### 4. Checagens

| Checagem | cel236 (*: cel235) | cel239 |
|---|---|---|
| Auditoria, soma das médias de 60 esferas (graus) | 63,448 | **61,311** |
| Empates: esferas / interior / exterior (raios) | 4 / 115 / 5 * | 7 / 116 / 4 |
| Empates nos 105 pontos novos do andar de cima | não havia | 6 (de aresta) |
| Frestas nos 1 496 pontos: grupos finos / médios | 125 / 504 * | 113 / 498 |
| Malha densa de 151 pontos: grupos finos / médios | 55 / 239 * | 46 / 236 |
| Frestas nos 105 pontos novos: grupos finos / médios | não havia | 1 / 11 |
| Fotoconsistência, células A / B | 1 015 / 8 206 * | 974 / 8 059 |
| Peças vistas de lado errado, intrusões próprias | 0 / 0 * | 0 / 0 |
| Furos | 3 raios isolados * | 3 raios isolados |
| `testa_geo`, `testa_dados`, `testa_medidas` | 0 falhas | 0 falhas |

| Esfera | cel236 | cel239 | Diferença |
|---|---|---|---|
| 52 | 1,001 | 0,814 | −0,187 |
| 53 | 0,979 | 0,991 | +0,012 |
| 54 | 1,970 | 1,430 | −0,540 |
| 55 | 1,359 | 1,488 | **+0,130** |
| 56 | 2,118 | 1,293 | −0,825 |
| 57 | 1,615 | 1,421 | −0,195 |
| 58 | 2,245 | 1,389 | −0,857 |
| 59 | 1,115 | 1,440 | **+0,325** |

- **A 55 e a 59 pioraram.** Na pose antiga elas combinavam com as paredes do modelo antigo. Agora as paredes seguem o ajuste das seis esferas, mas a oeste estão comprimidas até `CU1`; com a parede solta (seção 3) as duas melhoram.
- O grupo fino dos 105 pontos não é vão: é um rodapé preto contra um pilar preto na sala laranja. Os 11 médios ficam todos longe do que foi refeito, na faixa do corredor oeste (u −18,7 a −17,2, v −13,5 a −1,0). Os pontos estão em `data/rogacionista/pontos_andar_cima.json`.
- **Vista no Chrome: não feita.** O navegador não respondeu em três tentativas nos dias 27 e 28. No lugar, oito vistas do mesmo GLB pelo renderizador local (hall, passagem, escada, corredores e as duas salas) e as fotos das esferas 54, 55 e 59 sobre o modelo. Falta repetir no Chrome.
- `mapa_topo.py`: nenhuma mancha de cobertura diferente entre o cel237 e o cel239.

### 5. Aparece por fora

- A parede do fim sul da ala passou de v 46,18 para 46,50, acima do telhado do pátio coberto.
- O lanternim sobre a escada (chapa branca, com janela a oeste) foi visto na 52 e **não** foi modelado: subiria acima da cobertura.

### 6. Não resolvido ou suposto

- Espelho dos três degraus do hall: 0,17 m supostos. O rebaixo termina 0,25 m antes do guarda-corpo, porque embaixo está a parede da sala laranja.
- A porta de vidro do hall ficou com 0,76 m; mede cerca de 1,07. A escada azul ocupa o espaço a oeste.
- Vigas de v 20,8 e 24,0 lidas só de longe (±0,2 m ou pior). Salas atrás das duas portas escuras e atrás da janela interna: nunca fotografadas.
- Aonde chega o lance de cima da escada do hall: não aparece em nenhuma foto.

### 7. Erros meus

- **Prender a 53 ao térreo e o hall à 53 antes de testar o corredor.** A primeira montagem do cel238 deixou as peças do corredor de 1 a 2° fora na 52. Só apareceu na sobreposição ampliada do corredor; a nota geral da esfera já parecia boa.
- **Tiras pretas das cadeiras no plano do encosto**: 28 dos 36 raios de empate nas esferas do cel237.
- **Peças do hall terminadas no mesmo plano** (laje e espelho do rebaixo, guarda-corpo e poste, pilar e parede da sala): cerca de 1 270 raios de empate que a bateria **não via**, porque nenhum dos pontos de vista dela ficava dentro do hall ou nas salas de cima além das próprias esferas. Com 105 pontos novos ali apareceram, e também uma fresta de 1,3 cm sobre a parede sul do hall, fechada.
- **Uma ferramenta de ajuste que passava de dois minutos** por percorrer linha a linha; vetorizada, faz a mesma conta em cerca de 20 s (o v10 repete os mesmos números).

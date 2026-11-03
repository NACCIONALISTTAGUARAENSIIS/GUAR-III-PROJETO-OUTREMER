# Virtualização do Colégio Rogacionista (Sede): registro documental

Piloto experimental de virtualização de interiores. Lote `00152I6B0335` (QE 38 AE 8 Lote B, Guará II). Uso sem publicação direta nem monetização, por decisão do usuário em 02/11/2026. As fotos são de terceiro e não entram no repositório.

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

Estado atual: 285 peças em `data/rogacionista/modelo_patio_pecas.csv`; a contagem por situação está no próprio arquivo. "Medida" vale para a posição; a aparência pode ser simplificada. As versões anteriores estão em `tools/rogacionista/modelo_patio_v1.py` e `modelo_patio_v2.py`.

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

**Deslocamento.** O modelo e a foto diferem em cerca de (3,4; −0,9) m, porque a origem do modelo saiu da média das posições do Google. Foto = modelo + (3,4; −0,9).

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

**Entorno.** Modelo = foto − (3,4; −0,9). Conferência independente do deslocamento: a guia do canteiro cai em −57,2 pela foto e em −57,1 pela esfera 0; a guia da calçada, em −46,7 pela foto e em −46,95 pela esfera 1.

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
| Laboratório | 7,08 × 8,54 m | 60 m² | 41,46, com 0,73 m | 33, 34 e 37 |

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

1. **Ginásio:** as duas fotos não coincidem (o piso laranja sai em dois blocos), e a posição depende de leituras do círculo central.
2. **Objetos:** móveis e colunas usam profundidade de IA, com manchas e bordas moles ao andar.
3. **Camada de fundo:** a imagem atrás dos objetos é preenchimento, não dado observado.
4. **Vãos:** ainda não há classificação de aberto, fechado e nunca fotografado.
5. **Fora do pátio e do mezanino:** o resto da escola ainda não foi modelado à mão, e 48 esferas seguem com as poses anteriores.
6. **Blocos do Minecraft:** voxelização da maquete antiga, ainda ruidosa, e não do modelo novo; o `.schem` nunca foi colado no jogo.
7. **Áreas sem foto:** trechos sem nenhuma esfera.
8. **Cores:** a luz muda de foto para foto (o fechamento é laranja na esfera 10 e bege na 13), então cada cor é um valor único e aproximado.
9. **Inclinação nas poses:** o ajuste por pontos ainda não incorpora a inclinação; fazer isso pode mudar poses em poucos centímetros.
10. **Altura entre andares:** de 0,2 a 0,3 m sem explicação. A escada dá de 3,09 a 3,25 m e a câmera do mezanino vista pelo térreo, de 3,1 a 3,25 m; portas e parapeito vistos do térreo, de 3,35 a 3,6 m. O modelo mantém 3,20 m. A inclinação foi descartada como causa.
11. **Maquete:** é anterior ao ajuste à mão e está desatualizada.
12. **Desempenho:** testado só no navegador do usuário por este acesso, sem medir quadros por segundo.

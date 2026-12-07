# Ferramentas arquivadas do piloto Rogacionista

Estas ferramentas **não são mais usadas** e não devem ser importadas nem copiadas pelas ferramentas ativas (`tools/rogacionista/*.py`). Ficam aqui só para reprodutibilidade do histórico. Foram movidas em 07/12/2026, depois de conferido que nenhuma ferramenta ativa as importa ou chama.

Muitas usam convenções antigas:
- profundidade estimada por IA (DAP), abandonada;
- poses antigas de `poses_finais.json`;
- a cópia local da correção de inclinação, hoje centralizada em `geo.py`.

Para usar alguma de novo, migrá-la antes para `geo.py`.

| Arquivo | Motivo |
|---|---|
| `alinha.py`, `alinha_planos.py`, `ajuste_pontos.py`, `grafo.py`, `fotoalinha.py`, `casa2.py`, `mede.py`, `levanta.py` | Primeira fase (02/11): poses por profundidade DAP ou casamentos SIFT; substituídas por `casa_lg.py`, `ajuste_global.py` e pelo ajuste do pátio |
| `sift.py`, `sfm_g2.py` | Casamentos SIFT e SfM antigos; substituídos por SuperPoint + LightGlue (`pontos_lg.py`, `casa_lg.py`) |
| `comum.py` | Biblioteca da primeira fase (carrega esferas e profundidade DAP); só as ferramentas acima a usavam |
| `planos.py`, `tsdf.py`, `texmesh.py`, `render2.py` | Superfície pela profundidade DAP; abandonada pelo modelo peça por peça (`modelo_patio.py`) |
| `contorno_piso.py`, `mede_sala.py`, `mede_sala2.py`, `piso_retificado.py`, `planta_esfera.py`, `teto_retificado.py` | Medidas de sala e plantas da primeira fase; substituídas por `planta_altura.py`, `retifica_plano.py`, `rodape_plano.py` e `vista_ret.py` |
| `entreniveis.py` | Altura entre níveis pela fase 1; substituída por pedestais e escada (FF = 3,37) |
| `lajota.py` | Teste de escala pelas lajotas (poses antigas); o dado `data/rogacionista/lajota.json` fica |
| `nos_trelica.py` | Versão 2D; substituída por `nos_trelica_3d.py` |
| `aereas.py`, `aerea_grade.py` | Usam o raster aéreo **distorcido** (`aerea_uv_*.png`, pixels não quadrados em graus); substituídos por `aerea_certa.py` e `aerea_cad.py` |
| `orto.py` | Download antigo de ortofoto; substituído por `aerea_certa.py` |
| `fase5.py` | Blocos (.schem) a partir do modelo da fase 1 (poses antigas, DAP). **O destino continua valendo**, mas a conversão terá de ser refeita a partir do GLB de `modelo_patio.py` |
| `amostra_cor.py`, `folha.py`, `rotulos.py` | Utilitários de uma só vez |
| `exp_esf.py` | Exportação do modo Andar (foto e profundidade por esfera) com profundidade DAP, poses de `poses_finais.json` e piso a piso antigo de 3,20 m (movida na mesma data, achada na revisão da migração para `geo.py`). **O destino continua valendo**, mas a exportação terá de ser refeita com `geo.pose` |

## Cópias de versão do gerador

As cópias `modelo_patio_vNN.py` (v1 a v49) saíram da árvore e ficam no Git, na tag `rogacionista-antes-limpeza`. Para recuperar uma delas:

```bash
git show rogacionista-antes-limpeza:tools/rogacionista/modelo_patio_v49.py > /tmp/modelo_patio_v49.py
```

Daqui em diante, a referência de uma versão é um commit ou uma tag, não uma cópia do arquivo.

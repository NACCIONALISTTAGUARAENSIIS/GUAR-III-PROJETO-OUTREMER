# Conferência das poses do corredor oeste por peças comuns da parede oeste (22/12/2026).
# As leituras (data/rogacionista/corredor_comuns.csv) são ângulos na foto e não dependem da pose; dist_parede é a distância da câmera à face da parede medida por
# aquela esfera (tampo da mureta; na 31, pela face a u −19,46). Com as poses atuais, cada raio dá um v no plano da parede: a mesma peça tem de cair no mesmo v em todas.
# Uso: corredor_comuns.py [esfera=dv ...]   (dv: deslocamento de teste em v, em metros). Sai com erro se a diferença passar de LIM.
import sys,csv,collections,numpy as np,geo
LIM=.25;ESC=1.865/1.75;UPO=-19.65  # 22/12/2026: dist_parede foi medida com a câmera a 1,75 m; ela está a 1,865 (ajuste_passagem_oeste.py). A 31 usa a face da parede
DV={int(a.split('=')[0]):float(a.split('=')[1]) for a in sys.argv[1:]};P=collections.defaultdict(list)
for r in csv.DictReader(open('data/rogacionista/corredor_comuns.csv')):
    e=int(r['esfera']);u,v,h,z=geo.pose(e);az,el=geo.foto_para_nivel(np.array([float(r['az_foto'])]),np.array([float(r['el_foto'])]),*geo.inclinacao(e))
    d=geo.direcao(az,el,h).reshape(-1,3)[0];t=-(u-UPO if e==31 else float(r['dist_parede'])*ESC)/d[0];P[r['peca']].append((e,v+DV.get(e,0)+t*d[1],z+t*d[2]))
pior=0
for n,L in P.items():
    dif=max(x[1] for x in L)-min(x[1] for x in L);pior=max(pior,dif)
    print(f'{n:22s}',' '.join(f'{e}: v {v:6.2f} z {z:4.2f}' for e,v,z in L),f'| dif {dif:.2f}' if len(L)>1 else '')
print(f'pior diferença entre esferas {pior:.2f} m (limite {LIM})');sys.exit(int(pior>LIM))  # int: com o booleano do numpy o sys.exit saía sempre com 1

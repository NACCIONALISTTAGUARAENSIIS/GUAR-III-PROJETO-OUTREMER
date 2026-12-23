# Pose da esfera 25 (sala laranja) por ressecção em alvos do corredor e do recuo da escada, vistos pela porta e pelos vidros (22/12/2026).
# Os alvos (data/rogacionista/sala_laranja_pontos.csv) têm ângulos lidos na foto e posições medidas por OUTRAS esferas: pilares do recuo (17, 22 e 26), vigas do forro, pé do
# banco e bordas da porta e da janela (26 e 28). Nenhuma dimensão da sala entra. O plano do caixilho da porta e da janela fica livre, dentro da espessura da parede.
# Depois, com a pose, as distâncias da câmera aos rodapés (planta retificada do piso a 1,865 m) dão a sala na escala de cada altura de câmera.
# Uso: resseccao_sala_laranja.py [--sem-porta]
import sys,csv,numpy as np,geo
from scipy.optimize import least_squares
E=25;R=list(csv.DictReader(open('data/rogacionista/sala_laranja_pontos.csv')));A,B=geo.inclinacao(E)
if '--sem-porta' in sys.argv:R=[r for r in R if r['tipo']!='caixilho']
az,el=geo.foto_para_nivel(np.array([float(r['az_foto']) for r in R]),np.array([float(r['el_foto']) for r in R]),A,B)
HJ=83.05  # rumo pelas juntas e rodapés do piso (média das quatro direções na planta retificada; ±0,35)
SALA=dict(O=-3.226,L=3.566,N=-3.81,S=3.309)  # câmera a 1,865 m do piso
def f(p,cH=None):
    u,v,h,z,db,uf=p;r=[]  # db: nível do piso do corredor; uf: plano do caixilho
    g=lambda U,V,a:(np.degrees(np.arctan2(V-v,U-u))+geo.AX-h-a+180)%360-180
    for q,a,e in zip(R,az,el):
        t=q['tipo']
        if t=='caixilho':r.append(g(uf,float(q['v']),a)/.6);continue
        U=float(q['u'])
        if t=='pe_da_parede':
            d=geo.direcao(np.array([a]),np.array([e]),h).reshape(3);k=(U-u)/d[0];r.append(np.degrees(np.arctan2(z+k*d[2]-db,k*np.hypot(d[0],d[1])))/.3);continue
        V=float(q['v']);L=np.hypot(U-u,V-v);r.append(g(U,V,a)/np.hypot(.8 if t=='rumo_frouxo' else .12,np.degrees(.06/L)))  # posições dos alvos a ±6 cm
        if t=='ponto':r.append((np.degrees(np.arctan2(float(q['z'])-z,L))-e)/.4)
    r+=[(h-HJ)/.35,(db+.09)/.04,(uf+14.6)/.12]
    if cH:r.append((z-cH)/.005)
    return np.array(r)
for cH in (None,1.75,1.8,1.865,1.92):
    s=least_squares(lambda p:f(p,cH),[-11.3,20.6,83.,1.8,-.09,-14.6]);sd=np.sqrt(np.diag(np.linalg.pinv(s.jac.T@s.jac)));u,v,h,z=s.x[:4];k=z/1.865
    print(f"z {'livre' if cH is None else cH}: u {u:.2f}±{sd[0]:.2f} v {v:.2f}±{sd[1]:.2f} rumo {h:.2f}±{sd[2]:.2f} z {z:.3f}±{sd[3]:.3f} (acima do corredor {z-s.x[4]:.3f}) custo {s.cost:.2f} pior resíduo {abs(f(s.x)).max():.1f} σ")
    print('    sala: '+' '.join(f'{n} {(u if n in "OL" else v)+d*k:.2f}' for n,d in SALA.items())+f' | {(SALA["L"]-SALA["O"])*k:.2f} × {(SALA["S"]-SALA["N"])*k:.2f} m')

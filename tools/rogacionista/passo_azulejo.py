# Passo dos azulejos da parede oeste do corredor, e a altura de câmera que ele dá (22/12/2026).
# A foto é retificada no plano da parede, à distância que a própria esfera mede com a câmera a 1,75 m do piso (dist_parede de corredor_comuns.csv); o passo p sai do
# ajuste de um pente às juntas (soma dos perfis nas posições z0 + k·p, k inteiro). Tudo escala junto: altura real = 1,75 · passo real / p.
# Uso: passo_azulejo.py O esfera dist_parede v0 v1 z0 z1   (v e z do trecho de parede limpa, na pose atual)
import sys,json,cv2,numpy as np,geo
O,e=sys.argv[1],int(sys.argv[2]);d,v0,v1,z0,z1=map(float,sys.argv[3:8]);PX=500
K=json.load(open(f'{O}/rog/ordem_folha.json'));im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg',0);H,W=im.shape;u,v,h,zc=geo.pose(e);zc=1.75;A,B=geo.inclinacao(e)
V,Z=np.meshgrid(np.arange(v0,v1,1/PX),np.arange(z0,z1,1/PX));el=np.degrees(np.arctan2(Z-zc,np.hypot(d,V-v)));az=(np.degrees(np.arctan2(V-v,-d))+geo.AX-h+180)%360-180
q,r=geo.nivel_para_foto(az,el,A,B);x,y=geo.foto_px(q,r,W,H);F=cv2.remap(im,(x%W).astype('f4'),y.astype('f4'),cv2.INTER_CUBIC).astype('f4')
F=np.abs(F-cv2.GaussianBlur(F,(0,0),8))  # junta: linha fina, clara ou escura
def pente(P):
    P=P-cv2.GaussianBlur(P.reshape(1,-1),(0,0),25).ravel();n=len(P);R=[]
    for p in np.arange(.120,.215,.0002):
        f=np.arange(0,p,.002)
        m=[np.interp(np.arange(a,n/PX-1e-6,p),np.arange(n)/PX,P).mean() for a in f];R.append((max(m),p))
    R=np.array(R);k=R[:,0].argmax();fora=np.abs(R[:,1]-R[k,1])>.006;return R[k,1],R[k,0]/P.std(),R[fora,0].max()/P.std()
for nome,P in (('fiadas (z)',F.mean(1)),('colunas (v)',F.mean(0))):
    p,f1,f2=pente(P);print(f'esfera {e} {nome}: passo {p:.4f} m (força {f1:.1f}, 2º {f2:.1f}) -> câmera a {1.75*.150/p:.3f} a {1.75*.153/p:.3f} m se o azulejo for de 15 cm; {1.75*.157/p:.3f} a {1.75*.160/p:.3f} se for de 15,5 (com junta)')

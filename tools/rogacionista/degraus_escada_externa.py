# Degraus e mureta da escada externa oeste, por duas esferas que não dependem uma da outra (23/12/2026).
# 1) Esfera 22 (de frente, a 6,6 m): 16 arestas de bocel lidas pelo gradiente em 7 rumos (mediana), mais o contato do primeiro espelho com o piso. Incógnitas: primeiro espelho, espelho, pisada
#    e altura da câmera sobre o pé da escada, com o pé em v dado (a posição do pé vem da triangulação 17 × 22: 2,67; a escala inteira é proporcional a essa distância).
# 2) Esfera 17 (de lado, a 1,3 m): bordas da mureta leste lidas na elevação retificada do plano u −17,58, corrigidas pela escala que põe o pé dela em z = 0.
# A inclinação não depende da escala nem da altura da câmera; o topo depende. Uso: degraus_escada_externa.py O
import sys,json,cv2,numpy as np,geo
from scipy.optimize import least_squares
O=sys.argv[1];K=json.load(open(f'{O}/rog/ordem_folha.json'));im=cv2.imread(f'{O}/rog/eqr/{K[22]}.jpg');H,W=im.shape[:2]
s=60;A,E=np.meshgrid(np.arange(74,93,1/s),np.arange(8,-15,-1/s));x,y=geo.foto_px(*geo.nivel_para_foto(A,E,*geo.inclinacao(22)),W,H)
F=cv2.remap(im,(x%W).astype('f4'),y.astype('f4'),cv2.INTER_CUBIC).astype(float).sum(2)  # recorte em ângulos nivelados, 60 px/grau
APROX=[1135,1037,945,855,775,702,633,570,507,448,390,340,295,250,210,167];AZ=(84.3,85.2,86.,86.6,87.2,87.8,88.2);EL=[]  # linhas vistas a olho; o gradiente acha a aresta a até 14 px
for a in AZ:
    c0=int((a-74)*s);d=np.abs(np.gradient(np.convolve(F[:,c0-12:c0+12].mean(1),np.ones(3)/3,'same')));EL.append([8-(lambda w:w[np.argmax(d[w])])(np.arange(q-14,q+15))/s for q in APROX])
EL=np.median(np.array(EL),0);u,v,h,z=geo.pose(22);am=86.4;d=geo.direcao(np.array([am]),np.array([0.]),h).reshape(-1);cv_=-d[1]/np.hypot(d[0],d[1])
ELP=8-np.interp((am-74)*s,[150,600,970],[1237,1270,1290])/s;k=np.arange(1,len(EL)+1)
def res(p,vf):
    r1,r,g,zc=p;return np.r_[np.degrees(np.arctan2(r1+(k-1)*r-zc,(v-vf+(k-1)*g)/cv_))-EL,np.degrees(np.arctan2(-zc,(v-vf)/cv_))-ELP]
print(len(EL),'espelhos; elevações',np.round(EL,2).tolist(),'pé',round(ELP,2))
for vf in (2.4,2.5,2.6,2.67):
    q=least_squares(res,[.2,.17,.29,1.65],args=(vf,),loss='soft_l1',f_scale=.05).x;e=res(q,vf);n=len(EL)
    print(f'22: pé em v {vf}: primeiro {q[0]:.3f}, espelho {q[1]:.4f}, pisada {q[2]:.3f}, inclinação {q[1]/q[2]:.3f}; topo {q[0]+(n-1)*q[1]:.2f} em v {vf-(n-1)*q[2]:.2f}; câmera {q[3]:.2f}; resíduo {np.sqrt(np.mean(e**2)):.3f}° (pior {np.abs(e).max():.2f})')
# bordas na elevação do plano u −17,58 (v, z), antes da escala
T=np.array([(-1.78,2.926),(-1.,2.483),(-.85,2.4),(.2,1.84),(1.267,1.25),(2.5,.567)]);B=np.array([(-2.4,2.621),(-2.007,2.414),(-1.424,2.129),(-1.019,1.907),(.1,1.327),(.767,.96),(1.6,.517),(2.067,.283)]);PZ=-.05
u,v,h,z=geo.pose(17);f=z/(z-PZ)
for n,Q in (('topo',T),('base',B)):
    q=np.c_[v+(Q[:,0]-v)*f,z+(Q[:,1]-z)*f];m,b=np.polyfit(q[:,0],q[:,1],1);print(f'17: {n} da mureta: inclinação {-m:.3f}, z em v 2,65 {m*2.65+b:.2f}, em v −1,9 {m*-1.9+b:.2f}, resíduo {np.std(q[:,1]-m*q[:,0]-b)*100:.1f} cm; escala {f:.3f}')

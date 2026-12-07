# Degraus da escada principal vistos de frente (esfera 10): perfil vertical no eixo da escada, inclinação descontada; as arestas dos degraus aparecem como linhas escuras (sombra sob o bocel).
# Para cada aresta, com a distância horizontal até o espelho i, z_i = 1,75 + d_i·tan(el_i). Ajusta pé, piso (tread) e espelho (riser) aos ângulos lidos.
# Uso: degraus_escada.py O
import sys,json,math,numpy as np,cv2
from scipy.optimize import least_squares
O=sys.argv[1];K=json.load(open(f'{O}/rog/ordem_folha.json'));INC=json.load(open('data/rogacionista/inclinacao.json'));A=json.load(open('data/rogacionista/ajuste_patio.json'));AX=83.1
e=10;su,sv,sh=A['esferas'][str(e)];Ai,Bi=INC[str(e)]['A'],INC[str(e)]['B'];zc=1.75;EB=A['pontos']['EB']
im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg',0).astype('f4');H,W=im.shape
th=math.degrees(math.atan2(EB[1]-sv,EB[0]-su));az0=(th+AX-sh+180)%360-180
els=np.arange(-27,12,.01);cols=[]
for da in np.arange(-2.,2.01,.25):
    a=az0+da;r=math.radians(a);el2=els+Bi*math.cos(r)-Ai*math.sin(r);az2=a+np.tan(np.radians(els))*(Ai*math.cos(r)+Bi*math.sin(r))
    cols.append(cv2.remap(im,((az2+180)/360*W).astype('f4')[None],((90-el2)/180*H).astype('f4')[None],cv2.INTER_LINEAR)[0])
p=np.median(np.array(cols),axis=0);p=cv2.GaussianBlur(p[None],(0,0),2)[0];hp=p-cv2.GaussianBlur(p[None],(0,0),25)[0]
mins=[i for i in range(10,len(hp)-10) if hp[i]==hp[max(0,i-12):i+13].min() and hp[i]<-3]
E_=[round(float(els[i]),2) for i in mins];print('az do eixo',round(az0,2),'arestas escuras (el):',E_)
dfoot=math.hypot(EB[0]-su,EB[1]-sv);print('distância ao pé',round(dfoot,2))
np.save(f'{O}/cmp/esc_els.npy',np.array(E_))

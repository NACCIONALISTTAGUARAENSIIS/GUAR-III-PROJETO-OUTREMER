# Inclinação da rampa sobre o portão pelas faixas antiderrapantes (passo de 0,45 m, esfera 49) vistas de frente pela esfera 48: perfil vertical no eixo da rampa, inclinação da foto descontada.
# Ajusta: distância horizontal da 1ª faixa d1, queda da câmera até ela h1 e declividade s, com z_k = z_1 − s·0,45·k e d_k = d1 + 0,45·k; tan|el_k| = (h1 + s·0,45·k)/d_k.
import sys,json,math,numpy as np,cv2
from scipy.optimize import least_squares
O=sys.argv[1];K=json.load(open(f'{O}/rog/ordem_folha.json'));INC=json.load(open('data/rogacionista/inclinacao.json'));A=json.load(open('data/rogacionista/ajuste_patio.json'));AX=83.1
e=48;su,sv,sh=A['esferas'][str(e)];Ai,Bi=INC[str(e)]['A'],INC[str(e)]['B'];im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg',0).astype('f4');H,W=im.shape
az0=(180+AX-sh+180)%360-180;els=np.arange(-55,-15,.01);cols=[]
for da in np.arange(-3,3.01,.5):
    a=az0+da;r=math.radians(a);el2=els+Bi*math.cos(r)-Ai*math.sin(r);az2=a+np.tan(np.radians(els))*(Ai*math.cos(r)+Bi*math.sin(r))
    cols.append(cv2.remap(im,((az2+180)/360*W).astype('f4')[None],((90-el2)/180*H).astype('f4')[None],cv2.INTER_LINEAR)[0])
p=np.median(np.array(cols),axis=0);p=cv2.GaussianBlur(p[None],(0,0),1.5)[0];hp=p-cv2.GaussianBlur(p[None],(0,0),15)[0]
mins=[i for i in range(5,len(hp)-5) if hp[i]==hp[max(0,i-15):i+16].min() and hp[i]<-6]
E=sorted(els[i] for i in mins);M=[]
for x in E:
    if M and x-M[-1][-1]<.7:M[-1].append(x)
    else:M.append([x])
E=np.array([np.mean(g) for g in M if np.mean(g)<-48.6 or True]);E=E[E>-50.]  # abaixo de -50 é o piso do mezanino, não a rampa
print('faixas (el, mais perto primeiro):',np.round(E,2));k=np.arange(len(E));E=-E
def f(x):
    d1,h1,s_=x;return np.degrees(np.arctan((h1+s_*.45*k)/(d1+.45*k)))-E
s=least_squares(f,[1.5,1.8,.08]);d1,h1,s_=s.x
print('d1 %.2f m, queda até a 1ª faixa %.2f m, declividade %.1f%%, rms %.2f°'%(d1,h1,100*s_,np.sqrt(np.mean(s.fun**2))))
print('com a câmera a 5,12 m: 1ª faixa a z = %.2f, a u ≈ %.2f'%(5.12-h1,su-d1))

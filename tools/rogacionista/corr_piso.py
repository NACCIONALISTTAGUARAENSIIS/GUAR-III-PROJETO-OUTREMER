# Deslocamento entre as plantas do piso (plano z) de duas esferas, por correlação normalizada com busca larga e segundo pico (22/12/2026).
# Diferença para campo_piso.py: aquele descarta o que passa de 1/4 da janela (0,32 m com 64 px a 50 px/m) e, com erro de pose maior que isso,
# só devolve coincidências perto de zero. Aqui a busca vai a ±M e a janela só vale se o pico passar do segundo por FOLGA.
# Uso: corr_piso.py O eA eB "u,v;u,v;..." [z=0] [meia_janela=0.75] [M=1.9]   → quanto mover a esfera B para casar com a A
import sys,json,cv2,numpy as np,geo
O,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);J=[tuple(map(float,s.split(','))) for s in sys.argv[4].split(';')]
z=float(sys.argv[5]) if len(sys.argv)>5 else 0.;w=float(sys.argv[6]) if len(sys.argv)>6 else .75;M=float(sys.argv[7]) if len(sys.argv)>7 else 1.9;PX=60;FOLGA=.1
K=json.load(open(f'{O}/rog/ordem_folha.json'))
def orto(e,u0,u1,v0,v1):
    U,V=np.meshgrid(np.arange(u0,u1,1/PX),np.arange(v0,v1,1/PX));im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');H,W=im.shape[:2];u,v,h,zc=geo.pose(e);A,B=geo.inclinacao(e)
    el=np.degrees(np.arctan2(z-zc,np.hypot(U-u,V-v)));az=(np.degrees(np.arctan2(V-v,U-u))+geo.AX-h+180)%360-180
    q,r=geo.nivel_para_foto(az,el,A,B);x,y=geo.foto_px(q,r,W,H);g=cv2.cvtColor(cv2.remap(im,(x%W).astype('f4'),y.astype('f4'),1),cv2.COLOR_BGR2GRAY).astype('f4')
    return g-cv2.GaussianBlur(g,(0,0),12)
R=[]
for uc,vc in J:
    T=orto(a,uc-w,uc+w,vc-w,vc+w);I=orto(b,uc-w-M,uc+w+M,vc-w-M,vc+w+M);C=cv2.matchTemplate(I,T,cv2.TM_CCOEFF_NORMED);_,m,_,p=cv2.minMaxLoc(C);D=C.copy();cv2.circle(D,p,15,-1,-1);m2=D.max();bom=m-m2>FOLGA
    du,dv=M-p[0]/PX,M-p[1]/PX;print(f'({uc:g}; {vc:g}): mover {b} por ({du:+.2f}; {dv:+.2f}) corr {m:.2f}, 2º pico {m2:.2f}'+('' if bom else '  ambígua'))
    if bom:R.append((du,dv))
if R:R=np.array(R);print(f'{len(R)} de {len(J)} janelas válidas; mediana ({np.median(R[:,0]):+.2f}; {np.median(R[:,1]):+.2f}), faixa em v {R[:,1].min():+.2f} a {R[:,1].max():+.2f}')

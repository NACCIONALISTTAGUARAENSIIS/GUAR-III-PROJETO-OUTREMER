# Aletas azuis e plano do parapeito do mezanino (23/12/2026). Retifica a face do parapeito em cada esfera do térreo, entre 0,45 e 0,70 m acima do
# piso de cima (ali só há parede branca atrás), acha as colunas azuis e guarda o RUMO de cada uma. Depois resolve junto: plano de cada lado, primeira
# aleta e passo de cada lado (passo constante, desvio livre de cada aleta mostrado no fim) e as poses, presas ao valor de geo.pose com SP metros e SH graus.
# Uso: aletas_parapeito.py O [--solta]
import sys,json,numpy as np,cv2,geo
from scipy.optimize import least_squares
O=sys.argv[1];K=json.load(open(f'{O}/rog/ordem_folha.json'));SA=.12;SP,SH=((.04,.15) if '--solta' in sys.argv else (.01,.03))  # as poses do modelo valem; soltas (--solta), a 13 gira 0,24° e as aletas saem do lugar em que ela as vê
LADOS={'W':('u',-4.12,-25.7,-4.0,1.5,(13,16,15,10,12)),'E':('u',12.52,-29.6,-4.0,1.5,(13,15,16,10,12,9)),'S':('v',-4.08,-4.25,12.65,1.5,(12,13,10))}
OB=[]
for nm,(ex,c,a0,a1,_,es) in LADOS.items():
    for e in es:
        u,v,h,z=geo.pose(e);A,B=geo.inclinacao(e);im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');H,W=im.shape[:2];q=np.arange(a0,a1,.01);zz=geo.FF+np.arange(.45,.70,.02);Q,Z=np.meshgrid(q,zz)
        U,V=(np.full_like(Q,c),Q) if ex=='u' else (Q,np.full_like(Q,c));an,en=geo.az_el_de(U,V,Z,u,v,h,z);az,el=geo.nivel_para_foto(an,en,A,B);X=(az+180)/360*W;Y=(90-el)/180*H
        I=cv2.remap(im,X.astype('f4'),Y.astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP);hsv=cv2.cvtColor(I,cv2.COLOR_BGR2HSV).astype(int)
        b=((hsv[...,0]>95)&(hsv[...,0]<125)&(hsv[...,1]>100)).mean(0)>.6;k=np.flatnonzero(np.diff(np.r_[0,b.astype(int),0]));d=abs(c-(u if ex=='u' else v))
        for i,j in zip(k[::2],k[1::2]):
            j=min(j,len(q)-1);inc=abs((q[i]+q[j])/2-(v if ex=='u' else u))/d
            if .03<=(j-i)*.01<=.14+.3*inc and inc<2.6:OB.append((nm,e,(q[i]+q[j])/2,float(an[6,(i+j)//2])))
print('leituras:',{(n,e):sum(1 for o in OB if o[:2]==(n,e)) for n,L in LADOS.items() for e in L[5] if any(o[:2]==(n,e) for o in OB)})
ES=sorted({o[1] for o in OB});LN=list(LADOS)
def fase(nm,p):
    x=np.array([o[2] for o in OB if o[0]==nm and o[1]==13]);return max(np.arange(0,p,.02),key=lambda f:np.sum(np.cos(2*np.pi*(x-f)/p)))
x0=[]
for nm in LN:x0+=[LADOS[nm][1],fase(nm,1.5),1.5]
for e in ES:x0+=list(geo.pose(e)[:3])
x0=np.array(x0);n0=np.array([round((o[2]-x0[3*LN.index(o[0])+1])/1.5) for o in OB])
def modelo(x,n):
    r=[]
    for o,k in zip(OB,n):
        c,f,p=x[3*LN.index(o[0]):3*LN.index(o[0])+3];i=len(LN)*3+3*ES.index(o[1]);u,v,h=x[i:i+3];s=f+k*p;P=(c,s) if LADOS[o[0]][0]=='u' else (s,c);az=(np.degrees(np.arctan2(P[1]-v,P[0]-u))+geo.AX-h+180)%360-180;r.append((az-o[3]+180)%360-180)
    return np.array(r)
def res(x,n):
    m=len(LN)*3;d=(x[m:]-x0[m:]).reshape(-1,3)/np.array([SP,SP,SH]);return np.r_[modelo(x,n)/SA,d.ravel(),(x[2:m:3]-1.5)/.05]
n=n0
for _ in range(6):
    s=least_squares(res,x0,args=(n,),loss='soft_l1',x_scale=np.maximum(np.abs(x0)*.01,.01));x=s.x
    R3=np.abs(np.stack([modelo(x,n+q) for q in (-1,0,1)]));m=n+np.argmin(R3,0)-1  # reatribui o número da aleta
    if (m==n).all():break
    n=m
r=modelo(x,n);J=np.linalg.pinv(s.jac.T@s.jac);sd=np.sqrt(np.diag(J))
for i,nm in enumerate(LN):
    c,f,p=x[3*i:3*i+3];print(f'{nm}: plano da ponta da aleta {LADOS[nm][0]} = {c:.3f} ± {sd[3*i]:.3f} (usado na leitura {LADOS[nm][1]}); aletas em {f:.3f} + {p:.4f}·k  (± {sd[3*i+1]:.3f}; {sd[3*i+2]:.4f})')
    for e in ES:
        q=[(int(k),round(float(t),2)) for o,k,t in zip(OB,n,r) if o[:2]==(nm,e)]
        if q:print(f'     {e}: rms {np.sqrt(np.mean([t*t for _,t in q])):.2f}°  '+' '.join(f'{k}:{t:+.2f}' for k,t in q))
for i,e in enumerate(ES):
    j=len(LN)*3+3*i;print(e,'pose Δ',np.round(x[j:j+3]-x0[j:j+3],3))

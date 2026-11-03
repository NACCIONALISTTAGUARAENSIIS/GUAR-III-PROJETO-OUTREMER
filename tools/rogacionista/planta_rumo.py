# Planta do chão com rumo achado pelas linhas longas, para esferas ainda sem pose. Uso: planta_rumo.py O esfera rumo0 raio saida [H=1.75]. Imprime rumo e linhas de piso/parede agrupadas.
import sys,json,math,numpy as np,cv2
O,e,h0,R_,sai=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),sys.argv[5];H0=float(sys.argv[6]) if len(sys.argv)>6 else 1.75;AX=83.1;S=40
K=json.load(open(f'{O}/rog/ordem_folha.json'));INC=json.load(open('data/rogacionista/inclinacao.json'));a,b=INC[str(e)]['A'],INC[str(e)]['B'];im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');HH,W=im.shape[:2];N=int(2*R_*S);I,J=np.meshgrid((np.arange(N)+.5)/S-R_,(np.arange(N)+.5)/S-R_);D=np.hypot(I,J)
def planta(h):
    th=np.arctan2(J,I);az=(np.degrees(th)+AX-h+180)%360-180;el=-np.degrees(np.arctan2(H0,D));r=np.radians(az);az2=az+np.tan(np.radians(np.clip(el,-80,80)))*(a*np.cos(r)+b*np.sin(r));el2=el+b*np.cos(r)-a*np.sin(r);return cv2.remap(im,((az2+180)/360*W).astype('f4'),((90-el2)/180*HH).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def linhas(p):
    g=cv2.cvtColor(p,cv2.COLOR_BGR2GRAY);ed=cv2.Canny(cv2.GaussianBlur(g,(0,0),1.2),30,90);ed[D>R_-.3]=0;ed[D<.7]=0;return cv2.HoughLinesP(ed,1,np.pi/720,60,minLineLength=60,maxLineGap=12)
best=None
for dh in np.arange(-14,14.01,.25):
    L=linhas(planta(h0+dh))
    if L is None:continue
    L=L.reshape(-1,4);dx=L[:,2]-L[:,0];dy=L[:,3]-L[:,1];n=np.hypot(dx,dy);an=np.degrees(np.arctan2(dy,dx))%90;s=n[np.minimum(an,90-an)<.5].sum()
    if best is None or s>best[0]:best=(s,h0+dh)
h=best[1];p=planta(h);L=linhas(p).reshape(-1,4);Rr={'u':{},'v':{}}
for x0,y0,x1,y1 in L:
    n=math.hypot(x1-x0,y1-y0);an=math.degrees(math.atan2(y1-y0,x1-x0))%180
    if min(an,180-an)<1.:k='v';c=(y0+y1)/2/S-R_
    elif abs(an-90)<1.:k='u';c=(x0+x1)/2/S-R_
    else:continue
    q=round(round(c/.1)*.1,1);Rr[k][q]=Rr[k].get(q,0)+n/S
print(e,'rumo',h,{k:{q:round(v,1) for q,v in sorted(Rr[k].items()) if v>1.6} for k in Rr})
for t in range(-int(R_),int(R_)+1):
    x=int((t+R_)*S);cv2.line(p,(x,0),(x,N if t%5==0 else 8),(0,255,255),1);cv2.line(p,(0,x),(N if t%5==0 else 8,x),(255,255,0),1)
    if t%5==0:cv2.putText(p,str(t),(x+2,12),0,.42,(0,255,255),1);cv2.putText(p,str(t),(2,x-2),0,.42,(255,255,0),1)
cv2.circle(p,(N//2,N//2),5,(0,0,255),2);cv2.imwrite(sai,cv2.resize(p,(1000,1000) if R_>14 else (700,700),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,85])

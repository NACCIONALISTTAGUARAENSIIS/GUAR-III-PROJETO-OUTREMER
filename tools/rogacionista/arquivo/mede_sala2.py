# Mede uma sala por foto, sem IA: planta do chão a altura de câmera H, linhas do rodapé por Hough, teto pela razão de ângulos. Saída em metros relativos à câmera, em eixos do prédio.
# Uso: mede_sala2.py O esfera rumo0 saida [H=1.75]
import sys,json,math,numpy as np,cv2
O,e,h0,sai=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),sys.argv[4];H0=float(sys.argv[5]) if len(sys.argv)>5 else 1.75;AX=83.1;S=80;R_=9.
K=json.load(open(f'{O}/rog/ordem_folha.json'));INC=json.load(open('data/rogacionista/inclinacao.json'));a,b=INC[str(e)]['A'],INC[str(e)]['B'];im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');HH,W=im.shape[:2];N=int(2*R_*S);I,J=np.meshgrid((np.arange(N)+.5)/S-R_,(np.arange(N)+.5)/S-R_);D=np.hypot(I,J)
def planta(h):
    th=np.arctan2(J,I);az=(np.degrees(th)+AX-h+180)%360-180;el=-np.degrees(np.arctan2(H0,D));r=np.radians(az);az2=az+np.tan(np.radians(np.clip(el,-80,80)))*(a*np.cos(r)+b*np.sin(r));el2=el+b*np.cos(r)-a*np.sin(r);return cv2.remap(im,((az2+180)/360*W).astype('f4'),((90-el2)/180*HH).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def linhas(p):
    g=cv2.cvtColor(p,cv2.COLOR_BGR2GRAY);ed=cv2.Canny(cv2.GaussianBlur(g,(0,0),1.5),30,90);ed[D>8.8]=0;ed[D<.8]=0;return cv2.HoughLinesP(ed,1,np.pi/1440,120,minLineLength=120,maxLineGap=25)
# rumo: maximiza o comprimento de linhas alinhadas aos eixos
best=None
for dh in np.arange(-12,12.01,.25):
    L=linhas(planta(h0+dh))
    if L is None:continue
    L=L.reshape(-1,4);dx=L[:,2]-L[:,0];dy=L[:,3]-L[:,1];n=np.hypot(dx,dy);an=np.degrees(np.arctan2(dy,dx))%90;al=np.minimum(an,90-an)<.5;s=n[al].sum()
    if best is None or s>best[0]:best=(s,h0+dh)
h=best[1];p=planta(h);L=linhas(p).reshape(-1,4);print('rumo',h);R={'u':{},'v':{}}
for x0,y0,x1,y1 in L:
    n=math.hypot(x1-x0,y1-y0);an=math.degrees(math.atan2(y1-y0,x1-x0))%180
    if min(an,180-an)<1.:k='v';c=(y0+y1)/2/S-R_;
    elif abs(an-90)<1.:k='u';c=(x0+x1)/2/S-R_
    else:continue
    q=round(c/.1)*.1;R[k][round(q,1)]=R[k].get(round(q,1),0)+n/S
for k in R:print(k,'(m: comprimento de linha)',{q:round(v,1) for q,v in sorted(R[k].items()) if v>1.2})
for t in range(-9,10):
    x=int((t+R_)*S);cv2.line(p,(x,0),(x,N),(0,255,255),1);cv2.line(p,(0,x),(N,x),(255,255,0),1);cv2.putText(p,str(t),(x+2,12),0,.4,(0,255,255),1);cv2.putText(p,str(t),(2,x-2),0,.4,(255,255,0),1)
cv2.imwrite(sai,cv2.resize(p,(1000,1000),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,88])

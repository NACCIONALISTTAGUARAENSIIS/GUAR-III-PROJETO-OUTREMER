# Teste de escala: o rejunte das lajotas dá o rumo exato da foto e o passo da lajota. Se a altura de câmera estiver errada, o passo sai diferente entre fotos.
import sys,json,math,numpy as np,cv2
O=sys.argv[1];K=json.load(open(f'{O}/rog/ordem_folha.json'));INC=json.load(open('data/rogacionista/inclinacao.json'));AX=83.1;PF=json.load(open(f'{O}/rog/poses_finais.json'));R_=3.;S=100;N=int(2*R_*S);I,J=np.meshgrid((np.arange(N)+.5)/S-R_,(np.arange(N)+.5)/S-R_);D=np.hypot(I,J);mk=(D>.5)&(D<R_);RES={}
def mapa(g,e,h,H0):
    a,b=INC[str(e)]['A'],INC[str(e)]['B'];th=np.arctan2(J,I);az=(np.degrees(th)+AX-h+180)%360-180;el=-np.degrees(np.arctan2(H0,D));r=np.radians(az);az2=az+np.tan(np.radians(np.clip(el,-80,80)))*(a*np.cos(r)+b*np.sin(r));el2=el+b*np.cos(r)-a*np.sin(r);HH,W=g.shape;return cv2.remap(g,((az2+180)/360*W).astype('f4'),((90-el2)/180*HH).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def nota(m):
    d=cv2.GaussianBlur(m,(0,0),12)-m;d=np.clip(d,0,40)*mk;pu=d.sum(0);pv=d.sum(1);return pu,pv
for e in [int(x) for x in sys.argv[2].split(',')]:
    g=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg',0).astype('f4');h0=PF[K[e]]['h'];best=None
    for dh in np.arange(-6,6.01,.1):
        pu,pv=nota(mapa(g,e,h0+dh,1.75));s=((pu-pu.mean())**2).sum()+((pv-pv.mean())**2).sum()
        if best is None or s>best[0]:best=(s,h0+dh)
    h=best[1];pu,pv=nota(mapa(g,e,h,1.75));p=[]
    for q in (pu,pv):
        q=q-q.mean();f=np.abs(np.fft.rfft(q*np.hanning(len(q)),8192));fr=np.fft.rfftfreq(8192,1/S);m=(fr>1.5)&(fr<4.);p.append(1/fr[m][np.argmax(f[m])]);
    RES[e]=dict(h=round(float(h),1),passo_u=round(float(p[0]),3),passo_v=round(float(p[1]),3));print(e,RES[e],'h google/plano',round(h0,1),flush=True)
json.dump(RES,open('data/rogacionista/lajota.json','w'),indent=0)

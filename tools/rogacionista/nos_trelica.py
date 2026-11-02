# acha nós da treliça: manchas escuras com várias barras, no mapa do teto a Z=10, sem IA; compara a mesma grade em 2 fotos
import sys,json,numpy as np,cv2
O=sys.argv[1];A=json.load(open('data/rogacionista/ajuste_patio.json'));K=json.load(open(f'{O}/rog/ordem_folha.json'));AX=83.1;PX=48;Z=10.;u0,u1,v0,v1=-3,12,-28,-5
def mapa(e):
    su,sv,sh=A['esferas'][str(e)];im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');H,W=im.shape[:2];U,V=np.meshgrid(np.arange(u0,u1,1/PX),np.arange(v0,v1,1/PX));d0=U-su;d1=V-sv;az=(np.degrees(np.arctan2(d1,d0))+AX-sh+180)%360-180;la=np.arctan2(Z-1.75,np.hypot(d0,d1));m=cv2.remap(im,((az+180)/360*W).astype('f4'),((np.pi/2-la)/np.pi*H).astype('f4'),cv2.INTER_LINEAR);return m
def perfil(m):
    g=cv2.cvtColor(m,cv2.COLOR_BGR2GRAY).astype('f4');d=cv2.GaussianBlur(g,(0,0),15)-g;d=np.clip(d,0,None)
    return d.mean(0),d.mean(1)  # barras longitudinais → pico em u; transversais → pico em v
from scipy.signal import find_peaks
R={}
for e in (13,12,10,15,16):
    m=mapa(e);pu,pv=perfil(m);iu,_=find_peaks(pu,distance=30,prominence=pu.std()*.5);iv,_=find_peaks(pv,distance=30,prominence=pv.std()*.5);R[e]=dict(u=[round(u0+i/PX,2) for i in iu],v=[round(v0+i/PX,2) for i in iv]);print(e,A['esferas'][str(e)][:2],'\n  u',R[e]['u'],'\n  v',R[e]['v'])
    cv2.imwrite(f'{O}/cmp/map{e}.jpg',m,[cv2.IMWRITE_JPEG_QUALITY,85])

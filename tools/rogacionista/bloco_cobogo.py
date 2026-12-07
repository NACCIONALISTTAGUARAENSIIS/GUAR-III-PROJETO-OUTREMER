# Bloco médio do cobogó: dobra as elevações retificadas no período medido (0,21 × 0,20 m) e grava a peça como textura RGBA em data/rogacionista/cobogo_bloco.png.
# Uso: bloco_cobogo.py O saida.png. A transparência vem do brilho: os furos são a parte clara, com o céu atrás.
import sys,json,numpy as np,cv2
O,sai=sys.argv[1:3];K=json.load(open(f'{O}/rog/ordem_folha.json'));INC=json.load(open('data/rogacionista/inclinacao.json'));PE=json.load(open('data/rogacionista/poses_entrada.json'));AX=83.1;PA,PB=.21,.20;S=320
def ret(e,eixo,c,a0,a1,z0,z1):
    su,sv,sh,zc=PE[str(e)];Ai,Bi=INC[str(e)]['A'],INC[str(e)]['B'];im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');H,W=im.shape[:2];Nx,Ny=int((a1-a0)*S),int((z1-z0)*S);X,Z=np.meshgrid(a0+(np.arange(Nx)+.5)/S,z1-(np.arange(Ny)+.5)/S);U,V=(np.full_like(X,c),X) if eixo=='u' else (X,np.full_like(X,c));d0=U-su;d1=V-sv;az=(np.degrees(np.arctan2(d1,d0))+AX-sh+180)%360-180;el=np.degrees(np.arctan2(Z-zc,np.hypot(d0,d1)));r=np.radians(az);az2=az+np.tan(np.radians(np.clip(el,-80,80)))*(Ai*np.cos(r)+Bi*np.sin(r));el2=el+Bi*np.cos(r)-Ai*np.sin(r);return cv2.remap(im,((az2+180)/360*W).astype('f4'),((90-el2)/180*H).astype('f4'),cv2.INTER_CUBIC)
o=cv2.cvtColor(ret(29,'u',25.45,33.5,38.5,5.85,7.45),cv2.COLOR_BGR2GRAY).astype('f4');o-=cv2.GaussianBlur(o,(0,0),40);h,w=o.shape;nx,ny=int(PA*S),int(PB*S)
# período fino: maximiza o contraste do bloco médio
best=None
for pa in np.arange(.2,.22,.0005):
    for pb in np.arange(.19,.21,.0005):
        xs=(np.arange(w)/S%pa/pa*48).astype(int);ys=(np.arange(h)/S%pb/pb*48).astype(int);T=np.zeros((48,48));C=np.zeros((48,48));Xi,Yi=np.meshgrid(xs,ys);np.add.at(T,(Yi.ravel(),Xi.ravel()),o.ravel());np.add.at(C,(Yi.ravel(),Xi.ravel()),1);T/=np.maximum(C,1);v=T.std()
        if best is None or v>best[0]:best=(v,pa,pb,T.copy())
print('período',round(best[1],4),round(best[2],4),'contraste',round(float(best[0]),1));T=cv2.resize(best[3].astype('f4'),(128,128),interpolation=cv2.INTER_CUBIC);T=(T-T.min())/(T.max()-T.min());th=np.percentile(T,62);al=np.clip((T-th)/.06,0,1);print('fração de furo',round(float((al>.5).mean()),3))
I=np.dstack([np.full_like(T,255)]*3+[255*(1-al)]).astype('u1');cv2.imwrite(sai,I);pass

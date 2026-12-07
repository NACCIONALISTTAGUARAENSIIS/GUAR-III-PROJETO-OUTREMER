# Planta do telhado do ginásio: retifica cada esfera no plano de duas águas (cumeeira em VR, altura ZR, caimento CAI) e imprime a concordância das duas fotos.
# Uso: forro_ginasio.py O saida [VR ZR CAI]
import sys,json,numpy as np,cv2
O,sai=sys.argv[1:3];VR,ZR,CAI=(float(x) for x in sys.argv[3:6]) if len(sys.argv)>5 else (33.25,10.5,.1245);S=25;u0,u1,v0,v1=-6,26,18,49
K=json.load(open(f'{O}/rog/ordem_folha.json'));INC=json.load(open('data/rogacionista/inclinacao.json'));PE=json.load(open('data/rogacionista/poses_entrada.json'));AX=83.1
def pl(e,VR,ZR,CAI):
    su,sv,sh,zc=PE[str(e)];Ai,Bi=INC[str(e)]['A'],INC[str(e)]['B'];im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');H,W=im.shape[:2];Nx,Ny=int((u1-u0)*S),int((v1-v0)*S);U,V=np.meshgrid(u0+(np.arange(Nx)+.5)/S,v0+(np.arange(Ny)+.5)/S);Z=ZR-CAI*np.abs(V-VR);d0=U-su;d1=V-sv;az=(np.degrees(np.arctan2(d1,d0))+AX-sh+180)%360-180;el=np.degrees(np.arctan2(Z-zc,np.hypot(d0,d1)));r=np.radians(az);az2=az+np.tan(np.radians(np.clip(el,-80,80)))*(Ai*np.cos(r)+Bi*np.sin(r));el2=el+Bi*np.cos(r)-Ai*np.sin(r)
    return cv2.remap(im,((az2+180)/360*W).astype('f4'),((90-el2)/180*H).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def gr(o):
    g=cv2.GaussianBlur(cv2.cvtColor(o,cv2.COLOR_BGR2GRAY).astype('f4'),(0,0),1.5);return np.hypot(cv2.Sobel(g,cv2.CV_32F,1,0),cv2.Sobel(g,cv2.CV_32F,0,1))
for zr in (10.1,10.3,10.5,10.7,10.9,11.1):
    a,b=gr(pl(29,VR,zr,CAI)),gr(pl(30,VR,zr,CAI));print('ZR',zr,'corr',round(float(np.corrcoef(a.ravel(),b.ravel())[0,1]),3))
A,B=pl(30,VR,ZR,CAI),pl(29,VR,ZR,CAI);o=[]
for I,n in ((A,'e30'),(B,'e29')):
    I=I.copy()
    for t in range(u0,u1+1):
        x=int((t-u0)*S);cv2.line(I,(x,0),(x,I.shape[0]),(255,255,255) if t%5==0 else (130,130,130),1);cv2.putText(I,str(t),(x+1,10),0,.33,(0,255,255),1)
    for t in range(v0,v1+1):
        y=int((t-v0)*S);cv2.line(I,(0,y),(I.shape[1],y),(255,255,255) if t%5==0 else (130,130,130),1);cv2.putText(I,str(t),(1,y-1),0,.33,(255,255,0),1)
    cv2.putText(I,n,(50,I.shape[0]-6),0,.6,(0,255,0),2);o.append(I)
cv2.imwrite(sai,np.vstack(o),[cv2.IMWRITE_JPEG_QUALITY,85])

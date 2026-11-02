# Planta do chão em metros de uma esfera, em eixos do prédio e relativa à própria esfera, já sem a inclinação da foto.
# Uso: planta_esfera.py O esfera rumo meia_largura saida [altura_camera=1.75 z_piso=0]. A lajota tem o mesmo tamanho em todas as fotos: é o teste de escala.
import sys,json,math,numpy as np,cv2
O,e,h,R_,sai=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),sys.argv[5];H0=float(sys.argv[6]) if len(sys.argv)>6 else 1.75;S=int(sys.argv[7]) if len(sys.argv)>7 else 40
K=json.load(open(f'{O}/rog/ordem_folha.json'));INC=json.load(open('data/rogacionista/inclinacao.json'));AX=83.1;a,b=INC[str(e)]['A'],INC[str(e)]['B']
im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');HH,W=im.shape[:2];N=int(2*R_*S)
I,J=np.meshgrid((np.arange(N)+.5)/S-R_,(np.arange(N)+.5)/S-R_);D=np.hypot(I,J);th=np.arctan2(J,I);az=(np.degrees(th)+AX-h+180)%360-180;el=-np.degrees(np.arctan2(H0,D));r=np.radians(az);az2=az+np.tan(np.radians(np.clip(el,-80,80)))*(a*np.cos(r)+b*np.sin(r));el2=el+b*np.cos(r)-a*np.sin(r)
o=cv2.remap(im,((az2+180)/360*W).astype('f4'),((90-el2)/180*HH).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
o[D>R_]=(o[D>R_]*.35).astype('u1')
for t in range(-int(R_),int(R_)+1):
    p=int((t+R_)*S);c=(0,255,255) if t%5==0 else (0,200,200)
    cv2.line(o,(p,0),(p,N),c,1 if t%5==0 else 1,cv2.LINE_4) if t%5==0 else cv2.line(o,(p,0),(p,8),c,1)
    if t%5==0:
        cv2.line(o,(0,p),(N,p),(255,255,0),1);cv2.putText(o,str(t),(p+2,12),0,.42,(0,255,255),1);cv2.putText(o,str(t),(2,p-2),0,.42,(255,255,0),1)
    else:cv2.line(o,(0,p),(8,p),(255,255,0),1)
cv2.circle(o,(N//2,N//2),5,(0,0,255),2);cv2.putText(o,f'e{e} h{h:.1f}',(N//2+8,N//2-6),0,.5,(0,0,255),1);cv2.imwrite(sai,o,[cv2.IMWRITE_JPEG_QUALITY,88])

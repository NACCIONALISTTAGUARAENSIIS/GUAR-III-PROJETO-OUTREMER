# Elevação retificada de um plano vertical, em metros, descontada a inclinação: lê bancos e portas ao longo da parede.
# Uso: elevacao.py O esfera eixo(u|v) c a0 a1 z0 z1 saida [px_m]. eixo=u: plano u=c, a ao longo de v; eixo=v: plano v=c, a ao longo de u.
import sys,json,math,numpy as np,cv2
import geo  # geometria canônica (inclinação exata, rumo do eixo, poses)
O,e,eixo,c,a0,a1,z0,z1,sai=sys.argv[1],int(sys.argv[2]),sys.argv[3],*map(float,sys.argv[4:9]),sys.argv[9];S=int(sys.argv[10]) if len(sys.argv)>10 else 60
K=json.load(open(f'{O}/rog/ordem_folha.json'));AX=geo.AX
su,sv,sh,zc=geo.pose(e)
Ai,Bi=geo.inclinacao(e)
im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');H,W=im.shape[:2];Nx,Ny=int((a1-a0)*S),int((z1-z0)*S);X,Z=np.meshgrid(a0+(np.arange(Nx)+.5)/S,z1-(np.arange(Ny)+.5)/S)
U,V=(np.full_like(X,c),X) if eixo=='u' else (X,np.full_like(X,c));d0=U-su;d1=V-sv;az=(np.degrees(np.arctan2(d1,d0))+AX-sh+180)%360-180;el=np.degrees(np.arctan2(Z-zc,np.hypot(d0,d1)));az2,el2=geo.nivel_para_foto(az,el,Ai,Bi)
o=cv2.remap(im,((az2+180)/360*W).astype('f4'),((90-el2)/180*H).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
for t in range(int(math.ceil(a0)),int(a1)+1):
    x=int((t-a0)*S);cv2.line(o,(x,0),(x,10),(0,255,255),1);cv2.putText(o,str(t),(x+2,22),0,.4,(0,255,255),1);cv2.line(o,(x,Ny-10),(x,Ny),(0,255,255),1)
for z in (0,.5,1,2,3):
    if z0<=z<=z1:y=int((z1-z)*S);cv2.line(o,(0,y),(12,y),(255,255,0),1);cv2.putText(o,str(z),(14,y+4),0,.4,(255,255,0),1)
cv2.putText(o,f'e{e} {eixo}={c}',(30,Ny-14),0,.5,(0,255,0),1);cv2.imwrite(sai,o,[cv2.IMWRITE_JPEG_QUALITY,88])

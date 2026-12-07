# Procura tela entre a câmera e uma parede lisa: na parede retificada, a tela aparece como losango de período P = malha × (distância da parede / distância da tela).
# Uso: tela_contra_parede.py O esfera eixo c a0 a1 z0 z1 [janela]. Para cada janela ao longo de a, imprime o período e a força do pico diagonal do espectro.
import sys,json,numpy as np,cv2
O,e,eixo=sys.argv[1],int(sys.argv[2]),sys.argv[3];c,a0,a1,z0,z1=map(float,sys.argv[4:9]);J=float(sys.argv[9]) if len(sys.argv)>9 else 1.5;S=160
K=json.load(open(f'{O}/rog/ordem_folha.json'));INC=json.load(open('data/rogacionista/inclinacao.json'));PE=json.load(open('data/rogacionista/poses_entrada.json'));AX=83.1
su,sv,sh,zc=PE[str(e)];Ai,Bi=INC[str(e)]['A'],INC[str(e)]['B'];im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg',0).astype('f4');H,W=im.shape
Nx,Ny=int((a1-a0)*S),int((z1-z0)*S);X,Z=np.meshgrid(a0+(np.arange(Nx)+.5)/S,z1-(np.arange(Ny)+.5)/S);U,V=(np.full_like(X,c),X) if eixo=='u' else (X,np.full_like(X,c));d0=U-su;d1=V-sv;az=(np.degrees(np.arctan2(d1,d0))+AX-sh+180)%360-180;el=np.degrees(np.arctan2(Z-zc,np.hypot(d0,d1)));r=np.radians(az);az2=az+np.tan(np.radians(np.clip(el,-80,80)))*(Ai*np.cos(r)+Bi*np.sin(r));el2=el+Bi*np.cos(r)-Ai*np.sin(r)
g=cv2.remap(im,((az2+180)/360*W).astype('f4'),((90-el2)/180*H).astype('f4'),cv2.INTER_LINEAR);g-=cv2.GaussianBlur(g,(0,0),12)
n=int(J*S)
for x0 in range(0,Nx-n+1,n//2):
    w=g[:,x0:x0+n];w=w[:min(w.shape[0],n)];h=w.shape[0];w=w*np.outer(np.hanning(h),np.hanning(n));F=np.abs(np.fft.fftshift(np.fft.fft2(w)))**2;fy=np.fft.fftshift(np.fft.fftfreq(h))*S;fx=np.fft.fftshift(np.fft.fftfreq(n))*S;FX,FY=np.meshgrid(fx,fy);R=np.hypot(FX,FY);ang=np.degrees(np.arctan2(FY,FX))%180
    band=(R>1/.6)&(R<1/.04);diag=band&((np.abs(ang-45)<15)|(np.abs(ang-135)<15));orto=band&((ang<15)|(ang>165)|(np.abs(ang-90)<15))
    i=np.argmax(np.where(diag,F,0));per=1/R.flat[i];forca=F[diag].max()/np.median(F[band]);print(f'{a0+(x0+n/2)/S:6.2f}  período {per:5.3f} m  força {forca:7.1f}  diag/orto {F[diag].sum()/F[orto].sum():5.2f}')

# Planta retificada num plano horizontal de altura z (padrão 0): uso planta_altura.py O u0 u1 v0 v1 saida esferas px_m [z]. Tampos de mesa e bancos aparecem em tamanho real no plano da sua altura.
# planta do piso (z=0) em volta do perímetro, das duas esferas, a 40 px/m
import sys,json,numpy as np,cv2
O='%s'%sys.argv[1];u0,u1,v0,v1=map(float,sys.argv[2:6]);sai=sys.argv[6];es=[int(x) for x in sys.argv[7].split(',')];S=int(sys.argv[8]) if len(sys.argv)>8 else 40;ZP=float(sys.argv[9]) if len(sys.argv)>9 else 0.
K=json.load(open(f'{O}/rog/ordem_folha.json'));INC=json.load(open('data/rogacionista/inclinacao.json'));PE=json.load(open('data/rogacionista/poses_entrada.json'));AX=83.1
out=[]
for e in es:
    su,sv,sh,zc=PE[str(e)];Ai,Bi=INC[str(e)]['A'],INC[str(e)]['B'];im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');H,W=im.shape[:2];Nx,Ny=int((u1-u0)*S),int((v1-v0)*S);U,V=np.meshgrid(u0+(np.arange(Nx)+.5)/S,v0+(np.arange(Ny)+.5)/S);d0=U-su;d1=V-sv;az=(np.degrees(np.arctan2(d1,d0))+AX-sh+180)%360-180;el=np.degrees(np.arctan2(ZP-zc,np.hypot(d0,d1)));r=np.radians(az);az2=az+np.tan(np.radians(np.clip(el,-80,80)))*(Ai*np.cos(r)+Bi*np.sin(r));el2=el+Bi*np.cos(r)-Ai*np.sin(r)
    o=cv2.remap(im,((az2+180)/360*W).astype('f4'),((90-el2)/180*H).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    for t in range(int(np.ceil(u0)),int(u1)+1):
        x=int((t-u0)*S);cv2.line(o,(x,0),(x,Ny),(255,255,255) if t%5==0 else (120,120,120),1);cv2.putText(o,str(t),(x+2,12),0,.4,(0,255,255),1)
    for t in np.arange(np.ceil(v0*2)/2,v1+.01,.5):
        y=int((t-v0)*S);cv2.line(o,(0,y),(Nx,y),(255,255,255) if t==int(t) else (110,110,110),1);cv2.putText(o,str(t),(2,y-2),0,.4,(255,255,0),1)
    cv2.putText(o,f'e{e}',(40,Ny-6),0,.6,(0,255,0),2);out.append(o)
cv2.imwrite(sai,np.vstack(out),[cv2.IMWRITE_JPEG_QUALITY,86])

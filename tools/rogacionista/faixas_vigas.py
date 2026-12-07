# Vigas do forro do corredor: na planta à altura z da face de baixo (2,95 m pelo estéreo 28 × 32), procura faixas claras transversais acima de cada esfera, onde os raios são quase verticais e o erro de altura pesa pouco.
# Uso: faixas_vigas.py O esferas [z] [alcance_m]
import sys,json,numpy as np,cv2
O=sys.argv[1];ES=[int(x) for x in sys.argv[2].split(',')];Z=float(sys.argv[3]) if len(sys.argv)>3 else 2.95;R=float(sys.argv[4]) if len(sys.argv)>4 else 3.;S=100;u0,u1=-18.8,-15.3
K=json.load(open(f'{O}/rog/ordem_folha.json'));INC=json.load(open('data/rogacionista/inclinacao.json'));PE=json.load(open('data/rogacionista/poses_entrada.json'));AX=83.1
for e in ES:
    su,sv,sh,zc=PE[str(e)];Ai,Bi=INC[str(e)]['A'],INC[str(e)]['B'];im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg',0).astype('f4');H,W=im.shape;v0,v1=sv-R,sv+R
    Nx,Ny=int((u1-u0)*S),int((v1-v0)*S);U,V=np.meshgrid(u0+(np.arange(Nx)+.5)/S,v0+(np.arange(Ny)+.5)/S);d0=U-su;d1=V-sv;az=(np.degrees(np.arctan2(d1,d0))+AX-sh+180)%360-180;el=np.degrees(np.arctan2(Z-zc,np.hypot(d0,d1)));r=np.radians(az);az2=az+np.tan(np.radians(np.clip(el,-80,80)))*(Ai*np.cos(r)+Bi*np.sin(r));el2=el+Bi*np.cos(r)-Ai*np.sin(r)
    g=cv2.remap(im,((az2+180)/360*W).astype('f4'),((90-el2)/180*H).astype('f4'),cv2.INTER_LINEAR);p=np.median(g,axis=1);p=cv2.GaussianBlur(p[None],(0,0),2)[0];b=p-cv2.GaussianBlur(p[None],(0,0),40)[0]
    alto=b>np.percentile(b,70);fx=[];i=0
    while i<len(alto):
        if alto[i]:
            j=i
            while j<len(alto) and alto[j]:j+=1
            if j-i>=6:fx.append((round(v0+i/S,2),round(v0+j/S,2)))
            i=j
        else:i+=1
    print(e,'v da esfera',sv,'faixas claras',fx)

# Mapa da rede de divisão: as esferas 29 e 30 olham o plano u=c de lados opostos, com fundos diferentes; só o que está no plano (a tela) coincide nas duas.
# Uso: mapa_rede.py O saida.png [c0 c1 passo]. Para cada janela de 1 × 1 m em (v,z), correlação entre as duas retificações filtradas para linhas diagonais de cerca de 12 cm (Gabor a 45° e 135°), no melhor u da faixa; bordas horizontais e verticais do fundo, que coincidem por acaso, ficam de fora.
import sys,json,numpy as np,cv2
O,sai=sys.argv[1:3];c0,c1,dc=(float(x) for x in sys.argv[3:6]) if len(sys.argv)>5 else (8.6,9.8,.2)
K=json.load(open(f'{O}/rog/ordem_folha.json'));INC=json.load(open('data/rogacionista/inclinacao.json'));PE=json.load(open('data/rogacionista/poses_entrada.json'));AX=83.1;S=100;A0,A1,Z0,Z1=19.,48.,0.,8.
GB=[cv2.getGaborKernel((25,25),3.,t,12.,1.,0) for t in (np.pi/4,3*np.pi/4)];GB=[k-k.mean() for k in GB]
IM={e:cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg',0).astype('f4') for e in (29,30)}
def ret(e,c):
    su,sv,sh,zc=PE[str(e)];Ai,Bi=INC[str(e)]['A'],INC[str(e)]['B'];im=IM[e];H,W=im.shape;Nx,Ny=int((A1-A0)*S),int((Z1-Z0)*S);V,Z=np.meshgrid(A0+(np.arange(Nx)+.5)/S,Z1-(np.arange(Ny)+.5)/S);d0=c-su;d1=V-sv;az=(np.degrees(np.arctan2(d1,d0))+AX-sh+180)%360-180;el=np.degrees(np.arctan2(Z-zc,np.hypot(d0,d1)));r=np.radians(az);az2=az+np.tan(np.radians(np.clip(el,-80,80)))*(Ai*np.cos(r)+Bi*np.sin(r));el2=el+Bi*np.cos(r)-Ai*np.sin(r);g=cv2.remap(im,((az2+180)/360*W).astype('f4'),((90-el2)/180*H).astype('f4'),cv2.INTER_LINEAR);return sum(cv2.filter2D(g,-1,GB[k]) for k in (0,1))
cs=np.arange(c0,c1+1e-6,dc);R=[(ret(29,float(c)),ret(30,float(c))) for c in cs];nv,nz=int(A1-A0),int(Z1-Z0);M=np.zeros((nz,nv));Cb=np.zeros((nz,nv))
for j in range(nz):
    for i in range(nv):
        y0,y1,x0,x1=int(j*S),int((j+1)*S),int(i*S),int((i+1)*S);best=(-1,0)
        for k,(a,b) in enumerate(R):
            p,q=a[y0:y1,x0:x1].ravel(),b[y0:y1,x0:x1].ravel()
            if p.std()<.5 or q.std()<.5:continue
            r_=float(np.corrcoef(p,q)[0,1])
            if r_>best[0]:best=(r_,cs[k])
        M[nz-1-j,i],Cb[nz-1-j,i]=best
np.set_printoptions(linewidth=250)
print('correlação por janela (linhas: z de 7-8 m no topo até 0-1 m; colunas: v de 19 a 47)')
for j in range(nz):print(f'z{Z1-1-j:.0f}-{Z1-j:.0f} '+' '.join(f'{int(round(x*100)):3d}' for x in M[nz-1-j]))
print('u da melhor correlação, mediana onde corr>0,25:',np.round(np.median(Cb[M>.25]),2) if (M>.25).any() else None)
I=cv2.resize(np.clip(M*255/.6,0,255).astype('u1'),(nv*20,nz*20),interpolation=cv2.INTER_NEAREST);cv2.imwrite(sai,cv2.applyColorMap(I,cv2.COLORMAP_VIRIDIS))

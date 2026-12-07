# Altura de cada aro: retifica no plano do aro, 0,4 m à frente da tabela, nas esferas 29 e 30, e toma a mediana dos pixels alaranjados ou amarelos na janela do aro; o vermelho do quadrado da tabela fica de fora.
# Uso: aros_quadra.py O. Os aros têm cor forte; sobre fundo laranja ou amarelo a leitura é descartada pelo número de pixels.
import sys,json,numpy as np,cv2
O=sys.argv[1];K=json.load(open(f'{O}/rog/ordem_folha.json'));INC=json.load(open('data/rogacionista/inclinacao.json'));PE=json.load(open('data/rogacionista/poses_entrada.json'));AX=83.1;S=150;I={}
def ret(e,eixo,c,a0,a1,z0,z1):
    su,sv,sh,zc=PE[str(e)];Ai,Bi=INC[str(e)]['A'],INC[str(e)]['B']
    if e not in I:I[e]=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg')
    im=I[e];H,W=im.shape[:2];Nx,Ny=int((a1-a0)*S),int((z1-z0)*S);X,Z=np.meshgrid(a0+(np.arange(Nx)+.5)/S,z1-(np.arange(Ny)+.5)/S);U,V=(np.full_like(X,c),X) if eixo=='u' else (X,np.full_like(X,c));d0=U-su;d1=V-sv;az=(np.degrees(np.arctan2(d1,d0))+AX-sh+180)%360-180;el=np.degrees(np.arctan2(Z-zc,np.hypot(d0,d1)));r=np.radians(az);az2=az+np.tan(np.radians(np.clip(el,-80,80)))*(Ai*np.cos(r)+Bi*np.sin(r));el2=el+Bi*np.cos(r)-Ai*np.sin(r);return cv2.remap(im,((az2+180)/360*W).astype('f4'),((90-el2)/180*H).astype('f4'),cv2.INTER_LINEAR)
for nome,eixo,c,a in (('N, u≈2','v',27.7,1.99),('N, u≈16','v',27.7,16.),('S, u≈2','v',46.25,2.03),('S, u≈16','v',46.25,16.11),('O','u',-2.71,36.48),('L','u',21.11,36.59)):
    r=[]
    for e in (29,30):
        o=ret(e,eixo,c,a-.3,a+.3,2.5,3.3).astype('f4');b,g,rr=o[...,0],o[...,1],o[...,2];m=(rr>120)&(rr-b>60)&(g>.42*rr)&(g<rr*.98);y=np.where(m)[0]
        if len(y)>25:
            p=np.bincount(y,minlength=o.shape[0]);i=int(np.argmax(np.convolve(p,np.ones(5),'same')));r.append(f'e{e}: {3.3-(i+.5)/S:.2f} m ({len(y)} px)')
        else:r.append(f'e{e}: sem leitura ({len(y)} px)')
    print(nome,' | '.join(r))

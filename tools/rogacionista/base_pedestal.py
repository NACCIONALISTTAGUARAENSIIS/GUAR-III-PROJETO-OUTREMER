# Base dos pedestais das colunas vistos de uma esfera: retifica a face voltada para a câmera (posição conhecida) supondo a câmera a ZC0, e acha a transição pedestal claro → piso em cada lado da coluna (faixas de 0,15 m, de 0,45 a 0,8 m do centro). Se a base aparece em z', a câmera está a ZC0 − z'.
# Uso: base_pedestal.py O esfera:coluna[,…]. ZC0 é 4,95 no mezanino e 1,75 no térreo.
import sys,json,math,numpy as np,cv2
O=sys.argv[1];L=[x.split(':') for x in sys.argv[2].split(',')]
K=json.load(open(f'{O}/rog/ordem_folha.json'));INC=json.load(open('data/rogacionista/inclinacao.json'));A=json.load(open('data/rogacionista/ajuste_patio.json'));AX=83.1;C=A['pontos'];MP=.85;S=300
for es,c in L:
    e=int(es);ZC0=4.95 if e>=43 else 1.75;su,sv,sh=A['esferas'][str(e)];Ai,Bi=(-.75,.67) if e==46 else (INC[str(e)]['A'],INC[str(e)]['B']);im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg',0).astype('f4');H,W=im.shape
    u,v,_=C[c];du,dv=u-su,v-sv;d=math.hypot(du,dv)
    if abs(du)>abs(dv):eixo,cc,ctr='u',u-math.copysign(MP,du),v
    else:eixo,cc,ctr='v',v-math.copysign(MP,dv),u
    lin=[]
    for off in (-.8,-.65,-.5,.5,.65,.8):
        a0,a1=ctr+off-.07,ctr+off+.07;z0,z1=-.6,.4;Nx,Ny=int((a1-a0)*S),int((z1-z0)*S);X,Z=np.meshgrid(a0+(np.arange(Nx)+.5)/S,z1-(np.arange(Ny)+.5)/S);U,V=(np.full_like(X,cc),X) if eixo=='u' else (X,np.full_like(X,cc))
        d0=U-su;d1=V-sv;az=(np.degrees(np.arctan2(d1,d0))+AX-sh+180)%360-180;el=np.degrees(np.arctan2(Z-ZC0,np.hypot(d0,d1)));r=np.radians(az);az2=az+np.tan(np.radians(np.clip(el,-85,85)))*(Ai*np.cos(r)+Bi*np.sin(r));el2=el+Bi*np.cos(r)-Ai*np.sin(r)
        g=cv2.remap(im,((az2+180)/360*W).astype('f4'),((90-el2)/180*H).astype('f4'),cv2.INTER_LINEAR);p=cv2.GaussianBlur(np.median(g,axis=1)[None],(0,0),2.5)[0];gr=p[:-8]-p[8:]
        i=int(np.argmax(gr));zb=z1-(i+4.5)/S;cl=float(p[max(0,i-25):i].mean());es_=float(p[i+10:i+35].mean())
        lin.append((off,round(zb,3),round(float(gr[i]),1),round(cl),round(es_)))
    print(f'e{e} {c} d={d:.1f}');[print('   lado',x[0],'base aparente',x[1],'contraste',x[2],'claro',x[3],'escuro',x[4]) for x in lin]

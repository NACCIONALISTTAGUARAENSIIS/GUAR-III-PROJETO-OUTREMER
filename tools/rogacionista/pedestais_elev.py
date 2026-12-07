# Elevação retificada da face de cada pedestal voltada para a esfera, supondo a câmera a ZC0. Se a câmera estiver de fato a zc, a base do pedestal aparece em z' = ZC0 − zc e o topo em 0,5 + ZC0 − zc: o deslocamento lido dá a altura da câmera.
# Uso: pedestais_elev.py O esferas saida [ZC0]
import sys,json,math,numpy as np,cv2
O,ES,sai=sys.argv[1],[int(x) for x in sys.argv[2].split(',')],sys.argv[3];ZC0=float(sys.argv[4]) if len(sys.argv)>4 else 4.95
K=json.load(open(f'{O}/rog/ordem_folha.json'));INC=json.load(open('data/rogacionista/inclinacao.json'));A=json.load(open('data/rogacionista/ajuste_patio.json'));AX=83.1;C=A['pontos'];MP=.85;S=120;out=[]
for e in ES:
    su,sv,sh=A['esferas'][str(e)];Ai,Bi=(-.75,.67) if e==46 else (INC[str(e)]['A'],INC[str(e)]['B']);im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');H,W=im.shape[:2]
    for c in ('C1','C2','C3','C4','C5','C6'):
        u,v,_=C[c];du,dv=u-su,v-sv
        # face voltada para a câmera: a do eixo em que a câmera está mais longe
        if abs(du)>abs(dv):eixo,cc,a0,a1='u',u-math.copysign(MP,du),v-1.,v+1.
        else:eixo,cc,a0,a1='v',v-math.copysign(MP,dv),u-1.,u+1.
        d=math.hypot(u-su,v-sv)
        if d>22:continue
        z0,z1=-1.2,1.6;Nx,Ny=int((a1-a0)*S),int((z1-z0)*S);X,Z=np.meshgrid(a0+(np.arange(Nx)+.5)/S,z1-(np.arange(Ny)+.5)/S);U,V=(np.full_like(X,cc),X) if eixo=='u' else (X,np.full_like(X,cc))
        d0=U-su;d1=V-sv;az=(np.degrees(np.arctan2(d1,d0))+AX-sh+180)%360-180;el=np.degrees(np.arctan2(Z-ZC0,np.hypot(d0,d1)));r=np.radians(az);az2=az+np.tan(np.radians(np.clip(el,-85,85)))*(Ai*np.cos(r)+Bi*np.sin(r));el2=el+Bi*np.cos(r)-Ai*np.sin(r)
        g=cv2.remap(im,((az2+180)/360*W).astype('f4'),((90-el2)/180*H).astype('f4'),cv2.INTER_LINEAR)
        for z in np.arange(-1.,1.6,.1):
            y=int((z1-z)*S);cv2.line(g,(0,y),(10 if abs(z*2-round(z*2))>.01 else 22,y),(0,255,255),1)
            if abs(z*2-round(z*2))<.01:cv2.putText(g,f'{z:+.1f}',(24,y+4),0,.35,(0,255,255),1)
        cv2.putText(g,f'e{e} {c} d={d:.1f}',(4,14),0,.45,(0,255,0),1);out.append(g)
n=6;rows=[np.hstack(out[i:i+n]+[np.zeros_like(out[0])]*(n-len(out[i:i+n]))) for i in range(0,len(out),n)];cv2.imwrite(sai,np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,88])
# ---- leitura automática da base: transição pedestal claro → piso, na faixa do pedestal fora da coluna
print('esfera coluna d  z_base_aparente  zc_estimada  contraste')
RES=[]
for e in ES:
    su,sv,sh=A['esferas'][str(e)];Ai,Bi=(-.75,.67) if e==46 else (INC[str(e)]['A'],INC[str(e)]['B']);im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg',0).astype('f4');H,W=im.shape;zc0=ZC0
    for c in ('C1','C2','C3','C4','C5','C6'):
        u,v,_=C[c];du,dv=u-su,v-sv;d=math.hypot(du,dv)
        if d>22:continue
        if abs(du)>abs(dv):eixo,cc,ctr='u',u-math.copysign(MP,du),v
        else:eixo,cc,ctr='v',v-math.copysign(MP,dv),u
        S2=200;z0,z1=-1.,.8;vals=[]
        for a0,a1 in ((ctr-.8,ctr-.42),(ctr+.42,ctr+.8)):
            Nx,Ny=int((a1-a0)*S2),int((z1-z0)*S2);X,Z=np.meshgrid(a0+(np.arange(Nx)+.5)/S2,z1-(np.arange(Ny)+.5)/S2);U,V=(np.full_like(X,cc),X) if eixo=='u' else (X,np.full_like(X,cc))
            d0=U-su;d1=V-sv;az=(np.degrees(np.arctan2(d1,d0))+AX-sh+180)%360-180;el=np.degrees(np.arctan2(Z-zc0,np.hypot(d0,d1)));r=np.radians(az);az2=az+np.tan(np.radians(np.clip(el,-85,85)))*(Ai*np.cos(r)+Bi*np.sin(r));el2=el+Bi*np.cos(r)-Ai*np.sin(r)
            g=cv2.remap(im,((az2+180)/360*W).astype('f4'),((90-el2)/180*H).astype('f4'),cv2.INTER_LINEAR);p=cv2.GaussianBlur(np.median(g,axis=1)[None],(0,0),2)[0];gr=p[:-6]-p[6:]  # claro em cima, escuro embaixo
            i=int(np.argmax(gr));zb=z1-(i+3.5)/S2;br=float(p[max(0,i-20):i].mean()) if i>20 else 0.
            vals.append((zb,float(gr[i]),br))
        zb=np.median([x[0] for x in vals]);ct=min(x[1] for x in vals);dif=abs(vals[0][0]-vals[1][0]);zc=zc0-zb
        RES.append((e,c,round(d,1),round(float(zb),3),round(float(zc),2),round(ct,1),round(dif,3)))
        print(e,c,round(d,1),round(float(zb),3),round(float(zc),2),round(ct,1),'dif lados',round(dif,3))

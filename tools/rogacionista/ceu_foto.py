# Uso: ceu_foto.py O GLB saida_dir [esferas|todas] [--sem-telas] (21/12/2026): onde o modelo (com vidro e telas) deixa ver o céu e a foto mostra outra coisa que não céu.
# --sem-telas: o mesmo sem as telas (o céu atrás de uma tela não aparece com elas). No cel76 a lista sem telas foi igual à com telas.
# Limite: a erosão de 3 px apaga faixas de céu com menos de cerca de 2,5° de largura (a da esfera 29 sobre o laboratório do ginásio, no cel71: atrás da tela da quadra, e sem telas estreita demais; só a esfera 30 a mostrou).
# Ponto cego: parede branca e clara (azulejo, reboco ao sol) passa por "quase branca" e conta como céu na foto. O vão de 0,85 m
# no fim norte do corredor oeste (esfera 38, a 4,5 m, céu no modelo diante de azulejo branco na foto) nunca apareceu aqui; achado
# pela varredura por raios (frestas_raios.py) e corrigido no cel80.
# Foto "não céu certo": nem azulada (b > r+12 e b ≥ g) nem quase branca (v > 200 e pouca saturação). Máscaras erodidas em 3 px
# (≈1°, erro de pose) e componentes de ≥ 25 px a 0,36°/px. Saída: lista por esfera e um recorte foto × modelo de cada componente.
import sys,os,json,numpy as np,open3d as o3d,cv2,geo,cena_glb
O,G,D=sys.argv[1:4];os.makedirs(D,exist_ok=True)
ST='--sem-telas' in sys.argv;AR=[x for x in sys.argv[4:] if x!='--sem-telas']
ES=[int(x) for x in AR[0].split(',')] if AR and AR[0]!='todas' else geo.esferas_com_pose()
K=json.load(open(f'{O}/rog/ordem_folha.json'));sc,CC,TT=cena_glb.cena(G,tudo=True,fora=('tela_',) if ST else ())
W,H=1000,500;AP,EP=np.meshgrid(-180+(np.arange(W)+.5)*360/W,90-(np.arange(H)+.5)*180/H);EP0=EP.copy()
res=[]
for e in ES:
    im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');Hh,Ww=im.shape[:2];x,y=geo.foto_px(AP,EP,Ww,Hh);F=cv2.remap(cv2.resize(im,(Ww//4,Hh//4),interpolation=cv2.INTER_AREA),(x/4%(Ww//4)).astype(np.float32),(y/4).astype(np.float32),cv2.INTER_LINEAR)
    u,v,h,z=geo.pose(e);A,B=geo.inclinacao(e);az,el=geo.foto_para_nivel(AP,EP,A,B);Dd=geo.direcao(az,el,h).reshape(-1,3)
    R=sc.cast_rays(o3d.core.Tensor(np.c_[np.tile([u,v,z],(len(Dd),1)),Dd].astype('f4')));t=R['t_hit'].numpy().reshape(H,W)
    Mc=~np.isfinite(t)
    f=F.astype(int);b,g,r=f[...,0],f[...,1],f[...,2];hsv=cv2.cvtColor(F,cv2.COLOR_BGR2HSV);vv=hsv[...,2].astype(int);ss=hsv[...,1].astype(int)
    ceu_f=((b>r+12)&(b>=g-5))|((vv>200)&(ss<40))
    nc=(~ceu_f)&(EP0>-20)
    k=np.ones((7,7),np.uint8);m=cv2.erode(Mc.astype(np.uint8),k)&cv2.erode(nc.astype(np.uint8),k)
    n,L,st,cen=cv2.connectedComponentsWithStats(m.astype(np.uint8),8)
    for i in range(1,n):
        if st[i,4]<25:continue
        x0,y0,w,hh=st[i,:4];azc=-180+cen[i][0]*360/W;elc=90-cen[i][1]*180/H
        # recorte
        X0=max(0,x0-25);X1=min(W,x0+w+25);Y0=max(0,y0-25);Y1=min(H,y0+hh+25)
        mod=np.where(Mc[...,None],np.array([235,210,170],np.uint8),np.array([120,120,120],np.uint8))
        a=F[Y0:Y1,X0:X1].copy();bb=mod[Y0:Y1,X0:X1].copy();cv2.rectangle(a,(x0-X0,y0-Y0),(x0-X0+w,y0-Y0+hh),(0,0,255),1);cv2.rectangle(bb,(x0-X0,y0-Y0),(x0-X0+w,y0-Y0+hh),(0,0,255),1)
        s_=max(1,int(300/max(a.shape[:2])));cv2.imwrite(f'{D}/e{e:02d}_{i:03d}.jpg',cv2.resize(np.concatenate([a,bb],1),None,fx=s_,fy=s_,interpolation=cv2.INTER_NEAREST))
        res.append(dict(e=e,i=i,az=round(azc,1),el=round(elc,1),px=int(st[i,4]),graus2=round(st[i,4]*.1296,1),caixa=[round(-180+x0*.36,1),round(-180+(x0+w)*.36,1),round(90-(y0+hh)*.36,1),round(90-y0*.36,1)]))
    print(e,sum(1 for r_ in res if r_["e"]==e),"ceu modelo %.3f nao-ceu foto %.3f"%(Mc.mean(),nc.mean()),flush=True)
json.dump(res,open(f'{D}/ceu_foto.json','w'),indent=0)

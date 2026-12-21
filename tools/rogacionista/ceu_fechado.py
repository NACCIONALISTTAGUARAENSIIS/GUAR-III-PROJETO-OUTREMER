# Uso: ceu_fechado.py O GLB saida_dir [esferas|todas] [--sem-telas] (21/12/2026): céu do modelo que NÃO se liga ao céu aberto (visto por uma fresta,
# um rasgo ou um vão cercado de peças), a 0,18°/px, sem erosão; candidato quando a foto mostra ali, na maior parte, coisa que não é céu.
# Complementa o ceu_foto.py: este não erode (pega componentes a partir de 4 px, 0,13 graus²) mas ignora o céu ligado ao céu aberto; aquele pega céu ligado, mas a erosão apaga faixas com menos de cerca de 2,5°.
# Saída: ceu_fechado.json (esfera, px, graus², fração não céu na foto, az e el médios, caixa). Rumo de cada componente: geo.direcao a partir da pose; a mais de 40 m é horizonte além do modelo.
import sys,os,json,numpy as np,open3d as o3d,cv2,geo,cena_glb
O,G,D=sys.argv[1:4];os.makedirs(D,exist_ok=True);ST='--sem-telas' in sys.argv;AR=[x for x in sys.argv[4:] if x!='--sem-telas']
ES=[int(x) for x in AR[0].split(',')] if AR and AR[0]!='todas' else geo.esferas_com_pose()
K=json.load(open(f'{O}/rog/ordem_folha.json'));sc,CC,TT=cena_glb.cena(G,tudo=True,fora=('tela_',) if ST else ())
W,H=2000,1000;AP,EP=np.meshgrid(-180+(np.arange(W)+.5)*360/W,90-(np.arange(H)+.5)*180/H);res=[]
for e in ES:
    im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');Hh,Ww=im.shape[:2];x,y=geo.foto_px(AP,EP,Ww,Hh);F=cv2.remap(cv2.resize(im,(Ww//2,Hh//2),interpolation=cv2.INTER_AREA),(x/2%(Ww//2)).astype(np.float32),(y/2).astype(np.float32),cv2.INTER_LINEAR)
    u,v,h,z=geo.pose(e);A,B=geo.inclinacao(e);az,el=geo.foto_para_nivel(AP,EP,A,B);Dd=geo.direcao(az,el,h).reshape(-1,3)
    R=sc.cast_rays(o3d.core.Tensor(np.c_[np.tile([u,v,z],(len(Dd),1)),Dd].astype('f4')));t=R['t_hit'].numpy().reshape(H,W);Mc=~np.isfinite(t)
    # rótulos com costura em az ±180: junta a coluna 0 com a W-1
    n,L=cv2.connectedComponents(Mc.astype(np.uint8),connectivity=8)
    par=list(range(n))
    def f(a):
        while par[a]!=a:par[a]=par[par[a]];a=par[a]
        return a
    for r in range(H):
        a,b=L[r,0],L[r,W-1]
        if a and b:par[f(a)]=f(b)
    LL=np.vectorize(f)(np.arange(n))[L]
    if n<=1:print(e,0,flush=True);continue
    cont=np.bincount(LL.ravel(),minlength=n);cont[0]=0;aberto=int(np.argmax(cont))
    f_=F.astype(int);b_,g_,r_=f_[...,0],f_[...,1],f_[...,2];hsv=cv2.cvtColor(F,cv2.COLOR_BGR2HSV);vv=hsv[...,2].astype(int);ss=hsv[...,1].astype(int)
    ceu_f=((b_>r_+12)&(b_>=g_-5))|((vv>200)&(ss<40))
    k=0
    for c in np.unique(LL):
        if c==0 or c==aberto:continue
        m=LL==c;npx=int(m.sum())
        if npx<4:continue
        fr=float((~ceu_f[m]).mean())
        if fr<.6:continue
        ys,xs=np.where(m);k+=1
        res.append(dict(e=e,px=npx,graus2=round(npx*.0324,2),nao_ceu=round(fr,2),az=round(float(AP[ys,xs].mean()),1),el=round(float(EP[ys,xs].mean()),1),caixa=[round(float(AP[ys,xs].min()),1),round(float(AP[ys,xs].max()),1),round(float(EP[ys,xs].min()),1),round(float(EP[ys,xs].max()),1)]))
    print(e,k,flush=True)
json.dump(res,open(f'{D}/ceu_fechado.json','w'),indent=0)

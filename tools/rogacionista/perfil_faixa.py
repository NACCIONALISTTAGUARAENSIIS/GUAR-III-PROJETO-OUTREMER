# Perfil de uma faixa de forro (borda reta ou curva) por duas esferas, sem casar pontos ao longo da borda.
# Em vistas sem grade (vista_ret.py com SEMGRADE=1), a faixa é a corrida de pixels sem brilho de LED que contém uma
# linha-guia; as bordas são as pontas da corrida encostadas no brilho (azulado: B > R + 8 e B > 170).
# Para cada u0, procura o (v, z) que projeta sobre a borda detectada nas duas vistas (soma dos quadrados das
# distâncias em pixel até a borda). Funciona porque a base entre as esferas tem componente perpendicular à borda;
# ao longo da borda (u) não é preciso casar nada.
# Uso: perfil_faixa.py esfA:rumo:elev:fov:imagem:x0,y0,x1,y1 esfB:... u_ini u_fim passo
import sys,json,math,numpy as np,cv2
import geo  # geometria canônica (inclinação exata, rumo do eixo, poses)
from scipy.spatial import cKDTree
AX=geo.AX;N=1400
def pose(e):u,v,h,z=geo.pose(e);return np.array([u,v,z])
def base(rumo,elev):
    th=math.radians(rumo-AX);p=math.radians(elev);fw=np.array([math.cos(p)*math.cos(th),math.cos(p)*math.sin(th),math.sin(p)])
    rt=np.array([-math.sin(th),math.cos(th),0.]);up=np.array([0,0,1.])-fw*fw[2];return fw,rt,up/np.linalg.norm(up)
V=[]
for arg in sys.argv[1:3]:
    e,rumo,elev,fov,img,sd=arg.split(':');e=int(e);rumo,elev,fov=map(float,(rumo,elev,fov));x0,y0,x1,y1=map(float,sd.split(','))
    im=cv2.imread(img).astype(int);b,r=im[...,0],im[...,2];gl=((b-r>8)&(b>170)).astype(np.uint8)
    gl=cv2.morphologyEx(gl,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    bN,bS=[],[]
    for y in range(int(min(y0,y1)),int(max(y0,y1))+1):
        xs=int(round(x0+(y-y0)/(y1-y0)*(x1-x0)))
        if not(0<=xs<N) or gl[y,xs]:continue
        a=xs
        while a>0 and not gl[y,a-1]:a-=1
        c=xs
        while c<N-1 and not gl[y,c+1]:c+=1
        if a>0 and gl[y,max(0,a-6):a].sum()>=3:bN.append((a-.5,y))
        if c<N-1 and gl[y,c+1:c+7].sum()>=3:bS.append((c+.5,y))
    fw,rt,up=base(rumo,elev);F=N/2/math.tan(math.radians(fov/2))
    V.append(dict(e=e,c=pose(e),fw=fw,rt=rt,up=up,F=F,bord={'N':np.array(bN),'S':np.array(bS)}))
    print(f'esfera {e}: {len(bN)} pixels de borda à esquerda, {len(bS)} à direita',file=sys.stderr)
def proj(v_,X):
    d=X-v_['c'];f=d@v_['fw'];return N/2+v_['F']*(d@v_['rt'])/f,N/2-v_['F']*(d@v_['up'])/f,f
u0,u1,du=map(float,sys.argv[3:6])
vv,zz=np.meshgrid(np.arange(9.5,15.5,.01),np.arange(2.8,5.2,.005));vv=vv.ravel();zz=zz.ravel()
# lado da borda em cada vista: a vista A olha a faixa de um lado, a B pode ver espelhado; testa as combinações
for lado in sys.argv[6].split(','):
    la,lb=lado.split('-');TA=cKDTree(V[0]['bord'][la]);TB=cKDTree(V[1]['bord'][lb])
    print(f'\nborda {la} na esfera {V[0]["e"]} com borda {lb} na esfera {V[1]["e"]}:  u   v   z   resíduo(px A, B)')
    for u in np.arange(u0,u1+1e-9,du):
        X=np.c_[np.full_like(vv,u),vv,zz];xa,ya,fa=proj(V[0],X);xb,yb,fb=proj(V[1],X)
        ok=(fa>0)&(fb>0)&(xa>=0)&(xa<N)&(ya>=0)&(ya<N)&(xb>=0)&(xb<N)&(yb>=0)&(yb<N)
        if ok.sum()==0:continue
        da,_=TA.query(np.c_[xa[ok],ya[ok]]);db,_=TB.query(np.c_[xb[ok],yb[ok]]);s=da**2+db**2;i=np.argmin(s)
        if da[i]>4 or db[i]>4:print(f'  {u:6.2f}   sem solução (melhor {da[i]:.1f}, {db[i]:.1f} px)');continue
        print(f'  {u:6.2f}  {vv[ok][i]:6.2f}  {zz[ok][i]:5.2f}   {da[i]:.1f} {db[i]:.1f}')

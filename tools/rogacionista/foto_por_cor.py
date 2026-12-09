# Cor da foto em todas as faces de uma cor do modelo: para cada esfera, os raios que batem em triângulos dessa cor (±0,01, em
# sRGB ou linear) entre z0 e z1, agrupados em regiões de 0,5 m, com a mediana da cor da foto (sRGB/255). Serve para conferir uma
# cor do modelo em todas as faces onde ela é vista, de uma vez (cor_face.py faz o mesmo para um plano só). Origem: etapa 3,
# parte 2 (09/12/2026), a faixa azul das jan_faixa. Peça fina (menos de ~20 cm): o registro vertical das esferas erra 1 a 2°, e a
# amostra cai na peça vizinha (em 13,2 deu "branco" onde a foto mostra azul); conferir sempre no recorte.py antes de mudar cor.
# Uso: foto_por_cor.py modelo.glb $O "r,g,b" z0 z1 esferas   (ex.: foto_por_cor.py m.glb $O ".04,.38,.68" 2.6 3.05 1,2,3,6,7,8)
import sys,json,numpy as np,cv2,geo,open3d as o3d,collections
from cena_glb import cena
GLB,O=sys.argv[1],sys.argv[2];alvo=np.array(list(map(float,sys.argv[3].split(','))));z0,z1=float(sys.argv[4]),float(sys.argv[5]);ESF=[int(x) for x in sys.argv[6].split(',')]
lin=np.where(alvo<=.04045,alvo/12.92,((alvo+.055)/1.055)**2.4)
sc,CC,TT=cena(GLB);K=json.load(open(f'{O}/rog/ordem_folha.json'));RES=.5
nx,ny=int(360/RES),int(180/RES);az=-180+(np.arange(nx)+.5)*RES;el=np.clip(90-(np.arange(ny)+.5)*RES,-89.9,89.9);AZ,EL=np.meshgrid(az,el)
cl=np.abs(CC-lin).max(1)<.01
if cl.sum()==0:cl=np.abs(CC-alvo).max(1)<.01
print('triângulos dessa cor',int(cl.sum()))
G=collections.defaultdict(list)
for e in ESF:
    u,v,h,z=geo.pose(e);D=geo.direcao(AZ.ravel(),EL.ravel(),h)
    r=sc.cast_rays(o3d.core.Tensor(np.concatenate([np.tile([u,v,z],(len(D),1)),D],1).astype('f4')));t=r['t_hit'].numpy();ip=r['primitive_ids'].numpy().astype(np.int64)
    ok=np.isfinite(t);ok[ok]&=cl[ip[ok]];P=np.array([u,v,z])+D*np.where(np.isfinite(t),t,0)[:,None];ok&=(P[:,2]>=z0)&(P[:,2]<=z1)
    if not ok.any():continue
    im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg')[...,::-1];H,W=im.shape[:2];A,B=geo.inclinacao(e);af,ef=geo.nivel_para_foto(AZ.ravel()[ok],EL.ravel()[ok],A,B)
    x=((np.asarray(af)+180)/360*W).astype(int)%W;y=np.clip(((90-np.asarray(ef))/180*H).astype(int),0,H-1);c=im[y,x]/255.
    for p,cc in zip(P[ok],c):G[(e,round(p[0]*2)/2,round(p[1]*2)/2)].append(cc)
for k in sorted(G,key=lambda k:(k[1],k[2],k[0])):
    c=np.array(G[k]);
    if len(c)>=4:print('esfera %d  u %.1f v %.1f  raios %d  foto mediana %s'%(k[0],k[1],k[2],len(c),np.round(np.median(c,0),2)))

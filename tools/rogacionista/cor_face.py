# Cor da foto nos raios que atingem um plano eixo = C (eixo u, v ou z) dentro de um retângulo nas outras duas coordenadas
# (a0, a1, b0, b1, na ordem u, v, z sem o eixo), por esfera: número de raios, distância mediana, mediana e quartis da cor
# (sRGB/255) e a faixa da primeira coordenada livre atingida. Serve para decidir, pela foto, de quem é uma face (por exemplo,
# o dono de uma quina) e para conferir se uma mudança de cor do modelo é a da foto. Origem: etapa 3, parte 2 (09/12/2026).
# Uso: cor_face.py modelo.glb $O eixo C "a0,a1,b0,b1" esferas   (ex.: cor_face.py m.glb $O v 8.51 "10.3,10.42,0.5,2.5" 21,20,23)
import sys,json,numpy as np,cv2,geo,open3d as o3d
from cena_glb import cena
GLB,O,EX,Z=sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4]);a0,a1,b0,b1=map(float,sys.argv[5].split(','));ESF=[int(x) for x in sys.argv[6].split(',')]
k_={'u':0,'v':1,'z':2}[EX];o_=[i for i in range(3) if i!=k_]
sc,CC,TT=cena(GLB);K=json.load(open(f'{O}/rog/ordem_folha.json'));RES=.5
nx,ny=int(360/RES),int(180/RES);az=-180+(np.arange(nx)+.5)*RES;el=np.clip(90-(np.arange(ny)+.5)*RES,-89.9,89.9);AZ,EL=np.meshgrid(az,el)
for e in ESF:
    u,v,h,z=geo.pose(e);D=geo.direcao(AZ.ravel(),EL.ravel(),h)
    R=np.concatenate([np.tile([u,v,z],(len(D),1)),D],1).astype('f4');t=sc.cast_rays(o3d.core.Tensor(R))['t_hit'].numpy()
    P=np.array([u,v,z])+D*t[:,None];ok=np.isfinite(t)&(np.abs(P[:,k_]-Z)<.004)&(P[:,o_[0]]>a0)&(P[:,o_[0]]<a1)&(P[:,o_[1]]>b0)&(P[:,o_[1]]<b1)
    if not ok.any():print(e,'nenhum raio');continue
    im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg')[...,::-1];H,W=im.shape[:2];A,B=geo.inclinacao(e);af,ef=geo.nivel_para_foto(AZ.ravel()[ok],EL.ravel()[ok],A,B)
    x=((np.asarray(af)+180)/360*W).astype(int)%W;y=np.clip(((90-np.asarray(ef))/180*H).astype(int),0,H-1);c=im[y,x]/255.
    d=np.linalg.norm(P[ok,:2]-[u,v],axis=1);q=P[ok,o_[0]]
    print(e,'raios',int(ok.sum()),'dist',round(float(np.median(d)),1),'mediana',np.round(np.median(c,0),2),'p25',np.round(np.percentile(c,25,0),2),'p75',np.round(np.percentile(c,75,0),2),'uvz'[o_[0]],round(float(q.min()),2),round(float(q.max()),2))

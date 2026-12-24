# Bordas de telhado em u nas fotos aéreas de 2016 (10 cm) e 2021 (50 cm), no quadro do modelo, contra a borda do modelo visto de cima (24/12/2026). Uso: bordas_aereas.py O GLB
# Cada borda: máximo do gradiente da luminosidade (rampa em 2021: do vermelho) no perfil mediano de uma faixa de v; mediana e meia amplitude entre as faixas. u_modelo = u_foto − 3,4 (aerea_certa.py)
# A foto de 2021 é INCLINADA em u: peça baixa aparece a oeste de peça alta. A inclinação sai das bordas que não mudaram entre as duas fotos (lanternim, telhado grande dos dois lados, ginásio) e da rampa, com
# a cota de cada borda tirada do modelo: u_2021 − u_2016 = a + c·(z − 9). Sem isso, a rampa parece torta em planta e a borda do telhado parece ter andado 0,4 m (li assim em 24/12/2026, como se fosse a chapa azul: errado)
import sys,cv2,numpy as np,open3d as o3d,cena_glb
O,G=sys.argv[1:3];IM={a:cv2.imread(f'{O}/rog/aerea2_{a}.png').astype('f4') for a in ('2016','2021')};SC=cena_glb.cena(G)[0]
def foto(an,v0,v1,u0,u1,sg,canal='lum'):
    x0,x1=int((u0+62.4)*20),int((u1+64.4)*20);p=np.median(IM[an][int((v0+85)*20):int((v1+85)*20),x0:x1],0);u=(x0+np.arange(x1-x0)+.5)/20-63.4
    c=p.mean(1) if canal=='lum' else p[:,2]-p[:,:2].mean(1);g=np.gradient(cv2.GaussianBlur(c.reshape(1,-1),(0,0),3 if an=='2016' else 5).ravel())*sg;m=(u>=u0)&(u<=u1);i=np.where(m)[0][np.argmax(g[m])];return u[i]
def modelo(v,u0,u1,dz,sg):
    "u e z da borda do modelo: a primeira mudança de pelo menos dz vinda de fora"
    us=np.arange(u0,u1,.02);r=np.stack([us,np.full(us.size,v),np.full(us.size,40.),0*us,0*us,0*us-1],1).astype('f4');z=40-SC.cast_rays(o3d.core.Tensor(r))['t_hit'].numpy();d=(z[5:]-z[:-5])*sg;i=np.where(d>dz)[0]
    if not i.size:return np.nan,np.nan
    k=i[0] if sg>0 else i[-1];return us[k]+.05,max(z[k],z[k+5])
# nome, faixas de v, largura da faixa, busca em u, sentido (1: claro a leste), canal em 2021, degrau no modelo, entra no ajuste da inclinação
L=[('lanternim, oeste',range(-28,-4,4),4,(-9.8,-7.2),1,'lum',.5,1),('lanternim, leste',range(-28,-4,4),4,(15.6,18.2),-1,'lum',.5,1),('telhado grande, oeste',range(-38,8,5),4,(-16.4,-14.2),1,'lum',1.,1),
 ('telhado grande, leste',range(-28,-8,5),4,(20.6,23.),-1,'lum',1.,1),('ginásio, oeste',range(20,48,5),4,(-15.6,-13.4),1,'lum',.5,1),('bloco oeste, borda de fora',range(5,48,6),4,(-21.,-18.4),1,'lum',1.,0),
 ('rampa, oeste, metade norte',range(-36,-22,4),3,(-20.9,-18.),1,'cor',.6,0),('rampa, leste, metade norte',range(-36,-22,4),3,(-18.8,-16.4),-1,'cor',.6,0),
 ('rampa, oeste, metade sul',range(-20,-10,3),3,(-20.6,-18.),1,'cor',.6,0),('rampa, leste, metade sul',range(-20,-12,3),3,(-18.6,-16.4),-1,'cor',.6,0)]
if __name__=='__main__':
    T=[]
    for n,V,dv,(a,b),sg,c,dz,aj in L:
        q=[np.array([foto(an,v,v+dv,a,b,sg,'lum' if an=='2016' else c) for v in V]) for an in ('2016','2021')];m=np.array([modelo(v+dv/2+.013,a-.4,b+.4,dz,sg) for v in V]);T.append((n,*(np.median(x) for x in q),*(np.ptp(x)/2 for x in q),*np.nanmedian(m,0),aj))
    for t,K in (('só as bordas que não são do bloco',[t for t in T if t[7]]),('com a rampa, que existe nas duas',[t for t in T if t[7] or 'rampa' in t[0]])):
        A=np.array([[1,t[6]-9] for t in K]);d=np.array([t[2]-t[1] for t in K]);x,*_=np.linalg.lstsq(A,d,rcond=None);r=d-A@x;print(f'inclinação de 2021, {t}: {x[0]:+.2f} m a 9 m de altura, {x[1]:+.3f} m por metro de altura; resíduo máximo {abs(r).max():.2f} m, desvio {r.std():.2f}')
        if t.startswith('só'):X=x
    print('\nborda                           cota    2016            2021 crua       2021 corrigida  modelo   modelo pede (2016; 2021)')
    for n,p,q,dp,dq,m,z,aj in T:c=q-X[0]-X[1]*(z-9);print(f'{n:30s} {z:5.2f}  {p:6.2f} ± {dp:.2f}  {q:6.2f} ± {dq:.2f}  {c:6.2f}         {m:6.2f}   {p-m:+.2f}; {c-m:+.2f}')

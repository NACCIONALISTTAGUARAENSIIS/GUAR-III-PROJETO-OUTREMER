# Pose da esfera 5 (21/12/2026): depende da 49 e da 17 já corrigidas (pose_esfera49.py), pela faixa vermelha. Uso: pose_esfera5.py
# pose da esfera 5 (u, v, rumo) por pontos comuns com a 4 (pose fixa) e pela faixa vermelha (17/22/49)
import numpy as np,geo
from scipy.optimize import least_squares
A4=geo.inclinacao(4);A5=geo.inclinacao(5);u4,v4,h4,z4=geo.pose(4);u5,v5,h5,z5=-17.75,-41.7,85.,1.75  # pose de antes do ajuste
niv=lambda a,e,AB:[float(np.ravel(x)[0]) for x in geo.foto_para_nivel(np.array([a]),np.array([e]),*AB)]
# (nome, (az,el) na 4 , (az,el) na 5) – el None: só rumo
N=[('muro×portão, pé',(-4.05,-6.0),(-175,-30.5)),('muro×portão, alto',(-4.05,3.4),(-174.5,14.)),
   ('vaso 1, boca (centro)',(-11.3,-4.5),(143.8,-27.3)),('vaso 2, boca',(-7.1,-3.9),(167.8,-24.5)),('vaso 3, boca',(-5.4,-4.4),(179.3,-29.8)),
   ('torneira',(-8.75,-4.7),(160.2,-25.5)),('portão, quina norte alto',(5.9,3.55),(-134.6,9.4)),('portão, quina norte pé',(5.9,-5.7),(-136.2,-23.4))]
n=len(N);PT0=[]
def res(x,full=False):
    u,v,h=x[:3];de4=x[3];P=x[4:].reshape(n,3);r=[];S=[]
    for (nm,a,b),p in zip(N,P):
        az,el=niv(*a,A4);q=geo.az_el_de(*p,u4,v4,h4,z4);r+=[((q[0]-az+180)%360-180)/.25,(q[1]-el-de4)/.25]
        az,el=niv(*b,A5);q=geo.az_el_de(*p,u,v,h,z5);r+=[((q[0]-az+180)%360-180)*np.cos(np.radians(el))/.4,(q[1]-el)/.4]
        S.append((nm,np.round(r[-4:],1)))
    for k in (0,7):r.append(P[k][2]/.05)      # pés no chão
    r.append(de4/.3)
    # faixa vermelha vista da 5: borda oeste e leste do trecho norte
    for pts,U in (([(90.7,-10),(91.7,-14.5),(93,-20.5),(95,-28.5),(97,-37.5)],-17.05),([(80,-12.3),(75,-18.8),(70,-25.5),(65,-31),(60,-36.5)],-15.62)):
        if not FX:break
        for a,e in pts:
            az,el=niv(a,e,A5);d=np.ravel(geo.direcao(np.array([az]),np.array([el]),h));t=-z5/d[2];r.append((u+t*d[0]-U)/.15)
    return (S if full else np.array(r))
for FX in (0,1):
    x0=np.r_[u5+1,v5,h5,0,np.tile([-20.5,-41,1.],n)];s=least_squares(res,x0,loss='soft_l1');J=s.jac;C=np.linalg.pinv(J.T@J)
    print('com faixa' if FX else 'só a 4','→ pose 5: u %.2f±%.2f v %.2f±%.2f h %.2f±%.2f  el4 %.2f  custo %.1f'%(s.x[0],C[0,0]**.5,s.x[1],C[1,1]**.5,s.x[2],C[2,2]**.5,s.x[3],s.cost))
    for q,p in zip(res(s.x,True),s.x[4:].reshape(n,3)):print('   ',q[0],np.round(p,2),'resíduos',q[1])

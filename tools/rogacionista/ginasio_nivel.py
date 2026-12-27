# Nível do piso do ginásio contra o corredor e a alcova: esfera 30 (livre) e 31 (presa), num ajuste só (27/12/2026). Uso: ginasio_nivel.py
# As duas veem, de lados opostos, os postes da grade, o tique e a linha lateral da quadra, uma trave, os cantos das ombreiras e a borda da alcova. Livres: posição, rumo e altura da 30 sobre a quadra; os níveis da quadra (c), do corredor azul (t) e da alcova (a); desnível das duas.
# A razão entre as alturas das câmeras não depende de escala; o nível absoluto depende (as linhas h30=... mostram quanto).
import geo,numpy as np
from scipy.optimize import least_squares
from alcova_conjunto import azel
# nome, nivel (c quadra, t corredor azul), 31 (az,el), 30 (az,el), partida
PT=[('poste N','t',(-47.1,-20.5),(-63.7,-18.2),(-5.2,29.)),('poste baixo','t',(-22.7,-26.6),(-74.9,-20.4),(-5.2,32.)),('poste 2','t',(-14.7,-27.6),(-77.9,-21.),(-5.2,32.6)),('poste portao','t',(20.2,None),(-91.9,None),(-5.2,34.4)),('meio portao','t',(45.,-20.3),(-108.,None),(-5.2,36.5)),
('tique','c',(-13.65,-21.),(-73.2,-23.2),(-4.04,32.05)),('trave frente','c',(22.8,-19.9),(-95.5,-26.1),(-3.84,35)),('trave fundo','c',(26.8,-22.5),(-96.1,-22.8),(-5.,35)),('trave longe','c',(47.2,None),(-121.8,-25.1),(-3.84,38)),('canto S','a',(66.1,-30.6),(-103.2,-18.2),(-7.3,36.)),('canto N','a',(-62.6,-35.4),(-75.8,-16.3),(-7.3,31.1)),('trilho S','a',(72.6,-34.3),(-102.,-17.4),(-7.7,36.))]
BOR=[(31,-39.1,-50.1),(31,-22.7,-54.4),(31,-10.,-56.1),(31,51.4,-42.4),(31,40.,-49.2),(31,29.5,-52.8),(30,-83.,-17.0),(30,-79.,-16.7)]
LIN=[(31,-20.,-20.5),(31,-10.,-21.3),(31,-5.,-21.55),(31,12.,-21.17),(31,16.,-20.67),(31,24.5,-19.6),(31,30.,-18.7),(30,-73.,-23.2),(30,-80.,-24.1),(30,-85.,-24.9),(30,-109.,-25.9),(30,-140.,-21.2),(30,-60.,-19.9)]
def res(x,fora,h30,dz,dt,h31=None):
    C31=(-8.55,33.32,h31 or 1.995,84.4)
    a=x[:4];zc,zt=x[4],x[5];t=x[6:10];ul=x[10];za,ub=x[11:13];Q=x[13:].reshape(-1,2);C30=(a[0],a[1],zc+a[3],a[2]);r=[]
    def el_(C,tt,az,el,E):return (el-E-tt[0]*np.cos(np.radians(az))-tt[1]*np.sin(np.radians(az)))/.2
    for (n,k,p,q,_),(u,v) in zip(PT,Q):
        for C,tt,(az,el) in ((C31,t[:2],p),(C30,t[2:],q)):
            w=0. if n in fora else 1.;A,E=azel((u,v,{'c':zc,'t':zt,'a':za}[k]),C[:3],C[3]);r.append(w*((az-A+180)%360-180)/.25)
            if el is not None:r.append(w*el_(C,tt,az,el,E))
    for e,az,el in LIN:
        C,tt=(C31,t[:2]) if e==31 else (C30,t[2:]);A0,_=azel((ul,C[1],0),C[:3],C[3]);D=abs(ul-C[0])/abs(np.cos(np.radians(az-A0)));r.append((0. if 'linha' in fora else 1.)*el_(C,tt,az,el,np.degrees(np.arctan2(zc-C[2],D))))
    for e,az,el in BOR:
        C,tt=(C31,t[:2]) if e==31 else (C30,t[2:]);A0,_=azel((ub,C[1],0),C[:3],C[3]);D=abs(ub-C[0])/abs(np.cos(np.radians(az-A0)));r.append((0. if 'borda' in fora else 1.)*el_(C,tt,az,el,np.degrees(np.arctan2(za-C[2],D))))
    r+=[(ub-Q[9][0])/.04,(ub-Q[10][0])/.04]
    r+=list(t/.3)+[(a[0]-2.42)/.4,(a[1]-35.72)/.4,(ul-Q[5][0])/.03,(ul-Q[6][0])/.08,(ul-Q[8][0])/.08]+list((Q[:3,0]-Q[:3,0].mean())/.04)
    if h30:r.append((a[3]-h30)/1e-3)
    if dz is not None:r.append((zc-dz)/1e-3)
    if dt is not None:r.append((zt-dt)/1e-3)
    return np.array(r)
def fit(fora=(),h30=None,dz=None,dt=None,h31=None):
    return least_squares(res,np.r_[2.42,35.72,5.25,3.2,.1,.1,0,0,0,0,-4.04,.14,-7.3,np.array([p[4] for p in PT]).ravel()],args=(fora,h30,dz,dt,h31),loss='soft_l1')
def diz(n,s):x=s.x;print('%-22s custo %5.1f 30 %s h/quadra %.2f | quadra %.3f corredor azul %.3f | linha %.2f postes %.2f'%(n,s.cost,np.round(x[:3],2),x[3],x[4],x[5],x[10],x[13:19:2].mean()),'alcova %.3f borda u %.2f cantos v %.2f %.2f'%(x[11],x[12],x[-5],x[-3]),'tilt',np.round(x[6:10],2))
if __name__=='__main__':
    diz('tudo',fit())
    for n in [p[0] for p in PT]+['linha','borda']:diz('sem '+n,fit((n,)))
    for h in (3.1,3.2,3.3,3.4):diz('h30=%.1f'%h,fit(h30=h))
    for z in (0.,.1,.2):diz('quadra=%.1f'%z,fit(dz=z))
    for z in (0.,.02,.1):diz('corredor=%.2f'%z,fit(dt=z))
    diz('ambos 0.02',fit(dz=.02,dt=.02))

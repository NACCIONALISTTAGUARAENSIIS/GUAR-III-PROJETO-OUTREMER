# Pose da esfera 49 e rumo da 17 (21/12/2026). Parte das poses antigas, fixas aqui, para o ajuste poder ser refeito. Uso: pose_esfera49.py
# correção (du,dv,dh) da esfera 49 e (dh) da 17 por: faixa vermelha (u conhecido pela 22), cantos comuns 49×17 na parede sob a rampa, poste alto 49×48
import numpy as np,geo
from scipy.optimize import least_squares
niv=lambda e,a,el:[float(np.ravel(x)[0]) for x in geo.foto_para_nivel(np.array([a]),np.array([el]),*geo.inclinacao(e))]
def raio(e,a,el,p):az,q=niv(e,a,el);return np.array([p[0],p[1],geo.pose(e)[3]]),np.ravel(geo.direcao(np.array([az]),np.array([q]),p[2]))
P49=(-15.9,-3.3,74.,4.45);P17=(-16.3,-1.95,87.,1.75);P48=geo.pose(48)  # 49 e 17: poses de antes do ajuste
# cantos comuns (49 ; 17): porta 1 pé/borda sul e norte só rumo; janelas: quinas
C=[((-103.9,-39.7),(-109.25,2.2)),((-100.2,-37.6),(-105.75,.5)),((-95.0,-32.2),(-102.8,-1.)),((-92.1,-27.6),(-101.4,-1.6)),((-89.6,-21.2),(-99.6,-.6)),((-91.6,-22.4),(-100.9,.5))]
def res(x,full=False):
    p49=(P49[0]+x[0],P49[1]+x[1],P49[2]+x[2]);p17=(P17[0],P17[1],P17[2]+x[3]);r=[]
    for (a,e),U in (((-76.6,-28.4),x[4]),((-74.1,-39.8),x[4]),((-73.2,-44.5),x[4]),((-87.9,-28.4),x[5]),((-92.2,-40.3),x[5])):
        o,d=raio(49,a,e,p49);t=-o[2]/d[2];r.append((o[0]+t*d[0]-U)/.08)
    for (a,e),U in (((-87,-15.7),x[4]),((-88.5,-12),x[4]),((-103,-15.7),x[5]),((-101.2,-13),x[5]),((-99.8,-11.1),x[5]),((-97.75,-8.4),x[5])):
        o,d=raio(17,a,e,p17);t=-o[2]/d[2];r.append((o[0]+t*d[0]-U)/.08)
    r+=[(x[4]+15.70)/.08,(x[5]+17.30)/.12]
    def dist(e1,a1,p1,e2,a2,p2):
        o,d=raio(e1,*a1,p1);q,g=raio(e2,*a2,p2);n=np.cross(d,g);n/=np.linalg.norm(n);w=q-o;A=np.stack([d,-g,n],1);s=np.linalg.solve(A,w);return s[2],o+d*s[0]
    X=[]
    for a,b in C:h,P=dist(49,a,p49,17,b,p17);r+=[h/.08,(P[0]-x[5])/.12];X.append(P)
    h,P=dist(49,(153.5,9.7),p49,48,(174.6,-2.4),P48[:3]);r.append(h/.08);X.append(P)
    r+=[x[0]/.5,x[1]/.5,x[2]/3,x[3]/2]
    return (r,X) if full else np.array(r)
s=least_squares(res,[0,0,0,0,-15.7,-17.3],loss='soft_l1');C_=np.linalg.pinv(s.jac.T@s.jac)
print('49: du %.2f dv %.2f dh %.2f | 17: dh %.2f | faixa L %.2f parede %.2f'%tuple(s.x),'± ',np.round(np.sqrt(np.diag(C_)),2),'custo antes %.1f depois %.1f'%(.5*np.sum(res([0,0,0,0,-15.7,-17.3])**2),.5*np.sum(res(s.x)**2)))
r,X=res(s.x,True);print(np.round(r,1));print(np.round(X,2))

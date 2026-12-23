# Pilares P1, P2 e P3 da borda sul do pátio: posição, largura e profundidade, pelos rumos das arestas em três esferas (23/12/2026). Uso: pilares_patio.py
# Poses das esferas: as do ajuste conjunto dos pedestais (pedestais_conjunto.py), fixas. Leituras: arestas verticais (rumo) e pés (rumo e depressão), a olho em recortes ampliados, ±0,12°.
import numpy as np,geo
from scipy.optimize import least_squares
PO={13:(3.76,-13.70,85.4,1.792),15:(1.20,-2.33,259.1,1.799),16:(8.71,-2.57,261.1,1.788)}
# (esfera, pilar, [arestas da esquerda para a direita]): a do meio, quando existe, é a quina mais próxima
AR=[(15,2,(36.4,43.6,46.9)),(15,1,(151.95,154.67,158.8)),(13,0,(57.2,60.2)),(13,1,(83.66,86.84)),(13,2,(111.2,114.2)),(16,1,(18.9,20.9,23.06)),(16,2,(10.9,12.4)),(16,0,(99.8,120.2))]
PE=[(13,0,58.7,-8.6),(13,1,85.2,-10.0),(13,2,112.7,-9.3),(16,1,20.9,-21.06)]
def niv(e,a,el=-8.):x,y=geo.foto_para_nivel(np.array([a],float),np.array([el],float),*geo.inclinacao(e));return float(x[0]),float(y[0])
dif=lambda a,b:(a-b+180)%360-180
def res(x,rot=False):
    U,w,d,vn=x[:3],x[3],x[4],x[5];r=[];o=[]
    for e,k,A in AR:
        u,v,h,z=PO[e];Q=[(U[k]+a*w/2,vn+b) for a in (-1,1) for b in (0,d)];c=np.degrees(np.arctan2(vn+d/2-v,U[k]-u))+geo.AX-h;B=[dif(np.degrees(np.arctan2(q-v,p-u))+geo.AX-h,c) for p,q in Q]
        D=[np.hypot(p-u,q-v) for p,q in Q];M=[min(B),max(B)] if len(A)==2 else [min(B),B[int(np.argmin(D))],max(B)]
        rr=[dif(dif(niv(e,a)[0],c),m) for a,m in zip(A,M)];r+=rr;o.append((e,'P%d'%(k+1),np.round(rr,2).tolist()))
    for e,k,a,el in PE:
        u,v,h,z=PO[e];a,el=niv(e,a,el)
        if e==16:q=min(((U[k]+i*w/2,vn+j) for i in (-1,1) for j in (0,d)),key=lambda q:np.hypot(q[0]-u,q[1]-v))
        else:q=(U[k],vn)
        t=el+np.degrees(np.arctan2(z,np.hypot(q[0]-u,q[1]-v)));r.append(t);o.append((e,'pé P%d'%(k+1),round(float(t),2)))
    return o if rot else np.array(r)/.12
s=least_squares(res,[9.2,4.2,-.7,.5,.3,-4.1],loss='soft_l1');C=np.linalg.pinv(s.jac.T@s.jac);k=max(1,np.sqrt(2*s.cost/(len(s.fun)-6)))
for n,v,e in zip(('u P1','u P2','u P3','largura','profundidade','face norte v'),s.x,np.sqrt(np.diag(C))*k):print(f'{n:13s} {v:7.3f} ± {e:.3f}')
print(f'face sul v {s.x[5]+s.x[4]:.3f}; espaçamento {s.x[0]-s.x[1]:.2f} e {s.x[1]-s.x[2]:.2f}');[print('  ',l) for l in res(s.x,True)]

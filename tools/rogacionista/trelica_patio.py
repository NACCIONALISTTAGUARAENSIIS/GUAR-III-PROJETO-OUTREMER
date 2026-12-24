# Última linha de nós da treliça do pátio e pé da chapa marrom, em cada lado, por 8 esferas num ajuste só (24/12/2026). Uso: trelica_patio.py
# Leitura: fotos retificadas num plano vertical de referência (v −0,6 ao sul, u −8,1 a oeste, u 16,2 a leste); cada par é (posição ao longo do plano, z) lido NESSE plano.
# O raio da câmera ao ponto lido é o dado; o ponto real fica noutro plano, que é a incógnita. Cada esfera tem folga de 0,1° em rumo e elevação e 1,5 cm em z.
import numpy as np,geo
from scipy.optimize import least_squares
NOS={'S':('v',-.6,{10:[(1,4.26,8.65),(2,6.76,8.66),(3,9.21,8.69)],13:[(1,4.20,8.60),(2,6.66,8.60),(3,9.14,8.63)],12:[(1,4.32,8.61),(2,6.79,8.60),(3,9.20,8.63)],43:[(1,4.23,8.56),(2,6.78,8.57),(3,9.27,8.58)]}),
 'W':('u',-8.1,{10:[(1,-22.68,8.66),(2,-20.25,8.67),(3,-17.76,8.68)],12:[(2,-20.25,8.72),(3,-17.80,8.72)],16:[(1,-22.75,8.80),(3,-17.80,8.83)],14:[(1,-22.75,8.92),(2,-20.27,8.93)]}),
 'E':('u',16.2,{45:[(1,-22.75,8.68),(2,-20.30,8.65),(3,-17.85,8.66)],15:[(1,-22.45,8.78),(2,-20.00,8.75),(3,-17.50,8.75)],43:[(1,-22.75,8.53),(2,-20.35,8.50),(3,-17.95,8.52)]})}
PE={'S':[(10,5.,8.51),(13,5.,8.42),(12,5.,8.43),(43,5.,8.45)],'W':[(12,-19.,8.52),(14,-21.,8.68),(10,-16.3,8.48)],'E':[(45,-20.,8.55),(43,-20.,8.37)]}
ESF=sorted({e for _,_,d in NOS.values() for e in d}|{e for l in PE.values() for e,*_ in l});NE=len(ESF)
S_NO,S_PE=.12,.1  # graus
def pt(ax,c,a,z):return np.array([c,a,z] if ax=='u' else [a,c,z],float)
def ang(d):return np.array([np.degrees(np.arctan2(d[1],d[0])),np.degrees(np.arctan2(d[2],np.hypot(d[0],d[1])))])
def dif(e,foto,real,x):
    k=ESF.index(e);o=np.array([*geo.pose(e)[:2],geo.pose(e)[3]]);da,de,dz=x[N0+3*k:N0+3*k+3]
    a=ang(foto-o)+(da,de);b=ang(real-(o+(0,0,dz)));r=a-b;r[0]=(r[0]+180)%360-180;return r[0]*np.cos(np.radians(b[1])),r[1]
NOM=['no_S(v)','no_W(u)','no_E(u)','z_no','modulo','u do nó 1 (S)','v do nó 1','pe_S(v)','pe_W(u)','pe_E(u)','z_pe'];N0=len(NOM)
def res(x,det=False):
    r=[];q=[];pl={'S':x[0],'W':x[1],'E':x[2]};pc={'S':x[7],'W':x[8],'E':x[9]}
    for l,(ax,c,d) in NOS.items():
        for e,L in d.items():
            for n,a,z in L:
                y=dif(e,pt(ax,c,a,z),pt(ax,pl[l],(x[5] if l=='S' else x[6])+(n-1)*x[4],x[3]),x);r+=[y[0]/S_NO,y[1]/S_NO];q.append((l,'nó',e,n,*np.round(y,2)))
    for l,L in PE.items():
        ax,c,_=NOS[l]
        for e,a,z in L:  # aresta horizontal: só a elevação conta, no rumo lido
            f=pt(ax,c,a,z);o=np.array(geo.pose(e))[[0,1,3]];i=0 if ax=='u' else 1;t=(pc[l]-o[i])/(f[i]-o[i]);g=o+(f-o)*t;g[2]=x[10];y=dif(e,f,g,x);r.append(y[1]/S_PE);q.append((l,'pé',e,0,0,round(y[1],2)))
    w=np.array(x[N0:]).reshape(-1,3);r+=list((w/np.array([.1,.1,.015])).ravel());return (np.array(r),q) if det else np.array(r)
s=least_squares(res,[-.6,-8.1,16.2,8.7,2.45,4.2,-22.7,-.3,-8.4,16.5,8.5]+[0]*3*NE,x_scale='jac');C=np.linalg.pinv(s.jac.T@s.jac);sd=np.sqrt(np.diag(C))
for n,v,d in zip(NOM,s.x,sd):print(f'{n:16} {v:8.3f} ± {d:.3f}')
print('custo',round(2*s.cost,1),'resíduos',len(s.fun),'parâmetros',len(s.x));q=res(s.x,True)[1]
for y in sorted(q,key=lambda y:-max(abs(y[4]),abs(y[5])))[:8]:print('  ',y)
print('folgas (rumo, el, z):',{e:np.round(s.x[N0+3*k:N0+3*k+3],3).tolist() for k,e in enumerate(ESF)})

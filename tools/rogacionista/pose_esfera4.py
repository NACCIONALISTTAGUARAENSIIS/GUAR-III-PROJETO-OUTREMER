# Pose da esfera 4 (e da 5, só para registro) por pontos do chão comuns com a 2, que fica fixa (24/12/2026). Uso: VARANDA_NOVA=0 BLOCO_O_DU=0 pose_esfera4.py
# Leituras: contato com o chão nas plantas retificadas em z 0 com a pose ANTIGA de cada esfera, convertidas de volta em rumo e elevação (por isso VARANDA_NOVA=0).
# Adotado em geo.VARANDA_POSE4: a variante de altura presa em 1,80. A pose da 5 NÃO foi mudada: ver ROGACIONISTA_ESTADO.md, bloco oeste
import numpy as np,geo
assert not geo.VARANDA_NOVA,'rodar com VARANDA_NOVA=0: as leituras estão na pose antiga'
from scipy.optimize import least_squares
P0={e:geo.pose_gerador(e) for e in (2,4,5)}
L={ # ponto: {esfera:(u,v) lido na planta de z 0}
 'capacho de dentro NO':{2:(3.73,-43.53),4:(2.5,-42.55)},'capacho de dentro SE':{2:(4.37,-42.56),4:(3.15,-41.78)},
 'capacho de fora S-L/soleira':{2:(3.50,-42.52),4:(2.25,-41.67)},
 'poste C da grade':{2:(.55,-45.1),4:(-.75,-44.38)},
 'portaozinho N':{2:(-5.98,-44.15),4:(-7.12,-43.47),5:(-6.65,-43.9)},'portaozinho S':{2:(-5.98,-43.03),4:(-7.12,-42.38),5:(-6.62,-42.8)},
 'poste A':{4:(-7.15,-44.45),5:(-7.25,-45.12)},'poste -10':{5:(-9.85,-45.15),4:(-10.4,-44.7)},
 **{'pe do banco %d'%k:{4:a,5:b} for k,(a,b) in enumerate(zip([(-14.2,-40.33),(-12.88,-40.32),(-11.75,-40.30),(-10.59,-40.27),(-9.29,-40.25),(-8.12,-40.2)],[(-14.02,-40.47),(-12.73,-40.46),(-11.57,-40.46),(-10.35,-40.47),(-9.04,-40.47),(-7.8,-40.46)]))}}
def ray(e,p):u,v,h,z=P0[e];a=geo.az_el_de(p[0],p[1],0.,u,v,h,z);return float(a[0]),float(a[1])
OB=[(k,e,*ray(e,p)) for k,o in L.items() for e,p in o.items()];K=list(L)
SA,SE=.35,.6
def aj(zliv,fora=(),amarra=None,fix=None):
    ob=[o for o in OB if o[0] not in fora];ks=[k for k in K if k not in fora]
    def f(x):
        p4,p5=x[:4],x[4:8];Q=x[8:].reshape(-1,2);r=[]
        for k,e,a,el in ob:
            u,v,h,z=P0[2] if e==2 else p4 if e==4 else p5;q=Q[ks.index(k)];A=geo.az_el_de(q[0],q[1],0.,u,v,h,z);r+=[((float(A[0])-a+180)%360-180)*np.cos(np.radians(el))/SA,(float(A[1])-el)/SE]
        r+=[(p4[3]-1.8)/zliv,(p5[3]-1.75)/zliv]
        b=[Q[i][1] for i,k in enumerate(ks) if 'banco' in k];r+=list((np.array(b)-np.mean(b))/.03) if b else []
        return np.array(r)
    x0=np.r_[-3.8,-43.1,267,1.8,-15.8,-42.2,84.,1.75,np.array([[L[k][4][0]+1.2,L[k][4][1]-.7] if 4 in L[k] else L[k][2] for k in ks]).ravel()]
    s=least_squares(f,x0,x_scale='jac');C=np.sqrt(np.diag(np.linalg.pinv(s.jac.T@s.jac)));n=len(s.fun)-len(s.x);return s,C,ks,ob,n
for nm,kw in (('altura livre (0,08)',dict(zliv=.08)),('altura presa (0,02)',dict(zliv=.02)),('sem o portaozinho',dict(zliv=.08,fora=('portaozinho N','portaozinho S'))),('sem os capachos',dict(zliv=.08,fora=('capacho de dentro NO','capacho de dentro SE','capacho de fora S-L/soleira')))):
    s,C,ks,ob,n=aj(**kw);x=s.x;k=max(1,(2*s.cost/max(n,1))**.5)
    print(f'{nm}: qui²/gl {2*s.cost:.1f}/{n}');print('   4: '+'  '.join('%.2f±%.2f'%(a,b*k) for a,b in zip(x[:4],C[:4])),'\n   5: '+'  '.join('%.2f±%.2f'%(a,b*k) for a,b in zip(x[4:8],C[4:8])),' desloc. da 5: %.2f %.2f'%(x[4]-P0[5][0],x[5]-P0[5][1]))
    if nm.startswith('altura livre'):
        for i,q in enumerate(ks):print('      ',q,x[8+2*i:10+2*i].round(2),[(e,float(np.round(r1*SA,2)),float(np.round(r2*SE,2))) for (kk,e,_,_),r1,r2 in zip(ob,s.fun[0:2*len(ob):2],s.fun[1:2*len(ob):2]) if kk==q])

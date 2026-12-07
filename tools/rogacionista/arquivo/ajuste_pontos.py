# Ajuste conjunto de pontos lidos à mão nas fotos e das poses das esferas. Uso: ajuste_pontos.py O observacoes.csv saida.json
import csv,json,math,sys,numpy as np
from scipy.optimize import least_squares
sys.path.insert(0,sys.argv[1]+'/an');from comum import *
O,CSV,SAI=sys.argv[1:4];B=Base(O);ob=list(csv.DictReader(open(CSV)));a=math.radians(AX);ux,uy=math.sin(a),math.cos(a);vx,vy=math.cos(a),-math.sin(a)
esf=sorted({int(o['esfera']) for o in ob});pts=sorted({o['ponto'] for o in ob});ie={e:i for i,e in enumerate(esf)};ip={p:i for i,p in enumerate(pts)};ne,np_=len(esf),len(pts)
p0=[]
for e in esf:
    p=B.PF[B.o[e]];p0+= [p['x']*ux+p['y']*uy,p['x']*vx+p['y']*vy,p['h']]
p0=np.array(p0);Zc=np.array([B.zcam(B.o[e]) for e in esf])
# partida dos pontos: média de interseções grosseiras
x0=np.zeros(np_*3);
for pn in pts:
    O_=[o for o in ob if o['ponto']==pn];A=np.zeros((2,2));b=np.zeros(2)
    for o in O_:
        i=ie[int(o['esfera'])];th=math.radians(p0[3*i+2]+float(o['az'])-AX);d=np.array([math.cos(th),math.sin(th)]);Q=np.eye(2)-np.outer(d,d);A+=Q;b+=Q@p0[3*i:3*i+2]
    s=np.linalg.solve(A+1e-3*np.eye(2),b);x0[3*ip[pn]:3*ip[pn]+2]=s;x0[3*ip[pn]+2]=0. if O_[0]['contato']=='piso' else 3.
def res(q,ret=False):
    S=q[:3*ne].reshape(-1,3);X=q[3*ne:].reshape(-1,3);r=[];L=[]
    for o in ob:
        i=ie[int(o['esfera'])];j=ip[o['ponto']];du,dv=X[j,0]-S[i,0],X[j,1]-S[i,1];brg=math.degrees(math.atan2(dv,du))+AX;az=(brg-S[i,2]+180)%360-180;e=((az-float(o['az'])+180)%360)-180;r.append(e/.5);ee=None
        if o['el']:
            hz=math.hypot(du,dv);el=math.degrees(math.atan2(X[j,2]-Zc[i],hz));ee=el-float(o['el']);r.append(ee/.5)
        L.append((o['ponto'],int(o['esfera']),round(e,2),None if ee is None else round(ee,2)))
    for o in ob:
        if o['contato']=='piso':r.append(X[ip[o['ponto']],2]/.02)
    r+=list((S[:,:2]-p0.reshape(-1,3)[:,:2]).ravel()/15.);r+=list(((S[:,2]-p0.reshape(-1,3)[:,2]+180)%360-180)/60.)
    return (np.array(r),L) if ret else np.array(r)
sol=least_squares(res,np.r_[p0,x0],loss='soft_l1',f_scale=1.,max_nfev=300);r,L=res(sol.x,True);S=sol.x[:3*ne].reshape(-1,3);X=sol.x[3*ne:].reshape(-1,3)
ea=np.array([abs(l[2]) for l in L]);ee=np.array([abs(l[3]) for l in L if l[3] is not None]);print('obs',len(L),'erro azimute: mediano',round(float(np.median(ea)),2),'° máx',round(float(ea.max()),2),'; elevação: mediano',round(float(np.median(ee)),2),'° máx',round(float(ee.max()),2))
print('piores:',sorted(L,key=lambda l:-abs(l[2]))[:6])
print('pontos (u,v,z):');[print(' ',p,*(round(float(x),2) for x in X[ip[p]])) for p in pts]
print('esferas (u,v,rumo) e mudança contra a pose atual:')
for e in esf:
    i=ie[e];d=S[i]-p0[3*i:3*i+3];print(' ',e,B.cat[B.o[e]]['amb'][:12],*(round(float(x),2) for x in S[i]),'| Δ',round(float(math.hypot(d[0],d[1])),2),'m',round(float((d[2]+180)%360-180),1),'°')
json.dump(dict(pontos={p:[float(x) for x in X[ip[p]]] for p in pts},esferas={str(e):[float(x) for x in S[ie[e]]] for e in esf},residuos=L),open(SAI,'w'))

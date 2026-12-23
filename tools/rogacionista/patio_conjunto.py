# Ajuste único do pátio (23/12/2026): pedestais e colunas (leituras de pedestais_conjunto.py) + pilares P1 a P3 (leituras de pilares_patio.py), com as poses livres. Uso: patio_conjunto.py
import numpy as np,geo,sys,io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    sys.argv=sys.argv[:1];import pedestais_conjunto as pc,pilares_patio as pp
from scipy.optimize import least_squares
ES=pc.ES;n=3+4*len(ES)
def res(x,rot=False):
    a=pc.res(x[:n],rot);pp.PO={e:tuple(x[3+4*ES.index(e):7+4*ES.index(e)]) for e in (13,15,16)};b=pp.res(x[n:],rot);return (a,b) if rot else np.r_[a,b]
x0=[.69,.43,.3]
for e in ES:x0+=[*pc.P0[e][:3],1.8 if e<40 else 5.2]
x0+=[9.2,4.2,-.7,.5,.3,-4.1];x0=np.array(x0);s=least_squares(res,x0,loss='soft_l1',x_scale=np.maximum(np.abs(x0)*.01,.01));k=max(1,np.sqrt(2*s.cost/(len(s.fun)-len(x0))));sd=np.sqrt(np.diag(np.linalg.pinv(s.jac.T@s.jac)))*k;x=s.x
print(f'pedestal: lado {2*x[0]:.3f} ± {2*sd[0]:.3f}, altura {x[1]:.3f} ± {sd[1]:.3f}; coluna: diâmetro {2*x[2]:.3f} ± {2*sd[2]:.3f}; {len(s.fun)} equações, custo {s.cost:.0f}')
for i,e in enumerate(ES):
    q=x[3+4*i:7+4*i];d=q[:3]-np.array(pc.P0[e][:3]);print(f'  {e}: u {q[0]:.2f} ({d[0]:+.2f}) v {q[1]:.2f} ({d[1]:+.2f}) rumo {q[2]:.1f} ({d[2]:+.1f}) câmera {q[3]:.3f} ± {sd[6+4*i]:.3f}')
for m,v,e in zip(('u P1','u P2','u P3','largura','profundidade','face norte v'),x[n:],sd[n:]):print(f'  {m:13s} {v:7.3f} ± {e:.3f}')
a,b=res(x,True);print('resíduo rms: pedestais %.2f°, pilares %.2f°'%(np.sqrt(np.mean([k**2 for l in a for k in l[4]])),np.sqrt(np.mean([float(k)**2 for l in b for k in np.atleast_1d(l[2])]))));[print('   ',l) for l in b]

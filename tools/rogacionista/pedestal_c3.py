# Pedestal da coluna C3 (menor que os outros quatro medidos), pelas esferas 8, 9 e 10 (23/12/2026). Mesmo método do pedestais_conjunto.py. Uso: pedestal_c3.py
import numpy as np,sys,io,contextlib
with contextlib.redirect_stdout(io.StringIO()):sys.argv=sys.argv[:1];import pedestais_conjunto as pc
from scipy.optimize import least_squares
pc.L=[];Q=pc.Q
pc.L+=Q(10,'C3',-175,-145,-32,-10,0,0,{0:(207,211),1:(277,278),2:(469,253)},{0:(205,174),1:(275,243),2:(467,212)},(260,404,60))
pc.L+=Q(9,'C3',-172,-134,-38,-8,0,0,{0:(219,215),1:(280,266),2:(447,240)},{0:(217,185),1:(280,237),2:(448,209)},(267,392,100))
pc.L+=[(8,'C3','k',s,(76+24*(x-640)/640,-9.)) for s,x in ((-1,863),(1,975))]
pc.L=[(e,c,t,q)+pc.niv(e,*p) for e,c,t,q,p in pc.L];pc.ES=[8,9,10];pc.P0={e:pc.geo.pose(e) for e in pc.ES}
x0=[.5,.2,.3]
for e in pc.ES:x0+=[*pc.P0[e][:3],1.8]
s=least_squares(pc.res,x0,loss='soft_l1',x_scale=np.maximum(np.abs(x0)*.01,.01));k=max(1,np.sqrt(2*s.cost/(len(s.fun)-len(x0))));sd=np.sqrt(np.diag(np.linalg.pinv(s.jac.T@s.jac)))*k
print(f'C3: lado {2*s.x[0]:.3f} ± {2*sd[0]:.3f}; altura {s.x[1]:.3f} ± {sd[1]:.3f}; diâmetro {2*s.x[2]:.3f} ± {2*sd[2]:.3f}')
for i,e in enumerate(pc.ES):print(f'  {e}: desvio da pose',(s.x[3+4*i:6+4*i]-np.array(pc.P0[e][:3])).round(2),f'câmera sobre esse piso {s.x[6+4*i]:.3f} ± {sd[6+4*i]:.3f}' if e!=8 else '(só os lados da coluna)')
print('resíduo rms %.2f°'%np.sqrt(np.mean([k_**2 for l in pc.res(s.x,True) for k_ in l[4]])))

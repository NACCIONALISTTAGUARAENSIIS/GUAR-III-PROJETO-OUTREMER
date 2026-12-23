# Escala do pátio pela distância entre as duas calhas do telhado grande: por dentro (6 esferas, em unidades do pátio) contra a foto aérea de 2016 (metros) (23/12/2026). Uso: calhas_patio.py
# Leitura por dentro: teto retificado num plano horizontal, x=(u−u0)/(z−z0); a faixa cinza da calha lida em duas fatias por esfera. Poses e alturas de câmera de patio_conjunto.py, com folga igual à incerteza delas.
import numpy as np
from scipy.optimize import least_squares
X={(12,'E'):(-.0632,-.0600),(13,'W'):(-.8138,-.8130),(13,'E'):(.9161,.9153),(10,'E'):(.2332,.2348),(43,'W'):(-.5933,-.5901),(45,'W'):(.4426,.4394),(44,'E'):(-.4934,-.4926)}
U={12:(12.23,.03),13:(3.74,.02),10:(9.59,.06),43:(-.09,.05),45:(-5.44,.05),44:(14.15,.08)};Z={12:(1.90,.03),13:(1.80,.015),10:(1.80,.05),43:(5.17,.06),45:(5.195,.04),44:(5.20,.05)};ES=sorted(U)
AER=(15.127,.01)  # largura entre os centros das calhas na foto de 2016 (10 cm), 4 faixas: 15,112 a 15,135
def aj(fora=()):
    K=[k for k in X if k not in fora and k[0] not in fora]
    def res(p):
        W,E,zg=p[:3];d=dict(zip(ES,p[3:9]));dz=dict(zip(ES,p[9:]));r=[d[e]/U[e][1] for e in ES]+[dz[e]/Z[e][1] for e in ES]
        for k in K:r.append((((W if k[1]=='W' else E)-U[k[0]][0]-d[k[0]])/(zg-Z[k[0]][0]-dz[k[0]])-np.mean(X[k]))/.004)
        return np.array(r)
    s=least_squares(res,[-3.2,11.7,10.5]+[0]*12);C=np.linalg.pinv(s.jac.T@s.jac)*max(1,2*s.cost/max(1,len(K)-3));J=np.zeros(15);J[:2]=-1,1;return s.x,float(J@s.x),float(np.sqrt(J@C@J)),s.cost
x,w,dw,c=aj();print(f'calhas em u {x[0]:.3f} e {x[1]:.3f}, a {x[2]:.2f} m; largura {w:.3f} ± {dw:.3f} (unidades do pátio); custo {c:.2f}')
for f in ES:
    try:print(f'   sem a {f}: {aj((f,))[1]:.3f}')
    except Exception as e:print(f,e)
for n,h in (('sem correção de altura',0.),('telhado 10 m mais perto de um avião a 1 667 m (10 cm por pixel)',.006)):
    a=AER[0]/(1+h);print(f'{n}: escala {a/w:.4f} ± {a/w*dw/w:.4f} → câmera do pátio {1.80*a/w:.3f} m')

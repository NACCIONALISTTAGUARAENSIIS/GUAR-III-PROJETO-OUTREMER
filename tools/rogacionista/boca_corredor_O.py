# Boca oeste do corredor de cima (24/12/2026): quinas das duas paredes e conduíte da parede sul, lidos na 47 e na 48 (poses do pátio), e quina leste da parede norte também na 12, 13 e 45. Uso: boca_corredor_O.py
# Depois põe a 49 e a 17 nas mesmas quinas, só com a posição livre, para medir quanto o bloco oeste está afastado do pátio. Saída: pontos com desvio, resíduos em graus, deslocamento da 49 e, no fim, onde cada esfera sozinha põe cada quina no plano da parede
# Rodar com BLOCO_O_DU=0 no ambiente: as leituras são do quadro de antes do deslocamento do bloco oeste
import numpy as np,geo
from scipy.optimize import least_squares
# az e el lidos em recortes JÁ NIVELADOS (graus): não passar por geo.foto_para_nivel. Até 24/12/2026 passavam, e o deslocamento da 49 saía 1,51 em vez de 1,49 m
OBS=dict(SO=dict([(47,(84.5,4.)),(48,(156.5,5.))]),NO=dict([(47,(97.4,4.)),(48,(185.5,5.))]),COND=dict([(47,(83.9,3.)),(48,(152.25,5.))]),NL=dict([(47,(99.56,4.)),(48,(213.4,5.)),(12,(-20.3,14.)),(13,(137.4,19.)),(45,(101.2,8.))]))
O49=dict(SO=(77.,10.),NO=(-17.,30.),COND=(55.,10.))
def rumo(e,az,el,h=None):
    d=np.ravel(geo.direcao(az,el,geo.pose(e)[2] if h is None else h));return np.degrees(np.arctan2(d[1],d[0]))
dif=lambda a,b:(a-b+180)%360-180
K=list(OBS);E=sorted({e for o in OBS.values() for e in o});PS={e:geo.pose(e) for e in E};R=[(k,e,rumo(e,*a)) for k in K for e,a in OBS[k].items()]
VS_=-.31  # face da parede sul do andar de cima (gerador)
sP,sH,sA=.05,.15,.15  # folga da posição (m), do rumo (graus) e da leitura (graus)
def des(x):return {k:x[2*i:2*i+2] for i,k in enumerate(K)},{e:x[2*len(K)+3*i:2*len(K)+3*i+3] for i,e in enumerate(E)}
def res(x):
    p,q=des(x);r=[dif(np.degrees(np.arctan2(p[k][1]-PS[e][1]-q[e][1],p[k][0]-PS[e][0]-q[e][0]))+q[e][2],a)/sA for k,e,a in R]
    return np.array(r+[v for e in E for v in (q[e][0]/sP,q[e][1]/sP,q[e][2]/sH)]+[(p['SO'][1]-VS_)/.05,(p['COND'][1]-VS_)/.05,(p['NO'][1]-p['NL'][1])/.05])  # cada quina do fundo no plano da própria parede
s=least_squares(res,np.r_[-13.,-.3,-13.,-4.2,-12.,-.3,-7.15,-4.3,np.zeros(3*len(E))]);C=np.sqrt(np.diag(np.linalg.pinv(s.jac.T@s.jac)));p,q=des(s.x)
for i,k in enumerate(K):print('%-5s u %.2f ± %.2f  v %.2f ± %.2f'%(k,p[k][0],C[2*i],p[k][1],C[2*i+1]))
print('custo %.1f'%s.cost,'resíduos (graus)',[(k,e,round(float(v*sA),2)) for (k,e,_),v in zip(R,s.fun)]);print('ajuste das poses',{e:q[e].round(2).tolist() for e in E})
u,v,h=geo.pose(49)[:3];A=np.zeros((2,2));b=np.zeros(2)
for k,a in O49.items():
    t=np.radians(rumo(49,*a));n=np.array([-np.sin(t),np.cos(t)]);A+=np.outer(n,n);b+=n*(n@p[k])
c=np.linalg.solve(A,b);print('49 nas mesmas quinas: u %.2f v %.2f (pose atual %.2f %.2f): deslocamento %.2f %.2f'%(*c,u,v,c[0]-u,c[1]-v))
for k,V in (('SO',VS_),('COND',VS_),('NO',-4.19)):
    for e,a in [(e,OBS[k][e]) for e in (47,48)]+[(49,O49[k])]:
        x,y=geo.pose(e)[:2];g=lambda d:x+(V-y)/np.tan(np.radians(rumo(e,*a)+d));w=sorted((g(-.25),g(.25)));print('%-5s só pela %d: u %.2f (com 0,25 grau de erro, de %.2f a %.2f)'%(k,e,g(0),*w))

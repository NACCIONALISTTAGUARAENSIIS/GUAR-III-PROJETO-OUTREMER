# Ajuste conjunto das esferas 17, 22, 26, 28 e 32 (passagem e corredor oeste), com a altura da câmera como incógnita (22/12/2026).
# Fontes: pontos comuns 17/22/26 (passagem_oeste_pontos.csv, altura livre); peças da parede oeste comuns 26/28/31/32 (corredor_comuns.csv); manchas do piso 26 × 28 e
# 28 × 32 (corr_piso.py: a diferença de posição é proporcional à altura da câmera); passo dos azulejos (passo_azulejo.py); degrau da plataforma (26).
# Âncoras: 17 em v (rampa, faixa do chão, 48 e 49) e 31 (grade do ginásio). A escala H/1,75 é uma só para as cinco.
# Níveis de piso livres, com z = 0 na faixa vermelha sob a 17: a 17 e a 22 estão EM CIMA da faixa, que é um rebaixo da plataforma (a 22 a 0,8 m da grelha);
# a 26, a 28 e a 32 estão no corredor, no nível da base do degrau sul (lida na 26, na vertical do topo).
# Uso: ajuste_passagem_oeste.py [--sem azulejo|piso|ancora17|ancora31|nivel|plano|portao|mural,...] [--k valor] [-v]
import sys,csv,numpy as np,geo
from scipy.optimize import least_squares
A_=sys.argv[1:];SEM=A_[A_.index('--sem')+1].split(',') if '--sem' in A_ else [];KF=float(A_[A_.index('--k')+1]) if '--k' in A_ else None
D='data/rogacionista/';E=(17,22,26,28,32);Q0={e:geo.pose(e) for e in E+(31,)}
# poses de partida fixas (as do commit d1a2134), para o resultado não depender do que estiver gravado
Q0.update({17:(-16.3,-1.95,86.26,1.75),22:(-16.53,9.8,254.,1.75),26:(-17.47,20.8,264.,1.75),28:(-17.55,29.42,169.5,1.75),32:(-16.45,33.2,173.5,1.75)})
def nivel(e,a,q):x,y=geo.foto_para_nivel(np.array([float(a)]),np.array([float(q)]),*geo.inclinacao(e));return float(x[0]),float(y[0])
nomes=[];ob=[];muro=[];ix={}
for r in csv.DictReader(open(D+'passagem_oeste_pontos.csv')):
    i=len(nomes);nomes.append(r['ponto'])
    for e in (17,22,26):
        if r[f'{e}az']:ob.append((i,e,*nivel(e,r[f'{e}az'],r[f'{e}el']),.1))
    ix[r['ponto']]=i
L={}
for r in csv.DictReader(open(D+'corredor_comuns.csv')):L.setdefault(r['peca'],[]).append(r)
for p,R in L.items():
    R=[r for r in R if int(r['esfera']) in E+(31,)]
    if len(R)<2 or ('mural' in SEM and 'mural' in p):continue
    i=len(nomes);nomes.append(p);muro.append(i)
    for r in R:e=int(r['esfera']);ob.append((i,e,*nivel(e,r['az_foto'],r['el_foto']),.25 if e==31 else .2))
n=len(nomes);I=np.array([o[0] for o in ob]);Ei=np.array([o[1] for o in ob]);Az,El,Sg=(np.array([o[k] for o in ob]) for k in (2,3,4))
# x: k, nível do corredor, uw (face da parede oeste), depois por esfera du dv dh dz tx ty, depois os pontos
NP=3+6*len(E)
def poses(x):
    k=x[0];P={31:(*Q0[31][:3],1.75-0.,0.,0.)}
    for j,e in enumerate(E):
        c=x[3+6*j:9+6*j];P[e]=(Q0[e][0]+c[0],Q0[e][1]+c[1],Q0[e][2]+c[2],1.75*k+c[3]+(0 if e in(17,22) else x[1]),c[4],c[5])
    return P
def res(x,det=False):
    P=poses(x);X=x[NP:].reshape(-1,3);q=np.array([P[e] for e in Ei]);d=X[I]-q[:,[0,1,3]];th=np.arctan2(d[:,1],d[:,0]);az=(np.degrees(th)+geo.AX-q[:,2]+180)%360-180
    el=np.degrees(np.arctan2(d[:,2],np.hypot(d[:,0],d[:,1])))+q[:,4]*np.cos(th)+q[:,5]*np.sin(th);ra=((az-Az+180)%360-180)*np.cos(np.radians(El));re=el-El
    re=np.where(Ei==31,re*.1,re)  # a 31 está noutro nível de piso, não ligado: a elevação dela quase não conta
    if det:return ra,re
    k=x[0];r=[ra/Sg,re/Sg,(X[muro,0]-x[2])/.03]
    c=x[3:NP].reshape(-1,6);r+=[c[:,0]/.12,c[:,2]/.8,c[[0,2,3,4],3]/.02,[c[1,3]/.5,x[1]/.5],c[:,4]/.3,c[:,5]/.3]
    r+=[c[:1,1]/(.18 if 'ancora17' not in SEM else 50),c[1:,1]/20.]
    if 'plano' not in SEM:r+=[[(x[1]+.03)/.05,c[1,3]/.05]]  # a plataforma está 0,11 m acima do piso na ponta norte (17) e 0,146 na sul (26): plana, põe o corredor em -0,03
    if 'azulejo' not in SEM:r+=[[(k-1.063)/.014]]  # passo aparente 0,1486 a 1,75 m; azulejo de 15,5 cm com junta de 2 a 5 mm (0,158 ± 0,002). Com o de 15 cm seria 1,02, e as âncoras não fecham por 1,85 ± 0,45 m
    if 'portao' not in SEM:r+=[[(k-1.063)/.025]]  # portão a leste da 17: 2,66 m por ela e 2,67 pela 15 (pátio, 1,75 m provado pelos pedestais); a 17 está 0,11 m abaixo do piso dele
    if 'nivel' not in SEM:r+=[[(c[1,3]-X[[ix[g] for g in ('grelha SL','grelha NL','grelha SO','grelha NO')],2].mean())/.02,(X[ix['faixa fim S canto L'],2]-x[1])/.015,(X[ix['faixa fim S canto O'],2]-x[1])/.015,(X[ix['degrau O quina base'],2]-x[1])/.02,(X[ix['degrau O quina base'],0]-X[ix['degrau O quina topo'],0])/.01,(X[ix['degrau O quina base'],1]-X[ix['degrau O quina topo'],1])/.01]]
    if 'piso' not in SEM:r+=[[(P[28][1]-P[26][1]-8.62*k)/.05,(P[32][1]-P[28][1]-3.78*k)/.04]]
    if KF:r+=[[(k-KF)/1e-4]]
    if 'ancora31' in SEM:pass
    return np.concatenate([np.ravel(a) for a in r])
if 'ancora31' in SEM:
    m=Ei!=31;ob=[o for o in ob if o[1]!=31];I,Ei,Az,El,Sg=I[m],Ei[m],Az[m],El[m],Sg[m]
x0=np.zeros(NP+3*n);x0[:3]=1.02,0.,-19.5
for i in range(n):
    M=np.zeros((3,3));b=np.zeros(3)
    for j,e,a,q,_ in ob:
        if j==i:Q=Q0[e];d=geo.direcao(np.array([a]),np.array([q]),Q[2]).reshape(-1,3)[0];N=np.eye(3)-np.outer(d,d);M+=N;b+=N@np.array([Q[0],Q[1],1.75])
    x0[NP+3*i:NP+3*i+3]=np.linalg.solve(M+1e-4*np.eye(3),b+1e-4*np.array([-17.,10.,1.]))
s=least_squares(res,x0,loss='soft_l1',max_nfev=600);sd=np.sqrt(np.diag(np.linalg.pinv(s.jac.T@s.jac)));P=poses(s.x);X=s.x[NP:].reshape(-1,3)
print(f'sem {SEM} | custo {s.cost:.1f} | k {s.x[0]:.3f} ± {sd[0]:.3f} (câmera a {1.75*s.x[0]:.3f} m) | nível do corredor {s.x[1]:+.3f} ± {sd[1]:.3f} | parede oeste u {s.x[2]:.2f}')
for j,e in enumerate(E):c=s.x[3+6*j:9+6*j];g=sd[3+6*j:9+6*j];print(f'  {e}: u {P[e][0]:.2f} v {P[e][1]:.2f} h {P[e][2]:.2f}  | dv {c[1]:+.2f} ± {g[1]:.2f}, du {c[0]:+.2f} ± {g[0]:.2f}, dh {c[2]:+.2f} ± {g[2]:.2f}, dz {c[3]:+.3f}, tilt {c[4]:+.2f} {c[5]:+.2f}')
if '-v' in A_:
    ra,re=res(s.x,True)
    for i,nm in enumerate(nomes):print('  %-32s'%nm,'u %.2f v %.2f z %.2f ± %.2f %.2f %.2f'%(*X[i],*sd[NP+3*i:NP+3*i+3]),' '.join('%d:(%+.2f,%+.2f)'%(Ei[j],ra[j],re[j]) for j in np.where(I==i)[0]))

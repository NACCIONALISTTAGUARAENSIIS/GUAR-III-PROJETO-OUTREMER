# Ajuste conjunto das esferas 48, 49 e 17 (21/12/2026): 30 passos de faixas antiderrapantes da passarela, guarda-corpo oeste visto pelas duas, faixa vermelha do chão e cantos comuns com a 17. Uso: pose_conjunta_48_49.py
# Saída: poses, passo e declividade das faixas, cota do piso na última faixa (patamar oeste) e resíduos por grupo, em unidades do erro suposto
# 23/12/2026, **corrige a contagem (eram 35 passos)**: a 49 vê 25 faixas a leste, 4 a oeste e esconde 2 sob o tripé, e a de cima (el −9,3°) é a última antes do piso plano; na 48 a última é a de el −13,94° (nº 30), e a linha
# escura em −12,85°, lida como nº 35, é a borda da mancha de sol no patamar. A distância da 48 ao bloco oeste entra livre: era ela, presa ao pátio, que sustentava a contagem errada (custo 50 com 30 passos e u48 preso; 16 com 35).
# Câmera da 48 a 1,80 m (ajuste do pátio)
import numpy as np,geo,sys
NF=30;LIVRE=float(sys.argv[1]) if len(sys.argv)>1 else 3.  # folga de u48, em metros (0.04 = presa ao pátio)
from scipy.optimize import least_squares
FF=geo.FF
def niv(e,a,el):
    x,y=geo.foto_para_nivel(np.array([a],float),np.array([el],float),*geo.inclinacao(e));return float(np.ravel(x)[0]),float(np.ravel(y)[0])
def dirv(az,el,h):return np.ravel(geo.direcao(np.array([az]),np.array([el]),h))
E48=[-49.4,-45.1,-41.2,-38.22,-35.45,-33.18,-31.13,-29.41,-27.83,-26.5,-25.23,-24.16,-23.14,-22.3,-21.46,-20.75,-20.07,-19.45,-18.9,-18.38,-17.9,-17.45,-17.01,-16.63,-16.26,-15.92,-15.61,-15.33,-15.03,-14.78,-14.55]
W49=[-55.3,-61.35,-67.75,-76.1];L49=[-78.6,-69.4,-61.5,-54.05,-47.85,-42.1,-37.6,-33.45,-30.1,-27.04,-24.63,-22.28,-20.42,-18.70,-17.30,-15.91,-14.79,-13.70,-12.74,-11.82,-11.03,-10.27,-9.65,-8.98,-8.49]
O48=[(k,niv(48,179.,e)) for k,e in enumerate(E48)]
O49=[(NF-j,niv(49,-177.5,e)) for j,e in enumerate(W49)]+[(NF-6-i,niv(49,9.5,e)) for i,e in enumerate(L49)]
G=[(-2.35,4.3),(-2.9,1.7),(-4.02,-2.4),(-5.07,-6.6),(-6.1,-10.75),(-7.2,-15.),(-8.8,-21.4),(-10.85,-28.7)];G=[(niv(48,177.5,a),niv(49,180.,b)) for a,b in G]
R1=[niv(49,a,e) for a,e in ((-76.6,-28.4),(-74.1,-39.8),(-73.2,-44.5))];R2=[niv(49,a,e) for a,e in ((-87.9,-28.4),(-92.2,-40.3))]
S1=[niv(17,a,e) for a,e in ((-87,-15.7),(-88.5,-12))];S2=[niv(17,a,e) for a,e in ((-103,-15.7),(-101.2,-13),(-99.8,-11.1),(-97.75,-8.4))]
C=[((-103.9,-39.7),(-109.25,2.2)),((-100.2,-37.6),(-105.75,.5)),((-95.0,-32.2),(-102.8,-1.)),((-92.1,-27.6),(-101.4,-1.6)),((-89.6,-21.2),(-99.6,-.6)),((-91.6,-22.4),(-100.9,.5))];C=[(niv(49,*a),niv(17,*b)) for a,b in C]
PO=(niv(49,153.5,9.7),niv(48,174.6,-2.4))
N=['u49','v49','h49','c49','u17','v17','h17','U1','U2','u48','v48','h48','c48','p','s','uT','uw','t48','t49'];x0=[-16.1,-3.4,74.,1.75,-16.3,-1.95,86.5,-15.7,-17.42,-5.888,-3.418,83.97,1.75,.279,.084,-7.42,-19.2,0,0]
pri=dict(c49=(1.80,.05),u17=(-16.3,.1),v17=(-1.95,.1),h17=(86.5,1.5),U1=(-15.7,.08),U2=(-17.42,.05),u48=(-5.901,LIVRE),v48=(-3.418,.04),h48=(83.97,.5),c48=(1.80,.01),t48=(0,.15),t49=(0,.3),h49=(74,3))
def res(x,det=False):
    q=dict(zip(N,x[:len(N)]));zg=x[len(N):];fl=lambda u:FF-q['s']*(q['uT']-u);z49=fl(q['u49'])+q['c49'];z48=FF+q['c48'];r={}
    def el(u,z,uc,zc):return np.degrees(np.arctan2(z-zc,abs(u-uc)))
    r['f48']=[(el(q['uT']-q['p']*k,fl(q['uT']-q['p']*k),q['u48'],z48)-o[1]-q['t48'])/(.06 if k<NF+1 else .1) for k,o in O48]
    a=[]
    for k,o in O49:
        u=q['uT']-q['p']*k;sg=1 if u<q['u49'] else -1;a.append((el(u,fl(u),q['u49'],z49)-o[1]-sg*q['t49'])/.25)
    r['f49']=a
    g=[]
    for (o8,o9),z in zip(G,zg):
        for o,uc,zc,t,sg in ((o8,q['u48'],z48,q['t48'],.1),(o9,q['u49'],z49,q['t49'],.3)):
            hx=dirv(o[0],0,q['h48'] if sg==.1 else q['h49']);D=abs((q['uw']-uc)/hx[0]);g.append((np.degrees(np.arctan2(z-zc,D))-o[1]-t)/sg)
    r['guarda']=g
    def chao(o,P):d=dirv(o[0],o[1],P[2]);return P[0]-P[3]/d[2]*d[0]
    P9=(q['u49'],q['v49'],q['h49'],z49);P7=(q['u17'],q['v17'],q['h17'],1.75);P8=(q['u48'],q['v48'],q['h48'],z48)
    r['vermelha']=[(chao(o,P9)-q['U1'])/.08 for o in R1]+[(chao(o,P9)-q['U2']-.0)/.1 for o in R2]+[(chao(o,P7)-q['U1'])/.08 for o in S1]+[(chao(o,P7)-q['U2'])/.1 for o in S2]
    def dist(o1,P1,o2,P2):
        d=dirv(*o1,P1[2]);g_=dirv(*o2,P2[2]);a=np.array([P1[0],P1[1],P1[3]]);b=np.array([P2[0],P2[1],P2[3]]);n=np.cross(d,g_);n/=np.linalg.norm(n);s=np.linalg.solve(np.stack([d,-g_,n],1),b-a);return s[2],a+d*s[0]
    c=[];X=[]
    for a_,b_ in C:h,p=dist(a_,P9,b_,P7);c+=[h/.08,(p[0]-q['U2'])/.12];X.append(p)
    h,p=dist(PO[0],P9,PO[1],P8);c.append(h/.08);X.append(p);r['cantos']=c
    r['prior']=[(q[k]-m)/s_ for k,(m,s_) in pri.items()]
    if det:return r,X,z49,fl
    return np.concatenate([np.array(v) for v in r.values()])
y0=np.array(x0+[4.67,4.55,4.3,4.05,3.8,3.55,3.16,2.66])
s=least_squares(res,y0,loss='soft_l1',x_scale=np.maximum(abs(y0)*.01,.01));Cv=np.linalg.pinv(s.jac.T@s.jac)
for n,v,e in zip(N,s.x,np.sqrt(np.diag(Cv))):print('%-4s %.4f ± %.4f'%(n,v,e))
r,X,z49,fl=res(s.x,True);print('z49 %.3f piso patamar (ultima faixa) u %.3f z %.3f'%(z49,s.x[15]-NF*s.x[13],fl(s.x[15]-NF*s.x[13])));print('guarda z',s.x[len(N):].round(3),'custo %.1f'%s.cost)
for k,v in r.items():print(k,'rms %.2f'%np.sqrt(np.mean(np.square(v))),np.round(v,1))
print(np.round(X,2))

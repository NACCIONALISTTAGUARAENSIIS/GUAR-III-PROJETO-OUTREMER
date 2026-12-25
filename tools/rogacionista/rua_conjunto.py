"""Ajuste conjunto da rua em frente ao colégio, esferas 0, 1 e 3 (24/12/2026, segunda versão).
Incógnitas: plano da rua z = a + c (v + 47,7); correções de cada foto: inclinação e rumo (prior 0,2 grau), planta (prior de 4 cm) e
altura (prior de 3 cm); as retas dos meios-fios, do pé da cerca e da soleira do portão. Poses de partida: geo.pose (frente_conjunto.py).
Leituras feitas nas retificações das fotos no plano provisório R (rua) ou em z = 0 (calçada) e devolvidas a raios antes do ajuste: o
plano provisório não entra no resultado. Zebra: cruzamentos das três divisórias com nove bordas de faixa, pontos físicos vistos pelas
três fotos. A primeira versão usava só a 0 e a 1 e punha a zebra 0,23 m perto demais para a 3.
Uso: PYTHONPATH=tools/rogacionista python tools/rogacionista/rua_conjunto.py
"""
import sys,numpy as np,geo
from scipy.optimize import least_squares
R=lambda u,v:-.148+.0061*(u-6)+.0165*(v+47.7)
# nome, {esfera: (u, v) lido no plano R}
RUA=[(n,{0:a,1:b}) for n,a,b in (('vaga -1 s',(-.98,-51.5),(-1.5,-51.55)),('vaga -1 n',(.72,-47.85),(.35,-47.85)),('vaga -2 s',(-3.48,-51.5),(-4.1,-51.6)),('vaga -2 n',(-1.78,-47.8),(-2.35,-47.8)),('vaga -3 s',(-6.03,-51.45),(-6.9,-51.6)),('vaga -3 n',(-4.35,-47.8),(-5.1,-47.8)),('vaga -4 n',(-6.95,-47.8),(-7.85,-47.8)),
('vaga 1 s',(12.3,-51.45),(12.3,-51.45)),('vaga 1 n',(14.42,-47.85),(14.5,-47.8)),('vaga 2 s',(14.85,-51.4),(14.9,-51.4)),('vaga 2 n',(16.9,-47.85),(16.97,-47.8)),('vaga 3 s',(17.3,-51.45),(17.4,-51.5)),('vaga 3 n',(19.42,-47.82),(19.6,-47.8)),('vaga 4 s',(19.75,-51.35),(20.05,-51.4)),('vaga 4 n',(22,-47.8),(22.3,-47.85)),('vaga 5 n',(24.5,-47.9),(24.8,-48.)),
('paralela 1',(.8,-56.05),(.35,-56.15)),('paralela 2',(5.62,-56.),(5.35,-56.1)),('paralela 3',(10.4,-56.),(10.25,-56.05)),('paralela 4',(15.1,-55.95),(15.05,-56.05)),('paralela 0',(-4.2,-56.1),(-4.8,-56.15)))]
# zebra: por esfera, escala (px/m) e origem da retificação; divisórias (x0,y0,x1,y1) e bordas das faixas (y) junto de cada divisória, em px
ZB={0:(130,-51.9,((412,120,605,550),(865,120,1095,550),(1172,65,1410,525)),((107,150,205,253,303,350,403,450,505),(107,153,205,253,303,352,403,450,502),(108,155,205,252,303,355,404,450,500))),
    1:(130,-51.9,((380,106,602,558),(842,108,1097,558),(1150,62,1412,541)),((106,152,203,252,303,352,400,451,502),(108,157,207,255,306,358,405,456,502),(110,160,210,262,312,365,414,462,508))),
    3:(125,-52.,((355,65,572,515),(812,80,1052,525),(1112,35,1348,482)),((68,117,170,218,270,315,368,415,465),(83,130,180,228,278,330,373,422,472),(85,138,186,235,285,340,385,435,482)))}
for i in range(3):
    for j in range(9):
        o={}
        for e,(k,v0,L,Y) in ZB.items():x0,y0,x1,y1=L[i];y=Y[i][j];o[e]=(1+(x0+(x1-x0)*(y-y0)/(y1-y0))/k,v0+y/k)
        RUA.append((f'zebra {i+2} borda {j+1}',o))
CALC=[('placa 1',{0:(13.2,-47.15),1:(13.27,-47.18)}),('placa 2',{0:(16.1,-47.05),1:(16.35,-47.2)})]   # bases na calçada, lidas em z = 0
# retas paralelas a u ou quase: (plano, leituras por esfera, prior da inclinação em planta (média, desvio), prior de v ou None)
RET={'meio-fio norte':('R',{0:[(-12,-47.6),(-6,-47.62),(0,-47.66),(15,-47.86),(19,-47.8),(22,-47.65)],1:[(-10,-47.75),(-4,-47.75),(0,-47.75),(14,-47.73),(18,-47.77),(23,-47.75)]},(-.003,.004),None),   # na 1, a borda que esconde o pé
'meio-fio sul':('R',{0:[(-12,-58.25),(-6,-58.2),(0,-58.12),(5,-58.05),(12,-57.97),(18,-57.92),(23,-57.85)],1:[(2,-58.13),(8,-58.1),(12,-58.07),(16,-57.95),(21,-57.75)]},(-.003,.004),None),
'pé da cerca':(0.,{0:[(14,-45.85),(20,-45.74),(23.5,-45.55)],1:[(14,-45.92),(20,-45.94),(30,-45.98)]},(0.,.002),None),
'soleira do portão':(0.,{1:[(7.2,-45.84),(8.5,-45.84),(10,-45.84)],3:[(7.2,-45.91),(8.5,-45.91),(10,-45.91)]},(0.,.002),(-45.87,.03))}
ES=(0,1,3)
def raios(e,p,z,dI=0.,dB=0.,dh=0.,du=0.,dv=0.,dz=0.):
    u,v,h,zc=geo.pose(e);A=np.arange(-180,180,.05);D=np.asarray(geo.direcao(A,A*0,h)).reshape(-1,3);t=np.unwrap(np.arctan2(D[:,1],D[:,0]));s=1 if t[-1]>t[0] else -1;T=t[::s]
    p=np.array(p,float);q=np.arctan2(p[:,1]-v,p[:,0]-u);q=T[0]+np.mod(q-T[0],2*np.pi);az=np.interp(q,T,A[::s]);el=np.degrees(np.arctan2(z-zc,np.hypot(p[:,0]-u,p[:,1]-v)))
    I,B=geo.inclinacao(e);af,ef=geo.nivel_para_foto(az,el,I,B);a2,e2=geo.foto_para_nivel(af,ef,I+dI,B+dB);return np.array([u+du,v+dv,zc+dz]),np.asarray(geo.direcao(a2,e2,h+dh)).reshape(-1,3)
def proj(rd,a,b,c):
    o,d=rd;t=(a+b*(o[0]-6)+c*(o[1]+47.7)-o[2])/(d[:,2]-b*d[:,0]-c*d[:,1]);return o[:2]+t[:,None]*d[:,:2]
Rz=lambda p:R(np.array(p,float)[:,0],np.array(p,float)[:,1])
def corr(x):return {e:dict(zip(('dI','dB','dh','du','dv','dz'),x[2+6*i:8+6*i])) for i,e in enumerate(ES)}
def modelo(x):
    a,c=x[:2];k=corr(x);P={}
    for tipo,L in (('rua',RUA),('calc',CALC)):
        for e in ES:
            I=[i for i,l in enumerate(L) if e in l[1]]
            if not I:continue
            p=[L[i][1][e] for i in I];Q=proj(raios(e,p,Rz(p) if tipo=='rua' else 0.,**k[e]),*((a,0.,c) if tipo=='rua' else (0.,0.,0.)))
            for i,q in zip(I,Q):P.setdefault((tipo,i),{})[e]=q
    G={(n,e):proj(raios(e,p,Rz(p) if pl=='R' else pl,**k[e]),*((a,0.,c) if pl=='R' else (0.,0.,0.))) for n,(pl,o,_,_) in RET.items() for e,p in o.items()}
    return P,G
CAM={e:np.array(geo.pose(e)[:2]) for e in ES}
def sg(e,q):return np.hypot(.02,.005*np.hypot(*(np.atleast_2d(q)-CAM[e]).T))
def medio(o):w={e:1/sg(e,q)[0]**2 for e,q in o.items()};return sum(w[e]*q for e,q in o.items())/sum(w.values())
def res(x,uso=ES):
    P,G=modelo(x);r=[]
    for o in P.values():
        o={e:q for e,q in o.items() if e in uso}
        if len(o)<2:continue
        m=medio(o);r+=[(q-m)/sg(e,q)[0] for e,q in o.items()]
    for i,(n,(_,o,inc,pv)) in enumerate(RET.items()):
        v0,s=x[2+6*len(ES)+2*i:4+6*len(ES)+2*i]
        for e in o:
            if e in uso:q=G[n,e];r.append((q[:,1]-v0-s*(q[:,0]-6))/np.hypot(sg(e,q),.04))
        r.append([(s-inc[0])/inc[1]]);pv and r.append([(v0-pv[0])/pv[1]])
    for e,k in corr(x).items():r.append([k['dI']/.2,k['dB']/.2,k['dh']/.2,k['du']/.04,k['dv']/.04,k['dz']/.03])
    return np.concatenate(r)
X0=np.r_[-.13,.0165,np.zeros(6*len(ES)),[-47.7,0,-58.1,0,-45.9,0,-45.87,0]];XS=np.r_[.1,.01,[.2,.2,.2,.05,.05,.05]*len(ES),[.1,.01]*4]
def ajusta(uso=ES):return least_squares(res,X0,args=(uso,),loss='soft_l1',x_scale=XS)
if __name__=='__main__':
    for uso in (ES,(0,1),(0,3),(1,3)):
        r=ajusta(uso);x=r.x;s=np.sqrt(np.abs(np.diag(np.linalg.pinv(r.jac.T@r.jac))));P,G=modelo(x);d=np.array([q-medio({k:o[k] for k in o if k in uso}) for o in P.values() for e,q in o.items() if e in uso and sum(k in uso for k in o)>1])
        print(f"\nesferas {uso}: custo {r.cost:.1f}; rua no meio-fio {x[0]*100:.1f} ± {s[0]*100:.1f} cm, caimento {x[1]*1000:.1f} ± {s[1]*1000:.1f} mm/m; em v -51: {100*(x[0]+x[1]*-3.3):.1f} cm; no canteiro {100*(x[0]-x[1]*10.38):.1f} cm; resíduo rms u {np.sqrt((d[:,0]**2).mean()):.3f} v {np.sqrt((d[:,1]**2).mean()):.3f} máx {np.abs(d).max():.2f}")
        for e,k in corr(x).items():
            if e in uso:print(f"   {e}: I {k['dI']:+.2f} B {k['dB']:+.2f} rumo {k['dh']:+.2f} grau; planta {k['du']*100:+.0f} {k['dv']*100:+.0f} cm; altura {k['dz']*100:+.1f} cm")
        print('   '+'; '.join(f"{n} v {x[2+6*len(ES)+2*i]:.2f} ± {s[2+6*len(ES)+2*i]:.2f} ({x[3+6*len(ES)+2*i]:+.4f})" for i,n in enumerate(RET)))
        if uso==ES:X=x
    P,G=modelo(X);print('\npontos (três esferas): u, v adotados | desvio de cada esfera')
    for (t,i),o in P.items():
        m=medio(o)
        if t=='calc' or not RUA[i][0].startswith('zebra') or RUA[i][0][-1] in '159':print(f'{(RUA if t=="rua" else CALC)[i][0]:18s} {m[0]:7.2f} {m[1]:7.2f} | '+'  '.join(f'{e}: {q[0]-m[0]:+.2f} {q[1]-m[1]:+.2f}' for e,q in o.items()))

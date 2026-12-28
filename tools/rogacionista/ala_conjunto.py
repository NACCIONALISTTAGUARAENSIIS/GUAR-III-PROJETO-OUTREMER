# Ajuste conjunto do andar de cima (27/12/2026): poses, inclinação e faces de parede das esferas 52 a 59 ao mesmo tempo, sem o modelo.
# uso: ala_conjunto.py v10|v14|v15 [saida.json] [--tripe] [--parede] [--so52] [--so54]      leituras em data/rogacionista/ajuste_ala/leituras_cima.json; resultados em conjunto_*.txt, na mesma pasta
# Cada linha horizontal longa é seguida na foto pelo gradiente (traca); verticais entram pelo azimute; pontos, pela elevação. Mínimos quadrados robustos (soft_l1).
# Escala: janelas do ginásio (W1 a W5, das esferas 29 e 30) e piso de cima. As leituras foram feitas com a inclinação ANTERIOR da foto (A_antes, B_antes em inclinacao.json);
# o ajuste devolve a correção (a, b): B = B_antes + a, A = A_antes − b. σ por reamostragem linear (J'J), escalado pelo s0.
# --tripe: câmera a 1,80 ± 0,01 m do piso, como no térreo; --parede: parede sul do hall no plano da parede norte do ginásio (18,50); --so52, --so54: comprimento do corredor lido por uma só das duas
import sys,json,cv2,numpy as np
from functools import lru_cache
from scipy.optimize import least_squares
import geo
O='/home/ubuntu/rogacionista_trabalho';AJ='data/rogacionista/ajuste_ala/leituras_cima.json';SIG=.12
@lru_cache(None)
def img(e):
    x=json.load(open('data/rogacionista/inclinacao.json')).get(str(e),{});K=json.load(open(f'{O}/rog/ordem_folha.json'))
    return cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg'),((x['A_antes'],x['B_antes']) if 'A_antes' in x else geo.inclinacao(e))
def amostra(e,A,E):
    im,(I,B)=img(e);af,ef=geo.nivel_para_foto(A,E,I,B);x,y=geo.foto_px(af,ef,im.shape[1],im.shape[0])
    return cv2.remap(im,(np.asarray(x)%im.shape[1]).astype('f4'),np.asarray(y).astype('f4'),cv2.INTER_LINEAR).astype(float)
def el(A,n,az):return np.degrees(np.arctan(A*np.cos(np.radians(az-n))))
def traca(e,A,n,az0,az1,j=.5,passo=.5):
    "segue o gradiente mais forte a ±j graus da semente tan(el) = A cos(az-n); devolve só o que fica a 0,25° da reta reajustada"
    az=np.arange(az0,az1+.01,passo);off=np.arange(-j,j+.001,.04);E=el(A,n,az)[None]+off[:,None]
    F=sum(amostra(e,np.broadcast_to(az+d,E.shape),E) for d in (-.15,0,.15))/3;F=cv2.GaussianBlur(F.astype('f4'),(1,7),1.5);m=np.abs(np.gradient(F,axis=0).sum(2))
    k=m.argmax(0);ok=(k>1)&(k<len(off)-2)&(m.max(0)>1.2);y=E[k,np.arange(len(az))]
    if ok.sum()<8:return None
    A,n=least_squares(lambda p:(el(p[0],p[1],az[ok])-y[ok])/.08,(A,n),loss='cauchy').x;b=ok&(abs(el(A,n,az)-y)<.25);return az[b],y[b]
def ajusta(c):
    ES=c['esferas'];Q=c['incognitas'];SE={int(k):v for k,v in c['sigma_esfera'].items()};PN=[f'{k}{e}' for e in ES for k in 'uvhzab']+list(Q);ix={n:i for i,n in enumerate(PN)}
    x0=np.array([x for e in ES for x in (*c['pose_inicial'][str(e)],0,0)]+[Q[k][0] for k in Q],float);OB=[]
    for l in c['linhas']:
        r=traca(l[0],*l[3:])
        if r is None or len(r[0])<6:print('fora:',l);continue
        k=np.linspace(0,len(r[0])-1,min(14,len(r[0]))).astype(int);OB.append((*l[:3],r[0][k],r[1][k]))
    # tudo em vetores de índices: uma avaliação custa microssegundos por leitura
    cam=lambda es:np.array([ix[f'u{e}'] for e in es]);I=lambda ns:np.array([ix[n] for n in ns],int);eu=lambda pl:pl[0] in 'ul' and pl not in('lN','lS') or pl in('mW','mJ')
    n_=[len(o[3]) for o in OB];rep=lambda x:np.repeat(np.array(x),n_);LC,LP,LA=rep(cam([o[0] for o in OB])),rep(I([o[1] for o in OB])),rep(I([o[2] for o in OB]));LU=rep([eu(o[1]) for o in OB]);LZ=np.concatenate([o[3] for o in OB]);LY=np.concatenate([o[4] for o in OB])
    LS=rep([SE.get(o[0],SIG)/np.sqrt(6/len(o[3])) for o in OB]);VT=c['verticais'];VC,VP,VK=cam([v[0] for v in VT]),I([v[4] for v in VT]),I([v[5] for v in VT]);VA=np.array([v[1] for v in VT]);VU=np.array([v[3]=='u' for v in VT]);VW=np.array([v[5][0]=='W' for v in VT])
    PT=c['pontos'];TC,TP,TA=cam([v[0] for v in PT]),I([v[3] for v in PT]),I([v[4] for v in PT]);TZ=np.array([v[1] for v in PT],float);TY=np.array([v[2] for v in PT],float);TU=np.array([v[3][0]=='u' for v in PT],bool)
    pri=[(ix[k],pr,s) for k,(v,pr,s) in Q.items() if pr is not None];QI,QP,QS=(np.array(x) for x in zip(*pri));RA,RB=I([x[0] for x in c['relacoes']]),I([x[1] for x in c['relacoes']]);RO,RS=(np.array([x[i] for x in c['relacoes']]) for i in (2,3));AB=np.array([ix[f'{k}{e}'] for e in ES for k in 'ab'])
    def previsto(p,C,P,A,Z,U):
        "elevação do ponto do plano P à altura A, visto da câmera C (índices de u, v, h, z, a, b seguidos) no azimute Z"
        th=np.radians(Z+p[C+2]-geo.AX);t=np.where(U,(p[P]-p[C])/np.cos(th),(p[P]-p[C+1])/np.sin(th));r=np.radians(Z)
        return np.degrees(np.arctan((p[A]-p[C+3])/np.maximum(t,.05)))+p[C+4]*np.cos(r)+p[C+5]*np.sin(r)
    def partes(p):
        o=p[VK]+np.where(VW,p[ix['dv']],0);du=np.where(VU,p[VP],o)-p[VC];dv=np.where(VU,o,p[VP])-p[VC+1]
        return previsto(p,LC,LP,LA,LZ,LU)-LY,(np.degrees(np.arctan2(dv,du))+geo.AX-p[VC+2]-VA+180)%360-180,(previsto(p,TC,TP,TA,TZ,TU)-TY if len(PT) else np.zeros(0))
    def f(p,det=False):
        l,v,t=partes(p)
        if det:
            k=np.cumsum([0]+n_);D=[(f'{o[0]} {o[1]} {o[2]}',float(np.median(l[i:j])),float(np.abs(l[i:j]).max())) for o,i,j in zip(OB,k,k[1:])]
            return D+[(f'{x[0]} vertical {x[4]} {x[5]}',r,abs(r)) for x,r in zip(VT,v)]+[(f'{x[0]} ponto {x[3]} {x[4]} {x[1]}',r,abs(r)) for x,r in zip(PT,t)]
        return np.concatenate([l/LS,v/.2,t/.12,(p[QI]-QP)/QS,(p[RA]-p[RB]-RO)/RS,p[AB]/.4])
    r=least_squares(f,x0,loss='soft_l1',f_scale=1.5,x_scale='jac',max_nfev=400);p=r.x;s2=max(1,2*r.cost/(len(r.fun)-len(p)));sd=np.sqrt(np.diag(np.linalg.pinv(r.jac.T@r.jac))*s2)
    print('custo',round(r.cost,1),'leituras',len(r.fun),'incógnitas',len(p),'s0',round(s2**.5,2))
    for e in ES:print(e,*[f"{k}={p[ix[f'{k}{e}']]:.3f}±{sd[ix[f'{k}{e}']]:.3f}" for k in 'uvhzab'])
    print(' '.join(f'{k}={p[ix[k]]:.3f}±{sd[ix[k]]:.3f}' for k in Q));print('maiores resíduos em graus (mediana, máximo):')
    for a,b,d in sorted(f(p,True),key=lambda d:-abs(d[1]))[:30]:print('  ',a,round(b,2),round(d,2))
    return dict(zip(PN,map(float,p)))
if __name__=='__main__':
    op=[x for x in sys.argv[1:] if x[:2]=='--'];arg=[x for x in sys.argv[1:] if x[:2]!='--'];c=json.load(open(AJ))[arg[0]]
    if '--tripe' in op:c['relacoes']+=[[f'z{e}','zF',1.80,.01] for e in c['esferas']]
    if '--parede' in op:c['relacoes']+=[['hS','dv',18.5,.03]]
    if '--so52' in op:c['pontos']=[x for x in c['pontos'] if x[0]==52 or x[3][:2] in('sN','sS','yN','yS','PA','PC','PD')]
    if '--so54' in op:c['pontos']=[x for x in c['pontos'] if x[0]==54];c['linhas']=[l for l in c['linhas'] if l[0]!=52 or l[1] not in('uE','uW','uL','B21N','B24N','B27N')];c['verticais']=[v for v in c['verticais'] if v[0]!=52 or v[4] not in('uE','uW','uWa')]
    r=ajusta(c)
    if len(arg)>1:json.dump(r,open(arg[1],'w'))

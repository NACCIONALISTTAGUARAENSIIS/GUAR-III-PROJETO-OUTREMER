# Ajuste único do pátio com 13 esferas (23/12/2026): tudo de patio_conjunto.py (pedestais, bordas de coluna e pilares, 8 esferas) + rumo automático das
# colunas (colunas_rumo.py) + aletas do guarda-corpo (aletas_parapeito.py) + casamento automático das paredes entre pares de esferas
# (paredes_pares.py), com o plano de cada parede livre. Altura da câmera comum: uma no térreo, uma no andar de cima.
# As colunas ficam onde ajuste_patio.json as põe (interseção de rumos de 12 fotos): são elas que fixam a escala e a posição. Nada do GLB entra aqui.
# Uso: patio_conjunto13.py O [saida.json] [--sem=pares,colunas,aletas,pedestais]   (--sem: tira uma fonte, para ver se as outras chegam ao mesmo lugar)
import sys,io,json,contextlib,numpy as np,geo
from scipy.optimize import least_squares
SEM=[q for a in sys.argv if a.startswith('--sem=') for q in a[6:].split(',')];IG=[a[8:] for a in sys.argv if a.startswith('--igual=')];sys.argv=[a for a in sys.argv if not a.startswith('--')];O=sys.argv[1];SAI=sys.argv[2] if len(sys.argv)>2 else None;sys.argv=[sys.argv[0],O]
with contextlib.redirect_stdout(io.StringIO()):
    import aletas_parapeito as al
    sys.argv=[sys.argv[0]];import patio_conjunto as pj
    sys.argv=[sys.argv[0],O];import colunas_rumo as cr
    import paredes_pares as pp
ES=[9,10,12,13,14,15,16,43,44,45,46,47,48];RC={e:cr.le(e) for e in ES};NP=len(pj.x);n8=len(pj.ES)
# x = [z térreo, z cima, (u,v,h) x 13, pedestal 3, pilares 6, (plano, fase, passo) x 3 lados]
iP={e:2+3*i for i,e in enumerate(ES)};kQ=2+3*len(ES);kA=kQ+3+(NP-3-4*n8)
x0=[1.8,5.2]
for e in ES:x0+=list(geo.pose(e)[:3])
x0+=list(pj.x[:3])+list(pj.x[3+4*n8:])
for i,nm in enumerate(al.LN):x0+=list(al.x[3*i:3*i+3])
MA=[m for m in pp.leituras(O) if m[3] in ES and m[5] in ES];WN=list(pp.PAR);kW=len(x0);x0+=[pp.PAR[w][1] for w in WN];x0=np.array(x0);NA=al.n.copy()
mw=np.array([WN.index(m[0]) for m in MA]);mu=np.array([m[1]=='u' for m in MA]);ia=np.array([iP[m[3]] for m in MA]);ib=np.array([iP[m[5]] for m in MA]);aa=np.array([m[4] for m in MA]);ab=np.array([m[6] for m in MA])
IGUAL='S' in IG  # --igual=S: as paredes sul do térreo e do andar de cima no mesmo plano
def pares(x):  # o raio da esfera a fura o plano da parede; o rumo desse ponto visto da b, menos o lido na b
    c=x[kW+np.where((mw==WN.index('S1'))&IGUAL,WN.index('S0'),mw)];ta=np.radians(aa+x[ia+2]-geo.AX);U,V=x[ia],x[ia+1];t=np.where(mu,(c-U)/np.cos(ta),(c-V)/np.sin(ta));X,Y=U+t*np.cos(ta),V+t*np.sin(ta)
    return ((np.degrees(np.arctan2(Y-x[ib+1],X-x[ib]))+geo.AX-x[ib+2]-ab+180)%360-180)/.25
def partes(x,n):
    y=np.zeros(NP);y[:3]=x[kQ:kQ+3];y[3+4*n8:]=x[kQ+3:kA]
    for i,e in enumerate(pj.ES):y[3+4*i:7+4*i]=[*x[iP[e]:iP[e]+3],x[0] if e<40 else x[1]]
    a=pj.res(y)
    b=[]
    for e in ES:
        u,v,h=x[iP[e]:iP[e]+3];z=x[0] if e<40 else x[1]
        for k,q in RC[e].items():b.append(((float(geo.az_el_de(*cr.C[k],z,u,v,h,z)[0])-q[0]+180)%360-180)/.12)
    c=[]
    for o,k in zip(al.OB,n):
        p_,f,s=x[kA+3*al.LN.index(o[0]):kA+3*al.LN.index(o[0])+3];u,v,h=x[iP[o[1]]:iP[o[1]]+3];s_=f+k*s;Q=(p_,s_) if al.LADOS[o[0]][0]=='u' else (s_,p_)
        c.append((((np.degrees(np.arctan2(Q[1]-v,Q[0]-u))+geo.AX-h-o[3])+180)%360-180)/.15)
    d=pares(x);z=lambda q,n:np.asarray(q)*(0. if n in SEM else 1.);return z(a,'pedestais'),z(b,'colunas'),z(c,'aletas'),z(d,'pares')
f=lambda x,n:np.r_[(*[q for q in partes(x,n)],(x[kA+2:kW:3]-1.49)/.02,(x[2:kQ].reshape(-1,3)[:,:2].ravel()-x0[2:kQ].reshape(-1,3)[:,:2].ravel())/.5,(x[kW:]-x0[kW:])/.5,(x[2:kQ].reshape(-1,3)[:,2]-x0[2:kQ].reshape(-1,3)[:,2])/3.)]
if __name__=='__main__':
    n=NA
    for _ in range(4):
        s=least_squares(f,x0,args=(n,),loss='soft_l1',x_scale=np.maximum(np.abs(x0)*.01,.01),max_nfev=60);x=s.x;R=np.abs(np.stack([partes(x,n+q)[2] for q in (-1,0,1)]));m=n+np.argmin(R,0)-1
        if (m==n).all():break
        n=m
    sd=np.sqrt(np.diag(np.linalg.pinv(s.jac.T@s.jac)))*max(1,np.sqrt(2*s.cost/(len(s.fun)-len(x))));a,b,c,d_=partes(x,n)
    print(f'{len(s.fun)} equações, custo {s.cost:.1f}; câmera: térreo {x[0]:.3f} ± {sd[0]:.3f}, andar de cima {x[1]:.3f} ± {sd[1]:.3f}; piso a piso {x[1]-x[0]:.3f}');print('resíduo (em sigmas): pedestais e pilares %.2f, colunas %.2f, aletas %.2f, pares %.2f'%tuple(np.sqrt(np.mean(np.clip(q,-5,5)**2)) for q in (a,b,c,d_)))
    print('pedestal: lado %.3f altura %.3f coluna ø %.3f'%(2*x[kQ],x[kQ+1],2*x[kQ+2]),' pilares',np.round(x[kQ+3:kA],3))
    for i,nm in enumerate(al.LN):print(f'aletas {nm}: plano {x[kA+3*i]:.3f} ± {sd[kA+3*i]:.3f}, {x[kA+3*i+1]:.3f} + {x[kA+3*i+2]:.4f}k  (± {sd[kA+3*i+1]:.3f}; {sd[kA+3*i+2]:.4f})')
    print('paredes:',', '.join(f'{w} {x[kW+i]:.3f} ± {sd[kW+i]:.3f} (suposto {pp.PAR[w][1]})' for i,w in enumerate(WN)),f'; {len(MA)} casamentos')
    P={}
    for e in ES:
        k=iP[e];d=x[k:k+3]-np.array(geo.pose(e)[:3]);P[str(e)]=[round(float(q),3) for q in x[k:k+3]];print(f'  {e}: {P[str(e)]} ± {np.round(sd[k:k+3],3)}   contra o modelo {np.round(d,3)}')
    if SAI:json.dump(P,open(SAI,'w'))

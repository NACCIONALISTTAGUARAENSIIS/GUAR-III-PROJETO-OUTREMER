# Ajuste global das poses das esferas (posição u, v, z e rumo h) pelos casamentos SuperPoint + LightGlue entre pares.
# Resíduo de cada casamento: distância angular do raio da esfera a ao plano epipolar (que contém a linha a→b e o raio da esfera b).
# A inclinação de cada foto (A, B de inclinacao.json, já aplicada na extração) pode variar com prioridade de σ 0,3°
# (dA, dB), inclusive nas âncoras: 0,3° de inclinação a 10 m já movem 5 cm em z e deslocam a solução. Perda robusta (Cauchy) com escala
# decrescente (0,03 → 0,01 → 0,004 rad), para que casamentos errados não puxem a solução.
# Referencial: as esferas âncora ficam fixas (por padrão 12, 13 e 16, do ajuste do pátio, que concordam entre si
# pelo LightGlue a 0,3–0,6°). As demais têm só uma prioridade fraca nas poses atuais (σ 3 m na planta, 0,3 m em z,
# 5° no rumo), para não ficarem indeterminadas onde há poucos pares.
# Uso: ajuste_global.py dir_casamentos [saida.json] [ancoras=12,13,16] [max_por_par=600]
import sys,os,json,glob,math,numpy as np
from scipy.optimize import least_squares
from scipy.sparse import lil_matrix
D=sys.argv[1];SAI=sys.argv[2] if len(sys.argv)>2 else 'data/rogacionista/ajuste_global.json'
ANC=[int(x) for x in (sys.argv[3] if len(sys.argv)>3 else '12,13,16').split(',')];MX=int(sys.argv[4]) if len(sys.argv)>4 else 600
AX=83.1;SP,SZ,SH,ST=3.,.3,5.,.3
PE=json.load(open('data/rogacionista/poses_entrada.json'));AJ=json.load(open('data/rogacionista/ajuste_patio.json'))['esferas']
def pose0(e):
    if str(e) in PE:u,v,h,z=PE[str(e)];return [u,v,z,h]
    u,v,h=AJ[str(e)];return [u,v,5.12 if e in (43,44,45,46,47,48) else 1.75,h]
def vec(az,el,h,dA=0.,dB=0.):
    r_=np.radians(az);az=az-np.tan(np.radians(el))*(dA*np.cos(r_)+dB*np.sin(r_));el=el-(dB*np.cos(r_)-dA*np.sin(r_))
    th=np.radians(az-AX+h);e=np.radians(el);return np.stack([np.cos(e)*np.cos(th),np.cos(e)*np.sin(th),np.sin(e)],-1)
PA=[]
rng=np.random.default_rng(0)
for f in sorted(glob.glob(f'{D}/m*-*.npz')):
    a,b=map(int,os.path.basename(f)[1:-4].split('-'));M=np.load(f);FA,FB=M['FA'].astype('f8'),M['FB'].astype('f8')
    if len(FA)>MX:k=rng.choice(len(FA),MX,replace=False);FA,FB=FA[k],FB[k]
    PA.append((a,b,FA,FB))
ES=sorted({x for p in PA for x in p[:2]});ix={e:i for i,e in enumerate(ES)};X0=np.array([pose0(e) for e in ES],'f8')
livre=[e for e in ES if e not in ANC];il={e:i for i,e in enumerate(livre)};NL=4*len(livre);NP=NL+2*len(ES)
def poses(p):
    X=X0.copy()
    for e in livre:X[ix[e]]=p[4*il[e]:4*il[e]+4]
    return X
def incl(p,e):return p[NL+2*ix[e]],p[NL+2*ix[e]+1]
NR=sum(len(p[2]) for p in PA)
def res(p,ret_par=False):
    X=poses(p);R=[];RP=[]
    for a,b,FA,FB in PA:
        ca,cb=X[ix[a],:3],X[ix[b],:3];t=cb-ca;t=t/np.linalg.norm(t)
        ra=vec(FA[:,0],FA[:,1],X[ix[a],3],*incl(p,a));rb=vec(FB[:,0],FB[:,1],X[ix[b],3],*incl(p,b))
        n=np.cross(t,rb);nn=np.linalg.norm(n,axis=1)+1e-9;r=np.einsum('ij,ij->i',ra,n)/nn;R.append(r);RP.append(r)
    pr=[]
    for e in livre:
        q=p[4*il[e]:4*il[e]+4];x0=X0[ix[e]];pr+= [(q[0]-x0[0])/SP*.004,(q[1]-x0[1])/SP*.004,(q[2]-x0[2])/SZ*.004,(q[3]-x0[3])/SH*.004]
    for e in ES:pr+=[incl(p,e)[0]/ST*.004,incl(p,e)[1]/ST*.004]
    out=np.concatenate(R+[np.array(pr)])
    return (out,RP) if ret_par else out
S=lil_matrix((NR+NP,NP),dtype=int);o=0
for a,b,FA,FB in PA:
    for e in (a,b):
        if e in il:S[o:o+len(FA),4*il[e]:4*il[e]+4]=1
        S[o:o+len(FA),NL+2*ix[e]:NL+2*ix[e]+2]=1
    o+=len(FA)
for i in range(NP):S[NR+i,i]=1
P0=np.concatenate([X0[ix[e]] for e in livre]+[np.zeros(2*len(ES))]);p=P0.copy()
for fs in (.03,.01,.004):
    r=least_squares(res,p,jac_sparsity=S,loss='cauchy',f_scale=fs,x_scale=np.r_[np.tile([1,1,.3,1],len(livre)),np.full(2*len(ES),.3)],max_nfev=200,verbose=0);p=r.x
    print(f'escala {fs}: custo {r.cost:.2f}, avaliações {r.nfev}',flush=True)
J=r.jac.toarray() if hasattr(r.jac,'toarray') else r.jac
try:C=np.linalg.inv(J.T@J)*fs**2
except np.linalg.LinAlgError:C=np.linalg.pinv(J.T@J)*fs**2
X=poses(p);_,RP=res(p,True)
print('\npares: coerentes (|r|<0,004) e mediana |r| dos coerentes, antes → depois')
_,RP0=res(P0,True)
for (a,b,FA,FB),r0,r1 in zip(PA,RP0,RP):
    k0=np.abs(r0)<.004;k1=np.abs(r1)<.004
    print(f'{a:2d}-{b:2d}  {k0.sum():4d} → {k1.sum():4d} de {len(r1):4d}   {np.median(np.abs(r1[k1])) if k1.any() else 0:.4f}')
out={}
print('\nesfera   u atual → ajust (σ)      v atual → ajust (σ)      z atual → ajust (σ)     h atual → ajust (σ)   desloc. planta')
for e in ES:
    x0=X0[ix[e]];x=X[ix[e]]
    if e in il:s=np.sqrt(np.diag(C)[4*il[e]:4*il[e]+4])
    else:s=np.zeros(4)
    dA,dB=incl(p,e);sA=math.sqrt(C[NL+2*ix[e],NL+2*ix[e]])
    d=math.hypot(x[0]-x0[0],x[1]-x0[1]);npar=sum(1 for q in PA if e in q[:2])
    flag=' ←' if (d>.3 and d>2*math.hypot(s[0],s[1])) or (abs(x[3]-x0[3])>1 and abs(x[3]-x0[3])>2*s[3]) or (abs(x[2]-x0[2])>.3 and abs(x[2]-x0[2])>2*s[2]) else ''
    print(f'{e:3d}{"*" if e in ANC else " "} {x0[0]:7.2f} → {x[0]:7.2f} ({s[0]:.2f})  {x0[1]:7.2f} → {x[1]:7.2f} ({s[1]:.2f})  {x0[2]:5.2f} → {x[2]:5.2f} ({s[2]:.2f})  {x0[3]:6.1f} → {x[3]:6.1f} ({s[3]:.1f})  {d:5.2f} m  incl {dA:+.2f} {dB:+.2f} (±{sA:.2f})  [{npar} pares]{flag}')
    out[str(e)]=dict(atual=x0.round(3).tolist(),ajustada=x.round(3).tolist(),sigma=s.round(3).tolist(),ancora=e in ANC,pares=npar,dA=round(float(dA),3),dB=round(float(dB),3))
json.dump(dict(ancoras=ANC,esferas=out,nota='u, v, z, h; σ pela matriz de covariância do ajuste robusto'),open(SAI,'w'),indent=1)

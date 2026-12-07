# Alturas absolutas das câmeras por elevação da linha entre esferas (casamentos SuperPoint + LightGlue), sem supor tripé.
# 1) Para cada par, ajusta por mínimos quadrados robustos (resíduo epipolar, perda de Cauchy) a direção da linha entre as
#    câmeras (rumo e elevação) e o rumo relativo da segunda esfera; a inclinação de cada foto vem de inclinacao.json.
#    A elevação da linha é bem determinada mesmo quando o rumo relativo não é (casamentos concentrados ao longo da linha).
# 2) Δz = L·tan(elevação), com L = distância horizontal entre as poses atuais. Como as câmeras estão quase niveladas,
#    um erro relativo em L entra multiplicado por Δz, que é pequeno.
# 3) Resolve z de todas as esferas por mínimos quadrados ponderados (σ do par = L·σ_elev ⊕ L·0,15° de inclinação), com âncoras
#    de z medido; imprime o resíduo de cada par e o fechamento de cada laço (teste de consistência independente).
# Uso: alturas_lg.py dir_casamentos pares.txt ancoras   (ancoras: 45=5.16,47=5.17 ; pares.txt: um par a-b por linha)
import sys,json,math,numpy as np
from scipy.optimize import least_squares
AX=83.1;D=sys.argv[1];PARES=[tuple(map(int,l.split('-'))) for l in open(sys.argv[2]) if l.strip() and not l.startswith('#')]
ANC={int(a.split('=')[0]):float(a.split('=')[1]) for a in sys.argv[3].split(',')}
PE=json.load(open('data/rogacionista/poses_entrada.json'));AJ=json.load(open('data/rogacionista/ajuste_patio.json'))['esferas'];INC=json.load(open('data/rogacionista/inclinacao.json'))
def pose(e):
    if str(e) in PE:u,v,h,z=PE[str(e)];return np.array([u,v,z]),h
    u,v,h=AJ[str(e)];return np.array([u,v,5.12 if 43<=e<=48 else 1.75]),h
def vec(az,el,h):
    th=np.radians(az-AX+h);e=np.radians(el);return np.stack([np.cos(e)*np.cos(th),np.cos(e)*np.sin(th),np.sin(e)],-1)
R=[]
for a,b in PARES:
    M=np.load(f'{D}/m{a}-{b}.npz');FA,FB=M['FA'].astype('f8'),M['FB'].astype('f8')
    (ca,ha),(cb,hb)=pose(a),pose(b);ra=vec(FA[:,0],FA[:,1],ha)
    d=cb-ca;L=math.hypot(d[0],d[1]);b0=math.atan2(d[1],d[0]);g0=math.atan2(d[2],L)
    def res(p):
        dh,be,ga=p;rb=vec(FB[:,0],FB[:,1],hb+dh);t=np.array([math.cos(ga)*math.cos(be),math.cos(ga)*math.sin(be),math.sin(ga)])
        n=np.cross(t,rb);return np.einsum('ij,ij->i',ra,n)/(np.linalg.norm(n,axis=1)+1e-9)
    p=np.array([0.,b0,g0])
    for fs in (.01,.004,.002):r=least_squares(res,p,loss='cauchy',f_scale=fs);p=r.x
    rr=res(p);k=np.abs(rr)<.0044
    if k.sum()<12:print(f'{a}-{b}: só {k.sum()} casamentos coerentes, descartado');continue
    J=r.jac[k];C=np.linalg.pinv(J.T@J)*np.median(rr[k]**2);s=np.sqrt(np.diag(C))
    dz=L*math.tan(p[2]);sz=math.hypot(L*s[2]/math.cos(p[2])**2,L*math.radians(.15))
    R.append((a,b,dz,sz,L,math.degrees(p[2]),math.degrees(s[2]),p[0],int(k.sum()),len(rr),d[2]))
    print(f'{a:2d}-{b:2d}: {k.sum():4d}/{len(rr):4d} coerentes, L {L:5.2f} m, elevação {math.degrees(p[2]):+6.3f}° ±{math.degrees(s[2]):.3f} → Δz {dz:+.3f} ±{sz:.3f} (poses atuais: {d[2]:+.3f}); rumo relativo {p[0]:+.2f}°',flush=True)
ES=sorted({x for r in R for x in r[:2]});ix={e:i for i,e in enumerate(ES)}
def resz(z):
    out=[(z[ix[b]]-z[ix[a]]-dz)/sz for a,b,dz,sz,*_ in R]
    out+=[(z[ix[e]]-v)/.01 for e,v in ANC.items() if e in ix]
    return np.array(out)
z0=np.array([pose(e)[0][2] for e in ES]);sol=least_squares(resz,z0);z=sol.x
Jz=sol.jac;Cz=np.linalg.pinv(Jz.T@Jz);sd=np.sqrt(np.diag(Cz))
print('\nalturas resolvidas (âncoras:',ANC,')')
for e in ES:print(f'  {e:2d}: z {z[ix[e]]:.3f} ±{sd[ix[e]]:.3f}   (pose atual {pose(e)[0][2]:.2f}; acima do piso de 3,37: {z[ix[e]]-3.37:.2f})')
print('\nresíduo por par (σ):',' '.join(f'{a}-{b}:{(z[ix[b]]-z[ix[a]]-dz)/sz:+.1f}' for a,b,dz,sz,*_ in R))
# laços de 3
E={(a,b):dz for a,b,dz,*_ in R};E.update({(b,a):-dz for a,b,dz,*_ in R})
print('fechamento dos triângulos (Δz somado, deve dar 0):')
vis=set()
for a in ES:
    for b in ES:
        for c in ES:
            if a<b<c and (a,b) in E and (b,c) in E and (c,a) in E:print(f'  {a}-{b}-{c}: {E[(a,b)]+E[(b,c)]+E[(c,a)]:+.3f} m')
json.dump(dict(ancoras=ANC,z={str(e):round(float(z[ix[e]]),3) for e in ES},sigma={str(e):round(float(sd[ix[e]]),3) for e in ES},pares=[dict(par=f'{a}-{b}',dz=round(dz,3),sz=round(sz,3),L=round(L,2),elev=round(el,3)) for a,b,dz,sz,L,el,*_ in R]),open('data/rogacionista/alturas_lg.json','w'),indent=1)

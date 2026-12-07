# Ajuste conjunto local da ala sul de cima (esferas 52 a 59 e 53): poses (u, v, rumo, z) e estrutura (planos de parede,
# nível do piso, altura de folha de porta) ao mesmo tempo.
# Observações:
#  - casamentos SuperPoint + LightGlue entre esferas da ala (resíduo epipolar; só direções, sem escala). Os pares falsos
#    entre o térreo e a ala (27-54, 31-56 etc.) não entram;
#  - pontos de rodapé/base (rodape_plano.py e tri_vista.py com OBS_SAIDA): o raio cruza o piso (z = FW) e tem de cair no
#    plano da parede rotulada; 'topo': o raio cruza o plano e tem de chegar a FW + altura;
#  - larguras ('borda', em pares com o mesmo 'par'): dois raios até as bordas verticais de um objeto num plano rotulado; a
#    distância entre as interseções tem de ser a largura verdadeira (escala independente, p. ex. janela medida no térreo);
#  - prioridades: face do ginásio (térreo) e nível do piso (escada e pedestais) fortes; relações entre planos (espessura
#    de parede, alinhamentos) moderadas; poses atuais fracas.
# Cada grupo (esfera, plano) vale no máximo C['obs_por_reta'] observações independentes (padrão 10; pontos vizinhos da mesma
# reta são correlacionados: uma reta fixa só posição e ângulo).
# Resíduos em unidades de σ, perda soft-L1. **Pesos na perda, não no resíduo** (desde 07/12/2026): cada resíduo r_i (em σ)
# entra como w_i²·ρ(r_i²), com ρ a soft-L1 de escala f_scale; antes o peso multiplicava o resíduo antes da perda, o que
# encolhia os casamentos de pares grandes (400 pontos → 0,27 do valor) e os mantinha na faixa quadrática mesmo quando ruins.
# Incerteza: covariância formal (JᵀJ)⁻¹ e escalada pelo fator de variância s0² = 2·custo/(m − n) quando s0² > 1.
# Modos frouxos: SVD do jacobiano com colunas em unidades naturais (0,1 m; 1°); os menores valores singulares e as
# combinações de parâmetros correspondentes mostram o que as observações não determinam.
# Saída: parâmetros com σ, modos frouxos, resíduos por grupo e por par, e JSON.
# Uso: ajuste_ala.py obs.jsonl dir_casamentos config.json saida.json
import sys,os,json,math,collections,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import geo
from scipy.optimize import least_squares
AX=geo.AX;OBS=[json.loads(l) for l in open(sys.argv[1])];D=sys.argv[2];C=json.load(open(sys.argv[3]));SAI=sys.argv[4]
PE=json.load(open(os.environ['POSES'])) if os.environ.get('POSES') else {str(e):list(geo.pose(e)) for e in geo.esferas_com_pose()}  # POSES=arquivo: poses de partida (e das prioridades) de outra rodada
ES=C['esferas'];EST=C['estrutura']  # estrutura: {nome: [valor_inicial, prior(ou null), sigma]}
PN=[f'{k}{e}' for e in ES for k in ('u','v','h','z')]+list(EST)
ix={n:i for i,n in enumerate(PN)}
x0=np.array([PE[str(e)][[0,1,2,3][k]] for e in ES for k in range(4)]+[EST[n][0] for n in EST],float)
def vec(az,el,h):return geo.direcao(az,el,h)
grp=collections.Counter((o['esf'],o['plano']) for o in OBS)
LARG={}
for o in OBS:
    if o['tipo']=='borda':LARG.setdefault(o['par'],[None,None,o['largura'],o.get('sigma',.03)])[0 if LARG.get(o['par'],[None])[0] is None else 1]=o

PAR=[]
rng=np.random.default_rng(0)
for a,b in C['pares']:
    M=np.load(f'{D}/m{a}-{b}.npz');FA,FB=M['FA'].astype('f8'),M['FB'].astype('f8')
    if len(FA)>400:k=rng.choice(len(FA),400,replace=False);FA,FB=FA[k],FB[k]
    PAR.append((a,b,FA,FB))
SANG=math.radians(C.get('sigma_ang',.25));SLG=C.get('sigma_lg',.002);NRETA=C.get('obs_por_reta',10);FS=C.get('f_scale',2.)
def P(p,n):return p[ix[n]]
def residuos(p,det=False,pesos=False):
    R=[];G={};Wt=[]
    for o in OBS:
        e=o['esf'];c=np.array([P(p,f'u{e}'),P(p,f'v{e}'),P(p,f'z{e}')]);d=vec(o['az'],o['el'],P(p,f'h{e}'))
        fw=P(p,'FW')+C.get('piso_rel',{}).get(str(e),0.);w=min(1.,math.sqrt(NRETA/grp[(e,o['plano'])]))
        alvo=P(p,o['plano']);k=0 if o['eixo']=='u' else 1
        if o['tipo']=='piso':
            if d[2]>=-1e-3:r=10.
            else:
                t=(fw-c[2])/d[2];X=c+t*d;hd=math.hypot(X[0]-c[0],X[1]-c[1]);r=(X[k]-alvo)/hd/SANG;G.setdefault((e,o['plano']),[]).append(X[k]-alvo)
        elif o['tipo']=='borda':  # borda vertical num plano: só entra pelos pares de largura (abaixo)
            continue
        else:  # topo: o raio cruza o plano; o ponto tem de estar a fw + altura
            t=(alvo-c[k])/d[k];X=c+t*d;hd=math.hypot(X[0]-c[0],X[1]-c[1]);r=(X[2]-(fw+P(p,o['altura'])))/hd/SANG;G.setdefault((e,'topo '+o['plano']),[]).append(X[2]-fw-P(p,o['altura']))
        R.append(r);Wt.append(w)
    # larguras: pares de bordas verticais no mesmo plano; a distância entre as interseções tem de ser a largura verdadeira
    for pid,(o1,o2,L,sw) in LARG.items():
        xs=[]
        for o in (o1,o2):
            e=o['esf'];c=np.array([P(p,f'u{e}'),P(p,f'v{e}'),P(p,f'z{e}')]);d=vec(o['az'],o['el'],P(p,f'h{e}'));k=0 if o['eixo']=='u' else 1
            t=(P(p,o['plano'])-c[k])/d[k];xs.append(c+t*d)
        w=abs(xs[1][1-k]-xs[0][1-k]);G.setdefault('largura '+pid,[]).append(w-L);R.append((w-L)/sw);Wt.append(1.)
    for a,b,FA,FB in PAR:
        ca=np.array([P(p,f'u{a}'),P(p,f'v{a}'),P(p,f'z{a}')]);cb=np.array([P(p,f'u{b}'),P(p,f'v{b}'),P(p,f'z{b}')])
        ra=vec(FA[:,0],FA[:,1],P(p,f'h{a}'));rb=vec(FB[:,0],FB[:,1],P(p,f'h{b}'));t=cb-ca;t/=np.linalg.norm(t)
        n=np.cross(t,rb);r=np.einsum('ij,ij->i',ra,n)/(np.linalg.norm(n,axis=1)+1e-9);G[f'par {a}-{b}']=r
        R+=list(r/SLG);Wt+=[math.sqrt(C.get('peso_par',30)/len(r))]*len(r)
    for n,(v0,pr,s) in EST.items():
        if pr is not None:R.append((P(p,n)-pr)/s);Wt.append(1.)
    for a,b,off,s in C.get('relacoes',[]):R.append((P(p,a)-P(p,b)-off)/s);Wt.append(1.)
    for e in ES:
        u,v,h,z=PE[str(e)];sp=C['prior_pose'].get(str(e),C['prior_pose']['padrao'])
        R+=[(P(p,f'u{e}')-u)/sp[0],(P(p,f'v{e}')-v)/sp[1],(P(p,f'h{e}')-h)/sp[2],(P(p,f'z{e}')-z)/sp[3]];Wt+=[1.]*4
    R=np.array(R,float)
    if pesos:return np.array(Wt,float)
    return (R,G) if det else R
W2=residuos(x0,pesos=True)**2   # pesos (ao quadrado) de cada resíduo, na mesma ordem a cada avaliação
def perda(z):  # soft-L1 de escala FS com peso por resíduo: ρ_i(z) = w_i²·2·FS²·(√(1+z/FS²) − 1)
    t=1+z/FS**2;return np.vstack([W2*2*FS**2*(np.sqrt(t)-1),W2/np.sqrt(t),-W2/(2*FS**2)*t**-1.5])
ESC=np.array([.1 if n[0] in 'uvz' and n[1:].isdigit() else (1. if n[0]=='h' and n[1:].isdigit() else .1) for n in PN])  # unidades naturais
r=least_squares(residuos,x0,loss=perda,f_scale=1.,x_scale=ESC)
p=r.x;J=r.jac;m_,n_=J.shape;s02=2*r.cost/max(1,m_-n_);Cv=np.linalg.pinv(J.T@J);sd0=np.sqrt(np.diag(Cv));sd=sd0*math.sqrt(max(1.,s02))
_,G=residuos(p,True);_,G0=residuos(x0,True)
print(f'custo final {r.cost:.1f} (inicial, mesma perda: {0.5*np.sum(perda(residuos(x0)**2)[0]):.1f}), {m_} resíduos, {n_} parâmetros; obs_por_reta {NRETA}, f_scale {FS}')
print(f'fator de variância s0² = {s02:.2f}: os σ abaixo são os formais × {math.sqrt(max(1.,s02)):.2f}')
# modos frouxos: só as linhas de observação (as últimas linhas são prioridades de estrutura, relações e poses)
NPRI=sum(1 for v0,pr,s in EST.values() if pr is not None)+len(C.get('relacoes',[]))+4*len(ES);MO=m_-NPRI
Jo=J[:MO]*ESC;cn=np.linalg.norm(Jo,axis=0);soP=[PN[i] for i in range(n_) if cn[i]<1e-9*cn.max()];sem=[n for n in soP if n in EST and EST[n][1] is None and not any(n in (a,b) for a,b,_,_ in C.get('relacoes',[]))]
print('parâmetros que nenhuma observação toca (só a prioridade os segura):',', '.join(n for n in soP if n not in sem) or 'nenhum')
if sem:print('  **INDETERMINADOS** (nem observação, nem prioridade, nem relação; o σ impresso deles não vale):',', '.join(sem))
kc=[i for i in range(n_) if cn[i]>=1e-9*cn.max()];U_,S_,Vt_=np.linalg.svd(Jo[:,kc],full_matrices=False)
MODOS=[(math.sqrt(max(1.,s02))/S_[-k],{PN[kc[i]]:float(Vt_[-k][i]) for i in np.argsort(-np.abs(Vt_[-k]))[:6]}) for k in range(1,min(6,len(S_))+1)]
print(f'modos frouxos só pelas observações (SVD do jacobiano das observações, colunas em 0,1 m e 1°; número de condição {S_[0]/S_[-1]:.0f}); σ_modo = quanto a combinação pode andar, em unidades naturais, sem as prioridades:')
for sg,cb in MODOS:print(f'  σ_modo {sg:8.3f}: '+' '.join(f"{c:+.2f}·{n}" for n,c in cb.items()))
print('poses (atual → ajustada ± σ):')
for e in ES:print(f"  {e}: u {x0[ix[f'u{e}']]:7.3f} → {p[ix[f'u{e}']]:7.3f} ±{sd[ix[f'u{e}']]:.3f}  v {x0[ix[f'v{e}']]:6.2f} → {p[ix[f'v{e}']]:6.3f} ±{sd[ix[f'v{e}']]:.3f}  rumo {x0[ix[f'h{e}']]:6.2f} → {p[ix[f'h{e}']]:6.2f} ±{sd[ix[f'h{e}']]:.2f}  z {x0[ix[f'z{e}']]:.2f} → {p[ix[f'z{e}']]:.3f} ±{sd[ix[f'z{e}']]:.3f}  (acima do piso {p[ix[f'z{e}']]-p[ix['FW']]-C.get('piso_rel',{}).get(str(e),0.):.3f})")
print('estrutura (inicial → ajustada ± σ):')
for n in EST:print(f'  {n:4s} {EST[n][0]:8.3f} → {p[ix[n]]:8.3f} ±{sd[ix[n]]:.3f}'+(f'   (prior {EST[n][1]} ±{EST[n][2]})' if EST[n][1] is not None else ''))
print('relações (valor ajustado da diferença, alvo):',' '.join(f'{a}-{b}={p[ix[a]]-p[ix[b]]:+.3f} (alvo {off:+.2f})' for a,b,off,s in C.get('relacoes',[])))
print('resíduos dos grupos de pontos (mediana em m, antes → depois):')
for k in G:
    if not str(k).startswith('par'):print(f'  {k}: {np.median(G0[k]):+.3f} → {np.median(G[k]):+.3f}  (n={len(G[k])})')
print('pares (coerentes < 0,25°, antes → depois):',' '.join(f"{k[4:]}:{(np.abs(G0[k])<.0044).sum()}→{(np.abs(G[k])<.0044).sum()}/{len(G[k])}" for k in G if str(k).startswith('par')))
json.dump(dict(config=sys.argv[3],poses={str(e):[round(float(p[ix[f'{k}{e}']]),3) for k in 'uvhz'] for e in ES},sigma_poses={str(e):[round(float(sd[ix[f'{k}{e}']]),3) for k in 'uvhz'] for e in ES},estrutura={n:[round(float(p[ix[n]]),3),round(float(sd[ix[n]]),3)] for n in EST},s02=round(s02,3),obs_por_reta=NRETA,so_prioridade=soP,indeterminados=sem,modos=[dict(sigma=round(sg,4),comb={n:round(c,3) for n,c in cb.items()}) for sg,cb in MODOS]),open(SAI,'w'),indent=1)

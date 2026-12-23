# Origem dos empates no código (10/12/2026): para cada grupo listado pelo empates.py (plano, par de cores e ponto de exemplo),
# as peças cujos triângulos passam pelo ponto no plano, com a linha do modelo_patio.py e a cadeia de funções que as desenhou.
# No fim, os grupos somados por conjunto de linhas: é a lista de trabalho de uma rodada de empates.
# Uso (da raiz do repositório): origem_empate.py O saida pecas.csv emp1.txt [emp2.txt ...]   (O, saida e pecas.csv como em
# modelo_patio.py; roda o gerador inteiro, com tri() instrumentado; COMODOS=outro.json para não sobrescrever o dos cômodos)
import sys,os,re,inspect,collections,numpy as np
src0=open('tools/rogacionista/modelo_patio.py',encoding='utf-8').read();L0=src0.split('\n')
def pilha():return [(f.function,f.lineno) for f in inspect.stack()[2:12] if f.filename=='modelo_patio.py'][:6]
g0=src0.index('def tri(p,c):\n')
src='EXTRA_=[]\n'+src0[:g0]+'ORIG=[]\n'+src0[g0:].replace('for q in T_:k=len(TV);','for q in T_:ORIG.append(_PILHA());k=len(TV);',1);assert src.count('ORIG.append')==1,'tri() mudou no gerador'  # 23/12/2026: uma origem por triângulo GRAVADO, não por chamada: tri() corta na divisa do prédio e a lista ficava curta
INS=[i+1 for i,l in enumerate(src.split('\n')) if l in ('EXTRA_=[]','ORIG=[]')]
def real(n):return n-sum(1 for i in INS if i<n)
grupos=[]
for f in sys.argv[4:]:
    for l in open(f):
        m=re.match(r'  ([uvz]) = (\S+)  (\(.*?\)) × (\(.*?\)): (\d+); (.*) em \[(.*)\]',l)
        if m:grupos.append((os.path.basename(f),m.group(1),float(m.group(2)),int(m.group(5)),m.group(6),np.array([float(x) for x in m.group(7).split(',')])))
sys.argv=['modelo_patio.py']+sys.argv[1:4];so=sys.stdout;sys.stdout=open(os.devnull,'w')
g={'__name__':'__main__','_PILHA':pilha};exec(compile(src,'modelo_patio.py','exec'),g);sys.stdout=so
TV=np.array(g['TV']);TC=np.array(g['TC']);ORIG=g['ORIG'];geo=g['geo']
E,Z,N=TV[:,0],TV[:,1],-TV[:,2];U,V=geo.en_para_uv(E,N);P=np.stack([U,V,Z],1).reshape(-1,3,3);C=TC.reshape(-1,3,3)[:,0]
def cr(x,y,z_):return (y[0]-x[0])*(z_[1]-x[1])-(y[1]-x[1])*(z_[0]-x[0])
agg=collections.defaultdict(lambda:[0,[]])
for arq,ax,c,n,pv,q in grupos:
    a='uvz'.index(ax);o=[k for k in range(3) if k!=a];m=np.all(np.abs(P[:,:,a]-q[a])<.006,axis=1)
    print(f'## {arq} {ax}={c:g} n={n} ponto {q.tolist()} ({pv})');vis=set();chave=set()
    for i in np.where(m)[0]:
        A,B,Cc=P[i][:,o];pq=q[o];d=(cr(A,B,pq),cr(B,Cc,pq),cr(Cc,A,pq))
        if not(min(d)>=-1e-6 or max(d)<=1e-6):continue
        ch=tuple((fn,real(ln)) for fn,ln in ORIG[i]);k=(round(float(P[i][0][a]),4),tuple(np.round(C[i],3)),ch)
        if k in vis:continue
        vis.add(k);top=[x for x in ch if x[0]=='<module>'];tl=top[0][1] if top else ch[-1][1]
        fn=[x[0] for x in ch if x[0] not in ('tri','quad','caixa','<module>')];chave.add(str(tl)+('/'+fn[0] if fn else ''))
        print(f'   {ax}={k[0]} cor {k[1]} {[x for x in ch if x[0] not in ("tri","quad")]}  | {L0[tl-1].strip()[:150]}')
    agg[tuple(sorted(chave))][0]+=n;agg[tuple(sorted(chave))][1].append(f'{arq[:12]} {ax}={c:g} {n} {q.tolist()}')
print('\n# por conjunto de linhas (raios somados)')
for key,(n,L) in sorted(agg.items(),key=lambda x:-x[1][0]):print(n,key,'|',' ; '.join(L[:2]),'…%d'%len(L) if len(L)>2 else '')

# (20/12/2026) roda modelo_patio.py com tri() instrumentado e grava, por triângulo: vértices (u, v, z), cor e a cadeia (função, linha real)
# Uso (raiz do repositório): base_origem.py O saida pecas.csv base.npz
import sys,os,inspect,pickle,numpy as np
src0=open('tools/rogacionista/modelo_patio.py',encoding='utf-8').read()
def pilha():return [(f.function,f.lineno) for f in inspect.stack()[2:12] if f.filename=='modelo_patio.py'][:6]
g0=src0.index('def tri(p,c):\n')
src=src0[:g0]+'ORIG=[]\n'+src0[g0:].replace('for q in T_:k=len(TV);','for q in T_:ORIG.append(_PILHA());k=len(TV);',1);assert src.count('ORIG.append')==1,'tri() mudou no gerador'  # 23/12/2026: uma origem por triângulo GRAVADO, não por chamada: tri() corta na divisa do prédio e a lista ficava curta
INS=[i+1 for i,l in enumerate(src.split('\n')) if l in ('ORIG=[]',)]
def real(n):return n-sum(1 for i in INS if i<n)
SA=sys.argv[4];sys.argv=['modelo_patio.py']+sys.argv[1:4];so=sys.stdout;sys.stdout=open(os.devnull,'w')
g={'__name__':'__main__','_PILHA':pilha};exec(compile(src,'modelo_patio.py','exec'),g);sys.stdout=so
TV=np.array(g['TV']);TC=np.array(g['TC']);geo=g['geo']
E,Z,N=TV[:,0],TV[:,1],-TV[:,2];U,V=geo.en_para_uv(E,N);P=np.stack([U,V,Z],1).reshape(-1,3,3).astype(np.float32);C=TC.reshape(-1,3,3)[:,0].astype(np.float32)
OR=[tuple((fn,real(ln)) for fn,ln in o) for o in g['ORIG']]
np.savez_compressed(SA,P=P,C=C);pickle.dump(OR,open(SA+'.orig.pkl','wb'))
print('triângulos',len(P),'origens',len(OR))

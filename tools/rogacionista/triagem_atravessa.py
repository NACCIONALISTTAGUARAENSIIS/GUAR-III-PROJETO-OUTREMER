# Triagem dos grupos novos do atravessa.py contra uma rodada anterior (24/12/2026). Uso: triagem_atravessa.py ANTES.json DEPOIS.json GERADOR.py [raio m]
# Um grupo é "novo" se nenhum grupo de antes fica a menos de raio dele. Saída: novos juntados por par de linhas do gerador, dos mais vistos para os menos, com o trecho das linhas e as posições
import json,sys,collections
import numpy as np
A,B=(json.load(open(f)) for f in sys.argv[1:3]);G=open(sys.argv[3]).read().split('\n');R=float(sys.argv[4]) if len(sys.argv)>4 else .15
P=np.array([a['m'] for a in A]);N=[b for b in B if np.min(np.linalg.norm(P-np.array(b['m']),axis=1))>R];Q=np.array([b['m'] for b in B]);SAIU=sum(1 for a in A if np.min(np.linalg.norm(Q-np.array(a['m']),axis=1))>R)
C=collections.defaultdict(list)
for b in N:C[tuple(sorted((b['la'],b['lb'])))].append(b)
print(f'antes {len(A)}, depois {len(B)}; novos {len(N)} (a mais de {R} m de qualquer antigo), {SAIU} saíram; {len(C)} pares de linhas')
for (a,b),g in sorted(C.items(),key=lambda t:-sum(x['vistos'] for x in t[1])):
    print(f'\n{len(g)} grupos, vistos {sum(x["vistos"] for x in g)}, em',' '.join('(%.2f;%.2f;%.2f)'%tuple(x['m']) for x in sorted(g,key=lambda x:-x['vistos'])[:4]))
    for l in dict.fromkeys((a,b)):print('   L%d %s'%(l,G[l-1].strip()[:150]))

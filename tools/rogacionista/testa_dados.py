# Testes dos arquivos de dados do piloto (data/rogacionista/*.csv), 08/12/2026.
# 1) todo CSV: cada linha com o mesmo número de campos do cabeçalho (uma vírgula sem aspas num texto parte o campo; aconteceu
#    duas vezes em 07–08/12/2026, em medidas.csv e divisorias.csv, e o leitor lia a nota truncada sem reclamar);
# 2) todo CSV com coluna `epoca`: valores no vocabulário de medidas.EPOCAS ('nenhuma' sozinha);
# 3) divisorias.csv: cabeçalho, ids únicos, face_a < face_b, espessura entre 0,05 e 0,30 m, situações conhecidas, cômodos que
#    existem em vaos.csv na mesma parede e nível, cada lado de cômodo usado uma vez, e a porta de cada cômodo fora da divisória.
# Uso (da raiz do repositório): python tools/rogacionista/testa_dados.py   (sai com código 1 se algum teste falhar)
import sys,os,csv,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from medidas import epocas
D='data/rogacionista';falhas=[]
def confere(cond,msg):
    print(('ok    ' if cond else 'FALHA ')+msg)
    if not cond:falhas.append(msg)
arqs=sorted(glob.glob(f'{D}/*.csv')+glob.glob(f'{D}/*/*.csv'))
for a in arqs:
    R=list(csv.reader(open(a,newline='',encoding='utf-8')));h=len(R[0]);ruins=[i+1 for i,r in enumerate(R) if len(r)!=h]
    confere(not ruins,f'{a}: {len(R)-1} linhas com {h} campos'+(f'; linhas com outro número de campos: {ruins[:8]}' if ruins else ''))
    if 'epoca' in R[0]:
        k=R[0].index('epoca');erros=[]
        for i,r in enumerate(R[1:],2):
            try:epocas(r[k] if k<len(r) else '')
            except ValueError as e:erros.append(f'linha {i}: {e}')
        confere(not erros,f'{a}: épocas no vocabulário'+(f' — {erros[:3]}' if erros else ''))
# divisórias
CAB=['id','parede','nivel','lado_a','lado_b','face_a','face_b','situacao_a','situacao_b','situacao_espessura','fonte','epoca','nota']
SIT={'medida','estimada','inferida','suposta'}
rd=csv.DictReader(open(f'{D}/divisorias.csv',encoding='utf-8'));DV=list(rd);confere(rd.fieldnames==CAB,'divisorias.csv: cabeçalho')
V={x['id']:x for x in csv.DictReader(open(f'{D}/vaos.csv',encoding='utf-8'))}
ids=[d['id'] for d in DV];confere(len(ids)==len(set(ids)),f'divisorias.csv: {len(ids)} ids únicos')
usados={};erros=[]
for d in DV:
    fa,fb=float(d['face_a']),float(d['face_b']);t=fb-fa
    if not .05<=t<=.30:erros.append(f"{d['id']}: espessura {t:.3f} fora de 0,05–0,30")
    for c in ('situacao_a','situacao_b','situacao_espessura'):
        if d[c] not in SIT:erros.append(f"{d['id']}: {c} {d[c]!r}")
    for lado,k in (('a1',d['lado_a']),('a0',d['lado_b'])):
        if k not in V:erros.append(f"{d['id']}: {k} não está em vaos.csv");continue
        if (V[k]['parede'],V[k]['nivel'])!=(d['parede'],d['nivel']):erros.append(f"{d['id']}: {k} em {V[k]['parede']}{V[k]['nivel']}, divisória em {d['parede']}{d['nivel']}")
        if (k,lado) in usados:erros.append(f"{d['id']}: lado {lado} de {k} já usado por {usados[(k,lado)]}")
        usados[(k,lado)]=d['id']
    if d['lado_a'] in V and float(V[d['lado_a']]['a1'])>fa:erros.append(f"{d['id']}: porta de {d['lado_a']} passa da face {fa}")
    if d['lado_b'] in V and float(V[d['lado_b']]['a0'])<fb:erros.append(f"{d['id']}: porta de {d['lado_b']} começa antes da face {fb}")
confere(not erros,'divisorias.csv: espessuras, situações, cômodos, lados e portas'+(''.join('\n        '+e for e in erros)))
print(f'\n{len(falhas)} falha(s)');sys.exit(1 if falhas else 0)

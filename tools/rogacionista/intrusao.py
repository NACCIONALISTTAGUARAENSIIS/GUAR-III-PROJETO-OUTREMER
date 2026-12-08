# Intrusão nas células (modelo celular, 08/12/2026): peças de outras entidades que entram no volume de uma sala ou banheiro.
# Uma célula (COMODOS, montado por modelo_patio.py: u0, u1, v0, v1 e z do piso) vai do piso ao forro (SALAS[k]['zf'], padrão 3,10;
# banheiros 2,80). Nenhuma parede, laje ou peça de outra entidade pode estar dentro dela: a sala é o vazio entre as faces que a
# cercam. Roda modelo_patio.py em memória com caixa() instrumentada (anota cada caixa e a pilha de chamadas) e lê as lâminas (LAM).
# Não contam: lâminas da própria célula; peças desenhadas por sala() e pelas funções de vão (folha, folha_aberta, bascul, venez,
# caixilho, grade), que são o equipamento da sala e as folhas de porta, que atravessam o vão de propósito; peças inteiras dentro
# da célula (móveis); e encostos de até 2 cm (tolerância de face).
# Classe: "parede" se a peça entra mais de 0,30 m na altura da célula; "laje" se entra 0,30 m ou menos (lajes, forros e bordas
# de piso). As duas saem com código 1. Até a etapa 2 do modelo celular (08/12/2026) a classe "laje" era só aviso (11 casos); a
# etapa 2 fez das lajes entidades recortadas pelos vazios das células (laje() e desenha_lajes() em modelo_patio.py) e zerou os casos.
# Limites: só caixa(), lâminas e lajes (LAJ_FEITA: pedaços das lajes-entidade depois do recorte, etapa 2); peças feitas de
# triângulos soltos (seg_muro, cil, tri, quads de foto) não são vistas.
# Achou, na rodada de 08/12/2026: parede norte da escada E2 na M_E12, parede creme da cantina e guarda-corpo azul na M_S17,
# fundo do palco e parede diagonal do auditório na M_S14, paredes do poço de luz nas M_S15 e M_S16, ar-condicionado da M_S14
# acima do forro (este pela lista de peças próprias, ver --proprias).
# Uso (da raiz do repositório): intrusao.py O saida pecas.csv [--proprias]   (O, saida e pecas.csv como em modelo_patio.py;
#   --proprias lista também as peças da própria sala que saem da célula, para conferir à mão)
import sys,inspect,collections
PROP='--proprias' in sys.argv;args=[a for a in sys.argv[1:] if not a.startswith('--')]
src=open('tools/rogacionista/modelo_patio.py',encoding='utf-8').read()
gancho='def caixa(u0,u1,v0,v1,z0,z1,col):'
assert src.count(gancho)==1,'modelo_patio.py: assinatura de caixa() mudou'
L0=src[:src.index(gancho)].count('\n')+1  # linha de def caixa: a instrumentação acrescenta 4 linhas depois dela
src=src.replace(gancho,'CX=[]\n'+gancho+'\n    CX.append((u0,u1,v0,v1,z0,z1,[(f.function,f.lineno-4 if f.lineno>'+str(L0)+' else f.lineno) for f in inspect.stack()[1:6]]))\n    return caixa_(u0,u1,v0,v1,z0,z1,col)\ndef caixa_(u0,u1,v0,v1,z0,z1,col):',1)
sys.argv=['modelo_patio.py']+args[:3]
g={'__name__':'__main__','inspect':inspect};exec(compile(src,'modelo_patio.py','exec'),g)
C=g['COMODOS'];SAL=g['SALAS'];CX=g['CX'];LAM=g['LAM'];LJ=g['LAJ_FEITA']
DA_SALA={'sala','folha','folha_aberta','bascul','venez','caixilho','grade'}
cand=[]
for a,b,c,d,e,f,pilha in CX:
    fn=[p[0] for p in pilha];ln=pilha[0][1] if pilha[0][0]=='<module>' else next((l for f_,l in pilha if f_=='<module>'),pilha[-1][1])
    cand.append((min(a,b),max(a,b),min(c,d),max(c,d),min(e,f),max(e,f),f'caixa, linha {ln}',bool(DA_SALA&set(fn)),None))
for l in LAM:
    uv=(l[1],l[2],l[3],l[4]) if l[0]=='u' else (l[3],l[4],l[1],l[2]);cand.append(uv+(l[5],l[6],'lâmina de '+l[8],False,l[8]))
for nome,dono,b in LJ:cand.append(tuple(b)+(f'laje {nome} ({dono})',False,dono))
achados=collections.defaultdict(list);TOL=.02
for k,(u0,u1,v0,v1,zp) in C.items():
    H=SAL[k].get('zf',3.1) if k in SAL else 2.8;z0=zp-(.012 if k in SAL else .01);z1=z0+H
    for a,b,c,d,e,f,o,propria,dono in cand:
        if dono==k:continue  # lâminas e lajes da própria célula
        du=min(b,u1)-max(a,u0);dv=min(d,v1)-max(c,v0);dz=min(f,z1)-max(e,z0)
        if du<=TOL or dv<=TOL or dz<=TOL:continue
        if a>=u0-.001 and b<=u1+.001 and c>=v0-.001 and d<=v1+.001 and e>=z0-TOL and f<=z1+TOL:continue  # inteira dentro: móvel
        if propria and not PROP:continue
        cl='própria' if propria else ('parede' if dz>.3 else 'laje')
        achados[cl].append(f'{k}: {o} entra {min(du,dv):.2f} m em planta e {dz:.2f} m na altura; caixa u {a:.2f}..{b:.2f} v {c:.2f}..{d:.2f} z {e:.2f}..{f:.2f}')
for cl in ('parede','laje','própria'):
    L=sorted(set(achados[cl]))
    print(f'\n{cl}: {len(L)}'+{'parede':' (falha)','laje':' (falha)','própria':' (conferir à mão)'}[cl])
    for x in L:print('  '+x)
sys.exit(1 if achados['parede'] or achados['laje'] else 0)

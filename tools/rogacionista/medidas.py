# Tabela de medidas do modelo (data/rogacionista/medidas.csv): cada valor com nome, expressão, unidade, situação,
# método, fontes, incerteza e de quais alturas de câmera depende.
# O campo `valor` é um número ou uma expressão com números, nomes da própria tabela, nomes externos passados pelo
# código (ainda não migrados) e + - * / ( ). Nada mais é aceito (avaliação por AST, sem eval).
# A expressão é guardada na mesma forma da conta original do código (ex.: FF+3.0), para que o ponto flutuante saia
# idêntico e o teste de equivalência (equivalencia.py) possa exigir diferença zero.
# Verifica: número de campos de cada linha, nomes únicos e válidos, situação conhecida, época conhecida, referências definidas,
# ausência de ciclos, e coerência de época: um valor calculado a partir de outros traz as épocas deles (08/12/2026).
# Época (coluna `epoca`): de quando é a fonte do valor, para não forçar a coincidência de dois estados do prédio (ex.: telhas da
# foto aérea de 2016 contra as esferas de 02/2024). Uma ou mais, separadas por '+'. Vocabulário em EPOCAS (também usado por
# testa_dados.py nos outros CSV de data/rogacionista).
import csv,ast,operator,re
SITUACOES={'medida','estimada','inferida','suposta','derivada'}
CAMPOS=['nome','valor','unidade','situacao','metodo','fontes','incerteza','dep_camera','observacao','nota','epoca']
EPOCAS={'2024-02':'as 60 esferas de Higor Francis (Fotos360), 02/2024: época de referência do modelo',
        '2016':'foto aérea do GDF de 2016 (10 cm)','2021':'ortofoto do GDF de 2021 (50 cm)','2026':'Street View de 2026 (só forma)',
        'usuario':'informação do usuário (data não registrada)','sem_data':'cadastro do GDF (data da atualização não conhecida)',
        'nenhuma':'valor suposto, sem observação (sozinha)','desconhecida':'origem do número não registrada'}
SEM_DATA_CONCRETA={'nenhuma','desconhecida'}
def epocas(txt):
    "conjunto de épocas de um campo 'epoca'; ValueError se vazio, desconhecido ou 'nenhuma' combinada"
    t=[x.strip() for x in (txt or '').split('+')]
    if not t or '' in t:raise ValueError(f'época vazia: {txt!r}')
    ruins=[x for x in t if x not in EPOCAS]
    if ruins:raise ValueError(f'época desconhecida {ruins} (vocabulário: {sorted(EPOCAS)})')
    if 'nenhuma' in t and len(t)>1:raise ValueError(f"'nenhuma' não se combina: {txt!r}")
    return set(t)
_OP={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv}
def _nomes(no):
    return {n.id for n in ast.walk(no) if isinstance(n,ast.Name)}
def _avalia(no,amb):
    if isinstance(no,ast.Expression):return _avalia(no.body,amb)
    if isinstance(no,ast.Constant) and isinstance(no.value,(int,float)):return no.value
    if isinstance(no,ast.Name):return amb[no.id]
    if isinstance(no,ast.UnaryOp) and isinstance(no.op,ast.USub):return -_avalia(no.operand,amb)
    if isinstance(no,ast.BinOp) and type(no.op) in _OP:return _OP[type(no.op)](_avalia(no.left,amb),_avalia(no.right,amb))
    raise ValueError(f'expressão não permitida: {ast.dump(no)}')
def carrega(caminho,externos=None):
    "Lê a tabela e devolve (valores, linhas). externos: valores ainda definidos no código, usados como nomes."
    externos=dict(externos or {});rd=csv.DictReader(open(caminho,newline='',encoding='utf-8'));L=list(rd)
    if rd.fieldnames!=CAMPOS:raise ValueError(f'medidas.csv: cabeçalho {rd.fieldnames} diferente de {CAMPOS}')
    erros=[];vistos={};arv={};ep={}
    for i,l in enumerate(L,2):
        if None in l or None in l.values():erros.append(f'linha {i}: número de campos diferente do cabeçalho (vírgula sem aspas?)');continue
        try:ep[l['nome'].strip()]=epocas(l['epoca'])
        except ValueError as e:erros.append(f'linha {i}: {e}')
        n=l['nome'].strip()
        if not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*',n):erros.append(f'linha {i}: nome inválido {n!r}')
        if n in vistos:erros.append(f'linha {i}: nome repetido {n} (também na linha {vistos[n]})')
        if n in externos:erros.append(f'linha {i}: {n} está na tabela e também foi passado como externo')
        if l['situacao'] not in SITUACOES:erros.append(f'linha {i}: situação {l["situacao"]!r} desconhecida')
        vistos[n]=i
        try:arv[n]=ast.parse(l['valor'].strip(),mode='eval')
        except SyntaxError as e:erros.append(f'linha {i}: valor {l["valor"]!r} não é expressão: {e}')
    if erros:raise ValueError('medidas.csv inválida:\n  '+'\n  '.join(erros))
    dep={n:_nomes(a) for n,a in arv.items()}
    for n,d in dep.items():
        f=d-set(arv)-set(externos)
        if f:erros.append(f'{n}: usa nomes não definidos {sorted(f)}')
    for n,d in dep.items():  # coerência de época
        if n not in ep:continue
        dd=set().union(*(ep[x] for x in d if x in ep))-SEM_DATA_CONCRETA
        if ep[n]=={'nenhuma'} and dd:erros.append(f'{n}: época nenhuma, mas depende de valores observados ({sorted(dd)})')
        elif ep[n]!={'nenhuma'} and not dd<=ep[n]:erros.append(f'{n}: época {sorted(ep[n])} sem as épocas das dependências {sorted(dd-ep[n])}')
    if erros:raise ValueError('medidas.csv inválida:\n  '+'\n  '.join(erros))
    val=dict(externos);feitos=set();visitando=set()
    def resolve(n,cad=()):
        if n in feitos or n in externos:return
        if n in visitando:raise ValueError('ciclo em medidas.csv: '+' -> '.join(cad+(n,)))
        visitando.add(n)
        for d in dep[n]:resolve(d,cad+(n,))
        val[n]=_avalia(arv[n],val);visitando.discard(n);feitos.add(n)
    for n in arv:resolve(n)
    return {n:val[n] for n in arv},{l['nome'].strip():l for l in L}
if __name__=='__main__':
    import sys
    v,L=carrega(sys.argv[1] if len(sys.argv)>1 else 'data/rogacionista/medidas.csv',{k:0. for k in sys.argv[2:]})
    for n,x in v.items():print(f"{n:10s} = {x!r:22s} {L[n]['situacao']:9s} {L[n]['valor']}")

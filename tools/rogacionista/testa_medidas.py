# Testes do leitor da tabela de medidas (medidas.py): cada erro de formato tem de ser acusado, e a tabela real tem de
# carregar. Uso: testa_medidas.py   (sai com código 1 se algum teste falhar)
import sys,os,tempfile;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from medidas import carrega,CAMPOS
H=','.join(CAMPOS);falhas=0
CASOS={'ciclo':'A,B+1,m,medida,,,,,,,2024-02\nB,A*2,m,medida,,,,,,,2024-02','indefinido':'A,C+1,m,medida,,,,,,,2024-02','repetido':'A,1,m,medida,,,,,,,2024-02\nA,2,m,medida,,,,,,,2024-02',
'chamada':"f,1,m,medida,,,,,,,2024-02\nA,f(1),m,medida,,,,,,,2024-02",'situacao':'A,1,m,chute,,,,,,,2024-02','nome':'1A,1,m,medida,,,,,,,2024-02',
'época fora do vocabulário':'A,1,m,medida,,,,,,,2019','época vazia':'A,1,m,medida,,,,,,,','nenhuma combinada':'A,1,m,suposta,,,,,,,nenhuma+2016',
'derivada sem a época da dependência':'A,1,m,medida,,,,,,,2016\nB,A+1,m,derivada,,,,,,,2024-02',
'suposta dependendo de observada':'A,1,m,medida,,,,,,,2024-02\nB,A+1,m,suposta,,,,,,,nenhuma',
'campo a mais (vírgula sem aspas)':'A,1,m,medida,,,,,,nota com 3,37 dentro,2024-02'}
MOTIVO={'ciclo':'ciclo','indefinido':'não definidos','repetido':'repetido','chamada':'não permitida','situacao':'situação','nome':'nome inválido',
'época fora do vocabulário':'época desconhecida','época vazia':'época vazia','nenhuma combinada':'não se combina',
'derivada sem a época da dependência':'sem as épocas das dependências','suposta dependendo de observada':'depende de valores observados',
'campo a mais (vírgula sem aspas)':'número de campos'}  # o erro tem de ser acusado pelo motivo certo
for k,c in CASOS.items():
    f=tempfile.NamedTemporaryFile('w',suffix='.csv',delete=False);f.write(H+'\n'+c+'\n');f.close()
    try:carrega(f.name);print('FALHA: não acusou',k);falhas+=1
    except ValueError as e:
        if MOTIVO[k] in str(e):print('ok:',k,'acusado')
        else:print('FALHA:',k,'acusado por outro motivo:',str(e).replace(chr(10),' '));falhas+=1
    os.unlink(f.name)
f=tempfile.NamedTemporaryFile('w',suffix='.csv',delete=False);f.write('nome,valor\nA,1\n');f.close()
try:carrega(f.name);print('FALHA: cabeçalho errado aceito');falhas+=1
except ValueError:print('ok: cabeçalho acusado')
os.unlink(f.name)
f=tempfile.NamedTemporaryFile('w',suffix='.csv',delete=False);f.write(H+'\nZ,FF+3.0,m,suposta,,,,,,,nenhuma\nS,45.78+.55,m,medida,,,,,,,2024-02\n');f.close()
v,_=carrega(f.name,{'FF':3.37});os.unlink(f.name)
if v['Z']!=3.37+3.0 or v['S']!=45.78+.55:print('FALHA: valor diferente da conta em Python');falhas+=1
else:print('ok: valores idênticos bit a bit à conta em Python')
v,L=carrega('data/rogacionista/medidas.csv',{'FF':3.37,'GW':-7.8,'CU1':-14.5});print(f'ok: tabela real carrega ({len(v)} medidas)')
f=tempfile.NamedTemporaryFile('w',suffix='.csv',delete=False);f.write(H+'\nA,1,m,medida,,,,,,,2016+2024-02\nB,A+1,m,derivada,,,,,,,2024-02+2016\nC,1,m,suposta,,,,,,,nenhuma\nD,C*2,m,suposta,,,,,,,nenhuma\n');f.close()
try:carrega(f.name);print('ok: épocas combinadas e suposta sobre suposta aceitas')
except ValueError as e:print('FALHA: épocas válidas recusadas:',e);falhas+=1
os.unlink(f.name)
sys.exit(1 if falhas else 0)

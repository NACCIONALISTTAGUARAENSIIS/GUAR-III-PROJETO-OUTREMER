# Testes do leitor da tabela de medidas (medidas.py): cada erro de formato tem de ser acusado, e a tabela real tem de
# carregar. Uso: testa_medidas.py   (sai com código 1 se algum teste falhar)
import sys,os,tempfile;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from medidas import carrega,CAMPOS
H=','.join(CAMPOS);falhas=0
CASOS={'ciclo':'A,B+1,m,medida,,,,,,\nB,A*2,m,medida,,,,,,','indefinido':'A,C+1,m,medida,,,,,,','repetido':'A,1,m,medida,,,,,,\nA,2,m,medida,,,,,,',
'chamada':"A,abs(1),m,medida,,,,,,",'situacao':'A,1,m,chute,,,,,,','nome':'1A,1,m,medida,,,,,,'}
for k,c in CASOS.items():
    f=tempfile.NamedTemporaryFile('w',suffix='.csv',delete=False);f.write(H+'\n'+c+'\n');f.close()
    try:carrega(f.name);print('FALHA: não acusou',k);falhas+=1
    except ValueError as e:print('ok:',k,'acusado')
    os.unlink(f.name)
f=tempfile.NamedTemporaryFile('w',suffix='.csv',delete=False);f.write('nome,valor\nA,1\n');f.close()
try:carrega(f.name);print('FALHA: cabeçalho errado aceito');falhas+=1
except ValueError:print('ok: cabeçalho acusado')
os.unlink(f.name)
f=tempfile.NamedTemporaryFile('w',suffix='.csv',delete=False);f.write(H+'\nZ,FF+3.0,m,suposta,,,,,,\nS,45.78+.55,m,medida,,,,,,\n');f.close()
v,_=carrega(f.name,{'FF':3.37});os.unlink(f.name)
if v['Z']!=3.37+3.0 or v['S']!=45.78+.55:print('FALHA: valor diferente da conta em Python');falhas+=1
else:print('ok: valores idênticos bit a bit à conta em Python')
v,L=carrega('data/rogacionista/medidas.csv',{'FF':3.37,'GW':-7.8,'CU1':-14.5});print(f'ok: tabela real carrega ({len(v)} medidas)')
sys.exit(1 if falhas else 0)

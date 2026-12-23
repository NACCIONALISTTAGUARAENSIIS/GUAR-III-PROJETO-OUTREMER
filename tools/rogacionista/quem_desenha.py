# Quais linhas do gerador desenham as faces que passam por um ponto (23/12/2026). Feita para os empates: empates.py dá o plano e o ponto, esta dá as duas peças.
# Roda uma cópia instrumentada do gerador (~40 s) e escreve só em SAIDA. Uso: COMODOS=arquivo.json quem_desenha.py O SAIDA "eixo:coord:x:y" ...
# eixo u, v ou z; x e y são as outras duas coordenadas, na ordem u, v, z; tudo em alturas do MODELO. Ex.: v:-4.35:19.47:3.14
# A linha citada é a do gerador original. SAIDA precisa de um superficies_foto.json, como em qualquer construção
import sys,os,subprocess,tempfile
O,SAI=sys.argv[1:3];aqui=os.path.dirname(os.path.abspath(__file__));s=open(f'{aqui}/modelo_patio.py').read()
a="def quad(a_,b,c,d,col):tri([a_,b,c],col);tri([a_,c,d],col)\n";assert s.count(a)==1,'quad() mudou no gerador: atualizar esta ferramenta'
novo='''import traceback as _tb
_Q=[('uvz'.index(q.split(':')[0]),)+tuple(map(float,q.split(':')[1:])) for q in %r]
def quad(a_,b,c,d,col):
    P_=geo.z_modelo(np.array([a_,b,c,d],float));mn,mx=P_.min(0),P_.max(0)
    for e_,c_,x_,y_ in _Q:
        o_=[k for k in range(3) if k!=e_]
        if mx[e_]-mn[e_]<.05 and abs(mn[e_]-c_)<.006 and mn[o_[0]]-.01<=x_<=mx[o_[0]]+.01 and mn[o_[1]]-.01<=y_<=mx[o_[1]]+.01:
            print('QUEM','uvz'[e_],c_,'de',mn.round(3).tolist(),'a',mx.round(3).tolist(),'cor',np.round(col,2).tolist(),'linhas',[f.lineno-_N for f in _tb.extract_stack()[:-1]][:4],flush=True)
    tri([a_,b,c],col);tri([a_,c,d],col)
'''%(sys.argv[3:],);novo=novo.replace('_N for',f'{novo.count(chr(10))-1} for')
with tempfile.NamedTemporaryFile('w',suffix='.py',dir=SAI,delete=False) as f:f.write(s.replace(a,novo))
try:r=subprocess.run([sys.executable,f.name,O,SAI,f'{SAI}/pecas_quem.csv'],capture_output=True,text=True,env=dict(os.environ,PYTHONPATH=aqui+':'+os.environ.get('PYTHONPATH','')))
finally:os.unlink(f.name)
L=sorted({x for x in r.stdout.splitlines() if x.startswith('QUEM')});print('\n'.join(L) or 'nenhuma face nesses pontos')
if r.returncode:print(r.stderr[-800:]);sys.exit(1)

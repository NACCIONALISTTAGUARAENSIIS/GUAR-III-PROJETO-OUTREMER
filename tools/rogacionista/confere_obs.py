# Recalcula as medidas de data/rogacionista/medidas.csv a partir das observações brutas (campo `observacao`) com as
# poses atuais de poses_entrada.json, e mostra a diferença para o valor gravado na tabela.
# Com --alt esfera=altura (uma ou mais), mostra também o valor que sairia com outra altura de câmera acima do piso
# (as distâncias lidas na planta do piso escalam com a altura; ângulos não mudam).
# Tipos de observação:
#   tipo=dist_piso esf=E alt=A dist=D dir=±u|±v   distância horizontal da câmera à base da parede, lida na planta do
#                                                  piso retificada com a câmera a A m do piso → coordenada da parede
#   tipo=raio_parede esf=E h=H rumo=R parede=u:X|v:Y   (X, Y: número ou expressão com nomes da tabela) rumo (bússola, calculado com o rumo da esfera H) até um ponto
#                                                  numa parede conhecida → a outra coordenada do ponto
#   tipo=elev esf=E alt=A el=EL dist=D             elevação de um ponto numa parede à distância horizontal D (lida
#                                                  com a câmera a A m) → altura do ponto acima do piso
# A coluna 'recalc.' usa a altura atual de cada câmera (z da pose − FF), não a altura gravada na observação.
# Uso: confere_obs.py [--alt 55=2.0 ...]
import sys,json,math,csv
import geo  # geometria canônica (inclinação exata, rumo do eixo, poses)
AX=geo.AX
PE=json.load(open('data/rogacionista/poses_entrada.json'))
alt_nova={}
if '--alt' in sys.argv:
    for a in sys.argv[sys.argv.index('--alt')+1:]:
        e,x=a.split('=');alt_nova[int(e)]=float(x)
def obs(s):return dict(p.split('=',1) for p in s.split())
import ast
def expr(txt,amb):
    "valor numérico ou expressão com nomes da tabela (mesmo avaliador restrito de medidas.py)"
    from medidas import _avalia
    return float(_avalia(ast.parse(txt,mode='eval'),amb))
def recalcula(o,nova=None,amb=None):
    e=int(o['esf']);u,v,h,z=geo.pose(e);t=o['tipo'];amb=amb if amb is not None else V
    if t=='dist_piso':
        d=float(o['dist'])*((nova/float(o['alt'])) if nova else 1.);sg=1 if o['dir'][0]=='+' else -1
        return (u if o['dir'][1]=='u' else v)+sg*d
    if t=='raio_parede':
        rumo=float(o['rumo'])-float(o['h'])+h;th=math.radians(rumo-AX);ex,val=o['parede'].split(':',1);val=expr(val,amb)
        if ex=='v':return u+(val-v)/math.tan(th)
        return v+(val-u)*math.tan(th)
    if t=='elev':
        a=nova if nova else float(o['alt']);d=float(o['dist'])*((nova/float(o['alt'])) if nova else 1.)
        return a+d*math.tan(math.radians(float(o['el'])))
    raise ValueError('tipo desconhecido '+t)
sys.path.insert(0,'tools/rogacionista');from medidas import carrega
FF=geo.FF_LEITURA;V,L=carrega('data/rogacionista/medidas.csv',{'FF':FF,'GW':-7.8,'CU1':-14.5})
print(f"{'medida':10s} {'tabela':>8s} {'recalc.':>8s} {'dif.':>6s}"+(''.join(f'  {"alt "+str(k)+"="+str(x):>12s}' for k,x in alt_nova.items()))+'   observação')
# cenários de outra altura: primeiro as medidas lidas na planta do piso (paredes), depois as que dependem delas
CEN={}
for k,x in alt_nova.items():
    amb=dict(V)
    for n,l in L.items():
        o=obs(l['observacao']) if l['observacao'].strip() else None
        if o and o['tipo']=='dist_piso' and int(o['esf'])==k:amb[n]=recalcula(o,x)
    CEN[k]=amb
for n,l in L.items():
    if not l['observacao'].strip():continue
    o=obs(l['observacao']);e=int(o['esf']);r=recalcula(o,float(geo.z_leitura([PE[str(e)][0],PE[str(e)][1],PE[str(e)][3]])[2])-FF)  # altura atual da câmera = z da pose − piso (FF)
    ext=''.join(f'  {recalcula(o,x if e==k else None,CEN[k]):12.3f}' for k,x in alt_nova.items())
    print(f"{n:10s} {V[n]:8.3f} {r:8.3f} {r-V[n]:+6.2f}{ext}   {l['observacao']}")

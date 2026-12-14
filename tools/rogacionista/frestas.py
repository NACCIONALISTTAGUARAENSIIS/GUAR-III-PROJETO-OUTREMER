# Frestas vistas no visualizador (13/12/2026). O empates.py acha faces coplanares; uma fresta entre duas peças que não se tocam
# (um degrau de telha aberto, um painel que para antes do pilar, um rasgo de parede) não empata com nada e passava. Aqui o próprio
# visualizador desenha, de cada ponto de vista, as 6 faces de um cubo com fundo magenta (frestas_visor.js), e cada componente de
# fundo cercado de peças é medido: o raio do pixel semente tem de escapar (senão é cor que só parece magenta), e os raios dos
# pixels logo depois do fim do fundo, para a direita, esquerda, cima e baixo, batem nas duas bordas da fresta. Largura = pixels de
# fundo atravessados × ângulo do pixel × distância à borda mais perto; dt = diferença de distância entre as duas bordas.
# Separa as finas (< 3 cm, dt < 10 cm: frestas de encontro) e as médias (3 a 30 cm, dt < 30 cm) e agrupa por célula de 0,5 m e
# par de malhas e cores, com um exemplo (ponto de vista e ponto da fresta em u, v, z) para achar as peças (origem_empate.py dá a
# linha do gerador). Muita coisa é legítima: céu entre barras de cerca, grade e guarda-corpo, telas. Cada grupo é conferido nas
# fotos que veem o ponto (sobrepoe.py, recorte das esferas) antes de mudar o modelo.
# Uso: frestas.py pontos destino [--extra "u,v,z;..."] [--sem-esferas]
#        → destino_uvz.json (u, v, z) e destino_visor.json (coordenadas do three.js, para PTS em frestas_visor.js)
#      frestas.py classifica modelo.glb destino_uvz.json varredura.json [grupos a listar, padrão 40]
#        (varredura.json = window.OUT2; o modelo tem de ser o mesmo que estava no visualizador)
import sys,json,math,collections,numpy as np
import geo
import open3d as o3d
import cena_glb
arg=sys.argv[1:]
def opc(n,pad):return arg[arg.index(n)+1] if n in arg else pad
if arg[0]=='pontos':
    pts=[] if '--sem-esferas' in arg else [(f'esfera {e}',*[float(x) for x in np.array(geo.pose(e))[[0,1,3]]]) for e in geo.esferas_com_pose()]
    for s in [s for s in opc('--extra','').split(';') if s.strip()]:
        u,v,z=map(float,s.split(','));pts.append((f'extra ({u:g}; {v:g}; {z:g})',u,v,z))
    json.dump([[n,round(u,3),round(v,3),round(z,3)] for n,u,v,z in pts],open(arg[1]+'_uvz.json','w'),ensure_ascii=False)
    W=geo.W3(np.array([[u,v,z] for _,u,v,z in pts]))
    json.dump([[n,*[round(float(x),3) for x in w]] for (n,*_),w in zip(pts,W)],open(arg[1]+'_visor.json','w'),ensure_ascii=False)
    print(len(pts),'pontos de vista');sys.exit(0)
assert arg[0]=='classifica'
_,CC,TT=cena_glb.cena(arg[1],tudo=True);NOME=list(cena_glb.NOME);P=json.load(open(arg[2]));OUT=json.load(open(arg[3]));NG=int(arg[4]) if len(arg)>4 else 40
sc=cena_glb.monta(TT);N=512;DIRS=[(0,0),(90,0),(180,0),(270,0),(0,89.9),(0,-89.9)];PIX=math.radians(90)/N
def en_uv(E,N_,Z):U,V=geo.en_para_uv(E,N_);return np.array([float(U),float(V),Z])
def base(a,p):  # câmera de PREP (ordem YXZ: guinada −a, arfagem p) em (u, v, z): frente, direita, cima
    a,p=math.radians(a),math.radians(p)
    return en_uv(math.cos(p)*math.sin(a),math.cos(p)*math.cos(a),math.sin(p)),en_uv(math.cos(a),-math.sin(a),0),en_uv(-math.sin(p)*math.sin(a),-math.sin(p)*math.cos(a),math.cos(p))
BASES=[base(*d) for d in DIRS]
def dirpx(f,x,y):
    fr,rt,up=BASES[f];d=fr+((x+.5)/N*2-1)*rt+((y+.5)/N*2-1)*up;return d/np.linalg.norm(d)
Os=[];Ds=[];meta=[]
for c,(i,f,sx,sy,n,w,h,R_,L_,U_,D_) in enumerate(OUT):
    o=P[i][1:]
    for lado,(x,y,s) in zip('rlud',(R_,L_,U_,D_)):
        if 0<=x<N and 0<=y<N:Os.append(o);Ds.append(dirpx(f,x,y));meta.append((c,lado,s))
    Os.append(o);Ds.append(dirpx(f,sx,sy));meta.append((c,'s',0))
r=sc.cast_rays(o3d.core.Tensor(np.concatenate([np.array(Os,'f4'),np.array(Ds,'f4')],1)));t=r['t_hit'].numpy();g=r['primitive_ids'].numpy().astype(np.int64)
por=collections.defaultdict(dict)
for k,(c,lado,s) in enumerate(meta):
    ok=np.isfinite(t[k]);por[c][lado]=(float(t[k]) if ok else math.inf,int(g[k]) if ok else -1,s,np.array(Os[k])+np.array(Ds[k])*(t[k] if ok else 0))
F=[];SEM=collections.Counter()
for c,d in por.items():
    i,f,sx,sy,n,w,h=OUT[c][:7]
    if d['s'][1]>=0:SEM[NOME[d['s'][1]]]+=1;continue
    pares=[]
    for a,b in (('r','l'),('u','d')):
        if a in d and b in d and d[a][1]>=0 and d[b][1]>=0:pares.append(((d[a][2]+d[b][2]-1)*PIX*min(d[a][0],d[b][0]),abs(d[a][0]-d[b][0]),a,b))
    if not pares:continue
    larg,dt,a,b=min(pares);ga,gb=d[a][1],d[b][1]
    F.append(dict(ponto=P[i][0],f=f,larg=larg,dt=dt,q=((d[a][3]+d[b][3])/2).round(2).tolist(),malhas=tuple(sorted((NOME[ga],NOME[gb]))),cores=tuple(sorted((tuple(np.round(CC[ga],2).tolist()),tuple(np.round(CC[gb],2).tolist()))))))
print(f'{len(OUT)} componentes de fundo cercados; {sum(SEM.values())} cuja semente bate numa peça (cor parecida com o fundo ou serrilhado de barras finas): {dict(SEM.most_common(5))}')
print(f'{len(F)} com peça dos dois lados')
for nome,sel in (('finas (< 3 cm, dt < 10 cm)',[x for x in F if x['larg']<.03 and x['dt']<.1]),('médias (3 a 30 cm, dt < 30 cm)',[x for x in F if .03<=x['larg']<.3 and x['dt']<.3])):
    G=collections.defaultdict(list)
    for x in sel:G[(tuple(round(c*2)/2 for c in x['q']),x['malhas'],x['cores'])].append(x)
    print(f'== {nome}: {len(sel)} componentes, {len({x["ponto"] for x in sel})} pontos de vista, {len(G)} grupos')
    for k,L in sorted(G.items(),key=lambda kv:-len({x['ponto'] for x in kv[1]}))[:NG]:
        x=L[0];pts={y['ponto'] for y in L};es=sorted(p for p in pts if p.startswith('esfera'))
        print(f"  {len(pts):4d} pontos {len(L):4d} comp  larg {min(y['larg'] for y in L)*100:.1f}-{max(y['larg'] for y in L)*100:.1f} cm  em {x['q']}  {'/'.join(k[1])}  cores {k[2][0]} {k[2][1]}  ex {x['ponto']}{'  esferas '+','.join(e.split()[1] for e in es[:8]) if es else ''}")

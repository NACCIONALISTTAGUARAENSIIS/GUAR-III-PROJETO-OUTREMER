# Varredura de frestas por raios, sem o visualizador (21/12/2026). Faz o mesmo que frestas_visor.js no Chrome: para cada ponto de
# vista, as 6 faces de um cubo (90°, 512 px); cada componente de fundo (raio sem acerto) que NÃO toca a borda da face é gravado
# com o pixel semente (o primeiro na ordem de varredura de readPixels: y de baixo para cima, depois x) e quantos pixels de fundo há
# a partir dele para a direita, a esquerda, cima e baixo. A saída tem o formato de window.OUT2 e vai para frestas.py classifica.
# Por que existe: a varredura no Chrome levou cerca de 4,6 pontos por minuto e parou no ponto 300 de 1 496 (21/12/2026, cel77),
# e a fenda dos cantos do ginásio (10 cm, achada pelo aprofunda.py) não tinha sido vista por nenhuma ferramenta.
# Diferença do Chrome: as telas são planos cheios (cena_glb com tudo=True), não a textura com furos; o que só aparece pelos furos
# da tela, e o que é efeito do desenho (z-fighting, plano de corte perto) não entra. Vidro conta como peça, como no visualizador.
# Uso: frestas_raios.py modelo.glb pontos_uvz.json saida.json [i0 i1]
import sys,json,math,numpy as np,open3d as o3d,scipy.ndimage as ndi
import cena_glb,geo
G,PF,SA=sys.argv[1:4];P=json.load(open(PF));i0=int(sys.argv[4]) if len(sys.argv)>4 else 0;i1=int(sys.argv[5]) if len(sys.argv)>5 else len(P)
sc,_,_=cena_glb.cena(G,tudo=True);N=512
def en_uv(E,N_,Z):U,V=geo.en_para_uv(E,N_);return np.array([float(U),float(V),Z])
def base(a,p):  # a mesma de frestas.py (câmera do visualizador, ordem YXZ)
    a,p=math.radians(a),math.radians(p)
    return en_uv(math.cos(p)*math.sin(a),math.cos(p)*math.cos(a),math.sin(p)),en_uv(math.cos(a),-math.sin(a),0),en_uv(-math.sin(p)*math.sin(a),-math.sin(p)*math.cos(a),math.cos(p))
BASES=[base(*d) for d in ((0,0),(90,0),(180,0),(270,0),(0,89.9),(0,-89.9))]
s_=(np.arange(N)+.5)/N*2-1;X,Y=np.meshgrid(s_,s_)  # Y[y,x]: linha y de baixo para cima, como readPixels
DF=[]
for fr,rt,up in BASES:
    d=fr[None,None]+X[...,None]*rt[None,None]+Y[...,None]*up[None,None];DF.append((d/np.linalg.norm(d,axis=2,keepdims=True)).reshape(-1,3).astype('f4'))
out=[]
for i in range(i0,min(i1,len(P))):
    o=np.array(P[i][1:],'f4')
    for f in range(6):
        t=sc.cast_rays(o3d.core.Tensor(np.concatenate([np.tile(o,(N*N,1)),DF[f]],1)))['t_hit'].numpy()
        M=~np.isfinite(t.reshape(N,N))
        if not M.any():continue
        L,n=ndi.label(M)  # vizinhança de 4, como o preenchimento do JS
        borda=set(np.unique(np.r_[L[0],L[-1],L[:,0],L[:,-1]]).tolist())
        obj=ndi.find_objects(L)
        for lab in range(1,n+1):
            if lab in borda:continue
            sl=obj[lab-1];sub=L[sl]==lab;ys,xs=np.nonzero(sub);k=np.argmin(ys*N+xs);sy,sx=ys[k]+sl[0].start,xs[k]+sl[1].start
            def w(dx,dy):
                x,y,s=sx,sy,0
                while 0<=x<N and 0<=y<N and M[y,x] and s<200:x+=dx;y+=dy;s+=1
                return [int(x),int(y),s]
            out.append([i,f,int(sx),int(sy),int(sub.sum()),int(sl[1].stop-sl[1].start),int(sl[0].stop-sl[0].start),w(1,0),w(-1,0),w(0,1),w(0,-1)])
    if i%50==0:print('ponto',i,'componentes',len(out),flush=True)
json.dump(out,open(SA,'w'));print('fim',len(out),'componentes em',i1-i0,'pontos')

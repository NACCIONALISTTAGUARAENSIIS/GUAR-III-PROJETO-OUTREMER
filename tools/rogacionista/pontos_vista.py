# Pontos de vista para o empates.py (--extra) além das esferas e dos centros de cômodo (10/12/2026). As esferas e os 22 centros
# deixavam de fora a maior parte do que o usuário vê andando no visualizador: a arquibancada do ginásio tinha 176 mil raios de
# empate vistos de dentro e nenhum visto das esferas.
# Uso (da raiz do repositório):
#   pontos_vista.py dentro modelo.glb [passo=2,5]   grade nos três níveis, 1,6 m acima do piso achado por raio para baixo,
#                                                   a 0,35 m ou mais de qualquer face, sem os pontos dentro de sólidos fechados
#   pontos_vista.py fora                            elipse de 16 direções em volta do prédio (centro u 5, v 0; semieixos 45 e 70)
#                                                   a 1,7 e 12 m, e grade de 10 × 12 m a 30 m
# Saída: "u,v,z;u,v,z;..." na saída padrão; contagem na de erro.
# Dentro de sólido fechado (bloco do palco, caixa do pátio): de 26 direções, mais da metade das faces atingidas está de costas.
# O sinal de "de frente" é calibrado em dois pontos altos fora do prédio. O número de enrolamento (libigl) foi testado e não
# serve aqui: 59 % dos triângulos são lâminas abertas e não há limiar limpo (diário, 10/12/2026).
import sys,math,numpy as np
if sys.argv[1]=='fora':
    P=[]
    for k in range(16):
        a=2*math.pi*k/16;u,v=round(5+45*math.cos(a),1),round(70*math.sin(a),1)
        P+=[(u,v,1.7),(u,v,12.)]
    P+=[(float(u),float(v),30.) for u in range(-30,41,10) for v in range(-60,61,12)]
    print(len(P),file=sys.stderr);print(';'.join('%g,%g,%g'%p for p in P));sys.exit()
import open3d as o3d
from cena_glb import cena,monta
_,_,TT=cena(sys.argv[2]);PASSO=float(sys.argv[3]) if len(sys.argv)>3 else 2.5;sc=monta(TT)
nrm=np.cross(TT[:,1]-TT[:,0],TT[:,2]-TT[:,0])
def raios(p,D):
    r=sc.cast_rays(o3d.core.Tensor(np.concatenate([np.tile(np.array(p,'f4'),(len(D),1)),D],1).astype('f4')))
    return r['t_hit'].numpy(),r['primitive_ids'].numpy()
D14=np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1],[1,1,0],[1,-1,0],[-1,1,0],[-1,-1,0],[1,0,1],[-1,0,1],[0,1,1],[0,-1,1]],'f4');D14/=np.linalg.norm(D14,axis=1)[:,None]
D26=np.array([(a,b,c) for a in (-1,0,1) for b in (-1,0,1) for c in (-1,0,1) if (a,b,c)!=(0,0,0)],'f4');D26/=np.linalg.norm(D26,axis=1)[:,None]
out=[]
for z0 in (2.9,6.6,9.9):
    G=np.array([[u,v,z0] for u in np.arange(-24,28,PASSO) for v in np.arange(-46,54,PASSO)],'f4')
    t=sc.cast_rays(o3d.core.Tensor(np.concatenate([G,np.tile([0,0,-1],(len(G),1))],1).astype('f4')))['t_hit'].numpy()
    for g,tt in zip(G,t):
        if not np.isfinite(tt) or tt>3. or g[2]-tt<-.5:continue
        p=np.array([g[0],g[1],g[2]-tt+1.6],'f4')
        if raios(p,D14)[0].min()>=.35:out.append(p)
out=np.unique(np.round(np.array(out),2),axis=0)
def sinais(p):
    t,pid=raios(p,D26);ok=np.isfinite(t);return np.sign((nrm[pid[ok].astype(np.int64)]*D26[ok]).sum(1)),t[ok]
SGF=int(np.sign(sinais((5,-60,40))[0].sum()+sinais((5,0,60))[0].sum()))  # sinal das faces vistas de frente
ok=[]
for p in out:
    s,t=sinais(p)
    if len(t) and (t.min()<.35 or (s==-SGF).mean()>.5):continue
    ok.append(tuple(map(float,p)))
print(len(out),'→',len(ok),file=sys.stderr);print(';'.join('%.2f,%.2f,%.2f'%p for p in ok))

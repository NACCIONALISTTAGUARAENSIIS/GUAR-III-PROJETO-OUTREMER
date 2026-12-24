# Piso e forro do bloco oeste sem falta de peça: raios verticais a cada 1 cm (ou PASSO) entre u -21 e -8, v -46 a 17, nos dois andares, em dois GLB (24/12/2026)
# Uso: fendas_divisa.py ANTES.glb DEPOIS.glb DU [passo]      Só conta o ponto que no ANTES tem peça e no DEPOIS não, aceitando qualquer ponto de ANTES a até DU a leste ou a oeste. Saída 1 se sobrar mancha > 20 cm²
# Motivo: furos_chao.py (5 cm) e as plantas não mostraram um triângulo de 0,5 m sem piso na divisa do deslocamento do bloco; apareceu no Chrome como um risco claro
import sys,numpy as np,open3d as o3d,cena_glb
from scipy import ndimage as nd
A,B=(cena_glb.cena(g)[0] for g in sys.argv[1:3]);DU=float(sys.argv[3]);K=float(sys.argv[4]) if len(sys.argv)>4 else .01
us=np.arange(-21,-8,K)+K*.37;vs=np.arange(-46,17,K)+K*.41;U,V=np.meshgrid(us,vs,indexing='ij');w=int(DU/K)+2;erro=0
for nome,z0,s,lim in (('piso do térreo',1.6,-1,1.75),('forro do térreo',2.2,1,2.2),('piso de cima',4.6,-1,2.2),('cobertura de cima',4.6,1,5.5)):
    r=np.stack([U.ravel(),V.ravel(),np.full(U.size,z0),0*U.ravel(),0*U.ravel(),np.full(U.size,float(s))],1).astype('f4');F=[(S.cast_rays(o3d.core.Tensor(r))['t_hit'].numpy()>lim).reshape(U.shape) for S in (A,B)]
    novo=F[1]&~nd.maximum_filter1d(F[0],2*w+1,axis=0);l,n=nd.label(novo,np.ones((3,3)));k=0
    ar=nd.sum(novo,l,range(1,n+1))*K*K*1e4 if n else []
    for i,(q,a) in enumerate(zip(nd.find_objects(l),ar)):
        if a>20:k+=1;print('  %s: %7.0f cm²  u %.2f..%.2f  v %.2f..%.2f'%(nome,a,us[q[0].start],us[q[0].stop-1],vs[q[1].start],vs[q[1].stop-1]))
    print(nome,'manchas novas acima de 20 cm²:',k,'; menores:',n-k);erro|=k>0
sys.exit(erro)

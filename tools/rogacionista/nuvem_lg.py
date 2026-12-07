# Nuvem de pontos pelas fotos x modelo: triangula os casamentos SuperPoint + LightGlue de cada par de esferas
# (com as poses ajustadas, se houver) e mede a distância de cada ponto à superfície mais próxima do modelo.
# Ponto real longe de qualquer superfície = peça que falta, peça fora do lugar ou pose errada.
# Filtros: resíduo epipolar < 0,004 rad, paralaxe ≥ 2°, ponto à frente das duas câmeras e incerteza de profundidade
# (d·0,003/sen paralaxe) < 0,15 m. A distância vem da transformada de distância de uma voxelização do GLB a 0,1 m
# (sem vidros, telas e foto aérea). Os pontos fora (> 0,35 m) são agrupados em blocos de 0,6 m e listados.
# Uso: nuvem_lg.py dir_casamentos modelo.glb saida_dir [poses_ajuste_global.json]
import sys,os,json,glob,math,struct,numpy as np,cv2
from scipy import ndimage as ni
D,GLB,SA=sys.argv[1:4];AJG=sys.argv[4] if len(sys.argv)>4 else None;os.makedirs(SA,exist_ok=True)
AX=83.1;VX=.1;LIM=.35
PE=json.load(open('data/rogacionista/poses_entrada.json'));AJ=json.load(open('data/rogacionista/ajuste_patio.json'))['esferas']
def pose(e):
    if AJG:
        G=json.load(open(AJG))['esferas']
        if str(e) in G:return G[str(e)]['ajustada']
    if str(e) in PE:u,v,h,z=PE[str(e)];return [u,v,z,h]
    u,v,h=AJ[str(e)];return [u,v,5.12 if e in (43,44,45,46,47,48) else 1.75,h]
def vec(az,el,h):
    th=np.radians(az-AX+h);e=np.radians(el);return np.stack([np.cos(e)*np.cos(th),np.cos(e)*np.sin(th),np.sin(e)],-1)
PTS=[];ORI=[]
for f in sorted(glob.glob(f'{D}/m*-*.npz')):
    a,b=map(int,os.path.basename(f)[1:-4].split('-'));M=np.load(f);FA,FB=M['FA'].astype('f8'),M['FB'].astype('f8')
    pa,pb=pose(a),pose(b);ca,cb=np.array(pa[:3]),np.array(pb[:3]);ra=vec(FA[:,0],FA[:,1],pa[3]);rb=vec(FB[:,0],FB[:,1],pb[3])
    t=cb-ca;tn=t/np.linalg.norm(t);n=np.cross(tn,rb);r=np.einsum('ij,ij->i',ra,n)/(np.linalg.norm(n,axis=1)+1e-9)
    # ponto médio da menor distância entre os dois raios
    w=ca-cb;A_=1;B_=np.einsum('ij,ij->i',ra,rb);C_=1;D_=ra@w;E_=rb@w;den=A_*C_-B_*B_
    la=(B_*E_-C_*D_)/np.maximum(den,1e-12);lb=(A_*E_-B_*D_)/np.maximum(den,1e-12)
    X=(ca+la[:,None]*ra+cb+lb[:,None]*rb)/2;par=np.arccos(np.clip(B_,-1,1))
    sd=la*.003/np.maximum(np.sin(par),1e-6)
    k=(np.abs(r)<.004)&(par>math.radians(2))&(la>.3)&(lb>.3)&(sd<.15)
    PTS.append(np.c_[X[k],sd[k]]);ORI+= [(a,b)]*int(k.sum())
P=np.concatenate(PTS);ORI=np.array(ORI);print('pontos triangulados',len(P))
# voxelização do modelo na caixa dos pontos
g=open(GLB,'rb').read();jl=struct.unpack('<I',g[12:16])[0];J=json.loads(g[20:20+jl]);B=g[20+jl+8:]
A=math.radians(AX);ux,uy=math.sin(A),math.cos(A);vx,vy=math.cos(A),-math.sin(A)
def ac(i,t,n):
    X=J['accessors'][i];V=J['bufferViews'][X['bufferView']];return np.frombuffer(B,t,X['count']*n,V['byteOffset']).reshape(-1,n)
lo=P[:,:3].min(0)-1.;hi=P[:,:3].max(0)+1.;sh=np.ceil((hi-lo)/VX).astype(int)+1;vol=np.zeros(sh,bool)
for m in J['meshes']:
    if m['name'] in('vidro','piso_aereo') or m['name'].startswith('tela'):continue
    p=m['primitives'][0];Pm=ac(p['attributes']['POSITION'],'f4',3).astype('f8');I=ac(p['indices'],'u4',1).ravel();T=Pm[I].reshape(-1,3,3)
    Q=np.stack([T[...,0]*ux-T[...,2]*uy,T[...,0]*vx-T[...,2]*vy,T[...,1]],-1)
    k=(Q.max(1)>=lo).all(1)&(Q.min(1)<=hi).all(1);Q=Q[k]
    e=np.maximum(np.linalg.norm(Q[:,1]-Q[:,0],axis=1),np.maximum(np.linalg.norm(Q[:,2]-Q[:,1],axis=1),np.linalg.norm(Q[:,0]-Q[:,2],axis=1)))
    kk_=np.clip(np.ceil(e/(VX*.7)).astype(int),1,600)
    for kk in np.unique(kk_):
        sel=Q[kk_==kk];a_,b_=np.meshgrid(np.arange(kk+1),np.arange(kk+1));mm=(a_+b_)<=kk;a_=a_[mm]/kk;b_=b_[mm]/kk
        for c0 in range(0,len(sel),max(1,200000//len(a_))):
            s_=sel[c0:c0+max(1,200000//len(a_))];X=(s_[:,None,0]*(1-a_-b_)[None,:,None]+s_[:,None,1]*a_[None,:,None]+s_[:,None,2]*b_[None,:,None]).reshape(-1,3)
            ix=np.floor((X-lo)/VX).astype(int);ok=((ix>=0)&(ix<sh)).all(1);ix=ix[ok];vol[ix[:,0],ix[:,1],ix[:,2]]=True
dist=ni.distance_transform_edt(~vol)*VX
ix=np.clip(np.floor((P[:,:3]-lo)/VX).astype(int),0,sh-1);dm=dist[ix[:,0],ix[:,1],ix[:,2]]
print(f'distância ao modelo: mediana {np.median(dm):.2f} m; p75 {np.percentile(dm,75):.2f}; p90 {np.percentile(dm,90):.2f}; fora (> {LIM} m): {(dm>LIM).mean()*100:.1f}%')
np.savez_compressed(f'{SA}/nuvem.npz',P=P,dm=dm,ori=ORI)
# por esfera: fração fora
es=sorted({x for o in ORI for x in o})
print('fração de pontos fora, por esfera (pontos dos pares que a incluem):')
print('  '+'  '.join(f'{e}:{(dm[(ORI[:,0]==e)|(ORI[:,1]==e)]>LIM).mean()*100:.0f}%({((ORI[:,0]==e)|(ORI[:,1]==e)).sum()})' for e in es))
# blocos de pontos fora
G=.6;fo=dm>LIM;gi=np.floor(P[fo,:3]/G).astype(int);key,inv,cnt=np.unique(gi,axis=0,return_inverse=True,return_counts=True)
occ={tuple(k):c for k,c in zip(key,cnt) if c>=4}
lab={};nl=0
for k in occ:
    if k in lab:continue
    nl+=1;st=[k];lab[k]=nl
    while st:
        q=st.pop()
        for d_ in np.ndindex(3,3,3):
            r_=(q[0]+d_[0]-1,q[1]+d_[1]-1,q[2]+d_[2]-1)
            if r_ in occ and r_ not in lab:lab[r_]=nl;st.append(r_)
Pf=P[fo];Of=ORI[fo];Df=dm[fo];L=np.array([lab.get(tuple(k),0) for k in gi])
bl=[]
for i in range(1,nl+1):
    s=L==i
    if s.sum()<15:continue
    pr={};[pr.__setitem__(f'{a}-{b}',pr.get(f'{a}-{b}',0)+1) for a,b in Of[s]]
    bl.append((s.sum(),Pf[s,:3].min(0),Pf[s,:3].max(0),np.median(Df[s]),sorted(pr.items(),key=lambda x:-x[1])[:4]))
bl.sort(key=lambda x:-x[0])
print(f'\nblocos de pontos fora do modelo (≥15 pontos): {len(bl)}')
for c,a_,b_,d_,pr in bl[:60]:print(f'{c:5d} pts  u {a_[0]:6.1f}..{b_[0]:6.1f}  v {a_[1]:6.1f}..{b_[1]:6.1f}  z {a_[2]:5.1f}..{b_[2]:5.1f}  dist med {d_:.2f}  pares {pr}')
json.dump([dict(n=int(c),min=a_.round(2).tolist(),max=b_.round(2).tolist(),dist=float(d_),pares=pr) for c,a_,b_,d_,pr in bl],open(f'{SA}/blocos.json','w'),indent=0)
# planta: pontos coloridos pela distância (verde perto, vermelho longe)
S=12;u0,v0=lo[0],lo[1];Wd,Hd=int((hi[0]-lo[0])*S),int((hi[1]-lo[1])*S);im=np.full((Hd,Wd,3),255,np.uint8)
pl=cv2.resize(vol.any(2).T.astype(np.uint8),(Wd,Hd),interpolation=cv2.INTER_NEAREST)>0;im[pl]=(200,200,200)
for (x,y,z,_),d_ in sorted(zip(P,dm),key=lambda q:q[1]):
    c=(0,180,0) if d_<.15 else ((0,200,255) if d_<LIM else (0,0,255));cv2.circle(im,(int((x-u0)*S),int((y-v0)*S)),1,c,-1)
for t in range(int(math.ceil(lo[0])),int(hi[0])+1,5):cv2.putText(im,str(t),(int((t-u0)*S),12),0,.35,(255,0,0),1)
for t in range(int(math.ceil(lo[1])),int(hi[1])+1,5):cv2.putText(im,str(t),(2,int((t-v0)*S)),0,.35,(255,0,0),1)
cv2.imwrite(f'{SA}/planta_nuvem.png',im)

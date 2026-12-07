# Teste de caminhada: voxeliza o modelo, marca pisos e procura caminho a pé entre as fotos ligadas no tour.
# Amostragem dos triângulos determinística por triângulo (sequência de baixa discrepância), para que acrescentar peças em outro lugar não mude o resultado.
# Regras: degrau até 0,22 m por célula, 1,7 m livres acima do piso, corpo de 0,2 m de raio. Vidro, fotos e carteiras não contam como obstáculo.
# Uso: caminhada.py O modelo.glb saida_dir [esfera_inicial]
import sys,json,struct,math,collections,numpy as np,cv2
from scipy import ndimage as ni
O,GLB,SAI=sys.argv[1:4];AX=83.1;G=.1;DZ=.05;U0,U1,V0,V1=-26.,32.,-60.,62.;Z0,Z1=-.1,8.;A=json.load(open('data/rogacionista/ajuste_patio.json'));PE=json.load(open('data/rogacionista/poses_entrada.json'))
b=open(GLB,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);bn=b[20+n+8:]
def ac(i,tp):
    x=J['accessors'][i];v=J['bufferViews'][x['bufferView']];c={'VEC3':3,'SCALAR':1}[x['type']];return np.frombuffer(bn,tp,x['count']*c,v['byteOffset']).reshape(-1,c)
a=math.radians(AX);ux,uy=math.sin(a),math.cos(a);vx,vy=math.cos(a),-math.sin(a)
NU,NV,NZ=int((U1-U0)/G),int((V1-V0)/G),int((Z1-Z0)/DZ);SOL=np.zeros((NU,NV,NZ),bool);PIS=np.zeros((NU,NV,NZ),bool)
rng=np.random.default_rng(0)
for m in J['meshes']:
    if m['name'] in('vidro','carteira','fotos') or m['name'].startswith('tela_') or m['name']=='portao_folhas':continue
    pr=m['primitives'][0];V=ac(pr['attributes']['POSITION'],'f4');I=ac(pr['indices'],'u4').ravel();E_,Z_,N_=V[:,0],V[:,1],-V[:,2];P=np.stack([E_*ux+N_*uy,E_*vx+N_*vy,Z_],1)[I].reshape(-1,3,3)
    nr=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);ar=np.linalg.norm(nr,axis=1)/2;nz=np.abs(nr[:,2])/np.maximum(np.linalg.norm(nr,axis=1),1e-9);ok=(P[:,:,0].max(1)>U0)&(P[:,:,0].min(1)<U1)&(P[:,:,1].max(1)>V0)&(P[:,:,1].min(1)<V1);P=P[ok];ar=ar[ok];nz=nz[ok];cnt=np.clip((ar/.0015).astype(int)+6,6,60000)
    for i0 in range(0,len(P),20000):
        Pb=P[i0:i0+20000];cb=cnt[i0:i0+20000];nzb=nz[i0:i0+20000];idx=np.repeat(np.arange(len(Pb)),cb);jj=np.arange(len(idx))-np.repeat(np.cumsum(cb)-cb,cb)+.5;r1=np.sqrt((jj*.6180339887)%1.);r2=(jj*.7548776662)%1.;Q=Pb[idx,0]*(1-r1)[:,None]+Pb[idx,1]*(r1*(1-r2))[:,None]+Pb[idx,2]*(r1*r2)[:,None];iu=((Q[:,0]-U0)/G).astype(int);iv=((Q[:,1]-V0)/G).astype(int);iz=((Q[:,2]-Z0)/DZ).astype(int);k=(iu>=0)&(iu<NU)&(iv>=0)&(iv<NV)&(iz>=0)&(iz<NZ);SOL[iu[k],iv[k],iz[k]]=True;f=k&(nzb[idx]>.97);PIS[iu[f],iv[f],iz[f]]=True
print('voxels',SOL.sum(),PIS.sum())
# altura livre e corpo: coluna ocupada entre piso+0,35 e piso+1,7, dilatada pelo corpo em planta
H0=int(.35/DZ);H1=int(1.7/DZ);ACC=np.cumsum(SOL,axis=2);rad=ni.generate_binary_structure(2,1);disk=np.zeros((5,5),bool);yy,xx=np.ogrid[-2:3,-2:3];disk[(xx*xx+yy*yy)<=5]=True
# bloqueio por camada: qualquer sólido na faixa, em qualquer ponto do disco do corpo
BLK=np.zeros_like(PIS)
zs=np.nonzero(PIS.any(axis=(0,1)))[0]
for z in zs:
    z0=min(NZ-1,z+H0);z1=min(NZ-1,z+H1);faixa=(ACC[:,:,z1]-ACC[:,:,z0])>0;BLK[:,:,z]=ni.binary_dilation(faixa,disk)
ANDA=PIS&~BLK;print('células de piso livres',ANDA.sum())
D_=ni.binary_dilation(ANDA,structure=np.ones((1,1,5),bool));lab,nl=ni.label(D_,structure=np.ones((3,3,3),bool));lab=lab*ANDA;print('regiões',nl)  # vizinho: 1 célula em planta e até 0,25 m em z
tam=np.bincount(lab.ravel());
def snap(u,v,z,r=.8):
    iu,iv=int((u-U0)/G),int((v-V0)/G);iz=int((z-Z0)/DZ);rc=int(r/G);rz=int(.45/DZ);best=None
    for du in range(-rc,rc+1,1):
        for dv in range(-rc,rc+1,1):
            a_,b_=iu+du,iv+dv
            if not(0<=a_<NU and 0<=b_<NV):continue
            c=ANDA[a_,b_,max(0,iz-rz):min(NZ,iz+rz)]
            if c.any():
                ks=np.nonzero(c)[0]+max(0,iz-rz);k=ks[np.argmin(np.abs(ks-iz))];d=du*du+dv*dv+((k-iz)*DZ/G)**2
                if best is None or d<best[0]:best=(d,a_,b_,k)
    return best
EX={17:(-16.3,-1.95,1.75,87.),49:(-15.9,-3.3,4.45,74.)};P_={}
for e,v in A['esferas'].items():P_[int(e)]=(v[0],v[1],1.75 if int(e)<43 else 5.12)
for k,v in PE.items():P_[int(k)]=(v[0],v[1],v[3])
for e,v in EX.items():P_.setdefault(e,(v[0],v[1],v[2]))
ES=json.load(open(f'{O}/rog/web/'+open(f'{O}/rog/token.txt').read().strip()+'/esferas.json'))['e'];pos={i:s['i'] for i,s in enumerate(ES)};L={s['i']:sorted(pos[j] for j in s.get('lig',[])) for s in ES};INT=[10,12,13,14,15,16,43,44,45,46,47,48]
SN={}
for e,(u,w,zc) in P_.items():
    z=0. if e in(0,29,30) else zc-1.75;s=snap(u,w,z)  # esferas tiradas de mastro alto: 0 (2,75 m), 29 e 30 (3,2 m)
    if s:SN[e]=(s[1],s[2],s[3],int(lab[s[1],s[2],s[3]]))
    else:SN[e]=None
print('esferas sem piso livre:',[e for e,v in SN.items() if v is None])
falhas=[];ok_=[];sem=[]
for e,vz in sorted(L.items()):
    for f in vz:
        if f<e:continue
        if e not in SN or f not in SN:sem.append((e,f));continue
        if SN[e] is None or SN[f] is None:falhas.append((e,f,'sem piso'));continue
        (ok_ if SN[e][3]==SN[f][3] else falhas).append((e,f) if SN[e][3]==SN[f][3] else (e,f,'desligado'))
print('ligações ok',len(ok_),ok_);print('FALHAS',len(falhas),falhas);print('sem pose',len(sem),sem)
R=collections.Counter(v[3] for v in SN.values() if v);print('região→esferas',{r:[e for e,v in SN.items() if v and v[3]==r] for r in R})
json.dump(dict(ok=ok_,falhas=falhas,sem_pose=sem,sem_piso=[e for e,v in SN.items() if v is None]),open(f'{SAI}/caminhada.json','w'),indent=0)
# plantas: térreo, intermediário e superior; cor por região grande
cores=np.array([[50,50,50]]+[[int(x) for x in np.random.default_rng(i).integers(70,255,3)] for i in range(1,nl+1)],'u1')
for nome,z0,z1 in (('terreo',-.1,1.6),('alto',2.0,4.6)):
    a0=int((z0-Z0)/DZ);a1=int((z1-Z0)/DZ);s=lab[:,:,a0:a1];top=s.max(axis=2);im=cores[top].transpose(1,0,2).copy();im[top.T==0]=(30,30,30);wall=SOL[:,:,a0:a1].sum(axis=2).T>12;im[wall]=(200,200,200);S_=int(1/G)
    im=cv2.resize(im,None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST);px=2/G
    for t in range(int(U0),int(U1)+1,5):
        x=int((t-U0)*px);cv2.line(im,(x,0),(x,8),(0,255,255),1);cv2.putText(im,str(t),(x+2,20),0,.4,(0,255,255),1)
    for t in range(int(V0),int(V1)+1,5):
        y=int((t-V0)*px);cv2.line(im,(0,y),(8,y),(255,255,0),1);cv2.putText(im,str(t),(10,y+4),0,.4,(255,255,0),1)
    for e,(u,w,zc) in P_.items():
        if z0<=zc-1.75<=z1:
            p=(int((u-U0)*px),int((w-V0)*px));cv2.circle(im,p,5,(0,0,255),2);cv2.putText(im,str(e),(p[0]+6,p[1]),0,.45,(0,0,255),1)
    cv2.imwrite(f'{SAI}/planta_{nome}.png',im)

# Simplifica a malha, escolhe a melhor foto por triângulo e grava GLB com texturas corrigidas de cor.
import json,math,sys,struct,io,time,numpy as np
from PIL import Image
import fast_simplification as fs
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
O,TAG,web,ALVO,TEX=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5])
M=json.load(open(f'{O}/rog/medidas.json'));H0=M['h_camera'];FF=M['piso_a_piso'];inv=json.load(open(f'{O}/rog/inventario.json'));ordem=json.load(open(f'{O}/rog/ordem_folha.json'));cat=json.load(open(f'{O}/rog/catalogo.json'))
lista=[l.strip().split('/')[-1][:-4] for l in open(f'{O}/rog/dap/lista.txt')];PF=json.load(open(f'{O}/rog/poses_finais.json'))
la0=np.mean([v['lat'] for v in inv.values()]);lo0=np.mean([v['lon'] for v in inv.values()]);kx=111320*math.cos(math.radians(la0));ky=110600
z=np.load(f'{O}/rog/malha_{TAG}.npz');P=z['P'].astype('f8');F=z['F'].astype('i8');print('entrada',len(P),len(F),flush=True)
# tira ilhas pequenas (ruído solto)
a=np.r_[F[:,0],F[:,1]];b=np.r_[F[:,1],F[:,2]];g=coo_matrix((np.ones(len(a)),(a,b)),shape=(len(P),len(P)));nc,lab=connected_components(g,directed=False);cf=np.bincount(lab[F[:,0]],minlength=nc);ok=cf[lab[F[:,0]]]>=150;F=F[ok];print('ilhas removidas',int((~ok).sum()),'triângulos; componentes',nc,flush=True)
if len(F)>ALVO:
    Pn,Fn=fs.simplify(P.astype('f4'),F.astype('i4'),target_count=ALVO,agg=5);P,F=Pn.astype('f8'),Fn.astype('i8');print('simplificada',len(P),len(F),flush=True)
ce=(P[F[:,0]]+P[F[:,1]]+P[F[:,2]])/3;nor=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);nor/=np.maximum(np.linalg.norm(nor,axis=1,keepdims=True),1e-9)
best=np.full(len(F),1e9);lb=np.full(len(F),-1,int);V=[];RES=[]
for n,k in enumerate(lista):
    d=np.load(f'{O}/rog/dap/out/depth_npy/{n+1:06d}.npy')*100;H,W=d.shape;lat=np.pi/2-(np.arange(H)+.5)/H*np.pi;hd=float(np.median((d*(-np.sin(lat[:,None])))[lat<-np.radians(60),:]));alvo=M['h_camera_ginasio'] if k in (ordem[29],ordem[30]) else H0;d=np.load(f'{O}/rog/reg/{n}.npy')
    nv=inv[k]['level'][1];pf=PF[k];v=dict(k=k,x=pf['x'],y=pf['y'],z=M['z_camera_ginasio'] if k in (ordem[29],ordem[30]) else H0+(FF if nv else 0),h=pf['h'],nv=nv);V.append(v);sh,ch=math.sin(math.radians(v['h'])),math.cos(math.radians(v['h']))
    dv=ce-np.array([v['x'],v['y'],v['z']]);hz=np.hypot(dv[:,0],dv[:,1]);dist=np.linalg.norm(dv,axis=1);near=dist<18
    idx=np.flatnonzero(near);f=dv[idx,0]*sh+dv[idx,1]*ch;r=dv[idx,0]*ch-dv[idx,1]*sh;lon=np.arctan2(r,f);la=np.arctan2(dv[idx,2],hz[idx]);c=np.clip(((lon+np.pi)/(2*np.pi)*W).astype(int),0,W-1);l=np.clip(((np.pi/2-la)/np.pi*H).astype(int),0,H-1);er=np.abs(d[l,c]-dist[idx]);vis=er<.35+.12*dist[idx];forte=er<.14+.05*dist[idx]
    co=np.abs((dv[idx]*nor[idx]).sum(1))/np.maximum(dist[idx],.1);sc=dist[idx]/np.maximum(co,.15)*np.where(forte,1.,4.);up=vis&(sc<best[idx]);best[idx[up]]=sc[up];lb[idx[up]]=n;RES.append((n,float(np.median(er[forte&(dist[idx]<8)])) if (forte&(dist[idx]<8)).any() else -1,float(np.mean(er[dist[idx]<8]<.35)) if (dist[idx]<8).any() else -1))
rr=np.array([x for x in RES if x[2]>=0]);print('fração da malha a <8 m que concorda com a profundidade da própria foto (<35 cm): mediana',round(float(np.median(rr[:,2])),3),'p10',round(float(np.percentile(rr[:,2],10)),3),flush=True)
print('triângulos sem foto',int((lb<0).sum()),'de',len(lb),flush=True)
# suaviza rótulos: troca o de triângulos isolados pelo dos vizinhos
e=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]];e.sort(1);fid=np.r_[np.arange(len(F)),np.arange(len(F)),np.arange(len(F))];o=np.lexsort((e[:,1],e[:,0]));e=e[o];fid=fid[o];same=(e[1:]==e[:-1]).all(1);fa,fb=fid[:-1][same],fid[1:][same]
for _ in range(3):
    # voto por triângulo: rótulo mais comum entre 3 vizinhos, só se 2+ concordarem
    v1=np.full((len(F),3),-1);cnt=np.zeros(len(F),int)
    for x,y in ((fa,fb),(fb,fa)):
        for i,j in zip(x.tolist(),y.tolist()):
            if cnt[i]<3:v1[i,cnt[i]]=lb[j];cnt[i]+=1
    tr=(v1[:,0]==v1[:,1])&(v1[:,0]>=0);lb[tr]=v1[tr,0];tr2=(v1[:,1]==v1[:,2])&(v1[:,1]>=0);lb[tr2]=v1[tr2,1]
np.savez_compressed(f'{O}/rog/final_{TAG}.npz',P=P.astype('f4'),F=F.astype('u4'),lb=lb.astype('i2'))
ALL=np.arange(len(F));blob=bytearray();views=[];acc=[];meshes=[];images=[];tex=[];mats=[];Tot=0
def bv(b,target=None):
    while len(blob)%4:blob.append(0)
    o_=len(blob);blob.extend(b);d={'buffer':0,'byteOffset':o_,'byteLength':len(b)}
    if target:d['target']=target
    views.append(d);return len(views)-1
def wb(im):
    a=np.asarray(im,'f4');lum=a.mean(2);m=lum>np.percentile(lum,90);g=a[m].mean(0);ganho=g.mean()/np.maximum(g,1);ganho=1+.75*(ganho-1);return Image.fromarray(np.clip(a*ganho,0,255).astype('u1')),ganho
for n,v in enumerate(V):
    idx=ALL[lb==n]
    if not len(idx):continue
    im=Image.open(f'{O}/rog/eqr/{v["k"]}.jpg').convert('RGB').resize((TEX,TEX//2),Image.LANCZOS);im,g=wb(im);bu=io.BytesIO();im.save(bu,'JPEG',quality=80);
    sh,ch=math.sin(math.radians(v['h'])),math.cos(math.radians(v['h']));T=F[idx].ravel();pts=P[T]-np.array([v['x'],v['y'],v['z']]);f=pts[:,0]*sh+pts[:,1]*ch;r=pts[:,0]*ch-pts[:,1]*sh;u=(np.arctan2(r,f)+np.pi)/(2*np.pi);vv=(np.pi/2-np.arctan2(pts[:,2],np.hypot(f,r)))/np.pi
    u=u.reshape(-1,3);um=u.max(1);m=(um-u.min(1))>.5;u[m]=np.where(u[m]<.5,u[m]+1,u[m]);u=u.ravel()
    pos=np.c_[P[T,0],P[T,2],-P[T,1]].astype('f4');uv=np.c_[u,vv].astype('f4')
    # desduplica por (vértice, u) dentro do material
    ch_=np.round(uv*4096).astype('i8');chave=T*8192+ch_[:,0];_,ui,inv_=np.unique(chave,return_index=True,return_inverse=True);pos=pos[ui];uv=uv[ui];ind=inv_.astype('u4')
    a0=len(acc);acc.append(dict(bufferView=bv(pos.tobytes(),34962),componentType=5126,count=len(pos),type='VEC3',min=pos.min(0).tolist(),max=pos.max(0).tolist()));acc.append(dict(bufferView=bv(uv.tobytes(),34962),componentType=5126,count=len(uv),type='VEC2'));acc.append(dict(bufferView=bv(ind.tobytes(),34963),componentType=5125,count=len(ind),type='SCALAR'))
    k=len(images);images.append(dict(bufferView=bv(bu.getvalue()),mimeType='image/jpeg'));tex.append(dict(source=k,sampler=0));mats.append(dict(pbrMetallicRoughness=dict(baseColorTexture=dict(index=k),metallicFactor=0,roughnessFactor=1),doubleSided=True,extensions=dict(KHR_materials_unlit={})));meshes.append(dict(primitives=[dict(attributes=dict(POSITION=a0,TEXCOORD_0=a0+1),indices=a0+2,material=k)],name=v['k']));Tot+=len(idx)
sem=ALL[lb<0]
print('triângulos sem foto retirados da maquete',len(sem),flush=True)
if False:
    T=F[sem].ravel();pos=np.c_[P[T,0],P[T,2],-P[T,1]].astype('f4');_,ui,inv_=np.unique(T,return_index=True,return_inverse=True);pp=pos[ui];a0=len(acc);acc.append(dict(bufferView=bv(pp.tobytes(),34962),componentType=5126,count=len(pp),type='VEC3',min=pp.min(0).tolist(),max=pp.max(0).tolist()));acc.append(dict(bufferView=bv(inv_.astype('u4').tobytes(),34963),componentType=5125,count=len(inv_),type='SCALAR'));k=len(mats);mats.append(dict(pbrMetallicRoughness=dict(baseColorFactor=[.45,.45,.47,1],metallicFactor=0,roughnessFactor=1),doubleSided=True,extensions=dict(KHR_materials_unlit={})));meshes.append(dict(primitives=[dict(attributes=dict(POSITION=a0),indices=a0+1,material=k)],name='sem_foto'))
while len(blob)%4:blob.append(0)
j=dict(asset=dict(version='2.0',generator='piloto Rogacionista'),extensionsUsed=['KHR_materials_unlit'],scene=0,scenes=[dict(nodes=list(range(len(meshes))))],nodes=[dict(mesh=i) for i in range(len(meshes))],meshes=meshes,accessors=acc,bufferViews=views,buffers=[dict(byteLength=len(blob))],images=images,textures=tex,samplers=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=33071)],materials=mats)
jb=json.dumps(j,separators=(',',':')).encode();jb+=b' '*(-len(jb)%4)
with open(f'{web}/colegio3d.glb','wb') as fo:
    fo.write(struct.pack('<III',0x46546C67,2,12+8+len(jb)+8+len(blob)));fo.write(struct.pack('<I',len(jb))+b'JSON'+jb);fo.write(struct.pack('<I',len(blob))+b'BIN\0'+bytes(blob))
print('GLB MB',round((28+len(jb)+len(blob))/1e6,1),'materiais',len(mats),'tri com foto',Tot,flush=True)
c={x['id']:x for x in cat};json.dump([dict(id=v['k'],i=c[v['k']]['i'],amb=c[v['k']]['amb'],viu=c[v['k']]['viu'],x=v['x'],y=v['z'],z=-v['y'],h=v['h'],n=v['nv']) for v in V],open(f'{web}/pontos.json','w'),ensure_ascii=False)

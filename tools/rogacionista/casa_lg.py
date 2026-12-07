# Casa pares de esferas com LightGlue (vistas que olham para o mesmo lado, pelas poses atuais) e estima,
# com os rumos atuais fixos (e uma busca de ±3° no rumo relativo), a direção 3D de uma esfera para a outra.
# Compara com a direção dada pelas poses atuais. Grava os raios casados para o ajuste global.
# Com SALVA=dir, grava também os casamentos brutos (azimute e elevação nas duas esferas) em dir/m{a}-{b}.npz, para o ajuste global.
# Uso (python3 com PYTHONPATH=rog/pylib:ext/LightGlue): casa_lg.py O dir_pontos pares(e1-e2,e1-e2,...) [saida.json]
import sys,os,json,math,numpy as np,torch
from lightglue import LightGlue
O,D,PR=sys.argv[1],sys.argv[2],sys.argv[3];SAI=sys.argv[4] if len(sys.argv)>4 else f'{D}/pares.json'
DYMAX=float(os.environ.get("DYMAX","50"));SCMIN=float(os.environ.get("SCMIN",".5"));torch.set_num_threads(4);AX=83.1;PODA=os.environ.get('PODA')=='1';mt=(LightGlue(features='superpoint') if PODA else LightGlue(features='superpoint',depth_confidence=-1,width_confidence=-1)).eval()  # PODA=1: poda adaptativa padrão do LightGlue (mais rápida)
PE=json.load(open('data/rogacionista/poses_entrada.json'));AJ=json.load(open('data/rogacionista/ajuste_patio.json'))['esferas']
def pose(e):
    if str(e) in PE:u,v,h,z=PE[str(e)];return np.array([u,v,z]),h
    u,v,h=AJ[str(e)];return np.array([u,v,5.12 if e in (43,44,45,46,47,48) else 1.75]),h
def vec(az,el,h):
    th=np.radians(az-AX+h);e=np.radians(el);return np.stack([np.cos(e)*np.cos(th),np.cos(e)*np.sin(th),np.sin(e)],-1)
res=json.load(open(SAI)) if os.path.exists(SAI) else {}
for par in PR.split(','):
    a,b=map(int,par.split('-'))
    if os.environ.get('SALVA') and os.path.exists(f"{os.environ['SALVA']}/m{a}-{b}.npz"):continue
    A=np.load(f'{D}/p{a}.npz');B=np.load(f'{D}/p{b}.npz');N=int(A['N'])
    ca,ha=pose(a);cb,hb=pose(b);FA,FB=[],[]
    for i in range(8):
        for j in range(8):
            ya=(i*45-180)-AX+ha;yb=(j*45-180)-AX+hb;dy=(ya-yb+180)%360-180
            if abs(dy)>DYMAX:continue
            fa={'keypoints':torch.from_numpy(A[f'kp{i}'])[None],'descriptors':torch.from_numpy(A[f'ds{i}'].astype('f4'))[None],'image_size':torch.tensor([[N,N]])}
            fb={'keypoints':torch.from_numpy(B[f'kp{j}'])[None],'descriptors':torch.from_numpy(B[f'ds{j}'].astype('f4'))[None],'image_size':torch.tensor([[N,N]])}
            with torch.no_grad():m=mt({'image0':fa,'image1':fb})
            mm=m['matches'][0].numpy();sc=m['scores'][0].numpy()
            if len(mm)==0:continue
            k=sc>SCMIN;mm=mm[k]
            FA.append(np.stack([A[f'az{i}'][mm[:,0]],A[f'el{i}'][mm[:,0]]],1));FB.append(np.stack([B[f'az{j}'][mm[:,1]],B[f'el{j}'][mm[:,1]]],1))
    if not FA:print(par,'sem casamentos');continue
    FA=np.concatenate(FA);FB=np.concatenate(FB);rng=np.random.default_rng(0)
    if os.environ.get('SALVA'):np.savez_compressed(f"{os.environ['SALVA']}/m{a}-{b}.npz",FA=FA.astype('f4'),FB=FB.astype('f4'))
    melhor=None
    for dh in np.arange(-3,3.01,.25):
        fa=vec(FA[:,0],FA[:,1],ha);fb=vec(FB[:,0],FB[:,1],hb+dh);n=np.cross(fa,fb);nn=np.linalg.norm(n,axis=1);ok=nn>1e-3;n=n[ok]/nn[ok,None]
        if len(n)<10:continue
        best=(0,None)
        for _ in range(400):
            i,j=rng.choice(len(n),2,replace=False);t=np.cross(n[i],n[j]);tn=np.linalg.norm(t)
            if tn<1e-6:continue
            t/=tn;r=np.abs(n@t);inl=r<.004
            if inl.sum()>best[0]:best=(int(inl.sum()),t)
        if best[1] is None:continue
        inl=np.abs(n@best[1])<.004;_,_,Vt=np.linalg.svd(n[inl]);t=Vt[-1]
        # sinal: os pontos devem ficar à frente das duas câmeras
        fa_=fa[ok][inl];fb_=fb[ok][inl];s=np.sign(np.median([np.dot(np.cross(t,fb_[q]),np.cross(fa_[q],fb_[q])) for q in range(len(fa_))]))
        t=t*s
        if melhor is None or best[0]>melhor[0]:melhor=(best[0],t,dh,len(n))
    if melhor is None:print(par,'sem solução');continue
    ninl,t,dh,ntot=melhor;d0=cb-ca;dist=np.linalg.norm(d0);t0=d0/dist
    ang=math.degrees(math.acos(np.clip(np.dot(t,t0),-1,1)))
    lat=np.cross([0,0,1],t0[:2].tolist()+[0])[:2];lat/=np.linalg.norm(lat)+1e-9
    desl=dist*(t[:2]-t0[:2])  # deslocamento aproximado de b em relação a a, em u e v, se a distância atual estiver certa
    print(f'{par}: casados {ntot}, coerentes {ninl}, Δrumo {dh:+.2f}°, ângulo entre direção medida e atual {ang:.2f}° a {dist:.1f} m → Δu {desl[0]:+.2f} Δv {desl[1]:+.2f}  Δz {dist*(t[2]-t0[2]):+.2f}',flush=True)
    res[par]=dict(n=ntot,inl=ninl,dh=dh,t=t.tolist(),t0=t0.tolist(),dist=dist,ang=ang,du=float(desl[0]),dv=float(desl[1]))
json.dump(res,open(SAI,'w'),indent=0)

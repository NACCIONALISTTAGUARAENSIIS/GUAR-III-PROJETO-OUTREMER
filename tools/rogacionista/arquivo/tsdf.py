# Funde as profundidades DAP num volume TSDF e extrai a superfície contínua.
import json,math,sys,time,numpy as np
from skimage import measure
O=sys.argv[1];VOX=float(sys.argv[2]) if len(sys.argv)>2 else .08;TAG=sys.argv[3] if len(sys.argv)>3 else 't';LIM=int(sys.argv[4]) if len(sys.argv)>4 else 99
M=json.load(open(f'{O}/rog/medidas.json'));H0=M['h_camera'];FF=M['piso_a_piso'];inv=json.load(open(f'{O}/rog/inventario.json'))
ordem=json.load(open(f'{O}/rog/ordem_folha.json'));lista=[l.strip().split('/')[-1][:-4] for l in open(f'{O}/rog/dap/lista.txt')]
PF=json.load(open(f'{O}/rog/poses_finais.json'))
la0=np.mean([v['lat'] for v in inv.values()]);lo0=np.mean([v['lon'] for v in inv.values()]);kx=111320*math.cos(math.radians(la0));ky=110600
EXT={ordem[0],ordem[5]}  # exteriores
GIN={ordem[29],ordem[30]}
V=[];esc=[]
for n,k in enumerate(lista):
    f=f'{O}/rog/dap/out/depth_npy/{n+1:06d}.npy'
    try:d=np.load(f)*100
    except FileNotFoundError:continue
    if n>=LIM:break
    H,W=d.shape;lat=np.pi/2-(np.arange(H)+.5)/H*np.pi;L=lat[:,None];nad=(d*(-np.sin(L)))[lat<-np.radians(60),:];hd=float(np.median(nad));alvo=M['h_camera_ginasio'] if k in GIN else H0
    s=alvo/hd if .5<hd<6 else 1.;d=np.load(f'{O}/rog/reg/{n}.npy');esc.append((n,hd,s))
    nv=inv[k]['level'][1];pf=PF[k];V.append(dict(k=k,d=d,x=pf['x'],y=pf['y'],z=M['z_camera_ginasio'] if k in GIN else H0+(FF if nv else 0),h=pf['h'],nv=nv,rm=12. if k in EXT else 33. if k in GIN else 18.))
a=np.array([e[1] for e in esc]);print('esferas',len(V),'altura DAP antes da escala: mediana',round(float(np.median(a)),3),'p10',round(float(np.percentile(a,10)),3),'p90',round(float(np.percentile(a,90)),3),'fora de 1,4-2,1:',[(ordem.index(lista[e[0]]),round(e[1],2)) for e in esc if not 1.4<e[1]<2.1])
x0,x1,y0,y1,z0,z1=-42,34,-54,60,-2.2,9.5;nx,ny,nz=[int(round(v/VOX)) for v in (x1-x0,y1-y0,z1-z0)]
print('grade',nx,ny,nz,'GB',round(nx*ny*nz*4/1e9,1),flush=True)
import cv2
Eo=json.load(open(f'{O}/rog/contorno_gdf.json'));DENTRO=np.zeros((ny,nx),'u1')
for r_ in Eo:cv2.fillPoly(DENTRO,[np.array([[(p[0]-x0)/VOX,(p[1]-y0)/VOX] for p in r_],np.int32)],1)
DENTRO=cv2.dilate(DENTRO,np.ones((int(8/VOX),int(8/VOX)),'u1')).astype(bool)
TS=np.memmap(f'{O}/rog/ts_{TAG}.bin',dtype='f2',mode='w+',shape=(nz,ny,nx));WT=np.memmap(f'{O}/rog/wt_{TAG}.bin',dtype='f2',mode='w+',shape=(nz,ny,nx))
TR=.22;RMAX=20.;t0=time.time()
for vi,v in enumerate(V):
    d=v['d'];H,W=d.shape;hr=math.radians(v['h']);sh,ch=math.sin(hr),math.cos(hr)
    # grad de profundidade: não confiar nas bordas de oclusão
    gy=np.abs(np.diff(d,axis=0,prepend=d[:1]));gx=np.abs(np.diff(d,axis=1,prepend=d[:,:1]));borda=(gx+gy)>(.12+.06*d)
    RM_=34. if v['k'] in GIN else RMAX;ix0=max(0,int((v['x']-RM_-x0)/VOX));ix1=min(nx,int((v['x']+RM_-x0)/VOX));iy0=max(0,int((v['y']-RM_-y0)/VOX));iy1=min(ny,int((v['y']+RM_-y0)/VOX))
    X=x0+(np.arange(ix0,ix1)+.5)*VOX-v['x'];Y=y0+(np.arange(iy0,iy1)+.5)*VOX-v['y'];XX,YY=np.meshgrid(X.astype('f4'),Y.astype('f4'));f=XX*sh+YY*ch;r=XX*ch-YY*sh;hz=np.hypot(f,r);lon=np.arctan2(r,f);c=np.clip(((lon+np.pi)/(2*np.pi)*W).astype(np.int32),0,W-1);mask=hz<RM_
    mask=mask&DENTRO[iy0:iy1,ix0:ix1]
    for iz in range(nz):
        U=z0+(iz+.5)*VOX-v['z'];dist=np.sqrt(hz*hz+U*U);la=np.arctan2(U,hz);l=np.clip(((np.pi/2-la)/np.pi*H).astype(np.int32),0,H-1);dm=d[l,c];sdf=dm-dist;ok=mask&(sdf>-TR)&(~borda[l,c])&((dm<v['rm'])|(sdf>TR))
        if not ok.any():continue
        ts=np.clip(sdf/TR,-1,1);w=1/(1+(dist/5)**2);ts_=TS[iz,iy0:iy1,ix0:ix1];wt_=WT[iz,iy0:iy1,ix0:ix1];ts_[ok]=(ts_[ok]*wt_[ok]+ts[ok]*w[ok])/(wt_[ok]+w[ok]);wt_[ok]+=w[ok]
    if vi%6==0:print(vi,int(time.time()-t0),'s',flush=True)
TS.flush();WT.flush()
vs=[];fs=[];nb=0;B=160
for iz0 in range(0,nz-1,B):
    for iy0 in range(0,ny-1,B):
        for ix0 in range(0,nx-1,B):
            s=(slice(iz0,min(nz,iz0+B+1)),slice(iy0,min(ny,iy0+B+1)),slice(ix0,min(nx,ix0+B+1)));w=np.asarray(WT[s],dtype='f4');t=np.asarray(TS[s],dtype='f4')
            if (w>0).sum()<30 or t[w>0].min()>0 or t[w>0].max()<0:continue
            try:vv,ff,_,_=measure.marching_cubes(t,0.,mask=w>.12)
            except Exception:continue
            if len(ff)==0:continue
            vv=vv+np.array([iz0,iy0,ix0]);fs.append(ff+nb);vs.append(vv);nb+=len(vv)
V_=np.concatenate(vs);F_=np.concatenate(fs);P=np.c_[x0+(V_[:,2]+.5)*VOX,y0+(V_[:,1]+.5)*VOX,z0+(V_[:,0]+.5)*VOX].astype('f4')
print('malha',len(P),'vértices',len(F_),'triângulos',int(time.time()-t0),'s');np.savez_compressed(f'{O}/rog/malha_{TAG}.npz',P=P,F=F_.astype('u4'))

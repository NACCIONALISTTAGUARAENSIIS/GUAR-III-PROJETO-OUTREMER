# Rumo pelos eixos do prédio e posição por correlação das paredes com as esferas vizinhas (profundidade DAP).
import json,math,sys,numpy as np,cv2
from scipy.signal import fftconvolve
O=sys.argv[1];M=json.load(open(f'{O}/rog/medidas.json'));H0=M['h_camera'];FF=M['piso_a_piso'];inv=json.load(open(f'{O}/rog/inventario.json'));ordem=json.load(open(f'{O}/rog/ordem_folha.json'));lista=[l.strip().split('/')[-1][:-4] for l in open(f'{O}/rog/dap/lista.txt')];cat={c['id']:c for c in json.load(open(f'{O}/rog/catalogo.json'))}
Z=np.load(f'{O}/rog/sfm/poses.npz',allow_pickle=True);HF=dict(zip([str(x) for x in Z['ids']],Z['hf'].tolist()))
la0=np.mean([v['lat'] for v in inv.values()]);lo0=np.mean([v['lon'] for v in inv.values()]);kx=111320*math.cos(math.radians(la0));ky=110600;AX=83.1
GIN={ordem[29],ordem[30]};EXT={ordem[0],ordem[5]}
def nit(x,y,th):
    a=math.radians(th);h1,_=np.histogram(x*math.sin(a)+y*math.cos(a),bins=np.arange(-30,30,.1));h2,_=np.histogram(x*math.cos(a)-y*math.sin(a),bins=np.arange(-30,30,.1));return float((h1.astype(float)**2).sum()+(h2.astype(float)**2).sum())
V=[]
for n,k in enumerate(lista):
    d=np.load(f'{O}/rog/dap/out/depth_npy/{n+1:06d}.npy')*100;H,W=d.shape;lat=np.pi/2-(np.arange(H)+.5)/H*np.pi;lon=(np.arange(W)+.5)/W*2*np.pi-np.pi;LO,LA=np.meshgrid(lon,lat);hd=float(np.median((d*(-np.sin(LA)))[LA<-np.radians(60)]));al=M['h_camera_ginasio'] if k in GIN else H0;d=d*(al/hd if .5<hd<6 else 1.)
    U=d*np.sin(LA);hz=d*np.cos(LA);rg=(hz>.8)&(hz<14)&(U>.35-al)&(U<2.2-al+(1.3 if k in GIN else 0));f=hz*np.cos(LO);r=hz*np.sin(LO);V.append(dict(k=k,f=f[rg],r=r[rg],x=(inv[k]['lon']-lo0)*kx,y=(inv[k]['lat']-la0)*ky,h=HF[k],nv=inv[k]['level'][1],gin=k in GIN))
def EN(v,h=None):
    a=math.radians(v['h'] if h is None else h);return v['f']*math.sin(a)+v['r']*math.cos(a),v['f']*math.cos(a)-v['r']*math.sin(a)
ths=np.arange(0,90,.5);rel=[]
for v in V:
    E,N=EN(v,0.);q=np.array([nit(E,N,t) for t in ths]);i=int(q.argmax());ra=q[i]/np.median(q)
    # paredes (rumo 0) têm orientação ths[i]; ao aplicar rumo h a orientação vira ths[i]+h (mod 90)
    d=((AX-(ths[i]+v['h'])+45)%90)-45;v['ra']=float(ra);v['dh']=float(d) if ra>=1.35 else 0.;v['h0']=v['h'];v['h']=v['h']+v['dh'];rel.append(abs(v['dh']))
rel=np.array(rel);print('rumo: correção |d|<3°',int((rel<3).sum()),'3–15°',int(((rel>=3)&(rel<15)).sum()),'≥15°',int((rel>=15).sum()),'; sem confiança (rel<1,35)',sum(v['ra']<1.35 for v in V))
# confere o sentido: depois da correção a nitidez no eixo deve subir
ant=sum(nit(*EN(v,v['h0']),AX) for v in V);dep=sum(nit(*EN(v),AX) for v in V);print('nitidez no eixo: antes',f'{ant:.3g}','depois',f'{dep:.3g}')
# posição: correlação com o raster dos outros do mesmo nível
CEL=.1;x0,y0=-60,-70;NX,NY=int(120/CEL),int(140/CEL);RAIO=int(3.5/CEL);desl=np.zeros((len(V),2))
def ras(E,N,lista_=None):
    im=np.zeros((NY,NX),'f4');i=((E-x0)/CEL).astype(int);j=((N-y0)/CEL).astype(int);ok=(i>=0)&(i<NX)&(j>=0)&(j<NY);np.add.at(im,(j[ok],i[ok]),1);return im
for rod in range(4):
    R0={}
    for n in (0,1):
        im=np.zeros((NY,NX),'f4')
        for i,v in enumerate(V):
            if v['nv']==n and v['k'] not in EXT and not v['gin']:
                E,N=EN(v);r_=ras(E+v['x']+desl[i,0],N+v['y']+desl[i,1]);im+=np.minimum(r_,6)
        R0[n]=im
    tot=0;mv=[]
    for i,v in enumerate(V):
        if v['k'] in EXT:continue
        E,N=EN(v);r_=ras(E+v['x']+desl[i,0],N+v['y']+desl[i,1]);r_=np.minimum(r_,6);ref=R0[v['nv']]-r_;ref=cv2.GaussianBlur(ref,(0,0),1.2);ys,xs=np.nonzero(r_)
        if len(ys)<50:continue
        y1,y2,x1,x2=max(0,ys.min()-RAIO),min(NY,ys.max()+RAIO),max(0,xs.min()-RAIO),min(NX,xs.max()+RAIO);a=ref[y1:y2,x1:x2];b=r_[y1:y2,x1:x2];c=fftconvolve(a,b[::-1,::-1],mode='same');cy,cx=np.array(c.shape)//2
        js,is_=np.mgrid[-RAIO:RAIO+1,-RAIO:RAIO+1];sub=c[cy-RAIO:cy+RAIO+1,cx-RAIO:cx+RAIO+1]
        # penalidade fraca por afastar da posição do Google
        dist=np.hypot(js*CEL+desl[i,1],is_*CEL+desl[i,0]);sc=sub*np.exp(-(dist/6)**2);jj,ii=np.unravel_index(sc.argmax(),sc.shape);g0=sc[RAIO,RAIO];gm=sc[jj,ii]
        if gm>g0*1.08:
            d=np.array([is_[jj,ii],js[jj,ii]])*CEL;desl[i]+=d*.7;mv.append(np.linalg.norm(d))
    print('rodada',rod,'movidas',len(mv),'passo mediano',round(float(np.median(mv)),2) if mv else 0,flush=True)
dn=np.hypot(desl[:,0],desl[:,1]);print('deslocamento final contra o Google: mediana',round(float(np.median(dn)),2),'p90',round(float(np.percentile(dn,90)),2),'máx',round(float(dn.max()),2))
print('maiores:',[(cat[V[i]['k']]['i'],cat[V[i]['k']]['amb'][:10],round(float(dn[i]),1),round(V[i]['dh'],1)) for i in np.argsort(-dn)[:10]])
print('maiores giros:',[(cat[v['k']]['i'],cat[v['k']]['amb'][:10],round(v['dh'],1),round(v['h0']-inv[v['k']]['head'][0],1)) for v in sorted(V,key=lambda v:-abs(v['dh']))[:10]])
json.dump({v['k']:dict(x=v['x']+float(desl[i,0]),y=v['y']+float(desl[i,1]),h=v['h'],dh=v['dh'],ra=v['ra'],desl=float(dn[i])) for i,v in enumerate(V)},open(f'{O}/rog/poses_finais.json','w'))

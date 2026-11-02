# Blocos a partir do modelo final: amostra a superfície, escolhe a cor das fotos e grava .schem e prévia.
import json,math,sys,gzip,struct,io,collections,os,numpy as np
from PIL import Image
O,web,DV=sys.argv[1],sys.argv[2],int(sys.argv[3]);R=O+'/rog';d=np.load(f'{R}/final_f.npz');P=d['P'].astype('f8');F=d['F'].astype(int);lb=d['lb'].astype(int);M=json.load(open(f'{R}/medidas.json'));H0,FF=M['h_camera'],M['piso_a_piso'];PF=json.load(open(f'{R}/poses_finais.json'));o=json.load(open(f'{R}/ordem_folha.json'));lista=[l.strip().split('/')[-1][:-4] for l in open(f'{R}/dap/lista.txt')];inv=json.load(open(f'{R}/inventario.json'));Af=json.load(open(f'{R}/afim_bloco.json'))
la0=float(np.mean([v['lat'] for v in inv.values()]));lo0=float(np.mean([v['lon'] for v in inv.values()]));kx=111320*math.cos(math.radians(la0));ky=110600
def bloco(E,N):
    la=la0+N/ky;lo=lo0+E/kx;a=(lo-Af['lo'])/.001;b=(la-Af['la'])/.001;return np.floor(Af['p'][0]+a*Af['dlo'][0]+b*Af['dla'][0]).astype(int),np.floor(Af['p'][1]+a*Af['dlo'][1]+b*Af['dla'][1]).astype(int)
A=P[F[:,0]];B=P[F[:,1]];C=P[F[:,2]];rng=np.random.default_rng(0);ar=np.linalg.norm(np.cross(B-A,C-A),axis=1)/2;keep=lb>=0;pts=[];labs=[]
for u,v in ((1/3,1/3),(.6,.2),(.2,.6),(.2,.2)):
    pts.append(A[keep]*(1-u-v)+B[keep]*u+C[keep]*v);labs.append(lb[keep])
pts=np.concatenate(pts);labs=np.concatenate(labs);cor=np.zeros((len(pts),3),'f4')
for n in np.unique(labs):
    m=labs==n;k=lista[n];p=PF[k];z=M['z_camera_ginasio'] if k in (o[29],o[30]) else H0+(FF if inv[k]['level'][1] else 0);a=np.asarray(Image.open(f'{R}/eqr/{k}.jpg').convert('RGB').resize((1024,512),Image.BILINEAR),'f4');lum=a.mean(2);g=a[lum>np.percentile(lum,90)].mean(0);a=np.clip(a*(1+.75*(g.mean()/g-1)),0,255);dv=pts[m]-np.array([p['x'],p['y'],z]);sh,ch=math.sin(math.radians(p['h'])),math.cos(math.radians(p['h']));f=dv[:,0]*sh+dv[:,1]*ch;r=dv[:,0]*ch-dv[:,1]*sh;u=((np.arctan2(r,f)+np.pi)/(2*np.pi)*1024).astype(int)%1024;v=np.clip(((np.pi/2-np.arctan2(dv[:,2],np.hypot(f,r)))/np.pi*512).astype(int),0,511);cor[m]=a[v,u]
bx,bz=bloco(pts[:,0],pts[:,1]);DY=FF/4;by=np.floor(pts[:,2]/DY).astype(int)
PAL={'white_concrete':(207,213,214),'light_gray_concrete':(125,125,115),'gray_concrete':(54,57,61),'black_concrete':(8,10,15),'blue_concrete':(44,46,143),'light_blue_concrete':(35,137,199),'cyan_concrete':(21,119,136),'red_concrete':(142,32,32),'orange_concrete':(224,97,1),'yellow_concrete':(240,175,21),'green_concrete':(73,91,36),'lime_concrete':(94,168,24),'brown_concrete':(96,59,31),'smooth_sandstone':(223,214,170),'birch_planks':(192,175,121),'terracotta':(152,94,67),'white_terracotta':(209,178,161),'light_gray_terracotta':(135,107,98),'smooth_stone':(158,158,158),'andesite':(136,136,137),'quartz_block':(235,229,222),'spruce_planks':(114,84,48)}
nomes=list(PAL);RGB=np.array([PAL[k] for k in nomes],'f4')
o2=np.lexsort((by,bz,bx));bx,bz,by,cc=bx[o2],bz[o2],by[o2],cor[o2];ch=np.flatnonzero((np.diff(bx)!=0)|(np.diff(bz)!=0)|(np.diff(by)!=0))+1;ini=np.r_[0,ch];fim=np.r_[ch,len(bx)];qt=fim-ini;col={}
MIN=10
for s,e,q in zip(ini,fim,qt):
    if q<MIN:continue
    c=np.median(cc[s:e],0);col[(int(bx[s]),int(by[s]),int(bz[s]))]=int(((RGB-c)**2).sum(1).argmin())
print('blocos',len(col),'mínimo de amostras',MIN)
ks=np.array(list(col));vs=np.array(list(col.values()));mn=ks.min(0);mx=ks.max(0);Dm=mx-mn+1;print('caixa',Dm.tolist(),'origem bloco x,z',int(mn[0]),int(mn[2]),'y relativo',int(mn[1]));print('tipos',[(nomes[i],int(c)) for i,c in collections.Counter(vs.tolist()).most_common(8)])
json.dump(dict(palette={k:list(PAL[k]) for k in nomes},nomes=nomes,origem=mn.tolist()),open(f'{web}/blocos_meta.json','w'))
Ax=np.array([[Af['dlo'][0],Af['dla'][0]],[Af['dlo'][1],Af['dla'][1]]])/.001;Ai=np.linalg.inv(Ax);dd=np.c_[ks[:,0]+.5-Af['p'][0],ks[:,2]+.5-Af['p'][1]];q=dd@Ai.T;E=(Af['lo']+q[:,0]-lo0)*kx;N=(Af['la']+q[:,1]-la0)*ky;np.c_[E,(ks[:,1]+.5)*DY,-N].astype('<f4').tofile(f'{web}/vox_pos.bin');vs.astype('u1').tofile(f'{web}/vox_cor.bin')
def tag(b,tp,nm):b.write(bytes([tp]));x=nm.encode();b.write(struct.pack('>H',len(x))+x)
pal={'minecraft:air':0}
for k in nomes:pal[f'minecraft:{k}']=len(pal)
arr=np.zeros((Dm[1],Dm[2],Dm[0]),np.int32);arr[ks[:,1]-mn[1],ks[:,2]-mn[2],ks[:,0]-mn[0]]=vs+1;bd=bytearray()
for v in arr.ravel().tolist():
    while v>=128:bd.append((v&127)|128);v>>=7
    bd.append(v)
b=io.BytesIO();b.write(b'\x0a');b.write(struct.pack('>H',9)+b'Schematic');tag(b,3,'Version');b.write(struct.pack('>i',2));tag(b,3,'DataVersion');b.write(struct.pack('>i',DV));tag(b,2,'Width');b.write(struct.pack('>h',int(Dm[0])));tag(b,2,'Height');b.write(struct.pack('>h',int(Dm[1])));tag(b,2,'Length');b.write(struct.pack('>h',int(Dm[2])));tag(b,3,'PaletteMax');b.write(struct.pack('>i',len(pal)));tag(b,10,'Palette')
for k,v in pal.items():tag(b,3,k);b.write(struct.pack('>i',v))
b.write(b'\0');tag(b,7,'BlockData');b.write(struct.pack('>i',len(bd))+bytes(bd));tag(b,11,'Offset');b.write(struct.pack('>iiii',3,0,0,0));b.write(b'\0')
sf=f'{web}/colegio_rogacionista.schem'
with gzip.open(sf,'wb') as g_:g_.write(b.getvalue())
r=gzip.open(sf).read();i=r.index(b'BlockData')+9;nb=struct.unpack('>i',r[i:i+4])[0];print('schem células',int(Dm.prod()),'bytes bloco',nb,'KB',os.path.getsize(sf)//1024)

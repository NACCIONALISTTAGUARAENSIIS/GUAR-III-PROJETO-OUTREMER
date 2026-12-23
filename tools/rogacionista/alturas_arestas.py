# Desvio de altura do modelo contra as fotos, por faixa de altura e por esfera (23/12/2026). Nenhuma leitura à mão.
# Renderiza o GLB por raios da pose de cada esfera, fica com as arestas quase horizontais (gradiente da imagem a menos de 30° da vertical),
# e para cada faixa de z procura o deslocamento vertical dz que mais encosta essas arestas nas da foto (fração a menos de TOL graus).
# A pose não muda na busca: dz > 0 quer dizer que a foto pede a peça mais alta do que está no modelo.
# Padrão: por peça (plano vertical u ou v constante, e altura), gravado em --saida; alturas_acordo.py junta as esferas. --por faixa: resumo por faixa de z.
# Uso: alturas_arestas.py O modelo.glb esferas [--saida arquivo.json] [--por faixa] [--faixas z0,z1,...] [--caixa u0,u1,v0,v1] [--dmax m]      POSES=arquivo: poses de teste (geo.pose_teste)
import sys,json,numpy as np,cv2,geo
import open3d as o3d
from cena_glb import cena
O,GLB,ES=sys.argv[1:4];arg=sys.argv[4:]
def opc(n,p):return arg[arg.index(n)+1] if n in arg else p
FX=[float(x) for x in opc('--faixas','-0.05,0.05,0.3,0.6,1.05,1.6,2.2,2.7,3.05,3.3,3.45,3.9,4.3,4.8,5.6,6.6,7.6,9.5').split(',')]
CX=[float(x) for x in opc('--caixa','-7.6,16,-30.5,0.2').split(',')];DM=float(opc('--dmax','16'));TOL=.15
W_,H_=2000,1000;px=W_/360;K=json.load(open(f'{O}/rog/ordem_folha.json'));sc,CC,TT=cena(GLB)
AZ,EL=np.meshgrid((np.arange(W_)+.5)/px-180,90-(np.arange(H_)+.5)/px);DZ=np.arange(-.20,.2501,.01);L=[];ids=[int(x) for x in ES.split(',')];POR=opc('--por','peca')
for e in ids:
    u,v,h,z=geo.pose_teste(e);A,B=geo.inclinacao(e);a_,l_=geo.foto_para_nivel(AZ.ravel(),EL.ravel(),A,B);D=geo.direcao(a_,l_,h).astype('f4')
    r=sc.cast_rays(o3d.core.Tensor(np.concatenate([np.tile(np.array([u,v,z],'f4'),(len(D),1)),D],1)));t=r['t_hit'].numpy();i=r['primitive_ids'].numpy();ok=np.isfinite(t)
    im=np.full((H_*W_,3),(170,205,235),np.uint8);im[ok]=np.clip(CC[i[ok]]**(1/2.2)*255,0,255);im=im.reshape(H_,W_,3);t=t.reshape(H_,W_)
    g=cv2.medianBlur(cv2.cvtColor(im,cv2.COLOR_RGB2GRAY),3);em=cv2.Canny(g,25,70);_,lb,st,_=cv2.connectedComponentsWithStats(em,connectivity=8);em=(st[lb,cv2.CC_STAT_AREA]>=35)&(em>0)
    gb=cv2.GaussianBlur(g,(0,0),1.);gx,gy=cv2.Sobel(gb,cv2.CV_32F,1,0),cv2.Sobel(gb,cv2.CV_32F,0,1);m=em&(np.abs(gx)<.577*np.abs(gy));m[:int(H_*.12)]=0;m[int(H_*.88):]=0
    ph=cv2.cvtColor(cv2.resize(cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg'),(W_,H_),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY);ph=cv2.GaussianBlur(ph,(0,0),1.2)
    ep=cv2.Canny(ph,40,110);fx,fy=cv2.Sobel(ph,cv2.CV_32F,1,0),cv2.Sobel(ph,cv2.CV_32F,0,1);ep[np.abs(fx)>.84*np.abs(fy)]=0;dt=cv2.distanceTransform(255-ep,cv2.DIST_L2,5)/px
    y,x=np.nonzero(m)
    # a aresta pertence à peça da frente: menor distância nos vizinhos de cima e de baixo
    tt=np.stack([t[np.clip(y+k,0,H_-1),x] for k in (-1,0,1)]);k=np.argmin(tt,0);d=tt[k,np.arange(len(x))];yk=np.clip(y+k-1,0,H_-1);Pt=np.array([u,v,z])+D.reshape(H_,W_,3)[yk,x]*d[:,None]
    q=np.isfinite(d)&(d<DM)&(Pt[:,0]>CX[0])&(Pt[:,0]<CX[1])&(Pt[:,1]>CX[2])&(Pt[:,1]<CX[3]);Pt=Pt[q];d=d[q]
    N=np.cross(TT[:,1]-TT[:,0],TT[:,2]-TT[:,0]) if e==ids[0] else N;ii=np.stack([i.reshape(H_,W_)[np.clip(yk[q]+k,0,H_-1),x[q]] for k in (0,-1,1)])
    # plano vertical da peça: o do próprio pixel ou, se ele for de face horizontal, o do vizinho
    nn=np.abs(N[np.where(ii<len(N),ii,0)]);vert=(nn[...,2]<.3*np.maximum(nn[...,0],nn[...,1]))&(ii<len(N));k0=np.argmax(vert,0);tem=vert.any(0);no=nn[k0,np.arange(len(k0))]
    eixo=np.where(~tem,2,np.where(no[:,0]>3*no[:,1],0,np.where(no[:,1]>3*no[:,0],1,3)))
    chaves=[]
    if POR=='faixa':
        for z0,z1 in zip(FX,FX[1:]):chaves.append(((z0,z1),(Pt[:,2]>=z0)&(Pt[:,2]<z1),150))
    else:
        for ex in (0,1):
            m0=eixo==ex;kk=np.stack([np.round(Pt[:,ex]/.06),np.round(Pt[:,2]/.03)],1).astype(int);U_,cn=np.unique(kk[m0],axis=0,return_counts=True)
            for (a0,b0),c0 in zip(U_,cn):
                if c0>=60:chaves.append((('uv'[ex],round(a0*.06,2),round(b0*.03,2)),m0&(np.abs(Pt[:,ex]-a0*.06)<.05)&(np.abs(Pt[:,2]-b0*.03)<.025),60))
    for ch,s,mn in chaves:
        if s.sum()<mn:continue
        Q=Pt[s];f=[]
        for dz in DZ:
            a,l=geo.az_el_de(Q[:,0],Q[:,1],Q[:,2]+dz,u,v,h,z);ap,lp=geo.nivel_para_foto(a,l,A,B);X=((np.asarray(ap)+180)*px).astype(int)%W_;Y=np.clip(((90-np.asarray(lp))*px).astype(int),0,H_-1);f.append((dt[Y,X]<TOL).mean())
        f=np.array(f);fs=np.convolve(np.pad(f,1,'edge'),[.25,.5,.25],'valid');j=int(fs.argmax());j0=int(np.abs(DZ).argmin())
        L.append((e,ch,int(s.sum()),float(DZ[j]),float(f[j]),float(f[j0]),float(np.median(f)),float(np.median(d[s])),[float(x) for x in f]))
if POR=='faixa':
    for e,ch,n,dz,f,f0,md,di,_ in L:print(f'{e:5d}  {ch[0]:5.2f} a {ch[1]:5.2f}  {n:5d}  {dz:+.2f}   {f:.2f} / {f0:.2f}')
else:json.dump(L,open(opc('--saida','alturas.json'),'w'))

# Funções comuns do piloto: carrega esferas, profundidade DAP em escala, projeção.
import json,math,numpy as np,cv2
AX=83.1
class Base:
    def __init__(s,O):
        s.O=O;s.R=O+'/rog';s.M=json.load(open(s.R+'/medidas.json'));s.PF=json.load(open(s.R+'/poses_finais.json'));s.o=json.load(open(s.R+'/ordem_folha.json'));s.lista=[l.strip().split('/')[-1][:-4] for l in open(s.R+'/dap/lista.txt')];s.inv=json.load(open(s.R+'/inventario.json'));s.cat={c['id']:c for c in json.load(open(s.R+'/catalogo.json'))};s.GIN=(s.o[29],s.o[30]);s.EXT=(s.o[0],s.o[5])
    def alt(s,k):return s.M['h_camera_ginasio'] if k in s.GIN else s.M['h_camera']
    def zcam(s,k):return s.M['z_camera_ginasio'] if k in s.GIN else s.M['h_camera']+(s.M['piso_a_piso'] if s.inv[k]['level'][1] else 0)
    def dep(s,k,reg=False):
        n=s.lista.index(k)
        if reg:return np.load(f'{s.R}/reg/{n}.npy')
        d=np.load(f'{s.R}/dap/out/depth_npy/{n+1:06d}.npy')*100;H,W=d.shape;lat=np.pi/2-(np.arange(H)+.5)/H*np.pi;hd=float(np.median((d*(-np.sin(lat[:,None])))[lat<-np.radians(60),:]));return d*(s.alt(k)/hd if .5<hd<6 else 1.)
    def img(s,k,W=512):
        return cv2.resize(cv2.imread(f'{s.R}/eqr/{k}.jpg'),(W,W//2),interpolation=cv2.INTER_AREA)
    def pose(s,k,P=None):
        p=(P or s.PF)[k];return p['x'],p['y'],s.zcam(k),p['h']
def grade(H,W):
    lat=np.pi/2-(np.arange(H)+.5)/H*np.pi;lon=(np.arange(W)+.5)/W*2*np.pi-np.pi;return np.meshgrid(lon,lat)
def raios(LO,LA,h):
    az=np.radians(h)+LO;return np.sin(az)*np.cos(LA),np.cos(az)*np.cos(LA),np.sin(LA)
def nuvem(d,pose):
    x,y,z,h=pose;H,W=d.shape;LO,LA=grade(H,W);a,b,c=raios(LO,LA,h);return x+a*d,y+b*d,z+c*d
def projeta(X,Y,Z,pose,W,H):
    x,y,z,h=pose;dx,dy,dz=X-x,Y-y,Z-z;hz=np.hypot(dx,dy);az=np.arctan2(dx,dy)-math.radians(h);lon=(az+np.pi)%(2*np.pi)-np.pi;la=np.arctan2(dz,hz);u=((lon+np.pi)/(2*np.pi)*W).astype(np.int32)%W;v=np.clip(((np.pi/2-la)/np.pi*H).astype(np.int32),0,H-1);return u,v,np.sqrt(hz*hz+dz*dz)
def bordas(g):
    g=g.astype('f4');return cv2.GaussianBlur(np.abs(cv2.Sobel(g,cv2.CV_32F,1,0,ksize=3))+np.abs(cv2.Sobel(g,cv2.CV_32F,0,1,ksize=3)),(0,0),1.)
def sintese(dA,imA,poseA,poseB,W=512):
    "projeta a foto A, com sua geometria, para o ponto de B; devolve imagem cinza e máscara"
    H=W//2;Hs,Ws=imA.shape[:2];d=cv2.resize(dA,(Ws,Hs),interpolation=cv2.INTER_NEAREST);X,Y,Z=nuvem(d,poseA);u,v,dist=projeta(X,Y,Z,poseB,W,H);gr=cv2.cvtColor(imA,cv2.COLOR_BGR2GRAY).astype('f4');zb=np.full((H,W),1e9,'f4');out=np.zeros((H,W),'f4');o=np.argsort(-dist.ravel());uu,vv,dd,gg=u.ravel()[o],v.ravel()[o],dist.ravel()[o],gr.ravel()[o];out[vv,uu]=gg;zb[vv,uu]=dd;m=zb<1e8
    # fecha furos pequenos entre pontos
    k=np.ones((3,3),'u1');pes=cv2.dilate(m.astype('u1'),k);o2=cv2.dilate(out,k);out=np.where(m,out,o2);m=pes.astype(bool);return out,m
def nota(sint,m,grB):
    "correlação das bordas na área coberta (independente de exposição)"
    a=bordas(sint);b=bordas(grB);ma=cv2.erode(m.astype('u1'),np.ones((3,3),'u1')).astype(bool);lat=(np.pi/2-(np.arange(m.shape[0])+.5)/m.shape[0]*np.pi);ma&=np.abs(lat)[:,None]<np.radians(70)
    if ma.sum()<3000:return float('nan'),0.
    x,y=a[ma],b[ma];x=x-x.mean();y=y-y.mean();return float((x*y).sum()/np.sqrt((x*x).sum()*(y*y).sum()+1e-9)),float(ma.mean())

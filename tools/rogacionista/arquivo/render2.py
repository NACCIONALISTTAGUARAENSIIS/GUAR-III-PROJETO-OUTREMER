# Inspeção com triângulos preenchidos (pintor, de longe para perto) e cor tirada das fotos.
import json,math,sys,numpy as np,cv2
from PIL import Image
O,TAG,Vj=sys.argv[1:4];d=np.load(f'{O}/rog/final_{TAG}.npz');P=d['P'].astype('f8');F=d['F'].astype(int);lb=d['lb'].astype(int)
M=json.load(open(f'{O}/rog/medidas.json'));PF=json.load(open(f'{O}/rog/poses_finais.json'));inv=json.load(open(f'{O}/rog/inventario.json'));ordem=json.load(open(f'{O}/rog/ordem_folha.json'));lista=[l.strip().split('/')[-1][:-4] for l in open(f'{O}/rog/dap/lista.txt')];H0,FF=M['h_camera'],M['piso_a_piso']
Vv=[(PF[k]['x'],PF[k]['y'],M['z_camera_ginasio'] if k in (ordem[29],ordem[30]) else H0+(FF if inv[k]['level'][1] else 0),PF[k]['h']) for k in lista]
ce=(P[F[:,0]]+P[F[:,1]]+P[F[:,2]])/3;cor=np.full((len(F),3),95,np.uint8)
for n in np.unique(lb[lb>=0]):
    m=lb==n;x,y,z,h=Vv[n];a=np.asarray(Image.open(f'{O}/rog/eqr/{lista[n]}.jpg').convert('RGB').resize((2048,1024),Image.BILINEAR),'f4');lum=a.mean(2);g=a[lum>np.percentile(lum,90)].mean(0);a=np.clip(a*(1+.75*(g.mean()/g-1)),0,255).astype('u1');dv=ce[m]-np.array([x,y,z]);sh,ch=math.sin(math.radians(h)),math.cos(math.radians(h));f=dv[:,0]*sh+dv[:,1]*ch;r=dv[:,0]*ch-dv[:,1]*sh;u=((np.arctan2(r,f)+np.pi)/(2*np.pi)*2048).astype(int)%2048;v=np.clip(((np.pi/2-np.arctan2(dv[:,2],np.hypot(f,r)))/np.pi*1024).astype(int),0,1023);cor[m]=a[v,u]
W,H=1100,620
def vista(pos,h,pit,fov,sai,zmax=None,zmin=None):
    a=math.radians(h);p=math.radians(pit);fw=np.array([math.sin(a)*math.cos(p),math.cos(a)*math.cos(p),math.sin(p)]);ri=np.array([math.cos(a),-math.sin(a),0]);up=np.cross(ri,fw);Q=P-np.array(pos);zc=Q@fw;fo=W/2/math.tan(math.radians(fov)/2);u=(Q@ri)/np.maximum(zc,.05)*fo+W/2;v=-(Q@up)/np.maximum(zc,.05)*fo+H/2
    keep=(zc[F]>.12).all(1)
    if zmax is not None:keep&=ce[:,2]<zmax
    if zmin is not None:keep&=ce[:,2]>zmin
    ux=u[F];vx=v[F];keep&=(ux.max(1)>=0)&(ux.min(1)<W)&(vx.max(1)>=0)&(vx.min(1)<H);idx=np.flatnonzero(keep);o=idx[np.argsort(-zc[F[idx]].mean(1))];im=np.full((H,W,3),24,np.uint8);pts=np.stack([ux,vx],-1)
    for i in o.tolist():
        q=pts[i]
        if (q.max(0)-q.min(0)).max()>W:continue
        cv2.fillConvexPoly(im,np.round(q*8).astype(np.int32),tuple(int(x) for x in cor[i][::-1])[::-1],lineType=cv2.LINE_8,shift=3)
    Image.fromarray(im).save(sai,quality=88);print(sai.split('/')[-1],len(o),flush=True)
for it in json.load(open(Vj)):
    if 'i' in it:
        k=ordem[it['i']];n=lista.index(k);x,y,z,h=Vv[n];h2=h+it.get('dh',0);a=math.radians(h2);pos=(x+it.get('frente',0)*math.sin(a),y+it.get('frente',0)*math.cos(a),z+it.get('sobe',0));vista(pos,h2,it.get('pit',0),it.get('fov',90),f'{O}/an/{it["nome"]}.jpg',it.get('zmax'),it.get('zmin'))
    else:vista(it['pos'],it['h'],it['pit'],it.get('fov',60),f'{O}/an/{it["nome"]}.jpg',it.get('zmax'),it.get('zmin'))

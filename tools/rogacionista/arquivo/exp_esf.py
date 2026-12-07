# Exporta para o modo de andar: foto corrigida e profundidade por esfera.
import json,math,os,sys,numpy as np,cv2
from PIL import Image
O,web=sys.argv[1:3];R=O+'/rog';M=json.load(open(R+'/medidas.json'));H0,FF=M['h_camera'],M['piso_a_piso'];PF=json.load(open(R+'/poses_finais.json'));o=json.load(open(R+'/ordem_folha.json'));lista=[l.strip().split('/')[-1][:-4] for l in open(R+'/dap/lista.txt')];inv=json.load(open(R+'/inventario.json'));cat={c['id']:c for c in json.load(open(R+'/catalogo.json'))}
os.makedirs(web+'/esf',exist_ok=True);GIN=(o[29],o[30]);L=[];DW,DH=640,320;TW=3072
for n,k in enumerate(lista):
    d=np.load(f'{R}/dap/out/depth_npy/{n+1:06d}.npy')*100;H,W=d.shape;lat=np.pi/2-(np.arange(H)+.5)/H*np.pi;hd=float(np.median((d*(-np.sin(lat[:,None])))[lat<-np.radians(60),:]));al=M['h_camera_ginasio'] if k in GIN else H0;d=d*(al/hd if .5<hd<6 else 1.);d=np.load(f'{R}/reg/{n}.npy');d=np.minimum(d,60.);dd=cv2.resize(d,(DW,DH),interpolation=cv2.INTER_NEAREST);(dd*1000).clip(0,65535).astype('<u2').tofile(f'{web}/esf/{n}.dep')
    if os.path.exists(f'{web}/esf/{n}.jpg') and len(sys.argv)>3:
        pass
    else:
      a=np.asarray(Image.open(f'{R}/eqr/{k}.jpg').convert('RGB').resize((TW,TW//2),Image.LANCZOS),'f4');lum=a.mean(2);g=a[lum>np.percentile(lum,90)].mean(0);a=np.clip(a*(1+.75*(g.mean()/g-1)),0,255).astype('u1');Image.fromarray(a).save(f'{web}/esf/{n}.jpg',quality=82)
    fd=np.minimum(np.load(f'{R}/reg/{n}_fundo.npy'),60.);(cv2.resize(fd,(DW,DH),interpolation=cv2.INTER_NEAREST)*1000).clip(0,65535).astype('<u2').tofile(f'{web}/esf/{n}.fd')
    ob=np.load(f'{R}/reg/{n}_obj.npy');B_=np.asarray(Image.open(f'{web}/esf/{n}.jpg').convert('RGB').resize((2048,1024),Image.BILINEAR));mk=cv2.dilate(cv2.resize(ob,(2048,1024),interpolation=cv2.INTER_NEAREST),np.ones((9,9),'u1'));pequeno=cv2.resize(B_,(1024,512),interpolation=cv2.INTER_AREA);mk2=cv2.resize(mk,(1024,512),interpolation=cv2.INTER_NEAREST);inp=cv2.inpaint(cv2.cvtColor(pequeno,cv2.COLOR_RGB2BGR),mk2,5,cv2.INPAINT_TELEA);inp=cv2.cvtColor(cv2.resize(inp,(2048,1024),interpolation=cv2.INTER_LINEAR),cv2.COLOR_BGR2RGB);sai=np.where(mk[...,None]>0,inp,B_);Image.fromarray(sai.astype('u1')).save(f'{web}/esf/{n}f.jpg',quality=78)
    p=PF[k];nv=inv[k]['level'][1];z=M['z_camera_ginasio'] if k in GIN else H0+(FF if nv else 0);c=cat[k];L.append(dict(n=n,i=c['i'],amb=c['amb'],viu=c['viu'],x=p['x'],y=z,z=-p['y'],h=p['h'],nv=nv,lig=[lista.index(l) for l in inv[k]['links'] if l in lista]))
json.dump(dict(W=DW,H=DH,e=L),open(web+'/esferas.json','w'),ensure_ascii=False);print('exportado',len(L))

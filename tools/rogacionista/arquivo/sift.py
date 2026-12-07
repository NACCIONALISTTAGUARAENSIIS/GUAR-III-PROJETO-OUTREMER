# Pontos SIFT em faces de cubo das fotos em resolução total; guarda direções unitárias no quadro da câmera (x direita, y baixo, z frente).
import json,sys,os,math,numpy as np,cv2
O=sys.argv[1];cv2.setNumThreads(3);FS=1488;MAXF=5000
ids=list(json.load(open(f'{O}/rog/inventario.json')))
faces=[(0,0),(90,0),(180,0),(270,0),(0,90),(0,-90)]
xs=(np.arange(FS)+.5)/FS*2-1;XX,YY=np.meshgrid(xs,xs)
sift=cv2.SIFT_create(nfeatures=MAXF,contrastThreshold=.02)
def Rot(yaw,pit):
    y,p=math.radians(yaw),math.radians(pit);Ry=np.array([[math.cos(y),0,math.sin(y)],[0,1,0],[-math.sin(y),0,math.cos(y)]]);Rx=np.array([[1,0,0],[0,math.cos(p),math.sin(p)],[0,-math.sin(p),math.cos(p)]]);return Ry@Rx
for n,k in enumerate(ids):
    f=f'{O}/rog/sfm/{k}.npz'
    if os.path.exists(f):continue
    im=cv2.imread(f'{O}/rog/eqr/{k}.jpg');H,W=im.shape[:2];B=[];D=[];C=[];G=[]
    for yaw,pit in faces:
        R=Rot(yaw,pit);d=np.stack([XX,YY,np.ones_like(XX)],-1);d/=np.linalg.norm(d,axis=-1,keepdims=True);w=d@R.T
        lon=np.arctan2(w[...,0],w[...,2]);lat=np.arcsin(np.clip(-w[...,1],-1,1));mx=((lon+np.pi)/(2*np.pi)*W-.5).astype('f4');my=((np.pi/2-lat)/np.pi*H-.5).astype('f4')
        face=cv2.remap(im,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP);g=cv2.cvtColor(face,cv2.COLOR_BGR2GRAY);kp,de=sift.detectAndCompute(g,None)
        if de is None:continue
        px=np.array([p.pt for p in kp]);u=(px[:,0]+.5)/FS*2-1;v=(px[:,1]+.5)/FS*2-1;r=np.stack([u,v,np.ones_like(u)],-1);r/=np.linalg.norm(r,axis=1,keepdims=True);b=r@R.T
        keep=np.arcsin(np.clip(-b[:,1],-1,1))>-np.radians(78)  # fora do círculo borrado do tripé
        de=de/np.maximum(de.sum(1,keepdims=True),1e-6);de=np.sqrt(de)
        B.append(b[keep].astype('f4'));D.append((de[keep]*255).astype('u1'));ij=px[keep].astype(int);C.append(face[ij[:,1],ij[:,0]]);
    B=np.concatenate(B);D=np.concatenate(D);C=np.concatenate(C);np.savez_compressed(f,b=B,d=D,c=C);print(n+1,k[-8:],len(B),flush=True)
print('fim')

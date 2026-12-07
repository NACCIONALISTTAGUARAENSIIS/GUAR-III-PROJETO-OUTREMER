# Nós da treliça em 3D, sem IA: acha junções em cada foto, lança os raios (sem a inclinação) e vota numa grade. Um nó real recebe raios de várias fotos no mesmo ponto.
import sys,json,math,numpy as np,cv2
from scipy import ndimage as ni
O=sys.argv[1];A=json.load(open('data/rogacionista/ajuste_patio.json'));K=json.load(open(f'{O}/rog/ordem_folha.json'));INC=json.load(open('data/rogacionista/inclinacao.json'));AX=83.1
ES=[10,12,13,14,15,16,43,44,45,46,47,48];G=.1;U=np.arange(-7.5,16,G);V=np.arange(-31,-.5,G);Z=np.arange(7.5,14,G);vol=np.zeros((len(U),len(V),len(Z)),np.uint8)
for e in ES:
    su,sv,sh=A['esferas'][str(e)];zc=1.75 if e<43 else 5.12;a,b=(-.75,.67) if e==46 else (INC[str(e)]['A'],INC[str(e)]['B']);im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg')[...,0];H,W=im.shape;d=cv2.morphologyEx(im,cv2.MORPH_BLACKHAT,np.ones((15,15),np.uint8));d=cv2.GaussianBlur(d,(0,0),1.5);d[:int(H*(90-82)/180)]=0;d[int(H*(90-14)/180):]=0
    pts=cv2.goodFeaturesToTrack(d,1500,.04,9,blockSize=9,useHarrisDetector=True,k=.04).reshape(-1,2);azi=pts[:,0]/W*360-180;eli=90-pts[:,1]/H*180;r=np.radians(azi);t=np.tan(np.radians(eli));az=azi-t*(a*np.cos(r)+b*np.sin(r));el=eli-(b*np.cos(r)-a*np.sin(r));th=np.radians(az-AX+sh);occ=np.zeros(vol.shape,bool)
    for k,z in enumerate(Z):
        if z<=zc:continue
        D=(z-zc)/np.tan(np.radians(el));u=su+D*np.cos(th);w=sv+D*np.sin(th);i=np.round((u-U[0])/G).astype(int);j=np.round((w-V[0])/G).astype(int);m=(i>=0)&(i<len(U))&(j>=0)&(j<len(V))&(D<22);occ[i[m],j[m],k]=True
    occ=ni.binary_dilation(occ,np.ones((3,3,3),bool));vol+=occ.astype(np.uint8);print(e,len(pts),flush=True)
lb,n=ni.label(vol>=5);obj=ni.find_objects(lb);P=[]
for i,s in enumerate(obj):
    m=lb[s]==i+1;c=vol[s]*m;idx=np.unravel_index(np.argmax(c),c.shape);p=[s[a].start+idx[a] for a in range(3)];P.append((float(U[p[0]]),float(V[p[1]]),float(Z[p[2]]),int(c.max())))
P=sorted(P,key=lambda x:-x[3]);print('nós',len(P));print('contagem por apoio',{k:sum(1 for x in P if x[3]==k) for k in range(5,13)})
json.dump(P,open('data/rogacionista/trelica_nos.json','w'))
A_=np.array(P);print('z mediano',np.median(A_[:,2]));h=np.histogram(A_[A_[:,3]>=6,2],np.arange(7.5,14.01,.25));print('hist z (apoio>=6):',list(zip(np.round(h[1][:-1],2).tolist(),h[0].tolist())))
for a,b in ((-7.5,-3.5),(-3.5,-1),(-1,1.5),(1.5,4),(4,6.5),(6.5,9),(9,11.5),(11.5,16)):
    q=A_[(A_[:,0]>=a)&(A_[:,0]<b)&(A_[:,3]>=6)];print((a,b),len(q),'hist',np.histogram(q[:,2],np.arange(8,14,.5))[0].tolist())

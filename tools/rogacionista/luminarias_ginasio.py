# Triangula as luminárias do ginásio: manchas muito claras e pequenas nas esferas 29 e 30, casadas por interseção dos raios em planta e pela altura igual.
import sys,json,numpy as np,cv2
O=sys.argv[1];K=json.load(open(f'{O}/rog/ordem_folha.json'));INC=json.load(open('data/rogacionista/inclinacao.json'));PE=json.load(open('data/rogacionista/poses_entrada.json'));AX=83.1
def manchas(e):
    su,sv,sh,zc=PE[str(e)];Ai,Bi=INC[str(e)]['A'],INC[str(e)]['B'];im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');H,W=im.shape[:2];g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY);g[int(H*.42):]=0;_,b=cv2.threshold(g,247,255,0);b=cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((3,3),'u1'));n,_,st,c=cv2.connectedComponentsWithStats(b);R=[]
    for i in range(1,n):
        x,y,w,h,a=st[i];cx,cy=c[i];az=cx/W*360-180;el=90-cy/H*180;r=np.radians(az);az_=az-np.tan(np.radians(min(el,80)))*(Ai*np.cos(r)+Bi*np.sin(r));el_=el-(Bi*np.cos(r)-Ai*np.sin(r));th=np.radians(az_+sh-AX)
        ang=np.sqrt(a)*360/W
        if el_>3 and .25<ang<6:R.append((su,sv,zc,th,np.radians(el_),a,w,h))
    return R
A,B=manchas(29),manchas(30);print(len(A),len(B));S=[]
for a in A:
    for b in B:
        M=np.array([[np.cos(a[3]),-np.cos(b[3])],[np.sin(a[3]),-np.sin(b[3])]])
        if abs(np.linalg.det(M))<.15:continue
        t=np.linalg.solve(M,[b[0]-a[0],b[1]-a[1]])
        if t.min()<=1:continue
        u,v=a[0]+t[0]*np.cos(a[3]),a[1]+t[0]*np.sin(a[3]);za=a[2]+t[0]*np.tan(a[4]);zb=b[2]+t[1]*np.tan(b[4])
        if abs(za-zb)<.45 and -9<u<27 and 17<v<50 and 6<(za+zb)/2<11.5:S.append((round(u,2),round(v,2),round((za+zb)/2,2),round(abs(za-zb),2),int(a[5]),int(b[5])))
for s in sorted(S,key=lambda r:(r[1],r[0])):print(s)

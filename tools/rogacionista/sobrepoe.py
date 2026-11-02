# Conferência: projeta as arestas do modelo sobre a foto, do ponto de cada esfera. Erro de peça aparece como linha fora do lugar.
# Uso: sobrepoe.py O modelo.glb esfera az0 az1 el0 el1 saida
import sys,json,struct,math,numpy as np,cv2
O,GLB,e,a0,a1,e0,e1,sai=sys.argv[1],sys.argv[2],int(sys.argv[3]),*map(float,sys.argv[4:8]),sys.argv[8];AX=83.1;ZMIN=float(sys.argv[9]) if len(sys.argv)>9 else -9;ZMAX=float(sys.argv[10]) if len(sys.argv)>10 else 99
INC=json.load(open('data/rogacionista/inclinacao.json'));Ai,Bi=(-.75,.67) if e==46 else (INC[str(e)]['A'],INC[str(e)]['B'])
A=json.load(open('data/rogacionista/ajuste_patio.json'));EX={50:(3.62,1.57,4.95,151.3),51:(-6.9,1.38,5.28,216.1),17:(-16.3,-1.95,1.75,87.),49:(-15.9,-3.3,4.3,74.)}
PE_=json.load(open('data/rogacionista/poses_entrada.json'))
for k_,v_ in PE_.items():EX[int(k_)]=(v_[0],v_[1],v_[3],v_[2])
if e in EX:su,sv,zc,sh=EX[e]
else:su,sv,sh=A['esferas'][str(e)];zc=1.75 if e<43 else 4.95
K=json.load(open(f'{O}/rog/ordem_folha.json'))
b=open(GLB,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);bin_=b[20+n+8:]
def ac(i,tp):
    x=J['accessors'][i];v=J['bufferViews'][x['bufferView']];c={'VEC3':3,'SCALAR':1}[x['type']];return np.frombuffer(bin_,tp,x['count']*c,v['byteOffset']).reshape(-1,c)
a=math.radians(AX);ux,uy=math.sin(a),math.cos(a);vx,vy=math.cos(a),-math.sin(a)
im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');H,Wd=im.shape[:2];f=2
x0,x1=int((a0+180)/360*Wd),int((a1+180)/360*Wd);y0,y1=int((90-e1)/180*H),int((90-e0)/180*H);c=cv2.resize(im[y0:y1,x0:x1],None,fx=f,fy=f,interpolation=cv2.INTER_CUBIC)
for m in J['meshes']:
    if m['name']!='pecas':continue
    pr=m['primitives'][0];V=ac(pr['attributes']['POSITION'],'f4');I=ac(pr['indices'],'u4').ravel();E_,Z_,N_=V[:,0],V[:,1],-V[:,2];U=E_*ux+N_*uy;Vv=E_*vx+N_*vy
    d0=U-su;d1=Vv-sv;az=(np.degrees(np.arctan2(d1,d0))+AX-sh+180)%360-180;el=np.degrees(np.arctan2(Z_-zc,np.hypot(d0,d1)));r_=np.radians(az);az=az+np.tan(np.radians(np.clip(el,-80,80)))*(Ai*np.cos(r_)+Bi*np.sin(r_));el=el+Bi*np.cos(r_)-Ai*np.sin(r_);px=((az+180)/360*Wd-x0)*f;py=((90-el)/180*H-y0)*f
    tt=I.reshape(-1,3);tt=tt[(Z_[tt].min(1)>ZMIN)&(Z_[tt].max(1)<ZMAX)];arestas=set()
    for t in tt[::1]:
        for i,j in ((0,1),(1,2),(2,0)):
            p,q=t[i],t[j]
            if abs(az[p]-az[q])>120:continue
            arestas.add((p,q) if p<q else (q,p))
    Li=[]
    for p,q in arestas:
        if max(px[p],px[q])<0 or min(px[p],px[q])>c.shape[1] or max(py[p],py[q])<0 or min(py[p],py[q])>c.shape[0]:continue
        Li.append(((int(px[p]),int(py[p])),(int(px[q]),int(py[q]))))
    for a_,b_ in Li:cv2.line(c,a_,b_,(0,255,0),1,cv2.LINE_AA)
s=1600/max(c.shape[:2]);cv2.imwrite(sai,cv2.resize(c,None,fx=s,fy=s,interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,88])

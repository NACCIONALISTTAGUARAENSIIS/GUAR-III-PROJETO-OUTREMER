# Corte horizontal do modelo: rasteriza os triângulos que cruzam a altura z (± faixa) numa planta, para achar paredes faltando. Sobrepõe as posições das esferas.
# Uso: corte_planta.py O modelo.glb z u0 u1 v0 v1 saida [px_m]
import sys,json,struct,math,numpy as np,cv2
import geo  # geometria canônica (inclinação exata, rumo do eixo, poses)
O,GLB=sys.argv[1:3];z=float(sys.argv[3]);u0,u1,v0,v1=map(float,sys.argv[4:8]);sai=sys.argv[8];S=int(sys.argv[9]) if len(sys.argv)>9 else 20
g=open(GLB,'rb').read();jl=struct.unpack('<I',g[12:16])[0];J=json.loads(g[20:20+jl]);B=g[20+jl+8:]
ux,uy,vx,vy=geo.UX,geo.UY,geo.VX,geo.VY
def ac(i,t,n):
    A=J['accessors'][i];V=J['bufferViews'][A['bufferView']];return np.frombuffer(B,t,A['count']*n,V['byteOffset']).reshape(-1,n)
Nx,Ny=int((u1-u0)*S),int((v1-v0)*S);im=np.full((Ny,Nx,3),255,np.uint8)
for m in J['meshes']:
    if m['name'] in ('vidro',) or m['name'].startswith('tela_') or m['name']=='carteira':col=(200,170,120)
    else:col=(40,40,40)
    p=m['primitives'][0];P=ac(p['attributes']['POSITION'],'f4',3);I=ac(p['indices'],'u4',1).ravel();T=P[I].reshape(-1,3,3);E_,Z_,N_=T[...,0],T[...,1],-T[...,2];U=E_*ux+N_*uy;V=E_*vx+N_*vy
    k=(Z_.min(1)<=z)&(Z_.max(1)>=z)
    for tu,tv,tz in zip(U[k],V[k],Z_[k]):
        pts=[]
        for i in range(3):
            j=(i+1)%3;za,zb=tz[i],tz[j]
            if (za-z)*(zb-z)<=0 and za!=zb:t=(z-za)/(zb-za);pts.append((tu[i]+t*(tu[j]-tu[i]),tv[i]+t*(tv[j]-tv[i])))
        if len(pts)>=2:
            (a1,b1),(a2,b2)=pts[:2];cv2.line(im,(int((a1-u0)*S),int((b1-v0)*S)),(int((a2-u0)*S),int((b2-v0)*S)),col,1)
PE=json.load(open('data/rogacionista/poses_entrada.json'));A=json.load(open('data/rogacionista/ajuste_patio.json'))['esferas']
for k,v in list(PE.items())+[(k,v) for k,v in A.items()]:
    x,y=int((v[0]-u0)*S),int((v[1]-v0)*S)
    if 0<=x<Nx and 0<=y<Ny:cv2.circle(im,(x,y),3,(0,0,255),-1);cv2.putText(im,str(k),(x+4,y-3),0,.35,(0,0,255),1)
for t in range(int(math.ceil(u0)),int(u1)+1):
    if t%5==0:x=int((t-u0)*S);cv2.line(im,(x,0),(x,Ny),(210,210,255),1);cv2.putText(im,str(t),(x+2,10),0,.3,(255,0,0),1)
for t in range(int(math.ceil(v0)),int(v1)+1):
    if t%5==0:y=int((t-v0)*S);cv2.line(im,(0,y),(Nx,y),(210,210,255),1);cv2.putText(im,str(t),(2,y-2),0,.3,(255,0,0),1)
cv2.imwrite(sai,im)

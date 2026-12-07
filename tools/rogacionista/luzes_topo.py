# Triangula luminárias (pontos brilhantes) de um forro a partir das vistas de zênite (vista_ret.py topo, SEMGRADE=1)
# de duas esferas. Na vista de zênite, um ponto a (du, dv) da câmera e Δz acima cai na razão (du/Δz, dv/Δz).
# Para cada par de pontos (um em cada vista), a igualdade em v dá z; o par só é aceito se u também coincidir
# (|Δu| < tolerância). Uso: luzes_topo.py imgA esfA imgB esfB fov [tol_u=0.12] [limiar=245]
import sys,json,math,numpy as np,cv2
import geo  # geometria canônica (inclinação exata, rumo do eixo, poses)
iA,eA,iB,eB,fov=sys.argv[1],int(sys.argv[2]),sys.argv[3],int(sys.argv[4]),float(sys.argv[5])
TOL=float(sys.argv[6]) if len(sys.argv)>6 else .12;LIM=int(sys.argv[7]) if len(sys.argv)>7 else 245
def pose(e):u,v,h,z=geo.pose(e);return u,v,z
def blobs(f):
    im=cv2.imread(f);g=im.min(2);N=im.shape[0];F=N/2/math.tan(math.radians(fov/2))
    m=(g>=LIM).astype(np.uint8);n,lab,st,cen=cv2.connectedComponentsWithStats(m)
    out=[]
    for i in range(1,n):
        x,y,w,h,a=st[i]
        if 4<=a<=400 and max(w,h)<=3*min(w,h)+3:out.append(((cen[i][0]-N/2)/F,(cen[i][1]-N/2)/F,a))
    return np.array(out)
A=blobs(iA);B=blobs(iB);(ua,va,za),(ub,vb,zb)=pose(eA),pose(eB)
print(f'pontos: {len(A)} na {eA}, {len(B)} na {eB}')
res=[]
for ra in A:
    for rb in B:
        d=ra[1]-rb[1]
        if abs(d)<.05:continue
        z=(vb-va+ra[1]*za-rb[1]*zb)/d
        if not 2.9<z<5.5:continue
        u1=ua+ra[0]*(z-za);u2=ub+rb[0]*(z-zb);v1=va+ra[1]*(z-za)
        if abs(u1-u2)<TOL:res.append((v1,(u1+u2)/2,z,u1-u2,ra[2],rb[2]))
res.sort()
for v,u,z,du,a1,a2 in res:print(f'u {u:6.2f}  v {v:6.2f}  z {z:5.2f}   Δu {du:+.2f}   áreas {a1:.0f}/{a2:.0f}')

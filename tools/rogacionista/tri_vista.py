# Triangulação de pontos marcados em vistas de vista_ret.py (modo dir, N=1400).
# Cada observação: esfera rumo elev fov x y. Converte o pixel em direção no referencial do prédio (u, v, z) e
# resolve o ponto de menor distância aos raios (mínimos quadrados), com a distância de cada raio ao ponto.
# Uso: tri_vista.py "19 83 20 70 645 825; 20 95 18 70 740 848" [...]   (um argumento por ponto)
import sys,os,json,math,numpy as np
AX=83.1;N=1400
PE=json.load(open('data/rogacionista/poses_entrada.json'));AJ=json.load(open('data/rogacionista/ajuste_patio.json'))['esferas']
def pose(e):
    if str(e) in PE:u,v,h,z=PE[str(e)];return np.array([u,v,z])
    u,v,h=AJ[str(e)];return np.array([u,v,5.12 if e in (43,44,45,46,47,48) else 1.75])
def raio(rumo,elev,fov,x,y):
    F=N/2/math.tan(math.radians(fov/2));a=(x-N/2)/F;b=(y-N/2)/F
    if rumo=='topo':d=np.array([a,b,1.])
    else:
        th=math.radians(rumo-AX);p=math.radians(elev)
        fw=np.array([math.cos(p)*math.cos(th),math.cos(p)*math.sin(th),math.sin(p)]);rt=np.array([-math.sin(th),math.cos(th),0.])
        up=np.array([0,0,1.])-fw*fw[2];up/=np.linalg.norm(up);d=fw+a*rt-b*up
    return d/np.linalg.norm(d)
def tri(obs):
    A=np.zeros((3,3));b=np.zeros(3);R=[]
    for e,rumo,elev,fov,x,y in obs:
        c=pose(e);d=raio(rumo,elev,fov,x,y);M=np.eye(3)-np.outer(d,d);A+=M;b+=M@c;R.append((e,c,d))
    X=np.linalg.solve(A,b);gap=[float(np.linalg.norm((np.eye(3)-np.outer(d,d))@(X-c))) for e,c,d in R]
    return X,gap,[(e,round(math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),2),round((math.degrees(math.atan2(d[1],d[0]))+AX)%360,2)) for e,c,d in R]
if len(sys.argv)>1 and sys.argv[1]=='--piso':
    e=int(sys.argv[2]);rumo,elev,fov,Z0=map(float,sys.argv[3:7]);c=pose(e)
    for t in sys.argv[7].split():
        x,y=map(float,t.split(','));d=raio(rumo,elev,fov,x,y);k=(Z0-c[2])/d[2];X=c+k*d
        print(f'  ({x:.0f},{y:.0f}) → u {X[0]:7.3f}  v {X[1]:7.3f}  (dist. {math.hypot(X[0]-c[0],X[1]-c[1]):.2f} m)')
        if os.environ.get('OBS_SAIDA'):
            h_=(json.load(open('data/rogacionista/poses_entrada.json'))[str(e)][2]);az=math.degrees(math.atan2(d[1],d[0]))+AX-h_;el=math.degrees(math.atan2(d[2],math.hypot(d[0],d[1])))
            open(os.environ['OBS_SAIDA'],'a').write(json.dumps(dict(esf=e,az=round(az,4),el=round(el,4),tipo=os.environ.get('OBS_TIPO','piso'),eixo=os.environ['OBS_EIXO'],plano=os.environ['OBS_ROTULO']))+'\n')
    sys.exit()
for arg in sys.argv[1:]:
    nome,_,resto=arg.partition(':') if ':' in arg else ('',None,arg)
    obs=[]
    for o in resto.split(';'):
        t=o.split();obs.append((int(t[0]),t[1] if t[1]=='topo' else float(t[1]),float(t[2]),float(t[3]),float(t[4]),float(t[5])))
    X,g,ang=tri(obs);print(f'{nome:14s} u {X[0]:6.2f}  v {X[1]:6.2f}  z {X[2]:5.2f}   distância dos raios {" ".join(f"{x:.2f}" for x in g)}   (esf, elev, rumo) {ang}')
# --- modo piso: pontos marcados numa vista (rumo, elev, fov) cruzados com um plano horizontal z=Z0 ---
# Uso: tri_vista.py --piso esfera rumo elev fov Z0 "x,y x,y ..."   (pixels da vista N=1400)

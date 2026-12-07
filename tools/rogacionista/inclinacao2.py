# Inclinação da foto por pontos de fuga: linhas horizontais do prédio cortam o horizonte verdadeiro. Dois eixos dão o erro de elevação em qualquer azimute, sem usar as verticais.
# Saída: a,b tais que el_foto = el + a*cos(az) + b*sin(az), e o rumo refinado. Uso: inclinacao2.py O esferas
import sys,json,math,numpy as np,cv2
import geo  # geometria canônica (inclinação exata, rumo do eixo, poses)
O=sys.argv[1];K=json.load(open(f'{O}/rog/ordem_folha.json'));A=json.load(open('data/rogacionista/ajuste_patio.json'));PE=json.load(open('data/rogacionista/poses_entrada.json'));INC=json.load(open('data/rogacionista/inclinacao.json'));AX=geo.AX;R={}
def uv(x,y,W,H):
    az=x/W*2*np.pi-np.pi;el=np.pi/2-y/H*np.pi;return np.stack([np.cos(el)*np.sin(az),np.cos(el)*np.cos(az),np.sin(el)],-1)
for e in [int(x) for x in sys.argv[2].split(',')]:
    h=PE[str(e)][2] if str(e) in PE else A['esferas'][str(e)][2]
    g=cv2.resize(cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg',0),(2976,1488),interpolation=cv2.INTER_AREA);H,W=g.shape;L=cv2.createLineSegmentDetector(0).detect(g)[0].reshape(-1,4);n=np.hypot(L[:,2]-L[:,0],L[:,3]-L[:,1]);L=L[n>25];n=n[n>25];a=uv(L[:,0],L[:,1],W,H);b=uv(L[:,2],L[:,3],W,H);N=np.cross(a,b);N/=np.linalg.norm(N,axis=1,keepdims=True)
    # só segmentos fora dos polos e quase horizontais no alto/baixo são informativos; as verticais passam pelo zênite
    vert=np.abs(N[:,2])<.26;N=N[~vert];w=n[~vert];res=[]
    for ax0 in (AX-h,AX-h+90):
        best=None
        for az in np.arange(ax0-6,ax0+6.01,.1):
            for el in np.arange(-3,3.01,.05):
                d=np.array([math.cos(math.radians(el))*math.sin(math.radians(az)),math.cos(math.radians(el))*math.cos(math.radians(az)),math.sin(math.radians(el))]);s=(w*(np.abs(N@d)<math.sin(math.radians(.12)))).sum()
                if best is None or s>best[0]:best=(s,az,el)
        res.append(best)
    (s1,a1,e1),(s2,a2,e2)=res
    # el_foto(az)= e1*cos(az-a1)+e2*cos(az-a2), com a1 e a2 ~ 90 graus entre si
    r1,r2=math.radians(a1),math.radians(a2);ca=e1*math.cos(r1)+e2*math.cos(r2);cb=e1*math.sin(r1)+e2*math.sin(r2);i=INC[str(e)];R[e]=dict(a=round(ca,3),b=round(cb,3),tau=round(math.hypot(ca,cb),2),dh=[round((a1-(AX-h)),2),round(a2-(AX-h)-90,2)],s=[int(s1),int(s2)],vert_a=round(i['B'],2),vert_b=round(-i['A'],2));print(e,R[e],flush=True)
json.dump(R,open('data/rogacionista/inclinacao_fuga.json','w'),indent=0)

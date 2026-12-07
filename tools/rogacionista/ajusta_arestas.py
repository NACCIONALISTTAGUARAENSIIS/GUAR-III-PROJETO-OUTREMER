# Ajuste por síntese de arestas retas do forro (dobras, bordas de faixa, sancas), visto de várias esferas.
# Cada aresta é uma reta paralela ao eixo girado do forro: v = v' + k·(u − UC), z constante, de u0 a u1.
# Amostras da reta são projetadas na foto equirretangular de cada esfera (com a inclinação de inclinacao.json) e o
# custo é a distância, em pixels, até a aresta Canny mais próxima (transformada de distância), com perda robusta
# (soft-L1). Parâmetros: v' e z de cada aresta e o giro k, comum a todas. A incerteza vem do jacobiano.
# Atenção: o ajuste só vale perto do chute inicial (o vizinho mais próximo pode ser outra aresta); por isso cada aresta
# é conferida desenhando o resultado sobre as fotos (saída *_conf.jpg).
# MAPA=1 no ambiente: em vez do ajuste local, varre (v', z) de cada aresta (±JV, ±JZ) e lista os mínimos locais.
# Uso: ajusta_arestas.py O arestas.json saida_dir
#   arestas.json: {"UC":20.45,"k":-0.0196,"esferas":[19,20],"arestas":[{"nome":..,"v":..,"z":..,"u0":..,"u1":..,"esferas":[19,20]}]}
import sys,json,math,numpy as np,cv2,os
from scipy.optimize import least_squares
O,ARQ,SA=sys.argv[1:4];os.makedirs(SA,exist_ok=True);AX=83.1
C=json.load(open(ARQ));UC=C['UC']
INC=json.load(open('data/rogacionista/inclinacao.json'));PE=json.load(open('data/rogacionista/poses_entrada.json'))
K=json.load(open(f'{O}/rog/ordem_folha.json'))
ES={}
for e in C['esferas']:
    u,v,h,z=PE[str(e)];im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');H,W=im.shape[:2]
    g=cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),(0,0),1.5);ed=cv2.Canny(g,25,60)
    dt=cv2.distanceTransform(255-ed,cv2.DIST_L2,5)
    ES[e]=dict(c=np.array([u,v,z]),h=h,A=INC[str(e)]['A'],B=INC[str(e)]['B'],im=im,dt=dt,W=W,H=H)
def proj(e,X):
    s=ES[e];d=X-s['c'];az=(np.degrees(np.arctan2(d[:,1],d[:,0]))+AX-s['h']+180)%360-180;el=np.degrees(np.arctan2(d[:,2],np.hypot(d[:,0],d[:,1])))
    r=np.radians(az);az=az+np.tan(np.radians(np.clip(el,-80,80)))*(s['A']*np.cos(r)+s['B']*np.sin(r));el=el+s['B']*np.cos(r)-s['A']*np.sin(r)
    return (az+180)/360*s['W'],(90-el)/180*s['H'],el
AR=C['arestas'];NA=len(AR)
def amostras(a,vp,z,k):
    u=np.linspace(a['u0'],a['u1'],int((a['u1']-a['u0'])/.1)+1);return np.c_[u,vp+k*(u-UC),np.full_like(u,z)]
def bil(img,x,y):
    x=np.clip(x,0,img.shape[1]-1.001);y=np.clip(y,0,img.shape[0]-1.001);x0=x.astype(int);y0=y.astype(int);fx=x-x0;fy=y-y0
    return img[y0,x0]*(1-fx)*(1-fy)+img[y0,x0+1]*fx*(1-fy)+img[y0+1,x0]*(1-fx)*fy+img[y0+1,x0+1]*fx*fy
ELMAX=float(C.get('elmax',72))
def res(p,por=False):
    k=p[-1] if C.get('k_livre',True) else C['k'];out=[];pa=[]
    for i,a in enumerate(AR):
        X=amostras(a,p[2*i],p[2*i+1],k);ri=[]
        for e in a['esferas']:
            x,y,el=proj(e,X);m=(el<ELMAX)&(el>-5);r=np.where(m,np.minimum(bil(ES[e]['dt'],x,y),25.),0.)
            ri.append(r)
        out+=ri;pa.append(ri)
    return pa if por else np.concatenate(out)
if os.environ.get('MAPA'):
    # varredura exaustiva de (v', z) por aresta, com o giro fixo: custo robusto total e mínimos locais
    from scipy.ndimage import minimum_filter
    k=C['k'];JV=float(os.environ.get('JV','.6'));JZ=float(os.environ.get('JZ','.35'))
    for a in AR:
        VV=np.arange(a['v']-JV,a['v']+JV+1e-9,.01);ZZ=np.arange(a['z']-JZ,a['z']+JZ+1e-9,.01);M=np.zeros((len(ZZ),len(VV)));Mp={}
        for e in a['esferas']:Mp[e]=np.zeros_like(M)
        for i,z in enumerate(ZZ):
            for j,vp in enumerate(VV):
                X=amostras(a,vp,z,k)
                for e in a['esferas']:
                    x,y,el=proj(e,X);m=(el<ELMAX)&(el>-5);d=np.minimum(bil(ES[e]['dt'],x,y),25.)[m];c=float(np.mean(2*(np.sqrt(1+(d/2)**2)-1))) if m.any() else 0.;Mp[e][i,j]=c;M[i,j]+=c
        lm=(M==minimum_filter(M,size=15))&(M<np.percentile(M,20));idx=np.argwhere(lm);idx=idx[np.argsort(M[lm])]
        print(f"{a['nome']}: mínimos locais (v', z, custo, custo por esfera):")
        for i,j in idx[:6]:print(f"    {VV[j]:6.2f} {ZZ[i]:5.2f}  {M[i,j]:6.2f}   "+' '.join(f'{e}:{Mp[e][i,j]:.2f}' for e in a['esferas']))
        cv2.imwrite(f"{SA}/mapa_{a['nome']}.png",cv2.resize(cv2.applyColorMap((255-np.clip(M/np.percentile(M,60)*255,0,255)).astype(np.uint8),cv2.COLORMAP_JET),None,fx=3,fy=3,interpolation=cv2.INTER_NEAREST))
    sys.exit()
p0=np.array([x for a in AR for x in (a['v'],a['z'])]+([C['k']] if C.get('k_livre',True) else []))
r=least_squares(res,p0,loss='soft_l1',f_scale=2.,diff_step=1e-4,x_scale=np.r_[np.full(2*NA,.05),[.002]][:len(p0)])
p=r.x;J=r.jac;rr=res(p);s2=np.median(rr**2)
try:Cv=np.linalg.inv(J.T@J)*s2;sd=np.sqrt(np.diag(Cv))
except np.linalg.LinAlgError:sd=np.full(len(p),np.nan)
k=p[-1] if C.get('k_livre',True) else C['k']
print(f'giro k = {k:+.4f} ({math.degrees(math.atan(k)):+.2f}°)' + (f' ± {math.degrees(sd[-1]):.2f}°' if C.get('k_livre',True) else ' (fixo)'))
pa0=res(p0,True);pa=res(p,True);out=[]
for i,a in enumerate(AR):
    m0=' '.join(f'{np.median(x):.1f}' for x in pa0[i]);m1=' '.join(f'{np.median(x):.1f}' for x in pa[i])
    print(f"{a['nome']:22s} v' {a['v']:6.2f} → {p[2*i]:6.3f} ±{sd[2*i]:.3f}   z {a['z']:5.2f} → {p[2*i+1]:5.3f} ±{sd[2*i+1]:.3f}   dist. mediana (px) por esfera {m0} → {m1}")
    out.append(dict(a,v=round(float(p[2*i]),3),z=round(float(p[2*i+1]),3),sv=round(float(sd[2*i]),3),sz=round(float(sd[2*i+1]),3)))
json.dump(dict(C,k=float(k),arestas=out),open(f'{SA}/arestas_ajustadas.json','w'),indent=1,ensure_ascii=False)
# conferência: desenha inicial (vermelho) e ajustada (verde) sobre cada foto, recortando a faixa de elevação usada
for e,s in ES.items():
    c=s['im'].copy()
    for i,a in enumerate(AR):
        if e not in a['esferas']:continue
        for vp,z,cor in ((a['v'],a['z'],(0,0,255)),(p[2*i],p[2*i+1],(0,255,0))):
            x,y,el=proj(e,amostras(a,vp,z,k if cor[1] else C['k']))
            for j in range(len(x)-1):
                if abs(x[j]-x[j+1])<200:cv2.line(c,(int(x[j]),int(y[j])),(int(x[j+1]),int(y[j+1])),cor,2,cv2.LINE_AA)
            cv2.putText(c,a['nome'],(int(x[len(x)//2]),int(y[len(x)//2])-4),0,.8,cor,2)
    y1=int((90-ELMAX)/180*s['H']);y2=int(95/180*s['H']);cv2.imwrite(f'{SA}/esf{e}_conf.jpg',cv2.resize(c[y1:y2],None,fx=.5,fy=.5),[cv2.IMWRITE_JPEG_QUALITY,85])

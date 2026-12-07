# Ajuste da pose de uma esfera (u, v, rumo e correção de inclinação dA, dB; z fixo) com restrições independentes:
#  - casamentos SuperPoint + LightGlue com esferas de pose fixa (resíduo epipolar, perda de Cauchy);
#  - pontos marcados na base de paredes de posição conhecida: o raio cruza o piso (z do piso) e a coordenada perpendicular
#    tem de cair na parede (resíduo em metros, convertido em ângulo pela distância).
# Os pontos marcados são dados como pixels de vistas de vista_ret.py (rumo, elev, fov) e convertidos uma vez para
# coordenadas da foto (az, el) com a pose e a inclinação em uso; no ajuste, voltam a raios com a pose candidata.
# Mostra o ajuste, a incerteza (jacobiano) e o resíduo de cada restrição antes e depois.
# Uso: ajusta_pose_obs.py config.json
import sys,json,math,numpy as np
from scipy.optimize import least_squares
AX=83.1;N=1400
C=json.load(open(sys.argv[1]));E=C['esfera']
PE=json.load(open('data/rogacionista/poses_entrada.json'));INC=json.load(open('data/rogacionista/inclinacao.json'))
u0,v0,h0,z0=PE[str(E)];A0,B0=INC[str(E)]['A'],INC[str(E)]['B']
def pose(e):u,v,h,z=PE[str(e)];return np.array([u,v,z]),h,INC[str(e)]['A'],INC[str(e)]['B']
def vec(az,el,h,dA=0.,dB=0.):
    r_=np.radians(az);az=az-np.tan(np.radians(el))*(dA*np.cos(r_)+dB*np.sin(r_));el=el-(dB*np.cos(r_)-dA*np.sin(r_))
    th=np.radians(az-AX+h);e=np.radians(el);return np.stack([np.cos(e)*np.cos(th),np.cos(e)*np.sin(th),np.sin(e)],-1)
# pixels de vistas → direção no prédio (pose atual) → az/el da foto (já com a inclinação gravada desfeita, como os casamentos)
def dir_vista(rumo,elev,fov,x,y):
    F=N/2/math.tan(math.radians(fov/2));a=(x-N/2)/F;b=(y-N/2)/F;th=math.radians(rumo-AX);p=math.radians(elev)
    fw=np.array([math.cos(p)*math.cos(th),math.cos(p)*math.sin(th),math.sin(p)]);rt=np.array([-math.sin(th),math.cos(th),0.])
    up=np.array([0,0,1.])-fw*fw[2];up/=np.linalg.norm(up);d=fw+a*rt-b*up;return d/np.linalg.norm(d)
OBS=[]
for o in C['paredes']:
    for x,y in o['pixels']:
        d=dir_vista(o['rumo'],o['elev'],o['fov'],x,y)
        az=(math.degrees(math.atan2(d[1],d[0]))+AX-h0);el=math.degrees(math.atan2(d[2],math.hypot(d[0],d[1])))
        OBS.append((o['nome'],o['eixo'],o['valor'],o.get('zpiso',3.37),az,el))
PARES=[]
for b,peso in C['pares']:
    a,bb=(E,b) if E<b else (b,E);M=np.load(f"{C['casamentos']}/m{a}-{bb}.npz");FA,FB=M['FA'].astype('f8'),M['FB'].astype('f8')
    if E==bb:FA,FB=FB,FA   # FA sempre da esfera ajustada
    PARES.append((b,FA,FB,peso))
def residuos(p,det=False):
    u,v,h,dA,dB=p;c=np.array([u,v,z0]);R=[];D={}
    for b,FA,FB,peso in PARES:
        cb,hb,_,_=pose(b);ra=vec(FA[:,0],FA[:,1],h,dA,dB);rb=vec(FB[:,0],FB[:,1],hb)
        t=cb-c;t/=np.linalg.norm(t);n=np.cross(t,rb);r=np.einsum('ij,ij->i',ra,n)/(np.linalg.norm(n,axis=1)+1e-9);R.append(r*peso);D[f'par {E}-{b}']=r
    ro=[]
    for nome,eixo,valor,zp,az,el in OBS:
        d=vec(np.array([az]),np.array([el]),h,dA,dB)[0];k=(zp-z0)/d[2];X=c+k*d;dist=math.hypot(X[0]-u,X[1]-v)
        r=((X[0] if eixo=='u' else X[1])-valor)/dist;ro.append(r);D.setdefault(nome,[]).append((X[0] if eixo=='u' else X[1])-valor)
    R.append(np.array(ro)*C.get('peso_paredes',1.))
    R.append(np.array([dA/.5,dB/.5])*.004)   # prioridade fraca na inclinação gravada (σ 0,5°)
    out=np.concatenate(R);return (out,D) if det else out
p0=np.array([u0,v0,h0,0.,0.])
def resumo(p,tit):
    _,D=residuos(p,True);print(tit,f'u {p[0]:.3f} v {p[1]:.3f} rumo {p[2]:.2f} dA {p[3]:+.2f} dB {p[4]:+.2f}')
    for k,x in D.items():
        x=np.asarray(x)
        if k.startswith('par'):print(f'   {k}: coerentes (<0,25°) {(np.abs(x)<.0044).sum()} de {len(x)}, mediana dos coerentes {np.degrees(np.median(np.abs(x[np.abs(x)<.0044]))) if (np.abs(x)<.0044).any() else 0:.3f}°')
        else:print(f'   parede {k}: desvios (m) {" ".join(f"{y:+.2f}" for y in x)}')
resumo(p0,'pose atual:')
p=p0.copy()
for fs in (.01,.004,.002):r=least_squares(residuos,p,loss='cauchy',f_scale=fs,x_scale=[.1,.1,1.,.3,.3]);p=r.x
J=r.jac;rr=residuos(p);k=np.abs(rr)<.0044;Cv=np.linalg.pinv(J[k].T@J[k])*np.median(rr[k]**2);s=np.sqrt(np.diag(Cv))
resumo(p,'\npose ajustada:');print(f'   incerteza: u ±{s[0]:.3f} v ±{s[1]:.3f} rumo ±{s[2]:.2f}° dA ±{s[3]:.2f} dB ±{s[4]:.2f}')
json.dump(dict(esfera=E,atual=[u0,v0,h0,z0],ajustada=[round(float(p[0]),3),round(float(p[1]),3),round(float(p[2]),2),z0],dA=round(float(p[3]),2),dB=round(float(p[4]),2),sigma=[round(float(x),3) for x in s]),open(C['saida'],'w'),indent=1)

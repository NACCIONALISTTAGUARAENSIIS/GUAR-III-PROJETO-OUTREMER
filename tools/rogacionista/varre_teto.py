# Altura da treliça sem IA: varredura de planos horizontais entre pares de fotos. A altura em que as barras das duas fotos coincidem é a altura real da camada.
import sys,json,numpy as np,cv2
import geo  # geometria canônica (inclinação exata, rumo do eixo, poses)
O=sys.argv[1];A=json.load(open('data/rogacionista/ajuste_patio.json'));K=json.load(open(f'{O}/rog/ordem_folha.json'));AX=geo.AX;PX=40
IM={}
def foto(e):
    if e not in IM:
        g=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg',0).astype('f4');IM[e]=cv2.subtract(cv2.GaussianBlur(g,(0,0),8),g)  # barras escuras sobre o forro claro
    return IM[e]
def mapa(e,Z,u0,u1,v0,v1):
    su,sv,sh,zc=geo.pose(e);im=foto(e);H,W=im.shape;U,V=np.meshgrid(np.arange(u0,u1,1/PX),np.arange(v0,v1,1/PX));d0=U-su;d1=V-sv;az=(np.degrees(np.arctan2(d1,d0))+AX-sh+180)%360-180;la=np.arctan2(Z-zc,np.hypot(d0,d1));return cv2.remap(im,((az+180)/360*W).astype('f4'),((np.pi/2-la)/np.pi*H).astype('f4'),cv2.INTER_LINEAR)
PARES=[(13,12),(13,10),(13,16),(12,10),(13,15),(12,15)]
ZS=np.arange(6.5,13.01,.05)
FAIXAS=[(-7,-3.6),(-3.6,-1.5),(-1.5,1),(1,3.5),(3.5,6),(6,8.5),(8.5,11),(11,13),(13,15.5)]
out={}
for a,b in PARES:
    for u0,u1 in FAIXAS:
        for v0,v1 in ((-28,-20),(-20,-12),(-12,-5)):
            c=[]
            for Z in ZS:
                p=mapa(a,Z,u0,u1,v0,v1);q=mapa(b,Z,u0,u1,v0,v1);p=p-p.mean();q=q-q.mean();c.append(float((p*q).sum()/np.sqrt((p*p).sum()*(q*q).sum()+1e-6)))
            c=np.array(c);o=np.argsort(c)[::-1];top=[o[0]]
            for i in o[1:]:
                if all(abs(i-j)>12 for j in top):top.append(i)
                if len(top)==2:break
            out.setdefault((u0,u1),[]).append((a,b,v0,round(float(ZS[top[0]]),2),round(float(c[top[0]]),2),round(float(ZS[top[1]]),2),round(float(c[top[1]]),2)))
res={}
for k,v in out.items():
    bons=[x for x in v if x[4]>.25];res[str(k)]=dict(n=len(bons),z1=round(float(np.median([x[3] for x in bons])),2) if bons else None,z_lista=sorted(x[3] for x in bons),corr=round(float(np.median([x[4] for x in bons])),2) if bons else None,segundo=sorted(x[5] for x in bons if x[6]>.2));print(k,res[str(k)])
json.dump(res,open('data/rogacionista/treli_alturas.json','w'),indent=1)

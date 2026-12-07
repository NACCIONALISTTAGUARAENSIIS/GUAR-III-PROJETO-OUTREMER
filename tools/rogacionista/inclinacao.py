# Inclinação de cada foto pelas verticais do prédio. Numa panorâmica nivelada, vertical real é vertical na imagem; inclinada, dazimute/delevação = sec²(el)·(A·cos az + B·sin az).
import sys,json,numpy as np,cv2
O=sys.argv[1];K=json.load(open(f'{O}/rog/ordem_folha.json'));ES=[int(x) for x in sys.argv[2].split(',')];R={}
for e in ES:
    im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg',0);H,W=im.shape;L=cv2.createLineSegmentDetector(0).detect(im)[0].reshape(-1,4);dx=L[:,2]-L[:,0];dy=L[:,3]-L[:,1];n=np.hypot(dx,dy);m=(n>70)&(np.abs(dx)<np.abs(dy)*.12);L=L[m];dx=dx[m];dy=dy[m];n=n[m]
    xm=(L[:,0]+L[:,2])/2;ym=(L[:,1]+L[:,3])/2;az=np.radians(xm/W*360-180);el=np.radians(90-ym/H*180);ok=np.abs(el)<np.radians(55);az=az[ok];el=el[ok];s=(dx[ok]/dy[ok]);w=n[ok]
    # dx/dy em px = daz/del com sinal: y cresce para baixo
    y=-s*np.cos(el)**2;X=np.stack([np.cos(az),np.sin(az)],1);best=None;rng=np.random.default_rng(0)
    for _ in range(3000):
        i=rng.choice(len(y),2,replace=False)
        try:p=np.linalg.solve(X[i],y[i])
        except:continue
        r=np.abs(X@p-y);c=(w*(r<.006)).sum()
        if best is None or c>best[0]:best=(c,p)
    p=best[1]
    for _ in range(5):
        m2=np.abs(X@p-y)<.006;p=np.linalg.lstsq(X[m2]*w[m2,None]**.5,y[m2]*w[m2]**.5,rcond=None)[0]
    tau=np.degrees(np.hypot(*p));a0=np.degrees(np.arctan2(p[1],p[0]));R[e]=dict(A=round(float(np.degrees(p[0])),3),B=round(float(np.degrees(p[1])),3),tau=round(float(tau),2),az0=round(float(a0),1),n=int(m2.sum()),tot=len(y));print(e,R[e])
T_=json.load(open('data/rogacionista/inclinacao.json'));T_.update({str(k):v for k,v in R.items() if not T_.get(str(k),{}).get('manual')})  # entradas fixadas à mão (manual) não são sobrescritas
json.dump(T_,open('data/rogacionista/inclinacao.json','w'),indent=0)

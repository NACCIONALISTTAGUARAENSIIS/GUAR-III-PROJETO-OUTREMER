# Auditoria do modelo contra as fotos: renderiza o GLB em equirretangular do ponto de cada esfera (pintor, faces subdivididas), compara arestas visíveis com as da foto e mede o desvio em graus.
# Uso: auditoria.py O modelo.glb esferas(ou all) saida_dir
import sys,json,struct,math,csv,numpy as np,cv2
O,GLB,ES,SAI=sys.argv[1:5];AX=83.1;W_,H_=2000,1000;px=W_/360
A=json.load(open('data/rogacionista/ajuste_patio.json'));PE=json.load(open('data/rogacionista/poses_entrada.json'));K=json.load(open(f'{O}/rog/ordem_folha.json'));INC=json.load(open('data/rogacionista/inclinacao.json'));EX={50:(3.62,1.57,5.12,151.3),51:(-6.9,1.38,5.45,216.1),17:(-16.3,-1.95,1.75,87.),49:(-15.9,-3.3,4.45,74.)}
for k,v in PE.items():EX[int(k)]=(v[0],v[1],v[3],v[2])
import os;AJG=json.load(open(os.environ['AJG']))['esferas'] if os.environ.get('AJG') else {}  # AJG=ajuste_global.json: audita nas poses ajustadas (teste)
for k,v in AJG.items():EX[int(k)]=tuple(v['ajustada'][:3])+(v['ajustada'][3],)
b=open(GLB,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);bn=b[20+n+8:]
def ac(i,tp):
    x=J['accessors'][i];v=J['bufferViews'][x['bufferView']];c={'VEC3':3,'SCALAR':1,'VEC2':2,'VEC4':4}[x['type']];return np.frombuffer(bn,tp,x['count']*c,v['byteOffset']).reshape(-1,c)
a=math.radians(AX);ux,uy=math.sin(a),math.cos(a);vx,vy=math.cos(a),-math.sin(a)
def uvz(V):
    E,Z,N=V[:,0],V[:,1],-V[:,2];return np.stack([E*ux+N*uy,E*vx+N*vy,Z],1)
PV=[];PC=[]
FL={'fotos':(.55,.5,.5),'vidro':None,'piso_bege':(.7,.62,.5),'piso_granilite':(.45,.4,.33),'piso_ceramica':(.68,.66,.62),'piso_mez':(.6,.52,.4),'piso_pastilha':(.75,.75,.8),'piso_sala':(.62,.56,.5)}
for no,m in zip(J['nodes'],J['meshes']):
    pr=m['primitives'][0]
    if m['name']=='vidro' or m['name'].startswith('tela_'):continue
    V=ac(pr['attributes']['POSITION'],'f4');I=ac(pr['indices'],'u4').ravel();T=V[I].reshape(-1,3,3);
    if 'COLOR_0' in pr['attributes']:
        C=ac(pr['attributes']['COLOR_0'],'f4')**(1/2.2);Cf=C[I].reshape(-1,3,3).mean(1)
    else:Cf=np.tile(np.array(FL.get(m['name'],(.5,.5,.5))),(len(T),1))
    if 'extensions' in no:
        ex=no['extensions']['EXT_mesh_gpu_instancing']['attributes'];Tr=ac(ex['TRANSLATION'],'f4');Ro=ac(ex['ROTATION'],'f4')
        L=[]
        for t_,r_ in zip(Tr,Ro):
            th=2*math.atan2(r_[1],r_[3]);c,s=math.cos(th),math.sin(th);X=T[...,0]*c+T[...,2]*s;Zz=-T[...,0]*s+T[...,2]*c;L.append(np.stack([X+t_[0],T[...,1]+t_[1],Zz+t_[2]],-1))
        T=np.concatenate(L);Cf=np.tile(Cf,(len(Tr),1))
    Tu=uvz(T.reshape(-1,3)).reshape(-1,3,3);PV.append(Tu);PC.append(Cf)
TT=np.concatenate(PV);CC=np.concatenate(PC);print('triângulos',len(TT))
def proj(P,s):
    d0=P[...,0]-s[0];d1=P[...,1]-s[1];d2=P[...,2]-s[2];D=np.hypot(d0,d1);az=(np.degrees(np.arctan2(d1,d0))+AX-s[4]+180)%360-180;el=np.degrees(np.arctan2(d2,D));r=np.radians(az);az2=az+np.tan(np.radians(np.clip(el,-80,80)))*(s[5]*np.cos(r)+s[6]*np.sin(r));el2=el+s[6]*np.cos(r)-s[5]*np.sin(r);return (az2+180)*px,(90-el2)*px,np.sqrt(D*D+d2*d2)
def render(s):
    "z-buffer por amostragem: cada triângulo vira pontos com a distância real; o mais próximo vence em cada pixel"
    T,C=TT,CC
    for _ in range(8):
        x,y,_d=proj(T,s);dx=np.abs(x-np.roll(x,1,1));dx=np.minimum(dx,W_-dx);dy=np.abs(y-np.roll(y,1,1));g=(dx.max(1)+dy.max(1))>40
        if not g.any():break
        G=T[g];Cg=C[g];a_,b_,c_=G[:,0],G[:,1],G[:,2];ab,bc,ca=(a_+b_)/2,(b_+c_)/2,(c_+a_)/2;N=np.concatenate([np.stack(q,1) for q in ((a_,ab,ca),(ab,b_,bc),(ca,bc,c_),(ab,bc,ca))]);T=np.concatenate([T[~g],N]);C=np.concatenate([C[~g],np.tile(Cg,(4,1))])
    x,y,_d=proj(T,s);dx=np.abs(x-np.roll(x,1,1));ok=np.minimum(dx,W_-dx).max(1)<W_/4;T=T[ok];C=C[ok];x=x[ok];y=y[ok]
    ar=.5*np.abs((x[:,1]-x[:,0])*(y[:,2]-y[:,0])-(x[:,2]-x[:,0])*(y[:,1]-y[:,0]));ns=np.clip((ar*3).astype(int)+3,3,4000)
    Z=np.full((H_,W_),1e9,'f4');im=np.full((H_,W_,3),(235,205,170),np.uint8);rng=np.random.default_rng(0);bl=300000
    for i0 in range(0,len(T),bl):
        Tb=T[i0:i0+bl];Cb=C[i0:i0+bl];nb=ns[i0:i0+bl];idx=np.repeat(np.arange(len(Tb)),nb);jj=(np.arange(len(idx))-np.repeat(np.cumsum(nb)-nb,nb)+.5).astype('f4');r1=np.sqrt((jj*.6180339887)%1.);r2=(jj*.7548776662)%1.;w0=1-r1;w1=r1*(1-r2);w2=r1*r2
        Pt=(Tb[idx,0]*w0[:,None]+Tb[idx,1]*w1[:,None]+Tb[idx,2]*w2[:,None]);xs,ys,ds=proj(Pt,s);xi=np.clip(xs.astype(int),0,W_-1);yi=np.clip(ys.astype(int),0,H_-1);np.minimum.at(Z,(yi,xi),ds.astype('f4'));m=ds.astype('f4')<=Z[yi,xi];im[yi[m],xi[m]]=(np.clip(Cb[idx[m]][:,::-1],0,1)*255).astype(np.uint8)
    return im,Z
ids=[int(e) for e in ES.split(',')] if ES!='all' else sorted({int(k) for k in A['esferas']}|set(EX))  # todas as esferas com pose (antes, uma lista fixa de 30)
R=[]
for e in ids:
    if e in EX:su,sv,zc,sh=EX[e]
    else:
        su,sv,sh=A['esferas'][str(e)];zc=1.75 if e<43 else 5.12
    Ai,Bi=(-.75,.67) if e==46 else (INC[str(e)]['A'],INC[str(e)]['B'])
    if str(e) in AJG:Ai+=AJG[str(e)].get('dA',0);Bi+=AJG[str(e)].get('dB',0)
    s=(su,sv,zc,0,sh,Ai,Bi)
    im,Zb=render(s);ph=cv2.resize(cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg'),(W_,H_),interpolation=cv2.INTER_AREA)
    gm=cv2.medianBlur(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),3);gp=cv2.cvtColor(ph,cv2.COLOR_BGR2GRAY);em=cv2.Canny(gm,25,70);nl,lab,st,_=cv2.connectedComponentsWithStats(em,connectivity=8);em=np.where(st[lab,cv2.CC_STAT_AREA]>=35,em,0).astype(np.uint8);ep=cv2.Canny(cv2.GaussianBlur(gp,(0,0),1.2),40,110)
    dt=cv2.distanceTransform(255-ep,cv2.DIST_L2,3)/px;mask=np.zeros_like(em);mask[int(H_*.12):int(H_*.88)]=1;m=(em>0)&(mask>0)
    dv=dt[m] if m.any() else np.array([9.]);az_sec=[]
    yy,xx=np.nonzero(m)
    for s0 in np.arange(12)*W_/12:  # 12 setores de 30° a partir de az -180; antes range(0,W_,166) criava um 13º setor de 1,4° na emenda (artefato: a distância não dá a volta na borda)
        q=(xx>=s0)&(xx<s0+W_/12)
        az_sec.append(round(float(np.median(dt[yy[q],xx[q]])),2) if q.any() else None)
    # ajuste de pose contra o modelo: o que melhora movendo só a câmera é erro da pose; o que sobra é erro do modelo
    yy0,xx0=np.nonzero(m);az0=xx0/px-180;el0=90-yy0/px;ri=np.radians(az0);el_=el0-(Bi*np.cos(ri)-Ai*np.sin(ri));az_=az0-np.tan(np.radians(np.clip(el_,-80,80)))*(Ai*np.cos(ri)+Bi*np.sin(ri));dd=Zb[yy0,xx0];cel=np.cos(np.radians(el_));th=np.radians(az_-AX+sh);Pw=np.stack([su+dd*cel*np.cos(th),sv+dd*cel*np.sin(th),zc+dd*np.sin(np.radians(el_))],1)
    def nota(du,dv,dh):
        x_,y_,_d=proj(Pw,(su+du,sv+dv,zc,0,sh+dh,Ai,Bi));return float(np.median(dt[np.clip(y_.astype(int),0,H_-1),x_.astype(int)%W_]))
    bd=(0.,0.,0.);bn=nota(*bd)
    for _ in range(3):
        for i_,rg_ in ((2,np.arange(-2,2.01,.1)),(0,np.arange(-.6,.61,.03)),(1,np.arange(-.6,.61,.03))):
            for q in rg_:
                c_=list(bd);c_[i_]=float(q);n_=nota(*c_)
                if n_<bn-1e-4:bn=n_;bd=tuple(c_)
    R_FIT=dict(du=round(bd[0],2),dv=round(bd[1],2),dh=round(bd[2],1),med2=round(bn,3))
    R.append(dict(esfera=e,med=round(float(np.median(dv)),3),p90=round(float(np.percentile(dv,90)),2),frac1=round(float((dv<1).mean()),3),setores=az_sec,**R_FIT))
    print(e,R[-1],flush=True)
    ov=ph.copy();ov[em>0]=(0,255,0);cv2.imwrite(f'{SAI}/aud{e}.jpg',ov,[cv2.IMWRITE_JPEG_QUALITY,84]);cv2.imwrite(f'{SAI}/ren{e}.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,84])
json.dump(R,open(f'{SAI}/auditoria.json','w'),indent=0)

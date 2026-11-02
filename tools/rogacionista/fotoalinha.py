# Para cada par de esferas próximas, procura a pose relativa que faz a foto projetada coincidir com a foto real.
import json,math,sys,time,numpy as np,cv2,multiprocessing as mp
sys.path.insert(0,sys.argv[2]);from comum import *
O=sys.argv[1];INI=sys.argv[3];SAI=sys.argv[4];cv2.setNumThreads(1);W=256;H=128
B=Base(O);P0=json.load(open(INI));LO,LA=grade(H,W)
def prep(k):
    d=cv2.resize(B.dep(k,reg=True),(W,H),interpolation=cv2.INTER_NEAREST);im=B.img(k,W);g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype('f4');return d,g,bordas(g)
def nota_rap(d,g,ptsA,Eb,poseB):
    X,Y,Z=ptsA;x,y,z,h=poseB;dx,dy,dz=X-x,Y-y,Z-z;hz=np.hypot(dx,dy);lon=(np.arctan2(dx,dy)-math.radians(h)+np.pi)%(2*np.pi)-np.pi;la=np.arctan2(dz,hz);u=((lon+np.pi)/(2*np.pi)*W).astype(np.int32)%W;v=np.clip(((np.pi/2-la)/np.pi*H).astype(np.int32),0,H-1);r=hz*hz+dz*dz;o=np.argsort(-r);out=np.zeros((H,W),'f4');mk=np.zeros((H,W),bool);out[v[o],u[o]]=g[o];mk[v[o],u[o]]=True;e=bordas(out);m=cv2.erode(mk.astype('u1'),np.ones((3,3),'u1')).astype(bool);m[:14]=False;m[-14:]=False
    if m.sum()<2500:return -1.
    a=e[m]-e[m].mean();b=Eb[m]-Eb[m].mean();return float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()+1e-9))
def par(arg):
    a,b=arg;t0=time.time();da,ga,Ea=prep(a);db,gb,Eb=prep(b);pa=(P0[a]['x'],P0[a]['y'],B.zcam(a),P0[a]['h']);pb=(P0[b]['x'],P0[b]['y'],B.zcam(b),P0[b]['h'])
    Xa=nuvem(da,pa);Ga=ga.ravel();Xa=tuple(v.ravel() for v in Xa)
    # busca em 3 graus de liberdade, com B em z fixo
    atual=nota_rap(da,Ga,Xa,Eb,pb);res=[]
    for dyaw in np.arange(-36,37,6.):
        for dx in np.arange(-4.8,4.81,.6):
            for dy in np.arange(-4.8,4.81,.6):
                res.append((nota_rap(da,Ga,Xa,Eb,(pb[0]+dx,pb[1]+dy,pb[2],pb[3]+dyaw)),dx,dy,dyaw))
    res.sort(reverse=True);m=np.median([r[0] for r in res]);s0,dx0,dy0,dy0w=res[0];fino=[]
    for dyaw in np.arange(-5,5.1,1.):
        for dx in np.arange(-.5,.51,.1):
            for dy in np.arange(-.5,.51,.1):
                fino.append((nota_rap(da,Ga,Xa,Eb,(pb[0]+dx0+dx,pb[1]+dy0+dy,pb[2],pb[3]+dy0w+dyaw)),dx0+dx,dy0+dy,dy0w+dyaw))
    s,dx,dy,dw=max(fino)
    # segunda linha de confiança: o melhor máximo bem afastado do escolhido
    alt=[r[0] for r in res if math.hypot(r[1]-dx,r[2]-dy)>1.5 or abs(r[3]-dw)>12]
    return dict(a=a,b=b,atual=atual,s=s,dx=dx,dy=dy,dw=dw,mediana=float(m),rival=float(max(alt)) if alt else -1,t=time.time()-t0)
if __name__=='__main__':
    ks=list(B.inv);G={k:(P0[k]['x'],P0[k]['y']) for k in ks};pr=set()
    for a in ks:
        for b in B.inv[a]['links']:
            if b in B.inv:pr.add((a,b));pr.add((b,a))
        viz=sorted((math.hypot(G[a][0]-G[b][0],G[a][1]-G[b][1]),b) for b in ks if b!=a and B.inv[b]['level'][1]==B.inv[a]['level'][1])
        for d,b in viz[:3]:
            if d<10:pr.add((a,b));pr.add((b,a))
    pr=sorted(pr);print('pares dirigidos',len(pr),flush=True);L=[];t0=time.time()
    with mp.Pool(3) as p:
        for i,r in enumerate(p.imap_unordered(par,pr)):
            L.append(r)
            if i%20==0:print(i,int(time.time()-t0),'s',round(r['atual'],2),'->',round(r['s'],2),flush=True);json.dump(L,open(SAI,'w'))
    json.dump(L,open(SAI,'w'));print('fim',int(time.time()-t0),'s')

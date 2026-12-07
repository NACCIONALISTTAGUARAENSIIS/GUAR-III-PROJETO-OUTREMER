# Posição por coincidência de planos de parede entre esferas ligadas; árbitro independente: direções SIFT fortes.
import json,math,sys,numpy as np
sys.path.insert(0,sys.argv[2]);from comum import *
O=sys.argv[1];SAI=sys.argv[3];B=Base(O);PL=json.load(open(B.R+'/planos.json'));G=json.load(open(B.R+'/poses_google.json'));F=json.load(open(B.R+'/poses_finais.json'));ks=list(B.inv);ix={k:i for i,k in enumerate(ks)};N=len(ks);a=math.radians(AX);ux,uy=math.sin(a),math.cos(a);vx,vy=math.cos(a),-math.sin(a);lv={k:B.inv[k]['level'][1] for k in ks}
pos0={k:(G[k]['x'],G[k]['y']) for k in ks}
for k in B.GIN:pos0[k]=(F[k]['x'],F[k]['y'])
PA=[]
for i,p in enumerate(ks):
    for q in ks[i+1:]:
        if lv[p]!=lv[q] or p in B.EXT or q in B.EXT:continue
        d=math.hypot(pos0[p][0]-pos0[q][0],pos0[p][1]-pos0[q][1]);lig=q in B.inv[p]['links'] or p in B.inv[q]['links']
        if d>(16 if lig else 9):continue
        PA.append((p,q,lig))
print('pares candidatos',len(PA))
def med(p,q,eixo):
    ca=[c for c in PL[p][eixo] if c[1]>=1.5];cb=[c for c in PL[q][eixo] if c[1]>=1.5]
    if not ca or not cb:return None
    pp=pos0[p];pq=pos0[q];f=(lambda x,y:x*ux+y*uy) if eixo=='u' else (lambda x,y:x*vx+y*vy);o=f(*pp);q0=f(*pq);S=np.arange(-4.5,4.51,.05);sc=np.zeros(len(S))
    for c,ar in ca:
        for e,br in cb:
            x=(o+c)-(q0+e);sc+=min(ar,br)*np.exp(-((x-S)/.07)**2)  # desloc. de q que faz coincidir
    # preferência leve por pouco deslocamento
    sc2=sc*np.exp(-(S/8)**2);i=int(sc2.argmax());s=S[i];v=sc2[i];riv=sc2[np.abs(S-s)>.4].max() if (np.abs(S-s)>.4).any() else 0;return float(s),float(v),float(riv)
E={'u':[],'v':[]}
for p,q,lig in PA:
    for e in 'uv':
        r=med(p,q,e)
        if r and r[1]>=3 and r[1]>=1.25*r[2]:E[e].append((ix[p],ix[q],r[0],r[1],lig))
print('medidas aceitas u',len(E['u']),'v',len(E['v']))
dsol={}
for e in 'uv':
    Em=E[e];w=np.array([m[3] for m in Em],float);sol=np.zeros(N)
    for it in range(40):
        A=np.zeros((N,N));bb=np.zeros(N)
        for (i,j,s,v,lig),wi in zip(Em,w):
            A[i,i]+=wi;A[j,j]+=wi;A[i,j]-=wi;A[j,i]-=wi;bb[j]+=wi*s;bb[i]-=wi*s
        A+=.02*np.eye(N);sol=np.linalg.solve(A,bb);er=np.array([abs(sol[j]-sol[i]-s) for i,j,s,v,lig in Em]);w=np.array([m[3] for m in Em])/(1+(er/.15)**2)
    dsol[e]=sol;print(e,'resíduo mediano',round(float(np.median(er)),3),'m; p90',round(float(np.percentile(er,90)),3),'; desloc mediano',round(float(np.median(np.abs(sol))),2),'máx',round(float(np.abs(sol).max()),2))
Q={}
for k in ks:
    i=ix[k];X=pos0[k][0]+dsol['u'][i]*ux+dsol['v'][i]*vx;Y=pos0[k][1]+dsol['u'][i]*uy+dsol['v'][i]*vy;Q[k]=dict(F[k]);Q[k]['x']=float(X);Q[k]['y']=float(Y)
json.dump(Q,open(SAI,'w'));
# árbitro: direção SIFT em arestas fortes
pr=json.load(open(B.R+'/sfm/pares.json'));
def erro(P,mi=40,so_lig=False):
    L=[]
    for n,v in pr.items():
        if 'R' not in v or v['inl']<mi:continue
        a_,b_=n.split('|')
        if lv[a_]!=lv[b_] or a_ in B.GIN or b_ in B.GIN:continue
        h=math.radians(P[b_]['h']);C=np.array([[math.cos(h),-math.sin(h),0],[0,0,-1],[math.sin(h),math.cos(h),0]]);d=np.array([P[a_]['x']-P[b_]['x'],P[a_]['y']-P[b_]['y'],0]);n_=np.linalg.norm(d)
        if n_<.3:continue
        tt=np.array(v['t']);c=(C@d)@tt/n_;L.append(math.degrees(math.acos(min(1,abs(c)))))
    return len(L),round(float(np.median(L)),1),round(float(np.percentile(L,75)),1)
for nome,P in (('Google',G),('alinhamento anterior',F),('planos',Q)):print('árbitro SIFT',nome,erro(P))

# Combina as medidas dos pares numa solução global de posição e rumo; só aceita pares com máximo nítido.
import json,math,sys,numpy as np,collections
sys.path.insert(0,sys.argv[2]);from comum import *
O,_,PI,PAR,SAI=sys.argv[1:6];SMIN=float(sys.argv[6]) if len(sys.argv)>6 else .30;RIV=float(sys.argv[7]) if len(sys.argv)>7 else .03
B=Base(O);P=json.load(open(PI));ks=list(P);ix={k:i for i,k in enumerate(ks)};N=len(ks);L=json.load(open(PAR));wrap=lambda d:(d+180)%360-180
ac=[r for r in L if r['s']>=SMIN and r['s']-r['rival']>=RIV];print('pares dirigidos',len(L),'aceitos',len(ac),'; s mediano',round(float(np.median([r['s'] for r in L])),3),'; atual mediano',round(float(np.median([r['atual'] for r in L])),3))
# conferência entre as duas direções
por={(r['a'],r['b']):r for r in ac};cons=[];
for (a,b),r in por.items():
    q=por.get((b,a))
    if q and a<b:cons.append((math.hypot(r['dx']+q['dx'],r['dy']+q['dy']),abs(r['dw']+q['dw'])))
if cons:
    c=np.array(cons);print('pares com as duas direções aceitas:',len(c),'; divergência posição mediana',round(float(np.median(c[:,0])),2),'m, rumo',round(float(np.median(c[:,1])),1),'°')
for it in range(1):
    w=np.array([r['s']**2 for r in ac]);dx=np.zeros(N);dy=np.zeros(N);dh=np.zeros(N)
    for itr in range(30):
        A=np.zeros((N,N));bx=np.zeros(N);by=np.zeros(N);bh=np.zeros(N)
        for r,wi in zip(ac,w):
            i,j=ix[r['a']],ix[r['b']];A[i,i]+=wi;A[j,j]+=wi;A[i,j]-=wi;A[j,i]-=wi;bx[j]+=wi*r['dx'];bx[i]-=wi*r['dx'];by[j]+=wi*r['dy'];by[i]-=wi*r['dy'];bh[j]+=wi*r['dw'];bh[i]-=wi*r['dw']
        A+=.004*np.eye(N);dx=np.linalg.solve(A,bx);dy=np.linalg.solve(A,by);dh=np.linalg.solve(A,bh)
        er=np.array([math.hypot(dx[ix[r['b']]]-dx[ix[r['a']]]-r['dx'],dy[ix[r['b']]]-dy[ix[r['a']]]-r['dy'])+abs(dh[ix[r['b']]]-dh[ix[r['a']]]-r['dw'])/15 for r in ac]);w=np.array([r['s']**2 for r in ac])/(1+(er/.6)**2)
print('resíduo mediano',round(float(np.median(er)),2),'p90',round(float(np.percentile(er,90)),2));ap=collections.Counter();
for r,e in zip(ac,er):
    if e<1:ap[r['a']]+=1;ap[r['b']]+=1
print('deslocamento: mediana',round(float(np.median(np.hypot(dx,dy))),2),'m p90',round(float(np.percentile(np.hypot(dx,dy),90)),2),'; rumo mediana',round(float(np.median(np.abs(dh))),1),'° p90',round(float(np.percentile(np.abs(dh),90)),1));print('sem apoio:',[B.cat[k]['i'] for k in ks if ap[k]==0])
Q={k:dict(P[k]) for k in ks}
for k in ks:
    i=ix[k]
    if ap[k]>0 and k not in B.GIN:Q[k]['x']=P[k]['x']+float(dx[i]);Q[k]['y']=P[k]['y']+float(dy[i]);Q[k]['h']=P[k]['h']+float(dh[i]);Q[k]['apoio']=ap[k]
    else:Q[k]['apoio']=0
json.dump(Q,open(SAI,'w'))

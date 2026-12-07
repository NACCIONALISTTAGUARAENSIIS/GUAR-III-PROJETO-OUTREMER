# Erro por peça na quadra: projeta arestas conhecidas do modelo em cada esfera e procura a aresta mais forte da foto a até ±BUSCA graus. Converte o desvio em metros à distância da peça.
# Uso: confere_quadra.py O saida.csv. Linhas verticais: (nome,u,v,z0,z1). Horizontais: (nome,(u0,v0),(u1,v1),z). Uma aresta que a foto não mostra (escondida, sem contraste) sai como sem leitura.
import sys,json,csv,numpy as np,cv2
O,sai=sys.argv[1:3];K=json.load(open(f'{O}/rog/ordem_folha.json'));INC=json.load(open('data/rogacionista/inclinacao.json'));PE=json.load(open('data/rogacionista/poses_entrada.json'));AX=83.1;BUSCA=1.2;I={}
def amostra(e,U,V,Z,daz=0.,del_=0.):
    su,sv,sh,zc=PE[str(e)];Ai,Bi=INC[str(e)]['A'],INC[str(e)]['B']
    if e not in I:I[e]=cv2.cvtColor(cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg'),cv2.COLOR_BGR2GRAY).astype('f4')
    im=I[e];H,W=im.shape;d0=U-su;d1=V-sv;az=(np.degrees(np.arctan2(d1,d0))+AX-sh+180)%360-180;el=np.degrees(np.arctan2(Z-zc,np.hypot(d0,d1)));r=np.radians(az);az2=az+np.tan(np.radians(np.clip(el,-80,80)))*(Ai*np.cos(r)+Bi*np.sin(r))+daz;el2=el+Bi*np.cos(r)-Ai*np.sin(r)+del_
    return cv2.remap(im,((az2+180)/360*W).astype('f4'),((90-el2)/180*H).astype('f4'),cv2.INTER_LINEAR)
def pico(perf,passo):
    g=np.abs(np.gradient(perf));g=np.convolve(g,np.ones(3)/3,'same');i=int(np.argmax(g));ruido=np.median(g)+1e-3
    return (i-len(perf)//2)*passo,g[i]/ruido,g[i]
def vert(e,u,v,z0,z1):
    su,sv,_,_=PE[str(e)];d=np.hypot(u-su,v-sv);zs=np.linspace(z0,z1,24);ds=np.arange(-BUSCA,BUSCA+.001,.03);U=np.full((len(zs),len(ds)),u,'f4');V=np.full_like(U,v);Z=np.repeat(zs[:,None],len(ds),1).astype('f4');Ds=np.repeat(ds[None],len(zs),0).astype('f4')
    o=amostra(e,U,V,Z,Ds,0);p=np.median(o,axis=0);x,q,g=pico(p,.03);return x*np.pi/180*d,q,g,d
def hor(e,a,b,z):
    su,sv,_,_=PE[str(e)];ts=np.linspace(0,1,40);us=a[0]+(b[0]-a[0])*ts;vs=a[1]+(b[1]-a[1])*ts;d=np.hypot(us-su,vs-sv).mean();ds=np.arange(-BUSCA,BUSCA+.001,.03);U=np.repeat(us[:,None],len(ds),1).astype('f4');V=np.repeat(vs[:,None],len(ds),1).astype('f4');Z=np.full_like(U,z);De=np.repeat(ds[None],len(ts),0).astype('f4')
    o=amostra(e,U,V,Z,0,De);p=np.median(o,axis=0);x,q,g=pico(p,.03);return x*np.pi/180*d,q,g,d
def silh(e,u0,u1,v0,v1):
    "cantos da caixa que formam a silhueta vista da esfera: os de menor e maior ângulo"
    su,sv,_,_=PE[str(e)];C=[(u0,v0),(u0,v1),(u1,v0),(u1,v1)];th=[np.arctan2(c[1]-sv,c[0]-su) for c in C]
    r=th[0];d=[(t-r+np.pi)%(2*np.pi)-np.pi for t in th];return C[int(np.argmin(d))],C[int(np.argmax(d))]
GX=[-4.62,.27,5.21,10.15,15.09,20.03,24.97];L=[]
for e in (29,30):
    for u in GX[1:6]:
        a,b=silh(e,u-.165,u+.165,48.05,48.25);L.append(('v','pilar S',f'{u:.2f}a',e,e,(*a,.4,2.7)));L.append(('v','pilar S',f'{u:.2f}b',e,e,(*b,.4,2.7)))
        a,b=silh(e,u-.17,u+.17,18.7,18.85);L.append(('v','pilar N',f'{u:.2f}a',e,e,(*a,3.2,5.3)));L.append(('v','pilar N',f'{u:.2f}b',e,e,(*b,3.2,5.3)))
    for v in (30.95,36.,42.65):
        a,b=silh(e,24.85,25.05,v-.17,v+.17);L.append(('v','pilar L',f'{v}a',e,e,(*a,4.,5.5)));L.append(('v','pilar L',f'{v}b',e,e,(*b,4.,5.5)))
    G_=[]
    for u,v in ((1.95,26.3),(15.96,26.3),(2.08,46.7),(16.1,46.7)):
        for s_ in (-1.54,1.54):G_.append(('trave',u+s_,v))
    for u,v in ((22.24,36.55),(-3.84,36.48)):
        for s_ in (-1.54,1.54):G_.append(('trave',u,v+s_))
    for n,u,v in G_:L.append(('v',n,f'{u:.2f},{v:.2f}',e,e,(u,v,.3,1.9)))
    for u,v,w in ((1.99,27.3,.8875),(16.,27.3,.8875),(2.03,46.65,.9375),(16.11,46.65,.9375)):
        for s_ in (-w,w):L.append(('v','tabela',f'{u+s_:.2f},{v}',e,e,(u+s_,v,2.95,3.75)))
    for u,v in ((21.51,36.59),(-3.11,36.48)):
        for s_ in (-.885,.885):L.append(('v','tabela',f'{u},{v+s_:.2f}',e,e,(u,v+s_,2.75,3.6)))
    for u,v in ((25.05,43.36),(25.05,45.74),(23.9,48.25),(24.58,48.25)):L.append(('v','armário',f'{u},{v}',e,e,(u,v,.3,2.)))
for a_,b_ in ((24.79,26.76),(28.27,29.76),(32.54,34.),(36.95,38.44),(40.08,42.08)):
    for v in (a_,b_):L.append(('v','persiana O',str(v),30,29,(-7.8,v,4.1,5.)))
for v in (29.6,32.28,34.29,36.5,38.74,40.72,43.33):
    L.append(('v','grade O',str(v),30,29,(-5.2,v,1.2,2.3)))
for v in (29.6,32.28,34.35,36.5,38.68,40.72,43.33):
    L.append(('v','grade L',str(v),29,30,(23.5,v,3.25,3.85)))
for n,a,b,z in (('barra S',(.5,48.25),(4.8,48.25),2.86),('barra S',(10.6,48.25),(14.8,48.25),2.86),('topo S',(.5,48.25),(4.8,48.25),8.05),('topo S',(10.6,48.25),(14.8,48.25),8.05),('barra L',(25.05,24.4),(25.05,29.),2.86),('cobogó N base',(.6,18.7),(4.9,18.7),5.65),('cobogó N base',(10.5,18.7),(14.7,18.7),5.65),('cobogó N topo',(.6,18.7),(4.9,18.7),7.58),('cobogó N topo',(10.5,18.7),(14.7,18.7),7.58),('cobogó L base',(25.05,24.4),(25.05,30.5),5.67),('cobogó L base',(25.05,36.4),(25.05,42.3),5.67),('cobogó L topo',(25.05,24.4),(25.05,30.5),7.57),('cobogó L topo',(25.05,36.4),(25.05,42.3),7.57),('persiana topo',(-7.8,25.),(-7.8,26.6),5.14),('persiana topo',(-7.8,28.4),(-7.8,29.6),5.14),('persiana base',(-7.8,25.),(-7.8,26.6),3.96),('trilho O',(-7.66,37.),(-7.66,42.5),5.78),('faixa topo',(.5,48.2),(4.5,48.2),8.47),('grade topo L',(23.5,30.),(23.5,34.),3.93),('grade topo L',(23.5,39.),(23.5,43.),3.93),('grade topo O',(-5.2,30.),(-5.2,34.),3.93),('banzo baixo',(5.21,38.),(5.21,44.),8.1),('banzo baixo',(15.09,26.),(15.09,31.),8.1)):
    L.append(('h',n,f'{a}',29,30,(a,b,z)))
R=[]
for tp,g,n,e1,e2,par in L:
    for e in sorted({e1,e2}):
        x,q,gg,d=(vert(e,*par) if tp=='v' else hor(e,*par));ok=q>2.5 and gg>2.;R.append((g,n,e,round(d,1),round(float(x),3) if ok else '',round(float(q),1)))
with open(sai,'w',newline='') as f:
    c=csv.writer(f);c.writerow(['grupo','peca','esfera','distancia_m','desvio_m','contraste']);c.writerows(R)
G={}
for g,n,e,d,x,q in R:
    if x!='':G.setdefault(g,[]).append(x)
tot=[abs(x) for v in G.values() for x in v]
for g,v in G.items():print(f'{g:16s} n={len(v):3d} mediana {np.median(np.abs(v))*100:5.1f} cm  máx {np.max(np.abs(v))*100:5.1f} cm  média {np.mean(v)*100:+5.1f} cm')
print('total',len(tot),'de',len(R),'mediana %.1f cm, p90 %.1f cm'%(np.median(tot)*100,np.percentile(tot,90)*100))

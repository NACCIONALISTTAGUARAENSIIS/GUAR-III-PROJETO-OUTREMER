# Piso da quadra como desenho: cada linha é descrita por geometria aproximada, ajustada à planta retificada das esferas 29 e 30 e redesenhada limpa.
# Uso: piso_quadra.py planta_100px.png saida.json desenho.png sobreposicao.jpg. A planta cobre u -6..26, v 22..49 a 100 px/m (planta_piso.py).
# Ajuste: amostra pontos ao longo da peça, procura o centro da linha na normal, descarta pontos ruins e refaz reta, círculo ou curva. Mede também a largura.
import sys,json,math,numpy as np,cv2
PL,JS,DES,SOB=sys.argv[1:5];I=cv2.imread(PL).astype('f4')[...,::-1];S=100;U0,V0=-6.,22.;H,W=I.shape[:2]
def amostra(P):
    x=((P[...,0]-U0)*S-.5).astype('f4');y=((P[...,1]-V0)*S-.5).astype('f4');return cv2.remap(I,x,y,cv2.INTER_LINEAR)
ESC=dict(branco=lambda c:c.min(-1),amarelo=lambda c:np.minimum(c[...,0],c[...,1])-c[...,2],preto=lambda c:-c.max(-1),vermelho=lambda c:c[...,0]-c[...,1])
def perfil(P,N,cor,R=.22):
    d=np.arange(-R,R+.001,.01);Q=P[:,None,:]+d[None,:,None]*N[:,None,:];v=ESC[cor](amostra(Q));v=cv2.GaussianBlur(v,(0,0),sigmaX=1.5,sigmaY=.01);b=np.median(v,axis=1,keepdims=True);v=v-b;i=np.argmax(v,axis=1);a=v[np.arange(len(P)),i];esp=(v>a[:,None]*.5).sum(1)*.01;return d[i],a,esp
def bons(off,a,lim=12.):
    k=a>lim
    if k.sum()<4:return k
    m=np.median(off[k]);s=max(1.4826*np.median(np.abs(off[k]-m)),.015);return k&(np.abs(off-m)<2.5*s)
R=[]
def reta(cor,p0,p1,w=None,nome=''):
    p0=np.array(p0,float);p1=np.array(p1,float);L=np.linalg.norm(p1-p0);t=(p1-p0)/L;n=np.array((-t[1],t[0]));s=np.linspace(.05,.95,max(8,int(L*5)));P=p0+s[:,None]*(p1-p0);N=np.tile(n,(len(s),1));off,a,e=perfil(P,N,cor);k=bons(off,a)
    if k.sum()>=4:
        c=np.polyfit(s[k],off[k],1);res=off[k]-np.polyval(c,s[k]);q0=p0+n*np.polyval(c,0);q1=p1+n*np.polyval(c,1);rm=float(np.sqrt(np.mean(res**2)));larg=float(np.median(e[k]));ok=True
    else:q0,q1,rm,larg,ok=p0,p1,None,None,False
    R.append(dict(t='r',cor=cor,nome=nome,p0=np.round(q0,3).tolist(),p1=np.round(q1,3).tolist(),res=rm,larg=larg,ok=ok,w=w,desl=float(np.linalg.norm(q0-p0)+np.linalg.norm(q1-p1))/2))
def arco(cor,c,r,a0,a1,w=None,nome='',traco=None,fixa=False):
    c=np.array(c,float);t=np.radians(np.linspace(a0,a1,max(10,int(abs(a1-a0)/180*math.pi*r*6))));N=np.stack([np.cos(t),np.sin(t)],1);P=c+r*N;off,a,e=perfil(P,N,cor,R=.25);k=bons(off,a)
    if k.sum()>=6:
        Q=P[k]+N[k]*off[k,None];A=np.column_stack([2*Q,np.ones(len(Q))]);b=(Q**2).sum(1)
        if abs(a1-a0)>=60 and not fixa:
            s=np.linalg.lstsq(A,b,rcond=None)[0];c2=s[:2];r2=math.sqrt(max(s[2]+c2@c2,1e-3))
            if abs(r2-r)>.35 or np.linalg.norm(c2-c)>.5:c2,r2=c,r+float(np.median(off[k]))
        else:c2,r2=c,r+float(np.median(off[k]))
        res=np.linalg.norm(Q-c2,axis=1)-r2;rm=float(np.sqrt(np.mean(res**2)));larg=float(np.median(e[k]));ok=True
    else:c2,r2,rm,larg,ok=c,r,None,None,False
    R.append(dict(t='a',cor=cor,nome=nome,c=np.round(c2,3).tolist(),r=round(float(r2),3),a0=a0,a1=a1,res=rm,larg=larg,ok=ok,w=w,traco=traco))
def curva(cor,pts,w=None,nome='',traco=None):
    pts=np.array(pts,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))];s=np.arange(0,d[-1],.08);P=np.column_stack([np.interp(s,d,pts[:,0]),np.interp(s,d,pts[:,1])]);P=cv2.GaussianBlur(P.astype('f4')[None],(0,0),sigmaX=4,sigmaY=.01,borderType=cv2.BORDER_REPLICATE)[0].astype(float);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);N=np.column_stack([-T[:,1],T[:,0]]);off,a,e=perfil(P,N,cor,R=.3)
    k=a>10.;idx=np.arange(len(P));of2=np.interp(idx,idx[k],off[k]) if k.sum()>4 else off*0
    # mediana móvel e suavização da correção
    o3=np.array([np.median(of2[max(0,i-7):i+8]) for i in idx]);o4=cv2.GaussianBlur(o3.astype('f4')[None],(0,0),sigmaX=5,sigmaY=.01,borderType=cv2.BORDER_REPLICATE)[0].astype(float);Q=P+N*o4[:,None];res=(of2-o4)[k];R.append(dict(t='c',cor=cor,nome=nome,pts=np.round(Q[::2],3).tolist(),res=float(np.sqrt(np.mean(res**2))) if k.sum() else None,larg=float(np.median(e[k])) if k.sum() else None,ok=bool(k.sum()>4),w=w,traco=traco,frac=float(k.mean())))
UC,VC=9.2,36.5;ms=lambda p:(2*UC-p[0],p[1]);mv=lambda p:(p[0],2*VC-p[1])
B0,B1,B2,B3=-4.09,22.49,26.27,46.75;M0,M1=29.1,43.9;T0,T1=8.4,9.96
# ---- contorno e divisões, brancos
for p,q,n in (((B0,B2),(T0,B2),'fundo N esq'),((T1,B2),(B1,B2),'fundo N dir'),((B0,B3),(T0,B3),'fundo S esq'),((T1,B3),(B1,B3),'fundo S dir'),((B0,B2),(B0,B3),'lateral O'),((B1,B2),(B1,B3),'lateral L'),((T0,B2),(T0,B3),'lateral esq, meio'),((T1,B2),(T1,B3),'lateral dir, meio'),((B0,M0),(B1,M0),'linha N do futsal'),((B0,M1),(B1,M1),'linha S do futsal'),((UC,M0),(UC,M1),'meio da quadra')):reta('branco',p,q,.08,n)
# vôlei: linhas de ataque
for u in (6.17,12.23):reta('branco',(u,32.07),(u,40.93),.06,'ataque do vôlei')
arco('branco',(UC,VC),3.03,0,360,.07,'círculo central');arco('preto',(UC,VC),1.8,0,360,.05,'círculo central do basquete')
# ---- futsal nas pontas: área e linha tracejada, as duas pontas
for sg,bu in ((1,B0),(-1,B1)):
    for vc,a0,a1 in ((34.92,-90,0),(38.08,0,90)):
        arco('branco',(bu,vc),5.,a0 if sg>0 else 180-a1,a1 if sg>0 else 180-a0,.08,'área do futsal')
        ang=math.degrees(math.acos(min(1,(5.82)/7.))) ;
        if vc<36.5:b0,b1=-56.,0.
        else:b0,b1=0.,56.
        arco('branco',(bu,vc),7.,b0 if sg>0 else 180-b1,b1 if sg>0 else 180-b0,.08,'tracejada do futsal',traco=(.3,.3))
    reta('branco',(bu+sg*5.,34.92),(bu+sg*5.,38.08),.08,'área do futsal, reta');reta('branco',(bu+sg*7.,34.92),(bu+sg*7.,38.08),.08,'tracejada, reta')
    R[-1]['traco']=(.3,.3)
    # basquete principal, preto
    fx=bu+sg*5.8;reta('preto',(bu,34.09),(fx,34.09),.05,'garrafão');reta('preto',(bu,38.91),(fx,38.91),.05,'garrafão');reta('preto',(fx,34.09),(fx,38.91),.05,'lance livre')
    arco('preto',(fx,VC),1.8,-90 if sg>0 else 90,90 if sg>0 else 270,.05,'círculo do lance livre')
    rim=bu+sg*1.57
    if sg>0:arco('preto',(rim,VC),6.48,-85,85,.05,'três pontos')
    else:arco('preto',(rim,VC),6.48,95,265,.05,'três pontos')
    for v in (30.04,42.96):reta('preto',(bu,v),(rim+sg*.5,v),.05,'três pontos, reta')
    arco('preto',(bu+sg*1.18,VC),1.25,-90 if sg>0 else 90,90 if sg>0 else 270,.05,'semicírculo')
# ---- quadras transversais: geometria dada na ponta norte da esquerda, espelhada
CT=1.97
DT=14.03  # a quadra transversal da direita é a da esquerda deslocada, não espelhada: garrafões em 1,97 e 16,03
def T(p,su,sv):
    p=(p[0]+DT if su else p[0],p[1]);p=mv(p) if sv else p;return p
AMAR=[((.49,B2),(.49,31.53)),((3.47,B2),(3.47,31.53)),((.49,31.53),(3.47,31.53)),((-3.23,B2),(-3.23,29.1)),((7.16,B2),(7.16,29.1))]
CURSOL=[(-3.33,26.3),(-3.2,27.4),(-2.8,28.33),(-1.8,29.67),(-.6,30.6),(.47,31.13),(1.97,31.17),(3.67,31.16),(5.13,30.6),(6.27,29.67),(7.07,28.87),(7.47,27.53),(7.67,26.33)]
CURTR=[(-4.07,27.8),(-3.6,28.87),(-3.,29.67),(-2.2,30.6),(-1.53,31.07),(-.6,31.53),(.33,31.8),(1.67,31.89),(3.53,31.87),(4.6,31.64),(5.53,31.27),(6.6,30.6),(7.4,29.67),(8.,28.73),(8.33,28.0)]
VR=[((-1.8,28.56),(-1.8,VC)),((6.13,28.56),(6.13,VC)),((-1.8,28.56),(6.13,28.56)),((-1.8,VC),(6.13,VC)),((-1.8,33.91),(6.13,33.91))]
for su in (0,1):
    for sv in (0,1):
        for p,q in AMAR:reta('amarelo',T(p,su,sv),T(q,su,sv),.05,'garrafão transversal')
        cc=T((CT,31.53),su,sv);arco('amarelo',cc,1.17,0 if not sv else 180,180 if not sv else 360,.05,'lance livre transversal',fixa=True)
        cr=T((CT,27.4),su,sv)
        A0=math.degrees(math.atan2(29.1-27.4,5.19));arco('amarelo',cr,5.45,A0 if not sv else 180+A0,180-A0 if not sv else 360-A0,.05,'três pontos transversal')
        cn=T((CT,27.29),su,sv);arco('amarelo',cn,.65,0 if not sv else 180,180 if not sv else 360,.04,'semicírculo transversal',fixa=True)
        curva('branco',[T(p,su,sv) for p in CURSOL],.08,'área transversal');curva('branco',[T(p,su,sv) for p in CURTR],.08,'tracejada transversal',traco=(.3,.3))
        for p,q in VR:reta('vermelho',T(p,su,sv),T(q,su,sv),.05,'minivôlei')
# tracinhos e marcas: dados, sem ajuste
MARC=[]
for su in (0,1):
    for sv in (0,1):
        for u in (-1.64,5.93):MARC.append(('branco',T((u,B2-.25),su,sv),T((u,B2+.25),su,sv),.06))
        MARC.append(('vermelho_t',T((-3.2,33.91),su,sv),T((-2.04,33.91),su,sv),.05));MARC.append(('vermelho_t',T((6.4,33.91),su,sv),T((7.6,33.91),su,sv),.05))
for sg,bu in ((1,B0),(-1,B1)):
    for v in (32.07,40.93):MARC.append(('branco',(bu-.25,v),(bu+.25,v),.06))
    for v in (34.09,38.91):
        for d in (1.82,3.96,4.8):MARC.append(('preto',(bu+sg*d,v-.05),(bu+sg*d,v+.05),.04))
        MARC.append(('preto',(bu+sg*2.69,v),(bu+sg*3.02,v),.1))
for u in (-.03,5.93,12.43,18.42):MARC.append(('branco',(u,VC-.17),(u,VC+.17),.07))
PONTOS=[(1.95,VC,.08,'branco'),(16.43,VC,.08,'branco')]
QUAD=[(-2.91,VC,.07),(ms((-2.91,VC))[0],VC,.07)]
json.dump(dict(pecas=R,marcas=MARC,pontos=PONTOS,quad=QUAD),open(JS,'w'),ensure_ascii=False,indent=0)
# ---- relatório
Gr={}
for r in R:Gr.setdefault(r['cor'],[]).append(r)
tot=0;falha=[]
for c,L in Gr.items():
    rs=[x['res'] for x in L if x['ok'] and x['res'] is not None];ls=[x['larg'] for x in L if x['ok'] and x['larg']];print(f'{c:9s} peças {len(L):3d} ajustadas {len(rs):3d} resíduo mediano {np.median(rs)*100:4.1f} cm, máx {np.max(rs)*100:4.1f} cm; largura mediana aparente {np.median(ls)*100:4.1f} cm')
    falha+=[(x['nome'],x.get('p0') or x.get('c')) for x in L if not x['ok']]
print('sem ajuste:',falha)
c=[r for r in R if r['t']=='r' and r['cor']=='branco'][:11]
for r in c:print(r['nome'],r['p0'],r['p1'],'res',None if r['res'] is None else round(r['res']*100,1),'larg',r['larg'])
for r in R:
    if r['t']=='a' and r['nome'] in('círculo central','círculo central do basquete','área do futsal','três pontos','lance livre transversal','três pontos transversal','círculo do lance livre'):print(r['nome'],r['c'],r['r'],None if r['res'] is None else round(r['res']*100,1))

# ---- desenho limpo: retas alinhadas aos eixos, a 100 px/m
DU0,DU1,DV0,DV1=-5.2,25.05,22.82,48.25;DS=100;DW,DH=int((DU1-DU0)*DS),int((DV1-DV0)*DS)
def med(u0,u1,v0,v1):
    c=I[int((v0-V0)*S):int((v1-V0)*S),int((u0-U0)*S):int((u1-U0)*S)].reshape(-1,3);return np.median(c,axis=0)
LAR=(med(2.,5.5,33,35.8)+med(13,16,37,40))/2;AZ=(med(-3.2,-.5,31,33)+med(19,21.8,40,43))/2;VER=np.array((70.,190.,80.));BOR=(med(4,7,25.,25.9)+med(4,7,47.1,47.8))/2;print('cores: laranja',LAR.round(),'azul',AZ.round(),'verde',VER.round(),'borda',BOR.round())
D=np.zeros((DH,DW,3),'f4')
def ret(u0,u1,v0,v1,c):
    D[max(0,int((v0-DV0)*DS)):int((v1-DV0)*DS),max(0,int((u0-DU0)*DS)):int((u1-DU0)*DS)]=c
EIXO={}
def eixo(r):
    p0,p1=np.array(r['p0']),np.array(r['p1']);
    if abs(p1[0]-p0[0])>abs(p1[1]-p0[1]):m=(p0[1]+p1[1])/2;return (p0[0],m),(p1[0],m)
    m=(p0[0]+p1[0])/2;return (m,p0[1]),(m,p1[1])
FB=dict(BO=-4.06,BL=22.48,N=26.26,Sv=46.77,T0=8.39,T1=9.98,M0=29.12,M1=43.92)
ret(DU0,DU1,DV0,DV1,BOR);ret(DU0,DU1,DV0,24.6,np.array((.41,.49,.59))*255);ret(23.5,DU1,24.6,44.,np.array((.1,.38,.72))*255);ret(23.5,DU1,44.,DV1,np.array((.2,.62,.88))*255)
for a,b in ((FB['BO'],FB['T0']),(FB['T1'],FB['BL'])):ret(a,b,FB['N'],FB['M0'],VER);ret(a,b,FB['M1'],FB['Sv'],VER)
ret(FB['BO'],FB['BL'],FB['M0'],FB['M1'],AZ);ret(.215,18.17,32.085,40.945,LAR)
# módulo do piso: 0,25 m, por autocorrelação
g_=D.copy()
# fase medida: juntas escuras em u ≡ 0,125 e v ≡ 0,13 (mod 0,25), em 4 a 6 regiões sem linhas pintadas
for k in np.arange((.125-DU0)%.25,DU1-DU0,.25):g_[:,int(k*DS)]*=.965
for k in np.arange((.13-DV0)%.25,DV1-DV0,.25):g_[int(k*DS),:]*=.965
D=g_
CORL=dict(branco=(244,240,226),preto=(52,50,62),amarelo=(240,208,20),vermelho=(196,40,50),vermelho_t=(196,40,50))
def PX(p):return ((p[0]-DU0)*DS,(p[1]-DV0)*DS)
def linha(P,c,w,traco=None,alfa=1.):
    P=np.array(P,float);tmp=D.copy()
    if traco:
        d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];n=int(d[-1]/(traco[0]+traco[1]))+1
        for k in range(n):
            s=np.arange(k*(traco[0]+traco[1]),min(k*(traco[0]+traco[1])+traco[0],d[-1]),.02)
            if len(s)<2:continue
            Q=np.column_stack([np.interp(s,d,P[:,0]),np.interp(s,d,P[:,1])]);cv2.polylines(tmp,[np.int32(np.array([PX(q) for q in Q])*16)],False,c,max(1,int(round(w*DS))),cv2.LINE_AA,4)
    else:cv2.polylines(tmp,[np.int32(np.array([PX(q) for q in P])*16)],False,c,max(1,int(round(w*DS))),cv2.LINE_AA,4)
    D[:]=D*(1-alfa)+tmp*alfa
ORD=('vermelho','preto','amarelo','branco')
for cor in ORD:
    for r in R:
        if r['cor']!=cor:continue
        w=r['w'] or .05;al=.85 if cor=='vermelho' else 1.
        if r['t']=='r':
            q0,q1=eixo(r);linha([q0,q1],CORL[cor],w,r.get('traco'),al)
        elif r['t']=='a':
            t=np.radians(np.linspace(r['a0'],r['a1'],max(12,int(abs(r['a1']-r['a0'])*2))));c=np.array(r['c']);linha(np.column_stack([c[0]+r['r']*np.cos(t),c[1]+r['r']*np.sin(t)]),CORL[cor],w,r.get('traco'),al)
        else:linha(r['pts'],CORL[cor],w,r.get('traco'),al)
for cor,p,q,w in MARC:
    if cor=='vermelho_t':linha([p,q],CORL[cor],w,(.2,.1),.85)
    else:linha([p,q],CORL[cor],w)
for u,v,r_,c in PONTOS:cv2.circle(D,tuple(int(x) for x in PX((u,v))),int(r_*DS),CORL[c],-1,cv2.LINE_AA)
for u,v,h_ in QUAD:ret(u-h_,u+h_,v-h_,v+h_,(150,150,150))
# logotipo recomposto; 7,9 + x/200, 35,2 + y/200 no recorte a 200 px/m
def L_(x,y):return (7.9+x/200,35.2+y/200)
pl_=lambda pts,c:cv2.fillPoly(D,[np.int32(np.array([PX(L_(*p)) for p in pts])*16)],c,cv2.LINE_AA,4)
pl_([(205,92),(258,120),(358,150),(358,215),(340,362),(300,362),(300,400),(245,430),(205,400),(160,395),(160,360),(205,360)],(250,246,236))
pl_([(215,100),(245,100),(245,365),(295,365),(295,395),(250,395),(250,425),(215,425),(215,395),(168,395),(168,365),(215,365)],(36,84,190));pl_([(215,100),(232,100),(258,135),(245,150)],(36,84,190))
cv2.ellipse(D,tuple(int(x) for x in PX(L_(305,170))),(int(.2*DS),int(.21*DS)),0,20,340,(206,50,44),int(.045*DS),cv2.LINE_AA)
for k in range(5):
    y=228+k*26;pl_([(262,y),(295,y+13),(328,y),(328,y+16),(295,y+30),(262,y+16)],(238,214,50))
# inscrição rosa, ilegível: copiada da planta
Px0,Px1,Py0,Py1=7.0,11.4,29.7,30.95;c_=I[int((Py0-V0)*S):int((Py1-V0)*S),int((Px0-U0)*S):int((Px1-U0)*S)];ma=(np.clip((c_[...,0]-c_[...,1]+45)/25,0,1)*(c_.min(-1)<185))[...,None];ma=cv2.GaussianBlur(ma,(0,0),1.)[...,None];y0_,x0_=int((Py0-DV0)*DS),int((Px0-DU0)*DS);D[y0_:y0_+c_.shape[0],x0_:x0_+c_.shape[1]]=D[y0_:y0_+c_.shape[0],x0_:x0_+c_.shape[1]]*(1-ma)+c_*ma
cv2.imwrite(DES,np.clip(D,0,255).astype('u1')[...,::-1],[cv2.IMWRITE_PNG_COMPRESSION,9])
# sobreposição: metade esquerda foto, com as linhas do desenho por cima em fios
o=I[int((DV0-V0)*S):int((DV1-V0)*S),int((DU0-U0)*S):int((DU1-U0)*S)].copy();d_=np.clip(D,0,255)
h_,w_=min(o.shape[0],d_.shape[0]),min(o.shape[1],d_.shape[1]);o=o[:h_,:w_];d_=d_[:h_,:w_];m_=np.abs(d_-cv2.GaussianBlur(d_,(0,0),6)).sum(-1)>70;o[m_]=(0,255,0)
cv2.imwrite(SOB,o[...,::-1].astype('u1'),[cv2.IMWRITE_JPEG_QUALITY,84])

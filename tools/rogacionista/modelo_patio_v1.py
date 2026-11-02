# Modelo do pátio e do mezanino, peça por peça, com evidência. Coordenadas (u,v,z) em metros: u = leste (rumo 83,1°), v = sul, z = piso do térreo.
import csv,json,math,struct,sys,io,numpy as np,cv2
from PIL import Image
sys.path.insert(0,sys.argv[1]+'/an');from comum import *
O,WEB,DOC=sys.argv[1:4];B=Base(O);A=json.load(open(B.R+'/../rog/ajuste1.json')) if False else json.load(open('data/rogacionista/ajuste_patio.json'))
a=math.radians(AX);ux,uy=math.sin(a),math.cos(a);vx,vy=math.cos(a),-math.sin(a)
def W3(p):  # (u,v,z) -> three.js (leste, cima, -norte)
    p=np.asarray(p,float);E=p[...,0]*ux+p[...,1]*vx;N=p[...,0]*uy+p[...,1]*vy;return np.stack([E,p[...,2],-N],-1)
FF=B.M['piso_a_piso'];H0=B.M['h_camera'];FOR=3.0;GUARDA=1.42;PARAP=.72;TOPO_L1=6.7;BEIRAL=5.57;TOPO_COL=8.9;COR=dict(colunaR=(.72,.09,.07),ped=(.72,.72,.74),esc=(.27,.22,.16),branco=(.9,.9,.88),azul=(.05,.27,.62),azulm=(.11,.37,.72),tubo=(.93,.92,.86),treli=(.72,.2,.13),cob=(.93,.86,.74),vaso=(.72,.66,.54),folha=(.2,.42,.16),telha=(.42,.44,.46))
PECAS=[];TV=[];TI=[];TC=[]
def reg(id_,tipo,pos,ev,st):PECAS.append(dict(id=id_,tipo=tipo,pos=pos,evidencia=ev,status=st))
def luz(n):
    n=n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-9);return .72+.28*np.clip(n[...,1],-1,1)*.6+.12*n[...,0]
def tri(p,c):
    k=len(TV);p=np.asarray(p,float);n=np.cross(p[1]-p[0],p[2]-p[0]);TV.extend(W3(p).tolist());l=float(luz(n[[0,2,1]]*np.array([1,1,1])));TC.extend([[c[0]*l,c[1]*l,c[2]*l]]*3);TI.extend([k,k+1,k+2])
def quad(a_,b,c,d,col):tri([a_,b,c],col);tri([a_,c,d],col)
def caixa(u0,u1,v0,v1,z0,z1,col):
    P=lambda i,j,k:(u1 if i else u0,v1 if j else v0,z1 if k else z0)
    for f in ((P(0,0,1),P(1,0,1),P(1,1,1),P(0,1,1)),(P(0,0,0),P(0,1,0),P(1,1,0),P(1,0,0)),(P(0,0,0),P(1,0,0),P(1,0,1),P(0,0,1)),(P(0,1,0),P(0,1,1),P(1,1,1),P(1,1,0)),(P(0,0,0),P(0,0,1),P(0,1,1),P(0,1,0)),(P(1,0,0),P(1,1,0),P(1,1,1),P(1,0,1))):quad(*f,col)
def cil(p0,p1,r,col,n=10):
    p0=np.array(p0,float);p1=np.array(p1,float);d=p1-p0;L=np.linalg.norm(d)
    if L<1e-6:return
    d/=L;e=np.cross(d,[0,0,1.]);e=e if np.linalg.norm(e)>.1 else np.cross(d,[1.,0,0]);e/=np.linalg.norm(e);f=np.cross(d,e)
    for i in range(n):
        t0,t1=i/n*2*np.pi,(i+1)/n*2*np.pi;c0=e*math.cos(t0)+f*math.sin(t0);c1=e*math.cos(t1)+f*math.sin(t1);quad(p0+r*c0,p0+r*c1,p1+r*c1,p1+r*c0,col)
OC=[]  # oclusores (caixas) para escolher a foto
def ocl(u0,u1,v0,v1,z0,z1):OC.append((min(u0,u1),max(u0,u1),min(v0,v1),max(v0,v1),min(z0,z1),max(z0,z1)))
P=A['pontos']
# colunas e pedestais
for c in ('C1','C2','C3','C4','C5','C6'):
    u,v,_=P[c];cil((u,v,0),(u,v,TOPO_COL),.35,COR['colunaR'],16);caixa(u-.75,u+.75,v-.75,v+.75,0,.5,COR['ped']);ocl(u-.3,u+.3,v-.3,v+.3,0,TOPO_COL);ocl(u-.75,u+.75,v-.75,v+.75,0,.5)
    reg(c,'coluna',[round(u,2),round(v,2)],'interseção de azimutes lidos em 12 fotos, erro mediano 0,1°; diâmetro 0,70 m pela largura aparente na esfera 12; topo 8,9 m pelas esferas 10','medida')
    reg('ped_'+c,'pedestal',[round(u,2),round(v,2)],'largura 1,5 m e altura 0,5 m pela face próxima na esfera 12','estimada')
# pilares sob o parapeito sul
for k in('P1','P2','P3'):
    u,v,_=P[k];caixa(u-.22,u+.22,v-.22,v+.22,0,FOR,COR['branco']);ocl(u-.22,u+.22,v-.22,v+.22,0,FOR);reg(k,'pilar',[round(u,2),round(v,2)],'contato com o piso lido nas esferas 12 e 13; espaçamento 4,95 m','medida')
# superfícies com foto: (nome, P0, eixo a, eixo b, px/m, esferas, normal)
UW,UE,VS=-4.29,14.18,-1.85;VN=-29.5;BU0,BU1,VB=-.7,8.2,-24.5;L1W,L1E,L1S=-7.06,15.53,-.37;PW,PE,PS=-3.74,12.2,-3.96;EV=P['EB'][1];EU0=P['EB'][0];RUN=4.89;EW=1.21
N0=[10,12,13,14,15,16];N1=[43,44,45,46,47,48];SF=[]
def sup(nome,p0,ea,eb,pxm,esf,ev,st='medida'):
    p0=np.array(p0,float);ea=np.array(ea,float);eb=np.array(eb,float);SF.append(dict(nome=nome,p0=p0,ea=ea,eb=eb,px=pxm,esf=esf));reg(nome,'superfície com foto',[list(np.round(p0,2)),list(np.round(p0+ea+eb,2))],ev,st)
ev_pl='planos de parede extraídos das fotos após o ajuste'
sup('piso_t',(UW,VN,.0),(UE-UW,0,0),(0,VS-VN,0),48,N0,'piso em z=0 pela altura da câmera; limite norte em -29,5 é inferido','medida')
sup('par_S0',(UW,VS,0),(UE-UW,0,0),(0,0,FOR),56,N0,ev_pl+': v=-1,85, 6 fotos');sup('par_E0',(UE,VN,0),(0,VS-VN,0),(0,0,FOR),56,N0,ev_pl+': u=14,18, 6 fotos');sup('par_W0',(UW,VN,0),(0,VS-VN,0),(0,0,FOR),56,N0,ev_pl+': u=-4,29, 4 fotos; porta confere')
sup('bloco_N',(BU0,VB,0),(BU1-BU0,0,0),(0,0,TOPO_L1-.0),56,N0,'extremos pelos azimutes -114,7° e -70° na esfera 13; plano v=-24,48, 4 fotos')
sup('piso_mW',(L1W,VN,FF),(PW-L1W,0,0),(0,L1S-VN,0),40,N1,'parapeito u=-3,74 e parede u=-7,06; limite norte inferido');sup('piso_mE',(PE,VN,FF),(L1E-PE,0,0),(0,L1S-VN,0),40,N1,'parede u=15,53; parapeito 12,2 pela simetria com as colunas: estimado','estimada');sup('piso_mS',(PW,PS,FF),(PE-PW,0,0),(0,L1S-PS,0),40,N1,'parapeito v=-3,96 e parede v=-0,37')
sup('par_S1',(L1W,L1S,FF),(L1E-L1W,0,0),(0,0,TOPO_L1-FF),56,N1,ev_pl+': v=-0,37, 3 fotos');sup('par_E1',(L1E,VN,FF),(0,L1S-VN,0),(0,0,TOPO_L1-FF),56,N1,ev_pl+': u=15,53, 2 fotos');sup('par_W1',(L1W,VN,FF),(0,L1S-VN,0),(0,0,TOPO_L1-FF),56,N1,ev_pl+': u=-7,06, 2 fotos')
# parapeitos: face voltada ao pátio (vista do térreo e do mezanino) e face voltada ao corredor
for nm,p0,ea in (('S',(PW,PS),(PE-PW,0)),('W',(PW,VB),(0,PS-VB)),('E',(PE,VN),(0,PS-VN))):
    sup('parap_'+nm,(p0[0],p0[1],FOR-.0),(ea[0],ea[1],0),(0,0,FF-FOR+PARAP),56,N0+N1,'parapeito de alvenaria: altura 0,72 m lida na esfera 13','estimada');ocl(p0[0]-.06,p0[0]+ea[0]+.06,p0[1]-.06,p0[1]+ea[1]+.06,FOR,FF+PARAP)
    # tubos e aletas azuis
    L=math.hypot(*ea);d=np.array(ea)/L;n=int(L/1.4)
    for z in (GUARDA-.3,GUARDA):cil((p0[0],p0[1],FF+z),(p0[0]+ea[0],p0[1]+ea[1],FF+z),.03,COR['tubo'],6)
    for i in range(n+1):
        q=np.array(p0)+d*i*L/max(n,1);caixa(q[0]-.05-.0,q[0]+.05,q[1]-.05,q[1]+.05,FF+PARAP-.05,FF+GUARDA+.1,COR['azulm'])
    reg('guarda_'+nm,'guarda-corpo',[list(np.round(p0,2)),[round(p0[0]+ea[0],2),round(p0[1]+ea[1],2)]],'dois tubos e aletas azuis a cada 1,4 m (10 aletas entre colunas na esfera 13); topo 1,42 m lido na esfera 13','estimada')
Zr=TOPO_COL+.25
for nm,p0,ea in (('fech_S',(L1W,L1S,TOPO_L1),(L1E-L1W,0,0)),('fech_N',(L1W,VN,TOPO_L1),(L1E-L1W,0,0)),('fech_E',(L1E,VN,TOPO_L1),(0,L1S-VN,0)),('fech_W',(L1W,VN,TOPO_L1),(0,L1S-VN,0))):
    sup(nm,p0,ea,(0,0,Zr-TOPO_L1),40,N0+N1,'fechamento ondulado visto nas fotos entre a cobertura do corredor e a treliça; plano igual à parede do corredor, topo 9,15 m estimado','estimada')
# oclusores estruturais
for u0,u1,v0,v1,z0,z1 in ((UW-.1,UW,VN,VS,0,FOR),(UE,UE+.1,VN,VS,0,FOR),(UW,UE,VS,VS+.1,0,FOR),(BU0,BU1,VB-.1,VB,0,TOPO_L1),(L1W,PW,VN,L1S,FOR,FF),(PE,L1E,VN,L1S,FOR,FF),(PW,PE,PS,L1S,FOR,FF),(L1W-.1,L1W,VN,L1S,FF,TOPO_L1),(L1E,L1E+.1,VN,L1S,FF,TOPO_L1),(L1W,L1E,L1S,L1S+.1,FF,TOPO_L1)):ocl(u0,u1,v0,v1,z0,z1)
# laje vista por baixo
for u0,u1,v0,v1 in ((L1W,PW,VN,L1S),(PE,L1E,VN,L1S),(PW,PE,PS,L1S)):
    quad((u0,v0,FOR),(u0,v1,FOR),(u1,v1,FOR),(u1,v0,FOR),COR['branco'])
reg('laje','laje do mezanino',[FOR,FF],'forro 3,03 m (razão na esfera 13); piso superior 3,20 m (escada, esfera 10)','medida')
# escada
n=18;rs=FF/n;tr=RUN/n
for i in range(n):
    u1=EU0-i*tr;u0=u1-tr;caixa(u0,u1,EV-EW/2,EV+EW/2,0 if i==0 else i*rs-.28,(i+1)*rs,COR['esc'])
for s,(v0,v1) in (('N',(EV-EW/2-.15,EV-EW/2)),('S',(EV+EW/2,EV+EW/2+.15))):
    for i in range(n+1):
        pass
    u0,u1=EU0,EU0-RUN
    for v in (v0,v1):
        pass
    for z_ofs,col in ((.95,COR['tubo']),):
        a0=(u0,v0,0);b0=(u1,v0,FF-.9+.0);
    # banda lateral inclinada
    for vv,flip in ((v0,0),(v1,1)):
        A_=(u0,vv,0);B_=(u1,vv,FF-.75);C_=(u1,vv,FF+.95);D_=(u0,vv,.95);quad(A_,B_,C_,D_,COR['branco'])
    quad((u0,v0,.95),(u1,v0,FF+.95),(u1,v1,FF+.95),(u0,v1,.95),COR['tubo']);quad((u0,v0,0),(u0,v0,.95),(u0,v1,.95),(u0,v1,0),COR['branco'])
    cil((u0,(v0+v1)/2,1.05),(u1,(v0+v1)/2,FF+1.05),.03,COR['tubo'],6);
    for t in np.linspace(0,1,4):
        q=u0+(u1-u0)*t;z=t*FF;caixa(q-.08,q+.08,v0-.02,v1+.02,z+.85,z+1.45,COR['azulm'])
reg('escada','escada',[[round(EU0,2),round(EV,2)],[round(EU0-RUN,2),round(EV,2)]],f'base pelo contato com o piso em 3 fotos; largura 1,21 m e lance 4,89 m pela razão de larguras na esfera 10; {n} degraus de {rs*100:.1f} cm são cálculo pela altura','medida')
# patamar do topo
caixa(PW,EU0-RUN,VB,EV+EW/2+.15,FOR,FF,COR['branco']);sup('patamar',(PW,VB,FF+.01),(EU0-RUN-PW,0,0),(0,EV+EW/2+.15-VB,0),40,N1,'esfera 43 ajustada cai aqui; extensão estimada','estimada')
# cobertura do corredor superior
def tel(p0,p1,p2,p3,nome):
    quad(p0,p1,p2,p3,COR['telha']);reg(nome,'cobertura do corredor',[list(np.round(p0,2)),list(np.round(p2,2))],'beiral z=5,57 (esfera 13, azimute 85°, elevação 21,5°) e encontro com parede z=6,7 (esfera 47)','estimada')
tel((L1W,L1S,TOPO_L1),(L1E,L1S,TOPO_L1),(PE+.2,PS-.6,BEIRAL),(PW-.2,PS-.6,BEIRAL),'tel_S');tel((L1E,VN,TOPO_L1),(L1E,L1S,TOPO_L1),(PE-.2,PS-.6,BEIRAL),(PE-.2,VN,BEIRAL),'tel_E');tel((L1W,L1S,TOPO_L1),(L1W,VN,TOPO_L1),(PW+.2,VN,BEIRAL),(PW+.2,PS-.6,BEIRAL),'tel_W')
for (a0,b0) in (((PE+.2,PS-.6),(PW-.2,PS-.6)),((PE-.2,VN),(PE-.2,PS-.6)),((PW+.2,VN),(PW+.2,PS-.6))):
    cil((a0[0],a0[1],BEIRAL),(b0[0],b0[1],BEIRAL),.1,COR['azul'],6)
# treliça espacial e cobertura principal (padrão inferido; o desenho exato das barras não foi levantado)
UA,UB=L1W,L1E;VA,VB2=VN,L1S;passo=1.7;nu=int((UB-UA)/passo);nv=int((VB2-VA)/passo);Zb=lambda u:TOPO_COL+2.1*(1-((u-(UA+UB)/2)/((UB-UA)/2))**2);ZT=lambda u:Zb(u)+1.0
for i in range(nu+1):
    u=UA+(UB-UA)*i/nu
    for j in range(nv+1):
        v=VA+(VB2-VA)*j/nv;Pb=(u,v,Zb(u))
        if i<nu:u2=UA+(UB-UA)*(i+1)/nu;cil(Pb,(u2,v,Zb(u2)),.035,COR['treli'],5)
        if j<nv:v2=VA+(VB2-VA)*(j+1)/nv;cil(Pb,(u,v2,Zb(u)),.035,COR['treli'],5)
        if i<nu and j<nv:
            um=UA+(UB-UA)*(i+.5)/nu;vm=VA+(VB2-VA)*(j+.5)/nv;Pt=(um,vm,ZT(um))
            for du,dv in((0,0),(1,0),(0,1),(1,1)):
                uu=UA+(UB-UA)*(i+du)/nu;vv=VA+(VB2-VA)*(j+dv)/nv;cil((uu,vv,Zb(uu)),Pt,.025,COR['treli'],5)
for i in range(nu*2):
    u0=UA+(UB-UA)*i/(nu*2);u1=UA+(UB-UA)*(i+1)/(nu*2);quad((u0,VA,ZT(u0)+.1),(u0,VB2,ZT(u0)+.1),(u1,VB2,ZT(u1)+.1),(u1,VA,ZT(u1)+.1),COR['cob'])
reg('trelica','treliça e cobertura',[[UA,VA],[UB,VB2]],'existência e cor pelas fotos; início em 8,9 m pelo topo das colunas; flecha de 2,1 m, passo de 1,7 m e desenho das barras são inferidos','inferida')
# bancos e vasos
BANC=[('S',1.0,4.0),('S',6.0,9.5),('S',-3.6,-.6),('E',-22.,-16.5),('E',-15.,-9.),('E',-7.5,-3.),('W',-22.,-16.),('W',-14.,-8.),('W',-7.,-3.)]
for lado,a0,a1 in BANC:
    if lado=='S':caixa(a0,a1,VS-.55,VS,0,.45,COR['ped'])
    elif lado=='E':caixa(UE-.55,UE,a0,a1,0,.45,COR['ped'])
    else:caixa(UW,UW+.55,a0,a1,0,.45,COR['ped'])
reg('bancos','bancos de pastilha',lado,'altura 0,45 e fundo 0,55 estimados; trechos aproximados pelas fotos 10, 12, 13','estimada')
VAS=[(13,-158.,-14.5),(13,-27.7,-12.),(13,34.,-9.7),(13,134.,-11.8)]
for i,(e,azm,el) in enumerate(VAS):
    su,sv,sh=A['esferas'][str(e)];D=H0/math.tan(math.radians(-el));th=math.radians(sh+azm-AX);u=su+D*math.cos(th)+.15*math.cos(th);v=sv+D*math.sin(th)+.15*math.sin(th)
    cil((u,v,0),(u,v,.55),.27,COR['vaso'],12)
    rng=np.random.default_rng(i)
    for k in range(26):
        t_=rng.uniform(0,2*np.pi);L_=rng.uniform(.55,1.05);h_=rng.uniform(1.0,1.75);w_=rng.uniform(.06,.11);bx=np.array([u,v,.55]);tp=bx+np.array([L_*math.cos(t_),L_*math.sin(t_),h_-.55]);md=bx*.45+tp*.55+np.array([0,0,.28]);lat_=np.array([-math.sin(t_),math.cos(t_),0])*w_;c_=tuple(np.array(COR['folha'])*rng.uniform(.8,1.3))
        tri([bx,md+lat_,md-lat_],c_);tri([md+lat_,tp,md-lat_],c_)
    reg(f'vaso{i+1}','vaso com planta',[round(u,2),round(v,2)],f'contato com o piso na esfera {e}, azimute {azm}°, elevação {el}°; a planta é simplificada','medida')
# lixeiras: contato com o piso nas fotos
for i,(e,azm,el,col) in enumerate(((13,-167.5,-16.5,(.05,.05,.06)),(13,-9.5,-13.5,(.05,.45,.3)))):
    su,sv,sh=A['esferas'][str(e)];D=H0/math.tan(math.radians(-el));th=math.radians(sh+azm-AX);u=su+D*math.cos(th);v=sv+D*math.sin(th);caixa(u-.25,u+.25,v-.25,v+.25,0,.8,col);ocl(u-.25,u+.25,v-.25,v+.25,0,.8);reg(f'lixeira{i+1}','lixeira',[round(u,2),round(v,2)],f'esfera {e}, azimute {azm}°, elevação {el}°','estimada')
# ---- atlas de fotos
SE={}
for e in N0+N1:
    k=B.o[e];su,sv,sh=A['esferas'][str(e)];im=cv2.imread(f'{B.R}/eqr/{k}.jpg').astype('f4');lum=im.mean(2);g=im[lum>np.percentile(lum,90)].mean(0);ga=1+.75*(g.mean()/g-1);SE[e]=dict(c=np.array([su,sv,B.zcam(k)]),h=sh,im=np.clip(im*ga,0,255).astype('u1'))
def amostra(s,P_):
    d=P_-s['c'];th=np.arctan2(d[...,1],d[...,0]);az=(np.degrees(th)+AX-s['h']+180)%360-180;la=np.arctan2(d[...,2],np.hypot(d[...,0],d[...,1]));H,W_=s['im'].shape[:2];u=np.clip(((np.radians(az)+np.pi)/(2*np.pi)*W_).astype(int),0,W_-1);v=np.clip(((np.pi/2-la)/np.pi*H).astype(int),0,H-1);return s['im'][v,u]
def visivel(s,P_):
    "P_ (n,3): raio da esfera até o ponto não cruza oclusores"
    o=s['c'];d=P_-o;ok=np.ones(len(P_),bool)
    for u0,u1,v0,v1,z0,z1 in OC:
        lo=(np.array([u0,v0,z0])-o);hi=(np.array([u1,v1,z1])-o)
        with np.errstate(divide='ignore',invalid='ignore'):
            t1=lo/d;t2=hi/d
        tmin=np.nanmax(np.minimum(t1,t2),axis=1);tmax=np.nanmin(np.maximum(t1,t2),axis=1);ok&=~((tmin<tmax)&(tmax>.002)&(tmin<.985))
    return ok
AW=8192;x0=y0=0;lin=0;LAY=[];
for f in SF:
    La=np.linalg.norm(f['ea']);Lb=np.linalg.norm(f['eb']);w=int(La*f['px']);h=int(Lb*f['px']);f['w']=w;f['h']=h
    if w>AW:
        f['px']=AW/La;w=int(La*f['px']);h=int(Lb*f['px']);f['w']=w;f['h']=h
    if x0+w>AW:x0=0;y0+=lin+2;lin=0
    f['ax']=x0;f['ay']=y0;x0+=w+2;lin=max(lin,h)
AH=y0+lin+2;print('atlas',AW,AH);atl=np.full((AH,AW,3),120,np.uint8);tot=sem=0
for f in SF:
    w,h=f['w'],f['h'];c=8;cw,ch=max(1,w//c),max(1,h//c);I,J=np.meshgrid((np.arange(cw)+.5)/cw,(np.arange(ch)+.5)/ch);Pc=f['p0']+I[...,None]*f['ea']+J[...,None]*f['eb'];Pp=Pc.reshape(-1,3);nr=np.cross(f['ea'],f['eb']);nr/=np.linalg.norm(nr);best=np.full(len(Pp),1e9);lab=np.full(len(Pp),-1)
    for e in f['esf']:
        s=SE[e];d=Pp-s['c'];di=np.linalg.norm(d,axis=1);co=np.abs((d*nr).sum(1))/di;ok=visivel(s,Pp+nr*0)&(di<26)&(co>.1);sc=di/np.maximum(co,.15);up=ok&(sc<best);best[up]=sc[up];lab[up]=e
    lb=lab.reshape(ch,cw);tot+=lb.size;sem+=int((lb<0).sum())
    II,JJ=np.meshgrid((np.arange(w)+.5)/w,(np.arange(h)+.5)/h);Pf=f['p0']+II[...,None]*f['ea']+JJ[...,None]*f['eb'];lf=cv2.resize(lb.astype('f4'),(w,h),interpolation=cv2.INTER_NEAREST).astype(int)
    for e in np.unique(lf[lf>=0]):
        m=lf==e;atl[f['ay']:f['ay']+h,f['ax']:f['ax']+w][m]=amostra(SE[e],Pf[m])[:,::-1]
print('células de superfície sem foto:',round(100*sem/tot,1),'%');bu=io.BytesIO();Image.fromarray(atl).save(bu,'JPEG',quality=84)
Pq=[];Tq=[];Iq=[]
for f in SF:
    k=len(Pq);p=f['p0'];ax,ay,w,h=f['ax'],f['ay'],f['w'],f['h'];Pq+=W3(np.array([p,p+f['ea'],p+f['ea']+f['eb'],p+f['eb']])).tolist();Tq+=[[ax/AW,ay/AH],[(ax+w)/AW,ay/AH],[(ax+w)/AW,(ay+h)/AH],[ax/AW,(ay+h)/AH]];Iq+=[k,k+1,k+2,k,k+2,k+3]
# ---- GLB
blob=bytearray();views=[];acc=[]
def bv(b,t=None):
    while len(blob)%4:blob.append(0)
    o_=len(blob);blob.extend(b);d=dict(buffer=0,byteOffset=o_,byteLength=len(b))
    if t:d['target']=t
    views.append(d);return len(views)-1
def ac(arr,ct,tp,t=None,mm=False):
    d=dict(bufferView=bv(arr.tobytes(),t),componentType=ct,count=len(arr),type=tp)
    if mm:d.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
    acc.append(d);return len(acc)-1
Vt=np.array(TV,'f4');Ct=np.clip(np.array(TC,'f4'),0,1)**2.2;It=np.array(TI,'u4');Pq=np.array(Pq,'f4');Tq=np.array(Tq,'f4');Iq=np.array(Iq,'u4')
m=[dict(primitives=[dict(attributes=dict(POSITION=ac(Pq,5126,'VEC3',34962,True),TEXCOORD_0=ac(Tq,5126,'VEC2',34962)),indices=ac(Iq,5125,'SCALAR',34963),material=0)],name='fotos'),dict(primitives=[dict(attributes=dict(POSITION=ac(Vt,5126,'VEC3',34962,True),COLOR_0=ac(Ct,5126,'VEC3',34962)),indices=ac(It,5125,'SCALAR',34963),material=1)],name='pecas')]
img=bv(bu.getvalue());
while len(blob)%4:blob.append(0)
j=dict(asset=dict(version='2.0',generator='modelo Rogacionista'),extensionsUsed=['KHR_materials_unlit'],scene=0,scenes=[dict(nodes=[0,1])],nodes=[dict(mesh=0),dict(mesh=1)],meshes=m,accessors=acc,bufferViews=views,buffers=[dict(byteLength=len(blob))],images=[dict(bufferView=img,mimeType='image/jpeg')],textures=[dict(source=0,sampler=0)],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],materials=[dict(pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1),doubleSided=True,extensions=dict(KHR_materials_unlit={})),dict(pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=1),doubleSided=True,extensions=dict(KHR_materials_unlit={}))])
jb=json.dumps(j,separators=(',',':')).encode();jb+=b' '*(-len(jb)%4)
with open(f'{WEB}/modelo_patio.glb','wb') as fo:
    fo.write(struct.pack('<III',0x46546C67,2,12+8+len(jb)+8+len(blob)));fo.write(struct.pack('<I',len(jb))+b'JSON'+jb);fo.write(struct.pack('<I',len(blob))+b'BIN\0'+bytes(blob))
print('GLB MB',round((28+len(jb)+len(blob))/1e6,1),'triângulos peças',len(It)//3,'quads foto',len(SF),'peças',len(PECAS))
with open(DOC,'w',newline='') as f:
    c=csv.writer(f);c.writerow(['id','tipo','posicao_u_v_ou_extensao','evidencia','status']);[c.writerow([x['id'],x['tipo'],x['pos'],x['evidencia'],x['status']]) for x in PECAS]
import collections;print(collections.Counter(x['status'] for x in PECAS))

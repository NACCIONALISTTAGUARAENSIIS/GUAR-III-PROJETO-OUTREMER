# Modelo do pátio e do mezanino, peça por peça, com evidência. Coordenadas (u,v,z) em metros: u = leste (rumo 83,1°), v = sul, z = piso do térreo.
import csv,json,math,struct,sys,io,numpy as np,cv2
from PIL import Image
sys.path.insert(0,sys.argv[1]+'/an');from comum import *
O,WEB,DOC=sys.argv[1:4];B=Base(O);A=json.load(open('data/rogacionista/ajuste_patio.json'))
a=math.radians(AX);ux,uy=math.sin(a),math.cos(a);vx,vy=math.cos(a),-math.sin(a)
def W3(p):  # (u,v,z) -> three.js (leste, cima, -norte)
    p=np.asarray(p,float);E=p[...,0]*ux+p[...,1]*vx;N=p[...,0]*uy+p[...,1]*vy;return np.stack([E,p[...,2],-N],-1)
FF=B.M['piso_a_piso'];H0=B.M['h_camera'];FOR=3.0;GUARDA=1.42;PARAP=.72;TOPO_L1=7.;BEIRAL=6.15;TOPO_COL=8.9;COR=dict(colunaR=(.72,.09,.07),ped=(.72,.72,.74),esc=(.25,.21,.11),branco=(.9,.9,.88),azul=(.04,.22,.58),azulm=(.03,.41,.72),tubo=(.92,.91,.86),treli=(.7,.2,.14),web=(.56,.2,.16),cob=(.9,.85,.84),vaso=(.5,.47,.4),folha=(.2,.4,.15),telha=(.42,.44,.46),capa=(.72,.66,.5))
PECAS=[];TV=[];TI=[];TC=[]
def reg(id_,tipo,pos,ev,st):PECAS.append(dict(id=id_,tipo=tipo,pos=pos,evidencia=ev,status=st))
def luz(n):
    n=n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-9);return .9*n[...,0]**2+.97*n[...,1]**2+n[...,2]**2
def tri(p,c):
    k=len(TV);p=np.asarray(p,float);n=np.cross(p[1]-p[0],p[2]-p[0]);TV.extend(W3(p).tolist());l=float(luz(n));TC.extend([[c[0]*l,c[1]*l,c[2]*l]]*3);TI.extend([k,k+1,k+2])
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
import random
# ===== cotas medidas: planos pelo contorno do piso (só ângulo e altura da câmera) =====
UW,UE,VS=-4.95,14.25,-.45;VN=-30.;BU0,BU1,VB=-.7,8.2,-24.9;L1W,L1E,L1S=-7.15,15.55,-.25;PW,PE,PS=-4.35,12.75,-3.85;EV=P['EB'][1];EU0=P['EB'][0];RUN=4.89;EW=1.21;FZ=FOR
N0=[10,12,13,14,15,16];N1=[43,44,45,46,47,48];SF=[]
def cor_foto(e,azm,el):
    s=FOTOS[e];H,W_=s['im'].shape[:2];x=int((azm+180)/360*W_);y=int((90-el)/180*H);q=s['im'][y-12:y+12,x-12:x+12][...,::-1].reshape(-1,3);return tuple((np.median(q,0)/255).tolist())
FOTOS={}
for e in N0+N1:
    k=B.o[e];su,sv,sh=A['esferas'][str(e)];im=cv2.imread(f'{B.R}/eqr/{k}.jpg');FOTOS[e]=dict(c=np.array([su,sv,B.zcam(k)]),h=sh,im=im)
SE=FOTOS
PAR_B=(.86,.85,.84);PAR_D=(.62,.59,.55);PAR_A=(.66,.64,.58);TET=(.62,.6,.54);COR.update(par=PAR_B,dado=PAR_D,alta=PAR_A,teto=TET,fech=(.76,.62,.47))
reg('cores','cores medidas',['fotos'],'medianas na foto crua: parede 0,78-0,82 (esferas 47 e 13), dado 0,53-0,66, faixa alta 0,53-0,66 (esfera 10), fechamento (0,75-0,83; 0,54-0,66; 0,40-0,45); a correção de branco foi retirada porque deixava a parede lilás','medida')
def sup(nome,p0,ea,eb,pxm,esf,ev,st='medida',rg=True):
    p0=np.array(p0,float);ea=np.array(ea,float);eb=np.array(eb,float);SF.append(dict(nome=nome,p0=p0,ea=ea,eb=eb,px=pxm,esf=esf))
    if rg:reg(nome,'imagem real recuada',[list(np.round(p0,2)),list(np.round(p0+ea+eb,2))],ev,st)
# ===== paredes sólidas com vãos =====
def plano(par,nv):
    z0=0 if nv==0 else FF
    if nv==0:return {'E':('u',UE,VN,-3.6,+1),'W':('u',UW,VN,-4.5,-1),'S':('v',VS,-14.1,15.7,+1)}[par]+(z0,)
    return {'E':('u',L1E,VN,L1S,+1),'W':('u',L1W,VN,L1S,-1),'S':('v',L1S,L1W,L1E,+1)}[par]+(z0,)
VAOS=list(csv.DictReader(open('data/rogacionista/vaos.csv')));PLAC=list(csv.DictReader(open('data/rogacionista/placas.csv')))
ESP=.18
def pano(eixo,c,sg,a0,a1,z0,z1,cor):
    if a1-a0<.01 or z1-z0<.01:return
    if eixo=='u':caixa(c,c+sg*ESP,a0,a1,z0,z1,cor)
    else:caixa(a0,a1,c,c+sg*ESP,z0,z1,cor)
DADO=dict(par=1.05)
for nv,topo,ltp in ((0,FOR,'térreo'),(1,TOPO_L1-FF,'mezanino')):
    for par in 'EWS':
        eixo,c,a0,a1,sg,z0=plano(par,nv);vs=sorted([x for x in VAOS if int(x['nivel'])==nv and x['parede']==par],key=lambda x:float(x['a0']));pos=a0
        def trecho(i0,i1):
            pano(eixo,c,sg,i0,i1,z0,z0+DADO['par'],COR['dado'])
            if nv==0:pano(eixo,c,sg,i0,i1,z0+DADO['par'],z0+2.38,COR['par']);pano(eixo,c,sg,i0,i1,z0+2.38,z0+topo,COR['alta'])
            else:pano(eixo,c,sg,i0,i1,z0+DADO['par'],z0+topo,COR['par'])
        for x in vs:
            b0,b1=float(x['a0']),float(x['a1']);zb0,zb1=float(x['z0']),float(x['z1'])
            if b0>pos:trecho(pos,b0)
            if zb0>0:pano(eixo,c,sg,b0,b1,z0,z0+min(zb0,DADO['par']),COR['dado']);pano(eixo,c,sg,b0,b1,z0+min(zb0,DADO['par']),z0+zb0,COR['par'])
            pano(eixo,c,sg,b0,b1,z0+zb1,z0+topo,COR['alta'] if nv==0 else COR['par'])
            # batente em relevo
            fr=.07;pr=.05;cf=c-sg*pr
            for (p,q,r,s_) in ((b0,b0+fr,zb0,zb1),(b1-fr,b1,zb0,zb1),(b0,b1,zb1-fr,zb1)):
                if eixo=='u':caixa(cf,c+sg*ESP,p,q,z0+r,z0+s_,COR['azul'])
                else:caixa(p,q,cf,c+sg*ESP,z0+r,z0+s_,COR['azul'])
            if x['tipo']=='porta':
                if eixo=='u':caixa(cf,c+sg*ESP,b0,b1,z0+2.1-.03,z0+2.1+.03,COR['azul'])
                else:caixa(b0,b1,cf,c+sg*ESP,z0+2.1-.03,z0+2.1+.03,COR['azul'])
            # imagem real no fundo do vão
            fund=c+sg*.1;esf=N1 if nv else N0
            if eixo=='u':sup(x['id'],(fund,b0,z0+zb0),(0,b1-b0,0),(0,0,zb1-zb0),130,esf,x['fonte'])
            else:sup(x['id'],(b0,fund,z0+zb0),(b1-b0,0,0),(0,0,zb1-zb0),130,esf,x['fonte'])
            ocl(*((c-.02,c+sg*.02,b0,b1,z0,z0+.001) if eixo=='u' else (b0,b1,c-.02,c+sg*.02,z0,z0+.001)))
            pos=b1
        if pos<a1:trecho(pos,a1)
        reg(f'parede_{par}_{ltp}','parede sólida',[eixo,round(c,2),a0,a1],'plano pelo contorno do piso: só ângulo e altura da câmera; cores medidas; espessura de 18 cm é estimativa','medida')
        if eixo=='u':ocl(c,c+sg*ESP,a0,a1,z0,z0+topo)
        else:ocl(a0,a1,c,c+sg*ESP,z0,z0+topo)
for x in PLAC:
    nv=int(x['nivel']);eixo,c,_,_,sg,z0=plano(x['parede'],nv);a0,a1=float(x['a0']),float(x['a1']);z_0,z_1=float(x['z0']),float(x['z1']);d=c-sg*.03
    if eixo=='u':caixa(d,c,a0-.03,a1+.03,z_0-.03,z_1+.03,(.08,.08,.1));sup(x['id'],(d-sg*.002,a0,z_0),(0,a1-a0,0),(0,0,z_1-z_0),130,N0,x['fonte'])
    else:caixa(a0-.03,a1+.03,d,c,z_0-.03,z_1+.03,(.08,.08,.1));sup(x['id'],(a0,d-sg*.002,z_0),(a1-a0,0,0),(0,0,z_1-z_0),130,N0,x['fonte'])
# ===== pisos: amostras reais repetidas, juntas e faixa tátil =====
def amostra_piso(e,uc,vc,z,tam=1.2,px=320,alvo=None,ctr=1.):
    s=FOTOS[e];I_,J_=np.meshgrid(uc-tam/2+(np.arange(px)+.5)/px*tam,vc-tam/2+(np.arange(px)+.5)/px*tam);d0=I_-s['c'][0];d1=J_-s['c'][1];az=(np.degrees(np.arctan2(d1,d0))+AX-s['h']+180)%360-180;la=np.arctan2(z-s['c'][2],np.hypot(d0,d1));H_,W_=s['im'].shape[:2];x=((np.radians(az)+np.pi)/(2*np.pi)*W_).astype(int)%W_;y=np.clip(((np.pi/2-la)/np.pi*H_).astype(int),0,H_-1);q=s['im'][y,x][...,::-1].astype('f4')
    bl=cv2.GaussianBlur(q,(0,0),px/5);m_=np.array(alvo)*255 if alvo else np.median(q.reshape(-1,3),0);q=np.clip((1+(q/np.maximum(bl,1)-1)*ctr)*m_,0,255).astype('u1');bu_=io.BytesIO();Image.fromarray(q).save(bu_,'JPEG',quality=88);return bu_.getvalue()
def recorte_tex(e,az0,az1,el0,el1):
    s=FOTOS[e];H_,W_=s['im'].shape[:2];q=s['im'][int((90-el1)/180*H_):int((90-el0)/180*H_),int((az0+180)/360*W_):int((az1+180)/360*W_)][...,::-1];bu_=io.BytesIO();Image.fromarray(q).save(bu_,'JPEG',quality=88);return bu_.getvalue()
PTAM={'bege':2.4,'granilite':1.2,'ceramica':1.2,'mez':1.2,'pastilha':1.1}
PISOS={'bege':amostra_piso(13,1.6,-11.6,0.,tam=2.4,px=640,alvo=(.71,.63,.51),ctr=.7),'granilite':amostra_piso(16,6.4,-2.6,0.),'ceramica':amostra_piso(10,10.0,-25.6,0.),'mez':amostra_piso(47,5.2,-3.3,FF,alvo=(.62,.5,.33),ctr=.8),'pastilha':recorte_tex(10,-100,-85,-24,-19)}
GP=collections_dd=dict(bege=[],granilite=[],ceramica=[],mez=[],pastilha=[])
GB=[]
def caixa_tex(u0,u1,v0,v1,z0,z1):
    GB.append((u0,u1,v0,v1,z0,z1))
def pisoq(tipo,u0,u1,v0,v1,z):
    GP[tipo].append((u0,u1,v0,v1,z))
pisoq('bege',UW,PE,-24.9,-4.6,0.);pisoq('granilite',UW,UE,-4.6,VS+.4,0.);pisoq('granilite',PE,UE,-24.9,-4.6,0.);pisoq('ceramica',5.62,UE,VN,-24.9,0.);pisoq('granilite',UW,BU0,VN,-24.9,0.);pisoq('granilite',-7.,UW,-4.6,VS+.4,0.);pisoq('granilite',UE,15.3,-4.6,-3.6,0.)
pisoq('mez',L1W,PW,VN,L1S,FF);pisoq('mez',PE,L1E,VN,L1S,FF);pisoq('mez',PW,PE,PS,L1S,FF);pisoq('mez',PW,EU0-RUN,VB,EV+EW/2+.15,FF)
reg('pisos','pisos',['bege','granilite','cerâmica','mezanino'],'amostras retificadas das próprias fotos, repetidas; regiões lidas no mapa do chão','medida')
for u_ in np.arange(math.ceil(UW),PE):quad((u_-.006,-24.9,.004),(u_+.006,-24.9,.004),(u_+.006,-4.6,.004),(u_-.006,-4.6,.004),(.5,.43,.33))
for v_ in np.arange(math.ceil(-24.9),-4.6):quad((UW,v_-.006,.004),(PE,v_-.006,.004),(PE,v_+.006,.004),(UW,v_+.006,.004),(.5,.43,.33))
reg('juntas','juntas do piso central',['1 m'],'espaçamento de cerca de 1 m lido no mapa do chão','estimada')
TAT=(.04,.2,.62)
for (u0,u1,v0,v1) in ((7.47,7.73,-27.3,-1.35),(-2.7,15.2,-1.48,-1.22),(6.,7.47,-23.0,-22.76)):caixa(u0,u1,v0,v1,0,.012,TAT)
for (uc,vc,s_) in ((-2.35,-1.35,.65),(.95,-1.35,.65),(7.6,-1.35,.65),(10.45,-1.35,.9),(7.6,-22.88,.5),(6.,-22.88,.6)):caixa(uc-s_/2,uc+s_/2,vc-s_/2,vc+s_/2,0,.014,TAT)
reg('faixa_tatil','faixa tátil',[7.6,-1.35],'linhas e placas de alerta lidas no mapa do chão; largura 26 cm','medida')
# ===== colunas, pedestais, pilares =====
for c in ('C1','C2','C3','C4','C5','C6'):
    u,v,_=P[c];cil((u,v,0),(u,v,TOPO_COL),.35,COR['colunaR'],20);caixa_tex(u-.75,u+.75,v-.75,v+.75,0,.5);ocl(u-.3,u+.3,v-.3,v+.3,0,TOPO_COL);ocl(u-.75,u+.75,v-.75,v+.75,0,.5)
    reg(c,'coluna',[round(u,2),round(v,2)],'interseção de azimutes lidos em 12 fotos, erro mediano 0,1°; diâmetro 0,70 m; topo 8,9 m','medida');reg('ped_'+c,'pedestal',[round(u,2),round(v,2)],'largura 1,5 m e altura 0,5 m pela esfera 12','estimada')
for k in('P1','P2','P3'):
    u,v,_=P[k];caixa(u-.22,u+.22,v-.22,v+.22,0,FOR,COR['par']);caixa(u-.22,u+.22,v-.22,v+.22,0,.25,COR['dado']);ocl(u-.22,u+.22,v-.22,v+.22,0,FOR);reg(k,'pilar',[round(u,2),round(v,2)],'contato com o piso nas esferas 12 e 13; espaçamento 4,92 e 4,99 m','medida')
def prisma(pol,o,e1,e2,e3,tt,col):
    "extruda o polígono (a,b) no plano e1,e2, com espessura tt ao longo de e3"
    o,e1,e2,e3=[np.array(x,float) for x in (o,e1,e2,e3)];Pp=[o+a_*e1+b_*e2 for a_,b_ in pol];m_=np.mean(Pp,0)
    for sg_ in (-1,1):
        d_=e3*tt/2*sg_
        for i_ in range(len(Pp)):tri([m_+d_,Pp[i_]+d_,Pp[(i_+1)%len(Pp)]+d_],col)
    for i_ in range(len(Pp)):
        a_,b_=Pp[i_],Pp[(i_+1)%len(Pp)];quad(a_-e3*tt/2,b_-e3*tt/2,b_+e3*tt/2,a_+e3*tt/2,col)
ALETA=[(-.07,0),(.07,0),(.14,-.08),(.17,-.3),(.16,-.6),(.12,-1.),(.1,-1.05),(.09,-.98),(-.09,-.98),(-.1,-.75),(-.15,-.3),(-.14,-.08)]  # perfil lido nas esferas 10 e 43; o lado positivo aponta para o pátio
# ===== laje, parapeito e guarda-corpo =====
for u0,u1,v0,v1 in ((L1W,PW,VN,L1S),(PE,L1E,VN,L1S),(PW,PE,PS,L1S)):
    caixa(u0,u1,v0,v1,FOR,FF-.002,COR['teto']);ocl(u0,u1,v0,v1,FOR,FF)
reg('laje','laje do mezanino',[FOR,FF],'forro 3,03 m (esfera 13); piso superior 3,20 m (escada, esfera 10)','medida')
for nm,p0,ea in (('S',(PW,PS),(PE-PW,0)),('W',(PW,VB),(0,PS-VB)),('E',(PE,VN),(0,PS-VN))):
    L=math.hypot(*ea);d_=np.array(ea)/L;nr=np.array([d_[1],-d_[0]]);e_=.09
    if abs(ea[0])>0:caixa(p0[0],p0[0]+ea[0],p0[1]-e_,p0[1]+e_,FOR-.0,FF+PARAP,COR['par']);caixa(p0[0],p0[0]+ea[0],p0[1]-e_-.04,p0[1]+e_+.04,FF+PARAP,FF+PARAP+.03,COR['capa'])
    else:caixa(p0[0]-e_,p0[0]+e_,p0[1],p0[1]+ea[1],FOR,FF+PARAP,COR['par']);caixa(p0[0]-e_-.04,p0[0]+e_+.04,p0[1],p0[1]+ea[1],FF+PARAP,FF+PARAP+.03,COR['capa'])
    for z_ in (1.25,1.43):cil((p0[0],p0[1],FF+z_),(p0[0]+ea[0],p0[1]+ea[1],FF+z_),.04,COR['tubo'],8)
    n=int(L/1.5)
    for i in range(n+1):
        q=np.array(p0)+d_*i*L/max(n,1);pat=(0,-1) if nm=='S' else ((1,0) if nm=='W' else (-1,0));prisma(ALETA,(q[0],q[1],FF+1.7),(pat[0],pat[1],0),(0,0,1),(d_[0],d_[1],0),.06,COR['azulm'])
    reg('parapeito_'+nm,'parapeito e guarda-corpo',[list(np.round(p0,2)),[round(p0[0]+ea[0],2),round(p0[1]+ea[1],2)]],'plano pelo contorno do piso; parapeito 0,72 m e guarda-corpo 1,42 m lidos na esfera 13; corrimãos a 1,25 e 1,43 m e aletas a cada 1,5 m, de 3,85 a 4,90 m de altura, lidos nas esferas 10 e 43','medida')
# ===== escada principal com a sustentação das fotos =====
n=18;rs=FF/n;tr=RUN/n
for i in range(n):
    u1=EU0-i*tr;u0=u1-tr;caixa(u0,u1,EV-EW/2,EV+EW/2,max(0,(i+1)*rs-.3),(i+1)*rs,COR['esc']);caixa(u1-.03,u1,EV-EW/2,EV+EW/2,(i+1)*rs-.02,(i+1)*rs+.004,(.45,.38,.28))
ub=EU0-RUN;ZS=2.45;SUB=lambda u:ZS*(EU0-u)/(EU0-1.0)  # intradorso: do pé (u=5,7) até a viga (u=1,0, z=2,45)
for vv0,vv1 in ((EV-EW/2-.17,EV-EW/2),(EV+EW/2,EV+EW/2+.17)):
    # banda inclinada lateral: do intradorso até 0,95 m acima dos degraus
    for f,g_ in ((vv0,vv1),):
        A_,B_,C_,D_=(EU0,0),(1.0,SUB(1.0)),(ub,FF+.95),(EU0,.95)
        for vv in (vv0,vv1):
            quad((A_[0],vv,A_[1]),(B_[0],vv,B_[1]),(B_[0],vv,FF*(EU0-1.0)/RUN+.95),(D_[0],vv,D_[1]),COR['par']);quad((B_[0],vv,B_[1]),(ub,vv,SUB(1.0)),(ub,vv,FF+.95),(B_[0],vv,FF*(EU0-1.0)/RUN+.95),COR['par'])
        quad((EU0,vv0,.95),(ub,vv0,FF+.95),(ub,vv1,FF+.95),(EU0,vv1,.95),COR['capa']);quad((EU0,vv0,0),(EU0,vv0,.95),(EU0,vv1,.95),(EU0,vv1,0),COR['par'])
    vm=(vv0+vv1)/2
    for z_ in (1.0,1.2):cil((EU0,vm,z_),(ub,vm,FF+z_),.03,COR['tubo'],7)
    fora=-1 if vm<EV else 1;dentro=vm-fora*(.085+.05)
    for t_ in np.linspace(.02,1,5):
        q=EU0+(ub-EU0)*t_;z_=t_*FF;prisma(ALETA,(q,vm,z_+1.62),(0,fora,0),(0,0,1),(1,0,0),.06,COR['azulm'])
    cil((EU0+.22,vm,.74),(EU0+.22,dentro,.74),.03,COR['azulm'],7);cil((EU0+.22,dentro,.74),(EU0,dentro,.8),.03,COR['azulm'],7);cil((EU0,dentro,.8),(ub,dentro,FF+.8),.03,COR['azulm'],7)
# intradorso entre as bandas
quad((EU0,EV-EW/2,0),(1.0,EV-EW/2,ZS),(1.0,EV+EW/2,ZS),(EU0,EV+EW/2,0),COR['teto'])
for i_ in range(6):
    a_=1.+(EU0-1.)*i_/6;b_=1.+(EU0-1.)*(i_+1)/6;ocl(a_,b_,EV-EW/2-.17,EV+EW/2+.17,SUB(b_),FF*(EU0-a_)/RUN+.95)
reg('escada','escada principal',[[round(EU0,2),round(EV,2)],[round(ub,2),round(EV,2)]],f'pé pelo contato com o piso em 3 fotos; largura 1,21 m e lance 4,89 m pela razão de larguras na esfera 10; {n} degraus de {rs*100:.1f} cm são cálculo pela altura; banda lateral lida nas esferas 13 e 12; corrimão azul interno e aletas pela esfera 10 de frente','medida')
PIL=[(-.15,-21.5,.46,'esfera 13: az -120,1/-117,7, el -11,4'),(.92,-21.5,.5,'esfera 13: az -113,6/-110,9, el -11,9'),(0.,-22.6,.4,'esfera 13: az -117/-113,7, el -10,2'),(.96,-22.6,.4,'esfera 13: az -110,9/-108,8, el -10,6'),(3.1,-21.75,.3,'pilar intermediário: esfera 13, az -97,5/-96, el -12,3')]
for i,(u,v,l,ev) in enumerate(PIL):
    zt=ZS if u<1.5 else SUB(u);caixa(u-l/2,u+l/2,v-l/2,v+l/2,0,zt,COR['par']);ocl(u-l/2,u+l/2,v-l/2,v+l/2,0,zt);reg(f'pilar_esc{i+1}','pilar de sustentação da escada',[u,v],ev,'medida')
caixa(-.7,1.15,-22.85,-21.25,ZS,FF,COR['par']);ocl(-.7,1.15,-22.85,-21.25,ZS,FF);caixa(PW,ub,VB,EV+EW/2+.17,FOR,FF-.002,COR['teto']);reg('viga_patamar','viga e patamar',[-.7,1.15],'viga a 2,45 m pela linha superior do portal na esfera 13 (+4,7°)','medida')
# parapeito sobre o patamar, do lado do pátio
caixa(PW,ub,EV+EW/2,EV+EW/2+.17,FF,FF+PARAP,COR['par']);cil((PW,EV+EW/2+.085,FF+GUARDA),(ub,EV+EW/2+.085,FF+GUARDA),.035,COR['tubo'],7);cil((PW,EV+EW/2+.085,FF+GUARDA-.3),(ub,EV+EW/2+.085,FF+GUARDA-.3),.035,COR['tubo'],7)
# ===== bloco norte: parede com portal, passagem, faixa azul e pano de vidro =====
BU1=8.5;VG=-29.6;TB=5.85;PU0,PU1,PZ=6.34,8.2,2.68  # portal: esfera 10, az 119 e 153; lintel +14,2 a 3,7 m (2,68 m); esfera 13, az -79 e -69,8
caixa(BU0,PU0,VB-.2,VB,0,1.05,COR['dado']);caixa(BU0,PU0,VB-.2,VB,1.05,TB,COR['par']);caixa(PU0,BU1,VB-.2,VB,PZ,TB,COR['par'])
caixa(PU1,BU1,VB-.2,VB,0,PZ,COR['par']);caixa(BU1-.3,BU1,VG,VB,0,1.05,COR['par']);caixa(BU1-.3,BU1,VG,VB,1.05,TB,COR['par']);caixa(BU0-.2,BU0,VG,VB,0,TB,COR['par']);caixa(BU0,BU1,VG,VB,TB,TB+.05,COR['teto'])
ocl(BU0,PU0,VB-.2,VB,0,TB);ocl(PU0,BU1,VB-.2,VB,PZ,TB);ocl(PU1,BU1,VB-.2,VB,0,PZ);ocl(BU1-.3,BU1,VG,VB-.2,0,TB);ocl(BU0-.2,BU0,VG,VB,0,TB)
reg('bloco_norte','bloco norte',[[BU0,VB],[BU1,VB]],'extremos pelos azimutes -114,7° e -70° na esfera 13; topo da parede a 5,85 m (el 20°)','medida')
reg('portal_N','portal do bloco norte',[PU0,PU1,PZ],'esfera 10: jambas em az 119 e 153, lintel a 14,2° em 3,7 m; esfera 13: az -79 e -69,8','medida')
# passagem atrás do portal: parede oeste com quadro e janela, lida pelo contato com o piso
VP=-28.1;UP=5.62
caixa(UP-.18,UP,VP,VB-.2,0,PZ+.3,COR['par']);ocl(UP-.18,UP,VP,VB-.2,0,.001);caixa(UP,BU1-.3,VP,VB-.2,2.9,2.95,COR['teto'])
sup('passagem_O',(UP+.005,VB-.2,0),(0,VP-VB+.2,0),(0,0,2.9),110,[10],'contato com o piso na esfera 10: az 125, el -19,5 e az 140, el -15; imagem real')
sup('passagem_fundo',(UP,VP,0),(BU1-.3-UP,0,0),(0,0,2.9),110,[10],'foto de fundo: continuação da passagem não modelada; esfera 10, az 165 a 170','estimada')
# faixa azul ondulada que coroa o bloco
FU0,FU1,FV,FZ0,FZ1=-1.5,9.1,-24.4,5.8,7.1;nf=int((FU1-FU0)/.25)
for i in range(nf):
    a_=FU0+(FU1-FU0)*i/nf;b_=FU0+(FU1-FU0)*(i+1)/nf;c_=(.02,.42,.7) if i%2 else (.02,.36,.62);quad((a_,FV,FZ0),(b_,FV,FZ0),(b_,FV,FZ1),(a_,FV,FZ1),c_)
caixa(FU0,FU1,VB,FV,FZ0-.04,FZ0,(.3,.32,.34));caixa(FU0,FU0+.04,VB-.2,FV,FZ0,FZ1,(.02,.36,.62));caixa(FU1-.04,FU1,VB-.2,FV,FZ0,FZ1,(.02,.36,.62));caixa(FU0,FU1,VB-.2,FV,FZ1,FZ1+.03,(.02,.36,.62));ocl(FU0,FU1,FV-.02,FV,FZ0,FZ1)
reg('faixa_azul','faixa azul ondulada',[FU0,FU1,FZ0,FZ1],'esfera 13: az -118,3 a -65,6; el 20,7 a 26,5 no centro; recuo de 50 cm estimado','medida')
# pano de vidro ao norte, viga e fundo da entrada
ZV0,ZV1=3.5,8.1
for u0_,u1_,nm,es in ((BU1,L1E,'vidro_N_leste',[10,13,12]),(L1W,BU0,'vidro_N_oeste',[13,10])):
    sup(nm,(u0_,VG,ZV0),(u1_-u0_,0,0),(0,0,ZV1-ZV0),70,es,'esfera 10: base el 17°, montantes a cada 0,8 m de altura e 1,2 m de largura; esfera 13: az -70 a -64,6, el 5 a 19; imagem real','medida' if u0_>0 else 'estimada')
    caixa(u0_,u1_,VG,VG+.25,3.,ZV0,(.76,.68,.62))
reg('viga_N','viga sob o vidro',[3.,ZV0],'esfera 10: el 11° a 17°; 6,5 m de distância','medida')
sup('fundo_entrada',(BU1,VG+.01,0),(UE-BU1,0,0),(0,0,3.),110,[10,13],'foto de fundo: hall de entrada com catracas a cerca de 18 m da esfera 10; não modelado','estimada')
th=lambda azm:math.radians(FOTOS[13]['h']+azm-AX)
def u_em(azm):
    s=FOTOS[13];return float(s['c'][0]+(VB-s['c'][1])/math.tan(th(azm)))
JAN=[('jan_N1',u_em(-104.7),u_em(-90.8),4.14,5.32,'esfera 13: az -104,7/-90,8, el 12,5/18,3'),('jan_N2',u_em(-85.9),u_em(-72.6),4.14,5.32,'esfera 13: az -85,9/-72,6'),('jan_N0',.95,4.14,1.05,2.2,'esfera 13: az -106,3 (borda oeste); esfera 10: az 103,3/107,7 (borda leste); z pelas duas'),('jan_N00',4.45,6.05,1.05,2.2,'esfera 10: az 109,3/118, el -8/7; esfera 13: az -89,7/-83,9')]
for nm,a0,a1,z0,z1,ev in JAN:
    sup(nm,(a0,VB+.012,z0),(a1-a0,0,0),(0,0,z1-z0),130,[13,10,43,12,16,15],ev)
    for (p,q,r,s_) in ((a0-.05,a0,z0-.05,z1+.05),(a1,a1+.05,z0-.05,z1+.05),(a0,a1,z0-.05,z0),(a0,a1,z1,z1+.05)):caixa(p,q,VB,VB+.05,r,s_,COR['azul'])
# ===== segunda escada: vão a leste, junto à parede sul =====
E2U,E2V0,E2V1,E2T,E2F=15.75,-1.87,-.45,.225,18.6;E2H=.178;UV=15.7  # esfera 14: pé em el -32°, N em az 0,1, S em az 34; degrau superior no horizonte, az 18
for i in range(10):
    caixa(E2U+i*E2T,E2U+(i+1)*E2T,E2V0,E2V1,0,(i+1)*E2H,COR['esc']);caixa(E2U+i*E2T,E2U+i*E2T+.03,E2V0,E2V1,(i+1)*E2H-.02,(i+1)*E2H+.004,(.42,.37,.25))
caixa(E2U+10*E2T,E2F,E2V0,E2V1,0,10*E2H,COR['esc'])
caixa(UV,E2F,E2V0-.18,E2V0,0,3.,COR['par']);caixa(UV,E2F,E2V1,E2V1+.18,0,4.4,COR['par']);caixa(E2F,E2F+.18,E2V0,E2V1,0,1.78+.72,COR['par']);caixa(UV,E2U+.1,E2V0,E2V1,3.,4.4,COR['par']);caixa(E2U,E2F,E2V0-.18,E2V1+.18,4.4,4.45,COR['teto'])
ocl(UV,E2F,E2V0-.18,E2V0,0,3.);ocl(UV,E2F,E2V1,E2V1+.18,0,4.4);ocl(UV,E2U+.1,E2V0,E2V1,3.,4.4)
for v_,sinal in ((E2V0+.05,-1),(E2V1-.05,1)):
    cil((E2U-.1,v_,.8),(E2U+10*E2T,v_,.8+10*E2H),.03,COR['azulm'],7);cil((E2U+10*E2T,v_,.8+10*E2H),(E2F,v_,.8+10*E2H),.03,COR['azulm'],7)
cil((E2U-.1,E2V0+.05,.8),(E2U-.1,E2V0-.2,.72),.03,COR['azulm'],7)
sup('vidro_E2',(E2F+.01,E2V0,1.78+.72),(0,E2V1-E2V0,0),(0,0,4.24-2.5),130,[14],'esfera 14: az 0 a 12, el 9 a 25; imagem real')
reg('escada_2','segunda escada, 1º lance',[[E2U,E2V0],[E2F,E2V1]],'esfera 14: pé a 2,8 m (el -32°), lados em az 0,1 e 34, 10 degraus contados, topo no horizonte; piso do degrau de 22,5 cm é conta aproximada; 2º lance não modelado','medida')
# vestíbulo da escada: parede leste recuada para 15,7 m, com veneziana
caixa(UV,UV+.18,-3.6,E2V0-.18,0,3.,COR['par']);caixa(UE,UV+.18,-3.78,-3.6,0,3.,COR['par']);ocl(UV,UV+.18,-3.6,E2V0-.18,0,3.);ocl(UE,UV+.18,-3.78,-3.6,0,3.)
caixa(UV-.04,UV,-3.3,-2.04,0,2.13,COR['azul']);sup('veneziana_E',(UV-.042,-3.25,0),(0,1.16,0),(0,0,2.05),130,[14],'esfera 14: az -20 a -4, topo el 7°, contato a 2,44 m; imagem real')
caixa(UE,UV+.18,-3.6,-.45,FOR,FF-.002,COR['teto'])
reg('vestibulo_E','vestíbulo da escada leste',[UE,UV],'parede a 15,7 m por el -36° na base da veneziana; mapa do chão confirma a veneziana; o limite norte em v=-3,6 vem do plano anterior, sem leitura própria','medida')
pisoq('granilite',UE,UV,-3.6,VS+.4,0.);pisoq('granilite',UV,E2U,E2V0,E2V1,0.)
# fechos dos cantos, com foto
sup('fundo_NO',(UW,VN,0),(BU0-.2-UW,0,0),(0,0,3.),110,[13,10,45],'canto noroeste do térreo: foto de fundo, sem peças','estimada')
caixa(UW,BU0-.2,VN-.18,VN,0,3.,COR['par'])
# corredor oeste: continua até o portão em u=-14,1 (esfera 15, base do portão em el -6,5°, 15,4 m)
UC,VC=-14.1,-4.5  # parede norte: contato em az 18, el -13 na esfera 15
caixa(UC,UW,VC-.18,VC,0,1.05,COR['dado']);caixa(UC,UW,VC-.18,VC,1.05,3.,COR['par']);ocl(UC,UW,VC-.18,VC,0,3.);caixa(UC,-7.15,VC-.18,VS+.18,3.,3.05,COR['teto']);caixa(UC-.18,UC,VC,VS,0,3.,COR['par'])
sup('corredor_O_N',(UC,VC+.012,0),(UW-UC,0,0),(0,0,3.),90,[15,16],'corredor oeste, parede norte, com hidrante: esfera 15; imagem real')
sup('corredor_O_S',(UC,VS-.012,0),(-1.6-UC,0,0),(0,0,3.),90,[15],'corredor oeste, parede sul, com banheiro, janelas e bebedouro achatados na parede: esfera 15; imagem real')
sup('corredor_O_fim',(UC+.012,VC,0),(0,VS-VC,0),(0,0,3.),90,[15],'portão no fim do corredor: esfera 15, az -5 a 7; imagem real')
pisoq('granilite',UC,-7.,VC,VS+.4,0.)
reg('corredor_O','corredor oeste',[UC,VC],'esfera 15: portão a 15,4 m pela base em el -6,5°; parede norte por contato em az 18, el -13; o fecho que eu tinha suposto em u=-7 estava errado e foi retirado','medida')
# ===== cobertura do corredor, fechamento, treliça =====
def tel(p0,p1,p2,p3,nome):
    quad(p0,p1,p2,p3,COR['telha']);reg(nome,'cobertura do corredor',[list(np.round(p0,2)),list(np.round(p2,2))],'beiral a 6,15 m: esfera 10 a oeste (el 17,8°, 13,7 m), esfera 43 a oeste (6,17 m) e a leste (6,12 m); a leitura antiga de 5,57 m pela esfera 13 foi descartada; encontro com a parede a 7,0 m pela esfera 47 (faixa azul até el 37,5°)','medida')
tel((L1W,L1S,TOPO_L1),(L1E,L1S,TOPO_L1),(PE+.2,PS-.6,BEIRAL),(PW-.2,PS-.6,BEIRAL),'tel_S');tel((L1E,VN,TOPO_L1),(L1E,L1S,TOPO_L1),(PE-.2,PS-.6,BEIRAL),(PE-.2,VN,BEIRAL),'tel_E');tel((L1W,L1S,TOPO_L1),(L1W,VN,TOPO_L1),(PW+.2,VN,BEIRAL),(PW+.2,PS-.6,BEIRAL),'tel_W')
for (a0,b0,par_,dp) in (((PE+.2,PS-.6),(PW-.2,PS-.6),L1S-(PS-.6),(0,1,0)),((PE-.2,VN),(PE-.2,PS-.6),L1E-(PE-.2),(1,0,0)),((PW+.2,VN),(PW+.2,PS-.6),(PW+.2)-L1W,(-1,0,0))):
    cil((a0[0],a0[1],BEIRAL),(b0[0],b0[1],BEIRAL),.08,COR['azul'],6)
    Lb=math.hypot(b0[0]-a0[0],b0[1]-a0[1]);nb=int(Lb/4.9);sl=(TOPO_L1-BEIRAL)/par_;dl=(np.array(b0)-np.array(a0))/Lb
    for i in range(nb+1):
        q=np.array(a0)+(np.array(b0)-np.array(a0))*i/max(nb,1);prisma([(0,-.1),(1.3,1.3*sl-.02),(1.3,1.3*sl-.5),(.0,-.3)],(q[0],q[1],BEIRAL),dp,(0,0,1),(dl[0],dl[1],0),.5,COR['azulm'])
reg('misulas','mísulas azuis do beiral',['a cada 4,9 m'],'esferas 47 e 43; perfil de 1,3 m estimado','estimada')
UA,UB=L1W,L1E;VA,VB2=VG,L1S;MOD=2.7;Zb=lambda u:9.35-.85*((u-4.2)/11.35)**2;Zt=lambda u:Zb(u)+1.75;ZT=lambda u:Zt(u)+.12
# fechamento: ondulado acima do corredor; a sul, fresta de luz até 8,65 m; a norte, começa acima do vidro
BASE=dict(S=8.65,N=ZV1,E=TOPO_L1,W=TOPO_L1)
for lado,(p0,p1) in (('S',((L1W,L1S),(L1E,L1S))),('N',((L1W,VG),(L1E,VG))),('E',((L1E,VN),(L1E,L1S))),('W',((L1W,VN),(L1W,L1S)))):
    L=math.hypot(p1[0]-p0[0],p1[1]-p0[1]);n=int(L/.25)
    for i in range(n):
        P_=lambda t:(p0[0]+(p1[0]-p0[0])*t,p0[1]+(p1[1]-p0[1])*t);a_,c_=P_(i/n),P_((i+1)/n);f_=COR['fech'] if i%2 else tuple(np.array(COR['fech'])*.95);zb_=BASE[lado];quad((a_[0],a_[1],zb_),(c_[0],c_[1],zb_),(c_[0],c_[1],ZT(c_[0])+.02),(a_[0],a_[1],ZT(a_[0])+.02),f_)
quad((L1W,L1S,TOPO_L1),(L1E,L1S,TOPO_L1),(L1E,L1S,8.65),(L1W,L1S,8.65),(.98,.98,1.))
reg('fechamento','fechamento ondulado',['perímetro'],'cor medida nas esferas 10 e 43; altura pela cobertura','estimada')
reg('fresta_S','fresta de luz ao sul',[TOPO_L1,8.65],'topo em el 9° na esfera 43 (23 m) e el 17° na esfera 10 (22,7 m), ambos 8,65 m; a base fica oculta pelo telhado do corredor','medida')
us=[4.1+MOD*i for i in range(-5,6) if UA+.2<=4.1+MOD*i<=UB-.2];vs_=[-13.+MOD*j for j in range(-7,6) if VA+.2<=-13.+MOD*j<=VB2-.2]
NOS_B=[(u,v,Zb(u)) for u in us for v in vs_]
for ii,u in enumerate(us):
    for jj,v in enumerate(vs_):
        if ii+1<len(us):cil((u,v,Zb(u)),(us[ii+1],v,Zb(us[ii+1])),.04,COR['treli'],5)
        if jj+1<len(vs_):cil((u,v,Zb(u)),(u,vs_[jj+1],Zb(u)),.04,COR['treli'],5)
        um,vm=u+MOD/2,v+MOD/2
        if ii+1<len(us) and jj+1<len(vs_):
            if ii+2<len(us):cil((um,vm,Zt(um)),(um+MOD,vm,Zt(um+MOD)),.05,COR['treli'],5)
            if jj+2<len(vs_):cil((um,vm,Zt(um)),(um,vm+MOD,Zt(um)),.05,COR['treli'],5)
            for du,dv in((0,0),(1,0),(0,1),(1,1)):
                uu,vv=us[ii+du],vs_[jj+dv];cil((uu,vv,Zb(uu)),(um,vm,Zt(um)),.022,COR['web'],4)
for c in ('C1','C2','C3','C4','C5','C6'):
    u,v,_=P[c];pert=sorted(NOS_B,key=lambda p:(p[0]-u)**2+(p[1]-v)**2)[:4]
    for q in pert:cil((u,v,TOPO_COL),q,.05,COR['treli'],5)
    cil((u,v,TOPO_COL-.02),(u,v,TOPO_COL+.02),.4,(.95,.93,.85),10)
ng=int((UB-UA)/.5)
for i in range(ng):
    u0=UA+(UB-UA)*i/ng;u1=UA+(UB-UA)*(i+1)/ng;fl=min(1.,abs((u0+u1)/2-4.2)/9.);c_=tuple(np.array((.9,.87,.89))*(1-fl)+np.array((.94,.85,.72))*fl);c_=tuple(np.array(c_)*(.97 if i%2 else 1.));quad((u0,VN,ZT(u0)),(u0,VB2,ZT(u0)),(u1,VB2,ZT(u1)),(u1,VN,ZT(u1)),c_)
for uc in (-3.4,11.3):caixa(uc-.05,uc+.05,VN,VB2,ZT(uc)-.06,ZT(uc)-.02,(.5,.36,.3))
reg('trelica','treliça espacial',[[UA,VA],[UB,VB2]],'duas camadas com módulo de 2,70 m defasadas meio módulo: grades aparentes de 3,06 e 2,50 m na foto retificada; camada superior a 11,0 m por paralaxe entre as esferas 13 e 12; inferior a 9,3 m pela razão das grades; flancos estimados','medida')
reg('cobertura','cobertura',[[UA,VA],[UB,VB2]],'12 cm acima da camada superior (estimado); cor medida na esfera 13','estimada')
# tubo vermelho e faixa azul no topo das paredes do mezanino
for p0_,p1_ in (((L1W+.03,L1S-.05),(L1E,L1S-.05)),((L1E-.05,VN),(L1E-.05,L1S)),((L1W+.05,VN),(L1W+.05,L1S))):
    cil((p0_[0],p0_[1],6.86),(p1_[0],p1_[1],6.86),.035,(.75,.1,.08),6)
reg('tubo_vermelho','tubo vermelho no topo das paredes',[6.86],'esfera 47: el 35,5° a 2,68 m da parede','medida')
# ===== bancos, vasos, lixeiras =====
BANC=[('E',-28.1,-21.6),('E',-20.2,-13.7),('E',-10.9,-6.9),('W',-21.,-14.6),('W',-11.,-9.8),('W',-7.4,-4.6),('S',-.4,4.5),('S',5.9,8.3),('S',10.,13.8)]
for lado,a0,a1 in BANC:
    if lado=='S':caixa_tex(a0,a1,VS-.5,VS,0,.45)
    elif lado=='E':caixa_tex(UE-.6,UE,a0,a1,0,.45)
    else:caixa_tex(UW,UW+.5,a0,a1,0,.45)
reg('bancos','bancos de pastilha',[x[0] for x in BANC],'frentes pelo contorno do piso (fundos 0,5 e 0,6 m); trechos lidos no mapa do chão','medida')
VAS=[(13,-158.,-14.5),(13,-27.7,-12.),(13,34.,-9.7),(13,134.,-11.8)]
for i,(e,azm,el) in enumerate(VAS):
    su,sv,sh=A['esferas'][str(e)];D=H0/math.tan(math.radians(-el));t_=math.radians(sh+azm-AX);u=su+(D+.2)*math.cos(t_);v=sv+(D+.2)*math.sin(t_);PV=[(0,.16),(.18,.22),(.42,.29),(.62,.33),(.7,.34),(.72,.3)]
    for (z0_,r0_),(z1_,r1_) in zip(PV,PV[1:]):
        for k_ in range(16):
            t0,t1=k_/16*2*np.pi,(k_+1)/16*2*np.pi;quad((u+r0_*math.cos(t0),v+r0_*math.sin(t0),z0_),(u+r0_*math.cos(t1),v+r0_*math.sin(t1),z0_),(u+r1_*math.cos(t1),v+r1_*math.sin(t1),z1_),(u+r1_*math.cos(t0),v+r1_*math.sin(t0),z1_),tuple(np.array(COR['vaso'])*(.9+.1*abs(math.cos(t0)))))
    rng=np.random.default_rng(i)
    for k in range(16):  # palmeira: folhas arqueadas com folíolos
        t2=k/16*2*np.pi+rng.uniform(-.2,.2);L_=rng.uniform(.75,1.15);h_=rng.uniform(.95,1.5);d2=np.array([math.cos(t2),math.sin(t2),0]);lt=np.array([-d2[1],d2[0],0]);cr=lambda s_:np.array([u,v,.68])+d2*L_*s_+np.array([0,0,h_*(s_*1.5-.8*s_*s_)]);c_=tuple(np.array(COR['folha'])*rng.uniform(.75,1.45))
        for s_ in np.linspace(0,.92,9):
            a_,b_=cr(s_),cr(s_+.08);w_=.012;quad(a_-lt*w_,a_+lt*w_,b_+lt*w_,b_-lt*w_,c_)
            if s_>.2:
                lf=.32*(1.15-s_);
                for sg_ in (-1,1):tri([a_-d2*.03,a_+d2*.05,a_+lt*sg_*lf+d2*.1-np.array([0,0,.09])],c_)
    reg(f'vaso{i+1}','vaso com planta',[round(u,2),round(v,2)],f'contato com o piso na esfera {e}, az {azm}°, el {el}°; vaso em perfil de revolução e palmeira desenhada, não medida','medida')
for i,(e,azm,el,col) in enumerate(((13,-167.5,-16.5,(.05,.05,.06)),(13,-9.5,-13.5,(.05,.45,.3)))):
    su,sv,sh=A['esferas'][str(e)];D=H0/math.tan(math.radians(-el));t_=math.radians(sh+azm-AX);u=su+D*math.cos(t_);v=sv+D*math.sin(t_);caixa(u-.25,u+.25,v-.25,v+.25,0,.8,col);reg(f'lixeira{i+1}','lixeira',[round(u,2),round(v,2)],f'esfera {e}, az {azm}°, el {el}°','estimada')
# ---- atlas de fotos
def amostra(s,P_):
    d=P_-s['c'];th=np.arctan2(d[...,1],d[...,0]);az=(np.degrees(th)+AX-s['h']+180)%360-180;la=np.arctan2(d[...,2],np.hypot(d[...,0],d[...,1]));H,W_=s['im'].shape[:2];u=np.clip(((np.radians(az)+np.pi)/(2*np.pi)*W_).astype(int),0,W_-1);v=np.clip(((np.pi/2-la)/np.pi*H).astype(int),0,H-1);return s['im'][v,u]
def visivel(s,P_):
    "P_ (n,3): raio da esfera até o ponto não cruza oclusores"
    o=s['c'];d=P_-o;ok=np.ones(len(P_),bool)
    for u0,u1,v0,v1,z0,z1 in OC:
        lo=(np.array([u0,v0,z0])-o);hi=(np.array([u1,v1,z1])-o)
        with np.errstate(divide='ignore',invalid='ignore'):
            t1=lo/d;t2=hi/d
        tmin=np.nanmax(np.minimum(t1,t2),axis=1);tmax=np.nanmin(np.maximum(t1,t2),axis=1);ok&=~((tmin<tmax)&(tmax>.002)&(tmin<1-.3/np.linalg.norm(d,axis=1)))
    return ok
AW=8192;x0=y0=0;lin=0;LAY=[];
for f in SF:
    La=np.linalg.norm(f['ea']);Lb=np.linalg.norm(f['eb']);w=int(La*f['px']);h=int(Lb*f['px']);f['w']=w;f['h']=h
    if w>AW:
        f['px']=AW/La;w=int(La*f['px']);h=int(Lb*f['px']);f['w']=w;f['h']=h
    if x0+w>AW:x0=0;y0+=lin+2;lin=0
    f['ax']=x0;f['ay']=y0;x0+=w+2;lin=max(lin,h)
AH=y0+lin+2;print('atlas',AW,AH);atl=np.full((AH,AW,3),(215,213,210),np.uint8);tot=sem=0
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
Vf={};Tf={};If={}
for tipo,lst in GP.items():
    Ps=[];Ts=[];Is=[]
    if tipo=='pastilha':
        ts_=PTAM[tipo]
        for u0,u1,v0,v1,z0,z1 in GB:
            for fc,uvf in (([(u0,v0,z1),(u1,v0,z1),(u1,v1,z1),(u0,v1,z1)],lambda p:(p[0],p[1])),([(u0,v0,z0),(u1,v0,z0),(u1,v0,z1),(u0,v0,z1)],lambda p:(p[0],p[2])),([(u0,v1,z0),(u1,v1,z0),(u1,v1,z1),(u0,v1,z1)],lambda p:(p[0],p[2])),([(u0,v0,z0),(u0,v1,z0),(u0,v1,z1),(u0,v0,z1)],lambda p:(p[1],p[2])),([(u1,v0,z0),(u1,v1,z0),(u1,v1,z1),(u1,v0,z1)],lambda p:(p[1],p[2]))):
                k=len(Ps);Ps+=W3(np.array(fc)).tolist();Ts+=[[uvf(p)[0]/ts_,uvf(p)[1]/ts_] for p in fc];Is+=[k,k+1,k+2,k,k+2,k+3]
    for u0,u1,v0,v1,z in lst:
        k=len(Ps);c_=W3(np.array([(u0,v0,z),(u1,v0,z),(u1,v1,z),(u0,v1,z)]));Ps+=c_.tolist();ts_=PTAM[tipo];Ts+=[[u0/ts_,v0/ts_],[u1/ts_,v0/ts_],[u1/ts_,v1/ts_],[u0/ts_,v1/ts_]];Is+=[k,k+1,k+2,k,k+2,k+3]
    Vf[tipo]=np.array(Ps,'f4');Tf[tipo]=np.array(Ts,'f4');If[tipo]=np.array(Is,'u4')
Vt=np.array(TV,'f4');Ct=np.clip(np.array(TC,'f4'),0,1)**2.2;It=np.array(TI,'u4');Pq=np.array(Pq,'f4');Tq=np.array(Tq,'f4');Iq=np.array(Iq,'u4')
m=[dict(primitives=[dict(attributes=dict(POSITION=ac(Pq,5126,'VEC3',34962,True),TEXCOORD_0=ac(Tq,5126,'VEC2',34962)),indices=ac(Iq,5125,'SCALAR',34963),material=0)],name='fotos'),dict(primitives=[dict(attributes=dict(POSITION=ac(Vt,5126,'VEC3',34962,True),COLOR_0=ac(Ct,5126,'VEC3',34962)),indices=ac(It,5125,'SCALAR',34963),material=1)],name='pecas')]
imgs=[dict(bufferView=bv(bu.getvalue()),mimeType='image/jpeg')];texs=[dict(source=0,sampler=0)];mats=[dict(pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1),doubleSided=True,extensions=dict(KHR_materials_unlit={})),dict(pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=1),doubleSided=True,extensions=dict(KHR_materials_unlit={}))]
for tipo in GP:
    imgs.append(dict(bufferView=bv(PISOS[tipo]),mimeType='image/jpeg'));texs.append(dict(source=len(imgs)-1,sampler=1));mats.append(dict(pbrMetallicRoughness=dict(baseColorTexture=dict(index=len(texs)-1),metallicFactor=0,roughnessFactor=1),doubleSided=True,extensions=dict(KHR_materials_unlit={})));m.append(dict(primitives=[dict(attributes=dict(POSITION=ac(Vf[tipo],5126,'VEC3',34962,True),TEXCOORD_0=ac(Tf[tipo],5126,'VEC2',34962)),indices=ac(If[tipo],5125,'SCALAR',34963),material=len(mats)-1)],name='piso_'+tipo))
while len(blob)%4:blob.append(0)
j=dict(asset=dict(version='2.0',generator='modelo Rogacionista'),extensionsUsed=['KHR_materials_unlit'],scene=0,scenes=[dict(nodes=list(range(len(m))))],nodes=[dict(mesh=i) for i in range(len(m))],meshes=m,accessors=acc,bufferViews=views,buffers=[dict(byteLength=len(blob))],images=imgs,textures=texs,samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071),dict(magFilter=9729,minFilter=9987,wrapS=33648,wrapT=33648)],materials=mats)
jb=json.dumps(j,separators=(',',':')).encode();jb+=b' '*(-len(jb)%4)
with open(f'{WEB}/modelo_patio.glb','wb') as fo:
    fo.write(struct.pack('<III',0x46546C67,2,12+8+len(jb)+8+len(blob)));fo.write(struct.pack('<I',len(jb))+b'JSON'+jb);fo.write(struct.pack('<I',len(blob))+b'BIN\0'+bytes(blob))
print('GLB MB',round((28+len(jb)+len(blob))/1e6,1),'triângulos peças',len(It)//3,'quads foto',len(SF),'peças',len(PECAS))
with open(DOC,'w',newline='') as f:
    c=csv.writer(f);c.writerow(['id','tipo','posicao_u_v_ou_extensao','evidencia','status']);[c.writerow([x['id'],x['tipo'],x['pos'],x['evidencia'],x['status']]) for x in PECAS]
import collections;print(collections.Counter(x['status'] for x in PECAS))

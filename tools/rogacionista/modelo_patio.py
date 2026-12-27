# Modelo do pátio e do mezanino, peça por peça, com evidência. Coordenadas (u,v,z) em metros: u = leste (rumo 83,1°), v = sul, z = piso do térreo.
import csv,json,math,struct,sys,io,types,numpy as np,cv2
import geo  # geometria canônica (inclinação exata, rumo do eixo, poses)
from PIL import Image
O,WEB,DOC=sys.argv[1:4];A=json.load(open('data/rogacionista/ajuste_patio.json'))
# B: só a pasta das fotos e a ordem das esferas. Até 07/12/2026 vinha de comum.Base (cópia em $O/an, fase 1), que também dava
# a altura das câmeras do mezanino como 1,75 + 3,20 = 4,95 (piso a piso antigo); hoje a pose vem de geo.pose (5,12).
B=types.SimpleNamespace(R=O+'/rog',o=json.load(open(O+'/rog/ordem_folha.json')))
AX=geo.AX;ux,uy,vx,vy=geo.UX,geo.UY,geo.VX,geo.VY;W3=lambda p:geo.W3(geo.z_modelo(p))  # (u,v,z) -> three.js (leste, cima, -norte)
FF=geo.FF_LEITURA  # as alturas deste arquivo são de leitura (câmera a 1,75 e 5,12); W3 as leva às do modelo: ver geo.z_modelo. Piso a piso do modelo: 3,406 m, pela câmera a 1,80 m nos dois níveis (ajuste conjunto de 23/12/2026) e pela escada (10 espelhos de 0,1926 e 9 de 0,1644 m)
H0=geo.Z_TERREO;FOR=3.0;GUARDA=1.15;PARAP=.76;TOPO_L1=7.28;TOPO_COL=8.87;BCOB=1.8;COR=dict(colunaR=(.72,.09,.07),ped=(.72,.72,.74),esc=(.25,.21,.11),branco=(.9,.9,.88),azul=(.04,.22,.58),azulm=(.03,.41,.72),tubo=(.92,.91,.86),treli=(.66,.24,.18),web=(.5,.22,.18),cob=(.9,.85,.84),vaso=(.5,.47,.4),folha=(.2,.4,.15),telha=(.42,.44,.46),capa=(.86,.85,.81))
PECAS=[];TV=[];TI=[];TC=[];GL=[]
def reg(id_,tipo,pos,ev,st):PECAS.append(dict(id=id_,tipo=tipo,pos=pos,evidencia=ev,status=st))
def luz(n):
    n=n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-9);return .9*n[...,0]**2+.97*n[...,1]**2+n[...,2]**2
# 23/12/2026: triângulo que cruza a divisa da correção de altura (geo.no_predio) é cortado nela. Antes a ponta de dentro subia até 8,6 cm e a de fora não, e a peça saía torcida de ponta a ponta:
# 29 linhas do gerador, entre elas a testeira, a laje do corredor oeste, as paredes do lado sul e as telhas. Com o corte, o lado do prédio fica exato e a passagem acontece só fora dele.
# Peças vizinhas cortam no mesmo plano, então não abre fresta. A luz é a da peça inteira
DIVISA=((0,-14.65),(0,-13.),(1,-4.400001),(0,-4.),(1,10.),(1,18.))
def corta_tri(p,e,c):
    d=[q[e]-c for q in p]
    if min(d)>-1e-7 or max(d)<1e-7:return [p]
    L=[[],[]]
    for i in range(3):
        a,b,da,db=p[i],p[(i+1)%3],d[i],d[(i+1)%3]
        if da>=0:L[0].append(a)
        if da<=0:L[1].append(a)
        if da*db<0:m=a+(b-a)*(da/(da-db));m[e]=c;L[0].append(m);L[1].append(m)
    return [[l[0],l[i],l[i+1]] for l in L for i in range(1,len(l)-1)]
def tri(p,c):
    p=np.asarray(p,float);l=float(luz(np.cross(p[1]-p[0],p[2]-p[0])));c=[c[0]*l,c[1]*l,c[2]*l];T_=[p]
    if p[:,2].max()>.2:
        (u0,v0,_),(u1,v1,_)=p.min(0),p.max(0)  # só as divisas que a peça cruza onde elas valem; pelos vértices não basta: telha comprida com os três fora atravessava o prédio sem corte (frestas de 2 a 3 cm no beiral oeste)
        for (e_,c_),vale in zip(DIVISA,(v0<-4.4,v1>-4.4,u0<-13. and u1>-14.65,v1>10. and v0<18.,u0<-4. and u1>-13.,u1>-4.)):
            if vale and (u0,v0)[e_]<c_<(u1,v1)[e_]:T_=[t_ for q in T_ for t_ in corta_tri(q,e_,c_)]
    for q in T_:k=len(TV);TV.extend(W3(np.array(q)).tolist());TC.extend([c]*3);TI.extend([k,k+1,k+2])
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
TR={}
def malha(nome,cor,blend,tex,p0,ea,eb,ta,tb):
    "quadrilátero com textura repetida e transparência; ta,tb: tamanho do módulo em metros"
    d=TR.setdefault(nome,dict(cor=cor,blend=blend,tex=tex,P=[],T=[],I=[]));p0=np.array(p0,float);ea=np.array(ea,float);eb=np.array(eb,float);n=len(d['P']);la,lb=np.linalg.norm(ea)/ta,np.linalg.norm(eb)/tb
    d['P']+=W3(np.array([p0,p0+ea,p0+ea+eb,p0+eb])).tolist();d['T']+=[[0,0],[la,0],[la,lb],[0,lb]];d['I']+=[n,n+1,n+2,n,n+2,n+3]
def malha_q(nome,cor,blend,tex,pts,ea,eb,ta,tb):
    "quadrilátero convexo qualquer da mesma malha; a textura vem da projeção absoluta em ea e eb (unitários), contínua entre quadriláteros vizinhos"
    d=TR.setdefault(nome,dict(cor=cor,blend=blend,tex=tex,P=[],T=[],I=[]));Q=np.array(pts,float);n=len(d['P'])
    d['P']+=W3(Q).tolist();d['T']+=[[float(q@np.array(ea,float))/ta,float(q@np.array(eb,float))/tb] for q in Q];d['I']+=[n,n+1,n+2,n,n+2,n+3]
OC=[]  # oclusores (caixas) para escolher a foto
def ocl(u0,u1,v0,v1,z0,z1):OC.append((min(u0,u1),max(u0,u1),min(v0,v1),max(v0,v1),min(z0,z1),max(z0,z1)))
P=A['pontos']
# ===== cotas medidas: planos pelo contorno do piso (só ângulo e altura da câmera) =====
UW,UE,VS=-5.76,14.03,-.31;VN=-30.;BU0,BU1,VB=-.7,8.64,-25.55;L1W,L1E,L1S=-7.15,15.55,-.31;PW,PE,PS=-4.315,12.65,-3.95;VNO=-28.6;UBO,VBO,VBN=-3.86,-28.6,-32.77;VC=-4.2;EV=-23.03;EU0=5.778;EW=1.17;FZ=FOR
N0=[10,12,13,14,15,16];N1=[43,44,45,46,47,48];SF=[]
def cor_foto(e,azm,el):
    s=FOTOS[e];H,W_=s['im'].shape[:2];x=int((azm+180)/360*W_);y=int((90-el)/180*H);q=s['im'][y-12:y+12,x-12:x+12][...,::-1].reshape(-1,3);return tuple((np.median(q,0)/255).tolist())
FOTOS={}
for e in N0+N1:
    k=B.o[e];su,sv,sh,zc_=geo.pose_gerador(e);im=cv2.imread(f'{B.R}/eqr/{k}.jpg');a_,b_=geo.inclinacao(e);FOTOS[e]=dict(c=np.array([su,sv,zc_]),h=sh,im=im,A=a_,B=b_)
POSE_E=json.load(open('data/rogacionista/poses_entrada.json'))
for e in (18,):  # esferas fora do ajuste do pátio usadas só em imagens planas (murais)
    su,sv,sh,zc_=POSE_E[str(e)];FOTOS[e]=dict(c=np.array([su,sv,zc_]),h=sh,im=cv2.imread(f'{B.R}/eqr/{B.o[e]}.jpg'),A=geo.inclinacao(e)[0],B=geo.inclinacao(e)[1])
SE=FOTOS
for k_,(su_,sv_,h_,z_) in POSE_E.items():
    e=int(k_)
    if geo.OESTE_NOVO:su_,sv_,h_,z_=geo.pose_gerador(e)  # 27/12/2026: a regra única. Até o cel222 a foto era lida com a pose antiga do arquivo, e os letreiros tirados da 0, da 2 e da 5 saíam deslocados desde a linha da frente nova (visto no Chrome: árvores e céu dentro da placa)
    if e not in FOTOS:FOTOS[e]=dict(im=cv2.imread(f'{B.R}/eqr/{B.o[e]}.jpg'),A=geo.inclinacao(k_)[0],B=geo.inclinacao(k_)[1],c=np.array([su_,sv_,z_]),h=h_)
EXTRA={e_:tuple(geo.pose_gerador(e_)[i] for i in (0,1,3,2)) for e_ in (11,50,51,17,49)}  # (u, v, z, h)  # 50 e 51: porta e distância às paredes; 17: portão; 49: linhas do piso; leituras já sem a inclinação da foto
for e in (11,50,51,17,49):
    d_=dict(im=cv2.imread(f'{B.R}/eqr/{B.o[e]}.jpg'),A=geo.inclinacao(e)[0],B=geo.inclinacao(e)[1])
    if e in EXTRA:d_.update(c=np.array(EXTRA[e][:3]),h=EXTRA[e][3])
    FOTOS[e]=d_
def sup_crop(nome,p0,ea,eb,e,az0,az1,el0,el1,pxm=90):
    SF.append(dict(nome=nome,p0=np.array(p0,float),ea=np.array(ea,float),eb=np.array(eb,float),px=pxm,esf=[],crop=(e,az0,az1,el0,el1)))
PAR_B=(.86,.85,.84);PAR_D=(.62,.59,.55);PAR_A=(.66,.64,.58);TET=(.62,.6,.54);COR.update(par=PAR_B,dado=PAR_D,alta=PAR_A,teto=TET,fech=(.76,.62,.47))
# 14 e 20/12/2026 (faixas_cor.py): cor RELATIVA das faixas, foto(faixa)/foto(parede) no mesmo trecho de 1 m e na mesma esfera (mesma
# luz), e perfil vertical retificado para ver se a faixa tem borda. Antes o dado e a faixa alta vinham da esfera 10 em valor absoluto
# (0,53-0,66, parede à sombra a mais de 20 m) e valiam para todas as paredes. Por parede do corredor (nível, lado):
#  térreo S: dado = parede × 0,94 (esferas 14, 15, 16 e 18; degrau de 5 a 6 % em 1,0-1,1); faixa alta NÃO existe (sem borda em 2,38 em
#    14, 15, 16 e 18, o tom só esquenta aos poucos rumo ao forro);
#  térreo E: dado = parede × (0,87; 0,86; 0,815) e faixa alta = parede × (0,85; 0,835; 0,80) (esferas 9, 10, 12, 14 e 16; bordas em
#    0,95-1,05 e em 2,35-2,55 nas esferas 10 e 12); térreo W: sem medida (nenhuma esfera a vê de perto), igual à E por simetria (inferida);
#  andar de cima S: dado = parede × (0,915; 0,86; 0,815) (46, 47 e 48; borda nítida entre 4,32 e 4,42);
#  andar de cima E e W: dado = parede × 0,915, neutro (44 e 46; 41, 43, 45 e 48); a 46 e a 48 veem a S mais quente que a E/W na mesma foto.
# O dado escuro (PAR_D) continua nas outras paredes com dado (portaria, blocos da entrada, fachada leste...): a razão o confirma no recuo
# de espera v −38,9 (esferas 6 e 7: 0,62-0,72) e em u 5,5 (esfera 9, quase perpendicular: borda em 0,85-0,95, razão 0,70); nas demais não
# foi medido por razão (20/12/2026: nenhuma esfera as vê de perto com a parede lisa acima).
def _rel(r):return tuple(round(a_*b_,2) for a_,b_ in zip(PAR_B,r))
FAIXA={(0,'S'):(_rel((.94,.94,.94)),PAR_B),(0,'E'):(_rel((.87,.86,.815)),_rel((.85,.835,.8))),(0,'W'):(_rel((.87,.86,.815)),_rel((.85,.835,.8))),
       (1,'S'):(_rel((.915,.86,.815)),PAR_B),(1,'E'):(_rel((.915,.915,.915)),PAR_B),(1,'W'):(_rel((.915,.915,.915)),PAR_B)}  # (nível, lado): (dado, faixa alta)
COR.update(dado_t=FAIXA[(0,'S')][0])  # pilares do térreo: a mesma razão da parede S (esferas 14, 15 e 16: 0,9-0,98)
reg('cores','cores medidas',['fotos'],'medianas na foto crua: parede 0,78-0,82 (esferas 47 e 13), fechamento (0,75-0,83; 0,54-0,66; 0,40-0,45); a correção de branco foi retirada porque deixava a parede lilás. **Corrige** (14/12/2026) o dado e a faixa alta, que vinham da esfera 10 em valor absoluto (0,53-0,66, parede à sombra a mais de 20 m): pela razão foto(faixa)/foto(parede) na mesma esfera e trecho (faixas_cor.py), por parede do corredor (FAIXA): térreo S e pilares, dado = parede × 0,94 e sem faixa alta (esferas 14, 15, 16 e 18: borda em 1,0-1,1, nenhuma em 2,38); térreo E, dado = parede × (0,87; 0,86; 0,815) e faixa alta = parede × (0,85; 0,835; 0,80) (9, 10, 12, 14 e 16: bordas em 0,95-1,05 e 2,35-2,55); térreo W igual à E por simetria (inferida: nenhuma esfera a vê de perto); andar de cima S, dado = parede × (0,915; 0,86; 0,815) (46, 47 e 48: borda em 4,32-4,42); andar de cima E e W, dado = parede × 0,915, neutro (44 e 46; 41, 43, 45 e 48). O dado escuro PAR_D continua nas outras paredes; a razão o confirma no recuo de espera (6 e 7) e em u 5,5 (9)','medida')
def sup(nome,p0,ea,eb,pxm,esf,ev,st='medida',rg=True):
    p0=np.array(p0,float);ea=np.array(ea,float);eb=np.array(eb,float);SF.append(dict(nome=nome,p0=p0,ea=ea,eb=eb,px=pxm,esf=esf))
    if rg:reg(nome,'imagem real recuada',[list(np.round(p0,2)),list(np.round(p0+ea+eb,2))],ev,st)
# ===== janelas e grades, peça por peça =====
GL_C=[]
def _vd(eixo,c,sg,d,a,z):return (c+sg*d,a,z) if eixo=='u' else (a,c+sg*d,z)
def caixilho(eixo,c,sg,a0,a1,z0,z1,n,fr,col,d=.06,zm=None,corte=None):
    """marco, montantes e vidro; d mede a partir do plano da parede. corte=(b0, b1): a janela termina em b0..b1 (face da parede
    perpendicular em que ela encosta), com os montantes ainda na divisão de a0..a1 (medida nas fotos) e o marco na ponta cortada"""
    b0,b1=corte or (a0,a1);assert a0-1e-9<=b0<b1<=a1+1e-9,('corte fora da janela',a0,a1,b0,b1)
    cxl(eixo,c,sg,b0,b0+fr,d,d+.05,z0,z1,col);cxl(eixo,c,sg,b1-fr,b1,d,d+.05,z0,z1,col);cxl(eixo,c,sg,b0,b1,d,d+.05,z0,z0+fr,col);cxl(eixo,c,sg,b0,b1,d,d+.05,z1-fr,z1,col)
    for k in range(1,n):
        s_=a0+(a1-a0)*k/n
        if b0+fr*1.5<s_<b1-fr*1.5:cxl(eixo,c,sg,s_-fr*.5,s_+fr*.5,d,d+.05,z0,z1,col)
    if zm:cxl(eixo,c,sg,b0,b1,d,d+.05,zm-fr*.4,zm+fr*.4,col)
    GL.append((_vd(eixo,c,sg,d+.025,b0,z0),_vd(eixo,c,sg,d+.025,b1,z0),_vd(eixo,c,sg,d+.025,b1,z1),_vd(eixo,c,sg,d+.025,b0,z1)))
def venez(eixo,c,sg,a0,a1,z0,z1,n,col=None):
    col=col or COR['azul'];fr=.07;cxl(eixo,c,sg,a0+fr,a1-fr,.12,.14,z0+fr,z1-fr,(.02,.1,.3))  # 10/12/2026: o fundo fica por dentro do caixilho; ia de a0 a a1 e de z0 a z1, com as faces das pontas nos planos das do caixilho (135 raios, 38 nas esferas 7 e 18)
    cxl(eixo,c,sg,a0,a0+fr,.0,.14,z0,z1,col);cxl(eixo,c,sg,a1-fr,a1,.0,.14,z0,z1,col);cxl(eixo,c,sg,a0,a1,.0,.14,z0,z0+fr,col);cxl(eixo,c,sg,a0,a1,.0,.14,z1-fr,z1,col)
    for k in range(1,n):
        s_=a0+(a1-a0)*k/n;cxl(eixo,c,sg,s_-.035,s_+.035,.0,.14,z0,z1,col)
    for k in range(int((z1-z0-2*fr)/.07)):
        zz=z0+fr+k*.07;c_=(.05,.28,.66) if k%2 else (.04,.24,.6);quad(_vd(eixo,c,sg,.1,a0+fr,zz),_vd(eixo,c,sg,.1,a1-fr,zz),_vd(eixo,c,sg,.03,a1-fr,zz+.05),_vd(eixo,c,sg,.03,a0+fr,zz+.05),c_)
def bascul(eixo,c,sg,a0,a1,z0,z1,n):
    "folhas presas no alto e abertas para fora do corredor, como na esfera 15"
    col=COR['azul'];cxl(eixo,c,sg,a0,a1,.0,.05,z1-.04,z1,col);cxl(eixo,c,sg,a0,a1,.0,.05,z0,z0+.04,col);cxl(eixo,c,sg,a0,a0+.04,.0,.05,z0,z1,col);cxl(eixo,c,sg,a1-.04,a1,.0,.05,z0,z1,col)
    for k in range(n):
        s0=a0+(a1-a0)*k/n+.015;s1=a0+(a1-a0)*(k+1)/n-.015;zt=z1-.05;zb=z0+.05;dd=-(zt-zb)*.42;q_=(_vd(eixo,c,sg,0,s0,zt),_vd(eixo,c,sg,0,s1,zt),_vd(eixo,c,sg,dd,s1,zb+.03),_vd(eixo,c,sg,dd,s0,zb+.03));GL.append(q_)
        for a_,b_ in ((q_[0],q_[3]),(q_[1],q_[2]),(q_[2],q_[3])):cil(a_,b_,.012,col,4)
def grade(eixo,c,sg,a0,a1,z0,z1,nb,col=None,d=.08):
    col=col or COR['azul'];L=a1-a0
    for k in range(nb+1):
        s_=a0+L*k/nb;cil(_vd(eixo,c,sg,d,s_,z0),_vd(eixo,c,sg,d,s_,z1),.009,col,4)
    for z_ in (z0+.02,z0+(z1-z0)*.45,z1-.02):cil(_vd(eixo,c,sg,d,a0,z_),_vd(eixo,c,sg,d,a1,z_),.018,col,4)
    for s_ in (a0,a1):cil(_vd(eixo,c,sg,d,s_,z0),_vd(eixo,c,sg,d,s_,z1),.025,col,4)
# ===== paredes sólidas com vãos =====
def plano(par,nv):
    z0=0 if nv==0 else FF
    if nv==0:return {'E':('u',UE,VN,-4.17,+1),'W':('u',UW,VNO,VC,-1),'S':('v',VS,-13.,15.7,+1)}[par]+(z0,)
    return {'E':('u',L1E,-36.6,-4.1,+1),'W':('u',L1W,VN,VC,-1),'S':('v',L1S,-13.1,L1E,+1)}[par]+(z0,)
VAOS=list(csv.DictReader(open('data/rogacionista/vaos.csv')));PLAC=list(csv.DictReader(open('data/rogacionista/placas.csv')))
ESP=.18
# ===== paredes como entidades de dois lados (modelo celular, etapa 1, 08/12/2026) =====
# Uma parede é uma lâmina: caixa com a normal no eixo u ou v, faces p0 < p1 ao longo da normal, extensão s0..s1 no outro eixo
# horizontal e z0..z1. O corpo (topo, base e pontas) tem a cor da lâmina. Cada face grande é pintada pelo acabamento que as
# células (salas, banheiros) registram no lado da parede que dá para elas (acab); fora desse acabamento, vale a cor da lâmina.
# Assim a parede do corredor é uma entidade só, com o acabamento do corredor de um lado e o da sala do outro; antes a sala
# colava uma pele de 5 mm dentro do pano, com a face no mesmo plano da face do pano (z-fighting, materiais de dupla face).
# Duas células não podem registrar acabamento sobreposto no mesmo lado da mesma parede (asserção): cada face tem um dono.
# Lâmina principal (sub=False): parede que existe por si (corredor, fachada, escada, divisória). Lâmina subordinada (sub=True):
# parede própria de uma célula (fundo, lateral sem vizinho, fecho), desenhada só onde nenhuma lâmina principal tem face no
# mesmo plano e sentido; onde tem, a célula só pinta a principal. Vãos (furo): a célula registra as janelas no plano da face;
# o vão atravessa toda lâmina que tenha uma face nesse plano e sentido (a janela é da parede, não da célula).
# As lâminas são desenhadas num passe só (desenha_laminas), depois que todas as células registraram acabamento e vãos.
ACAB={}  # (eixo da normal, coordenada da face, sentido para onde a face olha: +1/−1) → [s0, s1, z0, z1, cor, dono, área pintada]
LAM=[];LAM_FEITO=[];FUROS={}
def _kf(n,p,sen):return (n,round(float(p),4),int(sen))
def acab(n,p,sen,s0,s1,z0,z1,cor,dono):
    "célula dono registra o acabamento cor no retângulo s0..s1 × z0..z1 da face no plano n = p que olha para sen"
    assert not LAM_FEITO,'acabamento registrado depois de desenhar as paredes'
    s0,s1=min(s0,s1),max(s0,s1)
    if s1-s0<1e-9 or z1-z0<1e-9:return
    L_=ACAB.setdefault(_kf(n,p,sen),[])
    for r in L_:assert r[0]>=s1-1e-6 or r[1]<=s0+1e-6 or r[2]>=z1-1e-6 or r[3]<=z0+1e-6,('acabamento sobreposto',n,p,sen,r[5],dono)
    L_.append([s0,s1,z0,z1,cor,dono,0.])
def lamina(n,p0,p1,s0,s1,z0,z1,cor,dono,sub=False):
    assert not LAM_FEITO,'lâmina criada depois de desenhar as paredes'
    if abs(p1-p0)<1e-9 or abs(s1-s0)<1e-9 or z1-z0<1e-9:return
    LAM.append((n,min(p0,p1),max(p0,p1),min(s0,s1),max(s0,s1),z0,z1,cor,dono,sub))
def furo(n,p,sen,s0,s1,z0,z1,dono):
    "vão (janela) que a célula dono abre na parede cuja face está no plano n = p, olhando para sen"
    assert not LAM_FEITO;FUROS.setdefault(_kf(n,p,sen),[]).append((min(s0,s1),max(s0,s1),z0,z1,dono))
def _resto(s0,s1,z0,z1,cob):
    "partes do retângulo s0..s1 × z0..z1 fora dos retângulos cob, em retângulos (linhas juntadas na horizontal e na vertical)"
    S=sorted({s0,s1,*[min(max(r[i],s0),s1) for r in cob for i in (0,1)]});Z=sorted({z0,z1,*[min(max(r[i],z0),z1) for r in cob for i in (2,3)]});L=[]
    for za,zb in zip(Z,Z[1:]):
        if zb-za<1e-9:continue
        lin=[]
        for sa,sb in zip(S,S[1:]):
            sm,zm=(sa+sb)/2,(za+zb)/2
            if sb-sa<1e-9 or any(r[0]<=sm<=r[1] and r[2]<=zm<=r[3] for r in cob):continue
            if lin and abs(lin[-1][1]-sa)<1e-9:lin[-1][1]=sb
            else:lin.append([sa,sb])
        if L and abs(L[-1][1]-za)<1e-9 and [x[:2] for x in L[-1][2]]==lin:L[-1][1]=zb
        else:L.append([za,zb,lin])
    return [(sa,sb,za,zb) for za,zb,lin in L for sa,sb in lin]
def _face(n,p,sen,s0,s1,z0,z1,cor):
    "face grande de uma lâmina, partida pelo acabamento registrado nela; o resto com a cor da lâmina"
    R=[r for r in ACAB.get(_kf(n,p,sen),()) if r[0]<s1-1e-9 and r[1]>s0+1e-9 and r[2]<z1-1e-9 and r[3]>z0+1e-9]
    S=sorted({s0,s1,*[min(max(r[i],s0),s1) for r in R for i in (0,1)]});Z=sorted({z0,z1,*[min(max(r[i],z0),z1) for r in R for i in (2,3)]})
    P=(lambda s,z:(p,s,z)) if n=='u' else (lambda s,z:(s,p,z))
    for za,zb in zip(Z,Z[1:]):
        if zb-za<1e-9:continue
        zm=(za+zb)/2;linha=[]
        for sa,sb in zip(S,S[1:]):
            if sb-sa<1e-9:continue
            sm=(sa+sb)/2;r_=next((r for r in R if r[0]<=sm<=r[1] and r[2]<=zm<=r[3]),None);c_=cor if r_ is None else r_[4]
            if r_ is not None:r_[6]+=(sb-sa)*(zb-za)
            if linha and linha[-1][2]==c_ and abs(linha[-1][1]-sa)<1e-9:linha[-1][1]=sb
            else:linha.append([sa,sb,c_])
        for sa,sb,c_ in linha:qo(P(sa,za),P(sb,za),P(sb,zb),P(sa,zb),c_,(sen,0,0) if n=='u' else (0,sen,0))
def qo(a,b,c,d,col,fora):
    "quadrilátero com a normal (u, v, z) para o lado fora, como as faces de caixa()"
    if np.dot(np.cross(np.subtract(b,a),np.subtract(c,a)),fora)<0:quad(a,d,c,b,col)
    else:quad(a,b,c,d,col)
LAM_CEDE=[]
QUINA_DONO={frozenset(('rampa','corredor')):'rampa'}  # esfera 48 a 1,7 m: a quina em v −4,42 (u −7,33 a −7,15) é clara como a face da
# rampa (foto 0,84/0,75/0,67 abaixo de 4,4 m e 0,85/0,78/0,71 acima), não o rodapé escuro do corredor; na escada_E2 a quina em u 15,55 é
# como a face do corredor (esfera 46: 0,77/0,76/0,72 na quina, 0,78/0,75/0,73 ao lado), e vale a regra geral
def desenha_laminas():
    PR={}  # faces das lâminas principais por plano e sentido
    for l in LAM:
        if not l[9]:PR.setdefault(_kf(l[0],l[1],-1),[]).append(l[3:7]);PR.setdefault(_kf(l[0],l[2],1),[]).append(l[3:7])
    # etapa 3, parte 2: duas lâminas principais em L dividiam a quina, com a ponta de uma no plano da face da outra (rampa e corredor
    # em u −7,15/v −4,42, escada_E2 e corredor em u 15,55; no cel33, 478 + 335 + 84 = 897 raios). Uma cede a quina (s × z) à outra: a registrada depois, salvo
    # em QUINA_DONO (dono da quina pela foto). A dona mostra a face dela através da quina e a cor dela na ponta, no plano da outra.
    B3=[((l[1],l[2],l[3],l[4]) if l[0]=='u' else (l[3],l[4],l[1],l[2]))+(l[5],l[6]) for l in LAM];CQ={}
    for i,li in enumerate(LAM):
        for j,lj in enumerate(LAM[:i]):
            if li[9] or lj[9]:continue
            A,B=B3[j],B3[i];O=[max(A[k],B[k]) if k%2==0 else min(A[k],B[k]) for k in range(6)]
            if min(O[1]-O[0],O[3]-O[2],O[5]-O[4])<=1e-6:continue
            assert li[0]!=lj[0],('lâminas paralelas sobrepostas',li[8],lj[8],B,A)
            x=i if QUINA_DONO.get(frozenset((li[8],lj[8])),lj[8])==lj[8] else j;y=j if x==i else i
            k=0 if LAM[x][0]=='v' else 2;CQ.setdefault(x,[]).append((O[k],O[k+1],O[4],O[5]));LAM_CEDE.append((LAM[x][8],LAM[y][8],tuple(round(v_,3) for v_ in O)))
    for i,(n,p0,p1,s0,s1,z0,z1,cor,dono,sub) in enumerate(LAM):
        cob=[r[:4] for k_ in (_kf(n,p0,-1),_kf(n,p1,1)) for r in FUROS.get(k_,())]+CQ.get(i,[])
        if sub:cob+=[r for k_ in (_kf(n,p0,-1),_kf(n,p1,1)) for r in PR.get(k_,())]
        P=(lambda p,s,z:(p,s,z)) if n=='u' else (lambda p,s,z:(s,p,z));S_=(lambda x:(0,x,0)) if n=='u' else (lambda x:(x,0,0))
        for a0,a1,b0,b1 in (_resto(s0,s1,z0,z1,cob) if cob else [(s0,s1,z0,z1)]):
            qo(P(p0,a0,b1),P(p1,a0,b1),P(p1,a1,b1),P(p0,a1,b1),cor,(0,0,1));qo(P(p0,a0,b0),P(p0,a1,b0),P(p1,a1,b0),P(p1,a0,b0),cor,(0,0,-1))
            qo(P(p0,a0,b0),P(p1,a0,b0),P(p1,a0,b1),P(p0,a0,b1),cor,S_(-1));qo(P(p0,a1,b0),P(p0,a1,b1),P(p1,a1,b1),P(p1,a1,b0),cor,S_(1))
            _face(n,p0,-1,a0,a1,b0,b1,cor);_face(n,p1,+1,a0,a1,b0,b1,cor)
    LAM_FEITO.append(1)
# ===== lajes, forros e coberturas como entidades (modelo celular, etapa 2, 08/12/2026) =====
# Uma laje é uma caixa horizontal com nome, dono e prioridade (laje()). Duas lajes não dividem volume: desenha_lajes() tira de
# cada uma o volume (1) das lajes de prioridade maior, ou igual e registradas antes; (2) dos vazios das células de outros donos
# (sala: do piso ao forro; banheiro: do piso à altura das paredes); (3) dos cortes de prioridade maior (corte(): peça desenhada à
# parte que atravessa a laje, como viga, guarda-corpo ou parede feita com caixa) e das lâminas (paredes-entidade, prioridade 2).
# Prioridades: 3 piso e forro das células; 2 cortes e lâminas; 1 lajes de piso e forros de corredor, patamar e ambientes;
# 0 coberturas e a base dos parapeitos (que cede à laje onde ela existe e fica onde não há laje).
# Face de cima que é piso: onde um piso texturizado (pisoq, GP) está no plano da face de cima de uma laje, a face da laje não é
# desenhada (o piso é a face). Até 08/12/2026 a laje parava 2 mm abaixo do piso (FF−0,002), fresta dentro da tolerância do teste
# de empates (7 200 raios em z 3,37). Asserção: depois do recorte, dois pedaços de lajes diferentes não dividem volume. O relatório
# (LAJ_REL, impresso no build) diz o volume que cada laje cedeu a cada peça.
LAJ=[];CORTES=[];VAZIOS={};LAJ_FEITA=[];LAJ_REL=[];LAJ_OK=[];PISO_X=[]
def laje(nome,u0,u1,v0,v1,z0,z1,cor,dono,prio=1):
    assert not LAJ_OK,'laje registrada depois de desenha_lajes()'
    if abs(u1-u0)<1e-9 or abs(v1-v0)<1e-9 or abs(z1-z0)<1e-9:return
    LAJ.append((nome,min(u0,u1),max(u0,u1),min(v0,v1),max(v0,v1),min(z0,z1),max(z0,z1),cor,dono,prio))
def corte(u0,u1,v0,v1,z0,z1,nome,prio=2):
    "peça desenhada à parte que atravessa as lajes de prioridade menor"
    assert not LAJ_OK;CORTES.append((min(u0,u1),max(u0,u1),min(v0,v1),max(v0,v1),min(z0,z1),max(z0,z1),nome,prio))
def cobre_piso(u0,u1,v0,v1,z):
    "superfície de piso feita de quads (fim plano de rampa) que cobre a face de cima das lajes no plano z, como um pisoq"
    assert not LAJ_OK;PISO_X.append((min(u0,u1),max(u0,u1),min(v0,v1),max(v0,v1),z))
def _vol(b):return (b[1]-b[0])*(b[3]-b[2])*(b[5]-b[4])
def _menos(A,B,e=1e-6):
    "caixa A menos a caixa B, em até 6 caixas (fatias em u, depois em v, depois em z)"
    if B[0]>=A[1]-e or B[1]<=A[0]+e or B[2]>=A[3]-e or B[3]<=A[2]+e or B[4]>=A[5]-e or B[5]<=A[4]+e:return [A]
    R=[];a=list(A[:6])
    for i in (0,2,4):
        if B[i]>a[i]+e:p=a[:];p[i+1]=B[i];R.append(tuple(p));a[i]=B[i]
        if B[i+1]<a[i+1]-e:p=a[:];p[i]=B[i+1];R.append(tuple(p));a[i+1]=B[i+1]
    return R
def _caixa_laje(b,cor,pisos):
    "caixa b com a face de cima só onde nenhum piso (u0, u1, v0, v1) no mesmo plano a cobre"
    u0,u1,v0,v1,z0,z1=b;P=lambda i,j,k:(u1 if i else u0,v1 if j else v0,z1 if k else z0)
    for f in ((P(0,0,0),P(0,1,0),P(1,1,0),P(1,0,0)),(P(0,0,0),P(1,0,0),P(1,0,1),P(0,0,1)),(P(0,1,0),P(0,1,1),P(1,1,1),P(1,1,0)),(P(0,0,0),P(0,0,1),P(0,1,1),P(0,1,0)),(P(1,0,0),P(1,1,0),P(1,1,1),P(1,0,1))):quad(*f,cor)
    cob=[(max(r[0],u0),min(r[1],u1),max(r[2],v0),min(r[3],v1)) for r in pisos if r[0]<u1-1e-9 and r[1]>u0+1e-9 and r[2]<v1-1e-9 and r[3]>v0+1e-9]
    for a0,a1,c0,c1 in (_resto(u0,u1,v0,v1,cob) if cob else [(u0,u1,v0,v1)]):quad((a0,c0,z1),(a1,c0,z1),(a1,c1,z1),(a0,c1,z1),cor)
def desenha_lajes():
    PIS={}
    for L_ in list(GP.values())+[PISO_X,SOLO_PQ]:
        for r in L_:PIS.setdefault(round(float(r[4]),4),[]).append((min(r[0],r[1]),max(r[0],r[1]),min(r[2],r[3]),max(r[2],r[3])))
    LMN=[(((l[1],l[2],l[3],l[4]) if l[0]=='u' else (l[3],l[4],l[1],l[2]))+(l[5],l[6]),'lâmina de '+l[8],2) for l in LAM]
    feitos=[]
    for i in sorted(range(len(LAJ)),key=lambda i:(-LAJ[i][9],i)):
        nome,u0,u1,v0,v1,z0,z1,cor,dono,prio=LAJ[i];P_=[(u0,u1,v0,v1,z0,z1)];ced={}
        cut=[(b,n_) for b,n_ in feitos]+[(b,'célula '+k) for k,b in VAZIOS.items() if k!=dono]+[(c[:6],c[6]) for c in CORTES if c[7]>prio]+[(b,n_) for b,n_,p_ in LMN if p_>prio]
        for B,n_ in cut:
            antes=sum(map(_vol,P_));P_=[q for p in P_ for q in _menos(p,B)]
            d_=antes-sum(map(_vol,P_))
            if d_>1e-9:ced[n_]=ced.get(n_,0.)+d_
        P_=[p for p in P_ if min(p[1]-p[0],p[3]-p[2],p[5]-p[4])>1e-4]
        LAJ_REL.append((nome,dono,prio,len(P_),ced))
        for p in P_:
            _caixa_laje(p,cor,PIS.get(round(p[5],4),()));LAJ_FEITA.append((nome,dono,p))
        feitos+=[(p,'laje '+nome) for p in P_]
    for i,(n1,d1,A) in enumerate(LAJ_FEITA):
        for n2,d2,B in LAJ_FEITA[i+1:]:
            if n1!=n2:assert _menos(A,B,1e-5)==[A],('lajes sobrepostas',n1,n2,A,B)
    LAJ_OK.append(1)
# ===== Parede compartilhada (modelo celular, etapa 3, parte 2, 09/12/2026) =====
# Onde duas entidades desenhavam a mesma parede física, cada uma com a sua caixa e a cor do seu lado (ginásio e pátio em v 48,45;
# cantina e pátio em u −14,85/−14,70; corredor e laboratório em v 39,5; biblioteca e fachada em v −41,72), as duas caixas se
# sobrepunham e as faces do mesmo lado ficavam no mesmo plano. Raios de empate no cel33: v 48,45 45 567; u −14,85 10 315;
# u −14,70 3 712; v −41,72 6 719; v 39,5 2 942 (69 255). Todos zero no cel39. Regra: parede registrada com
# parede_x(…, dono, eixo, lado) é desenhada de uma vez por desenha_px(). Duas paredes de donos diferentes, no mesmo eixo e com
# lados opostos (lado = +1: o espaço do dono fica do lado de coordenada maior), dividem o trecho comum ao meio da espessura comum:
# cada uma fica com a metade do seu lado, e a face de cada lado é a do dono dele. Nos outros casos a registrada depois cede o
# trecho comum à anterior. Dois pedaços não dividem volume (asserção).
PCX=[];PCX_OK=[];PCX_FEITA=[];PCX_REL=[];PCX_DEP=[]
def parede_x(u0,u1,v0,v1,z0,z1,cor,dono,eixo,lado):
    assert not PCX_OK,'parede_x registrada depois de desenha_px()'
    if min(abs(u1-u0),abs(v1-v0),abs(z1-z0))<1e-9:return
    PCX.append(((min(u0,u1),max(u0,u1),min(v0,v1),max(v0,v1),min(z0,z1),max(z0,z1)),cor,dono,eixo,lado))
def desenha_px():
    perde=[[] for _ in PCX]
    for i,(B,_,di,ei,li) in enumerate(PCX):
        for j,(A,_,dj,ej,lj) in enumerate(PCX[:i]):
            O=tuple(max(A[k],B[k]) if k%2==0 else min(A[k],B[k]) for k in range(6))
            if min(O[1]-O[0],O[3]-O[2],O[5]-O[4])<=1e-6:continue
            if di!=dj and ei==ej and li==-lj:
                k={'u':0,'v':2}[ei];m=(O[k]+O[k+1])/2;lo=list(O);lo[k+1]=m;hi=list(O);hi[k]=m
                perde[i].append((tuple(lo) if li>0 else tuple(hi),'metade com '+dj));perde[j].append((tuple(lo) if lj>0 else tuple(hi),'metade com '+di))
            else:perde[i].append((O,'cedida a '+dj))
    for (b,cor,dono,eixo,lado),L in zip(PCX,perde):
        P_=[b];ced={}
        for B_,n_ in L:
            antes=sum(map(_vol,P_));P_=[q for p_ in P_ for q in _menos(p_,B_)];d_=antes-sum(map(_vol,P_))
            if d_>1e-9:ced[n_]=ced.get(n_,0.)+d_
        P_=[p_ for p_ in P_ if min(p_[1]-p_[0],p_[3]-p_[2],p_[5]-p_[4])>1e-4]
        for p_ in P_:caixa(*p_,cor);PCX_FEITA.append((dono,p_))
        if ced:PCX_REL.append((dono,eixo,lado,b,ced))
    for i,(n1,A) in enumerate(PCX_FEITA):
        for n2,B in PCX_FEITA[i+1:]:assert _menos(A,B,1e-5)==[A],('paredes sobrepostas',n1,n2,A,B)
    for b,col in PCX_DEP:
        P_=[b]
        for _,B_ in PCX_FEITA:P_=[q for p_ in P_ for q in _menos(p_,B_)]
        for p_ in P_:
            if min(p_[1]-p_[0],p_[3]-p_[2],p_[5]-p_[4])>1e-4:caixa(*p_,col)
    PCX_OK.append(1)
def caixa_px(u0,u1,v0,v1,z0,z1,col):
    "caixa de outra entidade que entra numa parede compartilhada (viga apoiada nela): desenhada em desenha_px(), sem o volume das paredes"
    assert not PCX_OK;PCX_DEP.append(((min(u0,u1),max(u0,u1),min(v0,v1),max(v0,v1),min(z0,z1),max(z0,z1)),col))
def caixa_sem_face(u0,u1,v0,v1,z0,z1,col,sem):
    "caixa sem as faces de sem ('u0','u1','v0','v1','z0','z1'): a face é de outra entidade no mesmo plano (placa, telha, plano de foto); 10/12/2026"
    P=lambda i,j,k:(u1 if i else u0,v1 if j else v0,z1 if k else z0)
    for n_,f in (('z1',(P(0,0,1),P(1,0,1),P(1,1,1),P(0,1,1))),('z0',(P(0,0,0),P(0,1,0),P(1,1,0),P(1,0,0))),('v0',(P(0,0,0),P(1,0,0),P(1,0,1),P(0,0,1))),('v1',(P(0,1,0),P(0,1,1),P(1,1,1),P(1,1,0))),('u0',(P(0,0,0),P(0,0,1),P(0,1,1),P(0,1,0))),('u1',(P(1,0,0),P(1,1,0),P(1,1,1),P(1,0,1)))):
        if n_ not in sem:quad(*f,col)
def caixa_menos(u0,u1,v0,v1,z0,z1,col,*B):
    "caixa sem o volume das caixas B (de outra entidade, já desenhadas)"
    P_=[(u0,u1,v0,v1,z0,z1)]
    for B_ in B:P_=[q for p_ in P_ for q in _menos(p_,B_)]
    for p_ in P_:
        if min(p_[1]-p_[0],p_[3]-p_[2],p_[5]-p_[4])>1e-4:caixa(*p_,col)
def caixa_sem_laminas(u0,u1,v0,v1,z0,z1,col,desenha=None):
    "caixa de outra entidade que encostava numa lâmina por dentro dela (face no plano da face da lâmina): cede o volume às lâminas"
    P_=[(u0,u1,v0,v1,z0,z1)]
    for l in LAM:
        B_=((l[1],l[2],l[3],l[4]) if l[0]=='u' else (l[3],l[4],l[1],l[2]))+(l[5],l[6]);P_=[q for p_ in P_ for q in _menos(p_,B_)]
    for p_ in P_:
        if min(p_[1]-p_[0],p_[3]-p_[2],p_[5]-p_[4])>1e-4:(desenha or caixa)(*p_,col)
def caixa_sob_telha(u0,u1,v0,v1,z0,z1,col,R):
    """caixa cujo topo está no plano de uma telha plana R=(u0, u1, v0, v1, z) (10/12/2026): a caixa é cortada nas bordas da telha;
    os pedaços sob a telha ficam sem a face de cima (é da telha), e os de fora dela, com a face. Tirar a face de cima da caixa inteira
    abriu um rasgo na viga de v −36,6 a −36,55, fora da telha (cel47, 449 raios)"""
    us=sorted({u0,u1}|{x for x in (R[0],R[1]) if u0<x<u1});vs=sorted({v0,v1}|{x for x in (R[2],R[3]) if v0<x<v1})
    for a_,b_ in zip(us,us[1:]):
        for c_,d_ in zip(vs,vs[1:]):
            dentro=R[0]-1e-6<=a_ and b_<=R[1]+1e-6 and R[2]-1e-6<=c_ and d_<=R[3]+1e-6 and abs(z1-R[4])<1e-6
            if dentro:caixa_sem_face(a_,b_,c_,d_,z0,z1,col,('z1',))
            else:caixa(a_,b_,c_,d_,z0,z1,col)
def caixa_vazada(u0,u1,v0,v1,z0,z1,col,face,r):
    "caixa sem o retângulo r (a0, a1, z0, z1) da face 'u0', 'u1', 'v0' ou 'v1': ali a face é uma foto (placa), no mesmo plano; r=None tira a face inteira ('bot': peça apoiada numa chapa de espessura zero)"
    P=lambda i,j,k:(u1 if i else u0,v1 if j else v0,z1 if k else z0)
    F={'top':(P(0,0,1),P(1,0,1),P(1,1,1),P(0,1,1)),'bot':(P(0,0,0),P(0,1,0),P(1,1,0),P(1,0,0)),'v0':(P(0,0,0),P(1,0,0),P(1,0,1),P(0,0,1)),'v1':(P(0,1,0),P(0,1,1),P(1,1,1),P(1,1,0)),'u0':(P(0,0,0),P(0,0,1),P(0,1,1),P(0,1,0)),'u1':(P(1,0,0),P(1,1,0),P(1,1,1),P(1,0,1))}
    for k,f in F.items():
        if k!=face:quad(*f,col)
    if r is None:return
    if face[0]=='v':
        y=v0 if face=='v0' else v1
        for a0,a1,c0,c1 in _resto(u0,u1,z0,z1,[r]):quad(*(((a0,y,c0),(a1,y,c0),(a1,y,c1),(a0,y,c1)) if face=='v0' else ((a0,y,c0),(a0,y,c1),(a1,y,c1),(a1,y,c0))),col)
    else:
        x=u0 if face=='u0' else u1
        for a0,a1,c0,c1 in _resto(v0,v1,z0,z1,[r]):quad(*(((x,a0,c0),(x,a0,c1),(x,a1,c1),(x,a1,c0)) if face=='u0' else ((x,a0,c0),(x,a1,c0),(x,a1,c1),(x,a0,c1))),col)
# ===== Chão como entidade (modelo celular, etapa 3, 09/12/2026) =====
# Todo revestimento de piso (pisoq e chao até 1,1 cm do nível, tira de pintura, junta, caixa fina de até 1 cm que é pintura,
# soleira ou tapete) é registrado com solo() e desenhado de uma vez por desenha_solo(), antes das lajes. Até aqui as camadas se
# empilhavam a 1 ou 2 mm uma da outra (foto aérea a 0,003 sob os pisos internos a 0,004 e 0,005; faixas azuis de 0,001 a 0,005;
# pintura a 0,002 sobre asfalto a 0,0008): 444 983 raios de empate em z ≈ 0 no cel23 e, no visualizador (near 0,05 m, far 400 m,
# profundidade de 24 bits: resolução ≈ d² × 1,2e-6 m, 2 mm a 40 m), cintilação a partir de umas dezenas de metros.
# Regra: dois revestimentos a menos de SOLO_DZ em z não se sobrepõem em planta. Ordem de quem fica com a área: o z mais alto (a
# camada que já aparecia por cima de perto); no mesmo z, a prioridade explícita (a foto aérea é fundo, −1; exceção lida na foto,
# +1); depois o registrado por último. (Na primeira versão a prioridade vinha antes do z, e a foto aérea perdia para as cores
# lisas de fundo a 0,0006 que ficam por baixo dela: o terreno todo virava cor lisa.) Cada revestimento perde a área dos que vêm antes na ordem (e estão a menos de SOLO_DZ
# em z) e a dos vazios das células cujo piso está no nível dele (o piso da célula é dela). Desenho: os revestimentos a menos de
# SOLO_DZ um do outro (encadeados) formam um nível e são desenhados todos num z só: z = 0 no térreo (o datum do modelo), o menor z
# do grupo nos outros níveis. O z registrado só decide a ordem. (Na primeira versão cada pedaço ficava no seu z: entre vizinhos de
# alturas diferentes abria-se um degrau de 1 a 4 mm sem face, e os raios rasantes passavam por baixo da borda do mais alto e não
# achavam chão: 2 829 raios perdidos na esfera 13, todos nas juntas do piso bege, que têm 12 mm de largura.) As faces laterais e
# de baixo das caixas finas convertidas (pintura de até 1 cm) saem. Asserção: nenhum par de pedaços a menos de SOLO_DZ em z se sobrepõe em planta (área > 1e-6 m²). Polígonos e triangulação
# com furos: shapely 2.1 (difference, constrained_delaunay_triangles). Os retângulos de pisoq do chão continuam valendo para a
# omissão da face de cima das lajes (SOLO_PQ), como antes.
# 13/12/2026: a cessão e a asserção valem para o mesmo nível desenhado (NIV), não só para pares a menos de SOLO_DZ: dois
# revestimentos encadeados no mesmo nível, mas a mais de SOLO_DZ entre si (a −0,002 e a 0,01 no térreo), são desenhados no mesmo z
# e empatariam. Até o cel56 nenhum par assim se sobrepunha (a troca não mudou a malha); o chão de fundo do lote é o primeiro.
SOLO=[];SOLO_OK=[];SOLO_TEX={};SOLO_REL=[];SOLO_PQ=[];SOLO_FEITO=[];SOLO_NIV=[];SOLO_DZ=.011
RUA_Z=-1.  # cota de registro (fictícia) dos revestimentos da rua com RUA_NOVA: formam um nível à parte em desenha_solo e saem na altura geo.z_rua(v); cada pedaço fica dentro de uma faixa em que ela é linear
def solo(nome,geom,z,acab,prio=0):
    "geom: (u0, u1, v0, v1) ou lista de pontos (u, v) de um polígono; acab: cor (r, g, b) ou tipo de textura de GP"
    assert not SOLO_OK,'revestimento de piso registrado depois de desenha_solo()'
    SOLO.append((nome,tuple(tuple(p) if isinstance(p,(list,tuple,np.ndarray)) else float(p) for p in geom),float(z),acab,prio,len(SOLO)))
def solo_cx(u0,u1,v0,v1,z0,z1,cor,nome='pintura'):
    "caixa fina de piso (pintura, soleira, tapete; até 1 cm): vira revestimento no z de cima"
    assert abs(z1-z0)<=.0105,('caixa grossa demais para revestimento',nome,z0,z1);solo(nome,(u0,u1,v0,v1),max(z0,z1),cor)
def desenha_solo():
    from shapely.geometry import box as _bx,Polygon as _Pg
    from shapely import constrained_delaunay_triangles as _cdt,STRtree as _Tr
    def _geo(g):return _bx(min(g[0],g[1]),min(g[2],g[3]),max(g[0],g[1]),max(g[2],g[3])) if not isinstance(g[0],tuple) else _Pg(g)
    ordem=sorted(SOLO,key=lambda r:(-r[2],-r[4],-r[5]));G=[_geo(r[1]) for r in ordem]
    zs=sorted({r[2] for r in SOLO});NIV={};g_=[]
    for z in zs+[None]:
        if g_ and (z is None or z-g_[-1]>=SOLO_DZ):
            zn=0. if g_[0]<=0.<=g_[-1]+SOLO_DZ else g_[0]
            for x in g_:NIV[x]=zn
            SOLO_NIV.append((g_[0],g_[-1],zn));g_=[]
        if z is not None:g_.append(z)
    cel=[(_bx(b[0],b[2],b[1],b[3]),b[4],'célula '+k) for k,b in VAZIOS.items()]
    for k,(nome,geom,z,acab,prio,ix) in enumerate(ordem):
        P=G[k];ced={}
        for j in range(k):
            if NIV[ordem[j][2]]==NIV[z] and G[j].intersects(P):
                a_=P.area;P=P.difference(G[j]);d_=a_-P.area
                if d_>1e-6:ced[ordem[j][0]]=ced.get(ordem[j][0],0.)+d_
        for C,zc,nc in cel:
            if -.005<=z-zc<SOLO_DZ and C.intersects(P):
                a_=P.area;P=P.difference(C);d_=a_-P.area
                if d_>1e-6:ced[nc]=ced.get(nc,0.)+d_
        SOLO_REL.append((nome,z,acab if isinstance(acab,str) else None,P.area,ced))
        if P.area<1e-6:continue
        SOLO_FEITO.append((nome,z,P));zd=NIV[z]
        for t in _cdt(P).geoms:
            c=list(t.exterior.coords)[:3]
            if abs((c[1][0]-c[0][0])*(c[2][1]-c[0][1])-(c[1][1]-c[0][1])*(c[2][0]-c[0][0]))<1e-12:continue
            if (c[1][0]-c[0][0])*(c[2][1]-c[0][1])-(c[1][1]-c[0][1])*(c[2][0]-c[0][0])<0:c=[c[0],c[2],c[1]]
            if abs(zd-RUA_Z)<SOLO_DZ:c=[(p[0],p[1],geo.z_rua(p[1])) for p in c]  # rua: altura por vértice
            else:c=[(p[0],p[1],zd) for p in c]
            if isinstance(acab,str):SOLO_TEX.setdefault(acab,[]).append((c,zd))
            else:tri(c,acab)
    T_=_Tr([p for _,_,p in SOLO_FEITO])
    for i,(n1,z1,A) in enumerate(SOLO_FEITO):
        for j in T_.query(A):
            if j>i and NIV[SOLO_FEITO[j][1]]==NIV[z1]:
                ar=A.intersection(SOLO_FEITO[j][2]).area;assert ar<=1e-6,('revestimentos sobrepostos',n1,SOLO_FEITO[j][0],z1,ar)
    SOLO_OK.append(1)
def fecho(n,p,sen,s0,s1,z0,z1,furos,cor,dono):
    """onde a face da célula (plano n = p, olhando para sen) não tem parede modelada atrás nem é vão (furos: [(s0,s1,z0,z1)]),
    fecha com uma lâmina de 5 mm atrás da face, desta célula; devolve os retângulos fechados. Só com as lâminas já criadas: a
    célula vem depois das paredes do corredor e da escada no código."""
    cob=[(l[3],l[4],l[5],l[6]) for l in LAM if l[0]==n and abs((l[2] if sen>0 else l[1])-p)<1e-6]+list(furos)
    S=sorted({s0,s1,*[min(max(r[i],s0),s1) for r in cob for i in (0,1)]});Z=sorted({z0,z1,*[min(max(r[i],z0),z1) for r in cob for i in (2,3)]});F=[]
    for za,zb in zip(Z,Z[1:]):
        if zb-za<1e-9:continue
        for sa,sb in zip(S,S[1:]):
            sm,zm=(sa+sb)/2,(za+zb)/2
            if sb-sa<1e-9 or any(r[0]<=sm<=r[1] and r[2]<=zm<=r[3] for r in cob):continue
            if F and abs(F[-1][1]-sa)<1e-9 and F[-1][2]==za and F[-1][3]==zb:F[-1][1]=sb
            else:F.append([sa,sb,za,zb])
    for sa,sb,za,zb in F:lamina(n,p-sen*.005,p,sa,sb,za,zb,cor,dono,sub=True)
    return F
def vaos_parede(x,z0):
    "todos os vãos (vaos.csv) da parede e do nível do vão x, como furos (a0, a1, z0, z1): um vão atravessa a parede inteira, então o\n    fecho de uma célula não o cobre, seja de quem for (até 08/12/2026 só a porta da própria célula: a basculante S_b, sobre os\n    banheiros S_6 e B_Mg, ficava fechada por 5 mm no mesmo plano do caixilho, empate de 399 raios achado por empates.py)"
    return [(float(y['a0']),float(y['a1']),z0+float(y['z0']),z0+float(y['z1'])) for y in VAOS if (y['parede'],y['nivel'])==(x['parede'],x['nivel'])]
def pano(eixo,c,sg,a0,a1,z0,z1,cor):
    "trecho da parede do corredor (espessura ESP): lâmina do corredor; o lado de cada sala ou banheiro leva o acabamento dela"
    if a1-a0<.01 or z1-z0<.01:return
    lamina(eixo,c,c+sg*ESP,a0,a1,z0,z1,cor,'corredor')
DADO=dict(par=1.05)
# salas: (vão, início, fim ao longo da parede, lado da lousa, sala medida?) ; profundidade medida nas esferas 50 e 51
SALAS={'E_13':dict(lim=(None,None),ds=5.92,ev='Sala 07: porta e divisa com a 06 por foto; divisa norte junto à porta da Sala 08; profundidade igual à da Sala 06, que a parede externa impõe; interior não fotografado'),'E_21':dict(lim=(-28.5,None),ds=5.92,ev='Sala 08: ponta norte pelo comprimento da Sala 06 (7,74 m) com a divisa sul antiga; com a porta relida em 23/12/2026 a divisa foi 0,20 m para o sul e a sala tem 7,93 m; interior não fotografado'),'W_12':dict(lim=(None,-8.75),ds=7.06,ev='limite sul na sala junto ao portão; fundo até a linha do portão (-13), logo é o máximo possível; interior não fotografado'),'W_13':dict(lim=(None,None),ds=7.06,ev='divisas por portas; fundo máximo até a linha do portão; interior não fotografado'),'W_20':dict(lim=(-27.7,None),ds=7.06,ev='divisas por portas; fundo máximo até a linha do portão; interior não fotografado'),'S_15':dict(lim=(None,20.13),ds=6.36,ev='Sala 05: lousa junto à porta, informada pelo usuário; limite oeste no banheiro e leste na parede externa da Sala 06; interior não fotografado; **fundo de 7,0 para 6,5 m**: a parede do fundo do palco do auditório, medida pelas esferas 19 e 20, fica em v=6,45, e com 7,0 m a sala e suas janelas entravam 0,4 m no palco'),'M_E12':dict(lim=(None,-4.35),ds=6.2,ev='divisas por portas; fundo entre 4,4 e 6,2 m: entre a parede da Sala 06 e a segunda pele; adotado o maior; termina na face norte da parede norte da escada E2 (v −4,35); até 08/12/2026 ia até −4,10 (fim do plano do corredor) e essa parede entrava 0,18 m na sala; interior não fotografado'),'M_E13':dict(lim=(None,None),ds=6.2,ev='divisas por portas; fundo entre 4,4 e 6,2 m; interior não fotografado'),'M_E11':dict(lim=(-28.5,None),ds=6.2,ev='Sala 11: divisas por portas; fundo entre 4,4 e 6,2 m; interior não fotografado'),'M_W12':dict(lim=(None,-4.6),ds=5.67,ev='Sala 18: fundo até a linha do portão e da Sala 17; dá 5,67 m, igual aos 5,70 m da Sala 06; termina na face norte da parede da rampa (v −4,60 = −4,42 da face sul, estimada pelas esferas 48 e 49, menos 0,18 suposta); até 08/12/2026 ia até −4,42 e a parede da rampa entrava 0,18 m na sala; interior não fotografado'),'M_W13':dict(lim=(None,None),ds=5.67,ev='Sala 19: como a Sala 18'),'M_W21':dict(lim=(-28.3,None),ds=5.67,ev='como a Sala 18'),'M_S16':dict(lim=(None,None),ds=7.1,ev='Sala 16: entre as Salas 15 e 17, medidas; fundo igual ao da Sala 15; interior não fotografado'),'M_S10':dict(lim=(None,None),ds=7.1,ev='Sala 10: entre a Sala 15 e o banheiro; fundo igual ao da Sala 15; interior não fotografado'),'M_S14':dict(lim=(None,19.4),ds=7.1,fl=.33,zf=2.77,ev='Sala 14: degraus iguais aos da Sala 17, logo o mesmo piso alto; limite leste suposto; interior não fotografado'),'E_12':dict(lim=(None,-4.35),ds=5.92),'M_S15':dict(lim=(None,None),ds=7.1),'M_S17':dict(lim=(-12.84,None),ds=7.52,fl=.33,zf=2.77)}
BANH={'M_Bm':dict(lim=(None,None),nome='banheiro_masc_superior',g='masculino',ev='placa e pictograma na esfera 46',st='medida'),'B_Fe':dict(lim=(9.91,None),nome='banheiro_fem_escada',g='feminino',ev='placa e pictograma feminino nas esferas 14 e 16',st='medida'),'B_Mg':dict(lim=(None,-1.6),nome='banheiro_masc_portao',g='masculino',ev='pictograma masculino e placa na esfera 15',st='medida'),'S_6':dict(lim=(-7.5,None),nome='banheiro_fem_portao',g='feminino',ev='placa azul na esfera 15, sem pictograma legível; feminino por exclusão, conforme o usuário',st='inferida')}
# ===== divisórias entre cômodos vizinhos (08/12/2026): data/rogacionista/divisorias.csv, uma linha por parede =====
# Antes cada cômodo gerava a sua parede lateral para fora do próprio limite (0,12 nas salas, 0,06 nos banheiros), e a espessura da
# parede entre dois cômodos era só a folga entre dois limites independentes; em 5 encontros as duas paredes entravam no cômodo
# vizinho (acabamento de um visível dentro do outro). Agora a divisória é um dado: face_a (limite do cômodo lado_a) e face_b
# (limite do lado_b). Os lados compartilhados ficam None em SALAS e BANH e são preenchidos aqui. Desde a etapa 1 do modelo
# celular (08/12/2026) a divisória é uma lâmina de espessura inteira: o cômodo lado_a desenha o corpo na extensão dele, o lado_b
# só onde o lado_a não tem parede (excesso()); cada um registra o acabamento na face que dá para ele (acab). Antes cada cômodo
# gerava meia espessura com o seu acabamento, e as duas metades se tocavam no plano do meio.
D_BANH,Z_BANH=4.46,2.8  # banheiros: profundidade e altura das paredes
COMODOS={}  # id → (u0, u1, v0, v1, z do piso) de cada sala e banheiro; gravado se COMODOS=arquivo.json no ambiente (verificações)
DIVS=list(csv.DictReader(open('data/rogacionista/divisorias.csv',encoding='utf-8')))
def _ext(k):
    "profundidade e faixa de altura (acima do piso do andar) das paredes laterais do cômodo k"
    if k in SALAS:q=SALAS[k];fl_=q.get('fl',0.);return (q.get('ds',5.7),fl_,fl_+q.get('zf',3.1))
    return (D_BANH,0.,Z_BANH)
def excesso(D1,z10,z11,D2,z20,z21):
    "partes do retângulo (d 0..D1, z z10..z11) fora do retângulo (d 0..D2, z z20..z21): onde só um lado da divisória tem parede"
    R=[(D2,D1,z10,z11)] if D1>D2 else [];dm=min(D1,D2)
    if z20>z10:R.append((0.,dm,z10,min(z11,z20)))
    if z21<z11:R.append((0.,dm,max(z10,z21),z11))
    return [r for r in R if r[1]-r[0]>1e-9 and r[3]-r[2]>1e-9]
for d_ in DIVS:
    ka,kb=d_['lado_a'],d_['lado_b'];fa,fb=float(d_['face_a']),float(d_['face_b']);te=fb-fa;assert te>0,d_['id']
    for k_ in (ka,kb):
        vx=next(x for x in VAOS if x['id']==k_);assert (vx['parede'],vx['nivel'])==(d_['parede'],d_['nivel']),(d_['id'],k_)
    for k_,i_,f_,kn in ((ka,1,fa,kb),(kb,0,fb,ka)):
        T_=SALAS if k_ in SALAS else BANH;l_=list(T_[k_]['lim']);assert l_[i_] is None,(d_['id'],k_,'lado já tem valor');l_[i_]=f_;T_[k_]['lim']=tuple(l_)
        T_[k_]['div_a'+str(i_)]=(te,_ext(kn),k_==ka)  # (espessura, extensão do vizinho, este cômodo é o dono do corpo da lâmina?)
    reg(d_['id'],'divisória',[d_['parede'],int(d_['nivel']),fa,fb],f"entre {ka} e {kb}: face {fa:g} ({d_['situacao_a']}) e {fb:g} ({d_['situacao_b']}); espessura {te:.2f} ({d_['situacao_espessura']}); {d_['fonte']}"+(f"; {d_['nota']}" if d_['nota'] else ''),'inferida')
for T_ in (SALAS,BANH):
    for k_,q_ in T_.items():assert None not in q_['lim'] and q_['lim'][0]<q_['lim'][1],(k_,q_['lim'])
ABERTAS={'M_S15','M_S17','E_12'}  # abertas nas fotos: esferas 47 e 50; esfera 51
DPOR=.06
def cxl_b(eixo,c,sg,a0,a1,d0,d1,z0,z1):
    "caixa (u0, u1, v0, v1, z0, z1) em coordenadas locais da parede: a ao longo, d para dentro da sala"
    p,q=c+sg*d0,c+sg*d1
    return (min(p,q),max(p,q),min(a0,a1),max(a0,a1),z0,z1) if eixo=='u' else (min(a0,a1),max(a0,a1),min(p,q),max(p,q),z0,z1)
def cxl(eixo,c,sg,a0,a1,d0,d1,z0,z1,col):caixa(*cxl_b(eixo,c,sg,a0,a1,d0,d1,z0,z1),col)
def folha(eixo,c,sg,a0,a1,z0,d=DPOR,inteira=False):
    "folha fechada: montantes, veneziana embaixo, vidro em grade em cima; lido nas esferas 47, 51 e 10"
    az_=COR['azul'];L=a1-a0;st=.07;cxl(eixo,c,sg,a0,a0+st,d,d+.04,z0,z0+2.04,az_);cxl(eixo,c,sg,a1-st,a1,d,d+.04,z0,z0+2.04,az_);cxl(eixo,c,sg,a0,a1,d,d+.04,z0,z0+.06,az_);cxl(eixo,c,sg,a0,a1,d,d+.04,z0+1.98,z0+2.04,az_)
    zv=2.01 if inteira else .95;cxl(eixo,c,sg,a0+st,a1-st,d+.03,d+.035,z0+.06,z0+zv,(.03,.18,.46))
    if not inteira:cxl(eixo,c,sg,a0,a1,d,d+.04,z0+.9,z0+1.,az_)
    for k in range(int((zv-.08)/.065)):
        zz=z0+.08+k*.065
        A_=(c+sg*(d-.015),zz);B_=(c+sg*(d+.055),zz+.045);col_=(.05,.28,.66) if k%2 else (.04,.24,.6)
        if eixo=='u':quad((A_[0],a0+st,A_[1]),(A_[0],a1-st,A_[1]),(B_[0],a1-st,B_[1]),(B_[0],a0+st,B_[1]),col_)
        else:quad((a0+st,A_[0],A_[1]),(a1-st,A_[0],A_[1]),(a1-st,B_[0],B_[1]),(a0+st,B_[0],B_[1]),col_)
    if inteira:return
    for k in range(1,4):
        s_=a0+st+(L-2*st)*k/4;cxl(eixo,c,sg,s_-.012,s_+.012,d,d+.03,z0+1.,z0+1.98,az_)
    for k in range(1,4):
        z_=z0+1.+1.01*k/4;cxl(eixo,c,sg,a0,a1,d,d+.03,z_-.012,z_+.012,az_)
    p=c+sg*(d+.02);GL.append(((p,a0+st,z0+1.),(p,a1-st,z0+1.),(p,a1-st,z0+1.98),(p,a0+st,z0+1.98)) if eixo=='u' else ((a0+st,p,z0+1.),(a1-st,p,z0+1.),(a1-st,p,z0+1.98),(a0+st,p,z0+1.98)))
    cxl(eixo,c,sg,a1-st-.02,a1-st+.02,d-.04,d+.08,z0+1.02,z0+1.16,(.55,.55,.57))
def folha_aberta(eixo,c,sg,ah,dirz,z0):
    "folha aberta a 90°, para dentro da sala, com largura da porta dirz em metros"
    # 10/12/2026 (empates depois da etapa 3): a folha começava em d=0, com a face da borda no plano da parede e da foto do vão
    # (v −0,25, v −0,45, u 14,25: 269 raios nas esferas 13, 16 e 47); agora começa 1 cm para dentro da sala (a folga da dobradiça)
    az_=COR['azul'];w=abs(dirz);cxl(eixo,c,sg,ah-.02,ah+.02,.01,w,z0,z0+2.04,az_)
for nv,topo,ltp in ((0,FOR,'térreo'),(1,TOPO_L1-FF,'mezanino')):
    for par in 'EWS':
        eixo,c,a0,a1,sg,z0=plano(par,nv);vs=sorted([x for x in VAOS if int(x['nivel'])==nv and x['parede']==par],key=lambda x:float(x['a0']));pos=a0
        def trecho(i0,i1):
            if nv==1 and par=='S' and i0<-7.2<i1:pano(eixo,c,sg,i0,-7.2,z0,z0+topo,COR['par']);i0=-7.2  # 24/12/2026: a oeste do parapeito a parede é lisa até embaixo (49)
            pano(eixo,c,sg,i0,i1,z0,z0+DADO['par'],FAIXA[(nv,par)][0])
            if nv==0:pano(eixo,c,sg,i0,i1,z0+DADO['par'],z0+2.38,COR['par']);pano(eixo,c,sg,i0,i1,z0+2.38,z0+topo,FAIXA[(nv,par)][1])
            else:pano(eixo,c,sg,i0,i1,z0+DADO['par'],z0+topo,COR['par'])
        for x in vs:
            b0,b1=float(x['a0']),float(x['a1']);zb0,zb1=float(x['z0']),float(x['z1'])
            if b0>pos:trecho(pos,b0)
            if zb0>0:pano(eixo,c,sg,b0,b1,z0,z0+min(zb0,DADO['par']),FAIXA[(nv,par)][0]);pano(eixo,c,sg,b0,b1,z0+min(zb0,DADO['par']),z0+zb0,COR['par'])
            pano(eixo,c,sg,b0,b1,z0+zb1,z0+topo,FAIXA[(nv,par)][1] if nv==0 else COR['par'])
            # batente em relevo
            fr=.07;pr=.05;cf=c-sg*pr
            for (p,q,r,s_) in (() if x['id']=='S_c' else ((b0,b0+fr,zb0,zb1),(b1-fr,b1,zb0,zb1),(b0,b1,zb1-fr,zb1))):  # S_c: sem batente azul (esfera 16)
                if eixo=='u':caixa(cf,c+sg*ESP,p,q,z0+r,z0+s_,COR['azul'])
                else:caixa(p,q,cf,c+sg*ESP,z0+r,z0+s_,COR['azul'])
            if x['tipo']=='porta':
                zt_=z0+2.04+SALAS.get(x['id'],{}).get('fl',0.)
                if eixo=='u':caixa(cf,c+sg*ESP,b0,b1,zt_-.03,zt_+.03,COR['azul'])
                else:caixa(b0,b1,cf,c+sg*ESP,zt_-.03,zt_+.03,COR['azul'])
            # imagem real no fundo do vão
            fund=c+sg*.1;esf=N1 if nv else N0;zd0=zb0
            if zb0==0:
                zs_=SALAS.get(x['id'],{}).get('fl',0.);b_=cxl_b(eixo,c,sg,b0,b1,-.01,ESP+.01,z0-.03,z0+zs_+.003)
                if b_[5]<SOLO_DZ:solo('soleira_'+x['id'],b_[:4],b_[5],(.5,.46,.4))  # térreo: a soleira é revestimento (etapa 3); o corpo, abaixo do chão, não aparece
                else:caixa(*b_,COR['teto'] if nv else (.5,.46,.4))
            sem_img=False
            if x['id'] in BANH:
                zd0=min(2.1,zb1);sem_img=zb1<=2.2
                if x['id']=='B_Fe':folha_aberta(eixo,c,sg,b0,b1-b0,z0)
                else:folha(eixo,c,sg,b0+.05,b1-.05,z0,inteira=True)
            if x['id']=='S_5':zd0=2.1;folha(eixo,c,sg,b0+.05,b1-.05,z0,inteira=True)
            if x['id']=='S_c':sem_img=True  # vão aberto: o corredor amarelo e o foyer agora são modelados (esferas 16 e 21)
            if x['id']=='S_cap':sem_img=True  # vão aberto: as folhas de vidro estão abertas para dentro da capela (esfera 18)
            if x['tipo']=='veneziana':venez(eixo,c,sg,b0,b1,z0+zb0,z0+zb1,4);sem_img=True
            if x['tipo']=='basculante':bascul(eixo,c,sg,b0,b1,z0+zb0,z0+zb1,3);sem_img=True
            if x['tipo']=='grade':grade(eixo,c,sg,b0+.05,b1-.05,z0,z0+2.1,10)
            if x['tipo']=='janela':caixilho(eixo,c,sg,b0,b1,z0+zb0,z0+zb1,3,.05,COR['branco'],zm=z0+1.62)
            if x['id'] in SALAS:
                zfl_=z0+SALAS[x['id']].get('fl',0.);zd0=2.04+SALAS[x['id']].get('fl',0.)
                if x['id']=='M_S15':
                    folha(eixo,c,sg,4.2,b1,z0,inteira=True);folha_aberta(eixo,c,sg,b0,.89,z0)
                elif x['id'] in ABERTAS:folha_aberta(eixo,c,sg,b1 if x['id']=='M_S17' else b0,b1-b0,zfl_)
                else:folha(eixo,c,sg,b0+.07,b1-.07,zfl_)
                sem_img=True
                if zb1-zd0<.15:reg('porta_'+x['id'],'porta em relevo',[eixo,b0,b1],'sem bandeira, placa na parede acima: '+x['fonte'],'medida')
                sband_=zb1-zd0<.15
                if not sband_:cxl(eixo,c,sg,b0+.03,b1-.03,.14,.16,z0+zd0,z0+zb1,(.72,.8,.84))
                for s_ in () if sband_ else (b0+(b1-b0)/3,b0+2*(b1-b0)/3):cxl(eixo,c,sg,s_-.012,s_+.012,.0,.14,z0+zd0,z0+zb1,COR['azul'])
                if not sband_:cxl(eixo,c,sg,b0,b1,.0,.14,z0+2.3,z0+2.33,COR['azul'])
                if not sband_:reg('porta_'+x['id'],'porta em relevo',[eixo,b0,b1],'folha: montantes, veneziana de 65 mm até 0,9 m e vidro em grade 4×4 até 2,04 m; portas de 2,80 m até a bandeira, lidos nas esferas 47, 51 e 10; bandeira com a placa é imagem real; '+x['fonte'],'medida')
            if sem_img and x['id'] not in SALAS:reg(x['id'],x['tipo'],[eixo,b0,b1],x['fonte'],'medida')
            elif sem_img:pass
            elif eixo=='u':sup(x['id'],(fund,b0,z0+zd0),(0,b1-b0,0),(0,0,zb1-zd0),130,esf,x['fonte'],rg=x['id'] not in SALAS)
            else:sup(x['id'],(b0,fund,z0+zd0),(b1-b0,0,0),(0,0,zb1-zd0),130,esf,x['fonte'],rg=x['id'] not in SALAS)
            ocl(*((c-.02,c+sg*.02,b0,b1,z0,z0+.001) if eixo=='u' else (b0,b1,c-.02,c+sg*.02,z0,z0+.001)))
            pos=b1
        if pos<a1:trecho(pos,a1)
        reg(f'parede_{par}_{ltp}','parede sólida',[eixo,round(c,2),a0,a1],'plano pelo contorno do piso: só ângulo e altura da câmera; cores medidas; espessura de 18 cm é estimativa','medida')
        if eixo=='u':ocl(c,c+sg*ESP,a0,a1,z0,z0+topo)
        else:ocl(a0,a1,c,c+sg*ESP,z0,z0+topo)
for x in PLAC:
    nv=int(x['nivel']);eixo,c,_,_,sg,z0=plano(x['parede'],nv);a0,a1=float(x['a0']),float(x['a1']);z_0,z_1=float(x['z0']),float(x['z1']);d=c-sg*.03;hd_=x['id'].startswith('hidrante');mg_,cm_=(.012,(.6,.03,.03)) if hd_ else (.03,(.08,.08,.1))
    if hd_:d=c-sg*.2  # 24/12/2026: caixa de 0,20 m de fundo (48, a 1,7 m: quina da frente em u −6,95); era um quadro de 3 cm com moldura preta
    # 10/12/2026: a foto fica no plano da face da frente da placa, que é vazada ali (caixa_vazada); a 2 mm dela empatava (70 raios)
    if eixo=='u':caixa_vazada(min(d,c),max(d,c),a0-mg_,a1+mg_,z_0-mg_,z_1+mg_,cm_,'u0' if sg>0 else 'u1',(a0,a1,z_0,z_1));sup(x['id'],(d,a0,z_0),(0,a1-a0,0),(0,0,z_1-z_0),130,N1 if nv else N0,x['fonte'])
    else:caixa_vazada(a0-mg_,a1+mg_,min(d,c),max(d,c),z_0-mg_,z_1+mg_,cm_,'v0' if sg>0 else 'v1',(a0,a1,z_0,z_1));sup(x['id'],(a0,d,z_0),(a1-a0,0,0),(0,0,z_1-z_0),130,N0,x['fonte'])
# ===== pisos: amostras reais repetidas, juntas e faixa tátil =====
def amostra_piso(e,uc,vc,z,tam=1.2,px=320,alvo=None,ctr=1.):
    s=FOTOS[e];z=float(geo.z_modelo((uc,vc,z))[2]);I_,J_=np.meshgrid(uc-tam/2+(np.arange(px)+.5)/px*tam,vc-tam/2+(np.arange(px)+.5)/px*tam);d0=I_-s['c'][0];d1=J_-s['c'][1];az=(np.degrees(np.arctan2(d1,d0))+AX-s['h']+180)%360-180;la=np.arctan2(z-s['c'][2],np.hypot(d0,d1));H_,W_=s['im'].shape[:2];x=((np.radians(az)+np.pi)/(2*np.pi)*W_).astype(int)%W_;y=np.clip(((np.pi/2-la)/np.pi*H_).astype(int),0,H_-1);q=s['im'][y,x][...,::-1].astype('f4')
    bl=cv2.GaussianBlur(q,(0,0),px/5);m_=np.array(alvo)*255 if alvo else np.median(q.reshape(-1,3),0);q=np.clip((1+(q/np.maximum(bl,1)-1)*ctr)*m_,0,255).astype('u1');bu_=io.BytesIO();Image.fromarray(q).save(bu_,'JPEG',quality=88);return bu_.getvalue()
def amostra_lajota(e,u0,v0,pu,pv,n,passo,fu,fv,alvo,px=640):
    "24/12/2026: n × n lajotas inteiras da foto, a partir da junta (u0, v0) lida nela, com passos pu e pv na foto; vira textura de n·passo com as juntas do mundo em fu e fv"
    s=FOTOS[e];ts=n*passo;X=(np.arange(px)+.5)/px*n;dU,dV=np.meshgrid(u0+X*pu-s['c'][0],v0+X*pv-s['c'][1]);d0,d9=[np.asarray(geo.direcao(np.array([a]),np.array([0.]),s['h'])).reshape(3) for a in (0.,90.)]
    az=np.degrees(np.arctan2(dU*d9[0]+dV*d9[1],dU*d0[0]+dV*d0[1]));el=np.degrees(np.arctan2(-s['c'][2],np.hypot(dU,dV)));af,ef=geo.nivel_para_foto(az,el,s['A'],s['B']);x,y=geo.foto_px(af,ef,s['im'].shape[1],s['im'].shape[0])
    q=cv2.remap(s['im'],(np.asarray(x)%s['im'].shape[1]).astype('f4'),np.asarray(y).astype('f4'),cv2.INTER_AREA)[...,::-1].astype('f4');bl=cv2.GaussianBlur(q,(0,0),px/n/2);q=np.clip(q/np.maximum(bl,1)*np.array(alvo)*255,0,255).astype('u1')
    q=np.roll(q,(int(round(fv%ts/ts*px)),int(round(fu%ts/ts*px))),(0,1));bu_=io.BytesIO();Image.fromarray(q).save(bu_,'JPEG',quality=90);return bu_.getvalue()
def recorte_tex(e,az0,az1,el0,el1):
    s=FOTOS[e];H_,W_=s['im'].shape[:2];q=s['im'][int((90-el1)/180*H_):int((90-el0)/180*H_),int((az0+180)/360*W_):int((az1+180)/360*W_)][...,::-1];bu_=io.BytesIO();Image.fromarray(q).save(bu_,'JPEG',quality=88);return bu_.getvalue()
PTAM={'bege':2.4,'granilite':1.2,'ceramica':2.61,'lajota30':.948,'mez':1.2,'pastilha':1.1,'sala':1.4}  # ceramica: 6 lajotas de 0,435 m; lajota30: 3 de 0,316 (27/12/2026, câmera a 1,865 m)
PISOS={'bege':amostra_piso(13,1.6,-11.6,0.,tam=2.4,px=640,alvo=(.71,.63,.51),ctr=.7),'granilite':amostra_piso(16,6.4,-2.6,0.),'ceramica':amostra_lajota(8,9.705,-35.96,.428,.434,6,.435,6.215,-31.62,(.63,.63,.59)),'lajota30':amostra_lajota(37,-13.493,49.116,.3135,.317,3,.316,-13.493,49.116,(.82,.78,.7)),'mez':amostra_piso(47,2.,-1.5,FF,alvo=(.6,.52,.4),ctr=.6),'pastilha':recorte_tex(10,-100,-85,-24,-19),'sala':recorte_tex(51,18,52,-58,-44)}
GP=collections_dd=dict(bege=[],granilite=[],ceramica=[],lajota30=[],mez=[],pastilha=[],sala=[],asfalto=[],canteiro=[],aereo=[])
PISOS['asfalto']=amostra_piso(0,8.,-52.,0.,tam=2.4,px=480,alvo=(.56,.55,.52),ctr=.8);PISOS['canteiro']=amostra_piso(0,5.,-58.1,0.,tam=1.2,px=320,alvo=(.62,.45,.33),ctr=1.)
PTAM.update(asfalto=2.4,canteiro=1.2,aereo=1.)
_a=cv2.imread(f'{B.R}/aerea2_2016.png');_a=cv2.resize(_a,None,fx=.7,fy=.7,interpolation=cv2.INTER_AREA);bu_=io.BytesIO();Image.fromarray(_a[...,::-1]).save(bu_,'JPEG',quality=78);PISOS['aereo']=bu_.getvalue();FOTO_DU,FOTO_DV=3.4,-.7
GB=[]
def caixa_tex(u0,u1,v0,v1,z0,z1):
    GB.append((u0,u1,v0,v1,z0,z1))
def pisoq(tipo,u0,u1,v0,v1,z,prio=0):
    if z<SOLO_DZ:SOLO_PQ.append((min(u0,u1),max(u0,u1),min(v0,v1),max(v0,v1),z));solo('piso_'+tipo,(u0,u1,v0,v1),z,tipo,-1 if tipo=='aereo' else prio)  # chão: entra na regra de solo() (etapa 3)
    else:GP[tipo].append((u0,u1,v0,v1,z))
pisoq('bege',UW,PE,-24.9,-4.6,0.);pisoq('granilite',UW,PE,VB,-24.9,0.);pisoq('granilite',8.6,PE,-26.4,VB,0.);pisoq('granilite',PE,UE,-26.4,-24.9,0.);pisoq('granilite',UW,UE,-4.6,VS+.4,0.);pisoq('granilite',PE,UE,-24.9,-4.6,0.);pisoq('ceramica',5.62,8.6,VN,VB,0.);pisoq('ceramica',8.6,UE,VN,-26.4,0.);pisoq('granilite',UW,BU0,VN,VB,0.);pisoq('granilite',-7.,UW,-4.6,VS+.4,0.);pisoq('granilite',UE,15.3,-4.6,-3.6,0.)
pisoq('mez',L1W,PW,VBO,L1S,FF);pisoq('mez',PE,L1E,VN,L1S,FF);pisoq('mez',PW,PE,PS,L1S,FF)
reg('pisos','pisos',['bege','granilite','cerâmica','lajota de 0,30 m','mezanino'],'**cerâmica corrigida em 24/12/2026:** a amostra era tirada em (10,0; −25,6), na granitina, ao sul da divisa de v −26,3; hoje são lajotas de 0,435 m da esfera 8, com as juntas onde a 7, a 8 e a 9 as mostram, e de 0,295 m da 37 no laboratório e no pátio coberto; amostras retificadas das próprias fotos, repetidas; regiões lidas no mapa do chão','medida')
for u_ in np.arange(math.ceil(UW),PE):solo('junta',(u_-.006,u_+.006,-24.9,-4.6),.004,(.5,.43,.33))
for v_ in np.arange(math.ceil(-24.9),-4.6):solo('junta',(UW,PE,v_-.006,v_+.006),.004,(.5,.43,.33))
reg('juntas','juntas do piso central',['1 m'],'espaçamento de cerca de 1 m lido no mapa do chão','estimada')
TAT=(.04,.2,.62)
# 23/12/2026: relida no chão retificado com as poses do ajuste único. Leste-oeste: v −1,36 (13, 14, 15 e 16). Norte-sul: 7,70 em v −1 a −4 (16 e 14), 7,58 a 7,73 no meio (13, 12 e 10), 7,60 e 7,62 em v −23 (10 e 9) e
# 7,45 no hall (1, 3 e 7): uma reta só, a no máximo 0,1 m de cada leitura; antes havia um degrau de 14 cm em v −27,3. As placas de alerta tinham forma e lugar errados (quadrados de 0,65 e 0,9 centrados na linha)
UTAT=lambda v_:7.68+(v_+1.35)*(7.68-7.62)/(-1.35+37.3)  # 24/12/2026: 7,62 no fim norte (hall_conjunto.py: 7,61 nas esferas 1, 3, 6 e 7 com as poses novas; 7,60 e 7,62 na 9 e na 10); o 7,45 era o erro de pose do hall
def faixa_ns(v0,v1,m=.13,h=.012):
    a_,b_=UTAT(v0),UTAT(v1);quad((a_-m,v0,h),(a_+m,v0,h),(b_+m,v1,h),(b_-m,v1,h),TAT);quad((a_-m,v0,0),(a_-m,v0,h),(b_-m,v1,h),(b_-m,v1,0),TAT);quad((a_+m,v0,0),(b_+m,v1,0),(b_+m,v1,h),(a_+m,v0,h),TAT)
faixa_ns(-37.,-1.74)
for b_ in ((-2.13,7.36,-1.49,-1.23),(8.07,15.16,-1.49,-1.23),(6.3,7.28,-23.2,-22.96)):caixa(*b_,0,.012,TAT)
for b_ in ((-2.89,-2.13,-1.47,-.5),(.51,1.21,-1.23,-1.0),(7.36,8.07,-1.74,-1.23),(10.35,11.11,-1.23,-1.),(10.57,10.92,-1.,-.75),(10.35,11.11,-.75,-.5),(15.16,15.39,-1.71,-.5),(7.28,7.72,-23.4,-22.7),(6.05,6.3,-23.64,-22.5)):caixa(*b_,0,.014,TAT)
solo_cx(13.03,13.98,-4.55,-3.68,.002,.006,(.8,.62,.05),'quadrado_amarelo');solo_cx(13.2,13.78,-4.45,-3.83,.006,.008,(.72,.12,.09),'quadrado_vermelho')
# 14/12/2026 (fotoconsistência; cor do tapete no plano do chão pelas esferas 14, 16 e 12, com o banco leste já corrigido): o tapete fica logo ao sul da ponta
# do banco de pastilha (v -4,55), aos pés do extintor. Esfera 14 (3 m), chão retificado: amarelo em u 13,03-13,98 e v -4,60 a -3,68, vermelho em
# u 13,20-13,78 e v -4,45 a -3,83; esfera 16 (5,1 m, só v): amarelo de -4,45 a -3,53; esfera 12 (7,6 m, só u): 12,90-13,56, mas a 12 já tem 0,5 m de
# deslocamento em u na fachada do mezanino. Adotada a 14, com a borda norte na ponta do banco. Na 14 ele aparece de el -30,6 a -42,6; o registro antigo (el -18 a -26) o punha
# 2 m ao sul, em parte sob a parede leste do pátio, onde nenhuma esfera o via. A primeira correção (média das três, u 12,84-13,62) encaixava o tapete
# a oeste do banco errado e ficava 7° fora na sobreposição da 14
reg('tapete_terreo','tapete vermelho e amarelo',[13.03,13.98,-4.55,-3.68],'esferas 14, 16 e 12 (cor no plano do chão, 14/12/2026): logo ao sul da ponta sul do banco leste (v -4,55), aos pés do extintor; medido no chão retificado da 14, v conferido pela 16 (a menos de 0,15 m); na 14, az -94 a -69 e el -30,6 a -42,6 (o registro anterior dizia el -18 a -26, o que o punha 2 m ao sul)','medida')
reg('faixa_tatil','faixa tátil',[7.6,-1.35],'linhas e placas de alerta relidas em 23/12/2026 no chão retificado das esferas 9, 10, 12, 13, 14, 15 e 16; largura 26 cm','medida')
# ===== colunas, pedestais, pilares =====
# 23/12/2026: medidos num ajuste só (patio_conjunto.py: 161 equações, 8 esferas, resíduo 0,16°; C3 em pedestal_c3.py). O lado de 1,70 m nunca tinha sido medido, e a altura do tripé (1,75) foi validada com ele: conta circular
R_COL=.302
for c in ('C1','C2','C3','C4','C5','C6'):
    MPD,HPD=(.415,geo.z_leitura(.17)) if c=='C3' else (.695,geo.z_leitura(.435))
    u,v,_=P[c];cil((u,v,0),(u,v,TOPO_COL),R_COL,COR['colunaR'],20);caixa_tex(u-MPD,u+MPD,v-MPD,v+MPD,0,HPD);ocl(u-.26,u+.26,v-.26,v+.26,0,TOPO_COL);ocl(u-MPD,u+MPD,v-MPD,v+MPD,0,HPD)
    reg(c,'coluna',[round(u,2),round(v,2)],'posição: interseção de azimutes lidos em 12 fotos, erro mediano 0,1°; diâmetro 0,604 ± 0,011 m por 7 esferas (0,593 na C3; era 0,70); topo 8,9 m','medida');reg('ped_'+c,'pedestal',[round(u,2),round(v,2)],{'C3':'lado 0,83 ± 0,02 e altura 0,17 m, menor que os outros: esferas 9 e 10','C2':'nenhuma esfera do térreo vê este pedestal: medidas iguais às da C1, C4, C5 e C6'}.get(c,'lado 1,393 ± 0,008 m e altura 0,437 ± 0,007, no ajuste conjunto de 8 esferas (patio_conjunto.py); **corrige** 1,70 × 0,36, com o lado nunca medido'),'inferida' if c=='C2' else 'medida')
for k,u in(('P1',9.147),('P2',4.149),('P3',-.873)):
    v0_,v1_=-4.02,-3.845;caixa(u-.262,u+.262,v0_,v1_,0,1.05,COR['dado_t']);caixa(u-.262,u+.262,v0_,v1_,1.05,FOR,COR['par']);ocl(u-.262,u+.262,v0_,v1_,0,FOR);reg(k,'pilar',[round(u,2),v0_,v1_],'23/12/2026: esferas 13, 15 e 16 no ajuste conjunto (patio_conjunto.py), resíduo 0,16°: largura 0,524 ± 0,008, profundidade 0,183 ± 0,009 (a do parapeito acima), espaçamento 5,00 e 5,02 m; **corrige** a profundidade de 0,50, que era suposta, e a posição em 0,05 a 0,16 m','medida')
def prisma(pol,o,e1,e2,e3,tt,col):
    "extruda o polígono (a,b) no plano e1,e2, com espessura tt ao longo de e3"
    o,e1,e2,e3=[np.array(x,float) for x in (o,e1,e2,e3)];Pp=[o+a_*e1+b_*e2 for a_,b_ in pol];m_=np.mean(Pp,0)
    for sg_ in (-1,1):
        d_=e3*tt/2*sg_
        for i_ in range(len(Pp)):tri([m_+d_,Pp[i_]+d_,Pp[(i_+1)%len(Pp)]+d_],col)
    for i_ in range(len(Pp)):
        a_,b_=Pp[i_],Pp[(i_+1)%len(Pp)];quad(a_-e3*tt/2,b_-e3*tt/2,b_+e3*tt/2,a_+e3*tt/2,col)
ALETA=[(-.105,.76),(-.1,1.05),(-.06,1.2),(0,1.26),(.07,1.2),(.12,1.05),(.16,.8),(.16,.6),(.14,.47),(.105,.39),(.105,.76)]  # (para fora do parapeito, altura sobre o piso): chapa encostada na face externa, lida nas esferas 13, 45, 47 e 10
# ===== laje, parapeito e guarda-corpo =====
for nm_,(u0,u1,v0,v1) in zip('WES',((L1W,PW,VN,L1S),(PE,L1E,VN,L1S),(PW,PE,PS,L1S))):
    laje('laje_mez_'+nm_,u0,u1,v0,v1,FOR,FF,COR['teto'],'mezanino');ocl(u0,u1,v0,v1,FOR,FF)
reg('laje','laje do mezanino',[FOR,FF],'forro 3,03 m (esfera 13); piso superior 3,20 m (escada, esfera 10)','medida')
VG_=-29.6;ZTS=geo.z_leitura(2.915)  # borda de baixo da testeira do mezanino: viga de borda que desce 14 cm abaixo do forro (23/12/2026; alturas_arestas.py: esferas 9, 10, 12, 13, 15 e 16, 13 leituras nas três faces, 2,90 a 2,95; a 10 a mostra por baixo). Era rente ao forro
PATIO=dict(S=(0,-1),W=(1,0),E=(-1,0),L=(-1,0),N=(0,1),P=(0,-1))
for nm,p0,ea in (('S',(PW,PS),(PE-PW,0)),('W',(PW,-25.7),(0,PS+25.7)),('E',(PE,VG_),(0,PS-VG_)),('N',(PW,-25.7),(3.345,0)),('P',(PW,-27.3),(1.815,0))):
    L=math.hypot(*ea);d_=np.array(ea)/L;nr=np.array([d_[1],-d_[0]]);e_=.105
    # base (FOR a FF) é laje de prioridade 0: cede à laje onde ela existe (até 08/12/2026 a metade de dentro ficava dentro da laje,
    # com a face de baixo no plano da face de baixo dela: 6 066 raios de empate em z 3,0); corpo de FF para cima como antes
    if abs(ea[0])>0:laje('parapeito_'+nm+'_base',p0[0],p0[0]+ea[0],p0[1]-e_,p0[1]+e_,ZTS,FF,COR['par'],'parapeito_'+nm,0);caixa(p0[0],p0[0]+ea[0],p0[1]-e_,p0[1]+e_,FF,FF+PARAP,COR['par']);caixa(p0[0],p0[0]+ea[0],p0[1]-e_-.005,p0[1]+e_+.005,FF+PARAP,FF+PARAP+.03,COR['capa'])
    else:laje('parapeito_'+nm+'_base',p0[0]-e_,p0[0]+e_,p0[1],p0[1]+ea[1],ZTS,FF,COR['par'],'parapeito_'+nm,0);caixa(p0[0]-e_,p0[0]+e_,p0[1],p0[1]+ea[1],FF,FF+PARAP,COR['par']);caixa(p0[0]-e_-.005,p0[0]+e_+.005,p0[1],p0[1]+ea[1],FF+PARAP,FF+PARAP+.03,COR['capa'])
    for z_ in (.97,1.15):cil((p0[0],p0[1],FF+z_),(p0[0]+ea[0],p0[1]+ea[1],FF+z_),.04,COR['tubo'],8)
    n=int(L/1.5)
    ALQ={'S':[(u_,PS) for u_ in np.arange(.39-1.4863*3,PE+.01,1.4863)],'E':[(PE,v_) for v_ in np.arange(.288-1.4881*3,VG_,-1.4881)],'W':[(PW,v_) for v_ in np.arange(.285-1.4993*3,-25.7,-1.4993)]}.get(nm)
    for i in range(n+1 if ALQ is None else len(ALQ)):
        q=(np.array(p0)+d_*i*L/max(n,1)) if ALQ is None else np.array(ALQ[i]);pat=PATIO[nm];prisma(ALETA,(q[0],q[1],FF),(pat[0],pat[1],0),(0,0,1),(d_[0],d_[1],0),.07,COR['azulm'])
    reg('parapeito_'+nm,'parapeito e guarda-corpo',[list(np.round(p0,2)),[round(p0[0]+ea[0],2),round(p0[1]+ea[1],2)]],'plano pelo contorno do piso; parapeito 0,76 m e corrimãos 0,97 e 1,15 m pela esfera 47 de perto, descontada a inclinação; aletas a cada 1,49 m nos três lados (1,499, 1,488 e 1,486), por patio_conjunto13.py (65 rumos de 6 esferas; antes 1,52, 1,525 e 1,49, lidas de frente na 13 e na 12, com até 0,35 m de erro no fim da fila), chapa encostada na face externa, de 0,39 a 1,26 m sobre o piso, nas esferas 13 e 45; substitui 0,72, 1,25 e 1,43 m','medida')
NCO,NCE,VFE,VDG,UDG,NVG=-.64,.73,-23.64,-28.95,-2.5,-37.95  # corredor norte de cima: faces oeste e leste, borda do piso na escada, fim da diagonal, começo dela, grade do fundo
PNO,PNE=-.97,-.62;RBV0,RBV1=-35.51,-33.8;LBU0,LBU1,LBV0,LBV1=-13.33,-1.94,-41.72,-33.97;LNU,LKU,LNV,LCH,LPV=-2.275,-.8,-39.02,-38.01,-35.79  # jamba do vão, recuo e biblioteca
# ===== escada principal com a sustentação das fotos =====
# 23/12/2026: **refeita.** Era um lance reto de 18 espelhos iguais que acabava num patamar plano no nível do piso. As fotos mostram outra coisa: a 43
# vê, olhando para baixo, dez bocéis, um patamar intermediário, mais sete bocéis e um leque de dois degraus que vira 90 graus para o corredor norte; a 10 vê os mesmos
# 10 + 7 bocéis de frente. Ajuste conjunto dos 30 ângulos (17 da 10 e 13 da 43, com 19 espelhos somando a altura do piso): resíduo de 0,07° e 0,18°.
# 10 espelhos de 0,193 (pisos de 0,269), patamar de 0,94 m em z 1,93, 9 espelhos de 0,164 (pisos de 0,271), os dois últimos no leque. O trecho plano do
# intradorso (z 1,78, de u 2,38 a 3,0) é a laje desse patamar: já estava lido e eu não tinha ligado as duas coisas
ZL_=geo.z_leitura;ES1,ES2=.1926,(geo.FF-1.926)/9;NOS=[(EU0-i*.2695,(i+1)*ES1) for i in range(10)];U11=NOS[-1][0]-.937;NOS+=[(U11-i*.271,1.926+(i+1)*ES2) for i in range(7)]
ELQ=NOS[-1][0];EPO=-.77;EPI=-.6;EVN,EVS=EV-EW/2,EV+EW/2;EB_=.17;ZLQ,ZLQ2=NOS[-1][1],NOS[-1][1]+ES2;ZTP=4.31  # borda do leque; faces do parapeito oeste; faces de dentro das bandas; níveis do leque; topo do parapeito do patamar
SPT=[(5.55,0.),(3.2,1.72),(3.,1.78),(2.38,1.78),(ELQ,2.73),(EPO,2.73)]  # intradorso (u,z do modelo): esferas 13, 12 e 16 retificadas no plano da banda sul (v −22,27)
def SUB(u):return float(np.interp(u,[p[0] for p in SPT][::-1],[p[1] for p in SPT][::-1]))
EF0,EF1=1.,5.72;TOPB=lambda u:float(np.interp(u,[EF0,EF1],[ZTP,1.04]))  # topo da banda: reto entre o patamar e o pé (13, 12 e 16; pé a 1,03 na 10)
BOCE=(.45,.38,.28);FXE=(.07,.06,.05)
for i,(u1,z1_) in enumerate(NOS[:16]):
    u0=NOS[i+1][0];esp_=ES1 if i<10 else ES2;zb_=0. if i<2 else max(SUB(u0),SUB(u1))+.01
    if zb_>z1_-esp_:quad((u1,EVN,ZL_(z1_-esp_)),(u1,EVS,ZL_(z1_-esp_)),(u1,EVS,ZL_(zb_)),(u1,EVN,ZL_(zb_)),COR['esc'])  # pé do espelho, até o piso de baixo: a laje inclinada passa por trás
    caixa_menos(u0,u1,EVN,EVS,ZL_(zb_),ZL_(z1_),COR['esc'],(u1-.03,u1,EVN,EVS,ZL_(z1_-.02),ZL_(z1_+.004)));caixa(u1-.03,u1,EVN,EVS,ZL_(z1_-.02),ZL_(z1_+.004),BOCE)
    quad(*[(a_,b_,ZL_(z1_+.003)) for a_,b_ in ((u1-.085,EVN+.08),(u1-.035,EVN+.08),(u1-.035,EVS-.08),(u1-.085,EVS-.08))],FXE)
# leque: corpo até o nível de baixo; em cima dele a cunha do segundo degrau, com o bocel na diagonal que a 43 vê de (0,63; −23,56) a (−0,52; −22,55)
caixa(EPO,ELQ,EVN-EB_,EVS+EB_,ZL_(2.73),ZL_(ZLQ),COR['par']);ocl(EPO,ELQ,EVN-EB_,EVS+EB_,ZL_(2.73),FF)
quad(*[(a_,b_,ZL_(ZLQ+.002)) for a_,b_ in ((EPI,EVN),(ELQ,EVN),(ELQ,EVS),(EPI,EVS))],COR['esc'])
LQD=((.7,VFE),(EPI,EVS-.03))
for a_,b_,c_ in ((EPI,VFE,COR['esc']),):tri([(a_,b_,ZL_(ZLQ2)),(*LQD[0],ZL_(ZLQ2)),(*LQD[1],ZL_(ZLQ2))],c_)
quad((*LQD[0],ZL_(ZLQ)),(*LQD[1],ZL_(ZLQ)),(*LQD[1],ZL_(ZLQ2)),(*LQD[0],ZL_(ZLQ2)),COR['esc'])
nl_=np.array([-(LQD[1][1]-LQD[0][1]),LQD[1][0]-LQD[0][0]]);nl_=nl_/np.linalg.norm(nl_);nl_=nl_ if nl_@np.array([EPI-.7,VFE-EVS])>0 else -nl_
fx_=lambda t,d:(*(np.array(LQD[0])*(1-t)+np.array(LQD[1])*t+nl_*d),ZL_(ZLQ2+.003))
quad(fx_(.06,.035),fx_(.94,.035),fx_(.9,.085),fx_(.1,.085),FXE)
u1=ELQ;quad(*[(a_,b_,ZL_(ZLQ+.005)) for a_,b_ in ((u1-.085,EVN+.08),(u1-.035,EVN+.08),(u1-.035,EVS-.08),(u1-.085,EVS-.08))],FXE)
quad(*[(a_,b_,FF+.004) for a_,b_ in ((NCO+.05,VFE-.085),(NCE-.05,VFE-.085),(NCE-.05,VFE-.035),(NCO+.05,VFE-.035))],FXE);quad(*[(a_,b_,FF+.006) for a_,b_ in ((-.55,-24.07),(.69,-24.07),(.69,-23.81),(-.55,-23.81))],TAT)  # friso e piso tátil azul na borda (43 e 41)
# bandas laterais: a sul segue sobre o patamar até o parapeito oeste; a norte morre no parapeito leste do corredor
UST=[EF1,SPT[0][0],3.2,3.,2.38,EF0,ELQ]
for vv0,vv1,fora in ((EVN-EB_,EVN,-1),(EVS,EVS+EB_,1)):
    for a_,b_ in zip(UST,UST[1:]):
        for vv in (vv0,vv1):quad((a_,vv,ZL_(SUB(a_))),(b_,vv,ZL_(SUB(b_))),(b_,vv,ZL_(TOPB(b_))),(a_,vv,ZL_(TOPB(a_))),COR['par'])
        quad((a_,vv0,ZL_(TOPB(a_))),(b_,vv0,ZL_(TOPB(b_))),(b_,vv1,ZL_(TOPB(b_))),(a_,vv1,ZL_(TOPB(a_))),COR['capa']);quad((a_,vv0,ZL_(SUB(a_))),(b_,vv0,ZL_(SUB(b_))),(b_,vv1,ZL_(SUB(b_))),(a_,vv1,ZL_(SUB(a_))),COR['par'])
    quad((EF1,vv0,0),(EF1,vv0,ZL_(TOPB(EF1))),(EF1,vv1,ZL_(TOPB(EF1))),(EF1,vv1,0),COR['par'])
    vm=(vv0+vv1)/2;dentro=vm-fora*(EB_/2+.05);ui_=EPO+EB_/2 if fora>0 else NCE+EB_/2
    for h_ in (.21,.39):cil((EF1,vm,ZL_(TOPB(EF1)+h_)),(EF0,vm,ZL_(ZTP+h_)),.03,COR['tubo'],7);cil((EF0,vm,ZL_(ZTP+h_)),(ui_,vm,ZL_(ZTP+h_)),.035,COR['tubo'],7)
    for q in (.99,2.12,3.28,4.52,5.69):prisma(ALETA,(q,vm,ZL_(TOPB(q)-.76)),(0,fora,0),(0,0,1),(1,0,0),.07,COR['azulm'])  # 13, 12, 16 e 48
    zc_=ZL_(TOPB(EF1)-.19);cil((EU0+.22,vm,.74),(EU0+.22,dentro,.74),.03,COR['azulm'],7);cil((EU0+.22,dentro,.74),(EF1,dentro,zc_),.03,COR['azulm'],7);cil((EF1,dentro,zc_),(EF0,dentro,ZL_(ZTP-.18)),.03,COR['azulm'],7)
    uc_=EPI+.05 if fora>0 else NCE-.05;cil((EF0,dentro,ZL_(ZTP-.18)),(uc_,dentro,ZL_(ZTP-.18)),.03,COR['azulm'],7);cil((uc_,dentro,ZL_(ZTP-.18)),(uc_,VB-.15,ZL_(ZTP-.18)),.03,COR['azulm'],7)  # corrimão azul contorna o leque e vai até a quina da parede (43 e 41)
for a_,b_ in zip(UST[1:],UST[2:]):quad((a_,EVN,ZL_(SUB(a_))),(b_,EVN,ZL_(SUB(b_))),(b_,EVS,ZL_(SUB(b_))),(a_,EVS,ZL_(SUB(a_))),COR['teto'])
for a_,b_ in zip(UST,UST[1:]):ocl(b_,a_,EVN-EB_,EVS+EB_,ZL_(SUB(a_)),ZL_(TOPB(b_)))
reg('escada','escada principal',[[round(EU0,2),EV],[round(ELQ,2),EV]],'**23/12/2026, refeita:** 19 espelhos (10 de 0,193 e 9 de 0,164), patamar intermediário de 0,94 m em z 1,93 e leque de dois degraus que vira para o corredor norte; 30 bocéis em duas esferas (10 e 43), resíduo de 0,07° e 0,18°; largura livre 1,17 m, faces de dentro em v −22,445 e −23,615 na 10 e na 43; bandas, intradorso e aletas nas esferas 13, 12 e 16 retificadas no plano da banda','medida')
PIL=[(-.77,-.42,EVS+EB_-.38,EVS+EB_),(.41,.79,EVS+EB_-.38,EVS+EB_),(-.77,-.42,EVN-EB_,EVN-EB_+.38),(.41,.79,EVN-EB_,EVN-EB_+.38)]
for i,(a_,b_,c_,d_) in enumerate(PIL):
    caixa(a_,b_,c_,d_,0,ZL_(2.73),COR['par']);ocl(a_,b_,c_,d_,0,ZL_(2.73));reg(f'pilar_esc{i+1}','pilar de sustentação da escada',[a_,b_,c_,d_],'esferas 13, 12 e 16 no plano da banda sul: frentes de u −0,77 a −0,42 e de 0,41 a 0,79, rentes às pontas do patamar; a fileira norte cai sob a banda norte; profundidade de 0,38 m da leitura antiga','medida')
caixa(2.96,3.2,EVN-EB_,EVS+EB_,0,ZL_(1.72),COR['par']);ocl(2.96,3.2,EVN-EB_,EVS+EB_,0,ZL_(1.72))
reg('parede_esc','parede transversal sob a escada',[2.96,3.2,EVN-EB_,EVS+EB_],'esferas 13 (2,96 a 3,20) e 12 (de lado, da banda sul à norte), sob a borda do patamar intermediário','medida')
# parapeitos do patamar: sul (continua a banda), oeste (até a jamba do vão) e leste (da banda norte à parede do bloco); aletas do lado de fora
for a_,b_,c_,d_,zb_ in ((EPO,ELQ,EVS,EVS+EB_,ZLQ),(EPO,EPI,EVN-EB_,EVS,ZLQ),(EPO,EPI,VB,EVN-EB_,geo.FF-.2),(NCE,NCE+EB_,VB,EVN-EB_,geo.FF-.2),(NCE,ELQ,EVN-EB_,EVN,ZLQ)):
    caixa(a_,b_,c_,d_,ZL_(zb_),ZL_(ZTP)-.03,COR['par']);caixa(a_,b_,c_,d_,ZL_(ZTP)-.03,ZL_(ZTP),COR['capa']);ocl(a_,b_,c_,d_,ZL_(zb_),ZL_(ZTP))
for h_ in (.21,.39):
    cil((EPO+EB_/2,EVS+EB_/2,ZL_(ZTP+h_)),(EPO+EB_/2,VB,ZL_(ZTP+h_)),.035,COR['tubo'],7);cil((NCE+EB_/2,EVN-EB_/2,ZL_(ZTP+h_)),(NCE+EB_/2,VB,ZL_(ZTP+h_)),.035,COR['tubo'],7)
r2_=math.sqrt(.5);prisma(ALETA,(EPO+EB_/2,EVS+EB_/2,ZL_(ZTP-.76)),(-r2_,r2_,0),(0,0,1),(r2_,r2_,0),.07,COR['azulm'])
for u_,v_,sg_ in ((EPO+EB_/2,-23.85,-1),(EPO+EB_/2,-25.05,-1),(NCE+EB_/2,-23.85,1),(NCE+EB_/2,-25.0,1)):prisma(ALETA,(u_,v_,ZL_(ZTP-.76)),(sg_,0,0),(0,0,1),(0,1,0),.07,COR['azulm'])  # 43 e 41
laje('laje_patamar',NCO,NCE,VB,VFE,FOR,FF,COR['teto'],'mezanino')
reg('viga_patamar','leque e parapeitos do alto da escada',[EPO,ELQ,EVN-EB_,EVS+EB_,ZTP],'**23/12/2026:** o corpo tem 1,56 m de leste a oeste (u −0,77 a 0,79) nas esferas 13, 12, 15, 47, 48 e 16; ia até −1,6. Fundo em 2,73 m; parapeitos com topo em 4,31 (4,29 a 4,33), 0,17 m de espessura; face de dentro do oeste em −0,60 na 43','medida')
# ===== bloco norte: parede com portal, passagem, faixa azul e pano de vidro =====
VG=-29.6;TB=geo.z_leitura(6.35);PU0,PU1,PZ=5.74,8.48,2.88;ZCB=geo.z_leitura(6.07);ZPA=geo.z_leitura(6.54)  # portal, 23/12/2026: 5,73/5,77/5,75 a 8,50/8,52/8,45 e verga em 2,97 m (2,88 de leitura, no plano do forro da passagem) nas esferas 13, 12 e 10, com a parede em v −25,55. Era 6,34 a 8,2 e verga 2,68
ZFC,ZVG,ZVL,ZPV=(geo.z_leitura(z_) for z_ in (3.27,2.92,2.85,3.09))  # 24/12/2026, em metros do modelo (esferas 7, 8, 9 e 10 com as poses do ajuste do hall): forro do corredor norte 3,25 a 3,29; fundo das vigas 2,88 a 2,94; verga da abertura leste 2,80 a 2,90; forro de PVC 3,08 a 3,11. O forro estava em 2,97, a cota da verga do portal
caixa(BU0,PU0,VB-.2,VB,0,1.05,COR['par']);caixa(BU0,NCE,VB-.2,VB,1.05,FF-.2,COR['par']);caixa(NCE,PU0,VB-.2,VB,1.05,FF,COR['par']);caixa(NCE,PU0,VB-.2,VB,FF,TB,COR['par']);caixa(PU0,BU1,VB-.2,VB,PZ,TB,COR['par'])
caixa(PU1,BU1,-27.1,VB,0,1.05,COR['par']);caixa(PU1,BU1,-27.1,VB-.2,1.05,ZPA,COR['par']);caixa(PU1,BU1,VG,-27.1,ZVL,ZPA,COR['par']);ocl(PU1,BU1,VG,-27.1,ZVL,ZPA);caixa(PU1,BU1,VB-.2,VB,1.05,PZ,COR['par']);caixa(BU0-.2,BU0,VG,VB,0,FF-.2,COR['par']);caixa_sem_face(NCE,PU1,VG,VB-.2,TB,TB+.05,COR['teto'],('u1',))  # etapa 2: as paredes de u −0,9 a NCE param em FF−0,2, sob as lajes da passagem norte e do mezanino norte; até 08/12/2026 subiam até FF, com o topo no plano do piso (parte dos 50 574 raios de empate em z 3,37)
ocl(BU0,PU0,VB-.2,VB,0,FF);ocl(NCE,PU0,VB-.2,VB,FF,TB);ocl(PU0,BU1,VB-.2,VB,PZ,TB);ocl(PU1,BU1,-27.1,VB,0,TB);ocl(BU0-.2,BU0,VG,VB,0,FF)
reg('bloco_norte','bloco norte',[[PNO,VB],[BU1,VB]],'**23/12/2026: a face sul vai de v −24,9 para −25,55.** Quatro medidas: paralaxe das janelas e quinas entre seis esferas (13, 47, 15, 48, 16 e 46: −25,66 ± 0,09), contato com o chão na 10 (−25,4) e na 9 (−25,6) e fim da parede do corredor de cima na 41 (−25,54). Quina leste em u 8,64 (8,55 a 8,75 em seis fotos)','medida')
reg('portal_N','portal do bloco norte',[PU0,PU1,PZ],'esferas 13, 12 e 10 retificadas no plano da parede: o portal tem a largura toda da passagem e a verga fica no plano do forro','medida')
# passagem atrás do portal: parede oeste com quadro e janela, lida pelo contato com o piso
VP=-28.1;UP=PU0  # 24/12/2026: a parede oeste é uma só, em 5,74, do portal ao hall (pé em 5,77 na 9, 5,78 na 10 e 5,78 na 7); era 5,62
caixa(UP-.27,UP,VP,VB-.2,0,ZFC+.05,COR['par']);ocl(UP-.27,UP,VP,VB-.2,0,.001)
caixa(UP,UP+.006,VP,VB-.2,0,.96,(.62,.63,.64));caixa(UP,UP+.005,VP,VB-.2,.96,ZFC,COR['par'])
caixa(UP,UP+.012,-26.04,-25.8,1.7,1.8,(.2,.62,.3))
reg('passagem_O','parede oeste da passagem atrás do portal',[UP,VP,VB-.2],'**24/12/2026: parede em 5,74, não 5,62; mural em \'mural_rog\'.** **deixa de ser foto.** Elevação a 120 px/m da esfera 10 no plano u=5,625 (contato com o piso em az 125, el −19,5 e az 140, el −15): barra cinza até 0,95 m, mural azul com moldura de madeira de v −28,1 a −26,52 e de 1,19 a 2,32 m, placa de saída a 1,75 m; letreiro ROGACIONISTA acima do mural, cortado pela borda da foto, não modelado','medida')
# faixa azul ondulada que coroa o bloco
FU0,FU1,FV,FZ0,FZ1=-1.69,9.28,-24.8,geo.z_leitura(6.58),geo.z_leitura(7.43);nf=int((FU1-FU0)/.25);FNO,FNL=-28.9,-29.54  # 23/12/2026: mesmos rumos e elevações, relidos com a parede em −25,55 (topo da parede 6,50 a 6,58 em seis esferas). O beiral saiu do cruzamento da quina sudeste entre a 13 e a 44: 0,75 m ao sul e 0,65 a leste, não os 0,5 m supostos; com ele a borda de baixo da faixa dá 6,60 e 6,56 (13 e 12) e fica no nível do forro. A faixa dobra as duas quinas e segue para o norte: a leste até −29,5 (44), a oeste até perto de −28,9 (45, 48 e 43)
# 14/12/2026 (bloco de pontos da nuvem nas janelas e elevação retificada no plano v=-24,9 pelas esferas 13 e 12, a 11,2 e 16 m): a parede branca da frente
# sobe até 6,18/6,22 (L de 85 para 45 na passagem para o forro do beiral), não até o forro das salas (TB, então 5,85); em 23/12/2026 o forro do bloco norte subiu a 6,35 m: parede leste do corredor 6,355 (41) e 6,37 (39), oeste 6,39 e ponta norte 6,40 (39), biblioteca 6,28 a 6,35 (40 e 42); a faixa azul começa em 6,58/6,60 no
# plano da parede, o que, com a faixa 0,5 m à frente (FV), dá 6,36/6,42 nela (adotado 6,39); o topo, 7,44/7,40 no plano, dá 7,19 nas duas (mantido 7,1).
# Antes a faixa ia de 5,8 a 7,1 (el 20,7 a 26,5 na esfera 13: os 20,7° são a borda de cima da parede, 21,7° pelo referencial de nível, não a da faixa, 23,3°)
caixa(NCE,BU1,VB-.2,VB,TB,ZPA,COR['par']);caixa(PNE,NCE,VB-.2,VB,ZCB,ZPA,COR['par']);ocl(NCE,BU1,VB-.2,VB,TB,ZPA);ocl(PNE,NCE,VB-.2,VB,ZCB,ZPA)  # parede alta da frente, acima do forro das salas
for i in range(nf):
    a_=max(FU0+(FU1-FU0)*i/nf,FU0+.04);b_=min(FU0+(FU1-FU0)*(i+1)/nf,FU1-.04);c_=(.02,.42,.7) if i%2 else (.02,.36,.62);quad((a_,FV,FZ0),(b_,FV,FZ0),(b_,FV,FZ1),(a_,FV,FZ1),c_)
CB_,CF_=(.3,.32,.34),(.02,.36,.62)
caixa(FU0,FU1,VB,FV-.02,ZPA-.04,ZPA,CB_);caixa(FU0,PNO,FNO,VB,ZPA-.04,ZPA,CB_);caixa_sem_face(BU1,FU1,FNL,VB,ZPA-.04,ZPA,CB_,('u0',));caixa(FU0,FU1,FV-.02,FV-.004,ZPA-.04,FZ0,CB_)
for u_,v0_,sg_ in ((FU0,FNO,1),(FU1,FNL,-1)):  # abas laterais onduladas e a ponta norte delas
    n_=int((FV-v0_)/.25)
    for i in range(n_):
        a_=v0_+(FV-v0_)*i/n_;b_=v0_+(FV-v0_)*(i+1)/n_;quad((u_,a_,FZ0),(u_,b_,FZ0),(u_,b_,FZ1),(u_,a_,FZ1),(.02,.42,.7) if i%2 else CF_)
    caixa(min(u_,u_+sg_*.6),max(u_,u_+sg_*.6),v0_-.02,v0_,ZPA,FZ1,CF_)
    caixa(min(u_+sg_*.004,u_+sg_*.02),max(u_+sg_*.004,u_+sg_*.02),v0_,FV-.02,ZPA,FZ0+.02,CB_)  # fecha a fresta entre o forro do beiral e a faixa
caixa(FU0,FU1,FNO,FV,FZ1,FZ1+.03,CF_);caixa(PNO,FU1,FNL,FNO,FZ1,FZ1+.03,CF_)
ocl(FU0,FU1,FV-.02,FV,FZ0,FZ1)  # forro do beiral no topo da parede e aba escura até a faixa (14/12/2026)
reg('faixa_azul','faixa azul ondulada',[FU0,FU1,FZ0,FZ1],'esfera 13: az -118,3 a -65,6; alturas pela elevação retificada das esferas 13 e 12 no plano v=-24,9 (14/12/2026): base em 6,58/6,60 no plano, 6,39 na faixa; parede branca até 6,2 e forro do beiral entre as duas; recuo de 50 cm estimado','medida')
# pano de vidro ao norte, viga e fundo da entrada. 23/12/2026: **o pano oeste (u −7,15 a −0,7), estimado, saiu:** em 45, 47, 48, 13 e 43 o que há ali é o poço aberto, com o bloco da janela e o teto azul translúcido (ver adiante)
ZV0,ZV1=3.5,geo.z_leitura(7.5)
# fechamento norte, 23/12/2026: a chapa bege não termina reta em 8,1 (o que era leitura do sul). Nas esferas 13, 15, 16, 44, 45, 46, 47 e 48 ela acaba em
# 8,47 (mediana de sete leituras) nas pontas, com céu embaixo, e desce em trapézio a 7,5 no meio, onde encosta na travessa azul do vidro (44 e 46).
# Cantos lidos no plano v −29,6; o ajuste com plano livre dá v −30,46 ± 0,06 (trapezio.py), a mesma escala horizontal de 1,02 do pátio, não aplicada
ZHN,ZBT=geo.z_leitura(8.47),geo.z_leitura(7.5);zBN=lambda u:float(np.interp(u,(-4.2,-2.2,10.7,12.6),(ZHN,ZBT,ZBT,ZHN)))
for u0_,u1_,nm,es in ((BU1,12.5,'vidro_N_leste',[10,13,12]),):
    sup(nm,(u0_,VG,ZV0),(u1_-u0_,0,0),(0,0,ZV1-ZV0),70,es,'esfera 10: base el 17°, montantes a cada 0,8 m de altura e 1,2 m de largura; esfera 13: az -70 a -64,6, el 5 a 19; imagem real','medida' if u0_>0 else 'estimada')
    caixa_sem_face(u0_,u1_,VG,VG+.25,3.,ZV0,(.76,.68,.62),('u0',) if u0_==BU1 else ('u1',));corte(u0_,u1_,VG,VG+.25,3.,ZV0,'viga_'+nm)
reg('viga_N','viga sob o vidro',[3.,ZV0],'esfera 10: el 11° a 17°; 6,5 m de distância','medida')
th=lambda azm:math.radians(FOTOS[13]['h']+azm-AX)
def u_em(azm):
    s=FOTOS[13];return float(s['c'][0]+(VB-s['c'][1])/math.tan(th(azm)))
ZJ=lambda z:geo.z_leitura(z)
JAN=[('jan_N1',1.26,4.07,ZJ(4.69),ZJ(5.83),'seis esferas (13, 12, 16, 46, 10 e 48) retificadas em v −25,55: caixilho de u 1,21 a 4,12 e z 4,64 a 5,88'),('jan_N2',5.19,7.98,ZJ(4.69),ZJ(5.83),'como a jan_N1: 5,14 a 8,03'),
     ('jan_N0',.83,2.86,ZJ(1.15),ZJ(2.35),'esferas 13 (borda oeste 0,80), 10 (0,76 e 2,92) e 48 (2,9), z 1,10 a 2,40; antes ia até 4,14'),('jan_N00',3.48,5.48,ZJ(1.15),ZJ(2.35),'esferas 10 (3,43 e 5,54), 13, 12 e 16 (5,50 a 5,57)')]
for nm,a0,a1,z0,z1,ev in JAN:
    sup(nm,(a0,VB+.012,z0),(a1-a0,0,0),(0,0,z1-z0),130,[13,10,43,12,16,15],ev)
    for (p,q,r,s_) in ((a0-.05,a0,z0-.05,z1+.05),(a1,a1+.05,z0-.05,z1+.05),(a0,a1,z0-.05,z0),(a0,a1,z1,z1+.05)):caixa(p,q,VB,VB+.05,r,s_,COR['azul'])
    caixilho('v',VB,1,a0,a1,z0,z1,4,.04,COR['azul'],d=.03,zm=ZJ(5.58) if z0>4 else z0+(z1-z0)*.62)
    if z0>4:cxl('v',VB,1,a0,a1,.03,.08,ZJ(5.115),ZJ(5.145),COR['azul'])  # 14/12/2026: segunda travessa das janelas do mezanino (4,87-4,91 nas esferas 13 e 12); o modelo antigo a tomava pela do meio
ZTEL_=7.15
def cerca(p0,p1,z0,z1,passo=.14,col=None,mont=None):
    col=col or (.05,.36,.68);p0=np.array(p0,float);p1=np.array(p1,float);L=np.linalg.norm(p1-p0);n=int(L/passo)
    for k in range(n+1):
        q=p0+(p1-p0)*k/max(n,1);cil((*q,z0),(*q,z1),.011,col,4)
    for z_ in (z0+.03,z1-.03):cil((*p0,z_),(*p1,z_),.025,col,4)
    if mont:
        for k in range(int(L/mont)+1):
            q=p0+(p1-p0)*k*mont/L;caixa(q[0]-.05,q[0]+.05,q[1]-.05,q[1]+.05,z0,z1+.05,col)
# ===== segunda escada: dois lances em U, vão a leste =====
E2U,E2V0,E2V1,E2T,E2F=15.75,-1.78,VS,.225,19.4;E2H=.178;UV=15.7  # esfera 14: pé em el -32°, lados em az 1,2 (v −1,73) e 34, degrau superior no horizonte; esfera 46: lance de cima, janela e grade
# 23/12/2026, **lance de cima, grade e janela refeitos pela 46**, conferidos pela 14. Nove filetes claros, um por espelho, em el −45,51 a −39,79: borda do piso de cima em u 15,885 ± 0,003, pisos de
# 0,259 ± 0,001 e 9 espelhos de 0,175 m (resíduo 0,05°); o último pé cai em u 17,96, e o lance de baixo, pela 14, chega ao patamar em 18,00. Vão de v −3,13 a −1,84. Pé do parapeito (el −32,55): u 19,41;
# topo dele a 2,74 (46) e 2,76 m (14)
E2V2,E2Z,E2U2,E2U3=-3.13,1.78,15.885,17.96;E2VS=-1.86;ZPB0,ZPB1=geo.z_leitura(4.42),geo.z_leitura(2.75);E2RT,E2RH=(E2U3-E2U2)/8,(FF-E2Z)/9
for i in range(10):
    caixa_menos(E2U+i*E2T,E2U+(i+1)*E2T,E2V0,E2V1,0,(i+1)*E2H,COR['esc'],(E2U+i*E2T,E2U+i*E2T+.03,E2V0,E2V1,(i+1)*E2H-.02,(i+1)*E2H+.004));caixa(E2U+i*E2T,E2U+i*E2T+.03,E2V0,E2V1,(i+1)*E2H-.02,(i+1)*E2H+.004,(.42,.37,.25))  # 10/12/2026 (empates depois da etapa 3): o degrau cede o volume do bocel (500 raios)
caixa(E2U+10*E2T,E2F,E2V2,E2V1,0,E2Z,COR['esc']);caixa(E2U3,E2U+10*E2T,E2V2,E2VS,0,E2Z,COR['esc'])
for i in range(9):
    u1=E2U3-i*E2RT;zt_=E2Z+(i+1)*E2RH
    if i<8:caixa_menos(u1-E2RT,u1,E2V2,E2VS,E2Z+i*E2RH-.1,zt_,COR['esc'],(u1-.03,u1,E2V2,E2VS,zt_-.02,zt_+.004))
    caixa(u1-.03,u1,E2V2,E2VS,zt_-.02,zt_+.004,(.42,.37,.25))
quad((E2U3,E2V2,E2Z-.1),(E2U2,E2V2,FF-E2RH-.1),(E2U2,E2VS,FF-E2RH-.1),(E2U3,E2VS,E2Z-.1),COR['teto'])
# paredes inclinadas dos dois lados do lance: ao sul divide os lances e acaba no patamar; ao norte segue até o parapeito do patamar e desce ao chão (é a parede da saída)
prisma([(UV,0),(UV,ZPB0),(E2U3-.08,ZPB1),(E2U3-.08,0)],(0,(E2VS-1.78)/2,0),(1,0,0),(0,0,1),(0,1,0),-1.78-E2VS,COR['par'])
prisma([(15.68,0),(15.68,ZPB0),(E2U3,ZPB1),(E2F,ZPB1),(E2F,0)],(0,(E2V2-3.41)/2,0),(1,0,0),(0,0,1),(0,1,0),3.41+E2V2,COR['par'])
caixa(E2F-.02,E2F+.2,E2V2-.28,VS,ZPB1,ZPB1+.03,COR['capa'])
# parede sul da escada e pé da parede leste: lâminas (modelo celular, etapa 1), porque a face v = E2V1 + 0,18 = −0,27 é o lado
# da Sala 05 (S_15, u 15,7 a 19,58), que registra nela o seu acabamento; antes a sala colava uma pele coplanar com essas faces
lamina('v',E2V1,E2V1+.18,UV,E2F,0,ZTEL_,COR['par'],'escada_E2');lamina('v',E2V2,E2V1+.18,E2F,E2F+.18,0,ZPB1,COR['par'],'escada_E2')
# trecho de cima da parede leste da escada desde v −4,17, a face sul da parede norte (até 08/12/2026 começava em −4,10, o fim antigo
# da M_E12, e deixava um bolso de 7 cm entre as duas paredes depois que a sala passou a terminar em −4,35)
# (23/12/2026: saíram a verga e o alto da parede leste em u 19,4: ali o vão é aberto até a segunda pele)
ocl(UV,E2U3,E2VS,-1.78,0,2.6);ocl(UV,E2F,E2V1,E2V1+.18,0,ZTEL_)
lamina('v',-4.35,-4.17,L1E,E2F,0,ZTEL_,COR['par'],'escada_E2');ocl(L1E,E2F,-4.35,-4.17,0,ZTEL_);laje('laje_E2_patamar',15.55,E2U2,-4.1,VS,FF-.2,FF,COR['teto'],'escada_E2');pisoq('mez',15.55,E2U2,-4.1,E2V0,FF);laje('laje_E2_fundo',UE,16.,E2V0,E2V1,FF-.2,FF,COR['teto'],'escada_E2')  # lâmina: a face v = −4,35 é o lado da M_E12, que termina nela
# 13/12/2026 (frestas vistas de dentro): a parede sul do corredor de cima termina em u 15,55 (v −0,25 a −0,07) e a parede sul da
# escada começa em UV = 15,7 (v −0,45 a −0,27): no canto ficava um poço de 15 × 20 cm, da laje do patamar (FF) à faixa do telhado
# (7,28), aberto para o céu entre a tampa da escada (7,2) e a faixa; as esferas 46 e 13 e 7 pontos de dentro viam o fundo por ali,
# entre o tubo vermelho e a faixa azul (frestas.py, 4,8 a 9,6 cm). Na esfera 46 (sobreposição) atrás dos tubos é parede contínua.
# Fechado com parede de FF para cima; a face v −0,45 de 7,15 a 7,2 fica de fora (é a ponta da tampa da escada, no mesmo plano).
# Abaixo de FF o plano v −0,45 já é a parede do térreo (qo, até 3,0) e a lateral da laje do patamar (3,0 a FF): a primeira versão
# (cel59) descia a parede ao chão e empatava com as duas (212 raios das esferas 14, 16, 43 e 45), além de cobrir a parede de −0,27
caixa(15.55,UV,E2V1,E2V1+.18,FF,TOPO_L1,COR['par'])  # 23/12/2026: térreo e andar de cima no mesmo plano (v −0,31); antes havia aqui um ressalto de 20 cm
caixa(15.55,22.1,-4.1,VS,ZTEL_,ZTEL_+.05,(.42,.4,.35));caixa(15.73,22.1,-4.17,-4.1,ZTEL_,ZTEL_+.05,(.42,.4,.35))  # tampa da escada até a parede
# norte (v −4,17); a faixa −4,17 a −4,10 começa em u 15,73, depois do pano do corredor leste (lâmina u 15,55 a 15,73 até v −4,10 e z
# 7,28), senão as duas pontas ficam coplanares em u 15,55 (2 raios de empate na esfera 46); até 08/12/2026 a tampa começava em −4,10
# Face sul da ala leste de cima a leste da escada (u 19,58 a 22,05), fora da M_E12. Até 08/12/2026 era a lateral da própria sala, de
# −4,10 a −3,98 (fim do plano do corredor mais 0,12), com laje e forro até −4,10. Quando a sala passou a terminar em −4,35 (a parede
# norte da escada entrava nela), essa face recuou para −4,23 e abriu uma fresta de 0,18 m entre a escada e a fachada (achado pela
# classificação div2 × cel12). O exterior está congelado: estas peças devolvem a face de fora a −3,98, com as mesmas cores e cotas
# de antes (faixas de rodapé, dado e parede, que eram da sala), e a laje e o forro até −4,10. A face de −4,35 é da M_E12, que registra
# nela o acabamento. Valores herdados, não medidos (inferida).
lamina('v',-4.35,-4.17,E2F,E2F+.18,FF,FF+3.1,COR['par'],'fachada_L');lamina('v',-4.35,-4.10,E2F+.18,22.05,FF,FF+3.1,COR['par'],'fachada_L')
for z_0,z_1,col in ((0,.08,(.2,.18,.16)),(.08,1.37,(.82,.8,.72)),(1.37,3.1,(.88,.88,.85))):lamina('v',-4.10,-3.98,E2F+.18,21.93,FF+z_0,FF+z_1,col,'fachada_L')  # RODA, TAz, TPar
for u0_,v1_ in ((E2F,-4.17),(E2F+.18,-4.10)):caixa(u0_,E2F+.18 if v1_==-4.17 else 21.93,-4.35,v1_,FF-.14,FF,COR['teto']);caixa(u0_,E2F+.18 if v1_==-4.17 else 21.93,-4.35,v1_,FF+3.1,FF+3.18,(.83,.85,.83))
reg('verso_janelas_oeste','lado de fora das janelas das salas que dão para o corredor oeste',['tampa 1 cm por fora do painel "vista pela janela"',[.17,.23,.35]],'esferas 26 e 28: vidro escuro atrás de caixilho branco e grade; VJO é a mediana de 4 recortes (2 por esfera; medianas de 0,10 a 0,26 em R, 0,18 a 0,34 em G, 0,28 a 0,49 em B); a esfera 53, de raspão, vê os vidros de cima claros (reflexo, 0,37 a 0,68), o que uma cor fosca não reproduz; caixilho e grade de fora não modelados','estimada')
reg('verso_janelas','lado de fora das outras janelas das salas (leste e laterais)',['vidro neutro escuro 1 cm por fora do painel "vista pela janela"',[.16,.19,.21]],'nenhuma foto mostra estas janelas por fora; a cor não é observada; existe para que, de fora, não se veja a foto espelhada','suposta')
reg('fachada_sul_ME12','face sul da ala leste de cima a leste da escada',[[E2F,-4.35],[22.05,-3.98]],'face de fora mantida em v −3,98 (exterior congelado), como era a lateral da M_E12 até 08/12/2026; a sala termina em −4,35','inferida')
# janela: é a da segunda pele. Na 46 os caibros do teto (z 7,15) caem a 3,03, 5,8 e 8,5 m, o último no plano da pele; nele a janela vai de v −4,02 a −0,01 com topo a 6,80,
# dentro do vão que a chapa já tinha (−4,46 a 0,10). Antes havia em u 19,4 um vidro com a foto colada: não existe. A 14 vê a parede sul seguir até a janela
UJE=22.15
caixa(UJE-.02,UJE+.05,-4.17,VS,geo.z_leitura(6.8),ZTEL_,(.33,.31,.3))  # 24/12/2026: verga da janela leste, até a telha (47: telha e viga escura até o topo do vidro; antes, céu)
for v_ in (-4.02,-3.11,-2.2,-1.72,-1.32,-.33):caixa(UJE,UJE+.05,v_-.025,v_+.025,3.2,geo.z_leitura(6.8),(.34,.2,.16))
for z_ in (3.22,geo.z_leitura(4.93),geo.z_leitura(6.8)):caixa(UJE+.005,UJE+.045,-4.02,VS,z_-.025,z_+.025,(.34,.2,.16))
GL.append(((UJE+.025,-4.02,3.22),(UJE+.025,VS,3.22),(UJE+.025,VS,geo.z_leitura(6.8)),(UJE+.025,-4.02,geo.z_leitura(6.8))))  # o pano de vidro: faltou quando a janela foi para o segundo plano (frestas, 23/12/2026); que há vidro é suposição pelos montantes, a foto não mostra reflexo
caixa(E2F+.18,UJE,VS,VS+.1,3.2,ZTEL_,COR['par']);caixa(E2F+.18,20.13,VS,VS+.1,0,3.2,COR['par']);caixa(E2F,21.93,-4.35,-4.17,FF+3.19,ZTEL_,COR['par'])
caixa(15.73,21.93,-4.17,-4.12,geo.z_leitura(6.8),ZTEL_-.004,COR['azulm'])
for u_ in (17.15,19.9):caixa(u_-.03,u_+.03,-4.12,-1.8,ZTEL_-.09,ZTEL_-.002,(.12,.12,.13))
for u_ in (17.5,21.):caixa(u_-.03,u_+.03,-1.78,VS-.002,geo.z_leitura(6.64),ZTEL_-.003,COR['azulm'])
cil((E2U-.1,E2V1-.05,.8),(E2U+10*E2T,E2V1-.05,.8+10*E2H),.03,COR['azulm'],7)
cil((E2U-.1,-1.73,.8),(E2U+10*E2T,-1.73,.8+10*E2H),.03,COR['azulm'],7)
for v_ in (E2V2+.06,E2VS-.06):cil((E2U2,v_,ZPB0-.12),(E2U3,v_,ZPB1-.12),.03,COR['azulm'],7)
cil((E2F-.06,E2V2+.06,ZPB1-.12),(E2F-.06,VS-.05,ZPB1-.12),.03,COR['azulm'],7)
GCOL=(.1,.2,.3)
# grade: num plano só (u 15,81). Mureta de 1,01 m com painel por cima dos dois lados do vão, travessa contínua a 2,15 m e a folha do portão, até o chão, aberta contra a mureta norte.
# Antes era uma gaiola em volta do poço, com lados em v −3,84 e −1,78 e uma folha atravessada na passagem
UGR,HGR=15.81,geo.z_leitura(5.56)
for a_,b_ in ((-4.17,E2V2),(E2VS,VS)):caixa(15.75,15.87,a_,b_,FF,ZPB0,COR['par']);caixa(15.74,15.88,a_,b_,ZPB0,ZPB0+.03,COR['capa']);cerca((UGR,a_+.03),(UGR,b_-.03),ZPB0+.03,HGR,passo=.15,col=GCOL)
for v_ in (E2V2,-1.84):caixa(UGR-.03,UGR+.03,v_-.03,v_+.03,FF,HGR,GCOL)
cil((UGR,E2V2,HGR-.03),(UGR,-1.84,HGR-.03),.025,GCOL,5);cerca((15.7,E2V2-.03),(15.52,-4.13),FF+.05,HGR,passo=.13,col=GCOL);cil((15.7,E2V2-.03,geo.z_leitura(4.54)),(15.52,-4.13,geo.z_leitura(4.54)),.025,GCOL,5)
caixa(15.5,15.72,-3.07,-2.36,FF,FF+.012,TAT);caixa(15.5,15.72,-2.14,-1.9,FF,FF+.012,TAT)
reg('escada_2','segunda escada, 1º lance',[[E2U,E2V0],[18.,E2V1]],'esfera 14: pé a 2,8 m (el -32°), lados em az 0,1 e 34, 10 degraus contados, topo no horizonte; piso do degrau de 22,5 cm é conta aproximada','medida')
reg('escada_2b','segunda escada, 2º lance',[[E2U2,E2V2],[E2U3,E2VS]],'**refeito em 23/12/2026**: esfera 46, chão retificado: vão de 1,29 m entre v −3,13 e −1,84, 9 espelhos de 0,175 e pisos de 0,259 m, contados e medidos nos filetes claros; parapeitos inclinados de 1,01 m; antes 1,34 m a partir de u 16, com 8 degraus','medida')
reg('grade_escada','grade da escada no mezanino',[[UGR,-4.17],[UGR,VS]],'**refeita em 23/12/2026**: esfera 46: postes em (15,70; −3,13) e (15,75; −1,84), topo a 2,15 m, mureta de 1,01 m, folha do portão aberta até (15,52; −4,36), que a parede limita a −4,13','medida')
reg('janela_escada','janela da escada',[22.15,-4.02,VS],'**mudou de lugar em 23/12/2026** (era u 19,4): esfera 46: no plano da segunda pele vai de v −4,02 a −0,01, topo a 6,80 m; montantes e travessas lidos nesse plano; parte de baixo escondida pelo parapeito','medida')
# vestíbulo da escada: parede leste recuada para 15,7 m, com veneziana
caixa(15.5,15.68,-3.41,E2V0,0,1.05,COR['dado']);caixa(15.5,15.68,-3.41,E2V0,1.05,3.,COR['par']);caixa_sem_laminas(UE,15.55,-4.346,-4.17,0,1.05,COR['dado']);caixa_sem_laminas(UE,15.55,-4.346,-4.17,1.05,3.,COR['par']);caixa(15.5,15.68,-4.17,-3.41,2.95,3.,COR['par']);ocl(15.5,15.68,-3.41,E2V0,0,3.);ocl(UE,15.55,-4.35,-4.17,0,3.)
caixa(15.46,15.5,-2.82,-2.04,0,2.13,COR['azul']);sup('armario_E',(15.455,-2.82,0),(0,.78,0),(0,0,2.05),130,[14],'porta de veneziana, de armário segundo o usuário: esfera 14, az -23,4 a -4, base a 2,45 m; **corrige** v=-3,25 a -2,09; imagem real')
laje('laje_vestibulo_E',UE,15.68,-4.17,VS,FOR,FF,COR['teto'],'vestibulo_E')
reg('vestibulo_E','vestíbulo da escada leste',[UE,15.5,-4.17],'esfera 14: parede em u=15,5 pela base da veneziana e da saída; parede norte em v=-4,17 pela base de u=14,4 a 15,42; **corrige** u=15,7 e v=-3,6','medida')
pisoq('granilite',UE,15.5,-4.17,VS+.4,0.);pisoq('granilite',15.5,E2U,E2V0,E2V1,0.)
# fechos dos cantos, com foto
UNO1=UBO  # canto noroeste, 23/12/2026: **deixa de ser foto de fundo em v −30.** A "porta W_29", que eu punha na parede oeste, fica nesta parede norte: as bordas, cruzadas entre a 13 e a 12, caem em (−5,23; −28,62) e (−4,40; −28,56)
caixa(UW,-5.23,VNO-.18,VNO,0,3.,COR['par']);caixa(-4.4,UNO1,VNO-.18,VNO,0,3.,COR['par']);caixa(-5.23,-4.4,VNO-.18,VNO,2.11,3.,COR['par']);ocl(UW,UNO1,VNO-.18,VNO,0,3.)
caixa(-5.23,-4.4,VNO-.1,VNO-.06,0,2.11,(.05,.07,.14));caixa(-4.99,-4.68,VNO,VNO+.012,2.19,2.29,(.05,.2,.55))
reg('canto_NO','parede norte do canto noroeste, com porta',[UW,UNO1,VNO],'porta escura de 0,83 m, 2,16 m de altura, e placa azul em cima (ilegível), pelas esferas 13 e 12; a ponta leste da parede fica atrás de uma coluna nas duas fotos e segue até onde ia a foto de fundo (estimada)','medida')
# ===== corredor oeste =====
UC=-13.  # VC: ver a linha dos planos
UPT,VPN,VPS=-13.,-3.41,-.4  # portão: esfera 15, base el -7 sem a inclinação, 14,3 m; az -5/7,1; 3,0 m; topo 2,6 m
USN0,USN1=-11.6,-7.7
caixa_sem_laminas(USN1,UW,VC-.18,VC,0,1.05,COR['dado']);caixa_sem_laminas(USN1,UW,VC-.18,VC,1.05,3.,COR['par']);ocl(USN1,UW,VC-.18,VC,0,3.)
# 23/12/2026: **sai o bloco de parede** (u −8,3 a −7,7, v −4,35 a −2,54), que tapava metade do portão visto pela 15: as esferas 15 e 17 mostram ali um pilar solto, com o recuo aberto atrás (portal_oeste.py); ver o bloco do portal, depois da rampa
caixa(-13.,USN1,VC-.18,VC,0,1.1,COR['dado']);caixa(-13.,USN1,VC-.18,VC,1.1,3.,COR['par']);ocl(-13.,USN1,VC-.18,VC,0,3.)  # 23/12/2026: parede norte contínua (17: pé em v −4,32 a −4,38, de u −10,7 a −7,7, lisa, sem o vidro que se supunha)
caixa_sem_laminas(-13.1,-7.15,VS,VS+.18,3.,FF,COR['par'])  # 10/12/2026: cede à lâmina do corredor (v −0,25 a −0,07), com que dividia a face v −0,07 (67 raios)
caixa(UC,-7.6,VS-.02,VS,0,1.05,COR['dado']);caixa(UC,-7.6,VS-.02,VS,1.05,2.6,COR['par']);caixa(-9.0,-8.3,VS-.03,VS,0,2.1,(.08,.08,.1))
reg('corredor_O_S','parede sul do corredor oeste',[UC,-7.6,VS],'**deixa de ser foto.** As esferas 15 e 17 veem esta parede quase de lado (raio rasante), sem detalhe legível; a esfera 17 mostra barra escura até cerca de 1 m e um vão escuro em u −9 a −8,3, até cerca de 2,1 m, tratado como porta; posição do vão estimada a ±0,3 m','estimada')
pisoq('granilite',UC,-7.,VC,VS+.4,0.)
reg('corredor_O','corredor oeste',[UC,VC],'esfera 15: portão a 14,3 m pela base; a metade sul não tem teto: a esfera 15 enxerga até 3,63 m sobre o portão, e a esfera 17 confirma','medida')
CPT=(.05,.2,.3);nb=26  # portão: ver o bloco do portal, depois da rampa
# exterior visto pelo portão: piso real e foto de fundo
solo('piso_azul_rampa',(-22.3,UPT,-9.,6.),-.001,(.13,.33,.5));solo_cx(-18.5,-16.7,-9.,-4.3,-.002,.001,(.72,.2,.15),'faixa_vermelha_rampa')  # etapa 3: revestimentos; a faixa vermelha fica toda sob a faixa azul de 0,003 (já era assim de perto; esferas 17 e 49 mostram azul ali)
# rampa do nível superior: desce do mezanino até acima do portão
# 21/12/2026: uma rampa só, reta, do piso de cima ao patamar oeste, sem trecho plano (48 e 49).
# 23/12/2026, **corrige a contagem: são 31 faixas (30 passos), e não 36.** A 49 vê 25 faixas a leste, 4 a oeste e esconde 2 sob o tripé; a de cima é a última antes do piso plano (el −9,3°; o modelo punha mais cinco dali até −7,0°).
# A 48 vê as mesmas 31, a última em −13,94°; a linha escura em −12,85°, que eu contava como a de nº 35, é a borda da mancha de sol no patamar. Com a distância da 48 livre, as 32 leituras das duas fotos no patamar cabem
# em menos de 2 erros-padrão (guarda_oeste.py). Passo 0,288 e 8,5%: 8,64 m e 0,74 m de desnível, e o patamar sobe de 2,54 para **2,66 m**, que a escada externa (22: espelhos de 0,156 a 0,164) e a 17 já pediam.
# **Em aberto:** o vão entre os dois pontos fixos do modelo (−7,42, do pátio, e −17,55, da foto aérea e das esferas 4, 5 e 17) é de 10,13 m, 1,4 m a mais que a rampa. As 31 faixas ficam distribuídas nele: passo 0,338 e 7,4%, em vez de 0,288 e 8,5%
UPI,UPF,VP0,VP1=-7.42,-13.,-4.24,-2.38;ZPI=FF;UP9,ZP9=-17.55,2.66;ZPF=FF-(FF-ZP9)/(UPI-UP9)*(UPI-UPF);NPF=30
UFX=[UPI-(UPI-UP9)*k/NPF for k in range(NPF+1)];UFX[0]-=.025;VFX0,VFX1=-4.04,-2.76  # faixas: pontas em v −4,04 e −2,76 (49, três faixas; 48 dá −4,08 e −2,86)
# 23/12/2026: a rampa cruza u −13, onde acaba a correção de altura do prédio (geo.no_predio): reta na leitura, saía dobrada no modelo (8,05% a leste, 9,2% a oeste, e o piso empatava com a laje
# de baixo em 1 750 raios da 49). Reta no MODELO
def ZP(u):
    z_=geo.FF-(geo.FF-ZP9)*(UPI-u)/(UPI-UP9);return geo.z_leitura(z_) if u>=-13. else z_
ZPF=ZP(UPF)
n_=20
for i in range(n_):
    a_=UPI-(UPI-UPF)*i/n_;b_=UPI-(UPI-UPF)*(i+1)/n_;quad((a_,VP0,ZP(a_)),(a_,VP1,ZP(a_)),(b_,VP1,ZP(b_)),(b_,VP0,ZP(b_)),(.86,.82,.74))
for m_ in UFX:quad((m_+.02,VFX0,ZP(m_+.02)+.004),(m_+.02,VFX1,ZP(m_+.02)+.004),(m_-.02,VFX1,ZP(m_-.02)+.004),(m_-.02,VFX0,ZP(m_-.02)+.004),(.14,.13,.12))
for v0_,v1_ in ((VC-.18,VP0),(VP0,VP1),(VP1,VP1+.18)):
    quad((UPI,v0_,FF-.14),(UPI,v1_,FF-.14),(UPF,v1_,ZPF-.14),(UPF,v0_,ZPF-.14),COR['teto'])
for v_ in (VP0,VP1+.18):quad((UPI,v_,FF-.14),(UPF,v_,ZPF-.14),(UPF,v_,ZPF+.1),(UPI,v_,FF+.1),COR['teto'])
laje('laje_rampa_sup',UPI,L1W,VP0-.18,VP1+.18,FF-.2,FF,COR['teto'],'rampa_sup');pisoq('mez',UPI,L1W,VP0,VP1,FF)
# guarda-corpos da passarela, 21/12/2026: mureta branca, painel cheio, corrimão e um segundo corrimão por dentro, iguais dos dois lados (48 e 49). Pé da mureta em linha reta: norte v −4,15 a −4,17 (49, u −15,3 a −11,9) e −4,01 a −4,08 (48);
# sul −2,71 a −2,76 (49) e −2,60 a −2,63 (48). Acima do piso (49, plano do painel): mureta 0,13 a 0,16, painel 0,2 a 0,95, corrimão 1,08, segundo 0,6 a 0,7. Antes: barras vazadas ao oeste de u −13, painel sem mureta a leste, 1,86 m de largura
VMN,VMS,VGP_N,VGP_S=-4.12,-2.69,-4.33,-2.55
def barra_u(u0,u1,v0,v1,f0,f1,col):
    "peça comprida em u entre as alturas f0(u) e f1(u), com as seis faces"
    P=lambda i,j,k:(u1 if i else u0,v1 if j else v0,(f1 if k else f0)(u1 if i else u0))
    for f in ((P(0,0,1),P(1,0,1),P(1,1,1),P(0,1,1)),(P(0,0,0),P(0,1,0),P(1,1,0),P(1,0,0)),(P(0,0,0),P(1,0,0),P(1,0,1),P(0,0,1)),(P(0,1,0),P(0,1,1),P(1,1,1),P(1,1,0)),(P(0,0,0),P(0,0,1),P(0,1,1),P(0,1,0)),(P(1,0,0),P(1,1,0),P(1,1,1),P(1,0,1))):quad(*f,col)
K49=1.025  # 23/12/2026: alturas lidas pela 49 com a câmera a 1,776 m do piso da rampa; o passo comum com a 48 a põe a 1,820 ± 0,013
def guarda_p(v_,vm_,u0,u1,ct,u2=None,cp=(.03,.17,.45),cq=None):  # cp: cor do painel; cq: cor dos montantes. 24/12/2026: a leste de u −13 os painéis são de película enrugada em quadro escuro (48 e 49), não de chapa azul; cor média entre as duas, porque ela reflete
    "guarda-corpo da passarela no plano v_, com a face de dentro da mureta em vm_, de u0 a u1; ct = cor dos corrimãos; u2 = ponta oeste do segundo corrimão"
    zb=ZP;s_=1 if vm_>v_ else -1;m0,m1=sorted((v_-s_*.045,vm_));q=lambda d:(lambda x:zb(x)+d*K49)
    barra_u(u0,u1 if u1<UPI-.2 else UPI+.03,m0,m1,q(-.02),q(.17),(.93,.92,.88));barra_u(u0,u1,v_-.015,v_+.015,q(.2),q(.95),cp)
    cil((u0,v_,zb(u0)+1.08*K49),(u1,v_,zb(u1)+1.08*K49),.03,ct,6);u2=u0 if u2 is None else u2;cil((u2,v_+s_*.09,zb(u2)+.68*K49),(u1,v_+s_*.09,zb(u1)+.68*K49),.022,ct,6)
    for u_ in np.arange(u0+.05,u1-.3,1.5):u_=float(u_);barra_u(u_-.035,u_+.035,v_-.035,v_+.035,q(.1),q(1.06),cq or COR['azulm'])
for v_,vm_ in ((VGP_N,VMN),(VGP_S,VMS)):
    v_=max(v_,VC+.05)  # 24/12/2026: a leste de u −13 o guarda norte corre rente à parede (48); em −4,33, a leitura da 49 mais a oeste, ficaria dentro dela
    guarda_p(v_,vm_,UPF,UPI-.12,(.72,.72,.74),cp=(.42,.44,.5),cq=(.07,.09,.2));caixa(UPI-.12,UPI,min(v_-.08,vm_-.11) if v_<-3.5 else v_-.08,v_+.08,FF,FF+1.08,COR['azulm'])
reg('rampa','rampa da passarela, do mezanino ao patamar oeste',[[UPI,VMN],[UP9,VMS]],'**21/12/2026: uma rampa só, reta, de 3,37 (u −7,42) a 2,54 (u −17,55), 8,2%.** Esfera 48: 31 faixas antiderrapantes seguidas, passo 0,279 m, 8,4%, resíduo 0,04°; esfera 49: as mesmas faixas dos dois lados, 35 passos até a última; ajuste conjunto 48, 49 e 17 (pose_conjunta_48_49.py): 8,5 ± 0,3%, última faixa em u −17,55 a z 2,534; esfera 17: a viga de baixo sobe 7,9%. Largura de 1,43 m entre muretas (pés em v −4,15 a −4,17 e −2,71 a −2,76 na 49; −4,01 a −4,08 e −2,60 a −2,63 na 48); antes 1,86. Começo mantido em u −7,42, embora a 48 peça −7,7 ± 0,15','medida')
# 24/12/2026 (boca_corredor_O.py): a face sul está em v −4,17 ± 0,03 (12, 13, 45, 47 e 48), no plano da parede de baixo (VC); estava em −4,42
lamina('v',-4.6,VC,UPF-.12,-7.15,3.05,ZTEL_,COR['par'],'rampa')  # lâmina: a face norte (−4,60) é o lado da Sala 18 (M_W12), que termina nela
# começa em u −13,12, a face de fora do fundo da M_W12: até 08/12/2026 começava em UPF (−13,0) e, depois que a sala passou a terminar
# em −4,60, ficou um entalhe de 0,12 × 0,18 m entre o fundo da sala e a rampa (achado pela classificação div2 × cel12)
reg('parede_N_rampa','parede norte da rampa',[VC],'boca_corredor_O.py: quina leste em (−7,19;−4,18) ± 0,04 por 12, 13, 45, 47 e 48; ponta oeste em u −13,6 ± 0,6','medida')
# grade acima do portão, vista de dentro e de fora
caixa(UPT-.08,UPT+.08,VP1,VPS,2.62,2.76,(.3,.29,.28))  # 23/12/2026: cinza-escura na 17 (era azul)
for z_ in (2.78,3.6):cil((UPT,VP1,z_),(UPT,VPS,z_),.03,COR['azulm'],5)
for v_ in np.arange(VP1,VPS,.14):
    v_=float(v_);cil((UPT,v_,2.78),(UPT,v_,3.6),.012,COR['azulm'],4)
reg('grade_portao','grade acima do portão',[UPT,VP1,VPS],'esfera 15: barras azuis até el 7,5° a 14,3 m; esfera 17: de el 17,1° a 29,1° a 3,29 m, ou seja, de 2,76 a 3,58 m; as duas fotos concordam; não há ponte atrás dela: atrás fica o vão','medida')
# parapeito do vão, com aletas, e degraus da Sala 17
caixa(-7.3,-7.12,-2.4,L1S,FF-.2,FF+PARAP,COR['par']);corte(-7.3,-7.12,-2.4,L1S,FF-.2,FF+PARAP,'parapeito_u-7,2');caixa(-7.34,-7.08,-2.4,L1S,FF+PARAP,FF+PARAP+.03,COR['capa'])  # 10/12/2026: a laje cede o volume do parapeito (corte), cuja base ficava no plano da face de baixo dela (35 raios em z 3,17)
for v_ in (-2.3,-1.35,-.5):prisma(ALETA,(-7.21,v_,FF),(1,0,0),(0,0,1),(0,1,0),.06,COR['azulm'])
for z_ in (.97,1.15):cil((-7.21,-2.4,FF+z_),(-7.21,L1S,FF+z_),.04,COR['tubo'],7)
reg('parapeito_vao','parapeito junto à Sala 17',[-7.21],'esfera 48: base de (-7,42;-2,47) a (-7,07;-0,34); fica entre a passarela e os degraus','medida')
for v_,zt_ in ((-1.34,.11),(-.81,.22),(-.45,.33)):caixa(-7.12,-5.69,v_,L1S,FF,FF+zt_,(.46,.38,.27))
prisma([(14.3,-1.23),(15.75,-1.84),(15.75,L1S),(14.3,L1S)],(0,0,FF+.0825),(1,0,0),(0,1,0),(0,0,1),.165,(.46,.38,.27));prisma([(14.32,-1.03),(15.75,-1.2),(15.75,L1S),(14.32,L1S)],(0,0,FF+.2475),(1,0,0),(0,1,0),(0,0,1),.165,(.46,.38,.27))
reg('degraus_sala14','degraus da Sala 14',[14.3,15.45],'esfera 46, chão retificado (23/12/2026): dois degraus, com a frente em diagonal até o poste da grade; altura total de 0,33 m mantida','estimada')
reg('degraus_sala17','degraus da Sala 17',[-7.12,-5.69],'esfera 48: espelhos em el -40, -31,5 e -26; soleira em el -23,5 = 0,33 m, sem a inclinação da foto; o piso da Sala 17 é mais alto que o mezanino','medida')
# lixeira verde ao lado dos degraus (47 e 48), saco preto na boca
caixa(-5.68,-5.26,-.72,-.34,FF,FF+.74,(.02,.33,.2));caixa(-5.7,-5.24,-.74,-.33,FF+.74,FF+.8,(.05,.05,.06));reg('lixeira_verde_S17','lixeira verde junto à Sala 17',[-5.47,-.53],'48 de frente, 45 e 47 de lado; profundidade suposta','medida')
# parte oeste do telhado
# 24/12/2026: telha nervurada ao longo de u, com terças escuras (47, 48 e 49); era um plano liso que acabava em v −4,42. Terças pela 48: −11,5; passo de 2,0 m pela 49
for k_ in range(9):
    v0_,v1_=VC+(-2.05-VC)*k_/9,VC+(-2.05-VC)*(k_+1)/9;quad((-14.4,v0_,ZTEL_),(-7.15,v0_,ZTEL_),(-7.15,v1_,ZTEL_),(-14.4,v1_,ZTEL_),(.46,.44,.39) if k_%2 else (.36,.34,.3))
quad((-14.4,-4.42,ZTEL_),(UPF-.12,-4.42,ZTEL_),(UPF-.12,VC,ZTEL_),(-14.4,VC,ZTEL_),(.42,.4,.35))  # a oeste da parede norte; sobre ela o topo é o da própria parede
quad((-7.15,VC,ZTEL_),(-7.15,-2.05,ZTEL_),(-7.15,-2.05,TOPO_L1),(-7.15,VC,TOPO_L1),(.42,.4,.35))  # degrau de 13 cm entre as duas telhas (13/12/2026: sem ele havia fresta para o céu)
for u_ in (-13.5,-11.5,-9.5,-7.5):caixa(u_-.04,u_+.04,VC+.06,-2.06,ZTEL_-.1,ZTEL_-.003,(.12,.12,.13))
caixa(-13.1,-7.4,VC+.003,VC+.06,geo.z_leitura(6.75),ZTEL_-.003,(.05,.16,.32))  # viga azul-escura no alto da parede norte (48 e 47: de 6,73 para cima)
reg('telha_corredor_O','telha e terças do corredor oeste',[-14.4,-7.15,VC,-2.05],'47, 48 e 49: nervuras ao longo de u, terças escuras, viga azul no alto da parede norte','medida')
# sala junto ao portão: só a frente foi vista
SP0,SP1,SPN=-13.,-8.3,-8.6;ZSP=3.  # 23/12/2026: divisa norte de −7,6 para −8,6: a 17 vê a janela desta sala de v −4,97 até pelo menos −8,21 (portal_oeste.py), e a divisa antiga, suposta, passava no meio dela
VJ0,VJ1,ZJ0,ZJ1=-8.3,-4.97,1.09,2.3
for b_ in ((SP0-.15,SP0,SPN,VC,ZJ1,ZSP),(SP0-.15,SP0,SPN,VJ0,ZJ0,ZJ1),(SP0-.15,SP0,VJ1,VC,ZJ0,ZJ1),(SP1,SP1+.15,SPN,VC-.18,0,ZSP)):caixa(*b_,COR['par'])
caixa(SP0-.15,SP0,SPN,VC,0,ZJ0,(.03,.36,.6))  # barrado azul por fora (17: topo a 1,07 e 1,10 nas duas pontas)
caixa(SP0-.09,SP0-.06,VJ0,VJ1,ZJ0,ZJ1,(.45,.66,.68))
for z_ in (ZJ0,ZJ1-.05):caixa(SP0-.12,SP0-.09,VJ0,VJ1,z_,z_+.05,COR['branco'])
for k_ in range(8):caixa(SP0-.12,SP0-.09,VJ0+(VJ1-VJ0-.04)*k_/7,VJ0+(VJ1-VJ0-.04)*k_/7+.04,ZJ0+.05,ZJ1-.05,COR['branco'])
lamina('v',SPN-.15,SPN,SP0,SP1,0,ZSP,COR['par'],'sala_portao')  # parede norte desta sala: a face v = −8,75 é o lado da sala W_12, que a pinta
caixa(SP0,SP1,SPN,VC,ZSP,ZSP+.05,COR['teto']);GP['sala'].append((SP0,SP1,SPN,VC,.012))
# mesinha encostada na parede, nos três pés vistos pela 17 (a 15 vê um banquinho um pouco mais a leste, e a 17 não vê nada lá: as fotos não são do mesmo instante; fica o da 17, a mais próxima)
caixa(-10.68,-10.12,-4.34,-3.94,.72,.76,(.9,.9,.88))
for u_,v_ in ((-10.64,-4.31),(-10.16,-4.31),(-10.64,-3.97),(-10.16,-3.97)):caixa(u_-.012,u_+.012,v_-.012,v_+.012,0,.72,(.1,.1,.11))
reg('sala_portao','sala junto ao portão',[[SP0,SPN],[SP1,VC]],'indicada pelo usuário; janela com grade ornamental e barrado azul a oeste, vistos pela 17 (v −4,97 a −8,21 ou mais, z 1,09 a 2,30); parede sul lisa e contínua (17), sem vidro: o que a 15 mostra ali é reflexo na tinta; **corrige** o vidro da frente e a divisa norte (−7,6), que passava no meio da janela; interior nunca fotografado, limites norte e leste supostos','inferida')
# ===== cobertura do corredor, fechamento, treliça =====
# telhado do corredor: quase plano, a 7,15 m, com 1,8 m a partir da parede; o resto do mezanino fica aberto até a treliça
ZTEL=TOPO_L1;TCOR=((.46,.44,.39),(.4,.38,.33))
def faixa_tel(p0,p1,dentro,nome,canto=None,tub=0.,brd=0.,faz=0.):  # brd: onde a testeira começa; faz: quanto a faixa azul da parede para antes de p1 (vão sem parede)
    """canto: p1 é o canto de um L com outra faixa (etapa 3, parte 2: as duas cobriam o quadrado do canto no mesmo plano, 3 813 raios
    de empate em z 7,28, e as peças ao longo da borda passavam do canto em cruz). 'mitra': as peças a d da parede param a d de p1
    (meia-esquadria) e os painéis vão até p1; 'cede': idem, e os painéis param a BCOB de p1 (o quadrado do canto é da outra faixa).
    Só a testeira (a BCOB da parede, que passa 6 cm acima do telhado) para na meia-esquadria; a viga azul (a BCOB−0,28), a faixa
    junto à parede e os tubos vão até p1 nas duas faixas e se cruzam no canto (foto e furo: comentários abaixo)"""
    p0=np.array(p0,float);p1=np.array(p1,float);L=np.linalg.norm(p1-p0);ed=(p1-p0)/L;dn=np.array(dentro,float)
    Lp=L-(BCOB if canto=='cede' else 0.);n=int(L/.25);fim=lambda d:p1-ed*d if canto else p1
    for i in range(n):  # a divisão em painéis é a de antes (a fase das listras não muda); com 'cede' os painéis são cortados em Lp
        t0,t1=i*L/n,min((i+1)*L/n,Lp)
        if t1-t0<1e-6:continue
        a_=p0+ed*t0;b_=p0+ed*t1;quad((*a_,ZTEL),(*b_,ZTEL),(*(b_+dn*BCOB),ZTEL),(*(a_+dn*BCOB),ZTEL),TCOR[i%2])
    A_,B_=p0+ed*brd+dn*BCOB,fim(BCOB)+dn*BCOB;quad((*A_,ZTEL-.05),(*B_,ZTEL-.05),(*B_,ZTEL+.06),(*A_,ZTEL+.06),(.36,.34,.3))
    # 24/12/2026: **saiu a viga azul-escura sob a borda.** Nenhuma das fotos que veem a borda a mostra (10, 12, 13, 14, 16, 43 e 45, nos três lados): a telha ondulada vai lisa até a ponta. O azul que a 47 e a 44 viam é o das mísulas e da faixa da parede
    E_,F_=p0+dn*.06,p1-ed*faz+dn*.06;quad((*E_,ZTEL-.2),(*F_,ZTEL-.2),(*F_,ZTEL),(*E_,ZTEL),COR['azulm'])  # até p1, como a viga azul: parada no canto, abria um furo de 6 × 6 cm para o céu junto às paredes (cel39, esfera 46)
    for z_,r_,col_,t_ in ((ZTEL-.33,.035,(.75,.1,.08),tub),(ZTEL-.42,.014,(.5,.46,.42),tub-.23 if tub else 0.)):  # tub: começo do tubo ao longo da faixa
        G_,H_=p0+ed*t_+dn*.05,p1+dn*.05;cil((*G_,z_),(*H_,z_),r_,col_,6)
    reg(nome,'telhado do corredor',[list(np.round(p0,2)),list(np.round(p1,2))],'esfera 47: borda em el 68,1° (67,1° sem a inclinação), parede em el 40°; esferas 44 e 46 sob o telhado; esfera 45 logo abaixo da borda; esfera 13: borda e parede a 7,25 m, ou seja, plano; faixa azul e tubo vermelho pela esfera 47','medida')
# 24/12/2026: **telha clara do canto nordeste** (44 e 10; 46 e 47 de longe): nervuras ao longo de u; borda sul em v −29,09 ± 0,05 e z 7,30 (seis leituras das duas fotos; a 46 dá 7,33), subindo para 7,42 no fundo (44: 7,47; 46: 7,37).
# O modelo tinha uma chapa azul lisa a 7,29 que começava em v −29,6 e deixava ver o céu por cima (10, 52 graus²). A telha de fora, no mesmo lugar, subiu de 7,2 para 7,32 a 7,45 para ficar acima dela
VTC,UTC=-29.09,11.95;ZT_=lambda v:7.3+.12*(VTC-v)/7.31
for k_ in range(30):
    v0_,v1_=VTC-(36.55+VTC)*k_/30,VTC-(36.55+VTC)*(k_+1)/30;quad((UTC,v0_,ZT_(v0_)),(L1E,v0_,ZT_(v0_)),(L1E,v1_,ZT_(v1_)),(UTC,v1_,ZT_(v1_)),((.78,.76,.6),(.62,.61,.48))[k_%2])
cil((L1E-BCOB,VTC,ZT_(VTC)-.03),(L1E-BCOB,-36.45,ZT_(-36.45)-.03),.02,(.55,.55,.53),5);quad((L1E-.06,-36.5,ZTEL-.2),(L1E-.06,VTC,ZTEL-.2),(L1E-.06,VTC,ZT_(VTC)),(L1E-.06,-36.5,ZT_(-36.5)),COR['azulm'])
caixa_sem_face(UTC,L1E,-36.5,-36.36,7.24,ZT_(-36.43),COR['azulm'],('z1',))  # viga azul entre o caixilho do fundo e a telha (44 e 46)
for u0_,u1_ in ((12.1,12.65),(15.4,15.69)):caixa_sem_face(u0_,u1_,-36.56,-36.5,7.19,ZT_(-36.5),COR['azulm'],('z1','z0'))
reg('telha_clara_NE','telha clara do canto nordeste',[UTC,L1E,-36.55,VTC],'44 e 10: borda sul em v −29,09 e z 7,30; 44 e 46: 7,42 no fundo','medida')
faixa_tel((-14.3,L1S),(L1E,L1S),(0,-1),'tel_S',canto='mitra',tub=7.2,brd=14.3+L1W+BCOB);faixa_tel((L1E,VTC),(L1E,L1S),(-1,0),'tel_E',canto='cede',tub=-15.02-VTC);faixa_tel((L1W,VN),(L1W,L1S-BCOB),(1,0),'tel_W',faz=-(VC-L1S+BCOB))  # 24/12/2026: a borda oeste vai até o canto (12, 13 e 47); parava em v −4,42 e deixava céu
for z_,r_,col_ in ((ZTEL-.33,.035,(.75,.1,.08)),(ZTEL-.42,.014,(.5,.46,.42))):cil((L1W+.05,L1S-.05,z_),(L1W+.05,L1S-BCOB,z_),r_,col_,6)  # os tubos viram em u −7,1 e atravessam o vão até a parede oeste (13, 45, 47, 48 e 49); antes o do sul seguia para oeste
# descidas do tubo vermelho até as caixas de hidrante (leste: 13 e 45; oeste: 13 com 12 em v −26,4 e 13 com 10 em −4,7) e do conduíte ao lado
for u_,dn_,v_,vc_ in ((L1E,-1,-15.02,-15.25),(L1W,1,-26.4,-26.1),(L1W,1,-4.7,-4.45)):
    cil((u_+dn_*.05,v_,FF),(u_+dn_*.05,v_,ZTEL-.33),.035,(.75,.1,.08),6);cil((u_+dn_*.05,vc_,FF),(u_+dn_*.05,vc_,ZTEL-.42),.014,(.5,.46,.42),6)
for u_,dn_,v_ in ((UE,-1,-15.03),(UW,1,-26.46),(UW,1,-4.58)):cil((u_+dn_*.06,v_,1.45),(u_+dn_*.06,v_,FOR-.01),.035,(.75,.1,.08),6)  # térreo: descem do forro até a caixa (13 e 10; 13; 10)
# ao lado de cada caixa de cima: acionador de alarme no conduíte, placa dele e placa da mangueira (48 de perto; 43 e 45 mostram o mesmo conjunto nas outras duas)
for u_,dn_,vc_,vp_,vm_ in ((L1W,1,-4.45,-4.32,-5.08),(L1W,1,-26.1,-25.97,-26.8),(L1E,-1,-15.25,None,-14.7)):
    q_=lambda e_:tuple(sorted((u_+dn_*.003,u_+dn_*e_)))
    caixa(*q_(.11),vc_-.055,vc_+.055,geo.z_leitura(4.8),geo.z_leitura(4.92),(.75,.12,.06))
    if vp_:caixa(*q_(.012),vp_-.045,vp_+.045,geo.z_leitura(4.78),geo.z_leitura(4.94),(.8,.25,.2))
    caixa(*q_(.012),vm_-.06,vm_+.06,geo.z_leitura(5.2),geo.z_leitura(5.33),(.8,.3,.25))
caixa(L1W+.003,L1W+.012,-5.95,-5.72,geo.z_leitura(5.18),geo.z_leitura(5.29),(.1,.45,.25))  # placa de saída (47 e 48)
reg('tubos_L1','tubos do corredor de cima',[-15.02,-26.4,-4.7],'a leste o tubo vermelho começa em v −15,02 (13, 45, 15 e 9); antes corria a parede inteira. Descidas até as caixas de hidrante','medida')
# 24/12/2026: **mísulas refeitas.** Eram cunhas (0,36 na parede, 0,10 na ponta) a cada 3,85 m, a oeste por simetria, até 1,2 m fora do lugar. Retificadas no próprio plano (10, 12, 13, 16 e 45) são caixas de altura
# constante, base a 6,90, 1,42 m de comprimento, com treliça em V. Posições: oeste por 10, 12, 13, 16 e 44; leste por 9, 13, 15 e 45; sul por 10, 12, 13, 43 e 45 (até ±0,08 m entre fotos). Lâmpada sob a ponta de uma sim, outra não (2 a 4 fotos cada)
CMI,EMI,ZMI=1.42,.055,geo.z_leitura(6.9)
MIS=[(u_,L1S,(0,-1),k%2==0) for k,u_ in enumerate((-5.63,-1.55,2.5,6.32,10.07,14.1))]+[(u_,L1S,(0,-1),False) for u_ in (-9.33,-13.04)]+[(L1E,v_,(-1,0),k%2==0) for k,v_ in enumerate((-4.35,-8.38,-12.38,-16.52,-20.53,-24.54,-28.59,-32.62))]+[(L1W,v_,(1,0),k%2==1) for k,v_ in enumerate((-4.3,-8.32,-12.36,-16.32,-20.42,-24.5,-28.5))]
for u_,v_,(du_,dv_),lamp_ in MIS:
    Q_=lambda d,w:(u_+du_*d+abs(dv_)*w,v_+dv_*d+abs(du_)*w);(a_,b_),(c_,d_)=Q_(0,-EMI),Q_(CMI,EMI);caixa_sem_face(min(a_,c_),max(a_,c_),min(b_,d_),max(b_,d_),ZMI,ZTEL,COR['azulm'],('z1',))
    for w_ in (-EMI-.004,EMI+.004):
        for (x0_,z0_),(x1_,z1_) in zip(((.05,.44),(.42,.03),(.85,.44),(1.3,.03)),((.42,.03),(.85,.44),(1.3,.03),(1.37,.44))):cil((*Q_(x0_,w_),ZMI+z0_),(*Q_(x1_,w_),ZMI+z1_),.01,(.02,.2,.45),4)
    if lamp_:p_=Q_(CMI-.02,0);cil((*p_,ZMI-.06),(*p_,ZMI),.03,(.3,.32,.35),6);cil((*p_,ZMI-.26),(*p_,ZMI-.06),.075,(1.,1.,.96),10)
reg('misulas','mísulas azuis do telhado e lâmpadas',['passo de 4,03 m a leste e a oeste, 3,95 m ao sul'],'24/12/2026: caixas de 1,42 × 0,11 m, base a 6,90 m; cada posição em 2 a 5 fotos retificadas no plano da parede','medida')
# cobertura do galpão: treliça de duas camadas, cortina ondulada acima de uma abertura de luz
# 24/12/2026 (trelica_patio.py, 8 esferas): **a treliça e a chapa paravam um vão antes do fim** a oeste, a leste e ao sul. A chapa estava em u −6,2 e 14,6 e v −1,25, a mais de 2 m da borda do próprio telhado
# (−8,45 e 16,8 na foto aérea). Última linha de nós: u −8,08 ± 0,05, u 16,45 ± 0,05, v −0,48 ± 0,04, z 8,70 ± 0,02; chapa em u −8,45 ± 0,17, 16,98 ± 0,29 e v −0,24 ± 0,11, pé a 8,64 ± 0,06. Ela fica 3 cm para dentro da borda do telhado.
UA,UB,VA,VB2=-8.42,16.77,VG,-.24;MODU,MODV,UN0,VN0=2.453,2.473,4.19,-.48;ZB,ZA,ZC=geo.z_leitura(8.7),10.05,10.3;ZAB=geo.z_leitura(8.64);UG0,UG1=-3.12,11.52;ZG=9.95;ZR=11.05
ZARCO=lambda u:ZG+(ZR-ZG)*(1-((u-(UG0+UG1)/2)/((UG1-UG0)/2))**2) if UG0<=u<=UG1 else ZC
# 24/12/2026: saiu a faixa clara de ZTEL a 8,3 (BRILHO), que fingia a luz: com a chapa no lugar o vão é céu de verdade, como na 12, 14, 43 e 45. Sob a chapa o telhado das alas (7,6) vai até a parede do corredor
# (suposição: nenhuma foto vê essa parte, a foto aérea a cobre com o galpão), e uma mureta fecha dali até a telha do beiral
ZALA=7.6
for a_,b_ in (((L1W,L1S),(L1E,L1S)),((L1E,VN),(L1E,L1S)),((L1W,VN),(L1W,L1S))):quad((*a_,ZTEL),(*b_,ZTEL),(*b_,ZALA),(*a_,ZALA),COR['par'])
for lado,(p0,p1,zb_) in dict(S=((UA,VB2),(UB,VB2),ZAB),N=((UA,VG),(UB,VG),ZV1),E=((UB,VG),(UB,VB2),ZAB),W=((UA,VG),(UA,VB2),ZAB)).items():  # as pontas norte e sul sobem até o arco
    L=math.hypot(p1[0]-p0[0],p1[1]-p0[1]);n=int(L/.25)
    for i in range(n):
        a_=(p0[0]+(p1[0]-p0[0])*i/n,p0[1]+(p1[1]-p0[1])*i/n);c_=(p0[0]+(p1[0]-p0[0])*(i+1)/n,p0[1]+(p1[1]-p0[1])*(i+1)/n);f_=COR['fech'] if i%2 else tuple(np.array(COR['fech'])*.95);zba,zbc=(zBN(a_[0]),zBN(c_[0])) if lado=='N' else (zb_,zb_);quad((*a_,zba),(*c_,zbc),(*c_,ZARCO(c_[0])),(*a_,ZARCO(a_[0])),f_)
reg('abertura_luz','abertura de luz acima do telhado do corredor',[ZTEL,ZAB],'vão aberto entre o telhado das alas e o pé da chapa, nos três lados; visto só de longe (12 e 14 a oeste, 43 e 45 a leste, 10, 12, 13 e 43 ao sul): de perto a borda do beiral o esconde (10, 13 e 16 a oeste)','medida')
reg('cortina','chapa ondulada do lanternim',[UA,UB,VB2,ZAB],'trelica_patio.py (24/12/2026): pé e plano por 10, 12, 13, 14, 43 e 45, e a borda do telhado na foto aérea de 2016 (−8,47 e 16,87)','medida')
BU=[UN0+MODU*i for i in range(-7,8) if UA<=UN0+MODU*i<=UB];BV=[VN0-MODV*j for j in range(14) if VA<=VN0-MODV*j<=VB2];AU=[UN0+MODU*(i+.5) for i in range(-7,8) if UA<=UN0+MODU*(i+.5)<=UB];AV=[VN0-MODV*(j+.5) for j in range(14) if VA<=VN0-MODV*(j+.5)<=VB2]
for u in BU:
    for j,v in enumerate(BV):
        if j+1<len(BV):cil((u,v,ZB),(u,BV[j+1],ZB),.032,COR['treli'],5)
for v in BV:
    for i,u in enumerate(BU):
        if i+1<len(BU):cil((u,v,ZB),(BU[i+1],v,ZB),.032,COR['treli'],5)
for u in AU:
    for j,v in enumerate(AV):
        if j+1<len(AV):cil((u,v,ZA),(u,AV[j+1],ZA),.04,COR['treli'],5)
for v in AV:
    for i,u in enumerate(AU):
        if i+1<len(AU):cil((u,v,ZA),(AU[i+1],v,ZA),.04,COR['treli'],5)
for u in BU:
    for v in BV:
        for ua in (u-MODU/2,u+MODU/2):
            for va in (v-MODV/2,v+MODV/2):
                if UA<=ua<=UB and VA<=va<=VB2:cil((u,v,ZB),(ua,va,ZA),.022,COR['web'],4)
for c in ('C1','C2','C3','C4','C5','C6'):
    u,v,_=P[c];cil((u,v,TOPO_COL-.02),(u,v,TOPO_COL+.02),.4,(.95,.93,.85),10)
    for du in (-MODU/2,MODU/2):
        for dv in (-MODV/2,MODV/2):cil((u,v,TOPO_COL),(u+du,v+dv,ZA),.05,COR['treli'],5)
RU0,RU1,RV0,RV1=-8.45,16.8,-29.6,1.;ng=int((RU1-RU0)/.4)
for i in range(ng):
    u0=RU0+(RU1-RU0)*i/ng;u1=RU0+(RU1-RU0)*(i+1)/ng;fl=min(1.,abs((u0+u1)/2-4.2)/9.);c_=tuple(np.array((.9,.87,.89))*(1-fl)+np.array((.94,.85,.72))*fl);c_=tuple(np.array(c_)*(.97 if i%2 else 1.));quad((u0,RV0,ZARCO(u0)),(u0,RV1,ZARCO(u0)),(u1,RV1,ZARCO(u1)),(u1,RV0,ZARCO(u1)),c_);g_=(.63,.66,.63) if i%2 else (.6,.63,.6);quad((u0,RV0,ZARCO(u0)+.07),(u0,RV1,ZARCO(u0)+.07),(u1,RV1,ZARCO(u1)+.07),(u1,RV0,ZARCO(u1)+.07),g_)
for uc in (UG0,UG1):
    caixa(uc-.3,uc+.3,VA,VB2-.01,ZG-.03,ZG,(.62,.6,.54))  # 10/12/2026 (empates depois da etapa 3): a calha termina 1 cm antes do fechamento sul (v=VB2), em vez de ter a ponta no plano dele (148 raios)
# terças do arco, com a cumeeira dupla e mais vermelha; escoras sobre a camada superior
for u_ in np.arange(UG0+1.6,UG1-.8,1.6):
    u_=float(u_);cil((u_,VA,ZARCO(u_)-.04),(u_,VB2,ZARCO(u_)-.04),.03,COR['treli'],5)
UC_=(UG0+UG1)/2
for du in (-.12,.12):cil((UC_+du,VA,ZR-.05),(UC_+du,VB2,ZR-.05),.04,(.78,.14,.1),6)
for v in AV:
    for ua in AU:
        if UG0<ua<UG1:
            for du in (-.8,.8):
                ut=ua+du
                if UG0<ut<UG1:cil((ua,v,ZA),(ut,v,ZARCO(ut)-.05),.018,COR['web'],4)
# tubo branco das calhas: desce junto à chapa sul e corre até os dois cantos (10, 12, 13 e 43; retificado em v −0,35: prumos em u −3,3 a −3,46 e 11,78 a 11,87, horizontal a 8,87 a 9,05); depois do canto é ilegível
for up_,uc_ in ((-3.4,UA+.12),(11.8,UB-.12)):
    cil((up_,VB2-.1,ZG-.03),(up_,VB2-.1,geo.z_leitura(8.98)),.05,(.93,.92,.88),8);cil((up_,VB2-.1,geo.z_leitura(8.98)),(uc_,VB2-.1,geo.z_leitura(8.98)),.05,(.93,.92,.88),8)
# pilaretes escuros do vão de luz: a leste v −22,9 e −15,5 (45 e 43), −27,9 e −5,6 (só 45); a oeste −22,9 e −15,4 (12), os outros por simetria
for u_ in (UA+.03,UB-.03):
    for v_ in (-27.9,-22.9,-15.5,-5.6):cil((u_,v_,ZALA),(u_,v_,ZAB),.03,(.25,.25,.27),6)
reg('tubo_calhas','tubo branco das calhas do galpão',[-3.4,11.8,8.98],'esferas 10, 12, 13 e 43','medida');reg('pilaretes_luz','pilaretes do vão de luz',[UA,UB,-22.9,-15.5],'leste: 45 e 43; oeste: 12 e simetria','medida')
reg('trelica','treliça espacial',[[UA,VA],[UB,VB2]],'24/12/2026 (trelica_patio.py): módulo 2,453 em u e 2,473 em v, um vão a mais a oeste, a leste e ao sul; antes: módulo de 2,45 m; camadas planas a 8,7 e 10,05 m; votação de raios em 12 fotos sem a inclinação (nós com apoio de 8 a 10 fotos); a grade inferior cai sobre as colunas em u=-3,25 e 11,45 e v=-5,5, -15,3 e -27,55; substitui 9,3 e 11,0 m, que vinham de paralaxe sem corrigir a inclinação','medida')
reg('calhas','calhas sobre as colunas',[UG0,UG1],'esferas 13 e 45 triangulam a faixa cinza em z≈9,95 m, u de -3,43 a -2,82; a do lado leste é simetria','estimada')
reg('arco','arco da cobertura',[UG0,UG1,ZG,ZR],'cumeeira em z≈11,0 m: linha vermelha dupla em u≈3,9 pelo teto retificado da esfera 13; esfera 12 em el 48,2° (11,0 m); esfera 45 em el 33° (11,0 m); apoio nas calhas a 9,95 m; a forma de parábola e o passo das terças são estimados','medida')
reg('flancos','cobertura dos flancos',[ZC],'nós entre 10,2 e 10,7 m nas bordas, leitura ruidosa; adotado 10,3 m','estimada')
reg('contorno_cobertura','contorno da cobertura principal',[RU0,RU1,RV0,RV1],'foto de 2016 corrigida: 25,25 m de largura; calhas em -3,35 e 11,8 contra -3,12 e 11,52 lidas por dentro; bordas norte em -29,4 e sul em 1,0 por gradiente; ao norte fica no plano do vidro, -29,6','medida')
for uc in (-3.35,11.8):caixa_sem_face(uc-.1,uc+.1,RV0,RV1,ZARCO(uc)+.07,ZARCO(uc)+.1,(.3,.27,.2),('z0',))  # 10/12/2026 (empates depois da etapa 3): o fundo da peça é a camada de cima da abóbada, no mesmo plano (152 raios)
n_g=int((RU1-RU0)/.5)
for i in range(n_g):
    a_=RU0+(RU1-RU0)*i/n_g;b_=RU0+(RU1-RU0)*(i+1)/n_g;c_=(.03,.36,.68) if i%2 else (.03,.33,.63);za_,zb_=max(ZARCO(a_)+.2,10.5),max(ZARCO(b_)+.2,10.5);quad((a_,RV0-.04,zBN(a_)),(b_,RV0-.04,zBN(b_)),(b_,RV0-.04,zb_),(a_,RV0-.04,za_),c_)
# 23/12/2026: o painel azul descia a 7,0 (e a 6,9 até u 10,55) e tapava por dentro o céu que oito esferas mostram sob a chapa bege; da rua essa parte
# fica atrás da frente do prédio (a linha da esfera 0 pelo topo da fachada passa 3 m acima dela). A borda de baixo segue a da chapa bege
for a_,b_ in ((UA,-4.2),(-4.2,-2.2),(-2.2,10.7),(10.7,12.6),(12.6,UB)):cil((a_,VG+.03,zBN(a_)),(b_,VG+.03,zBN(b_)),.035,(.3,.16,.12),5)  # cantoneira da borda
for u_ in (-2.2,*[UN0+MODU*i for i in range(-2,3)],10.7):cil((u_,VG+.05,ZBT),(u_,VG+.05,ZB),.04,(.3,.16,.12),5)  # montantes sob os nós da treliça (47, 48, 45 e 46)
caixa(BU1,12.6,VG+.004,VG+.07,ZBT-.09,ZBT-.002,COR['azul'])  # travessa de cima do pano de vidro (44, 46 e 47)
reg('fechamento_N','borda de baixo do fechamento norte',[UA,UB,ZBT,ZHN],'trapézio: cantos em u −4,2 e 12,6 (z 8,47) e −2,2 e 10,7 (z 7,5), por paralaxe em oito esferas; sob as pontas vê-se o céu','medida')
reg('oitao_N','oitão norte do galpão, azul',[RU0,RU1],'esfera 0: painel azul atrás da frente, az -14,5 a -7, topo a 10,5 m depois de descontar os 2° de inclinação dessa foto (**erro meu:** sem isso eu li 11,6 m e disse que o painel não cabia no arco; cabe); a parte oeste não é vista em 2024 e segue a mesma cor','estimada')
# ===== bancos, vasos, lixeiras =====
# 14/12/2026: a ponta sul do banco leste do meio estava em -3,75. A base da face da ponta, vista de frente pela esfera 14 (a 2,9 m), fica em el -31,2
# no rumo -73,9: v -4,58; a esfera 13 vê a ponta em az 40,4 (v -4,6; mediana da auditoria 0,25°) e a 16 em az 160,6 (v -4,43). A 12 olha ao longo
# do banco (0,8° de az por 0,55 m) e não decide. O tapete fica logo ao sul da ponta (esferas 14 e 16), onde o modelo punha o banco
BANC=[('E',-27.55,-21.85),('E',-20.27,-13.84),('E',-11.13,-4.55),('W',-28.4,-21.79),('W',-20.2,-13.77),('W',-11.03,-4.5)]  # 23/12/2026: pontas relidas no plano da frente (13, 12, 10, 45, 43 e 44), 0,50 m à frente da parede: ali o pé da frente cai em z 0 a ±3 cm
for lado_,a0_,a1_ in BANC:
    for x_ in VAOS:
        if int(x_['nivel'])==0 and x_['parede']==lado_ and float(x_['a0'])<a1_-.01 and float(x_['a1'])>a0_+.01:raise SystemExit(f'banco barra a porta {x_["id"]}: {lado_} {a0_} {a1_}')
for lado,a0,a1 in BANC:
    if lado=='S':caixa_tex(a0,a1,VS-.5,VS,0,.45)
    elif lado=='E':caixa_tex(UE-.5,UE,a0,a1,0,.45)
    else:caixa_tex(UW,UW+.5,a0,a1,0,.45)
reg('bancos','bancos de pastilha',[x[0] for x in BANC],'elevações retificadas das paredes leste e oeste, esferas 13 e 12: trechos contínuos entre as portas, em nenhum lugar na frente de uma porta (o script testa); frentes pelo contorno do piso; a parede sul não tem banco; a ponta sul do banco leste do meio passou de -3,75 a -4,55 em 14/12/2026 (esferas 14, 13 e 16)','medida')
# extintores do pátio, 23/12/2026 (faltavam): corpo vermelho de 0,16 × 0,42 m, topo a 1,5 m do piso, válvula preta; a mangueira e a placa não foram modeladas
EXT=[('W',0,-21.86,'13 e 12'),('W',0,-5.58,'13, 12, 10 e 15'),('E',0,-28.07,'10 e 13'),('E',0,-4.3,'13 e 14'),('W',1,-14.62,'12, 43, 44, 46 e 47'),('E',1,-19.86,'47; placa vista também pela 43 e pela 45'),('S',1,-1.6,'13, 43, 44 e 47')]  # 24/12/2026: saiu o de W1, v −5,01: o que a 48 mostra sobre o quadrado do piso é a caixa de hidrante
for par_,nv_,s_,ev_ in EXT:
    ex_,c_,_,_,sg_,z0_=plano(par_,nv_);p_=lambda z_:(c_-sg_*.1,s_,z0_+z_) if ex_=='u' else (s_,c_-sg_*.1,z0_+z_)
    cil(p_(1.),p_(1.42),.08,(.75,.06,.06),10);cil(p_(1.42),p_(1.5),.035,(.08,.08,.09),6);reg(f'extintor_{par_}{nv_}_{abs(round(s_))}','extintor',[par_,nv_,s_],'esferas '+ev_+', nas paredes retificadas','medida')
VAS=[(13,-158.,-14.5),(13,-27.7,-12.),(13,34.,-9.7),(13,134.,-11.8)]
for i,(e,azm,el) in enumerate(VAS):
    su,sv,sh=geo.pose_gerador(e)[:3];D=H0/math.tan(math.radians(-el));t_=math.radians(sh+azm-AX);u=su+(D+.2)*math.cos(t_);v=sv+(D+.2)*math.sin(t_);PV=[(0,.16),(.18,.22),(.42,.29),(.62,.33),(.7,.34),(.72,.3)]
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
# andar de cima, 23/12/2026 (chao retificado, chaog.py): cinco vasos altos com palmeira, quadrados sob os extintores e lixeira; faltavam todos
for i,(u,v,ev_) in enumerate(((-.05,-2.35,'47 (0,08; −2,42) e 48 (−0,17; −2,28)'),(8.35,-2.3,'47 (8,12; −2,38) e 46 (8,58; −2,22)'),(14.31,-19.93,'44'),(14.51,-10.2,'46'),(-5.6,-10.95,'45 (−5,62; −11,16) e 48 (−5,55; −10,73)'),(-5.02,-20.93,'45'))):
    PV=[(0,.13),(.1,.15),(.45,.2),(.8,.23),(.88,.22),(.9,.2)];rng=np.random.default_rng(40+i)
    for (z0_,r0_),(z1_,r1_) in zip(PV,PV[1:]):
        for k_ in range(14):
            t0,t1=k_/14*2*np.pi,(k_+1)/14*2*np.pi;quad(*[(u+r_*math.cos(t_),v+r_*math.sin(t_),FF+z_) for r_,t_,z_ in ((r0_,t0,z0_),(r0_,t1,z0_),(r1_,t1,z1_),(r1_,t0,z1_))],tuple(np.array(COR['vaso'])*(.9+.1*abs(math.cos(t0)))))
    cil((u,v,FF+.82),(u,v,FF+.86),.19,(.2,.15,.1),14)
    for k in range(13):
        t2=k/13*2*np.pi+rng.uniform(-.2,.2);L_=rng.uniform(.4,.62);h_=rng.uniform(.8,1.3);d2=np.array([math.cos(t2),math.sin(t2),0]);lt=np.array([-d2[1],d2[0],0]);cr=lambda s_:np.array([u,v,FF+.85])+d2*L_*s_+np.array([0,0,h_*(s_*1.5-.8*s_*s_)]);c_=tuple(np.array(COR['folha'])*rng.uniform(.75,1.45))
        for s_ in np.linspace(0,.9,7):
            a_,b_=cr(s_),cr(s_+.1);quad(a_-lt*.012,a_+lt*.012,b_+lt*.012,b_-lt*.012,c_)
            if s_>.2:
                for sg_ in (-1,1):tri([a_-d2*.03,a_+d2*.05,a_+lt*sg_*.24*(1.15-s_)+d2*.08-np.array([0,0,.08])],c_)
    reg(f'vaso_sup{i+1}','vaso alto com planta',[u,v,FF],'contato com o piso de cima no chão retificado: esfera(s) '+ev_+'; altura de 0,90 e boca de 0,42 m pela 47; palmeira desenhada','medida')
for nm_,(a0_,a1_,b0_,b1_),ev_ in (('S',(-2.05,-1.09,-1.37,-.36),'47 e 48'),('L',(14.57,15.48,-20.4,-19.44),'44'),('O1',(-7.1,-6.17,-15.07,-14.1),'45'),('O2',(-7.02,-6.1,-5.49,-4.53),'48')):
    caixa(a0_,a1_,b0_,b1_,FF,FF+.012,(.78,.58,.1));caixa(a0_+.15,a1_-.15,b0_+.15,b1_-.15,FF+.012,FF+.016,(.72,.14,.1));reg('quadrado_'+nm_,'quadrado de extintor no piso de cima',[a0_,a1_,b0_,b1_],'chão retificado: '+ev_,'medida')
caixa(15.12,15.5,-5.2,-4.7,FF,FF+.75,(.05,.05,.06));caixa(15.1,15.52,-5.22,-4.68,FF+.75,FF+.8,(.25,.42,.38))
for i,(e,azm,el,col) in enumerate(((13,-167.5,-16.5,(.05,.05,.06)),(13,-9.5,-13.5,(.05,.45,.3)))):
    su,sv,sh=geo.pose_gerador(e)[:3];D=H0/math.tan(math.radians(-el));t_=math.radians(sh+azm-AX);u=su+D*math.cos(t_);v=sv+D*math.sin(t_);caixa(u-.25,u+.25,v-.25,v+.25,0,.8,col);reg(f'lixeira{i+1}','lixeira',[round(u,2),round(v,2)],f'esfera {e}, az {azm}°, el {el}°','estimada')
# ===== carteira: uma peça só, repetida por instância (x direita, y frente, z cima) =====
DV=[];DC=[];DI=[]
def d3(p):
    p=np.asarray(p,float);return [float(p[0]),float(p[2]),float(-p[1])]
def dtri(a_,b_,c_,col):
    k=len(DV);a_,b_,c_=[np.array(x,float) for x in (a_,b_,c_)];n=np.cross(b_-a_,c_-a_);nn=np.linalg.norm(n);l=.82+.18*abs(n[2])/max(nn,1e-9);DV.extend([d3(a_),d3(b_),d3(c_)]);DC.extend([[x*l for x in col]]*3);DI.extend([k,k+1,k+2])
def dquad(a_,b_,c_,d_,col):dtri(a_,b_,c_,col);dtri(a_,c_,d_,col)
def dcil(p0,p1,r,col,n=4):
    p0=np.array(p0,float);p1=np.array(p1,float);d=p1-p0;d/=np.linalg.norm(d);e=np.cross(d,[0,0,1.]);e=e if np.linalg.norm(e)>.1 else np.cross(d,[1.,0,0]);e/=np.linalg.norm(e);f=np.cross(d,e)
    for i in range(n):
        t0,t1=i/n*2*np.pi,(i+1)/n*2*np.pi;c0=e*math.cos(t0)+f*math.sin(t0);c1=e*math.cos(t1)+f*math.sin(t1);dquad(p0+r*c0,p0+r*c1,p1+r*c1,p1+r*c0,col)
def dprisma(pol,z0,z1,cima,lado):
    Pm=np.mean(pol,0)
    for i in range(len(pol)):
        a_,b_=pol[i],pol[(i+1)%len(pol)];dtri((Pm[0],Pm[1],z1),(a_[0],a_[1],z1),(b_[0],b_[1],z1),cima);dtri((Pm[0],Pm[1],z0),(b_[0],b_[1],z0),(a_[0],a_[1],z0),cima);dquad((a_[0],a_[1],z0),(b_[0],b_[1],z0),(b_[0],b_[1],z1),(a_[0],a_[1],z1),lado)
AZD=(.05,.17,.55);AZE=(.04,.13,.44);BRC=(.9,.9,.87);BOR=(.8,.68,.3);ACO=(.62,.63,.65)
# assento: quadrado arredondado, com a borda da frente caída
sq=[(.22*math.copysign(abs(math.cos(t))**.45,math.cos(t)),.21*math.copysign(abs(math.sin(t))**.45,math.sin(t))) for t in np.linspace(0,2*np.pi,16,endpoint=False)]
dprisma(sq,.43,.465,AZD,AZE)
# encosto: casca curva
for i in range(6):
    x0,x1=-.21+.07*i,-.21+.07*(i+1);y_=lambda x:-.27+.28*x*x
    for z0_,z1_ in ((.58,.66),(.66,.77),(.77,.875)):
        enc=lambda x,z:max(0.,abs(x)-.13)*(max(0.,z-.8)/.075)*1.1
        A_=(x0,y_(x0),z0_);B_=(x1,y_(x1),z0_);C_=(x1,y_(x1),z1_-enc(x1,z1_));D_=(x0,y_(x0),z1_-enc(x0,z1_));dquad(A_,B_,C_,D_,AZD);off=np.array([0,-.018,0]);dquad(np.array(B_)+off,np.array(A_)+off,np.array(D_)+off,np.array(C_)+off,AZE)
    dquad((x0,y_(x0),.875-enc(x0,.875)),(x1,y_(x1),.875-enc(x1,.875)),(x1,y_(x1)-.018,.875-enc(x1,.875)),(x0,y_(x0)-.018,.875-enc(x0,.875)),AZE)
# prancheta: lida nas esferas 50 e 51: larga na frente, braço à direita, recorte curvo para o corpo
pr=[(.13,-.1),(.31,-.13),(.355,-.06),(.355,.27),(.29,.37),(-.17,.37),(-.235,.31),(-.215,.2),(-.1,.17),(.03,.11),(.1,.03)]
Pm=np.array((.2,.22))
for i in range(len(pr)):
    a_,b_=pr[i],pr[(i+1)%len(pr)];dtri((Pm[0],Pm[1],.74),(a_[0],a_[1],.74),(b_[0],b_[1],.74),BRC);dtri((Pm[0],Pm[1],.722),(b_[0],b_[1],.722),(a_[0],a_[1],.722),(.72,.72,.7));dquad((a_[0],a_[1],.722),(b_[0],b_[1],.722),(b_[0],b_[1],.74),(a_[0],a_[1],.74),BOR)
# estrutura em tubo: pernas abertas, travessas, encosto e braço da prancheta
for x_,y_a,y_b in ((-.2,.19,.25),(.2,.19,.25),(-.2,-.17,-.23),(.2,-.17,-.23)):dcil((x_,y_a,.44),(x_*1.04,y_b,0),.011,ACO)
for x_ in (-.208,.208):dcil((x_,.25,.012),(x_,-.23,.012),.009,ACO)
dcil((-.2,.15,.42),(.2,.15,.42),.009,ACO);dcil((-.2,-.15,.42),(.2,-.15,.42),.009,ACO)
dcil((0,-.2,.43),(0,-.262,.6),.012,ACO);dcil((.22,.2,.44),(.27,.17,.72),.012,ACO);dcil((.2,.12,.3),(.22,.2,.44),.009,ACO)
# cesta de arame sob o assento
for x0_,x1_,y0_,y1_ in ((-.17,.17,.14,.14),(-.17,.17,-.13,-.13),(-.17,-.17,-.13,.14),(.17,.17,-.13,.14),(-.06,-.06,-.13,.14),(.06,.06,-.13,.14)):dcil((x0_,y0_,.14),(x1_,y1_,.14),.004,ACO,3)
for x_,y_ in ((-.17,.14),(.17,.14),(-.17,-.13),(.17,-.13)):dcil((x_,y_,.14),(x_,y_,.42),.005,ACO,3)
DINST=[]
# ===== salas de aula: 3 medidas (Sala 06, 15 e 17) e as demais pelo padrão, com limites por portas e paredes externas =====
VJE=(.16,.19,.21);VJO=(.17,.23,.35);TPar=(.88,.88,.85);TAz=(.82,.8,.72);MAD=(.62,.38,.16);RODA=(.2,.18,.16);BCO=(.9,.9,.88);VERM=(.55,.08,.08);NAVY=(.2,.25,.42);NCOL=[];DADO_S=1.37;BW=(.92,.92,.9)
JAN_F={0:dict(foto=(11,-96,-48,-12,7)),1:dict(foto=(51,35,58,-4.8,4.8))}
def retang(a,b):return not(a[1]<=b[0] or b[1]<=a[0] or a[3]<=b[2] or b[3]<=a[2])
def sala(eixo,c,sg,a0,a1,z0,x,cfg):
    fl=cfg.get('fl',0.);DS=cfg.get('ds',5.7);zf=z0+fl;ZFs=cfg.get('zf',3.1);cc=c+sg*ESP;b0,b1=float(x['a0']),float(x['a1']);L=a1-a0
    X=lambda s0,s1,d0,d1,z_0,z_1,col:cxl(eixo,cc,sg,s0,s1,d0,d1,zf+z_0,zf+z_1,col)
    pt=lambda s_,d_,z_:(cc+sg*d_,s_,zf+z_) if eixo=='u' else (s_,cc+sg*d_,zf+z_)
    if eixo=='u':GP['sala'].append((min(cc,cc+sg*DS),max(cc,cc+sg*DS),a0,a1,zf+.012))
    else:GP['sala'].append((a0,a1,min(cc,cc+sg*DS),max(cc,cc+sg*DS),zf+.012))
    COMODOS[x['id']]=GP['sala'][-1]
    # laje do piso e forro são lajes da célula (prioridade 3); o vazio da célula vai do piso ao forro e corta as outras lajes (etapa 2)
    XL=lambda nm,z_0,z_1,col:laje(f"{nm}_{x['id']}",*cxl_b(eixo,cc,sg,a0,a1,0,DS,zf+z_0,zf+z_1),col,x['id'],3)
    XL('laje_piso',-.14-fl,.0,COR['teto']);XL('forro',ZFs,ZFs+.08,(.83,.85,.83));VAZIOS[x['id']]=tuple(COMODOS[x['id']][:4])+(zf,zf+ZFs)
    BAND=((0,.08,RODA),(.08,DADO_S,TAz),(DADO_S,ZFs,TPar))
    def W_(p,i_,f_,o0,o1,z_0,z_1,col):
        "caixa encostada na parede p: i_,f_ ao longo dela; o0,o1 para dentro da sala"
        if p=='f0':X(i_,f_,o0,o1,z_0,z_1,col)
        elif p=='fD':X(i_,f_,DS-o1,DS-o0,z_0,z_1,col)
        elif p=='a0':X(a0+o0,a0+o1,i_,f_,z_0,z_1,col)
        else:X(a1-o1,a1-o0,i_,f_,z_0,z_1,col)
    # célula: as quatro paredes são lâminas (modelo celular, etapa 1). f0 é a parede do corredor, entidade do corredor: a sala só
    # registra o acabamento no lado dela. fD e as laterais sem vizinho são lâminas desta sala (0,12). Lateral com divisória:
    # lâmina de espessura inteira, desenhada pelo dono do corpo (lado_a) na extensão dele e pelo outro só no excesso.
    ON='v' if eixo=='u' else 'u';S_=lambda d_:cc+sg*d_  # ON: eixo da normal das laterais; S_: d local → coordenada absoluta
    def face_int(p):
        "(eixo da normal, coordenada, sentido) da face da parede p que dá para dentro da sala"
        if p=='f0':return eixo,cc,sg
        if p=='fD':return eixo,S_(DS),-sg
        return (ON,a0,1) if p=='a0' else (ON,a1,-1)
    def L_(p,q0,q1,o0,o1,z_0,z_1,col,sub):
        "lâmina da parede p desta sala, em coordenadas locais como W_: q0..q1 ao longo dela, o0..o1 para dentro, z acima do piso"
        if p=='fD':lamina(eixo,S_(DS-o1),S_(DS-o0),q0,q1,zf+z_0,zf+z_1,col,x['id'],sub)
        elif p=='a0':lamina(ON,a0+o0,a0+o1,S_(q0),S_(q1),zf+z_0,zf+z_1,col,x['id'],sub)
        else:lamina(ON,a1-o1,a1-o0,S_(q0),S_(q1),zf+z_0,zf+z_1,col,x['id'],sub)
    def muro(p,fur):
        (t0,t1)=(a0,a1) if p in('f0','fD') else (0,DS);n_,pl_,sen_=face_int(p);s0_,s1_=(t0,t1) if p in('f0','fD') else (S_(t0),S_(t1))
        for z_0,z_1,col in BAND:acab(n_,pl_,sen_,s0_,s1_,zf+z_0,zf+z_1,col,x['id'])  # acabamento da sala no lado da parede que dá para ela
        if p=='f0':  # sem parede modelada atrás (ex.: ponta além do corredor): fecho de 5 mm desta sala, registrado como peça
            fc_=[r for z_0,z_1,col in BAND for r in fecho(n_,pl_,sen_,s0_,s1_,zf+z_0,zf+z_1,vaos_parede(x,z0),col,x['id'])]
            if fc_:reg('fecho_'+x['id'],'fecho sem parede atrás',[eixo,round(pl_,3)]+[[round(v_,2) for v_ in r] for r in fc_],'lado da sala na parede do corredor sem parede modelada atrás: lâmina de 5 mm da sala (a parede real ali não foi modelada)','inferida')
        dv=cfg.get('div_'+p);esp=0. if p=='f0' else (.12 if dv is None else (dv[0] if dv[2] else 0.))  # 0: corpo de outra entidade
        def faixa(q0,q1,zl,zh):
            if q1-q0<.005:return
            if esp:
                for z_0,z_1,col in BAND:
                    l,h=max(z_0,zl),min(z_1,zh)
                    if h>l:L_(p,q0,q1,-esp,0,l,h,col,dv is None)  # parede própria: subordinada; divisória: principal
            if zl<=.69 and zh>=.75:W_(p,q0,q1,0,.015,.69,.75,MAD)
        pos=t0
        for h0,h1,zh0,zh1 in sorted(fur):
            faixa(pos,h0,0,ZFs);faixa(h0,h1,0,zh0);faixa(h0,h1,zh1,ZFs);pos=h1
        faixa(pos,t1,0,ZFs)
    pjan,jl=cfg['jan'];jz0,jz1=cfg['jz']
    muro('f0',[(b0,b1,0,float(x['z1']))]);
    for p in ('fD','a0','a1'):muro(p,[(q0,q1,jz0,jz1) for q0,q1 in jl] if p==pjan else [])
    n_,pl_,sen_=face_int(pjan)
    for q0,q1 in jl:furo(n_,pl_,sen_,*((q0,q1) if pjan=='fD' else (S_(q0),S_(q1))),zf+jz0,zf+jz1,x['id'])  # a janela é vão da parede que estiver atrás
    for p in ('a0','a1'):  # divisória de que esta sala não é dona: o corpo onde o dono não tem parede (excesso) é desta sala
        dv=cfg.get('div_'+p)
        if not dv:continue
        assert p!=pjan,(x['id'],'janela numa divisória')
        te_,(DSn,zn0,zn1),dono_=dv
        if dono_:continue
        for q0,q1,zl,zh in excesso(DS,fl,fl+ZFs,DSn,zn0,zn1):
            for z_0,z_1,col in BAND:
                l,h=max(z_0,zl-fl),min(z_1,zh-fl)
                if h>l:L_(p,q0,q1,-te_,0,l,h,col,False)
    foto=cfg.get('foto')
    # peitoril (BW, de jz0 − 0,035 a jz0): só do lado da sala (0 a 0,05). Até 08/12/2026 entrava 1 cm na parede, e o topo dele ficava
    # no plano do fundo do vão, de outra cor: empate (z-fighting) de 2 a 53 raios por janela, achado por empates.py
    for k_,(q0,q1) in enumerate(jl):
        W_(pjan,q0,q1,-.06,-.01,jz0,jz0+.045,BW);W_(pjan,q0,q1,-.06,-.01,jz1-.045,jz1,BW);W_(pjan,q0-.03,q1+.03,0.,.05,jz0-.035,jz0,BW)
        for m_ in range(5):
            s_=q0+(q1-q0)*m_/4;W_(pjan,s_-.022,s_+.022,-.06,-.01,jz0,jz1,BW)
        P0=(lambda s_,o_,z_:pt(s_,DS+o_,z_)) if pjan=='fD' else ((lambda d_,o_,z_:pt(a0-o_,d_,z_)) if pjan=='a0' else (lambda d_,o_,z_:pt(a1+o_,d_,z_)))
        GL.append((P0(q0,.03,jz0),P0(q1,.03,jz0),P0(q1,.03,jz1),P0(q0,.03,jz1)))
        A_=np.array(P0(q0,.11,jz0));B_=np.array(P0(q1,.11,jz0))
        if foto:sup(f"vista_{x['id']}_{k_}",A_,B_-A_,(0,0,jz1-jz0),110,[foto],f'vista pela janela, esfera {foto}','medida',rg=False)
        else:sup_crop('jan',A_,B_-A_,(0,0,jz1-jz0),*JAN_F[1 if z0>1 else 0]['foto']);SF[-1]['frente']=np.subtract(P0(q0,.09,jz0),P0(q0,.11,jz0))  # vale de dentro da sala
        # verso do painel "vista pela janela": o visualizador desenha as duas faces, e de fora aparecia a foto espelhada (achado em
        # 08/12/2026: pela abertura da chapa azul leste e pela ponta sul dela; e, do corredor oeste, nas esferas 22, 26, 28, 49 e 53).
        # Tampa opaca 1 cm por fora do painel, voltada para fora; de dentro o painel fica na frente. Cor: janela que dá para o
        # corredor oeste (normal para −u), VJO, mediana dos vidros com caixilho e grade nas esferas 26 e 28; a janela da M_W12 vista de
        # frente pela esfera 49 (3,9 m) leva a própria foto; as outras (leste, laterais), que nenhuma foto mostra por fora, VJE (suposta)
        fo_=np.subtract(P0(q0,.13,jz0),P0(q0,.11,jz0));A2_=np.array(P0(q0,.12,jz0));B2_=np.array(P0(q1,.12,jz0))
        if x['id']=='M_W12' and min(q0,q1)<=-6.2<=max(q0,q1):sup(f"verso_{x['id']}_{k_}",A2_,B2_-A2_,(0,0,jz1-jz0),110,[49],'lado de fora da janela, esfera 49 a 3,9 m','medida')
        else:qo(P0(q0,.12,jz0),P0(q1,.12,jz0),P0(q1,.12,jz1),P0(q0,.12,jz1),VJO if fo_[0]<0 and abs(fo_[1])<.001 else VJE,fo_)
    for fs in (.25,.5,.75):
        for fd in (.3,.7):
            s_=a0+L*fs;d_=DS*fd;X(s_-.6,s_+.6,d_-.09,d_+.09,ZFs-.05,ZFs,(.82,.82,.8));X(s_-.56,s_+.56,d_-.05,d_+.05,ZFs-.06,ZFs-.05,(1.,1.,.97))
    if 'viga' in cfg:
        s0_,s1_,zv_=cfg['viga'];X(s0_,s1_,0,DS,zv_,ZFs,(.84,.86,.84))
    # lousa: moldura, branco, aparador; nas fotos 11 e 51 a borda de baixo é em arco
    lz=cfg['lousa'];p_=lz['p'];lc=(lz['i']+lz['f'])/2;lh=(lz['f']-lz['i'])/2;af=lz.get('af',0.)  # af: afastamento da parede
    nseg=30
    for k_ in range(nseg):
        q0=lz['i']+2*lh*k_/nseg;q1=q0+2*lh/nseg;mq=(q0+q1)/2;zb=lz['z0']+(lz.get('zm',lz['z0'])-lz['z0'])*(1-((mq-lc)/lh)**2);W_(p_,q0,q1,af,af+.035,zb-.035,lz['z1']+.035,lz['cor']);W_(p_,q0,q1,af+.035,af+.045,zb,lz['z1'],BCO);W_(p_,q0,q1,af,af+.08,zb-.035,zb,lz['cor'])
    W_(p_,lz['i']-.035,lz['i'],af,af+.04,lz['z0']-.035,lz['z1']+.035,lz['cor']);W_(p_,lz['f'],lz['f']+.035,af,af+.04,lz['z0']-.035,lz['z1']+.035,lz['cor'])
    pv,v0_,v1_,zv0,zv1=cfg['tv'];W_(pv,v0_,v1_,0,.08,zv0,zv1,(.05,.05,.06))
    pa,ac0,ac1,zac0,zac1=cfg['ac'];W_(pa,ac0,ac1,0,.2,zac0,zac1,(.93,.93,.92))
    # ventilador de parede: base, gaiola e 3 pás
    pf,fd_,zv=cfg['fan']
    def Pf(off,d_,z_):
        if pf=='f0':return pt(d_,off,z_)
        if pf=='fD':return pt(d_,DS-off,z_)
        if pf=='a0':return pt(a0+off,d_,z_)
        return pt(a1-off,d_,z_)
    cil(Pf(0,fd_,zv),Pf(.2,fd_,zv),.05,(.1,.1,.11),8)
    for r_ in (.42,.23):
        for k_ in range(14):
            t0,t1=k_/14*2*np.pi,(k_+1)/14*2*np.pi;cil(Pf(.23,fd_+r_*math.cos(t0),zv+r_*math.sin(t0)),Pf(.23,fd_+r_*math.cos(t1),zv+r_*math.sin(t1)),.006,(.12,.12,.13),3)
    for k_ in range(3):
        t0=k_/3*2*np.pi+.5;tri([Pf(.22,fd_+.03*math.cos(t0),zv+.03*math.sin(t0)),Pf(.22,fd_+.33*math.cos(t0-.33),zv+.33*math.sin(t0-.33)),Pf(.22,fd_+.33*math.cos(t0+.33),zv+.33*math.sin(t0+.33))],(.08,.08,.09))
    pl_,l0,l1=cfg['lixo'];lm=(l1-l0)/4
    for q_,cl_ in ((l0+lm,(.05,.05,.05)),(l1-lm,(.03,.36,.22))):
        P_=(lambda q,z_:pt(q,.2,z_)) if pl_=='f0' else ((lambda q,z_:pt(a0+.2,q,z_)) if pl_=='a0' else ((lambda q,z_:pt(a1-.2,q,z_)) if pl_=='a1' else (lambda q,z_:pt(q,DS-.2,z_))));cil(P_(q_,0),P_(q_,.3),.16,cl_,12)
    # mesa do professor e cadeira vermelha
    m0,m1,md0,md1=cfg['mesa'];X(m0,m1,md0,md1,.72,.76,BCO);X(m0+.02,m1-.02,md0+.01,md0+.03,.3,.72,(.72,.72,.72))
    for ss in (m0+.04,m1-.04):
        for dd in (md0+.04,md1-.04):X(ss-.015,ss+.015,dd-.015,dd+.015,0,.72,(.62,.63,.65))
    cs,cd=cfg['cad'];X(cs-.18,cs+.18,cd-.18,cd+.18,.43,.47,VERM);ax_=cfg.get('cad_enc','d')
    if ax_=='d':X(cs-.18,cs+.18,cd+.18,cd+.22,.5,.85,VERM)
    else:X(cs+.18,cs+.22,cd-.18,cd+.18,.5,.85,VERM)
    for ss,dd in ((-.15,-.15),(.15,-.15),(-.15,.15),(.15,.15)):X(cs+ss-.01,cs+ss+.01,cd+dd-.01,cd+dd+.01,0,.43,(.1,.1,.11))
    # crucifixo e quadro
    pc,qc,zc=cfg['cruz'];W_(pc,qc-.02,qc+.02,0,.03,zc-.28,zc+.28,(.32,.18,.08));W_(pc,qc-.2,qc+.2,0,.03,zc+.02,zc+.07,(.32,.18,.08))
    pq,q0,q1,zq0,zq1=cfg['quadro'];W_(pq,q0,q1,0,.02,zq0,zq1,(.72,.6,.32))
    for s_,zh in cfg.get('hex',()):
        pol=[(.22*math.cos(t_),.22*math.sin(t_)) for t_ in np.linspace(0,2*np.pi,6,endpoint=False)];prisma(pol,pt(s_,.015,zh),(0,1,0) if eixo=='u' else (1,0,0),(0,0,1),(sg,0,0) if eixo=='u' else (0,sg,0),.015,(.8,.6,.25))
    # carteiras: sem bater em mesa, janela, parede nem porta
    cols,rows,olha=cfg['cols'],cfg['rows'],cfg['olha'];fw={'a0':(-1,0),'a1':(1,0),'f0':(0,-1),'fD':(0,1)}[olha]
    soli=[(m0,m1,md0,md1),(cs-.22,cs+.22,cd-.22,cd+.22)];pas=cfg.get('passagem',(b0,b1));porta_d=(pas[0]-.2,pas[1]+.2,0.,cfg.get('livre',1.1));ok_=[]
    for s_ in cols:
        for d_ in rows:
            rl=(s_-.34,s_+.34,d_-.34,d_+.34)
            if any(retang(rl,r_) for r_ in soli) or retang(rl,porta_d) or rl[0]<a0+.02 or rl[1]>a1-.02 or rl[3]>DS-.02 or rl[2]<.02:continue
            ok_.append(rl);w_=pt(s_,d_,0);fu,fv=(fw[0],fw[1]*sg) if eixo=='v' else (fw[1]*sg,fw[0]);DINST.append((w_[0],w_[1],zf,fu,fv))
    for i,a_ in enumerate(ok_):
        for b_ in soli+ok_[i+1:]:
            if retang(a_,b_):NCOL.append((x['id'],a_,b_))
    return len(ok_)
H06=[(-8.46,2.69),(-8.09,2.47),(-7.71,2.25),(-7.36,2.47),(-6.96,2.25),(-6.59,2.04),(-8.84,2.04),(-8.46,1.81),(-8.09,2.04),(-7.71,1.84),(-6.96,1.84)]
MED={
 # E_12: lousa afastada 0,045 da parede (af): na esfera 11 a folha aberta da porta fica rente à parede a0 e passa por trás da borda
 # esquerda da lousa (as venezianas da folha aparecem sob a bandeja e à direita da borda); afastamento inferido (folha de 0,04 + folga),
 # não medido. Até 08/12/2026 a lousa encostava na parede e a folha (aberta a 90°) a atravessava: faces coplanares em v −12,29.
 'E_12':dict(medida=11,foto=11,jan=('fD',[(-11.68,-8.99),(-8.14,-5.44)]),jz=(1.1,2.12),lousa=dict(p='a0',i=.58,f=5.46,z0=.54,zm=.73,z1=2.01,cor=MAD,af=.045),tv=('a0',2.36,3.56,2.07,2.72),ac=('a1',2.46,3.56,2.75,3.05),fan=('a0',.7,2.72),lixo=('a0',2.05,2.51),mesa=(-12.12,-10.89,4.49,5.11),cad=(-11.66,5.32),cruz=('f0',-10.73,2.35),quadro=('f0',-10.78,-10.58,1.75,2.08),hex=H06,viga=(-7.55,-7.25,2.8),cols=[-10.27+.73*k for k in range(7)],rows=[1.02,2.11,3.09,4.32,5.33],olha='a0',livre=.9),
 'M_S15':dict(medida=50,foto=50,jan=('fD',[(2.65,5.34),(6.05,8.72)]),jz=(1.05,2.1),lousa=dict(p='a0',i=1.18,f=6.,z0=.83,z1=1.98,cor=NAVY),tv=('a0',2.97,4.37,2.04,2.87),ac=('a1',3.07,4.12,2.6,2.97),fan=('a0',1.81,2.6),lixo=('a0',2.17,2.77),mesa=(2.62,3.85,5.5,6.06),cad=(3.24,6.4),cruz=('f0',5.81,2.32),quadro=('f0',5.69,5.94,1.72,2.),cols=[4.18+.8*k for k in range(6)],rows=[.52+.95*k for k in range(7)],olha='a0',passagem=(3.22,4.2)),
 'M_S17':dict(medida=51,foto=51,jan=('a0',[(.56,3.27),(3.87,6.62)]),jz=(1.07,2.13),lousa=dict(p='f0',i=-12.18,f=-7.45,z0=.57,zm=.76,z1=2.01,cor=MAD),tv=('f0',-10.85,-9.05,2.07,2.7),ac=('fD',-10.01,-8.89,2.26,2.63),fan=('f0',-7.92,2.57),lixo=('f0',-8.39,-7.75),mesa=(-11.55,-10.2,.26,1.02),cad=(-11.8,.64),cad_enc='s',cruz=('a1',1.6,2.38),quadro=('a1',1.5,1.72,1.76,2.07),cols=[-6.02-.93*k for k in range(7)],rows=[2.05+.8*k for k in range(7)],olha='f0'),
}
def padrao(x,cf):
    "sala sem foto: repete o arranjo da Sala 06: lousa na parede lateral junto à porta, janelas no fundo"
    a0_,a1_=cf['lim'];b0,b1=float(x['a0']),float(x['a1']);DS=cf.get('ds',5.7);L=a1_-a0_;lado='a0' if (b0-a0_)<=(a1_-b1) else 'a1';ld=min(.56,.5);lf=min(ld+4.7,DS-.35);q=L*.35
    # ar-condicionado e ventilador descem com o forro (dz = zf − 3,10; só a M_S14, de forro a 2,77, usa padrao com forro mais baixo): até
    # 08/12/2026 ficavam nas alturas da Sala 06 e o ar-condicionado (2,60–2,95) e a gaiola do ventilador (topo 3,07) furavam o forro.
    # A TV (2,07–2,72) cabe e fica: descida, ela cairia na frente da lousa (topo 2,01), como aconteceu num build intermediário
    dz=min(0.,cf.get('zf',3.1)-3.1)
    d=dict(cf);d.update(ds=DS,jan=('fD',[(a0_+L*.08,a0_+L*.08+q),(a1_-L*.08-q,a1_-L*.08)]),jz=(1.1,2.12),lousa=dict(p=lado,i=ld,f=lf,z0=.54,zm=.73,z1=2.01,cor=MAD),tv=(lado,DS/2-.6,DS/2+.6,2.07,2.72),ac=('a1' if lado=='a0' else 'a0',DS/2-.5,DS/2+.5,2.6+dz,2.95+dz),fan=(lado,.67 if ld<.67 else ld,2.65+dz),lixo=(lado,1.9,2.4),cruz=('f0',(b1+1.1) if b1+1.1<a1_-.3 else b0-1.1,2.35),quadro=('f0',((b1+1.1) if b1+1.1<a1_-.3 else b0-1.1)-.1,((b1+1.1) if b1+1.1<a1_-.3 else b0-1.1)+.1,1.75,2.08),olha=lado)
    if lado=='a0':
        d['mesa']=(a0_+.25,a0_+.85,DS-1.75,DS-.55);d['cad']=(a0_+.55,DS-.3);cols=[a0_+1.55+.75*k for k in range(int((L-1.9)/.75))]
    else:
        d['mesa']=(a1_-.85,a1_-.25,DS-1.75,DS-.55);d['cad']=(a1_-.55,DS-.3);cols=[a1_-1.55-.75*k for k in range(int((L-1.9)/.75))]
    d['cols']=cols;d['rows']=[1.0+1.05*k for k in range(int((DS-1.4)/1.05))];return d
ncart=0
for x in VAOS:
    if x['id'] not in SALAS:continue
    # geometria (lim, ds, fl, zf) só em SALAS; MED só o arranjo interno das salas medidas
    cf=({**SALAS[x['id']],**MED[x['id']]} if x['id'] in MED else padrao(x,SALAS[x['id']]));a0_,a1_=cf['lim'];nv=int(x['nivel']);eixo,c,_,_,sg,z0=plano(x['parede'],nv);n_c=sala(eixo,c,sg,a0_,a1_,z0,x,cf);ncart+=n_c
    med=cf.get('medida');dim=f"{a1_-a0_:.2f} × {cf.get('ds',5.7):.2f} m";reg('sala_'+x['id'],'sala de aula',[eixo,a0_,a1_,round(z0,2),n_c],(f'{dim}; medida na esfera {med}: 4 rodapés, faixa de madeira a 0,72 m (confirma a escala), janelas, lousa e mesa em elevações retificadas' if med else f'{dim}; {SALAS[x["id"]].get("ev","limites deduzidos das portas e paredes externas; interior não fotografado")}'),'medida' if med else 'inferida')
print('carteiras',ncart,'colisões',len(NCOL),NCOL[:3]);assert not NCOL
reg('padrao_sala','padrão das salas',[3.1],'forro 3,1 m acima do piso do andar (razão de ângulos, 3,05 a 3,19); na Sala 17, com piso 0,33 m mais alto, 2,77 m; azulejo até 1,37 m; faixa de madeira a 0,72 m; lousas de 4,7 a 4,9 m','medida')
reg('carteira','carteira',[ncart],'peça única repetida; nas 3 salas medidas a grade (fileiras e passo) vem da planta retificada, sem a posição exata de cada uma; nas outras é padrão','estimada')
# ===== banheiros do térreo =====
AZU=(.86,.87,.86);BZ=(.34,.34,.33)
reg('laje_piso_banheiros','laje de piso dos banheiros',['z0−0,14 a z0','prioridade 3'],'como nas salas: o piso do banheiro (z0+0,01) ficava sem nada por baixo onde o chão do corredor é cortado pelo vazio da célula (raios das esferas 14 e 16 pela borda da porta do B_Fe); espessura como a das lajes das salas, não medida','inferida')
for x in VAOS:
    if x['id'] not in BANH:continue
    cf=BANH[x['id']];a0_,a1_=cf['lim'];eixo,c,_,_,sg,z0=plano(x['parede'],int(x['nivel']));cc=c+sg*ESP;D_=D_BANH;b0,b1=float(x['a0']),float(x['a1']);X=lambda s0,s1,d0,d1,z_0,z_1,col,zb=z0:cxl(eixo,cc,sg,s0,s1,d0,d1,zb+z_0,zb+z_1,col)
    GP['sala'].append((a0_,a1_,cc,cc+D_,z0+.01));COMODOS[x['id']]=GP['sala'][-1];laje('forro_'+x['id'],*cxl_b(eixo,cc,sg,a0_,a1_,0,D_,z0+Z_BANH,z0+Z_BANH+.06),(.85,.85,.83),x['id'],3);VAZIOS[x['id']]=tuple(COMODOS[x['id']][:4])+(z0,z0+Z_BANH)
    laje('laje_piso_'+x['id'],*cxl_b(eixo,cc,sg,a0_,a1_,0,D_,z0-.14,z0),COR['teto'],x['id'],3)  # etapa 3: como nas salas; sem ela, com o chão do corredor cortado pelo vazio da célula, não havia nada sob o piso do banheiro (a 1 cm), e o raio que entrava pela borda da porta seguia (esferas 14 e 16, banheiro feminino)
    # célula (modelo celular, etapa 1): a parede do corredor é do corredor, o banheiro só registra o acabamento no lado dele (antes,
    # pele de 5 mm na frente do pano só ao lado da porta); fundo e laterais sem vizinho são lâminas de 0,06 deste banheiro;
    # divisória: lâmina de espessura inteira, do dono do corpo (lado_a) na extensão dele, deste banheiro só no excesso.
    ON='v' if eixo=='u' else 'u';S_=lambda d_:cc+sg*d_;BB=((0,2.1,AZU),(2.1,Z_BANH,TPar))
    for zb0,zb1,col in BB:
        acab(eixo,cc,sg,a0_,a1_,z0+zb0,z0+zb1,col,x['id']);acab(eixo,S_(D_),-sg,a0_,a1_,z0+zb0,z0+zb1,col,x['id'])
        lamina(eixo,S_(D_),S_(D_+.06),a0_,a1_,z0+zb0,z0+zb1,col,x['id'],True)
    fc_=[r for zb0,zb1,col in BB for r in fecho(eixo,cc,sg,a0_,a1_,z0+zb0,z0+zb1,vaos_parede(x,z0),col,x['id'])]
    if fc_:reg('fecho_'+x['id'],'fecho sem parede atrás',[eixo,round(cc,3)]+[[round(v_,2) for v_ in r] for r in fc_],'lado do banheiro na parede do corredor sem parede modelada atrás: lâmina de 5 mm do banheiro','inferida')
    for lado,pl,sen in (('a0',a0_,1),('a1',a1_,-1)):
        for zb0,zb1,col in BB:acab(ON,pl,sen,S_(0),S_(D_),z0+zb0,z0+zb1,col,x['id'])
        dv=cf.get('div_'+lado);te_=.06 if dv is None else dv[0];fora=(pl-sen*te_,pl)  # a lâmina fica do lado de fora do banheiro
        if dv is None or dv[2]:pecas_=[(0.,D_,0.,Z_BANH)]
        else:pecas_=excesso(D_,0.,Z_BANH,dv[1][0],dv[1][1],dv[1][2])
        for q0,q1,zl,zh in pecas_:
            for zb0,zb1,col in BB:
                l,h=max(zb0,zl),min(zb1,zh)
                if h>l:lamina(ON,*fora,S_(q0),S_(q1),z0+l,z0+h,col,x['id'],dv is None)
    reg(cf['nome'],'banheiro '+cf['g'],[eixo,b0,b1,a0_,a1_],cf['ev']+'; interior não fotografado: só paredes de azulejo, sem louças',cf['st'])
    if x['id']=='B_Fe':
        sup('placa_fem',(10.63,VS-.01,2.21),(.37,0,0),(0,0,.17),400,[14,16],'placa e pictograma, esferas 14 e 16',rg=False);sup('picto_fem',(10.16,VS-.01,2.18),(.16,0,0),(0,0,.2),400,[16,14],'pictograma',rg=False)
# ===== entrada: hall, portaria, catracas e fachada; poses em data/rogacionista/poses_entrada.json =====
REC='rejunte contínuo e faixa tátil em u=7,45 entre as esferas 1, 3, 7 e 9; coluna C3 nas esferas 8 e 9'
GV=-45.1+geo.FRENTE_DV;FDV=geo.FRENTE_DV;COL_B=(.05,.36,.68);PED=(.72,.71,.68);JAN_B=(.93,.93,.91);BAND=(.04,.38,.68);VAL_H=-36.6
ZFU=lambda u:3.1-.4*max(0.,(u-7.)/6.2)**2
def parede(u0,v0,u1,v1,z0,z1,col,esp=.15):
    "parede de espessura esp entre dois pontos em eixo"
    if abs(v1-v0)<1e-6:caixa(min(u0,u1),max(u0,u1),v0-esp/2,v0+esp/2,z0,z1,col);ocl(min(u0,u1),max(u0,u1),v0-esp/2,v0+esp/2,z0,z1)
    else:caixa(u0-esp/2,u0+esp/2,min(v0,v1),max(v0,v1),z0,z1,col);ocl(u0-esp/2,u0+esp/2,min(v0,v1),max(v0,v1),z0,z1)
def diag(p0,p1,z0,z1,col,e=.12):
    p0=np.array(p0,float);p1=np.array(p1,float);d=p1-p0;d/=np.linalg.norm(d);n=np.array([-d[1],d[0]])*e/2;A_,B_,C_,D_=p0-n,p1-n,p1+n,p0+n
    for a_,b_ in ((A_,B_),(C_,D_),(B_,C_),(D_,A_)):quad((*a_,z0),(*b_,z0),(*b_,z1),(*a_,z1),col)
    quad((*A_,z1),(*B_,z1),(*C_,z1),(*D_,z1),col)
def jan_faixa(eixo,c,sg,a0,a1,n,zs=.9,zm=2.2,zt=2.62,corte=None,azul='ambos'):
    """peitoril, janela, bandeira e faixa azul, como nas esferas 2, 3 e 6; corte: ver caixilho. O peitoril (PED) é alvenaria e vai
    sempre de a0 a a1, até a quina da parede: com o corte ele também parava (cel42), e a quina abaixo do peitoril ficava da cor da
    parede, mas a foto dá a cor do peitoril ali (u 13,15: esferas 6, 7 e 8; u 5,75: esferas 1, 3 e 6; etapa 3, parte 2). A parede
    que recebe a janela começa, abaixo de zs − 0,03, na face de dentro do peitoril.
    Faixa acima da bandeira (zt a zt + 0,14): azul (BAND) nas duas faces (azul='ambos'), como em 13,2, onde as esferas 3, 6 e 8
    mostram a faixa azul. Na portaria a foto não tem faixa (esferas 2 e 3: caixilho branco e parede branca até o forro), e a faixa
    é da cor da parede (azul=None) nas faces vistas; azul='+' ou '-' deixa azul só a metade d > 0 ou d < 0, que nenhuma esfera vê
    (sem leitura, não muda). Cuidado ao medir esta faixa por amostragem (cor_face.py, foto_por_cor.py): ela tem 14 cm, e o erro
    de registro vertical das esferas (1 a 2°) basta para a amostra cair na parede acima; em 13,2 isso deu "branco" onde a foto
    mostra azul (etapa 3, parte 2, cel44). Conferir sempre no recorte da foto"""
    b0,b1=corte or (a0,a1)
    cxl(eixo,c,sg,a0,a1,-.05,.05,0,zs-.03,PED);cxl(eixo,c,sg,b0,b1,-.1,.08,zs-.03,zs,(.56,.55,.52))
    caixilho(eixo,c,sg,a0,a1,zs,zm,n,.05,JAN_B,d=-.03,corte=corte);caixilho(eixo,c,sg,a0,a1,zm,zt,n,.05,JAN_B,d=-.03,corte=corte)
    if azul=='ambos':cxl(eixo,c,sg,a0,a1,-.05,.05,zt,zt+.14,BAND);cxl(eixo,c,sg,b0,b1,-.05,.05,zt+.14,3.15,COR['par'])  # a faixa é pintura, como o peitoril vai até a ponta medida (na quina de 13,2 a foto é ilegível: fica como no cel33)
    elif azul is None:cxl(eixo,c,sg,b0,b1,-.05,.05,zt,3.15,COR['par'])
    else:
        d0_,d1_=(0,.05) if azul=='+' else (-.05,0);e0_,e1_=(-.05,0) if azul=='+' else (0,.05)
        cxl(eixo,c,sg,b0,b1,e0_,e1_,zt,3.15,COR['par']);cxl(eixo,c,sg,b0,b1,d0_,d1_,zt,zt+.14,BAND);cxl(eixo,c,sg,b0,b1,d0_,d1_,zt+.14,3.15,COR['par'])
# piso
if not geo.FRENTE_NOVA:  # hall e frente do cel209, sem mudança
    # 13/12/2026: a cerâmica deste trecho começava em u 5,7 e a parede é de 5,47 a 5,62: fresta de 8 cm sem chão ao pé da parede
    # (esferas 9 e 14: 349 e 157 raios para baixo escapavam ali); começa em 5,62, a face da parede
    pisoq('ceramica',2.8,13.2,GV,-39.0,0.);pisoq('ceramica',5.62,9.2,-39.,-28.,0.);pisoq('ceramica',9.2,13.55,-39.,-29.6,0.);pisoq('ceramica',13.55,UE,-36.35,-29.6,0.);pisoq('granilite',.6,5.7,-40.9,-38.8,0.,1)  # prioridade 1 (etapa 3): no trecho u 2,8 a 5,7 a cerâmica e o granilite estavam no mesmo z (6 809 raios de empate, esfera 1); na esfera 7 o granilite escuro começa na boca do corredor, a el −52° em az ≈ 5° (≈ 1,4 m, u ≈ 5,5), e a cerâmica clara fica no foyer
    reg('granilite_boca_entrada','granilite na boca do corredor da entrada, acima da cerâmica',[.6,5.7,-40.9,-38.8],'esfera 7 (recorte limpo): o granilite começa na boca do corredor, el −52°, az ≈ 5°, cerca de 1,4 m da câmera (u ≈ 5,5); a cerâmica fica no saguão; prioridade 1 no chão','medida')
    reg('piso_entrada','piso da entrada',[2.8,13.55,GV,-28.],'lajota de 0,435 m (`lajotas.py`, esferas 7, 8 e 9; amostra da 8, corrigida em 24/12/2026); região lida no mosaico das esferas 1, 2, 3, 6, 7, 8 e 9; '+REC,'medida')
    caixa(7.49,7.75,-44.5,-37.,0,.012,TAT);caixa(6.31,7.27,-37.17,-36.94,0,.012,TAT);caixa(6.06,6.31,-37.42,-36.7,0,.014,TAT);caixa(7.27,7.75,-37.42,-36.71,0,.014,TAT)
    reg('faixa_tatil_N','faixa tátil da entrada',[7.62,-44.5],'**24/12/2026:** 7,61 nas esferas 1, 3, 6 e 7 com as poses do ajuste do hall (era 7,45); ramal e placas pelas esferas 3, 7 e 9','medida')
    # forro em abóbada, faixas ao longo de v
    nf_=int((13.55-2.8)/.4)
    for i in range(nf_):
        a_=2.8+i*.4;b_=a_+.4;c_=(.84,.83,.84) if i%2 else (.8,.79,.8);vf_=-40.95 if b_<5.61 else -39.;quad((a_,GV,ZFU(a_)),(b_,GV,ZFU(b_)),(b_,vf_,ZFU(b_)),(a_,vf_,ZFU(a_)),c_)
        if b_>5.61:p_=a_;quad((p_,-39.,ZFU(p_)),(b_,-39.,ZFU(b_)),(b_,-39.,ZFC+.05 if b_<8.8 else ZPV),(p_,-39.,ZFC+.05 if b_<8.8 else ZPV),c_)  # degrau entre o forro ao norte de v −39 (abóbada estimada, ainda por medir) e os forros planos medidos ao sul
    # 24/12/2026: ao sul de v −39 o forro de PVC é **plano**, a 3,08 (8, na parede dos armários) e 3,11 m (8 e 9, na viga); a abóbada até 2,7 m era estimativa. A leste da viga de u 12,5 o teto é a laje do mezanino
    for i in range(24):
        a_=8.65+i*.2041667;b_=min(a_+.2041667,13.55);v1_=-29.6 if b_<=12.5+1e-6 else -36.6;caixa(a_,b_,-39.003,v1_,ZPV,ZPV+.02,(.84,.83,.84) if i%2 else (.8,.79,.8))
    for uc,vc in ((8.55,-43.8),(11.,-41.)):
        z_=ZFU(uc);caixa(uc-.6,uc+.6,vc-.1,vc+.1,z_-.06,z_,(.8,.8,.78));caixa(uc-.55,uc+.55,vc-.05,vc+.05,z_-.07,z_-.06,(1.,1.,.97))
    for uc,vc in ((10.56,-36.39),(10.55,-32.67)):caixa(uc-.6,uc+.6,vc-.1,vc+.1,ZPV-.06,ZPV,(.8,.8,.78));caixa(uc-.55,uc+.55,vc-.05,vc+.05,ZPV-.07,ZPV-.06,(1.,1.,.97))  # esfera 8, pose nova
    reg('forro_entrada','forro em abóbada',[3.1,2.7],'faixas ao longo de v na esfera 1; 3,0 a 3,1 m nas esferas 1 e 3 e 2,7 m na parede leste (esfera 6); forma entre esses pontos estimada','estimada')
    # frente: peitoril com grade, portões e chanfros
    caixa(3.7,5.65,GV-.08,GV+.08,0,.9,PED);caixa(3.65,5.7,GV-.12,GV+.12,.88,.92,(.56,.55,.52));cerca((3.7,GV),(5.65,GV),.92,2.6)
    cerca((5.7,GV),(6.75,GV),.03,2.6,mont=1.05);cerca((6.85,GV),(6.85,GV+1.7),.03,2.6);cerca((10.25,GV),(10.25,GV+1.7),.03,2.6)
    for u_,w_ in ((3.7,.14),(5.67,.16),(6.8,.2),(10.3,.22),(12.1,.14)):caixa(u_-w_/2,u_+w_/2,GV-.1,GV+.1,0,3.05,COL_B);ocl(u_-w_/2,u_+w_/2,GV-.1,GV+.1,0,3.05)
    caixa(3.7,12.1,GV-.1,GV+.1,2.6,2.74,COL_B);caixa(3.7,12.1,GV-.08,GV+.08,2.74,3.15,COR['par'])
    caixa(10.3,12.1,GV-.08,GV+.08,0,.9,PED);caixa(10.25,12.15,GV-.12,GV+.12,.88,.92,(.56,.55,.52));cerca((10.3,GV),(12.1,GV),.92,2.6)
    reg('frente_portao','frente com portões',[3.7,12.1,GV],'esfera 1: colunas em u=6,8 e 10,3 pelo contato com o piso; esfera 3: az 49 e 126; esfera 2: peitoril de 0,9 m e portão de pedestres de u=5,65 a 6,75; altura das grades lida, não contada','medida')
    reg('portao_aberto','portão principal aberto',[6.85,10.25],'esfera 1: sem folhas entre as colunas, olhando para dentro; as esferas 1 e 3 são ligadas no tour; na esfera 0 parece fechado, então as fotos não são do mesmo instante; folhas giradas 90° por suposição','estimada')
    caixa(2.9,4.1,GV+.08,GV+.58,.38,.45,(.66,.6,.45));caixa(3.,3.15,GV+.1,GV+.5,0,.38,PED);caixa(3.85,4.,GV+.1,GV+.5,0,.38,PED)
    caixa(10.5,12.0,GV+.08,GV+.58,.38,.45,(.66,.6,.45));caixa(10.6,10.75,GV+.1,GV+.5,0,.38,PED);caixa(11.75,11.9,GV+.1,GV+.5,0,.38,PED)
    reg('bancos_entrada','bancos da entrada',['2'],'concreto, junto à frente: esferas 2 e 3; comprimento lido, assento de 45 cm estimado','estimada')
    def chanf(p0,p1,n):
        diag(p0,p1,0,.9,PED);diag(p0,p1,.9,.93,(.56,.55,.52),.2);diag(p0,p1,2.62,2.76,BAND);diag(p0,p1,2.76,3.1,COR['par'])
        d_=np.array(p1)-np.array(p0)
        for k in range(n+1):
            q=np.array(p0)+d_*k/n;cil((*q,.9),(*q,2.62),.03,JAN_B,4)
        for z_ in (.93,2.2,2.6):cil((*p0,z_),(*p1,z_),.03,JAN_B,4)
        GL.append(((*p0,.93),(*p1,.93),(*p1,2.6),(*p0,2.6)))
    chanf((12.1,GV),(13.2,-44.),2);chanf((3.7,GV),(2.8,-43.6),2)
    jan_faixa('u',13.2,1,-44.,-41.4,3);jan_faixa('u',13.2,1,-40.6,-37.6,4,corte=(-40.6,-37.75))
    caixa(13.15,13.25,-41.4,-40.6,2.2,3.15,COR['par'])
    caixa(13.05,13.2,-41.45,-41.38,0,2.2,JAN_B);caixa(13.05,13.2,-40.62,-40.55,0,2.2,JAN_B)
    diag((13.15,-40.6),(12.5,-40.0),.03,2.15,(.88,.84,.68),.05)
    caixa(12.2,12.9,-41.5,-40.5,0,.012,(.1,.1,.11))
    reg('parede_L_entrada','parede leste do hall',[13.2,-44.,-37.6],'esfera 6: rejunte e rodapé em u=13,2; porta com mural, aberta, de v=-41,4 a -40,6, tapete na própria foto; janelas com bandeira, de 0,9 a 2,2 e 2,62 m; faixa azul','medida')
    # oeste: saída lateral e portaria
    caixa(2.72,2.88,-41.9,-41.8,0,3.1,COL_B);caixa(2.8,4.2,-41.95,-41.85,0,3.,COR['par']);caixa(3.0,4.3,-43.25,-42.55,0,.012,(.1,.1,.11))
    reg('saida_O','saída lateral da entrada',[2.8,-43.6,-41.9],'esfera 2: tapete em u=3,0 a 4,3; vão de az 140 a 180; a parede de fechamento em v=-41,9 é estimada','medida')
    PW0,PW1,PN,PS=4.2,5.7,-42.5,-41.05
    jan_faixa('v',PN,1,PW0,PW1,2,zs=.95,zm=2.25,zt=2.9,azul=None);jan_faixa('u',PW1,-1,PN,PS,2,zs=.95,zm=2.25,zt=2.9,corte=(PN,PS-.1),azul=None);jan_faixa('u',PW0,1,PN+.65,PS,1,zs=.95,zm=2.25,zt=2.9,corte=(PN+.65,PS-.1),azul='-')
    caixilho('u',PW0,1,PN,PN+.65,0,2.05,1,.04,JAN_B,d=-.03);caixa(PW0-.03,PW0+.03,PN,PN+.65,2.05,3.1,COR['par'])
    caixa(PW0,PW1,PN,PS,.012,.013,(.82,.8,.76));caixa(PW0+.05,PW1-.05,PN+.08,PN+.6,.74,.78,(.85,.84,.82));caixa(PW0+.3,PW0+.7,PN+.7,PN+1.05,.45,.5,(.6,.1,.08));caixa(PW0+.3,PW0+.7,PN+1.05,PN+1.09,.5,.95,(.08,.08,.09))
    caixa(PW1-.07,PW1+.07,PN-.07,PN+.07,0,3.1,COL_B);ocl(PW0,PW1,PS-.1,PS,0,3.1);caixa(PW0+.05,PW1-.05,PS-.1,PS,0,.92,COR['par']);caixa(PW0-.05,PW1+.05,PS-.1,PS,.92,3.1,COR['par'])  # etapa 3, parte 2 (abaixo de 0,92 os peitoris vão até PS, ver jan_faixa): as janelas leste e oeste terminam na face de dentro desta parede (corte=…PS−0,1), e a parede vai até a face de fora delas (±0,05). Rejeitados: a parede entre PW0+0,08 e PW1−0,08 abria frestas acima do peitoril (cel39); de PW0 a PW1, entalhes de 5 cm nos cantos (cel41)
    reg('portaria','portaria',[PW0,PW1,PN,PS],'esferas 1, 2, 3 e 7: canto nordeste em (5,7;-42,5); fim em v=-41,05 (esfera 7, az 45 a 70); janelas e bandeira das esferas 2 e 3; largura depende da pose da esfera 2','medida')
    # pilar da guirlanda, canteiro e mobiliário
    caixa(5.7,6.0,-41.05,-40.7,0,1.05,PED);caixa(5.7,6.0,-41.05,-40.7,1.05,3.1,COR['par']);ocl(5.7,6.0,-41.05,-40.7,0,3.1)
    CANT=(8.4,9.6,-40.8,-39.05);caixa(CANT[0],CANT[1],CANT[2],CANT[3],0,.85,PED);caixa(CANT[0]+.06,CANT[1]-.06,CANT[2]+.06,CANT[3]-.06,.85,.86,(.22,.16,.1));caixa(8.42,8.68,-40.95,-40.5,1.05,3.1,COR['par']);caixa(8.4,8.7,-40.95,-40.5,0,1.05,PED);ocl(8.42,8.68,-40.95,-40.5,0,3.1)
    rng=np.random.default_rng(7)
    for k in range(30):
        x_=rng.uniform(CANT[0]+.15,CANT[1]-.15);y_=rng.uniform(CANT[2]+.3,CANT[3]-.15);h_=rng.uniform(.25,.65);t_=rng.uniform(0,6.28);b_=np.array([x_,y_,.86]);c_=np.array([x_+.2*math.cos(t_),y_+.2*math.sin(t_),.86+h_]);lt=np.array([-math.sin(t_),math.cos(t_),0])*.06;tri([b_-lt,b_+lt,c_],(.16,.36+.2*rng.random(),.13))
    caixa(5.27,5.78,-39.1,-38.88,0,.95,(.62,.63,.64));caixa(5.22,5.83,-39.2,-38.88,.95,1.05,(.88,.88,.86))
    reg('mapa_tatil','mapa tátil',[5.27,-39.1,-38.88],'esfera 7: totem no canto sul da boca do recuo, relido na planta em 24/12/2026 (estava em v -37,95 a -37,2); posição por uma foto','estimada')
    reg('canteiro','canteiro e pilar',[8.4,9.6,-40.8,-39.05],'ponta sul em -39,0 na planta da esfera 7 (24/12/2026; era -38,2, por cima do banco); esferas 3, 6, 7: pilar em (8,55;-40,7), canteiro entre a saída e a catraca; plantas desenhadas','medida')
    caixa(7.7,8.3,-41.3,-40.7,.72,.76,(.9,.9,.88));caixa(8.9,9.2,-41.2,-40.85,0,.72,(.05,.55,.42));caixa(8.87,9.23,-41.23,-40.82,.72,.76,(.06,.06,.06));caixa(5.35,5.6,-41.35,-41.25,0,1.15,(.1,.55,.8))
    reg('mesa_lixeira','mesa, lixeira e álcool em gel',[8.,-41.],'esferas 3, 6 e 7; posição pelo contato com o piso','medida')
    # catracas
    BK=(.03,.03,.04);INOX=(.68,.69,.7);solo_cx(9.4,13.2,-39.12,-38.76,0,.008,BK,'tapete_entrada')
    for u_ in (9.47,10.25,11.03,11.8,12.58,13.1):
        caixa(u_-.07,u_+.07,-39.03,-38.85,0,.96,INOX);caixa(u_-.06,u_+.06,-39.14,-38.76,.96,1.02,(.09,.09,.1));
        if u_<13.:
            q=(u_+.07,-38.94,.86)
            for t_ in (0,2.09,4.19):cil(q,(q[0]+.46*math.cos(t_)*.95,q[1]+.46*math.sin(t_)*.6,q[2]+.46*math.sin(t_)*.55),.012,INOX,4)
    reg('catracas','catracas',[9.47,13.1,-38.94],'6 corpos contados nas esferas 6 e 8, sobre a faixa preta de u=9,4 a 13,2 e v=-39,12 a -38,76 (mosaico; esferas 3, 6 e 8 concordam); altura de 1,02 m estimada','medida')
else:
    # ===== 24/12/2026: hall refeito com as poses de frente_conjunto.py (geo.FRENTE_NOVA; autorizado, revogável) =====
    # alturas em metros do modelo, como medidas nas fotos: as funções *_z passam cada z por geo.z_leitura, porque o gerador escreve em altura de leitura (0,85 escrito vira 0,90)
    zl_=geo.z_leitura;zPV,zFC=3.09,3.27;pz_=lambda p:(float(p[0]),float(p[1]),zl_(float(p[2])))
    def caixa_z(u0,u1,v0,v1,z0,z1,col):caixa(u0,u1,v0,v1,zl_(z0),zl_(z1),col)
    def ocl_z(u0,u1,v0,v1,z0,z1):ocl(u0,u1,v0,v1,zl_(z0),zl_(z1))
    def quad_z(a_,b,c,d,col):quad(pz_(a_),pz_(b),pz_(c),pz_(d),col)
    def tri_z(P,col):tri([pz_(p) for p in P],col)
    def cil_z(p0,p1,r,col,n=10):cil(pz_(p0),pz_(p1),r,col,n)
    def diag_z(p0,p1,z0,z1,col,e=.12):diag(p0,p1,zl_(z0),zl_(z1),col,e)
    def cerca_z(p0,p1,z0,z1,passo=.14,mont=None):cerca(p0,p1,zl_(z0),zl_(z1),passo=passo,mont=mont)
    def gl_z(P):GL.append(tuple(pz_(p) for p in P))
    # Leituras em elevações retificadas (planos u 13,9; v -45,72; u 3,62; v -43,3; u 5,78; v -41,15), sempre com duas esferas ou mais, salvo onde o registro diz outra coisa
    HE_,HL_,ZT_=3.57,13.95,3.595;BRANQ,NAVY_P=(.93,.92,.88),(.03,.16,.55);GRN=(.56,.55,.52);FOR_H=((.825,.815,.825),(.815,.805,.815));K0_,K1_,K2_,K3_=(12.25,GV),(12.29,-43.96),(12.79,-43.33),(HL_,-43.33)
    pisoq('ceramica',HE_-.05,HL_,GV-.06,-39.0,0.);pisoq('ceramica',5.62,9.2,-39.,-28.,0.);pisoq('ceramica',9.2,HL_,-39.,-29.6,0.);pisoq('ceramica',HL_,UE,-36.35,-29.6,0.);pisoq('granilite',.6,5.7,-40.9,-38.8,0.,1)
    reg('granilite_boca_entrada','granilite na boca do corredor da entrada, acima da cerâmica',[.6,5.7,-40.9,-38.8],'esfera 7 (recorte limpo): o granilite começa na boca do corredor; prioridade 1 no chão','medida')
    reg('piso_entrada','piso da entrada',[HE_,HL_,GV,-28.],'lajota de 0,435 m; da soleira do portão (v -45,87) à faixa tátil da placa em T (v -37,4 a -36,7) contam-se pouco mais de 20 fiadas nas esferas 3, 7 e 9, o que confirma a distância sem depender da altura das câmeras; '+REC,'medida')
    caixa_z(7.49,7.75,-45.21,-37.,0,.012,TAT);caixa_z(6.31,7.27,-37.17,-36.94,0,.012,TAT);caixa_z(6.06,6.31,-37.42,-36.7,0,.014,TAT);caixa_z(7.27,7.75,-37.42,-36.71,0,.014,TAT)
    reg('faixa_tatil_N','faixa tátil da entrada',[7.62,-45.21],'começa em v -45,21 (esferas 1, 2, 3, 6 e 7, ajuste único); ramal e placas pelas esferas 3, 7 e 9','medida')
    # forro: PVC plano na mesma cota do trecho sul; as duas luminárias caem no mesmo ponto nas esferas 1, 2, 3 e 6 quando o forro é posto em 3,08 m
    def vn_h(u):
        if u<=12.2:return GV+.08
        if u<=12.24:return -43.96
        if u<=12.79:return -43.92+(u-12.24)*(.62/.55)
        return -43.29
    n_=52;HF_=HE_+.05;p_=(HL_-HF_)/n_
    for i in range(n_):
        a_,b_=HF_+i*p_,HF_+(i+1)*p_;c_=FOR_H[i%2];vs_=-40.95 if b_<5.75 else -41.1 if a_<8.6 else -39.003;caixa_z(a_,b_,max(vn_h(a_),vn_h(b_)),vs_,zPV,zPV+.02,c_)
    for i in range(24):
        a_=8.65+i*.2041667;b_=min(a_+.2041667,13.55);v1_=-29.6 if b_<=12.5+1e-6 else -36.6;caixa_z(a_,b_,-39.003,v1_,zPV,zPV+.02,FOR_H[i%2])
    caixa_z(13.55,HL_,-39.003,-36.6,zPV,zPV+.02,FOR_H[0]);caixa_z(5.742,8.5,-41.05,-38.994,zFC,zFC+.056,COR['teto'])
    for uc,vc in ((8.92,-43.45),(10.48,-40.78)):caixa_z(uc-.43,uc+.43,vc-.09,vc+.09,zPV-.06,zPV,(.8,.8,.78));caixa_z(uc-.39,uc+.39,vc-.05,vc+.05,zPV-.07,zPV-.06,(1.,1.,.97))
    for uc,vc in ((10.56,-36.39),(10.55,-32.67)):caixa_z(uc-.6,uc+.6,vc-.1,vc+.1,zPV-.06,zPV,(.8,.8,.78));caixa_z(uc-.55,uc+.55,vc-.05,vc+.05,zPV-.07,zPV-.06,(1.,1.,.97))
    reg('forro_entrada','forro do hall',[HE_,HL_,GV,-29.6],'**plano, a 3,08 m** (era abóbada de 3,1 a 2,7 m, efeito da pose): na parede leste 3,08 (6), 3,12 (3) e 3,06 (1); junto à frente 3,08 (6); luminárias em (8,92; -43,45) e (10,48; -40,78) nas esferas 1, 2, 3 e 6. Boca do corredor com o forro alto do corredor (7)','medida')
    # painel de parede: peitoril, granito, esquadria em fileiras, faixa azul e parede até a cobertura
    def cxd_h(p0,p1,z0,z1,e,col):
        if abs(p0[0]-p1[0])<1e-9:caixa_z(p0[0]-e/2,p0[0]+e/2,min(p0[1],p1[1]),max(p0[1],p1[1]),z0,z1,col);ocl_z(p0[0]-e/2,p0[0]+e/2,min(p0[1],p1[1]),max(p0[1],p1[1]),z0,z1)
        elif abs(p0[1]-p1[1])<1e-9:caixa_z(min(p0[0],p1[0]),max(p0[0],p1[0]),p0[1]-e/2,p0[1]+e/2,z0,z1,col);ocl_z(min(p0[0],p1[0]),max(p0[0],p1[0]),p0[1]-e/2,p0[1]+e/2,z0,z1)
        else:
            diag_z(p0,p1,z0,z1,col,e);d=np.array(p1,float)-np.array(p0,float);d/=np.linalg.norm(d);n=np.array([-d[1],d[0]])*e/2;A_,B_=np.array(p0,float),np.array(p1,float);quad_z((*(A_-n),z0),(*(A_+n),z0),(*(B_+n),z0),(*(B_-n),z0),col)
    def esq_h(p0,p1,fil,fr=.05):
        "esquadria branca: fil = [(z0, z1, panos)]; o vidro fica no eixo"
        A_,B_=np.array(p0,float),np.array(p1,float);d=(B_-A_)/np.linalg.norm(B_-A_)
        for z0,z1,n in fil:
            cxd_h(p0,p1,z0,z0+fr,.05,JAN_B);cxd_h(p0,p1,z1-fr,z1,.05,JAN_B)
            for k in range(n+1):
                q=A_+(B_-A_)*k/n;m=fr if k in (0,n) else fr/2;a=q if k==0 else q-d*m;b=q if k==n else q+d*m;cxd_h(tuple(a),tuple(b),z0+fr,z1-fr,.05,JAN_B)
            gl_z(((*A_,z0+fr),(*B_,z0+fr),(*B_,z1-fr),(*A_,z1-fr)))
    def pano_h(p0,p1,fil,zs=.88,faixa=True,e=.1):
        if zs:cxd_h(p0,p1,0,zs-.03,e,PED);cxd_h(p0,p1,zs-.03,zs,e+.08,GRN)
        esq_h(p0,p1,fil);zt=fil[-1][1]
        if faixa:cxd_h(p0,p1,zt,2.62,e,JAN_B);cxd_h(p0,p1,2.62,2.75,e,BAND);cxd_h(p0,p1,2.75,ZT_+.01,e,COR['par'])
        else:cxd_h(p0,p1,zt,ZT_+.01,e,COR['par'])
    def poste_h(u,v,z1=ZT_+.01-.01,w=.14,col=COL_B,z0=0):caixa_z(u-w/2,u+w/2,v-w/2,v+w/2,z0,z1,col);ocl_z(u-w/2,u+w/2,v-w/2,v+w/2,z0,z1)
    def folha_h(h,p,z1=2.06):
        "folha de porta de vidro aberta, da dobradiça h à ponta p"
        A_,B_=np.array(h,float),np.array(p,float);L=np.linalg.norm(B_-A_);d=(B_-A_)/L
        for s0,s1 in ((0,.07),(L-.07,L)):cxd_h(tuple(A_+d*s0),tuple(A_+d*s1),.02,z1,.04,JAN_B)
        for z0_,z1_ in ((.02,.12),(.9,1.),(z1-.08,z1)):cxd_h(tuple(A_+d*.07),tuple(A_+d*(L-.07)),z0_,z1_,.04,JAN_B)
        for z0_,z1_ in ((.12,.9),(1.,z1-.08)):gl_z(((*(A_+d*.07),z0_),(*(B_-d*.07),z0_),(*(B_-d*.07),z1_),(*(A_+d*.07),z1_)))
    # frente: dois peitoris com grade, portão de pedestres e portão de correr
    for u0_,u1_,zt_ in ((3.55,3.74,2.81),(5.64,5.80,zPV+.01),(6.78,6.98,2.81),(10.96,11.14,2.81),(12.12,12.31,2.81)):caixa_z(u0_,u1_,GV-.1,GV+.1,0,zt_,COL_B);ocl_z(u0_,u1_,GV-.1,GV+.1,0,zt_)
    caixa_z(3.55,12.31,GV-.09,GV+.09,2.82,2.95,COL_B);caixa_z(3.55,12.31,GV-.08,GV+.08,2.95,ZT_+.01,COR['par']);ocl_z(3.55,12.31,GV-.08,GV+.08,2.95,ZT_+.01);caixa_z(6.98,10.96,GV-.03,GV+.03,2.75,2.82,COL_B)
    for u0_,u1_ in ((3.74,5.64),(11.14,12.12)):caixa_z(u0_,u1_,GV-.08,GV+.08,0,.85,PED);caixa_z(u0_,u1_,GV-.12,GV+.12,.85,.88,GRN);cerca_z((u0_,GV),(u1_,GV),.95,2.76,passo=.1);ocl_z(u0_,u1_,GV-.08,GV+.08,0,.85)
    cerca_z((5.8,GV),(6.62,GV),.05,2.75,passo=.1);caixa_z(6.62,6.76,GV-.03,GV+.03,.05,2.75,COL_B);caixa_z(6.55,6.73,GV+.03,GV+.07,1.03,1.14,(.45,.45,.46))
    reg('frente_portao','frente com portões',[3.55,12.31,GV],'**refeita e movida 0,72 m para o norte em 24/12/2026 (FRENTE_NOVA), revogável.** Plano retificado v -45,72 nas esferas 2, 3 e 6 e contato com o piso na 1, 2, 3 e 6: colunas em u 3,6 a 3,74; 5,64 a 5,80; 6,78 a 6,98; 10,96 a 11,14 e 12,2; faces em v -45,72 e -45,87; faixa azul em z 2,82 a 2,95; peitoris de 0,85 m; portão de pedestres entre a 2a e a 3a coluna. O peitoril leste começa em 11,14, não em 10,3','medida')
    cerca_z((10.24,GV-.17),(13.74,GV-.17),.05,2.72,passo=.1)
    for u_ in (10.24,13.74):caixa_z(u_-.03,u_+.03,GV-.2,GV-.14,.05,2.74,COL_B)
    reg('portao_aberto','portão principal, de correr, aberto',[10.24,13.74,GV-.17],'esferas 1, 3 e 6: aberto, recolhido por fora do peitoril leste, com a ponta em u 10,25 e 10,22 no plano v -46,0 (3 e 6); esferas 0, 2 e 8: fechado. O modelo adota aberto. **Corrige** as folhas giradas para dentro, que nenhuma foto mostra; comprimento pelo vão (3,98 m entre colunas), ponta leste não vista','medida')
    # bancos em L: esferas 2, 3 e 6
    CON=(.6,.56,.45);PEB=(.86,.86,.84)
    caixa_z(3.67,4.1,GV+.08,-44.31,.38,.45,CON);caixa_z(4.1,5.6,GV+.08,-45.32,.38,.45,CON)
    for b_ in ((3.68,3.98,-44.47,-44.37),(3.9,4.02,-45.7,-45.42),(5.46,5.57,-45.7,-45.4)):caixa_z(*b_,0,.38,PEB)
    P_=[(12.2,GV+.08),(12.2,-43.94),(12.74,-43.27),(13.9,-43.27)];Q_=[(11.78,GV+.08),(11.78,-43.91),(12.6,-42.9),(13.9,-42.8)]
    for i in range(3):
        a_,b_,c_,d_=P_[i],P_[i+1],Q_[i+1],Q_[i];quad_z((*a_,.45),(*b_,.45),(*c_,.45),(*d_,.45),CON);quad_z((*a_,.38),(*d_,.38),(*c_,.38),(*b_,.38),CON);quad_z((*d_,.38),(*c_,.38),(*c_,.45),(*d_,.45),CON)
    for a_,b_ in (((11.85,-45.65),(12.2,-45.65)),((11.84,-43.95),(12.2,-43.97)),((12.63,-42.98),(12.79,-43.28)),((13.8,-42.9),(13.8,-43.28))):cxd_h(a_,b_,0,.38,.1,PEB)
    reg('bancos_entrada','bancos da entrada',['2'],'**refeitos em 24/12/2026.** Oeste em L (2 e 3) e leste acompanhando as três faces do recanto (3 e 6), assento a 0,45 m pelo cruzamento das duas','medida')
    # recanto nordeste e parede leste
    J2=[(.88,2.12,2),(2.12,2.6,2)];J1=[(.88,2.12,1),(2.12,2.6,1)]
    pano_h((K0_[0],GV+.1),(K0_[0],-44.03),J2);pano_h(K1_,K2_,J1);pano_h((12.84,K2_[1]),(HL_-.05,K3_[1]),J1)
    poste_h(12.27,-43.97);cil_z((12.79,-43.33,0),(12.79,-43.33,.85),.05,PED,8);cil_z((12.79,-43.33,.85),(12.79,-43.33,2.62),.05,JAN_B,8);cil_z((12.79,-43.33,2.62),(12.79,-43.33,2.75),.05,BAND,8);cil_z((12.79,-43.33,2.75),(12.79,-43.33,ZT_+.01),.05,COR['par'],8)
    poste_h(HL_-.025,-43.325,w=.14);pano_h((HL_,-43.26),(HL_,-41.94),J2);poste_h(HL_,-41.87,w=.13)
    esq_h((HL_,-41.805),(HL_,-40.985),[(2.1,2.6,1)]);cxd_h((HL_,-41.805),(HL_,-40.985),2.6,2.62,.1,JAN_B);cxd_h((HL_,-41.805),(HL_,-40.985),2.62,2.75,.1,BAND);cxd_h((HL_,-41.805),(HL_,-40.985),2.75,ZT_+.01,.1,COR['par'])
    poste_h(HL_,-40.92,w=.13);pano_h((HL_,-40.855),(HL_,-36.86),[(.88,2.1,4),(2.1,2.6,4)]);poste_h(HL_,-36.795,w=.13);cxd_h((HL_,-36.73),(HL_,-36.55),0,ZT_+.01,.1,COR['par'])
    folha_h((13.86,-40.985),(13.2,-41.02))
    reg('parede_L_entrada','parede leste do hall e recanto nordeste',[HL_-.05,-43.28,-36.55],'**refeita em 24/12/2026: face em u 13,90 (era 13,15).** Rodapé em 13,89 (6 e 8); quinas do recanto por duas esferas (3 e 6): (12,22; -43,94) e (12,74; -43,32); janela de v -43,24 a -41,96, porta de -41,80 a -41,0 e janela de quatro panos de -40,86 a -36,86 (6, 8 e 3); peitoril 0,88, travessa 2,1, faixa azul 2,62 a 2,75','medida')
    BM=[(13.30,-40.95,.12),(13.38,-39.5,.12),(13.52,-39.79,1.87),(13.44,-40.88,1.87)];quad_z(*BM,(.88,.85,.74));quad_z(*[(x+.02,y,z) for x,y,z in BM[::-1]],(.55,.36,.22))
    for p_,q_ in (((13.44,-40.8,0),(13.5,-40.7,1.8)),((13.46,-39.65,0),(13.54,-39.85,1.8)),((13.8,-40.6,0),(13.55,-40.55,1.75)),((13.8,-39.9,0),(13.57,-39.95,1.75))):cil_z(p_,q_,.02,(.5,.32,.2),4)
    reg('cavalete_mural','cavalete com mural branco',[13.3,-40.95,-39.5],'esferas 1, 2, 3, 6 e 8: painel creme inclinado sobre cavalete de madeira, junto à folha da porta; base lida na 6; era uma folha de porta torta','medida')
    for b_ in ((12.35,13.02,-41.82,-40.89),(3.72,4.37,-44.26,-43.3),(2.88,3.52,-44.24,-43.28)):caixa_z(*b_,0,.012,(.1,.1,.11))
    # parede oeste: janela, porta, janela da portaria, num plano só (2, 3 e 4)
    pano_h((3.62,GV+.1),(3.62,-44.17),J2);esq_h((3.62,-44.12),(3.62,-43.33),[(2.12,2.6,1)]);cxd_h((3.62,-44.17),(3.62,-44.12),0,2.6,.06,JAN_B);cxd_h((3.62,-44.17),(3.62,-43.33),2.6,2.62,.1,JAN_B);cxd_h((3.62,-44.17),(3.62,-43.33),2.62,2.75,.1,BAND);cxd_h((3.62,-44.17),(3.62,-43.33),2.75,ZT_+.01,.1,COR['par'])
    poste_h(3.62,-43.26);pano_h((3.62,-43.19),(3.62,-41.28),J2);poste_h(3.62,-41.17,w=.2)
    for a_,b_ in ((GV+.1,-44.17),(-43.19,-41.28)):caixa_z(3.555,3.569,a_,b_,0,.85,COL_B)
    folha_h((3.54,-44.12),(2.87,-44.2))
    caixa_z(3.672,3.684,-43.93,-43.51,2.64,3.07,NAVY_P);sup('placa_direcoes_O',(3.69,-43.92,zl_(2.65)),(0,.4,0),(0,0,.41),300,[2],'placa azul de direções sobre a saída lateral: RAMPA, GINÁSIO DE ESPORTES, CANTINA, SALA DE LEITURA, SENAC, CONTABILIDADE, LABORATÓRIOS, MECANOGRAFIA, com seta; esfera 2, imagem real')
    reg('saida_O','parede da saída lateral',[3.62,GV,-41.1],'**refeita em 24/12/2026: um plano só em u 3,62** (era chanfro até 2,8 e vão aberto). Esferas 2 e 3 por dentro, 4 por fora: janela de dois panos, porta de v -44,12 a -43,33 com a folha aberta para a varanda (4), poste azul em -43,26 e janela da portaria; barrado azul por fora','medida')
    # portaria
    PW0,PW1,PN,PS=3.67,5.78,-43.3,-41.1
    poste_h(5.72,-43.26,z1=zPV+.01,w=.16);JP=[(.85,2.1,2),(2.15,2.57,2),(2.63,3.03,2)]
    pano_h((4.42,-43.25),(5.64,-43.25),JP,zs=.83,faixa=False);esq_h((3.69,-43.25),(4.42,-43.25),[(2.15,2.57,1),(2.63,3.03,1)]);cxd_h((4.36,-43.25),(4.42,-43.25),0,2.15,.06,JAN_B);cxd_h((3.69,-43.25),(4.36,-43.25),2.1,2.15,.06,JAN_B);cxd_h((3.69,-43.25),(4.42,-43.25),3.03,ZT_+.01,.1,COR['par']);cxd_h((3.69,-43.25),(4.42,-43.25),2.57,2.63,.05,JAN_B)
    folha_h((3.76,-43.2),(3.98,-42.59))
    pano_h((5.73,-43.18),(5.73,-41.17),[(.85,2.1,3),(2.15,2.57,2),(2.63,3.03,2)],zs=.83,faixa=False)
    for p0,p1 in (((4.42,-43.25),(5.64,-43.25)),((5.73,-43.18),(5.73,-41.17))):cxd_h(p0,p1,2.1,2.15,.06,JAN_B);cxd_h(p0,p1,2.57,2.63,.05,JAN_B)
    caixa_z(5.05,5.66,-42.95,-41.5,.72,.76,(.85,.84,.82));caixa_z(4.75,5.02,-42.8,-42.45,.45,.5,(.6,.1,.08));caixa_z(4.98,5.02,-42.8,-42.45,.5,.9,(.6,.1,.08));caixa_z(4.5,4.92,-42.2,-41.75,.45,.52,(.08,.08,.09));caixa_z(4.5,4.56,-42.2,-41.75,.52,1.05,(.08,.08,.09))
    reg('portaria','portaria',[PW0,PW1,PN,PS],'**refeita em 24/12/2026.** Quina nordeste em (5,78; -43,30) nas esferas 1, 2 e 3; vai da parede da saída (u 3,67) ao corredor e tem 2,2 m de fundo; porta de vidro no canto noroeste, aberta para dentro (2; fechada na 1); duas fileiras de bandeiras (z 2,15 a 2,57 e 2,63 a 3,03) nas esferas 1, 2, 3 e 6, sem faixa azul; mesa e cadeiras vistas pelo vidro (2), posição estimada','medida')
    # pórtico da boca do corredor, floreira e mobiliário
    caixa_z(5.68,5.87,-41.17,-40.7,0,1.05,PED);caixa_z(5.68,5.87,-41.17,-40.7,1.05,ZT_+.01,COR['par']);ocl_z(5.68,5.87,-41.17,-40.7,0,ZT_+.01)
    caixa_z(8.48,8.65,-41.17,-40.82,0,ZT_+.01,COR['par']);ocl_z(8.48,8.65,-41.17,-40.82,0,ZT_+.01);caixa_z(5.87,8.48,-41.17,-41.03,2.87,ZT_+.01,COR['par']);ocl_z(5.87,8.48,-41.17,-41.03,2.87,ZT_+.01);caixa_z(8.652,8.81,-41.18,-41.05,0,zPV-.06,COL_B);caixa_z(8.652,8.84,-41.21,-41.04,zPV-.06,zPV-.001,BRANQ)
    CANT=(8.5,8.98,-40.9,-39.35);caixa_z(CANT[0],CANT[1],CANT[2],CANT[3],0,.73,PED);caixa_z(CANT[0]-.03,CANT[1]+.02,CANT[2]-.02,CANT[3],.73,.76,GRN);solo_h=(.22,.16,.1);quad_z((CANT[0]+.06,CANT[2]+.06,.765),(CANT[1]-.06,CANT[2]+.06,.765),(CANT[1]-.06,CANT[3]-.06,.765),(CANT[0]+.06,CANT[3]-.06,.765),solo_h)
    rng=np.random.default_rng(7)
    for k in range(30):
        x_=rng.uniform(CANT[0]+.1,CANT[1]-.1);y_=rng.uniform(CANT[2]+.15,CANT[3]-.15);h_=rng.uniform(.25,.6);t_=rng.uniform(0,6.28);b_=np.array([x_,y_,.765]);c_=np.array([x_+.2*math.cos(t_),y_+.2*math.sin(t_),.765+h_]);lt=np.array([-math.sin(t_),math.cos(t_),0])*.06;tri_z([b_-lt,b_+lt,c_],(.16,.36+.2*rng.random(),.13))
    reg('canteiro','pórtico e floreira',[8.5,8.98,-40.9,-39.35],'**refeitos em 24/12/2026.** Pórtico com a face norte em v -41,17 (1 e 3), vão de u 5,87 a 8,48 e verga a 2,87 m (1, 3, 7 e 9); poste azul de 8,65 a 8,81; floreira de 0,48 m de largura com borda de granito a 0,76 m (3, 6 e 8), sob o vão da parede; a antiga avançava até u 9,6','medida')
    caixa_z(5.27,5.78,-39.1,-38.88,0,.95,(.62,.63,.64));caixa_z(5.22,5.83,-39.2,-38.88,.95,1.05,(.88,.88,.86))
    reg('mapa_tatil','mapa tátil',[5.27,-39.1,-38.88],'esfera 7: totem no canto sul da boca do recuo, relido na planta em 24/12/2026 (estava em v -37,95 a -37,2); posição por uma foto','estimada')
    caixa_z(7.9,8.45,-41.42,-40.87,.72,.76,(.9,.9,.88))
    for u_ in (7.93,8.42):
        for v_ in (-41.39,-40.9):cil_z((u_,v_,0),(u_,v_,.72),.011,(.1,.1,.11),5)
    caixa_z(8.,8.38,-40.85,-40.48,.42,.47,(.62,.1,.1));caixa_z(8.,8.38,-40.51,-40.48,.52,.85,(.62,.1,.1))
    caixa_z(8.86,9.2,-41.36,-41.0,0,.7,(.05,.55,.42));caixa_z(8.83,9.23,-41.39,-40.97,.7,.74,(.06,.06,.06));cxd_h((5.89,-41.3),(6.13,-41.1),.02,1.02,.05,(.9,.92,.93));cxd_h((5.885,-41.304),(6.135,-41.096),.9,1.03,.056,(.1,.55,.8))
    reg('mesa_lixeira','mesa, lixeira e álcool em gel',[8.,-41.],'esferas 1, 3, 6 e 7, com as poses novas; posição pelo contato com o piso','medida')
    # catracas
    BK=(.03,.03,.04);INOX=(.68,.69,.7);solo_cx(8.98,13.9,-39.42,-39.01,0,.008,BK,'tapete_entrada')
    for u_ in (9.73,10.56,11.38,12.17,12.96,13.58):
        caixa_z(u_-.07,u_+.07,-39.3,-39.12,0,.96,INOX);caixa_z(u_-.06,u_+.06,-39.41,-39.03,.96,1.02,(.09,.09,.1))
        if u_<13.5:
            q=(u_-.07,-39.21,.86)
            for t_ in (0,2.09,4.19):cil_z(q,(q[0]-.46*math.cos(t_)*.95,q[1]+.46*math.sin(t_)*.6,q[2]+.46*math.sin(t_)*.55),.012,INOX,4)
    reg('catracas','catracas',[9.73,13.58,-39.21],'5 corpos nas esferas 3, 6 e 8 pelo ajuste único (u 9,73; 10,56; 11,38; 12,17; 12,96) e o sexto, junto à parede, só na 8 (13,58); faixa preta de u 8,98 a 13,9 e v -39,42 a -39,01 (3, 6 e 8); braços para oeste (6 e 8); altura de 1,02 m estimada','medida')
    # cobertura do hall
    for a_,b_,c_,d_ in ((HE_-.05,12.315,GV-.09,-36.55),(12.315,HL_+.06,-43.385,-36.55)):  # a laje passa 1 a 1,5 cm das faces de fora (empates em u 14,00 e 12,30)
        caixa_z(a_,b_,c_,d_,ZT_,ZT_+.03,(.5,.5,.48))
    tri_z([(12.3,-43.96,ZT_+.03),(12.79,-43.38,ZT_+.03),(12.3,-43.38,ZT_+.03)],(.5,.5,.48));tri_z([(12.3,-43.96,ZT_),(12.3,-43.38,ZT_),(12.79,-43.38,ZT_)],(.5,.5,.48))
    caixa_z(8.62,8.75,GV+.095,GV+.11,2.93,3.05,NAVY_P);caixa_z(8.75,9.02,GV+.095,GV+.11,2.9,3.04,(.05,.35,.15))  # placa de SAÍDA sobre o portão (2, 3 e 6)
# ===== 24/12/2026: corredor norte, armários e Quadro de Luz refeitos (esferas 7, 8, 9 e 10, com as poses de hall_conjunto.py) =====
# parede entre o corredor e o hall: 0,15 m de espessura (9: 0,12; 10: 0,13 a 0,15), de v −36,3 (8: −36,30; 7: −36,26; 9: −36,15 a −36,40) a −31,0 (9: −31,02; 10: −30,9). Era 0,5 m, de −35,9
ZD_=.96;DCN=(.62,.63,.64);UCW,UCE,VDP,ESP=PU0,8.5,-35.5,.15;BRA=(.93,.93,.91);CRE=(.88,.85,.74)
caixa(UCE,UCE+ESP,-36.3,-31.,0,ZD_,DCN);caixa(UCE,UCE+ESP,-36.3,-31.,ZD_,ZFC+.05,COR['par']);ocl(UCE,UCE+ESP,-36.3,-31.,0,ZFC+.05)
caixa(UCE,UCE+ESP,-31.,VG,ZVL,ZFC+.05,COR['par']);ocl(UCE,UCE+ESP,-31.,VG,ZVL,ZFC+.05)  # verga da abertura leste: contínua de −31,0 ao pilar de −27,1 (9 e 10); faltava de −31,0 a −29,6
caixa(UCE,UCE+ESP,-40.82 if geo.FRENTE_NOVA else -40.5,-36.3,geo.z_leitura(2.79),ZFC+.05,COR['par'])  # verga sobre o recuo do banco e da janela (7: 2,76 e 2,83; 9: 2,79)
VJN=-39.35 if geo.FRENTE_NOVA else -39.05  # ponta norte da janela do recuo: 6 lê -39,26 e 8 lê -39,5 no plano u 8,9, com as poses novas
if geo.FRENTE_NOVA:
    caixa(8.65,8.95,VJN-.06,VJN,geo.z_leitura(.75),2.76,BRA);caixa(8.65,8.95,VJN-.06,VJN,2.76,ZPV,COR['par'])
reg('parede_corredor_hall','parede entre o corredor norte e o hall',[UCE,UCE+ESP,-36.3,-31.],'esferas 7, 8, 9 e 10: 0,15 m de espessura; verga da abertura leste em 2,85 m (9: 2,85; 10: 2,80 e 2,90)','medida')
jan_faixa('u',8.9,-1,VJN,-36.4,4,zs=.85,zm=2.07,zt=2.7,azul=None)  # canto sul em u 8,86 (7) e 8,79 a 8,91 (8); sem faixa azul nas fotos 7 e 8; era u 9,2 com faixa
caixa(UCE+ESP,8.95,-36.4,-36.3,0,.85,PED);caixa(UCE+ESP,8.95,-36.4,-36.3,2.7,ZPV,BRA);caixa(8.89,8.95,-36.4,-36.3,.85,2.7,BRA);caixa(UCE+ESP,8.69,-36.4,-36.3,.85,2.7,BRA);caixa(8.69,8.89,-36.38,-36.32,2.04,2.1,BRA)
GL.append(((8.69,-36.35,.85),(8.89,-36.35,.85),(8.89,-36.35,2.7),(8.69,-36.35,2.7)))
reg('janela_recuo','janela do recuo do banco',[8.9,-39.05,-36.4],'esferas 7 e 8: canto sul em (8,87; -36,4), com um pano estreito que volta até a parede; peitoril em 0,76 a 0,89, travessa em 2,07, sem faixa azul','medida')
caixa(8.42,8.85,VJN,-36.42,geo.z_leitura(.41),geo.z_leitura(.46),(.45,.43,.38))
for a_,b_ in ((-37.81,-37.64),(-36.6,-36.44)):caixa(8.49,8.85,a_,b_,0,geo.z_leitura(.41),(.86,.86,.84))
reg('banco_recuo','banco de concreto sob a janela',[8.42,8.85,-39.05,-36.42],'**faltava (24/12/2026).** Esferas 7 e 9: ponta sul em v -36,4 (7) e -36,1 a -36,2 (9), borda em u 8,42 (9) a 8,47 (7), pé em v -37,81 a -37,64 (7); altura do assento de 0,46 m suposta; ponta norte na floreira','medida')
# armários: 18 colunas em módulos de 3, 4 fileiras (8, no plano u 9,1)
AU0,AU1,AV0,AV1,AZT=UCE+ESP,9.07,-36.2,-31.,geo.z_leitura(1.765);AP=(AV1-AV0)/18
caixa(AU0,AU1,AV0,AV1,0,AZT,CRE);ocl(AU0,AU1,AV0,AV1,0,AZT)
for i in range(18):
    for j,(z0_,z1_) in enumerate(((.045,.455),(.47,.87),(.885,1.285),(1.30,1.70))):
        v0_=AV0+i*AP+.012;v1_=AV0+(i+1)*AP-.02;z0_,z1_=geo.z_leitura(z0_),geo.z_leitura(z1_);caixa(AU1,AU1+.02,v0_,v1_,z0_,z1_,COL_B);caixa(AU1+.02,AU1+.03,v1_-.06,v1_-.005,z0_+.15,z0_+.27,(.9,.9,.88))
caixa(8.79,9.0,AV1,AV1+.004,geo.z_leitura(1.02),geo.z_leitura(1.68),(.86,.87,.96))  # aviso na ponta (9 e 10)
reg('armarios','armários azuis',[AU1,AV0,AV1],'**refeitos em 24/12/2026.** Esfera 8 no plano u 9,1: 18 colunas em módulos de 3 e 4 fileiras, de v -36,2 a -30,9; 9 e 10: ponta sul em -31,0, frente em u 9,08 e 9,03, topo em 1,77. Eram 10 colunas de -36,3 a -32,4, com 1,97 m','medida')
# parede leste do hall: ao norte de v −36,35 segue a antiga, em 13,55 (a medir de novo com o hall); dali para o sul é a do corredor leste, em 14,03
if not geo.FRENTE_NOVA:
    caixa(13.55,13.75,-37.6,-36.35,0,1.05,COR['dado']);caixa(13.55,13.75,-37.6,-36.35,1.05,3.1,COR['par']);ocl(13.55,13.75,-37.6,-36.35,0,3.1)
    caixa(13.25,13.75,-37.75,-37.6,0,.87,COR['par']);caixa(13.15,13.75,-37.75,-37.6,.87,2.62,COR['par']);caixa(13.25,13.75,-37.75,-37.6,2.62,2.76,COR['par']);caixa(13.15,13.75,-37.75,-37.6,2.76,3.1,COR['par'])  # etapa 3, parte 2 (abaixo de 0,87 o peitoril e de 2,62 a 2,76 a faixa azul da janela vão até −37,6, ver jan_faixa): a janela de 13,2 entrava nesta parede até −37,6, com as pontas no plano v −37,6 (102 raios); agora termina na face dela (corte=…−37,75), e a parede começa na face de fora da janela (13,2 − 0,05), sem entalhe no canto. Rejeitado: a parede começando em 13,28 abria uma fresta de 13,22 a 13,28 acima do peitoril (cel39); em 13,2, um entalhe de 5 cm (cel41; os dois achados por aprofunda.py)
else:caixa(HL_-.05,UE+.15,-36.55,-36.35,0,1.05,COR['dado']);caixa(HL_-.05,UE+.15,-36.55,-36.35,1.05,3.1,COR['par'])
caixa(UE,UE+.15,-36.35,VN,0,1.05,COR['dado']);caixa(UE,UE+.15,-36.35,VN,1.05,FOR,COR['par']);ocl(UE,UE+.15,-36.35,VN,0,FOR)
# Quadro de Luz: caixa de alvenaria à frente da parede (8: v −36,72 a −32,38, topo 2,08; 9: ponta sul em −32,7), com 4 folhas
QZ,QV0,QV1=geo.z_leitura(2.05),-36.73,-32.4
caixa(13.53,UE,QV0,QV1,0,QZ,(.93,.92,.88));ocl(13.39,UE,QV0,QV1,0,QZ);caixa(13.33,UE,QV0-.02,QV1+.02,QZ,QZ+.035,COR['azul']);caixa(13.31,13.39,QV0,QV1,0,.07,(.8,.77,.68))
venez('u',13.39,1,-36.57,-32.51,.08,QZ-.005,4)
for a_,b_ in ((QV0,-36.57),(-32.51,QV1)):caixa(13.39,13.53,a_,b_,0,QZ,(.93,.92,.88))
caixa(13.375,13.385,-34.06,-33.81,1.5,1.71,(.93,.93,.92));caixa(13.37,13.375,-34.04,-33.83,1.62,1.7,(.75,.06,.05));caixa(13.37,13.375,-34.04,-33.83,1.6,1.62,(.05,.05,.05))
reg('quadro_luz','Quadro de Luz',[13.4,QV0,QV1],'**refeito em 24/12/2026:** caixa de alvenaria com 0,63 m de fundo, à frente da parede do corredor leste (u 14,03), não portas numa parede cheia. Esferas 8 e 9; 4 folhas, placa PERIGO / PC de LUZ em v -34,06 a -33,81 (8)','medida')
# viga e laje sobre o Quadro de Luz: viga de u 12,51 a 12,68 com fundo em 2,86 e 2,87 m (9 e 8); transversais em v −36,6 e −32,56 a −32,17
ZVH=geo.z_leitura(2.87)
corte(12.5,12.68,VAL_H,VG,FOR,FF-.2,'viga_hall');caixa(12.5,12.68,VAL_H+.004,VG,ZVH,FF-.2,CRE);ocl(12.5,12.68,VAL_H,VG,ZVH,FF-.2)
caixa(12.68,UE,VAL_H,VAL_H+.2,ZVH,3.,CRE);caixa(12.68,UE,-32.56,-32.17,ZVH,FOR,COR['par'])
for uc_,vc_ in ((13.2,-34.45),(13.2,-30.75)):caixa(uc_-.3,uc_+.3,vc_-.09,vc_+.09,FOR-.06,FOR,(.8,.8,.78));caixa(uc_-.27,uc_+.27,vc_-.05,vc_+.05,FOR-.07,FOR-.06,(1.,1.,.97))
reg('viga_hall','viga e laje sobre o Quadro de Luz',[12.5,12.68,VAL_H,VG],'esferas 8 e 9: viga áspera, fundo em 2,90/2,87 e 2,86 m; laje a 3,06 e 3,16 m na 8 (adotada a do mezanino, 3,04); transversal norte em v -36,64 a -36,45 e sul em -32,56 a -32,17','medida')
CZC=(.55,.56,.56)
for vs_,z_,r_,pt_ in ((-32.88,geo.z_leitura(3.0),.028,-36.3),(-33.82,geo.z_leitura(2.84),.028,-36.6),(-33.24,geo.z_leitura(2.78),.018,-36.6),(-34.42,geo.z_leitura(2.70),.014,-36.6)):
    cil((UE-.05,pt_,z_),(UE-.05,vs_,z_),r_,CZC,6);cil((UE-.05,vs_,z_),(UE-.05,vs_,QZ+.03),r_,CZC,6)
cil((UE-.03,-36.11,geo.z_leitura(2.70)),(UE-.03,-36.11,QZ+.03),.012,(.85,.85,.8),5)
reg('canos_quadro','eletrodutos sobre o Quadro de Luz',[UE,-36.6,-32.88],'esferas 8 e 9: quatro tubos na parede, descidas em v -34,42, -33,82, -33,24 e -32,88 (8); as curvas das quinas viraram ângulo reto','medida')
# mesa de ferro e tampo branco ao sul da caixa (8 e 9); era um banco a 0,46 m
caixa(13.28,13.88,-32.38,-31.08,.7,.73,(.92,.92,.9));caixa(13.78,13.8,-32.2,-31.25,.38,.68,(.88,.88,.86))
for v_ in (-32.2,-31.25):caixa(13.55,13.6,v_-.02,v_+.02,.05,.7,ACO);caixa(13.3,13.88,v_-.03,v_+.03,0,.05,ACO)
solo_cx(12.375,12.685,-33.1,-32.8,.001,.004,(.12,.11,.1),'ralo_hall')
reg('mesa_hall','mesa e ralo do hall',[13.6,-31.7],'mesa: tampo a 0,74 m, pés pelas plantas das esferas 8 e 9; ralo quadrado de 0,3 m em (12,53; -32,95) nas esferas 8, 9 e 10','medida')
# corredor norte até o pátio
W0_,W1_=5.47,UCW
caixa(W0_,W1_,-38.95,-28.1,0,ZD_,DCN);ocl(W0_,W1_,-38.95,-28.1,0,ZFC)
JC=((-35.35,-32.66,geo.z_leitura(.97),geo.z_leitura(2.37)),(-32.23,-29.93,geo.z_leitura(1.69),geo.z_leitura(2.37)))
for a_,b_ in ((-38.95,-35.35),(-32.66,-32.23),(-29.93,-28.1)):caixa(W0_,W1_,a_,b_,ZD_,ZFC+.05,COR['par'])
for v0_,v1_,z0_,z1_ in JC:
    caixa(W0_,W1_,v0_,v1_,z1_,ZFC+.05,COR['par'])
    if z0_>ZD_+1e-6:caixa(W0_,W1_,v0_,v1_,ZD_,z0_,COR['par'])
    caixilho('u',W1_,-1,v0_,v1_,max(z0_,ZD_),z1_,4,.06,COL_B,d=.02);caixa(5.3,5.46,v0_,v1_,z0_,z1_,(.08,.09,.1))
reg('janelas_corredor_N','janelas do corredor norte',[W1_,-35.35,-29.93],'esfera 9 retificada no plano da parede: v -35,37 a -32,66 e -32,23 a -29,93, z 0,97 a 2,37 e 1,69 a 2,37 m (relidas em 24/12/2026 com a parede em 5,74); lado de dentro não fotografado por aqui','medida')
sup('mural_rog',(5.785,-28.17,geo.z_leitura(1.215)),(0,1.62,0),(0,0,1.11),220,[9],'mural Rogacionista: esfera 9, plano u 5,785: v -28,19 a -26,58, z de 1,21 a 2,36 (relido em 24/12/2026); imagem real')
caixa(W1_,5.78,-28.19,-26.53,geo.z_leitura(1.19),geo.z_leitura(2.38),(.35,.2,.1))
caixa(W0_+.006,UCE+.002,-38.994,VG,ZFC,ZFC+.056,COR['teto']);caixa_sem_face(W0_+.006,PU1,VG,VB-.2,ZFC,ZFC+.056,COR['teto'],('u1',))
caixa(W1_,UCE,-29.82,-29.62,ZVG+.015,ZFC,COR['par'])  # viga no meio do corredor (9: v −29,82 a −29,62, fundo 2,94; 7: 2,90)
for uc_,vc_ in ((7.12,-37.17),(7.09,-34.03),(7.07,-28.05)):caixa(uc_-.4,uc_+.4,vc_-.09,vc_+.09,ZFC-.06,ZFC,(.8,.8,.78));caixa(uc_-.36,uc_+.36,vc_-.05,vc_+.05,ZFC-.07,ZFC-.06,(1.,1.,.97))
reg('corredor_N_terreo','forro, vigas e luminárias do corredor norte do térreo',[UCW,UCE,-39.,VB],'**24/12/2026:** forro em 3,25 (7) e 3,27/3,29 m (9); estava em 2,97, a cota da verga do portal. Viga em v -29,8 (7 e 9), luminárias em v -34,0 e -28,1 (9) e -37,2 (7)','medida')
# divisória com porta de vidro: pilar, viga, trilho e duas folhas abertas para o sul (7 e 9)
VS_=VDP+.15;ZT0,ZT1=geo.z_leitura(2.04),geo.z_leitura(2.10)
caixa(UCW,6.32,VDP,VS_,0,ZD_,DCN);caixa(UCW,6.32,VDP,VS_,ZD_,ZVG,COR['par']);ocl(UCW,6.32,VDP,VS_,0,ZVG);caixa(UCW,UCE,VDP,VS_,ZVG,ZFC,COR['par']);ocl(UCW,UCE,VDP,VS_,ZVG,ZFC)
caixa(6.32,UCE,-35.455,-35.395,ZT0,ZT1,BRA)
for (h0_,h1_),(p0_,p1_) in (((6.345,-35.42),(6.19,-34.6)),((8.465,-35.42),(8.43,-34.6))):
    GL.append(((h0_,h1_,.02),(p0_,p1_,.02),(p0_,p1_,ZT0),(h0_,h1_,ZT0)));n_=np.array([-(p1_-h1_),p0_-h0_]);n_=n_/np.hypot(*n_)*.004
    for z0_,z1_,c_ in ((.86,.9,(.72,.08,.08)),(.78,.83,(.05,.35,.65))):quad((h0_+n_[0],h1_+n_[1],z0_),(p0_+n_[0],p1_+n_[1],z0_),(p0_+n_[0],p1_+n_[1],z1_),(h0_+n_[0],h1_+n_[1],z1_),c_)
    for q0_,q1_ in ((h0_,h1_),(p0_,p1_)):cil((q0_,q1_,.02),(q0_,q1_,ZT0),.012,INOX,5)
caixa(7.09,7.74,VDP-.05,VDP-.03,geo.z_leitura(2.45),geo.z_leitura(3.25),(.03,.16,.55));sup('placa_direcoes',(7.09,VDP-.054,geo.z_leitura(2.45)),(.65,0,0),(0,0,.79),300,[7],'placa azul de direções pendurada na viga: SALA DE AULA, SERVIÇOS DE ORIENTAÇÕES, DIREÇÃO, SALA DE LEITURA, CANTINA, ATENDIMENTO AO ALUNO, SENAC, GINÁSIO DE ESPORTES, CONTABILIDADE, BANHEIROS, LABORATÓRIOS, MECANOGRAFIA, ESCADA, com seta para a frente; esfera 7, imagem real')
sup('quadro_fotos_corredor',(UCE-.004,-31.98,geo.z_leitura(1.37)),(0,-1.97,0),(0,0,.5),200,[7],'quadro com fotos do colégio na parede leste do corredor: v -33,95 a -32,00 e z 1,38 a 1,87 na esfera 9; -33,84 a -31,87 e 1,36 a 1,86 na 7; imagem real')
caixa(UCE-.012,UCE,-31.67,-31.43,geo.z_leitura(1.75),geo.z_leitura(1.86),(.1,.4,.2));caixa(7.29,7.5,VS_,VS_+.012,geo.z_leitura(2.94),geo.z_leitura(3.05),(.04,.2,.1))
cil((6.03,VDP-.09,geo.z_leitura(.98)),(6.03,VDP-.09,geo.z_leitura(1.42)),.08,(.75,.06,.06),10);cil((6.03,VDP-.09,geo.z_leitura(1.42)),(6.03,VDP-.09,geo.z_leitura(1.5)),.035,(.08,.08,.09),6);caixa(5.96,6.13,VDP-.006,VDP,geo.z_leitura(1.7),geo.z_leitura(1.94),(.9,.86,.8));caixa(5.98,6.11,VDP-.01,VDP-.006,geo.z_leitura(1.76),geo.z_leitura(1.92),(.75,.08,.06))
caixa(5.79,6.64,-36.36,VDP,0,.012,(.78,.58,.1));caixa(5.91,6.52,-36.24,VDP-.12,.012,.016,(.72,.14,.1))
reg('porta_vidro_N','divisória com porta de vidro do corredor norte',[UCW,UCE,VDP,VS_],'**faltava (24/12/2026).** Esferas 7 e 9: pilar de 0,57 m (0,56 e 0,55), viga de 2,91 a 3,27 m, trilho a 2,07 m, folhas de 0,83 m abertas para o sul (pontas em (6,19; -34,60) e (8,40 a 8,47; -34,60) nas duas), placa azul de direções (u 7,09 a 7,74, z 2,45 a 3,25), SAÍDA, extintor e demarcação no chão. Espessura de 0,15 m pela lateral do pilar na 9 (0,18)','medida')
# recuo de espera com TV, cadeiras e balcão de vidro
parede(.6,-40.9,5.74,-40.9,0,ZFC,COR['par']);parede(.6,-38.8,5.47,-38.8,0,ZD_,DCN);parede(.6,-38.8,5.47,-38.8,ZD_,ZFC,COR['par']);parede_x(.525,.675,-40.9,-38.8,0,ZFC,COR['par'],'recuo_espera','u',1);ocl(.525,.675,-40.9,-38.8,0,ZFC);caixa(.6,5.74,-40.975,-38.725,ZFC,ZFC+.056,COR['teto']);caixa(5.6,5.74,-40.825,-38.95,geo.z_leitura(2.03),geo.z_leitura(2.1),COR['par']);caixa(5.47,5.74,-40.825,-38.95,ZVG,ZFC,COR['par'])  # 24/12/2026: forro a 3,22 m e verga da boca a 2,92 (7, na parede sul e na quina); eram 2,7 e nenhuma
sup('cartazes_recuo',(2.22,-38.879,geo.z_leitura(1.37)),(3.2,0,0),(0,0,.74),200,[7],'cartazes da parede sul do recuo de espera: fotos do colégio, documento e espelho; esfera 7, imagem real')
caixa(3.88,5.06,-40.84,-40.8,1.3,1.95,(.04,.04,.05))
for k in range(5):
    x_=2.1+k*.56;caixa(x_-.2,x_+.2,-39.3,-38.9,.43,.47,(.88,.87,.82));caixa(x_-.2,x_+.2,-38.95,-38.9,.5,.85,(.88,.87,.82))
caixa(1.9,4.5,-39.2,-39.1,.1,.43,ACO)
caixa(.62,.66,-40.87,-39.32,0,2.1,(.1,.08,.08))
reg('recuo_espera','recuo de espera',[.6,5.7,-40.9,-38.8],'esfera 7: piso de granilite do mosaico, 5 cadeiras contadas, TV de 1,18 m em az 19 a 29, viga baixa de cerca de 2,03 a 2,10 m na entrada, verga a 2,92 e forro a 3,22 m (relidos em 24/12/2026; o forro estava a 2,7 e não havia verga), porta do fundo de 1,5 m a cerca de 6,5 m','medida')
ZB0,ZB1=geo.z_leitura(.82),geo.z_leitura(2.32);caixa(5.742,5.746,-38.46,-35.86,ZB0,ZB1,(.2,.21,.22));caixilho('u',PU0,-1,-38.46,-35.86,ZB0,ZB1,3,.03,(.7,.7,.72),d=-.06);caixa(PU0,5.98,-38.5,-35.8,ZB0-.05,ZB0,(.3,.29,.28))
caixa(6.2,6.57,-38.93,-38.47,.72,.75,(.86,.85,.82));caixa(5.92,6.2,-38.95,-38.53,.43,.47,AZD);caixa(5.87,5.9,-38.95,-38.53,.52,.88,AZD)
for u_,v_ in ((5.82,-38.96),(6.22,-38.96),(6.54,-38.49),(5.88,-38.5)):cil((u_,v_,0),(u_,v_,.43 if u_<6.5 else .72),.011,ACO,5)  # carteira relida na planta da esfera 7
reg('balcao_vidro','balcão de vidro',[PU0,-38.46,-35.86],'esfera 7, retificada no plano da parede com a pose nova: v -38,47 a -35,86, z 0,82 a 2,32, 3 panos e bancada de granito; mesa e cadeira azul; faixa tátil chega nele','medida')
# ===== fachada =====
MU0,MU1,VMQ=(.66,12.76,-50.94) if geo.FRENTE_NOVA else (1.6,13.35,-50.3)
reg('marquise_frente','frente da marquise',[MU0,MU1,VMQ-.1],('esferas 0 e 1 com as poses novas (rumos cruzados): cantos de baixo em (0,62; -51,11) e (12,80; -51,08), largura de 12,2 m; fundo da viga a 2,96 a 3,07 m, topo a 3,72 a 3,80 m nas duas; a 4 vê o canto oeste a 2,5 graus dali' if geo.FRENTE_NOVA else 'esferas 1 e 0: largura de 11,75 m por três caminhos (cantos na esfera 1, sombra no chão de u=1,7 a 13,55 e extremos em az -40,6 e 50,8 na esfera 0); frente em v=-50,4; altura de 3,0 a 3,1 m nas duas esferas'),'medida')
ZMQ=lambda v:3.71+.49*(v-VMQ)/(GV-VMQ) if geo.FRENTE_NOVA else 3.66+(4.3-3.66)*(v-VMQ)/5.2
for u0_,u1_ in ((MU0,MU1),):
    GL.append(((u0_,VMQ,ZMQ(VMQ)),(u1_,VMQ,ZMQ(VMQ)),(u1_,GV,ZMQ(GV)),(u0_,GV,ZMQ(GV))))
for u_ in np.linspace(MU0,MU1,7) if geo.FRENTE_NOVA else np.arange(1.6,13.36,1.95):
    u_=float(u_);cil((u_,VMQ,ZMQ(VMQ)),(u_,GV,ZMQ(GV)),.045,COL_B,5)
for v_ in (-48.5+FDV/2,-46.8+FDV):cil((MU0,v_,ZMQ(v_)),(MU1,v_,ZMQ(v_)),.03,COL_B,5)
for u_ in (MU0,MU1):
    if geo.FRENTE_NOVA:# viga lateral cheia, horizontal (1: fundo a 3,06 a 3,12 e topo a 3,7 nos dois lados; 4, a oeste)
        caixa(u_-.04,u_+.04,VMQ+.1,GV-.1,geo.z_leitura(3.08),geo.z_leitura(3.7),COL_B)
        for x_,o_ in ((u_-.04,1),(u_+.04,-1)):q_=[(x_,VMQ+.09,geo.z_leitura(3.69)),(x_,GV-.1,geo.z_leitura(3.69)),(x_,GV-.1,ZMQ(GV-.1)-.003),(x_,VMQ+.09,ZMQ(VMQ+.09)-.003)];quad(*q_[::o_],COL_B)  # friso inclinado entre a viga e a telha (1: borda de cima a 3,9 m em v -48,9 a leste)
    else:diag((u_,VMQ),(u_,GV),ZMQ(-48+FDV/2)-.5,ZMQ(-48+FDV/2)-.46,COL_B,.05)
reg('marquise','marquise de policarbonato',[MU0,MU1,VMQ,GV],'esfera 1: nervuras azuis; 7 nervuras é leitura parcial; altura junto à parede de 4,3 m estimada','estimada')
VAL_=-36.6;VF=-39.85;VF2=-41.92;ZT_O=lambda u:7.4-.3*((u+2.)/13.)**2
BR=(.92,.91,.86)
ZF_T=lambda u:7.38-(u+13.5)*.3/24.05
for i,u0_ in enumerate(np.arange(-13.5,10.55,2.4)):
    u0_=float(u0_);u1_=min(u0_+2.4,10.55);c_=BR if i%2 else tuple(np.array(BR)*.985);za,zb=ZF_T(u0_),ZF_T(u1_);parede_x(u0_,u1_,VF2,VF2+.2,3.55,zb-.7,c_,'fachada','v',-1);quad((u0_,VF2,za-.7),(u1_,VF2,zb-.7),(u1_,VF2,zb),(u0_,VF2,za),(.66,.2,.17));quad((u0_,VF2-.02,za-.04),(u1_,VF2-.02,zb-.04),(u1_,VF2-.02,zb+.05),(u0_,VF2-.02,za+.05),(.04,.25,.6))
caixa_sem_laminas(15.7,22.6,VAL_,VAL_+.2,3.,6.6,BR);caixa_sem_laminas(15.7,22.6,VAL_-.02,VAL_+.2,6.6,7.28,(.66,.2,.17));caixa_sem_laminas(15.7,22.6,VAL_-.04,VAL_+.2,7.28,7.34,(.04,.25,.6))  # 10/12/2026: cedem à lâmina do corredor (u 15,55 a 15,73), em que entravam 3 cm com a face v −36,6 no plano dela (133 raios)
if geo.VARANDA_NOVA:quad((-.8,VF2+.2,3.57),(10.7,VF2+.2,3.57),(10.7,VF,3.57),(-.8,VF,3.57),(.88,.87,.82))  # a oeste de -0,8 fica a biblioteca, com o piso a 3,41: o forro antigo a furava
else:quad((-13.5,VF2+.2,3.57),(10.7,VF2+.2,3.57),(10.7,VF,3.57),(-13.5,VF,3.57),(.88,.87,.82))
if not geo.FRENTE_NOVA:quad((2.8,GV,3.6),(10.9,GV,3.6),(10.9,VF,3.6),(2.8,VF,3.6),(.5,.5,.48))
reg('fachada','fachada',[-13.5,10.55,VF2],'modelada, sem foto: painéis brancos a cada 2,4 m, faixa vermelha de 0,70 m e friso azul, lidos na elevação da esfera 0; topo de 7,38 m a oeste a 7,08 m a leste; parede em v=-39,85 no térreo e parte alta em balanço em -41,92 (foto aérea -41,85; biblioteca, por dentro, -41,72). Ponta leste 10,55 na esfera 0 e 9,5 na foto aérea','medida')
# 13/12/2026: o chapéu da aleta desce a 6,98 (era 7,0): com a borda sul da telha seguindo ZF_T (7,08 neste ponto), a telha chega a 7,0 em
# v −31,95, no plano do fundo do chapéu (empate de 5 raios visto de dentro, cel57); o fundo fica sob a telha
caixa(10.55,10.75,VF2,VG-.02,3.4,7.2,(.92,.91,.87));caixa(10.5,10.8,VF2-.01,VG-.02,6.98,7.25,(.62,.14,.1));ocl(10.55,10.75,VF2,VG-.02,3.4,7.2);caixa(-13.7,-13.5,VF2,VF,3.85,7.1,(.92,.91,.87));caixa(-13.75,-13.45,VF2-.01,VF+.005,6.7,7.4,(.62,.14,.1))  # etapa 3, parte 2: a aleta parava no plano do vidro_N_leste (foto, v=VG) e as capas vermelhas no plano da faixa vermelha da fachada (v=VF2): a aleta para 2 cm atrás do vidro e as capas avançam 1 cm
reg('faces_bloco_frente','faces leste e oeste do bloco da frente',[10.65,-14.7],'esfera 0: branca com faixa vermelha, vista só em perspectiva. A oeste fica em u=-13,5, e não -14,6: a esfera 0 dá -13,44 nesse plano e a esfera 5 mostra a marquise à frente dela. A foto aérea dá -15 para o telhado, 1,5 m além, sem explicação','medida')
reg('ala_leste','ala leste da fachada',[12.1,22.6,-36.6],'modelada, sem foto; plano em v=-36,6 pela foto aérea e a esfera 0 (borda em u=12,1); faixa vermelha de 6,6 a 7,28 m','medida')
# rua, calçada, cerca e lado oeste; acima de z=0 porque o reflexo do piso espelha o que fica abaixo
# o chão da frente está em 'entorno'
if not geo.FRENTE_NOVA:HE_=2.8
if geo.FRENTE_NOVA:  # montantes a cada 3,2 m, lidos na esfera 0 com a pose nova (15,48; 18,71; 21,88; 25,04; 28,92), topo a 2,25 a 2,32 m
    for a_,b_ in zip((12.31,15.48,18.71,21.88,25.04,28.92),(15.48,18.71,21.88,25.04,28.92,30.2)):cerca((a_,GV),(b_,GV),.03,geo.z_leitura(2.3),mont=9.)
else:cerca((12.1,GV),(30.2,GV),.03,2.3,mont=2.4)
if geo.VARANDA_NOVA:
    PV_,HV_=(((-19.35,-16.25) if geo.OESTE_NOVO else (-15.8,))+(-12.51,-9.21,-5.94,-2.75,.46),geo.z_leitura(2.45)) if geo.FRENTE_NOVA else ((-15.8,-12.1,-9.2,-6.1,-3.,.3),2.6)
    cerca((-25.4,GV),(PV_[0],GV),.03,HV_,mont=2.4)
    for a_,b_ in zip(PV_,PV_[1:]+(3.6 if geo.FRENTE_NOVA else 3.7,)):cerca((a_,GV),(b_,GV),.03,HV_,mont=9.)
else:cerca((-25.4,GV),(3.7,GV),.03,2.6,mont=2.4)
reg('cerca','cerca da frente',[-25.4,30.2,GV],('montantes a cada 3,2 m: na varanda, 0 e 4 concordam a 0,17 m ou menos (0,46; -2,75; -5,94; -9,21; -12,51); a leste do portão, só a 0. Topo a 2,30 m a leste e 2,45 m na varanda (0: 2,35; 4: 2,49)' if geo.FRENTE_NOVA else 'esferas 0, 4 e 5; montantes a cada 2,4 m nas esferas 4 e 5; do lado leste a extensão é lida só na esfera 0'),'medida')
solo_cx(-25.,HE_,GV,VF,.001,.004,(.2,.42,.62),'faixa_azul_frente');solo('faixa_azul_frente',(-15.6,.6,VF,-39.775),.004,(.2,.42,.62))  # etapa 3: a parede baixa sob as janelas (u −15,6 a 0,6) tem a face em v −39,825; a faixa parava em VF = −39,85 e a fresta de 2,5 cm não tinha chão; agora entra 5 cm sob a parede
if geo.VARANDA_NOVA:
    # 24/12/2026, esferas 4 (pose nova) e 5: parede única com a face em v -40,38; folha branca lisa até ela, sem o balanço à vista; terças e vigas azuis nos montantes da grade.
    # Altura da folha: a 4 lê 3,5 a 3,7 m; o piso da biblioteca (3,41 no modelo) passa por cima, então a folha fica logo abaixo dele (3,36). Diferença registrada em aberto
    VR_=-40.83 if geo.FRENTE_NOVA else -40.98
    VW,ZC,ZT,BC=-40.98 if geo.FRENTE_NOVA else -40.38,3.335,3.36,(.93,.92,.89)
    # Medidas da varanda: a primeira linha é a da linha da frente nova (pose da 4 refeita com os montantes da cerca, frente_conjunto.py); a segunda, a do cel209
    if geo.FRENTE_NOVA:zv_=geo.z_leitura;BAR,MON,TER,LUM,TUB,JAL,JAO,CON,BCS,PRV,KAC,K3,PZN,PZS=zv_(1.08),(-12.51,-9.21,-5.94,-2.75,.46),(-43.,-44.1),((-11.65,-10.42),(-4.85,-3.66),(1.2,2.45)),(-3.,GV+.17),(-1.64,-1.1,zv_(.9),zv_(2.87)),(-9.07,-7.67,zv_(1.48),zv_(2.38)),-5.75,((-6.,-1.6,(-5.5,-4.37,-3.05,-1.78)),(-13.1,-6.6,(-12.9,-11.7,-10.55,-9.35,-8.05,-6.85))),(.44,.36),(-5.9,-41.6),(-5.15,-43.05),(-5.8,-44.72,-43.67),(-5.8,-41.5,-41.02)
    else:BAR,MON,TER,LUM,TUB,JAL,JAO,CON,BCS,PRV,KAC,K3,PZN,PZS=1.,(-12.1,-9.2,-6.1,-3.,.3),(-42.5,-43.6),((-11.65,-10.42),(-5.06,-3.83),(1.,2.2)),(-3.17,GV+.12),None,None,-6.12,((-5.88,-1.86,(-5.7,-4.5,-3.36,-2.04)),(-13.2,-6.8,(-13.03,-11.81,-10.7,-9.52,-8.22,-7.))),(.46,.42),(-5.95,-41.26),(-5.6,-42.425),(-6.05,-44.2,-43.05),(-6.05,-40.96,-40.42)
    parede(-14.46,VW+.075,.6,VW+.075,0,BAR,COL_B);parede(-14.46,VW+.075,.6,VW+.075,BAR,ZC,COR['par']);caixa(-14.44,-14.31,VW+.15,-39.6,0,BAR,COL_B);caixa(-14.44,-14.31,VW+.15,-39.6,BAR,ZC,COR['par'])
    if not geo.FRENTE_NOVA:
        parede(.6,-40.98,2.8,-40.98,0,.95,COL_B);parede_x(.525,.675,-40.98,-39.7,0,.95,COL_B,'hall_entrada','u',-1);parede_x(.525,.675,-40.98,-39.7,.95,3.55,COR['par'],'hall_entrada','u',-1);ocl(.525,.675,-40.98,-39.7,0,3.55);caixa(2.75,2.85,-41.8,-40.98,0,3.1,COR['par'])
        caixa(.675,2.8,-41.055,-40.905,.95,ZC,COR['par'])  # nas fotos 2 e 4 a parede branca é contínua até a cobertura; a do recuo para em 2,7 e deixava um vão
    else:  # 24/12/2026: parede única até a parede do hall; o ressalto em u 0,6 não existe na foto 4 e o plano novo encosta na parede do recuo de espera
        parede(.6,VW+.075,HE_,VW+.075,0,BAR,COL_B);parede(.6,VW+.075,HE_,VW+.075,BAR,ZC,COR['par']);caixa(.8,3.42,VW-.012,VW,.88,3.,(.03,.05,.1));caixilho('v',VW-.03,1,.79,3.43,.87,3.01,2,.03,JAN_B,d=0)
    corte(-13.48,-.6,VF2,VW+.15,2.9,ZT,'varanda',99)
    caixa(-14.08,.6,GV,VW+.15,ZC,ZT,BC);caixa(.6,HE_,GV,VR_,ZC,ZT,BC)
    caixa(-14.45,-13.5,GV,-39.75,3.55,3.58,(.9,.89,.84));caixa(-13.5,HE_,GV,VF2,3.55,3.58,(.9,.89,.84));caixa(-.8,HE_,VF2+.2,-40.98,3.55,3.58,(.9,.89,.84));caixa(-.8,.6,-40.98,-39.75,3.55,3.58,(.9,.89,.84))
    if geo.OESTE_NOVO:  # 27/12/2026: a marquise vai até o letreiro, em u -14,25 no modelo gravado (5, 0 e a foto de 2016), e não -13,70; ao sul de v -41,5 quem fecha é a ponta da chapa
        caixa(-14.61,-14.08,GV,-41.5,ZC,ZT,BC);caixa(-14.61,-14.45,GV,-41.5,3.55,3.58,(.9,.89,.84));caixa(-14.61,-14.08,GV-.13,GV,3.17,3.55,COL_B)
        for v_ in TER:caixa(-14.6,-14.05,v_-.03,v_+.03,ZC-.15,ZC-.09,COL_B)
    caixa(-14.12,-14.08,GV-.15,VW+.15,ZC-.01,3.55,BC);caixa(HE_-.03,HE_,GV,-40.98,ZT,3.55,BC);caixa(-14.08,HE_,GV-.13,GV,3.17,3.55,COL_B)
    for u_ in MON+(() if geo.FRENTE_NOVA else (2.7,)):v_=VW if u_<.6 else -41.06;caixa(u_-.04,u_+.04,GV,v_,ZC-.09,ZC-.002,COL_B)
    for u_ in MON:caixa(u_-.05,u_+.05,GV-.05,GV+.05,HV_+.05,ZC-.09,COL_B)  # nas duas fotos os montantes sobem até a cobertura
    for v_ in TER:caixa(-14.05,HE_-.05,v_-.03,v_+.03,ZC-.15,ZC-.09,COL_B)
    caixa(-14.05,HE_-.05 if geo.FRENTE_NOVA else .52,VW-.05,VW,ZC-.12,ZC-.002,COL_B)
    for a_,b_ in LUM:caixa(a_,b_,TER[0]-.1,TER[0]+.1,ZC-.2,ZC-.15,(.97,.97,.95))  # luminárias: a oeste pelas 5 e 2, a do meio pelas 4, 5 e 2, a leste pelas 2 e 5
    cil((*TUB,0),(*TUB,ZC-.16),.055,COL_B,8)  # tubo de descida no montante (4 e 5)
    if geo.FRENTE_NOVA:
        for (a_,b_,z0_,z1_),n_,c_ in ((JAL,1,(.03,.05,.1)),(JAO,2,(.62,.72,.78))):caixa(a_+.01,b_-.01,VW-.012,VW,z0_+.01,z1_-.01,c_);caixilho('v',VW-.03,1,a_,b_,z0_,z1_,n_,.03,JAN_B,d=0)
        cil((CON,VW-.02,0),(CON,VW-.02,ZC-.12),.012,(.6,.6,.58),5)
    else:
        caixa(-1.74,-1.13,VW-.012,VW,.89,2.99,(.03,.05,.1));caixilho('v',VW-.03,1,-1.75,-1.12,.88,3.,1,.03,JAN_B,d=0)
        caixa(-9.19,-7.81,VW-.012,VW,1.51,2.39,(.62,.72,.78));caixilho('v',VW-.03,1,-9.2,-7.8,1.5,2.4,2,.03,JAN_B,d=0);cil((-6.12,VW-.02,0),(-6.12,VW-.02,ZC-.12),.012,(.6,.6,.58),5)
    for u0_,u1_,ps_ in BCS:
        caixa(u0_,u1_,VW-PRV[0],VW,.43,.5,(.6,.08,.06))
        for u_ in ps_:caixa(u_-.05,u_+.05,VW-PRV[1],VW-.03,0,.43,(.7,.08,.06))
    reg('lado_oeste','varanda da entrada',[-14.46,HE_ if geo.FRENTE_NOVA else 2.8,GV,VW],'**refeita em 24/12/2026 com a linha da frente (FRENTE_NOVA), revogável.** Face da parede em v -40,98: pé da parede a -40,96 na planta da 4, no mesmo plano da parede do recuo de espera; a janela alta cai em u -1,64 a -1,10 pela 4 (dentro) e -1,65 a -1,12 pela 0 (fora). Fundo de 4,84 m. Montantes da cerca a cada 3,2 m (0 e 4). Janela a oeste: -9,18 a -7,76 pela 0, -8,65 a -7,30 pela 4, média puxada para a 0. Barrado de 1,08 m (4). Bancos: pés pela 4, no de oeste a média com a leitura antiga (4 e 5). Altura da folha limitada pelo piso da biblioteca (a 4 lê 3,55 a 3,60 na parede)' if geo.FRENTE_NOVA else '**refeita em 24/12/2026 (VARANDA_NOVA), revogável.** Esferas 4 e 5: face da parede em v -40,38, folha branca até ela, terças em v -42,5 e -43,6, vigas nos montantes da grade (u -12,1; -9,2; -6,1; -3,0; 0,3), banco leste de 4 pés e oeste de 6. Só a 4: vidro alto u -1,75 a -1,12, z 0,88 a 3,0; janela u -9,2 a -7,8, z 1,5 a 2,4; barrado de 1,0 m. Três luminárias e um tubo de descida. Altura da folha limitada pelo piso da biblioteca (a 4 lê 3,5 a 3,7)','medida')
    # catraca acessível, catraca de três braços e os dois portõezinhos, todos perto de u -6
    a_,b_=KAC;c_,d_=K3
    caixa(a_-.08,a_+.08,b_-.09,b_+.09,0,.96,INOX);caixa(a_-.09,a_+.09,b_-.11,b_+.11,.96,1.,(.8,.8,.8))
    for z_ in (.3,.85):cil((a_,b_-.11,z_),(a_,b_-.89,z_),.018,INOX,5)
    cil((a_,b_-.89,.3),(a_,b_-.89,.85),.018,INOX,5)
    caixa(c_-.07,c_+.07,d_-.075,d_+.075,0,.92,INOX);caixa(c_-.15,c_+.15,d_-.125,d_+.175,.92,1.,(.09,.09,.1));q=(c_,d_-.125,.84)
    for t_ in (0,2.09,4.19):cil(q,(q[0]+.42*math.sin(t_)*.7,q[1]-.42*math.cos(t_),q[2]+.42*math.sin(t_)*.5),.012,INOX,4)
    cerca((PZS[0],PZS[1]),(PZS[0],PZS[2]),.05,1.45,passo=.17,mont=round(PZS[2]-PZS[1],2));cerca((PZN[0],PZN[1]),(PZN[0],PZN[2]),.05,1.5,passo=.17,mont=round(PZN[2]-PZN[1],2))
    reg('catraca_lateral','catracas e portõezinhos da varanda',[PZN[0],PZN[1],PZS[2]],'portãozinho norte: (-5,84; -44,62) a (-5,84; -43,52) pela 4 e (-5,70; -44,81) a (-5,62; -43,83) pela 2, média; catraca de três braços em v -43,07 (4) e -43,03 (2), u entre -4,9 e -5,6; catraca acessível em (-5,9; -41,6) pela 4; portãozinho sul junto à parede (4)' if geo.FRENTE_NOVA else 'esferas 2, 4 e 5: portãozinho norte em u -6,0, v -44,1 a -43,0; só a 4: catraca acessível em (-5,95; -41,26), catraca de três braços em (-5,6; -42,4) e portãozinho sul de 0,55 m junto à parede','medida')
else:
    parede(-14.46,-39.75,.6,-39.75,0,.95,COL_B);parede(-14.46,-39.75,.6,-39.75,.95,3.55,COR['par']);parede(.6,-40.98,2.8,-40.98,0,.95,COL_B);parede_x(.525,.675,-40.98,-39.7,0,.95,COL_B,'hall_entrada','u',-1);parede_x(.525,.675,-40.98,-39.7,.95,3.55,COR['par'],'hall_entrada','u',-1);ocl(.525,.675,-40.98,-39.7,0,3.55);caixa(2.75,2.85,-41.8,-40.98,0,3.1,COR['par']);caixa(-14.45,-13.5,GV,-40.98,3.55,3.58,(.9,.89,.84));caixa(-13.5,2.8,GV,VF2,3.55,3.58,(.9,.89,.84));caixa(-13.5,2.8,VF2+.2,-40.98,3.55,3.58,(.9,.89,.84));caixa(-14.45,.6,-41.,-39.75,3.55,3.58,(.9,.89,.84))
    for u_ in np.arange(-14.4,2.8,2.4):
        u_=float(u_);cil((u_,GV,3.51),(u_,-40.,3.51),.04,COL_B,5)  # 13/12/2026: 3,51 (era 3,5): o topo do tubo (3,54) ficava 1 cm abaixo das peças de 3,55 (fresta vista de dentro em u −14,4)
    cil((-14.45,-44.7,3.45),(2.8,-44.7,3.45),.04,COL_B,5);cil((-14.45,-40.1,3.45),(.6,-40.1,3.45),.04,COL_B,5)
    caixa(-2.82,-2.42,-39.83,-39.77,0,2.3,(.03,.05,.1));caixilho('v',-39.83,1,-9.7,-8.6,1.6,2.3,2,.03,JAN_B,d=0)
    for u0_,u1_ in ((-7.8,-2.9),(-14.03,-8.3)):  # 23/12/2026: ponta oeste do banco em −14,03 (5: contato do último pé; era −14,4 e passava do tubo de descida)
        caixa(u0_,u1_,-40.35,-39.82,.38,.45,(.6,.08,.06))
        for u_ in np.linspace(u0_+.2,u1_-.2,4):
            u_=float(u_);caixa(u_-.05,u_+.05,-40.3,-39.85,0,.38,(.7,.08,.06))
    reg('lado_oeste','passagem coberta a oeste',[-15.6,2.8,GV,-39.75],'esferas 4 e 5: barra azul de 0,95 m, dois bancos vermelhos, porta preta em u=-2,6, janela em u=-9,7 a -8,6, nervuras azuis e cobertura a 3,55 m','medida')
    # catraca externa e portões da passagem
    caixa(-6.47,-6.33,-42.8,-42.65,0,.98,INOX);caixa(-6.55,-6.25,-42.9,-42.55,.98,1.04,(.09,.09,.1));q=(-6.47,-42.73,.86)
    for t_ in (0,2.09,4.19):cil(q,(q[0]-.42*math.cos(t_),q[1]+.42*math.sin(t_)*.7,q[2]+.42*math.sin(t_)*.5),.012,INOX,4)
    cerca((-7.9,-41.9),(-7.9,-39.8),.05,1.55,passo=.17,mont=2.1);cerca((-8.,-44.4),(-8.,-43.1),.05,1.5,passo=.17,mont=1.3)
    reg('catraca_lateral','catraca e portões da passagem oeste',[-6.4,-42.7],'esfera 4: az -21 a -7, com portão de grade em az -4 a 25; distâncias por elevação na base','medida')
# 21/12/2026: com a pose nova da 5 os extremos do letreiro, no plano u −14,14 (borda da marquise no cadastro), vão de v −46,3 a −40,6 e de z 3,64 a 4,64; o cadastro dá a borda de v −46,0 a −42
if geo.OESTE_NOVO:  # 27/12/2026: plano em u −14,65 (−14,25 no modelo gravado): com ele, a 5 dá a ponta norte em v −46,0 (a frente da marquise) e z 3,26 a 4,08, e a 0 dá z 3,22 a 4,06 na mesma ponta
    sup('marquise_rede',(-14.65,-46.,3.25),(0,4.5,0),(0,0,.83),170,[5],'www.rogacionista.com, @rogacionistabrasilia, REDE ROGACIONISTA, NOSSA VOCAÇÃO É EDUCAR, DESDE 1959: legível na esfera 5, az -59 a 28; imagem real, a 2,3 m. Plano, altura e pontas pelas esferas 5 e 0 (27/12/2026); antes 0,6 m a leste, 0,4 m acima e 1,2 m mais comprido')
    caixa(-14.63,-14.61,-46.,-41.5,3.25,4.08,(.92,.9,.8))
else:
    sup('marquise_rede',(-14.14,-46.28,3.64),(0,5.71,0),(0,0,1.),170,[5],'www.rogacionista.com, @rogacionistabrasilia, REDE ROGACIONISTA, NOSSA VOCAÇÃO É EDUCAR, DESDE 1959: legível na esfera 5, az -55 a 25; imagem real, a 3 m. **Corrige** z=3,0 a 3,86: a borda inferior lê 3,85 m na elevação, com ±0,3 m pela pose da foto')
    caixa(-14.12,-14.08,-46.28,-40.,3.64,4.64,(.92,.9,.8));caixa(-14.12,-14.08,-45.75,-40.,3.55,3.64,(.9,.89,.84))
# parede oeste do prédio: de v=-39,85 até o portão de fundos da esfera 17
CL_B=(.03,.36,.68);CL_R=(.62,.14,.1)
def pele(u_,sg_,v0_,v1_,aberta=None,saida=None):
    "segunda pele: chapa azul de 1,1 a 7,2 m, curva para fora no alto, faixa vermelha, recuo escuro embaixo, escoras azuis; u_ é o topo"
    n_=int((v1_-v0_)/.6);Zs=[1.1,2.6,4.1,5.6,7.2,7.8];Ue=lambda z_:u_-sg_*.4*(1-((z_-1.1)/6.7)**2)
    for i in range(n_):
        a_=v0_+(v1_-v0_)*i/n_;b_=v0_+(v1_-v0_)*(i+1)/n_;c_=CL_B if i%2 else tuple(np.array(CL_B)*.95)
        for z0_,z1_ in zip(Zs,Zs[1:]):
            if aberta and aberta[0]<(a_+b_)/2<aberta[1] and z1_<=7.2:continue
            quad((Ue(z0_),a_,z0_),(Ue(z0_),b_,z0_),(Ue(z1_),b_,z1_),(Ue(z1_),a_,z1_),CL_R if z0_>=7. else c_)
    b0_=Ue(1.1)
    if not aberta:caixa(b0_+.05,b0_+.25,v0_,v1_,0,1.1,(.03,.2,.42))
    elif saida:caixa(b0_-.25,b0_-.05,v0_,saida[0],0,1.1,(.03,.2,.42));caixa(b0_-.25,b0_-.05,saida[1],v1_,0,1.1,(.03,.2,.42))
    caixa(min(u_,u_-sg_*.12),max(u_,u_-sg_*.12),v0_,v1_,7.78,7.84,(.04,.22,.58))
    for v_ in np.arange(v0_+.7,v1_,2.1):
        v_=float(v_)
        if aberta and aberta[0]-.2<v_<aberta[1]+.2:continue
        prisma([(0,0),(.1,0),(.42,1.12),(.3,1.12)],(b0_-sg_*.3,v_,0),(sg_,0,0),(0,0,1),(0,1,0),.1,CL_B)
    ocl(min(b0_,b0_-sg_*.2),max(b0_,b0_-sg_*.2),v0_,v1_,1.1,7.8)
UB_=-15.45
# 23/12/2026: **refeita** (portal_oeste.py; esferas 17 e 5). A chapa é suspensa: pende de postes a cada 4,42 m (8 vãos do poste 1, pela 17, ao poste A, pela 5), com o piso azul passando por baixo até a parede das salas.
# Antes: mureta cheia de 1,1 m sob toda a chapa e escoras inclinadas a cada 2,1 m, que nenhuma das duas fotos mostra; a mureta escondia que faltava a parede do trecho norte.
VS0,VS1,UPN,VPA=(-41.39 if geo.OESTE_NOVO else -40.65),-4.36,-14.46,-27.5  # (27/12/2026, OESTE_NOVO: 5 com a pose nova, quina de baixo em v −41,39; a parede azul acaba entre −27,4, pelo rumo, e −29,3, pela elevação: fica em −27,5; em −28 o piso da passagem invadia a sala ao norte) # (a ponta sul entra 2 cm na tela da passarela, v −4,34: parada em −4,3 deixava ver o céu) pontas da chapa; parede azul do trecho norte (5: pé em u −14,37 a −14,48, encostada nos postes) e onde ela acaba (5: az 80,1, v −27,54)
ZCH=[1.05,2.6,4.1,5.6,7.2,7.8];UCH=[-15.12,-15.35,-15.46,-15.54,-15.59,-15.6]  # face: 17 a 1,05 e 2,64 m (−15,14 e −15,35); 5 na quina de baixo (−15,11); topo a 7,8 contra o céu, 5 e 17: −15,57 a −15,62; entre 2,6 e 7,8, interpolada
n_=int((VS1-VS0)/.6)
LNC=(lambda z_:-.108*(z_-ZCH[0])) if geo.OESTE_NOVO else (lambda z_:float(np.interp(z_,ZCH,UCH))-UCH[0])  # quanto a ponta norte avança para o norte em cada altura; 27/12/2026: reta de 0,108 m por metro (5: −41,39 a 1,05 m, −41,5 a 3,2 e −41,7 a 4,5; foto de 2016: −42,12 no topo)
UFE=-14.7 if geo.OESTE_NOVO else UPN  # borda leste do fecho branco (5: u −14,71 a 1,05 m)
for i in range(n_):
    a_=VS0+(VS1-VS0)*i/n_;b_=VS0+(VS1-VS0)*(i+1)/n_;c_=CL_B if i%2 else tuple(np.array(CL_B)*.95)
    for z0_,z1_,p_,q_ in zip(ZCH,ZCH[1:],UCH,UCH[1:]):
        g_,h_=((LNC(z0_),LNC(z1_)) if geo.OESTE_NOVO else (p_-UCH[0],q_-UCH[0])) if i==0 else (0.,0.)  # a ponta norte se inclina para o norte tanto quanto a face para oeste (5: quina em v −40,65 a 1,05 m e −40,93 a 3,0 m)
        quad((p_,a_+g_,z0_),(p_,b_,z0_),(q_,b_,z1_),(q_,a_+h_,z1_),CL_R if z0_>=7. else c_)
        if i==0 and not geo.OESTE_NOVO:quad((p_,a_+g_,z0_),(q_,a_+h_,z1_),(UFE,a_+h_,z1_),(UFE,a_+g_,z0_),(.92,.91,.87))  # fecho branco da ponta norte, da chapa à parede (5: base de u −15,11 a −14,61)
caixa(-15.63,-14.97,VS0+(LNC(7.8) if geo.OESTE_NOVO else UCH[5]-UCH[0])-.03,VS1,7.78,7.84,(.04,.22,.58))
NPC,PPC=(10,3.996) if geo.OESTE_NOVO else (9,4.423)  # 27/12/2026: a 5 mostra dez postes, passo de 4,0 m; a 17 lia 4,33 porque está sobre a faixa vermelha, 13 cm abaixo do piso dos postes
for k_ in range(NPC):
    prisma([(-14.76,0),(-14.64,0),(UCH[0]+.23,ZCH[0]),(UCH[1]+.23,ZCH[1]),(UCH[2]+.23,ZCH[2]),(UCH[2]+.11,ZCH[2]),(UCH[1]+.11,ZCH[1]),(UCH[0]+.11,ZCH[0])],(0,-4.54-PPC*k_,0),(1,0,0),(0,0,1),(0,1,0),.12,(.03,.26,.56));caixa(-14.83,-14.57,-4.67-PPC*k_,-4.41-PPC*k_,.004,.02,(.05,.25,.45))
caixa(UPN,UPN+.15,-39.675,VPA,0,1.1,(.03,.3,.5));caixa(UPN,UPN+.15,-39.675,VPA,1.1,3.55,COR['par']);caixa(UPN+.15,-13.12,VPA-.15,VPA,0,1.1,(.03,.3,.5));caixa(UPN+.15,-13.12,VPA-.15,VPA,1.1,3.55,COR['par']);ocl(UPN,UPN+.15,-39.675,VPA,0,3.55)
caixa(-13.14,-13.12,VPA,SPN-.15,0,1.07,(.03,.36,.6))  # barrado azul da parede das salas W_12 a W_20, continuação do que a 17 mede na sala junto ao portão
caixa(-13.16,-13.12,VPA,-4.4,3.,4.42,(.93,.92,.88))  # face de fora da parede das salas entre a janela de baixo e a de cima: faltava de 3,0 a 3,37 m, e acima disso aparecia por fora o rodapé e o barrado de dentro da Sala 18 (17: branca e contínua até pelo menos 3,4 m)
if geo.OESTE_NOVO:  # o fecho sobe inclinado até o bloco de cima e volta para a parede da varanda; a volta é suposta
    WHF=(.92,.91,.87);fv=lambda z_:VS0+LNC(z_)
    ZFE=[1.05,2.6,3.585,4.1,5.6,6.85,7.2,7.78]  # a faixa vermelha da fachada segue até a quina da chapa, de 6,85 a 7,70 m (0: elevação 8,7 a 10,5 graus em az 61; a 5 mostra o mesmo de baixo)
    for z0_,z1_ in zip(ZFE,ZFE[1:]):
        ue_,ul_=[float(np.interp(z_,ZCH,UCH)) for z_ in (z0_,z1_)],UFE if z1_<3.6 else -13.6
        c_=CL_R if z0_>6.8 else WHF
        if ul_==UFE:quad((ue_[0],fv(z0_),z0_),(ue_[1],fv(z1_),z1_),(ul_,fv(z1_),z1_),(ul_,fv(z0_),z0_),c_);continue
        e0_,e1_=[float(np.interp(z_,(5.6,6.85,7.2,7.78),(5.6,6.7,7.,7.4))) if z_>5.6 else z_ for z_ in (z0_,z1_)]  # junto ao bloco de cima a faixa desce 0,15 a 0,38 m para encontrar a dele, que não foi mexida
        quad((ue_[0],fv(z0_),z0_),(ue_[1],fv(z1_),z1_),(-14.97,fv(z1_),z1_),(-14.97,fv(z0_),z0_),c_);quad((-14.97,fv(z0_),z0_),(-14.97,fv(z1_),z1_),(ul_,fv(e1_),e1_),(ul_,fv(e0_),e0_),c_)
    quad((-13.6,fv(3.585),3.585),(-13.6,fv(7.4),7.4),(-13.6,VF2+.02,7.4),(-13.6,VF2+.02,3.585),WHF);quad((UFE,VW+.02,1.05),(UFE,fv(1.05),1.05),(UFE,fv(3.585),3.585),(UFE,VW+.02,3.585),WHF);caixa(UFE,UPN,VW,VW+.1,1.05,3.55,WHF)
else:caixa(UPN-.02,-14.12,-41.02,-40.99,3.565,4.66,(.92,.91,.87));caixa(UPN-.02,-13.7,-41.05,-41.02,4.6,7.3,(.92,.91,.87))  # acima da marquise o fecho segue até o letreiro (u −14,12) e até o bloco de cima (−13,70): suposto, nenhuma foto mostra esse canto por trás do letreiro; sem ele havia 28 cm de céu
prisma([(-14.4,6.325),(-14.4,7.79)]+[(float(np.interp(z_,ZCH,UCH))+.004,z_) for z_ in (7.79,7.2,6.325)],(0,-4.385,0),(1,0,0),(0,0,1),(0,1,0),.03,CL_B)  # segue o perfil da chapa 4 mm por dentro: a caixa reta saía até 3,5 cm dela embaixo e dividia a face em u −15,6 (cel152); ponta sul acima da cobertura da passarela: suposto (nenhuma foto mostra; de baixo da chapa via-se o céu por ali)
cil((-14.61,-40.9 if geo.OESTE_NOVO else -40.2,0),(-14.61,-40.9 if geo.OESTE_NOVO else -40.2,3.5),.1,CL_B,10)
reg('parede_azul_O','segunda pele a oeste',[-15.12,VS0,VS1],'chapa azul suspensa em postes. Postes: 17 (cinco, v −4,55 a −21,88, passo 4,33) e 5 (sete, v −39,93 a −14,89); borda inferior a 1,05 m (17); inclinada para fora: u −15,12 embaixo, −15,35 a 2,6 m, −15,6 a 7,8 m (17 e 5); fecho branco e tubo de descida na ponta norte (5); fica entre a marquise e a passarela. **Corrige** a mureta cheia e as escoras a cada 2,1 m'+(' **27/12/2026 (OESTE_NOVO, revogável; oeste_conjunto.py):** ponta norte em v −41,39 embaixo e −42,12 no topo; dez postes a cada 4,0 m, de v −4,54 a −40,5.' if geo.OESTE_NOVO else ''),'medida')
reg('parede_sob_chapa_O','parede sob a chapa, trecho norte',[UPN,-39.7,VPA],'esfera 5: parede azul encostada nos postes, pé em u −14,37 a −14,48, acaba em v −27,5; faltava no modelo (atrás da mureta o raio entrava 13 m no prédio). Altura acima de 1,05 m escondida pela chapa e a volta para leste em v −27,5: supostas'+(' **27/12/2026 (OESTE_NOVO, revogável; oeste_conjunto.py):** fim relido: −27,4 pelo rumo e −29,3 pela elevação; fica em −27,5.' if geo.OESTE_NOVO else ''),'medida')
# chão a oeste: faixa vermelha entre os lados azuis
RC1_=-15.45  # onde a parede sob a rampa acaba e a faixa vermelha estreita (17: borda oeste −17,41 a −17,47 ao sul, −17,01 a −17,07 ao norte; 5: −17,0 a −17,2)
solo_cx(-26.,UB_,GV,14.,.001,.003,(.09,.32,.5),'faixa_azul_passagem_O');solo('faixa_azul_passagem_O',(UB_,UPN,GV,VPA),.003,(.09,.32,.5));solo('faixa_azul_passagem_O',(UB_,-13.12,VPA,-9.),.003,(.09,.32,.5));caixa(-17.42,-15.65,RC1_,-4.3,.012,.016,(.72,.2,.13));caixa(-17.05,-15.62,-40.9 if geo.OESTE_NOVO else -42.,RC1_,.012,.016,(.72,.2,.13));
if geo.NIVEL_SUL:  # 27/12/2026: a faixa é um rebaixo entre os tablados (nivel_sul.py o abre); a borda do tablado também é pintada; grelha na ponta sul (26: v 15,47 a 15,90), junto do degrau
    caixa(-17.24,-15.58,-4.3,geo.REB_V[1]-.01,.012,.016,(.72,.2,.13));caixa(-17.12,-15.74,15.47,15.9,.016,.018,(.5,.16,.11))
    for k_ in range(26):caixa(-17.1+k_*.053,-17.075+k_*.053,15.5,15.87,.018,.02,(.2,.08,.06))
else:caixa(-17.17,-15.7,-4.3,15.75,.012,.016,(.72,.2,.13));caixa(-17.35,-17.17,-4.3,15.75,.012,.016,(.27,.08,.03))  # a faixa escura fazia as vezes da sombra do rebaixo
solo_cx(-15.5,UPT,-4.3,VPS,.002,.005,(.42,.4,.36),'piso_cinza_passagem_O');solo_cx(-14.7,UPT,VPS,7.43,.002,.005,(.42,.4,.36),'piso_cinza_passagem_O');solo_cx(UB_,-14.7,VPS,8.,.001,.003,(.09,.32,.5),'faixa_azul_passagem_O')
if geo.OESTE_NOVO:  # 27/12/2026: ponta norte da faixa, com o braço para leste, pelo chão retificado da 5; e duas tampas de inspeção
    solo('ponta_faixa_vermelha',[(u_-.4,v_) for u_,v_ in ((-16.65,-40.9),(-16.69,-41.92),(-16.89,-42.05),(-16.87,-43.01),(-16.79,-43.33),(-16.63,-43.46),(-16.,-43.44),(-15.26,-43.33),(-14.67,-43.24),(-14.43,-43.01),(-14.47,-41.94),(-14.56,-41.81),(-15.48,-41.83),(-15.47,-41.31),(-15.32,-40.98),(-15.22,-40.9))],.005,(.72,.2,.13))
    for a_,b_,c_,d_ in ((-18.87,-18.4,-44.62,-44.09),(-17.88,-17.45,-41.59,-41.05)):solo_cx(a_,b_,c_,d_,.002,.006,(.5,.6,.62),'tampas_inspecao_O')
    caixa(-16.55,-16.3,GV+.1,GV+.4,0,.28,(.45,.44,.4));reg('motor_portao_O','motor do portão de correr oeste',[-16.4,GV+.25],'esfera 5, junto ao poste do meio; tamanho aproximado','estimada')
    reg('ponta_faixa_O','ponta norte da faixa vermelha e tampas',[-17.3,-14.8,-43.46,-40.9],'esfera 5, chão retificado com a pose de 27/12/2026: ponta arredondada com um braço até u −14,8; duas tampas metálicas de 0,5 m. A faixa é rebaixada 13 a 15 cm entre os lados azuis de v −40,8 a −29 (5; degrau visível dos dois lados); o modelo segue plano','medida')
# 14/12/2026 (fotoconsistência, grupos B 9 e 21; esferas 22 e 17 por perfis transversais do chão e ortofoto do plano z=0): a faixa vermelha da passagem 17-22 vai de
# u -17,17 a -15,70 (borda leste -15,66 a -15,69 na 22, de v 6,5 a 12,5; -15,72 a -15,77 na 17, de v 1,5 a 2,5; oeste -17,16 a -17,21 e -17,1), com uma faixa
# vermelho-escura de 0,2 m a oeste (-17,35 a -17,17, a mesma nas duas, vista de 1,5 e de 3,6 m, logo no plano do chão; canaleta ou pintura em sombra: ilegível).
# Antes: -17,35 a -16,3 ("plantas retificadas"), com as mesmas poses (inalteradas desde 03/11); o -17,35 era a borda de fora da faixa escura.
# O cinza ia de v -4,3 a 14 e de u -15,5 a -13; as fotos mostram cinza só no vão do portão (v -4,3 a -0,4) e piso azul gasto de -15,7 até a parede (u -14,7) e
# até a escada azul (v 8 a 14). A leste de -14,7, entre v -0,4 e 8, o cinza fica (recinto atrás da parede, não visto)
reg('chao_sob_chapa_O','faixa azul até a parede sob a chapa azul pendurada',[UB_,-13.12,-45.1,-9.],'esferas 5 e 17: o piso azul segue sob a chapa até a base da parede (u −14,46 até v −27,5; −13,12 dali para o sul, 23/12/2026); antes não havia chão entre a chapa (u −15,45) e a parede (u −15,0); extensão em v até o azul da rampa, sem leitura a norte da esfera 5','inferida')
# etapa 3: o piso azul ia só até a chapa pendurada (UB_ = −15,45, borda de baixo a 1,1 m); entre ela e a parede do prédio (u −15,0) ficava um vão de 0,45 m sem chão, tapado nos raios rasantes pela face lateral de 2 mm da caixa fina; na esfera 5 o piso azul claro segue sob a chapa até a base da parede. A extensão vai até v −9, onde começa o piso azul da rampa, que já ocupava esse trecho
reg('chao_O','chão a oeste',[-26.,-13.],'esferas 5, 17 e 22: azul nos lados, faixa vermelha e cimento no vão do portão. Ao sul do portão a faixa fica em u -17,4 a -15,6 pela esfera 17 (-17,3 a -15,6 de v -10 a -4, por perfis do chão em 14/12/2026); ao norte de v -15,45 ela estreita para -17,05 a -15,62 (17 e 5; a diferença de 0,7 m entre as duas era da pose da 5, corrigida em 21/12/2026). Ao norte, de v -4,3 a 15,6: -17,17 a -15,70, com faixa vermelho-escura de 0,2 m a oeste, pelas esferas 22 e 17 (o texto anterior dizia que o meio entre as duas leituras fora adotado, mas o código seguia a 17)','medida')
# rampa oeste: sobe de norte para sul sob o arco vermelho e vira à esquerda no patamar, entrando no colégio
ZLP=ZP9  # 23/12/2026: 2,66; antes 2,54. # cota do patamar oeste: onde a rampa da passarela acaba (21/12/2026: 2,695 → 2,54; as vergas sob ele foram medidas em 2,38 e a laje tem 0,20)
# ===== rampa coberta oeste =====
# 21/12/2026: **refeita**. O usuário: "ele não tem essa virada, ele vira em 90 graus direto". A rampa estava 1 a 1,5 m a oeste e tinha no alto um patamar
# de virada saliente (u −18,6 a −17,3, v −6,3 a −4,35) que só servia para ligar uma rampa fora do lugar ao patamar: não existe em foto nenhuma.
# Causa: poses das esferas 5 (1,0 m a oeste), 49 (0,3 m a leste) e rumo da 17 (0,74°); corrigidas em poses_entrada.json (pose_esfera5.py e pose_esfera49.py).
# Face leste (u): esfera 5 −17,37 a −17,41 (v −38 a −30); 49 −17,39 a −17,42 (v −7,8 a −5,2); 17 −17,41 a −17,47 (v −15,4 a −8,6). Lateral oeste: 49 −19,03 a −19,05;
# 5 −19,10. Pé: portal em v −38,25 (base dos montantes em z 0,00). A 49 vê a lateral oeste seguir reta do patamar para dentro da rampa e a leste morrer no
# poste de canto do guarda-corpo norte: a rampa chega ao nível do patamar na face norte dele (v −4,34) e a saída é a leste, em 90 graus, já no patamar.
LW_=-18.3;AW0,AW1,AVN,AVS=-19.05,-17.42,(-39.05 if geo.OESTE_NOVO else -38.25),-4.34;AVT=AVS
ZRP=lambda v:ZLP*min(1.,(v-AVN)/(AVT-AVN))  # 2,66 m em 33,9 m: 7,8%
ZQD=ZLP+.135  # linha do quadro no fim: as travessas ficam a 1,26, 1,49 e 1,71 dela na 49 (v −6 a −9) e do piso na 5 (v −36 a −38); o quadro sobe 7,9%, um pouco mais que o piso
# beiral: 2,28 m no pé (esfera 5, plano do portal: 2,28 dos dois lados) e 4,71 no fim (esfera 49: 4,66 a 4,71 no fim; 4,34 em v −9,56 e 4,25 em v −10,9, 2,06 a 2,07 acima do piso); sobe um pouco menos que o piso
ZBW=lambda v:2.28+(ZLP+2.16-2.28)*(v-AVN)/(AVS-AVN);OVR=.1
WH=(.9,.91,.92);RD=(.62,.2,.17);PISOR=(.86,.82,.74);AZE=(.05,.3,.62)
def barra_v(u0,u1,v0,v1,f0,f1,col):
    "peça comprida em v entre as alturas f0(v) e f1(v) (inclinada como a rampa ou a escada), com as seis faces"
    P=lambda i,j,k:(u1 if i else u0,v1 if j else v0,(f1 if k else f0)(v1 if j else v0))
    for f in ((P(0,0,1),P(1,0,1),P(1,1,1),P(0,1,1)),(P(0,0,0),P(0,1,0),P(1,1,0),P(1,0,0)),(P(0,0,0),P(1,0,0),P(1,0,1),P(0,0,1)),(P(0,1,0),P(0,1,1),P(1,1,1),P(1,1,0)),(P(0,0,0),P(0,0,1),P(0,1,1),P(0,1,0)),(P(1,0,0),P(1,1,0),P(1,1,1),P(1,0,1))):quad(*f,col)
mais=lambda d:(lambda v:ZRP(v)+d);qd=lambda d:(lambda v:ZQD*(v-AVN)/(AVS-AVN)+d)
VR0=AVN+.16*(AVS-AVN)/ZLP  # onde a laje de 16 cm sai do chão: antes disso a base fica em z 0 (enterrada, deslocava a grade do testa_modelo.py)
barra_v(AW0,AW1,AVN,VR0,lambda v:0.,mais(0.),PISOR);barra_v(AW0,AW1,VR0,AVS,mais(-.16),mais(0.),PISOR)
# faixas antiderrapantes transversais: esfera 5 (8 faixas, v −38,03 a −35,79, passo 0,30 a 0,34; ponta oeste a u −18,99); no alto, esfera 49: v −4,09 (já no patamar) e −4,56, passo 0,24
for v_ in [float(x_) for x_ in np.arange(AVN+.22,-4.7,.32)]+[-4.56]:
    quad(*[(u_,q_,ZRP(q_)+.004) for u_,q_ in ((AW0+.26,v_-.02),(AW1-.13,v_-.02),(AW1-.13,v_+.02),(AW0+.26,v_+.02))],(.14,.13,.12))
# paredes sob a rampa. **Recuo aberto** de v −29,5 a −15,45: a 17 vê a parede branca acabar em v −15,44 e, dali para o norte, um vão sob a rampa com piso cinza;
# a 5 vê, do outro lado, a parede norte acabar em v −29,6 (quina vertical em az 91,7) e a ponta da parede sul ao fundo. O fundo do recuo não é legível (parede oeste suposta).
RC0,RC1=(-30. if geo.OESTE_NOVO else -29.5),-15.45;z0_=lambda v:0.;zs_=mais(-.16)
barra_v(AW1-.1,AW1,VR0,RC0,z0_,zs_,WH);barra_v(AW1-.1,AW1,RC1,AVS,z0_,zs_,WH);barra_v(AW0,AW0+.1,VR0,AVS,z0_,zs_,WH)
barra_v(AW0+.1,AW1-.1,RC0-.1,RC0,z0_,zs_,WH);barra_v(AW0+.1,AW1-.1,RC1,RC1+.1,z0_,zs_,WH)
# portas e janelas: média das esferas 17 (plano −17,44) e 49 (plano −17,42), que diferem de 0,1 a 0,7 m em v; alturas pela 17
PORT_O=[(-12.8,-12.0,1.84),(-7.95,-7.2,1.96)];JAN_O=[(-14.95,-13.2,1.35,1.7),(-11.15,-10.,1.6,1.95),(-9.65,-8.4,1.72,2.08),(-7.,-5.95,1.94,2.3)]
for p,q,h_ in PORT_O:caixa(AW1-.02,AW1+.02,p,q,0,h_,(.03,.2,.55))
for p,q,z0_,z1_ in JAN_O:caixa(AW1-.02,AW1+.02,p,q,z0_,z1_,(.04,.05,.08))
ocl(AW1-.1,AW1,AVN,RC0,0,.001);ocl(AW1-.1,AW1,RC1,AVS,0,.001)
# laterais iguais: mureta, painel, corrimão redondo, travessas chatas e testeira azul sob o beiral, com alturas constantes acima do piso da rampa.
# 21/12/2026 (cel92), relido em 6 rumos por lado e por esfera. Centro das travessas: a 49 dá 1,26, 1,48 a 1,51 e 1,70 a 1,73 a leste (v −6,3 a −9,3); a 5 dá 1,24, 1,46 a 1,48, 1,67 a 1,72
# e uma **quarta** a 1,92 a 1,95 a leste e 1,25, 1,49, 1,73 e 1,92 a 1,95 a oeste (v −36 a −38). Testeira: base 2,10 a 2,11 acima do piso no pé (5, dois lados) e 1,90 a 1,93 em v −8,2 a −11,3 (49, dois lados):
# 0,16 de altura. **Corrige** 0,28 a leste, que engolia a travessa de cima. A quarta encontra a testeira por volta de v −16, porque o beiral sobe menos que o piso.
VPO=[AVN]+([-36.,-31.1,-26.6] if geo.OESTE_NOVO else [-35.33,-30.9,-26.4])+[-23.05,-19.7,-15.8,-12.05,-8.1,AVS]  # montantes: 5 (−35,3, −30,89, −26,41) e 49 (leste −8,24, −12,14 e −15,96; oeste −11,99, −15,81 e −19,72); −23,05 interpolado
for u0_,u1_,um0_,um1_ in ((AW0,AW0+.1,AW0,AW0+.25),(AW1-.1,AW1,AW1-.1,AW1)):  # a mureta oeste tem a largura e a face de dentro da do patamar (49: reta única, u −18,8)
    um_=(u0_+u1_)/2
    barra_v(um0_,um1_,AVN+.05,AVS,mais(0.),qd(.2),(.94,.94,.93));barra_v(um_-.015,um_+.015,AVN+.05,AVS,qd(.31),qd(.98),(.03,.17,.45) if u0_==AW0 else AZE)
    barra_v(u0_,u1_,AVN+.05,AVS,lambda v:ZBW(v)-.16,ZBW,AZE)
    cil((um_,AVN+.05,qd(1.05)(AVN+.05)),(um_,AVS,ZQD+1.05),.03,COL_B,6)
    for dz_,vf_ in ((1.26,AVS),(1.49,AVS),(1.71,AVS),(1.925,-15.8)):barra_v(um_-.015,um_+.015,AVN+.05,vf_,qd(dz_-.026),qd(dz_+.026),COL_B)
    for a_,b_ in zip(VPO[:-1],VPO[1:]):barra_v(um_-.011,um_+.011,(a_+b_)/2-.011,(a_+b_)/2+.011,qd(.95),lambda v:ZBW(v)-.1,COL_B)  # montante fino no meio do vão: 49 (leste v −6,23 e −10,09, oeste −10,10; 0,35° a 3 m, 2 cm); a 5 mostra um a leste em v ≈ −36,8, atrás das travessas
    for v_ in np.arange(AVS-1.,AVN+.3,-.87):barra_v(um_-.022,um_+.022,float(v_)-.012,float(v_)+.012,qd(.3),qd(.99),(.02,.1,.3))  # divisões do painel: 49, lado oeste, em v −6,19, −7,06 e −7,9
    for v_ in VPO[1:-1]:barra_v(u0_-.005,u1_+.005,v_-.05,v_+.05,mais(0.),lambda v:ZBW(v)-.1,COL_B)
# portão do pé (esfera 5): montantes em u −17,45 e −19,1, viga a 2,24, travessa a 1,08; 12 barras verticais iguais, a cada 1,5 a 1,7° (21/12/2026: sai o montante do meio, que a foto não tem)
for u_ in (AW0,AW1-.1):caixa(u_,u_+.1,AVN-.05,AVN+.05,0,2.28,COL_B)
UM_=(AW0+AW1)/2
caixa(AW0+.1,AW1-.1,AVN-.03,AVN+.03,2.2,2.28,COL_B);caixa(AW0+.1,AW1-.1,AVN-.03,AVN+.03,.02,.07,COL_B)
cil((AW0+.1,AVN,1.08),(AW1-.1,AVN,1.08),.02,COL_B,5)
for k_ in range(1,13):
    x_=AW0+.1+(AW1-AW0-.2)*k_/13
    cil((x_,AVN,.07),(x_,AVN,2.2),.01,COL_B,4)
# cobertura em **arco de círculo** (21/12/2026; era parábola, mais magra nos ombros): 14 pontos da borda de fora na esfera 5, no plano do portal, dão bordas em u −19,25 e −17,34 (z 2,28)
# e fecho a 2,995; o círculo de raio 0,99 passa por eles a 1 cm nos 3 conferidos à mão (u −18,97, −17,73 e −17,66). 12 gomos de ângulo igual
nw_=12;CB0,CB1,FLR=-19.23,AW1+OVR,.71;CBC,CBH=(CB0+CB1)/2,(CB1-CB0)/2;CBR=(CBH*CBH+FLR*FLR)/(2*FLR);TH_=np.linspace(-1,1,nw_+1)*math.asin(CBH/CBR);PQ_=[float(x_) for x_ in CBC+CBR*np.sin(TH_)];PQ_[0],PQ_[-1]=CB0,CB1;PZ_=[max(0.,float(z_)) for z_ in FLR-CBR+CBR*np.cos(TH_)]
A_=lambda x_:float(np.interp(x_,PQ_,PZ_))
for v0_ in np.arange(AVN,AVS-.01,1.5):
    v0_=float(v0_);v1_=min(v0_+1.5,AVS)
    for i in range(nw_):
        p0,p1=PQ_[i],PQ_[i+1];c_=RD if i%2 else tuple(np.array(RD)*.92);quad((p0,v0_,ZBW(v0_)+A_(p0)),(p1,v0_,ZBW(v0_)+A_(p1)),(p1,v1_,ZBW(v1_)+A_(p1)),(p0,v1_,ZBW(v1_)+A_(p0)),c_);quad((p0,v1_,ZBW(v1_)+A_(p0)+.02),(p1,v1_,ZBW(v1_)+A_(p1)+.02),(p1,v0_,ZBW(v0_)+A_(p1)+.02),(p0,v0_,ZBW(v0_)+A_(p0)+.02),c_)  # as duas faces: vista de cima a cobertura sumia
# arcos de tubo da cobertura: a esfera 5 mostra um azul-claro na borda do pé e outro escuro por dentro, no segundo montante; os demais, um por montante, são inferidos. Raio estimado
for v_,rr_ in [(AVN+.045,.035)]+[(v_,.025) for v_ in VPO[1:-1]]:
    rt_=(CBR-rr_-.012)/CBR;pt_=[(CBC+(p_-CBC)*rt_,ZBW(v_)+FLR-CBR+(z_-FLR+CBR)*rt_) for p_,z_ in zip(PQ_,PZ_)]  # concêntrico, por dentro da cobertura; na 5 o eixo do tubo vai de u −17,40 a −19,19, apoiado nos postes
    for (p0,z0_),(p1,z1_) in zip(pt_[:-1],pt_[1:]):cil((p0,v_,z0_),(p1,v_,z1_),rr_,COL_B,6)
reg('rampa_O','rampa externa a oeste',[[AW0,AVN],[AW1,AVS]],'**função informada pelo usuário:** é rampa, sobe para o sul e vira à esquerda para entrar, em 90 graus, direto no patamar. **21/12/2026, refeita** (o usuário apontou a virada inexistente): u −19,05 a −17,42, de v −38,25 a −4,34, sobe 2,695 m (7,9%). Face leste por três esferas (5, 17 e 49) com diferença de até 0,1 m; lateral oeste por duas (5 e 49, 0,07 m); pé pela 5; largura de 1,63 m coerente com a cobertura de 1,7 m na foto aérea de 2016. Saem o patamar de virada saliente e a largura de 2,5 m (foto de 2021, tomada oblíqua). Alturas de travessas pelas esferas 5 e 49'+(' **27/12/2026 (OESTE_NOVO, revogável; oeste_conjunto.py):** pé em v −39,05 (era −38,25), pela 5 posta contra a 0, a 4 e a foto de 2016; sobe 2,66 m em 34,7 m (7,7%).' if geo.OESTE_NOVO else ''),'medida')
reg('sob_rampa','paredes sob a rampa',[AW1,AVN,AVS],'esferas 17 e 49: parede branca com 2 portas azuis e 4 janelas ao sul de v −15,45; esferas 17 e 5: vão aberto sob a rampa de v −29,5 a −15,45 (as duas pontas de parede são vistas, uma de cada lado); fundo do vão e interior não fotografados','estimada')
reg('grade_rampa','guarda-corpo e grade da rampa',[AW0,AW1],'esferas 5 e 49: mureta, painel azul, corrimão redondo, travessas chatas a 1,26, 1,49 e 1,71 m do piso (e uma quarta a 1,92 no trecho baixo), testeira de 0,16 m sob o beiral e montantes nos dois lados, com um montante fino no meio de cada vão; um dos dez montantes interpolado; portão de barras no pé pela esfera 5','medida')
# borda oeste do patamar: **reta**, continuação da lateral oeste da rampa (esfera 49: pé da mureta em u −18,77 a −18,80 de v −3,1 a −4,5; painel e viga no plano −19,0).
# 21/12/2026: sai a "mureta curva" (trecho diagonal até (−18,12; −4,05)), que era a leitura do fim da mureta com a pose antiga e fechava parte da boca da rampa.
# Perfil dos guarda-corpos altos, acima do piso (ajuste conjunto 48 × 49, guarda oeste: viga 4,58 a 4,72, barras 4,33, 4,09 e 3,85, corrimão 3,60, com o piso a 2,534; o norte, lido só pela 49 em 8 rumos por barra, chega ao poste
# de canto com 4,35, 4,11, 3,86 e 3,60: as mesmas alturas). O norte **sobe para leste com o piso**: viga, três barras, corrimão e painel sobem 0,17 a 0,19 m em 2,0 m, em linha reta, e o montante leste é perpendicular a eles.
# Antes: alturas 1,27, 1,53 e 1,78 acima de 2,695 (12 cm altas demais: a 48 já mostrava isso, 0,55° abaixo do modelo) e o norte nivelado
PERF=((1.18,.03),(1.418,.022),(1.636,.022),(1.86,.022))  # 23/12/2026, guarda_oeste.py (48 e 49 juntas): 1,18, 1,42, 1,64 e 1,86 ± 0,01 acima do patamar; a face norte, só pela 49, dá 1,18, 1,40, 1,65 e 1,87. Antes 1,06, 1,32, 1,56 e 1,80
def guarda_alta(eixo,c,a0,a1,postes,zb,vz=(2.06,2.205),va1=None,esp=.14,mur=(-.05,.07),hm=.27,pt=1.085,pb=.38):
    "guarda-corpo alto reto no plano eixo=c, de a0 a a1, sobre o piso de cota zb(x): mureta, painel, corrimão, três barras, viga (até va1) e postes"
    C_=lambda p,q,r,s,d0,d1,col:(barra_v(p,q,r,s,lambda x:zb(x)+d0,lambda x:zb(x)+d1,col) if eixo=='u' else barra_u(r,s,p,q,lambda x:zb(x)+d0,lambda x:zb(x)+d1,col))
    R_=lambda x,d:(c,x,zb(x)+d) if eixo=='u' else (x,c,zb(x)+d)
    C_(c+mur[0],c+mur[1],a0,a1,0,hm,(.94,.94,.93));C_(c-.015,c+.015,a0,a1,pb,pt,(.03,.17,.45))  # mureta 0,27, painel de 0,38 a 1,08 (guarda_oeste.py)
    for dz_,r_ in PERF:cil(R_(a0,dz_),R_(a1,dz_),r_,COL_B,6 if r_>.025 else 4)
    C_(c-esp/2,c+esp/2,a0,a1 if va1 is None else va1,vz[0],vz[1],COL_B)
    for x_ in postes:C_(c-.065,c+.065,x_-.065,x_+.065,0,vz[0]+.02,COL_B)
ZPT=lambda x:ZLP
UGO=-19.0;guarda_alta('u',UGO,AVS,-1.9,(-4.17,-2.55),ZPT)  # postes: 49 em az −157 (v −4,18) e az 169 a 172 (v −2,48 a −2,64)
cil((UGO+.09,AVS,ZLP+.85),(UGO+.09,-1.9,ZLP+.85),.022,COL_B,6)  # segundo corrimão, por dentro (49: el −21, z 3,43)
reg('patamar_borda_O','borda oeste do patamar',[UGO,AVS,-1.95],'esfera 49 com a pose corrigida: mureta reta (4 leituras do pé em u −18,77 a −18,80), painel, corrimão, três barras e viga azul de 4,58 a 4,72 m (com a 48); segue sem quebra pela rampa ao norte e pela escada ao sul','medida')
# muro e portão opaco ao norte, com vasos
# 13/12/2026: entre a parede azul de u −21,3 a −21,1 (até v −41,7) e a branca de u −21,0 a −20,8 (desde −41,7) havia um rasgo de
# 10 cm de lado a lado (2 pontos de vista por dentro, frestas.py); nas esferas 2, 3 e 4 a parede é contínua: tampa de 10 cm em v −41,8 a −41,7
# 21/12/2026: **corrige** 1,3 a 1,5 m para leste. Esfera 5 (pose nova): pé do muro em u −19,47 a −19,54 (v −38,2 a −40,6), pé do portão em −19,75 a −19,91 (v −42,4 a −45,0),
# encontro dos dois em v −42,1; topo do muro 2,64 a 2,79 e do portão 2,45 a 2,49. A esfera 4, sozinha, dá −19,0 a −19,8. O −21,2 antigo "coincidia" com o limite do lote por acaso da pose errada
VPG0,VPG1=(GV+.05,-43.13) if geo.OESTE_NOVO else (-45.1,-42.1)  # 27/12/2026: do poste da cerca à quina do muro (5)
caixa(-19.95,-19.8,VPG0,VPG1,0,2.47,(.04,.2,.55));caixa(-19.8,-19.7,VPG1-.1,VPG1,0,2.47,(.04,.2,.55));caixa(-19.7,-19.52,VPG1,-30.,0,2.72,(.93,.92,.88));ocl(-19.7,-19.52,VPG1,-30.,0,2.72);caixa(-19.52,-19.17,AVN-.05,AVN+.25,0,.42,(.8,.78,.74))  # o muro segue ao lado da rampa: a 5 o vê pelo portão até az 101,5 (v ≈ −30), onde aparece céu acima dele (fonte única); bloco de concreto no pé do portal, az 121 a 125
reg('portao_opaco_O','portão azul fechado',[-19.8,VPG0,VPG1],'esferas 5 (pé e topo em 5 rumos) e 4 (pé e quinas); fica cerca de 1,2 m para dentro do limite do lote do cadastro (−21,1)'+(' **27/12/2026 (OESTE_NOVO, revogável; oeste_conjunto.py):** do poste da cerca, v −45,8, à quina do muro, −43,13.' if geo.OESTE_NOVO else ''),'medida')
# vasos: esfera 5, contato da frente com o piso em (−18,63; −40,72), (−19,10; −41,60) e (−18,83; −42,07); centro = contato + raio. A esfera 4 vê os mesmos três, com rumos coerentes (pose_esfera5.py)
for u_,v_,rv_ in (((-18.82,-41.1,.28),(-19.22,-42.23,.2),(-19.09,-42.8,.3)) if geo.OESTE_NOVO else ((-18.86,-40.56,.28),(-19.27,-41.57,.2),(-19.1,-42.09,.3))):
    cil((u_,v_,0),(u_,v_,.55),rv_,(.92,.92,.88),12);rng=np.random.default_rng(int(abs(v_)*10))
    for k in range(18):
        t2=k/18*2*np.pi;L_=rng.uniform(.3,.6);d2=np.array([math.cos(t2),math.sin(t2),0]);d2[0]=max(d2[0],-.35);b_=np.array([u_,v_,.55]);t3=b_+d2*L_+np.array([0,0,rng.uniform(.5,1.2)]);lt=np.array([-d2[1],d2[0],0])*.12;tri([b_,t3+lt,t3-lt],(.26,.46+.15*rng.random(),.14))
reg('vasos_O','vasos junto ao muro',([-19.1,-42.] if geo.OESTE_NOVO else [-19.1,-41.4]),'esferas 5 e 4: 3 vasos brancos, por contato com o piso na 5; plantas desenhadas'+(' **27/12/2026 (OESTE_NOVO, revogável; oeste_conjunto.py):** contatos relidos com a pose nova da 5.' if geo.OESTE_NOVO else ''),'medida')
UE2,VE0=-14.0,-.4  # parede leste ao sul do portão: esfera 17, canto em az 20
# rampa segue até u=-16, patamar e proteção
ZR2=ZP  # 21/12/2026: a mesma rampa, até u −17,55 (parava em −16, com 8%)
n_=10;ESL,VSB=.09,-2.48
for i in range(n_):
    a_=UPF-(UPF-UP9)*i/n_;b_=UPF-(UPF-UP9)*(i+1)/n_;quad((a_,VP0,ZR2(a_)),(a_,VSB,ZR2(a_)),(b_,VSB,ZR2(b_)),(b_,VP0,ZR2(b_)),(.86,.82,.74))
# laje fina inclinada (21/12/2026): a 17 vê de baixo o forro liso subir para leste com o piso (viga norte: 2,51 em u −17,4 a 2,72 em −14,7, 7,9%) e acabar junto da mureta sul; dali para o sul só há a ponte da cantina.
# Antes: laje plana de 0,20 m até v −1,9, por cima da 17. Espessura 0,09 e viga de borda 0,04 abaixo dela: pela 17, com ±0,1 m de incerteza entre o chão dela e o piso de cima
barra_u(UP9,UPF,VP0-.1,VSB,lambda x:ZR2(x)-ESL,lambda x:ZR2(x)-.003,(.82,.8,.74));barra_u(UP9,UPF,VP0-.13,VP0+.05,lambda x:ZR2(x)-ESL-.04,lambda x:ZR2(x)-ESL,(.86,.8,.76))
caixa(UP9,-16.96,VSB,-1.9,ZLP-ESL,ZLP-.003,(.72,.7,.66))  # fundo do vão entre a escada e a ponte: a 17 vê concreto ali (az −180 a −164, el 31 a 45), não céu; cota suposta igual à da laje
assert abs(ZLP-ZR2(UP9))<1e-9;LW=-18.3;LS=-1.9
laje('patamar_O',LW,UP9,VP0-.1,LS,ZLP-ESL,ZLP,(.82,.8,.74),'patamar_O')
# subida do patamar até o piso da cantina: faixa estreita entre guarda-corpos. 22/12/2026: acaba em v 2,7, onde começa a laje do corredor (primeira viga em v 2,96 no plano da parede pela 22 e 2,93 pela 17; painel azul do canto em 2,1 a 2,3 pela 49 e pela 17), e não em 4,9
RMU0,RMU1,RMV0,RMV1=-16.87,-15.73,-2.72,2.7;V0G={RMU0:-2.685,RMU1:-2.55}  # 21/12/2026: a 49, a 1 m, dá os pés dos guarda-corpos em u −15,70 a −15,72 e −16,80 a −16,84 (6 rumos por lado), começando em v −2,50 e −2,69; a 53 dá a entrada em −16,63 a −15,83. Antes −17,03 a −15,77.   # **corrige** u -16,56 a -15,3: a ponte vista de baixo pela esfera 22 (az 94-104 com as escoras, ≈ -17,1 a -16,0), pela 17 (bem acima dela, -17,3 a -16,3), pela 53 (entrada -16,63 a -15,83) e pela 49 (centro ≈ -15,9) tem centro entre -16,9 e -15,9; adotada a média (-16,4) com a largura medida de 1,26 m
ZDK,ZVG,VDK,ELJ=3.,2.79,2.7,.09;ZSUP=ZDK+ELJ;ZRM=lambda v,u=(RMU0+RMU1)/2:ZR2(u)+(ZSUP-ZR2(u))*(v-RMV0)/(RMV1-RMV0)  # o pé acompanha o piso em rampa da passarela (2,58 a 2,69), por isso o piso é torcido no começo
for v0_ in np.arange(RMV0,RMV1-.01,.6):
    v0_=float(v0_);v1_=min(v0_+.6,RMV1);quad((RMU0,v0_,ZRM(v0_,RMU0)),(RMU1,v0_,ZRM(v0_,RMU1)),(RMU1,v1_,ZRM(v1_,RMU1)),(RMU0,v1_,ZRM(v1_,RMU0)),(.66,.64,.58))
    for u_ in (RMU0,RMU1):
        # 10/12/2026 (empates depois da etapa 3): no lado leste o painel passava pela face da parede de v −0,55 a −0,4 (u=RMU1,
        # 122 raios); ali a parede é o fechamento e o painel é interrompido
        for a_,b_ in ([(max(v0_,-1.65),v1_)] if u_==RMU0 and v1_>-1.65 else [] if u_==RMU0 else [(x_,y_) for x_,y_ in ((max(v0_,V0G[RMU1]),min(v1_,-.55)),(max(v0_,-.4),v1_)) if y_-x_>1e-6]):
            ud_=u_+(.004 if u_==RMU0 else -.004);quad((ud_,a_,ZRM(a_,u_)),(ud_,b_,ZRM(b_,u_)),(ud_,b_,ZRM(b_,u_)+.95),(ud_,a_,ZRM(a_,u_)+.95),(.05,.33,.68))  # 4 mm para dentro: a ponta das lajes_ponte fica em u_ (59 raios de empate)
        if u_==RMU1 and v0_<-.4 and v1_>-.55:quad((u_-.004,-.55,3.6),(u_-.004,-.4,3.6),(u_-.004,-.4,ZRM(-.4,u_)+.95),(u_-.004,-.55,ZRM(-.55,u_)+.95),(.05,.33,.68))  # 10/12/2026: a parede vai só até 3,6; acima dela o painel continua (o corte inteiro abriu uma fresta de 21 cm, achada pelo aprofunda.py: 7 raios das esferas 15 e 48)
        vp_=max(v0_,V0G[u_]);caixa(u_-.026,u_+.034,vp_-.03,vp_+.03,ZRM(vp_,u_),ZRM(vp_,u_)+1.,COL_B)  # 4 mm a leste: a face ficava no plano do arco (u −15,8)
for k_ in range(9):  # portão de barras chatas verticais, de v −2,7 a −1,65 (49, az 133 a 116: 8 barras entre dois montantes)
    y_=RMV0+.05+k_*(1.65-2.72+.05)/-8*1.;caixa(RMU0-.015,RMU0+.015,y_-.03,y_+.03,ZRM(y_,RMU0)+.03,ZRM(y_,RMU0)+.93,(.03,.17,.45))
caixa(RMU0-.06,RMU0-.05,-2.6,-1.65,ZLP+.1,ZLP+.95,(.02,.1,.3))  # chapa escura atrás das barras
for u_ in (RMU0,RMU1):cil((u_,V0G[u_],ZRM(V0G[u_],u_)+1.),(u_,RMV1,ZSUP+1.),.03,COL_B,5)
quad((RMU0-.1,RMV0,ZR2(RMU0-.1)-.15),(RMU1+.1,RMV0,ZR2(RMU1+.1)-.15),(RMU1+.1,RMV1,ZSUP-.15),(RMU0-.1,RMV1,ZSUP-.15),COR['teto'])
reg('rampa_cantina','ponte do patamar até a cantina',[RMU0,RMU1,RMV0,RMV1],'esfera 49, a 1 m: pés dos guarda-corpos em u −16,84 e −15,70 (1,14 m entre eles), começando em v −2,69 e −2,50; piso de granilite; portão de barras no começo do lado oeste. **Subida em aberto:** o modelo sobe 0,40 m em 5,4 m (7,4%; eram 0,70 m antes de 22/12/2026) por conta entre os dois pisos, e as esferas 17 e 49 veem a ponte quase plana (ESTADO, ajuste global do lado oeste)','estimada')
# **corrige**: a laje plana sobre a passagem (u -17,1 a -14, v -0,55 a 4,9, a 2,15-2,3 m) e a faixa nervurada entre a escada e a rampa não existem (apareciam soltas no ar; o usuário apontou); a esfera 22 vê a abóbada nervurada da passagem terminar numa viga transversal em el ≈11° (v≈3,9) e, ao norte dela, só a ponte estreita da rampa sobre a faixa vermelha, com a escada aberta a oeste e o vão aberto a leste; o que a esfera 17 vê nervurado logo acima é a face de baixo da própria ponte
for nm_,a_,b_,zt_ in (('',-20.,RMU0,ZSUP),('_ponte',RMU0,RMU1,ZSUP-.12),('_L',RMU1,-14.7,ZSUP)):laje('viga_abobada_passagem'+nm_,a_,b_,VDK,VDK+.2,ZVG,zt_,(.86,.74,.7),'passagem')  # primeira viga transversal; na ponte o topo fica abaixo do piso dela
laje('laje_ponte_O',-20.,-18.387,VDK+.2,4.9,ZDK,ZSUP,(.86,.74,.7),'passagem')  # a leste de −18,387 é a laje do corredor (laje_corredor_O)
for v_ in np.arange(RMV0+.105,VDK-.1,.3):caixa(RMU0,RMU1,float(v_),float(v_)+.06,ZRM(float(v_))-.2,ZRM(float(v_))-.15,(.76,.7,.66))  # nervuras sob a ponte (esfera 17)
# vigas laterais da ponte, retas (21/12/2026). **Corrige** o "arco na borda da abóbada": a viga reta vista de perto parece curva (17, 0,5 m ao lado: el 43 a az −55, 60 a az 0 e 44 a az 50, que cabem numa reta em u −15,8).
# As duas aparecem na 17 e na 22, mais baixas que as nervuras; largura e altura estimadas
for u0_,u1_ in ((RMU0-.09,RMU0+.09),(RMU1-.09,RMU1+.09)):barra_v(u0_,u1_,RMV0+.1,VDK,lambda v:ZRM(v)-.24,lambda v:ZRM(v)-.1,(.8,.72,.68))
reg('vigas_ponte_cantina','vigas laterais da ponte da cantina',[RMU0,RMU1,RMV0,VDK],'esferas 17 e 22: duas vigas retas longitudinais, uma de cada lado da chapa nervurada; seção estimada; a cota segue a do piso da ponte, que está em aberto (ESTADO)','estimada')
# vão de pé-direito duplo no canto entre a rampa do mezanino e a da cantina (u -15,3 a -13, v -2,3 a -0,4): esfera 17 vê de baixo o vão aberto até o telhado, com o guarda-corpo curvo e a grade sobre o portão; esfera 49 vê de cima a grade do portão no fundo do vão
# parede ao sul do vão (v=-0,4) sobe até o forro: cano vertical triangulado pelas esferas 49 (az 55) e 17 (az 22) em (-13,07; -0,38); as duas fotos mostram a face branca do chão ao telhado; janelas altas vistas pela 49 (az 65,5-72,5 e 75-82, el +5 a +20)
# 22/12/2026: **a parede alta estava 1,4 m a leste** (u −13,35). A quina com a face norte sai em u −14,78 e v −0,55 pela 17 e pela 49 (seis pontos comuns no plano, até 0,1 m em u), e no plano u −14,75 a 49 dá peitoril constante (4,66 a 4,68)
# e janelas de v 0,07 a 2,75 e 3,39 a 6,05, com a mesma largura que a 51 mede por dentro da Sala 17 (2,71 e 2,75). Sai a parede solta de u −15,73 a −14,7 em v −0,55, que nenhuma foto mostra.
# **Em aberto:** a Sala 17 (51) põe a face de dentro dessa parede em u −12,84; sobra 1,8 m entre as duas (ajuste global do lado oeste, ESTADO)
caixa(-14.75,-14.6,-.56,6.6,ZDK+.02,6.6,(.93,.92,.88));prisma([(-14.6,-.56),(-13.1,L1S),(-13.1,L1S+.18),(-14.6,-.4)],(0,0,5.1),(1,0,0),(0,1,0),(0,0,1),3.,COR['par']);ocl(-14.75,-13.,-.55,-.4,2.5,6.6)
for a_,b_ in ((.07,2.75),(3.39,6.05)):
    caixa(-14.77,-14.75,a_,b_,4.85,5.85,(.75,.82,.86));caixa(-14.8,-14.75,a_-.04,b_+.04,4.8,4.85,(.95,.95,.93))  # 23/12/2026, 49 na altura certa: peitoril 4,90 e 4,82, topo 5,90 e 5,78 (antes 4,67 e 5,75)
    for m_ in np.linspace(a_,b_,5):caixa(-14.78,-14.75,float(m_)-.025,float(m_)+.025,4.85,5.85,(.95,.95,.94))
cil((-13.45,-.6,0.),(-13.45,-.6,6.3),.025,(.75,.75,.76),6);cil((-13.45,-.6,6.3),(-14.02,-.6,6.36),.025,(.75,.75,.76),6);cil((-13.45,-.6,4.57),(-14.,-.6,4.57),.02,(.45,.45,.45),5)  # 22/12/2026: cano e braço da luminária em u −13,42 a −13,49 e −14,0 a −14,03 (17 e 49, plano v −0,55); era −13,07
# ===== portal oeste (23/12/2026; portal_oeste.py, esferas 17 e 15) =====
CZ_=(.3,.29,.28);FS_=lambda u:ZR2(u)-ESL
for a_,b_,c_,d_,zm_ in ((-13.65,-13.3,-3.91,-3.22,2.59),(-8.7,-8.35,-3.9,-3.17,3.04)):  # pilares soltos sob a passarela: 1) quatro quinas pela 17; 2) v pelas duas, u pela 15 calibrada no portão (−8,39), espessura igual à do primeiro (suposta)
    caixa(a_,b_,c_,d_,0,1.12,COR['dado']);barra_u(a_,b_,c_,d_,lambda u:1.12,FS_,COR['par'])
    prisma([(d_,zm_),(-2.5,FS_(a_)-.05),(-2.5,FS_(a_)),(d_,FS_(a_))],((a_+b_)/2,0,0),(0,1,0),(0,0,1),(1,0,0),b_-a_,COR['par'])  # mísula que sustenta a borda da passarela (17)
UTR,VG0,VG1=-13.32,-7.21,-4.12  # portão de correr, recolhido ao norte do pilar
for k_ in range(nb+1):
    v_=VG0+(VG1-VG0)*k_/nb;cil((UTR,v_,.04),(UTR,v_,2.55),.009,CPT,4)
for z_ in (.04,1.27,2.55):cil((UTR,VG0,z_),(UTR,VG1,z_),.02,CPT,4)
for v_ in (VG0,VG0+.22,VG1):cil((UTR,v_,.02),(UTR,v_,2.57),.028,CPT,5)
caixa(UTR-.04,UTR+.04,-7.31,VPS-.01,2.61,2.73,CZ_);caixa(UTR-.015,UTR+.015,-7.31,VPS,.006,.014,CZ_)  # trilhos de cima e do chão
caixa(UTR-.03,UTR+.03,-6.05,-5.99,2.73,3.28,CZ_);caixa(-14.1,-13.15,-6.06,-5.98,3.28,3.36,CZ_)  # pendural e braço que seguram o trilho (17)
for v_ in (-3.19,-3.09):caixa(-13.29,-13.24,v_-.025,v_+.025,0,2.58,(.04,.25,.4))
for z_ in (.03,1.27,2.55):caixa(-13.28,-13.25,-3.165,-3.115,z_-.02,z_+.02,(.04,.25,.4))
caixa(-13.45,-13.15,-7.9,-7.1,2.53,3.22,(.8,.79,.72))  # aparelho de ar (17)
GRJ=(.05,.16,.2);ug_=SP0-.18  # grade ornamental da janela
for z_ in (ZJ0,(ZJ0+ZJ1)/2,ZJ1):cil((ug_,VJ0,z_),(ug_,VJ1,z_),.01,GRJ,4)
for k_ in range(9):
    v_=VJ0+(VJ1-VJ0)*k_/8;cil((ug_,v_,ZJ0),(ug_,v_,ZJ1),.01,GRJ,4)
    if k_<8:
        w_=v_+(VJ1-VJ0)/8
        for z0_,z1_ in ((ZJ0,(ZJ0+ZJ1)/2),((ZJ0+ZJ1)/2,ZJ1)):cil((ug_,v_,z0_),(ug_,w_,z1_),.006,GRJ,3);cil((ug_,v_,z1_),(ug_,w_,z0_),.006,GRJ,3)
reg('portao','portão de grade de correr',[UTR,VG0,VG1],'uma folha de 3,09 m que corre num trilho em u −13,32. **Recolhida** ao norte do pilar na 17 (topo a 2,57 e 2,56 nas duas pontas, travessa a 1,30, pé no chão) e **fechada** na 15 (26 vãos contados, travessa a 1,27, topo 2,60; sem montante no meio): as fotos são de instantes diferentes. O modelo adota aberto, como a 17, que está a 3 m, e como o tour, que liga as duas por ali. **Corrige** as duas folhas fechadas com montante central em u −13,0','medida')
reg('pilares_portal_O','pilares soltos do portal oeste',[[-13.65,-3.91],[-8.7,-3.9]],'1) 17: quinas (−13,63;−3,91), (−13,64;−3,22), (−13,27;−3,26), barrado a 1,12. 2) v −3,81 a −3,08 (17) e −3,73 a −3,11 (15); u pela 15 calibrada no portão, −8,39 na face leste; barrado a 1,09 (17) e 1,11 (15) nessa posição; espessura suposta. Entre o pilar 1 e a parede das salas há uma fresta de 0,4 m, por onde a 15 vê o lado de fora','medida')
reg('vao_duplo_rampas','vão de pé-direito duplo entre as rampas e paredes em volta',[-15.3,-13.,-2.3,-.4],'**ligação da passarela corrigida (apontada pelo usuário):** a laje sob a passarela fechava o canto entre a rampa do mezanino e a da cantina; a esfera 17 vê ali, de baixo, o vão aberto até o telhado, e a esfera 49, de cima, a grade sobre o portão no fundo; cano vertical triangulado pelas esferas 49 (az 55) e 17 (az 22) em (-13,07; -0,38), na quina de duas faces: norte (v=-0,4, que sobe até o telhado a leste de u=-13,2) e oeste (u=-13,35, para o sul), esta com 2 janelas altas de 1,3 m (v 0,78-2,1 e 2,73-4,0, a 5-6 m); entre o vão e a quina a parede v=-0,4 fica a 3,6 m, por cima dela a 49 vê as janelas; a outra leitura (janelas na face norte) daria janelas de 0,4-0,5 m e empata na auditoria','medida')
reg('viga_abobada_passagem','viga do fim da abóbada da passagem',[-20.15,-14.7,3.9],'esfera 22: fim da abóbada nervurada da passagem em el ≈11° ao norte (v≈3,9 com o forro a ≈2,9 m); ao norte dela só passa a ponte da rampa da cantina; substitui a laje plana que flutuava sobre a passagem','estimada')
# guarda-corpo do patamar: painel azul e travessas curvas, esferas 49 e 17
# 21/12/2026: **entrada direta da rampa** pela face norte do patamar, entre a lateral oeste (u −19,0) e o poste de canto (u −17,64). Saem as lajes patamar_O_entrada_rampa e patamar_O_rampa,
# a cobertura de piso e os dois guarda-corpos da virada saliente. Guarda-corpo norte alto (esfera 49, 0,9 a 2 m): poste em u −17,46 a −17,82, montante leste em −15,06 a −15,16,
# viga de 4,69 a 4,88 até u −14,34, barras a 4,48, 4,22 e 3,96, corrimão a 3,71, painel abaixo de 3,61; lidas em 4 rumos, a altura de cada barra varia menos de 0,1 m, o que confirma o plano
VGN=VP0-.09;ZPN=lambda x:ZR2(max(x,UP9));guarda_alta('v',VGN,UP9,-15.1,(),ZPN,vz=(2.06,2.21),pt=1.06,pb=.3,va1=-14.34,esp=.1,mur=(-.05,VMN-VGN),hm=.2);caixa(-17.705,-17.55,VGN-.065,VGN+.065,ZLP,ZLP+2.21,COL_B)
# 23/12/2026: **o "montante leste" inclinado não era montante.** Na 49 as barras passam na frente dele e acabam num poste fino e vertical em u −15,11 (az −28,4); o inclinado é o arremate da ponta sul da chapa azul, atrás do
# guarda-corpo: aba azul-clara e lateral branca, na inclinação da chapa (u −15,53 em z 4,85, −15,42 em 3,85)
caixa(-15.135,-15.085,VGN-.03,VGN+.03,ZPN(-15.11),ZPN(-15.11)+2.09,COL_B)
for a0_,a1_,cl_ in ((.035,.08,(.05,.45,.68)),(.08,.17,(.8,.83,.84))):
    PM_=lambda a,b,c:(-15.545+(a1_ if a else a0_)+(4.92-(2.95+c*2.35))*.115,VGN-.085+b*.03,2.95+c*2.35)
    for f_ in ((PM_(0,0,0),PM_(1,0,0),PM_(1,0,1),PM_(0,0,1)),(PM_(0,1,0),PM_(0,1,1),PM_(1,1,1),PM_(1,1,0)),(PM_(0,0,0),PM_(0,0,1),PM_(0,1,1),PM_(0,1,0)),(PM_(1,0,0),PM_(1,1,0),PM_(1,1,1),PM_(1,0,1))):quad(*f_,cl_)
cil((-17.55,VGN+.12,ZLP+.85),(-15.1,VGN+.12,ZPN(-15.1)+.85),.022,COL_B,6);cil((-17.55,VGN+.12,ZLP+.85),(-17.63,VGN,ZLP+.85),.022,COL_B,6)  # segundo corrimão, com a volta no poste
# faixas antiderrapantes do patamar (49): a última da rampa em v −4,09; as paralelas a v são as da passarela, e a última delas fica em u −17,55 (UFX); uma em v −2,09 no alto da escada
for b_ in ((-18.86,-17.56,-4.21,-4.17),(-18.84,-17.7,-2.065,-2.025)):caixa(*b_,ZLP-.01,ZLP+.003,(.14,.13,.12))
reg('rampa_O_topo','chegada da rampa oeste ao patamar',[AW0,-17.64,AVS],'**21/12/2026: a virada saliente não existe** (o usuário apontou). Esfera 49: a mureta oeste é uma reta só, do patamar para dentro da rampa, e a lateral leste da rampa acaba no poste de canto do guarda-corpo norte; as faixas do piso são transversais à rampa até v −4,09. A virada para leste, em 90 graus, é feita no próprio patamar','medida')
guarda_p(VGP_N,VMN,-15.03,UPF,COL_B);guarda_p(VGP_S,VMS,RMU1+.04,UPF,COL_B,-15.55)  # guarda-corpo curvo do lado sul, na borda do vão de pé-direito duplo (esfera 49: contorna o canto e segue para leste; esfera 17: visto de baixo); faltava no modelo  # 21/12/2026: **retira** guarda((LW,VP1),(LW,LS),ZLP), toco de 0,48 m em u −18,3 que sobrou de quando a escada estava 1 m a leste e ficava no meio do topo da escada (u −19,42 a −17,78): nem a esfera 49 (2,9 m, az 158 a 168) nem a 48 (12,6 m, az 170 a 173) veem guarda-corpo ali
UJO,ZVO=-19.02,4.84  # janelas do patamar a oeste: em cima da viga do guarda-corpo (49). 21/12/2026: −18,77 → −19,02 com a pose corrigida; a tela norte só existe acima da viga (o moiré da 49 começa em el 17 a 28; abaixo dela as barras aparecem limpas)
ZPAS=6.3  # forro da passarela e do patamar: **corrige 5,75 (estimado)**; esfera 53: vigas da passarela a el +4,5° a cerca de 16 m (≈6,3); estéreo 49×53 no forro: 6,30 (v −2 a 1,5) e 6,15 (1,5 a 4,9), correlação fraca
# 23/12/2026: o vidro abaixo da travessa vai até ZDK: estava em 2,90 escrito à mão, o ZDK antigo, e sobrou uma faixa aberta de 10 cm quando ZDK subiu a 3,00 (ceu_fechado, esfera 17); e vai até v 2,45 (VPB), onde a parede começa: parava em 2,20, o VPB antigo (frestas_raios, varredura densa do corredor)
malha('tela_janela_O',(.5,.52,.55),True,'tela',(-17.32,VP0-.1,ZPAS-.6),(UB_+17.32,0,0),(0,0,.6),.06,.06);malha_q('tela_janela_O',(.5,.52,.55),True,'tela',[(-17.32,VP0-.1,ZPN(-17.32)+2.21),(UB_,VP0-.1,ZPN(UB_)+2.21),(UB_,VP0-.1,ZPAS-.6),(-17.32,VP0-.1,ZPAS-.6)],(1,0,0),(0,0,1),.06,.06);GL.append(((UJO,VP0,ZVO),(UJO,LS,ZVO),(UJO,LS,5.32),(UJO,VP0,5.32)));GL.append(((-20.06,LS,3.),(-20.06,4.9,3.),(-20.06,4.9,5.67),(-20.06,LS,5.67)));GL.append(((-20.06,LS,2.5),(-20.06,2.45,2.5),(-20.06,2.45,ZDK),(-20.06,LS,ZDK)))  # lado norte: tela (esfera 49 vê a malha em moiré, az 215-245), não vidro | vidro do patamar sobre o guarda-corpo medido (u=-18,77; antes -18,32, dentro do patamar) e, sobre a escada externa, na linha da parede oeste da passagem (u=-20,06)
# 23/12/2026: a viga de v 4,85 a 4,9 vai até a face da parede oeste (u −18,387, CU0); parava em −18,35 e sobrava uma fenda de 3,7 cm × 19 cm no canto do forro (ceu_fechado, esfera 53)
caixa(LW-.05,UE2,VP0-.2,4.9,ZPAS,ZPAS+.05,(.93,.92,.88));caixa(-18.387,UE2,4.85,4.9,ZPAS,ZSUP+3.47,(.93,.92,.88));caixa(-18.387,-18.35,4.85,4.9,ZPAS-.03,ZPAS,(.93,.92,.88));
# 24/12/2026: **a testeira era uma parede cheia de 6,3 a 7,15.** A 47 e a 48 veem ali, no mesmo plano (u −14,0 ± 0,5), viga branca até 6,45, tela com céu e árvores de 6,48 a 6,73 e viga escura dali até a telha
Z5_,Z6_=6.47,6.74
caixa(UE2-.05,UE2,VP0-.2,L1S,ZPAS,Z5_,(.93,.92,.88));caixa_sob_telha(UE2-.05,UE2,VP0-.2,-2.05,Z6_,ZTEL_,(.2,.18,.16),(-14.4,-7.15,-4.42,-2.05,ZTEL_));caixa_sem_face(UE2-.05,UE2,-2.05,L1S,Z6_,ZTEL-.05,(.2,.18,.16),('z1',))
malha('tela_boca_O',(.5,.52,.55),True,'tela',(UE2-.025,VP0-.2,Z5_),(0,L1S-VP0+.2,0),(0,0,Z6_-Z5_),.06,.06)
caixa_sem_face(UE2-.05,UE2,-2.05,L1S,ZTEL-.05,TOPO_L1,(.2,.18,.16),('z0','z1','v0'));caixa(UE2-.05,UE2,L1S,4.9,ZPAS,ZTEL_,(.93,.92,.88))  # 13/12/2026: de v −2,05 a L1S (−0,25) passa por cima a faixa sul do telhado do corredor (tel_S, em ZTEL = TOPO_L1 = 7,28, de u −14,3 para leste): a testeira parava em 7,15 e ficava uma fresta de 13 cm para o céu sob a faixa; ali ela vai a 7,28, o topo é da telha e, de ZTEL − 0,05 para cima, a ponta em v −2,05 é a testeira escura da faixa (mesmo plano: a ponta clara empatava com ela, cel57)  # 10/12/2026: o topo sob a telha de ZTEL_ (u −14,4 a −7,15, v −4,42 a −2,05) é dela (28 raios); testeira (borda leste inteira do forro, v -4,44 a 4,9) entre o forro do patamar (6,3) e o telhado da rampa do mezanino (7,15) em u=-14: a esfera 48 via céu ali (el 8-12); a foto mostra viga branca e cobertura contínua  # (ZDK=3,2, definido adiante) forro até o começo do corredor (v=4,9) e testeira que liga ao forro do corredor (6,74): antes o forro ia a 5,75 até v=6,1 e entre os dois ficava um vão aberto para o céu
caixa(UE2,-13.1,L1S,L1S+.18,6.6,TOPO_L1,COR['par'])  # 13/12/2026: entre a testeira (u −14,0, topo 7,15 ao sul de L1S) e o começo da parede sul do corredor (u −13,1) não havia parede acima da caixa de 6,6 (linha do arco da abóbada), e os raios subiam por ali e saíam por cima da testeira para o céu a oeste: a esfera 48 (2 401 raios) e 2 pontos de dentro viam o fundo entre o tubo vermelho e a faixa azul (7 a 9 cm, frestas.py). Nas fotos da 48 ali é parede branca, em z 6,75 e 7,1. Só de 7,15 a 7,28 sobravam 471 raios
for u_ in (-18.18,-16.36,-14.9):caixa(u_-.05,u_+.05,VP0-.1,-.6,ZPAS-.11,ZPAS,(.9,.89,.84))  # 24/12/2026: no patamar as vigas correm ao longo de v (49: el 40, 83 e 52 a 54°; 47 e 48 veem o mesmo sentido); havia uma ao longo de u em v −3,6
caixa(LW,UE2-.05,VP0-.2,VP0-.1,ZPAS-.16,ZPAS,(.9,.89,.84))  # viga da borda norte (49: el 63° no rumo norte)
for v_ in (-.6,2.4,4.7):
    v_=float(v_);caixa(LW,UE2,v_-.1,v_+.1,ZPAS-.2,ZPAS,(.9,.89,.84))
caixa(UJO+.06,LW-.05,VP0-.2,LS,ZPAS,ZPAS+.05,(.93,.92,.88))  # 21/12/2026: **furo** — o forro começava em u −18,35 e a faixa sobre a verga oeste (u −18,83 a −18,71, até ZPAS) ficava solta, com 36 cm de céu entre as duas de v −4,44 a LS (a "caixa branca flutuando" que o usuário apontou). Fotos: a 49 vê o forro contínuo até a verga (az −180 a −165, el 18 a 37) e a 48 (12,9 m, az 172 a −177, el 1,5 a 5) vê forro e nenhum céu ali
# 21/12/2026: **furo** na face norte do patamar, entre a faixa oeste (face leste em u −18,71; a faixa vai até o plano da tela) e a tela existente (u −17,3): céu acima da cobertura da rampa. A esfera 49 vê ali a mesma tela em moiré (az −150 a −143) e um poste em u ≈ −17,9; a 48 (az −177 a −176, el −1 a 4) não vê céu
# e uma viga azul horizontal na face norte, sob a tela: esfera 49 em 4 pontos (az −142 a −95) dá z 4,84 a 4,98 no plano v −4,34; esfera 53 (21 m) vê uma faixa azul-escura horizontal a el −0,35 a 0,1 (z 5,0 a 5,2, dentro de 0,4°); topo a 4,95, altura da viga estimada
# 21/12/2026: a viga é a do guarda-corpo norte alto (guarda_alta, 4,69 a 4,88); as cordas seguem o arco da rampa nova
QT_=[UJO+.06]+[float(x_) for x_ in PQ_ if x_>UJO+.06+1e-6]
for q0_,q1_ in zip(QT_[:-1],QT_[1:]):  # a tela desce até a cobertura da rampa, pelas mesmas cordas do arco (PQ_, 12 gomos; ver o laço do telhado da rampa)
    malha_q('tela_janela_O',(.5,.52,.55),True,'tela',[(q0_,VP0-.1,ZBW(AVS)+A_(q0_)+.01),(q1_,VP0-.1,ZBW(AVS)+A_(q1_)+.01),(q1_,VP0-.1,ZPAS),(q0_,VP0-.1,ZPAS)],(1,0,0),(0,0,1),.06,.06)
reg('patamar_O','patamar e corredor superior a oeste',[LW,-13.,VP0,6.1],'esfera 49: faixas continuam até o patamar, guarda-corpo azul, tela nas laterais, forro em arcos; esfera 17: forro ondulado por baixo; **forro a 6,3 m** (esfera 53 e estéreo 49×53; corrige 5,75 estimado), contínuo com o do corredor da cantina por uma testeira em v=4,9 (o usuário apontou a ligação errada); a largura ao sul é estimada, e os arcos estão simplificados em vigas','estimada')
# escada externa: sobe de sul para norte até o patamar
EU0_,EU1_=-19.06,-17.72;EFT,ETP=2.6,LS;  # 21/12/2026: **corrige** pé e lado. Pé em v 2,55 a 2,69 na esfera 22 (4 pontos, inclinação corrigida) e 2,6 na 17 (antes 2,07); lados por fora: 22 dá −19,49 e −17,66, e a 49 vê a lateral oeste em linha reta com a do patamar (−19,0) e o quadro leste em −17,57 (com a 48); adotado −19,20 a −17,58, a 0,3 m da 22 a oeste
laje('patamar_O_oeste',-19.2,LW,VP0-.1,LS,ZLP-ESL,ZLP,(.82,.8,.74),'patamar_O')  # 21/12/2026: o patamar vai até a mureta oeste (49: u −18,8 por dentro, painel em −19,0), numa laje só, no lugar das peças borda, quina, oeste e escada
# 23/12/2026: **refeita por dentro**. Eram 14 degraus iguais e uma mureta de 0,30 m; por cima dela sobrava um vão até o painel azul, por onde se via a janela e uma faixa de céu.
# Esfera 22 (degraus_escada_externa.py, 16 arestas, resíduo 0,05°): 16 espelhos, o primeiro de 0,28 m e os outros de 0,156 a 0,164; inclinação 0,544. Esfera 17 (elevação no plano u −17,58): mureta
# reta, inclinação 0,55 em cima e 0,52 embaixo, altura vertical 0,55, topo 0,21 acima da linha dos bocéis; o painel azul começa nela e vai a 0,95; embaixo a escada fecha no piso com um rodapé em v 2,0.
# A frente da mureta no pé dá 0,49 m pelas duas. Com o patamar em 2,54 a inclinação sai 0,50 e o espelho 0,151: as duas esferas pedem o patamar perto de 2,7 (em aberto, ligação de altura)
EFT=2.65;NE=16;RE1=.28;RE=(ZLP-RE1)/(NE-1);PE_=(EFT-ETP)/(NE-1);IQN=RE/PE_;VRD=2.;MUR=(.9,.89,.84)
BOC=lambda d:(lambda v_:RE1+IQN*(EFT-v_)+d)  # linha dos bocéis mais d
for i in range(NE):
    v1_=EFT-i*PE_;z1_=RE1+i*RE
    if i<NE-1:caixa(EU0_,EU1_,v1_-PE_,v1_,z1_-.05,z1_,(.5,.5,.48))
    if i<NE-1:caixa(EU0_,EU1_,v1_-.02,v1_,0. if i==0 else z1_-RE,z1_-.05,(.5,.5,.48))
    else:caixa(EU0_,EU1_,ETP,ETP+.012,z1_-RE,ZLP,(.5,.5,.48))  # o último espelho cobre a borda da laje do patamar
VFL=ETP-(.34-ESL)/IQN+.004  # onde a face de baixo da escada encontra a da laje do patamar
for u_ in (EU0_-.14,EU1_):
    barra_v(u_,u_+.14,VRD,EFT,lambda v_:0.,BOC(.21),MUR);barra_v(u_,u_+.14,ETP,VRD,BOC(-.34),BOC(.21),MUR);barra_v(u_+.05,u_+.09,ETP,EFT-.26,BOC(.21),BOC(.95),(.03,.17,.45))
barra_v(EU0_,EU1_,ETP,VRD,BOC(-.34),BOC(-.2),MUR);caixa(EU0_,EU1_,VRD,VRD+.02,0,BOC(-.34)(VRD),MUR)
barra_v(EU0_-.14,EU1_+.14,VFL,ETP,BOC(-.34),lambda v_:ZLP-ESL,MUR)
caixa(EU0_-.14,UGO-.05,-1.96,-1.9,ZLP-ESL,ZLP+.21,MUR);caixa(EU0_-.1,UGO+.015,-1.96,-1.925,ZLP+.21,ZLP+.95,(.03,.17,.45));  # canto oeste do patamar: a 49 mostra mureta e painel contínuos na virada para a escada; sobrava um vão de 5 cm (varredura densa do cel150)
caixa(EU1_,EU1_+.14,-2.42,ETP,ZLP,ZLP+.21,MUR);caixa(EU1_+.05,EU1_+.09,-2.42,ETP,ZLP+.21,ZLP+.95,(.03,.17,.45))  # no patamar a mureta e o painel seguem até o poste alto (esfera 49, az 128 a 147)
reg('escada_O','escada externa a oeste',[[EU0_,EFT],[EU1_,ETP]],'**corrige a posição: estava 1 m a leste e com o pé 0,5 m ao sul**, e por isso a passarela de cima parecia cortar a escada (o usuário apontou); pé lido pelo contato com o piso na esfera 22, nas duas laterais (az 77,5 e 91, el −12 e −12,5): u −19,56 a −17,64 por fora, v=2,07; a sobreposição das arestas na esfera 22 cai sobre a escada real, e antes caía à direita dela; chega ao patamar, estendido para oeste até −19,6; esfera 17: pé em (-17,9;2,6) e banda inclinada branca com painel azul; esfera 49: chegada no patamar, com poste em (-15,7;-2,5), o que dá uma diferença de cerca de 1,4 m entre as duas; 16 degraus contados na esfera 22, o primeiro mais alto; mureta e painel pela 17 (23/12/2026)','estimada')
# 21/12/2026: **quadro alto** a leste da escada (o "emaranhado" de guarda-corpos que o usuário apontou do alto da escada). Duas fontes concordam:
# poste alto triangulado pelas esferas 49 (az 153,5, el 9,7) e 48 (az 174,6, el −2,4): topo em (−16,99; −2,53; 4,71), erro 7 cm; pé lido no piso pela 49 em (−17,13 a −17,30; −2,31 a −2,46).
# Viga de cima: reta 3D pela interseção dos planos das duas fotos (49: az 138,6/el 5,4 e 119,9/−12,8; 48: az 171/−2,5 e 161,6/−7,5) → plano u ≈ −17,23 a −17,33,
# horizontal a ≈4,73 até v −1,85 (a 48 vê a dobra em az 171; a 49 em az 137) e depois descendo com inclinação 0,556 a 0,576 (a escada tem 0,68).
# Travessas junto ao poste: 48 em el −3,9/−4,9/−5,9/−7,0 → z 4,44/4,24/4,04/3,83; 49 em el −2,25/−8,1 → 4,39/4,25; adotado 0,26/0,44/0,64/0,85 abaixo do eixo da viga.
# No modelo havia, em vez disso, travessas a 1,05-1,45 m e postes de 1,47 m em u −17,71 (ajustados antes só pela 49, no plano errado): saíram.
# **Estimado:** o fim do quadro no pé da escada (v = EFT) e o poste de lá até o chão (nenhuma foto vê: a 22 tem a viga da passagem na frente, el > 8,5).
# 21/12/2026, com a pose nova da 49: poste em (−17,57; −2,50; 4,74), pé em (−17,48 a −17,59; −2,53 a −2,58): plano u −17,63, no meio da banda leste da escada. O lado oeste é igual
# (49: dobra em v −1,96 a −2,0, viga a 4,68, corrimão a 3,73, painel desde 2,91). A escada com o pé em 2,6 tem inclinação 0,599, perto da medida na viga (0,556 a 0,576).
ZQF=ZLP+2.13;IQF=IQN;VQF=-1.93;zq_=lambda dz_:(lambda v_:ZQF+dz_-IQF*max(0.,v_-VQF))
for UQF in (-17.63,EU0_-.07):
    if UQF>-18.:caixa(UQF-.08,UQF+.08,-2.58,-2.42,ZLP,ZQF+.06,COL_B);barra_v(UQF-.06,UQF+.06,-2.42,VQF,zq_(-.06),zq_(.06),COL_B)
    barra_v(UQF-.06,UQF+.06,VQF,EFT-.2,zq_(-.06),zq_(.06),COL_B)
    for dz_,r_ in PERF:
        if UQF>-18.:cil((UQF,-2.42,ZLP+dz_),(UQF,VQF,ZLP+dz_),r_,COL_B,5)
        cil((UQF,VQF,ZLP+dz_),(UQF,EFT-.2,ZLP+dz_-IQF*(EFT-.2-VQF)),r_,COL_B,5)
    caixa(UQF-.06,UQF+.06,EFT-.26,EFT-.14,BOC(.21)(EFT-.14),2.95,COL_B)  # poste do pé: esfera 22, az 76,5 e 89,6, da banda (z ≈ 0,55) até sair da vista a 2,7 m; topo estimado
UQF=-17.63
# guarda-corpo baixo e fechado entre o poste alto da escada e o da rampa da cantina: esfera 49, pé em v −2,47 a −2,52 (3 pontos, u −17,05 a −17,52), painel até 3,51, corrimão
# redondo a 3,60 a 3,65 em três rumos. Faltava: por ali se via (e se caía) no vão entre a escada e a rampa
barra_u(-17.55,RMU0,-2.72,-2.44,ZPN,lambda x:ZPN(x)+.12,(.94,.94,.93));barra_u(-17.55,RMU0,-2.47,-2.44,lambda x:ZPN(x)+.12,lambda x:ZPN(x)+.92,AZE);cil((-17.55,-2.455,ZLP+1.05),(RMU0,-2.455,ZPN(RMU0)+1.05),.035,COL_B,6)
reg('quadro_escada_O','guarda-corpos altos dos dois lados da escada externa',[UQF,-2.55,EFT],'esferas 49 e 48: poste triangulado (erro 7 cm), viga pela interseção dos planos das duas fotos (u -17,23 a -17,33, inclinação 0,56 a 0,58), quatro travessas medidas nas duas; fim no pé da escada e poste de lá até o chão estimados','medida')
# ===== ala norte do andar superior: corredor, poço de luz e biblioteca (esferas 39, 40, 41, 42 e 43) =====
TEAL=(.62,.84,.8);DAD_B=(.84,.78,.72);VIDB=COR['azul'];CEZ=(.6,.58,.55)
def muro_b(eixo,c,a0,a1,z0,bandas,esp=.15,furos=(),px=None):
    "parede em faixas (z0,z1,cor) com furos (a0,a1,z0,z1), em z relativo ao piso; px=(dono, lado): parede compartilhada (parede_x)"
    def faixa(p,q,zl,zh):
        if q-p<.005:return
        for b0,b1,col in bandas:
            l,h=max(b0,zl),min(b1,zh)
            if h>l:
                b_=(c,c+esp,p,q,z0+l,z0+h) if eixo=='u' else (p,q,c,c+esp,z0+l,z0+h)
                if px:parede_x(*b_,col,px[0],eixo,px[1])
                else:caixa(*b_,col)
    pos=a0;zt=bandas[-1][1]
    for h0,h1,zh0,zh1 in sorted(furos):
        faixa(pos,h0,0,zt);faixa(h0,h1,0,zh0);faixa(h0,h1,zh1,zt);pos=h1
    faixa(pos,a1,0,zt)
    if eixo=='u':ocl(c,c+esp,a0,a1,z0,z0+zt)
    else:ocl(a0,a1,c,c+esp,z0,z0+zt)
HC=TB-FF
BC=((0,HC,COR['par']),)
# pisos e lajes
laje('laje_passagem_N_1',NCO,NCE,VDG,VFE,FF-.2,FF,COR['teto'],'passagem_N');pisoq('mez',NCO,NCE,VDG,VFE,FF);laje('laje_passagem_N_2',PW,NCO,-27.3,-25.7,FF-.2,FF,COR['teto'],'passagem_N');pisoq('mez',PW,NCO,-27.3,-25.7,FF)
for k_ in range(14):  # canto do piso atrás do parapeito em diagonal: tiras cuja ponta oeste fica dentro do parapeito
    a_,b_=VDG+(-27.3-VDG)*k_/14,VDG+(-27.3-VDG)*(k_+1)/14;u_=NCO+(UDG-NCO)*(k_+.5)/14;laje(f'laje_passagem_N_d{k_}',u_,NCO,a_,b_,FF-.2,FF,COR['teto'],'passagem_N');pisoq('mez',u_,NCO,a_,b_,FF)
diag((UDG,-27.3),(NCO,VDG),FF-.2,FF+PARAP,COR['par'],.18);diag((UDG,-27.3),(NCO,VDG),FF+PARAP,FF+PARAP+.03,COR['capa'],.26)
for z_ in (.97,1.15):cil((UDG,-27.3,FF+z_),(NCO,VDG,FF+z_),.04,COR['tubo'],7)
for t_ in (.1,.6):prisma(ALETA,(UDG+(NCO-UDG)*t_,-27.3+(VDG+27.3)*t_,FF+.004),(-.664,-.748,0),(0,0,1),(.748,-.664,0),.07,COR['azulm'])
reg('passagem_N','passagem entre o patamar e o corredor oeste',[PW,NCO,-27.3,-25.7],'(23/12/2026: 0,32 m para leste, com a pose nova da 41) esfera 41: piso entre dois parapeitos, em az 64 a 87, com o tapete do corredor oeste ao fundo; parapeito sul em v=-25,7 (bases em (-1,3;-25,6) e (-4,1;-25,8)); parapeito norte em v=-27,3 e depois em diagonal até (-0,9;-28,9); a coluna C2 fica para o lado do poço. O trecho em diagonal é leitura de uma só foto','medida')
laje('laje_mez_N_1',NCO-.15,NCE,-39.27,VDG,FF-.2,FF,COR['teto'],'mezanino_N');pisoq('mez',NCO,NCE,-39.27,VDG,FF)
laje('laje_mez_N_2',LBU0,LBU1,LBV0,LBV1,FF-.2,FF,COR['teto'],'mezanino_N');pisoq('mez',LBU0,LBU1,LBV0,LBV1,FF);laje('laje_mez_N_4',LBU1,LKU,LCH-1.,LPV,FF-.2,FF,COR['teto'],'mezanino_N');pisoq('mez',LBU1,LKU,LCH-1.,LPV,FF);laje('laje_mez_N_3',LBU1,NCO,RBV0,RBV1,FF-.2,FF,COR['teto'],'mezanino_N');pisoq('mez',LBU1,NCO,RBV0,RBV1,FF)
solo_cx(-12.9,NCO-.15,LBV1+.15,-27.3,.001,.01,(.5,.5,.48),'piso_bloco_N');caixa(-12.9,LBU1,LBV1,LBV1+.15,0,FF,COR['par']);caixa(LBU1,NCO-.15,LBV1,LBV1+.15,0,FF-.2,COR['par']);caixa(NCO-.3,NCO-.15,NVG,LPV,0,FF-.2,COR['par']);caixa(NCO-.3,NCO-.15,LPV,RBV0,0,FF,COR['par']);caixa(NCO-.3,NCO-.15,RBV0,RBV1,0,FF-.2,COR['par']);caixa(NCO-.3,NCO-.15,RBV1,VDG,0,FF,COR['par'])  # etapa 2: sob a laje_mez_N_3 (v −35,82 a −34,28) a parede para na face de baixo dela
# corredor: parede leste, com portas e janelas
# 23/12/2026: portas e janelas relidas na parede leste retificada pelas esferas 39 e 41 com as poses novas (concordam a menos de 6 cm): Sala 22, janela alta, bandeira que passa
# da porta da Sala 21 para o lado, Sala 21 e porta de veneziana inteira. Só a 21 tem bandeira; antes as três portas iam até 2,88 m
HM_=lambda h:geo.z_leitura(geo.FF+h)-FF
FLE=[(-36.87,-35.85,0,HM_(2.09)),(-35.41,-32.49,HM_(1.8),HM_(2.53)),(-32.04,-30.91,HM_(2.09),HM_(2.48)),(-30.91,-29.91,0,HM_(2.48)),(-29.45,-28.47,0,HM_(2.09))]
muro_b('u',NCE,NVG,VB,FF,BC,furos=FLE)
for a0_,a1_,zb_,zt_ in FLE:
    if zb_==0:
        cxl('u',NCE,1,a0_,a0_+.06,0,.15,FF,FF+zt_,VIDB);cxl('u',NCE,1,a1_-.06,a1_,0,.15,FF,FF+zt_,VIDB);cxl('u',NCE,1,a0_,a1_,0,.15,FF+HM_(2.09)-.05,FF+HM_(2.09)+(.01 if zt_>2.2 else 0),VIDB)
        if zt_>2.2:cxl('u',NCE,1,a0_,a1_,0,.15,FF+zt_-.04,FF+zt_,VIDB)
        folha('u',NCE,1,a0_+.06,a1_-.06,FF,inteira=a0_>-30.)
    else:caixilho('u',NCE,1,a0_,a1_,FF+zb_,FF+zt_,5 if a1_-a0_>2 else 2,.06,VIDB,d=.03)
caixa(NCE+.3,NCE+.34,NVG,VB-.2,FF,TB,(.72,.74,.78))  # etapa 3, parte 2: ia até VB e atravessava a parede de VB−0,2 a VB, com a ponta no plano da face dela (283 raios)
cil((NCE-.08,-27.235,geo.z_leitura(4.29)),(NCE-.08,-27.235,geo.z_leitura(4.96)),.065,(.75,.08,.06),10)  # etapa 3, parte 2: ficava dentro da parede (u 0,42 a 0,57), com a face no plano da face dela; a esfera 41 a vê do lado u<0,42
reg('corredor_N','corredor norte do andar superior',[NCO,NCE,NVG,VB],'**23/12/2026: 0,3 m para leste e 1,37 m de largura**: 1,37 (43, com a câmera um degrau abaixo), 1,34 (41) e 1,40 m (39) no chão; do pátio, seis esferas veem o vão de cima de −0,63 a 0,65; porta da Sala 22, janelas e portas lidas nas esferas 39 e 41, que concordam: o extintor dá v=-26,8 e -27,2','medida')
muro_b('u',NCO-.15,NVG,VDG,FF,BC,furos=[(RBV0,RBV1,0,HM_(2.39)),(-33.2,-29.25,HM_(.64),HM_(2.62))])
for z_ in (.86,1.04):cil((NCO-.075,-33.2,FF+z_),(NCO-.075,-29.25,FF+z_),.035,COR['tubo'],7)
muro_b('v',RBV0-.15,LBU1-.15,NCO,FF,BC);muro_b('v',RBV1,LBU1-.15,NCO,FF,BC);caixa(NCO-.15,NCO,RBV0,RBV1,FF+HM_(2.39),TB,COR['par'])
for b_ in ((-35.05,-34.995,0,2.155),(-33.995,-33.94,0,2.155),(-35.05,-33.94,2.094,2.155)):caixa(LBU1+.15,LBU1+.18,b_[0],b_[1],FF+b_[2],FF+b_[3],CEZ)
caixa(LBU1+.18,LBU1+1.08,-34.04,-34.,FF,FF+2.05,CEZ)  # 23/12/2026: a folha abre no batente sul (39 e 40), e não no norte
reg('recuo_biblioteca','recuo diante da biblioteca',[LBU1,NCO,RBV0,RBV1],'esfera 39: 1,71 m de largura e 1,13 m de fundo; verga reta a 2,39 m, 5,80 e 5,79 nas duas quinas (o "arco até 2,55" era a curva da projeção); forro a 6,35 como o do corredor; **erro meu:** a porta estava no plano do corredor e o recuo não existia','medida')
reg('abertura_poco','abertura do corredor para o poço',[-33.2,-29.25,.64,2.62],'23/12/2026: relida na 39 com a pose nova: de −33,20 a −29,25, peitoril a 0,64 m e verga a 2,62 m, com dois tubos (antes acabava em −30,96). Leitura antiga: por ela se vê a coluna C2 em az -70, exatamente onde a pose calculada a põe','medida')
reg('porta_biblioteca','porta da biblioteca',[-35.,-33.99],'esferas 39 e 40: folha de madeira cinza aberta, 1,01 m','medida')
grade('v',NVG,1,.02,NCE,FF,FF+HM_(2.29),6,col=VIDB,d=0);caixa(NCO,.02,NVG-.15,NVG,FF,TB,COR['par']);VFP=-38.97
# 23/12/2026: atrás da grade a passagem segue 1 m (39): forro a el 14,4° e rodapé a −22,3° dão 4,45 e 4,39 m; na parede do fundo, porta até u 0,33 e z 5,46, com outro cômodo atrás
caixa(NCE,NCE+.15,VFP-.3,NVG,FF,TB,COR['par']);caixa(NCO-.15,NCO,VFP-.3,NVG,FF,TB,COR['par']);caixa(.33,NCE,VFP-.15,VFP,FF,TB,COR['par']);caixa(NCO,.33,VFP-.15,VFP,FF+HM_(2.05),TB,COR['par']);caixa(NCO,-.45,VFP-.15,VFP,FF,FF+HM_(2.05),COR['par']);caixa(-.45,.33,VFP-.3,VFP-.25,FF,FF+HM_(2.05),(.42,.36,.27))
reg('grade_N','grade no fim do corredor',[NVG],'23/12/2026: a grade ocupa só a metade leste (u 0,02 a 0,73) e a outra é parede; esfera 39: az 86 a 99, base em el -27,5, a 3,4 m; atrás dela, 1 m de passagem até a parede do fundo; o cômodo seguinte não foi fotografado','medida')
caixa(NCO,NCE,VFP-.3,VB-.2,TB,TB+.05,(.88,.88,.86));caixa(LBU1+.156,NCO,RBV0,RBV1,TB,TB+.05,(.88,.88,.86))  # 14/12/2026: cede a parede alta da frente do bloco (ZPA, adiante), que teria a face no plano da ponta dele
caixa(PNO,PNE,VB-.43,VB,FF,ZPA,COR['par']);ocl(PNO,PNE,VB-.43,VB,FF,ZPA)
reg('pilar_N','pilar junto à escada',[PNO,PNE,VB-.43,VB],'23/12/2026: é a jamba oeste do vão por onde o corredor sai ao patamar, no plano da parede do bloco: 0,35 × 0,43 m, face norte em −25,98 na 41, face leste em −0,62 em seis esferas do pátio','medida')
caixa(-.25,.7,-27.66,-26.74,FF,FF+.012,(.78,.58,.1));caixa(-.09,.52,-27.5,-26.92,FF+.012,FF+.016,(.72,.14,.1))  # etapa 3: o vermelho fica apoiado no amarelo (antes ia de FF a FF+0,016, dentro do amarelo, e o topo do amarelo ficava 4 mm abaixo do dele)
# 14/12/2026 (fotoconsistência; ortofoto do piso de cima): o quadrado sob o extintor tem 0,93 × 0,88 m, com o vermelho de 0,62 × 0,58, pela esfera 41, quase em cima dele
# (a 1 m); a 43, a 4 m, dá 1,13 m em v e o quadrado até a parede. Antes 0,45 × 0,5 m (vermelho 0,29 × 0,34), sem medida registrada
# fim do corredor oeste e poço
# 23/12/2026: a parede do fim do corredor estava em v −27,7 e a porta em u −6 a −5,1. Retificada em v −28,7 a base da porta cai no piso (45) e as três
# fotos dão a mesma porta: −5,38/−5,32/−5,38 a −4,43/−4,43/−4,47 (45, 48 e 13), no prumo da porta do térreo, e a mesma quina, −3,85/−3,88 (45 e 48)
ZBO=geo.z_leitura(7.04)
muro_b('v',VBO-.18,L1W,UBO,FF,((0,ZBO-FF,COR['par']),),esp=.18,furos=[(-5.37,-4.45,0,2.05)]);caixa(PW,UBO,VBO-.18,VBO,3.,FF,COR['par']);folha('v',VBO,1,-5.37,-4.45,FF,d=-.06,inteira=True);caixa(-5.1,-4.78,VBO,VBO+.012,geo.z_leitura(5.62),geo.z_leitura(5.73),COR['azul'])
caixa(PW-.1,PW+.08,VBO,-27.3,FF,FF+PARAP,COR['par']);caixa(PW-.11,PW+.09,VBO,-27.3,FF+PARAP,FF+PARAP+.03,COR['capa'])
for z_ in (.97,1.15):cil((PW,VBO,FF+z_),(PW,-27.3,FF+z_),.04,COR['tubo'],7)
prisma(ALETA,(PW,-28.42,FF),(1,0,0),(0,0,1),(0,1,0),.07,COR['azulm'])
# bloco oeste do poço: face leste com janela em cima e embaixo. Plano pelo cruzamento da borda sul da janela entre a 41 e a 43 (u −3,78) e pela quina em 45 e 48 (−3,86)
JBO=[(-32.33,-29.97,geo.z_leitura(4.53),geo.z_leitura(5.7)),(-32.35,-30.25,.95,geo.z_leitura(2.19))]
muro_b('u',UBO-.15,VBN,VBO-.18,0,((0,ZBO,COR['par']),),furos=[JBO[0]]);muro_b('v',VBN,L1W,UBO-.15,0,((0,ZBO,COR['par']),));caixa(L1W,L1W+.15,LBV1+.15,VBN,0,ZBO,COR['par'])
caixilho('u',UBO,1,*JBO[0],4,.05,COR['azul'],d=-.08,zm=geo.z_leitura(5.33));caixa(UBO-1.2,UBO-1.15,JBO[0][0]-.3,JBO[0][1]+.3,JBO[0][2]-.6,JBO[0][3]+.3,(.4,.42,.43))
caixilho('u',UBO,1,*JBO[1],4,.05,COR['azul'],d=.0);caixa(UBO,UBO+.004,JBO[1][0]+.02,JBO[1][1]-.02,JBO[1][2]+.02,JBO[1][3]-.02,(.08,.09,.1))
reg('bloco_poco_O','bloco oeste do poço, com janela',[L1W,UBO,VBN,VBO],'**novo em 23/12/2026.** Esferas 41 e 43 (janela de cima: v −32,33 a −29,97, z 4,53 a 5,70), 45, 48 e 13 (quina sudeste); topo em 7,05 m na 41, posto em 6,9 de leitura, sob a telha; janela de baixo só na 41 (verga 2,19; peitoril estimado); interior não fotografado: fundo cinza a 1,15 m','medida')
reg('fim_corredor_O','fim do corredor oeste',[VBO],'esferas 45, 48 e 13: parede com porta de veneziana de 0,92 m e placa azul (ilegível); base da porta no piso em v −28,7 ± 0,1, adotado −28,6, o plano da parede do térreo; antes −27,7','medida')
# parede norte do poço embaixo: cobogó branco lido só na 41 (u −3,57 a −2,05, z 0,80 a 2,10), e duas aletas no vão do corredor (39)
caixa(-3.57,-2.05,LBV1+.15,LBV1+.156,.78,2.05,(.25,.24,.2))
for i_ in range(9):caixa(-3.57+.185*i_,-3.53+.185*i_,LBV1+.156,LBV1+.17,.78,2.05,(.9,.9,.88))
for i_ in range(8):caixa(-3.57,-2.05,LBV1+.17,LBV1+.18,.78+.176*i_,.82+.176*i_,(.9,.9,.88))
for v_ in (-30.22,-31.72):prisma(ALETA,(NCO-.075,v_-.035,FF+HM_(.64)-PARAP),(-1,0,0),(0,0,1),(0,1,0),.07,COR['azulm'])
reg('poco','poço de luz ao norte',[UBO,NCO,-33.8,-27.3],'23/12/2026: entre o bloco da janela e o corredor norte; aberto para o pátio no térreo (13, 16 e 47); esferas 39, 41 e 43: vão aberto, com a coluna C2 dentro dele e cobogó abaixo do nível do mezanino; cobertura azul translúcida nas esferas 41 e 43; a foto aérea corrigida a mostra de u=-9,1 a -1,2; altura do teto pelos caibros da 41 (7,2 a 7,4 m); o chão do poço é estimado','estimada')
# teto do poço, 23/12/2026: era um pano só, horizontal, a 6,9 m. A 41 vê os caibros de lado a lado: na borda oeste (u −3,55) a z 7,2 e a cada 0,75 m
# (v −28,8 a −32,7); na leste (u −1,6) a z 7,37 a 7,47; a 45 e a 43 dão 7,1 a 7,3. Beiral de telha cinza sobre o bloco oeste e calha metálica no corredor.
# A oeste do beiral fica o pano da foto aérea (−9,1 em diante), que por dentro não se vê
UTOW,UTOE,VTN,ZTR=-3.534,-1.522,-33.,(geo.z_leitura(7.22),geo.z_leitura(7.38))
GL.append(((UTOW,VTN,ZTR[0]),(UTOE,VTN,ZTR[1]),(UTOE,-28.6,ZTR[1]),(UTOW,-28.6,ZTR[0])));GL.append(((-9.1,-31.95,ZBO+.02),(-3.95,-31.95,ZBO+.02),(-3.95,-29.6,ZBO+.02),(-9.1,-29.6,ZBO+.02)))
for v_ in np.arange(-32.55,-28.5,.75):cil((UTOW,float(v_),ZTR[0]-.03),(UTOE,float(v_),ZTR[1]-.03),.03,(.05,.3,.5),5)
cil((UTOW,-28.62,ZTR[0]-.03),(UTOE,-28.62,ZTR[1]-.03),.035,(.05,.3,.5),5)
CLH=(.42,.47,.5)
for i_ in range(18):quad((UBO-.35,VTN+(VTN+28.6)*-i_/18,ZBO+.03),(UTOW+.03,VTN+(VTN+28.6)*-i_/18,ZTR[0]-.004),(UTOW+.03,VTN+(VTN+28.6)*-(i_+1)/18,ZTR[0]-.004),(UBO-.35,VTN+(VTN+28.6)*-(i_+1)/18,ZBO+.03),CLH if i_%2 else (.36,.41,.44))
caixa_sem_face(-9.12,-9.1,-31.95,-29.6,6.9,ZBO+.025,(.35,.36,.35),('z0',));quad((L1W,-29.6,ZBO+.012),(UBO-.3,-29.6,ZBO+.012),(UBO-.3,VBO+.05,ZBO+.012),(L1W,VBO+.05,ZBO+.012),CLH)
caixa(UTOE-.03,NCO,LBV1+.15,FNO-.02,ZTR[1]-.12,ZTR[1]+.02,CLH);caixa(NCO-.15,NCO,LBV1+.15,VDG,TB+.05,ZTR[1]-.12,COR['par']);
MNU=[L1W,-6.,-4.8,UTOW,UTOE,NCO-.15]  # 24/12/2026: o topo deste muro (7,17 de leitura) furava a telha em 12 cm em toda a largura (atravessa.py, 37 grupos); agora para 5 mm sob ela, em degraus de até 1,5 cm
for a_,b_ in zip(MNU,MNU[1:]):caixa(a_,b_,LBV1,LBV1+.15,geo.z_leitura(6.32)+.05,7.+(ZF_T(b_)-7.)*((LBV1+.15-VTN)/(-41.92-VTN) if a_>=UTOW and b_<=UTOE else (LBV1+.15+31.95)/-9.97)-.005,COR['par'])
cil((-2.35,LBV1+.22,geo.z_leitura(6.59)),(-2.35,LBV1+.22,ZTR[0]),.045,(.6,.08,.1),7)

# biblioteca, refeita em 23/12/2026 no chão e na altura do dado retificados das esferas 40 e 42 (chaog.py). A parede leste não é reta: tem o trecho da porta (u −1,94),
# um nicho que vai até a parede do corredor (−0,80), um chanfro atrás da estante de livros literários e o trecho norte (−2,28). Com a 40 em u −3,12 e a 42 em −9,44
# as quatro mesas concordam a 0,1 m nas duas fotos, a borda leste da janela sul cai em −4,02 (a 41 a vê por fora em −4,20), a parede da porta em −1,94 (recuo da 39)
# e o fundo do nicho na parede do corredor. Antes a 40 estava 0,42 m a leste, porque eu tomava o trecho norte pela parede inteira
# teto da biblioteca: 6,28 (42, parede oeste), 6,33 (42, norte) e 6,35 (40, norte); faixa verde a 5,91/5,96/5,96, no fundo das vigas. Antes 5,94, o forro do corredor
TLB=TB
BB=((0,HM_(1.10),DAD_B),(HM_(1.10),HM_(2.53),(.93,.93,.92)),(HM_(2.53),TLB-FF,TEAL));HJB=(HM_(1.12),HM_(2.29))
JSB=[(-9.82,-7.21),(-6.54,-4.05)];JOB=[(-39.87,-37.33),(-36.87,-34.34)]
muro_b('v',LBV1,LBU0,LBU1,FF,BB,furos=[(*j_,*HJB) for j_ in JSB]);muro_b('v',LBV1+.15,LBU0,NCO-.15,FF,((0,geo.z_leitura(7.12)-FF,COR['par']),),esp=.006,furos=[(*j_,*HJB) for j_ in JSB])
for a0_,a1_ in JSB:caixilho('v',LBV1,1,a0_,a1_,FF+HJB[0],FF+HJB[1],4,.05,JAN_B,d=.05);caixa(a0_,a1_,LBV1-.03,LBV1,FF+HJB[0]-.035,FF+HJB[0],(.1,.1,.11))
muro_b('v',LBV0-.15,LBU0,LBU1,FF,BB,px=('biblioteca',1));muro_b('u',LBU0-.15,LBV0,LBV1,FF,BB,furos=[(*j_,*HJB) for j_ in JOB])
for a0_,a1_ in JOB:caixilho('u',LBU0-.15,1,a0_,a1_,FF+HJB[0],FF+HJB[1],4,.05,JAN_B,d=.05);caixa(LBU0,LBU0+.03,a0_,a1_,FF+HJB[0]-.035,FF+HJB[0],(.1,.1,.11));caixa(LBU0-.32,LBU0-.28,a0_,a1_,FF+HJB[0]+.27,FF+HJB[1],(.02,.72,.74))  # toldo azul por fora; embaixo dele a 42 vê a luz do dia
muro_b('u',LBU1,LPV,LBV1,FF,BB,furos=[(-35.,-33.99,0,2.1)]);muro_b('u',LBU1+.15,RBV0,RBV1,FF,((0,TB-FF,COR['par']),),esp=.006,furos=[(-35.,-33.99,0,2.1)]);muro_b('u',LNU,LBV0,LNV,FF,BB);muro_b('v',LCH-.15,-1.10,LKU,FF,BB);muro_b('u',LKU,LCH,LPV,FF,BB,esp=.008);muro_b('v',LPV,LBU1+.15,LKU,FF,BB,esp=.1)
for z0_,z1_,c_ in BB:prisma([(LNU,LNV),(-1.10,LCH),(-1.10,LCH-.15),(LNU+.15,LNV-.03)],(0,0,FF+(z0_+z1_)/2),(1,0,0),(0,1,0),(0,0,1),z1_-z0_,c_)
caixa(LBU0,LBU1,LBV0,LBV1,TLB,TLB+.05,TEAL);caixa(LBU1,LKU,LCH-1.,LPV,TLB,TLB+.05,TEAL)
for u_ in (-11.09,-7.06,-3.78):caixa(u_-.18,u_+.18,LBV0,LBV1,FF+HM_(2.53),TLB,(.56,.8,.76))
for u_ in (-12.3,-9.2,-5.5,-2.7):
    for v_ in (-35.1,-36.9,-38.6,-40.2):caixa(u_-.6,u_+.6,v_-.08,v_+.08,TLB-.05,TLB,(1.,1.,.97))
PRAT=(.9,.84,.62)
for u_,v0_ in ((-12.67,-39.6),(-10.87,-39.6),(-9.05,-39.6),(-7.24,-39.6),(-5.4,-39.6),(-3.5,-40.55)):
    caixa(u_-.28,u_+.28,LBV0+.1,v0_,FF,FF+HM_(1.61),PRAT)
    for z_ in (.3,.68,1.06):
        for s_ in (-1,1):caixa(u_+s_*.28-.005 if s_>0 else u_-.285,u_+s_*.28+.005 if s_>0 else u_-.275,LBV0+.15,v0_-.05,FF+z_,FF+z_+.27,(.42,.36,.3))
    caixa(u_-.22,u_+.22,v0_,v0_+.006,FF+1.2,FF+1.5,(.85,.85,.55))
for x0_,x1_ in ((-12.61,-11.33),(-10.2,-8.93),(-7.93,-6.63),(-5.15,-3.84)):
    y0_,y1_=-38.42,-36.63
    caixa(x0_,x1_,y0_,y1_,FF+.72,FF+.76,(.93,.93,.9));caixa(x0_+.08,x0_+.14,y0_+.1,y1_-.1,FF,FF+.72,(.88,.88,.85));caixa(x1_-.14,x1_-.08,y0_+.1,y1_-.1,FF,FF+.72,(.88,.88,.85))
    for yy in np.arange(y0_+.3,y1_-.2,.55):
        yy=float(yy)
        for xx,dx in ((x0_-.24,-.2),(x1_+.24,.2)):
            caixa(xx-.19,xx+.19,yy-.19,yy+.19,FF+.43,FF+.47,(.5,.07,.07));caixa(xx+dx-.02,xx+dx+.02,yy-.19,yy+.19,FF+.47,FF+.85,(.1,.1,.11));cil((xx,yy,FF),(xx,yy,FF+.43),.02,(.1,.1,.11),4)
caixa(-5.47,-3.32,-35.54,-34.96,FF+.72,FF+.76,(.93,.93,.9));caixa(-5.39,-5.33,-35.48,-35.01,FF,FF+.72,(.88,.88,.85));caixa(-3.47,-3.41,-35.48,-35.01,FF,FF+.72,(.88,.88,.85));caixa(-4.44,-4.24,-35.42,-35.12,FF+.76,FF+1.15,(.08,.08,.09))
for u_ in (-11.04,-10.13,-9.23,-8.32):
    caixa(u_-.3,u_+.3,-34.86,-34.24,FF+.4,FF+.5,(.1,.2,.42));caixa(u_-.3,u_+.3,-34.27,-34.15,FF+.5,FF+1.,(.1,.2,.42));caixa(u_-.2,u_+.2,-34.76,-34.34,FF,FF+.4,(.08,.08,.09))
# nicho e parede leste (40): estante de livros literários, cubos, mesinha, armário, retrato; na parede sul, mural rosa (40) e quadro (42); ar-condicionado ao norte (40 e 42)
prisma([(-2.38,-38.69),(-1.67,-37.96),(-1.45,-38.17),(-2.16,-38.9)],(0,0,FF+HM_(1.9)/2),(1,0,0),(0,1,0),(0,0,1),HM_(1.9),(.04,.12,.36))
for z_ in (.35,.68,1.,1.32,1.62):prisma([(-2.36,-38.655),(-1.70,-37.975),(-1.715,-37.96),(-2.375,-38.64)],(0,0,FF+z_+.08),(1,0,0),(0,1,0),(0,0,1),.2,(.85,.62,.3) if z_ in (.35,1.,1.62) else (.45,.68,.72))
for v_,z_,c_ in ((-37.8,0,(.6,.06,.08)),(-37.5,0,(.05,.2,.6)),(-37.8,.3,(.05,.2,.6)),(-37.5,.3,(.45,.75,.1))):caixa(-1.12,-.83,v_-.145,v_+.145,FF+z_,FF+z_+.29,c_)
caixa(-1.28,-.82,-37.3,-36.72,FF+.66,FF+.7,(.93,.93,.92));caixa(-1.25,-1.22,-37.27,-36.75,FF,FF+.66,(.12,.12,.13));caixa(-1.35,-.81,-36.7,-35.86,FF,FF+.8,(.92,.92,.9))
caixa(LBU1-.02,LBU1,-35.57,-35.36,geo.z_leitura(5.02),geo.z_leitura(5.33),(.75,.6,.12));caixa(LBU1-.024,LBU1-.02,-35.55,-35.38,geo.z_leitura(5.04),geo.z_leitura(5.31),(.2,.35,.5))
caixa(-3.66,-2.86,LBV1-.012,LBV1,geo.z_leitura(4.59),geo.z_leitura(5.11),(.9,.4,.6));caixa(-12.02,-10.96,LBV1-.03,LBV1,geo.z_leitura(4.61),geo.z_leitura(5.39),(.45,.3,.1));caixa(-11.95,-11.03,LBV1-.036,LBV1-.03,geo.z_leitura(4.68),geo.z_leitura(5.32),(.25,.42,.5))
for a_,b_ in ((-10.93,-9.84),(-6.4,-5.2)):caixa(a_,b_,LBV0,LBV0+.22,geo.z_leitura(5.83),geo.z_leitura(6.13),(.95,.95,.94))
caixa(LNU-.012,LNU,-40.88,-39.35,geo.z_leitura(4.53),geo.z_leitura(5.55),(.05,.16,.42))
reg('biblioteca','biblioteca',[LBU0,LKU,LBV0,LBV1],'**refeita em 23/12/2026: 11,39 m até a parede da porta (12,53 até o fundo do nicho) × 7,75 m.** Oeste: contato com o chão em −13,30 e −13,42 (42) e −13,04 (40), adotado −13,33; norte −41,71 a −41,81; sul −33,97 a −34,03; dado a 1,10 m; janelas de 1,12 a 2,29 m; quatro mesas com diferença de até 0,1 m entre as duas fotos; seis estantes a cada 1,84 m (três faces lidas, as outras pelo passo); três vigas a cada 3,65 m. Antes 10,99 m, com a parede leste reta e a esfera 40 0,42 m a leste. A parede oeste fica a 0,17 m da ponta da fachada (−13,5, esfera 0), congelada: a folga cabe na parede','medida')
reg('moveis_biblioteca','móveis da biblioteca',['4 mesas, balcão, 6 estantes, 4 poltronas'],'mesas pela planta das esferas 40 e 42; balcão pela esfera 40; estantes e poltronas contadas, posições aproximadas','estimada')
# telhados e paredes externas pela foto aérea de 2016 (10 cm) e pelo cadastro (o deslocamento antigo (3,4; -0,9) vinha do raster distorcido e foi abandonado)
# ===== telhados pela foto aérea corrigida: modelo = foto - (3,4; 0) nos telhados; no chão, foto = modelo + (3,4; -0,7) =====
TEL=(.62,.63,.62);RIB=(.57,.58,.57)
def tel_rib(u0_,u1_,v0_,v1_,z0_,z1_=None,cols=(TEL,RIB),uc_=None):
    "z0_ (borda v0_) e z1_ (borda v1_): número ou função de u; uc_: corta em u = uc_ sem mudar a divisão das faixas (a de u0_ a u1_)"
    z1_=z0_ if z1_ is None else z1_;n_=max(1,int((u1_-u0_)/.5));Z_=lambda z,u:z(u) if callable(z) else z
    for i in range(n_):
        a_=u0_+(u1_-u0_)*i/n_;b_=u0_+(u1_-u0_)*(i+1)/n_
        if uc_ is not None:
            b_=min(b_,uc_)
            if b_<=a_:continue
        quad((a_,v0_,Z_(z0_,a_)),(b_,v0_,Z_(z0_,b_)),(b_,v1_,Z_(z1_,b_)),(a_,v1_,Z_(z1_,a_)),cols[i%2])
ZTH=3.68 if geo.FRENTE_NOVA else 3.4;tel_rib(-14.1,12.5,-45.92 if geo.FRENTE_NOVA else -45.75,-41.85,3.68 if geo.FRENTE_NOVA else 3.62,4.1);tel_rib(9.5,14.3,-41.85,-36.55,ZTH);quad((12.5,-43.6,ZTH),(14.3,-42.8,ZTH),(14.3,-41.85,ZTH),(12.5,-41.85,ZTH),TEL)
# 13/12/2026 (frestas vistas de dentro): a borda sul desta telha ficava em 7,38 em toda a largura, mas o topo da fachada (ZF_T) desce
# de 7,38 a oeste a 7,08 a leste (esfera 0): abria-se uma fresta para o céu entre o topo da faixa vermelha e a telha, de 0 a 30 cm
# (16 pontos de vista por dentro; frestas.py), e por fora a telha aparecia acima do friso, onde a esfera 0 vê céu. A borda segue
# ZF_T. No encontro com a telha de 6,9 (v −31,95) havia um degrau de 10 cm aberto em toda a largura (37 + 68 frestas, também junto
# à claraboia de vidro de u −9,1 a −1,2): rufo vertical de 6,9 a 7,0.
tel_rib(-14.6,UTOW,-41.92,-31.95,ZF_T,7.);tel_rib(UTOW,UTOE,-41.92,VTN,ZF_T,lambda u:7.+(ZF_T(u)-7.)*(VTN+31.95)/-9.97);tel_rib(UTOE,10.55,-41.92,-31.95,ZF_T,7.);tel_rib(-14.6,-9.1,-31.95,-29.6,6.9);tel_rib(UTOE,10.55,-31.95,-29.6,6.9)
quad((-14.6,-31.95,6.9),(10.55,-31.95,6.9),(10.55,-31.95,7.),(-14.6,-31.95,7.),RIB)
PEL_L=lambda z_:float(np.interp(z_,[1.1,2.6,4.1,5.6,7.2,7.8],[22.6-.4*(1-((x_-1.1)/6.7)**2) for x_ in (1.1,2.6,4.1,5.6,7.2,7.8)]))  # 21/12/2026: face da pele leste (pele(22.6,1,…): quadriláteros planos entre as cotas Zs, curva para fora no alto) na cota z_. Os telhados que iam a u 22,6 passavam 2,3 cm (a 7,6 m) e 6,8 cm (a 7,2 m) para fora dela, e a borda cinza aparecia cortando a faixa vermelha por fora (atravessa.py: 120 grupos vistos dos dois lados, até 121 pontos de vista). Agora param na face (uc_), com as faixas na mesma divisão de antes; ao norte de v 6,3 não há pele (auditório) e o beiral fica em 22,6. Rejeitado: parar 1 cm antes da face (cel74 a cel76): abria uma fenda de 1 cm para o céu entre a borda e a pele, e o encurtamento mudava a divisão das faixas (aprofunda.py: 1 993 raios; compara_visivel: 3 166 raios de cor na esfera 21)
tel_rib(-8.45,L1W,-29.6,1.,7.6);tel_rib(L1E,16.8,-29.6,1.,7.6);tel_rib(L1W,L1E,L1S,1.,7.6);tel_rib(-15.,-8.45,-29.6,1.,7.6);tel_rib(16.8,22.6,-29.6,1.,7.6,uc_=PEL_L(7.6));tel_rib(L1E+.01,22.6,-36.55,-29.6,7.2,uc_=PEL_L(7.2));tel_rib(UTC,L1E+.01,-36.55,VTC,7.45,7.32,cols=((.45,.62,.72),(.4,.57,.68)));quad((L1E+.01,-36.55,7.2),(L1E+.01,-29.6,7.2),(L1E+.01,-29.6,7.329),(L1E+.01,-36.55,7.45),RIB);tel_rib(-15.,22.6,1.,6.3,7.6,uc_=PEL_L(7.6));tel_rib(-15.,22.6,6.3,9.55,7.6)  # o quad é o degrau entre as duas telhas do canto nordeste, 1 cm fora do plano da parede (empatava, 48 raios)
for v_ in (-27.1,-21.8,-14.4,-4.5):
    caixa_vazada(-15.,-8.45,v_-.05,v_+.05,7.6,7.63,(.93,.93,.9),'bot',None);caixa_vazada(16.8,22.6,v_-.05,v_+.05,7.6,7.63,(.93,.93,.9),'bot',None)  # etapa 3, parte 2: apoiadas na chapa de espessura zero; a face de baixo ficava no plano dela (vista de baixo, esfera 40)
reg('telhados_externos','telhados externos',['9 panos'],'contornos na foto de 2016 corrigida (10 cm), que coincide com o cadastro e a foto de 2021; bordas por gradiente: fachada -41,85, ala leste -36,55, galpão -29,4 e 1,0, fim 9,55; alturas: 7,2 a 7,55 m pela esfera 0 na frente; as outras são estimadas','medida')
# parede do térreo e segunda pele a leste; a oeste a pele foi vista (esferas 5, 17 e 49), a leste é simetria e a cor é a de 02/2024 do lado oeste
for v0_,v1_ in ((-29.,-4.17),(-3.41,1.6)):  # lâminas: a face u = 20,13 é o fundo das salas E_21, E_13, E_12 e o lado da S_15, que a pintam e abrem nela as janelas
    lamina('u',20.13,20.33,v0_,v1_,0,1.05,COR['dado'],'fachada_L');lamina('u',20.13,20.33,v0_,v1_,1.05,3.1,COR['par'],'fachada_L')
# 13/12/2026: o piso da ala leste ia até u 22,5 e o asfalto e a segunda pele começam em 22,6: faixa de 10 cm sem chão de
# v −36,25 a 6,3 (89 pontos de vista por dentro); vai até 22,6
caixa(20.13,20.33,-4.17,-3.41,2.95,3.1,COR['par']);solo_cx(19.4,22.6,-36.55,6.3,.003,.006,(.62,.6,.56),'piso_ala_L');solo_cx(15.5,22.7,-4.17,-3.41,.006,.009,(.72,.2,.15),'faixa_vermelha_ala_L')
caixa(E2F,20.13,-4.346,-4.17,0,FF-.14,COR['par']);caixa(E2F,20.13,-3.41,-3.3,0,2.95,COR['par']);caixa(15.68,20.13,-4.17,-4.15,0,1.15,(.03,.3,.68));caixa(15.68,20.13,-3.43,-3.41,0,1.15,(.03,.3,.68));  # 23/12/2026: saiu a laje a 2,95 m sobre a saída: na 14 ela recebe luz do alto e a 46 vê o térreo por ali
reg('abertura_L','abertura na chapa leste',[22.6,-4.46,.1],'esfera 46, de 02/2024: pela janela da escada, az 78 a 108, el -25 a 11, vê-se o estacionamento, o que exige o vão livre de v=-4,46 a 0,1 e de z=1 a 6,6 m em u=22,6; abaixo de 1 m não é visto; a passagem fica só no vão da saída; a faixa vermelha acima de 7 m foi mantida','medida')
reg('saida_L','saída leste',[15.5,-4.17,-3.41],'**função informada pelo usuário: é uma saída ao lado da porta do armário, não um corredor.** Esfera 14: vão de v=-4,17 a -3,41 (0,76 m), piso vermelho, barra azul até 1,15 m e lintel a 2,95 m; sem foto a partir de cerca de 4 m dali: a continuação reta até a chapa azul é suposição','medida')
reg('folga_L','folga entre a parede e a chapa azul',[20.33,22.2],'1,9 m medidos (Sala 06 e foto aérea); inacessível no modelo; não se sabe se é vazia','inferida')
caixa(20.13,22.15,-36.55,-4.17,3.1,3.2,COR['teto']);caixa(20.13,22.15,VS+.1,6.3,3.1,3.2,COR['teto'])  # até a parede do fundo do palco (v=6,45): antes ia até 9,55 e atravessava o auditório
pele(22.6,1,-36.55,6.3,aberta=(-4.46,.1),saida=(-4.17,-3.41))  # cortada em v=6,3: o auditório (esferas 19 e 20) ocupa o trecho ao sul
caixa(22.,22.65,-36.6,-36.25,0,7.8,(.92,.91,.87))
reg('pele_L','segunda pele a leste',[22.6,-36.55,9.55],'posição pela borda do telhado na foto corrigida (26,0 no cadastro) e pela Sala 06, cuja janela olha para uma chapa azul com grade (esfera 11); forma por simetria com o lado oeste; cor azul confirmada pelo usuário; **não há foto de 02/2024 desta face**: o Street View de 06/2026 dá a forma, e a repintura foi desconsiderada, por decisão do usuário','inferida')
UNL=UE+.15 if geo.FRENTE_NOVA else 13.75;caixa(UNL,21.95,-36.55,-36.35,0,1.1,(.92,.91,.87));caixa(UNL,22.25,-36.55,-36.35,1.1,3.1,(.92,.91,.87));ocl(UNL,22.25,-36.55,-36.35,0,3.1)  # etapa 3, parte 2: abaixo de 1,1 m para no recuo escuro da pele (u 21,95)
reg('parede_N_ala_L','parede norte da ala leste, no térreo',[13.75,22.25,-36.55],'branca atrás da cerca na esfera 0, az -35 a -30; vista pelo vidro na esfera 6; altura lida só em parte','estimada')
caixa(-15.,22.6,9.55,9.75,5.4,7.6,(.92,.91,.87))  # começa a 5,4 m: abaixo disso ficam o foyer e o auditório, modelados
reg('fecho_S','fecho sul da cobertura',[9.55],'borda pela foto aérea; a parede em si nunca foi vista','inferida')
# ===== ala do mezanino rumo à entrada: corredor leste até v=-36,6 (esfera 44) =====
VAL=-36.6;TEL_L_SUL=(12.15,22.6,-36.55,-29.6,7.2)  # telha plana do mezanino leste sul (tel_rib adiante): u, v e z
laje('laje_L_sul',12.5,L1E,VAL,VG,FOR,FF,COR['teto'],'mezanino_L');pisoq('mez',12.5,L1E,VAL,VG,FF)
VAL2=VAL+.2  # etapa 3, parte 2: parapeito, caixilho e travessas a partir da face sul do pilar (12,1 a 12,65, v VAL a VAL+0,2), não de dentro dele
caixa(12.5,12.65,VAL2,VG,FF-.2,FF+.85,COR['par']);corte(12.5,12.65,VAL2,VG,FF-.2,FF+.85,'parapeito_L_sul');caixa(12.47,12.68,VAL2,VG,FF+.85,FF+.88,COR['capa']);ocl(12.5,12.65,VAL2,VG,FF-.2,FF+.85)
CXC=(.59,.585,.63)  # 24/12/2026: caixilho cinza-lilás (44: 151 150 160 e 177 174 187; o vidro norte, na 10, tem a mesma cor); era azul
caixa(12.52,12.64,-29.9,VG-.02,FF+.88,7.25,COR['azul'])  # coluna da quina (44: az −104,1 a −102,9)
caixilho('u',12.55,1,VAL,-29.9,FF+.88,7.25,5,.05,CXC,d=0,corte=(VAL2,-29.9))  # 24/12/2026: 5 panos (44: montantes em v −31,19, −32,49, −33,87 e −35,23) e topo em 7,25; eram 6 e 6,9
#  # etapa 3, parte 2 (cel40): começa na face sul do pilar (VAL2), com os montantes na divisão medida de VAL a VG; no cel39, com a divisão de VAL2 a VG, os 5 montantes andaram ≈ 13 cm (achado por aprofunda.py)
for z_ in (4.84,5.45,6.08,6.7):caixa(12.55,12.6,VAL2,-29.9,z_-.025,z_+.025,CXC)  # 44: cada travessa lida em 4 pontos ao longo de 6 m, ±0,04 m
for u0_,u1_,zp_ in ((12.1,12.65,ZPV+.03),(15.4,15.7,3.)):caixa_sem_laminas(u0_,u1_,VAL,VAL+.2,zp_,7.2,BR,desenha=lambda *p_:caixa_sob_telha(*p_,TEL_L_SUL))  # 10/12/2026: topo sob a telha é da telha (272 raios em z 7,2)
corte(12.1,15.7,VAL,VAL+.2,3.,FF+.85,'portico_L_sul')  # etapa 3, parte 2: a laje_L_sul ia até VAL por dentro dos pilares e da mureta, com a borda no plano da face deles
caixa(12.65,15.4,VAL,VAL+.2,3.,FF+.85,BR);ocl(12.1,15.7,VAL,VAL+.2,3.,4.05)
# 24/12/2026: janela do fundo refeita pela 44 e pela 46: dois panos altos, montante largo no meio, dois finos, bandeira de 6,76 a 7,2 e topo em 7,25 (44: 7,24; 46: 7,17). Eram 3 colunas azuis até 6,77 com parede em cima
caixilho('v',VAL+.05,1,12.65,15.4,FF+.85,7.25,1,.05,CXC,d=0)
for u_,l_ in ((13.33,.03),(13.925,.15),(14.23,.03)):caixa(u_-l_/2,u_+l_/2,VAL+.05,VAL+.1,FF+.9,7.2,CXC)
quad((12.65,VAL+.004,6.75),(15.4,VAL+.004,6.75),(15.4,VAL+.004,7.225),(12.65,VAL+.004,7.225),(.63,.635,.55))  # vai 2,5 cm acima da faixa, atrás do caixilho: parada em 7,2 deixava um fio de céu (frestas.py, esferas 44 e 50; na 44 a faixa encosta no caixilho). O que se vê pela bandeira é o verso da faixa vermelha de fora (6,75 a 7,2), que a esfera 0 mostra pela frente
for z0_,z1_ in ((6.65,6.76),(6.045,6.095),(4.72,4.94)):caixa(12.65,15.4,VAL+.05,VAL+.1,z0_,z1_,CXC)  # a de baixo é lida só no pano oeste (44 e 46); no leste o vaso a tapa
caixa(12.1,15.7,VAL-.03,VAL,6.75,7.2,(.62,.14,.1))
reg('corredor_L_N','corredor do mezanino rumo à entrada',[12.5,L1E,VAL,VG],'esfera 44: canto do vidro em az -104,5 (u=12,5 no plano do vidro), fim em az -98 e -86,4, que dá v=-36,6 e u=15,35; o mesmo v=-36,6 da foto aérea e da ala leste na esfera 0, medidos sem depender desta foto','medida')
reg('vidro_L_N','vidro e mureta do corredor',[12.55,VAL,VG],'esfera 44: mureta com azulejo e 5 panos de vidro, 4 travessas e topo em 7,25; montantes cinza-lilás','medida')
reg('janela_fim_L','janela no fim do corredor',[12.65,15.4,4.05,7.25],'esferas 44 e 46: topo, bandeira, travessas e montante largo; a esfera 0 mostra janela escura no mesmo lugar','medida')
for u0_,u1_,v0_,v1_ in ((12.85,13.25,-30.,-28.6),(14.95,15.35,-31.2,-29.8)):
    caixa(u0_,u1_,v0_,v1_,FF+.42,FF+.46,(.1,.1,.11));caixa(u1_-.05 if u0_>14 else u0_,u1_ if u0_>14 else u0_+.05,v0_,v1_,FF+.46,FF+.85,(.1,.1,.11))
    for yy in (v0_+.1,v1_-.1):caixa(u0_+.05,u1_-.05,yy-.03,yy+.03,FF,FF+.42,(.1,.1,.11))
for uu,vv,r0,r1,h_ in ((13.33,-32.35,.16,.2,.65),(14.37,-32.4,.22,.32,.9)):
    cil((uu,vv,FF),(uu,vv,FF+h_),(r0+r1)/2,(.68,.65,.56),12);rng=np.random.default_rng(int(uu*10))
    for k in range(14):
        t2=k/14*2*np.pi;L_=rng.uniform(.5,.9);d2=np.array([math.cos(t2),math.sin(t2),0]);lt=np.array([-d2[1],d2[0],0])*.07;b_=np.array([uu,vv,FF+h_]);t3=b_+d2*L_+np.array([0,0,rng.uniform(.5,1.2)]);m_=(b_+t3)/2+np.array([0,0,.15]);c_=(.18,.4+.15*rng.random(),.14);tri([b_,m_+lt,m_-lt],c_);tri([m_+lt,t3,m_-lt],c_)
caixa(11.48,12.48,VS-.55,VS-.02,.3,1.3,(.68,.68,.7));caixa(11.54,11.6,VS-.5,VS-.44,0,.3,(.2,.2,.25));caixa(12.36,12.42,VS-.5,VS-.44,0,.3,(.2,.2,.25));caixa(11.54,11.6,VS-.1,VS-.04,0,.3,(.2,.2,.25));caixa(12.36,12.42,VS-.1,VS-.04,0,.3,(.2,.2,.25))
# 23/12/2026: segundo bebedouro de inox, junto da porta oeste da parede sul (13, 12 e 10; resíduo de até 0,1 m), duas placas azuis e relógio (13 e 10; 13 e 12)
caixa(-4.01,-3.48,L1S-.63,L1S-.002,0,1.18,(.6,.6,.58));caixa(-3.96,-3.53,L1S-.636,L1S-.63,.5,1.13,(.2,.19,.18));caixa(-4.05,-3.44,L1S-.72,L1S-.63,.42,.5,(.66,.66,.64));ocl(-4.01,-3.48,L1S-.63,L1S,0,1.18)
caixa(-.13,.29,L1S-.014,L1S-.002,geo.z_leitura(2.27),geo.z_leitura(2.75),(.04,.14,.5));caixa(.75,1.33,L1S-.014,L1S-.002,geo.z_leitura(2.24),geo.z_leitura(2.46),(.04,.24,.55));cil((-1.8,L1S-.002,geo.z_leitura(2.83)),(-1.8,L1S-.04,geo.z_leitura(2.83)),.1,(.3,.3,.32),12)
reg('bebedouro_O','bebedouro de inox oeste, placas e relógio da parede sul',[-4.01,-3.48,L1S],'esferas 13, 12 e 10: 0,53 × 0,63 m, 1,21 m de altura; placas em u −0,13 a 0,29 e 0,75 a 1,33 (13 e 10), textos ilegíveis; relógio em u −1,80, z 2,83 (13 e 12)','medida')
reg('bebedouro','bebedouro de inox',[11.48,12.48],'elevação da parede sul nas esferas 13 e 16; altura de 1,3 m pela esfera 14','medida')
reg('moveis_corredor_L','bancos e vasos do corredor',['2 bancos, 2 vasos'],'esfera 44, pelo contato com o piso; planta desenhada','medida')
# ===== entorno: fonte é a foto de 2016 e o cadastro; no chão, foto = modelo + (3,4; -0,7) (efeito de altura da foto); pintura no chão vem das esferas 0 e 1 =====
CAD=json.load(open('data/rogacionista/cadastro_uv.json'))
def chao(u0,u1,v0,v1,z,col):solo('chao',(u0,u1,v0,v1),z,col)  # revestimento horizontal: regra de solo() (etapa 3)
def tira(p0,p1,w,z,col):
    p0=np.array(p0,float);p1=np.array(p1,float);d=p1-p0;d=d/np.linalg.norm(d);n=np.array([-d[1],d[0]])*w/2
    if z<SOLO_DZ:solo('tira',[tuple(p0-n),tuple(p1-n),tuple(p1+n),tuple(p0+n)],z,col)  # pintura no chão: regra de solo() (etapa 3)
    else:quad((*(p0-n),z),(*(p1-n),z),(*(p1+n),z),(*(p0+n),z),col)
GRAMA=(.36,.44,.2);TERRA=(.5,.4,.3);PAV=(.62,.59,.54);BRANC=(.88,.88,.84);AMAR=(.8,.68,.3);LIN=(.76,.66,.38);GUIA=(.8,.75,.64)
if geo.RUA_NOVA:# rua medida em 24/12/2026 (rua_conjunto.py): plano, meios-fios e pintura lidos nas esferas 0 e 1; avenida só na 0 e no cadastro
    rua_calc_c=(.58,.68,.74);rua_bd,rua_ps=geo.RUA_BORDA,geo.RUA_PE_S;rua_g1,rua_g2,rua_g3,rua_g4,rua_g5=-58.04,-58.18,-59.28,-59.42,-70.2;rua_zc=geo.z_rua(rua_ps);rua_face_g=(.4,.37,.33);rua_am_g=(.78,.66,.3)
    chao(-90.,90.,-110.,rua_g5,RUA_Z+.0006,GRAMA);pisoq('asfalto',-90.,90.,rua_g5,rua_g4,RUA_Z+.0008);pisoq('canteiro',-90.,90.,rua_g4,rua_g1,RUA_Z+.0008);pisoq('asfalto',-90.,90.,rua_ps-.02,rua_bd+.02,RUA_Z+.0008)  # entra 2 cm sob a calçada e sob a guia do canteiro: com as bordas no mesmo plano, um raio vertical escapava pela aresta
    for a_,b_ in ((rua_g5-.14,rua_g5),(rua_g4,rua_g3),(rua_g2,rua_g1)):caixa(-90.,90.,a_,b_,rua_zc-.03,rua_zc+.15,GUIA)
    # calçada: rente ao piso do hall, pintada até a borda; diante do portão desce 11 cm (rebaixo), entre o portão e a faixa amarela
    rua_r0,rua_r1,rua_r2,rua_r3=4.43,5.42,10.25,11.4;rua_zr=-.11;rua_va,rua_vt=-47.54,-46.;rua_ya,rua_yb=3.08,12.12
    chao(-90.,rua_r0,rua_bd,GV,.0008,rua_calc_c);chao(rua_r3,90.,rua_bd,GV,.0008,rua_calc_c);chao(rua_r0,rua_r3,rua_vt,GV,.0008,rua_calc_c)
    chao(-90.,-25.,GV,-45.1,.0008,rua_calc_c);chao(30.2,90.,GV,-45.1,.0008,rua_calc_c)
    for a_,b_ in ((rua_ya,rua_r0),(rua_r3,rua_yb)):chao(a_,b_,rua_bd,rua_va,.002,rua_am_g)
    solo('chao',[(rua_r0,rua_va),(rua_r1,rua_vt),(rua_r0,rua_vt)],.0008,rua_calc_c);solo('chao',[(rua_r3,rua_va),(rua_r3,rua_vt),(rua_r2,rua_vt)],.0008,rua_calc_c)
    tri([(rua_r0,rua_va,0),(rua_r1,rua_va,rua_zr),(rua_r1,rua_vt,0)],rua_calc_c);quad((rua_r1,rua_va,rua_zr),(rua_r2,rua_va,rua_zr),(rua_r2,rua_vt,0),(rua_r1,rua_vt,0),rua_calc_c);tri([(rua_r2,rua_va,rua_zr),(rua_r3,rua_va,0),(rua_r2,rua_vt,0)],rua_calc_c)
    quad((rua_r0,rua_bd,0),(rua_r1,rua_bd,rua_zr),(rua_r1,rua_va,rua_zr),(rua_r0,rua_va,0),rua_am_g);quad((rua_r1,rua_bd,rua_zr),(rua_r2,rua_bd,rua_zr),(rua_r2,rua_va,rua_zr),(rua_r1,rua_va,rua_zr),rua_am_g);quad((rua_r2,rua_bd,rua_zr),(rua_r3,rua_bd,0),(rua_r3,rua_va,0),(rua_r2,rua_va,rua_zr),rua_am_g)
    rua_zb=geo.z_rua(rua_bd)-.03
    for a_,za_,b_,zd_,c_ in ((-90.,0,rua_ya,0,rua_face_g),(rua_ya,0,rua_r0,0,rua_am_g),(rua_r0,0,rua_r1,rua_zr,rua_am_g),(rua_r1,rua_zr,rua_r2,rua_zr,rua_am_g),(rua_r2,rua_zr,rua_r3,0,rua_am_g),(rua_r3,0,rua_yb,0,rua_am_g),(rua_yb,0,90.,0,rua_face_g)):quad((a_,rua_bd,rua_zb),(b_,rua_bd,rua_zb),(b_,rua_bd,zd_),(a_,rua_bd,za_),c_)
    reg('via_principal','via principal',[rua_g5,rua_g4],'guia sul em v −70,2 (±0,3) e guia norte em −59,42 pela esfera 0; largura de 10,8 m, contra 11,0 no cadastro; a altura, igual à do pé do canteiro, é suposta','medida')
    reg('canteiro_central','canteiro entre as vias',[rua_g4,rua_g1],'esfera 0, a 1 m dele: guias de 0,14 m, 1,38 m de largura total (cadastro: 1,45); a terra foi desenhada na altura da rua','medida')
    reg('via_servico','via de serviço e estacionamento',[rua_ps,rua_bd],'**remedida em 24/12/2026 (RUA_NOVA), revogável.** Ajuste conjunto das esferas 0, 1 e 3 (rua_conjunto.py): 12,3 ± 1,2 cm abaixo do piso do hall junto ao meio-fio e caimento de 20 ± 2 mm/m para o canteiro; 10,34 m de largura; meios-fios paralelos à fachada a 0,1° (cadastro: a 0,3°). Era plana, na altura do hall, com a borda em −46,80','medida')
    reg('calcada_frente','calçada da frente',[rua_bd,GV],'borda em v −47,67 a −47,69 e z −0,01 a 0,03 pela interseção dos raios das esferas 0 e 1 (três pontos): rente ao piso do hall e pintada até a borda, sem guia aparente; 1,8 m de largura. Cor: esfera 0 ao sol, adotado (0,58; 0,68; 0,74), lisa','medida')
    reg('rebaixo_portao','rebaixo da calçada diante do portão',[rua_r0,rua_r3,rua_bd,rua_vt],'novo em 24/12/2026: borda norte da faixa amarela em v −47,54, a z −0,11 no meio (0, 1 e 3) e z 0,03 a 0,07 nas abas, desenhadas em 0; abas em u 4,43 a 5,42 e 10,25 a 11,4; amarelo de u 3,08 a 12,12. **A rampa entre a faixa e o portão é inferida** das juntas da calçada, que vão do portão à borda (esfera 1)','medida')
    reg('texturas_chao','texturas do chão externo',['asfalto','canteiro'],'amostras retificadas da esfera 0, sem carros, com a cor mediana medida: asfalto (0,56; 0,55; 0,52); repetidas em espelho','medida')
    for u0_,u1_,v0_,v1_ in ((-62.,-21.1,-45.1,60.),(30.2,55.,-45.1,60.),(-21.1,30.2,14.,60.)):pisoq('aereo',u0_,u1_,v0_,v1_,.003)
    pisoq('aereo',-62.,55.,-85.,rua_g5,RUA_Z+.003)
    reg('chao_aereo','terreno ao redor',['lote a oeste','gramado ao norte','lote a leste'],'foto aérea de 2016 do GDF (10 cm), registrada no chão com (3,4; -0,7); é foto plana: árvores, galpões e sombras são imagem, sem volume; o gramado do outro lado da avenida fica na altura dela (suposta)','medida')
    rua_tr=RUA_Z+.002
    for v_ in (-66.85,-62.95):
        for k in range(-9,10):
            a_=-.5+8.65*k;tira((a_,v_),(a_+3.4,v_),.14,rua_tr,BRANC)
    for k in range(10):
        v_=-69.7+k*.98;tira((-45.2,v_),(-41.2,v_),.42,rua_tr,BRANC)
    caixa(-45.2,-41.2,rua_g4-.005,rua_g1+.005,rua_zc-.03,rua_zc+.17,GUIA)
    reg('sinalizacao_via','faixas da via',['2 linhas tracejadas','faixa de pedestres'],'tracejado lido na esfera 0: linhas em v −62,95 e −66,85, traços de 3,4 m a cada 8,4 a 8,8 m, desenhados a cada 8,65; faixa em u=-45,2 a -41,2 da foto de 2016, pode ter sido repintada','medida')
    rua_rp=[(-.87,rua_g4-.005),(.21,rua_g4-.005),(.72,-58.41),(-.29,-58.41)];rua_zt=rua_zc+.16;rua_rc=(.85,.76,.66)
    quad(*[(a_,b_,rua_zt) for a_,b_ in rua_rp],rua_rc)
    for (a_,b_),(c_,d_) in zip(rua_rp,rua_rp[1:]+rua_rp[:1]):quad((a_,b_,rua_zc-.03),(c_,d_,rua_zc-.03),(c_,d_,rua_zt),(a_,b_,rua_zt),rua_rc)
    reg('rampa_canteiro','rampa no canteiro',[-.87,.72,rua_g4,-58.41],'esfera 0, a 7 m: laje enviesada de 1,0 a 1,1 m de largura; na foto o lado oeste é curvo, aqui reto','medida')
    for u_ in [-4.22+4.85*k for k in range(-9,6)]:tira((u_,rua_ps+.04),(u_,-55.99),.1,rua_tr,LIN)
    tira((-47.7,-55.99),(27.5,-55.99),.1,rua_tr,LIN)
    reg('vagas_norte','vagas paralelas junto ao canteiro',[-47.7,27.5,rua_ps,-55.99],'esferas 0 e 1: divisórias em u −4,22; 0,69; 5,51; 10,35 e 15,17 (a cada 4,85 m; as duas fotos concordam a 0,1 m) e linha externa em v −55,99; pela 0, também −9,3 e 19,9; a oeste de u −12 é extensão','medida')
    rua_bs=[(-1.01-2.475*k,.73-2.5*k) for k in range(16)]+[(12.31,14.47),(14.92,16.98),(17.46,19.63),(20.1,22.38),(22.6,25.)]
    for a_,b_ in rua_bs:tira((a_,-51.45),(b_,rua_bd-.09),.1,rua_tr,LIN)
    reg('vagas_sul','vagas inclinadas junto à calçada',[-10.9,25.,-51.45,rua_bd],'esferas 0 e 1: pontas em u (−5,97; −4,27), (−3,45; −1,76), (−1,01; 0,73), (12,31; 14,47), (14,92; 16,98), (17,46; 19,63), (20,10; 22,38), de v −51,45 à calçada; a cada 2,5 m a oeste e 2,6 a leste; a 4 e a 5 a oeste (até u −10,9) concordam a 0,2 m; a última a leste têm a ponta sul só pela 0; dali para oeste é extensão','medida')
    # zebra: cinco faixas cheias de 0,38 m entre duas linhas inclinadas, com duas divisórias
    rua_uz=lambda q,v:q[0]+(q[1]-q[0])*(v+51.)/(51.-47.8);rua_zo,rua_z2,rua_z3,rua_zl=(1.68,3.21),(4.11,5.65),(7.57,9.34),(10.12,11.82);rua_amz=(.72,.63,.36)
    for a_,b_ in ((-51.4,-51.04),(-50.67,-50.29),(-49.92,-49.53),(-49.15,-48.78),(-48.41,-48.04)):solo('zebra',[(rua_uz(rua_zo,a_),a_),(rua_uz(rua_zl,a_),a_),(rua_uz(rua_zl,b_),b_),(rua_uz(rua_zo,b_),b_)],RUA_Z+.002,rua_amz)
    for q_ in (rua_zo,rua_z2,rua_z3,rua_zl):tira((rua_uz(q_,-51.4),-51.4),(rua_uz(q_,-47.8),-47.8),.11,RUA_Z+.003,(.78,.72,.55))
    reg('faixa_embarque','faixa de embarque',[1.49,11.82,-51.4,-47.8],'**refeita em 24/12/2026:** cinco faixas amarelas cheias de 0,38 m a cada 0,75 m, entre linhas inclinadas, com duas divisórias; os 27 cruzamentos de bordas e divisórias lidos nas esferas 0, 1 e 3 concordam a 0,06 m; eram seis linhas finas','medida')
    for v_ in (-51.11,-50.42,-49.72,-49.07,-48.39):a_=22.6+(v_+51.45)*(25.-22.6)/(51.45-47.79);tira((a_+.06,v_),(29.5,v_),.12,rua_tr,LIN)
    reg('zebra_L','zebrado no fim das vagas',[22.6,29.5,-51.1,-48.4],'cinco linhas a cada 0,68 m, lidas nas esferas 0 e 1 (0,1 m em v, até 0,5 em u); fim em u 29,5 só pela 0, a 25 m','medida')
else:
    chao(-90.,90.,-110.,-69.1,.0006,GRAMA);pisoq('asfalto',-90.,90.,-69.1,-59.1,.0008);pisoq('canteiro',-90.,90.,-59.1,-57.2,.0008);pisoq('asfalto',-90.,90.,-57.2,-46.8,.0008);chao(-90.,90.,-46.8,GV,.0008,(.58,.68,.74))
    if geo.FRENTE_NOVA:chao(-90.,-25.,GV,-45.1,.0008,(.58,.68,.74));chao(30.2,90.,GV,-45.1,.0008,(.58,.68,.74))
    for v_,h_ in ((-69.1,.15),(-59.1,.15),(-57.2,.15),(-46.8,.15)):caixa(-90.,90.,v_-.08,v_+.08,-.01,h_,GUIA)  # etapa 3: base enterrada (estava a 0,0006, a cota do asfalto; com o chão desenhado em 0 ficava 0,6 mm de fresta na ponta, em u ±90)
    reg('via_principal','via principal',[-69.1,-59.1],'foto de 2016 e meio-fio do cadastro (camada 213): foto v=-70 a -60','medida')
    reg('canteiro_central','canteiro entre as vias',[-59.1,-57.2],'foto de 2016 e calçada do cadastro (camada 214); na esfera 0 a guia sul cai em -57,1, o que confirma o deslocamento','medida')
    reg('via_servico','via de serviço e estacionamento',[-57.2,-46.8],'foto de 2016; meio-fio sul na foto v=-47,6 e na esfera 1 em -46,95','medida')
    reg('calcada_frente','calçada da frente',[-46.8,GV],'esfera 0 ao sol: de (0,53; 0,65; 0,71) a (0,55; 0,73; 0,83), com trechos gastos em (0,56; 0,60; 0,62); adotado (0,58; 0,68; 0,74), cor lisa; a amostra antiga, (0,45; 0,65; 0,80), era de um ponto na sombra, e a textura esticada formava manchas que não existem; o usuário percebe menos azul do que a foto mostra','medida')
    reg('texturas_chao','texturas do chão externo',['asfalto','calçada','canteiro'],'amostras retificadas das esferas 0 e 1, sem carros, com a cor mediana medida: asfalto (0,56; 0,55; 0,52), o que corrige o cinza escuro que eu usava; repetidas em espelho','medida')
    for u0_,u1_,v0_,v1_ in ((-62.,-21.1,-45.1,60.),(-62.,55.,-85.,-69.1),(30.2,55.,-45.1,60.),(-21.1,30.2,14.,60.)):pisoq('aereo',u0_,u1_,v0_,v1_,.003)
    reg('chao_aereo','terreno ao redor',['lote a oeste','gramado ao norte','lote a leste'],'foto aérea de 2016 do GDF (10 cm), sem a distorção de 3% da versão anterior, registrada no chão com (3,4; -0,7); é foto plana: árvores, galpões e sombras são imagem, sem volume','medida')
    for v_ in (-65.7,-62.1):
        for k in range(-9,10):
            a_=-37.1+8.9*k;tira((a_,v_),(a_+3.4,v_),.14,.002,BRANC)
    for k in range(10):
        v_=-68.6+k*.98;tira((-45.2,v_),(-41.2,v_),.42,.002,BRANC)
    caixa(-45.2,-41.2,-59.1,-57.2,-.01,.17,GUIA)  # etapa 3: base enterrada (0,0006 era a cota do asfalto)
    reg('sinalizacao_via','faixas da via',['2 linhas tracejadas','faixa de pedestres'],'foto de 2016: tracejado de 3,4 m a cada 8,9 m; faixa em u=-45,2 a -41,2; pode ter sido repintada','medida')
    caixa(1.3,2.2,-59.1,-57.2,-.01,.17,(.8,.75,.65))  # etapa 3: base enterrada
    reg('rampa_canteiro','rampa no canteiro',[1.3,2.2],'esfera 0','medida')
    # estacionamento da frente: vagas paralelas ao norte, a 45-60° ao sul, e faixa de embarque
    for k in range(-11,8):
        a_=-1.83+4.17*k
        if a_<27.5:tira((a_,-57.05),(a_,-55.2),.09,.002,LIN)
    tira((-47.7,-55.2),(27.5,-55.2),.09,.002,LIN)
    reg('vagas_norte','vagas paralelas junto ao canteiro',[-47.7,27.5,-57.05,-55.2],'linhas amareladas (0,76; 0,66; 0,38); esfera 0: a cada 4,17 m entre u=-1,8 e 19,3, e linha externa em -55,2; a oeste de u=-12 é extensão, sem foto; na foto de 2016 os carros estavam a cada 6 m, sem pintura legível','medida')
    INC_=math.tan(math.radians(28))
    for a_ in list(np.arange(-8.1-2.24*14,1.,2.24))+[15.1,17.35,19.6]:
        a_=float(a_);tira((a_,-51.3),(a_+4.5*INC_,-46.85),.09,.002,LIN)
    reg('vagas_sul','vagas inclinadas junto à calçada',[-8.1,19.6,-51.3,-46.85],'esferas 0 e 1: linhas a cada 2,24 m, inclinadas 28°, de v=-51,3 até a guia; a oeste de u=-12 é extensão; o limite em -51,3 é lido a 5 m na esfera 0','medida')
    for v_ in (-50.05,-49.4,-48.8,-48.1,-47.55,-46.97):
        tira((2.05+(v_+46.97)*.1,v_),(11.3+(v_+46.97)*.45,v_),.1,.003,AMAR)
    for s_ in (0.,1/3,2/3,1.):
        tira((2.05+s_*(11.3-2.05)+(-3.08)*(.1+.35*s_),-50.05),(2.05+s_*(11.3-2.05),-46.97),.1,.003,AMAR)
    reg('faixa_embarque','faixa de embarque',[2.05,11.3,-50.05,-46.97],'esfera 1: 6 linhas amarelas contadas e 4 no outro sentido','medida')
    for v_ in (-49.,-48.3,-47.6):tira((21.8,v_),(28.,v_),.12,.003,AMAR)
    reg('zebra_L','zebrado no fim das vagas',[21.8,28.,-49.,-47.6],'esfera 0, de longe; 3 linhas são a leitura possível','estimada')
for u_,v_ in ((13.18,-47.19),(16.14,-47.17)) if geo.RUA_NOVA else ((13.45,-46.4),(16.55,-46.4)) if geo.FRENTE_NOVA else ((14.8,-45.45),(17.8,-45.45)):
    zp_,lp_=((geo.z_leitura(1.85),geo.z_leitura(2.74)),.33) if geo.FRENTE_NOVA else ((1.95,2.55),.3);cil((u_,v_,0),(u_,v_,zp_[1]),.03,(.6,.6,.62),6);caixa(u_-lp_,u_+lp_,v_-.02,v_+.01,*zp_,(.92,.92,.9));caixa(u_-.1,u_+.1,v_-.03,v_+.015,2.2,2.42,(.05,.05,.06))
reg('placas_estacionamento','placas de estacionamento',[[13.18,-47.19],[16.14,-47.17]] if geo.RUA_NOVA else [[13.45,-46.4],[16.55,-46.4]] if geo.FRENTE_NOVA else [[14.8,-45.45],[17.8,-45.45]],'bases na calçada pelas esferas 0 e 1, que concordam a 0,1 m (rua_conjunto.py); placa de 0,66 x 0,89 m' if geo.RUA_NOVA else ('poses novas, bases na calçada: (13,45; -46,77) e (16,44; -46,73) pela 0, (13,45; -47,22) e (16,66; -47,21) pela 1; placa de 0,66 x 0,89 m. O meio-fio do modelo ainda está em -46,8 (real perto de -47,6), por isso foram desenhadas em -46,4. Antes, ' if geo.FRENTE_NOVA else '')+'esfera 0: az -28,1 e -37,9; bases em el -11,7 e -10,3, ambas sobre a calçada; a de u=14,8 tem símbolo de cadeirante, não modelado','medida')
for u0_,u1_,col_,t0_,t1_ in ((22.1,23.,(.1,.35,.5),22.07,23.025),(23.05,23.95,(.1,.42,.35),23.025,23.98)):
    caixa(u0_,u1_,-44.4,-43.4,.25,1.2,col_);caixa(t0_,t1_,-44.43,-43.37,1.2,1.25,col_)  # 10/12/2026 (empates depois da etapa 3): as tampas (±0,03) se sobrepunham 1 cm entre as duas lixeiras, com cores diferentes (51 raios): dividem o vão ao meio
    for uu in (u0_+.1,u1_-.1):
        for vv in (-44.3,-43.5):cil((uu,vv,0),(uu,vv,.25),.05,(.1,.1,.1),6)
reg('conteineres','contêineres de lixo',[22.1,23.95,-44.4,-43.4],'esfera 0: az -47 a -40, base em el -7; 1 m atrás da cerca; distância lida de longe','estimada')
# pátio de veículos a leste
# 13/12/2026: chão de fundo no lote do colégio. A foto aérea exclui o lote (u −21,1 a 30,2, v −45,1 a 14), e todo o chão dele
# vem de revestimentos registrados; onde nenhum foi registrado não havia chão nenhum: 204 m² no térreo do pavilhão oeste (salas
# atrás do corredor, que não são células), 159 m² no bloco norte, 42,5 m² a leste (u 13,75 a 19,4, v −36,3 a −28,6), 15,7 m² e
# 9,3 m² em cômodos não vistos, 2,5 m² sob a escada E2 e frestas (chao_mapa: raios verticais a cada 5 cm). Vários se viam: a esfera
# 41 olhava o fundo por baixo da porta de enrolar (343 raios), a 39 por um vão, a 14 sob a escada (625), a 10 por uma porta (242).
# É o último na ordem de solo() (z −0,002, abaixo de todos os do térreo) e cede a área a todos os revestimentos do nível e às
# células: só fica onde não havia nada. Cor suposta (cimento), sem foto.
solo('chao_nao_visto',(-21.1,30.2,GV,14.),-.002,(.6,.59,.56),-9)
reg('chao_nao_visto','chão de fundo do lote do colégio',[-21.1,30.2,-45.1,14.],'onde nenhum revestimento foi registrado (salas e áreas não fotografadas, sob a escada E2, frestas entre pisos): antes não havia chão e o fundo do visualizador aparecia; cor de cimento suposta','suposta')
(chao(14.,30.2,GV,VAL,.0006,PAV),solo('chao',[(12.25,GV),(14.,GV),(14.,-43.33),(12.79,-43.33),(12.29,-43.96),(12.25,-44.)],.0006,PAV)) if geo.FRENTE_NOVA else (chao(13.75,30.2,-45.1,VAL,.0006,PAV),chao(13.2,13.75,-45.1,-39.,.0006,PAV),chao(13.55,13.75,-39.,VAL,.0006,PAV));  # 13/12/2026: entre a parede leste do hall (u 13,2; a cerâmica do hall para nela e a do canto norte em 13,55) e o asfalto (13,75) não havia chão: a esfera 6 via o fundo pela porta (2 082 raios a el −36°), e as esferas 0 a 3 e 7 também; na foto da esfera 6 o chão segue contínuo além da soleira
chao(13.75,22.6,VAL,-36.54,.0006,PAV);  # etapa 3: o asfalto parava em VAL = −36,6 e a parede do bloco sul tem a face em −36,55: faixa de 5 cm sem chão sob a marquise (vertical em u 16,82 não achava nada; 1 raio da esfera 0); agora entra 1 cm sob a parede
chao(22.6,30.2,VAL,8.2,.0006,PAV)
reg('patio_L','pátio de veículos a leste',[13.75,30.2,-45.1,8.9],'foto de 2016; cor lida na foto','medida')
for k in range(18):
    v_=-37.2+k*2.46;tira((23.4,v_),(26.9,v_-1.3),.09,.002,LIN)
reg('vagas_L','vagas a leste',[23.4,26.9,-37.2,4.6],'foto de 2016 corrigida: 17 carros a cada 2,46 m, inclinados cerca de 20°; **a pintura não é legível**: as linhas foram deduzidas dos carros; a distorção da foto anterior dava 2,54 m','inferida')
# **corrige**: o "bloco baixo" (laje a 3,2 m e parede em v=8,2 de u 22,6 a 30,2) ficava dentro do auditório modelado depois (u 9,8 a 31,1; v 6,45 a 17,2):
# na sobreposição verde da esfera 19 a parede cortava o palco e a laje escondia o alto da parede leste; achado pelo teste de lajes em balanço (testa_modelo.py)
reg('bloco_SE','bloco baixo ao fim do pátio = auditório',[22.6,30.2,8.2],'foto de 2016: telhado branco nesta posição; é a cobertura do auditório (esferas 19 e 20), não um bloco à parte; a laje a 3,2 m e a parede em v=8,2 que o representavam saíram (cortavam o palco na esfera 19)','inferida')
# limites de terreno e muros do cadastro
chao(30.2,90.,-45.1,60.,.0006,(.5,.5,.47));chao(-90.,-26.,-45.1,60.,.0006,TERRA)
nm=0
for g in CAD['muro']:
    pts=[(p[0]-FOTO_DU,p[1]-FOTO_DV) for p in g['p']]
    for a_,b_ in zip(pts,pts[1:]):
        if max(a_[1],b_[1])>62. or max(abs(a_[0]),abs(b_[0]))>88. or math.hypot(b_[0]-a_[0],b_[1]-a_[1])<.05:continue
        if max(a_[1],b_[1])<-43. and min(a_[0],b_[0])>-25.6 and max(a_[0],b_[0])<30.4:continue  # frente: a cerca foi medida nas fotos
        if abs(a_[0]-30.25)<.4 and abs(b_[0]-30.25)<.4 and max(a_[1],b_[1])>6.3:  # **corrige**: o muro leste ia até v=8,73 e entrava 2,3 m no auditório (fundo do palco em v=6,45); aparecia como um bloco cinza sobre o palco na esfera 19
            if min(a_[1],b_[1])>=6.3:continue
            a_,b_=(a_,(b_[0],6.3)) if b_[1]>a_[1] else ((a_[0],6.3),b_)
        if max(a_[0],b_[0])<-19. and min(a_[0],b_[0])>-19.7 and min(a_[1],b_[1])>5. and max(a_[1],b_[1])>53.46:a_,b_=[(p_[0],max(p_[1],53.46)) for p_ in (a_,b_)]  # 27/12/2026: o cadastro põe o muro do limite oeste em u −19,3, 0,35 m para dentro do corredor; ali o limite é a própria parede (38): fica só o trecho ao sul dela
        diag(a_,b_,0,4. if abs(a_[0]-30.25)<.4 and abs(b_[0]-30.25)<.4 else 2.2,(.86,.85,.82),.16);nm+=1
reg('muros','muros do cadastro',[nm],'camada 1 (Cercas e Muros), deslocada pelo mesmo valor; altura de 2,2 m suposta, exceto o muro leste (u=30,2), que a esfera 0 lê com cerca de 4 m (el 4° a 26 m e 1° a 42 m); o trecho da frente segue a cerca medida nas fotos','estimada')
LOT=(.95,.5,.08);nl=0;nl_fora=0
# 10/12/2026 (inconsistências depois da etapa 3): os traços dos lotes iam até v=121 e u=79, além do chão desenhado (ortofoto até
# v=60): vistos do alto, ficavam como grades laranja penduradas no ar além do ginásio. Agora só se desenha o traço com as duas pontas
# sobre o chão desenhado: o retângulo da ortofoto (u −62 a 55, v −85 a 60; o meio é o terreno do colégio, com os pisos dele) e a
# faixa da via (u −90 a 90, v −69,1 a −46,8). Na primeira tentativa usei os pisos registrados até aqui (SOLO_PQ), mas os do lado
# oeste do colégio (u −21,1 a −19,5) só são registrados depois, e o traço do limite oeste do lote sumia junto.
def sobre_chao(p):return (-62.<=p[0]<=55. and -85.<=p[1]<=60.) or (-90.<=p[0]<=90. and (-70.2<=p[1]<=geo.RUA_BORDA if geo.RUA_NOVA else -69.1<=p[1]<=-46.8))
for g in CAD['lote']:
    pts=[(p[0]-FOTO_DU,p[1]-FOTO_DV) for p in g['p']]
    if not(min(p[0] for p in pts)<40 and max(p[0] for p in pts)>-30) or max(abs(p[0]) for p in pts)>88.:continue
    for a_,b_ in zip(pts,pts[1:]):
        L=math.hypot(b_[0]-a_[0],b_[1]-a_[1]);n_=int(L/2.)
        for i in range(n_):
            p=(a_[0]+(b_[0]-a_[0])*(i+.15)/n_,a_[1]+(b_[1]-a_[1])*(i+.15)/n_);q=(a_[0]+(b_[0]-a_[0])*(i+.85)/n_,a_[1]+(b_[1]-a_[1])*(i+.85)/n_)
            if -19.5<p[0]<30.2 and GV<p[1]<14.:continue
            if not(sobre_chao(p) and sobre_chao(q)):nl_fora+=1;continue
            if geo.RUA_NOVA and min(p[1],q[1])<geo.RUA_BORDA:  # na rua o traço acompanha a altura dela; o que cruza o meio-fio fica só do lado da calçada
                if max(p[1],q[1])<geo.RUA_BORDA:d_=np.array(q)-p;d_=d_/np.linalg.norm(d_);n1_=np.array([-d_[1],d_[0]])*.07;quad(*[(*(np.array(w_)+g_*n1_),geo.z_rua(w_[1])+.02) for w_,g_ in ((p,-1),(q,-1),(q,1),(p,1))],LOT);nl+=1;continue
                w0_,w1_=(p,q) if p[1]>q[1] else (q,p);t_=(w0_[1]-geo.RUA_BORDA)/(w0_[1]-w1_[1]) if w0_[1]>geo.RUA_BORDA else 0.
                if t_<=0:continue
                p,q=w0_,(w0_[0]+(w1_[0]-w0_[0])*t_,geo.RUA_BORDA)
            tira(p,q,.14,.02,LOT);nl+=1
print('traços de lote fora do chão desenhado (omitidos):',nl_fora)
reg('limites_lote','limites dos lotes (marca de cadastro)',['00152I6B0335 e vizinhos'],'camada 11 (Lotes Registrados): traço laranja que **não existe no chão**, só para mostrar o limite legal. O lote da Sede começa em v=-42,0 no modelo: a frente, os portões e a marquise ficam fora dele','medida')
# telhados ao sul
laje('telhado_auditorio',-14.6,29.6,10.75,18.5,6.19,6.2,(.86,.86,.83),'auditorio_fechamento')  # etapa 3: era chao() de espessura zero em 6,2, e as paredes de fechamento sob ele subiam até 6,2: topo das paredes e telhado no mesmo plano (5,0 m² de empate, visto de cima no visualizador; achado pelo coplanar_solo, as esferas não o veem). Agora laje de 1 cm e as paredes param na face de baixo
reg('telhado_auditorio','telhado sobre o auditório como laje',[-14.6,29.6,10.75,18.5,6.19,6.2],'contorno e altura como antes (6,2); espessura de 1 cm suposta, para as paredes de fechamento pararem sob ele (antes o topo delas ficava no plano do telhado: 5,0 m² de empate, visto de cima)','suposta')
chao(25.25,30.2,18.5,50.,6.,(.62,.62,.6))
reg('telhados_sul','telhados vizinhos ao ginásio',['2 panos'],'contornos na foto de 2016; alturas supostas, sem leitura; sem volume por baixo','estimada')
# ===== corredor do portão até a quadra (térreo), salas laterais, laboratório e cantina =====
# trajeto pelas ligações do tour: 17-22-26-28-32-31-30-29; 31-33-34; 32-38-37. Posições encadeadas por marcas comuns e por portas vistas dos dois lados
# 22/12/2026: **a laje estava 0,30 m alta demais.** Chapa 3,20 → 2,90, base das vigas 2,95 → 2,64, piso de cima 3,34 → 3,04 (sobre o chão logo abaixo). Medidas: 17 e 22 no plano da parede leste, quatro vigas e o friso com as duas
# concordando a 3 cm (base 2,62 a 2,66, chapa 2,87 a 2,95); 26, 28 e 38 na perpendicular da parede, com o chão como régua (base 2,69, 2,64 e 2,79; chapa 2,95, 2,91 e 2,98); 25 e 27, forro das salas 2,92 a 2,97.
# O estéreo 28 × 32 que dava 2,95 e 3,35 casou a viga vizinha: há duas soluções (0,90 e 1,26 m acima da câmera), e a régua da parede só aceita a primeira.
# 22/12/2026: **câmera a 1,865 m, e não 1,75** (ajuste_passagem_oeste.py): seção do corredor 6,5% maior (4,65 → 4,92 m) e peças relidas; o piso real do corredor, das salas e do ginásio
# fica 0,14 m abaixo do da passagem e do pátio, e o modelo é plano: chapa a 3,00 e vigas a 2,79 ficam entre o medido sobre a passagem (2,93 e 2,66) e sobre o piso do corredor (3,10 e 2,88); piso de cima a 3,09, laje de 9 cm (ELJ)
CSW,CSE,CS0,CS1=-19.26,-14.73,5.3,53.34;WEX=-20.15;ZDK=3.;ZVG=2.79;ZVC=2.813 if geo.NIVEL_SUL else ZVG;CRC=(.87,.85,.76);AZP=(.16,.42,.66);BTR=(.92,.91,.88);GRF=(.68,.66,.6)
chao(CSW,CSE,CS0,CS1,.004,AZP);WOP=-20.;WO=-19.65;VJG=6.31;VAZ=geo.REB_V[1];MUF=-19.30;VBF=48.65;PST=(.68,.67,.7)  # pastilha miúda azul, branca e cinza vista de longe: razão foto(pastilha)/foto(azulejo) da 26 (0,76; 0,76; 0,84) × AZL, e 22 no trecho claro (0,75; 0,68; 0,72)
# 22/12/2026: **a parede oeste estava 0,5 m longe demais.** Pelo chão (mureta) e pelo tampo dela, a face da parede sai em u −19,46 (26), −19,46 (28), −19,42 (32) e −19,61 (38), média −19,49; a mureta tem 0,34 a 0,385 m de fundo e 0,38 m de altura nas quatro (o modelo tinha 0,85 de fundo e 0,45 de altura suposta).
# Ao norte de v 6,6 a passagem continua em −20,0 (17 e 22): o portão azul corre por trás da parede do corredor, e o dente fica em VJG. Banco de pastilha (VJG a VAZ) até o degrau, com o topo e a face sul de azulejo branco (26 e 22, 27/12/2026); a mureta é mais rasa (MUF: pé e topo a −19,27 a −19,31 na 26, na 28 e na 32); termina em VBF (38), dali ao fim a parede desce até o chão
caixa(WO,CSW,VJG,VAZ-.005,0,.52,PST);caixa(WO,CSW,VAZ-.2,VAZ-.005,.52,.8,PST);caixa(WO,CSW,VAZ-.005,VAZ,0,.8,(.9,.88,.8));caixa(WO,MUF,VAZ,VBF,0,.405,(.9,.88,.8));chao(MUF,CSW,VAZ,VBF,.004,AZP);chao(WO,CSW,VBF,CS1,.004,AZP)
caixa(WEX,WOP,CS0,VJG,0,ZDK,CRC);ocl(WEX,WOP,CS0,VJG,0,ZDK);caixa(WEX,WO-.15,VJG,VJG+.15,0,ZDK,CRC);ocl(WEX,WO-.15,VJG,VJG+.15,0,ZDK);caixa(WO-.15,WO,VJG,CS1,0,ZDK,CRC);ocl(WO-.15,WO,VJG,CS1,0,ZDK)
BTB=((0,ZDK,BTR),)
# 22/12/2026: **esferas 26 e 28 +1,40 e +1,42 m em v, e as salas 25 e 27, medidas a partir delas, +1,10.** O mural saía em v 28,46 a 30,84 pela 28 e em 29,82 a 32,25 pela 32; a 31, presa à grade do ginásio, dá 29,64 a 32,11.
# O valor fino veio da correlação das manchas do piso (28 x 32 e 26 x 28, 14 janelas, pico único em 13). Aberturas: média entre o corredor (26 e 28) e a leitura de dentro (25 e 27), que diferem até 0,3 m. A sala rosa passa a encostar na alcova (v 31,0) e a laranja no recuo da escada (17,39; a 26 vê o recuo acabar em 17,4): somem os dois blocos inferidos que tampavam os vãos
# 22/12/2026: relidas na 26 e na 28 no plano novo. Cada porta é um conjunto de painel de vidro, vão e painel cego branco; a janela da laranja sai em 21,49 (26) e 21,56 (28)
J_N,V_N,P1_,J1_,J2_,P2_,VZ_=(16.82,17.55,.45,2.45),(18.71,19.36,0,2.47),(19.38,20.34,0,2.47),(21.49,23.97,1.1,2.52),(24.57,26.92,1.13,2.48),(28.59,29.51,0,2.47),(36.92,38.76,1.49,2.24);V_S=(29.53,30.16,0,2.47)
ALT_=[(40.45,42.55,2.,2.7),(42.93,44.14,2.,2.7),(45.9,47.92,2.,2.7)]  # 27/12/2026: ajuste conjunto 38+32+34 (patio_lab_conjunto.py); eram 40,1 a 41,4, 42,6 a 43,8 e 45,6 a 47,6, de 2,13 m. Altura e folhas pela 34, por dentro  # o vão da mureta do pátio coberto é desenhado com ele (27/12/2026)
FUR=[J_N,V_N,P1_,J1_,J2_,P2_,V_S,(31.05,36.02,0,2.78),VZ_,*ALT_,(48.80,49.56,0,2.81),(49.56,51.92,1.81,2.81),(52.13,52.98,1.81,2.81)]  # muro_b não aceita dois furos na mesma faixa de v (um tapa o outro): porta e bandeira são um furo só, o quadro é do pátio. Verga da alcova: 2,78 m em 7 leituras da 32 (27/12/2026; era 2,52)
muro_b('u',CSE,16.58,CS1,0,BTB,furos=FUR,px=('cantina',-1))
for a0_,a1_,z0_,z1_ in (J1_,J2_):caixilho('u',CSE,1,a0_,a1_,z0_,z1_,4,.05,(.95,.95,.93),d=.05)
caixa(CSE+.125,CSE+.145,*VZ_,(.06,.07,.09));venez('u',CSE,1,*VZ_,4,(.12,.36,.66))
for a0_,a1_,z0_,z1_ in ALT_:
    caixa(CSE+.12,CSE+.13,a0_,a1_,z0_,z1_,(.06,.07,.09))
    grade('u',CSE,1,a0_,a1_,z0_,z1_,9,col=(.05,.2,.55),d=.03)
for a0_,a1_ in (P1_[:2],P2_[:2],(48.80,49.56)):
    solo_cx(CSE,CSE+.15,a0_,a1_,-.001,.005,(.72,.7,.64),'soleira_corredor_O')  # soleira, sem ela o piso abre uma fresta
def folha(h_,t_,z1_=2.42,e_=.04,c_=(.95,.95,.93)):
    "folha de porta aberta, da dobradiça h_ à ponta t_: 63% de painel branco, faixa de vidro com 3 travessas e montante na ponta (25 e 27)"
    h_=np.array(h_,float);t_=np.array(t_,float);d_=t_-h_;n_=np.array([-d_[1],d_[0]])/np.linalg.norm(d_)*e_/2
    def b_(s0,s1,z0,z1):
        A_,B_=h_+d_*s0,h_+d_*s1;q=[A_-n_,B_-n_,B_+n_,A_+n_];q=q if (q[1]-q[0])[0]*(q[2]-q[1])[1]-(q[1]-q[0])[1]*(q[2]-q[1])[0]>0 else q[::-1]
        for i in range(4):a,b=q[i],q[(i+1)%4];quad((*a,z0),(*b,z0),(*b,z1),(*a,z1),c_)
        quad(*[(*p,z1) for p in q],c_);quad(*[(*p,z0) for p in q[::-1]],c_)
    b_(0,.63,.01,z1_);b_(.93,1.,.01,z1_)
    for z_ in (.01,.6,1.22,1.84,z1_-.06):b_(.63,.93,z_,z_+.06)
    A_,B_=h_+d_*.63,h_+d_*.93;GL.append(((*A_,.04),(*B_,.04),(*B_,z1_-.03),(*A_,z1_-.03)))
folha((-14.53,19.41),(-13.65,18.95));folha((-14.53,29.58),(-13.79,30.23))  # 22/12/2026: laranja com dobradiça ao norte (25), rosa ao sul (27)
caixilho('u',CSE,1,*J_N,1,.04,(.95,.95,.93),d=.05);caixilho('u',CSE,1,*V_N,1,.05,(.95,.95,.93),d=.05);caixilho('u',CSE,1,*V_S,1,.05,(.95,.95,.93),d=.05)  # painel fixo de vidro ao lado da porta da sala laranja (26, az 156 a 169), que faltava
for z_ in (.62,1.24,1.86):
    for V_ in (V_N,V_S):caixa(CSE+.05,CSE+.1,V_[0]+.05,V_[1]-.05,z_-.025,z_+.025,(.95,.95,.93))
for a0_,a1_ in ((P1_[1],20.73),(28.21,P2_[0])):caixa(CSE-.02,CSE,a0_,a1_,0,2.47,(.96,.96,.95))  # painel cego branco
for J_ in (J1_,J2_):caixa(CSE-.05,CSE,J_[0]-.04,J_[1]+.04,J_[2]-.04,J_[2],(.2,.18,.16))  # peitoril escuro (26 e 28)
for v0_,v1_,s_ in ((24.01,24.28,.4),(30.69,31.05,.24)):caixa(CSE-s_,CSE,v0_,v1_,0,ZVC,BTR);ocl(CSE-s_,CSE,v0_,v1_,0,ZVC)  # pilares salientes entre as salas e na quina da alcova (26 e 28), que faltavam
# parede oeste do corredor, peça por peça (elevações no plano u=−19,99 das esferas 22, 26, 28, 32 e 38)
AZL=(.9,.89,.83);JTA=(.8,.79,.73);ZVO_=2.67  # face de baixo da viga junto à parede oeste: pintura, azulejo e pilares param nela (iam a 2,90, com o topo no plano do topo da viga: 223 raios de empate vistos de cima, pela claraboia)
caixa(WO,WO+.006,VJG,VAZ,.52,1.22,PST);caixa(WO,WO+.005,VJG,VAZ,1.22,ZVO_,(.93,.86,.6))
caixa(WO,WO+.005,VAZ,VBF,.405,ZVO_,AZL);caixa(WO,WO+.005,VBF,CS1,0,ZVO_,AZL)
# pilares metálicos: 0,18 m de largura e 0,16 de saliência; vãos de 5,7 a 6,1 m lidos em cada foto (passo médio 5,88). Com a 26 e a 28 no lugar, o de v 27,8 sai em 27,92 (26), 27,82 (28) e 27,69 (32); o de 33,65, em 33,69 (28) e 33,63 (32); o de 39,5, em 39,35 (32) e 39,87 (38); o de 9,0 só pela 22
PLO=(8.5,14.95,21.13,27.36,33.55,39.6,45.89,52.21)  # 22/12/2026: vão médio de 6,2 m
for v_ in PLO:caixa(WO,WO+.16,v_-.09,v_+.09,0,ZVO_,(.92,.91,.86))
MUV=29.55;caixa(WO,WO+.04,MUV,MUV+2.55,1.33,2.53,(.62,.42,.22));caixa(WO+.04,WO+.045,MUV+.05,MUV+2.5,1.385,2.48,(.1,.16,.4))  # mural: 2,38 (28) e 2,43 m (32) de largura, z 1,25 a 2,38 nas duas; ponta norte em v 29,88 (28), 29,82 (32) e 29,64 (31); antes 3,3 m, lido no plano errado
for a_,b_,c_ in ((.68,.86,(.85,.2,.2)),(.88,1.07,(.85,.2,.2)),(1.09,1.99,(.95,.95,.95)),(2.03,2.31,(.95,.95,.95))):caixa(WO+.045,WO+.05,MUV+a_*1.063,MUV+b_*1.063,2.27,2.46,c_)
for v_ in (16.47,24.1,32.96,41.97):caixa(WO,WO+.01,v_-.112,v_+.112,1.79,1.905,(.2,.62,.3))  # placas de saída: 0,21 × 0,11 m (26, 28, 32 e 38)
UBS=7.58;UE3=-14.7  # UBS: face sul do bloco da Sala 17 (22/12/2026: 7,54 a 7,58 pela 17, 22 e 26; era 8,2)  # face da parede: varredura estéreo pelas bordas das janelas nas esferas 17 e 22 (u=−14,67 e −14,74); no plano u=−14,7 as duas fotos dão as mesmas alturas
caixa(UE3,UE3+.2,VE0,UBS,0,1.1,(.04,.25,.5));caixa(UE3,UE3+.2,VE0,UBS,1.1,ZDK,COR['par']);caixa(UE3,UPT,VE0-.15,VE0,0,2.5,COR['par']);caixa(UE3,-13.1,VE0-.15,VE0,2.5,3.6,COR['par']);  # faixa entre o térreo e o andar de cima: a esfera 49 vê a face branca contínua do chão ao telhado (az 25 a 57, el -25 a 30), e o modelo deixava um vão de 2,5 a 3,6 m por onde se via o céu
ocl(UE3,UE3+.2,VE0,UBS,0,ZDK)
for v0_,v1_ in ((.35,3.87),(4.25,6.74)):
    caixa(UE3-.005,UE3,v0_,v1_,1.12,2.33,(.08,.09,.11));caixa(UE3-.02,UE3,v0_-.04,v1_+.04,1.08,1.12,(.95,.95,.93));caixa(UE3-.02,UE3,v0_-.04,v1_+.04,2.33,2.37,(.95,.95,.93))
    grade('u',UE3,-1,v0_,v1_,1.12,2.33,int((v1_-v0_)/.13),col=(.05,.12,.2),d=.03)
    for k in range(int((v1_-v0_)/.32)):
        c_=v0_+.16+k*.32
        for z_ in (1.45,2.0):cil((UE3-.035,c_-.1,z_),(UE3-.035,c_+.1,z_),.008,(.05,.12,.2),3)
reg('parede_L_sul','parede leste da passagem, com janelas de grade decorada',[UE3,VE0,UBS],'**corrige u=−14 e 3 janelas:** com as bordas das janelas casadas nas esferas 17 e 22, a parede fica em u≈−14,7 e há **2** janelas, de v 0,5 a 4,2 e 4,62 a 7,4, de 1,12 a 2,33 m, com barra azul até 1,1 m (alturas iguais nas duas fotos nesse plano); a 3ª janela que eu tinha posto saía além do fim da parede e ficava flutuando, como o usuário viu; parede até o forro (3,2 m), antes até 2,5; desenho da grade decorada simplificado','medida')
# passagem a oeste entre as esferas 17 e 22: parede, portão de correr, pilar e nicho com claraboia (estavam abertos no modelo)
WP0,WJ,UJ=-4.3,-2.7,-19.45  # nicho: parede norte em v=-4,3 e recuo da parede oeste para u=-19,45 ao norte de v=-2,7 (topo da barra azul lido em 4 rumos na esfera 17)
ZNI=ZLP-ESL  # (laje de 0,09 m, patamar a 2,54: 2,45) 21/12/2026: **furo** — as paredes do nicho, o pilar e o poste paravam em 2,38 (a altura do patamar antigo, "forro = laje do patamar a 2,38 m") e a laje patamar_O_oeste (cel77) tem a face de baixo em ZLP − 0,2 ≈ 2,50: sobrava uma fenda de 11,5 cm para o céu acima delas (frestas_raios.py: 4 grupos, de 1 a 3 pontos de vista cada; 376 de 1 584 raios de teste saíam para o céu, 0 depois); a esfera 17 vê as paredes e o pilar chegando ao forro, sem fresta (a junção a el ≈ 14,8° no rumo −172, z ≈ 2,6, fonte única); sobem até a face de baixo da laje, sem entrar (no cel79 entravam 1 cm, e as pontas em u −20 e u −18,3 ficavam no plano das pontas da laje: empates.py, 5 raios de dentro e 1 da esfera 17; o topo encostado fica escondido entre a parede e a laje)
VPB=2.45;ZPE,ZTR=2.45,3.06;ZTT=ZTR+.05  # ZTT: topo da travessa, 1 cm acima da laje da passagem (3,00); no mesmo plano davam 202 raios de empate  # 22/12/2026: **corrige a mureta sobre a escada externa** (u −20, v −1,9 a 4,9), que não existe: a esfera 49 vê o terreno através do vidro desde a verga até abaixo de el −20.
# No plano u −20,06 três linhas dela saem horizontais (amplitude 6 a 10 cm em 3 a 5 rumos): verga 5,49, travessa marrom 2,96, peitoril marrom 2,05; montantes escuros em v 3,85, 2,66, 1,48 e 0,30 (passo 1,18 a 1,20).
# O peitoril fica em 2,45 e não em 2,05: a esfera 17, do térreo, vê a parede inteira até 2,39 em v −1,8 (borda do forro da escada); a diferença é da ligação de altura entre os pisos, em aberto. De v 2,2 a 4,9 o pilar e o portão lidos pela 22 vão a 2,9 e o vidro começa na travessa.
caixa(WEX,WOP,WJ,CS0,0,ZPE,CRC);caixa(WEX,WOP,WJ,LS,ZPE,ZDK,CRC);caixa(WEX,WOP,VPB,CS0,ZPE,ZDK,CRC);ocl(WEX,WOP,WJ,CS0,0,ZPE)
caixa(WOP,WOP+.006,WJ,VPB,0,.95,(.05,.3,.55));caixa(WOP,WOP+.005,WJ,VPB,.95,ZPE,(.93,.92,.88));caixa(WOP,WOP+.005,WJ,LS,ZPE,ZDK,(.93,.92,.88))
caixa(WOP,UJ-.15,WJ-.15,WJ,0,ZNI,(.95,.95,.94));caixa(UJ-.15,UJ,WP0,WJ,0,ZNI,CRC);caixa(UJ,UJ+.006,WP0,WJ-.15,0,.95,(.05,.3,.55));caixa(UJ-.15,UJ,WP0,WJ,ZNI,ZLP+.08,CRC);caixa(UJ-.15,-19.2,WP0-.15,WP0,ZNI,ZLP+.08,CRC);ocl(WOP,UJ-.15,WJ-.15,WJ,0,ZNI);ocl(UJ-.15,UJ,WP0,WJ,0,ZNI)  # etapa 3, parte 2: a parede branca ia até UJ e a quina (UJ−0,15 a UJ) era das duas, com as pontas no plano u=UJ (391 raios de empate)  # 22/12/2026: as paredes do nicho passam 17 cm da laje: pela faixa aberta de u −19,45 a −19,2 a 17 vê claridade (az −171 a −145, el 9 a 12), não céu; altura real não lida
caixa(WOP,WOP+.4,VPB,3.,0,ZDK,(.93,.86,.6));caixa(WOP,-19.21,2.72,3.3,0,.6,(.8,.74,.6));caixa(-19.21,-19.204,2.72,3.3,0,.6,PST)
caixa(WOP,WOP+.006,3.,3.33,.6,1.1,PST);caixa(WOP,WOP+.005,3.,3.33,1.1,ZDK,(.93,.86,.6))
caixa(WOP,WOP+.04,3.33,6.28,0,2.66,(.04,.22,.62));caixa(WOP,WOP+.005,3.33,VJG,2.66,ZDK,(.93,.86,.6))
for v_ in np.arange(3.39,6.24,.11):caixa(WOP+.04,WOP+.055,float(v_),float(v_)+.035,.02,2.64,(.03,.18,.52))
caixa(WOP+.04,WOP+.07,3.33,6.28,2.66,2.74,(.05,.15,.42))
caixa(UJ,-18.3,WP0-.15,WP0,0,ZNI,CRC);caixa(UJ,-18.3,WP0,WP0+.006,0,.95,(.05,.3,.55));ocl(UJ,-18.3,WP0-.15,WP0,0,ZNI)
caixa(-19.,-18.66,-3.32,-2.98,0,.95,(.05,.3,.55));caixa(-19.,-18.66,-3.32,-2.98,.95,ZNI,(.95,.95,.94));ocl(-19.,-18.66,-3.32,-2.98,0,ZNI)
cil((UJ-.05,WJ+.05,0),(UJ-.05,WJ+.05,ZNI),.05,(.95,.95,.94),8);caixa(UJ-.17,UJ+.07,WJ-.07,WJ+.17,0,.02,(.75,.75,.73))
laje('deck_passagem',WEX,-18.3,VDK,CS0,ZDK,ZDK+ELJ-.01,(.8,.8,.77),'corredor_O',0)  # **corrige** o começo em v=-2,38: sobre a escada externa não há laje (esferas 22 e 49 a veem aberta para cima); a laje flutuava acima da escada
chao(WEX,CSW,WJ,VJG,.004,AZP);chao(UJ,CSW,WP0,WJ,.004,AZP)
for u_,v_ in ((-19.15,-3.95),(-19.6,-2.3),(-19.7,-0.3)):cil((u_,v_,0),(u_,v_,.45),.2,(.93,.92,.88),12)
reg('passagem_O_parede','parede oeste da passagem entre as esferas 17 e 22',[WOP,WP0,CS0],'**estava aberta no modelo (furo visto pelo usuário):** a esfera 17 vê, a oeste, parede com barra azul até 0,95 m, no plano u=−20,0, o mesmo da parede do corredor (a base aparece em z≈0 na elevação retificada nesse plano); a esfera 22 vê no mesmo plano o portão azul de correr de v 3,36 a 6,57, até 2,6 m, e um pilar amarelo de v 2,2 a 2,8; o "painel azul em 5,3-6,6" que eu tinha posto era só a parte do portão dentro do corredor; o banco de pastilha começa em 6,6, ao lado do portão, e não atravessa o portão','medida')
reg('nicho_17','nicho a noroeste da esfera 17',[UJ,-18.3,WP0,WJ],'esfera 17, topo da barra azul (0,95 m) lido em 4 rumos: parede oeste em u=−20,0 até v=−2,7 (rumo −175) e recuada para −19,45 ao norte disso (rumos −150 e −147, canto em (−19,44; −4,31)); parede norte em v=−4,3 (rumo −120); poste metálico fino com chapa de base no recuo, a el −28°; pilar branco de base azul em (−18,83; −3,15), com 0,34 m, sob a borda do patamar, pela largura aparente de 7° e o topo a el 14°, o que dá cerca de 2,8 m de distância (±0,3); forro = laje do patamar a 2,38 m, já modelada; a luz forte na parede norte entra pelo lado, sem fresta modelada; 3 vasos por contato com o piso (±0,3 m)','medida')
reg('parede_O_corredor','parede oeste do corredor',[WO,CS0,CS1],'**deixa de ser foto.** 22/12/2026: a face fica em u −19,5, e não −19,99 (tampo da mureta em 26, 28, 32 e 38), e as peças foram relidas nesse plano; de 6,6 a 17,15, pastilhas azuis e brancas até 1,10 m e pintura amarela acima; de 17,15 ao fim, azulejo branco de cerca de 0,19 × 0,19 m (autocorrelação nas esferas 26, 28, 32 e 38; as juntas não foram desenhadas, porque a fase não foi medida e juntas fora de lugar pioram a conferência); 8 pilaretes; mural azul com moldura de madeira, 2,40 m de largura, z 1,25 a 2,38 em v 29,8 a 32,2 (28, 31 e 32); 4 placas de saída, ilegíveis; o trecho escuro de 21 a 25,6 é sombra, não material diferente (esfera 28 de perto)','medida')
# forro do corredor: chapa (sem nervuras desenhadas), vigas transversais medidas e faixa translúcida junto à parede oeste
# **cor medida em 08/12/2026 (etapa 2):** a chapa e a laje do corredor de cima, que até então dividiam o plano z 3,2 (363 847 raios
# de empate), são uma laje física só nas fotos (chapa ondulada com vigas transversais e faixa translúcida). Medianas da foto nos raios
# que atingem z 3,2 sobre o corredor (cor_plano): 26 (0,62; 0,62; 0,56), 28 (0,56; 0,55; 0,48), 32 (0,67; 0,64; 0,55), 38 (0,72; 0,68;
# 0,57); a 22 dá (0,70; 0,53; 0,40), puxada para o quente pela luz da passagem, e fica fora. DECK = mediana das quatro. A chapa
# (prioridade 0) cede à laje do corredor de cima (prioridade 1), que leva a mesma cor na face de baixo
DECK=(.65,.63,.56)
UFT=-18.7;TRL=[(5.3,PLO[0]),(PLO[1],PLO[2]),(PLO[3],PLO[4]),(PLO[5],PLO[6])]  # 22/12/2026: claraboia num vão de pilares sim, outro não; borda interna em u −18,70 (22), −18,60 (26), −18,55 (28), −18,57 (32) e −18,63 (38)
CSF=52.02 if geo.FUNDO_NOVO else CS1  # 27/12/2026: no último vão do corredor não há laje nem telhado (38: céu acima da grade deitada, depois da viga de v 51,95; foto aérea de 2016). Aparece por fora: só com geo.FUNDO_NOVO
laje('deck_corredor_O',UFT,CSE+.15,VDK,CSF,ZDK,ZDK+ELJ-.01,DECK,'corredor_O',0)
vv_=[x for ab in TRL for x in ab][1:]+[CSF]
for a_,b_ in zip(vv_[::2],vv_[1::2]):laje(f'deck_corredor_O_faixa_{a_:g}',WO-.15,UFT,a_,b_,ZDK,ZDK+ELJ-.01,DECK,'corredor_O',0)
reg('forro_corredor_cor','cor da chapa e da laje do corredor oeste, vistas de baixo',list(DECK),'medianas da foto nos raios que atingem z 3,2 sobre o corredor (cor_plano, 08/12/2026): esferas 26 (0,62; 0,62; 0,56), 28 (0,56; 0,55; 0,48), 32 (0,67; 0,64; 0,55) e 38 (0,72; 0,68; 0,57); mediana das quatro; a 22 (0,70; 0,53; 0,40), quente pela luz da passagem, fica fora; substitui (0,8; 0,8; 0,77) suposta e o cinza do teto, que dividiam o plano (z-fighting)','medida')
# 22/12/2026: **fresta** — o vidro da claraboia fica em 2,95 e a parede oeste terminava em 2,90: linha de céu de 5 cm sobre a parede (frestas_raios.py, v 6,6 e 6,25). A parede sobe até o vidro nos vãos dele
caixa(WEX,WOP,CS0,VJG,ZDK,ZDK+.05,CRC);caixa(WEX,WO-.15,VJG,VJG+.15,ZDK,ZDK+.05,CRC)
for a_,b_ in TRL:caixa(WO-.15,WO,max(a_,VJG),b_,ZDK,ZDK+.05,CRC)
for a_,b_,u_ in [(CS0,VJG,WEX)]+[(max(a,VJG),b,WO-.15) for a,b in TRL]:GL.append(((u_,a_,ZDK+.05),(UFT,a_,ZDK+.05),(UFT,b_,ZDK+.05),(u_,b_,ZDK+.05)))
# 22/12/2026: vigas refeitas com a altura certa: posições pela razão topo/base em cada esfera (vigas.py, rascunho), 1,4 a 1,8 m entre elas; onde duas esferas veem a mesma viga, média (diferem 0,2 a 0,7 m longe da câmera)
VIG_C=[3.7,5.3,6.9,8.5,10.07,11.83,13.65,18.05,19.6,21.13,22.63,27.36,28.94,30.45,32.0,33.58,35.14,36.68,46.25,47.65,49.05,50.43,51.92]  # 22/12/2026: levadas às poses novas com a altura do forro sobre a câmera; caem nos pilares (8,5; 21,13; 27,36; 33,55). 27/12/2026: 44,79 a 51,92 relidas na planta do teto da 38 com a pose nova (passo de 1,4 m; estavam até 0,25 m a norte; a de 44,79 era estimada em 44,30), 30,45 a 38,13 na média entre a 28 e a 32
VIG_E=[14.95,16.5,24.2,25.8,38.13,39.6,41.3,43.05,44.79]  # relidas na planta do forro a z 2,9, levadas à face de baixo (26, 28, 32 e 38 nas poses novas): 30,70 (28) e 30,68 (32), 32,17 (28) e 32,27 (32); há uma viga em cada pilar e três no meio de cada vão; VIG_E: nos trechos sem leitura próxima, passo uniforme (estimadas)
for v_ in VIG_C+VIG_E:caixa_px(WOP if v_<VJG else -19.43,CSE+.15,v_-.075,v_+.075,ZVG if v_<VAZ else ZVC,ZDK,(.93,.91,.84))  # 10/12/2026: começam na face de dentro da parede oeste (CSW−0,85), não na de fora (2 060 raios de empate em u −20,15); etapa 3, parte 2: cedem o volume das paredes compartilhadas (iam até a face de fora, CSE+0,15)
for a_,b_ in ((VJG,VAZ),(VAZ,CSF)):caixa(WO,-19.43,a_,b_,ZVO_,ZDK,(.93,.88,.76))
for a_,b_,z_ in ((UBS,VAZ,ZVG),(VAZ,CSF,ZVC)):caixa(CSE-.15,CSE,a_,b_,z_,ZDK,(.93,.91,.84))  # 27/12/2026: com NIVEL_SUL as vigas do corredor ficam a 2,84 m do piso dele (medido: 2,88; a 2,88 a 28, a 32 e a 38 pioram) e são partidas no degrau; viga longitudinal junto à parede leste, da mesma altura das transversais, e a da parede oeste, da parede a u −19,28 (26 e 28), −19,22 (32); a leste a borda sai em u −15,05 (26), −14,93 (28 e 32): 0,15 de saliência
reg('forro_corredor','forro do corredor: chapa, vigas e faixa translúcida',[CSW,CSE,CS0,CS1],'**corrige vigas a cada 3,2 m, de 2,75 m:** 17 vigas lidas em planta à altura da face de baixo, logo acima de cada esfera do corredor (22, 26, 28, 32, 38), onde o raio é quase vertical: v 7,1, 8,95, 10,75, 12,9, 17,3, 19, 20,8, 25,95, 27,7, 29,3, 30,6, 32,2, 33,85, 35,6, 47, 48,8, 50,3, com largura de cerca de 0,15 m e espaçamento de 1,6 a 1,85 m; 9 vigas **estimadas** nos trechos sem leitura, em espaçamento uniforme; face de baixo a 2,95 m pelo estéreo 28 × 32 (2,92 a 2,97) e 26 × 28; chapa ondulada com nervuras ao longo do corredor (direção conferida na planta: perfil periódico só ao longo de u, 0,36 a 0,375 m entre nervuras se a chapa estiver a 3,2 m); **as nervuras não foram desenhadas**: com a fase desconhecida e a altura incerta, elas pioram a conferência da esfera 38 de 0,74° para 1,03°; faixa translúcida de cerca de 1,1 m junto à parede oeste, em v 14,6-20,4, 26,5-33,4 e 41,3-44, pelo brilho nas 5 esferas; o mesmo estéreo põe a chapa a cerca de 3,36 m, acima dos 3,2 do modelo, sem mudança nesta rodada (ver altura entre andares)','medida')
# 27/12/2026: fundo refeito na elevação da 38 no plano v 53,18 (o pé da parede e do portão cai em z 0 ali; antes 53,00 e o portão 0,4 m a oeste)
AZG=(.0,.33,.72);caixa(WO,-18.14,CS1,CS1+.1,0,ZDK,(.9,.9,.89));caixa(-14.62,CSE+.155,CS1,CS1+.1,0,ZDK,BTR);caixa(-18.14,-14.62,CS1,CS1+.1,2.66,ZDK,(.9,.9,.89));caixa(WO,-18.14,CS1-.004,CS1,0,.22,(.62,.61,.54))
for a_,b_ in ((-18.14,-18.01),(-14.75,-14.62)):caixa(a_,b_,CS1-.03,CS1+.1,0,2.66,(.0,.26,.62))
caixa(-18.01,-14.75,CS1+.02,CS1+.08,.04,2.6,AZG);caixa(-18.01,-14.75,CS1,CS1+.1,2.6,2.66,(.0,.26,.62));solo_cx(-18.14,-14.62,CS1-.001,CS1+.1,-.001,.005,(.6,.58,.5),'soleira_portao_S')
for k in range(17):u_=-17.86+.182*k;caixa(u_-.012,u_+.012,CS1+.008,CS1+.02,.1,2.52,(.0,.22,.55))
for v_ in (52.68,52.9):cil((WO+.17,v_,.05),(WO+.17,v_,2.78),.055,(.88,.86,.78),8)
for a_,c_,b_,d_ in ((-16.68,49.95,-16.15,50.45),(-18.07,51.33,-17.55,51.82),(-16.7,51.36,-16.15,51.92)):solo('tampa_corredor',(a_,b_,c_,d_),.008,(.2,.3,.4),1)
if geo.FUNDO_NOVO:
    for v_ in (52.35,53.16):caixa(WO,CSE,v_-.03,v_+.03,2.78,2.84,(.45,.47,.5))
    for k in range(29):u_=WO+.1+.17*k;cil((u_,52.35,2.81),(u_,53.16,2.81),.01,(.75,.76,.78),4)
reg('corredor_S','corredor do portão até a quadra',[[CSW,CS0],[CSE,CS1]],'**conferido a pedido do usuário:** o tour liga 15-17-22-26-28-32-31-30-29, e a esfera 31 mostra a abertura para a quadra. Largura de 4,30 m por rodapé em 3 fotos (na ponta sul, esfera 38, 4,77 m). Parede leste modelada, com vãos reais','medida')
CVI,UCI,ZCI=(.72,.09,.08),-15.19,2.752
cil((UCI,31.12,ZCI),(UCI,CS1-.02,ZCI),.028,CVI,8);cil((UCI,31.12,ZCI),(UCI,31.12,2.57),.028,CVI,8);cil((UCI,31.12,2.57),(-7.81,31.12,2.57),.03,CVI,8);cil((-14.99,31.12,2.57),(-14.99,31.12,ZVG),.026,CVI,8);cil((-7.81,31.12,2.57),(-7.81,31.12,ZDK),.03,CVI,8)  # dobra na quina da alcova e corre pela parede norte dela (31 e 32) até a prumada junto ao portão da quadra
for v_ in np.arange(33.,53.,2.45):caixa(UCI-.012,UCI+.012,float(v_)-.012,float(v_)+.012,ZCI+.03,ZVG+.0,(.15,.15,.16))
reg('cano_incendio_corredor','cano vermelho de incêndio do corredor',[UCI,31.06,CS1,ZCI],'**faltava (27/12/2026):** corre pelo corredor, do canto da alcova à parede do fundo. A 38 e a 32 o veem de distâncias diferentes, e as duas linhas de visada se cruzam em u −15,09 a −15,21 e z 2,74 a 2,84; fica logo abaixo das vigas transversais, como na foto. Na alcova ele segue até o hidrante: rodada própria','medida')
reg('fim_corredor','fim do corredor, portão azul',[CS1,-18.14,-14.62],'**27/12/2026: v 53,00 → 53,34.** Com a pose nova da 38 o pé do portão sai em 53,4 e o do muro em 53,35 a 53,39: ele fica na face de fora do muro cuja face de dentro o pátio coberto dá em 53,18; portão de 3,52 m com os montantes, encostado no canto leste, até 2,66 m; 17 nervuras; duas descidas de água no canto oeste; três tampas de inspeção no piso. No último vão a 38 vê céu e uma grade deitada, e o modelo tem laje: ver geo.FUNDO_NOVO. Antes: a largura de 3,3 m do portão na esfera 38 dá distâncias de 21, 19 e 22 m nas esferas 28, 32 e 26: v=49 a 52; adotado 53 porque a porta para o pátio coberto, vista da esfera 37, tem de cair dentro dele (norte em 50, foto aérea e rodapé); **corrige** 46,4 e 51,5; ±1,5 m','medida')
reg('banco_S','banco contínuo a oeste do corredor',[WO,CSW],'mureta de azulejo com 0,38 m de altura e 0,34 a 0,385 de fundo (26, 28, 32 e 38), até v 48,65 (38, pose de 27/12/2026); ao norte de v 17,15 (26: 17,17; 22: 16,05 na posição atual dela) é de pastilha, com 0,50 m de altura (22 e 26) e 0,39 a 0,46 de fundo, desenhada com o mesmo fundo da outra','medida')
ZTS=2.99  # 22/12/2026: forro das salas a 3,00 a 3,09 pela 25 e pela 27 (câmera a 1,865); 2,99 é o que cabe sob o piso de cima (3,09, com o forro de 8 cm)
def sala_mod(nome,u1,v0,v1,cor_t,ev,forro=True,sul=True,norte=True,zf=2.63):
    "sala com paredes modeladas, sem foto: casca, piso, forro e rodapé preto; os elementos de cada parede vêm depois"
    u0=CSE+.15;zt=ZTS;pisoq('granilite',u0,u1,v0,v1,.005);caixa(u0,u1,v0,v1,zt,zt+.08,cor_t)
    caixa(u1,u1+.15,v0,v1,0,zt,BTR);ocl(u1,u1+.15,v0,v1,0,zt)
    if norte:caixa(u0,u1+.15,v0-.15,v0,0,zt,BTR);ocl(u0,u1,v0-.15,v0,0,zt)
    if sul:caixa(u0,u1+.15,v1,v1+.15,0,zt,BTR);ocl(u0,u1,v1,v1+.15,0,zt)  # sul=False: a parede sul é a da peça vizinha (sala rosa e alcova)
    for a_ in ((u0,u1,v0,v0+.012),(u0,u1,v1-.012,v1),(u1-.012,u1,v0,v1)):caixa(*a_,0,.08,(.05,.05,.06))
    for a_ in ((u0,u1,v0,v0+.012),(u0,u1,v1-.012,v1)):caixa(a_[0],a_[1],a_[2],a_[3],zf,zt,cor_t)
    reg(nome,'sala',[u0,u1,v0,v1],ev,'medida')
    return u0
def ripas(eixo,c,sg,a0,a1,z0,z1,col=(.72,.5,.28)):
    "painel de ripas de madeira, ripas verticais de 4 cm a cada 6 cm"
    if eixo=='u':caixa(min(c,c+sg*.015),max(c,c+sg*.015),a0,a1,z0,z1,tuple(np.array(col)*.75))
    else:caixa(a0,a1,min(c,c+sg*.015),max(c,c+sg*.015),z0,z1,tuple(np.array(col)*.75))
    for x_ in np.arange(a0+.03,a1-.02,.06):
        x_=float(x_)
        if eixo=='u':caixa(min(c+sg*.015,c+sg*.035),max(c+sg*.015,c+sg*.035),x_-.02,x_+.02,z0,z1,col)
        else:caixa(x_-.02,x_+.02,min(c+sg*.015,c+sg*.035),max(c+sg*.015,c+sg*.035),z0,z1,col)
def mesa_p(u_,v_,a_,b_,z_=.75):
    caixa(u_-a_/2,u_+a_/2,v_-b_/2,v_+b_/2,z_-.03,z_,(.86,.86,.84))
    for s1,s2 in ((-1,-1),(1,-1),(-1,1),(1,1)):caixa(u_+s1*(a_/2-.05)-.02,u_+s1*(a_/2-.05)+.02,v_+s2*(b_/2-.05)-.02,v_+s2*(b_/2-.05)+.02,0,z_-.03,(.75,.75,.73))
def cad_azul(u_,v_,sg=1):
    caixa(u_-.22,u_+.22,v_-.22,v_+.22,.44,.48,(.1,.15,.6));caixa(u_-.22,u_+.22,*sorted((v_+sg*.18,v_+sg*.22)),.48,.85,(.1,.15,.6))
    for s1,s2 in ((-1,-1),(1,-1),(-1,1),(1,1)):cil((u_+s1*.19,v_+s2*.19,0),(u_+s1*.19,v_+s2*.19,.44),.01,(.15,.15,.17),4)
# sala laranja (esfera 25): elevações retificadas nas 4 paredes
# 22/12/2026 (cel144): **sala refeita com a 25 a 1,865 m.** Pose por ressecção em alvos do corredor (pilares do recuo, vigas de 18,05 e 19,6, porta, janela, pé do banco): (−11,16; 20,665), rumo 83,17; as juntas
# do piso dão 83,05 por conta própria. Com ela a sala mede 6,79 × 7,11 m: a parede leste cai em −7,59, a 0,19 m da face do ginásio (−7,4, de outras esferas), e a sul em 23,97, na borda da janela lida do corredor.
UIS=-14.38;SL_U1,SL_V0,SL_V1=-7.59,16.86,23.97;PRE=(.06,.06,.07);LAR=(.86,.6,.24);NOG=(.72,.52,.3);BRP=(.97,.97,.96)
u0_=sala_mod('sala_laranja',SL_U1,SL_V0,SL_V1,LAR,'esfera 25 (câmera a 1,865 m, ressecção de 22/12/2026): 6,79 × 7,11 m pela planta retificada do piso; paredes modeladas, elementos medidos nas elevações das 4 paredes; forro plano a 3,00 a 3,09, com a viga e o rebaixo da copa',norte=False)
JNL=(-14.2,-12.73,.51,2.47)  # vidro norte: por ele a 25 vê os dois pilares do recuo, o degrau e o portão azul. Antes era um painel cego
for q_ in ((u0_,JNL[0],0,ZTS),(JNL[1],SL_U1+.15,0,ZTS),(JNL[0],JNL[1],0,JNL[2]),(JNL[0],JNL[1],JNL[3],ZTS)):caixa(*q_[:2],16.58,SL_V0,*q_[2:],BTR);ocl(*q_[:2],16.58,SL_V0,*q_[2:])
caixilho('v',16.58,1,*JNL,1,.05,(.95,.95,.94),d=.08);caixa(JNL[0],JNL[1],SL_V0-.1,SL_V0+.03,JNL[2]-.03,JNL[2]+.012,(.2,.18,.16))
def grossa(*T):
    "a parede do corredor é mais grossa ao sul da copa: 0,35 m (0,15 na copa)"
    for q_ in T:caixa(CSE+.15,UIS,*q_[:4],q_[4] if len(q_)>4 else BTR)
grossa((17.87,V_N[0],0,ZTS),(V_N[0],20.73,2.47,ZTS),(20.73,J1_[0],0,ZTS),(J1_[0],J1_[1],0,J1_[2]),(J1_[0],J1_[1],J1_[3],ZTS))
for a_,b_ in ((17.87,V_N[0]),(20.73,SL_V1)):caixa(UIS,UIS+.012,a_,b_,0,.08,(.05,.05,.06))
caixa(CSE+.15,CSE+.162,SL_V0,17.87,0,.08,(.05,.05,.06))
# copa: pilar preto solto, parede preta fina até a parede norte, armário da pia encostado nela (portas para oeste) e nicho fechado por ripas de leste a oeste; rebaixo do forro sobre tudo
PIL=(-9.75,-9.29,17.86,18.69)
caixa(*PIL,0,ZTS,PRE);caixa(-9.6,-9.29,SL_V0,PIL[2],0,2.63,PRE)
caixa(-10.24,-9.75,SL_V0,18.01,.4,.85,NOG);caixa(-10.26,-9.75,SL_V0,18.03,.85,.9,(.05,.05,.06));caixa(-9.75,-9.6,SL_V0,PIL[2],.4,.9,(.05,.05,.06))
caixa_menos(u0_,SL_U1,SL_V0,18.48,2.63,ZTS,LAR,(*PIL,2.63,ZTS),(-7.94,SL_U1,18.45,18.48,2.63,ZTS))
ripas('v',18.43,1,PIL[1],-7.94,0,2.63);caixa(-7.945,-7.94,18.43,18.45,0,2.63,(.54,.375,.21));caixa(-7.94,SL_U1,18.45,18.73,0,ZTS,PRE)  # pilastra: é onde chega a parede norte do ginásio (v 18,5 a 18,7)
caixa(SL_U1-.012,SL_U1,18.73,SL_V1,0,ZTS,PRE)
caixa(UIS,SL_U1-.012,20.99,21.48,2.63,ZTS,LAR)  # viga, no eixo do pilar 21,1 do corredor
for a_,b_,v_ in ((-12.93,-11.73,19.95),(-10.27,-9.05,19.95),(-13.05,-11.85,22.57),(-10.35,-9.11,22.57)):caixa(a_,b_,v_-.06,v_+.06,ZTS-.06,ZTS,(1.,1.,.98))
for u_ in (-14.02,-13.05,-12.06,-11.09,-10.12):caixa(u_-.05,u_+.05,17.13,17.23,2.62,2.63,(1.,1.,.95))  # luzes do rebaixo (25)
caixa(-13.25,-10.26,SL_V1-.03,SL_V1,.91,2.12,BRP);ripas('v',SL_V1,-1,-10.26,-8.46,.91,2.12);caixa(-9.93,-8.5,SL_V1-.15,SL_V1-.035,1.3,2.05,(.04,.04,.05))
caixa(-11.5,-10.53,SL_V1-.2,SL_V1,2.54,2.89,BRP);cil((-13.05,SL_V1-.02,2.53),(-13.05,SL_V1-.3,2.53),.03,(.15,.15,.16),6);cil((-13.05,SL_V1-.3,2.53),(-13.05,SL_V1-.33,2.53),.34,(.2,.2,.22),12)
cil((-14.2,21.07,0),(-14.2,21.07,.3),.13,(.04,.04,.05),10)
for u_ in (-13.35,-12.5):mesa_p(u_,17.95,.6,.4);cad_azul(u_+.08,17.5,-1)
mesa_p(-8.8,23.12,.6,1.3)
reg('sala_laranja_pecas','paredes e móveis da sala laranja',['N','L','S','O'],'esfera 25, elevações a 150 px/m com a pose da ressecção (22/12/2026). Norte: vidro de 1,47 m (−14,20 a −12,73; z 0,51 a 2,47), parede creme, copa. Copa: pilar preto (−9,75 a −9,29; v 17,86 a 18,69), armário de 0,47 × 1,15 m com tampo preto a 0,90 m encostado na parede preta, nicho fechado por ripas em v 18,45 (**o modelo tinha as ripas na parede leste**), rebaixo do forro a 2,63 até v 18,48. Leste: parede preta até o forro. Sul: quadro branco −13,25 a −10,26 (0,91 a 2,12), ripas −10,26 a −8,46, TV, ar-condicionado em −11,50 a −10,53 e ventilador em −13,05. Viga de v 20,99 a 21,48 com fundo a 2,63; 4 luminárias. Carteiras, lixeira e mesa do professor pela planta (±0,2 m)','medida')
# sala rosa (esfera 27)
# 22/12/2026 (cel144): refeita com a 27 em (−11,144; 27,93), rumo 84,3, a 1,865 m: 6,81 × 6,50 m, a largura da laranja; de dentro, janela 24,63 a 26,98 e porta 28,23 a 29,50, contra 24,57 a 26,92 e 28,21 a 29,51 pelo corredor
SR_U1,SR_V0,SR_V1=-7.59,24.32,30.85;RS_=(.78,.45,.72);ZSR=2.62
u0_=sala_mod('sala_rosa',SR_U1,SR_V0,SR_V1,RS_,'esfera 27 (câmera a 1,865 m, 22/12/2026): 6,81 × 6,50 m pela planta retificada do piso; paredes modeladas, elementos medidos nas elevações das 4 paredes',sul=False,zf=2.55)
grossa((SR_V0,J2_[0],0,2.63),(J2_[0],J2_[1],0,J2_[2]),(J2_[0],J2_[1],J2_[3],2.63),(J2_[1],28.21,0,2.63),(28.21,30.16,2.47,2.63),(30.16,SR_V1,0,2.63),(SR_V0,SR_V1,2.63,ZTS,RS_))
for a_,b_ in ((SR_V0,28.21),(30.16,SR_V1)):caixa(UIS,UIS+.012,a_,b_,0,.08,(.05,.05,.06))
caixa(-8.97,SR_U1,SR_V0,SR_V1,ZSR,ZTS,RS_);caixa(UIS,-8.97,27.02,27.52,ZSR,ZTS,RS_)
reg('sala_rosa_forro','forro da sala rosa',[UIS,SR_U1,SR_V0,SR_V1],'esfera 27, planta do forro e elevações (22/12/2026): viga de v 27,02 a 27,52 e rebaixo junto à parede leste, de u −8,97 até ela, os dois com fundo a 2,62; o resto é plano a 3,00 a 3,06. **Corrige** a sanca nos quatro lados, que era o melhor ajuste de um perfil de custo plano e estava marcada como estimada: a planta mostra só a do leste','medida')
for a_,b_,v_ in ((-13.41,-12.12,25.56),(-11.37,-10.15,25.56),(-13.48,-12.17,29.04),(-11.44,-10.16,29.04)):caixa(a_,b_,v_-.06,v_+.06,ZTS-.06,ZTS,(1.,1.,.98))
for v_ in (25.68,29.11):caixa(-8.32,-8.12,v_-.1,v_+.1,ZSR-.01,ZSR,(1.,1.,.98))
ripas('v',SR_V0,1,UIS,SR_U1-.012,.12,2.55);caixa(UIS,SR_U1-.012,SR_V0+.012,SR_V0+.05,.08,.12,(.72,.5,.28))
for u_ in (-13.2,-12.24,-9.81,-8.88):caixa(u_-.06,u_+.06,SR_V0+.035,SR_V0+.12,1.48,1.61,(.12,.12,.13));caixa(u_-.03,u_+.03,SR_V0+.12,SR_V0+.125,1.51,1.58,(1.,.8,.4))
caixa(-11.47,-10.54,SR_V0,SR_V0+.2,2.5,2.82,(.97,.97,.96))
caixa(SR_U1-.012,SR_U1,SR_V0,SR_V1,0,ZSR,(.06,.06,.07))
for a_,b_ in ((24.67,27.01),(28.05,30.38)):
    caixa(SR_U1-.02,SR_U1,a_,b_,2.09,2.58,(.95,.95,.94));GL.append(((SR_U1-.025,a_+.03,2.12),(SR_U1-.025,b_-.03,2.12),(SR_U1-.025,b_-.03,2.55),(SR_U1-.025,a_+.03,2.55)))
    for v_ in np.arange(a_+.1,b_-.05,.19):caixa(SR_U1-.04,SR_U1-.025,float(v_)-.01,float(v_)+.01,2.12,2.55,(.15,.15,.18))
caixa(-13.45,-10.38,SR_V1-.03,SR_V1,.86,2.1,(.97,.97,.96));caixa(-13.42,-8.51,SR_V1-.15,SR_V1,2.15,2.22,(.72,.5,.28));caixa(-10.1,-8.7,SR_V1-.12,SR_V1-.035,1.31,2.05,(.04,.04,.05))
caixa(-8.99,SR_U1-.012,SR_V1-.014,SR_V1,.08,ZSR,(.78,.45,.72))
cil((-12.9,SR_V1-.02,2.6),(-12.9,SR_V1-.3,2.6),.03,(.15,.15,.16),6);cil((-12.9,SR_V1-.3,2.6),(-12.9,SR_V1-.33,2.6),.34,(.2,.2,.22),12)
mesa_p(-9.,29.88,.6,1.2);mesa_p(-8.15,25.12,.6,.4);cad_azul(-8.05,24.68,-1);cil((-11.62,30.68,0),(-11.62,30.68,.3),.13,(.04,.04,.05),10)
reg('sala_rosa_pecas','paredes e móveis da sala rosa',['N','L','S','O'],'esfera 27, elevações a 150 px/m com a pose de 22/12/2026. Norte: ripas em toda a largura, 0,12 a 2,55 m, 4 arandelas a 1,55 m, ar-condicionado em −11,47 a −10,54. Leste: parede preta e 2 janelas altas com barras, v 24,67 a 27,01 e 28,05 a 30,38, z 2,09 a 2,58. São as mesmas que o ginásio mostra em 24,92 a 27,25 e 28,16 a 30,49, z 1,89 a 2,44: conferem na largura (2,34 e 2,33 m) e ficam 0,11 a 0,25 m em v e 0,14 a 0,20 em z fora, o que ainda não foi conciliado. Sul: quadro −13,45 a −10,38, prateleira a 2,2 m, TV, trecho rosa de −8,99 ao canto. Móveis pela planta (±0,2 m). **Resolve a pendência** do vão da porta que não batia com o corredor','medida')
LV0G=41.8  # face norte do volume a sudoeste da quadra: vinha da parede do laboratório antigo; o exterior não muda (27/12/2026)
# alcova com mesas, diante da quadra
# 27/12/2026: **refeita** com as poses novas da 31, 32 e 33 (alcova_conjunto.py). O piso da alcova, do corredorzinho e do laboratório fica 0,14 m acima do corredor grande, com rampinha de granilite rosado (32) e degrau para a quadra (30)
ZALC=.14;AV0,AV1,AUO,AUE=31.05,36.02,CSE+.16,-7.32;ZVA=2.63;GRR=(.60,.50,.43);RDG=(.5,.47,.42);ZFA=ZTS
for a_,b_ in ((AV0-.06,AV0),(AV1,AV1+.06)):caixa(-7.6,-7.4,a_,b_,-.04,0,(.93,.91,.83));caixa(-7.4,-7.3,a_,b_,-.04,-.002,(.93,.91,.83))  # 27/12/2026: pé das paredes ao lado da faixa de granito, que desce até 2,5 cm (frestas de até 2,7 cm na 31)
for a_,b_,c_,d_ in ((-15.70,CSE,30.77,36.23),(CSE,AUO,AV0,AV1)):  # rampa: de u −15,70 (z 0) a −14,57 (z 0,14)
    f_=lambda u_:.006+(ZALC-.006)*(u_+15.70)/(AUO+15.70)
    quad((a_,c_,f_(a_)),(b_,c_,f_(b_)),(b_,d_,f_(b_)),(a_,d_,f_(a_)),GRR)
for v_,s_ in ((30.77,1),(36.23,-1)):
    T_=[(-15.70,v_,0),(CSE,v_,0),(CSE,v_,ZALC*.86)];tri(T_ if s_>0 else T_[::-1],GRR)
pisoq('granilite',AUO,AUE,AV0,AV1,ZALC);quad((AUE,AV0,0),(AUE,AV1,0),(AUE,AV1,ZALC),(AUE,AV0,ZALC),(.42,.38,.33))
for v_,s_ in ((AV0+.001,1),(AV1-.001,-1)):  # testas da faixa de granito, 1 mm para dentro da zona de nível; o topo acompanha os 2,5 cm que ela vence
    Q_=[(-7.5,v_,0),(AUE,v_,0),(AUE,v_,ZALC),(-7.5,v_,ZALC+.0167)];quad(*(Q_ if s_>0 else Q_[::-1]),(.42,.38,.33))
CNW,CNE,CN0,CN1=-9.10,-7.87,AV1+.15,42.65
caixa(CSE+.15,-7.5,30.85,AV0,0,ZDK,BTR);parede_x(CSE+.15,CNW,AV1,CN0,0,ZDK,BTR,'alcova_quadra','v',-1);caixa(CNW,CNE,AV1,CN0,2.68,ZDK,BTR)
laje('forro_alcova',CSE,-7.76,AV0,AV1,ZDK,ZDK+ELJ-.01,(.62,.6,.57),'alcova_quadra',0);reg('forro_alcova_cor','cor do forro da alcova',[.62,.6,.57],'a leitura de 08/12/2026 dava (0,53; 0,51; 0,47) na 31, na sombra da viga; relida a 0,62 no trecho entre as lâmpadas','estimada')
for q_ in ((AUO,-7.5,AV0,AV0+.012),(AUO,CNW,AV1-.012,AV1)):caixa(*q_,ZALC,ZALC+.1,RDG)
# vigas: a de leste a oeste e a curta, que chega à parede norte logo acima do cano (31: fundo a 2,63 m nas duas)
caixa(CSE+.15,-7.76,32.2,32.49,ZVA,ZDK,BTR);caixa(-9.21,-9.02,AV0,32.2,ZVA,ZDK,BTR)
# trilho no piso, viga-trilho azul e folha do portão recolhida no corredorzinho (31 e 33: v 35,97 a 38,07)
for u_ in (-7.90,-7.835):caixa(u_-.012,u_+.012,AV0,38.1 if u_<-7.87 else AV1,ZALC,ZALC+.004,(.16,.14,.12))
caixa(-7.96,-7.88,AV0+.1,38.12,2.48,2.60,(.03,.17,.45));caixa(-7.965,-7.96,AV0+.1,38.12,2.525,2.54,(.02,.08,.25));caixa(-7.945,-7.885,35.97,38.07,ZALC+.03,2.48,(.03,.17,.52))
for v_ in (32.31,33.3,34.75):caixa(-7.96,-7.76,v_-.03,v_+.03,2.60,2.69,(.03,.17,.45))
caixa(-7.835,-7.79,AV0,AV0+.03,ZALC,2.52,(.03,.12,.42))  # batente azul na parede norte (31)
for k in range(18):v_=36.03+.1165*k;caixa(-7.955,-7.945,v_-.012,v_+.012,ZALC+.05,2.46,(.02,.13,.42))
caixa(-7.96,-7.945,35.97,38.07,1.43,1.46,(.55,.6,.68))
# mesas cobertas com capa preta, compridas de norte a sul: pés pela 31 e pela 32 (concordam em u a 0,02; em v a 0,15 m)
for u_ in (-9.98,-12.17,-13.84):
    caixa(u_-.43,u_+.43,34.42,35.95,.42,1.03,(.13,.13,.15))
    for du in (-.33,.33):
        for v_ in (34.55,35.82):caixa(u_+du-.05,u_+du+.05,v_-.05,v_+.05,ZALC,.42,(.8,.48,.2))
# bebedouros, lixeira e marca de piso do hidrante
INX=(.66,.65,.62);INE=(.45,.44,.41)
caixa(-10.72,-9.99,31.12,31.60,ZALC+.06,1.40,INX);caixa(-10.76,-9.95,AV0,31.66,1.40,1.43,(.75,.74,.71));caixa(-10.70,-10.01,31.60,31.80,.66,.70,INE);caixa(-9.99,-9.96,31.12,31.55,ZALC+.06,1.38,(.08,.08,.09))
for u_ in (-10.55,-10.35,-10.15):cil((u_,31.60,.93),(u_,31.67,.93),.014,(.8,.8,.8),6);cil((u_,31.67,.94),(u_,31.67,.88),.012,(.8,.8,.8),6)
for u_ in (-10.68,-10.03):
    for v_ in (31.16,31.56):caixa(u_-.02,u_+.02,v_-.02,v_+.02,ZALC,ZALC+.06,(.1,.1,.1))
caixa(-9.88,-9.57,31.18,31.55,ZALC+.04,1.17,INX);caixa(-9.88,-9.57,31.18,31.55,1.17,1.19,(.75,.74,.71));caixa(-9.57,-9.24,31.2,31.52,.68,.90,INX);caixa(-9.54,-9.27,31.23,31.49,.90,.905,INE);cil((-9.62,31.3,1.19),(-9.62,31.3,1.27),.012,(.8,.8,.8),6)
caixa(-12.2,-11.84,31.15,31.5,ZALC,.82,(.03,.42,.34));caixa(-12.21,-11.83,31.14,31.51,.80,.86,(.55,.72,.66))
caixa(-11.73,-10.87,31.17,32.03,ZALC,ZALC+.006,(.86,.6,.14));caixa(-11.6,-11.,31.3,31.9,ZALC+.006,ZALC+.012,(.74,.17,.1))
# hidrante, cano, extintor, sirene, acionador (triangulados entre a 31 e a 32)
VMI=(.72,.07,.08);UDC,VDC=-11.6,AV0+.07
caixa(-11.64,-11.04,AV0,AV0+.15,.95,1.87,VMI);caixa(-11.62,-11.06,AV0+.15,AV0+.154,.97,1.85,(.66,.05,.06));_H=(-11.33,AV0+.158,1.56)
for (a0,b0),(a1,b1) in zip([(.11*math.cos(i/16*2*np.pi),.11*math.sin(i/16*2*np.pi)) for i in range(16)],[(.11*math.cos(i/16*2*np.pi),.11*math.sin(i/16*2*np.pi)) for i in range(1,17)]):
    T_=[_H,(_H[0]+a0,_H[1],_H[2]+b0),(_H[0]+a1,_H[1],_H[2]+b1)];tri(T_,(.1,.09,.1));tri([T_[0],T_[2],T_[1]],(.1,.09,.1))
cil((UDC,VDC,1.87),(UDC,VDC,2.57),.03,VMI,8)
XE=-11.86;cil((XE,AV0+.09,1.17),(XE,AV0+.09,1.58),.08,(.78,.09,.08),12);cil((XE,AV0+.09,1.58),(XE,AV0+.09,1.66),.045,(.78,.09,.08),10);cil((XE,AV0+.09,1.66),(XE,AV0+.09,1.72),.02,(.15,.15,.16),6);caixa(XE-.05,XE+.05,AV0+.17,AV0+.174,1.32,1.52,(.93,.93,.92))
for p_,q_ in (((-.02,0),(-.13,.06)),((-.13,.06),(-.17,-.04)),((-.17,-.04),(-.1,-.12))):cil((XE+p_[0],AV0+.09,1.72+p_[1]),(XE+q_[0],AV0+.09,1.72+q_[1]),.012,(.08,.08,.09),5)
caixa(-12.1,-12.,AV0,AV0+.05,2.46,2.54,(.78,.1,.1));cil((-12.05,AV0+.02,1.6),(-12.05,AV0+.02,2.46),.01,(.55,.55,.53),5);caixa(-12.1,-12.,AV0,AV0+.05,1.50,1.60,(.75,.12,.1))
for u_,z_ in ((-12.15,2.38),(-12.17,1.58),(-11.75,2.02),(-11.42,2.03)):caixa(u_-.065,u_+.065,AV0,AV0+.006,z_-.065,z_+.065,(.78,.15,.1));caixa(u_-.03,u_+.03,AV0+.006,AV0+.008,z_-.03,z_+.03,(.95,.9,.85))
cil((-14.6,AV0+.02,2.48),(-7.9,AV0+.02,2.48),.011,(.55,.55,.53),5);cil((-11.3,AV0+.1,2.60),(-11.3,AV0+.1,ZDK),.006,(.3,.3,.3),4);caixa(-9.33,-9.25,AV0,AV0+.008,1.19,1.31,(.95,.95,.94))
for u_,v0_,v1_ in ((-10.73,33.73,34.64),(-12.97,33.66,34.5)):caixa(u_-.1,u_+.1,v0_,v1_,2.94,ZDK,(.8,.8,.78));cil((u_,v0_+.06,2.925),(u_,v1_-.06,2.925),.018,(1.,1.,.97),6)
caixa(-9.33,-9.13,AV1-.012,AV1,2.08,2.2,(.12,.5,.25));caixa(-9.3,-9.22,AV1-.014,AV1-.012,2.12,2.16,(.92,.96,.92))
# grade de ripas brancas, sanfonada, recolhida na ombreira sul (31 e 32), com o estandarte atrás
for r_,v_ in enumerate((35.47,35.66,35.85)):
    for k_ in range(8):u_=-15.05+.09*k_+.03*r_;caixa(u_-.02,u_+.02,v_-.02,v_+.02,.12,2.58,(.93,.92,.86))
    for z_ in (.2,1.3,2.5):caixa(-15.07,-14.33,v_-.03,v_-.02,z_,z_+.05,(.93,.92,.86))
caixa(-14.95,-14.4,35.93,35.96,.6,2.3,(.1,.2,.55));caixa(-14.85,-14.5,35.925,35.93,.9,1.6,(.85,.7,.1));caixa(-14.78,-14.57,35.92,35.925,1.05,1.4,(.75,.12,.1))
reg('grade_ripas_alcova','grade de ripas brancas recolhida na ombreira da alcova',[-15.05,-14.35,35.45,35.97],'**27/12/2026: é grade sanfonada recolhida**, e não um painel em v 35,6: a 32 lê o pé de (−14,31; 35,42) a (−15,02; 35,45) e a 31 a vê ocupar de 35,2 a 36,0 na ombreira; três fileiras de ripas até 2,58 m; o estandarte atrás é colorido, com o desenho ilegível','estimada')
reg('alcova_quadra','alcova com mesas, diante da quadra',[-15.70,AUE,AV0,AV1],'**27/12/2026, refeita:** a câmera 31 está a 1,995 m do corredor, e não a 1,75; pose e paredes por alcova_conjunto.py (31 e 33 livres, 32 presa; 14 ajustes, um grupo de fora por vez, com 0,05 m de desvio em planta). Parede norte em v 31,05, sul em 36,02 (era 35,7; a 30, de dentro da quadra e fora do ajuste, lê o pé da sul em −104,0° e −18,0°, e o modelo dá −103,9° e −18,0°). Piso 0,14 m acima do corredor: a marca vermelha vista pela 31 e pela 32 só coincide com 0,11 a 0,16; rampinha de u −15,70 a −14,57 (32); sem degrau para o corredor da quadra, com a borda em −7,32 (ginasio_nivel.py: mesmo nível, ±0,01 m). Viga de v 32,20 a 32,49 e viga curta em u −9,21 a −9,02, fundo a 2,63; verga do vão da quadra a 2,60 (31: 2,64 a 2,65, com a face de fora em u −7,57; 30: 2,45 a 2,55); o teto medido é 3,08 e fica desenhado em 3,00, sob a laje do andar de cima. Três mesas de 0,86 × 1,53 m; bebedouros, lixeira e marca do piso pelos pés; hidrante, cano, extintor, sirene e acionador triangulados entre as duas fotos','medida')
# corredor estreito até o laboratório; à esquerda, a sala da porta escura
pisoq('granilite',CNW,CNE,AV1,CN1,ZALC);com_=[(CNW-.15,CNW,CN0,CN1,0,ZDK)]
for q_ in com_:parede_x(*q_,BTR,'corredor_lab','u',1);ocl(*q_)
caixa(CNE-.03,CNE-.008,39.28,39.88,ZALC,2.70,BTR)  # pilarete sob a viga (33)
caixa(CNE-.004,CNE,AV1,CN1,ZALC,ZDK,BTR);caixa(CNE,CNE+.14,LV0G-.15,CN1,0,ZDK,BTR);laje('forro_corredor_lab',CNW,CNE,CN0,CN1,ZDK,ZDK+ELJ-.01,(.88,.88,.86),'corredor_lab',0)
caixa(CNW,CNE,39.30,39.73,2.70,ZDK,BTR)  # viga (33)
caixa(CNE-.008,CNE-.004,40.87,42.48,ZALC,2.57,(.62,.57,.53));caixa(CNE-.008,CNE-.004,40.73,40.87,ZALC,2.48,(.62,.57,.53))  # reboco cinza sem azulejo, com o canto recortado (33; topo a 2,56 a 2,58 em quatro rumos)
caixa(CNW,CNE-.008,CN1-.02,CN1,2.656,ZDK,BTR)  # viga sobre a porta do laboratório (33, 27/12/2026: fundo a 2,655 a 2,661 em seis rumos; saliência de 2 cm estimada)
caixa(CNW,CNW+.014,CN0,36.84,ZALC,ZALC+.1,RDG);caixa(CNW,CNW+.014,37.55,CN1,ZALC,ZALC+.1,RDG);caixa(CNE-.02,CNE-.004,38.1,40.8,ZALC,ZALC+.1,RDG)
caixa(CNW,CNW+.02,36.84,37.55,ZALC,2.28,(.05,.05,.07));caixa(CNW,CNW+.1,37.68,38.08,1.58,2.0,(.1,.1,.11));cil((CNW+.03,37.7,2.0),(CNW+.03,37.7,2.72),.014,(.08,.08,.09),6);cil((CNW+.03,37.7,2.72),(CNW+.03,CN0,2.72),.014,(.08,.08,.09),6)
caixa(CNW,CNW+.09,39.05,40.05,2.4,2.52,(.9,.9,.88));caixa(CNW+.09,CNW+.095,39.12,39.98,2.42,2.5,(1.,1.,.97));caixa(CNW,CNW+.012,41.72,41.94,1.93,2.04,(.12,.5,.25));caixa(CNW+.012,CNW+.014,41.76,41.82,1.96,2.01,(.92,.96,.92))
reg('corredor_lab','corredor do laboratório',[CNW,CNE,AV1,CN1],'**27/12/2026, refeito:** a câmera 33 está em (−8,42; 41,32), a 2,00 m do corredor grande, e não em v 40,32 a 1,75: presa pela porta do laboratório, pela janelinha e pelas bancadas vistas através dela. Largura de 1,23 m (pés da parede em 7 rumos: −9,06 a −9,17 e −7,80 a −7,83; a leste encosta na parede do ginásio, −7,87); piso a 0,14; viga de v 39,30 a 39,73; folha do portão azul de v 35,97 a 38,07; porta escura de 36,84 a 37,55 (31 e 33: 36,8 a 37,7 e 36,85 a 37,46); caixa preta de 37,6 a 38,1; reboco cinza na parede leste; placa e lâmpada','medida')
NV0=39.75
parede_x(CSE+.15,CNW-.15,NV0-.15,NV0,0,ZDK,BTR,'corredor_N','v',-1);pisoq('granilite',CSE+.15,CNW-.15,CN0,NV0-.15,ZALC);laje('forro_sala_escura',CSE+.15,CNW-.15,CN0,NV0-.15,ZDK,ZDK+ELJ-.01,(.9,.9,.88),'corredor_lab',0)
reg('sala_ao_lado_lab','sala da porta escura, uso desconhecido',[CSE+.15,CNW-.15,CN0,NV0-.15],'porta na 31 e na 33; interior não fotografado; o fundo é a parede norte do laboratório; o usuário também não sabe o que é','inferida')
reg('passagem_patio','porta do corredor para o pátio coberto',[48.80,49.56],'**27/12/2026:** marco de 48,80 a 49,56 pela 37 (a 38, que dava 48,60 a 49,38, estava 0,17 m fora: ajuste conjunto 38+32+34); ao lado, mureta azulejada até 1,81 m com grade até 2,81. O vestíbulo que existia aqui não existe','medida')
# escada azul até a cantina
# escada azul refeita em 18/11/2026 pela esfera 22 (térreo, câmera validada): pés das longarinas no piso em u −13,25 e −12,06; borda inferior
# da longarina oeste a 32–33° (retificação em 3 planos, 58–63 pontos, desvio 0,03); topo em v 15,75; antes u −13,7 a −12,6, de v 10,2, a 31°
EU0,EU1,EV1,EN=-13.3,-12.06,15.3,20;  # 20 espelhos contados em 07/12/2026 (antes 17, suposto)
# N espelhos → N−1 pisos: o 20º espelho sobe da última pisada (z 3,17) ao piso de cima em v = EV1 (até 07/12/2026 havia um 20º
# piso a 3,34 na frente da laje, o que puxava a escada 0,26 m para o norte; o primeiro bocel passa de 10,51 para 10,77)
EP=.246;EV0=EV1-(EN-1)*EP  # 22/12/2026: era .262, lida com o piso a 3,34 (espelho de 0,167); com espelho de 0,157 a mesma inclinação dá 0,246, e o pé cai em v 10,63 (22 e 26: 10,63 a 10,69)
#
for i in range(EN-1):
    v_=EV0+i*EP;z_=(i+1)*ZSUP/EN;caixa(EU0,EU1,v_,v_+EP,z_-.04,z_,(.04,.11,.3));caixa(EU0,EU1,v_,v_+.012,z_-ZSUP/EN,z_-.04,(.05,.14,.38))  # 22/12/2026: espelhos fechados (22 pela frente, 26 por baixo) e chapa escura
    for u_ in (EU0-.02,EU1+.02):cil((u_,v_+EP/2,z_),(u_,v_+EP/2,1.+ZSUP*(v_+EP/2-EV0)/(EV1-EV0)),.009,(.05,.14,.38),4)  # guarda-corpo de barras verticais, cerca de uma por degrau (22)
for u_ in (EU0-.02,EU1+.02):cil((u_,EV0,1.),(u_,EV1,ZSUP+1.),.02,(.05,.14,.38),5);cil((u_,EV0,.86),(u_,EV1,ZSUP+.86),.014,(.05,.14,.38),4);cil((u_,EV0,0.),(u_,EV0,1.),.025,(.05,.14,.38),5);cil((u_,EV0,.1),(u_,EV1,ZSUP+.1),.05,(.07,.25,.6),5)
# longarinas (chapas azuis, 07–08/12/2026): borda de cima 0,03 m acima dos bocéis; borda inferior ajustada pelo gradiente azul da 22
# (reta z = (v − 11,36)·tan 33,8°, estável nas subfaixas de v: c 11,36–11,42, α 33,9–34,4°). Segunda fonte só a 26, fraca (escada atrás
# de um pilar): z(v 12) 0,48 e z(v 15,75) 2,95, contra 0,43 e 2,94 desta reta. A 25 está numa sala e não vê a escada; 52 e 53 (andar de
# cima) a têm atrás das chapas do guarda-corpo. Pela reta, a chapa afina para cima (0,52 m de altura vertical em v 12, 0,40 m na cabeça);
# isso vem de uma fonte só, e a retificação de 18/11 na mesma 22 dava 32–33°
LC,LA=EV0+.59,33.8;_t=math.tan(math.radians(LA))
for u_ in (EU0-.03,EU1+.03):
    _A,_B,_C,_D,_E=(u_,LC,0.),(u_,EV1,(EV1-LC)*_t),(u_,EV1,ZSUP+.03),(u_,EV0,ZSUP/EN+.03),(u_,EV0,0.)
    quad(_A,_B,_C,_D,(.07,.25,.6));tri([_E,_A,_D],(.07,.25,.6))  # uma face só: os materiais do GLB são doubleSided (duas faces coplanares davam ruído no raycast)
# parede creme da cantina e do recuo: acima de 3,2 m só a partir de v 7,51 (face de fora do fundo da M_S17). Até 08/12/2026 subia até 6,4 m
# desde v 5,05 e atravessava a M_S17 (0,15 × 2,3 m dentro da sala), que a esfera 51 mostra sem divisória nenhuma (teste de intrusão).
# 10/12/2026 (empates depois da etapa 3): a parede de v 7,85 a 8,0 ia até u −11,45 e atravessava a parede de u −11,6 a −11,45, com a
# ponta no plano dela sobre o rodapé azul (45 raios); agora para na face oeste dela (−11,6)
# 22/12/2026: **recuo refeito** pelas esferas 22 e 26. A parede da escada é creme até o chão (a barra azul não existe nela); a face sul do bloco da Sala 17 fecha o recuo ao norte (havia uma parede
# solta em v 7,85 e um vão aberto na quina); entre as duas, uma grade de ferro em u −11,7 (22: v 7,52 a 9,46, topo a 2,96, travessa a 2,39); no fim, um portão de barras escuro (v 15,5 a 16,6, topo 2,5);
# e dois pilares brancos na linha da borda do corredor (22 e 26), que faltavam. Atrás da grade há um corredor de serviço com aparelhos de ar: só o começo dele é visto; paredes, fundo e teto **estimados**.
CRR=(.9,.88,.72);URE=-11.85;VGR=9.5;VPE=15.4;VNL=16.58;AZR=(.04,.25,.5);FEP=(.05,.12,.25)
caixa(URE,-11.45,VGR,VPE,0,3.2,CRR);caixa(URE,-11.45,VPE,VNL,2.55,3.2,CRR);caixa(URE,-11.45,VGR,15.39,3.2,6.4,CRR);caixa(URE,-11.45,7.51,VGR,4.1,6.4,CRR);ocl(URE,-11.45,VGR,VPE,0,3.2);ocl(URE,-11.45,VGR,15.39,3.2,6.4)
caixa(UE3+.2,-8.,UBS-.15,UBS,0,1.1,AZR);caixa(UE3+.2,-8.,UBS-.15,UBS,1.1,3.6,CRR);ocl(UE3+.2,-8.,UBS-.15,UBS,0,3.6)
grade('u',-11.7,-1,UBS+.03,VGR-.03,.04,2.9,17,col=FEP,d=0.);caixa(-11.73,-11.67,8.5,8.56,0,2.96,(.05,.2,.5));caixa(-11.72,-11.68,UBS,VGR,2.37,2.41,FEP)
chao(-11.45,-8.,UBS,VGR,.004,(.16,.3,.5));caixa(-11.45,-8.,VGR,VGR+.15,0,4.1,CRR);caixa(-8.,-7.85,UBS-.15,VGR+.15,0,4.1,(.3,.29,.27));caixa(-11.45,-7.85,UBS-.15,VGR+.15,4.1,4.15,(.3,.28,.26))
caixa(-11.5,-11.45,VPE,VNL,0,2.55,(.05,.06,.08));caixa(-11.78,-11.5,VNL-.012,VNL,0,2.5,(.05,.06,.08));grade('u',-11.8,-1,VPE+.03,VNL-.03,.02,2.5,9,col=FEP,d=0.);caixa(-11.82,-11.78,VPE+.03,VNL-.03,1.,1.16,(.05,.2,.45))
for v_ in (12.71,14.87):caixa(-14.88,-14.69,v_-.095,v_+.095,0,ZVG,(.93,.92,.88));ocl(-14.88,-14.69,v_-.095,v_+.095,0,ZVG)
chao(CSE,-11.45,UBS,VNL,.004,(.16,.3,.5));laje('cobertura_cantina',-14.55,-11.45,5.05,15.75,6.4,6.45,(.72,.72,.68),'cantina',0);caixa(-11.87,-11.85,10.35,12.,3.85,4.8,(.05,.3,.6))
reg('grade_recuo','grade de ferro entre o bloco da Sala 17 e a parede da escada azul',[-11.7,UBS,VGR],'esfera 22: v 7,52 a 9,46 no plano u −11,6, topo das barras a 2,96 e travessa a 2,39, com um montante azul a meia largura; a 26 a vê ao fundo (az 113,7 a 116)','medida')
reg('servico_recuo','corredor de serviço atrás da grade',[-11.45,-8.,UBS,VGR],'esfera 22 vê, através da grade, a barra azul da parede norte continuar, aparelhos de ar e uma porta azul longe; fundo, teto e profundidade não lidos: 3,4 m supostos','estimada')
reg('portao_barras_recuo','portão de barras no fim do recuo',[-11.8,VPE,VNL],'esfera 22, az −118 a −112: v 15,5 a 16,77, topo a 2,5, faixa cheia azul a meia altura; a janela estreita da sala laranja o mostra por transparência (26)','medida')
reg('pilares_recuo','2 pilares brancos na borda leste do corredor',[-14.78,12.71,14.87],'esferas 22 e 26 (e 17 o primeiro), quinas da base: (−14,91; 12,63) e (−14,83; 14,75); lado de 0,19 m; **faltavam no modelo**','medida')
reg('recuo_escada','recuo atrás da escada azul',[CSE,-11.45,UBS,VNL],'esferas 22, 26 e 53: pé-direito duplo, paredes creme, barra azul e janela azul no alto; carrinho não modelado; limites pelas esferas 22 e 26 (22/12/2026)','estimada')
reg('escada_cantina','escada metálica azul',[EU0,EU1,EV0,EV1],'**refeita em 18/11/2026 pela esfera 22** (térreo, câmera de 1,75 validada pelos pedestais; controle: pilar branco do recuo em −14,84 contra −14,85 do modelo): pés das longarinas cruzados com o piso em u −13,25 e −12,06 (largura 1,19); borda inferior da longarina oeste a 32–33° (retificação nos planos u −13,10/−13,25/−13,40, borda azul detectada e ajustada por reta, desvio 0,03 m); topo em v 15,75 (igual à leitura antiga); **20 espelhos de 0,167 m** (contados em 07/12/2026: bocéis detectados como bordas horizontais nos planos u −12,65 e −12,90 retificados da 22, em z 1,16 a 2,35; espaçamento 0,170, resíduo 4 mm; com o topo em 3,34, N = 20 casa com resíduo de 8 mm e N = 17, 18, 19 ou 21 com 36 a 72 mm; antes 17 de 0,196, suposto) e piso de 0,262, com 19 pisos (N − 1): primeiro bocel em v 10,77, que concorda com a borda inferior da longarina (cruza z 0 em v 10,9 a 11,35; bocéis 0,35 m acima dela → 10,81). O "primeiro bocel perto de 10,5" de 18/11 confundia a linha dos bocéis em z 0 com o primeiro bocel, e o modelo tinha ainda um 20º piso a 3,34 na frente da laje (corrigido em 07/12/2026, com a sobreposição da 22 mostrando o pé do modelo cerca de 0,3 m ao norte); longarinas como chapas (até 07/12/2026 eram só dois tubos, e a escada parecia solta vista de lado), com a borda inferior ajustada em 08/12/2026 pelo gradiente azul da 22 ao longo da reta, z = (v − 11,36)·tan 33,8° (nota 96 contra 8 da reta antiga de 11,10 e 32,5°, que ficava 0,14 m alta em v 12; com α fixo em 32,5° a melhor nota é 37); segunda fonte só a 26, fraca (escada atrás de um pilar), que concorda na posição (z 0,48 em v 12 e 2,95 em v 15,75, contra 0,43 e 2,94); a 25 está numa sala e não vê a escada, e 52 e 53 a têm atrás das chapas do guarda-corpo; pela reta a chapa afina para cima, de 0,52 m de altura vertical em v 12 para 0,40 m na cabeça, o que vem de uma fonte só (a retificação de 18/11 na mesma 22 dava 32–33°); o fim do guarda-corpo na cabeça da escada visto pela 53 (−13,75, ou −13,34 no referencial do térreo) concorda. Antes: u −13,7 a −12,6, de v 10,2, a 31°','medida')
# corredor superior e cantina
CU0,CU1,CV0,CV1,ZC_=-18.387,-14.647,6.1,(49.7 if geo.FUNDO_NOVO else 53.),ZDK+ELJ  # **18/11/2026: amarrado ao térreo** pelos pilares do recuo (22: pilares brancos; 53: pilar azul, quina e fim do guarda-corpo; 3 pares, rms 0,07) e pelo guarda-corpo de norma e a gaiola (53 por translação +0,413/−0,311, altura mantida); antes −18,80/−15,06 do ajuste da ala v5, que tinha a escala errada # **12/11/2026: faces pelo ajuste conjunto da ala (ajuste_ala.py v5: CW −18,80 ± 0,24, CE −15,06 ± 0,15), antes −18,1 e −14,5 pela 53 posta pela escada azul (±1 m); confirmado pelas janelas oeste do patamar (49: −18,77) e pelo empilhamento sobre o térreo** # **fim corrige 44 para 53**: a esfera 53 vê o corredor seguir além de v=44 sob a mesma cobertura, com mesas compridas (refeitório) e a parede leste com janelas; em 44 o modelo ficava aberto para o céu (buraco apontado pelo usuário); o fim em 53 acompanha o fim do corredor do térreo e não foi medido
pisoq('mez',CU0,CU1,VDK,CV1,ZC_);laje('laje_corredor_O',CU0,CU1,VDK,CV1,ZC_-ELJ,ZC_,DECK,'corredor_O')  # face de baixo é a chapa do corredor de baixo (DECK)
caixa(CU0-.12,CU0,5.05,CV1,ZC_,ZC_+.95,(.9,.9,.88));caixa(CU0-.16,CU0+.04,5.05,CV1,ZC_+.95,ZC_+1.,(.92,.92,.9));caixa(CU0,RMU0,VDK-.05,VDK,ZC_,ZC_+1.,(.05,.33,.68));caixa(RMU1,-14.75,VDK-.05,VDK,ZC_,ZC_+1.,(.05,.33,.68))  # painéis dos dois lados da ponte (49 e 53)
for v_ in np.arange(4.9,CV1,2.6):
    v_=float(v_);caixa_menos(CU0-.07,CU0-.02,v_-.03,v_+.03,ZC_+1.,ZC_+2.75,(.82,.83,.84),*[(CU0-.1,CU0-.02,4.9,CV1,z_-.03,z_+.03) for z_ in (ZC_+1.,ZC_+1.+(ZPAS-ZC_-1.)*.62)])  # 10/12/2026: cede às travessas da janela (UJW, adiante), que têm a face leste no mesmo plano (69 raios, 27 na esfera 53)
GL.append(((CU0-.05,4.9,ZC_+1.),(CU0-.05,CV1,ZC_+1.),(CU0-.05,CV1,ZC_+2.75),(CU0-.05,4.9,ZC_+2.75)))
PAR_CU1=(CU1,CU1+.15,18.75,46.48,ZC_,ZC_+3.4);caixa(*PAR_CU1,(.92,.92,.9));caixa(CU1-.01,CU1,18.75,46.48,ZC_,ZC_+.95,(.88,.89,.9));[caixa(CU1-.1,CU1+.1,v_-.1,v_+.1,ZC_,ZC_+3.4,(.92,.92,.9)) for v_ in (48.6,50.8,52.9) if v_<CV1];  # parede leste fechada só até o fim do laboratório (46,48): a esfera 53 vê a aresta em az 3,5 (base a el -3,45 → v≈45,7); depois, lado aberto com pilares (posição dos pilares estimada)
caixa(CU1,-11.6,EV1,18.75,ZC_-ELJ+.04,ZC_,(.42,.42,.42));caixa(CU0-.2,CU1+.2,4.9,CV1,ZC_+3.4,ZC_+3.47,(.92,.91,.87));caixa(CU0-.2,CU0,4.9,CV1,ZC_+2.75,ZC_+3.4,(.92,.91,.87))
malha('tela_janela_O',(.5,.52,.55),True,'tela',(CU1+.01,10.75,6.17),(0,18.5-10.75,0),(0,0,ZC_+3.4-6.17),.06,.06)  # 21/12/2026 (desce a 6,17, abaixo da laje de 6,19 a 6,2: com a base em 6,2 sobrava uma linha de céu entre a tela e a borda da laje, 3,7 cm a leste): **furo** — entre o telhado_auditorio (6,2, v 10,75 a 18,5, que encosta no corredor) e o forro do corredor (ZC_ + 3,4) o lado leste era aberto: a esfera 53 via céu de az −165 a −55, el 27 a 34 (ceu_foto.py). A foto mostra tela em moiré sobre uma viga azul; de az −130 a −50 o topo da viga (el 25 a 27) e a borda do forro (el 30 a 33) caem em 6,2 e 6,7 a 6,9 no plano u = CU1. Mais ao norte (v < 15) a viga sobe na foto e não cabe nesse plano (fonte única; a viga azul não foi modelada): tela no plano CU1 em toda a extensão do telhado (estimada)
caixa(CU1-.04,CU1,6.6,15.2,ZC_,ZC_+1.,(.05,.33,.68));corte(CU1-.04,CU1,6.6,15.2,ZC_,ZC_+1.,'guarda_corpo_cantina');  # fim em 15,24: quina do guarda-corpo pela 53 (15,53) levada ao térreo (−0,311); pilar branco da quina pela 22 em 15,28
  # a parede que fechava a passagem em u=-11,7 saiu: a esfera 53 vê a passagem seguir para leste até a gaiola da escada (esfera 52)
# (faixa de piso entre CU1 e −14,85, de 13/11, retirada em 18/11: com o corredor amarrado ao térreo a face fica a leste da borda do recuo)
caixa(CU1,EU0-.05,15.16,15.2,ZC_,ZC_+1.,(.05,.33,.68));caixa(EU1+.04,EU1+.08,EV1+.05,16.7,ZC_,ZC_+1.,(.05,.33,.68))  # 22/12/2026: painéis azuis no topo da escada (53: quinas em u −14,65, −13,2 e −12,04; a 22 vê o segundo por trás da escada, az −118 a −113)
cil((CU1-.05,13.9,ZC_),(CU1-.05,13.9,ZC_+2.6),.07,(.05,.3,.65),8)
for v0_,v1_,cor_ in ((18.889,20.739,'1'),(21.539,23.289,'2')):  # portas da cantina lidas pela 53: v −0,311 (amarração ao térreo)
    caixa(CU1-.02,CU1,v0_,v1_,ZC_+.95,ZC_+2.3,(.55,.55,.56))
    for z_ in np.arange(ZC_+.98,ZC_+2.28,.1):caixa(CU1-.03,CU1-.015,v0_,v1_,float(z_),float(z_)+.04,(.42,.42,.44))
    caixa(CU1-.3,CU1,v0_-.05,v1_+.05,ZC_+.88,ZC_+.93,(.22,.2,.18))
for i in range(3):
    v_=29.689+i*2.8;caixa(-17.037,-15.978,v_-.5,v_+.5,ZC_+.72,ZC_+.76,(.72,.72,.74));caixa(-16.56,-16.454,v_-.05,v_+.05,ZC_,ZC_+.72,(.4,.4,.42))  # u transformado da 53 antiga para a do ajuste (escala 1,059)
# lado oeste do corredor de cima, do patamar até o fim: mureta de azulejo, caixilhos brancos e tela metálica (no modelo era só vidro transparente, que parecia aberto)
UJW=CU0-.06
# **corrige** a mureta e as janelas em u=-18,1 de v=-1,9 a 4,9: passavam por cima da escada externa (u -19,4 a -17,8); a esfera 49 vê a escada por dentro da vidraça, com o exterior ao fundo, e a esfera 53 vê a fachada dar um ressalto para fora na entrada da passarela; sobre a escada a face oeste fica na linha da parede oeste da passagem do térreo (u=-20,0)
MARR=(.4,.27,.15);caixa(-20.16,-19.96,LS,VPB,ZPE,ZPE+.05,MARR);caixa(-20.11,-20.01,LS,4.9,ZDK,ZTT,MARR);caixa(-20.12,CU0,4.9,5.05,ZDK,ZPAS,(.93,.92,.88));corte(-20.12,CU0,4.9,5.05,ZDK,ZPAS,'parede_v4,9')
# 23/12/2026: vergas e forro inclinado lidos pela 49 sobem 0,12 m com a câmera dela (5,20, 5,33 e 5,55 → 5,32, 5,45 e 5,67)
for v0_,v1_,zb_,UJW in ((VP0,LS,ZVO,UJO),(LS,4.9,ZTT,-20.06),(4.9,CV1,ZC_+1.,CU0-.06)):
    zt_={UJO:5.32,-20.06:5.67}.get(UJW,ZPAS)  # verga sobre a escada a ≈5,55 m: esfera 49, el ≈11° a 5,4 m (az 140-160)  # sobre o guarda-corpo oeste do patamar a verga fica a ≈5,2 m (esfera 49: el 13-20 a 2,7 m) e acima dela há faixa branca até o forro; ali não há tela (árvores nítidas atrás do vidro)
    if UJW==-20.06:  # montantes escuros nos rumos lidos na 49; os de v < 2,2 descem ao peitoril
        for v_ in (3.85,2.66,1.48,.3,-.88):
            caixa(UJW-.02,UJW+.02,v_-.02,v_+.02,ZTT,zt_,(.2,.18,.16))
            if v_<2.2:caixa(UJW-.02,UJW+.02,v_-.02,v_+.02,ZPE+.05,ZDK,(.2,.18,.16))
    for v_ in (() if UJW==-20.06 else np.arange(v0_,v1_+.01,2.)):
        v_=float(v_);caixa(UJW-.05,UJW+.05,v_-.05,v_+.05,zb_,zt_,(.95,.95,.94))
        if v_+1.<v1_:caixa(UJW-.03,UJW+.03,v_+.985,v_+1.015,zb_,zt_,(.95,.95,.94))
    for z_ in ((zb_,zt_) if UJW==UJO else (zt_-.03,) if UJW==-20.06 else (zb_,zb_+(ZPAS-zb_)*.62)):caixa_menos(UJW-.04,UJW+.04,v0_,v1_-(.01 if UJW==UJO else 0.),z_-.03,z_+.03,(.95,.95,.94),(-20.12,CU0,4.9,5.05,ZDK,ZPAS))  # 10/12/2026: cedem ao capeamento da mureta oeste e à parede de v 4,9, onde as pontas ficavam nos planos delas (v −1,9 e 4,9)
    if UJW==UJO:  # 21/12/2026: a faixa vai até o plano da tela norte (VP0 − 0,1): entre a ponta dela (VP0) e a tela ficava uma fenda de 10 cm para o céu a noroeste (vista do patamar, frestas)
        caixa(UJW-.06,UJW+.06,VP0-.1,v1_,zt_,ZPAS,(.93,.92,.88))
        # 21/12/2026: **forro inclinado** da verga ao forro, por dentro (a "caixa branca pendurada" que o usuário viu do alto da escada era a face leste desta faixa, de 5,2 a 6,3).
        # Esfera 49 (2,9 m): verga em el 14,5-17 → topo a 5,24-5,37 no plano u −18,77; superfície lisa acima dela até uma dobra reta em el 36-39,5 (az 160 a −150),
        # que no forro de 6,3 cai em u −18,06 a −18,19 ao longo de v −2,0 a −4,15. Esfera 48 (12,9 m): forro ripado visível até o topo da janela (el +1,2), sem parede vertical.
        # A faixa fica (por fora as esferas 46 e 47 a veem); o forro inclinado a cobre por dentro. As duas faces vão afastadas 2 cm (tri só tem uma face).
        UF0_,UF1_,UF9_=UJO+.06,-18.44,UJO-.06  # 21/12/2026: −18,71, −18,1 e −18,83 levados à pose nova da 49 (dobra em −18,38 a −18,51)
        for dz_,s_ in ((0.,1),(.02,-1)):
            q_=[(UF0_,VP0-.1,5.45+dz_),(UF1_,VP0-.1,6.3+dz_),(UF1_,LS,6.3+dz_),(UF0_,LS,5.45+dz_)];quad(*(q_ if s_>0 else q_[::-1]),(.93,.92,.88))
        for t_ in ([(UF0_,LS,5.45),(UF1_,LS,6.3),(-18.35,LS,6.3)],[(UF0_,LS,5.45),(-18.35,LS,6.3),(UF0_,LS,5.67+(ZPAS-5.67)*(UF0_+20.12)/1.77-.03)]):tri(t_,(.93,.92,.88));tri([(x_,y_-.02,w_) for x_,y_,w_ in t_[::-1]],(.93,.92,.88))  # fecha a ponta sul (v = LS) entre o forro novo e a cunha do forro da escada
        GL.append(((-20.06,LS,ZPE),(UF9_,LS,ZPE),(UF9_,LS,5.67+(ZPAS-5.67)*(UF9_+20.12)/1.77),(-20.06,LS,5.67+(ZPAS-5.67)*.06/1.77)))  # 21/12/2026: **furo** — a face norte do ressalto sobre a escada (v = LS, de u −20,06 à faixa) era aberta do vidro (4,3) ao forro inclinado: do patamar via-se o céu ao lado da faixa (a "caixa solta"). A esfera 49 vê ali (az 163 a 171, el 0 a 13) caixilho, um pilar branco (az 166 a 169, não modelado: fonte única) e árvores por trás: vidro, como as faces vizinhas
    elif UJW==-20.06:
        for uu_,zz_ in (((-20.12,-18.35),(5.67,ZPAS)),):quad((uu_[0],v0_,zz_[0]),(uu_[1],v0_,zz_[1]),(uu_[1],v1_,zz_[1]),(uu_[0],v1_,zz_[0]),(.93,.92,.88));quad((uu_[0],v1_,zz_[0]-.03),(uu_[1],v1_,zz_[1]-.03),(uu_[1],v0_,zz_[1]-.03),(uu_[0],v0_,zz_[0]-.03),(.93,.92,.88))
        zf_=5.67+(ZPAS-5.67)*(UJO+.06+20.12)/1.77;quad((UJO+.06,v0_,zf_-.03),(-18.35,v0_,ZPAS-.03),(-18.35,v0_,ZPAS),(UJO+.06,v0_,ZPAS),(.93,.92,.88))  # 13/12/2026: em v = LS, entre a borda do forro inclinado e o lado leste da faixa sobre a verga (u −18,71, até ZPAS), uma cunha aberta (esferas 47 a 49 veem o forro fechado)  # forro sobre a escada externa: faltava (furo visto pela esfera 49, az 130-170, el 10-35); inclinado da verga (5,55) ao forro do patamar (6,3)
    else:malha('tela_janela_O',(.5,.52,.55),True,'tela',(UJW-.03,v0_,zb_),(0,v1_-v0_,0),(0,0,ZPAS-zb_),.06,.06)
reg('janelas_corredor_sup_O','janelas do corredor de cima, lado oeste',[UJW,VP0,CV1],'**pareciam abertas no modelo:** as esferas 49 e 53 mostram, do patamar até o fim do corredor, mureta de azulejo, janelas de vidro com caixilho branco e tela metálica por trás; no modelo só havia vidro transparente e montantes a cada 2,6 m; **corrige** a mureta de v −1,9 a 4,9, sobre a escada, que não existe: ali o vidro desce a 2,45 (esferas 49 e 17); o passo dos caixilhos (cerca de 2 m, com montante no meio) vem de uma autocorrelação fraca (1,9 a 2,1 m) e as alturas das travessas são estimadas; a tela tem malha de cerca de 6 cm, estimada; o caixote saliente de janelas em v≈16 a 21,5 e o banco de azulejo, vistos na esfera 53, não foram modelados','estimada')
reg('corredor_superior_S','corredor superior a oeste',[[CU0,4.9],[CU1,CV1]],'esfera 53: largura de 3,6 m por rodapé, mureta de azulejo a oeste, tela e vidro acima; guarda-corpo azul a leste, de v=5,35 a 15,55, lido pela base na planta; posição pela escada azul, vista nas esferas 22 e 53: ±1 m','medida')
# fim do corredor de cima (v=53, inferido): mureta e tela como nas janelas oeste; mesas compridas do refeitório vistas pela esfera 53 ao fundo
caixa(CU0,CU1,CV1,CV1+.15,ZC_,ZC_+.95,(.9,.9,.88));malha('tela_janela_O',(.5,.52,.55),True,'tela',(CU0,CV1+.07,ZC_+.95),(CU1-CU0,0,0),(0,0,ZC_+2.75-ZC_-.95),.06,.06);caixa(CU0-.2,CU1+.2,CV1,CV1+.15,ZC_+2.75,ZC_+3.47,(.92,.91,.87))
for v0_ in (38.689,45.189):  # mesas do refeitório pela 53: u +0,413, v −0,311 (amarração ao térreo)
    caixa(-16.984,-16.031,v0_,v0_+5.,ZC_+.72,ZC_+.76,(.72,.72,.74));caixa(-16.56,-16.454,v0_+.2,v0_+4.8,ZC_,ZC_+.72,(.4,.4,.42))  # u transformado (53 do ajuste)
    for uu_ in (-17.301,-15.713):
        caixa(uu_-.15,uu_+.15,v0_,v0_+5.,ZC_+.42,ZC_+.46,(.72,.72,.74))
        for vb_ in (.3,2.5,4.7):caixa(uu_-.03,uu_+.03,v0_+vb_-.03,v0_+vb_+.03,ZC_,ZC_+.42,(.4,.4,.42))  # pés dos bancos: estimados
reg('corredor_sup_fim','continuação do corredor de cima até v=53, com refeitório',[CU0,CU1,44.,CV1],'**o modelo terminava em v=44, aberto para o céu (o usuário apontou o buraco)**; a esfera 53 vê o corredor seguir sob a mesma cobertura; a parede leste fechada termina numa aresta em az 3,5 com a base a el -3,45 (piso 3,34 → 28,4 m, v≈45,7), igual ao fim do laboratório de informática (46,33, esferas 58 e 59) a 0,6 m; depois, área aberta dos lados com mesas compridas e bancos; os tampos mais distantes (el -1,5) ficam a cerca de 37 m, v≈54, o que sustenta o fim em v=53 (fim do corredor do térreo; lote em 56,4); fechamento com mureta e tela e posição dos pilares inferidos','inferida')
reg('cantina','cantina',[CU1,19.2,23.6],'**função informada pelo usuário;** esfera 53: duas portas de enrolar com balcão, az -38,7 a -20 e -15,8 a -10; balcão a 0,9 m; mesas vistas ao fundo, em quantidade e posição aproximadas; logotipo, cartazes e o hall a leste, depois do patamar da escada azul, não foram modelados; forro em arcos simplificado para plano','estimada')
chao(CU0-.3,CU1+.3,4.9,CV1,ZC_+3.5,(.86,.86,.83))
# ===== ginásio: planta, paredes, cobogó, grades, arquibancada, traves, tabelas, treliças e telhado, peça por peça; só o piso da quadra vem das esferas 29 e 30 =====
# eixos dos pilares e faces: varre_plano.py e arestas verticais nas esferas 29 e 30; módulo de 5,07 m, confirmado pelas 13 luminárias trianguladas, todas sobre esses eixos
GX=[-4.62,.27,5.21,10.15,15.09,20.03,24.97];GN,GS,GE,GW,GL_=18.7,48.25,25.05,-7.8,-7.4;PFN,PFS,PFE=18.85,48.05,24.85;QC=(9.2,36.5);Q_Z=.012;QL0,QL1,QB0,QB1=-4.04,22.14,26.1,46.85;UG0,UG1=-5.2,23.5
VOL_L=-5.2;VOL_S=-5.1;VOL_N=24.6  # faces dos volumes a oeste; o sul é LV0G
CREME=(.93,.91,.83);AZ_B=(.05,.4,.7);AZ_C=(.67,.79,.87);BPIL=(.96,.96,.9);AZ_G=(.07,.2,.56);RUST=(.52,.28,.24);RUST2=(.42,.23,.2);LAR_F=(.74,.47,.2)
def pl_u(u,v0,z0,v1,z1,col):quad((u,v0,z0),(u,v1,z0),(u,v1,z1),(u,v0,z1),col)
def pl_v(v,u0,z0,u1,z1,col):quad((u0,v,z0),(u1,v,z0),(u1,v,z1),(u0,v,z1),col)
# piso: fotografia só dentro das linhas; fora delas, onde traves e postes borram a foto, cor medida por lado
malha('piso_quadra',(1.,1.,1.),None,'data/rogacionista/piso_quadra.png',(-5.2,22.82,Q_Z),(30.25,0,0),(0,25.43,0),30.25,25.43)
reg('quadra_piso','piso da quadra, desenhado',[-5.2,25.05,22.82,48.25],'**não é mais foto:** 103 linhas ajustadas à planta retificada das esferas 29 e 30 por `piso_quadra.py` e redesenhadas; laranja de 17,96 × 8,86 m (gradiente da cor nas 2 pontas de cada lado), branco, preto, amarelo e vermelho separados; módulo de 0,25 m por autocorrelação, com fase não medida; logotipo recomposto; inscrição rosa ilegível copiada da planta; cores medianas de cada zona, sem o brilho das fotos','medida')
solo_cx(VOL_L,GE,GN,GS,-.002,.004,(.1,.38,.72),'piso_ginasio')

reg('piso_borda_ginasio','faixas de piso fora das linhas',[VOL_L,GE,22.82,GS],'cor mediana lida em cada lado (norte violeta, oeste e sul azuis, leste azul-claro, faixa cinza diante da arquibancada, água no canto sudeste); os limites são os das grades, medidos; substitui a foto borrada','medida')
solo_cx(GL_,UG0,VOL_N,LV0G-.15,.005,.008,(.1,.42,.75),'piso_ginasio_O')
# parede sul
parede_x(VOL_S,GE+.2,GS,GS+.2,0,8.05,CREME,'ginasio','v',-1);ocl(VOL_S,GE+.2,GS,GS+.2,0,8.05)
caixa(-4.4,GE,GS-.012,GS,0,2.86,AZ_B);caixa(-4.4,GE,GS-.01,GS,5.66,5.69,(.98,.97,.92))
caixa(23.9,24.58,GS-.02,GS,0,2.1,(.03,.17,.48));caixa(-4.85,-4.45,GS-.04,GS,2.25,3.9,(.1,.45,.76));caixa(13.84,14.07,GS-.02,GS,1.92,2.04,(.2,.62,.3))
for u_ in GX:caixa(u_-.165,u_+.165,PFS,GS,0,8.05,BPIL)
for u_ in (.66,5.59,10.47,20.3):caixa(u_-.04,u_+.04,GS-.03,GS,.3,.42,(.96,.96,.94))
reg('parede_S_gin','parede sul do ginásio',[VOL_S,GE,GS],'**corrige 48,1 e depois 48,45:** com a base das esferas 29 e 30 afinada, os pilares caem em v=48,05, igual ao contato com o piso, e a parede em 48,25; barra azul até 2,86 m, junta a 5,67 m, topo a 8,05 m; pilares de 0,33 m a cada 4,94 m; armário em u 23,9-24,58; persiana azul estreita em u −4,85 a −4,45','medida')
# parede norte: azul-clara até 5,38, viga até 5,71, cobogó até 7,69, viga até 8,05
caixa(GW,GE+.2,GN-.2,GN,0,5.33,AZ_C);caixa(GW,GE+.2,GN-.2,GN-.01,5.33,5.65,AZ_C);caixa(GW,GE+.2,GN-.2,GN,7.58,8.05,CREME);caixa(GW,GE+.2,GN-.01,GN,5.33,5.65,CREME);ocl(GW,GE+.2,GN-.2,GN,0,8.05)
# etapa 3, parte 2 (cel40): a faixa creme ia até 5,6 e o cobogó começa em 5,65 (medido): ficava uma fenda de 5 cm, sem nada, por toda a
# parede (achada por aprofunda.py quando a parede sul da gaiola, que a tapava por trás em u −7,8 a −2,75, saiu). A faixa vai até 5,65
# (o cobogó se apoia nela; a foto não mede esses 5 cm e mostra creme até ≈ 5,57 nas esferas 29 e 30). Na parede leste os dois são 5,67.
for u_ in GX:caixa(u_-.17,u_+.17,GN,PFN,2.7,8.05,BPIL)
# cobogó: bloco medido de 0,2065 × 0,2035 m, dois planos com o fundo claro atrás; cor do bloco e do furo lidas em cada painel
COB=data_cobogo='data/rogacionista/cobogo_bloco.png'
def cobogo(nome,eixo,c,sg,a0,a1,z0,z1,cb,cf):
    q=np.array((a1-a0,0,0)) if eixo=='v' else np.array((0,a1-a0,0));ez=(0,0,z1-z0);P_=lambda d:((a0,c+sg*d,z0) if eixo=='v' else (c+sg*d,a0,z0))
    q=q*(a1-a0-.04)/(a1-a0);P0_=P_;P_=lambda d:tuple(np.add(P0_(d),(.02,0,0) if eixo=='v' else (0,.02,0)))  # etapa 3, parte 2: as telas entre os requadros (iam por cima deles, no plano da face: 126 raios)
    for d in (0.,.07):malha('cobogo_'+nome,cb,False,COB,P_(d),q,ez,.2065,.2035)
    P_=P0_
    if eixo=='v':caixa(a0,a1,c+sg*.14,c+sg*.16,z0,z1,cf)
    else:caixa(c+sg*.14,c+sg*.16,a0,a1,z0,z1,cf)
    # requadro
    for b_ in ((a0,a0+.02),(a1-.02,a1)):
        if eixo=='v':caixa(b_[0],b_[1],min(c,c+sg*.14),max(c,c+sg*.14),z0,z1,CREME)
        else:caixa(min(c,c+sg*.14),max(c,c+sg*.14),b_[0],b_[1],z0,z1,CREME)
PN=[(-7.8,-4.8,(.8,.42,.24),(.9,.62,.42)),(-4.45,.1,(.84,.52,.22),(.98,.86,.72)),(.44,5.04,(.55,.62,.72),(.95,.96,.98)),(5.38,9.98,(.5,.72,.8),(.97,.97,.98)),(10.32,14.92,(.72,.6,.66),(.98,.92,.97)),(15.26,19.86,(.78,.68,.72),(.97,.95,.97)),(20.2,24.8,(.85,.55,.24),(.98,.9,.78))]
for i,(a0_,a1_,cb,cf) in enumerate(PN):cobogo(f'N{i}','v',GN,-1,a0_,a1_,5.65,7.58,cb,cf)
# etapa 3, parte 2 (cel42): entre os painéis fica o pilar (o cobogó é "entre pilares"); só a parte que avança para o ginásio (GN a PFN)
# existia, e da gaiola (esfera 52) via-se um nicho de 0,34 × 0,2 m acima de 5,65 (a parede sul da gaiola o tapava; aprofunda.py)
for (_,b_,_c,_d),(a_,_e,_f,_g) in zip(PN,PN[1:]):caixa(b_,a_,GN-.2,GN,5.65,7.58,AZ_C)
caixa(PN[-1][1],GE+.2,GN-.2,GN,5.65,7.58,AZ_C)  # 21/12/2026: **furo** — depois do último painel (24,8) até a quina (GE + 0,2) não havia nada entre 5,65 e 7,58: entalhe de 0,45 × 0,2 m no canto nordeste, com céu visto de fora, a leste (frestas_raios.py: 3 grupos de 2 a 5 cm); o mesmo pilar dos vãos entre painéis (cor inferida: não há foto de fora)
cil((7.4,GN+.09,3.57),(7.4,GN+.09,3.83),.075,(.2,.22,.25),8);cil((7.4,GN+.09,3.83),(7.4,GN+.09,4.3),.075,(.8,.1,.12),8);cil((7.4,GN+.09,4.3),(7.4,GN+.09,4.45),.03,(.2,.2,.22),6);caixa(7.34,7.46,GN,GN+.012,4.62,4.75,(.9,.3,.25))
reg('extintor_N','extintor e placa na parede norte',[7.4,3.57,4.75],'elevação a 300 px/m nas 2 fotos: corpo vermelho, parte de baixo escura e mangueira; placa acima, ilegível; a mangueira não foi modelada','medida')
for a_,b_ in zip([GW]+[u_+.17 for u_ in GX],[u_-.17 for u_ in GX]+[GE]):
    malha('tela_parede_N',(.42,.47,.52),True,'tela',(a_,GN+.012,2.71),(b_-a_,0,0),(0,0,5.33-2.71),.212,.212)
reg('tela_parede_N','tela na parede norte',[GW,GE,2.71,5.33],'**o usuário vê uma espécie de rede na parede norte.** Losango com 0,15 m entre fios paralelos, medido contra a parede nas esferas 29 e 30 (`tela_contra_parede.py`), com período igual nas duas e em todo o comprimento; aparece só sobre a pintura azul-clara, de 2,7 m (topo da arquibancada) a 5,33 m, e some exatamente na viga creme acima (força de cerca de 3.000 para cerca de 750) e na faixa a 7,6-8,4 m, por isso fica presa à parede, não pendurada à frente; não aparece na parede sul; **o plano na face da parede entre pilares é suposição**, assim como a parte escondida atrás da arquibancada, que não foi posta','medida')
reg('cobogo_N','cobogó da parede norte',['7 painéis',5.65,7.58],'nas 2 fotos, de 5,65 a 7,58 m entre pilares, as mesmas alturas da parede leste (5,67 e 7,57); módulo medido por autocorrelação em 9 painéis de 2 fotos, 0,21 × 0,20 m, refinado para 0,2065 × 0,2035 m; desenho do bloco: média de 5 m de painel dobrada no módulo (`bloco_cobogo.py`); cor por painel. **O que há atrás não foi visto:** o fundo claro imita o céu da foto','medida')
# parede leste, em u=25,5; **não em 23,83**
caixa(GE,GE+.2,GN,GS+.2,0,5.67,CREME);caixa(GE,GE+.2,GN,GS+.2,7.57,8.05,CREME);ocl(GE,GE+.2,GN,GS+.2,0,8.05)
EP=[24.,30.95,36.,42.65,48.05]
for v_ in EP:caixa(PFE,GE,v_-.17,v_+.17,0,8.05,BPIL)
caixa_menos(GE-.012,GE,24.17,GS,0,2.86,AZ_B,(GE-.016,GE,42.75,47.95,0,2.86));caixa(GE-.016,GE,42.75,47.95,0,2.86,(.1,.55,.86))  # 10/12/2026 (empates depois da etapa 3): a faixa azul cede o volume do painel azul-claro, que estava por dentro dela com a mesma face em GE (193 raios)
# barra da arquibancada na parede: faixa azul em diagonal sobre triângulo claro
quad((GE-.013,GN,0),(GE-.013,24.24,0),(GE-.013,23.95,.9),(GE-.013,GN,5.),(.82,.9,.93));quad((GE-.014,GN,5.),(GE-.014,23.95,.9),(GE-.014,23.95,2.86),(GE-.014,GN,5.21),AZ_B)
PE_=[(18.71,23.71,(.85,.5,.22),(.98,.72,.42)),(24.24,30.69,(.75,.59,.48),(.98,.93,.95)),(31.05,35.9,(.7,.62,.7),(.98,.95,.98)),(36.17,42.52,(.84,.55,.25),(.95,.82,.84)),(42.93,47.95,(.85,.51,.08),(.97,.72,.28))]
for i,(a0_,a1_,cb,cf) in enumerate(PE_):cobogo(f'L{i}','u',GE,1,a0_,a1_,5.67,7.57,cb,cf)
# 13/12/2026 (frestas vistas de dentro): entre 5,67 e 7,57 a parede leste é só o cobogó, e os painéis medidos param de 7 a 12 cm
# antes dos pilares (23,71 e 23,83; 24,17 e 24,24; 30,69 e 30,78; 42,82 e 42,93): fendas abertas para fora (20 pontos de vista).
# Nas esferas 29 e 30 o cobogó encosta no pilar; o vão fica com o requadro creme, na profundidade dele (GE a GE + 0,14), como na
# parede norte, onde o espaço entre painéis já é fechado
for a0_,a1_,*_ in PE_:
    for v_ in EP:
        for p_,q_ in ((v_+.17,a0_),(a1_,v_-.17)):
            if .002<q_-p_<.2:caixa(GE,GE+.14,p_,q_,5.67,7.57,CREME)
caixa(PFE+.1,GE,30.86,42.71,7.95,8.08,AZ_G)
caixa(GE-.04,GE,43.36,45.74,.04,2.38,(.05,.3,.68));caixa(GE-.06,GE-.04,43.3,47.95,2.36,2.42,(.05,.15,.42))
for v_ in np.arange(43.45,45.7,.14):caixa(GE-.05,GE-.04,float(v_),float(v_)+.03,.04,2.38,(.03,.2,.5))
caixa(GE-.2,GE,29.5,30.26,.79,1.67,(.86,.16,.1));cil((GE-.21,29.88,1.23),(GE-.2,29.88,1.23),.11,(.25,.06,.05),10);cil((GE-.08,30.42,.8),(GE-.08,30.42,1.35),.075,(.82,.14,.1),8);caixa(GE-.02,GE,26.3,26.54,1.84,1.96,(.2,.62,.3))
caixa(GE-.08,GE,36.65,37.15,1.3,1.72,(.12,.1,.18));caixa(PFE-.03,GE,35.8,36.2,0,.65,(.93,.93,.93));caixa(PFE-.04,PFE-.03,35.8,36.2,.43,.48,(.2,.22,.3))
for v_ in (28.,29.07,31.05):cil((GE-(.25 if v_>31 else .15),v_,0),(GE-(.26 if v_>31 else .18),v_+.05,2.55),.035,(.94,.94,.92),6)
reg('parede_L_gin','parede leste do ginásio',[GE,PFE,GN,GS],'**corrige 23,83 e depois 25,5:** eu li a grade como parede, e a base das esferas estava 0,38 m longa. Agora os pilares caem em u=24,85 (correlação 0,67) e a grade em 23,5 (0,65), com corredor de 1,35 m; barra azul até 2,86 m; pilares em v 24, 30,95, 36, 42,65 e 48,05; **o usuário identifica a folha azul com trilho, em v 43,36-45,74, como armário**; hidrante e extintor em v≈29,9; barra azul mais clara de v 42,75 a 47,95, igual nas 2 fotos; 3 tubos brancos encostados, caixa escura em v≈36,9 e capa branca no pé do pilar v=36, todos de uso desconhecido; faixa em diagonal que acompanha a arquibancada','medida')
# empena leste: chapa alaranjada até o telhado
ZB=8.1;VRG=33.29;ZT=lambda v:10.3-.125*abs(v-VRG);ZS=lambda v:ZT(v)+.12
vs_=np.unique(np.r_[GN-.1,np.arange(GN,GS-.001,.25),VRG,GS,GS+.1])  # 21/12/2026: **furo** — as empenas iam de GN a 48,2 (o arange parava 5 cm antes de GS) e a faixa do topo fica em v GN − 0,1 e GS + 0,1: nos 4 cantos sobrava uma fenda de 10 cm (norte) e 15 cm (sul) para o céu, de 8,05 ao telhado; a esfera 30 via 50 px dela no canto nordeste (0,02°/px; as fotos 29 e 30 mostram os 4 cantos fechados); e a faixa que passava pela cumeeira tinha o topo reto, até 1,4 cm abaixo do telhado em VRG
for a_,b_ in zip(vs_,vs_[1:]):
    a_,b_=float(a_),float(b_);k_=math.floor((a_-GN)/.25+1e-6);c_=LAR_F if k_%2 else tuple(np.array(LAR_F)*.9);quad((GE+.1,a_,8.05),(GE+.1,b_,8.05),(GE+.1,b_,ZS(b_)),(GE+.1,a_,ZS(a_)),c_)
reg('empena_L','empena leste',[8.05,'telhado'],'esfera 29: chapa ondulada alaranjada acima da parede, atrás da última treliça','medida')
# faixa alaranjada entre o topo das paredes e o telhado, norte e sul
for v_,sg in ((GS+.1,-1),(GN-.1,1)):
    pl_v(v_,-14.4,8.05,GE+.2,8.47,LAR_F if sg<0 else tuple(np.array(LAR_F)*.8));caixa(-14.4,GE+.2,v_-.02,v_+.02,8.47,8.53,(.95,.93,.85))
    for u_ in np.arange(-8.,GE,1.):caixa_sem_face(float(u_),float(u_)+.05,min(v_,v_+sg*.03),max(v_,v_+sg*.03),8.05,8.47,(.86,.62,.28),('v0' if sg>0 else 'v1',))  # 10/12/2026: a face da nervura no plano da chapa (v_) é da chapa (2 276 raios de empate vistos de dentro e de fora)
reg('faixa_topo_gin','faixa alaranjada no topo das paredes',[8.05,8.47],'elevação a 200 px/m na esfera 30: de 8,05 a 8,47 m, nervuras a cada 1 m e friso claro em cima; material não identificado','medida')
# parede oeste
ZGB=ZDK+ELJ-.02  # 22/12/2026: topo da parede baixa do ginásio, 2 cm abaixo do piso de cima (3,04). Os 3,18 não eram medida: só acompanhavam o piso antigo, e com a laje mais baixa sobrava uma soleira de 14 cm no corredor de cima (esfera 54, az −82 a −70 e 72)
caixa(GW-.2,GW,GN,GS,ZGB,8.05,CREME);ocl(GW-.2,GW,GN,GS,ZGB,8.05)
caixa(GW-.2,GW,GN-.2,GN,ZGB,8.05,CREME)  # 21/12/2026: **furo** — a parede norte começa em GW e a oeste em GN: faltava o bloco da quina (u −8,0 a −7,8, v 18,5 a 18,7), um entalhe de 0,2 × 0,2 m visto de noroeste acima de 6 m (sondas retas; o mesmo achado da quina nordeste)
# parte baixa: face em −7,75 (varredura pelos basculantes e planta da esfera 31), topo a 3,18, onde a câmera a 3,2 m a vê de lado
caixa(-7.5,GL_,VOL_N,AV0,0,ZGB,CREME);caixa(-7.87,GL_,AV1,LV0G-.15,0,ZGB,CREME);caixa(-7.76,-7.57,AV0,AV1,2.645,ZGB,CREME);caixa(-7.57,GL_,AV0,AV1,ZGB-.1,ZGB,CREME)  # 27/12/2026: verga de 0,19 m (31); a faixa azul que havia aqui era a travessa do portão do alambrado, contada duas vezes (30: só entre os postes de v 34,35 e 38,68)
#(.04,.17,.5))  # 10/12/2026 (empates depois da etapa 3): a parede creme de v 35,7 em diante cede o volume da faixa azul (953 raios em u −7,4)
for b_ in ((-7.5,GL_,VOL_N,AV0,0,ZGB),(-7.87,GL_,AV1,LV0G-.15,0,ZGB),(-7.76,-7.57,AV0,AV1,2.645,ZGB)):ocl(*b_)
# triângulo azul-claro pintado
quad((GL_+.005,VOL_N,0),(GL_+.005,30.5,0),(GL_+.005,27.3,ZGB),(GL_+.005,VOL_N,ZGB),AZ_C);tri([(GW+.005,VOL_N,ZGB),(GW+.005,27.12,ZGB),(GW+.005,VOL_N,5.4)],AZ_C)
caixa(GW,GW+.07,27.3,27.34,ZGB,5.9,(.85,.85,.8))
JO=[(24.79,26.76,((.13,.44,.6),(.1,.2,.32),(.1,.2,.32),(.13,.44,.6))),(28.27,29.76,((.1,.45,.66),(.1,.42,.62),(.1,.34,.48),(.1,.45,.66))),(32.54,34.,((.1,.42,.72),(.08,.45,.72),(.08,.38,.6),(.1,.42,.72))),(36.95,38.44,((.04,.47,.74),(.04,.47,.74),(.04,.47,.74),(.04,.47,.74))),(40.08,42.08,((.05,.48,.78),(.05,.48,.78),(.05,.48,.78),(.05,.48,.78)))]
for a_,b_,cs_ in JO:
    z0_,z1_=3.96,5.14;caixa(GW,GW+.012,a_-.05,b_+.05,z0_-.05,z1_+.05,(.97,.97,.94));caixa(GW+.012,GW+.03,a_,b_,z0_,z1_,(.07,.2,.36));l_=(b_-a_)/4
    for k,c_ in enumerate(cs_):
        p0_=a_+k*l_;p1_=p0_+l_
        for b0_,b1_ in ((p0_,p0_+.03),(p1_-.03,p1_)):caixa(GW+.03,GW+.05,b0_,b1_,z0_,z1_,c_)
        for z_ in (z0_,z1_-.03):caixa(GW+.03,GW+.05,p0_,p1_,z_,z_+.03,c_)
        for z_ in np.arange(z0_+.05,z1_-.05,.06):caixa(GW+.03,GW+.045,p0_+.03,p1_-.03,float(z_),float(z_)+.04,c_)
for a_,b_,c_ in ((24.92,27.25,(.62,.47,.26)),(28.16,30.49,(.86,.8,.5))):
    caixa(GL_,GL_+.01,a_,b_,1.89,2.44,c_)
    for z_ in (1.89,2.41):caixa(GL_+.01,GL_+.03,a_,b_,z_,z_+.03,(.25,.22,.2))
    for v_ in np.arange(a_,b_+.01,(b_-a_)/12):caixa(GL_+.01,GL_+.03,float(v_)-.012,float(v_)+.012,1.89,2.44,(.25,.22,.2))
caixa(GL_,GL_+.18,29.96,30.62,.72,1.62,(.86,.16,.1));cil((GL_+.18,30.29,1.17),(GL_+.19,30.29,1.17),.11,(.25,.06,.05),10)
caixa(GW,GW+.14,30.57,43.,5.6,5.78,AZ_G);ocl(GW,GW+.14,30.57,43.,5.6,5.78)
reg('parede_O_gin','parede oeste do ginásio',[GW,VOL_N,GS],'**duas faces:** parte alta em u=−7,8 (varredura pelas persianas, correlação 0,72), parte baixa em −7,4 até 3,18 m (planta da esfera 31, varredura fraca pelos basculantes); o degrau fica na altura da câmera das esferas 29 e 30; é a altura do piso de cima, e as persianas têm peitoril a 0,78 m dele; 5 persianas de 4 folhas com aletas, de 3,96 a 5,14 m; 2 basculantes de 12 vãos; hidrante; trilho azul em v 30,57-43; triângulo azul-claro até v≈30,5; aletas a cada 0,06 m, valor lido em 1 janela; o que se vê atrás dos basculantes é só cor','medida')
# faixa de balaústres em arco: módulo de 0,231 m, vão de 0,13 m, de 5,98 a 6,62 m, capeamento até 6,84 m
for a_,b_ in ((GN,27.),(27.45,39.26),(39.7,GS)):
    caixa(GW,GW+.01,a_,b_,5.98,6.62,(.52,.5,.44));caixa(GW,GW+.08,a_,b_,6.62,6.84,(.92,.89,.78));caixa(GW,GW+.1,a_,b_,6.8,6.86,(.95,.93,.84));caixa(GW,GW+.08,a_,b_,5.96,6.0,(.9,.88,.78))
    for k in range(int((b_-a_)/.231)):
        c_=a_+.1155+k*.231;caixa(GW,GW+.08,c_+.065,c_+.166,6.,6.62,(.9,.87,.76))
        for s_ in (-1,1):
            for t_ in range(4):
                t0,t1=t_/4*math.pi/2,(t_+1)/4*math.pi/2;tri([(GW+.08,c_+s_*.065,6.62),(GW+.08,c_+s_*.065*math.cos(t0),6.555+.065*math.sin(t0)),(GW+.08,c_+s_*.065*math.cos(t1),6.555+.065*math.sin(t1))],(.9,.87,.76))
reg('balaustres_O','faixa de balaústres em arco',[5.98,6.84,'0,231 m'],'elevação a 250 px/m na esfera 30: 13 vãos em 3 m; 3 trechos, v 18,7-27, 27,45-39,26 e 39,7-48,25; vãos fechados no fundo, como na foto; arco de meio círculo','medida')
# empena oeste, creme
for a_,b_ in zip(vs_,vs_[1:]):
    a_,b_=float(a_),float(b_);quad((GW,a_,8.05),(GW,b_,8.05),(GW,b_,ZS(b_)),(GW,a_,ZS(a_)),CREME)
# volumes a noroeste e sudoeste
caixa(-7.5,VOL_L,GN,VOL_N,0,ZGB,(.93,.88,.76));ocl(-7.5,VOL_L,GN,VOL_N,0,ZGB);caixa(GW,VOL_L,GN,VOL_N,ZGB,5.2,(.93,.88,.76));ocl(GW,VOL_L,GN,VOL_N,ZGB,5.2);caixa(GW-.1,VOL_L+.05,GN,VOL_N+.05,5.2,5.26,(.72,.7,.62))
caixa(VOL_L,VOL_L+.03,21.17,24.49,3.63,4.77,(.06,.08,.2))
for v_ in np.arange(21.26,24.45,.18):caixa(VOL_L+.03,VOL_L+.045,float(v_),float(v_)+.035,3.63,4.77,(.9,.9,.88))
caixa(VOL_L,VOL_L+.03,18.75,19.2,2.8,4.97,(.08,.42,.76))
caixa(GL_,-6.05,VOL_N,VOL_N+.015,0,5.2,AZ_C);caixa(-7.35,-7.05,VOL_N,VOL_N+.1,0,5.2,BPIL);caixa(-5.99,-5.31,VOL_N,VOL_N+.03,0,2.2,(.02,.12,.38));caixa(-5.9,-5.4,VOL_N,VOL_N+.015,2.42,2.56,(.3,.32,.34))
cil((GL_+.3,VOL_N+.08,2.),(GL_+.3,VOL_N+.08,5.15),.03,(.88,.88,.85),6)
reg('volume_NO','volume a noroeste da quadra',[GW,VOL_L,GN,VOL_N],'esfera 30: face leste em u≈−5,2, canto em v=24,6; janela com grade em v 21,17-24,49, de 3,63 a 4,77 m; persiana azul junto à parede norte; porta azul de 0,68 m na face sul, que o usuário identifica como **armário pequeno**, sem fundo medido; a janela com grade é de **sala do andar de cima, segundo o usuário**, sem foto dela por dentro','medida')
LS_=LV0G
caixa(GL_,VOL_S-.15,LS_-.15,LS_,2.95,5.,(.93,.92,.86));caixa(GW,VOL_S-.15,LS_,GS,3.0,5.4,(.9,.88,.8))
caixa(VOL_S-.15,VOL_S,LS_-.15,GS,0,5.4,(.95,.95,.9));ocl(VOL_S-.15,VOL_S,LS_-.15,GS,0,5.4)
caixa(GW-.1,VOL_S+.05,LS_-.2,GS,5.4,5.46,(.72,.7,.62))
caixa(GW-.2,VOL_S,GS,GS+.2,5.46,8.05,CREME)  # 21/12/2026 (começa em GW − 0,2, na face de fora da parede oeste: em GW a ponta empatava com a faixa de balaústres, empates.py de fora, 3 raios): **furo** — a parede sul do ginásio (parede_x de VOL_S para leste) não passava por cima do volume do laboratório: de u −7,8 a −5,1, entre a laje dele (5,46) e o topo (8,05), havia céu. A esfera 30 (az −164 a −154, el 9,5 a 17) mostra parede branca recuada atrás do pilar de u −4,62, até a testeira marrom; no modelo os raios saíam para o céu (ceu_foto.py). A esfera 29 (az 34 a 37, el 5 a 11) mostra a mesma parede, e o modelo sem telas mostrava céu ali (a faixa de céu tem 2,5° de largura, e a erosão de 3 px do ceu_foto.py a apagava). Plano e topo das paredes vizinhas (inferida)
caixa(VOL_S,VOL_S+.03,LS_+.05,45.6,3.81,5.,(.06,.08,.2))
for v_ in np.arange(LS_+.12,45.57,.18):caixa(VOL_S+.03,VOL_S+.045,float(v_),float(v_)+.035,3.81,5.,(.9,.9,.88))
caixa(GL_,VOL_S,LS_-.17,LS_-.15,0,2.95,(.93,.92,.86));caixa(-6.15,-5.45,LS_-.19,LS_-.17,0,2.2,(.02,.12,.38));caixa(-6.05,-5.55,LS_-.185,LS_-.17,2.42,2.56,(.3,.32,.34))
reg('volume_SO','volume a sudoeste da quadra',[GW,VOL_S,LS_,GS],'esfera 30: face leste em u≈−5,1, sobre o laboratório, janela com grade em v até 45,6, de 3,81 a 5 m, de **sala do andar de cima, segundo o usuário**, sem foto dela por dentro; porta azul de 0,7 m na face norte, que o usuário identifica como **armário pequeno**, o que resolve o conflito com o quadro branco do laboratório; varredura pela grade da janela dá u≈−5,05','medida')
# ===== grades: varredura dá u=−5,2 e 23,5, simétricas em torno de 9,15; montantes iguais nas duas fotos =====
FV=[29.6,32.28,34.35,36.5,38.68,40.72,43.33];TELA='tela';REDE='rede';RF=[1.07,1.78,2.42,3.17,3.93]
def grade_baixa(u,a,b,post=(),arab=False,cor=AZ_G):
    "barras a cada 0,102 m; trilhos a 0,02, 0,30, 0,83 e 1,07 m, lidos na esfera 31 a 200 px/m"
    for k in range(int((b-a)/.102)+1):
        v_=a+k*.102;caixa(u-.008,u+.008,v_-.008,v_+.008,.02,1.07,cor)
    for z_ in (.014,.30,.83,1.07):caixa(u-.016,u+.016,a,b,z_-.014,z_+.014,cor)  # etapa 3: a barra de baixo apoiada no chão desenhado (centro em 0,02 apoiava na cerâmica a 0,006)
    for v_ in (a,b)+tuple(post):caixa(u-.028,u+.028,v_-.028,v_+.028,0,1.09,cor)
    if arab:
        for k in range(int((b-a)/.306)):
            c_=a+.153+k*.306
            for s_ in (-1,1):
                P_=[(c_,.34),(c_+s_*.05,.42),(c_+s_*.13,.56),(c_+s_*.11,.71),(c_+s_*.05,.74),(c_+s_*.02,.66)]
                for (p_,zp),(q_,zq) in zip(P_,P_[1:]):cil((u,p_,zp),(u,q_,zq),.006,cor,3)
for u_ in (UG0,UG1):
    for v_ in FV:
        if u_==UG0 and v_==36.5:caixa(u_-.03,u_+.03,v_-.03,v_+.03,2.67,3.93,AZ_G)
        else:caixa(u_-.03,u_+.03,v_-.03,v_+.03,0,3.93,AZ_G)
    for z_ in RF:
        if z_ in (1.07,3.93):
            if u_==UG0 and z_==1.07:
                for a_,b_ in ((FV[0],FV[2]),(FV[4],FV[-1])):caixa(u_-.025,u_+.025,a_,b_,z_-.025,z_+.025,AZ_G)
            else:caixa(u_-.025,u_+.025,FV[0],FV[-1],z_-.025,z_+.025,AZ_G)
        elif u_==UG0 and z_==2.42:
            for a_,b_ in ((FV[0],FV[2]),(FV[4],FV[-1])):caixa(u_-.008,u_+.008,a_,b_,z_-.008,z_+.008,(.1,.14,.3))
        elif u_==UG0 and z_==1.78:
            for a_,b_ in ((FV[0],FV[2]),(FV[4],FV[-1])):caixa(u_-.008,u_+.008,a_,b_,z_-.008,z_+.008,(.1,.14,.3))
        else:caixa(u_-.008,u_+.008,FV[0],FV[-1],z_-.008,z_+.008,(.1,.14,.3))
malha('tela_alambrado',(.62,.64,.66),True,TELA,(UG1,FV[0],1.07),(0,FV[-1]-FV[0],0),(0,0,3.93-1.07),.1,.11)
for a_,b_ in ((FV[0],FV[2]),(FV[4],FV[-1])):malha('tela_alambrado',(.62,.64,.66),True,TELA,(UG0,a_,1.07),(0,b_-a_,0),(0,0,3.93-1.07),.1,.11)
malha('tela_alambrado',(.62,.64,.66),True,TELA,(UG0,FV[2],2.67),(0,FV[4]-FV[2],0),(0,0,3.93-2.67),.1,.11)
grade_baixa(UG0,24.95,FV[2],(27.15,29.6,31.72,32.28),True);grade_baixa(UG0,FV[4],41.6,(40.72,41.4),True);grade_baixa(UG1,FV[0],FV[2],(31.72,32.28));grade_baixa(UG1,FV[4],FV[-1],(40.72,41.45));grade_baixa(VOL_S+.1,44.05,45.6)
reg('grades_quadra','grades altas com tela e grades baixas',[UG0,UG1,FV],'**corrige u=−6,6, −5,55 e 23,95:** com a base das esferas afinada, varredura em u=−5,2 (0,72) e 23,5 (0,65), simétricas em torno de 9,15, o centro da quadra; montantes lidos nas esferas 29 e 30 com até 0,1 m de diferença; tela com losango de cerca de 0,10 × 0,11 m por autocorrelação; travessas a 1,07 e 3,93 m, cabos a 1,78, 2,42 e 3,17 m; grade baixa com barras a cada 0,102 m e trilhos a 0,02, 0,30, 0,83 e 1,07 m; a oeste de v=24,95 a 43,33 (nas esferas 29 e 30; a 31 não vê esse trecho, cortada pelo batente), com montante em 27,15, com arabesco entre 0,30 e 0,83 m (desenho aproximado); a leste com vão de 34,35 a 38,68 atrás da trave, sem arabesco porque a foto não o define; folha baixa encostada no volume sudoeste','medida')
# portão: batentes e travessa grossos e duas folhas, no plano da grade oeste; as folhas ficam em malha à parte, que o teste de caminhada não trata como obstáculo
PORT=(.05,.18,.55)
caixa(UG0-.3,UG0,FV[4]-.06,FV[4]+.06,0,2.67,PORT);caixa(UG0-.3,UG0,FV[2]-.06,FV[2]+.06,0,2.67,PORT);caixa(UG0-.3,UG0,FV[2]-.06,FV[4]+.06,2.51,2.67,PORT)
desenha_laminas();print("lâminas: quinas cedidas",len(LAM_CEDE));[print("  lâmina",a_,"cede a",b_,o_) for a_,b_,o_ in LAM_CEDE]  # paredes-entidade (corredor, salas, banheiros, fachada leste, escada, rampa, sala do portão), com o acabamento de cada lado; antes de ITP0
_sem=[(k_,r[5],round((r[1]-r[0])*(r[3]-r[2])-r[6],3)) for k_,L_ in ACAB.items() for r in L_ if (r[1]-r[0])*(r[3]-r[2])-r[6]>1e-4]
_res={}
for k_,d_,a_ in _sem:_res[(d_,k_)]=_res.get((d_,k_),0.)+a_
print('acabamento sem parede (vãos de porta e janela; m²):',{f'{d_} {k_[0]}={k_[1]:g}/{k_[2]:+d}':round(a_,2) for (d_,k_),a_ in sorted(_res.items())})
ITP0=len(TI)
for a_,b_ in ((FV[2]+.07,36.49),(36.51,FV[4]-.07)):
    grade_baixa(UG0,a_,b_,(),True)
    for z_ in (1.78,):caixa(UG0-.008,UG0+.008,a_,b_,z_-.008,z_+.008,(.1,.14,.3))
    caixa(UG0-.02,UG0+.02,a_,a_+.055,0,2.5,PORT);caixa(UG0-.02,UG0+.02,b_-.055,b_,0,2.5,PORT);caixa(UG0-.02,UG0+.02,a_,b_,2.45,2.5,PORT);caixa(UG0-.02,UG0+.02,a_,b_,1.05,1.09,PORT)
    malha('tela_alambrado',(.62,.64,.66),True,TELA,(UG0,a_,1.09),(0,b_-a_,0),(0,0,2.45-1.09),.1,.11)
for z_ in (.3,1.2,2.2):
    for v_ in (FV[2]+.075,FV[4]-.085):caixa(UG0-.04,UG0+.04,v_,v_+.01,z_,z_+.1,(.2,.22,.3))
caixa(UG0-.05,UG0-.02,36.47,36.53,.9,1.15,(.3,.32,.35))
ITP1=len(TI)
reg('portao_O','portão de duas folhas na grade oeste',[UG0,FV[2],FV[4],2.67],'**o usuário identifica como portão e acredita que abre em duas folhas.** Batentes em v=34,35 e 38,68, com cerca de 0,3 m de fundo; travessa de 2,51 a 2,67 m nas esferas 29, 30 e 31; o par de montantes do meio, 0,13 m somados na esfera 31, é lido como as duas folhas se encontrando; as dobradiças e o fecho são suposição: as fotos mostram o portão fechado; **corrige** o pórtico que eu tinha posto em u=−6,8','medida')
# ===== arquibancada: ajuste das arestas nas duas fotos =====
RA,DA=.451,.814;VA=[22.19-DA*i for i in range(6)];ZA=[RA*(i+1) for i in range(6)];CRI=(.74,.73,.68);CTR=(.86,.85,.79);CNO=(.97,.96,.9)
# 10/12/2026 (inconsistências depois da etapa 3): cada degrau era três caixas sobrepostas (corpo até ZA, capa de ZA−0,002 a ZA+0,001 e
# bocel de ZA−0,03 a ZA+0,003), com faces a 1 a 3 mm umas das outras: 176 mil raios de empate vistos do ginásio (malha de pontos a 1,6 m).
# Agora são células que não se sobrepõem (corpo, corpo sob a capa, capa e bocel, com as mesmas cotas visíveis), e a arquibancada cede
# o volume às três escadas (ESC_U), que antes ficavam por dentro dela: os meios-degraus de cota ímpar sumiam no corpo e os de cota par
# (0,902; 1,804; 2,706) ficavam 1 mm abaixo da capa, piscando.
ESC_U=((-4.75,-4.),(7.88,10.12),(23.6,24.5))
def fora_esc(a,b):
    "trechos de [a, b] fora das escadas"
    r_=[];x_=a
    for e0,e1 in ESC_U:
        if e1<=x_ or e0>=b:continue
        if e0>x_:r_.append((x_,e0))
        x_=max(x_,e1)
    if x_<b:r_.append((x_,b))
    return r_
for i in range(1,6):
    v1_=VA[i-1];v0_=max(VA[i],GN);z_=ZA[i]
    for a_,b_ in fora_esc(VOL_L,GE):
        caixa(a_,b_,v0_,v1_,0,z_-.03,CRI);caixa(a_,b_,v0_,v1_-.035,z_-.03,z_-.002,CRI);caixa(a_,b_,v0_,v1_-.035,z_-.002,z_+.001,CTR);caixa(a_,b_,v1_-.035,v1_,z_-.03,z_+.003,CNO)
ocl(VOL_L,GE,GN,VA[0],0,2.71)
# banco baixo com os dois vãos sob as grades pretas
for a0_,b0_ in ((-3.96,-2.1),(.15,18.),(20.3,23.6)):
    for a_,b_ in fora_esc(a0_,b0_):  # 10/12/2026: o banco cede à escada do meio e o tampo não se sobrepõe ao corpo (faces de 0,44 a 0,445 iguais)
        caixa(a_,b_,VA[0],22.82,0,.44,(.55,.63,.69));caixa(a_,b_,VA[0],22.82,.44,.449,(.82,.9,.93))
# escadas: meio degrau de 0,225 × 0,407 m; um sim, um não em amarelo
YEL=(.93,.76,.1)
for u0_,u1_ in ((-4.75,-4.),(7.88,10.12),(23.6,24.5)):
    for i in range(12):
        v1_=23.01-i*.407;v0_=max(v1_-.407,GN);z_=(i+1)*.2255
        if v1_<=GN+1e-6:continue  # 10/12/2026: o meio-degrau 11 (v 18,13 a 18,53) fica além da parede norte (GN=18,7); com v0 cortado em GN a caixa saía invertida, dentro da parede, com a face no plano dela (1 403 raios quando a arquibancada deixou de cobri-la)
        caixa(u0_,u1_,v0_,v1_,0,z_,YEL if i%2==0 else (.78,.77,.72))
reg('arquibancada','arquibancada',[VOL_L,GE,GN,22.82],'**corrige** 6 degraus de 0,75 × 0,45 até v=20: 5 espelhos ajustados em 10 arestas, resíduo de 1,5 cm: espelho de 0,451 m e piso de 0,814 m, topo a 2,71 m; o último espelho fica em v=18,93 e sobra um piso estreito de 0,23 m até a parede, em 18,7; banco baixo de 0,445 m na frente, com 2 vãos em u −2,1 a 0,15 e 18 a 20,3; escadas contra os volumes e no meio; a altura do meio degrau é a metade do espelho, e a alternância amarela foi contada em parte','medida')
# grades pretas sobre a arquibancada
for a_,b_ in ((-2.6,.6),(17.5,20.75)):
    for k in range(int((b_-a_)/.11)+1):
        u_=a_+k*.11;cil((u_,21.6,.92),(u_,21.6,2.),.008,(.08,.08,.1),3)
    for z_ in (.95,2.02):cil((a_,21.6,z_),(b_,21.6,z_),.02,(.08,.08,.1),4)
    for u_ in (a_,(a_+b_)/2,b_):cil((u_,21.6,.9),(u_,21.6,2.16),.03,(.08,.08,.1),5)
reg('grades_arquibancada','grades pretas na arquibancada',[-2.6,.6,17.5,20.75],'triangulação nas esferas 29 e 30: 2 trechos simétricos em torno de u=9,1, em v≈21,6, de 1,05 a 2,16 m, base no piso de 0,90 m; acima dos vãos do banco; 3 montantes','medida')
# corrimãos
CRM=(.28,.3,.33)
for dz in (0,-.11):
    PT=[(24.14,1.26),(22.5,1.38),(21.,1.8),(19.5,2.35),(18.29,2.86)]
    for (a_,za_),(b_,zb_) in zip(PT,PT[1:]):cil((VOL_L+.08,a_,za_+dz),(VOL_L+.08,b_,zb_+dz),.02,CRM,5)
    cil((GE-.08,19.07,3.48+dz),(GE-.08,22.4,.79+dz),.02,CRM,5)
for u_ in (8.65,9.35):
    cil((u_,22.2,1.15),(u_,19.3,2.6),.02,(.3,.34,.42),5);cil((u_,22.2,.5),(u_,22.2,1.15),.02,(.3,.34,.42),5);cil((u_,19.3,2.),(u_,19.3,2.6),.02,(.3,.34,.42),5)
reg('corrimaos_arq','corrimãos da arquibancada',['2 duplos',8.65,9.35],'corrimãos duplos nas paredes lidos nas elevações; os 2 do meio, pela esfera 30, com posição estimada a ±0,3 m','medida')
# ===== traves =====
QBR=(.96,.96,.93);G_L,G_H,G_F=1.54,2.05,1.1
def trave(u,v,du,dv,nu,nv):
    "u,v: centro da linha do gol; (du,dv): largura; (nu,nv): para trás; medidas na elevação de cada trave, no plano triangulado"
    q=np.array((du,dv),float);n_=np.array((nu,nv),float);c_=np.array((u,v),float);a_=c_-q*G_L;b_=c_+q*G_L;ra=a_+n_*G_F;rb=b_+n_*G_F;e_=.04
    def bar(p,q_):cil(p,q_,e_,QBR,6)
    for p_ in (a_,b_):bar((*p_,0),(*p_,G_H))
    bar((*a_,G_H),(*b_,G_H));bar((*a_,.02),(*ra,.02));bar((*b_,.02),(*rb,.02));bar((*ra,.02),(*rb,.02))
    for p_,r_ in ((a_,ra),(b_,rb)):cil((*p_,G_H),(*r_,.02),.02,QBR,5)
    malha('tela_rede_gol',(.97,.97,.95),True,REDE,(*a_,G_H),(*(b_-a_),0),(*(ra-a_),.02-G_H),.115,.115);malha('tela_rede_gol',(.97,.97,.95),True,REDE,(*a_,.012),(*(b_-a_),0),(*(ra-a_),0),.115,.115)
    for p_,r_ in ((a_,ra),(b_,rb)):
        for s_ in np.arange(0,1.001,.12):cil((*(p_+(r_-p_)*s_),G_H-(G_H-.02)*s_),(*(p_+(r_-p_)*s_),.02),.003,(.92,.92,.9),3)
trave(1.95,26.3,1,0,0,-1);trave(15.96,26.3,1,0,0,-1);trave(2.08,46.7,1,0,0,1);trave(16.1,46.7,1,0,0,1)
trave(22.24,36.55,0,1,1,0);trave(-3.84,36.48,0,1,-1,0)
reg('traves','6 traves',['u 1,95 e 15,96 em v=26,3','u 2,08 e 16,1 em v=46,7','v 36,48 em u=−3,84','v 36,55 em u=22,24'],'**corrige** v=25,95 e 47: posição por triangulação das 2 fotos, que dá v=26,33 e 46,63 e dú ≈ 0, e bate com as linhas de fundo medidas (26,26 e 46,77): as traves ficam sobre a linha; eu tinha afastado as traves ajustando pela conferência, sem triangular; elevação nesses planos: largura de 3,06 a 3,13 m de eixo a eixo, média 3,08; travessão a cerca de 2,05 m; fundo de 1 a 1,3 m pelo quadro de baixo, média 1,1; redes de malha de cerca de 11,5 cm (27 malhas na largura, vista de frente na esfera 30), com o fundo inclinado do travessão ao quadro de baixo e a parte que fica no piso; as laterais da rede são fios verticais','medida')
def tabela(c,n_,q,z0,z1,w,hi,zi0,zi1,zaro,caro,frm=(.1,.11,.13),ire=(.8,.12,.3),barras=True,placa=None):
    "hi: meia largura do quadrado; zi0, zi1: alturas do quadrado; zaro: altura do aro; placa: cor da chapa do aro, quando o aro está abaixo do quadrado"
    c=np.array(c,float);n_=np.array(n_,float);q=np.array(q,float);P0_=c-q*w/2;P1_=c+q*w/2;GL.append(((*P0_,z0),(*P1_,z0),(*P1_,z1),(*P0_,z1)))
    for a_,b_ in (((*P0_,z0),(*P1_,z0)),((*P0_,z1),(*P1_,z1)),((*P0_,z0),(*P0_,z1)),((*P1_,z0),(*P1_,z1))):cil(a_,b_,.03,frm,5)
    i0,i1=c-q*hi,c+q*hi
    for a_,b_ in (((*i0,zi0),(*i1,zi0)),((*i0,zi1),(*i1,zi1)),((*i0,zi0),(*i0,zi1)),((*i1,zi0),(*i1,zi1))):cil(a_,b_,.02,ire,4)
    if barras:
        for b_ in (i0,i1):cil((*b_,z0),(*b_,z1),.012,frm,4)
    if placa is not None:
        q0_=c-q*hi+n_*.012;q1_=c+q*hi+n_*.012;quad((*q0_,zaro-.02),(*q1_,zaro-.02),(*q1_,zi0),(*q0_,zi0),placa)
    r_=c+n_*.4;Z=zaro
    for i in range(16):
        t0,t1=i/16*2*np.pi,(i+1)/16*2*np.pi;cil((r_[0]+.225*math.cos(t0),r_[1]+.225*math.sin(t0),Z),(r_[0]+.225*math.cos(t1),r_[1]+.225*math.sin(t1),Z),.012,caro,4)
        cil((r_[0]+.225*math.cos(t0),r_[1]+.225*math.sin(t0),Z),(r_[0]+.13*math.cos(t0+.2),r_[1]+.13*math.sin(t0+.2),Z-.42),.003,(.97,.97,.95),3)
    cil((*(c+n_*.02),Z),(*(c+n_*.18),Z),.02,caro,4)
AR_F=(.95,.62,.1);AR_D=(.86,.62,.58);PL_C=(.48,.46,.42);AC=(.3,.32,.3)
TN=[(1.99,27.3,3.05,AR_F,None),(16.,27.3,2.92,AR_D,PL_C)];TS=[(2.03,46.65,3.01,AR_F,None),(16.11,46.65,2.89,AR_D,PL_C)]
for u_,v_,za_,ca_,pl_ in TN:
    tabela((u_,v_),(0,1),(1,0),2.74,3.89,1.775,.265,3.09,3.59,za_,ca_,placa=pl_)
    us_=1.96 if u_<9 else 15.98
    cil((us_,25.15,0),(us_,25.15,1.83),.125,(.06,.2,.72),8);cil((us_,25.15,1.83),(us_,25.15,2.95),.05,(.12,.1,.3),6);cil((u_-.3,v_,3.25),(us_-.3,25.15,2.95),.03,(.12,.12,.2),5);cil((u_+.3,v_,3.25),(us_+.3,25.15,2.95),.03,(.12,.12,.2),5);cil((u_,v_,2.8),(us_,25.15,2.4),.035,(.12,.12,.2),5)
for u_,v_,za_,ca_,pl_ in TS:
    tabela((u_,v_),(0,-1),(1,0),2.69,3.91,1.875,.27,3.04,3.585,za_,ca_,placa=pl_)
    for s_ in (-.63,.63):
        for z_ in (2.75,3.88):cil((u_+s_,v_,z_),(u_+s_,GS,z_),.022,AC,5)
        for w_ in (v_,47.,47.62,GS):cil((u_+s_,w_,2.75),(u_+s_,w_,3.88),.022,AC,5)
        cil((u_+s_,v_,2.75),(u_+s_,47.,3.88),.016,AC,4);cil((u_+s_,47.,2.75),(u_+s_,GS,3.88),.016,AC,4)
    for z_ in (2.75,3.88):cil((u_-.63,v_,z_),(u_+.63,v_,z_),.018,AC,4);cil((u_-.63,GS,z_),(u_+.63,GS,z_),.018,AC,4)
for u_,sg,uw,vc_ in ((21.51,-1,UG1,36.59),(-3.11,1,UG0,36.48)):
    tabela((u_,vc_),(sg,0),(0,1),2.575,3.76,1.77,.295,2.83,3.26,2.86,AR_F,(.93,.9,.78),(.92,.86,.62),False)
    for k_ in range(6):
        t_=k_/6*2*np.pi;p_=np.array((u_+sg*.4+.225*math.cos(t_),vc_+.225*math.sin(t_)));caixa(p_[0]-.025,p_[0]+.025,p_[1]-.025,p_[1]+.025,2.84,2.885,(.96,.82,.12))
    for s_ in (-.65,.65):
        for z_ in (2.7,3.62):cil((u_,vc_+s_,z_),(uw,vc_+s_*1.4,z_+.1),.025,(.92,.9,.8),5)
        cil((u_,vc_+s_,3.76),((20.03 if sg<0 else .27),vc_+s_,ZB),.007,(.35,.32,.3),3)
reg('tabelas','6 tabelas',['norte em v=27,3','sul em v=46,65','u −3,11 e 21,51'],'**corrige o aro:** 3 alturas diferentes, lidas em elevação a 400 px/m no plano de cada aro: 3,01 a 3,07 m nas 2 tabelas de u≈2, 2,89 a 2,92 m nas 2 de u≈16, com chapa cinza entre o quadrado e o aro, e 2,85 a 2,86 m nas 2 das pontas, medidas em fotos diferentes; **o usuário confirma que o desnível existe**; tamanhos: norte 1,775 × 1,15 m, sul 1,875 × 1,22 m e pontas 1,77 × 1,185 m; a diferença entre norte e sul pode ser erro de plano: se forem iguais, a sul fica mais perto da trave; posição por triangulação; ao norte, poste com proteção azul em v=25,15 até 1,83 m e braços; ao sul, estrutura até a parede, **lida de lado nas 2 tabelas** (esfera 29 na de u≈2, esfera 30 na de u≈16, nos planos laterais retificados): montantes em v≈46,65, 47, 47,62 e na parede, banzos a cerca de 2,75 e 3,88 m, diagonal longa de (47; 2,75) até a parede a 3,88 e outra no primeiro quadro; espessura das barras estimada; nas pontas, braços até a grade e tirantes até a treliça, de ligação estimada','medida')
# divisão entre as quadras e rede na frente da arquibancada
RD_U,RD_V0,RD_V1=9.13,27.6,45.4
malha('tela_rede_alta',(1.,1.,1.),True,'redef',(RD_U,RD_V0,0),(0,RD_V1-RD_V0,0),(0,0,ZB),.126,.126)
cil((RD_U,RD_V0,ZB-.02),(RD_U,RD_V1,ZB-.02),.008,(.75,.55,.35),3);cil((RD_U,36.5,0),(RD_U,36.5,ZB),.006,(.75,.55,.35),3)
reg('rede_divisoria','rede de divisão entre as quadras',[RD_U,RD_V0,RD_V1,ZB],'**medida pela tela contra as paredes**, não pela varredura entre as esferas 29 e 30, que é enganosa aqui: as duas esferas são quase simétricas em torno de u=9,2, e o fundo coincide no plano de simetria mesmo sem tela. A esfera 30 vê o losango contra a parede leste com período de 0,30 m, e a 29 contra a oeste com 0,309 m, de lados opostos; resolvido junto, dá a tela em u=9,13 e malha de 0,089 m entre fios paralelos; visível até a faixa de 6,9 a 8 m na parede oeste, então chega à treliça; ponta sul em v≈45,3 a 45,5, onde o losango some contra a parede sul nas 2 esferas; **ponta norte suposta** por simetria em torno do meio da quadra (36,5), porque a parede norte tem outro losango que se mistura; pé da rede caído no piso de 28,2 a 40,5; o usuário não sabe se a divisão existe','medida')
RCP=[(9.05,28.2),(8.9,30.),(8.8,32.),(8.75,33.5),(8.85,35.3),(8.95,36.2),(8.85,37.6),(8.9,39.5),(9.,40.5)]
for (a_,b_),(c_,d_) in zip(RCP,RCP[1:]):cil((a_,b_,.019),(c_,d_,.019),.02,(.16,.16,.2),5)  # etapa 3: no chão desenhado (centro a 0,03 apoiava no piso do bloco N a 0,01; o pentágono de 2 cm tem o vértice de baixo a 1,9 cm do centro)
caixa(8.87,9.33,28.2,28.87,.012,.09,(.12,.12,.16))
reg('rede_no_piso','pé da rede, caído no piso',RCP,'traçado na planta das esferas 29 e 30, igual nas duas; maço mais grosso em v 28,2-28,9; altura e forma estimadas','medida')
# ===== treliças de duas águas, cumeeira em v=33,25 =====
NM=[0.,1.92,3.84,5.76,7.6,9.5];NF=[10.45,11.35,12.25,13.1,14.,14.85]
def rb(p0,p1,e,col=RUST):cil(p0,p1,e,col,4)
for u_ in GX:
    for s_ in (-1,1):
        Vv=lambda d:VRG+s_*d;ZTr=lambda d:10.3-.125*d
        dm_=14.85 if s_>0 else min(14.85,VRG-(GN-.1)-.02)  # 21/12/2026: a cumeeira (33,29) não fica no meio das paredes (18,7 e 48,25); com 14,85 para os dois lados a metade norte passava 0,16 m além da testeira de v 18,6 e os banzos e o último montante apareciam por fora como tocos marrons (atravessa.py: 29 grupos, até 140 pontos de vista); ao norte ela para 2 cm antes da testeira
        rb((u_,Vv(0),ZB),(u_,Vv(dm_),ZB),.06);rb((u_,Vv(0),10.3),(u_,Vv(dm_),ZTr(dm_)),.07)
        for d in NM:rb((u_,Vv(d),ZB),(u_,Vv(d),ZTr(d)),.04 if d!=7.6 else .06)
        for d in NF:
            if d<=dm_:rb((u_,Vv(d),ZB),(u_,Vv(d),ZTr(d)),.025)
        for d0,d1 in ((0.,1.92),(3.84,1.92),(3.84,5.76),(7.6,5.76),(9.5,7.6)):rb((u_,Vv(d0),ZTr(d0)),(u_,Vv(d1),ZB),.03)
        for d0,d1 in ((5.76,6.68),(1.92,2.88),(7.6,8.55)):
            rb((u_,Vv(d0),ZTr(d0)),(u_,Vv(d1),(ZTr(d1)+ZB)/2),.02);rb((u_,Vv(d1),ZTr(d1)),(u_,Vv(d1),(ZTr(d1)+ZB)/2),.018)
        for d0,d1 in zip([9.5]+NF[:-1],NF):
            if d1<=dm_:rb((u_,Vv(d1),ZTr(d1)),(u_,Vv(d0),ZB),.02)
reg('trelicas_ginasio','7 treliças de duas águas',[GX,10.3,ZB],'**corrige o arco e a altura:** plano de cada treliça retificado nas 2 esferas; banzo de baixo reto a 8,1 m, de cima de 10,3 m na cumeeira a cerca de 8,45 m na parede, caimento de 12,5%; cumeeira em v≈33,29; montantes a cada 1,92 m, com emenda em ±7,6 m, e a cada 0,9 m nas pontas; desenho das diagonais lido na treliça u=10,15 ao sul e espelhado ao norte','medida')
for d in [.45]+[1.92*k for k in range(1,8)]:
    for s_ in (-1,1):
        v_=VRG+s_*d;z_=ZT(v_)+.03;caixa_sem_face(GW,GE,v_-.05,v_+.05,z_-.06,z_+.06,RUST2,('u0',))  # 10/12/2026 (empates depois da etapa 3): a ponta da terça no plano da empena oeste (u=GW) é da empena (305 raios)
reg('tercas_gin','terças do telhado',['1,95 m'],'retas ao longo de u na planta retificada do telhado (`forro_ginasio.py`) e cruzando os nós da treliça; **o espaçamento lido na planta, cerca de 2 m, e o dos nós, 1,92 m, foram tomados como iguais**','medida')
# telhado ondulado: nervuras de 0,25 m ao longo do caimento
TE0,TE1,RV0,RV1=-14.4,26.6,GN-.3,50.;us_=np.arange(TE0,TE1,.25)
for i,a_ in enumerate(us_):
    a_=float(a_);b_=a_+.25;c_=(.6,.58,.52) if i%2 else (.5,.49,.44)
    for p_,q_ in ((RV0,VRG),(VRG,RV1)):quad((a_,p_,ZS(p_)),(b_,p_,ZS(p_)),(b_,q_,ZS(q_)),(a_,q_,ZS(q_)),c_)
reg('telhado_ginasio','telhado do ginásio',[TE0,TE1,RV0,RV1],'duas águas; contorno na foto aérea de 2016 corrigida; a foto aérea põe a borda norte em v≈19 e as paredes dão 18,7 a 18,85, e a sul deixa 1,75 m de beiral, o mesmo a leste; alturas pela treliça','medida')
# telhas translúcidas: planta retificada, faixas de 0,85 m; a posição mudou desde a foto de 2016
TLC=(.97,.97,.92)
for uc,a_,b_ in ((-2.25,18.75,21.6),(7.35,18.75,21.6),(18.5,18.75,21.6),(-2.25,26.,33.),(2.55,26.,VRG),(2.55,VRG,41.),(12.95,33.45,41.),(18.5,26.,33.),(23.9,VRG,41.),(23.9,31.,VRG),(-2.25,45.,48.1),(7.35,45.2,48.1),(18.5,45.,48.1)):
    p0_,p1_=uc-.4,uc+.4;quad((p0_,a_,ZS(a_)-.02),(p1_,a_,ZS(a_)-.02),(p1_,b_,ZS(b_)-.02),(p0_,b_,ZS(b_)-.02),TLC)
reg('telhas_translucidas','13 faixas de telha translúcida',['0,8 m','u −2,25 a 23,9'],'planta do telhado nas 2 esferas, com até 0,25 m de diferença em u depois de afinar a base, média usada; difere da foto de 2016, que mostra 5 faixas de v≈28,5 a 40,5 em outras posições; vale a foto de 02/2024','medida')
# luminárias
LUM=[(.27,23.45),(10.02,23.54),(19.95,23.42),(5.15,28.31),(15.12,28.61),(.27,33.26),(10.09,33.26),(20.03,33.26),(5.26,38.17),(15.07,38.15),(.27,42.96),(10.01,43.07),(20.12,43.26)]
for u_,v_ in LUM:
    cil((u_,v_,7.86),(u_,v_,ZB),.04,(.3,.3,.32),5);cil((u_,v_,7.74),(u_,v_,7.86),.2,(.7,.71,.74),10)
    for i in range(10):
        t0,t1=i/10*2*np.pi,(i+1)/10*2*np.pi;tri([(u_,v_,7.735),(u_+.17*math.cos(t1),v_+.17*math.sin(t1),7.735),(u_+.17*math.cos(t0),v_+.17*math.sin(t0),7.735)],(1.,1.,.98))
reg('luminarias_gin','13 luminárias',LUM,'triangulação das manchas claras nas esferas 29 e 30 (`luminarias_ginasio.py` e planta do telhado): 10 pares com alturas de 7,74 a 7,89 m, em grade de quincunce sobre os eixos das treliças; (0,27; 23,45), (0,27; 33,26) e (20,03; 33,26) são lidas em uma só foto e completam a grade','medida')
# ===== pátio coberto: paredes, divisória, tatames e móveis peça por peça =====
# 27/12/2026: **refeito inteiro.** As câmeras 35, 36 e 37 estão a 1,865 m do piso, e não a 1,75 (patio_coberto_conjunto.py: 1,850 ± 0,024, por duas pistas independentes, os pilares do ginásio e a parede do corredor),
# e a 36 estava 1,1 m fora em relação à 37. O pátio era 6,6% pequeno e a janela comprida era a mesma janela lida duas vezes. Leituras nas elevações, na planta do piso e na do telhado com as poses novas.
PV0,PV1,PU0,PU1,PU2=48.45,53.18,CSE+.155,20.35,(26.5 if geo.FUNDO_NOVO else 22.7);ZPN,ZPS=4.25,3.37;BPC=(.93,.93,.92);TEL_P=(.86,.86,.84);AZ_P=(.04,.2,.55);AZUL_V=(.05,.18,.55);ZAJ=1.47;AJC=(.94,.93,.89);PNC=(.86,.88,.9);RDP=(.78,.73,.64)
PILN=(-9.70,-4.65,.30,5.20,10.18,15.27);PILS=(-14.45,-11.61,-8.36,-5.19,-1.99,1.26,4.18,7.30,10.74,13.87,17.);VIGP=(-14.45,-9.9,-5.,.25,4.9,9.45,14.5,19.4)
pisoq('lajota30',PU0,PU1,PV0,PV1,.006)
ZPC=lambda v:ZPN+(ZPS-ZPN)*((v-PV0)/(PV1-PV0))   # chapa reta: as terças saem retas e nos mesmos lugares na planta do telhado das três esferas
def disco_p(c,eixo,r_,col,n=24):
    "disco visto dos dois lados; eixo 'u' ou 'v' = normal (o cil() não tem tampa: sem isto as camas elásticas e o visor do hidrante ficavam vazados)"
    A_=[(r_*math.cos(i/n*2*np.pi),r_*math.sin(i/n*2*np.pi)) for i in range(n+1)];f_=(lambda a,b:(c[0],c[1]+a,c[2]+b)) if eixo=='u' else (lambda a,b:(c[0]+a,c[1],c[2]+b))
    for (a0,b0),(a1,b1) in zip(A_,A_[1:]):tri([c,f_(a0,b0),f_(a1,b1)],col);tri([c,f_(a1,b1),f_(a0,b0)],col)
def com_furos(b,furos,faz):
    P_=[b]
    for f in furos:P_=[q for p_ in P_ for q in _menos(p_,f)]
    for p_ in P_:faz(*p_)
def placa_saida(u_,v_,z_,sg):caixa(u_-.13,u_+.13,v_,v_+sg*.012,z_-.06,z_+.06,(.12,.5,.25));caixa(u_-.09,u_-.01,v_+sg*.012,v_+sg*.014,z_-.012,z_+.012,(.92,.96,.92));caixa(u_+.03,u_+.1,v_+sg*.012,v_+sg*.014,z_-.04,z_+.04,(.92,.96,.92))
# parede sul: azulejo, pintura, pilaretes, grade até o telhado
caixa(PU0,PU2,PV1,PV1+.15,0,2.9,BPC);ocl(PU0,PU2,PV1,PV1+.15,0,2.9)
caixa(PU0,PU1,PV1-.006,PV1,.07,ZAJ,AJC);caixa(PU0,PU1,PV1-.006,PV1,ZAJ,2.9,PNC);caixa(PU0,PU1,PV1-.012,PV1,0,.07,RDP)
for u_ in PILS:
    a_=max(PU0,u_-.143);caixa(a_,u_+.143,PV1-.09,PV1-.006,0,ZAJ,AJC);caixa(a_,u_+.143,PV1-.09,PV1-.006,ZAJ,2.82,PNC)
caixa(-13.97,-12.,PV1-.03,PV1-.006,.73,1.91,(.6,.6,.62));caixa(-13.94,-12.03,PV1-.034,PV1-.03,.76,1.88,(.97,.97,.95));caixa(-13.4,-12.6,PV1-.07,PV1-.034,.735,.755,(.6,.6,.62))
HV_=PV1-.13;caixa(-3.52,-3.02,HV_,PV1-.006,.83,1.64,(.78,.1,.09));caixa(-3.49,-3.05,HV_-.004,HV_,.86,1.61,(.72,.08,.07));cil((-3.27,HV_-.004,1.38),(-3.27,HV_-.012,1.38),.09,(.75,.76,.76),14);disco_p((-3.27,HV_-.012,1.38),'v',.09,(.75,.76,.76));caixa(-3.42,-3.12,HV_-.008,HV_-.004,1.06,1.27,(.96,.96,.95))
PV_=PV1-.05;cil((-2.93,PV_,1.42),(-2.93,PV_,2.83),.03,(.72,.1,.1),8);cil((PU0,PV_,2.83),(-2.93,PV_,2.83),.03,(.72,.1,.1),8);cil((-3.02,PV_,1.42),(-2.93,PV_,1.42),.03,(.72,.1,.1),8)
CDT=(.3,.3,.32);cil((-3.75,PV1-.02,1.45),(-3.75,PV1-.02,2.36),.01,CDT,5);cil((-3.75,PV1-.02,2.44),(-3.77,PV1-.02,2.7),.012,CDT,5);cil((-3.77,PV1-.02,2.7),(-3.95,PV1-.02,2.77),.012,CDT,5)
caixa(-3.79,-3.71,PV1-.05,PV1-.006,2.36,2.44,(.8,.12,.1));cil((-3.75,PV1-.05,2.42),(-3.75,PV1-.07,2.42),.025,(.95,.95,.93),8);caixa(-3.8,-3.7,PV1-.05,PV1-.006,1.35,1.45,(.9,.88,.86));caixa(-3.78,-3.72,PV1-.054,PV1-.05,1.37,1.43,(.75,.1,.1))
for u_,z_ in ((-3.87,2.4),(-3.89,1.39),(-3.27,1.79)):caixa(u_-.06,u_+.06,PV1-.012,PV1-.006,z_-.065,z_+.065,(.78,.15,.1));caixa(u_-.03,u_+.03,PV1-.014,PV1-.012,z_-.03,z_+.03,(.95,.9,.85))
placa_saida(-8.36,PV1-.09,1.87,-1);placa_saida(1.55,PV1-.006,1.86,-1);placa_saida(10.74,PV1-.09,1.86,-1)
GVS=PV1+.07
for k in range(int((PU2-PU0)/.213)):
    u_=PU0+.1+.213*k;cil((u_,GVS,2.9),(u_,GVS,3.34),.008,AZ_P,3)
for z_,r_ in ((2.92,.018),(3.17,.012),(3.34,.022)):cil((PU0,GVS,z_),(PU2,GVS,z_),r_,AZ_P,4)
for u_ in VIGP:caixa(max(PU0,u_-.05),u_+.05,GVS-.05,GVS+.05,2.9,3.3,AZ_P)
reg('parede_S_patio','parede sul do pátio coberto',[PU0,PU1,PV1],'**27/12/2026, refeita com as poses novas (era v 52,80).** Elevações das esferas 37, 36 e 35 no plano v 53,18: azulejo até 1,47 m, pintura até 2,90, 11 pilaretes de 0,29 × 0,09 m a cada 3,1 a 3,4 m, até 2,82 m; quadro branco de −13,97 a −12,00 (0,73 a 1,91 m); caixa de hidrante de −3,52 a −3,02 (0,83 a 1,64 m) com visor redondo e aviso; cano vermelho subindo em −2,93 e correndo a 2,83 m até a parede oeste; sirene, acionador e conduíte em −3,75; placas de saída em −8,36, 1,55 e 10,74; grade azul de 2,90 m ao telhado, barras a cada 0,21 m (36). **O fim do corredor, medido só pela 38, dá a mesma divisa: v 53,20.** Na 35 a faixa sul da panorâmica lê o topo 0,2 m mais baixo (emenda da foto); valem a 36 e a 37','medida')
# parede norte (a mesma parede do laboratório, a oeste, e do ginásio, a leste)
NIC=((-14.19,-10.30,1.475,2.49),(-9.557,-8.27,2.07,2.58),(-7.44,-4.793,2.08,2.59))  # rebaixos: o das duas janelas do laboratório, o do basculante dele e o da janela comprida
FN_=[(a_,b_,PV0-.15,PV0,z0_,z1_) for a_,b_,z0_,z1_ in NIC]
for a_,b_ in ((PU0,PU1),(PU1,PU2)):com_furos((a_,b_,PV0-.15,PV0,0,ZPN),FN_,lambda *q:parede_x(*q,BPC,'patio','v',1))
ocl(PU0,PU2,PV0-.15,PV0,0,ZPN);com_furos((PU0,PU1,PV0,PV0+.006,.07,ZAJ),(),lambda *q:caixa(*q,AJC));caixa(PU0,PU1,PV0,PV0+.012,0,.07,RDP)
JAZ,VFR=(.05,.2,.55),PV0-.095  # janelas azuis, no fundo do rebaixo
def jan_lab(a_,b_,z0_,z1_):
    "janela do laboratório vista do pátio: duas folhas de veneziana corridas para os lados, vão no meio e grade ornamental por fora"
    c_,d_=a_+(b_-a_)*.3,b_-(b_-a_)*.27
    for q in ((a_,a_+.05,z0_,z1_),(b_-.05,b_,z0_,z1_),(a_+.05,b_-.05,z0_,z0_+.05),(a_+.05,b_-.05,z1_-.05,z1_)):caixa(q[0],q[1],VFR-.05,VFR,q[2],q[3],JAZ)
    for p0_,p1_ in ((a_+.05,c_),(d_,b_-.05)):
        caixa(p0_,p1_,VFR-.05,VFR-.035,z0_+.05,z1_-.05,(.04,.15,.42))
        for z_ in np.arange(z0_+.07,z1_-.08,.045):caixa(p0_+.03,p1_-.03,VFR-.035,VFR-.02,float(z_),float(z_)+.025,JAZ)
    n_=7;w_=(b_-a_-.1)/n_;g_=(.06,.14,.34);zz_=np.linspace(z0_+.05,z1_-.05,5)  # módulo lido na 37: barras a cada 0,2 m, cinco alturas, losangos de duas colunas por duas linhas (as volutas ficam de fora)
    for k in range(n_+1):cil((a_+.05+w_*k,VFR+.012,z0_+.02),(a_+.05+w_*k,VFR+.012,z1_-.02),.005,g_,4)
    for z_ in zz_[1:4]:cil((a_+.03,VFR+.012,float(z_)),(b_-.03,VFR+.012,float(z_)),.004,g_,4)
    for k in range(n_):
        for m in range(4):
            x0_,x1_=a_+.05+w_*k,a_+.05+w_*(k+1);p_,q_=(float(zz_[m]),float(zz_[m+1])) if (k+m)%2 else (float(zz_[m+1]),float(zz_[m]));cil((x0_,VFR+.012,p_),(x1_,VFR+.012,q_),.004,g_,4)
def jan_alta(a_,b_,z0_,z1_,mont,vid):
    "basculante azul de vidro fosco no fundo do rebaixo, com travessa no meio"
    caixa(a_,b_,VFR-.05,VFR-.03,z0_,z1_,vid);zm_=(z0_+z1_)/2
    for q in ((a_,b_,z1_-.05,z1_),(a_,b_,z0_,z0_+.04),(a_,b_,zm_-.025,zm_+.025)):caixa(q[0],q[1],VFR-.03,VFR,q[2],q[3],JAZ)
    for u_ in mont:
        for p0_,p1_ in ((z0_+.04,zm_-.025),(zm_+.025,z1_-.05)):caixa(max(a_,u_-.025),min(b_,u_+.025),VFR-.03,VFR,p0_,p1_,JAZ)
JLAB=((-14.16,-12.60,1.49,2.48),(-11.81,-10.31,1.49,2.48))
for a_,b_,z0_,z1_ in NIC:com_furos((a_,b_,PV0-.15,PV0-.147,z0_,z1_),[(q[0],q[1],PV0-.2,PV0,q[2],q[3]) for q in JLAB],lambda *q:caixa(*q,(.8,.8,.76)))  # fundo do rebaixo; as duas janelas do laboratório são vãos de verdade (27/12/2026)
for q_ in JLAB:jan_lab(*q_)
jan_alta(-9.32,-8.27,2.07,2.58,(-9.3,-8.29),(.62,.63,.58));jan_alta(-7.44,-4.793,2.08,2.59,(-7.42,-6.87,-6.03,-5.21),(.6,.66,.66))
for u_ in PILN:
    com_furos((u_-.143,u_+.143,PV0+.006,PV0+.17,0,ZPC(PV0+.17)-.02),(),lambda *q:(caixa(*q[:4],0,ZAJ,AJC),caixa(*q[:4],ZAJ,q[5],BPC)))
def ventilador(u_,z_,v_,sg):
    "ventilador de parede preto: base no reboco (u_, z_), braço, cubo 0,10 m acima e 0,40 m à frente, grade de 0,36 m (36 e 35 dão o mesmo cubo)"
    P_=(.1,.1,.11);h_=(u_,v_+sg*.4,z_+.1);cil((u_,v_,z_),(u_,v_+sg*.06,z_),.075,P_,12);cil((u_,v_+sg*.06,z_),(u_,v_+sg*.25,z_+.08),.022,P_,6);cil((u_,v_+sg*.2,z_+.1),(u_,v_+sg*.36,z_+.1),.075,P_,10)
    A_=[(math.cos(i/18*2*np.pi),math.sin(i/18*2*np.pi)) for i in range(19)]
    for r_,o_ in ((.36,.37),(.36,.43),(.24,.455),(.12,.465)):
        for p_,q_ in zip(A_,A_[1:]):cil((u_+r_*p_[0],v_+sg*o_,z_+.1+r_*p_[1]),(u_+r_*q_[0],v_+sg*o_,z_+.1+r_*q_[1]),.004,(.35,.35,.36),3)
    for p_ in A_[:-1]:cil((u_+.05*p_[0],v_+sg*.47,z_+.1+.05*p_[1]),(u_+.36*p_[0],v_+sg*.43,z_+.1+.36*p_[1]),.003,(.35,.35,.36),3)
    cil((u_,v_+sg*.465,z_+.1),(u_,v_+sg*.475,z_+.1),.05,(.5,.5,.5),10)
    for i in range(3):
        t=i/3*2*np.pi+.5;tri([(u_,v_+sg*.4,z_+.1),(u_+.3*math.cos(t),v_+sg*.41,z_+.1+.3*math.sin(t)),(u_+.29*math.cos(t+.75),v_+sg*.39,z_+.1+.29*math.sin(t+.75))],P_);tri([(u_,v_+sg*.4,z_+.1),(u_+.29*math.cos(t+.75),v_+sg*.39,z_+.1+.29*math.sin(t+.75)),(u_+.3*math.cos(t),v_+sg*.41,z_+.1+.3*math.sin(t))],P_)
for u_ in (-12.46,-7.38,-2.38,2.52,7.5,12.5,17.6):ventilador(u_,2.77,PV0,1)
for u_ in (1.28,2.95,14.9,16.8):caixa(u_-.05,u_+.05,PV0,PV0+.06,2.86,ZPC(PV0+.06)-.02,(.88,.88,.87))  # dutos brancos que param a 2,86 m
for u_ in (-9.96,-.03,9.85,14.95):
    for d_ in (-.075,.075):caixa(u_+d_-.035,u_+d_+.035,PV0,PV0+.012,1.51,1.63,(.95,.95,.94))
def extintor(u_,v_,z0_,z1_):
    cil((u_,v_+.09,z0_),(u_,v_+.09,z1_-.1),.08,(.78,.09,.08),12);cil((u_,v_+.09,z1_-.1),(u_,v_+.09,z1_-.04),.045,(.78,.09,.08),10);cil((u_,v_+.09,z1_-.04),(u_,v_+.09,z1_+.02),.02,(.15,.15,.16),6);caixa(u_-.05,u_+.05,v_+.17,v_+.174,z0_+.18,z0_+.42,(.93,.93,.92));cil((u_-.02,v_+.09,z1_),(u_+.13,v_+.12,z1_-.03),.012,(.7,.08,.08),5)
    for p_,q_ in (((-.02,0),(-.16,.06)),((-.16,.06),(-.2,-.05)),((-.2,-.05),(-.12,-.2))):cil((u_+p_[0],v_+.09,z1_+p_[1]),(u_+q_[0],v_+.09,z1_+q_[1]),.012,(.08,.08,.09),5)
    caixa(u_-.09,u_+.09,v_,v_+.006,z1_+.2,z1_+.36,(.85,.1,.1));caixa(u_-.03,u_+.03,v_+.006,v_+.008,z1_+.22,z1_+.34,(.95,.9,.8));caixa(u_-.09,u_+.09,v_,v_+.006,z1_+.12,z1_+.2,(.92,.93,.95))
extintor(-9.62,PV0+.17,.8,1.57);extintor(15.32,PV0+.17,1.04,1.58)
placa_saida(-8.26,PV0,1.86,1);placa_saida(.78,PV0,1.87,1);placa_saida(10.16,PV0+.17,1.91,1)
caixa(-4.29,-4.16,PV0+.006,PV0+.1,1.04,1.34,(.9,.88,.8));caixa(-3.98,-3.7,PV0+.006,PV0+.008,1.22,1.43,(.97,.97,.97))
# armários do fundo, junto à parede norte (35: plano da frente pelo pé no piso)
AA_=(.72,.73,.75);caixa(15.9,17.12,PV0+.02,48.82,.2,2.1,AA_);[caixa(u_-.02,u_+.02,v_-.02,v_+.02,0,.2,(.12,.12,.13)) for u_ in (15.93,16.51,17.09) for v_ in (48.5,48.79)]
for k in range(1,4):caixa(15.9+.305*k-.006,15.9+.305*k+.006,48.82,48.826,.22,2.08,(.45,.46,.48))
for k in range(1,4):caixa(15.9,17.12,48.82,48.824,.2+.475*k-.005,.2+.475*k+.005,(.45,.46,.48))
for i in range(4):
    for j in range(4):caixa(15.9+.305*i+.05,15.9+.305*i+.07,48.81,48.826,.2+.475*j+.2,.2+.475*j+.24,(.25,.25,.27))
for a_,b_,f_,c_ in ((17.16,18.36,48.88,(.83,.84,.85)),(18.54,19.85,48.91,(.8,.79,.72))):
    caixa(a_,b_,PV0+.02,f_,0,2.,c_);caixa((a_+b_)/2-.004,(a_+b_)/2+.004,f_,f_+.003,.04,1.96,(.4,.4,.42));caixa((a_+b_)/2+.03,(a_+b_)/2+.12,f_,f_+.03,1.02,1.05,(.2,.2,.22))
for a_,b_,z0_,z1_,c_ in ((15.95,17.,2.1,2.16,(.12,.12,.12)),(16.,17.05,2.16,2.22,(.88,.78,.1)),(15.95,16.9,2.22,2.27,(.12,.12,.12)),(17.18,19.9,2.,2.1,(.03,.1,.35)),(17.5,19.95,2.1,2.35,(.05,.4,.82))):caixa(a_,b_,PV0+.03,48.86,z0_,z1_,c_)
for a_,b_ in ((-12.09,-10.28),(-9.56,-7.71)):
    caixa(a_,b_,48.55,48.98,.4,.45,(.5,.27,.1))
    for u_ in (a_+.1,b_-.16):caixa(u_-.03,u_+.03,48.6,48.93,0,.4,(.42,.22,.08))
cil((-13.65,48.68,0),(-13.65,48.68,.35),.13,(.08,.08,.09),14)
reg('parede_N_patio','parede norte do pátio coberto',[PU0,PU1,PV0],'**27/12/2026, refeita: a 36 e a 37 liam os mesmos objetos com 1,1 m de diferença, e a janela comprida (−8,62 a −5,33) era a mesma lida duas vezes.** Rebaixo com as duas janelas do laboratório, de veneziana corrediça e grade ornamental (−14,16 a −12,60 e −11,81 a −10,31; 1,49 a 2,48 m), basculante fosco (−9,32 a −8,27; 2,07 a 2,58) e janela comprida de −7,44 até o pilarete (2,08 a 2,59); a esfera 34, de dentro do laboratório, vê as três primeiras: é a mesma parede. 6 pilaretes de 0,29 × 0,17 m em −9,70, −4,65, 0,30, 5,20, 10,18 e 15,27, nos pilares do ginásio (−4,62, 0,27, 5,21, 10,15 e 15,09, medidos por dentro dele); 7 ventiladores com base a 2,77 m; 2 extintores; 3 placas de saída; 4 pares de tomadas; saboneteira e aviso; dutos brancos até 2,86 m; roupeiro de 16 portas, dois armários de aço e colchonetes em cima; 2 bancos; lixeira','medida')
# parede oeste: porta do corredor, mureta com grade, fachada azul
PTO,GO1,GO2,GO3=(48.80,49.56,0,2.16),(49.56,51.92,1.81,2.81),(52.13,52.98,1.81,2.81),(48.80,49.56,2.16,2.81);GO4=(52.13,52.98,2.88,ZPC(52.98)-.08);UO0=PU0-.15
FO_=[(UO0,PU0,a_,b_,c_,d_) for a_,b_,c_,d_ in (PTO,GO1,GO2,GO3,GO4)]
com_furos((UO0,PU0,PV0,PV1,0,3.2),FO_,lambda *q:parede_x(*q,BPC,'patio','u',1))
for v0_,v1_ in ((PV0,49.2),(49.2,50.),(50.,50.9),(50.9,51.92),(51.92,52.13),(52.98,PV1)):barra_v(UO0,PU0,v0_,v1_,lambda v:3.2,lambda v:ZPC(v)+.03,BPC)
barra_v(UO0,PU0,52.13,52.98,lambda v:ZPC(v)-.06,lambda v:ZPC(v)+.03,BPC)
caixa(PU0,PU0+.006,49.56,PV1,.07,ZAJ,AJC);caixa(PU0,PU0+.012,49.56,PV1,0,.07,RDP);caixa(PU0,PU0+.03,48.85,51.92,2.83,3.22,(.03,.12,.42));caixa(PU0+.03,PU0+.045,48.85,51.92,3.06,3.09,(.04,.17,.5))
UGO=PU0-.075
def grade_O(v0_,v1_,z0_,z1_):
    n_=max(1,int(round((v1_-v0_)/.118)))
    for k in range(n_+1):v_=v0_+.01+(v1_-v0_-.02)*k/n_;caixa(UGO-.01,UGO+.01,v_-.01,v_+.01,z0_,z1_,AZ_P)
for (v0_,v1_,z0_,z1_),mz_ in ((GO1,2.43),(GO2,2.43),(GO3,2.43),(GO4,3.17)):
    grade_O(v0_,v1_,z0_,z1_)
    for z_ in (z0_+.02,mz_,z1_-.03):caixa(UGO-.018,UGO+.018,v0_,v1_,z_-.018,z_+.018,AZ_P)
for v_ in PTO[:2]:caixa(UO0,PU0+.01,v_-(.04 if v_>49 else 0),v_+(.04 if v_<49 else 0),0,2.12,AZ_P)
caixa(UO0,PU0+.01,PTO[0],PTO[1],2.12,2.17,AZ_P)
caixa(PU0+.02,PU0+.76,48.6,48.635,.02,2.1,AZ_P);[caixa(PU0+.06+.05*k,PU0+.075+.05*k,48.635,48.645,.06,2.06,(.08,.3,.7)) for k in range(14)];caixa(PU0+.66,PU0+.72,48.645,48.66,.9,1.12,(.7,.7,.7));cil((PU0+.69,48.66,1.04),(PU0+.6,48.69,1.04),.01,(.7,.7,.7),5)
for v_,z0_,z1_,w_ in ((50.08,1.25,1.52,.06),(50.42,1.22,1.53,.155)):caixa(PU0+.006,PU0+.11,v_-w_,v_+w_,z0_,z1_,(.88,.85,.72))
caixa(PU0+.006,PU0+.4,51.76,PV1-.006,.96,1.,(.7,.52,.3));caixa(PU0+.006,PU0+.3,52.7,PV1-.1,0,.96,(.93,.9,.82));caixa(PU0,PU0+.012,49.08,49.3,2.19,2.31,(.1,.35,.15))
reg('parede_O_patio','parede oeste do pátio coberto',[PU0,PV0,PV1],'**27/12/2026, refeita.** Porta de 0,78 m, a média das leituras da 38 (48,61 a 49,38) e da 37 (48,74 a 49,52); folha azul de lambri aberta contra a parede norte; mureta até 1,81 m com grade azul de barras a cada 0,118 m até 2,81 m (o modelo tinha 9 barras em 2,4 m), pilar em 51,86 a 52,04 e **um segundo vão com grade até a parede sul**, embaixo e em cima, que o modelo tinha fechado; chapa azul de 2,83 a 3,22 m sobre a mureta; saboneteira, papeleira, prancha a 0,98 m e armário baixo no canto','medida')
# fundo: parede que para antes do telhado, porta azul, camas elásticas, prateleira, mesas e cadeiras
ZLF=lambda v:3.36-.086*(v-48.6)
barra_v(PU1,PU1+.15,PV0,PV1,lambda v:0.,ZLF,BPC);ocl(PU1,PU1+.15,PV0,PV1,0,2.96);caixa(PU1-.006,PU1,49.47,PV1,.07,1.42,AJC);caixa(PU1-.012,PU1,49.47,PV1,0,.07,RDP)
caixa(PU1-.03,PU1,48.79,49.47,.09,2.2,(.03,.14,.5));caixa(PU1-.05,PU1,48.79,49.47,0,.09,(.75,.72,.66));caixa(PU1-.05,PU1-.03,49.38,49.43,1.02,1.12,(.75,.75,.75))
for k in range(1,34):caixa(PU1-.033,PU1-.03,48.8,49.36,.1+k*.062,.105+k*.062,(.02,.1,.38))
for v_,z_,r_,c_,b_ in ((49.28,2.69,.49,(.16,.15,.17),(.1,.1,.11)),(50.34,1.89,.49,(.16,.15,.17),(.1,.1,.11)),(51.22,1.31,.515,(.12,.3,.52),(.8,.8,.8))):
    cil((PU1-.03,v_,z_),(PU1-.08,v_,z_),r_,b_,28);disco_p((PU1-.08,v_,z_),'u',r_,b_,28);disco_p((PU1-.085,v_,z_),'u',r_-.13,c_)
    for i in range(28):
        t0=i/28*2*np.pi;cil((PU1-.09,v_+(r_-.13)*math.cos(t0),z_+(r_-.13)*math.sin(t0)),(PU1-.09,v_+(r_-.02)*math.cos(t0),z_+(r_-.02)*math.sin(t0)),.006,(.55,.55,.56) if b_[0]<.5 else (.1,.1,.11),3)
caixa(PU1-.25,PU1-.006,51.75,52.95,1.33,1.36,(.9,.88,.84));cil((PU1-.12,52.53,1.36),(PU1-.12,52.53,1.64),.05,(.88,.86,.82),8);cil((PU1-.12,52.53,1.64),(PU1-.12,52.53,1.74),.035,(.88,.86,.82),8);cil((PU1-.15,52.95,1.44),(PU1-.05,52.95,1.44),.08,(.12,.12,.13),10)
def mesa(u_,v_,a_,b_,z_=.75,c_=(.95,.95,.94)):
    caixa(u_-a_/2,u_+a_/2,v_-b_/2,v_+b_/2,z_-.03,z_,c_)
    for s1,s2 in ((-1,-1),(1,-1),(-1,1),(1,1)):cil((u_+s1*(a_/2-.05),v_+s2*(b_/2-.05),0),(u_+s1*(a_/2-.05),v_+s2*(b_/2-.05),z_-.03),.012,(.15,.15,.17),4)
def carteira(u_,v_,a_,b_,eixo='u'):
    "carteira escolar: tampo cinza com recorte, painel e dois pés em T"
    caixa(u_-a_/2,u_+a_/2,v_-b_/2,v_+b_/2,.73,.755,(.72,.71,.67))
    for s_ in (-1,1):
        if eixo=='u':cil((u_+s_*(a_/2-.08),v_,0),(u_+s_*(a_/2-.08),v_,.73),.022,(.09,.09,.1),6);caixa(u_+s_*(a_/2-.08)-.025,u_+s_*(a_/2-.08)+.025,v_-b_/2+.05,v_+b_/2-.05,0,.03,(.09,.09,.1))
        else:cil((u_,v_+s_*(b_/2-.08),0),(u_,v_+s_*(b_/2-.08),.73),.022,(.09,.09,.1),6);caixa(u_-a_/2+.05,u_+a_/2-.05,v_+s_*(b_/2-.08)-.025,v_+s_*(b_/2-.08)+.025,0,.03,(.09,.09,.1))
def cadeira(u_,v_,su_,c_,sv_=0,as_=None):
    "cadeira com o encosto do lado su_ (em u) ou sv_ (em v); as_: cor do assento, se for outra"
    caixa(u_-.2,u_+.2,v_-.2,v_+.2,.43,.46,as_ or c_)
    if su_:caixa(u_+su_*.2-.015,u_+su_*.2+.015,v_-.19,v_+.19,.56,.84,c_)
    else:caixa(u_-.19,u_+.19,v_+sv_*.2-.015,v_+sv_*.2+.015,.56,.84,c_)
    for s1,s2 in ((-1,-1),(1,-1),(-1,1),(1,1)):cil((u_+s1*.17,v_+s2*.17,0),(u_+s1*.17,v_+s2*.17,.43),.011,(.1,.1,.11),4)
    for s_ in (-1,1):
        p_=(u_+su_*.2,v_+s_*.15) if su_ else (u_+s_*.15,v_+sv_*.2);cil((*p_,.43),(*p_,.58),.011,(.1,.1,.11),4)
mesa(PU1-.35,50.86,.56,.82,.78,(.78,.76,.72))
for v_ in (51.62,52.28):carteira(PU1-.33,v_,.5,.62,'v');cadeira(PU1-.68,v_+.03,-1,(.72,.47,.2))
reg('parede_L_patio','fundo do pátio coberto',[PU1,PV0,PV1],'**27/12/2026: u 18,3 → 20,35** com a escala nova (a linha do piso na 35 dá 20,34 a 20,43). A parede para em 3,36 m junto ao ginásio e 2,97 junto à rua, **abaixo do telhado**: por cima dela a 35 vê a chapa e a grade sul continuarem; porta azul de v 48,79 a 49,47, até 2,20 m, com soleira; 3 camas elásticas penduradas (diâmetros 0,98, 0,98 e 1,03 m); prateleira a 1,35 m com imagem; mesa, 2 carteiras e 2 cadeiras','medida')
barra_v(PU2-.15,PU2,PV0,PV1,lambda v:0.,lambda v:ZPC(v)+.03,(.88,.88,.86));chao(PU1+.15,PU2-.15,PV0,PV1,.004,(.62,.6,.56))
reg('bloco_fundo_patio','trecho além do fundo do pátio',[PU1,PU2,PV0,PV1],'visto só por cima da parede do fundo (35): o telhado e a grade da rua continuam. Deixa de ser um bloco cheio; o fim em u 22,7 é o do telhado antigo, sem foto por dentro. **A foto aérea de 2016, na grade em que o telhado do ginásio coincide com o do modelo, mostra o telhado do pátio de u −16,2 a 26,6;** aparece por fora, e o exterior está congelado','inferida')
# telhado, vigas azuis, terças, beiral sul e luminárias
if geo.FUNDO_NOVO:quad((-16.2,49.75,ZPC(49.75)),(PU0,49.75,ZPC(49.75)),(PU0,54.2,ZPC(54.2)),(-16.2,54.2,ZPC(54.2)),TEL_P)  # beiral sobre o corredor (foto aérea de 2016)
for i in range(int((PU2-PU0)/.4)+1):
    a_=PU0+.4*i;b_=min(a_+.4,PU2);c_=TEL_P if i%2 else tuple(np.array(TEL_P)*.93)
    if b_<=a_:continue
    for p_,q_ in ((PV0,PV1),(PV1,54.2)):quad((a_,p_,ZPC(p_)),(b_,p_,ZPC(p_)),(b_,q_,ZPC(q_)),(a_,q_,ZPC(q_)),c_)
for u_ in VIGP:barra_v(max(PU0,u_-.045),u_+.045,PV0+.175,54.1,lambda v:ZPC(v)-.17,lambda v:ZPC(v)-.05,AZ_P)
for v_ in (48.85,49.87,51.1,52.28,53.12):cil((PU0,v_,ZPC(v_)-.028),(PU2,v_,ZPC(v_)-.028),.025,AZ_P,4)
for u_ in (-12.45,-7.5,-2.53,2.4,6.95,11.87,16.9):caixa(u_-.62,u_+.62,51.05,51.2,ZPC(51.12)-.13,ZPC(51.12)-.07,(.93,.93,.92));[cil((u_-.58,51.12+d_,ZPC(51.12)-.14),(u_+.58,51.12+d_,ZPC(51.12)-.14),.013,(1.,1.,.98),5) for d_ in (-.035,.035)]
cil((-5.0,52.42,ZPC(52.4)-.17),(-5.15,52.5,ZPC(52.4)-.24),.035,(.9,.9,.9),8)
reg('telhado_patio','telhado do pátio coberto',[PU0,PU2,PV0,54.2],'**27/12/2026: de 4,25 m junto ao ginásio a 3,37 na parede da rua, reto** (era 3,95 a 3,20, curvo): encontro da chapa com as paredes nas elevações da 36, 37 e 35. Nessa superfície, a planta do telhado das três esferas dá as mesmas peças, retas: vigas azuis em u −9,9, −5,0, 0,25, 9,45 e 14,5 (4,9 e 19,4 pelo passo), terças em v 48,72, 49,87, 51,10 e 52,28, luminárias tubulares em v 51,12, uma por vão (a de 2,4 pelo passo); câmera junto à viga de −5; beiral até v 54,2 pela foto aérea de 2016','medida')
# divisória branca com porta e painel; estante
DVU=-5.71;ZDV=2.09
caixa(DVU-.03,DVU+.03,49.35,PV1-.09,0,ZDV,(.95,.95,.94));caixa(DVU-.05,DVU+.05,49.35,PV1-.09,ZDV,ZDV+.03,(.9,.9,.88));ocl(DVU-.03,DVU+.03,49.35,PV1,0,ZDV);caixa(DVU-.05,DVU+.05,PV0+.17,49.35,ZDV,ZDV+.03,(.9,.9,.88))
for v_ in (50.3,51.4,52.):caixa_sem_face(DVU-.035,DVU+.035,v_-.01,v_+.01,0,ZDV,(.88,.88,.86),('u1',))  # a face leste do montante é do banner, no mesmo plano
caixa(DVU-.05,DVU+.05,49.31,49.35,0,ZDV,(.92,.92,.9))
caixa(DVU+.05,DVU+.8,PV0+.19,PV0+.23,.02,2.08,(.9,.9,.88));caixa(DVU+.17,DVU+.6,PV0+.23,PV0+.235,1.2,1.93,(.94,.94,.92));caixa(DVU+.21,DVU+.56,PV0+.235,PV0+.238,1.24,1.89,(.55,.62,.65));caixa(DVU+.25,DVU+.5,PV0+.238,PV0+.24,1.27,1.5,(.96,.96,.96));cil((DVU+.7,PV0+.23,.95),(DVU+.7,PV0+.29,.95),.025,(.9,.9,.88),8)
sup('banner_E',(DVU+.035,49.35,0),(0,PV1-.09-49.35,0),(0,0,ZDV),90,[36],'painel com caratê, judô e capoeira: esfera 36; é um impresso plano, por isso fica como imagem',rg=False)
ESU0,ESU1,ECR=DVU+.045,-5.40,(.6,.57,.44)  # estante: dois corpos de aço, relidos na 36 no plano da frente (u −5,40)
for v0_,v1_,zz_ in ((50.90,51.84,(.07,.615,.887,1.115)),(51.87,52.78,(.07,.45,.76,1.1))):
    for v_ in (v0_,v1_-.025):caixa(ESU0,ESU1,v_,v_+.025,0,1.44,ECR)
    caixa(ESU0,ESU0+.012,v0_+.025,v1_-.025,.05,1.41,ECR);caixa(ESU0,ESU1,v0_+.025,v1_-.025,1.41,1.44,ECR);caixa(ESU1-.02,ESU1,v0_+.025,v1_-.025,0,.045,ECR)
    for z_ in zz_:caixa(ESU0+.012,ESU1,v0_+.025,v1_-.025,z_-.025,z_,ECR)
LRJ,PRT,AZM=(.95,.42,.03),(.08,.08,.09),(.05,.12,.38)
for a_,b_,z0_,z1_,c_ in ((50.96,51.8,.89,1.06,LRJ),(51.35,51.66,.62,.75,PRT),(51.45,51.75,1.12,1.22,(.35,.5,.62)),(50.95,51.24,.1,.24,AZM),(50.95,51.24,.33,.45,AZM),(51.95,52.25,.08,.4,PRT),(51.95,52.25,.46,.66,PRT),(52.3,52.7,.46,.68,(.05,.2,.62)),(51.95,52.2,.77,.98,(.9,.86,.84)),(52.25,52.7,.77,.9,(.7,.64,.52)),(52.3,52.55,.08,.14,(.05,.4,.55))):caixa(ESU0+.04,ESU1-.03,a_,b_,z0_,z1_,c_)
for z_ in (.08,.3):  # cestos vazados brancos
    for q in ((50.935,50.945,z_,z_+.18),(51.25,51.26,z_,z_+.18)):caixa(ESU0+.03,ESU1-.01,*q,(.93,.93,.92))
    caixa(ESU1-.015,ESU1-.005,50.945,51.25,z_,z_+.05,(.93,.93,.92));caixa(ESU1-.015,ESU1-.005,50.945,51.25,z_+.14,z_+.18,(.93,.93,.92))
for i in range(12):t0,t1=i/12*2*np.pi,(i+1)/12*2*np.pi;tri([(ESU1-.12+.07*math.cos(t0),51.07+.07*math.sin(t0),1.118),(ESU1-.12+.07*math.cos(t1),51.07+.07*math.sin(t1),1.118),(ESU1-.12,51.07,1.37)],(.02,.15,.7))  # cone
caixa(ESU0+.02,ESU0+.05,51.02,51.27,1.44,1.8,PRT);caixa(ESU0+.05,ESU0+.053,51.045,51.245,1.47,1.77,(.75,.72,.7))  # porta-retrato
cil((ESU0+.06,51.95,1.52),(ESU0+.1,51.95,1.52),.13,(.12,.3,.18),14);disco_p((ESU0+.1,51.95,1.52),'u',.13,(.3,.24,.2))
for v_,cs_ in ((52.03,((.92,.75,.05),)*3),(52.55,((.3,.75,.62),(.62,.42,.7),(.86,.45,.6)))):  # boias
    for k,c_ in enumerate(cs_):
        A_=[(math.cos(i/14*2*np.pi)*.13,math.sin(i/14*2*np.pi)*.24) for i in range(15)]
        for p_,q_ in zip(A_,A_[1:]):cil(((ESU0+ESU1)/2+p_[0],v_+p_[1],1.475+.075*k),((ESU0+ESU1)/2+q_[0],v_+q_[1],1.475+.075*k),.034,c_,6)
cil((-5.52,50.71,.004),(-5.52,50.71,.38),.125,(.03,.35,.24),14)
reg('divisoria_patio','divisória branca, porta e estante',[DVU,49.35,PV1,ZDV],'**27/12/2026: u −6,3 → −5,71** (ponta norte por 36 e 37 no ajuste, −5,68; base na planta da 37, −5,74, e na da 36, −5,67); vão de 0,9 m junto à parede norte, com trilho em cima e porta branca aberta contra a parede, com visor e o aviso de tirar o calçado; painel impresso na face leste; estante de aço em dois corpos, frente em u −5,40, de v 50,90 a 51,84 e 51,87 a 52,78, topo a 1,44 m (era 1,10), prateleiras a 0,07, 0,62, 0,89 e 1,12 m e a 0,07, 0,45, 0,76 e 1,10 m, lidas uma a uma; objetos no lugar, forma aproximada; lixeira verde','medida')
# tatames
MU0,MV0,PTT=-4.05,48.60,.981;NU_=13;NV_=4;MU1,MV1=MU0+NU_*PTT,MV0+NV_*PTT
def tatame(a_,b_,c_,d_,col):  # os pilaretes da parede norte recortam as peças
    com_furos((a_,b_,c_,d_,0.,.02),[(u_-.2,u_+.2,PV0,PV0+.21,-1,1) for u_ in PILN],lambda *q:caixa(*q,col))
for i in range(NU_):
    for j in range(NV_):tatame(MU0+PTT*i,MU0+PTT*(i+1),MV0+PTT*j,MV0+PTT*(j+1),(.2,.58,.85) if (i+j)%2==0 and i<NU_-1 else (.2,.2,.22))
tatame(MU1+.01,13.76,48.48,52.45,(.95,.8,.1))
reg('tatames','tatames',[MU0,13.76,MV0,MV1],'**27/12/2026: 38 cantos do xadrez em subpixel, nas esferas 36 e 35, dentro do ajuste:** peça de 0,981 m (a de 1 m do comércio, pela régua do corredor; com a câmera a 1,75 sairia 0,925), canto em (−4,05; 48,60), 13 × 4 peças (a coluna junto ao bloco amarelo toda preta; cores conferidas peça a peça em 14/12/2026); bloco amarelo até u 13,76, de v 48,48 a 52,45','medida')
# marcas do piso: extintores e hidrante, remendos e capachos
for a_,b_,c_,d_,e_,f_,g_,h_ in ((-10.22,-9.23,48.46,49.53,-10.07,-9.4,48.68,49.36),(14.74,15.76,48.62,49.68,14.9,15.62,48.82,49.53),(-3.67,-2.7,52.53,53.09,-3.52,-2.87,52.53,52.97)):
    solo('marca_incendio',(a_,b_,c_,d_),.008,(.75,.5,.04),1);solo('marca_incendio',(e_,f_,g_,h_),.009,(.75,.06,.05),2)
for a_,b_,c_,d_ in ((-8.49,-7.84,48.46,50.35),(17.32,17.65,48.93,50.08),(15.27,15.37,49.68,51.38),(15.23,15.55,51.38,51.97),(15.55,20.3,51.89,51.98)):solo('remendo_patio',(a_,b_,c_,d_),.007,(.62,.58,.5),1)
solo('soleira_portao_fundo',(-17.98,-14.73,52.93,53.34),.007,(.42,.38,.33),1);reg('soleira_portao_fundo','faixa de cimento diante do portão do fundo do corredor',[-17.98,-14.73,52.93,53.34],'38, 27/12/2026: borda norte em v 52,92 a 52,94 em três azimutes; cor pela aparência, na sombra','medida')
for a_,b_,c_,d_ in ((-14.5,-13.93,50.08,50.55),(-6.87,-6.43,49.66,50.2)):caixa(a_,b_,c_,d_,.006,.018,(.3,.25,.18))
reg('marcas_piso_patio','marcas de incêndio, remendos do piso e capachos',['3 marcas','5 remendos','2 capachos'],'planta do piso das esferas 37, 36 e 35 com as poses novas; os remendos são faixas de lajota ou cimento de outra cor','medida')
# mesas e carteiras (esfera 37, planta à altura do tampo, 0,75 m)
VM_=(.7,.08,.1);PR_=(.12,.12,.13)
for a_,b_,v0_,v1_,co_,cl_ in ((-12.63,-11.77,50.12,50.74,VM_,PR_),(-11.04,-10.27,50.12,50.78,VM_,VM_),(-9.47,-8.64,50.1,50.72,PR_,VM_),(-12.58,-11.71,51.32,52.08,VM_,PR_),(-11.03,-10.25,51.3,51.96,VM_,VM_)):
    m_=(a_+b_)/2;w_=(b_-a_)/2
    for u_ in (a_+w_/2,b_-w_/2):mesa(u_,(v0_+v1_)/2,w_-.01,v1_-v0_)
    cadeira(a_-.02,(v0_+v1_)/2,-1,co_,as_=VM_);cadeira(b_+.02,(v0_+v1_)/2,1,cl_,as_=VM_)
for u_,c_ in ((-9.06,(.75,.45,.08)),(-7.64,(.45,.66,.78))):carteira(u_,52.84,.82,.6);cadeira(u_+.08,52.42,0,c_,-1,(.62,.63,.62) if c_[0]>.7 else c_)
for v_ in (50.93,51.76):carteira(PU0+.3,v_,.56,.82,'v')
mesa(-6.43,50.06,.88,.57);cadeira(-7.0,50.06,-1,VM_)
carteira(-6.25,50.95,.7,.7,'v');cadeira(-6.78,50.95,-1,PR_,as_=VM_);carteira(-6.15,52.08,.7,.82,'v');cadeira(-6.72,52.08,-1,(.45,.66,.78))
reg('mesas_patio','mesas e carteiras do pátio coberto',['5 pares de mesas','6 carteiras'],'**27/12/2026, refeitas:** planta da esfera 37 à altura do tampo (0,75 m, suposta): 5 pares de mesas brancas de 0,42 × 0,64 m, em 2 fileiras, com uma cadeira a oeste e outra a leste de cada par, e nenhuma ao norte (cores do encosto e do assento lidas); 2 carteiras cinza junto à parede da rua, 2 junto à parede oeste, e três lugares junto à divisória','medida')
# colchão azul sobre cadeiras, almofada sobre carteira e tatames avulsos em pé (esfera 35)
def prancha(p,q,esp,z0,z1,col):
    "caixa em pé com a frente de p a q em planta (qualquer ângulo) e espessura para o sul"
    p,q=np.array(p,float),np.array(q,float);n=np.array([-(q-p)[1],(q-p)[0]]);n*=esp/np.linalg.norm(n);n=n if n[1]>0 else -n;L=[p,q,q+n,p+n];a=sum(L)/4
    for k in range(4):
        s_,t_=L[k],L[(k+1)%4];quad((*s_,z0),(*t_,z0),(*t_,z1),(*s_,z1),col)
    quad(*[(*x,z1) for x in L],col);quad(*[(*x,z0) for x in L[::-1]],col)
for u_,v_ in ((16.05,52.6),(14.72,52.72)):
    cadeira(u_,v_,0,(.12,.12,.13),1)
prancha((13.72,52.72),(16.32,52.38),.1,.47,2.,(.04,.3,.78))
carteira(17.62,52.6,.7,.5);prancha((17.05,52.62),(18.3,52.46),.24,.76,2.33,(.4,.27,.24))
for k,c_ in enumerate(((.92,.78,.08),(.1,.1,.1),(.92,.78,.08),(.1,.1,.1))):caixa(18.05+.05*k,18.1+.05*k,52.2+.12*k,53.0,.006,1.0-.04*k,c_)
reg('moveis_patio_L','colchão azul, almofada e tatames avulsos no fim do pátio',['3'],'**27/12/2026:** esfera 35, plano da frente achado pelos pés no piso: o colchão azul não encosta na parede nem vai ao chão, está em pé sobre cadeiras (pés em v 52,40 a 52,89), de u 13,8 a 16,3 e 0,47 a 2,0 m; almofada marrom sobre uma carteira, até 2,33 m; tatames amarelos e pretos em pé, perpendiculares à parede, em u 18,05, até 1,0 m. Uma foto só: ±0,15 m; colchão e almofada simplificados','medida')
# ===== laboratório (esfera 34), peça por peça =====
# 27/12/2026: **refeito inteiro.** A câmera 34 está em (−11,08; 44,42), 2,12 m acima do corredor grande (ajuste conjunto 38+32+34, patio_lab_conjunto.py). A parede sul do laboratório é a parede norte do pátio coberto e a leste encosta no ginásio: some a faixa de 1,2 m (vao_lab_patio) que eu tinha inferido
def tampo_c(c,r_,col,n=16):
    "disco deitado, visto por cima"
    A_=[(r_*math.cos(i/n*2*np.pi),r_*math.sin(i/n*2*np.pi)) for i in range(n+1)]
    for (a0,b0),(a1,b1) in zip(A_,A_[1:]):tri([c,(c[0]+a0,c[1]+b0,c[2]),(c[0]+a1,c[1]+b1,c[2])],col)
def ventilador_u(u_,v_,z_,sg):
    "o mesmo ventilador numa parede leste ou oeste"
    P_=(.1,.1,.11);cil((u_,v_,z_),(u_+sg*.06,v_,z_),.075,P_,12);cil((u_+sg*.06,v_,z_),(u_+sg*.2,v_,z_+.08),.022,P_,6);cil((u_+sg*.16,v_,z_+.1),(u_+sg*.3,v_,z_+.1),.075,P_,10)
    A_=[(math.cos(i/18*2*np.pi),math.sin(i/18*2*np.pi)) for i in range(19)]
    for r_,o_ in ((.27,.31),(.27,.36),(.17,.385),(.08,.395)):
        for p_,q_ in zip(A_,A_[1:]):cil((u_+sg*o_,v_+r_*p_[0],z_+.1+r_*p_[1]),(u_+sg*o_,v_+r_*q_[0],z_+.1+r_*q_[1]),.004,(.35,.35,.36),3)
    for i in range(3):
        t=i/3*2*np.pi+.5;T_=[(u_+sg*.34,v_,z_+.1),(u_+sg*.35,v_+.23*math.cos(t),z_+.1+.23*math.sin(t)),(u_+sg*.33,v_+.22*math.cos(t+.75),z_+.1+.22*math.sin(t+.75))];tri(T_,P_);tri([T_[0],T_[2],T_[1]],P_)
LU0,LU1,LVS,NU1=-14.55,-7.73,PV0-.15,-9.25;ZL=ZTS;LAB_P,LAB_A=(.93,.87,.68),(.93,.91,.83);MRM,CNZ=(.86,.84,.80),(.55,.53,.49);PTL=(.16,.14,.13);RBL=(.62,.57,.46)
pisoq('lajota30',LU0,NU1,NV0,CN1,ZALC);pisoq('lajota30',LU0,LU1,CN1+.22,LVS,ZALC);pisoq('lajota30',LU0,NU1,CN1,CN1+.22,ZALC)
laje('forro_lab',LU0-.03,LU1+.15,CN1+.22,LVS,ZL,ZL+.08,LAB_A,'laboratorio');laje('forro_recanto_lab',LU0-.03,NU1,NV0,CN1+.22,ZL,ZL+.08,LAB_A,'laboratorio')
_J=[(-14.6,-14.5,a_,b_,z0_,z1_) for a_,b_,z0_,z1_ in ALT_]
com_furos((CSE+.15,LU0,NV0,LVS,0,ZL),_J,lambda *q:caixa(*q,LAB_P))  # azulejo da parede oeste, com as três janelas
for a_,b_,z0_,z1_ in ALT_:  # vidro fosco de 4 × 3 folhas, com caixilho escuro
    caixa(CSE+.135,CSE+.145,a_,b_,z0_,z1_,(.90,.92,.92));X0_,X1_=CSE+.145,CSE+.17
    for k in range(5):v_=a_+(b_-a_)*k/4;caixa(X0_,X1_,max(a_,v_-.02),min(b_,v_+.02),z0_,z1_,PTL)
    for k in range(4):
        z_=z0_+(z1_-z0_)*k/3
        for m in range(4):caixa(X0_,X1_,a_+(b_-a_)*m/4+.02,a_+(b_-a_)*(m+1)/4-.02,max(z0_,z_-.02),min(z1_,z_+.02),PTL)
caixa(LU0,NU1,NV0,NV0+.006,ZALC,ZL,LAB_P);caixa(NU1-.006,NU1,NV0,CN1,ZALC,ZL,LAB_P)
caixa(LU1,LU1+.15,CN1+.22,LVS,0,ZL,LAB_P);caixa(LU1,LU1+.15,CN1,CN1+.22,0,ZL,LAB_P);ocl(LU1,LU1+.15,CN1,LVS,0,ZL)
# parede da porta: corredorzinho de um lado, laboratório do outro
DL0,DL1,DLZ=-8.68,-7.93,2.256
for q_ in ((NU1,DL0,0,ZL),(DL1,LU1,0,ZL),(DL0,DL1,DLZ,ZL)):caixa(q_[0],q_[1],CN1,CN1+.11,q_[2],q_[3],BTR);caixa(q_[0],q_[1],CN1+.11,CN1+.22,q_[2],q_[3],LAB_P);ocl(q_[0],q_[1],CN1,CN1+.22,q_[2],q_[3])
caixa(NU1-.006,NU1,CN1,CN1+.22,ZALC,ZL,LAB_P);caixa(DL0,DL1,CN1,CN1+.22,0,ZALC+.004,(.62,.46,.24))
for a_,b_ in ((DL0,DL0+.05),(DL1-.05,DL1)):caixa(a_,b_,CN1+.02,CN1+.12,ZALC+.004,DLZ,PTL)
caixa(DL0+.05,DL1-.05,CN1+.02,CN1+.12,DLZ-.05,DLZ,PTL)
UFP,VF0,VF1=-8.0,CN1+.14,CN1+.92;FER=(.27,.24,.22)  # folha aberta a 90°: veneziana embaixo, cinco vidros em cima
for a_,b_,z0_,z1_ in ((VF0,VF0+.05,ZALC+.02,2.2),(VF1-.05,VF1,ZALC+.02,2.2),(VF0+.05,VF1-.05,ZALC+.02,ZALC+.08),(VF0+.05,VF1-.05,2.15,2.2),(VF0+.05,VF1-.05,1.12,1.17)):caixa(UFP-.02,UFP+.02,a_,b_,z0_,z1_,FER)
caixa(UFP-.004,UFP+.004,VF0+.05,VF1-.05,ZALC+.08,1.12,FER)
for z_ in np.arange(ZALC+.11,1.1,.055):caixa(UFP-.02,UFP+.02,VF0+.05,VF1-.05,float(z_),float(z_)+.012,FER)
caixa(UFP-.003,UFP+.003,VF0+.05,VF1-.05,1.17,2.15,(.80,.78,.66))
for k in range(1,5):z_=1.17+.196*k;caixa(UFP-.015,UFP+.015,VF0+.05,VF1-.05,z_-.012,z_+.012,FER)
caixa(-8.44,-8.16,CN1-.012,CN1,2.31,2.45,(.05,.24,.58));caixa(-8.41,-8.2,CN1-.014,CN1-.012,2.365,2.395,(.93,.95,.97));caixa(-8.14,-8.07,CN1-.012,CN1,2.31,2.48,(.45,.4,.35));caixa(-8.93,-8.79,CN1-.11,CN1,1.19,1.48,(.95,.95,.94))
caixa(-9.2,-9.04,CN1+.22,CN1+.33,1.27,1.5,(.95,.95,.94));caixa(-9.23,-8.80,CN1+.22,CN1+.225,1.57,2.19,(.88,.83,.55));caixa(-9.17,-8.86,CN1+.225,CN1+.227,1.64,2.02,(.93,.88,.72))
# vigas, coluna e pilaretes
caixa(LU0,NU1,CN1,CN1+.27,2.67,ZL,LAB_A);caixa(LU0,-14.05,CN1,CN1+.27,ZALC,2.67,LAB_P);caixa(LU0,LU1,45.40,45.65,2.67,ZL,LAB_A);caixa(LU0,LU0+.12,45.40,45.65,ZALC,2.67,LAB_P);caixa(LU1-.025,LU1,45.40,45.65,ZALC,2.67,LAB_P)
# parede sul = parede norte do pátio: azulejo com as três janelas
com_furos((LU0,LU1,LVS-.006,LVS,ZALC,ZL),[(a_,b_,LVS-.05,LVS+.05,z0_,z1_) for a_,b_,z0_,z1_ in JLAB+((-9.32,-8.27,2.07,2.58),)],lambda *q:caixa(*q,LAB_P))
for a_,b_ in ((-10.0,-9.67),(-7.93,LU1)):caixa(a_,b_,LVS-.10,LVS-.006,ZALC,2.67 if a_<-9 else ZL,LAB_P)
for a_,b_,z0_,z1_ in JLAB:  # marco por dentro
    for q in ((a_,a_+.05,z0_,z1_),(b_-.05,b_,z0_,z1_),(a_+.05,b_-.05,z0_,z0_+.05),(a_+.05,b_-.05,z1_-.05,z1_)):caixa(q[0],q[1],LVS-.02,VFR-.05,q[2],q[3],PTL)
    for p0_,p1_ in ((a_+.05,a_+(b_-a_)*.3),(b_-(b_-a_)*.27,b_-.05)):  # folhas de veneziana: por dentro são grafite
        caixa(p0_,p1_,VFR-.062,VFR-.05,z0_+.05,z1_-.05,(.10,.095,.09))
        for z_ in np.arange(z0_+.07,z1_-.08,.045):caixa(p0_+.03,p1_-.03,VFR-.075,VFR-.062,float(z_),float(z_)+.025,PTL)
a_,b_,z0_,z1_=-9.32,-8.27,2.07,2.58;caixa(a_,b_,LVS-.004,LVS,z0_,z1_,(.90,.93,.92))
for q in ((a_,a_+.04,z0_,z1_),(b_-.04,b_,z0_,z1_),(a_+.04,b_-.04,z0_,z0_+.04),(a_+.04,b_-.04,z1_-.04,z1_),(a_+.04,b_-.04,2.305,2.345)):caixa(q[0],q[1],LVS-.02,LVS,q[2],q[3],PTL)
ventilador(-12.38,2.72,LVS,-1);cil((-12.52,LVS-.02,2.1),(-12.52,LVS-.02,ZL),.012,(.9,.88,.8),6);caixa(-12.57,-12.49,LVS-.04,LVS-.006,2.02,2.1,(.25,.23,.2));caixa(-12.47,-12.18,LVS-.01,LVS-.006,1.69,2.09,(.96,.96,.95))
caixa(-8.42,-8.28,LVS-.01,LVS-.006,1.86,2.06,(.78,.15,.1))
_X,_V=-14.42,LVS-.1;cil((_X,_V,1.25),(_X,_V,1.66),.08,(.78,.09,.08),12);cil((_X,_V,1.66),(_X,_V,1.74),.045,(.78,.09,.08),10);cil((_X,_V,1.74),(_X,_V,1.80),.02,(.15,.15,.16),6);cil((_X,_V,1.80),(_X+.02,_V-.28,1.74),.012,(.08,.08,.09),5)
# parede oeste: bancadas azulejadas, capela, armário de vidro, prateleira, estufa
def bancada(u0,u1,v0,v1,zt_,vaos,eixo,frente):
    "bancada azulejada com tampo e nichos: vaos = trechos abertos ao longo do eixo, na face 'frente' (-1 ou 1)"
    e_=.06;caixa(u0,u1,v0,v1,zt_-.06,zt_,MRM);a0_,a1_=(v0,v1) if eixo=='v' else (u0,u1);p_=a0_
    for a_,b_ in list(vaos)+[(a1_,a1_)]:
        if a_>p_+1e-6:caixa(*((u0,u1,p_,a_) if eixo=='v' else (p_,a_,v0,v1)),ZALC,zt_-.06,MRM)
        if b_>a_:
            q=(u0,u0+e_,a_,b_) if (eixo=='v' and frente>0) else (u1-e_,u1,a_,b_) if eixo=='v' else (a_,b_,v0,v0+e_) if frente>0 else (a_,b_,v1-e_,v1);caixa(*q,ZALC,zt_-.06,(.55,.53,.5))
        p_=b_
bancada(LU0,-13.95,CN1+.27,43.92,1.04,((43.02,43.82),),'v',1)
for k in range(6):
    for m in range(2):cil((-14.05-.11*m,43.1+.13*k,ZALC),(-14.05-.11*m,43.1+.13*k,.62),.05,(.18,.19,.21),8)
caixa(LU0+.02,-13.98,43.03,43.86,1.04,1.09,(.92,.90,.80));caixa(LU0+.02,-14.02,43.05,43.09,1.09,1.52,(.94,.92,.82));caixa(LU0+.02,-14.02,43.80,43.84,1.09,1.52,(.94,.92,.82));caixa(LU0+.02,LU0+.05,43.09,43.80,1.09,1.52,(.7,.68,.6));caixa(LU0+.02,-14.02,43.05,43.84,1.52,1.56,(.94,.92,.82))
GL.append(((-14.02,43.09,1.09),(-14.02,43.80,1.09),(-14.02,43.80,1.52),(-14.02,43.09,1.52)))
_b=[(LU0+.02,43.05),(-14.02,43.05),(-14.02,43.84),(LU0+.02,43.84)];_t=[(-14.42,43.28),(-14.18,43.28),(-14.18,43.6),(-14.42,43.6)]
for k in range(4):
    p_,q_,r_,s_=_b[k],_b[(k+1)%4],_t[(k+1)%4],_t[k];quad((*p_,1.56),(*q_,1.56),(*r_,1.93),(*s_,1.93),(.94,.92,.82))
quad(*[(*p_,1.93) for p_ in _t],(.94,.92,.82));cil((-14.3,43.44,1.93),(-14.3,43.44,2.0),.17,(.85,.85,.82),14);cil((-14.3,43.44,2.0),(-14.3,43.44,2.22),.055,(.4,.38,.34),10)
for k in range(9):cil((-14.2+.05*(k%2),43.16+.07*k,1.09),(-14.2+.05*(k%2),43.16+.07*k,1.24+.03*(k%3)),.025,((.35,.18,.1),(.85,.82,.75),(.3,.15,.1))[k%3],7)
ventilador_u(LU0,44.35,2.72,1)
caixa(LU0,LU0+.2,44.18,44.9,2.0,2.03,(.42,.2,.1));caixa(LU0+.01,LU0+.15,44.2,44.5,2.03,2.24,(.93,.92,.86));cil((LU0+.1,44.66,2.03),(LU0+.1,44.66,2.2),.02,(.5,.45,.38),6);cil((LU0+.08,44.66,2.3),(LU0+.12,44.66,2.3),.11,(.9,.89,.85),14)
AV_=(.94,.92,.82);caixa(LU0,LU0+.03,44.56,45.05,.55,1.68,(.8,.78,.68));caixa(LU0+.03,-14.25,44.56,44.59,.55,1.68,AV_);caixa(LU0+.03,-14.25,45.02,45.05,.55,1.68,AV_);caixa(LU0+.03,-14.25,44.59,45.02,.55,.58,AV_);caixa(LU0+.03,-14.25,44.59,45.02,1.65,1.68,AV_)
for k in range(1,5):
    z_=.55+.226*k;caixa(LU0+.03,-14.27,44.59,45.02,z_,z_+.015,(.75,.78,.76))
    for m in range(4):cil((LU0+.15,44.65+.1*m,z_-.226+.03),(LU0+.15,44.65+.1*m,z_-.226+.14),.03,((.45,.25,.12),(.85,.84,.8),(.75,.7,.5))[(k+m)%3],7)
GL.append(((-14.25,44.59,.58),(-14.25,45.02,.58),(-14.25,45.02,1.65),(-14.25,44.59,1.65)))
for du,dv in ((-.12,-.12),(.12,-.12),(-.12,.12),(.12,.12)):cil((-13.95+du*1.3,45.3+dv*1.0,ZALC),(-13.95+du,45.3+dv*.8,.80),.012,(.1,.1,.1),5)
cil((-13.95,45.3,.80),(-13.95,45.3,.84),.17,(.9,.87,.75),14);tampo_c((-13.95,45.3,.84),.17,(.9,.87,.75))
bancada(LU0,-13.95,45.70,LVS-.006,1.04,((45.85,46.75),(46.95,48.15)),'v',1);caixa(-14.40,-14.02,46.98,47.45,.62,.92,(.45,.18,.08))
for k in range(6):cil((-14.08,45.95+.14*k,ZALC),(-14.08,45.95+.14*k,.62),.05,(.55,.6,.68),8)
for k in range(5):
    for z_ in (.2,.33,.46):cil((-14.4,47.55+.12*k,z_),(-13.98,47.55+.12*k,z_),.05,(.12,.13,.15),8)
caixa(LU0+.03,-14.0,45.78,46.63,1.06,1.92,(.62,.60,.54));caixa(-14.0,-13.985,45.80,46.61,1.24,1.90,(.68,.66,.60));caixa(-13.985,-13.97,45.86,46.6,1.08,1.2,(.88,.87,.83));caixa(-13.97,-13.965,46.3,46.5,1.1,1.18,(.7,.15,.12));caixa(-13.985,-13.95,46.05,46.08,1.5,1.62,(.2,.2,.2))
for k in range(6):caixa(-14.35,-14.02,46.75+.01*(k%2),47.18+.01*(k%2),1.04+.028*k,1.064+.028*k,(.58,.42,.28))
# recanto norte: armários, pia, estante azulejada
caixa(LU0,-14.05,NV0+.01,40.6,ZALC,1.93,(.42,.52,.45));caixa(-14.05,-14.045,40.17,40.18,ZALC+.05,1.9,(.3,.38,.32))
caixa(LU0,-14.08,40.65,41.74,ZALC,2.13,(.55,.60,.66))
for k in range(5):v_=40.65+.2725*k;caixa(-14.08,-14.075,max(40.65,v_-.006),min(41.74,v_+.006),ZALC,2.13,(.38,.42,.47))
for m in range(6):z_=ZALC+.398*m;caixa(-14.08,-14.074,40.65,41.74,max(ZALC,z_-.006),min(2.13,z_+.006),(.38,.42,.47))
for k in range(4):
    for m in range(5):caixa(-14.075,-14.07,40.72+.2725*k,40.84+.2725*k,ZALC+.398*m+.2,ZALC+.398*m+.27,(.9,.9,.88))
for k in range(5):caixa(-14.45+.02*(k%2),-14.12,40.75+.18*k,40.9+.18*k,2.13,2.19+.03*(k%3),(.62,.63,.62))
caixa(LU0,-14.05,41.80,CN1-.01,ZALC,1.70,(.50,.23,.09));caixa(-14.05,-14.02,42.2,42.26,.95,1.0,(.2,.15,.1));caixa(LU0+.05,-14.12,42.15,42.55,1.70,2.0,(.62,.45,.26))
bancada(-13.88,-12.92,NV0+.006,40.35,1.10,((-13.6,-12.98),),'u',1);caixa(-13.62,-13.12,NV0+.08,40.25,1.10,1.105,(.4,.39,.36));cil((-13.35,NV0+.02,1.42),(-13.35,NV0+.16,1.42),.014,(.75,.75,.73),6);cil((-13.35,NV0+.16,1.42),(-13.35,NV0+.16,1.36),.012,(.75,.75,.73),6);caixa(-13.52,-13.24,NV0+.006,NV0+.012,1.72,2.08,(.95,.95,.94))
cil((-13.12,40.62,ZALC),(-13.12,40.62,.82),.19,(.07,.09,.13),14);tampo_c((-13.12,40.62,.82),.19,(.05,.06,.1))
_C=((-12.90,-12.78),(-11.76,-11.62),(-10.64,-10.50),(-9.60,-9.46));VE0_,VE1_=NV0+.006,40.20
for a_,b_ in _C:caixa(a_,b_,VE0_,VE1_,ZALC,2.12,MRM)
for z_ in (.60,1.10,1.60,2.12):
    for (_,a_),(b_,_) in zip(_C[:-1],_C[1:]):caixa(a_,b_,VE0_,VE1_,z_,z_+.09,MRM)
for a_,b_ in _C:caixa(a_,b_,VE0_,VE1_,2.12,2.21,MRM)
_K=((.75,.78,.74),(.45,.22,.1),(.88,.86,.8),(.12,.3,.6),(.72,.3,.16),(.82,.7,.4),(.3,.34,.36))
for m,(z_,h_) in enumerate(((.69,.2),(1.19,.24),(1.69,.26),(ZALC,.3))):
    for n_,((_,a_),(b_,_)) in enumerate(zip(_C[:-1],_C[1:])):
        for k in range(7):u_=a_+.1+.13*k;cil((u_,40.02,z_),(u_,40.02,z_+h_*(.6+.4*((k*3+m+n_)%4)/3)),.042,_K[(k*2+m+3*n_)%7],7)
for a_,b_,z1_,c_ in ((-12.75,-12.45,2.38,(.9,.9,.88)),(-12.1,-11.75,2.45,(.86,.85,.8)),(-10.35,-9.6,2.45,(.12,.12,.13))):caixa(a_,b_,40.0,40.18,2.21,z1_,c_)
for a_,b_,z1_ in ((-11.72,-11.34,2.63),(-11.28,-10.85,2.97),(-10.83,-10.50,2.95)):caixa(a_,b_,NV0+.05,NV0+.07,2.21,min(ZL-.01,z1_),(.78,.72,.42));caixa(a_+.08,b_-.08,NV0+.07,NV0+.075,2.27,min(ZL-.06,z1_-.06),(.72,.42,.32))
# parede leste do recanto: quadro branco, cartaz roxo, faixa amarela; parede leste da sala: quadro grande, caixa de primeiros socorros
caixa(NU1-.02,NU1-.006,41.55,42.52,1.36,2.13,(.93,.96,.97));caixa(NU1-.018,NU1-.006,41.30,42.05,2.27,2.75,(.33,.22,.48));caixa(NU1-.01,NU1-.006,41.0,CN1-.02,2.14,2.27,(.85,.72,.12))
caixa(LU1-.03,LU1,43.70,47.45,1.24,2.46,(.72,.72,.72));caixa(LU1-.034,LU1-.03,43.73,47.42,1.27,2.43,(.97,.97,.95));caixa(LU1-.09,LU1-.034,43.73,47.42,1.22,1.24,(.7,.7,.7));caixa(LU1-.056,LU1-.05,45.42,45.62,2.5,2.6,(.96,.96,.95))
caixa(LU1-.16,LU1,47.62,47.98,1.70,2.12,(.95,.95,.94));disco_p((LU1-.165,47.8,1.93),'u',.05,(.75,.15,.1))
for v_ in (47.75,):
    caixa(LU1-.42,LU1-.06,v_-.16,v_+.16,.72,.76,(.92,.90,.84))
    for du in (-.38,-.10):
        for dv in (-.13,.13):cil((LU1+du,v_+dv,ZALC),(LU1+du,v_+dv,.72),.012,(.1,.1,.1),5)
# bancadas do meio: duas com tampo branco sobre nichos azulejados e a do recanto, que fecha até a parede leste dele
def bancada_meio(u0,u1,v0,v1,n_,frente):
    zt_=1.17;caixa(u0,u1,v0,v1,zt_-.04,zt_,(.95,.93,.83));u0_,u1_,v0_,v1_=u0+.05,u1-.05,v0+.05,v1-.05;w=(u1_-u0_-.12)/n_;caixa(u0_,u1_,v0_,v1_,zt_-.16,zt_-.04,MRM);ocl(u0,u1,v0,v1,ZALC,zt_)
    for k in range(n_+1):caixa(u0_+w*k,u0_+w*k+.12,v0_,v1_,ZALC,zt_-.16,MRM)
    for k in range(n_):q=(v1_-.06,v1_) if frente<0 else (v0_,v0_+.06);caixa(u0_+w*k+.12,u0_+w*(k+1),*q,ZALC,zt_-.16,(.62,.60,.56))
    return [(u0_+w*k+.12,u0_+w*(k+1)) for k in range(n_)]
_n=bancada_meio(-12.64,-8.77,46.06,47.35,4,-1)
for (a_,b_),h_ in zip(_n[2:],(.75,.70)):
    for k in range(2):caixa(a_+.03+(b_-a_-.06)/2*k,a_+.02+(b_-a_-.06)/2*(k+1),46.16,46.75,ZALC,h_,(.55,.33,.18))
for k in range(3):cil((_n[0][0]+.1+.2*k,46.25,.2),(_n[0][0]+.1+.2*k,46.9,.75),.01,(.1,.1,.1),4)
bancada_meio(-12.62,-8.78,43.76,44.96,4,1)
caixa(-12.85,NU1,41.99,42.88,1.13,1.17,(.95,.95,.93));caixa(-12.80,NU1,42.04,42.83,ZALC,1.13,(.74,.70,.64));ocl(-12.85,NU1,41.99,42.88,ZALC,1.17)
for v0_,v1_,b_ in ((43.95,44.75,43.76),(46.25,47.05,46.06)):caixa(-13.12,-12.60,v0_,v1_,.96,1.0,(.62,.62,.6));caixa(-13.02,-12.70,v0_+.12,v1_-.3,1.0,1.003,(.42,.42,.41));caixa(-13.05,-12.65,v0_+.05,v1_-.05,ZALC,.96,MRM);cil((-12.72,v1_-.2,1.0),(-12.72,v1_-.2,1.28),.014,(.75,.75,.73),6);cil((-12.72,v1_-.2,1.28),(-12.86,v1_-.2,1.26),.012,(.7,.15,.1),6)
for u_,c_ in ((-10.95,(.20,.13,.10)),(-10.0,(.60,.07,.07))):
    caixa(u_-.22,u_+.22,41.2,41.62,.58,.62,c_);caixa(u_-.21,u_+.21,41.62,41.66,.72,1.12,c_)
    for s1 in (-1,1):
        for s2 in (-1,1):cil((u_+s1*.18,41.41+s2*.18,ZALC),(u_+s1*.18,41.41+s2*.18,.58),.012,(.1,.1,.11),5)
for u_,v_ in ((-12.72,44.12),(-9.90,44.15),(-12.62,46.95),(-9.84,46.95),(-13.1,41.15),(-11.0,41.0)):cil((u_,v_,ZL-.07),(u_,v_,ZL),.05,(.93,.92,.88),10);cil((u_,v_,ZL-.24),(u_,v_,ZL-.07),.025,(1.,.98,.88),8)
reg('laboratorio','laboratório de ciências',[LU0,LU1,NV0,LVS],'**27/12/2026, refeito inteiro.** Pose da 34 pelo ajuste conjunto com a 38 e a 32: (−11,08; 44,42), rumo 355,0, 2,12 m acima do corredor grande; as três janelas da parede oeste, vistas dos dois lados, e as três da parede sul, vistas também do pátio, caem nos mesmos lugares. Sala de 6,8 × 5,4 m mais o recanto da estante (5,3 × 2,9 m). O piso está a 0,14 m, e não a 0,25: pé da parede leste, módulo da lajota (0,303 m) e a 33 concordam; a câmera ficou então a 1,98 m do piso, mais alta que nas outras esferas. Teto medido a 3,08 a 3,10, desenhado em 2,99, sob o piso de cima. Duas vigas com fundo a 2,67. Medidas nas elevações das quatro paredes e nas plantas do piso, das bancadas e do teto','medida')
reg('laboratorio_moveis','móveis do laboratório',['N','L','S','O'],'esfera 34, uma foto só, com a profundidade pela altura do tampo (±0,1 m): duas bancadas centrais de 3,9 × 1,2 m sobre nichos azulejados, balcão do recanto, bancadas da parede oeste com capela e estufa, armário de vidro, armários de aço e de madeira, estante azulejada de 3 × 4 vãos, pia, quadros, ventiladores. O conteúdo das prateleiras é simplificado. **Não desenhados:** os dois esqueletos, os torsos e os modelos anatômicos','estimada')
# ===== capela (esfera 18), atrás do vidro S_cap na parede sul do pátio =====
KU0,KU1,KV0,KV1=5.95,8.2,VS,3.62;ZK=3.0
chao(KU0,KU1,KV0,KV1,.006,(.6,.38,.2))
caixa_sem_laminas(KU0-.15,KU0,KV0,KV1+.15,0,ZK,(.95,.93,.92));caixa_sem_laminas(KU1,KU1+.15,KV0,KV1+.15,0,ZK,(.95,.93,.92));caixa_sem_laminas(KU0,KU1,KV1,KV1+.15,0,ZK,(.95,.93,.92))
for b_ in ((KU0-.15,KU0,KV0,KV1+.15),(KU1,KU1+.15,KV0,KV1+.15),(KU0,KU1,KV1,KV1+.15)):corte(*b_,0,ZK,'parede_capela')  # etapa 3, parte 2: as paredes entravam na lâmina do corredor (v −0,45) e a laje do corredor amarelo entrava nelas (u 8,2), com as faces no mesmo plano
laje('laje_capela',KU0-.15,KU1+.15,KV0,KV1+.15,ZK,ZK+.1,(.95,.94,.93),'capela')
for b_ in ((KU0-.15,KU0,KV0,KV1+.15),(KU1,KU1+.15,KV0,KV1+.15),(KU0,KU1,KV1,KV1+.15)):ocl(*b_,0,ZK)
for a_ in ((KU0,KU1,KV1-.012,KV1),(KU0,KU0+.012,KV0+.005,KV1),(KU1-.012,KU1,KV0+.005,KV1)):caixa(*a_,0,.08,(.7,.5,.3))
caixa(8.19-.012,8.19,1.77,1.83,1.55,1.95,(.35,.2,.1));caixa(8.19-.012,8.19,1.67,1.93,1.76,1.8,(.35,.2,.1))
caixa(8.188,8.2,.7,.8,.95,1.05,(.95,.95,.92))
for v_,z_ in ((1.3,1.32),(2.1,1.6)):caixa(KU0,KU0+.25,v_-.13,v_+.13,z_-.03,z_,(.65,.4,.2));cil((KU0+.12,v_,z_),(KU0+.12,v_,z_+.28),.04,(.3,.15,.12),8)
cil((7.83,3.3,0),(7.83,3.3,.62),.3,(.97,.97,.95),16);caixa(7.6,8.05,3.15,3.45,.62,.8,(.35,.22,.12));caixa(7.62,8.03,3.18,3.42,.8,.84,(.95,.95,.92));cil((7.95,3.45,.62),(7.95,3.45,.98),.07,(.35,.55,.85),8)
for u_,v_ in ((6.2,.2),(7.95,.2),(6.2,2.15),(7.95,2.15)):caixa(u_-.25,u_+.25,v_-.25,v_+.25,0,.45,(.85,.08,.08))
for u_ in (KU0+.02,KU1-.58):GL.append(((u_,KV0+.02,.05),(u_,KV0+.58,.05),(u_,KV0+.58,2.2),(u_,KV0+.02,2.2)))
reg('capela','capela',[KU0,KU1,KV0,KV1],'**ambiente novo.** Esfera 18 posicionada pelo vidro S_cap (u 6,17-8,01, já medido do pátio) e pela faixa tátil do pátio, que a esfera 18 vê pela porta a 0,15 m da posição modelada: (7,09; 1,25), rumo 173,1, inclinação medida (inclinacao.py); planta do piso de madeira pelo contato com a parede: 2,25 × 4,07 m, de u 5,95 a 8,2 e de v −0,45 a 3,62; mural no fundo como imagem plana; crucifixo, interruptor, 2 prateleiras com santos, mesa redonda com estante e bíblia, imagem de Maria e 4 bancos vermelhos de 0,5 m pelas elevações das 3 paredes; as 2 folhas de vidro estão abertas para dentro, encostadas nas paredes laterais; forro em arcos simplificado para plano a 3 m (estimado)','medida')
# ---- atlas de fotos
def amostra(s,P_,leitura=True):
    d=(geo.z_modelo(P_) if leitura else P_)-s['c'];th=np.arctan2(d[...,1],d[...,0]);az=(np.degrees(th)+AX-s['h']+180)%360-180;el=np.degrees(np.arctan2(d[...,2],np.hypot(d[...,0],d[...,1])));az,el=geo.nivel_para_foto(az,el,s['A'],s['B']);H,W_=s['im'].shape[:2];u=((az+180)/360*W_).astype(int)%W_;v=np.clip(((90-el)/180*H).astype(int),0,H-1);return s['im'][v,u]
def visivel(s,P_):
    "P_ (n,3): raio da esfera até o ponto não cruza oclusores"
    o=geo.z_leitura(s['c']);d=P_-o;ok=np.ones(len(P_),bool)  # os oclusores estão em altura de leitura
    for u0,u1,v0,v1,z0,z1 in OC:
        lo=(np.array([u0,v0,z0])-o);hi=(np.array([u1,v1,z1])-o)
        with np.errstate(divide='ignore',invalid='ignore'):
            t1=lo/d;t2=hi/d
        tmin=np.nanmax(np.minimum(t1,t2),axis=1);tmax=np.nanmin(np.maximum(t1,t2),axis=1);ok&=~((tmin<tmax)&(tmax>.002)&(tmin<1-.3/np.linalg.norm(d,axis=1)))
    return ok
# ===== letreiros: recompostos em alta resolução; posição e tamanho medidos nas elevações retificadas das fotos de 02/2024; transcrições em data/rogacionista/letreiros.csv =====
from PIL import ImageDraw,ImageFont
F_C='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf';F_M='tools/rogacionista/fontes/Montserrat-wght.ttf';F_B=(F_M,700);F_S=(F_M,600);F_X=(F_M,800);LETC=[]
def _fonte(fonte,sz):
    if isinstance(fonte,tuple):
        F_=ImageFont.truetype(fonte[0],sz);F_.set_variation_by_axes([fonte[1]]);return F_
    return ImageFont.truetype(fonte,sz)
c255=lambda c:tuple(int(x*255) for x in c)
def poe(I,s,x0,x1,y0,y1,cor,fonte=F_B):
    "texto com a altura de maiúscula y0-y1 e a largura exata x0-x1"
    cap=max(4,int(y1-y0));sz=int(cap*1.4);F=_fonte(fonte,sz);bb=F.getbbox('H');sz=int(sz*cap/(bb[3]-bb[1]));F=_fonte(fonte,sz);bb=F.getbbox('H');tw=int(F.getlength(s))+20;M=Image.new('L',(tw,cap*3),0);ImageDraw.Draw(M).text((10,cap-bb[1]),s,font=F,fill=255);b2=M.getbbox();M=M.crop((b2[0],0,b2[2],cap*3)).resize((int(x1-x0),cap*3),Image.LANCZOS);I.paste(Image.new('RGB',M.size,c255(cor)),(int(x0),int(y0)-cap),M)
def foto_uv(e,v,u0,u1,z0,z1,pxm):
    "recorte retificado no plano v, com a esquerda em u0 (lado de quem olha do norte) e o topo em z1"
    Nx,Ny=int(abs(u1-u0)*pxm),int((z1-z0)*pxm);X,Z=np.meshgrid(u0+(u1-u0)*(np.arange(Nx)+.5)/Nx,z1-(np.arange(Ny)+.5)/pxm);Pp=np.stack([X,np.full_like(X,v),Z],-1).reshape(-1,3);return Image.fromarray(amostra(FOTOS[e],Pp).reshape(Ny,Nx,3)[...,::-1])
def painel(nome,p0,ea,eb,I,ev,st,txt=None,frente=None):  # I em RGB; amostra() devolve BGR (cv2), por isso os murais invertem os canais antes
    a_=np.array(I)[::-1];La=np.linalg.norm(ea);SF.append(dict(nome=nome,p0=np.array(p0,float),ea=np.array(ea,float),eb=np.array(eb,float),px=a_.shape[1]/La,esf=[],img=a_,frente=frente));reg(nome,'letreiro',[list(np.round(p0,2))],ev,st)
    if txt:LETC.append((nome,txt,ev,st))
# mural da capela: retificação direta da esfera 18 no plano do fundo (sem escolha de foto por visibilidade)
_mw,_mh=int((KU1-.25-KU0)*150),int((2.8-.08)*150);_X,_Z=np.meshgrid(KU0+(np.arange(_mw)+.5)/150,2.8-(np.arange(_mh)+.5)/150);_Pm=np.stack([_X,np.full_like(_X,KV1-.014),_Z],-1).reshape(-1,3)
painel('mural_capela',(KU0,KV1-.014,.08),(KU1-.25-KU0,0,0),(0,0,2.8-.08),amostra(FOTOS[18],_Pm).reshape(_mh,_mw,3)[...,::-1],'mural "Aprendei de mim" (Mt 11,29), pintura no fundo da capela, retificado da esfera 18; é um mural plano, por isso fica como imagem','medida')
# ===== corredor amarelo e foyer da estátua (esferas 16 e 21) =====
# Esfera 21 em (8,95; 9,55), rumo 173,1, piso do foyer a 0,35 m: corredor pelo eixo visto da 16 (piso u 8,12-9,78), distância pela rampa e pela base do pedestal vistas das duas esferas.
F21U,F21V,ZF=9.08,9.55,.35;_d=F21U-8.95
CAM=(.93,.85,.68);AMA=(.9,.72,.28);GRAF=(.42,.31,.16);VERM=(.75,.05,.05);PRETO=(.06,.05,.04);GRAN=(.8,.73,.6);MAD=(.67,.48,.32);LED=(.98,.9,.25)
def _meio_plano(pts,A,B,C):
    "polígono pts (u, v, z) cortado pela reta A-B (u, v): fica a parte do lado oposto ao ponto C (10/12/2026)"
    cr=lambda p:(B[0]-A[0])*(p[1]-A[1])-(B[1]-A[1])*(p[0]-A[0]);sc=np.sign(cr(C));R=[]
    for i,p in enumerate(pts):
        q=pts[(i+1)%len(pts)];dp,dq=cr(p)*sc,cr(q)*sc
        if dp<=0:R.append(p)
        if dp*dq<0:t=dp/(dp-dq);R.append(tuple(float(p[j]+t*(q[j]-p[j])) for j in range(3)))
    return R
def seg_muro(P,Q,z0,z1,col,furos=(),esp=.15,sinal=1):
    "parede de P a Q (u,v), face interna em P-Q, espessura para o lado de fora (sinal); furos (s0,s1,z0,z1) em metros ao longo de P-Q"
    P=np.array(P,float);Q=np.array(Q,float);L=float(np.linalg.norm(Q-P));e=(Q-P)/L;n=np.array([-e[1],e[0]])*sinal*esp
    cortes=sorted(set([0.,L]+[f[0] for f in furos]+[f[1] for f in furos]))
    def pt(s,z,o=0):p=P+e*s+(n if o else 0);return (float(p[0]),float(p[1]),z)
    for a,b in zip(cortes[:-1],cortes[1:]):
        m=(a+b)/2;zs=[z0]
        for f in furos:
            if f[0]<=m<=f[1]:zs+=[f[2],f[3]]
        zs.append(z1);zs=sorted(zs)
        for k in range(0,len(zs),2):
            if zs[k+1]-zs[k]<1e-3:continue
            quad(pt(a,zs[k]),pt(b,zs[k]),pt(b,zs[k+1]),pt(a,zs[k+1]),col);quad(pt(a,zs[k],1),pt(b,zs[k],1),pt(b,zs[k+1],1),pt(a,zs[k+1],1),col)
    for f in furos:
        for s_ in (f[0],f[1]):quad(pt(s_,f[2]),pt(s_,f[3]),pt(s_,f[3],1),pt(s_,f[2],1),(.85,.85,.83))
        for z_ in (f[2],f[3]):
            q_=[pt(f[0],z_),pt(f[1],z_),pt(f[1],z_,1),pt(f[0],z_,1)]
            if z_==f[2] and len(f)>4:q_=_meio_plano(q_,*f[4])  # f[4]=(A, B, C): borda A-B de um piso no plano da soleira, com C dentro dele: a soleira fica só do lado de fora
            for k_ in range(1,len(q_)-1):tri([q_[0],q_[k_],q_[k_+1]],(.85,.85,.83))
# corredor amarelo: do corredor do térreo (v=VS) até a boca em v=6,35; teto a 2,35 (verga vista da 16 a 2,33 e da 21 a 0,35+2,03)
ZYF=2.85  # teto do corredor: 2,90 a 2,93 m (16, verga a 27,4° e 2,17 m; 13, 2,9 a 3,1; 23/12/2026). Os 2,35 m são só a boca do fundo (21 e 16), abaixo de uma verga; eu os tinha posto no corredor inteiro
YU0,YU1,YV0,YV1,ZYT=KU1+.15,9.85,VS,6.35,2.35  # paredes comuns: a da capela (esfera 18) a oeste e a do banheiro feminino (lim 9,91, espessura 6 cm) a leste
quad((YU0+.012,YV0,0),(YU0+.012,YV1,0),(YU0+.012,YV1,ZYF),(YU0+.012,YV0,ZYF),AMA);quad((YU1-.012,YV0,0),(YU1-.012,YV1,0),(YU1-.012,YV1,ZYF),(YU1-.012,YV0,ZYF),AMA);caixa(YU1,YU1+.15,4.39,YV1-.004,0,ZYF,AMA);ocl(YU1,YU1+.15,4.39,YV1,0,ZYF)
laje('forro_corredor_amarelo',YU0-.15,YU1+.15,YV0,YV1,ZYF,ZYF+.12,(.93,.9,.8),'corredor_amarelo')
caixa_sem_face(YU0,YU1,YV1-.16,YV1-.15,ZYT+.004,ZYF,AMA,('z1','v1'))  # verga da boca
RV0,RV1=5.75,8.1;ZRY=lambda v:0. if v<=RV0 else (ZF if v>=RV1 else ZF*(v-RV0)/(RV1-RV0))
chao(YU0,YU1,YV0,RV0,.004,(.86,.8,.62))
# etapa 3: a rampa encosta no chão desenhado dos dois lados (térreo em z 0 e foyer em ZF+0,003). Antes ia de 0,004 a ZF+0,004, a cota
# registrada dos pisos vizinhos; com cada nível do chão desenhado num z só, ficavam degraus de 4 mm (pé) e 1 mm (topo) sem face, e os
# raios rasantes da esfera 21 passavam por baixo da borda do piso do vestíbulo (4 raios perdidos, achados pelo cor_furo)
ZRP=lambda v:ZRY(v)*(ZF+.003)/ZF
nR=11
for i in range(nR):
    a_=RV0+(RV1-RV0)*i/nR;b_=RV0+(RV1-RV0)*(i+1)/nR;quad((YU0,a_,ZRP(a_)),(YU1,a_,ZRP(a_)),(YU1,b_,ZRP(b_)),(YU0,b_,ZRP(b_)),(.86,.8,.62))
    m_=(a_+b_)/2;quad((YU0+.15,m_-.02,ZRP(m_)+.004),(YU1-.15,m_-.02,ZRP(m_)+.004),(YU1-.15,m_+.02,ZRP(m_)+.004),(YU0+.15,m_+.02,ZRP(m_)+.004),PRETO)
reg('corredor_amarelo','corredor amarelo até o foyer',[YU0,YU1,YV0,YV1],'esfera 16: largura do piso de 1,66 m pela planta retificada, e 1,55 m pela esfera 21; **conflito em aberto:** a 16 põe a face oeste em u=8,12 e a 21 em 8,2, mas a capela, medida pela 18, tem a parede leste de 8,2 a 8,35; adotei a parede da capela como parede comum (face do corredor em 8,35) e, a leste, a parede do banheiro feminino (face em 9,85): largura de 1,50 m, que concorda com o vão S_c lido pela esfera 13 (8,38 a 9,91) e com a 21 (1,55), e não com a 16 (1,66); começo em v=VS; teto a 2,35 m pela verga da boca, vista da 16 (el +3,8 a 8,7 m: 2,33) e da 21 (el +5 a 3,2 m: 0,35+2,03); paredes amarelas; a porta na parede oeste vista da 21 não foi posta (sem medida)','medida')
reg('rampa_foyer','rampa do corredor ao foyer',[RV0,RV1,ZF],'11 a 12 faixas antiderrapantes; da 21, faixas a 0,21 m com a mais próxima a 1,52 m (ajuste com resíduo de 1 cm); começo em v≈5,8 visto da 16 (piso ainda no nível dela) e 5,72 pela 21; **desnível de 0,35 m** pela base do pedestal e pela borda do foyer vistas da 16 contra as distâncias medidas da 21 (0,24 a 0,41 conforme a leitura); inclinação resultante de cerca de 15%, alta, com ±0,1 m','estimada')
# vestíbulo com grades entre a boca do corredor e o foyer
VU0,VU1,VV0,VV1=8.19+_d,9.71+_d,YV1,8.51
chao(VU0,VU1,RV1,VV1,ZF+.003,(.86,.8,.62))  # etapa 3: ZF+0,003 como o foyer (era +0,004; os dois eram o mesmo nível desenhado)
# etapa 3: atrás das grades (0,45 m de cada lado, até as caixas que fecham o que não foi visto) não havia chão nenhum, e a oeste também
# não entre a grade (VU0) e a borda da rampa (YU0, 3 cm): raios rasantes da esfera 21 que passavam rente à borda da rampa caíam no vão
# (5 raios perdidos quando a rampa baixou 3 mm, achados pelo cor_furo; o vão já existia, vertical a partir de u 8,34 não achava nada).
# Chão suposto: continua a rampa e o piso do vestíbulo, onde as grades já se apoiam (base em ZRY).
_vR=[YV1]+[RV0+(RV1-RV0)*i/nR for i in range(nR) if RV0+(RV1-RV0)*i/nR>YV1]+[RV1]
for a_,b_ in zip(_vR[:-1],_vR[1:]):
    for x0_,x1_ in ((VU0-.45,YU0),(YU1,VU1+.45)):quad((x0_,a_,ZRP(a_)),(x1_,a_,ZRP(a_)),(x1_,b_,ZRP(b_)),(x0_,b_,ZRP(b_)),(.86,.8,.62))
chao(VU0-.45,VU0,RV1,VV1,ZF+.003,(.86,.8,.62));chao(VU1,VU1+.45,RV1,VV1,ZF+.003,(.86,.8,.62))
reg('piso_atras_grades_vestibulo','piso atrás das grades do vestíbulo do foyer',[VU0-.45,VU1+.45,YV1,VV1],'nenhuma foto mostra; continua a rampa e o vestíbulo até as caixas que fecham o não visto, onde a base das grades já se apoiava; antes não havia chão e os raios rentes à rampa (esfera 21) passavam','suposta')
for u_,sg in ((VU0,-1),(VU1,1)):
    caixa(min(u_+sg*.45,u_+sg*.6),max(u_+sg*.45,u_+sg*.6),VV0,VV1-.15,0,ZF+3.0,GRAF);ocl(min(u_+sg*.45,u_+sg*.6),max(u_+sg*.45,u_+sg*.6),VV0,VV1,0,ZF+3.0)
    for v_ in np.arange(VV0+.05,VV1-.15,.12):  # etapa 3, parte 2: grades até a face norte do muro do foyer (VV1−0,15), não até VV1
        v_=float(v_);caixa(u_-.015,u_+.015,v_-.012,v_+.012,ZRY(v_),ZF+2.2,(.93,.93,.9))
    for z_ in (.55,1.1,1.65,2.2):caixa(u_-.02,u_+.02,VV0,VV1-.15,ZF+z_-.02,ZF+z_+.02,(.93,.93,.9))
caixa(VU0-.6,VU1+.6,VV0-.15,VV0,ZYT,ZF+3.0,GRAF);corte(VU0-.6,VU1+.6,VV0-.15,VV0,ZYT,ZF+3.0,'parede_vestibulo')
laje('cobertura_vestibulo',VU0-.6,VU1+.6,VV0,VV1,ZF+3.0,ZF+3.08,(.9,.88,.82),'vestibulo_foyer',0)
reg('vestibulo_foyer','vestíbulo com grades',[VU0,VU1,VV0,VV1],'esfera 21: grades brancas dos dois lados (portões), largura de 1,52 m pela base das grades junto ao tapete (az 150 e 210, el -53); boca do corredor amarelo em v≈6,35 pelas arestas das paredes amarelas (az 167 e 194); parede de grafiato acima da boca; o que fica atrás das grades não foi visto e está fechado a 0,45 m','estimada')
caixa(8.55+_d,9.35+_d,8.1,8.55,ZF+.003,ZF+.011,(.4,.25,.18))  # tapete apoiado no piso do vestíbulo (etapa 3: piso baixou 1 mm)
# foyer: planta pela esfera 21 (piso retificado, câmera a 1,75 m; as bases das portas caem em z≈0 nas duas portas, o que confere escala)
FW,FE,FN,FD=6.45+_d,11.04+_d,8.51,10.28;NQ0,NQ1,NQV=8.31+_d,9.5+_d,12.82;ZFT=ZF+4.15
assert abs(VV1-FN)<1e-9  # o fechamento junto ao vestíbulo (acima) para em VV1−0,15, a face de trás do muro do foyer
chao(FW,FE,FN,FD,ZF+.003,GRAN);tri([(FW,FD,ZF+.003),(FE,FD,ZF+.003),(NQ1,NQV,ZF+.003)],GRAN);tri([(FW,FD,ZF+.003),(NQ1,NQV,ZF+.003),(NQ0,NQV,ZF+.003)],GRAN)
caixa(FW-.15,VU0,FN-.15,FN,ZF,ZFT,CAM);corte(FW-.15,VU0,FN-.15,FN,ZF,ZFT,'muro_foyer_N_O')  # etapa 3, parte 2: era seg_muro (duas faces, sem topo nem pontas, quina
caixa(VU1,FE+.15,FN-.15,FN,ZF,ZFT,CAM);corte(VU1,FE+.15,FN-.15,FN,ZF,ZFT,'muro_foyer_N_L')  # FW−0,15 a FW vazia): a cobertura do vestíbulo e as grades entravam nele, com as pontas no plano das faces (330 raios)
caixa(VU0,VU1,FN-.15,FN,ZF+2.43,ZFT,CAM);corte(VU0,VU1,FN-.15,FN,ZF+2.43,ZFT,'verga_vestibulo')
seg_muro((FW,FN),(FW,FD),ZF,ZFT,CAM,[(9.25-FN,10.25-FN,ZF+.003,ZF+2.05)],sinal=1)  # etapa 3: a soleira do vão no nível do piso do foyer (era ZF, 3 mm abaixo: degrau sem face na porta)
seg_muro((FE,FN),(FE,FD),ZF,ZFT,CAM,[(8.62-FN,10.23-FN,ZF,ZF+2.0)],sinal=-1)
seg_muro((FW,FD),(NQ0,NQV),ZF,ZFT,CAM,[(1.46,2.7,ZF+.5,ZF+2.0)],sinal=1)
seg_muro((FE,FD),(NQ1,NQV),ZF,ZFT,CAM,[(1.34,2.62,ZF+.6,ZF+2.0)],sinal=-1)
for b_ in ((FW-.15,FE+.15,FN-.15,FN),(FW-.15,FW,FN,FD),(FE,FE+.15,FN,FD)):ocl(*b_,ZF,ZFT)
# portas corta-fogo (folhas vermelhas no vão) e vidros escuros das janelas das diagonais
quad((FW-.15,10.25,ZF),(FW-.15-.996,10.163,ZF),(FW-.15-.996,10.163,ZF+2.05),(FW-.15,10.25,ZF+2.05),VERM);  # porta oeste aberta para o salão, como na esfera 23 (folha do lado sul, encostada)
quad((FE+.15,10.23,ZF),(FE+.95,10.23,ZF),(FE+.95,10.23,ZF+2.0),(FE+.15,10.23,ZF+2.0),VERM)  # porta dupla aberta para o auditório, como na esfera 20: folha sul encostada, folha norte a 35° (borda livre em az 205 da 20); na 21 ela aparece fechada
_fl=np.array([FE+.15,8.62])+.805*np.array([math.sin(math.radians(35)),math.cos(math.radians(35))]);quad((FE+.15,8.62,ZF),(*_fl,ZF),(*_fl,ZF+2.0),(FE+.15,8.62,ZF+2.0),VERM)
caixa(FW-.06,FW-.03,9.3,9.36,ZF+1.0,ZF+1.04,(.8,.8,.8));caixa(FE+.03,FE+.06,9.3,9.36,ZF+1.0,ZF+1.04,(.8,.8,.8))
def vidro_diag(P,Q,s0,s1,z0,z1,sinal,transp=False):
    P=np.array(P,float);Q=np.array(Q,float);L=np.linalg.norm(Q-P);e=(Q-P)/L;n=np.array([-e[1],e[0]])*sinal*.07
    a_=P+e*s0+n;b_=P+e*s1+n
    if transp:GL.append(((*a_,z0),(*b_,z0),(*b_,z1),(*a_,z1)))
    else:quad((*a_,z0),(*b_,z0),(*b_,z1),(*a_,z1),(.03,.03,.04))
    for s_,t_ in ((s0-.05,s0),(s1,s1+.05)):
        c_=P+e*s_-n/.07*.01;d_=P+e*t_-n/.07*.01;quad(  # etapa 3, parte 2: 1 cm à frente da face (estavam no plano dela: 720 raios)
            (*c_,z0-.05),(*d_,z0-.05),(*d_,z1+.05),(*c_,z1+.05),(.95,.95,.94))
vidro_diag((FW,FD),(NQ0,NQV),1.46,2.7,ZF+.5,ZF+2.0,1,True);  # a sudoeste dá para o salão: a esfera 24 vê por ela a porta dupla vermelha do foyer
vidro_diag((FE,FD),(NQ1,NQV),1.34,2.62,ZF+.6,ZF+2.0,-1,True)  # a sudeste dá para o auditório: a esfera 19 vê a estátua por ela
# rodapé preto
for P_,Q_,sg in (((FW,FN),(VU0,FN),-1),((VU1,FN),(FE,FN),-1),((FW,FN),(FW,9.25),1),((FW,10.25),(FW,FD),1),((FE,FN),(FE,8.62),-1),((FE,10.23),(FE,FD),-1),((FW,FD),(NQ0,NQV),1),((FE,FD),(NQ1,NQV),-1)):
    P_=np.array(P_,float);Q_=np.array(Q_,float);L_=np.linalg.norm(Q_-P_);e_=(Q_-P_)/L_;n_=np.array([e_[1],-e_[0]])*sg*.012;a_=P_+n_;b_=Q_+n_;quad((*a_,ZF),(*b_,ZF),(*b_,ZF+.08),(*a_,ZF+.08),PRETO)
# hidrante na parede norte
caixa(6.91+_d,7.62+_d,FN,FN+.05,ZF+.37,ZF+1.58,VERM);cil((7.27+_d,FN+.05,ZF+1.1),(7.27+_d,FN+.07,ZF+1.1),.11,(.1,.1,.1),12)
# nicho da estátua: painel de madeira a 1,15 m, faixas de LED nas quinas da boca, pedestal e estátua
NQF=NQV+1.16
caixa(NQ0,NQ1,NQF,NQF+.1,ZF,ZFT,MAD);caixa(NQ0-.12,NQ0,NQV,NQF,ZF,ZFT,CAM);caixa(NQ1,NQ1+.12,NQV,NQF,ZF,ZFT,CAM);chao(NQ0,NQ1,NQV,NQF,ZF+.003,GRAN)
for u_ in (NQ0+.005,NQ1-.005):caixa(u_-.03,u_+.03,NQV,NQV+.06,ZF+.08,ZFT-.3,LED)
caixa(8.62+_d,9.22+_d,NQV+.03,NQV+.63,ZF,ZF+.66,(.95,.94,.9));cil((8.92+_d,NQV+.33,ZF+.66),(8.92+_d,NQV+.33,ZF+1.75),.2,(.95,.94,.92),14);cil((8.92+_d,NQV+.33,ZF+1.75),(8.92+_d,NQV+.33,ZF+1.92),.1,(.95,.94,.92),12)
cil((8.92+_d,NQV-.45,ZF),(8.92+_d,NQV-.45,ZF+.2),.12,(.6,.12,.1),10)
for k in range(10):
    t_=k/10*2*np.pi;b_=np.array([8.92,NQV-.45,ZF+.2]);d_=np.array([math.cos(t_),math.sin(t_),0]);p_=b_+d_*.35+np.array([0,0,.25]);lt=np.array([-d_[1],d_[0],0])*.05;tri([b_,p_+lt,p_-lt],(.25,.45,.18))
# fechamento acima das diagonais e cobertura translúcida em abóbada (eixo norte-sul)
tri([(FW,FD,ZFT),(NQ0,NQV,ZFT),(FW,NQV,ZFT)],CAM);tri([(FE,FD,ZFT),(FE,NQV,ZFT),(NQ1,NQV,ZFT)],CAM)
quad((FW,NQV,ZFT),(FE,NQV,ZFT),(FE,NQV+.15,ZFT),(FW,NQV+.15,ZFT),CAM)
nA=8;uc_=(FW+FE)/2;ra_=(FE-FW)/2
for k in range(nA):
    t0=math.pi*k/nA;t1=math.pi*(k+1)/nA;u0_=uc_-ra_*math.cos(t0);u1_=uc_-ra_*math.cos(t1);z0_=ZFT+.8*math.sin(t0);z1_=ZFT+.8*math.sin(t1)
    GL.append(((u0_,FN,z0_),(u1_,FN,z1_),(u1_,NQV,z1_),(u0_,NQV,z0_)))
for v_ in (FN,NQV):
    for k in range(nA):
        t0=math.pi*k/nA;t1=math.pi*(k+1)/nA;tri([(uc_,v_,ZFT),(uc_-ra_*math.cos(t0),v_,ZFT+.8*math.sin(t0)),(uc_-ra_*math.cos(t1),v_,ZFT+.8*math.sin(t1))],CAM)
# hastes radiais a partir do anel sobre o nicho
AN=np.array([8.83+_d,12.55,ZF+3.95]);cil(AN-[0,0,.03],AN+[0,0,.03],.32,(.45,.42,.4),18)
for k in range(17):
    t_=math.radians(-170+k*20);d_=np.array([math.sin(t_),-math.cos(t_),0])
    p0_=AN+d_*.32;p1_=AN+d_*np.clip(3.6,0,9)+np.array([0,0,.12]);p1_[0]=min(max(p1_[0],FW+.1),FE-.1);p1_[1]=max(p1_[1],FN+.1)
    cil(p0_,p1_,.012,(.45,.42,.4),5)
reg('foyer','foyer da estátua',[FW,FE,FN,NQV],'**ambiente novo.** Esfera 21 em (9,08; 9,55), 0,13 m a leste da leitura pela 16, para caber o corredor ao lado da capela; com a mesma convenção de rumo da 18 (o corredor fica exatamente em az 180); planta pela retificação do piso da 21: parede norte em v=8,51, oeste em u=6,58, leste em 11,17, diagonais até a boca do nicho (8,44 a 9,63; v=12,82); as quinas lidas na foto caem nas quinas previstas (az 74, 113, -117 e -71); porta corta-fogo simples a oeste (v 9,25 a 10,25, até 2,05 m) e dupla a leste (8,62 a 10,23, até 2,0 m), com a base das duas em z≈0; janelas de vidro escuro nas diagonais, 1,25 × 1,4 m nas duas (de 0,5-0,6 a 2,0 m); hidrante de 0,7 × 1,2 m na parede norte; topo das paredes de 4,0 a 4,4 m (adotado 4,15)','medida')
reg('foyer_cobertura','cobertura translúcida e hastes do foyer',[FW,FE,FN,NQV],'esfera 21: telhas translúcidas em arcos e hastes metálicas curvas que saem de um anel sobre o nicho (az 2, el 34, cerca de 3,95 m); a altura da abóbada (0,8 m acima das paredes) e o traçado das hastes são supostos; as bolas de flores penduradas não foram modeladas','inferida')
reg('nicho_estatua','nicho com estátua',[NQ0,NQ1,NQV,NQF],'esfera 21: faixas de LED nas quinas da boca (az -8,5 e 11), painel de madeira a 1,16 m pela largura angular (az -6,3 a 9); pedestal de 0,66 m (topo em el -18, base em -27,5) com a frente em v=12,8, o que a esfera 16 confirma pela base do pedestal (el -5,3 → 15,2 m); estátua branca de cerca de 1,35 m simplificada em cilindros; vaso vermelho com planta à frente','estimada')
reg('foyer_vidros','janelas escuras do foyer',[[FW,FD],[FE,FD]],'as duas são **vidro transparente**: a sudeste dá para o auditório (a esfera 19 vê por ela a estátua do nicho) e a sudoeste para o salão (a esfera 24 vê por ela a porta dupla vermelha do foyer); na foto da 21 os dois ambientes estavam escuros, e a figura de estátua nos vidros deve ser reflexo da estátua do nicho (não conferido)','estimada')
# ===== auditório (esferas 19 e 20) =====
# Esfera 20 por 8 pontos do foyer vistos pela porta dupla (resíduo 0,37°); esfera 19 por porta, janela e hidrante mais 4 símbolos de cadeirante no piso vistos pelas duas (ajuste conjunto, resíduo 0,15°). Quinas trianguladas pelas duas.
BRA=(.93,.93,.91);MADP=(.72,.48,.25);MADA=(.82,.62,.36);PAINM=(.85,.75,.6)
AUW,AUE,AUN,AUS,AUF=9.8,31.1,6.45,17.2,.3   # parede oeste ao sul do nicho, leste, fundo do palco, fundo da plateia; piso da frente
ZAT=4.5;ZST=.76;SFV=8.95;MW0,MW1=(13.49,8.44),(15.9,AUN)
# Sala 14 em cima (célula u 14,26 a 19,40 + parede leste suposta de 0,12; v até 6,97 + fundo de 0,12; laje de 3,23 a 3,70): o fundo
# do palco (v 6,30 a 6,45) e o trecho da parede diagonal com a face ao norte de v 7,09 param na face de baixo dessa laje (3,23 =
# FF − 0,14). Até 08/12/2026 subiam a 4,5 e entravam 0,15 m na sala (teste de intrusão). Fica aberto: a altura do auditório
# (4,5, sob as telhas) e a profundidade da Sala 14 (7,04, igual à da 15; interior não fotografado) se sobrepõem de v 6,45 a 7,09.
# Em u: até 19,40 (face de dentro da célula, onde a laje da sala acaba) o palco para em 3,23; sob a parede leste suposta (19,40 a
# 19,52) sobe até 3,70, o pé dela; depois de 19,52 vai a 4,5. Com um corte só em 19,52 ficava uma fresta de 0,12 m entre 3,23 e 3,70
# (vista da esfera 19); com um corte só em 19,40 as pontas do palco e da laje de fechamento ficavam no plano da face da sala
# (empate visto do centro da M_S14). As pontas agora ficam encostadas em sólidos, sem face à vista.
ZL14,UL14,UL14e=FF-.14,19.40,19.52;_t=(MW0[1]-7.09)/(MW0[1]-MW1[1]);MWX=(MW0[0]+_t*(MW1[0]-MW0[0]),7.09)
for b_,z_ in (((AUW-.15,AUW,NQV,AUS+.15),ZAT),((AUW-.15,AUE+.15,AUS,AUS+.15),ZAT),((AUE,AUE+.15,AUN-.15,AUS+.15),ZAT),((MW1[0],UL14,AUN-.15,AUN),ZL14),((UL14,UL14e,AUN-.15,AUN),FF+.33),((UL14e,AUE,AUN-.15,AUN),ZAT),((FE+.15,MW0[0],MW0[1]-.15,MW0[1]),ZAT)):
    caixa(*b_,0,z_,BRA);ocl(*b_,0,z_)
seg_muro(MW0,MW1,ZF,ZL14,PAINM,[(.95,1.8,ZST,ZST+2.0,(MW1,(MW0[0]+.9,MW0[1]-.6),(AUE,SFV)))],esp=.12,sinal=1);seg_muro(MW0,MWX,ZL14,ZAT,PAINM,esp=.12,sinal=1)  # 10/12/2026: a soleira da porta fica só fora do piso do palco, cuja borda passa dentro da espessura da parede (41 raios em z 0,76)
# piso: entrada no nível do foyer, frente a 0,30 (símbolos a 0,26 e entrada a 0,35), plateia em degraus a partir de v=11
chao(FE+.15,MW0[0]+.6,MW0[1],FD,ZF+.003,MADP)  # etapa 3: no nível do foyer (era +0,004)
chao(AUW,AUE,SFV,11.,AUF,MADP)
NT=7;PT=(AUS-11.)/NT;HT=.15
for k in range(NT):
    v0_=11.+k*PT;z_=AUF+(k+1)*HT;uw_=max(AUW,FE+.15-(v0_-FD)/(NQV-FD)*(FE+.15-AUW-.03))  # junto à diagonal sudeste do foyer
    caixa(uw_,AUE,v0_,AUS if k==NT-1 else v0_+PT,AUF,z_,MADP)
    caixa(uw_,AUE,v0_-.01,v0_+.03,z_-.02,z_+.002,(.55,.38,.2))
# símbolos de cadeirante (posições do ajuste conjunto)
for su,sv in ((19.1,10.12),(19.98,10.13),(22.53,10.04),(23.41,10.04)):
    cil((su,sv,AUF),(su,sv,AUF+.004),.3,(.3,.28,.27),16)
for a_,b_ in ((18.65,20.43),(22.08,23.86)):solo('faixa_plateia',(a_,b_,9.55,10.7),AUF+.003,(.6,.42,.24))  # etapa 3: revestimento do nível da frente da plateia (era quad solto 3 mm acima do piso)
# cadeiras: 7 fileiras nos degraus, blocos separados pelo corredor central (u 20,5 a 22,1) e pelos corredores junto às paredes
rng_=np.random.default_rng(19)
for k in range(NT):
    vs_=11.+k*PT+.25;zs_=AUF+(k+1)*HT
    uw_=max(AUW,FE+.15-(11.+k*PT+PT-FD)/(NQV-FD)*(FE+.15-AUW-.03))
    for a0_,a1_ in ((uw_+.8,20.5),(22.1,AUE-.8)):
        n_=int((a1_-a0_)/.53)
        for i in range(n_):
            u_=a0_+.265+i*.53;c_=[(.18,.2,.32),(.35,.37,.45),(.1,.3,.7)][int(rng_.integers(0,3)) if rng_.random()<.45 else 0]
            caixa(u_-.24,u_+.24,vs_,vs_+.45,zs_+.4,zs_+.48,c_);caixa(u_-.24,u_+.24,vs_+.4,vs_+.5,zs_+.4,zs_+1.0,c_);caixa(u_-.27,u_-.24,vs_,vs_+.5,zs_,zs_+.65,(.1,.1,.12))
# palco: topo a 0,76 (esfera 19: frente a 3,49 m, topo da face a el -25,7; esferas 19 e 20: fundo em v≈6,45), escada de 3 degraus na ponta oeste
PALCO=[(MW0[0]+.9,SFV),(AUE,SFV),(AUE,AUN),MW1,(MW0[0]+.9,MW0[1]-.6)]
def poli_caixa(pts,z0,z1,cT,cL):
    pts=[np.array(p,float) for p in pts];c_=sum(pts)/len(pts)
    for i in range(len(pts)):
        a_=pts[i];b_=pts[(i+1)%len(pts)];tri([(*c_,z1),(*a_,z1),(*b_,z1)],cT);quad((*a_,z0),(*b_,z0),(*b_,z1),(*a_,z1),cL)
poli_caixa(PALCO,AUF,ZST,MADA,(.78,.6,.38))
for i in range(3):
    u0_=MW0[0]+.3*i;caixa(u0_,MW0[0]+.9,MW0[1]-.12,SFV,ZF,ZF+(ZST-ZF)*(i+1)/3,MADA)
# porta de emergência no fundo do palco e porta da coxia na parede de madeira
caixa(29.55,30.45,AUN-.02,AUN+.02,ZST,ZST+2.1,VERM)  # etapa 3, parte 2: avança 2 cm (a face ficava no plano da parede: 142 raios)
# forro do auditório medido por síntese de arestas (ajusta_arestas.py, esferas 19 e 20, varredura de custo):
# perfis (v', z) no eixo do forro, girado -1,1° em relação a u (v = v' + KF·(u - UCF)); laje plana a 4,5 só como fechamento escondido
KF,UCF=-.0196,20.45
def gf(u,vp,z):return (u,vp+KF*(u-UCF),z)
def fq(u0,u1,a_,b_,col):quad(gf(u0,*a_),gf(u1,*a_),gf(u1,*b_),gf(u0,*b_),col)
FB_,LED_,BRF=(.95,.94,.92),(.75,.9,1.),(.97,.97,.96)
ZFX,ZFN,ZFS=3.86,4.09,4.05            # fundo da faixa central e topo das faces norte e sul
FXN,FXS,FX0,FX1=11.36,12.89,11.4,29.5  # bordas e pontas da faixa
BCS,BCN,ZBC,ZBT,BC0,BC1=9.42,8.0,3.48,3.87,13.6,27.5  # sanefão da boca de cena (borda sul: 9,33 pelo ajuste 19-20, 9,5-9,65 pela 20 sozinha, quase embaixo dela; adotado o meio)
ZPF=4.09                                # forro do palco
S1_,S2_,ZFU,ZCV=(14.41,4.13),(15.62,4.19),3.85,3.75
def zN(vp):return ZBT+.088*(vp-BCS)
def zS(vp):
    if vp<=S1_[0]:return ZFS+(S1_[1]-ZFS)*(vp-FXS)/(S1_[0]-FXS)
    if vp<=S2_[0]:return S1_[1]+(S2_[1]-S1_[1])*(vp-S1_[0])/(S2_[0]-S1_[0])
    return S2_[1]+(ZFU-S2_[1])*(vp-S2_[0])/(AUS-S2_[0])
# laje plana de fechamento a 4,5: sob as Salas 10 e 14 (u até UL14e = 19,52, face de fora da parede leste da 14) só a partir de v 7,09, a face de fora do fundo delas. Até
# 08/12/2026 começava em v 6,45 e atravessava as duas salas a 0,8 m (M_S14) e 1,1 m (M_S10) do piso, à vista no Chrome (intrusao.py)
caixa(AUW,UL14e,7.09,AUS,ZAT,ZAT+.05,FB_);caixa(UL14e,AUE,AUN,AUS,ZAT,ZAT+.05,FB_)
fq(AUW,AUE,(BCS,ZBT),(FXN,ZFN),FB_);fq(AUW,AUE,(FXN,ZFN),(FXS,ZFS),FB_)
fq(AUW,AUE,(FXS,ZFS),S1_,FB_);fq(AUW,AUE,S1_,S2_,FB_);quad(gf(AUW,*S2_),gf(AUE,*S2_),(AUE,AUS,ZFU),(AUW,AUS,ZFU),FB_)
caixa(AUW,AUE,AUS-.15,AUS,ZCV-.05,ZCV,FB_);caixa(AUW,AUE,AUS-.16,AUS-.15,ZCV,ZCV+.05,LED_)
# faixa central rebaixada
fq(FX0,FX1,(FXN,ZFX),(FXS,ZFX),FB_);fq(FX0,FX1,(FXN,ZFX),(FXN,ZFN),FB_);fq(FX0,FX1,(FXS,ZFX),(FXS,ZFS),FB_)
for u_ in (FX0,FX1):quad(gf(u_,FXN,ZFX),gf(u_,FXS,ZFX),gf(u_,FXS,ZFS),gf(u_,FXN,ZFN),FB_)
fq(FX0,FX1,(FXN-.16,zN(FXN-.16)-.006),(FXN,ZFN-.006),LED_);fq(FX0,FX1,(FXS,ZFS-.006),(FXS+.16,zS(FXS+.16)-.006),LED_)
fq(AUW,AUE,(S1_[0]-.22,zS(S1_[0]-.22)-.006),(S1_[0],S1_[1]-.006),LED_)
for u_ in (12.9,17.54,22.37,27.6):
    quad(gf(u_-.42,12.13-.42,ZFX-.02),gf(u_+.42,12.13-.42,ZFX-.02),gf(u_+.42,12.13+.42,ZFX-.02),gf(u_-.42,12.13+.42,ZFX-.02),(.86,.86,.84))
# sanefão da boca de cena (fundo a 3,48 de v' 8,0 a 9,32, face sul até 3,91 com LED no topo) e forro do palco
fq(BC0,BC1,(BCN,ZBC),(BCS,ZBC),BRF);fq(BC0,BC1,(BCS,ZBC),(BCS,ZBT),BRF);fq(BC0,BC1,(BCN,ZBC),(BCN,ZPF),BRF)
for u_ in (BC0,BC1):quad(gf(u_,BCN,ZBC),gf(u_,BCS,ZBC),gf(u_,BCS,ZBT),gf(u_,BCN,ZPF),BRF)
fq(BC0,BC1,(BCS,ZBT-.004),(BCS+.18,zN(BCS+.18)-.006),LED_)
quad((BC0,AUN,ZPF),(BC1,AUN,ZPF),gf(BC1,BCN,ZPF),gf(BC0,BCN,ZPF),FB_)
# fora do sanefão o plano inclinado norte desce até a parede do fundo do palco (junções nas paredes leste e oeste, esfera 19)
for u0_,u1_,vn_ in ((BC1,AUE,AUN),(AUW,BC0,MW0[1])):
    quad((u0_,vn_,zN(vn_)),(u1_,vn_,zN(vn_)),gf(u1_,BCS,ZBT),gf(u0_,BCS,ZBT),FB_)
for u_ in (BC0,BC1):quad((u_,AUN,zN(AUN)),(u_,AUN,ZPF),gf(u_,BCN,ZPF),gf(u_,BCN,zN(BCN)),FB_)
# luminárias embutidas (fileiras pelas vistas de zênite da 19, passo de 2,13 m em u)
for vp_,zf_ in ((10.32,zN),(13.57,zS),(15.02,zS),(16.22,zS)):
    for u_ in np.arange(11.3,AUE-.4,2.13):
        if AUW+.4<u_<AUE-.4:z_=zf_(vp_)-.008;quad(gf(u_-.09,vp_-.09,z_),gf(u_+.09,vp_-.09,z_),gf(u_+.09,vp_+.09,z_),gf(u_-.09,vp_+.09,z_),(1.,.95,.8))
# grade de luz (pontos LightGlue 19-20 em v 6,8-7,05 com z 3,5-3,9) e caixa da tela sob o sanefão
for v_ in (6.95,7.45,7.9):caixa(BC0+.3,BC1-.3,v_-.04,v_+.04,3.55,3.63,(.08,.08,.09))
for u_ in np.arange(BC0+.3,BC1-.2,3.):
    caixa(float(u_)-.04,float(u_)+.04,6.95,7.9,3.55,3.63,(.08,.08,.09));caixa(float(u_)-.01,float(u_)+.01,7.44,7.46,3.63,ZPF,(.08,.08,.09))
caixa(17.5,25.5,8.1,8.25,ZBC-.15,ZBC,(.05,.05,.06))
# relógio, hidrante e extintor
caixa(21.1,21.7,AUS-.04,AUS,3.6,3.82,(.1,.02,.02));caixa(12.17,12.81,MW0[1],MW0[1]+.05,.95,1.94,VERM);cil((12.49,MW0[1]+.05,1.4),(12.49,MW0[1]+.07,1.4),.11,(.1,.1,.1),12)
reg('auditorio','auditório',[AUW,AUE,AUN,AUS],'**ambiente novo.** Esfera 20 em (12,50; 9,55), câmera a 2,10 m (piso a 0,35, igual ao foyer), rumo 78,55: 8 pontos do foyer vistos pela porta dupla (porta oeste, quinas do vão, hidrante), resíduo 0,37°, desvio de 1,5 cm. Esfera 19 em (21,33; 12,46), câmera a 2,44 m, rumo 355,14: porta, janela sudeste do foyer e hidrante mais 4 símbolos de cadeirante vistos pelas duas esferas, ajuste conjunto com resíduo de 0,15° (sem os símbolos, v e rumo se compensam: 0,9 m de v custava só 0,06°). Quinas trianguladas pelas duas: relógio (21,40; 17,28) e quina sudoeste (9,82; 17,09) dão o fundo em v=17,2; porta de emergência e quina leste do palco em v≈6,4 e u≈31,1; hidrante da entrada em (12,49; 8,44), igual à leitura só pela 20','medida')
reg('palco','palco',[MW0,AUE,AUN,SFV],'frente em v=8,97 pela 19 (base da face a el -32 com o piso a 0,26) e 8,8-9,0 pela 20; fundo 6,48 pela 19 e 6,3-6,7 pela 20; topo a 0,76 m; parede de madeira diagonal de (13,49; 8,44) a (15,79; 6,93), triangulada, com a porta da coxia; escada de 3 degraus na ponta oeste; a parede do fundo pode ter 2° de desvio (6,70 em u=16,4 e 6,32 em u=23,3 pela 20)','medida')
reg('plateia','plateia em degraus e cadeiras',[AUW,AUE,11.,AUS],'piso da frente a 0,26 m pelo ajuste conjunto; **degraus e fileiras estimados**: 7 degraus de 0,15 m a partir de v=11, corredor central de 1,6 m pela planta da 19; cadeiras em blocos com cores sorteadas (azul, cinza e marinho), não contadas uma a uma; a câmera da 19 a 2,44 m sugere que ela está num degrau (0,6 m) e não no piso da frente','estimada')
# fechamento entre o forro do auditório (4,55) e o telhado a 6,2 m (u -14,6 a 29,6; v 10,75 a 18,5): sem ele o telhado ficava solto sobre o auditório, visto de fora
for b_ in ((22.6,29.6,10.75,10.9),(29.45,29.6,10.75,AUS+.15),(AUW-.15,29.6,AUS,AUS+.15)):caixa(*b_,ZAT,6.19,BRA);ocl(*b_,ZAT,6.19)
reg('auditorio_fechamento','paredes entre o forro do auditório e o telhado',[AUW,29.6,10.75,AUS],'**inferido:** o telhado a 6,2 m (foto aérea) passa 1,65 m acima do forro do auditório e ficava sem apoio a leste de u=22,6; fechado pelas bordas do telhado, sem foto','inferida')
reg('auditorio_forro','forro do auditório',[AUW,AUE,AUN,AUS],'**medido por síntese de arestas** (ajusta_arestas.py: retas do forro projetadas nas fotos 19 e 20 e varridas em (v, z) contra as arestas Canny; mínimo único conferido sobre a foto). Eixo do forro girado -1,1° em relação a u (bordas da faixa nas vistas de zênite da 19 e da 20 e faixas de LED 0,4 m deslocadas entre as paredes leste e oeste). Faixa central rebaixada: borda sul v 12,89 z 3,82 (mínimo único nas duas), borda norte v 11,36 z 3,91 (fundo adotado plano a 3,86 ± 0,05), pontas em u 11,4 e 29,5 (fim da faixa visto pela 19 e pela 20 contra as paredes oeste e leste, 1,6 m de cada parede). Sanefão da boca de cena: borda sul v 9,33 z 3,49 pelo ajuste 19-20 e v 9,5-9,65 pela 20 sozinha (quase embaixo dela, onde v não depende de z): adotado v 9,42, a diferença de 0,2 m é da pose relativa das duas esferas; topo da face sul 3,87 (raio da 19), LED no topo; borda norte v 8,0 z 3,46-3,49; ponta oeste em u 13,6 (face vertical vista pela 20: base em 13,62 e topo em 13,28 no plano de 3,48, o que dá a mesma face), ponta leste em 27,5 (projeção da quina na parede leste). Planos inclinados: norte de 3,91 a 4,09 (junção na parede leste com inclinação 0,088), sul por dobras em v 14,41 z 4,13 (vale ambíguo, desempatado pelas junções nas paredes) e v 15,62 z 4,19 (mínimo único), descendo a 3,85 na parede do fundo, sanca de LED a 3,75 (junção na parede do fundo pela 19 e pela 20, 3,77 e 3,73). Incerteza ±0,07 m em z: a 20 lê 0,13 m abaixo da 19 olhando para leste (inclinação da 20) e concorda a 0,04 m olhando para o sul','medida')
reg('auditorio_palco_alto','forro do palco, grade de luz e tela',[BC0,BC1,AUN,BCN],'forro do palco a 4,09 pela aresta forte em v 7,54 (varredura 19-20); grade de luz a 3,55-3,63 pelos pontos LightGlue 19-20 em v 6,8-7,05 (z 3,5-3,9, refletores até 3,0); posição das vigas e da tela suposta; fora do sanefão o plano norte desce até a parede do palco (junções nas paredes leste e oeste)','estimada')
# ===== salão a oeste do foyer (esferas 23 e 24) =====
# Esfera 23 por 6 pontos das portas do foyer (resíduo 0,45°); esfera 24 pelos dois pilares (distâncias 2,7 e 4,7 m e 55° entre eles dão os 3,85 m medidos pela 23) e pelos batentes da porta oeste do foyer (previstos 114,8 e 119,6, lidos 115,2 e 119,7).
ZS=.38;ZSC=3.8;ZSB=2.65;SW_,SN_,SS_,SE_=-2.35,8.5,17.45,FW-.15;SRC=-2.9
BRS=(.93,.92,.86);BEG=(.86,.8,.7);CONC=(.55,.52,.47)
def muro_bege(u0,u1,v0,v1,z1=ZSC):
    caixa(u0,u1,v0,v1,0,ZS+1.2,BEG);caixa(u0,u1,v0,v1,ZS+1.2,z1,BRS);ocl(u0,u1,v0,v1,0,z1)
# piso e forro (sem cobrir o foyer)
chao(SW_,SE_,SN_,SS_,ZS,(.8,.76,.66));chao(SRC,SW_,SN_,10.34,ZS,(.8,.76,.66))
quad((SE_,FD+.09,ZS),(NQ0-.12,NQV+.09,ZS),(NQ0-.12,SS_,ZS),(SE_,SS_,ZS),(.8,.76,.66));quad((NQ0-.12,NQF+.1,ZS),(AUW-.15,NQF+.1,ZS),(AUW-.15,SS_,ZS),(NQ0-.12,SS_,ZS),(.8,.76,.66))
caixa(1.6,SE_,SN_,SS_,ZSC,ZSC+.05,(.95,.94,.9))
caixa(SE_,AUW-.15,NQF+.1,SS_,ZSC,ZSC+.05,(.95,.94,.9));tri([(SE_,FD,ZSC),(NQ0-.12,NQV,ZSC),(SE_,NQV,ZSC)],(.95,.94,.9));caixa(SE_,NQ0-.12,NQV,NQF+.1,ZSC,ZSC+.05,(.95,.94,.9))
caixa(SRC,1.0,SN_,SS_,ZSB,ZSB+.05,(.95,.94,.9))
# paredes: norte com janela para o poço (peitoril 1,52, topo 2,94; vidros de 0,54 a 6,43 com montante em 1,71 e de -2,89 a -0,93), oeste e recuo da porta azul, sul
for a_,b_ in ((SRC,SE_),):
    caixa(a_,b_,SN_-.15,SN_,0,ZS+1.14,BEG);caixa(a_,b_,SN_-.15,SN_,ZS+2.56,ZSC,BRS)
for a_,b_ in ((-.93,.54),):caixa(a_,b_,SN_-.15,SN_,ZS+1.14,ZS+2.56,BRS)
for a_,b_ in ((-2.89,-.93),(.54,SE_)):GL.append(((a_,SN_-.07,ZS+1.14),(b_,SN_-.07,ZS+1.14),(b_,SN_-.07,ZS+2.56),(a_,SN_-.07,ZS+2.56)))
for u_ in (-2.89,-.93,.54,1.71,SE_-.03):caixa(u_-.03,u_+.03,SN_-.1,SN_-.04,ZS+1.14,ZS+2.56,(.85,.85,.85))
ocl(SRC,SE_,SN_-.15,SN_,0,ZSC)
muro_bege(SW_-.15,SW_,10.34,SS_+.15,ZSB);muro_bege(SRC-.15,SRC,SN_,10.34,ZSB);caixa(SRC,SW_,10.34-.15,10.34,0,ZSB,BRS)
muro_bege(SW_,AUW,SS_,SS_+.15)
caixa(SRC+.01,SRC+.04,9.1,9.9,ZS,ZS+2.1,(.06,.15,.5))
# pilares (0,6 m) e viga com o mural "MESSINA ▸ ITÁLIA - TERRA NATAL DE SANTO ANÍBAL"
for pv in (10.73,14.58):caixa(1.0,1.6,pv-.3,pv+.3,0,ZS+1.2,BEG);caixa(1.0,1.6,pv-.3,pv+.3,ZS+1.2,ZSB,BRS);caixa(.99,1.61,pv-.31,pv+.31,ZS,ZS+.08,PRETO);ocl(1.0,1.6,pv-.3,pv+.3,0,ZSB)
caixa(1.0,1.6,SN_,SS_,ZSB,ZSC,BRS)
_mw,_mh=int((16.57-10.47)*80),int((3.24-2.65)*80);_V,_Z=np.meshgrid(10.47+(np.arange(_mw)+.5)/80,3.24-(np.arange(_mh)+.5)/80);_Pm=np.stack([np.full_like(_V,1.615),_V,_Z],-1).reshape(-1,3)
painel('mural_messina',(1.615,10.47,2.65),(0,16.57-10.47,0),(0,0,3.24-2.65),amostra(FOTOS[24],_Pm).reshape(_mh,_mw,3)[...,::-1],'faixa "MESSINA ▸ ITÁLIA - TERRA NATAL DE SANTO ANÍBAL" com fotos de Messina, na face leste da viga sobre os pilares; retificada da esfera 24 (a 2,4 m); de v 10,47 a 16,57 e z 2,65 a 3,24 pelas bordas na 24; é impressa e plana, por isso fica como imagem','medida')
# arandelas e janelinha escura na parede oeste
for v_ in (10.93,12.53,14.25):caixa(SW_,SW_+.08,v_-.08,v_+.08,ZS+1.6,ZS+1.75,(.98,.92,.7))
caixa(SW_,SW_+.02,15.39,16.16,ZS+1.25,ZS+1.85,(.05,.05,.06))
# poço de luz atrás da janela norte: piso, parede de concreto ao norte em v=5,63 com faixa de azulejo
chao(SRC,7.7,5.63,SN_-.15,ZS,(.6,.58,.54));caixa(SRC,7.7,5.48,5.63,0,ZS+1.0,(.82,.84,.82));caixa(SRC,7.7,5.48,5.63,ZS+1.0,FF-.14,CONC);caixa(SRC-.15,SRC,5.48,7.09,0,FF-.14,CONC);caixa(SRC-.15,SRC,7.09,SN_,0,ZSC,CONC)  # só até o forro do térreo: a 7,6 m a parede atravessava a sala da esfera 50, que avança sobre o poço;
# sob as Salas 15 e 16 (até v 7,09, a face de fora do fundo delas) só até a face de baixo da laje delas (FF − 0,14 = 3,23): até 08/12/2026 iam a ZSC
# = 3,8 e entravam 0,42 m nas salas acima do piso (teste de intrusão)
for u_ in (-1.2,2.6):caixa(u_,u_+1.6,5.62,5.65,ZS+1.45,ZS+2.05,(.6,.75,.85))
# palquinho e tela no recanto atrás do nicho
caixa(7.9,AUW-.15,NQF+.1,SS_,ZS,ZS+.2,(.82,.62,.36));caixa(AUW-.17,AUW-.15,14.6,17.1,1.52,3.7,(.96,.96,.95));caixa(AUW-.19,AUW-.15,14.6,17.1,3.7,3.78,(.1,.1,.1))
# ar-condicionado sobre a janela
caixa(3.2,4.3,SN_-.4,SN_-.15,3.2,3.55,(.96,.96,.96))
reg('salao','salão a oeste do foyer',[SW_,SE_,SN_,SS_],'**ambiente novo.** Esfera 23 em (4,89; 9,97), câmera 2,13 m (piso 0,38), rumo 83,56: 6 pontos das portas do foyer vistos pela porta oeste aberta, resíduo 0,45° (a verga da porta dupla sai 0,1 m abaixo da leitura da 21). Esfera 24 em (3,97; 14,58), rumo 263,1, pelos pilares e pela porta do foyer. Parede norte em v≈8,5 (vista de frente pela 24: base em 8,48; peitoril a 1,14 m e topo do vidro a 2,56 m; a 23 dá 8,58 com o mesmo peitoril), na linha da parede norte do foyer; a quina com a parede leste cai em u=6,43 vista da 24 e em az -50 da 23, o que fecha com a face externa do foyer; parede sul em v≈17,45 (17,49 pela 24, 17,4 pela 23), alinhada com o fundo do auditório; parede oeste com arandelas em u≈-2,35 (base a 6,5-6,7 m da 24), com recuo e porta azul ao norte; forro a 3,8 m (junção da parede acima do ar-condicionado, esfera 24); trecho oeste com forro rebaixado a 2,65 m na altura da viga','medida')
reg('salao_pilares','pilares do salão',[[1.3,10.73],[1.3,14.58]],'0,6 × 0,6 m; esfera 23: bases a 5,5 e 3,4 m; esfera 24: a 2,4 m (bordas em ±7,25°, previstas ±7,1) e a 4,4 m (bordas em 50,5 e 60,5°, previstas 50,1 e 60,3)','medida')
reg('salao_poco','poço de luz ao norte do salão',[SRC,7.7,5.63,8.35],'visto pela janela das esferas 23 e 24: piso, parede de concreto com faixa de azulejo e janelas do outro lado; a base da parede em v≈5,63 sai da planta da 23 acima do peitoril; laterais e janelas do outro lado não medidas; **não se sabe se é aberto para o céu**','inferida')
reg('salao_palquinho','palco pequeno e tela',[7.9,AUW,NQF,SS_],'esferas 23 e 24: tela de projeção na face oeste da parede do auditório, de v 14,6 a 17,1 e de 1,52 a 3,7 m (a 24 a vê de frente; a 23 a vê em az 42-56, como previsto); palco baixo de madeira no recanto atrás do nicho, altura de 0,2 m suposta','estimada')
reg('salao_moveis','móveis do salão',['não modelados'],'carteiras azuis, mesas brancas, quadro branco, ventilador e quadros com fotos de Santo Aníbal ficaram de fora','inferida')
# ===== ala sul do andar de cima: passagem da 53, hall da escada (52), corredor junto ao ginásio (54, 56, 58), sala de música (55) e laboratório de informática =====
# Posições ao longo do corredor pelos quadrados vermelhos dos hidrantes vistos por duas esferas (54↔56: 3 quadrados, espaçamentos 6,55/7,55 contra 6,55/7,75; 56↔58 e 52↔54: 1 quadrado cada).
from medidas import carrega as carrega_medidas  # data/rogacionista/medidas.csv: valor, situação, método, fontes e dependência de câmera
import os as _os;MD,MDL=carrega_medidas(_os.environ.get('MEDIDAS','data/rogacionista/medidas.csv'),dict(FF=FF,GW=GW,CU1=CU1))  # MEDIDAS=outra tabela (testes)
ZU,ZUC,SUW,SUE,SUN,SUS,DV_,DV2=(MD[k] for k in ('ZU','ZUC','SUW','SUE','SUN','SUS','DV_','DV2'))  # DV_: as venezianas vistas do corredor caem 0,38 m ao norte das janelas da parede oeste do ginásio (esferas 29 e 30); corrige 54, 55, 56 e 58
# DV2: as esferas 56 e 58 veem as venezianas 0,55 a 0,7 m ao norte das janelas do ginásio (a 54 as vê a ±0,1); o espaçamento 54-56 pelos hidrantes (4,75 m) era curto: pelas janelas é 5,3 m. Desloca 56, 57, 58, 59 e o que foi medido a partir delas
RW=MD['RW']   # corredor; parede oeste das salas = parede leste do corredor oeste de cima (u=-14,5)
GRA2=(.8,.77,.7);BRU=(.94,.94,.93)
chao(SUW,SUE,SUN,SUS,ZU+.003,GRA2);caixa(SUW-.15,SUE,SUN,SUS,ZUC,ZUC+.08,(.95,.95,.94))
chao(RW,SUE,MD['PAS_N'],SUN,ZU+.003,GRA2);caixa(RW,SUE,MD['PAS_N'],SUN,ZUC,ZUC+.08,(.95,.95,.94))   # passagem da 53 e hall da escada
# limite norte da passagem (v=15,5): não é parede. A oeste de u=-11,45 é a chegada da escada azul ao recuo de pé-direito duplo (peças escada_cantina e recuo_escada);
# a leste, guarda-corpo azul sobre o vão dos 3 degraus que descem do hall da 52 para oeste (esfera 52: az -50 a -30; esfera 53: planta retificada, guarda-corpo em v=15,5)
caixa(MD['GC_U0'],MD['DG_U0'],MD['GC_V'],MD['GC_V']+.05,ZU,ZU+MD['GC_H'],(.05,.33,.68));cil((MD['GC_U0'],MD['GC_V']+.02,ZU+MD['GC_H']+.02),(MD['DG_U0'],MD['GC_V']+.02,ZU+MD['GC_H']+.02),.025,COL_B,6)
chao(MD['DG_U0'],GW,MD['HALL_N'],MD['PAS_N'],ZU+.003,GRA2);solo_cx(MD['QV_U0'],MD['QV_U1'],MD['QV_N'],MD['QV_S'],ZU+.004,ZU+.007,(.96,.75,.1),'quadrado_amarelo_hall');solo_cx(MD['QV_U0']+.19,MD['QV_U1']-.19,MD['QV_N']+.19,MD['QV_S']-.19,ZU+.007,ZU+.009,(.85,.15,.1),'quadrado_vermelho_hall')  # bordas a el -42 e -60 (2,25 e 1,17 m): 1,1 m de lado  # piso do hall junto à parede norte, com o quadrado vermelho e amarelo (esfera 52: az -15 a 15, el -42 a -60)
for i_ in range(int(MD['DG_N'])):caixa(MD['DG_U0']-MD['DG_P']*(i_+1),MD['DG_U0']-MD['DG_P']*i_,MD['HALL_N'],MD['GC_V'],ZU-MD['DG_H']*(i_+1)-.05,ZU-MD['DG_H']*(i_+1),GRA2);caixa(MD['DG_U0']-MD['DG_P']*i_-.04,MD['DG_U0']-MD['DG_P']*i_,MD['HALL_N']+.05,MD['GC_V']-.05,ZU-MD['DG_H']*(i_+1)+.001,ZU-MD['DG_H']*(i_+1)+.004,(.25,.25,.25))
ZPAT_=ZU-MD['DG_N']*MD['DG_H'];chao(MD['GC_U0'],MD['DG_U0']-MD['DG_N']*MD['DG_P'],MD['HALL_N'],MD['GC_V'],ZPAT_,GRA2);caixa(MD['GC_U0'],MD['GC_U0']+.05,MD['PV_V0'],MD['PV_V1'],ZPAT_+.005,ZPAT_+MD['ALT_PORTA'],(.95,.95,.95));GL.append(((MD['GC_U0']+.03,MD['PV_V0']+.08,ZPAT_+.025),(MD['GC_U0']+.03,MD['PV_V1']-.08,ZPAT_+.025),(MD['GC_U0']+.03,MD['PV_V1']-.08,ZPAT_+2.025),(MD['GC_U0']+.03,MD['PV_V0']+.08,ZPAT_+2.025)))  # patamar no pé dos degraus e porta de vidro (esfera 52, az -60 a -50)
caixa(MD['GC_U0'],GW,MD['HALL_N']-.15,MD['HALL_N'],ZU-.6,ZUC,BRU);caixa(max(MD['VH_U0'],-11.45),MD['VH_U1'],MD['HALL_N']-.01,MD['HALL_N']+.02,ZU+MD['VH_Z0'],ZU+MD['VH_Z1'],(.06,.33,.66))  # veneziana: esfera 52, az -43 a -16 na parede v=14,1; a quina com o recuo cai em u=-11,57 (az -47), o que confere com a parede do recuo em -11,45
reg('degraus_hall_52','3 degraus do hall da 52 para oeste e parede norte do hall',[-10.6,-8.8,14.1,15.5],'esfera 52 (câmera a 2,03 m da passagem): 3 degraus com faixas antiderrapantes descendo para oeste junto à parede norte (az -50 a -30), guarda-corpo azul entre eles e a passagem; parede norte do hall em v≈14,1 pela base (az 9, el -40,5), com veneziana azul de u -11,6 a -9,62 e 0,5 a 1,65 m (corrigida em 14/12/2026; antes 1,02 a 2,03, com o topo na altura da câmera), e quadrado vermelho e amarelo no piso em (-8,9; 14,85) (posições corrigidas com a 52 em u=-8,5, pela esfera 54); no pé dos degraus há uma porta de vidro (az -60 a -50), modelada em u -11,45, v 14,3 a 15,15 (PV_V0, PV_V1), com altura suposta (ALT_PORTA 2,1; em 14/12/2026 a 52 mostra bandeira de vidro acima da folha: topo do marco em el +3,2 e da folha em el -2,5, az -56,8 a -47, mas a inclinação da linha de base não decide o plano da porta; em aberto); espelhos de 0,175 m supostos; **corrige** a parede cheia em v=15,55 que eu tinha posto na rodada anterior','estimada')
# parede oeste do corredor: portas de vidro da sala de música (v 27,9-29,4) e do laboratório (32,6-34,2), vitrine do laboratório junto à 58 (41,2-44,0)
# frente de vidro do laboratório pela 56: az -66,6 a 62,1 a 0,88 m (painéis fixos e porta dupla)
VAOS_U=[(MD['VAO_MUS_N'],MD['VAO_MUS_S']),(MD['VAO_LAB_N'],MD['VAO_LAB_S']),(MD['VAO_VIT_N'],MD['VAO_VIT_S'])];cortes_=[SUN]+[x for a_ in VAOS_U for x in a_]+[SUS]
for a_,b_ in zip(cortes_[0::2],cortes_[1::2]):caixa(SUW-.15,SUW,a_,b_,ZU,ZUC,BRU);ocl(SUW-.15,SUW,a_,b_,ZU,ZUC)
for a_,b_ in VAOS_U:
    chao(SUW-.15,SUW,a_,b_,ZU+.003,GRA2)  # soleira: sem ela, o vão na espessura da parede deixava ver o térreo (furo visto no Chrome, 12/11/2026)
    caixa(SUW-.15,SUW,a_,b_,ZU+MD['ALT_VAO'],ZUC,BRU)
    for v_0,v_1 in ((a_,a_+.02),(b_-.02,b_),((a_+b_)/2-.02,(a_+b_)/2+.02)):caixa(SUW-.1,SUW-.05,v_0,v_1,ZU,ZU+MD['ALT_VAO'],(.8,.8,.82))
    if b_-a_>2.:GL.append(((SUW-.07,a_,ZU),(SUW-.07,a_+1.2,ZU),(SUW-.07,a_+1.2,ZU+MD['ALT_VAO']),(SUW-.07,a_,ZU+MD['ALT_VAO'])))
# fim sul: parede com porta escura de bandeira em arco (esfera 58: base a 3,0 m, centro em u≈-8,9)
caixa(SUW-.15,SUE,SUS,SUS+.15,ZU,ZUC,BRU);caixa(MD['PORTA_S_U0'],MD['PORTA_S_U1'],SUS-.03,SUS,ZU,ZU+MD['ALT_PORTA'],(.22,.2,.18))
# venezianas escuras na parede do ginásio, lado do corredor (esferas 54 e 56)
caixa(SUE-.01,SUE,SUN,SUS,ZU,ZUC,BRU)  # face do corredor na face oeste da parede alta do ginásio (u=-8,0)
for a_,b_,_c in JO:
    if SUN<a_<SUS:caixa(SUE-.05,SUE-.01,a_,b_,ZU+MD['VEN_Z0'],ZU+MD['VEN_Z1'],(.18,.18,.19));caixa(SUE-.06,SUE-.05,a_,b_,ZU+MD['VEN_ZM0'],ZU+MD['VEN_ZM1'],(.1,.1,.1))  # alturas pelo lado do corredor: 0,95 a 1,95 m do piso de cima (esfera 54; esfera 56: topo a el +14,5, z≈5,32); do ginásio a mesma janela lê 3,96-5,14 (z absoluto), 0,18 m mais baixo  # venezianas: as mesmas janelas da parede oeste do ginásio
# salas a oeste do corredor
def sala_sup(v0,v1,teto,nome,ev,st):
    chao(RW,SUW-.15,v0,v1,ZU+.003,(.84,.82,.76));caixa_menos(RW,SUW-.15,v0,v1,ZUC,ZUC+.08,teto,PAR_CU1)  # etapa 3, parte 2: forro e paredes sem o volume da
    for v_ in (v0,v1):caixa_menos(RW,SUW-.15,v_-.075,v_+.075,ZU,ZUC,BRU,PAR_CU1);ocl(RW,SUW-.15,v_-.075,v_+.075,ZU,ZUC)  # parede leste do corredor (CU1 a CU1+0,15, v 18,75 a 46,48), em que entravam com as pontas no plano u=RW (194 raios); fora dela vão até RW
    reg(nome,'sala do andar de cima',[RW,SUW,v0,v1],ev,st)
sala_sup(MD['SM_N'],MD['SM_S'],(.25,.75,.8),'sala_musica','**ambiente novo.** Esfera 55 dentro, esfera 54 pela porta de vidro dupla: parede norte (violões) a 3,0 m e sul (quadro branco) a 2,7 m da 55, janelas foscas a oeste (v 27,34-28,54, a 1,37 m) e portas de vidro a 3,63 m a leste; forro azul-turquesa; **a 55 fica em v=28,30 pela veneziana do corredor vista pela porta de vidro** (bordas em az 84,9 e 100,8 a 5,08 m: largura 1,45 contra 1,49 da janela do ginásio), e não em frente à 54 como eu supunha; a parede sul (31,0) fecha a 5 cm com a parede norte do laboratório vista pela 56 (31,05)','medida')
sala_sup(MD['SM_S'],SUS,(.92,.93,.95),'lab_informatica','**ambiente novo.** Esfera 56 pela porta de vidro (v 32,6-34,2): janelas foscas da parede do fundo com peitoril a el -6,8, logo a cerca de 5,45 m (u≈-14,1) com peitoril de 1,1 m suposto; esfera 58 vê o laboratório pelas vitrines dos dois lados (v 41,2-44,0); esfera 57 por dentro (sem pose); o limite norte junto à sala de música e a divisão interna não foram medidos','estimada')
sala_sup(MD['SN_N'],MD['SM_N'],(.92,.93,.95),'salas_sup_norte','trecho entre o hall da escada e a sala de música: portas no corredor vistas de longe pela 54, interior nunca fotografado','inferida')
# janelas foscas nas salas (face leste da parede u=-14,5)
# janelas foscas da parede oeste do laboratório, pelas esferas 57 e 59 (corrige 3 janelas contínuas de 1,1 a 2,3 m): A em v 35,52-37,59 (57, de frente, a 2,33 m: a 57 fica em u=-12,02, porque só assim A tem a mesma largura que B, 2,07 contra 2,10 m), pilar com viga em 37,6-38,2 (face norte vista pela 57, face sul com a TV pela 59), B em 38,21-40,31 (59); peitoril 1,13-1,17 e topo 1,92-1,94 m nas duas
for a_,b_ in ((MD['LJ1_N'],MD['LJ1_S']),(MD['LJ2_N'],MD['LJ2_S']),(MD['LJ3_N'],MD['LJ3_S'])):
    caixa(RW+.15,RW+.17,a_,b_,ZU+MD['LJ_Z0'],ZU+MD['LJ_Z1'],(.97,.95,.92));caixa(RW+.15,RW+.27,a_-.04,b_+.04,ZU+MD['LJ_Z0']-.05,ZU+MD['LJ_Z0'],(.25,.25,.27))
    for v_ in np.linspace(a_,b_,5):caixa(RW+.15,RW+.2,float(v_)-.025,float(v_)+.025,ZU+MD['LJ_Z0'],ZU+MD['LJ_Z1'],(.85,.85,.84))
caixa(RW+.15,RW+.15+MD['PIL_P'],MD['PIL_N'],MD['PIL_S'],ZU,ZUC,BRU);TV_=(RW+.15+MD['PIL_P'],RW+.2+MD['PIL_P'],MD['PIL_N']+.05,MD['PIL_S']-.05,ZU+MD['TV_Z0'],ZU+MD['TV_Z1'])
caixa_menos(RW+.15,-9.6,MD['PIL_N']+.05,MD['PIL_S']-.05,ZUC-MD['VIGA_H'],ZUC,BRU,TV_);caixa(*TV_,(.06,.06,.07))  # pilar, viga e TV; 10/12/2026: a TV (topo suposto) entra na viga com as faces norte e sul nos planos dela, e a viga cede o volume (69 raios nas esferas 57 e 58)
# sala de música (esfera 55): quadro branco na parede sul e violões na parede norte
QDV_=MD['SM_S']-.075  # face da parede sul
caixa(MD['QD_U0'],MD['QD_U1'],QDV_-.03,QDV_,ZU+MD['QD_Z0'],ZU+MD['QD_Z1'],(.97,.97,.96));caixa(MD['QD_U0']-.02,MD['QD_U1']+.02,QDV_-.035,QDV_-.02,ZU+MD['QD_Z0']-.02,ZU+MD['QD_Z0'],(.6,.6,.62))  # moldura do quadro: 2 cm além das bordas medidas
VNV_=MD['SM_N']+.075+.12  # plano dos violões: 12 cm à frente da face da parede norte
for u_ in [MD[f'VIO_N{i}'] for i in range(1,6)]:
    cil((u_,VNV_,ZU+MD['VIO_Z0']),(u_,VNV_,ZU+MD['VIO_Z1']),.17,(.72,.42,.18),10);caixa(u_-.03,u_+.03,VNV_-.04,VNV_-.02,ZU+MD['VIO_Z1'],ZU+MD['VIO_ZB'],(.35,.2,.1))
VOU_=RW+.15+.12  # violões da parede oeste, junto à quina norte
for v_ in [MD[f'VIO_O{i}'] for i in range(1,4)]:
    cil((VOU_,v_,ZU+MD['VIO_Z0']),(VOU_,v_,ZU+MD['VIO_Z1']),.17,(.72,.42,.18),10);caixa(VOU_-.04,VOU_-.02,v_-.03,v_+.03,ZU+MD['VIO_Z1'],ZU+MD['VIO_ZB'],(.35,.2,.1))
caixa(MD['AC_MUS_U0'],MD['AC_MUS_U1'],MD['SM_S']-.075-.25,MD['SM_S']-.075,ZU+MD['AC_MUS_Z0'],ZU+MD['AC_MUS_Z1'],(.95,.95,.95))  # ar-condicionado na parede sul
caixa(MD['ARM_MUS_U0'],MD['ARM_MUS_U1'],MD['SM_N']+.075,MD['SM_N']+.075+MD['ARM_MUS_P'],ZU,ZU+MD['ARM_MUS_Z'],(.55,.57,.58))  # armário cinza na quina nordeste
reg('musica_quadro_violoes','quadro branco, violões e ar-condicionado da sala de música',[MD['QD_U0'],MD['QD_U1'],MD['SM_N'],MD['SM_S']],'esfera 55 com o rumo corrigido (349,9: as quatro paredes alinham; casamentos com a 54 dão −7,6°; zênite +5,6°): retificação de cada parede no próprio plano; quadro de u −13,42 a −10,19 e de 0,71 a 2,01 m; 5 violões na parede norte (u −14,19 a −11,25) e 3 na parede oeste junto à quina norte (v 25,2 a 26,08), corpo de 0,89 a 1,39 m e braço até 1,92 m (formas simplificadas); ar-condicionado no alto da parede sul; **antes:** 9 violões a cada 0,38 m e quadro de 3,9 m, lidos com o rumo 8° errado','medida')
reg('lab_janelas_O','janelas e pilar da parede oeste do laboratório',[35.73,40.31],'esfera 57 (em u=-12,02): janela de 4 folhas de v 35,52 a 37,59, de frente, peitoril a 1,13 m e topo a 1,92 m; pilar com viga em 37,6-38,2; esfera 59: TV na face sul do pilar e janela de 38,21 a 40,31 (1,17 a 1,94 m); a 3ª janela, depois da divisória (44,2-46,2), é estimada; a profundidade do pilar (0,3 m) e a altura da viga são supostas','medida')
# (face da parede oeste das salas em u=-14,35: a caixa do corredor oeste vai de -14,5 a -14,35)
# janelas foscas da sala de música pela 55 (refeita: a 55 fica em u=-12,78, a 1,57 m da parede, pela planta retificada do piso): az -126 a -63 dão v 27,32-29,24; peitoril a 1,15 m e topo a 2,05 m (el -21 e +11); antes: v 27,19-29,12 e 1,25-1,90 m com a esfera a 1,12 m
JM_N,JM_S,JM_Z0,JM_Z1=MD['JM_N'],MD['JM_S'],MD['JM_Z0'],MD['JM_Z1']  # caixilho: montantes de 5 cm, travessas 3 cm além do vidro, peitoril escuro 7 cm além
caixa(RW+.15,RW+.17,JM_N,JM_S,ZU+JM_Z0,ZU+JM_Z1,(.97,.95,.92))
for v_ in np.linspace(JM_N,JM_S,5):caixa(RW+.15,RW+.2,float(v_)-.025,float(v_)+.025,ZU+JM_Z0-.03,ZU+JM_Z1+.03,(.85,.85,.84))
for z_ in (ZU+JM_Z0-.03,ZU+JM_Z1):caixa(RW+.15,RW+.2,JM_N,JM_S,z_,z_+.03,(.85,.85,.84))
caixa(RW+.15,RW+.27,JM_N-.07,JM_S+.06,ZU+JM_Z0-.07,ZU+JM_Z0-.03,(.25,.25,.27))
reg('corredor_sup_S','corredor do andar de cima junto ao ginásio',[SUW,SUE,SUN,SUS],'esferas 52, 54, 56 e 58: largura de 1,4 a 1,75 m pela planta retificada de cada uma (a parede leste é a parede oeste do ginásio, u=-7,8); 54 a 12,15 m da 52 e 56 a 4,7 m da 54 pelos quadrados dos hidrantes; 58 a 9,17 m da 56; **confirmação independente:** as venezianas vistas da 54 e da 56 são as janelas da parede oeste do ginásio medidas pelas esferas 29 e 30 (28,27-29,76 e 32,54-34,0), e caem 0,38 m ao norte delas, o que corrigi nas quatro esferas; largura de 1,45 m entre a parede das salas e a face oeste da parede alta do ginásio (u=-8,0), contra 1,4 pela 54; fim sul com porta escura em v≈45,8','medida')
reg('passagem_53_52','passagem e hall da escada',[RW,SUE,15.7,SUN],'esfera 53: passagem para leste com 2,75 m (guarda-corpo do vão da escada ao norte, parede ao sul); esfera 52 no hall, câmera a 2,03 m do piso (pela mureta oeste de 1,21 m vista da 53); a gaiola azul da escada e o vão da escada que desce não foram modelados','estimada')
caixa(RW-.15,RW,44.,SUS+.15,ZU,ZUC,BRU)  # parede oeste do laboratório (o corredor de cima a oeste agora segue até 53; a parede comum fica nos dois lados)
# divisória do laboratório junto à esfera 58 (v≈42,95: o vidro do corredor se divide ali), com janela interna vista pela 58 (az 145-159) e pela 59; alturas pela 59 (el -8 a +1 a cerca de 4 m)
for a_,b_ in ((RW+.15,MD['DIV_P_U0']),(MD['DIV_P_U1'],MD['DIV_J_U0']),(MD['DIV_J_U1'],SUW-.15)):
    if b_-a_<.005:continue  # 10/12/2026: o trecho oeste ia de RW (face oeste da parede do corredor, de 15 cm) a DIV_P_U0 = −14,55, todo dentro da parede, com a face no plano dela (114 raios); começa agora na face leste (RW+0,15 = −14,497), além da porta medida (±0,1): não sobra trecho
    caixa(a_,b_,MD['DIV_N'],MD['DIV_S'],ZU,ZUC,BRU);ocl(a_,b_,MD['DIV_N'],MD['DIV_S'],ZU,ZUC)
caixa(MD['DIV_P_U0'],MD['DIV_P_U1'],MD['DIV_N'],MD['DIV_S'],ZU+MD['ALT_PORTA'],ZUC,BRU);caixa(MD['DIV_P_U0'],MD['DIV_P_U1'],MD['DIV_N']+.04,MD['DIV_S']-.04,ZU,ZU+MD['ALT_PORTA'],(.95,.95,.94))  # porta branca (esfera 59, az 20-30)
J0_,J1_,JZ0_,JZ1_,JV_=MD['DIV_J_U0'],MD['DIV_J_U1'],ZU+MD['DIV_J_Z0'],ZU+MD['DIV_J_Z1'],(MD['DIV_N']+MD['DIV_S'])/2
caixa(J0_,J1_,MD['DIV_N'],MD['DIV_S'],ZU,JZ0_,BRU);caixa(J0_,J1_,MD['DIV_N'],MD['DIV_S'],JZ1_,ZUC,BRU);GL.append(((J0_,JV_,JZ0_),(J1_,JV_,JZ0_),(J1_,JV_,JZ1_),(J0_,JV_,JZ1_)))  # janela interna pela 59: az -20 a +15, el 0 a -11 a 3,65 m
reg('lab_divisoria','divisória do laboratório com janela interna',[-13.4,-11.6,42.95],'esfera 58: o vidro do lado oeste do corredor se divide na própria esfera, com uma sala de cada lado; esfera 59, de frente, a 3,65 m (base da parede): janela interna de u -13,48 a -11,17 e de 1,04 a 1,75 m do piso, porta branca de -14,4 a -13,6; posição em v pela 58 e pela base vista da 59','medida')
# bancadas do laboratório: 3 bancadas duplas, cada esfera (57 e 59) num corredor entre duas (frentes pela retificação no plano do tampo, câmera 1,0 m acima dele)
for b0_,b1_ in ((MD['BC1_N'],MD['BC1_S']),(MD['BC2_N'],MD['BC2_S']),(MD['BC3_N'],MD['BC3_S'])):
    caixa(MD['BC_U0'],MD['BC_U1'],b0_,b1_,ZU+MD['BC_Z']-.03,ZU+MD['BC_Z'],(.93,.93,.92));caixa(MD['BC_U0']+.05,MD['BC_U1']-.05,(b0_+b1_)/2-.02,(b0_+b1_)/2+.02,ZU,ZU+MD['BC_Z']-.03,(.9,.9,.88))
    for u_ in np.arange(-13.9,-10.8,.62):
        for vv_,sg_ in ((b0_+.25,1),(b1_-.25,-1)):caixa(float(u_)-.2,float(u_)+.2,vv_-.02,vv_+.02,ZU+.8,ZU+1.1,(.08,.08,.09));caixa(float(u_)+.22,float(u_)+.4,vv_-.2,vv_+.2,ZU+.75,ZU+1.1,(.12,.12,.13))
reg('lab_bancadas','bancadas com computadores',[-14.2,-10.6,33.95,40.75],'retificação no plano do tampo (0,75 m) pelas esferas 57 e 59: frentes em v 35,0 e 36,85 (57) e 37,9 e 39,7 (59); 3 bancadas duplas de cerca de 1,05 m a cada 2,9 m; extensão em u, pontas curvas e número de computadores estimados (um posto a cada 0,62 m de cada lado)','estimada')
# gaiola azul da escada junto ao hall (esfera 52): grade de barras na face oeste, a 1,8 m da 52
GXC=MD['GXC']  # **corrige -6,2**: pé da grade a 0,7 m da esfera 52 na planta retificada do piso (a leitura antiga usou a travessa de baixo), com a 52 em u=-8,5; alinhada com a face externa da parede do ginásio; a esfera 54 vê o poste sul em cerca de -8,3
for v_ in np.arange(MD['GAI_N']+.05,MD['GAI_S'],.13):caixa(GXC-.015,GXC+.015,float(v_)-.012,float(v_)+.012,ZU,ZU+MD['GAI_H'],(.1,.4,.78))
for z_ in (ZU+.05,ZU+MD['GAI_T1'],ZU+MD['GAI_T2'],ZU+MD['GAI_H']):caixa(GXC-.025,GXC+.025,MD['GAI_N'],MD['GAI_S'],z_-.025,z_+.025,(.1,.4,.78))
chao(SUE,GXC,MD['GAI_N'],SUN,ZU+.003,GRA2)
chao(GXC,MD['GAI_E'],MD['GAI_N'],MD['GAI_S'],ZU+.003,(.25,.42,.72));caixa(MD['GAI_E'],MD['GAI_E']+.15,MD['GAI_N'],GN-.2,ZU,ZUC+.3,BRU);caixa(GXC,MD['GAI_E']+.15,MD['GAI_N']-.15,MD['GAI_N'],ZU,ZUC+.3,BRU);assert abs(MD['GAI_S']-GN)<1e-9;caixa(GXC,MD['GAI_E']+.15,MD['GAI_N']-.15,GN-.01,ZUC+.3,ZUC+.38,(.62,.64,.66))  # etapa 3, parte 2: a parede sul da gaiola (GAI_S−0,15 a GAI_S) ficava dentro da parede norte do ginásio (GN−0,2 a GN), que é a parede sul dela, e o forro ia até o plano do cobogó em GN (241 raios)
for i_ in range(int(MD['LE_N'])):caixa(MD['LE_U0'],MD['LE_U1'],MD['LE_V0']+MD['LE_P']*i_,MD['LE_V0']+MD['LE_P']+MD['LE_P']*i_,ZU,ZU+MD['LE_H']*(i_+1),(.2,.42,.75))  # lance que sobe para o sul junto à grade (esfera 52: az 40 a 80); dimensões estimadas
chao(CU1,GXC,MD['PAS_N'],GN-.1,ZU+.003,GRA2);chao(CU1,-11.6,EV1,MD['PAS_N'],ZU+.003,GRA2);caixa(SUE,GXC,GN-.35,GN-.2,ZU,ZUC,BRU);caixa(SUE-.02,SUE+.03,MD['PA_V0'],MD['PA_V1'],ZU+.005,ZU+MD['ALT_PORTA'],(.06,.33,.66))  # canto sudeste do hall (v 17,3 a 18,5): piso e fechamento contra o ginásio; a esfera 52 vê ali uma porta azul com vidro, aberta (az 147 a 165), posição só aproximada
reg('hall_52_sul','canto sudeste do hall da 52',[SUE,GXC,SUN,GN],'**inferido:** a renderização da 52 mostrava céu entre o corredor e a parede norte do ginásio; a foto mostra piso contínuo e uma porta azul com vidro aberta junto à gaiola (base do batente a el -48, cerca de (-6,6; 17,7)); a porta não fecha com o corredor medido pelas esferas 54-58 e ficou só indicada','inferida')
reg('gaiola_fecho','fechamento da gaiola da escada',[GXC,-2.9,11.7,18.7],'**inferido:** a leste da grade o modelo mostrava o céu; a esfera 52 vê ali a escada azul subindo e paredes brancas; o fundo em u=-2,9 é a linha da parede do recuo do salão (térreo), não medido aqui; piso azul e lance de 10 degraus (0,27 × 0,175 m) estimados','inferida')
reg('gaiola_escada','gaiola azul da escada (hall da esfera 52)',[GXC,11.7,18.7],'esfera 52: base das grades a el -48 em az 90 com a câmera a 2,03 m, logo a 1,8 m (u≈-6,2); de v 11,7 a 18,7 pelos azimutes das pontas (az 22 e 153); topo das grades a cerca de 3,4 m do piso; barras a cada 13 cm estimadas; a escada dentro da gaiola (que sobe) e a que desce ao norte do hall não foram modeladas','estimada')
AZ_B=(.05,.3,.68);PAL=(.74,.82,.93);AMA=(.85,.7,.2);NAVY_L=(.04,.16,.55)
# faixa principal
PX=220;VL_,FU,(Z1_,Z0_)=(-51.06,lambda u:-1.2175+1.05*u,(geo.z_leitura(3.71),geo.z_leitura(3.08))) if geo.FRENTE_NOVA else (-50.42,lambda u:u,(3.65,2.9));U1_,U0_=FU(13.35),FU(1.75);I=Image.new('RGB',(int((U1_-U0_)*PX),int((Z1_-Z0_)*PX)),c255(AZ_B));X_=lambda u:(U1_-FU(u))*PX;Y_=lambda z:(3.65-z)/.75*(Z1_-Z0_)*PX
I.paste(foto_uv(0,VL_,U1_,FU(12.35),Z0_,Z1_,PX),(0,0));I.paste(foto_uv(0,VL_,FU(3.5),U0_,Z0_,Z1_,PX),(int(X_(3.5)),0))
poe(I,'NOSSA VOCAÇÃO',X_(11.95),X_(6.85),Y_(3.45),Y_(3.05),PAL,F_S);poe(I,'É EDUCAR',X_(6.65),X_(3.58),Y_(3.45),Y_(3.05),AMA,F_S)
ImageDraw.Draw(I).rounded_rectangle((X_(3.28),Y_(3.52),X_(1.9),Y_(3.08)),8,fill=c255((.86,.88,.92)))
for s,z1,z0 in (('3301-5737 | 2025-0500',3.47,3.39),('AE8 · MÓDULO B · GUARÁ II',3.34,3.26),('www.rogacionista.com',3.21,3.14)):poe(I,s,X_(3.2),X_(2.05),Y_(z1),Y_(z0),(.1,.14,.32),F_S)
caixa(U0_,U1_,VL_+.02,VL_+.17,Z0_,Z1_,AZ_B);caixa(U0_-.05,U1_+.05,VL_-.03,VL_+.22,Z1_,Z1_+.06,COL_B);caixa(U0_-.05,U1_+.05,VL_-.03,VL_+.22,Z0_-.06,Z0_,COL_B)
painel('let_faixa',(U1_,VL_,Z0_),(U0_-U1_,0,0),(0,0,Z1_-Z0_),I,'esfera 0, elevação em v=-50,42: faixa de u=1,75 a 13,35 e z=2,90 a 3,65; letras de 0,40 m; padrões coloridos são recortes da foto','medida','NOSSA VOCAÇÃO É EDUCAR / 3301-5737 | 2025-0500 / AE8 · MÓDULO B · GUARÁ II / www.rogacionista.com (telefones em leitura difícil)',frente=(0,-1,0))
# faixa da passagem
PX=150;U1_,U0_=-3.5,-14.1;Z1_,Z0_=(geo.z_leitura(4.),geo.z_leitura(3.16)) if geo.FRENTE_NOVA else (3.9,3.25);I=Image.new('RGB',(int((U1_-U0_)*PX),int((Z1_-Z0_)*PX)),c255(AZ_B));X_=lambda u:(U1_-u)*PX;Y_=lambda z:(Z1_-z)*PX
if geo.FRENTE_NOVA:  # 24/12/2026: letras e riscos relidos na esfera 0 com a pose nova, no plano v -45,92 (letras de z 3,32 a 3,62); a ponta amarela é recorte da foto
    poe(I,'FUNDAMENTAL I E II',X_(-4.73),X_(-8.22),Y_(3.6),Y_(3.3),(.8,.87,.95),F_S);poe(I,'ENSINO MÉDIO',X_(-9.28),X_(-11.9),Y_(3.6),Y_(3.3),(.8,.87,.95),F_S)
    for d_ in (0,.18):ImageDraw.Draw(I).line((X_(-8.5-d_),Y_(Z0_),X_(-8.88-d_),Y_(Z1_)),fill=c255(AMA),width=7)
    I.paste(foto_uv(0,-45.99,-12.45,U0_,Z0_,Z1_,PX),(int(X_(-12.45)),0))
else:
    poe(I,'FUNDAMENTAL I E II',X_(-3.64),X_(-7.07),Y_(3.6),Y_(3.31),(.8,.87,.95),F_S);poe(I,'ENSINO MÉDIO',X_(-8.14),X_(-10.7),Y_(3.6),Y_(3.31),(.8,.87,.95),F_S);ImageDraw.Draw(I).line((X_(-7.45),Y_(3.25),X_(-7.8),Y_(3.9)),fill=c255((.8,.87,.95)),width=5)
U0g_=U0_-geo.BLOCO_O_DU if geo.OESTE_NOVO else U0_  # 27/12/2026: a ponta foi lida na 0 no quadro do modelo gravado (u −14,10); no gerador é preciso descontar o deslocamento do bloco oeste. Sem isso a faixa saía 0,40 m mais curta (azimute 67,1° em vez de 67,5°) e as letras comprimidas
caixa(U0g_,U1_,-45.25+FDV,-45.15+FDV,Z0_,Z1_,AZ_B)
painel('let_ensino',(U1_,-45.27+FDV,Z0_),(U0g_-U1_,0,0),(0,0,Z1_-Z0_),I,('esfera 0 com a pose nova, plano v -45,92: letras de u -4,73 a -8,22 e -9,28 a -11,9, altura 0,30 m; ponta amarela de -12,5 a -14,12, recorte da foto; faixa de z 3,16 a 4,0' if geo.FRENTE_NOVA else 'esfera 0, elevação em v=-45,27: letras de u=-3,64 a -10,7, altura 0,29 m; a ponta oeste da faixa é larga na foto e não foi lida além de -10,7'),'medida','FUNDAMENTAL I E II / ENSINO MÉDIO',frente=(0,-1,0))
# fachada: letras azuis; u direto da elevação
UM=lambda ue:ue
PX=160;U1_,U0_=UM(2.5),UM(-6.1);Z1_,Z0_=6.5,5.15;BG=(.92,.91,.87);I=Image.new('RGB',(int((U1_-U0_)*PX),int((Z1_-Z0_)*PX)),c255(BG));X_=lambda u:(U1_-u)*PX;Y_=lambda z:(Z1_-z)*PX
for dx,cor in ((6,(.62,.68,.8)),(0,NAVY_L)):
    poe(I,'COLÉGIO',X_(UM(2.3))+dx,X_(UM(-.4))+dx,Y_(6.36)+dx,Y_(5.58)+dx,cor,F_C);poe(I,'ROGACIONISTA',X_(UM(-.9))+dx,X_(UM(-5.9))+dx,Y_(6.36)+dx,Y_(5.58)+dx,cor,F_C)
poe(I,'Nossa vocação é educar',X_(UM(-2.1)),X_(UM(-5.84)),Y_(5.47),Y_(5.28),NAVY_L,F_C)
painel('let_colegio',(U1_,VF2-.03,Z0_),(U0_-U1_,0,0),(0,0,Z1_-Z0_),I,'esfera 0, elevação em v=-41,85: letras entre z=5,58 e 6,36 no modelo, contra 6,48 na foto, para o acento do É caber abaixo da faixa vermelha; u direto da elevação','medida','COLÉGIO ROGACIONISTA / Nossa vocação é educar (fonte aproximada)',frente=(0,-1,0))
# marca: cruz, trigo e anel, desenhados
PX=200;U1_,U0_=UM(3.65),UM(2.45);Z1_,Z0_=6.72,5.;I=Image.new('RGB',(int((U1_-U0_)*PX),int((Z1_-Z0_)*PX)),c255(BG));D=ImageDraw.Draw(I);X_=lambda u:(U1_-u)*PX;Y_=lambda z:(Z1_-z)*PX;xc=X_(UM(3.1))
D.rectangle((xc-14,Y_(6.72),xc+14,Y_(5.)),fill=c255((.05,.36,.68)));D.rectangle((xc-95,Y_(6.42),xc+40,Y_(6.28)),fill=c255((.05,.36,.68)));xw=xc-55
for i in range(6):
    y_=Y_(6.18-i*.19);D.ellipse((xw-30,y_-20,xw-3,y_+16),fill=c255((.85,.72,.2)),outline=c255((.45,.35,.1)));D.ellipse((xw+3,y_-20,xw+30,y_+16),fill=c255((.85,.72,.2)),outline=c255((.45,.35,.1)))
D.line((xw,Y_(6.2),xw,Y_(5.05)),fill=c255((.5,.4,.1)),width=5);D.ellipse((xw-48,Y_(5.3),xw+48,Y_(5.)),outline=c255((.72,.14,.12)),width=12)
painel('let_marca',(U1_,VF2-.03,Z0_),(U0_-U1_,0,0),(0,0,Z1_-Z0_),I,'esferas 0 e 1: cruz azul, trigo amarelo e anel vermelho; **desenhada** sobre medidas lidas, não é o desenho original','estimada','(marca, sem texto)',frente=(0,-1,0))
# oitão
PX=70;U1_,U0_=16.8,-8.45;Z1_,Z0_=10.5,8.5;I=Image.new('RGB',(int((U1_-U0_)*PX),int((Z1_-Z0_)*PX)),c255((.03,.36,.68)));X_=lambda u:(U1_-u)*PX;Y_=lambda z:(Z1_-z)*PX;poe(I,'ROGACIONISTA',X_(15.),X_(-6.6),Y_(10.3),Y_(8.9),(.94,.95,.96),F_B)
painel('let_oitao',(U1_,-29.6-.08,Z0_),(U0_-U1_,0,0),(0,0,Z1_-Z0_),I,'só o R inicial é visto em 02/2024 (esfera 0, branco sobre azul, junto à ponta leste); a palavra inteira vem do Street View de 06/2026, usado só para o texto, não para a cor; extensão total estimada','estimada','ROGACIONISTA',frente=(0,-1,0))
# letras douradas sobre o painel do corredor norte
PX=300;I=Image.new('RGB',(int(1.84*PX),int(.28*PX)),c255(COR['par']));poe(I,'ROGACIONISTA',8,1.84*PX-8,10,.28*PX-12,(.72,.56,.16),F_C)
painel('let_painel',(5.752,-26.6,geo.z_leitura(2.38)),(0,-1.64,0),(0,0,.24),I,'esfera 9: letras douradas acima do painel azul, az -61 a -42','medida','ROGACIONISTA')
# placas das salas
def placa(num,eixo,cf,sg,va,z0):
    "va: centro ao longo da parede; cf: plano da face"
    w_,h_=.26,.3;PX=320;I=Image.new('RGB',(int(w_*PX),int(h_*PX)),c255((.04,.14,.48)));D=ImageDraw.Draw(I);D.rectangle((3,3,I.width-4,I.height-4),outline=(235,240,245),width=3);poe(I,'SALA',12,I.width-12,10,26,(.93,.95,.97),F_B);poe(I,num,14,I.width-14,34,I.height-12,(.93,.95,.97),F_B)
    if eixo=='v':p0=(va+w_/2,cf,z0+2.36);ea=(-w_,0,0)
    elif sg>0:p0=(cf,va-w_/2,z0+2.36);ea=(0,w_,0)
    else:p0=(cf,va+w_/2,z0+2.36);ea=(0,-w_,0)
    r_=(va-w_/2,va+w_/2,z0+2.36,z0+2.66)  # etapa 3, parte 2: a foto ficava no plano da frente da moldura (empate); ali a frente é a foto
    if eixo=='v':caixa_vazada(va-w_/2-.01,va+w_/2+.01,cf,cf+.05,z0+2.35,z0+2.67,(.04,.14,.48),'v0',r_)
    else:caixa_vazada(min(cf,cf+sg*.05),max(cf,cf+sg*.05),va-w_/2-.01,va+w_/2+.01,z0+2.35,z0+2.67,(.04,.14,.48),'u0' if sg>0 else 'u1',r_)
    painel('let_sala_'+num,p0,ea,(0,0,h_),I,f'Sala {num}: número lido ou deduzido da sequência; placa padrão da esfera 14 (Sala 05); posição acima da porta','medida',f'SALA {num}')
for id_,num in (('S_15','05'),('E_12','06'),('E_13','07'),('E_21','08'),('M_S10','10'),('M_E11','11'),('M_S14','14'),('M_S15','15'),('M_S16','16'),('M_S17','17'),('M_W12','18'),('M_W13','19')):
    x=[y for y in VAOS if y['id']==id_][0];eixo,c,_,_,sg,z0=plano(x['parede'],int(x['nivel']));placa(num,eixo,c-sg*(.05 if id_=='M_S17' else .07),sg,(float(x['a0'])+float(x['a1']))/2,geo.z_leitura(6.07)-2.36 if id_=='M_S17' else z0)
placa('22','u',NCE-.052,1,-36.41,3.067);placa('21','u',NCE-.052,1,-30.36,3.356)  # 23/12/2026: relidas na 39 e na 41 (antes 0,27 m alta e fora da parede)
caixa(NCE-.02,NCE,-29.12,-28.78,geo.z_leitura(5.6),geo.z_leitura(5.75),(.04,.2,.5))  # placa do SOE (41)
with open('data/rogacionista/letreiros.csv','w',newline='') as fo:
    w_=csv.writer(fo);w_.writerow(['id','texto','evidencia','status']);w_.writerows(LETC)
AW=8192;x0=y0=0;lin=0;LAY=[];
# verso das superfícies com foto: o GLB é doubleSided, e quem olha por trás via a foto espelhada (verso_fotos.py, 08/12/2026: vidros
# do pano norte, janela da escada, bandeiras das portas vistas de dentro dos cômodos, placas). Tampa opaca 3 mm atrás, voltada para
# trás. Nenhuma foto mostra esses versos: cor suposta, vidro escuro (VJE) para vidro e vão de porta, cinza neutro para placa e
# painel. Ficam de fora os painéis das janelas das salas (tampa própria em sala()) e os de lado desconhecido (letreiros encostados em
# parede); os cinco letreiros da fachada norte, vistos por trás de dentro do terreno, declaram a frente (lado da rua, esfera 0)
# Exceções observadas: o verso do vidro_N_oeste (imagem recuada no meio do poço aberto) é visto inteiro pelas esferas 39, 40 e 42,
# que por ali veem o pátio: leva a foto delas, pelo mesmo método da frente; o do vidro_N_leste é cinza nas esferas 3 e 9 (VNL)
desenha_px()  # paredes compartilhadas (etapa 3, parte 2): depois de todas registradas
print('paredes compartilhadas:',len(PCX),'registradas,',len(PCX_FEITA),'pedaços;',len(PCX_REL),'cederam volume')
for dono_,eixo_,lado_,b_,ced_ in PCX_REL:print(f'  parede {dono_} ({eixo_}, lado {lado_:+d}) u {b_[0]:.2f}..{b_[1]:.2f} v {b_[2]:.2f}..{b_[3]:.2f} z {b_[4]:.2f}..{b_[5]:.2f} cedeu:',', '.join(f'{k_} {v_:.3f} m³' for k_,v_ in ced_.items()))
desenha_solo()  # chão como entidade (etapa 3): depois de todos os revestimentos e células registrados, antes das lajes
print('chão:',len(SOLO),'revestimentos registrados,',len(SOLO_FEITO),'com área;',sum(1 for r in SOLO_REL if r[4]),'cederam área; níveis (z registrados → z desenhado):',', '.join(f'{a:.4f}..{b:.4f} → {c:.4f}' for a,b,c in SOLO_NIV))
for nome_,z_,tx_,ar_,ced_ in SOLO_REL:
    if ced_:print(f'  solo {nome_} z {z_:.4f}{" ("+tx_+")" if tx_ else ""} ficou com {ar_:.2f} m², cedeu:',', '.join(f'{k_} {v_:.2f} m²' for k_,v_ in sorted(ced_.items(),key=lambda t:-t[1])[:6]))
desenha_lajes()  # lajes, forros e coberturas como entidades (etapa 2): depois de todos os pisos (GP) e lâminas registrados
print('lajes:',len(LAJ),'registradas,',len(LAJ_FEITA),'pedaços desenhados;',sum(1 for r in LAJ_REL if r[4]),'cederam volume')
for nome_,dono_,prio_,np_,ced_ in LAJ_REL:
    if ced_:print(f'  laje {nome_} ({dono_}, prioridade {prio_}, {np_} pedaços) cedeu:',', '.join(f'{k_} {v_:.3f} m³' for k_,v_ in sorted(ced_.items(),key=lambda t:-t[1])))
VSUP=(.6,.6,.58);VNL=(.56,.53,.51);VAO_IDS={y['id'] for y in VAOS};PLAC_IDS={y['id'] for y in PLAC};NVERSO=0;VERSO_FOTO={};NOVAS=[]
def _frente(f):
    if f.get('frente') is not None:return np.asarray(f['frente'],float)
    if not f['esf']:return None
    n_=np.cross(f['ea'],f['eb']);n_/=np.linalg.norm(n_);c_=f['p0']+(f['ea']+f['eb'])/2;sg_=sum(np.sign(np.dot(SE[e]['c']-c_,n_)) for e in f['esf'])
    return n_*(1 if sg_>=0 else -1)
for f in SF:
    f['frente']=_frente(f)
    if f['frente'] is None or f['nome'].startswith(('vista_','verso_')) or 'crop' in f:continue
    if f['nome'] in PLAC_IDS:continue  # placas: o verso é a moldura preta (caixa de 3 cm) 2 mm atrás da foto; a tampa caía 1 mm dentro dela (etapa 2: 1 raio de empate em u 14,22 com a tira recuada)
    d_=-.003*f['frente'];a_=f['p0']+d_;vid_=f['nome'].startswith(('vidro_','jan_')) or f['nome'] in VAO_IDS
    cv_=VNL if f['nome']=='vidro_N_leste' else (VJE if vid_ else VSUP)
    if f['nome'] in VERSO_FOTO:NOVAS.append(dict(nome='verso_'+f['nome'],p0=a_,ea=f['ea'],eb=f['eb'],px=f['px'],esf=VERSO_FOTO[f['nome']],frente=-f['frente'],vis='raios'))
    else:qo(a_,a_+f['ea'],a_+f['ea']+f['eb'],a_+f['eb'],cv_,-f['frente'])
    NVERSO+=1
    ua_=f['ea']/np.linalg.norm(f['ea'])*.001;ub_=f['eb']/np.linalg.norm(f['eb'])*.001
    c4_=[f['p0']+ua_+ub_,f['p0']+f['ea']-ua_+ub_,f['p0']+f['ea']+f['eb']-ua_-ub_,f['p0']+f['eb']+ua_-ub_];m_=sum(c4_)/4
    # tiras nas bordas: fecham a fresta de 3 mm, por onde raios de raspão chegavam à foto; 1 mm para dentro da borda (até 08/12/2026
    # ficavam na borda, e a de cima do fundo_NO caía no plano do topo da parede em z 3,0: 1 raio de empate, da esfera 39)
    for i_ in range(4):
        p_,q_=c4_[i_],c4_[(i_+1)%4];qo(p_,q_,q_+d_,p_+d_,cv_,(p_+q_)/2-m_)
SF+=NOVAS
for f in NOVAS:reg(f['nome'],'imagem real recuada, lado norte',[list(np.round(f['p0'],2))],'esferas 39 (5,8 m), 40 (7,3 m) e 42 (7,4 e 8,8 m) veem o lado norte inteiro (u −7,14 a −0,70, z 3,5 a 7,0), e por ele o pátio','medida')
reg('verso_vidro_N_leste','lado norte do vidro_N_leste',[VNL],'esferas 3 (14 m) e 9 (3,3 m), medianas nos raios que o atingem: (0,55; 0,53; 0,51) e (0,57; 0,53; 0,51); a esfera 1, a 16,5 m, dá (0,29; 0,29; 0,35) em 144 raios','estimada')
reg('verso_fotos','verso das superfícies com foto',[NVERSO],'tampa 3 mm atrás de cada superfície com foto de lado conhecido, fechada nas bordas, com as tiras 1 mm para dentro da borda da foto (exceto as janelas das salas, que têm a sua, e as placas de PLAC, cujo verso é a moldura preta): vidro escuro para vidro e vão, cinza neutro para painel; nenhuma foto mostra esses versos; existe para não se ver a foto espelhada','suposta')
for f in SF:
    La=np.linalg.norm(f['ea']);Lb=np.linalg.norm(f['eb']);w=int(La*f['px']);h=int(Lb*f['px']);f['w']=w;f['h']=h
    if w>AW:
        f['px']=AW/La;w=int(La*f['px']);h=int(Lb*f['px']);f['w']=w;f['h']=h
    if x0+w>AW:x0=0;y0+=lin+2;lin=0
    f['ax']=x0;f['ay']=y0;x0+=w+2;lin=max(lin,h)
_CENA=[]
def visivel_raios(s,P_):
    "visibilidade pela malha já desenhada (sem vidro): para superfície vista por janela ou vão, que os oclusores de parede inteira tapam"
    if not _CENA:
        import open3d as o3d;sc_=o3d.t.geometry.RaycastingScene();sc_.add_triangles(o3d.core.Tensor(np.array(TV,'f4')),o3d.core.Tensor(np.array(TI,'u4').reshape(-1,3)));_CENA.append((o3d,sc_))
    o3d,sc_=_CENA[0];o_=geo.W3(np.asarray(s['c'],float)[None])[0];Q=W3(P_);d_=Q-o_;L_=np.linalg.norm(d_,axis=1);d_/=L_[:,None]
    t_=sc_.cast_rays(o3d.core.Tensor(np.concatenate([np.tile(o_,(len(Q),1)),d_],1).astype('f4')))['t_hit'].numpy();return ~(t_<L_-.01)
AH=y0+lin+2;print('atlas',AW,AH);atl=np.full((AH,AW,3),(215,213,210),np.uint8);tot=sem=0
for f in SF:
    if 'img' in f:
        atl[f['ay']:f['ay']+f['h'],f['ax']:f['ax']+f['w']]=cv2.resize(f['img'],(f['w'],f['h']),interpolation=cv2.INTER_AREA);continue
    if 'crop' in f:
        e_,a0_,a1_,e0_,e1_=f['crop'];im_=FOTOS[e_]['im'];H_,W_=im_.shape[:2];q=im_[int((90-e1_)/180*H_):int((90-e0_)/180*H_),int((a0_+180)/360*W_):int((a1_+180)/360*W_)];q=cv2.flip(cv2.resize(q,(f['w'],f['h'])),0)[...,::-1];atl[f['ay']:f['ay']+f['h'],f['ax']:f['ax']+f['w']]=q;continue
    w,h=f['w'],f['h'];c=8;cw,ch=max(1,w//c),max(1,h//c);I,J=np.meshgrid((np.arange(cw)+.5)/cw,(np.arange(ch)+.5)/ch);Pc=f['p0']+I[...,None]*f['ea']+J[...,None]*f['eb'];Pp=Pc.reshape(-1,3);nr=np.cross(f['ea'],f['eb']);nr/=np.linalg.norm(nr);best=np.full(len(Pp),1e9);lab=np.full(len(Pp),-1)
    for e in f['esf']:
        s=SE[e];d=Pp-s['c'];di=np.linalg.norm(d,axis=1);co=np.abs((d*nr).sum(1))/di;ok=(visivel_raios(s,Pp) if f.get('vis')=='raios' else visivel(s,Pp+nr*0))&(di<26)&(co>.1);sc=di/np.maximum(co,.15);up=ok&(sc<best);best[up]=sc[up];lab[up]=e
    lb=lab.reshape(ch,cw);tot+=lb.size;sem+=int((lb<0).sum())
    II,JJ=np.meshgrid((np.arange(w)+.5)/w,(np.arange(h)+.5)/h);_c=geo.z_modelo(np.array([f['p0'],f['p0']+f['ea'],f['p0']+f['eb']]));Pf=_c[0]+II[...,None]*(_c[1]-_c[0])+JJ[...,None]*(_c[2]-_c[0]);lf=cv2.resize(lb.astype('f4'),(w,h),interpolation=cv2.INTER_NEAREST).astype(int)
    for e in np.unique(lf[lf>=0]):
        m=lf==e;atl[f['ay']:f['ay']+h,f['ax']:f['ax']+w][m]=amostra(SE[e],Pf[m],False)[:,::-1]
print('células de superfície sem foto:',round(100*sem/tot,1),'%')
# lado fotografado de cada superfície com foto, na ordem dos quads da malha 'fotos' (2 triângulos por superfície), para
# verso_fotos.py: 'frente' (calculada acima) aponta para o lado de onde a foto vale; None nos letreiros e murais sem esfera
_cm=lambda f:(lambda c:(c[0],c[1]-c[0],c[2]-c[0]))(geo.z_modelo(np.array([f['p0'],np.array(f['p0'])+f['ea'],np.array(f['p0'])+f['eb']])))  # no arquivo, alturas do modelo
json.dump([dict(nome=f['nome'],p0=[float(x) for x in _cm(f)[0]],ea=[float(x) for x in _cm(f)[1]],eb=[float(x) for x in _cm(f)[2]],frente=None if f['frente'] is None else [float(x) for x in f['frente']]) for f in SF],open(f'{WEB}/superficies_foto.json','w'),ensure_ascii=False)
bu=io.BytesIO();Image.fromarray(atl).save(bu,'JPEG',quality=84)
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
        k=len(Ps);c_=W3(np.array([(u0,v0,z),(u1,v0,z),(u1,v1,z),(u0,v1,z)]));Ps+=c_.tolist();ts_=PTAM[tipo];Ts+=([[(u_+FOTO_DU+60)/120,(v_+FOTO_DV+85)/155] for u_,v_ in ((u0,v0),(u1,v0),(u1,v1),(u0,v1))] if tipo=='aereo' else [[u0/ts_,v0/ts_],[u1/ts_,v0/ts_],[u1/ts_,v1/ts_],[u0/ts_,v1/ts_]]);Is+=[k,k+1,k+2,k,k+2,k+3]
    for c3,z in SOLO_TEX.get(tipo,()):  # pedaços do chão recortados por desenha_solo (etapa 3); mesma regra de coordenada de textura
        k=len(Ps);Ps+=W3(np.array(c3)).tolist();ts_=PTAM[tipo];Ts+=([[(p[0]+FOTO_DU+60)/120,(p[1]+FOTO_DV+85)/155] for p in c3] if tipo=='aereo' else [[p[0]/ts_,p[1]/ts_] for p in c3]);Is+=[k,k+1,k+2]
    Vf[tipo]=np.array(Ps,'f4');Tf[tipo]=np.array(Ts,'f4');If[tipo]=np.array(Is,'u4')
Vt=np.array(TV,'f4');Ct=np.clip(np.array(TC,'f4'),0,1)**2.2;It=np.array(TI,'u4');Ipf=It[ITP0:ITP1];It=np.concatenate([It[:ITP0],It[ITP1:]]);Pq=np.array(Pq,'f4');Tq=np.array(Tq,'f4');Iq=np.array(Iq,'u4')
m=[dict(primitives=[dict(attributes=dict(POSITION=ac(Pq,5126,'VEC3',34962,True),TEXCOORD_0=ac(Tq,5126,'VEC2',34962)),indices=ac(Iq,5125,'SCALAR',34963),material=0)],name='fotos'),dict(primitives=[dict(attributes=dict(POSITION=ac(Vt,5126,'VEC3',34962,True),COLOR_0=ac(Ct,5126,'VEC3',34962)),indices=ac(It,5125,'SCALAR',34963),material=1)],name='pecas')]
m.append(dict(primitives=[dict(attributes=dict(m[1]['primitives'][0]['attributes']),indices=ac(Ipf,5125,'SCALAR',34963),material=1)],name='portao_folhas'))
imgs=[dict(bufferView=bv(bu.getvalue()),mimeType='image/jpeg')];texs=[dict(source=0,sampler=0)];mats=[dict(pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1),doubleSided=True,extensions=dict(KHR_materials_unlit={})),dict(pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=1),doubleSided=True,extensions=dict(KHR_materials_unlit={}))]
if GL:
    Pg=[];Ig=[]
    for q in GL:
        k=len(Pg);Pg+=W3(np.array(q)).tolist();Ig+=[k,k+1,k+2,k,k+2,k+3]
    mats.append(dict(pbrMetallicRoughness=dict(baseColorFactor=[.72,.86,.88,.28],metallicFactor=0,roughnessFactor=1),alphaMode='BLEND',doubleSided=True,extensions=dict(KHR_materials_unlit={})));m.append(dict(primitives=[dict(attributes=dict(POSITION=ac(np.array(Pg,'f4'),5126,'VEC3',34962,True)),indices=ac(np.array(Ig,'u4'),5125,'SCALAR',34963),material=len(mats)-1)],name='vidro'))
TEXR={}
for nm_,d_ in TR.items():
    if d_['tex'] not in TEXR:
        if d_['tex'] in ('tela','rede','redef'):
            N_=128;I_=np.zeros((N_,N_,4),'u1');I_[...,:3]=255;w_=3 if d_['tex']=='redef' else 2
            cv2.line(I_,(0,0),(N_,N_),(255,255,255,dict(tela=190,rede=190,redef=235)[d_['tex']]),w_,cv2.LINE_AA);cv2.line(I_,(N_,0),(0,N_),(255,255,255,dict(tela=190,rede=190,redef=235)[d_['tex']]),w_,cv2.LINE_AA);by_=cv2.imencode('.png',I_)[1].tobytes()
        else:by_=open(d_['tex'],'rb').read()
        imgs.append(dict(bufferView=bv(by_),mimeType='image/png'));texs.append(dict(source=len(imgs)-1,sampler=1));TEXR[d_['tex']]=len(texs)-1
    ma_=dict(pbrMetallicRoughness=dict(baseColorTexture=dict(index=TEXR[d_['tex']]),baseColorFactor=[float(x)**2.2 for x in d_['cor']]+[1.],metallicFactor=0,roughnessFactor=1),doubleSided=True,extensions=dict(KHR_materials_unlit={}))
    if d_['blend'] is not None:ma_.update(dict(alphaMode='BLEND') if d_['blend'] else dict(alphaMode='MASK',alphaCutoff=.55))
    mats.append(ma_)
    m.append(dict(primitives=[dict(attributes=dict(POSITION=ac(np.array(d_['P'],'f4'),5126,'VEC3',34962,True),TEXCOORD_0=ac(np.array(d_['T'],'f4'),5126,'VEC2',34962)),indices=ac(np.array(d_['I'],'u4'),5125,'SCALAR',34963),material=len(mats)-1)],name=nm_))
for tipo in GP:
    imgs.append(dict(bufferView=bv(PISOS[tipo]),mimeType='image/jpeg'));texs.append(dict(source=len(imgs)-1,sampler=1));mats.append(dict(pbrMetallicRoughness=dict(baseColorTexture=dict(index=len(texs)-1),metallicFactor=0,roughnessFactor=1),doubleSided=True,extensions=dict(KHR_materials_unlit={})));m.append(dict(primitives=[dict(attributes=dict(POSITION=ac(Vf[tipo],5126,'VEC3',34962,True),TEXCOORD_0=ac(Tf[tipo],5126,'VEC2',34962)),indices=ac(If[tipo],5125,'SCALAR',34963),material=len(mats)-1)],name='piso_'+tipo))
Dv=np.array(DV,'f4');Dc=np.clip(np.array(DC,'f4'),0,1)**2.2;Di=np.array(DI,'u4');m.append(dict(primitives=[dict(attributes=dict(POSITION=ac(Dv,5126,'VEC3',34962,True),COLOR_0=ac(Dc,5126,'VEC3',34962)),indices=ac(Di,5125,'SCALAR',34963),material=1)],name='carteira'))
Tr=[];Ro=[]
for u_,v_,z_,fu,fv in DINST:
    Tr.append(W3(np.array([u_,v_,z_])).tolist());w_=W3(np.array([fu,fv,0.]));th_=math.atan2(-w_[0],-w_[2]);Ro.append([0,math.sin(th_/2),0,math.cos(th_/2)])
Tr=np.array(Tr,'f4');Ro=np.array(Ro,'f4');Sc=np.ones_like(Tr);IDES=len(m)-1;EXTI=dict(attributes=dict(TRANSLATION=ac(Tr,5126,'VEC3'),ROTATION=ac(Ro,5126,'VEC4'),SCALE=ac(Sc,5126,'VEC3')))
print('carteira tri',len(Di)//3,'instâncias',len(Tr))
while len(blob)%4:blob.append(0)
j=dict(asset=dict(version='2.0',generator='modelo Rogacionista'),extensionsUsed=['KHR_materials_unlit','EXT_mesh_gpu_instancing'],scene=0,scenes=[dict(nodes=list(range(len(m))))],nodes=[dict(mesh=i,extensions=dict(EXT_mesh_gpu_instancing=EXTI)) if i==IDES else dict(mesh=i) for i in range(len(m))],meshes=m,accessors=acc,bufferViews=views,buffers=[dict(byteLength=len(blob))],images=imgs,textures=texs,samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071),dict(magFilter=9729,minFilter=9987,wrapS=33648,wrapT=33648)],materials=mats)
jb=json.dumps(j,separators=(',',':')).encode();jb+=b' '*(-len(jb)%4)
with open(f'{WEB}/modelo_patio.glb','wb') as fo:
    fo.write(struct.pack('<III',0x46546C67,2,12+8+len(jb)+8+len(blob)));fo.write(struct.pack('<I',len(jb))+b'JSON'+jb);fo.write(struct.pack('<I',len(blob))+b'BIN\0'+bytes(blob))
if geo.BLOCO_O_DU:import bloco_oeste;bloco_oeste.aplica(f'{WEB}/modelo_patio.glb',f'{WEB}/modelo_patio.glb',geo.BLOCO_O_DU)  # revogável: com geo.BLOCO_O_DU = 0 nada muda (24/12/2026)
if geo.NIVEL_SUL:import nivel_sul;nivel_sul.aplica(f'{WEB}/modelo_patio.glb',f'{WEB}/modelo_patio.glb',geo.NIVEL_SUL)  # revogável: com geo.NIVEL_SUL = 0 o piso volta a ser plano (27/12/2026)
print('GLB MB',round((28+len(jb)+len(blob))/1e6,1),'triângulos peças',len(It)//3,'quads foto',len(SF),'peças',len(PECAS))
if _os.environ.get('COMODOS'):json.dump({k:[round(float(v),4) for v in b] for k,b in COMODOS.items()},open(_os.environ['COMODOS'],'w'),indent=0)  # caixas dos cômodos, para verificações
with open(DOC,'w',newline='') as f:
    c=csv.writer(f);c.writerow(['id','tipo','posicao_u_v_ou_extensao','evidencia','status']);[c.writerow([x['id'],x['tipo'],x['pos'],x['evidencia'],x['status']]) for x in PECAS]
import collections;print(collections.Counter(x['status'] for x in PECAS))

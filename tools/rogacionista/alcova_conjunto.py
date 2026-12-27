# Alcova, corredorzinho e laboratório: poses das esferas 31 e 33 num ajuste só, com a 32 presa (27/12/2026). Uso: alcova_conjunto.py
# A 33 vê a porta do laboratório e, através dela, a janelinha da parede sul e as pontas das bancadas (coordenadas de patio_lab_conjunto.py, pela 34); a 31 vê a mesma porta, o mural do corredor, o cano e a marca vermelha do piso, que a 32 também vê.
# Livres: posição, rumo, altura e desnível da 31 e da 33; parede norte, quina sul, faces do corredorzinho, cano, descida do hidrante, marca do piso e o nível do piso (zf). Cada câmera: elevação lida = verdadeira + a·cos(az) + b·sen(az).
import geo,numpy as np
from scipy.optimize import least_squares
g0=np.asarray(geo.direcao(np.array([0.,90.]),np.zeros(2),0.)).reshape(-1,3)
def azel(P,c,r):
    d=np.array([P[0]-c[0],P[1]-c[1]]);return np.degrees(np.arctan2(d@g0[1][:2],d@g0[0][:2]))-r,np.degrees(np.arctan2(P[2]-c[2],np.hypot(*d)))
VH=42.65  # face norte da parede da porta do laboratório
OB=[('porta',-18.3,10.,(-7.88,VH,2.256)),('porta',15.0,10.2,(-8.68,VH,2.256)),('piso',-18.3,-52.3,(-7.88,VH,0)),('piso',15.,-53.3,(-8.68,VH,0)),
('jan',4.0,4.1,(-8.27,48.33,2.58)),('jan',11.2,4.1,(-9.32,48.33,2.58)),('jan',4.,.1,(-8.27,48.33,2.07)),('jan',11.2,.4,(-9.32,48.33,2.07)),
('banc',7.2,-8.3,(-8.82,46.085,1.17)),('banc',11.8,-18.7,(-8.80,43.715,1.17)),('banc',9.4,-13.,(-8.80,44.94,1.17)),('pisolab',8.2,-21.2,(-8.78,46.14,.15)),('pisolab',5.3,-14.8,(-8.5,48.30,.15))]
O32,O31=(-104.2,-19.1),(-156.2,-28.6)  # canto sudoeste da marca vermelha do piso, na 32 e na 31
C32=(-16.43,33.13,1.865,172.8,-.63,-.03)
NM=['vn','uq','vq','ud','zp','zf','uw','ue','mu','mv'];X0=[31.05,-9.15,35.7,-11.55,2.6,.13,-9.15,-7.82,-11.6,31.9]
def lista(x):
    p=dict(zip(NM,x[12:]));C={31:x[:6],33:x[6:12],32:C32};o=[];zf=p['zf']
    ex=lambda c,az:c[4]*np.cos(np.radians(az))+c[5]*np.sin(np.radians(az))
    def pt(e,g,az,el,P):
        c=C[e];A,E=azel(P,c[:3],c[3]);o.append((((az-A+180)%360-180),g,e,az))
        if el is not None:o.append((el-E-ex(c,az),g,e,az))
    def ln(e,g,az,el,v=None,u=None,z=0):
        c=C[e];A0,_=azel((c[0] if u is None else u,c[1] if v is None else v,0),c[:3],c[3]);D=abs((v-c[1]) if u is None else (u-c[0]))/max(.05,abs(np.cos(np.radians(az-A0))));o.append((el-np.degrees(np.arctan2(z-c[2],D))-ex(c,az),g,e,az))
    for n,az,el,P in OB:
        if n=='piso':P=(P[0],P[1],zf)
        pt(33,'33'+n,az,el,P)
    for az,el in ((150,-56.75),(155,-53.),(160,-48.8),(165,-42.6)):ln(33,'corredor',az,el,u=p['uw'],z=zf)
    for az,el in ((-160,-41.3),(-150,-53.),(-145,-56.75)):ln(33,'corredor',az,el,u=p['ue'],z=zf)
    o.append(((p['uw']-p['uq'])/.05,'corredor',0,0))
    pt(31,'porta',84.7,2.0,(-7.88,42.65,2.256));pt(31,'porta',89.8,2.0,(-8.68,42.65,2.256));pt(31,'porta',87.5,-10.4,(-8.28,42.65,zf))
    pt(31,'quina',98.9,-33.,(p['uq'],p['vq'],zf));pt(32,'quina',-70.5,None,(p['uq'],p['vq'],1))
    for az,el,P in ((-175.,2.8,(-19.6,32.1,2.53)),(-162.8,2.6,(-19.6,29.55,2.53)),(-175.,-3.2,(-19.6,32.1,1.33)),(-162.8,-3.2,(-19.6,29.55,1.33))):pt(31,'mural',az,el,P)
    vc=p['vn']+.06
    for az,el in ((-110,13.8),(-90,14.),(-130,11.2),(-150,6.8)):ln(31,'cano',az,el,v=vc,z=p['zp'])
    for az,el in ((-139,15.8),(-125,12.),(-112.2,8.)):ln(32,'cano',az,el,v=vc,z=p['zp'])
    pt(31,'desc',-145.5,None,(p['ud'],vc,2));pt(32,'desc',-112.2,None,(p['ud'],vc,2))
    for az,el in ((-110,-37.2),(-90,-38.8),(-158,-17.5)):ln(31,'pe_N',az,el,v=p['vn'],z=zf)
    for az,el in ((-136,-31.),(-116.5,-18.7)):ln(32,'pe_N',az,el,v=p['vn'],z=zf)
    pt(32,'marca',*O32,(p['mu'],p['mv'],zf));pt(31,'marca',*O31,(p['mu'],p['mv'],zf))
    return o
def fit(g):
    f=lambda x:[0. if q[1]==g else q[0] for q in lista(x)]+[x[4]/.6,x[5]/.6,x[10]/.6,x[11]/.6]
    return least_squares(f,[-8.5,33.35,1.99,84.6,0,0,-8.45,41.26,1.99,168.7,0,0]+X0,loss='soft_l1',f_scale=.5)
if __name__=='__main__':
    R=[]
    for g in ('','porta','mural','cano','pe_N','quina','corredor','desc','marca','33porta','33jan','33banc','33piso','33pisolab'):
        s=fit(g);r=lista(s.x);R.append(s.x);print('%-10s'%('sem '+g),'31',np.round(s.x[:6],2),'33',np.round(s.x[6:12],2),dict(zip(NM,[round(float(q),2) for q in s.x[12:]])),'rms',round(float(np.sqrt(np.mean([q[0]**2 for q in r if q[1]!=g]))),2))
        if not g:print('  >1:',[(round(float(q[0]),1),q[1],q[2],round(float(q[3]))) for q in r if abs(q[0])>1])
    R=np.array(R);print('desvio entre ajustes',np.round(R.std(0),3))

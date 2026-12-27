# Corredor sul, pátio coberto e laboratório: poses das esferas 38, 32 e 34 num ajuste só (27/12/2026). Uso: patio_lab_conjunto.py
# As janelas da parede leste do corredor são vistas dos dois lados (38 e 32 por fora, 34 por dentro); a porta e o montante do pátio vêm da 37 (patio_coberto_conjunto.py), o cano de incêndio é uma reta que a 38 e a 32 veem.
# Livres: posição, rumo e desnível das três câmeras (altura só na 34), bordas das janelas, pilares, portão e o cano. As leituras do cano são o centro da faixa vermelha por coluna de azimute.
import geo,numpy as np
from scipy.optimize import least_squares
UE,UEI,VS,UPI,VF=-14.73,-14.62,48.33,-19.34,53.18
C0={38:[-17.17,49.0,170.6,1.865],32:[-16.46,33.09,173.3,1.865],34:[-11.11,44.34,354.9,2.12]}  # poses de partida (as de 22/12/2026)
def dr(r):return np.asarray(geo.direcao(np.array([0.,90.]),np.zeros(2),r)).reshape(-1,3)
BASE={r:dr(r) for r in (0.,)}
def az_el(P,c,r):
    d=np.array([P[0]-c[0],P[1]-c[1]]);g=BASE[0.];A=np.degrees(np.arctan2(d@g[1][:2],d@g[0][:2]));return A-r,np.degrees(np.arctan2(P[2]-c[2],np.hypot(*d)))
s=np.asarray(geo.direcao(np.array([10.]),np.zeros(1),30.)).reshape(3);assert abs(az_el(np.array([s[0]*5,s[1]*5,0.]),(0,0,0),30.)[0]-10)<1e-6
PORTA,MONT=(48.80,49.56),(51.92,52.13)  # pela 37
# nomes das bordas livres
NM=['Nn','Ns','Mn','Ms','Sn','Ss','Vn','Vs','ran','P39','P45','gO','gE','zt','zb','uc','zc','dzc','UPI'];X0=dict(zip(NM,[40.4,42.2,42.8,44.0,45.8,47.7,37.,38.8,39.6,39.6,45.5,-18.14,-14.62,2.8,2.1,-15.2,2.8,0.,-19.34]))
def obs(x):
    p=dict(zip(NM,x[:len(NM)]));k=len(NM);c38,c32,c34=x[k:k+5],x[k+5:k+10],x[k+10:k+16];R=[]
    CAM={38:((c38[0],c38[1],1.865),c38[2],c38[3],c38[4]),32:((c32[0],c32[1],1.865),c32[2],c32[3],c32[4]),34:((c34[0],c34[1],c34[3]),c34[2],c34[4],c34[5])}
    def o(e,az,el,P,g,sa=.35,se=.35):
        c,r,a,b=CAM[e];A,E=az_el(np.array(P,float),c,r);ex=a*np.cos(np.radians(az))+b*np.sin(np.radians(az));R.append((((az-A+180)%360-180)/sa,g,e,az)) if sa else None
        if el is not None:R.append(((el-E-ex)/se,g,e,az))
    zt,zb=p['zt'],p['zb']
    for az,a1,a2,n in ((-141.15,11.8,2.,'Sn'),(-115.3,17.4,3.,'Ss'),(-156.9,6.9,1.1,'Mn'),(-152.3,8.5,1.35,'Ms'),(-162.75,5.4,.7,'Nn')):o(38,az,a1,(UE,p[n],zt),'jan');o(38,az,a2,(UE,p[n],zb),'jan',0)
    for az,n in ((-163.3,'ran'),(-166.9,'Vn'),(-165.0,'Vs')):o(38,az,None,(UE,p[n],2),'jan')
    for az,a1,a2,n in ((-12.77,6.,-.07,'Nn'),(-9.87,4.5,0.,'Ns')):o(32,az,a1,(UE,p[n],zt),'jan');o(32,az,a2,(UE,p[n],zb),'jan',0)
    for az,n in ((-14.4,'ran'),(-23.8,'Vn'),(-16.4,'Vs')):o(32,az,None,(UE,p[n],2),'jan')
    for az,a1,a2,n in ((-135.9,6.3,-1.6,'Ss'),(-114.4,8.2,-2.1,'Sn'),(-87.3,9.,-2.1,'Ms'),(-69.,8.5,-2.2,'Mn'),(-43.7,6.,None,'Nn')):
        o(34,az,a1,(UEI,p[n],zt),'jan')
        if a2 is not None:o(34,az,a2,(UEI,p[n],zb),'jan',0)
    for a,e1,e2,u,z1,z0 in ((166.9,5.,-9.,-10.31,2.48,1.49),(189.,5.,-9.2,-11.81,2.48,1.49),(198.4,4.7,-8.4,-12.6,2.48,1.49),(143.2,5.6,0.,-8.27,2.58,2.07),(152.9,6.3,-.1,-9.32,2.58,2.07)):o(34,a,e1,(u,VS,z1),'lab_S');o(34,a,e2,(u,VS,z0),'lab_S',0)
    o(34,215.6,None,(-14.16,VS,2),'lab_S')
    for az,v in ((-96.7,PORTA[0]),(-78.4,PORTA[1])):o(38,az,None,(UE,v,1),'patio')
    for az,v in ((-38.5,MONT[0]),(-36.,MONT[1])):o(38,az,None,(UE,v,2),'patio')
    o(38,-186.,None,(p['UPI'],p['P45']-.09,1),'pilar');o(32,13.3,None,(p['UPI'],p['P45']+.09,1),'pilar');o(32,24.2,None,(p['UPI'],p['P39']+.09,1),'pilar')
    o(38,15.6,None,(p['gO'],VF,1),'portao');o(38,-29.3,None,(p['gE'],VF,1),'portao');o(32,5.1,None,(p['gO'],VF,1),'portao')
    for e in (38,32):
        for az,el in CN[e]:  # cano: reta u=uc, z=zc+dzc*(v-43)
            c,r,a,b=CAM[e];g=BASE[0.];t=np.radians(az+r);d=np.cos(t)*g[0][:2]+np.sin(t)*g[1][:2];s_=(p['uc']-c[0])/d[0]
            v=c[1]+s_*d[1];E=np.degrees(np.arctan2(p['zc']+p['dzc']*(v-43)-c[2],abs(s_)));ex=a*np.cos(np.radians(az))+b*np.sin(np.radians(az));R.append(((el-E-ex)/.3/np.sqrt(len(CN[e])/6),'cano',e,az))
    pr=[]
    for i,(q,s_) in enumerate(zip(x[k:k+5],(.15,.15,.8,.6,.6))):pr.append((q-Z0[k+i])/s_)
    for i,(q,s_) in enumerate(zip(x[k+5:k+10],(.15,.15,.8,.6,.6))):pr.append((q-Z0[k+5+i])/s_)
    pr+=[x[k+14]/.5,x[k+15]/.5,(p['dzc'])/.01,(p['UPI']+19.34)/.05]
    return R,pr
CN={38: [(-159, 8.41), (-152, 11.26), (-145, 13.97), (-138, 16.45), (-131, 18.57), (-124, 20.4), (-117, 21.9), (-110, 23.12), (-103, 23.99), (-96, 24.52), (-89, 24.78), (-82, 24.67), (-75, 24.32), (-68, 23.6), (-61, 22.59), (-54, 21.2), (-47, 19.55), (-40, 17.62), (-33, 15.31)], 32: [(-142, 24.06), (-135, 26.67), (-128, 29.25), (-121, 31.33), (-114, 32.93), (-107, 34.19), (-100, 34.94), (-93, 35.29), (-86, 35.3), (-79, 34.82), (-72, 33.97), (-65, 32.66), (-58, 30.91), (-51, 28.3), (-44, 25.35), (-23, 14.74), (-16, 10.85)]}  # (azimute, elevação) do cano
Z0=np.array([X0[n] for n in NM]+[C0[38][0],C0[38][1],C0[38][2],0,0]+[C0[32][0],C0[32][1],C0[32][2],0,0]+[-11.11,44.34,354.9,2.12,0,0])
def fit(fora=()):
    f=lambda x:(lambda R,pr:[q[0]*(0 if q[1] in fora else 1) for q in R]+pr)(*obs(x));return least_squares(f,Z0,loss='soft_l1',f_scale=1.)
if __name__=='__main__':
    for fora in ((),('jan',),('cano',),('patio',),('lab_S',),('pilar',),('portao',)):
        s=fit(fora);x=s.x;k=len(NM);p=dict(zip(NM,np.round(x[:k],2)));print('sem',fora or '-','| 38',np.round(x[k:k+5]-np.r_[C0[38][:3],0,0],2),'32',np.round(x[k+5:k+10]-np.r_[C0[32][:3],0,0],2),'34',np.round(x[k+10:],2));print('     ',{n:float(v) for n,v in p.items()})
        if not fora:
            for r in obs(x)[0]:
                if abs(r[0])>1.6:print('       resíduo',round(float(r[0]),1),r[1:])

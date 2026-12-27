# Posição em v da esfera 5 e da ponta norte do bloco oeste (27/12/2026): boca da rampa coberta e ponta norte da chapa azul. Uso: oeste_conjunto.py
# A 5 tinha sido amarrada à 4 quando a 4 ainda estava fora do lugar (frente_conjunto.py). Aqui ela é posta de novo por quatro grupos independentes de pistas:
#   postes  três postes da cerca vistos de perto pela 5 e de longe pela 0, mais o quarto, no plano da cerca (v -45,82)
#   banco   os seis pés do banco oeste, lidos no chão pela 4 e pela 5
#   aerea   foto de 2016 (10 cm): canto da marquise; onde a cobertura da rampa tapa o topo do muro (v -39,18); quina de cima da chapa (v -42,12)
#   faixa   bordas da faixa vermelha do chão, contra a 17 e a 49 (só prendem u e o rumo)
# Com u preso (BLOCO_O_DU não muda), do banco só entra o v: em u ele pede a 5 0,4 a 0,8 m mais a leste, a dúvida antiga da distância do bloco oeste, e o conflito ia parar na altura da câmera.
# Incógnitas: pose da 5 (u, v, rumo, altura), v do portal da rampa e v da quina de baixo da chapa. Coordenadas do modelo gravado (com BLOCO_O_DU).
import numpy as np,geo
from scipy.optimize import least_squares
VF=-45.82;SA=.15           # plano da cerca; erro da foto aérea em v: nas bordas já conhecidas ela erra +0,18 (marquise) e -0,15 (platibanda)
P5L=(-16.74,-42.03,84.19,1.75);P4L=(-5.,-42.4,267.,1.8)  # poses com que as plantas do chão foram lidas
B4=[(-14.2,-40.33),(-12.88,-40.32),(-11.75,-40.30),(-10.59,-40.27),(-9.29,-40.25),(-8.12,-40.2)];B5=[(-14.02,-40.47),(-12.73,-40.46),(-11.57,-40.46),(-10.35,-40.47),(-9.04,-40.47),(-7.8,-40.46)]
FXO=[(90.7,-10),(91.7,-14.5),(93,-20.5),(95,-28.5)];FXL=[(80,-12.3),(75,-18.8),(70,-25.5),(65,-31)]  # faixa vermelha na foto da 5 (direções da foto): bordas oeste e leste
POSTES0=((69.12,-88.4,.12),(71.97,-132.4,.2))   # azimute nivelado na 0 e na 5, e desvio em metros (a 0 vê a cerca quase de lado: 0,1 grau vale 0,10 e 0,12 m)
PORTAL=(99.6,-24.6);QUINA=(38.0,-18.4);ZQ=1.05;LEANQ=.48   # pé do montante leste do portal; quina de baixo da chapa, a 1,05 m; quanto o topo dela avança para o norte
p0,p4=geo.pose(0),geo.pose(4)
def raio(p,a,e=0.):return np.asarray(geo.direcao(np.array([a],float),np.array([e],float),p[2])).reshape(-1,3)[0]
def no_z(p,a,e,z=0.):q=raio(p,a,e);t=(z-p[3])/q[2];return p[0]+t*q[0],p[1]+t*q[1]
def u_na_cerca(a):q=raio(p0,a);return p0[0]+q[0]/q[1]*(VF-p0[1])
def _dir(p,q):
    du,dv=p[0]-q[0],p[1]-q[1];return (np.degrees(np.arctan2(dv,du))+geo.AX-q[2]+180)%360-180,-np.degrees(np.arctan2(q[3],np.hypot(du,dv)))
BAN=[(no_z(p4,*_dir(a,P4L)),_dir(b,P5L)) for a,b in zip(B4,B5)]
def res(x,g,det=False,bu=True):
    p=x[:4];vp,vq=x[4],x[5];r=[(p[3]-1.77)/.04,(p[2]-85.)/3.,(vp+38.9)/3.,(vq+41.4)/3.];D=[]
    def az(U,V,a,s,n):q=(np.degrees(np.arctan2(V-p[1],U-p[0]))+geo.AX-p[2]-a+180)%360-180;m=np.radians(q)*np.hypot(U-p[0],V-p[1]);r.append(m/s);D.append((n,round(float(m),2)))
    def d(m,s,n):r.append(m/s);D.append((n,round(float(m),2)))
    if 'postes' in g:
        az(-12.51,VF,-44.3,.06,'poste u -12,5');az(-9.21,VF,-26.5,.06,'poste u -9,2')
        for a0,a5,s in POSTES0:az(u_na_cerca(a0),VF,a5,s,'poste u %.1f'%u_na_cerca(a0))
        q=no_z(p,-44.3,-20.7);d(q[1]-VF-.1,.12,'pé do poste, v')
    if 'banco' in g:
        for k,(b,a) in enumerate(BAN):q=no_z(p,*a);(d if bu else (lambda *a:D.append((a[2]+' (fora do ajuste)',round(float(a[0]),2)))))(q[0]-b[0],.03+.022*np.hypot(b[0]-p4[0],b[1]-p4[1]),'banco %d u'%k);d(q[1]-b[1],.06*6**.5,'banco %d v'%k)  # os seis pés contam como uma leitura só em v
    q=no_z(p,*PORTAL);d(q[1]-vp,.06,'portal pela 5');q=no_z(p,*QUINA,ZQ);d(q[1]-vq,.06,'quina da chapa pela 5')
    if 'aerea' in g:
        az(-14.05,-46.,-59.5,SA,'canto da marquise');d(vp-.05+39.18,SA,'portal na foto aérea');d(vq-LEANQ+42.12,SA,'topo da quina na foto aérea')
        q=no_z(p,*PORTAL);d(q[0]+17.4,SA,'portal u')   # borda leste da cobertura na foto aérea, -17,30 (-17,5 a -17,1), menos 0,10 de beiral
    if 'faixa' in g:
        for L,U in ((FXO,-16.65),(FXL,-15.22)):
            for a,e in L:
                A,E=geo.foto_para_nivel(np.array([a],float),np.array([e],float),*geo.inclinacao(5));q=no_z(p,float(np.ravel(A)[0]),float(np.ravel(E)[0]));d(q[0]-U,.24,'faixa')
    return D if det else np.array(r)
def ajusta(g,ufixo=None):
    f=(lambda x:np.r_[res(x,g,bu=False),(x[0]-ufixo)/.01]) if ufixo is not None else (lambda x:res(x,g))
    s=least_squares(f,[-16.3,-42.7,85.,1.77,-39.,-41.4],loss='soft_l1');return s,np.sqrt(np.diag(np.linalg.pinv(s.jac.T@s.jac)))
if __name__=='__main__':
    T=('postes','banco','aerea','faixa');print('antes (cel222): v da 5 -42,03; portal -38,25; quina de baixo da chapa -40,65. Pose em uso:',geo.pose(5))
    for n,g,uf in [('tudo',T,None),('tudo, u preso no lugar atual',T,-16.34)]+[('sem '+k,tuple(q for q in T if q!=k),-16.34) for k in T]+[('só '+k,(k,),-16.34) for k in T[:3]]:
        s,c=ajusta(g,uf);x=s.x;print(f'{n:30s} 5: u {x[0]:.2f}±{c[0]:.2f} v {x[1]:.2f}±{c[1]:.2f} rumo {x[2]:.2f}±{c[2]:.2f} z {x[3]:.2f} | portal v {x[4]:.2f}±{c[4]:.2f} | quina v {x[5]:.2f}±{c[5]:.2f} | custo {s.cost:.1f}')
        if n.startswith('tudo'):print('     ',res(x,g,True,uf is None))

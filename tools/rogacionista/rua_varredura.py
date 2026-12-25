"""Altura do chão da rua por varredura de planos entre as esferas 0 e 1 (poses de geo.pose, fixas).
Para cada centro (u, v), retifica as duas fotos num plano horizontal z e correlaciona a imagem passa-alta (NCC); o z do máximo é a
altura do chão ali. Ao lado do máximo saem a NCC, a NCC em z = 0 e a meia largura do pico (queda de 0,1), que diz se a leitura decide.
Uso: PYTHONPATH=tools/rogacionista python tools/rogacionista/rua_varredura.py [semi_u semi_v]
"""
import sys,json,cv2,numpy as np,geo
O='/home/ubuntu/rogacionista_trabalho';K=json.load(open(O+'/rog/ordem_folha.json'));PX=50
SU,SV=(float(sys.argv[1]),float(sys.argv[2])) if len(sys.argv)>2 else (1.6,.9)
def prepara(e):
    u,v,h,z=geo.pose(e);im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg',0);A=np.arange(-180,180,.02);D=np.asarray(geo.direcao(A,A*0,h)).reshape(-1,3)
    t=np.unwrap(np.arctan2(D[:,1],D[:,0]));s=1 if t[-1]>t[0] else -1;return u,v,z,im,A[::s],t[::s],geo.inclinacao(e)
E={e:prepara(e) for e in (0,1)}
def ret(e,U,V,Z):
    u,v,z,im,A,t,(I,B)=E[e];q=np.arctan2(V-v,U-u);q=t[0]+np.mod(q-t[0],2*np.pi);az=np.interp(q,t,A);el=np.degrees(np.arctan2(Z-z,np.hypot(U-u,V-v)))
    af,ef=geo.nivel_para_foto(az,el,I,B);x,y=geo.foto_px(af,ef,im.shape[1],im.shape[0])
    F=cv2.remap(im,(np.asarray(x)%im.shape[1]).astype('f4'),np.asarray(y).astype('f4'),cv2.INTER_LINEAR).astype('f4');F=np.log(F+8);return cv2.GaussianBlur(F,(0,0),1.2)-cv2.GaussianBlur(F,(0,0),9)
def ncc(a,b):a=a-a.mean();b=b-b.mean();return float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()+1e-9))
ZS=np.arange(-.7,.301,.02)
if __name__=='__main__':
    print('   u      v      z    NCC  NCC(0)  meia largura')
    for vc in (-57.2,-56.1,-54.5,-53.,-51.4,-50.4,-49.4,-48.6):
        for uc in (-6.,-3.,0.,3.,6.,9.,12.,15.,18.,21.):
            U,V=np.meshgrid(np.arange(uc-SU,uc+SU,1/PX),np.arange(vc-SV,vc+SV,1/PX));c=np.array([ncc(ret(0,U,V,z),ret(1,U,V,z)) for z in ZS]);i=int(c.argmax());m=ZS[c>c[i]-.1]
            print(f'{uc:6.1f} {vc:6.1f} {ZS[i]:6.2f} {c[i]:6.2f} {c[np.abs(ZS).argmin()]:6.2f} {(m.max()-m.min())/2:6.2f}'+('' if c[i]>.45 and 0<i<len(ZS)-1 else '   fraco'))
# ---- plano único z = a + b (u − 6) + c (v + 47,7), sem as bordas da sombra da marquise (ela andou entre as duas fotos)
AREAS=[(-1.6,1.1,-51.3,-48.1),(-4.6,-1.7,-51.3,-48.1),(2.2,4.8,-51.,-48.1),(4.8,7.4,-51.,-48.1),(7.4,10.,-51.,-48.1),(10.,12.9,-51.,-48.1),(15.,17.6,-51.3,-48.1),(17.6,20.2,-51.3,-48.1),(-7.,-4.,-56.6,-55.7),(-4.,-1.,-57.6,-55.7),(-1.,2.5,-57.6,-55.7),(4.,7.,-57.6,-55.7),(9.,12.,-57.6,-55.7),(13.5,16.5,-57.6,-55.7),(17.,20.,-56.6,-55.)]
def nota(p,px=30,lista=False):
    a,b,c=p;r=[]
    for u0,u1,v0,v1 in AREAS:
        U,V=np.meshgrid(np.arange(u0,u1,1/px),np.arange(v0,v1,1/px));Z=a+b*(U-6)+c*(V+47.7);r.append(ncc(ret(0,U,V,Z),ret(1,U,V,Z)))
    return r if lista else -float(np.mean(r))

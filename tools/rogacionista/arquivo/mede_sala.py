# Tamanho de uma sala sem usar a distância da IA: ângulo onde o piso termina + altura da câmera; retângulo pelos picos ao longo dos eixos.
import sys,json,math,numpy as np
sys.path.insert(0,sys.argv[1]+'/an');from comum import *
O=sys.argv[1];B=Base(O);H0=B.M['h_camera']
for e in [int(x) for x in sys.argv[2].split(',')]:
    k=B.o[e];n=B.lista.index(k);d=np.load(f'{B.R}/reg/{n}.npy');H,W=d.shape;LO,LA=grade(H,W);t=-H0/np.minimum(np.sin(LA),-1e-3);pl=(np.abs(d-t)<.02*t)&(LA<-np.radians(3));Pts=[]
    for c in range(0,W):
        ult=None;fal=0
        for r in range(int(H*.95),int(H*.51),-1):
            if pl[r,c]:ult=r;fal=0
            else:
                fal+=1
                if fal>8 and ult is not None:break
        if ult is None:continue
        la=np.pi/2-(ult+.5)/H*np.pi;D=H0/math.tan(-la);Pts.append((D*math.sin(LO[0,c]),D*math.cos(LO[0,c])))  # x=à direita do centro da foto, y=à frente
    P=np.array(Pts);melhor=None
    for gr in np.arange(-45,45,.5):
        a=math.radians(gr);X=P[:,0]*math.cos(a)-P[:,1]*math.sin(a);Y=P[:,0]*math.sin(a)+P[:,1]*math.cos(a);h1=np.histogram(X,np.arange(-15,15,.1))[0];h2=np.histogram(Y,np.arange(-15,15,.1))[0];s=(h1**2).sum()+(h2**2).sum()
        if melhor is None or s>melhor[0]:melhor=(s,gr,X,Y)
    _,gr,X,Y=melhor;saida={}
    for nm,Z in (('X',X),('Y',Y)):
        ed=np.arange(-15,15,.1);h=np.convolve(np.histogram(Z,ed)[0],[1,2,1],'same');o=np.argsort(-h);pk=[]
        for i in o:
            c=ed[i]+.05
            if h[i]<25:break
            if all(abs(c-q[0])>.6 for q in pk):pk.append((round(float(c),2),int(h[i])))
        saida[nm]=sorted(pk)
    print('esfera',e,'giro',gr,saida)

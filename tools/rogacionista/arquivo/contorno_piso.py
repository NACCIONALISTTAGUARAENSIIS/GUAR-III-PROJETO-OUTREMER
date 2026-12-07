# Contorno do piso sem usar a distância da IA: em cada coluna, o ângulo em que o piso termina e a altura da câmera dão a posição.
import json,math,sys,numpy as np,cv2
sys.path.insert(0,sys.argv[1]+'/an');from comum import *
O=sys.argv[1];B=Base(O);A=json.load(open('data/rogacionista/ajuste_patio.json'));H0=B.M['h_camera'];S=20;u0,u1,v0,v1=-14,24,-40,8;NU,NV=int((u1-u0)*S),int((v1-v0)*S);sai={}
for nome,esf in (('t',[10,12,13,14,15,16]),('m',[43,44,45,46,47,48])):
    im=np.zeros((NV,NU),'f4');pts=[]
    for e in esf:
        k=B.o[e];n=B.lista.index(k);d=np.load(f'{B.R}/reg/{n}.npy');H,W=d.shape;LO,LA=grade(H,W);su,sv,sh=A['esferas'][str(e)];t=-H0/np.minimum(np.sin(LA),-1e-3);pl=(np.abs(d-t)<.015*t)&(LA<-np.radians(3))
        for c in range(0,W,2):
            col=pl[:,c];lin=H-1;
            # sobe a partir do nadir até o piso acabar (tolerando buracos de até 6 linhas)
            ult=None;fal=0
            for r in range(int(H*.92),int(H*.51),-1):
                if col[r]:ult=r;fal=0
                else:
                    fal+=1
                    if fal>6 and ult is not None:break
            if ult is None or ult<H*.53:continue
            la=np.pi/2-(ult+.5-.5)/H*np.pi;D=H0/math.tan(-la);th=math.radians(sh-AX)+LO[0,c];u=su+D*math.cos(th);v=sv+D*math.sin(th);pts.append((u,v,e))
            if D<16:
                i=int((u-u0)*S);j=int((v-v0)*S)
                if 0<=i<NU and 0<=j<NV:im[j,i]+=1./max(D,1)
    P=np.array(pts);sai[nome]=P
    # picos ao longo dos eixos
    for eixo,idx in (('u',0),('v',1)):
        m=(P[:,1-idx]>(-30 if idx==0 else -6))&(P[:,1-idx]<(2 if idx==0 else 16));h,e=np.histogram(P[m,idx],bins=np.arange(-14,24,.1));h=np.convolve(h,[1,2,1],'same');o=np.argsort(-h);pk=[]
        for i in o[:60]:
            c=e[i]+.05
            if all(abs(c-q[0])>.5 for q in pk) and h[i]>=18:pk.append((round(float(c),2),int(h[i])))
        print(nome,'picos',eixo,pk[:10])
    g=255-np.clip(im*150,0,255);cv2.imwrite(f'{O}/an/contorno_{nome}.png',cv2.resize(g.astype('u1'),None,fx=1,fy=1))
np.savez_compressed(f'{B.R}/contorno_piso.npz',**sai)

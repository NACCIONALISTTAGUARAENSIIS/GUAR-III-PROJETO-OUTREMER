# Foto aérea em (u,v) com grade em metros e o contorno do modelo por cima. Uso: aerea_grade.py O ano saida [u0 u1 v0 v1 escala] [du dv]
import sys,json,cv2,numpy as np
O,ano,sai=sys.argv[1:4];u0,u1,v0,v1,f=[float(x) for x in sys.argv[4:9]] if len(sys.argv)>8 else (-45,45,-75,50,1.);du,dv=[float(x) for x in sys.argv[9:11]] if len(sys.argv)>10 else (0,0)
im=cv2.imread(f'{O}/rog/aerea_uv_{ano}.png');S=12;a=im[int((v0+75)*S):int((v1+75)*S),int((u0+45)*S):int((u1+45)*S)];s=S*f;a=cv2.resize(a,None,fx=f,fy=f,interpolation=cv2.INTER_CUBIC)
T=lambda u,v:(int((u+du-u0)*s),int((v+dv-v0)*s))
passo=5
for t in range(int(u0)//passo*passo,int(u1)+1,passo):
    x=int((t-u0)*s);cv2.line(a,(x,0),(x,a.shape[0]),(0,255,255),1);cv2.putText(a,str(t),(x+2,12),0,.42,(0,255,255),1)
for t in range(int(v0)//passo*passo,int(v1)+1,passo):
    y=int((t-v0)*s);cv2.line(a,(0,y),(a.shape[1],y),(255,255,0),1);cv2.putText(a,str(t),(2,y-2),0,.42,(255,255,0),1)
M=[((-6.2,-29.6),(14.6,-1.25)),((1.6,-50.4),(13.35,-45.1)),((-15.6,-39.85),(10.9,-39.85))]
for p,q in M:cv2.rectangle(a,T(*p),T(*q),(0,0,255),1)
cv2.imwrite(sai,a,[cv2.IMWRITE_JPEG_QUALITY,88]);print(a.shape)

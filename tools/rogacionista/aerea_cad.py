# Foto aérea corrigida + cadastro, em (u,v) de cadastro. Uso: aerea_cad.py O ano u0 u1 v0 v1 f saida [cadastro=1]
import sys,json,cv2,numpy as np
O,ano,u0,u1,v0,v1,f,sai=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:8]),sys.argv[8];cad=len(sys.argv)<=9 or sys.argv[9]=='1';S=20;U0,V0=-60,-85
im=cv2.imread(f'{O}/rog/aerea2_{ano}.png');a=im[int((v0-V0)*S):int((v1-V0)*S),int((u0-U0)*S):int((u1-U0)*S)];a=cv2.resize(a,None,fx=f,fy=f,interpolation=cv2.INTER_CUBIC);s=S*f
if cad:
    C=json.load(open('data/rogacionista/cadastro_uv.json'));T=lambda p:(int((p[0]-u0)*s),int((p[1]-v0)*s));cor=dict(edificacao=(0,255,0),muro=(0,0,255),lote=(255,255,255),meio_fio=(0,255,255),calcada=(255,255,0),marquise=(255,0,255),cobertura=(255,128,0),telheiro=(0,128,255))
    for k,c in cor.items():
        for g in C.get(k,[]):
            q=[T(p) for p in g['p']]
            for x,y in zip(q,q[1:]):cv2.line(a,x,y,c,1,cv2.LINE_AA)
for t in range(int(u0),int(u1)+1):
    x=int((t-u0)*s);cv2.line(a,(x,0),(x,a.shape[0] if t%5==0 else 8),(0,230,230),1)
    if t%5==0:cv2.putText(a,str(t),(x+2,12),0,.42,(0,255,255),1)
for t in range(int(v0),int(v1)+1):
    y=int((t-v0)*s);cv2.line(a,(0,y),(a.shape[1] if t%5==0 else 8,y),(230,230,0),1)
    if t%5==0:cv2.putText(a,str(t),(10,y-2),0,.42,(255,255,0),1)
cv2.imwrite(sai,a,[cv2.IMWRITE_JPEG_QUALITY,88]);print(a.shape)

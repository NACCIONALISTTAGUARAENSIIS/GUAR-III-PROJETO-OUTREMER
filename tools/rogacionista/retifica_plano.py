# Retifica uma foto sobre um plano vertical do prédio (u = constante ou v = constante): cada pixel da saída é um
# ponto (v, z) ou (u, z) do plano, e a cor vem da foto da esfera no raio até ele (com a inclinação corrigida).
# O que está no plano (parede, junção forro-parede, quinas) cai no lugar certo em qualquer esfera; o que está à frente
# se desloca entre esferas. Duas esferas concordando numa linha = linha no plano.
# Plano horizontal: z=3.37 a0 a1 b0 b1 → planta (u de a0 a a1 para a direita, v de b0 a b1 para baixo), para rodapés e piso.
# DH=x no ambiente: soma x graus ao rumo da esfera (teste de correção de rumo).
# Uso: retifica_plano.py O esfera u=31.1|v=17.2|z=3.37 a0 a1 z0 z1 px_por_m saida
import sys,json,math,numpy as np,cv2
import geo  # geometria canônica (inclinação exata, rumo do eixo, poses)
O,e,pl=sys.argv[1],int(sys.argv[2]),sys.argv[3];a0,a1,z0,z1,S=map(float,sys.argv[4:9]);sai=sys.argv[9];AX=geo.AX
eixo,val=pl.split('=');val=float(val)
Ai,Bi=geo.inclinacao(e)
su,sv,sh,zc=geo.pose(e)
import os
sh=sh+float(os.environ.get('DH','0'))  # DH: teste de correção de rumo, em graus
K=json.load(open(f'{O}/rog/ordem_folha.json'));im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');H,W=im.shape[:2]
A_=np.arange(a0,a1,1/S)
if eixo=='z':
    B_=np.arange(z0,z1,1/S);aa,bb=np.meshgrid(A_,B_);du,dv=aa-su,bb-sv;dz=np.full_like(aa,val-zc)
else:
    Z_=np.arange(z1,z0,-1/S);aa,zz=np.meshgrid(A_,Z_)
    if eixo=='u':du,dv=val-su,aa-sv
    else:du,dv=aa-su,val-sv
    dz=zz-zc
az=(np.degrees(np.arctan2(dv,du))+AX-sh+180)%360-180;el=np.degrees(np.arctan2(dz,np.hypot(du,dv)))
azp,elp=geo.nivel_para_foto(az,el,Ai,Bi)
c=cv2.remap(im,((azp+180)%360/360*W).astype('f4'),((90-elp)/180*H).astype('f4'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
for t in np.arange(math.ceil(a0*2)/2,a1,.5):
    x=int((t-a0)*S);cv2.line(c,(x,0),(x,6 if t%1 else 14),(0,0,255),1)
    if t%1==0:cv2.putText(c,f'{t:.0f}',(x+2,24),0,.4,(0,0,255),1)
for t in np.arange(math.ceil(z0*10)/10,z1,.1):
    y=int((t-z0)*S) if eixo=='z' else int((z1-t)*S);w=14 if abs(t*2-round(t*2))<1e-6 else 6;cv2.line(c,(0,y),(w,y),(0,0,255),1)
    if abs(t*2-round(t*2))<1e-6:cv2.putText(c,f'{t:.1f}',(16,y+4),0,.4,(0,0,255),1)
cv2.putText(c,f'esf {e} plano {pl}',(40,c.shape[0]-8),0,.5,(0,0,255),1)
cv2.imwrite(sai,c,[cv2.IMWRITE_JPEG_QUALITY,92]);print(sai,c.shape)

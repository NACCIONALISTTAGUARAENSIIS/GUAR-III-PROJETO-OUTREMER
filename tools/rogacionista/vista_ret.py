# Vista retilínea (perspectiva) de uma esfera, no referencial do prédio, com a inclinação de inclinacao.json corrigida.
# Modo "topo": câmera olhando para o zênite, direita da imagem = +u (leste do prédio), baixo = +v (sul do prédio).
# Nesse modo, um ponto do forro a (du, dv) da câmera e Δz acima cai em ((x-cx)/F, (y-cy)/F) = (du/Δz, dv/Δz):
# a régua da imagem lê direto a razão distância/altura, e duas esferas resolvem a altura.
# Modo "dir": olhando para o rumo (bússola) e a elevação dados; grade de rumo/elevação do prédio desenhada.
# DH=x no ambiente: soma x graus ao rumo da esfera (teste de correção de rumo).
# SEMGRADE=1 no ambiente: sem grade nem texto (para detecção automática).
# Uso: vista_ret.py O esfera topo fov_graus saida
#      vista_ret.py O esfera dir rumo elev fov_graus saida
import sys,json,math,numpy as np,cv2
O=sys.argv[1];e=int(sys.argv[2]);modo=sys.argv[3];AX=83.1;N=1400
if modo=='topo':fov=float(sys.argv[4]);sai=sys.argv[5]
else:rumo,elev,fov=map(float,sys.argv[4:7]);sai=sys.argv[7]
INC=json.load(open('data/rogacionista/inclinacao.json'));Ai,Bi=(-.75,.67) if e==46 else (INC[str(e)]['A'],INC[str(e)]['B'])
PE=json.load(open('data/rogacionista/poses_entrada.json'));AJ=json.load(open('data/rogacionista/ajuste_patio.json'))['esferas']
if str(e) in PE:su,sv,sh,zc=PE[str(e)]
else:su,sv,sh=AJ[str(e)];zc=5.12 if e in (43,44,45,46,47,48) else 1.75
import os
sh=sh+float(os.environ.get('DH','0'))  # DH: teste de correção de rumo, em graus
K=json.load(open(f'{O}/rog/ordem_folha.json'));im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');H,W=im.shape[:2]
F=N/2/math.tan(math.radians(fov/2));y_,x_=np.mgrid[0:N,0:N].astype('f8');a=(x_-N/2)/F;b=(y_-N/2)/F
if modo=='topo':du,dv,dz=a,b,np.ones_like(a)
else:
    th=math.radians(rumo-AX);p=math.radians(elev)
    fw=np.array([math.cos(p)*math.cos(th),math.cos(p)*math.sin(th),math.sin(p)])
    rt=np.array([-math.sin(th),math.cos(th),0.])  # direita = rumo + 90°
    up=np.array([0.,0.,1.])-fw*fw[2];up/=np.linalg.norm(up)  # (u, v, z) é canhoto: o produto vetorial inverteria
    D=fw[None,None,:]+a[...,None]*rt[None,None,:]-b[...,None]*up[None,None,:];du,dv,dz=D[...,0],D[...,1],D[...,2]
az=(np.degrees(np.arctan2(dv,du))+AX-sh+180)%360-180;el=np.degrees(np.arctan2(dz,np.hypot(du,dv)))
r_=np.radians(az);azp=az+np.tan(np.radians(np.clip(el,-80,80)))*(Ai*np.cos(r_)+Bi*np.sin(r_));elp=el+Bi*np.cos(r_)-Ai*np.sin(r_)
mx=((azp+180)%360/360*W).astype('f4');my=((90-elp)/180*H).astype('f4')
c=cv2.remap(im,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
import os
if os.environ.get('SEMGRADE'):pass
elif modo=='topo':
    for k in np.arange(-3,3.01,.25):
        x=int(N/2+k*F);y=int(N/2+k*F);col=(0,0,255) if abs(k)<1e-9 else ((0,255,255) if abs(k*2-round(k*2))<1e-9 else (0,160,0))
        if 0<=x<N:cv2.line(c,(x,0),(x,N),col,1)
        if 0<=y<N:cv2.line(c,(0,y),(N,y),col,1)
        if abs(k*2-round(k*2))<1e-9:cv2.putText(c,f'{k:+.1f}',(min(max(x+2,0),N-40),14),0,.4,(0,0,255),1);cv2.putText(c,f'{k:+.1f}',(2,min(max(y-2,12),N-2)),0,.4,(0,0,255),1)
    cv2.putText(c,f'esf {e}  topo  direita=+u  baixo=+v  regua = distancia/altura  F={F:.1f}px',(60,N-10),0,.5,(0,0,255),1)
else:
    cb=(np.degrees(np.arctan2(dv,du))+AX)%360
    for g in range(0,360,5):
        m=np.abs(((cb-g+180)%360)-180)<.06*(fov/60)
        c[m]=(0,0,255) if g%10==0 else (0,200,255)
    for g in range(-80,81,5):
        m=np.abs(el-g)<.06*(fov/60);c[m]=(255,0,0) if g%10==0 else (255,200,0)
    cv2.putText(c,f'esf {e} rumo {rumo} elev {elev} fov {fov} (vermelho: rumo a cada 10, azul: elevacao a cada 10)',(10,N-10),0,.5,(0,0,255),1)
cv2.imwrite(sai,c,[cv2.IMWRITE_JPEG_QUALITY,90]);print(sai,'F',round(F,1),'pose',su,sv,zc,sh)

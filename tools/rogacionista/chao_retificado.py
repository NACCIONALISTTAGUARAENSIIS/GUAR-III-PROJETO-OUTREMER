# Foto retificada num plano HORIZONTAL (piso de baixo, piso de cima, forro), com grade de 0,5 m em u e v (23/12/2026). Um quadro por esfera, lado a lado: o que está no plano
# aparece no mesmo u, v em todas; o que tem altura se espalha para longe da câmera. Serve para ler posição e tamanho de degraus, vasos, tapetes, postes e pés de parede.
# Uso: chao_retificado.py O saida.jpg u0 u1 v0 v1 px/m "esfera:z[:zcam]" ...     zcam vazio ou 0 = o da pose; POSES=arquivo: poses de teste
import sys,json,numpy as np,cv2,geo
O,SAI=sys.argv[1:3];u0,u1,v0,v1,PM=map(float,sys.argv[3:8]);K=json.load(open(f'{O}/rog/ordem_folha.json'));R=[]
U,V=np.meshgrid(np.arange(u0,u1,1/PM),np.arange(v0,v1,1/PM))
for q in sys.argv[8:]:
    w=q.split(':');e=int(w[0]);z=float(w[1]);p=list(geo.pose_teste(e))
    if len(w)>2 and float(w[2] or 0):p[3]=float(w[2])
    a,l=geo.az_el_de(U,V,0*U+z,*p)[:2];x,y=geo.nivel_para_foto(a,l,*geo.inclinacao(e));im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');H,W=im.shape[:2]
    I=cv2.remap(im,(((x+180)/360*W)%W).astype('f4'),((90-y)/180*H).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    for m in np.arange(np.ceil(u0*2)/2,u1,.5):
        k=int((m-u0)*PM);cv2.line(I,(k,0),(k,I.shape[0]),(0,200,255) if m%1 else (0,0,255),1)
        if m%1==0:cv2.putText(I,f'{m:.0f}',(k+2,I.shape[0]-4),0,.45,(0,0,255),1)
    for m in np.arange(np.ceil(v0*2)/2,v1,.5):
        k=int((m-v0)*PM);cv2.line(I,(0,k),(I.shape[1],k),(0,200,255) if m%1 else (0,0,255),1)
        if m%1==0:cv2.putText(I,f'{m:.0f}',(2,k-2),0,.45,(0,0,255),1)
    cv2.putText(I,q,(30,16),0,.5,(255,0,255),1);R+=[I,np.zeros((I.shape[0],6,3),'u1')]
cv2.imwrite(SAI,np.hstack(R[:-1]))

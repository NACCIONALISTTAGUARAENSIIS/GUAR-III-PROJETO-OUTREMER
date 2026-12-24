# Passo, fase e giro da malha de lajotas do piso, por esfera (24/12/2026). Uso: lajotas.py TRABALHO "esfera:u0:u1:v0:v1[:z]" …
# A planta do chão é retificada pela pose da esfera (quadro do gerador), as juntas (linhas escuras finas) são realçadas pela diferença com a mediana local e a malha
# é buscada como pente de linhas: para cada giro (−1,5° a 1,5°) e passo (0,28 a 0,62 m), a média do realce nas linhas menos a média fora delas. Imprime por eixo o passo, a
# posição de uma junta, o giro e a nota (em desvios); passo pela metade ou pelo dobro aparece como segunda opção.
import sys,json,cv2,numpy as np,geo
O=sys.argv[1];K=json.load(open(O+'/rog/ordem_folha.json'));PX=200
def planta(e,u0,u1,v0,v1,z):
    U,V=np.meshgrid(np.arange(u0,u1,1/PX),np.arange(v0,v1,1/PX));u,v,h,zc=geo.pose_gerador(e);im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');dU,dV=U-u,V-v
    d0,d9=[np.asarray(geo.direcao(np.array([a]),np.array([0.]),h)).reshape(3) for a in (0.,90.)]
    az=np.degrees(np.arctan2(dU*d9[0]+dV*d9[1],dU*d0[0]+dV*d0[1]));el=np.degrees(np.arctan2(z-zc,np.hypot(dU,dV)));af,ef=geo.nivel_para_foto(az,el,*geo.inclinacao(e))
    x,y=geo.foto_px(af,ef,im.shape[1],im.shape[0]);return cv2.remap(im,(np.asarray(x)%im.shape[1]).astype('f4'),np.asarray(y).astype('f4'),cv2.INTER_LINEAR)
def malha(e,u0,u1,v0,v1,z=0.):
    g=cv2.cvtColor(planta(e,u0,u1,v0,v1,z),cv2.COLOR_BGR2GRAY).astype('f4');out=[]
    for eixo in 'uv':
        G=g if eixo=='u' else g.T;a0,b0=(u0,v0) if eixo=='u' else (v0,u0);n=G.shape[1]
        r=np.clip(cv2.blur(G,(31,1))-cv2.blur(G,(3,1)),0,12);r-=cv2.blur(r,(61,1));bs=(np.arange(G.shape[0])-G.shape[0]/2)/PX;melhor=[]
        for giro in np.arange(-1.5,1.51,.1):
            d=np.tan(np.radians(giro))*bs*PX;M=np.stack([np.interp(np.arange(n)+d[i],np.arange(n),r[i],left=0,right=0) for i in range(0,len(d),4)]).mean(0);M=(M-M.mean())/M.std()
            for p in np.arange(.28,.62,.002):
                f=np.arange(0,p,.005);k=np.arange(int((n/PX)/p)+1);X=((f[:,None]+k*p)*PX);ok=X<n-1;val=np.where(ok,np.interp(X,np.arange(n),M),0).sum(1)/np.sqrt(ok.sum(1));i=val.argmax();melhor.append((val[i],p,a0+f[i],giro))
        melhor.sort(reverse=True);b=melhor[0];s=next((m for m in melhor if abs(m[1]-b[1])>.03),b);out.append((eixo,b,s))
    return out
if __name__=='__main__':
    for a in sys.argv[2:]:
        q=a.split(':');e=int(q[0]);r=malha(e,*map(float,q[1:]))
        for eixo,b,s in r:print(f'esfera {e:2d} juntas em {eixo}: passo {b[1]:.3f} m, uma junta em {b[2]:.3f}, giro {b[3]:+.1f}°, nota {b[0]:.1f} (outra: passo {s[1]:.3f}, nota {s[0]:.1f})')

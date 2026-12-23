# Rumo das seis colunas vermelhas do pátio em cada esfera, lido automaticamente (23/12/2026), e o que ele diz da pose.
# Em várias alturas da coluna acha a faixa vermelha contínua perto do rumo previsto, com a largura prevista (diâmetro 0,604); o rumo é a mediana dos centros.
# Uso: colunas_rumo.py O [esferas]      POSES=arquivo: poses de teste
import sys,json,numpy as np,cv2,geo
from scipy.optimize import least_squares
O=sys.argv[1];ES=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else [9,10,12,13,14,15,16,43,44,45,46,47,48];K=json.load(open(f'{O}/rog/ordem_folha.json'))
C=json.load(open('data/rogacionista/ajuste_patio.json'))['pontos'];C={k:v[:2] for k,v in C.items() if k in ('C1','C2','C3','C4','C5','C6')};R=.302
def le(e):
    u,v,h,z=geo.pose_teste(e);A,B=geo.inclinacao(e);im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');H,W=im.shape[:2];r={}
    for k,(cu,cv_) in C.items():
        d=np.hypot(cu-u,cv_-v);az0=float(geo.az_el_de(cu,cv_,z,u,v,h,z)[0]);lar=2*np.degrees(np.arcsin(R/d));q=np.arange(-lar/2-3,lar/2+3,.03);cs=[]
        for zz in np.arange(.7,8.6,.1):
            el=np.degrees(np.arctan2(zz-z,d))
            if abs(el)>50:continue
            a,l=geo.nivel_para_foto(az0+q,np.full_like(q,el),A,B);p=cv2.remap(im,(((a+180)/360*W)%W).astype('f4')[None],((90-l)/180*H).astype('f4')[None],cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP);s=cv2.cvtColor(p,cv2.COLOR_BGR2HSV)[0].astype(int)
            m=(((s[:,0]<7)|(s[:,0]>172))&(s[:,1]>130)&(s[:,2]>60)).astype(np.uint8);m=cv2.morphologyEx(m[None],cv2.MORPH_CLOSE,np.ones((1,9),np.uint8))[0];b=np.flatnonzero(np.diff(np.r_[0,m,0].astype(int)))
            for i,j in zip(b[::2],b[1::2]):
                if abs((j-i)*.03-lar)<max(.12*lar,.12):cs.append(q[i]+(j-i)*.015)
        if len(cs)>=8 and np.percentile(cs,75)-np.percentile(cs,25)<.25:r[k]=(az0+float(np.median(cs)),float(np.median(cs)),len(cs),d)
    return r
if __name__=='__main__':
    for e in ES:
        r=le(e);p0=np.array(geo.pose_teste(e));ks=list(r)
        f=lambda x:np.array([((float(geo.az_el_de(*C[k],p0[3],x[0],x[1],x[2],p0[3])[0])-r[k][0]+180)%360-180)/.1 for k in ks]) if ks else np.zeros(1)
        t=f'{e:3d}  '+' '.join(f'{k}:{r[k][1]:+.2f}' for k in ks)
        if len(ks)>=3:
            s=least_squares(lambda x:np.r_[f(x),(x-p0[:3])/np.array([.5,.5,2.])],p0[:3],x_scale=[.1,.1,1.],loss='soft_l1');J=np.linalg.pinv(s.jac.T@s.jac);t+=f"   só colunas: Δu {s.x[0]-p0[0]:+.3f} Δv {s.x[1]-p0[1]:+.3f} Δrumo {s.x[2]-p0[2]:+.2f} (± {J[0,0]**.5:.3f} {J[1,1]**.5:.3f} {J[2,2]**.5:.2f}), resíduo {np.sqrt(np.mean(f(s.x)**2))*.1:.2f}°"
        print(t)

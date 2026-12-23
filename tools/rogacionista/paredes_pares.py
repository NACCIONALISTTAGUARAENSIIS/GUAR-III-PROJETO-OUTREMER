# Casamento automático de uma parede entre pares de esferas (23/12/2026): retifica a parede no plano suposto, casa janelas de JL metros por correlação
# e guarda, para cada casamento, o rumo do ponto em cada esfera. Se o plano ou as poses estão errados, os dois raios não se encontram nele.
# Nada do GLB entra. leituras(O) → lista de (parede, eixo, plano suposto, esfera a, rumo a, esfera b, rumo b, correlação).
import sys,json,numpy as np,cv2,geo
F=geo.FF
PAR={'E0':('u',14.25,-28.5,-3.,.35,2.7,(10,12,13,15,16,43,45,47,48)),'W0':('u',-4.95,-27.,-3.,.35,2.7,(10,12,13,14,15,16,44,46,47)),
     'E1':('u',15.55,-29.,-1.,F+1.3,F+3.,(13,15,43,44,45,46,47,48)),'W1':('u',-7.15,-29.,-1.,F+1.3,F+3.,(13,10,12,43,44,45,46,47,48)),'S0':('v',-.45,-7.,14.,.35,2.7,(9,10,12,13,14,15,16)),'S1':('v',-.25,-6.5,15.,F+1.3,F+3.,(13,12,10,43,44,45,46,47,48))}
def leituras(O,pares=PAR,PM=50,JL=2.4,PASSO=.8,BUSCA=.7,CMIN=.72):
    K=json.load(open(f'{O}/rog/ordem_folha.json'));IM={};R=[]
    for nm,(ex,c,a0,a1,z0,z1,es) in pares.items():
        W,H=int((a1-a0)*PM),int((z1-z0)*PM);q=a0+(np.arange(W)+.5)/PM;Q,Z=np.meshgrid(q,z1-(np.arange(H)+.5)/PM);U,V=(np.full_like(Q,c),Q) if ex=='u' else (Q,np.full_like(Q,c));T={}
        for e in es:
            if e not in IM:IM[e]=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg',0)
            im=IM[e];h_,w_=im.shape;u,v,h,z=geo.pose(e);a,l=geo.nivel_para_foto(*geo.az_el_de(U,V,Z,u,v,h,z),*geo.inclinacao(e))
            t=cv2.remap(im,(((a+180)/360*w_)%w_).astype('f4'),((90-l)/180*h_).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP);t=cv2.GaussianBlur(t,(0,0),1.5).astype('f4');T[e]=(cv2.Sobel(t,cv2.CV_32F,1,0),np.abs((q-(v if ex=='u' else u))/(c-(u if ex=='u' else v))))
        n=int(JL*PM);b=int(BUSCA*PM)
        for i,ea in enumerate(es):
            for eb in es[i+1:]:
                A,ta=T[ea];B,tb=T[eb]
                for x in range(b,W-n-b,int(PASSO*PM)):
                    m=x+n//2
                    if ta[m]>1.9 or tb[m]>1.9 or A[:,x:x+n].std()<12:continue
                    r=cv2.matchTemplate(B[:,x-b:x+n+b],A[:,x:x+n],cv2.TM_CCOEFF_NORMED)[0];k=int(r.argmax())
                    if r[k]<CMIN or k in (0,len(r)-1):continue
                    fora=np.r_[r[:max(0,k-12)],r[k+13:]]
                    if len(fora) and fora.max()>r[k]-.12:continue
                    d=.5*(r[k-1]-r[k+1])/(r[k-1]-2*r[k]+r[k+1]);p=lambda e,s:float(geo.az_el_de(*((c,s) if ex=='u' else (s,c)),0,*geo.pose(e))[0])
                    R.append((nm,ex,c,ea,p(ea,q[m]),eb,p(eb,q[m]+(k-b+d)/PM),float(r[k]),q[m],(k-b+d)/PM))
    return R
if __name__=='__main__':
    R=leituras(sys.argv[1])
    from collections import defaultdict
    D=defaultdict(list)
    for r in R:D[(r[0],r[3],r[5])].append((round(float(r[8]),1),round(float(r[9]),2)))
    for k,v in sorted(D.items()):print(k,len(v),v[:9])

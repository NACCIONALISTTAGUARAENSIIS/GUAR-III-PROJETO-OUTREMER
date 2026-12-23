# A mesma peça de revestimento (imitação de pastilha, com desenho impresso que se repete) está nos pedestais do pátio e no banco da passagem oeste (23/12/2026). Uso: peca_revestimento.py O
# O período do desenho, dividido pela altura da câmera sobre o piso, sai só de ângulos. A peça é a mesma, logo a razão entre as duas áreas dá a altura da câmera de uma a partir da outra, sem supor o tamanho comercial.
# Método: retifica a face, tira o degradê e acha o deslocamento horizontal de maior correlação entre 0,14 e 0,24 alturas de câmera; o plano da face é posto pelo contato dela com o piso.
import sys,json,numpy as np,cv2,geo,os
O=sys.argv[1];K=json.load(open(f'{O}/rog/ordem_folha.json'));A=json.load(open(os.path.join(geo.DADOS,'ajuste_patio.json')))['pontos'];N=750  # amostras por altura de câmera
def face(e,pose,eixo,c,s0,s1,z0,z1):  # tudo em metros da pose; devolve a imagem com N amostras por altura de câmera
    u,v,h,z=pose;im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');H,W=im.shape[:2];q=z/N;s=np.arange(s0,s1,q);zz=np.arange(z1,z0,-q);X,Z=np.meshgrid(s,zz);U,V=(np.full_like(X,c),X) if eixo=='u' else (X,np.full_like(X,c))
    x,y=geo.foto_px(*geo.nivel_para_foto(*geo.az_el_de(U,V,Z,u,v,h,z),*geo.inclinacao(e)),W,H);return cv2.remap(im,(x%W).astype('f4'),y.astype('f4'),cv2.INTER_CUBIC)
def periodo(F,lo=.14,hi=.24):
    G=F.astype('f4').sum(2);G=cv2.GaussianBlur(G,(0,0),2.2)-cv2.GaussianBlur(G,(0,0),22);L=np.arange(int(lo*N),int(hi*N));r=[]
    for l in L:a,b=G[:,:-l],G[:,l:];a=a-a.mean();b=b-b.mean();r.append(float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum())))
    r=np.array(r);i=int(np.argmax(r));d=.5*(r[i-1]-r[i+1])/(r[i-1]-2*r[i]+r[i+1]) if 0<i<len(r)-1 else 0.;s=np.sort(r[np.abs(L-L[i])>12]);return (L[i]+d)/N,r[i],s[-1]
P0=[];P={14:(13.21,-1.69,82.8,1.811),16:(8.69,-2.46,260.2,1.825),12:(12.23,-11.63,261.8,1.903),13:(3.74,-13.70,85.4,1.799),15:(1.20,-2.34,259.1,1.800)};M,HP=.6965,.437
print('pátio (poses e pedestais de patio_conjunto.py)')
for e,c,ax,sg in ((14,'C5','v',1),(16,'C5','v',1),(16,'C5','u',-1),(12,'C4','v',1),(13,'C1','u',1),(13,'C4','u',-1),(15,'C5','u',-1),(15,'C6','v',1)):
    cu,cv_=A[c][:2];pl=(cu if ax=='u' else cv_)+sg*M;m=cv_ if ax=='u' else cu;p,r,s=periodo(face(e,P[e],ax,pl,m-M+.03,m+M-.03,.03,HP-.03));ok=r>.25 and r-s>.05;print(f'  {e} {c} face {ax}{"+" if sg>0 else "-"}: período {p:.4f} alturas (correlação {r:.2f}, segundo pico {s:.2f}){"" if ok else "  descartada"}');P0+=[p] if ok else []
print(f'  → {np.mean(P0):.4f} ± {np.std(P0)/max(1,len(P0)-1)**.5:.4f} ({len(P0)} faces)')
# banco da passagem oeste, esfera 22: a face é paralela a v; a distância sai do pé (contato com o tablado, z 0), lido por trecho
u,v,h,z=geo.pose(22);P1=[];print('banco da passagem oeste (22), câmera a',z,'m do tablado')
for s0,s1,yb in ((7.02,8.05,None),(8.8,9.9,None),(9.9,11.0,None),(11.,12.2,None)):
    best=None
    for d in np.arange(2.6,3.1,.005):  # o pé é a borda clara/azul: maior salto de cor na linha z = 0
        F=face(22,(u,v,h,z),'u',u-d,s0,s1,-.03,.03).astype(float).mean(1);g=np.abs(F[len(F)//2+4:len(F)//2+12].mean(0)-F[len(F)//2-12:len(F)//2-4].mean(0)).sum()
        if best is None or g>best[0]:best=(g,d)
    d=best[1];p,r,s=periodo(face(22,(u,v,h,z),'u',u-d,s0,s1,.05,.40));ok=r>.25 and r-s>.05;print(f'  v {s0} a {s1}: pé a {d:.3f} m; período {p:.4f} alturas = {p*z:.4f} m (correlação {r:.2f}, segundo pico {s:.2f}){"" if ok else "  descartado"}');P1+=[p*z] if ok else []
if P1:
    m=np.mean(P1);r=m/np.mean(P0);print(f'  → peça de {m:.4f} ± {np.std(P1)/max(1,len(P1)-1)**.5:.4f} m, se a 22 estiver a {z} m do tablado');print(f'câmera do pátio = {r/z:.4f} × (câmera da 22 sobre o tablado): com a 22 a {z}, {r:.3f} m; com o pátio a 1,825 (calhas_patio.py), a 22 fica a {1.825*z/r:.3f} m do tablado e a peça tem {1.825*np.mean(P0):.3f} m')

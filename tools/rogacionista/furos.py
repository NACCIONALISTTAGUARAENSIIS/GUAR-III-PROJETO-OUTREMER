# Furos do modelo: pontos em que a renderização do modelo vista da esfera mostra o fundo (céu do modelo) e a foto mostra coisa que não é céu. Lê ren{e}.jpg da auditoria e a foto equirretangular.
# Ignora |el| > 50° (zênite e nadir: tripé e borda do forro) e a costura em az ±180.
# Uso: furos.py O pasta_auditoria esferas saida_dir. Grava furos{e}.jpg (foto escurecida com os furos em magenta) e imprime a fração e os agrupamentos (az, el, tamanho).
import sys,json,numpy as np,cv2
from scipy import ndimage as ni
O,D,ES,SA=sys.argv[1],sys.argv[2],[int(x) for x in sys.argv[3].split(',')],sys.argv[4]
K=json.load(open(f'{O}/rog/ordem_folha.json'))
for e in ES:
    r=cv2.imread(f'{D}/ren{e}.jpg');H,W=r.shape[:2];ph=cv2.resize(cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg'),(W,H),interpolation=cv2.INTER_AREA)
    bg=(np.abs(r.astype(int)-np.array([235,205,170])).sum(-1)<25)
    b,g,rr=[ph[...,i].astype(int) for i in range(3)];br=(b+g+rr)/3;ceu=((br>205)&(b>rr+8))|(br>240)
    m=bg&~ceu;yy,xx=np.mgrid[0:H,0:W];elg=90-yy/H*180;azg=xx/W*360-180;m&=(np.abs(elg)<50)&(np.abs(azg)<176.5);m=ni.binary_opening(m,np.ones((5,5),bool));lab,n=ni.label(m);sz=ni.sum(m,lab,range(1,n+1))
    out=(ph*.45).astype(np.uint8);out[m]=(255,0,255);cv2.imwrite(f'{SA}/furos{e}.jpg',out,[cv2.IMWRITE_JPEG_QUALITY,82])
    cl=[]
    for i in np.argsort(-sz)[:6]:
        if sz[i]<300:break
        ys,xs=np.nonzero(lab==i+1);cl.append((round(float(xs.mean()/W*360-180),1),round(float(90-ys.mean()/H*180),1),int(sz[i])))
    print(e,'fração do panorama',round(float(m.mean())*100,2),'%','maiores (az, el, px):',cl)

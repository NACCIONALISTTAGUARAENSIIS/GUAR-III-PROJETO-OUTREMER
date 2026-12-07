# Mede a deformação: projeta cada foto até o ponto de uma vizinha e compara com a foto real.
import json,math,sys,numpy as np,cv2
sys.path.insert(0,sys.argv[2]);from comum import *
O=sys.argv[1];B=Base(O);modo=sys.argv[3];P=json.load(open(sys.argv[4])) if len(sys.argv)>4 else None
gr={};im={};de={}
def carr(k):
    if k not in im:
        im[k]=B.img(k,1024);gr[k]=cv2.resize(cv2.cvtColor(im[k],cv2.COLOR_BGR2GRAY),(512,256),interpolation=cv2.INTER_AREA);de[k]=B.dep(k,reg=(modo=='reg'))
pares=sorted({tuple(sorted((a,b))) for a in B.inv for b in B.inv[a]['links'] if b in B.inv});L=[]
for a,b in pares:
    carr(a);carr(b);pa,pb=B.pose(a,P),B.pose(b,P);bs=math.hypot(pa[0]-pb[0],pa[1]-pb[1])
    if bs>14:continue
    s1,m1=sintese(de[a],im[a],pa,pb);n1,c1=nota(s1,m1,gr[b]);s2,m2=sintese(de[b],im[b],pb,pa);n2,c2=nota(s2,m2,gr[a]);L.append((round((n1+n2)/2,3),round(bs,1),B.cat[a]['i'],B.cat[b]['i'],B.cat[a]['amb'][:10],B.cat[b]['amb'][:10]))
A=np.array([x[0] for x in L if x[0]==x[0]]);print(modo,'pares',len(A),'nota média',round(float(A.mean()),3),'mediana',round(float(np.median(A)),3),'p10',round(float(np.percentile(A,10)),3),'p90',round(float(np.percentile(A,90)),3));print('piores:',sorted(L)[:10]);json.dump(L,open(f'{B.R}/nota_{modo}.json','w'))

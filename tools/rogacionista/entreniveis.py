# Mede a altura entre níveis: projeta fotos do mezanino nas do térreo variando a altura e procura o máximo.
import json,math,sys,numpy as np,cv2
sys.path.insert(0,sys.argv[2]);from comum import *
O,_,PI=sys.argv[1:4];B=Base(O);P=json.load(open(PI));cv2.setNumThreads(2);W=512;H=256
k1=[k for k in B.inv if B.inv[k]['level'][1]==1];k0=[k for k in B.inv if B.inv[k]['level'][1]==0 and B.cat[k]['amb'] in('pátio','hall')];k1=[k for k in k1 if B.cat[k]['amb']=='mezanino']
ff=np.arange(2.4,4.61,.05);soma=np.zeros(len(ff));tab=[]
for a in k1:
    da=B.dep(a,reg=True);ima=B.img(a,1024)
    for b in k0:
        pa=(P[a]['x'],P[a]['y'],0.,P[a]['h']);pb=(P[b]['x'],P[b]['y'],0.,P[b]['h']);gb=cv2.cvtColor(B.img(b,W),cv2.COLOR_BGR2GRAY)
        if math.hypot(pa[0]-pb[0],pa[1]-pb[1])>26:continue
        ns=[]
        for f in ff:
            s,m=sintese(da,ima,(pa[0],pa[1],f,pa[3]),pb,W);n,c=nota(s,m,gb);ns.append(n if n==n else -1)
        ns=np.array(ns);tab.append((round(float(ff[ns.argmax()]),2),round(float(ns.max()),3),round(float(ns.max()-np.median(ns)),3),B.cat[a]['i'],B.cat[b]['i']));soma+=ns
tab.sort(key=lambda t:-t[2]);print('pares testados',len(tab));print('(altura, nota, destaque, mezanino, térreo):');[print(' ',t) for t in tab[:14]]
bo=[t for t in tab if t[2]>=.03];print('com destaque ≥0,03:',len(bo),'; mediana',round(float(np.median([t[0] for t in bo])),2) if bo else '','; p25-p75',np.percentile([t[0] for t in bo],[25,75]).round(2) if bo else '');print('soma de todos: máximo em',round(float(ff[soma.argmax()]),2));print('curva:',[(round(float(f),2),round(float(s/len(tab)),3)) for f,s in zip(ff[::6],soma[::6])])

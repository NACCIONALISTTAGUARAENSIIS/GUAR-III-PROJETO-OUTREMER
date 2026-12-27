# Pátio coberto: poses das esferas 35, 36 e 37 e distância entre as paredes, num ajuste só (27/12/2026). Uso: patio_coberto_conjunto.py
# As linhas horizontais longas de cada parede prendem o rumo e a distância: numa parede reta tan(elevação) = A·cos(azimute − normal), com A = (z da linha − z da câmera)/distância
# (LIN: A do rodapé, do topo do azulejo e do topo da parede sul, por varredura). Os cantos verticais e os pés dos ventiladores prendem o u. Todos vistos por duas ou três das câmeras.
# TAT: cantos internos do xadrez de tatame (fileira a partir do oeste, coluna a partir do norte), em subpixel; placas todas iguais, tamanho livre.
# Cada câmera tem ainda um desnível livre (a, b), em graus: elevação lida = verdadeira + a·cos(az) + b·sen(az), que gira a normal aparente de cada linha por c/A.
import numpy as np,geo
from scipy.optimize import least_squares
P0={35:(10.10,50.70,75.75,1.75),36:(-4.20,49.85,83.75,1.75),37:(-11.10,49.06,265.25,1.75)};ES=(35,36,37)  # poses antes do ajuste
LIN=[(35,'N','piso',-.735),(35,'S','piso',-.839),(36,'N','piso',-1.163),(36,'S','piso',-.607),(35,'N','azul',-.159),(36,'N','azul',-.248),(37,'N','azul',-.469),(36,'S','azul',-.128),(37,'S','azul',-.093),
     (36,'S','topo',.335),(37,'S','topo',.2675)]
# Fora de LIN: azulejo (−0,222) e topo (0,373) da parede sul na 35. A 36 e a 37 dão 1,47 e 2,91 m; a 35 lê 1,37 e 2,70: a faixa sul da panorâmica desce de 1 grau no chão a 3,5 no topo, enquanto o norte, o chão e os tatames dela fecham (emenda da foto, não câmera girada).
# (0,470, usado como topo na primeira versão, é o travessão do meio da grade; em NOR ele fica, porque ali só conta a direção da parede.)
NOR=[(35,'N',-.735,.25),(35,'N',-.159,1.5),(35,'S',-.839,-.25),(35,'S',-.222,-1.5),(35,'S',.47,1.25),(36,'N',-1.163,.25),(36,'N',-.248,.5),(36,'S',-.607,.5),(36,'S',-.128,-.5),(36,'S',.335,1.),(37,'N',-.469,0.),(37,'S',-.093,0.),(37,'S',.2675,-.1)]  # (…, A da linha, normal lida menos a da pose de antes, graus)
TAT={36:[(1,1,-41.07,-67.91),(1,2,40.05,-67.69),(1,3,68.11,-49.49),(2,1,-18.3,-48.78),(2,2,17.2,-48.85),(2,3,43.26,-40.94),(3,1,-11.7,-35.6),(3,2,10.33,-35.71),(3,3,29.87,-32.27),(4,1,-8.64,-27.3),(4,2,7.78,-27.49),(4,3,22.43,-25.95),(5,1,-6.93,-22.18),(5,2,5.66,-22.26),(5,3,17.87,-21.34),(6,1,-5.6,-18.55),(6,2,4.43,-18.49),(6,3,14.88,-18.02),(7,1,-4.81,-15.64),(7,2,3.98,-15.84),(7,3,12.44,-15.56),(8,1,-4.13,-13.66),(8,2,3.54,-13.9),(8,3,10.79,-13.62),(9,1,-3.71,-12.24),(9,2,2.89,-12.09)],35:[(5,2,-170.97,-9.66),(6,2,-170.74,-10.66),(8,1,-162.81,-13.07),(8,2,-170.17,-13.42),(9,1,-161.14,-15.03),(9,2,-169.68,-15.48),(10,1,-159.14,-17.3),(10,2,-169.04,-18.15),(10,3,-179.09,-18.09),(11,1,-156.26,-20.72),(11,2,-168.64,-21.74),(11,3,179.33,-22.0)]}
# peça: (grupo, parede, afastamento em m ou 'p' (frente do pilarete), {esfera: (azimute, elevação ou None[, desvio em graus])}); azimute e elevação nivelados
F='pilarete';V='ventilador'
PT={
 'pil N −5, frente O':(F,'N','p',{37:(171.94,None),36:(-128.57,None),35:(-165.16,None)}),
 'pil N 0, frente O':(F,'N','p',{36:(-21.36,None),35:(-161.33,None)}),
 'pil N 4, frente O':(F,'N','p',{36:(-9.95,None),35:(-152.9,None)}),
 'pil N 9, frente O':(F,'N','p',{36:(-6.58,None),35:(-110.1,None)}),
 'pil S −9, frente L':(F,'S','p',{37:(-125.9,None),36:(146.2,None)}),
 'pil S −6, frente O':(F,'S','p',{37:(-147.1,None),36:(118.8,None)}),
 'pil S −3, frente O':(F,'S','p',{37:(-158.1,None),36:(62.75,None),35:(177.6,None)}),
 'pil S 0, frente O':(F,'S','p',{36:(31.75,None),35:(174.5,None)}),
 'pil S 3, frente O':(F,'S','p',{36:(20.8,None),35:(168.2,None)}),
 'pil S 7, frente O':(F,'S','p',{36:(15.05,None),35:(156.3,None)}),
 'pil S 10, frente O':(F,'S','p',{36:(11.5,None),35:(113.,None)}),
 'cano S':('cano','S',.05,{37:(-156.06,None),36:(75.97,None),35:(178.13,None)}),
 'cabo do alarme S':('cano','S',.01,{37:(-153.1,None),36:(90.92,None),35:(178.4,None)}),
 'nicho pequeno, L alto':('nicho','N',0,{37:(159.72,15.42),36:(-161.28,8.22)}),
 'nicho longo, O alto':('nicho','N',0,{37:(164.08,12.22),36:(-157.36,10.17)}),
 'nicho longo, O baixo':('nicho','N',0,{37:(164.08,4.08),36:(-157.36,3.44)}),
 'divisória, ponta N':('divisória','N',0,{37:(168.75,None),36:(-142.,None)}),
 'ventilador −8':(V,'N',.05,{37:(164.67,14.78),36:(-157.,12.78),35:(-165.73,3.33)}),
 'ventilador 1':(V,'N',.05,{36:(-15.02,7.57),35:(-157.4,6.2)}),
 'ventilador 6':(V,'N',.05,{36:(-8.71,4.35),35:(-139.5,12.1)}),
}
# Escala (27/12/2026): a altura das câmeras (igual nas três) é incógnita. Duas pistas independentes a prendem, cada uma podendo ficar de fora:
# GIN: a parede norte do pátio é a parede sul do ginásio; os pilaretes são os pilares dele, com eixos medidos por dentro (esferas 29 e 30). OESTE: a mureta e a grade da parede oeste têm a altura lida do corredor (esfera 38, câmera a 1,865 m) e a distância medida na 37.
GIN={'pil N −5, frente O':-4.62,'pil N 0, frente O':.27,'pil N 4, frente O':5.21,'pil N 9, frente O':10.15};MEIA=.143  # meia largura do pilarete
OESTE=[('mureta',1.71,1.813,-14.575),('barra',2.277,2.447,-14.575),('quadro, baixo',2.57,2.76,-14.575),('quadro, topo',2.62,2.823,-14.575)];LO=3.475  # (linha, z lido na 37 com a câmera a 1,75 m do piso e 3,475 m da parede, z lido na 38, plano)
NM=list(PT);SG=.2;VN=48.45;UO=-14.575;HA=1.865  # HA: altura adotada, a das esferas 25 a 28, 32 e 38 do corredor vizinho (ajuste_passagem_oeste.py, 1,876 ± 0,016)
# tudo em vetores: o resíduo de cada ângulo é uma linha
QE=[];QG=[];QW=[]
for i,n in enumerate(NM):
    g,w,af,ob=PT[n]
    for e,(az,el) in ob.items():QE.append((ES.index(e),i,w=='N',af=='p',0. if af=='p' else af,az,np.nan if el is None else el));QG.append((g,n,e))
QE=np.array(QE,float);TT=np.array([(ES.index(e),i,j,az,el) for e in TAT for i,j,az,el in TAT[e]],float);NP_=len(NM);B=25  # B: incógnitas antes das peças
def ang(c,x,U,V,Z):
    p=x[:18].reshape(3,6)[c];d0,d1=U-p[:,0],V-p[:,1];A=np.degrees(np.arctan2(d1,d0))+geo.AX-p[:,2];T=(Z-x[18]-p[:,3])/np.hypot(d0,d1);a=np.radians(A)
    return A+T*(p[:,4]*np.sin(a)-p[:,5]*np.cos(a)),np.degrees(np.arctan(T))+p[:,4]*np.cos(a)+p[:,5]*np.sin(a)
def gira(d):return (d+180)%360-180
N0={(e,w):float(geo.az_el_de(P0[e][0]-(w=='O'),P0[e][1]+(-1 if w=='N' else 1 if w=='S' else 0),1.75,*P0[e])[0]) for e in ES for w in 'NSO'}
def res(x,fora=(),det=False):
    "x: (u, v, rumo, dz, a, b) por câmera; altura comum; parede S, saliência dos pilaretes N e S, azulejo, topo da parede S; (livre); peças (u, z); canto do tatame (u, v), passo, giro"
    h,VS,pn,ps,za,zt=x[18:24];c=x[:18].reshape(3,6);r=[];D=[];g0,g1,gp,gr=x[-4:]
    def dl(i,n):return np.radians(c[i,4]*np.cos(n)+c[i,5]*np.sin(n))
    if 'linhas' not in fora:
        for e,w,l,A in LIN:
            i=ES.index(e);n=np.radians(N0[e,w]);d=(c[i,1]-VN) if w=='N' else (VS-c[i,1]);z={'piso':0.,'azul':za,'topo':zt}[l];m=(z-h-c[i,3])/d+dl(i,n)*(1+A*A);r.append((m-A)/(.012*max(abs(A),.25)));D.append((f'{l} {w}',e,'d',(m-A)*d/max(abs(A),.05)*np.sign(A)))
    for e,w,A,q in NOR:
        i=ES.index(e);n=np.radians(N0[e,w]);r.append((c[i,2]-P0[e][2]+q-(-c[i,4]*np.sin(n)+c[i,5]*np.cos(n))/A)*abs(A)/.12)
    if 'oeste' not in fora:
        for l,z37,z38,u0 in OESTE:
            A=(z37-1.75)/LO;n=np.radians(N0[37,'O']);d=c[2,0]-u0;m=(z38-h-c[2,3])/d+dl(2,n)*(1+A*A);r.append((m-A)*d/.03);D.append((l+' O',37,'z',(m-A)*d))
    X=x[B:B+2*NP_].reshape(-1,2);r+=list((X[:,1]-2.)/50.)
    if 'ginasio' not in fora:
        for n,u in GIN.items():
            q=X[NM.index(n),0]+MEIA-u;r.append(q/.08);D.append((n+' × ginásio',0,'u',q))
    k=np.array([not(g in fora or n in fora or e in fora) for g,n,e in QG]);Q=QE[k];i=Q[:,1].astype(int);ci=Q[:,0].astype(int);Nn=Q[:,2]>0;a=np.where(Q[:,3]>0,np.where(Nn,pn,ps),Q[:,4])
    A,E=ang(ci,x,X[i,0],np.where(Nn,VN+a,VS-a),X[i,1]);da=gira(A-Q[:,5]);t=~np.isnan(Q[:,6]);de=(E-Q[:,6])[t];r+=list(da/SG)+list(de/SG)
    G=[g for g,y in zip(QG,k) if y];D+=[(G[j][1],G[j][2],'az',da[j]) for j in range(len(G))]+[(G[j][1],G[j][2],'el',y) for j,y in zip(np.where(t)[0],de)]
    if 'tatame' not in fora:
        q,y=gp*TT[:,1],gp*TT[:,2];A,E=ang(TT[:,0].astype(int),x,g0+q*np.cos(gr)-y*np.sin(gr),g1+q*np.sin(gr)+y*np.cos(gr),np.full(len(q),.02));da=gira(A-TT[:,3])*np.cos(np.radians(TT[:,4]));de=E-TT[:,4];r+=list(da/SG/1.5)+list(de/SG/1.5);D+=[('tatame %d,%d'%(w[1],w[2]),ES[int(w[0])],'az',o) for w,o in zip(TT,da)]+[('tatame %d,%d'%(w[1],w[2]),ES[int(w[0])],'el',o) for w,o in zip(TT,de)]
    r+=[(pn-.16)/.03,(ps-.12)/.03,x[24]]+list(c[:,3]/.03)+list(c[:,4]/.4)+list(c[:,5]/.4)+[gr/.05,(g0+4.8)/9.,(g1-48.6)/9.]
    if 'ginasio' in fora and 'oeste' in fora:r.append((h-1.75)/.001)   # sem pista de escala: a altura suposta antes
    if 'ginasio' in fora:r.append((c[2,0]-UO-LO*h/1.75)/.05)            # sem o ginásio, o u vem da distância da 37 à parede oeste
    if 'adotado' in fora:r+=[(h-HA)/.0005]+list(c[:,3]/.0005)  # altura comum, exata
    return D if det else np.array(r)
def x0(h=1.75):
    s=h/1.75;x=[]
    for e in ES:u,v,q,_=P0[e];x+=[UO+(u-UO)*s,VN+(v-VN)*s,q,0.,0.,0.]
    x+=[h,VN+4.4*s,.16,.12,1.4*s,2.72*s,0.]
    for n in NM:
        g,w,af,ob=PT[n];e=36 if 36 in ob else 37;az,el=ob[e];q=np.asarray(geo.direcao(np.array([az]),np.array([el or 0.]),P0[e][2])).reshape(-1,3)[0];t=((VN if w=='N' else 52.85)-P0[e][1])/q[1];x+=[UO+(P0[e][0]+t*q[0]-UO)*s,(1.75+t*q[2])*s if el is not None else 2.]
    return np.array(x+[UO+(-4.8-UO)*s,VN+.13*s,.93*s,0.],float)
def roda(a):
    nome,fora=a;s=min((least_squares(res,x0(h),args=(fora,),loss='soft_l1',x_scale='jac',max_nfev=400) for h in ((1.75,1.87) if 'adotado' not in fora else (HA,))),key=lambda s:s.cost);x=s.x;c=x[:18].reshape(3,6)
    return nome,s,'%-22s custo %5.1f altura %.3f '%(nome,s.cost,x[18])+'  '.join('%d: %.2f; %.2f; %.2f; %.2f [%+.1f %+.1f]'%(e,c[i,0],c[i,1],c[i,2],x[18]+c[i,3],c[i,4],c[i,5]) for i,e in enumerate(ES))+' | parede S %.2f azulejo %.2f topo %.2f pilaretes %.2f/%.2f | tatame u %.2f v %.2f passo %.3f'%(x[19],x[22],x[23],x[20],x[21],*x[-4:-1])
if __name__=='__main__':
    from multiprocessing import Pool
    C=[('tudo',()),('adotado',('adotado',))]+[('sem '+g,(g,)) for g in ('ginasio','oeste','linhas','pilarete','cano','nicho','ventilador','tatame')]+[('sem as duas de escala',('ginasio','oeste'))]
    with Pool(2) as q:R=q.map(roda,C,chunksize=1)
    print('antes:',P0,'parede S 52.80');_,s,t=R[0];print(t);print(R[1][2]);x=R[1][1].x;D=res(x,(),True);J=s.jac;Co=np.sqrt(np.diag(np.linalg.pinv(J.T@J)))
    print('  erro formal: altura %.3f; (u, v, rumo, dz, a, b):'%Co[18],np.round(Co[:18],2).reshape(3,6).tolist())
    print('  daqui em diante, o adotado. Escala:',[(d[0],round(float(d[3]),3)) for d in D if d[2] in 'uz'])
    print('  restos acima de 0,25 grau ou 6 cm:',[(d[0],d[1],d[2],round(float(d[3]),2)) for d in D if d[2] not in 'uz' and abs(d[3])>(.06 if d[2]=='d' else .25)])
    X=x[B:B+2*NP_].reshape(-1,2);print('  peças:',{n:(round(float(X[i,0]),2),)+((round(float(X[i,1]),2),) if any(o[1] is not None for o in PT[n][3].values()) else ()) for i,n in enumerate(NM)})
    for _,_,t in R[2:]:print(t)

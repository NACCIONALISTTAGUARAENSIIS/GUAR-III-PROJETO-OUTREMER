# Lado e altura dos pedestais, diâmetro das colunas vermelhas e altura da câmera, num ajuste só (23/12/2026). Uso: pedestais_conjunto.py [z fixo]
# Por quê: a altura de 1,75 m do tripé foi "provada" com pedestais de 1,70 m de lado (altura_por_pedestal.py, base_pedestal.py), valor que não tinha sido medido. O rumo das quinas não depende da
# altura da câmera; a distância até elas depende só da posição da esfera e da coluna (rumos de 12 fotos). Então a largura angular dá o lado, e a depressão da base, a altura da câmera.
# Incógnitas: meio lado, altura do pedestal e raio da coluna, comuns; por esfera, u, v, rumo (com o ajuste do pátio como valor de partida: ±0,15 m e ±0,7°) e altura da câmera (livre).
# Leituras: quinas a olho em recortes ampliados, ±0,12°. A C3 tem pedestal diferente dos outros (menor) e fica fora. Escala: a do ajuste do pátio; se ela mudar, tudo muda na mesma proporção.
import sys,json,os,numpy as np,geo
from scipy.optimize import least_squares
C=json.load(open(os.path.join(geo.DADOS,'ajuste_patio.json')))['pontos'];ZF=float(sys.argv[1]) if len(sys.argv)>1 else None
def R(e,c,a0,a1,e0,e1,W,H,x0,b,t,k):  # leituras em pixels da folha de recortes (escala 1,616) → az, el
    f=lambda x,y:(a0+((x-x0)*1.616)/W*(a1-a0),e1-(y*1.616)/H*(e1-e0));return [(e,c,'b',q,f(*p)) for q,p in b.items()]+[(e,c,'t',q,f(*p)) for q,p in t.items()]+[(e,c,'k',s,f(x,k[2])) for s,x in ((-1,k[0]),(1,k[1]))]
# quina: (sinal em u, sinal em v)
L=R(14,'C5',-135,-92,-38,-8,800,558,0,{0:(101,206),1:(333,252)},{0:(99,147),1:(337,184),2:(390,110)},(208,303,50))
L+=R(16,'C5',116,156,-36,-8,800,560,500,{0:(580,187),1:(741,265),2:(914,186)},{0:(582,118),1:(744,187),2:(914,127)},(697,799,50))
L+=R(12,'C4',62,102,-38,-10,800,560,1000,{0:(1073,229),1:(1370,262)},{0:(1073,157),1:(1371,180),2:(1370,90)},(1185,1301,50))
L+=R(13,'C1',-186,-152,-26,-4,800,517,0,{1:(184,184),2:(353,175)},{0:(157,100),1:(181,126),2:(352,121)},(216,284,40))
L+=R(13,'C4',-30,0,-24,-4,800,533,500,{0:(652,150)},{0:(652,92)},(719,790,40))
p6=lambda x,y:(22+30*x/1000,2-30*y/1000);p5=lambda x,y:(157+23*x/1000,2-20*y/868)
L+=[(15,'C6','b',0,p6(240,632)),(15,'C6','t',0,p6(240,500)),(15,'C6','b',2,p6(915,662)),(15,'C6','t',2,p6(912,515)),(15,'C5','b',0,p5(215,535)),(15,'C5','b',1,p5(562,552)),(15,'C5','t',0,p5(220,437)),(15,'C5','t',1,p5(545,447)),(15,'C5','k',-1,p5(362,200)),(15,'C5','k',1,p5(499,200))]
# mezanino: recortes de 640 × 480
def Q(e,c,a0,a1,e0,e1,x0,y0,b,t,k):
    f=lambda x,y:(a0+(x-x0)/640*(a1-a0),e1-(y-y0)/480*(e1-e0));return [(e,c,'b',q,f(*p)) for q,p in b.items()]+[(e,c,'t',q,f(*p)) for q,p in t.items()]+[(e,c,'k',s_,f(x,k[2])) for s_,x in ((-1,k[0]),(1,k[1]))]
L+=Q(47,'C1',145,164,-28,-14,1280,0,{0:(1456,243),1:(1636,278)},{0:(1453,188),1:(1636,221)},(1547,1627,60))
L+=Q(47,'C4',-154,-134,-27,-12,0,480,{1:(290,793),2:(441,766)},{0:(211,700),1:(290,742),2:(444,715)},(287,362,560))
L+=Q(45,'C4',-20,4,-25,-7,640,480,{0:(912,749),1:(1042,752)},{0:(912,708),1:(1042,710),2:(1050,686)},(956,1009,600))
L+=Q(43,'C1',6,26,-38,-23,0,0,{1:(225,322)},{0:(163,122)},(266,391,100))
def niv(e,a,el):x,y=geo.foto_para_nivel(np.array([a],float),np.array([el],float),*geo.inclinacao(e));return float(x[0]),float(y[0])
L=[(e,c,t,q)+niv(e,*p) for e,c,t,q,p in L];ES=sorted({l[0] for l in L});P0={e:geo.pose(e) for e in ES}
# as três quinas visíveis, da esquerda para a direita (rumo crescente), saem da geometria: a mais próxima no meio e as vizinhas dela
def quinas(u,v,c,m):
    Q=[(c[0]+a*m,c[1]+b*m) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))];d=[np.hypot(x-u,y-v) for x,y in Q];i=int(np.argmin(d));T=[Q[(i-1)%4],Q[i],Q[(i+1)%4]];b=[np.arctan2(y-v,x-u) for x,y in T]
    return T if np.angle(np.exp(1j*(b[2]-b[0])))>0 else T[::-1]
def res(x,rot=False):
    m,ht,r=x[:3];out=[];o=[]
    for i,e in enumerate(ES):
        u,v,h,z=x[3+4*i:7+4*i];z=(ZF or z) if e<40 else z;U,V,H,_=P0[e];out+=[(u-U)/.15,(v-V)/.15,(h-H)/.7]
        for e_,c,t,q,az,el in L:
            if e_!=e:continue
            c_=C[c][:2]
            if t=='k':
                d=np.hypot(c_[0]-u,c_[1]-v);B=np.degrees(np.arctan2(c_[1]-v,c_[0]-u)+q*np.arcsin(r/d))+geo.AX-h;rr=[((az-B+180)%360-180)]
            else:
                X=quinas(u,v,c_,m)[q];B=np.degrees(np.arctan2(X[1]-v,X[0]-u))+geo.AX-h;rr=[((az-B+180)%360-180),el-np.degrees(np.arctan2((ht if t=='t' else 0.)-z,np.hypot(X[0]-u,X[1]-v)))]
            out+=[k/.12 for k in rr];o.append((e,c,t,q,[round(float(k),2) for k in rr]))
    return o if rot else np.array(out)
if __name__=='__main__':
    x0=[.7,.4,.3]
    for e in ES:x0+=[*P0[e][:3],1.8 if e<40 else 5.2]
    s=least_squares(res,x0,loss='soft_l1',x_scale=np.maximum(np.abs(x0)*.01,.01));Cv=np.linalg.pinv(s.jac.T@s.jac);k=np.sqrt(2*s.cost/max(1,len(s.fun)-len(x0)));sd=np.sqrt(np.diag(Cv))*max(1,k)
    print(f'lado {2*s.x[0]:.3f} ± {2*sd[0]:.3f} m; altura {s.x[1]:.3f} ± {sd[1]:.3f}; diâmetro da coluna {2*s.x[2]:.3f} ± {2*sd[2]:.3f}; custo {s.cost:.1f}, {len(s.fun)} equações')
    for i,e in enumerate(ES):
        q=s.x[3+4*i:7+4*i];d=q[:3]-np.array(P0[e][:3]);print(f'  {e}: u {q[0]:.2f} ({d[0]:+.2f}) v {q[1]:.2f} ({d[1]:+.2f}) rumo {q[2]:.1f} ({d[2]:+.1f}) câmera {q[3]:.3f} ± {sd[6+4*i]:.3f}')
    T=[s.x[6+4*i] for i,e in enumerate(ES) if e in (13,14,15,16)];M=[s.x[6+4*i] for i,e in enumerate(ES) if e in (45,47)];print(f'câmera do térreo (13 a 16) {np.mean(T):.3f}; do mezanino (45 e 47) {np.mean(M):.3f}; piso a piso com o mesmo tripé: {np.mean(M)-np.mean(T):.3f} (geo.FF {geo.FF})')
    r=res(s.x,True);print('resíduo rms (graus): %.2f'%np.sqrt(np.mean([k**2 for l in r for k in l[4]])));print('  maiores:',sorted(r,key=lambda l:-max(map(abs,l[4])))[:6])

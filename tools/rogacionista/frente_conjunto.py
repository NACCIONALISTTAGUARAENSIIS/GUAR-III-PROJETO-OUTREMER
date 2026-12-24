# Ajuste único das poses da frente do colégio: esferas 0 a 8, pelo chão, com a 9 e a 10 fixas no quadro do pátio (24/12/2026). Uso: frente_conjunto.py
# Junta as leituras de hall_conjunto.py (1, 3, 6, 7, 8, 9 e 10) e de pose_esfera4.py (2, 4 e 5) com as que faltavam: cantos de lajota comuns às esferas 1, 2 e 3 e a zebra
# pintada na rua, comum à 0, à 1 e à 3. Tudo é ponto de chão lido na planta retificada em z 0 com a pose ANTIGA da esfera (P0); o ajuste gira, desloca e escala cada planta
# (a escala é a altura da câmera sobre aquele chão). Sombra não entra: muda com a hora. Os resíduos saem em metros.
# 24/12/2026, segunda versão: a primeira tratava a zebra da rua como se estivesse no nível do hall, e punha a 0 uns 0,9 m perto demais (as colunas do portão ficavam 5 a 7% mais
# abertas que na foto). Agora o nível da rua é uma incógnita (dz, abaixo do piso do hall) e entram, para a 0, os azimutes das bordas das colunas do portão, com o u lido pelas esferas
# 2, 3 e 6, e a base dos muretes no plano deles.
import numpy as np,geo,hall_conjunto as H
from scipy.optimize import least_squares
P0=dict(H.P0);P0.update({0:(7.5,-56.1,167.8,2.8),2:(4.7,-43.25,87.3,1.8),4:(-5.,-42.4,267.,1.8),5:(-16.74,-42.03,84.19,1.75)})
OBS={k:dict(v) for k,v in H.OBS.items()}
A=lambda x,y:(3.2+x/170,-45.6+y/170)   # recorte u 3,2 a 8,6 e v -45,6 a -42 a 170 px/m
R=lambda x,y:(1+x/80,-52.5+y/80)       # recorte u 1 a 14 e v -52,5 a -45,5 a 80 px/m
for n,a,b,c in (('laj_A',(470,301),(512,292),(481,267)),('laj_B',(699,301),(730,292),(702,267)),('laj_D',(470,452),(512,440),(481,414)),('laj_E',(547,530),(584,525),(554,488)),
    ('laj_F',(623,149),(658,146),(629,120)),('laj_G',(774,376),(805,366),(775,340)),('laj_H',(316,376),(365,365),(331,340)),('capacho_NE',(137,367),(202,351),(155,324)),
    ('capacho_SE',(137,534),(205,517),(158,491)),('quina_portaria',(391,533),(442,516),(406,490))):OBS[n]={1:A(*a),2:A(*b),3:A(*c)}
OBS['faixa_N'][2]=A(752-22,189);OBS['soleira'][2]=(None,A(0,73)[1])
for n,z,u,t in (('zebra_B3',(401,298),(313,325),(322,333)),('zebra_C3',(672,310),(597,327),(594,335)),('zebra_C1',(592,155),(515,187),(515,203)),('zebra_D4',(896,372),(831,390),(814,393)),
    ('zebra_D1',(799,190),(729,216),(721,230))):OBS[n]={0:R(*z),1:R(*u),3:R(*t)}
OBS.update({'capacho_NO':{2:(3.73,-43.53),4:(2.5,-42.55)},'capacho_fora':{2:(3.50,-42.52),4:(2.25,-41.67)},'poste_C':{2:(.55,-45.1),4:(-.75,-44.38)},
 'portaozinho_N':{2:(-5.98,-44.15),4:(-7.12,-43.47),5:(-6.65,-43.9)},'portaozinho_S':{2:(-5.98,-43.03),4:(-7.12,-42.38),5:(-6.62,-42.8)},'poste_A':{4:(-7.15,-44.45),5:(-7.25,-45.12)},
 'poste_10':{4:(-10.4,-44.7),5:(-9.85,-45.15)}})
OBS['capacho_SE'][4]=(3.15,-41.78)
for k,(a,b) in enumerate(zip([(-14.2,-40.33),(-12.88,-40.32),(-11.75,-40.30),(-10.59,-40.27),(-9.29,-40.25),(-8.12,-40.2)],[(-14.02,-40.47),(-12.73,-40.46),(-11.57,-40.46),(-10.35,-40.47),(-9.04,-40.47),(-7.8,-40.46)])):OBS['banco_%d'%k]={4:a,5:b}
COL0=[(12.31,-21.26),(12.12,-20.79),(11.14,-16.95),(6.98,4.03),(5.64,10.34),(3.74,20.08),(3.55,21.20)]  # (u da borda, azimute nivelado na 0)
BAS0=[(-20.79,-12.71),(-16.95,-13.05),(10.34,-14.24),(20.08,-13.53)];VMU=-45.91                    # (azimute, elevação) da base dos muretes; plano da face de fora
_di=lambda a,e,h:np.asarray(geo.direcao(np.array([a],float),np.array([e],float),h)).reshape(-1,3)[0]
def colunas0(u,v,h,c):
    "resíduos em metros da pose da 0 contra as colunas (em u) e as bases dos muretes (em v)"
    r=[]
    for U,a in COL0:d=_di(a,0.,h);r.append(u+d[0]/d[1]*(VMU-v)-U)
    b=[]
    for a,e in BAS0:d=_di(a,e,h);b.append(v+d[1]*c/-d[2]-VMU)
    return np.array(r),np.array(b)
POSTES={'m1':((33.53,34.4),(148.4,150.9)),'m2':((44.8,45.7),(107.5,111.6)),'m3':((53.47,54.1),(40.3,44.1)),'m4':((60.,60.7),(19.3,20.9)),'m5':((65.1,65.56),(11.9,12.9))}
# montantes da cerca da varanda, de leste para oeste: azimutes das bordas na 0 (face norte, v -45,87) e na 4 (face sul, v -45,77); a 4 vê também a quina da coluna do hall (u 3,55) em 160,9
def postes(p0,p4):
    "u de cada montante pela 0 e pela 4, e o da quina da coluna do hall pela 4"
    U=lambda p,a,v:(lambda d:p[0]+d[0]/d[1]*(v-p[1]))(_di(a,0.,p[2]))
    return np.array([[(U(p0,a,-45.87)+U(p0,b,-45.87))/2,(U(p4,c,-45.77)+U(p4,d,-45.77))/2] for (a,b),(c,d) in POSTES.values()]),U(p4,160.9,-45.82)
LIV=[0,1,2,3,4,5,6,7,8];FIX=[9,10];SESC={0:.06}  # folga da escala: 3% (altura de tripé), 6% na 0, que está na rua, noutro nível
def aj(OBS=OBS,livre=LIV,presa=0,rua=True,col=True,dado={}):
    nE=len(livre)
    def desc(x):
        T={e:(0,0,0,1.) for e in FIX};T.update(dado)
        for i,e in enumerate(livre):T[e]=(x[4*i],x[4*i+1],x[4*i+2],1+x[4*i+3])
        return T
    def pt(e,p,T,dz=0.):
        u0,v0=P0[e][:2];a,b,t,s=T[e];x0=u0 if p[0] is None else p[0];y0=v0 if p[1] is None else p[1];c,q=np.cos(t),np.sin(t);k=s+dz/P0[e][3] if e in P0 else s;X,Y=(x0-u0)*k,(y0-v0)*k;return u0+a+c*X-q*Y,v0+b+q*X+c*Y
    def res(x,det=False):
        T=desc(x);r=[];D=[]
        for n,o_ in OBS.items():
            for j in (0,1):
                o={e:p for e,p in o_.items() if p[j] is not None and e in T}
                if len(o)<2:continue
                q={e:pt(e,p,T,x[-1] if n.startswith('zebra') else 0.)[j] for e,p in o.items()};d={e:1/(.02+.012*np.hypot((p[0] or 0)-P0[e][0],(p[1] if p[1] is not None else -38)-P0[e][1])) for e,p in o.items()}
                m=sum(q[e]*d[e]**2 for e in q)/sum(d[e]**2 for e in q)
                for e in q:r.append((q[e]-m)*d[e]);D.append((n,'uv'[j],e,q[e]-m,m))
        r+=[x[4*i+3]/(1e-4 if presa==1 or presa==2 and e not in (0,1) else SESC.get(e,.03)) for i,e in enumerate(livre)]+[x[4*i+2]/np.radians(3. if e in (4,5) else 1.) for i,e in enumerate(livre)]
        b=[m for n,j,e,d,m in D if j=='v' and n.startswith('banco')]
        if b:r+=list((np.array(b[::2])-np.mean(b))/.03)   # pés do banco comprido em linha com a parede
        r.append((x[-1]-(.15 if rua else 0.))/(.10 if rua else 1e-4))
        if col and 0 in livre:
            a,b_,t,k=T[0];u0,v0,h0,c0=P0[0];g=colunas0(u0+a,v0+b_,h0+np.degrees(t),c0*k);r+=list(g[0]/.06)+list(g[1]/.10)
            if 4 in livre:
                q_=[(P0[e][0]+T[e][0],P0[e][1]+T[e][1],P0[e][2]+np.degrees(T[e][2])) for e in (0,4)];m,k_=postes(*q_);r+=list((m[:,0]-m[:,1])/.10)+[(k_-3.55)/.08]
        return D if det else np.array(r)
    s=least_squares(res,np.zeros(4*nE+1),loss='soft_l1');return s,desc(s.x),res(s.x,True),np.sqrt(np.diag(np.linalg.pinv(s.jac.T@s.jac)))
def linhas(T,dp,livre):
    for i,e in enumerate(livre):
        a,b,t,sc=T[e];u,v,h,c=P0[e];yield e,u+a,v+b,h+np.degrees(t),c*sc,a,b,dp[4*i],dp[4*i+1]
if __name__=='__main__':
    s,T,D,dp=aj(presa=2,rua=False,col=False);print('versão anterior (rua no nível do hall, sem as colunas): 0 em',*(round(float(P0[0][j]+T[0][j]),3) for j in (0,1)))
    for presa in (0,1,2):
        s,T,D,dp=aj(presa=presa);print(('altura livre','\naltura presa','\nADOTADA: altura presa, menos na 0 e na 1')[presa],'custo %.1f  RMS %.3f m, %d leituras; rua %.3f ± %.3f m abaixo do hall'%(s.cost,np.sqrt(np.mean([d[3]**2 for d in D])),len(D),s.x[-1],dp[-1]))
        g=colunas0(P0[0][0]+T[0][0],P0[0][1]+T[0][1],P0[0][2]+np.degrees(T[0][2]),P0[0][3]*T[0][3]);print('  0 contra as colunas (u)',g[0].round(2),'bases (v)',g[1].round(2));m,k_=postes(*[(P0[e][0]+T[e][0],P0[e][1]+T[e][1],P0[e][2]+np.degrees(T[e][2])) for e in (0,4)]);print('  montantes pela 0',m[:,0].round(2),'pela 4',m[:,1].round(2),'quina do hall pela 4 %.2f (3,55)'%k_)
        for e,u,v,h,c,a,b,su,sv in linhas(T,dp,LIV):print(f'  {e}: ({u:8.3f}; {v:8.3f}; {h:6.2f}; {c:.3f})   du {a:+.3f} dv {b:+.3f}  ±{su:.3f} ±{sv:.3f}')
        print('  piores:',[(n,j,e,round(float(d),3)) for n,j,e,d,m in sorted(D,key=lambda q:-abs(q[3]))[:12]])
        if not presa:
            M={};[M.setdefault(n,{}).__setitem__(j,round(float(m),2)) for n,j,e,d,m in D];print('  pontos',M)
    # condicionado: o hall foi modelado com as poses 1, 2, 3, 6, 7 e 8 da primeira versão (geo.py); elas ficam, e só a 0 e a 4 se ajustam contra elas, com colunas, muretes, montantes e zebra
    fx={e:geo.pose_gerador(e) for e in (1,2,3,6,7,8)};dd={e:(p[0]-P0[e][0],p[1]-P0[e][1],np.radians(p[2]-P0[e][2]),p[3]/P0[e][3]) for e,p in fx.items()}
    s,T,D,dp=aj(livre=[0,4],presa=2,dado=dd);print('\nCONDICIONADO (0 e 4 contra o hall fixo): custo %.1f; rua %.3f ± %.3f m abaixo do hall'%(s.cost,s.x[-1],dp[-1]))
    for e,u,v,h,c,a,b,su,sv in linhas(T,dp,[0,4]):print(f'  {e}: ({u:8.3f}; {v:8.3f}; {h:6.2f}; {c:.3f})  ±{su:.3f} ±{sv:.3f}')
    g=colunas0(*[f(T[0]) for f in (lambda t:P0[0][0]+t[0],lambda t:P0[0][1]+t[1],lambda t:P0[0][2]+np.degrees(t[2]),lambda t:P0[0][3]*t[3])]);m,k_=postes(*[(P0[e][0]+T[e][0],P0[e][1]+T[e][1],P0[e][2]+np.degrees(T[e][2])) for e in (0,4)])
    print('  colunas (u)',g[0].round(2),'bases (v)',g[1].round(2));print('  montantes pela 0',m[:,0].round(2),'pela 4',m[:,1].round(2),'quina %.2f'%k_);print('  zebra na 0',[(n,j,round(float(d),2)) for n,j,e,d,_ in D if e==0])
    print('  chão da 4',[(n,j,round(float(d),2)) for n,j,e,d,_ in D if e==4])
    print()
    for e in LIV:
        liv=[q for q in LIV if q!=e];s,T,D,dp=aj({n:{k:p for k,p in o.items() if k!=e} for n,o in OBS.items()},liv);print('sem a',e,{q:(round(float(P0[q][0]+T[q][0]),2),round(float(P0[q][1]+T[q][1]),2)) for q in liv})

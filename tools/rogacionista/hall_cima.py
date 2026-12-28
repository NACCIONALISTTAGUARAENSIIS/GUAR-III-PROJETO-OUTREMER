# Hall da escada do andar de cima, passagem para o corredor oeste e escada em U (27/12/2026), pelas esferas 52 (dentro) e 53 (do corredor oeste).
# Chamado pelo gerador: desenha(G, M). Posições relativas do ajuste conjunto ala_conjunto.py com as oito esferas de cima (52 a 59); σ de 0,04 a 0,1 m.
# AMARRAÇÃO EM v: o conjunto do hall (52 e tudo o que ela lê) foi levado 1,047 m para o sul do que o ajuste dá, para a parede sul ficar em 18,55, contra a parede norte do
# ginásio (18,50, pelo térreo) e contra a 53, amarrada ao térreo (17,04 ± 0,1; daria 18,43 para a parede da passagem). No ajuste, a parede sul cai em 17,50 ± 0,11: contradição ABERTA
# entre o quadro do térreo e o das janelas do ginásio (só pela 52, 17,52 ± 0,11; só pela 54, 17,27 ± 0,25; com o tripé a 1,80 m, como no térreo, 17,91 ± 0,10). A diferença ficou no trecho liso do corredor (v 18,7 a 23,5), onde nada foi lido.
# COMPRIMIDO A OESTE: a quina da parede norte mede −12,48 ± 0,08 e a porta de vidro vai de −12,26 a −11,18; a escada azul do térreo ocupa até −12,02, e a quina fica em −11,97.
# NÃO MODELADO: o lanternim sobre a escada (chapa branca até +4,0 m, com janela a oeste): apareceria por fora; o poço vai até a cobertura que o modelo tem, a +3,1 m.
import math,ala_cima
HN,HR,HS,HP=15.343,16.80,18.55,18.45       # parede norte, guarda-corpo da passagem, parede da porta do corredor, parede sul da passagem
UC,UE=-11.97,-4.02                         # canto oeste da parede norte; parede do fundo da escada
UG=-7.871                                  # grade da escada
DG=(-10.04,-10.375,-10.71)                 # bordas dos três degraus
PIT=(-11.95,DG[0],HN,16.55)                # rebaixo dos degraus e patamar da porta de vidro, 0,51 m abaixo. Pára em v 16,55 (o guarda-corpo está em 16,80) porque adiante está a parede da sala laranja, no térreo
LJ=(-10.02,-7.875,17.25,HS)                # laje do lance de cima, sobre o hall
Z1,ZL=1.22,2.85                            # patamar da escada e piso de chegada
AZG,AZE,CRE=(.03,.3,.72),(.03,.17,.45),(.9,.87,.8);GRV,VIG=(.4,.42,.34),(.36,.4,.36);PRE=(.09,.09,.1);VM=(.72,.08,.07);CHB=(.86,.86,.84);GAL=(.72,.71,.68)
ZTE=lambda v:2.65+.115*(v-HN)              # telha branca da passagem: sobe para o sul (52: 2,57 a 2,65 na viga da parede norte; 53: viga azul em 2,08 a 2,61, de v 12,5 a 17,1)
def desenha(G,M):
    caixa,cil,quad,tri,chao,solo_cx,reg,ocl,caixa_menos,GL=(G[k] for k in ('caixa','cil','quad','tri','chao','solo_cx','reg','ocl','caixa_menos','GL'))
    ZU,GN,CU1=G['ZU'],G['GN'],G['CU1'];GF=GN-.2;GRA=G['GRA2'];z=lambda h:ZU+h
    bx=lambda u0,u1,v0,v1,h0,h1,c:caixa(u0,u1,v0,v1,z(h0),z(h1),c)
    # ---- pisos ----
    chao(CU1,PIT[0],15.3,HS,ZU+.003,GRA);chao(PIT[0],PIT[1],PIT[3],HS,ZU+.003,GRA);chao(PIT[1],UG,HN,HS,ZU+.003,GRA);chao(UG,UE,HN,GF,ZU+.003,(.42,.36,.29))
    for a,b,c,d in ((-11.6,PIT[1]+.02,PIT[3]+.02,HS),(PIT[1]+.02,UE,HN,GF)):bx(a,b,c,d,-.07,-.002,GRA)
    solo_cx(-9.41,-8.435,15.49,16.455,ZU+.004,ZU+.007,(.96,.68,.06),'quadrado_amarelo_hall');solo_cx(-9.248,-8.583,15.65,16.30,ZU+.007,ZU+.009,(.8,.12,.09),'quadrado_vermelho_hall')
    # ---- paredes ----
    bx(UC,UE,HN-.15,HN,-.55,3.10,CRE);ocl(UC,UE,HN-.15,HN,z(-.5),z(3.1))
    bx(PIT[1]+.03,UG-.02,HN,HN+.012,0,.09,PRE);bx(UE,UE+.12,HN-.15,GF,0,2.95,CRE);ocl(UE,UE+.12,HN,GF,ZU,z(2.95))
    bx(-9.849,-8.99,HS-.012,HS,0,.09,PRE)
    pn=18.332;bx(-10.129,-9.849,pn,HS,0,2.53,CRE);bx(-10.141,-9.837,pn-.012,pn,0,.09,PRE);bx(-10.141,-10.129,pn,HP,0,.09,PRE);bx(-9.849,-9.837,pn,HS,0,.09,PRE)   # pilastra
    bx(CU1+.382,-10.141,HP-.012,HP,0,.09,PRE);bx(CU1-.012,CU1+.151,18.25,18.751,0,3.10,CRE);bx(CU1+.15,CU1+.37,18.25,18.74,0,3.10,CRE);bx(CU1-.022,CU1+.382,18.238,18.25,0,.09,PRE)                                 # rodapé e pilar da quina com o corredor
    # ---- parede sul da passagem e fecho acima da porta do corredor ----
    bx(CU1+.37,-10.129,HP,18.675,0,3.10,CRE);bx(-10.129,ala_cima.LE,HS,18.675,0,3.10,CRE);bx(ala_cima.LE,G['SUE'],HS,18.70,ala_cima.ZF+.08,3.10,CRE);ocl(CU1+.37,ala_cima.LE,HS,18.675,ZU,z(3.1));bx(-10.129,G['SUE'],18.5,18.70,3.10,3.115,CRE)   # fecho de 5 cm entre a cobertura (acaba em v 18,50) e a parede
    bx(-9.838,-8.99,HS-.005,HS,.09,2.54,CRE);bx(-8.99,-7.99,HS-.005,HS,2.18,2.54,CRE)                                 # face do hall da parede da porta, com a mesma tinta
    bx(UG+.03,UE,GF-.012,GF,0,2.54,CRE)                                                                         # o fundo da escada é a parede do ginásio, branca deste lado
    cil((-7.94,HS-.06,z(2.13)),(-7.94,HS-.06,z(2.74)),.036,VM,12);cil((-7.94,HS-.06,z(2.13)),(-8.0,HS+.02,z(2.16)),.045,(.88,.88,.86),10)   # descida do cano de incêndio até o corredor
    # ---- parede norte: porta de vidro, duas venezianas, extintor ----
    P0,P1=-11.94,-11.183;bx(P0,P1,HN,HN+.03,1.97,2.03,(.93,.93,.92));bx(P0,P1,HN,HN+.03,1.69,1.74,(.93,.93,.92))
    for u in (P0,P1-.05):bx(u,u+.05,HN,HN+.03,-.505,2.03,(.93,.93,.92))
    bx(P0+.05,P1-.05,HN,HN+.012,-.505,1.69,(.78,.82,.83));bx(P0+.05,P1-.05,HN,HN+.008,1.74,1.97,(.2,.24,.27))
    for u0,u1,h0,h1 in ((-10.87,-9.391,.549,1.561),(-6.91,-5.46,.575,1.555)):
        bx(u0,u1,HN,HN+.02,h0,h1,(.02,.2,.42));w=(u1-u0)/4
        for i in range(4):
            a,b=u0+i*w,u0+(i+1)*w;[bx(p,p+.03,HN+.02,HN+.04,h0,h1,(.02,.33,.58)) for p in (a,b-.03)]
            for k in range(12):bx(a+.03,b-.03,HN+.02,HN+.032,h0+.04+k*(h1-h0-.08)/12,h0+.09+k*(h1-h0-.08)/12,(.02,.29,.53))
        bx(u0,u1,HN+.02,HN+.04,h1-.03,h1,(.02,.33,.58));bx(u0,u1,HN+.02,HN+.04,h0,h0+.03,(.02,.33,.58))
    e=-8.936;cil((e,HN+.09,z(.96)),(e,HN+.09,z(1.42)),.077,VM,12);cil((e,HN+.09,z(1.42)),(e,HN+.09,z(1.54)),.026,PRE,8);cil((e-.05,HN+.09,z(1.53)),(e-.19,HN+.07,z(1.62)),.012,PRE,6);cil((e-.19,HN+.07,z(1.62)),(e-.12,HN+.12,z(1.3)),.012,PRE,6)
    bx(-9.005,-8.84,HN,HN+.004,1.78,1.98,(.92,.92,.91));bx(-8.99,-8.855,HN+.004,HN+.01,1.84,1.97,VM)
    # ---- três degraus e patamar da porta de vidro ----
    f,lado,FT=-.51,(.8,.78,.72),(.27,.24,.21)
    bx(PIT[0],DG[2],HN,PIT[3],f-.03,f,GRA);bx(PIT[0]-.02,PIT[0],HN,PIT[3],f-.03,-.002,lado);bx(PIT[0]-.02,PIT[1],PIT[3],PIT[3]+.02,f-.03,-.002,lado)
    for i in range(2):bx(DG[i+1],DG[i],HN,PIT[3],-.17*(i+1)-(.17 if i==0 else .20),-.17*(i+1),GRA)
    bx(DG[0],DG[0]+.02,HN,PIT[3],-.2,-.002,lado)
    for i,u in enumerate(DG):h=-.17*i;bx(u+.01,u+.055,HN+.05,PIT[3]-.03,h+(.0035 if i==0 else .0005),h+.005,FT)
    for i,(a,b) in enumerate(((DG[0]-.17,DG[0]+.03),(DG[1]-.17,DG[0]-.17),(DG[2]-.17,DG[1]-.17))):bx(a,b,HN,HN+.012,-.17*i,.09-.17*i,PRE)
    bx(P1,DG[2]-.17,HN,HN+.012,f,f+.09,PRE)
    # ---- guarda-corpo da passagem (chapa azul dobrada em X, corrimão a 1,17) ----
    bx(-11.955,-10.06,HR-.015,HR+.015,.04,1.06,AZE);cil((-12.0,HR,z(1.16)),(-9.99,HR,z(1.16)),.022,AZG,8)
    for u in (-11.95,-11.02,-10.075,-10.007):bx(u-.025,u+.025,HR-.025,HR+.025,0,1.16,AZG)
    # ---- laje do lance de cima, com vigas ----
    a,b,c,d=LJ;bx(a,b,c,d,2.74,ZL,GRV);bx(a-.03,a+.05,c,d,2.52,2.74,VIG);bx(b-.05,b+.03,c,GF,2.54,2.74,VIG);bx(a+.05,b-.05,d-.035,d,2.54,2.74,VIG);bx(a-.03,b+.03,c-.05,c,2.54,ZL,(.2,.3,.42))
    for u in (-8.32,-8.73,-9.18,-9.65):bx(u-.03,u+.03,c,d-.035,2.64,2.74,VIG)
    # ---- escada: lance de ida (7 espelhos), patamar e volta (9 espelhos) ----
    V0,V1,V2,V3=16.375,17.20,17.30,GF-.013;u0,p,r=-7.53,.255,Z1/7
    for i in range(6):bx(u0+p*i,u0+p*(i+1),V0+.03,V1-.03,r*(i+1)-.19 if i else 0,r*(i+1),(.05,.3,.62));bx(u0+p*i,u0+p*i+.03,V0+.03,V1-.03,r*(i+1),r*(i+1)+.002,(.12,.4,.72))
    ul=u0+6*p;bx(ul,UE,V0,V3,Z1-.2,Z1,(.1,.25,.45))
    q=1.83/8;s=(ZL-Z1)/9
    for k in range(1,9):bx(ul-q*k,ul-q*(k-1),V2+.03,V3,Z1+s*(k-1)-.03,Z1+s*k,GRV)
    def barra(u0,u1,v,h0,h1,e0,e1,c):
        "longarina ou corrimão inclinado, entre alturas h (centro) e h+e, no plano v"
        for w,sg in ((v-.02,1),(v+.02,-1)):
            Q=[(u0,w,z(h0+e0)),(u1,w,z(h1+e0)),(u1,w,z(h1+e1)),(u0,w,z(h0+e1))];quad(*Q[::sg],c)
        for e,sg in ((e0,1),(e1,-1)):Q=[(u0,v-.02,z(h0+e)),(u0,v+.02,z(h0+e)),(u1,v+.02,z(h1+e)),(u1,v-.02,z(h1+e))];quad(*Q[::sg],c)
    for v in (V0,V1):
        barra(u0-.1,ul,v,.05,Z1,-.16,.06,AZG);cil((u0-.15,v,z(.98)),(ul,v,z(Z1+1.02)),.025,AZG,8);cil((u0-.05,v,z(.35)),(ul,v,z(Z1+.22)),.014,AZG,6)
        for k in range(12):x=u0+.05+k*.125;h=.12+(x-u0)*Z1/(ul-u0);cil((x,v,z(h+.1)),(x,v,z(h+.9)),.009,AZG,5)
        bx(u0-.18,u0-.12,v-.03,v+.03,0,.98,AZG)
    barra(ul,LJ[1],V2,Z1+.05,ZL-.02,-.22,.04,(.05,.2,.42))
    for (x0,y0),(x1,y1) in (((ul,V0),(UE+.02-.1,V0)),((UE-.1,V0),(UE-.1,V3))):
        cil((x0,y0,z(Z1+1.06)),(x1,y1,z(Z1+1.06)),.022,AZG,8);cil((x0,y0,z(Z1+.1)),(x1,y1,z(Z1+.1)),.016,AZG,6);n=int(math.hypot(x1-x0,y1-y0)/.24)
        for k in range(1,n):t=k/n;cil((x0+t*(x1-x0),y0+t*(y1-y0),z(Z1+.1)),(x0+t*(x1-x0),y0+t*(y1-y0),z(Z1+1.06)),.009,AZG,5)
    bx(ul-.025,ul+.025,V0-.025,V0+.025,Z1,Z1+1.08,AZG)
    # ---- grade entre o hall e a escada: painel fixo, portão e painel fixo ----
    g=lambda v0,v1,h0,h1,e=.02:bx(UG-e,UG+e,v0,v1,h0,h1,AZG)
    def painel(v0,v1,h0,h1,mid,bars,m=.04):
        g(v0,v0+m,h0,h1);g(v1-m,v1,h0,h1);g(v0+m,v1-m,h1-m,h1);g(v0+m,v1-m,h0,h0+m);g(v0+m,v1-m,mid,mid+.045)
        for v in bars:cil((UG,v,z(h0+m)),(UG,v,z(h1-m)),.011,AZG,6)
    painel(HN+.005,16.025,.03,2.34,.97,[15.50,15.61,15.72,15.82,15.915]);g(16.065,16.17,0,2.80,.035)
    painel(16.207,17.15,.05,2.55,1.17,[16.355,16.488,16.618,16.73,16.851,16.967,17.088]);g(17.204,17.264,0,2.85,.04);painel(17.318,18.465,.03,2.335,1.04,[17.463,17.584,17.719,17.857,17.987,18.114,18.251,18.399])
    for h in (.47,2.0):g(17.264,17.318,h,h+.06)
    bx(UG-.05,UG-.02,17.085,17.245,1.17,1.21,AZG);bx(UG-.06,UG-.035,17.065,17.115,1.08,1.16,(.7,.55,.2))   # ferrolho e cadeado
    # ---- cobertura da passagem ----
    def telha(u0,u1,v0,v1,c=CHB):
        a,b=z(ZTE(v0)),z(ZTE(v1));quad((u0,v0,a),(u0,v1,b),(u1,v1,b),(u1,v0,a),c);quad((u0,v0,a+.03),(u1,v0,a+.03),(u1,v1,b+.03),(u0,v1,b+.03),c)
    W=-10.06;VF=16.06;telha(CU1,W,HN,HP);telha(W,UE,HN,VF);telha(CU1,-11.86,8.8,HN)
    bx(W-.02,W,VF,LJ[2]-.05,ZTE(VF)-.03,3.10,GAL);bx(W,UE,VF-.02,VF,ZTE(VF)-.02,2.95,GAL);bx(W,UE,VF-.02,VF,2.95,3.10,(.93,.91,.84));bx(W-.1,W-.02,HN,HP,2.54,2.62,VIG)
    for u in (-13.3,-11.88):
        for v0,v1 in ((HN,HP),):Q=lambda e:[(u-.03,v0,z(ZTE(v0)-e)),(u+.03,v0,z(ZTE(v0)-e)),(u+.03,v1,z(ZTE(v1)-e)),(u-.03,v1,z(ZTE(v1)-e))];quad(*Q(.09)[::-1],VIG);[quad((x,v0,z(ZTE(v0)-.09)),(x,v1,z(ZTE(v1)-.09)),(x,v1,z(ZTE(v1))),(x,v0,z(ZTE(v0))),VIG) for x in (u-.03,u+.03)]
    bx(CU1,W-.02,16.88,16.94,ZTE(16.9)-.1,ZTE(16.9)-.005,CHB);bx(UC,UE,HN,HN+.05,2.573,2.65,VIG)
    # viga azul que fecha a cobertura no corredor oeste, inclinada, e poste (53)
    vb=lambda v:2.61+.115*(v-17.1)
    for u,sg in ((CU1-.06,1),(CU1+.02,-1)):Q=[(u,8.8,z(vb(8.8))),(u,18.25,z(vb(18.25))),(u,18.25,z(vb(18.25)+.34)),(u,8.8,z(vb(8.8)+.34))];quad(*Q[::sg],AZE)
    for e,sg in ((0,1),(.34,-1)):Q=[(CU1-.06,8.8,z(vb(8.8)+e)),(CU1+.02,8.8,z(vb(8.8)+e)),(CU1+.02,18.25,z(vb(18.25)+e)),(CU1-.06,18.25,z(vb(18.25)+e))];quad(*Q[::sg],AZE)
    AJ='ajuste conjunto das esferas 52 a 59 (ala_conjunto.py, 27/12/2026)'
    reg('hall_52','hall da escada e passagem para o corredor oeste',[CU1,UG,HN,HS],AJ+': paredes, pilastra, guarda-corpo, portas, venezianas e extintor pela 52 e pela 53; conjunto levado 1,047 m para o sul, até a parede norte do ginásio (contradição aberta com as janelas do ginásio)','medida')
    reg('escada_hall_52','escada em U atrás da grade',[UG,UE,V0,GF],'esfera 52: 7 espelhos de 0,17 m até o patamar em +1,22 e volta por cima até a laje do hall em +2,85; espelhos contados na foto, larguras pela grade; aonde ela chega nunca foi fotografado','medida')
    reg('grade_hall_52','grade com portão',[UG,HN,HS],'esfera 52, a 0,8 m: barras, montantes e travessas lidos um a um; plano pela base no piso','medida')
    reg('degraus_hall_52','três degraus até a porta de vidro',list(PIT),'esfera 52: bordas em u −10,04, −10,375 e −10,71, espelho suposto de 0,17; rebaixo reduzido em 0,25 m ao sul, porque embaixo está a parede da sala laranja; oeste comprimido','estimada')
    reg('cobertura_passagem_52','telha branca da passagem, laje e viga azul',[CU1,UE,8.8,HP],'52 e 53: inclinação pela viga azul (2,08 a 2,61 m de v 12,5 a 17,1); lanternim acima da escada não modelado','estimada')

# Ala sul do andar de cima (27/12/2026): corredor junto ao ginásio (54, 56, 58), sala de música (55) e laboratório de informática (57, 59).
# Chamada pelo gerador: desenha(G, M), com G = globals() de modelo_patio.py e M = medidas da tabela. Cotas em metros; alturas acima do piso ZU.
# Posições do ajuste conjunto ala_conjunto.py v10 (6 câmeras, 1 111 leituras, s0 1,22; σ de 0,03 a 0,06 m), no quadro do ginásio (janelas de JO, 29 e 30).
# LADO OESTE COMPRIMIDO: a face dos pilares e da viga mede −14,862 ± 0,063 e o plano das janelas −14,992 ± 0,058, mas a parede comum com o corredor oeste de cima está em
# CU1 = −14,647 (amarrada à 53, e a fachada está congelada). o(u) leva o trecho a oeste de −13,5 para dentro do que existe; se CU1 for corrigido, a compressão some sozinha.
import math,numpy as np
VIGAS=((20.80,21.08),(24.02,24.30),(26.965,27.245),(30.613,30.840),(35.811,36.099),(39.21,39.509),(42.468,42.743),(45.427,45.77))
PILARETES=((20.74,21.30),(26.91,27.47),(39.05,39.60),(45.225,45.60))
MN,MS,LN,LS=25.618,30.605,31.024,45.390          # faces: música N e S, laboratório N e S
UL,UWA,UW,LE=-9.157,-9.283,-9.253,-9.387         # aba da sanca, parede oeste acima e abaixo dela, face da parede do lado das salas
ZV,ZAB,ZF,ZVS,ZFS=2.208,2.251,2.62,2.161,2.579   # corredor: base das vigas, topo da aba, forro; salas: base das vigas, forro
VIDROS=((27.831,30.558,28.52,29.87),(32.997,35.704,33.74,35.107),(42.743,44.888,43.31,44.384))  # vão N, vão S, montantes dos painéis fixos (54, 56 e 58, no plano do vidro)
FOLHA=.22                                        # quanto a folha de correr aberta avança além do montante
PAINEIS=(((33.173,33.692),(33.767,34.327),(34.468,35.039),(35.106,35.660)),((39.824,40.352),(40.433,41.001),(41.154,41.712),(41.768,42.330)),((27.954,28.494),(28.561,29.118),(29.250,29.820),(29.882,30.395)))
ZJ=((.957,2.155),(.957,2.155),(.979,2.106))
NICHOS=((MN,27.0),(27.46,MS),(LN,35.811),(36.099,39.21),(39.509,42.468),(42.743,LS))  # entre pilares da parede oeste
# laboratório: u dos monitores e dos gabinetes, por bancada e lado (norte, sul), lidos pela 57 e pela 59 na frente das máquinas (±0,1 m); a bancada 1 norte e as pontas oeste, pela metade visível
MAQ=(((-13.4,-12.61,-11.92),(-13.77,-13.06,-12.25,-11.44)),((-14.23,-12.88,-12.27,-11.66,-10.92),(-13.49,-13.15,-12.56,-11.99,-11.27)),
 ((-14.4,-13.49,-13.16,-12.19,-11.77,-10.92),(-14.03,-13.85,-12.66,-12.47,-11.33,-11.1)),((-13.73,-13.15,-12.24,-11.76,-10.92),(-14.2,-14.01,-12.72,-12.54,-11.34,-11.15)),
 ((-14.5,-13.63,-13.25,-12.28,-11.79,-10.92),(-14.17,-13.98,-12.88,-12.69,-11.33,-11.14)),((-13.59,-13.1,-12.22,-11.79,-10.92),(-14.2,-14.01,-12.77,-12.58,-11.34,-11.15)),
 ((-13.46,-13.03,-12.17,-11.77),(-14.09,-12.65,-12.46,-11.22)),((-14.22,-13.45,-12.96,-12.09,-11.58),(-13.81,-12.63,-12.44,-11.1)))
def arruma(MO,GA,o,a,b):
    "leva as posições pelo mapa o e afasta as peças que se tocariam, sem sair do tampo; devolve monitores e gabinetes"
    x=sorted([[o(u),.2,0] for u in MO]+[[o(u),.088,1] for u in GA])
    for _ in range(400):
        for p,q in zip(x,x[1:]):
            f=p[1]+q[1]+.008-(q[0]-p[0])
            if f>0:p[0]-=f/2;q[0]+=f/2
        for p in x:p[0]=min(max(p[0],a+p[1]),b-p[1])
    return [p[0] for p in x if not p[2]],[p[0] for p in x if p[2]]
PV,JN=.05,.10                                    # pele que sobra na parede comum e fundo do nicho
BR=(.94,.94,.93);PC=(.9,.91,.91);SOF=(.8,.79,.75);ROD=(.6,.57,.5);PL=(.89,.92,.93);FXL=(.7,.74,.78);FOL=(.72,.75,.78);PM=(.85,.89,.91);AZ=(.25,.75,.8);VRM=(.72,.08,.07);PRE=(.07,.07,.08);ESC=(.16,.14,.13);LUZ_=(1.,1.,.98);BCO=(.96,.96,.96);VID=(.97,.93,.88)
def desenha(G,M):
    caixa,cil,quad,tri,chao,solo_cx,reg,ocl,caixa_menos,GL=(G[k] for k in ('caixa','cil','quad','tri','chao','solo_cx','reg','ocl','caixa_menos','GL'))
    ZU,SUE,SUN,SUS,RW,JO,GRA2=(G[k] for k in ('ZU','SUE','SUN','SUS','RW','JO','GRA2'));PAR=G['PAR_CU1'];F=PAR[1];E=SUE-.01
    o=lambda u:u if u>=-13.5 or F<=-14.862 else -13.5+(u+13.5)*(F+13.5)/(-14.862+13.5)
    z=lambda h:ZU+h
    bx=lambda u0,u1,v0,v1,h0,h1,c:caixa(u0,u1,v0,v1,z(h0),z(h1),c)
    def disco(c,eixo,r,cor,n=16,e=None):
        "disco cheio de normal eixo ('u' ou 'v'), centro c"
        q=[(c[0]+(r*math.cos(t) if eixo=='v' else 0),c[1]+(r*math.cos(t) if eixo=='u' else 0),c[2]+r*math.sin(t)) for t in np.arange(n)*2*np.pi/n]
        for i in range(1,n-1):tri([q[0],q[i],q[i+1]] if (e or 1)>0 else [q[0],q[i+1],q[i]],cor)
    # ---- corredor ----
    chao(G['SUW'],SUE,SUN,SUS,ZU+.003,GRA2);bx(LE,SUE,SUN,SUS,ZF,ZF+.08,BR)
    bx(E,SUE,SUN,SUS,0,ZF,PC)                                   # face oeste da parede do ginásio
    for a,b in PILARETES:bx(E-.035,E,a,b,0,ZV,PC)
    vs=[SUN]+[x for w in VIDROS for x in w[:2]]+[SUS]
    PORT=((24.11,24.76),(25.01,25.66))                          # duas portas escuras (54 e 56)
    for i,(a,b) in enumerate(zip(vs[0::2],vs[1::2])):
        bx(LE,UW,a,b,0,ZV,PC);ocl(LE,UW,a,b,ZU,z(ZV))
        # rodapé do lado do corredor, interrompido nas portas
        for c,d in (((a,PORT[0][0]),(PORT[0][1],PORT[1][0]),(PORT[1][1],b)) if i==0 else ((a,b),)):bx(UW,UW+.012,c,d,0,.103,ROD)
    for c,d in zip([SUN]+[b for _,b in PILARETES],[a for a,_ in PILARETES]+[SUS]):bx(E-.012,E,c,d,0,.103,ROD)
    for a,b in PILARETES:bx(E-.047,E-.035,a,b,0,.103,ROD)
    for a,b in PORT:bx(UW,UW+.006,a,b,0,2.18,ESC)
    bx(LE,UL,SUN,SUS,ZV,ZAB,PC);bx(LE,UWA,SUN,SUS,ZAB,ZF,PC);ocl(LE,UWA,SUN,SUS,z(ZV),z(ZF))   # sanca com aba de 4 cm e parede acima dela
    for a,b in VIGAS:bx(UL,E,a,b,ZV,ZAB,PC);bx(UWA,E,a,b,ZAB,ZF,PC);quad((UL,a,z(ZV)-.002),(UL,b,z(ZV)-.002),(E,b,z(ZV)-.002),(E,a,z(ZV)-.002),SOF)
    quad((UW+.001,SUN,z(ZV)-.002),(UW+.001,SUS,z(ZV)-.002),(UL,SUS,z(ZV)-.002),(UL,SUN,z(ZV)-.002),SOF)                        # face de baixo da sanca, sempre na sombra
    # venezianas: as janelas da parede oeste do ginásio
    for a,b,_ in JO:
        if not SUN<a<SUS:continue
        h0,h1=M['VEN_Z0'],M['VEN_Z1'];w=b-a;bx(E-.03,E,a,b,h0,h1,(.18,.18,.19));q=(a,a+w*.25,a+w*.5,a+w*.75,b)
        for c,d in ((q[0],q[1]),(q[3],q[4])):
            for k in range(13):bx(E-.045,E-.03,c+.03,d-.02,h0+.05+k*(h1-h0-.1)/13,h0+.09+k*(h1-h0-.1)/13,(.27,.27,.27))
        for c,d in ((q[1],q[2]),(q[2],q[3])):bx(E-.04,E-.03,c+.03,d-.03,h0+.05,h1-.05,(.42,.46,.46));bx(E-.05,E-.04,c,d,h0+.35,h0+.38,(.2,.2,.21));bx(E-.05,E-.04,c,d,h0+.74,h0+.77,(.2,.2,.21))
    # frentes de vidro: folhas de correr estacionadas atrás dos painéis fixos, vão aberto no meio
    for a,b,c,d in VIDROS:
        chao(LE,UW,a,b,ZU+.003,GRA2);bx(LE+.03,UW-.02,a,b,2.10,ZV,BCO)
        for v0,v1 in ((a,a+.04),(b-.04,b)):bx(LE+.03,UW-.03,v0,v1,0,2.10,BCO)
        for v0,v1 in ((a+.04,c),(d,b-.04)):GL.append(((UW-.067,v0,ZU+.01),(UW-.067,v1,ZU+.01),(UW-.067,v1,z(2.10)),(UW-.067,v0,z(2.10))))
        for v,s in ((c,-1),(d,1)):
            bx(UW-.08,UW-.055,v-.014,v+.014,0,2.10,BCO);w=v-s*FOLHA;p,q=sorted((v,w));GL.append(((UW-.095,p,ZU+.01),(UW-.095,q,ZU+.01),(UW-.095,q,z(2.10)),(UW-.095,p,z(2.10))));w=v-s*.13
            for u,k in ((UW-.05,1),(UW-.14,-1)):cil((u,w,z(.88)),(u,w,z(1.33)),.014,BCO,8);[bx(min(u,UW-.095),max(u,UW-.095),w-.01,w+.01,h_,h_+.02,BCO) for h_ in (.93,1.26)]
            bx(UW-.13,UW-.06,w-s*.09-.035,w-s*.09+.035,.86,.94,(.85,.86,.87))                               # fechadura
    # fim norte: parede com a porta azul (52 e 54), que abre para dentro do corredor
    bx(LE,-8.99,SUN-.15,SUN,0,2.18,PC);bx(LE,SUE,SUN-.15,SUN,2.18,ZF+.08,PC);AZP=(.05,.27,.5)
    for u0,u1 in ((-8.99,-8.95),(-8.03,-7.99)):bx(u0,u1,SUN-.16,SUN-.05,0,2.18,AZP)
    bx(-8.95,-8.03,SUN-.16,SUN-.05,2.14,2.18,AZP);chao(-8.99,SUE,SUN-.15,SUN,ZU+.003,GRA2)
    for v0,v1,h0,h1 in ((SUN+.02,SUN+.06,.02,2.17),(SUN+.94,SUN+.98,.02,2.17),(SUN+.06,SUN+.94,.02,.55),(SUN+.06,SUN+.94,2.11,2.17)):bx(-8.09,-8.06,v0,v1,h0,h1,AZP)
    for k in range(1,6):bx(-8.09,-8.06,SUN+.06,SUN+.94,.55+k*.26-.015,.55+k*.26+.015,AZP)
    GL.append(((-8.075,SUN+.06,z(.55)),(-8.075,SUN+.94,z(.55)),(-8.075,SUN+.94,z(2.11)),(-8.075,SUN+.06,z(2.11))))
    # fim sul: porta escura de bandeira em arco sobre soleira de 14 cm (58)
    bx(LE,SUE,SUS,SUS+.15,0,ZF,PC);bx(UW,-8.62,SUS-.012,SUS,0,.103,ROD);bx(-8.95,SUE,SUS-.03,SUS,0,.14,(.78,.74,.62));P0,P1=M['PORTA_S_U0'],M['PORTA_S_U1'];bx(P0,P1,SUS-.03,SUS,.14,2.10,ESC)
    for k in range(26):bx(P0+.09,P1-.09,SUS-.036,SUS-.03,.22+k*.072,.25+k*.072,(.24,.21,.2))
    n=14;um=(P0+P1)/2;r=(P1-P0)/2;arco=lambda k,f:(um-f*r*math.cos(k*math.pi/n),SUS-.03,z(2.10)+f*.15*math.sin(k*math.pi/n))
    for k in range(n):
        a,b=arco(k,1),arco(k+1,1);tri([(um,SUS-.03,z(2.10)),b,a],ESC);a,b=arco(k,.86),arco(k+1,.86);tri([(um,SUS-.034,z(2.10)),(b[0],SUS-.034,b[2]),(a[0],SUS-.034,a[2])],(.75,.74,.68))
    for t in (.25,.5,.75):quad((um-.012,SUS-.042,z(2.10)),(um+.012,SUS-.042,z(2.10)),(um-r*.93*math.cos(t*math.pi)+.012,SUS-.042,z(2.10)+.14*math.sin(t*math.pi)),(um-r*.93*math.cos(t*math.pi)-.012,SUS-.042,z(2.10)+.14*math.sin(t*math.pi)),ESC)
    bx(-9.15,-8.95,SUS-.004,SUS,1.55,1.84,(.9,.92,.95));bx(-9.15,-8.95,SUS-.006,SUS-.004,1.55,1.62,(.15,.4,.75))
    # hidrante, cano, extintores e sinalização
    cil((-8.07,SUN+1.05,z(2.16)),(-8.07,31.12,z(2.16)),.036,(.78,.2,.1),12);cil((-8.10,31.12,ZU),(-8.10,31.12,z(2.19)),.036,(.72,.08,.05),12)
    bx(-8.17,E,31.2,31.58,.93,1.66,(.55,.03,.04))
    for v0,v1 in ((30.95,31.72),(23.79,24.60)):
        for k,(d,c) in enumerate(((0,(.9,.8,.08)),(.075,GRA2),(.155,(.72,.12,.12)),(.2,GRA2))):solo_cx(-8.63+d,-8.0-.01-d*.9,v0+d,v1-d,ZU+.003,ZU+.0045+k*.0015,c,'quadro_hidrante_cima')
    for v in (24.2,38.85):cil((-8.10,v,z(1.03)),(-8.10,v,z(1.47)),.075,VRM,12);disco((-8.10,v,z(1.47)),'v',.0001,VRM);cil((-8.10,v,z(1.47)),(-8.10,v,z(1.6)),.025,PRE,8);bx(-8.18,-8.04,v-.02,v+.02,1.56,1.6,PRE)
    for v0,v1,h0,h1 in ((35.83,36.06,1.84,2.0),(42.87,43.11,1.84,1.98)):bx(E-.004,E,v0,v1,h0,h1,(.1,.42,.15))
    bx(-8.95,-8.72,SUN,SUN+.004,2.26,2.36,(.1,.42,.15))
    bx(E-.004,E,29.93,30.08,1.95,2.12,VRM);bx(E-.06,E,30.13,30.26,1.96,2.12,(.85,.83,.6));bx(E-.03,E,30.18,30.21,1.45,1.96,(.7,.7,.68));bx(E-.05,E,30.10,30.24,1.30,1.45,VRM);bx(E-.004,E,29.95,30.05,1.30,1.46,VRM)
    bx(UWA,UWA+.05,28.88,29.17,2.30,2.42,(.92,.93,.86))                                                     # luz de emergência sobre a sala de música
    # ---- salas: forro, piso, paredes e faixas de cor ----
    def sala(v0,v1,cp,cf,ct,vigas,piso,nome):
        chao(F,LE,v0,v1,ZU+.003,piso);bx(F,LE,v0-.07,v1+.07,ZFS,ZF+.08,ct)
        for a,b in vigas:bx(F,LE,a,b,ZVS,ZFS,cf)
        bx(LE-.005,LE,v0,v1,ZVS,ZFS,cf);bx(F,F+.005,v0,v1,ZVS,ZFS,cf)                                       # faixas de cor sobre as paredes leste e oeste
        w=[x for x in VIDROS if v0<x[0]<v1];c=[v0]+[y for x in w for y in x[:2]]+[v1]
        for a,b in zip(c[0::2],c[1::2]):bx(LE-.005,LE,a,b,.103,ZVS,cp);bx(LE-.015,LE,a,b,0,.103,ROD)
        for a,b,*_ in w:bx(LE-.005,LE,a,b,2.10,ZVS,cp)
        for v,s in ((v0,1),(v1,-1)):
            bx(F,LE-.005,min(v,v+s*.005),max(v,v+s*.005),ZVS,ZFS,cf);bx(F,LE-.015,min(v,v+s*.012),max(v,v+s*.012),0,.103,ROD)
    sala(MN,MS,PM,AZ,(.2,.62,.68),((26.965,27.245),),(.72,.73,.69),'musica')
    sala(LN,LS,PL,FXL,FOL,((35.811,36.099),(39.21,39.509),(42.468,42.743)),(.8,.78,.68),'lab')
    D=(X3,X2,X1,X0)=(o(-14.793),o(-13.923),o(-13.618),-11.172)
    def transv(v0,v1,c0,c1):
        "parede transversal inteira, com a cor de cada lado"
        m=(v0+v1)/2;bx(F,LE,v0,m,0,ZFS,c0);bx(F,LE,m,v1,0,ZFS,c1);ocl(F,LE,v0,v1,ZU,z(ZFS))
    transv(MN-.15,MN,BR,PM);transv(MS,LN,PM,PL)
    # divisória do sul do laboratório: porta branca e janela interna (58 e 59)
    S0,S1=LS,LS+.10
    for a,b,h0,h1 in ((F,X3,0,ZFS),(X3,X2,2.14,ZFS),(X2,X1,0,ZFS),(X1,X0,0,1.05),(X1,X0,1.845,ZFS),(X0,LE,0,ZFS)):
        if b-a>.005:bx(a,b,S0,S1,h0,h1,PL);ocl(a,b,S0,S1,z(h0),z(h1))
    bx(X3,X2,S0+.03,S1-.03,0,2.14,(.95,.95,.95));bx(X2-.1,X2-.06,S0-.02,S0+.03,.98,1.0,(.3,.3,.32))
    GL.append(((X1,S0+.05,z(1.05)),(X0,S0+.05,z(1.05)),(X0,S0+.05,z(1.845)),(X1,S0+.05,z(1.845))))
    chao(F,LE,S1,SUS,ZU+.003,(.8,.78,.68));bx(F,LE,S1,SUS,ZFS,ZF+.08,FOL);bx(PAR[0],LE,SUS,SUS+.15,0,ZF+.08,BR)          # sala atrás da janela interna: a foto mostra bancadas ou o reflexo do laboratório; profundidade não lida
    # trecho ao norte da sala de música: nunca fotografado
    N0=M['SN_N'];chao(F,LE,PAR[2],MN-.15,ZU+.003,GRA2);bx(F,LE,PAR[2],MN-.15,ZFS,ZF+.08,BR);bx(PAR[0],LE,N0-.075,N0,0,ZF+.08,BR);ocl(PAR[0],LE,N0-.075,N0,ZU,z(ZFS))
    # ---- parede oeste: nichos, janelas foscas e mureta ----
    PN=F-JN                                                                       # fundo do nicho (a parede comum é cedida em modelo_patio.py, lista NICHOS)
    for a,b in NICHOS:
        c=PM if b<=MS else PL;chao(PN,F,a,b,ZU+.003,(.72,.73,.69) if b<=MS else (.8,.78,.68));bx(PN,PN+.005,a,b,.103,ZVS,c)
        bx(PN,PN+(.05 if a>LN-.01 else .012),a,b,0,.608 if a>LN-.01 else .103,PL if a>LN-.01 else ROD)
        if a>LN-.01:bx(PN+.05,PN+.056,a,b,0,.103,ROD)
    for pn,(h0,h1),nome in zip(PAINEIS,ZJ,('A','B','M')):
        a,b=pn[0][0]-.07,pn[-1][1]+.07;bx(PN+.005,PN+.03,a,b,h0,h1,BCO)
        for c,d in pn:bx(PN+.03,PN+.034,c,d,h0+.06,h1-.06,VID)
        for c,d in ((pn[0][1],pn[1][0]),(pn[1][1],pn[2][0]),(pn[2][1],pn[3][0])):bx(PN+.03,PN+.045,c,d,h0+.03,h1-.03,BCO)
        bx(PN+.005,PN+.09,a-.04,b+.04,h0-.05,h0,(.25,.25,.27))
    # ---- luminárias ----
    for u,v0,v1,s in ((-13.25,28.30,29.45,ZFS),(-10.83,28.30,29.43,ZFS))+tuple((u,a,b,ZFS) for u in (-13.2,-11.15) for a,b in ((33.97,34.60),(37.38,38.16),(40.73,41.34),(43.5,44.12))):
        bx(o(u)-.11,o(u)+.11,v0,v1,s-.04,s,BCO)
        for d in (-.05,.05):bx(o(u)+d-.018,o(u)+d+.018,v0+.02,v1-.02,s-.085,s-.045,LUZ_)
    # ---- sala de música ----
    bx(-13.686,-10.73,MS-.025,MS,.845,2.045,(.62,.64,.65));bx(-13.65,-10.766,MS-.028,MS-.025,.88,2.01,(.9,.93,.92))
    bx(-12.59,-11.84,MS-.20,MS-.005,2.17,2.45,BCO)
    def violao(u,v,eixo,h0,hc,h1,cor):
        "corpo em dois discos encostados na parede, boca, braço e mão; eixo = normal da parede"
        s=1;pr=.09;t=lambda d,l,h:(u+l,v+d,z(h)) if eixo=='v' else (u+d,v+l,z(h))
        r0=.195;r1=(hc-h0-1.35*r0)/1.65;c0,c1=h0+r0,hc-r1
        for r,c in ((r0,c0),(r1,c1)):cil(t(.03,0,c),t(pr+.03,0,c),r,tuple(x*.55 for x in cor),18);disco(t(pr+.03,0,c),eixo,r,cor,18)
        disco(t(pr+.033,0,c1-.05),eixo,.045,(.12,.07,.04),12)
        a,b=t(.09,-.027,hc-.04),t(.13,.027,h1-.16);caixa(min(a[0],b[0]),max(a[0],b[0]),min(a[1],b[1]),max(a[1],b[1]),a[2],b[2],(.2,.12,.08))
        a,b=t(.09,-.038,h1-.16),t(.12,.038,h1);caixa(min(a[0],b[0]),max(a[0],b[0]),min(a[1],b[1]),max(a[1],b[1]),a[2],b[2],PRE)
    for i,(u,h0,hc,h1) in enumerate(((-14.434,.843,1.388,1.913),(-13.78,.88,1.396,1.928),(-12.985,.863,1.398,1.93),(-12.275,.898,1.425,1.946),(-11.549,.903,1.437,1.968))):violao(o(u) if i else o(u)+.03,MN,'v',h0+.013,hc,h1,(.78,.42,.16) if i!=2 else (.68,.17,.07))
    for v in (26.79,26.327,25.941):violao(PN+.005,v,'u',.85,1.36,1.87,(.7,.38,.16))
    bx(-10.72,-9.41,MN,MN+.46,.03,1.99,(.47,.53,.5));bx(-10.07,-10.05,MN+.46,MN+.463,.05,1.97,PRE);bx(-10.6,-9.5,MN+.05,MN+.4,1.99,2.07,PRE)
    for u in (-13.643,-10.747):bx(u-.06,u+.06,MN,MN+.07,2.12,2.16,(.95,.93,.85));bx(u-.05,u+.05,MN+.01,MN+.06,2.16,2.165,(1.,.9,.5))
    c=(LE-.16,27.55,z(2.28))
    for r in (.29,.2,.1):cil((c[0]-.05,c[1],c[2]),(c[0]-.045,c[1],c[2]),r,(.25,.3,.3),20)
    cil((c[0]-.06,c[1],c[2]),(LE,c[1],c[2]),.05,PRE,10)
    bx(LE-.42,LE-.02,27.1,27.5,.0,.42,PRE);bx(LE-.38,LE-.05,27.13,27.45,.42,.74,(.12,.12,.13));cil((-9.6,30.45,ZU),(-9.6,30.45,z(.3)),.13,(.1,.3,.2),12)
    def cadeira(u,v,rumo,ca,ce,h=.46):
        "assento, encosto e quatro pés; rumo = para onde o encosto olha, em graus a partir de u, no sentido de v"
        c,s=math.cos(math.radians(rumo)),math.sin(math.radians(rumo));t=lambda a,b,h_:(u+a*c-b*s,v+a*s+b*c,z(h_))
        def bl(a0,a1,b0,b1,h0,h1,cor):
            q=[t(a,b,h_) for h_ in (h0,h1) for a,b in ((a0,b0),(a1,b0),(a1,b1),(a0,b1))]
            for f in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):quad(*(q[i] for i in f),cor)
        bl(-.2,.2,-.2,.2,h-.03,h+.02,ca);bl(-.24,-.2,-.19,.19,h+.17,h+.42,ce)
        for a in (-.19,.17):
            for b in (-.18,.16):bl(a,a+.02,b,b+.02,.0,h-.03,PRE)
        for b in (-.12,.1):bl(-.222,-.202,b,b+.02,h-.03,h+.17,PRE)   # as tiras param embaixo do encosto
    VC=(.55,.12,.12)
    for u,v,r in ((-14.494,26.627,75),(-13.762,26.624,85),(-13.03,26.65,90),(-12.179,26.624,95),(-11.082,26.67,100),(-11.821,28.146,115),(-13.651,28.11,75),(-12.5,28.058,90),(-11.994,30.15,-90)):cadeira(o(u)+(.06 if u<-14 else 0),v,r,VC,VC)
    for u,v,r in ((-13.869,27.12,1),(-13.049,27.2,0),(-12.112,27.12,-1),(-10.807,27.0,-1),(-11.325,28.573,0)):
        u=o(u);cil((u,v,z(.12)),(u,v,z(.95)),.012,PRE,6);quad((u-.24,v+.02,z(.92)),(u+.24,v+.02,z(.92)),(u+.24,v-.08,z(1.2)),(u-.24,v-.08,z(1.2)),PRE);quad((u-.24,v+.024,z(.92)),(u-.24,v-.076,z(1.2)),(u+.24,v-.076,z(1.2)),(u+.24,v+.024,z(.92)),PRE)
        for k in range(3):a=k*2*math.pi/3+.5;cil((u,v,z(.3)),(u+.22*math.cos(a),v+.22*math.sin(a),z(.012)),.009,PRE,5)
    u0,u1=o(-14.9)+.02,o(-14.0)+.05;bx(u0,u1,29.3,29.86,.72,.75,(.86,.88,.88));bx(u0+.05,u0+.23,29.33,29.75,0,.44,PRE);[bx(a,a+.03,b,b+.03,0,.72,(.5,.52,.54)) for a in (u0+.02,u1-.05) for b in (29.31,29.82)]
    bx(u0+.12,u0+.16,29.4,29.8,.82,1.12,PRE);cadeira(o(-14.25),30.12,-90,PRE,PRE)
    q=[(-12.52,29.80),(-11.60,29.76),(-11.60,29.47),(-12.45,29.47)]                                                    # teclado sobre suporte
    bx(-12.5,-11.6,29.47,29.79,.80,.88,(.62,.65,.68));bx(-12.45,-11.65,29.49,29.62,.88,.885,(.93,.93,.9));cil((-12.3,29.63,z(.02)),(-11.85,29.63,z(.8)),.015,PRE,6);cil((-11.85,29.63,z(.02)),(-12.3,29.63,z(.8)),.015,PRE,6)
    # ---- laboratório ----
    bx(LE-.02,LE-.005,37.44,41.295,.86,2.07,(.65,.67,.68));bx(LE-.023,LE-.02,37.475,41.26,.9,2.03,(.93,.95,.93))
    for a,b in ((36.2,37.25),(41.42,42.38)):bx(LE-.2,LE-.005,a,b,2.07,2.36,BCO);bx(LE-.203,LE-.2,a+.05,b-.05,2.09,2.14,(.82,.84,.85))
    bx(F+.01,F+.45,38.2,38.75,1.8,2.24,PRE);bx(F+.45,F+.453,38.25,38.7,1.85,2.2,(.1,.2,.45));bx(F,F+.03,38.45,38.5,.61,1.8,(.85,.87,.88))        # rack de rede com cabos azuis (57 e 59); era 'TV'
    cil((-9.68,30.02+1.2,z(.03)),(-9.68,31.22,z(.5)),.075,VRM,12);cil((-9.65,LS-.12,z(.03)),(-9.65,LS-.12,z(.5)),.075,VRM,12);cil((-10.22,LS-.17,ZU),(-10.22,LS-.17,z(.33)),.14,(.05,.2,.14),12);cil((-10.58,LS-.15,ZU),(-10.58,LS-.15,z(.35)),.14,PRE,12)
    bx(-12.55,-11.42,LN+.1,31.745,.72,.75,(.75,.58,.28));[bx(u,u+.04,v,v+.04,0,.72,(.2,.2,.2)) for u in (-12.42,-11.6) for v in (LN+.15,31.65)];bx(-12.2,-11.6,LN+.18,31.5,.75,.83,PRE)
    TOP=(.9,.91,.93);BO=(.72,.55,.35);u0=o(-14.76)
    for ib,(a,b) in enumerate(((33.05,34.67),(36.36,38.08),(38.95,40.62),(42.27,43.97))):
        m=(a+b)/2;bx(u0,-10.70,a,b,.71,.75,TOP);bx(u0,-10.70,a-.006,a,.71,.75,BO);bx(u0,-10.70,b,b+.006,.71,.75,BO)
        for u in (u0+.5,-12.6):bx(u,u+.03,m-.47,m+.47,0,.71,TOP)
        # cabeceira leste: painel que abre em curva sob o tampo
        w=[.47,.47,.47,.49,.55,.66,(b-a)/2];h=[0,.2,.4,.5,.6,.68,.72]
        for i in range(6):
            for u in (-10.70,-10.67):quad((u,m-w[i],z(h[i])),(u,m+w[i],z(h[i])),(u,m+w[i+1],z(h[i+1])),(u,m-w[i+1],z(h[i+1])),TOP) if u>-10.69 else quad((u,m-w[i],z(h[i])),(u,m-w[i+1],z(h[i+1])),(u,m+w[i+1],z(h[i+1])),(u,m+w[i],z(h[i])),TOP)
            for s in (-1,1):quad(*[(x,m+s*w[j],z(h[j])) for x,j in ((-10.70,i),(-10.67,i),(-10.67,i+1),(-10.70,i+1))][::s],TOP)
        bx(-10.70,-10.65,a,b,.72,.75,TOP)
        for s,e,(MO,GA) in ((1,a,arruma(*MAQ[2*ib],o,u0+.01,-10.71)),(-1,b,arruma(*MAQ[2*ib+1],o,u0+.01,-10.71))):                                            # monitores e gabinetes nas posições lidas
            for u in MO:
                bx(u-.2,u+.2,min(e+s*.44,e+s*.47),max(e+s*.44,e+s*.47),.84,1.11,PRE);bx(u-.03,u+.03,min(e+s*.46,e+s*.5),max(e+s*.46,e+s*.5),.76,.86,PRE);bx(u-.11,u+.11,min(e+s*.38,e+s*.54),max(e+s*.38,e+s*.54),.75,.76,PRE);bx(u-.2,u+.2,min(e+s*.14,e+s*.29),max(e+s*.14,e+s*.29),.75,.77,PRE)
            for u in GA:bx(u-.088,u+.088,min(e+s*.38,e+s*.78),max(e+s*.38,e+s*.78),.75,1.12,(.13,.13,.15))
        for k in range(5):
            for s,e in ((1,a),(-1,b)):cadeira(u0+.42+k*.72,e-s*.12,90*s,(.4,.1,.12),(.2,.2,.21),.45)
    # placas e avisos (57, 59, 56 e 58; textos ilegíveis no modelo)
    VD=(.1,.42,.15);AV=(.88,.92,.95);AZ_=(.15,.4,.75)
    for v in (34.342,43.869):bx(LE-.009,LE-.005,v-.13,v+.13,2.17,2.27,VD)
    for v in (30.98+.06,45.285):bx(LE-.009,LE-.005,v-.05,v+.05,1.86,2.06,VRM)
    for v,h in ((36.572,1.535),(37.225,1.59)):bx(LE-.008,LE-.005,v-.11,v+.11,h-.15,h+.15,AV);bx(LE-.01,LE-.008,v-.11,v+.11,h-.15,h-.09,AZ_)
    for u,h in ((-10.201,1.74),(-10.462,1.6)):bx(u-.1,u+.1,LS-.004,LS,h-.15,h+.1,AV)
    for v,h in ((36.422,1.577),(37.327,1.6),(42.338,1.51)):bx(UW,UW+.004,v-.11,v+.11,h-.15,h+.15,AV);bx(UW+.004,UW+.006,v-.11,v+.11,h-.15,h-.09,AZ_)
    # ---- registro ----
    AJ='ajuste conjunto ala_conjunto.py (27/12/2026; 6 câmeras, 1 111 leituras, s0 1,22)'
    reg('corredor_sup_S','corredor do andar de cima junto ao ginásio',[UW,SUE,SUN,SUS],AJ+': largura 1,25 ± 0,02 m; câmeras a 1,87 a 1,90 m do piso; forro 2,62; vigas de base a 2,21 nos eixos de v 27,1, 30,7, 36,0, 39,4, 42,6 e 45,6 (54, 56 e 58; as de v 20,9 e 24,2, só vistas de longe, ±0,2 m); sanca de 4 cm com aba de 10 cm na parede oeste; quadro do hidrante lido em separado pela 54 e pela 56 com 2 a 4 cm de diferença','medida')
    reg('portas_corredor_sup','frentes de vidro, portas escuras e porta azul do corredor',[27.831,44.888],AJ+': vãos lidos dos dois lados (54 e 55; 56, 57 e 59; 58 e 59), ±0,04 m; portas escuras em v 24,11 a 24,76 e 25,01 a 25,66 pela 54, rasantes; porta azul do norte pela 52 e pela 54','medida')
    reg('sala_musica','sala de música',[F,LE,MN,MS],AJ+': 55 por dentro, 54 pelo vidro (janela com 1 a 7 cm de diferença entre as duas); quadro, violões, ar, armário e assentos da 55; parede oeste comprimida','medida')
    reg('lab_informatica','laboratório de informática',[F,LE,LN,LS],AJ+': de v 31,02 a 45,39, três vigas; 57 e 59 por dentro, 56 e 58 pelos vidros; parede oeste comprimida em 0,37 m (pilares medidos em −14,862)','medida')
    reg('lab_divisoria','divisória do sul com janela interna e porta branca',[-14.793,-11.172,LS],'58 e 59 leem a janela com 0 a 3 cm de diferença; a parede (45,390) e a viga vista do corredor (45,427) saem de leituras separadas','medida')
    reg('lab_bancadas','4 bancadas duplas com computadores',[33.05,43.97],'bordas do tampo pelas 56, 57, 58 e 59 (±0,05 m); número de máquinas e cadeiras por contagem aproximada, posições em passo regular','estimada')
    reg('salas_sup_norte','salas ao norte da sala de música',[F,LE,M['SN_N'],MN],'duas portas escuras vistas do corredor; interior nunca fotografado','inferida')
    reg('sala_atras_janela','espaço atrás da janela interna',[F,LE,S1,SUS],'a foto mostra bancadas, ou o reflexo do próprio laboratório; profundidade não lida','inferida')

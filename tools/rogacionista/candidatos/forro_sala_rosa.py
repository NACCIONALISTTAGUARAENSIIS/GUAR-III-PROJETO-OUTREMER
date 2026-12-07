# Candidato para ajusta_render.py: forro da sala rosa (esfera 27).
# Forma vista nas vistas retilíneas e de zênite da 27: sanca rebaixada em todo o perímetro, viga reta leste-oeste ao
# norte da câmera e painéis mais altos entre elas. Paredes medidas: u -14,70 a -8,29, v 23,46 a 29,75.
U0,U1,V0,V1=-14.70,-8.29,23.46,29.75
NOMES=['zb','zc','wN','wS','wE','wW','vbs','vbn']   # fundo da sanca e da viga, painéis, larguras da sanca, bordas da viga
INICIO=[2.85,3.30,.6,.6,.6,.6,26.40,25.80]
PASSO=[.10,.15,.3,.3,.3,.3,.2,.2]
ESFERAS={27:(-180,180,5,85)}
ESCALA=.35;CANNY=(30,90);TRUNC=2.;PARTIDAS=4;MAXFEV=700
CAIXA_PERTO=(U0-2,U1+2,V0-2,V1+2,-.5,4.5)
CAIXA_FORA=(U0-.01,U1+.16,V0-.16,V1+.16,2.79,3.2)   # forro plano antigo (3,1) e faixas do topo das paredes
def q(a,b,c,d):return [a,b,c,a,c,d]
def caixa_baixo(u0,u1,v0,v1,z0,z1):
    L=q((u0,v0,z0),(u1,v0,z0),(u1,v1,z0),(u0,v1,z0))
    L+=q((u0,v0,z0),(u1,v0,z0),(u1,v0,z1),(u0,v0,z1))+q((u0,v1,z0),(u1,v1,z0),(u1,v1,z1),(u0,v1,z1))
    L+=q((u0,v0,z0),(u0,v1,z0),(u0,v1,z1),(u0,v0,z1))+q((u1,v0,z0),(u1,v1,z0),(u1,v1,z1),(u1,v0,z1))
    return L
def geom(p):
    zb,zc,wN,wS,wE,wW,vbs,vbn=p
    if zc<zb+.02 or min(wN,wS,wE,wW)<0 or vbs<vbn+.05:return []
    L=q((U0,V0,zc),(U1,V0,zc),(U1,V1,zc),(U0,V1,zc))
    zt=min(3.1,zb)
    for a,b in (((U0,V0),(U1,V0)),((U0,V1),(U1,V1)),((U0,V0),(U0,V1)),((U1,V0),(U1,V1))):L+=q((*a,zt),(*b,zt),(*b,zc),(*a,zc))
    L+=caixa_baixo(U0,U1,V0,V0+wN,zb,zc)+caixa_baixo(U0,U1,V1-wS,V1,zb,zc)+caixa_baixo(U0,U0+wW,V0,V1,zb,zc)+caixa_baixo(U1-wE,U1,V0,V1,zb,zc)
    L+=caixa_baixo(U0,U1,vbn,vbs,zb,zc)
    return L

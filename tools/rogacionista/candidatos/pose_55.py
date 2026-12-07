# Candidato para ajusta_render.py: pose da esfera 55 (sala de música) contra paredes, piso e corredor.
# O rumo gravado (358,1) deixa as linhas do forro giradas +5,6° na vista de zênite (as outras esferas ficam a menos de 1°).
# Retira o que foi medido a partir da própria 55 (violões, quadro, janelas): caixa interna da sala, sem tocar as paredes.
NOMES=['du','dv','dh'];INICIO=[0.,0.,-5.6];PASSO=[.15,.15,1.5]
ESFERAS={55:(-180,180,-50,30)}
ESCALA=.35;CANNY=(30,90);TRUNC=2.;PARTIDAS=3;MAXFEV=150
CAIXA_PERTO=(-17.,-7.,22.,34.,2.,7.5)
CAIXA_FORA=(-14.34,-9.62,25.2,31.1,3.42,6.32)
def geom(p):return []
def pose_delta(p):return {55:(p[0],p[1],0.,p[2])}

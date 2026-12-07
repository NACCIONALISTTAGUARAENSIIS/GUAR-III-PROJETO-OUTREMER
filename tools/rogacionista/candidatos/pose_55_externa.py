# Candidato para ajusta_render.py: posição e rumo da 55 só contra referências externas à sala de música, vistas na região
# da porta de vidro (az da foto 62 a 118): parede leste da sala/corredor (SUW), porta de vidro medida pela 54 (VAO_MUS),
# parede do ginásio e venezianas vistas pela porta. As paredes norte, sul e oeste da sala foram medidas pela própria 55
# e ficam fora da janela de comparação (andariam junto com ela).
NOMES=['du','dv','dh'];INICIO=[0.,0.,0.];PASSO=[.15,.15,1.5]
ESFERAS={55:(62,118,-40,8)}
ESCALA=.6;CANNY=(30,90);TRUNC=2.;PARTIDAS=4;MAXFEV=150
CAIXA_PERTO=(-16.,-6.,22.,34.,2.,7.)
CAIXA_FORA=(0,0,0,0,0,0)
def geom(p):return []
def pose_delta(p):return {55:(p[0],p[1],0.,p[2])}

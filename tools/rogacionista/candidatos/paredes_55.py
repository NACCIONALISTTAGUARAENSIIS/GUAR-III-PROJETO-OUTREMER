# Candidato para ajusta_render.py: paredes norte e sul da sala de música livres (posição em cada ponta), rumo da 55 fixo
# ou livre (variável RUMO_LIVRE). Testa a hipótese de parede oblíqua contra a de rumo errado (ver docs).
import os
RW,RE,ZU,ZUC=-14.35,-9.6,3.37,6.37
LIVRE=os.environ.get('RUMO_LIVRE')=='1'
NOMES=['vNo','vNl','vSo','vSl']+(['dh'] if LIVRE else []);INICIO=[25.375,25.375,30.925,30.925]+([0.] if LIVRE else []);PASSO=[.2,.2,.2,.2]+([1.5] if LIVRE else [])
ESFERAS={55:(-180,180,-50,30)}
ESCALA=.35;CANNY=(30,90);TRUNC=2.;PARTIDAS=3;MAXFEV=300
CAIXA_PERTO=(-17.,-7.,22.,34.,2.,7.5)
CAIXA_FORA=[(-14.34,-9.62,25.2,31.1,3.42,6.32),(-14.52,-9.58,25.2,25.4,3.36,6.38),(-14.52,-9.58,30.9,31.1,3.36,6.38)]
def q(a,b,c,d):return [a,b,c,a,c,d]
def geom(p):
    vNo,vNl,vSo,vSl=p[:4]
    return q((RW,vNo,ZU),(RE,vNl,ZU),(RE,vNl,ZUC),(RW,vNo,ZUC))+q((RW,vSo,ZU),(RE,vSl,ZU),(RE,vSl,ZUC),(RW,vSo,ZUC))
def pose_delta(p):return {55:(0.,0.,0.,p[4] if LIVRE else 0.)}

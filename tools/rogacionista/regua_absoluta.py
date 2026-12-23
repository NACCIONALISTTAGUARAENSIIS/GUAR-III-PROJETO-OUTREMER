# Altura do tripé por objetos do chão, em ângulos puros (23/12/2026). Uso: regua_absoluta.py
# **Limite:** cada resultado depende de um tamanho comercial suposto ou da inclinação de uma foto só, e eles não concordam (1,72 a 1,87 m). Para a escala do pátio vale calhas_patio.py, que não supõe tamanho nenhum.
# A escala do pátio foi posta pela câmera (1,75 m suposto), então nenhuma medida do pátio diz a altura verdadeira. Um objeto de tamanho conhecido no chão diz: na foto, comprimento/altura da câmera sai só de ângulos.
# 1) Tatame de EVA da esfera 36: placa de 1,00 m, nominal suposto. 2) Marca de solo dos extintores, a mesma em 9, 14, 16 (pátio), 31 e 36 (ginásio): compara o pátio com o ginásio sem supor o tamanho.
# Leituras em pixels de recortes de foto.py / rec.py, ±2 px.
import numpy as np,geo
from scipy.optimize import least_squares
def chao(e,a,el):  # ponto do chão em unidades da altura da câmera
    x,y=geo.foto_para_nivel(np.array([a],float),np.array([el],float),*geo.inclinacao(e));x,y=np.radians(x[0]),np.radians(y[0]);r=1/np.tan(-y);return np.array([r*np.cos(x),r*np.sin(x)])
# tatame: (coluna, fileira) → pixel no recorte 36, az −45 a 45, el −14 a −62, 1500 × 800
T={(0,0):(40,455),(1,0):(470,578),(2,0):(1065,570),(3,0):(1480,432),(0,1):(240,305),(1,1):(570,353),(2,1):(938,350),(3,1):(1262,291),(0,2):(372,190),(1,2):(612,213),(2,2):(885,212),(3,2):(1130,185),(1,3):(643,125),(2,3):(855,123),(3,3):(1045,104),(1,4):(662,62),(2,4):(835,60),(3,4):(990,52)}
K=list(T);G=np.array([chao(36,-45+.06*T[k][0],-14-.06*T[k][1]) for k in K]);I=np.array(K,float)
def f(p):  # malha quadrada: origem, passo e rumo; e a inclinação residual (2 ângulos pequenos) não entra
    c,s=np.cos(p[3]),np.sin(p[3]);return ((np.c_[p[0]+p[2]*(c*I[:,1]-s*I[:,0]),p[1]+p[2]*(s*I[:,1]+c*I[:,0])]-G)/np.hypot(*G.T)[:,None]).ravel()
s=least_squares(f,[.9,-.9,.55,0.],loss='soft_l1',f_scale=.01);C=np.linalg.pinv(s.jac.T@s.jac)*np.mean(s.fun**2);ps,dp=s.x[2],np.sqrt(C[2,2])
print(f'tatame (36): passo {ps:.4f} ± {dp:.4f} alturas de câmera; resíduo {np.sqrt(np.mean(s.fun**2))*100:.1f}% da distância → câmera a {1/ps:.3f} m do topo do tatame com placa de 1,00 m')
# separado por direção, para ver se a inclinação da foto distorce
for n,m in (('ao longo da largura',[((i,j),(i+1,j)) for i,j in K if (i+1,j) in T]),('ao longo do comprimento',[((i,j),(i,j+1)) for i,j in K if (i,j+1) in T])):
    d=[np.hypot(*(G[K.index(a)]-G[K.index(b)])) for a,b in m];print(f'   {n}: mediana {np.median(d):.4f} (de {min(d):.3f} a {max(d):.3f}, {len(d)} trechos) → {1/np.median(d):.3f} m')
def cel(x0,y0,a0,a1,e0,e1):return lambda x,y:(a0+(x-x0)/640*(a1-a0),e1-(y-y0)/480*(e1-e0))
M={14:(cel(640,0,-96,-64,-46,-28),dict(ext=[(718,108),None,(1213,360),(682,420)],verm=[(782,158),(1035,145),(1088,318),(782,357)])),
 9:(cel(0,480,-169,-156,-19,-14),dict(ext=[(55,652),(437,622),(570,818),(140,885)],verm=[(135,690),(390,660),(470,795),(190,830)])),
 16:(cel(640,480,155,171,-24,-16),dict(ext=[(682,750),(855,605),(1205,680),(1110,893)],verm=[(790,752),(880,650),(1130,705),(1055,835)])),
 31:(cel(1280,0,-162,-138,-37,-22),dict(ext=[(1352,215),None,None,(1548,437)],verm=[(1435,232),None,None,(1575,375)])),
 36:(cel(0,0,66,94,-50,-29),dict(ext=[(148,12),(548,42),None,None],verm=[(190,52),(477,72),None,None]))}
print('marca do extintor: lados em alturas de câmera (na ordem das quinas)')
for e,(c,D) in M.items():
    for n,Q in D.items():
        P=[None if q is None else chao(e,*c(*q)) for q in Q];d=[np.hypot(*(P[i]-P[(i+1)%4])) if P[i] is not None and P[(i+1)%4] is not None else np.nan for i in range(4)];print(f'  {e:2d} {n:5s}',np.round(d,3),'média %.3f'%np.nanmean(d))
# 3) pilares da parede do ginásio vistos da área coberta: módulo de 4,94 m, medido por dentro do ginásio na escala do vôlei oficial
a=lambda x,y:(-32+28*x/1500,-2-24*y/1285);b=lambda x,y:(-180+90*x/1500,10-50*y/833)
p=[chao(36,*a(*q)) for q in ((600,1178),(1210,462),(1373,247))];q=[chao(35,*b(*t)) for t in ((1283,762),(492,455),(322,336),(262,293))]
m=[float(np.hypot(*(p[i+1]-p[i]))) for i in range(2)]+[float(np.hypot(*(q[i+1]-q[i]))) for i in range(3)]
print('pilares do ginásio, vão em alturas de câmera: 36:',np.round(m[:2],3),' 35:',np.round(m[2:],3),'→ câmera (módulo 4,94):',np.round(4.94/np.array(m),3),'; mediana %.3f; placa do tatame nessa escala: %.3f m'%(np.median(4.94/np.array(m)),ps*np.median(4.94/np.array(m))))

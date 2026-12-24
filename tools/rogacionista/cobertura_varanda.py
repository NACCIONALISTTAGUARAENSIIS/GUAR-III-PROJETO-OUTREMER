# Altura das vigas da cobertura da varanda da entrada (24/12/2026): eixo da viga transversal no encontro com a parede e com a grade (v -40,98 e -45,82; -40,38 e -45,1 com FRENTE_NOVA=0).
# Duas contas por leitura: pelo rumo (onde o raio corta o plano da parede ou da grade) e pela planta (viga em u conhecido, distância horizontal). Uso: cobertura_varanda.py
# Leituras niveladas (az, el) em recortes de 12 a 30 px por grau, ±0,3 grau. A 5 entra com a pose livre de pose_esfera4.py, não com a de geo.py
import numpy as np,geo
VW,VG=(-40.98 if geo.FRENTE_NOVA else -40.38),-45.1+geo.FRENTE_DV;P={2:geo.pose(2),4:geo.pose(4),5:(-15.66,-42.40,84.93,1.75)}
L=[(2,'parede',-3.,155.,12.5),(2,'parede',-6.1,161.,9.1),(2,'parede',-9.2,164.5,7.1),
   (4,'parede',-3.,-113.,33.),(4,'parede',-6.1,-54.,25.5),(4,'parede',-9.2,-29.,17.),(4,'parede',.3,-150.,20.5),
   (5,'parede',-12.1,27.5,26.5),(5,'parede',-9.2,14.7,15.5),(5,'parede',-6.1,9.5,10.6),
   (4,'grade',-3.,111.5,33.),(4,'grade',-6.1,47.,25.),(4,'grade',-9.2,22.,16.),(4,'grade',.3,146.,18.5),
   (5,'grade',-12.1,-42.5,20.5),(5,'grade',-9.2,-26.,13.2),(5,'grade',-6.1,-18.,9.3)]
MON={-3.:-2.75,-6.1:-5.94,-9.2:-9.21,.3:.46,-12.1:-12.51} if geo.FRENTE_NOVA else {}  # as vigas estão nos montantes da grade
L=[(e,o,MON.get(u,u),a,b) for e,o,u,a,b in L]
R={}
for e,onde,ub,az,el in L:
    u,v,h,z=P[e];c=VW if onde=='parede' else VG;d=np.ravel(geo.direcao(np.array([az]),np.array([el]),h));t=(c-v)/d[1]
    zr=z+t*d[2];zp=z+np.hypot(ub-u,c-v)*np.tan(np.radians(el));R.setdefault((onde,e),[]).append((zr,zp))
    print(f'esfera {e} {onde:6s} viga u {ub:6.1f}: pelo rumo u {u+t*d[0]:6.2f} z {zr:.2f} | pela planta z {zp:.2f}')
for k,x in R.items():x=np.array(x);print(k[0],'esfera',k[1],'mediana pelo rumo %.2f, pela planta %.2f'%tuple(np.median(x,0)))

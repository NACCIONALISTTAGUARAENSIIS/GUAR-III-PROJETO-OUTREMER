# Converte pixels de um recorte equirretangular (como os de sobrepoe.py) em pontos de um plano horizontal z = Z0:
# desfaz a inclinação da foto, gira pelo rumo da esfera e intersecta o raio com o plano.
# Uso: raio_plano.py esfera az0 az1 el0 el1 largura altura Z0 "x,y x,y ..."
import sys,json,math,numpy as np
e=int(sys.argv[1]);a0,a1,e0,e1=map(float,sys.argv[2:6]);Wc,Hc=map(float,sys.argv[6:8]);Z0=float(sys.argv[8]);AX=83.1
INC=json.load(open('data/rogacionista/inclinacao.json'));A,B=INC[str(e)]['A'],INC[str(e)]['B']
u,v,h,z=json.load(open('data/rogacionista/poses_entrada.json'))[str(e)]
for t in sys.argv[9].split():
    x,y=map(float,t.split(','));azp=a0+x/Wc*(a1-a0);elp=e1-y/Hc*(e1-e0)
    az,el=azp,elp
    for _ in range(5):  # inversão da correção de inclinação (sobrepoe: az_p = az + tan(el)(A cos r + B sin r), el_p = el + B cos r - A sin r)
        r=math.radians(az);el=elp-(B*math.cos(r)-A*math.sin(r));az=azp-math.tan(math.radians(el))*(A*math.cos(r)+B*math.sin(r))
    th=math.radians(az-AX+h);d=(Z0-z)/math.tan(math.radians(el))
    print(f'  ({x:.0f},{y:.0f}) rumo {az+h:6.1f} elev {el:5.1f} → u {u+d*math.cos(th):6.2f}  v {v+d*math.sin(th):6.2f}')

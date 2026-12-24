# Regrava x, y, z e rumo das esferas no esferas.json do visualizador com as poses de hoje (geo.pose); o resto do arquivo não muda. Sem --grava, só lista as diferenças.
# Uso: poses_visualizador.py CAMINHO/esferas.json [--grava]      Rodar sempre que uma pose mudar e subir o ?v= do esferas.json em visualizador.html.
# Motivo (24/12/2026): o arquivo era de 11/11/2026 e 37 das 60 esferas estavam fora do lugar (até 1,14 m e 6,8 graus): ao alternar foto e modelo, os dois não casavam, e o defeito parecia do modelo.
import sys,json,os,numpy as np,geo
q=sys.argv[1];j=json.load(open(q));n=0
for s in j['e']:
    u,v,h,z=geo.pose(s['i']);x,y,w=(float(a) for a in geo.W3(np.array([u,v,z])));d=float(np.hypot(s['x']-x,s['z']-w));dy=y-s['y'];dh=(h-s['h']+180)%360-180
    if d>.005 or abs(dy)>.005 or abs(dh)>.05:n+=1;print('esfera %2d: %.2f m em planta, %+.2f m em altura, %+.2f graus'%(s['i'],d,dy,dh))
    s.update(x=x,y=y,z=w,h=h)
print(n,'esferas diferentes de',len(j['e']))
if '--grava' in sys.argv and n:
    with open(q+'.tmp','w') as f:json.dump(j,f,ensure_ascii=False)
    os.replace(q+'.tmp',q);print('gravado')

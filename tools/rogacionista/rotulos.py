import json,math,sys,numpy as np
from PIL import Image,ImageDraw
O=sys.argv[1];d=np.load(f'{O}/rog/final_f.npz');P=d['P'];PF=json.load(open(f'{O}/rog/poses_finais.json'));o=json.load(open(f'{O}/rog/ordem_folha.json'));cat=json.load(open(f'{O}/rog/catalogo.json'));inv=json.load(open(f'{O}/rog/inventario.json'));E=json.load(open(f'{O}/rog/contorno_gdf.json'))
s=11;x0,x1,y0,y1=-30,44,-60,52;W=int((x1-x0)*s);H=int((y1-y0)*s)
for n,(zl,zh) in enumerate(((.6,2.3),(3.95,5.65))):
    m=(P[:,2]>zl)&(P[:,2]<zh);i=((P[m,0]-x0)*s).astype(int);j=((y1-P[m,1])*s).astype(int);im=np.zeros((H,W));ok=(i>=0)&(i<W)&(j>=0)&(j<H);np.add.at(im,(j[ok],i[ok]),1);g=255-np.clip(im*30,0,190);I=Image.fromarray(g.astype('u1')).convert('RGB');D=ImageDraw.Draw(I);T=lambda a,b:((a-x0)*s,(y1-b)*s)
    for r in E:D.line([T(*c) for c in r],fill=(30,160,90),width=2)
    for c in cat:
        if c['nivel']!=n:continue
        p=PF[c['id']];a,b=T(p['x'],p['y']);h=math.radians(p['h']);D.line([a,b,a+math.sin(h)*16,b-math.cos(h)*16],fill=(230,120,0),width=2);D.ellipse([a-3,b-3,a+3,b+3],outline=(20,90,200),width=2);D.text((a+4,b-5),str(c['i']),fill=(200,0,0))
    D.text((8,6),f'nivel {n} | numero=esfera | traco laranja=rumo (centro da foto) | verde=GDF',fill='black');I.save(f'{O}/an/rot_n{n}.png')

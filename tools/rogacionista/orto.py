import json,math,io,sys,urllib.request,urllib.parse,numpy as np
from PIL import Image,ImageDraw
O=sys.argv[1];R=O+'/rog';inv=json.load(open(R+'/inventario.json'));PF=json.load(open(R+'/poses_finais.json'));cat=json.load(open(R+'/catalogo.json'));E=json.load(open(R+'/contorno_gdf.json'))
la0=np.mean([v['lat'] for v in inv.values()]);lo0=np.mean([v['lon'] for v in inv.values()]);kx=111320*math.cos(math.radians(la0));ky=110600
x0,x1,y0,y1=-32,48,-64,54;bb=(lo0+x0/kx,la0+y0/ky,lo0+x1/kx,la0+y1/ky);S=13;W,H=int((x1-x0)*S),int((y1-y0)*S)
B='https://www.geoservicos.ide.df.gov.br/arcgis/rest/services'
T=lambda a,b:((a-x0)*S,(y1-b)*S)
for nome,sv in (('2016','Imagens/FOTO_2016'),('2021','Imagens/2021_50CM')):
    for fmt in ('jpg','png'):
        u=f'{B}/{sv}/ImageServer/exportImage?'+urllib.parse.urlencode(dict(bbox=','.join(map(str,bb)),bboxSR=4326,imageSR=4326,size=f'{W},{H}',format=fmt,f='image'))
        try:
            im=Image.open(io.BytesIO(urllib.request.urlopen(u,timeout=90).read())).convert('RGB');break
        except Exception as e:
            im=None;print(nome,fmt,str(e)[:80])
    if im is None:continue
    im.save(f'{R}/orto_{nome}.jpg',quality=88);D=ImageDraw.Draw(im)
    for r in E:D.line([T(*c) for c in r],fill=(60,255,120),width=2)
    for c in cat:
        p=PF[c['id']];a,b=T(p['x'],p['y']);col=(255,40,40) if c['nivel']==0 else (255,200,0);D.ellipse([a-4,b-4,a+4,b+4],outline=col,width=2);D.text((a+5,b-5),str(c['i']),fill=col)
    im.save(f'{O}/an/orto_{nome}.jpg',quality=88);print(nome,im.size)
# coberturas e edificações do GDF no lote
q=urllib.parse.urlencode(dict(geometry=','.join(map(str,bb)),geometryType='esriGeometryEnvelope',inSR=4326,spatialRel='esriSpatialRelIntersects',where='1=1',outFields='*',returnGeometry='true',outSR=4326,f='json'))
for l,n in ((3,'cobertura'),):
    r=json.load(urllib.request.urlopen(f'{B}/Publico/IDEDF/MapServer/{l}/query?{q}',timeout=90));fs=r.get('features',[]);print(n,len(fs),r.get('error'));G=[]
    for f in fs:
        for ri in f['geometry']['rings']:G.append(dict(a=f['attributes'].get('cb_area'),ciu=f['attributes'].get('cb_ciu'),r=[((a-lo0)*kx,(b-la0)*ky) for a,b in ri]))
    json.dump(G,open(f'{R}/coberturas.json','w'));print('áreas',sorted([round(g['a'] or 0) for g in G])[-8:])

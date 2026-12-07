# Fotos aéreas do GDF no referencial do prédio (u,v), com as camadas do cadastro. Uso: aereas.py O
import json,math,io,sys,urllib.request,urllib.parse,numpy as np,cv2
from PIL import Image
O=sys.argv[1];R=O+'/rog';inv=json.load(open(R+'/inventario.json'));la0=np.mean([v['lat'] for v in inv.values()]);lo0=np.mean([v['lon'] for v in inv.values()]);kx=111320*math.cos(math.radians(la0));ky=110600;a=math.radians(83.1);ux,uy=math.sin(a),math.cos(a);vx,vy=math.cos(a),-math.sin(a)
B='https://www.geoservicos.ide.df.gov.br/arcgis/rest/services';print('origem',la0,lo0)
x0,x1,y0,y1=-70,70,-85,85;PX=.1
def baixa(sv,x0,x1,y0,y1,w,h,fmt):
    u=f'{B}/{sv}/ImageServer/exportImage?'+urllib.parse.urlencode(dict(bbox=f'{lo0+x0/kx},{la0+y0/ky},{lo0+x1/kx},{la0+y1/ky}',bboxSR=4326,imageSR=4326,size=f'{w},{h}',format=fmt,f='image'))
    return np.array(Image.open(io.BytesIO(urllib.request.urlopen(u,timeout=120).read())).convert('RGB'))
out={}
for nome,sv,fmt,gsd in (('2016','Imagens/FOTO_2016','jpg',.1),('2021','Imagens/2021_50CM','png',.25)):
    tx=int(120);ty=int(80);lin=[]
    for yt in np.arange(y1,y0,-ty):
        col=[]
        for xt in np.arange(x0,x1,tx):
            for tent in range(3):
                try:
                    im=baixa(sv,xt,xt+tx,yt-ty,yt,int(tx/gsd),int(ty/gsd),fmt);break
                except Exception as e:
                    im=None;f2=('png' if fmt=='jpg' else 'jpg')
                    try:
                        im=baixa(sv,xt,xt+tx,yt-ty,yt,int(tx/gsd),int(ty/gsd),f2);break
                    except Exception as e2:print(nome,xt,yt,str(e2)[:60])
            col.append(im if im is not None else np.zeros((int(ty/gsd),int(tx/gsd),3),'u1'))
        lin.append(np.concatenate(col,1))
    M=np.concatenate(lin,0);X1=x0+M.shape[1]*gsd;Y0=y1-M.shape[0]*gsd;print(nome,M.shape,X1,Y0)
    # reamostra para (u,v), 12 px/m
    S=12;U0,U1,V0,V1=-45,45,-75,50;Nu,Nv=(U1-U0)*S,(V1-V0)*S;I,J=np.meshgrid(U0+(np.arange(Nu)+.5)/S,V0+(np.arange(Nv)+.5)/S);E=I*ux+J*vx;N=I*uy+J*vy;mx=((E-x0)/gsd).astype('f4');my=((y1-N)/gsd).astype('f4');o=cv2.remap(M[...,::-1],mx,my,cv2.INTER_LINEAR);cv2.imwrite(f'{R}/aerea_uv_{nome}.png',o);print('uv',o.shape)
q=urllib.parse.urlencode(dict(geometry=f'{lo0-70/kx},{la0-85/ky},{lo0+70/kx},{la0+85/ky}',geometryType='esriGeometryEnvelope',inSR=4326,spatialRel='esriSpatialRelIntersects',where='1=1',outFields='*',returnGeometry='true',outSR=4326,f='json'))
C={}
for nome,sv,l in (('edificacao','Publico/CADASTRO_TERRITORIAL',5),('lote','Publico/CADASTRO_TERRITORIAL',10),('muro','Publico/CADASTRO_TERRITORIAL',0),('cobertura','Publico/CADASTRO_TERRITORIAL',2),('pavimento','Publico/CADASTRO_TERRITORIAL',4),('marquise','Publico/CADASTRO_TERRITORIAL',3),('telheiro','Publico/CADASTRO_TERRITORIAL',7)):
    try:
        r=json.load(urllib.request.urlopen(f'{B}/{sv}/MapServer/{l}/query?{q}',timeout=90));fs=r.get('features',[]);G=[]
        for f in fs:
            g=f['geometry'];rs=g.get('rings') or g.get('paths') or []
            for ri in rs:
                pts=[];
                for a_,b_ in ri:
                    E=(a_-lo0)*kx;N=(b_-la0)*ky;pts.append((E*ux+N*uy,E*vx+N*vy))
                G.append(dict(p=pts,at={k:v for k,v in f['attributes'].items() if k in('ed_pav','ed_geom_apr','pv_pav','pv_proj','pv_fonte','pv_ciu','ed_ciu','lt_ciu','cb_area','cb_ciu')}))
        C[nome]=G;print(nome,len(G),r.get('error'))
    except Exception as e:print(nome,'erro',str(e)[:90])
json.dump(C,open('data/rogacionista/cadastro_uv.json','w'))

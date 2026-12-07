# Fotos aéreas do GDF sem distorção: a extensão devolvida pelo servidor é conferida e os pixels são quadrados em graus (armadilha registrada: senão o raster sai desregistrado).
# Gera, em (u,v) de cadastro (sem deslocamento), rog/aerea2_{ano}.png a 20 px/m. Uso: aerea_certa.py O
import json,math,io,sys,urllib.request,urllib.parse,numpy as np,cv2
import geo  # geometria canônica (inclinação exata, rumo do eixo, poses)
from PIL import Image
O=sys.argv[1];R=O+'/rog';inv=json.load(open(R+'/inventario.json'));la0=np.mean([v['lat'] for v in inv.values()]);lo0=np.mean([v['lon'] for v in inv.values()]);kx=111320*math.cos(math.radians(la0));ky=110600;ux,uy,vx,vy=geo.UX,geo.UY,geo.VX,geo.VY;B='https://www.geoservicos.ide.df.gov.br/arcgis/rest/services'
print('kx/ky',kx/ky)
U0,U1,V0,V1=-60.,60.,-85.,70.;S=20
cor=[(U0,V0),(U1,V0),(U1,V1),(U0,V1)];E=[p[0]*ux+p[1]*vx for p in cor];N=[p[0]*uy+p[1]*vy for p in cor];lo_a,lo_b=lo0+(min(E)-3)/kx,lo0+(max(E)+3)/kx;la_a,la_b=la0+(min(N)-3)/ky,la0+(max(N)+3)/ky
for nome,sv,gsd,fmts in (('2016','Imagens/FOTO_2016',.1,('jpg','png')),('2021','Imagens/2021_50CM',.25,('png',))):
    dg=gsd/ky;nl=int((la_b-la_a)/dg);nc=int((lo_b-lo_a)/dg);M=np.zeros((nl,nc,3),'u1');T=1000
    for r0 in range(0,nl,T):
        for c0 in range(0,nc,T):
            r1=min(nl,r0+T);c1=min(nc,c0+T);bb=(lo_a+c0*dg,la_b-r1*dg,lo_a+c1*dg,la_b-r0*dg);q=dict(bbox=','.join(f'{x:.9f}' for x in bb),bboxSR=4326,imageSR=4326,size=f'{c1-c0},{r1-r0}');J=None
            try:
                J=json.load(urllib.request.urlopen(f'{B}/{sv}/ImageServer/exportImage?'+urllib.parse.urlencode(dict(q,format=fmts[0],f='json')),timeout=120))
            except Exception as e:print('json',str(e)[:60])
            ok=False
            for fmt in fmts:
                try:
                    im=np.array(Image.open(io.BytesIO(urllib.request.urlopen(f'{B}/{sv}/ImageServer/exportImage?'+urllib.parse.urlencode(dict(q,format=fmt,f='image')),timeout=120).read())).convert('RGB'));ok=True;break
                except Exception as e:pass
            if not ok:print('falhou',nome,r0,c0);continue
            if J and 'extent' in J and r0==0 and c0==0:
                ex=J['extent'];print(nome,'pedido',[round(x,7) for x in bb],'devolvido',[round(ex[k],7) for k in('xmin','ymin','xmax','ymax')],J.get('width'),J.get('height'))
            M[r0:r0+im.shape[0],c0:c0+im.shape[1]]=im[:r1-r0,:c1-c0]
    Nu,Nv=int((U1-U0)*S),int((V1-V0)*S);I,J_=np.meshgrid(U0+(np.arange(Nu)+.5)/S,V0+(np.arange(Nv)+.5)/S);Ea=I*ux+J_*vx;Na=I*uy+J_*vy;lo=lo0+Ea/kx;la=la0+Na/ky;o=cv2.remap(M[...,::-1],((lo-lo_a)/dg).astype('f4'),((la_b-la)/dg).astype('f4'),cv2.INTER_LINEAR);cv2.imwrite(f'{R}/aerea2_{nome}.png',o);print(nome,o.shape,M.shape)

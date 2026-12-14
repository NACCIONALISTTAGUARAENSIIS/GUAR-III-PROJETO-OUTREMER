# triagem_fc.py $O relatorio.txt secao(A|B) n0 n1 GLB saida_prefixo (14/12/2026): pranchas para triar a saída de fotoconsistencia.py.
# Para cada grupo n0..n1-1 da seção, duas esferas que o veem (A: as que discordam; B: as duas primeiras), cada uma com a foto e o modelo
# na mesma janela de nível (cruz no centro do grupo; meia-janela de 4 a 14° conforme a distância). Cada grupo tem de ser olhado.
import sys,re,json,numpy as np,open3d as o3d
from PIL import Image,ImageDraw
import geo
from cena_glb import cena,monta
O=sys.argv[1];K=json.load(open(f'{O}/rog/ordem_folha.json'))
rel,sec,n0,n1,G,pref=sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]),sys.argv[6],sys.argv[7]
txt=open(rel,encoding='utf-8').read();blk=txt.split('== '+sec+')')[1].split('\n== ')[0].strip().split('\n')[1:]
_,CC,TT=cena(G);sc=monta(TT);N=240;M=10.
def patch(e,q):
    u,v,h,z=geo.pose(e);az0,el0=[float(x) for x in geo.az_el_de(q[0],q[1],q[2],u,v,h,z)];A,B=geo.inclinacao(e)
    L=np.linalg.norm(np.array(q)-[u,v,z]);m=max(4.,min(14.,M*6/max(L,1)))
    aa=az0+np.linspace(-m,m,N);ee=el0+np.linspace(m,-m,N);AZ,EL=np.meshgrid(aa,ee)
    im=Image.open(f'{O}/rog/eqr/{K[e]}.jpg').convert('RGB');W,H=im.size;F=np.asarray(im)
    azp,elp=geo.nivel_para_foto(AZ.ravel(),EL.ravel(),A,B);x,y=geo.foto_px(azp,elp,W,H);x=np.clip(np.asarray(x).astype(int),0,W-1);y=np.clip(np.asarray(y).astype(int),0,H-1)
    a=Image.fromarray(F[y,x].reshape(N,N,3))
    D=geo.direcao(AZ.ravel(),EL.ravel(),h).astype('f4');r=sc.cast_rays(o3d.core.Tensor(np.concatenate([np.tile(np.array([u,v,z],'f4'),(len(D),1)),D],1)))
    t=r['t_hit'].numpy();p=r['primitive_ids'].numpy();c=np.zeros((len(D),3));ok=np.isfinite(t);c[ok]=CC[p[ok]]**(1/2.2);c[~ok]=(1,0,1)
    n=r['primitive_normals'].numpy();c[ok]*=(.6+.4*np.abs(n@np.array([.3,.5,.8])))[ok,None]
    b=Image.fromarray((np.clip(c,0,1)*255).astype(np.uint8).reshape(N,N,3))
    for i in (a,b):
        d=ImageDraw.Draw(i);d.line([(N/2-10,N/2),(N/2+10,N/2)],fill=(255,0,0));d.line([(N/2,N/2-10),(N/2,N/2+10)],fill=(255,0,0))
    return a,b,L,m
for gi in range(n0,min(n1,len(blk))):
    l=blk[gi];f=lambda k:[float(x) for x in re.search(k+r' (-?[\d.]+)\.\.(-?[\d.]+)',l).groups()]
    U,V,Z=f('u'),f('v'),f('z');q=(sum(U)/2,sum(V)/2,sum(Z)/2)
    if sec=='A':es=[int(x) for x in re.findall(r'esfera (\d+) vê',l)]
    else:es=[int(x) for x in re.findall(r'(\d+):',l.split('esferas')[1])][:2]
    fr=Image.new('RGB',(4*N,N+16),(0,0,0));d=ImageDraw.Draw(fr)
    for k,e in enumerate(es[:2]):
        a,b,L,m=patch(e,q);fr.paste(a,(2*k*N,16));fr.paste(b,((2*k+1)*N,16));d.text((2*k*N+3,2),f'g{gi} esf {e} {L:.1f} m ±{m:.0f}°',fill=(255,255,0))
    d.text((2*N+N+3,2),f'({q[0]:.1f}; {q[1]:.1f}; {q[2]:.1f})',fill=(0,255,255))
    fr.save(f'{pref}_{gi:03d}.jpg',quality=85)
    print(gi,es,q,l.strip()[:150])

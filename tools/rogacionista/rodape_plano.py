# Rodapé de uma parede pela retificação num plano vertical suposto (u = c ou v = c), sem marcar a olho:
# em cada coluna procura a transição parede → piso (maior gradiente vertical, na faixa de z dada), ajusta uma reta robusta
# (RANSAC) e converte para a posição real da parede em planta pela relação exata d = d0·h/(z_c − z_ret), onde d0 é a
# distância suposta do plano, z_c a altura da câmera usada na retificação e h a altura real da câmera acima do piso.
# Imprime a reta da parede em planta (posição em duas pontas e ângulo) e grava a imagem com os pontos usados.
# Uso: rodape_plano.py O esfera u=-14.35|v=30.2 a0 a1 zmin zmax h [px_por_m=120]
import sys,os,json,math,subprocess,numpy as np,cv2
import geo  # geometria canônica (inclinação exata, rumo do eixo, poses)
O,e,pl=sys.argv[1],int(sys.argv[2]),sys.argv[3];a0,a1,zmin,zmax,h=map(float,sys.argv[4:9]);S=float(sys.argv[9]) if len(sys.argv)>9 else 120.
z0,z1=2.6,5.6;sai=f'{O}/sr/rod_{e}_{pl}.png'
subprocess.run([sys.executable,'tools/rogacionista/retifica_plano.py',O,str(e),pl,str(a0),str(a1),str(z0),str(z1),str(S),sai],check=True,env=dict(os.environ,SEMGRADE='1'),capture_output=True)
su,sv,sh,zc=geo.pose(e)
eixo,val=pl.split('=');val=float(val);d0=abs(val-(su if eixo=='u' else sv))
im=cv2.imread(sai);g=cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype('f8'),(0,0),1.5);gy=np.gradient(g,axis=0)
ys=np.arange(im.shape[0]);zz=z1-ys/S;faixa=(zz>=zmin)&(zz<=zmax);P=[]
for x in range(0,im.shape[1],3):
    col=np.abs(gy[:,max(0,x-1):x+2].mean(1));col[~faixa]=0
    k=int(np.argmax(col))
    if col[k]>4:P.append((a0+x/S,zz[k],x,k))
P=np.array(P);rng=np.random.default_rng(0);melhor=None
for _ in range(400):
    i,j=rng.choice(len(P),2,replace=False)
    if abs(P[i,0]-P[j,0])<.3:continue
    m=(P[j,1]-P[i,1])/(P[j,0]-P[i,0]);b=P[i,1]-m*P[i,0];r=np.abs(P[:,1]-(m*P[:,0]+b));n=(r<.015).sum()
    if melhor is None or n>melhor[0]:melhor=(n,m,b)
n,m,b=melhor;k=np.abs(P[:,1]-(m*P[:,0]+b))<.015;A=np.polyfit(P[k,0],P[k,1],1);m,b=A
def pos(a):  # posição real da parede (coordenada perpendicular) na abscissa a do plano
    zr=m*a+b;d=d0*h/(zc-zr);sg=1 if val>(su if eixo=='u' else sv) else -1;return (su if eixo=='u' else sv)+sg*d
ae,ad=P[k,0].min(),P[k,0].max();pe,pd=pos(ae),pos(ad)
ang=math.degrees(math.atan2(pd-pe,ad-ae))
print(f'esfera {e}, plano {pl}: {k.sum()} de {len(P)} colunas na reta; rodapé z_ret {m*ae+b:.3f} a {m*ad+b:.3f}; parede real em {pe:.3f} ({"v" if eixo=="u" else "u"}={ae:.2f}) e {pd:.3f} ({"v" if eixo=="u" else "u"}={ad:.2f}); ângulo {ang:+.2f}° em relação ao eixo')
# OBS_SAIDA=arquivo.jsonl e OBS_ROTULO=plano: grava cada ponto da reta como direção bruta (rumo relativo à esfera e
# elevação, sem inclinação), para o ajuste conjunto (ajuste_ala.py); a pose usada só serve para reconstruir o raio
if os.environ.get('OBS_SAIDA'):
    with open(os.environ['OBS_SAIDA'],'a') as fo:
        for a_,z_ in P[k][::2,:2]:
            X=np.array([val,a_,z_]) if eixo=='u' else np.array([a_,val,z_]);d=X-np.array([su,sv,zc])
            az=(math.degrees(math.atan2(d[1],d[0]))+geo.AX-sh);el=math.degrees(math.atan2(d[2],math.hypot(d[0],d[1])))
            fo.write(json.dumps(dict(esf=e,az=round(az,4),el=round(el,4),tipo='piso',eixo='v' if eixo=='v' else 'u',plano=os.environ['OBS_ROTULO']))+'\n')
for x,y in P[k][:,2:4].astype(int):cv2.circle(im,(x,y),2,(0,255,0),-1)
cv2.imwrite(sai.replace('.png','_r.png'),im)

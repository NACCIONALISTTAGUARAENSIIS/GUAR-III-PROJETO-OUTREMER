# Altura da câmera acima do piso pela razão das elevações de uma porta (folha de altura H conhecida), sem depender da
# distância: h = H·tan(−e_base)/(tan e_topo − tan e_base); conferência pela maçaneta (altura hm suposta):
# h = (H + r·hm)/(1 + r), r = −tan e_topo / tan e_maçaneta.
# Lê o perfil vertical de intensidade numa faixa estreita de colunas no meio da folha, numa vista retilínea de alta
# resolução (sem grade), e converte cada linha em elevação pela geometria exata da vista (inclinação da foto corrigida).
# As transições (claro→escuro no topo, escuro→claro na base) são procuradas perto das elevações aproximadas dadas.
# Uso: altura_porta.py O esfera rumo_centro el_topo_aprox el_base_aprox [H=2.10]
import sys,os,json,math,subprocess,numpy as np,cv2
O,e,rumo,et0,eb0=sys.argv[1],int(sys.argv[2]),*map(float,sys.argv[3:6]);H=float(sys.argv[6]) if len(sys.argv)>6 else 2.10
elc=(et0+eb0)/2;fov=max(8.,(et0-eb0)*1.6);N=1400;F=N/2/math.tan(math.radians(fov/2))
sai=f'{O}/sr/ap_{e}_{rumo:.1f}.png'
subprocess.run([sys.executable,'tools/rogacionista/vista_ret.py',O,str(e),'dir',str(rumo),str(elc),str(fov),sai],check=True,env=dict(os.environ,SEMGRADE='1'),capture_output=True)
im=cv2.imread(sai,0).astype('f8')
def el_de_y(y):return elc-math.degrees(math.atan((y-N/2)/F))   # coluna central: elevação exata nessa coluna
c0=N//2-6;perf=im[:,c0:c0+12].mean(1);ps=np.convolve(perf,np.ones(5)/5,'same');g=np.gradient(ps)
def acha(el_aprox,sinal,jan=1.2):
    y0=int(N/2-F*math.tan(math.radians(el_aprox-elc)));r=int(F*math.tan(math.radians(jan)))
    a,b=max(2,y0-r),min(N-3,y0+r);k=a+int(np.argmax(sinal*g[a:b]));return k,el_de_y(k)
yt,et=acha(et0,-1)   # topo: de claro (acima) para escuro (folha) = intensidade cai ao descer
yb,eb=acha(eb0,+1)   # base: de escuro para claro
h=H*math.tan(math.radians(-eb))/(math.tan(math.radians(et))-math.tan(math.radians(eb)))
d=h/math.tan(math.radians(-eb))
print(f'esfera {e}: topo da folha y={yt} el {et:+.3f}°, base y={yb} el {eb:+.3f}° → câmera a {h:.3f} m do piso, porta a {d:.2f} m (H={H})')
cv2.imwrite(sai.replace('.png','_marc.png'),cv2.line(cv2.line(cv2.cvtColor(im.astype(np.uint8),cv2.COLOR_GRAY2BGR),(0,yt),(N,yt),(0,0,255),1),(0,yb),(N,yb),(0,255,0),1))

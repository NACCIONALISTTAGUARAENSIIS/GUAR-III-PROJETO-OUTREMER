# Altura de câmera das esferas do mezanino pelos pedestais das colunas vermelhas do pátio (1,7 × 1,7 × 0,5 m, posições ajustadas em ajuste_patio.json).
# Para cada pedestal visível, lê na foto (inclinação descontada) a aresta de baixo e a de cima da face voltada para a câmera; com a distância horizontal conhecida até essa face, cada aresta dá uma altura de câmera: zc = d·tan|el_base| e zc = 0,5 + d·tan|el_topo|. As duas precisam concordar.
# Uso: altura_por_pedestal.py O [esferas]
import sys,json,math,numpy as np,cv2
O=sys.argv[1];ES=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else [43,44,45,46,47,48,10,12,13,14,15,16]
K=json.load(open(f'{O}/rog/ordem_folha.json'));INC=json.load(open('data/rogacionista/inclinacao.json'));A=json.load(open('data/rogacionista/ajuste_patio.json'));AX=83.1;C=A['pontos'];HP=.5;MP=.85
def face(su,sv,u,v):
    "ponto da face do pedestal mais próxima no raio até o centro, e distância horizontal"
    du,dv=u-su,v-sv;L=math.hypot(du,dv);best=None
    for (a,b,ax_) in ((u-MP,None,'u'),(u+MP,None,'u'),(None,v-MP,'v'),(None,v+MP,'v')):
        t=((a-su)/du) if ax_=='u' and abs(du)>1e-6 else (((b-sv)/dv) if ax_=='v' and abs(dv)>1e-6 else None)
        if t is None or t<=0 or t>=1:continue
        pu,pv=su+t*du,sv+t*dv
        if abs(pu-u)<=MP+1e-6 and abs(pv-v)<=MP+1e-6 and (best is None or t<best[0]):best=(t,pu,pv)
    return best[1],best[2],best[0]*L
R={}
for e in ES:
    su,sv,sh=A['esferas'][str(e)];Ai,Bi=(-.75,.67) if e==46 else (INC[str(e)]['A'],INC[str(e)]['B']);im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg').astype('f4');H,W=im.shape[:2];zs=[]
    for c in ('C1','C2','C3','C4','C5','C6'):
        u,v,_=C[c];pu,pv,d=face(su,sv,u,v);th=math.degrees(math.atan2(v-sv,u-su));az=(th+AX-sh+180)%360-180
        # meia largura angular do pedestal e da coluna: lê-se ao lado da coluna, onde só há pedestal
        dang=math.degrees(math.atan2(.55,math.hypot(u-su,v-sv)))
        els=np.arange(-80,-3,.02);prof=[]
        for da in (-dang,dang):
            a_=az+da;r=math.radians(a_);el2=els+Bi*math.cos(r)-Ai*math.sin(r);az2=a_+np.tan(np.radians(els))*(Ai*math.cos(r)+Bi*math.sin(r))
            x=((az2+180)/360*W).astype('f4');y=((90-el2)/180*H).astype('f4');prof.append(cv2.remap(im,x[None],y[None],cv2.INTER_LINEAR)[0])
        p=np.median(np.array(prof),axis=0);g=np.linalg.norm(np.gradient(cv2.GaussianBlur(p,(1,7),0),axis=0),axis=1)
        # janela plausível: câmera entre 1,2 e 6 m
        def janela(z0,z1,h):return (els<-math.degrees(math.atan2(z0-h,d)))&(els>-math.degrees(math.atan2(z1-h,d)))
        if e>=43:zl,zh=4.2,5.8
        else:zl,zh=1.4,2.2
        mb=janela(zl,zh,0.);mt=janela(zl,zh,HP)
        if not mb.any() or not mt.any():continue
        ib=np.argmax(np.where(mb,g,0));it=np.argmax(np.where(mt,g,0))
        zb=d*math.tan(math.radians(-els[ib]));zt=HP+d*math.tan(math.radians(-els[it]))
        zs.append((c,round(d,2),round(float(els[ib]),2),round(float(els[it]),2),round(zb,2),round(zt,2),round(float(g[ib]),0),round(float(g[it]),0)))
    R[e]=zs;print(e,'(face, d, el_base, el_topo, zc pela base, zc pelo topo, força base, força topo)');[print('   ',z) for z in zs]

# Guarda-corpo e mureta oeste do patamar vistos pela 48 e pela 49 (23/12/2026): plano, pé da mureta e alturas num ajuste só, com 10 peças horizontais, 3 prumos, a borda do piso e a última faixa da passarela (nº 30).
# A distância da 48 ao patamar entra livre: presa ao valor do pátio, ela punha a guarda em −19,45 e deixava a borda do piso com 0,7° de resíduo. Trabalha no referencial da 49, com o patamar em ZP (a altura do modelo não entra).
# Uso: guarda_oeste.py [folga da pose em graus, padrão 0.1]
import numpy as np,geo,sys
from scipy.optimize import least_squares
N=['viga_topo','viga_pé','barra1','barra2','barra3','barra4','painel_topo','corrimao','painel_pé','prumo_pé']
E49=[5.26,2.37,-1.4,-5.79,-9.95,-14.37,-16.0,-20.68,-27.74,-29.37];E48=[-1.84,-2.36,-3.49,-4.5,-5.57,-6.65,-7.27,-8.27,-10.36,-10.91]
AZ={49:(-187.47,-172.53,-157.47),48:(-184.89,-181.12,-177.36)};A0={49:-172.53,48:-181.12}
P={e:np.array(geo.pose(e)) for e in (48,49)};P[48][3]=2.54+5.206-2.668;P[49][3]=2.54+1.94;P[49][1]=-3.53;P[48][0]=-4.55;LIVRE=float(sys.argv[1]) if len(sys.argv)>1 else .1  # patamar em 2,54 só por convenção: as câmeras ficam 2,538 (48) e 1,940 m (49) acima dele
def vis(e,x,p):
    u,v,h,z=P[e];k=0 if e==49 else 3;u=u+x[k+2];d=np.array(p)-[u,v,z]
    r=geo.direcao(0.,0.,h);r0=np.degrees(np.arctan2(r[1],r[0]));r=geo.direcao(1.,0.,h);s=((np.degrees(np.arctan2(r[1],r[0]))-r0+180)%360-180)
    az=(np.degrees(np.arctan2(d[1],d[0]))-r0)/s
    return (az+x[k]),np.degrees(np.arctan2(d[2],np.hypot(d[0],d[1])))+x[k+1]
dz=lambda a,b:(a-b+180)%360-180
def res(x,tudo=False):
    ug,uf,off=x[6:9];vs=x[9:12];zs=x[12:22];zf,zr=x[22:24];r=[];nm=[]
    for e,E,sg in ((49,E49,.12),(48,E48,.09)):
        for i,v in enumerate(vs):r.append(dz(vis(e,x,(ug,v,4.))[0],AZ[e][i])/sg);nm.append(f'{e} az{i}')
        for i,z in enumerate(zs):
            p=(ug+(off if N[i]=='corrimao' else 0),vs[1],z);r.append((vis(e,x,p)[1]-E[i])/sg);nm.append(f'{e} {N[i]}')
        r.append((vis(e,x,(uf,vs[1],zr))[1]-(-33.84 if e==49 else -12.0))/sg);nm.append(f'{e} rodape_topo')
    r.append((vis(49,x,(uf,vs[1],zf))[1]+34.79)/.12);nm.append('49 piso')
    r.append((vis(48,x,(uf,vs[1],zf))[1]+12.25)/.09);nm.append('48 piso')
    ul=x[24];r.append((vis(49,x,(ul,vs[1],zf))[1]+54.55)/.2);nm.append('49 faixa 30');r.append((vis(48,x,(ul,vs[1],zf))[1]+13.94)/.09);nm.append('48 faixa 30')
    pr=[(x[0],LIVRE),(x[1],LIVRE),(x[2],.02),(x[3],.6),(x[4],LIVRE),(x[5],2.),(off-.09,.04),(zf-2.54,.01)]
    r+=[a/b for a,b in pr];return (np.array(r),nm) if tudo else np.array(r)
x0=np.r_[np.zeros(6),-19.2,-18.9,.09,-4.2,-3.4,-2.6,[4.7,4.6,4.4,4.2,4.,3.7,3.6,3.4,2.9,2.8],2.54,2.6,-17.53]
for fixo in (None,-19.0,-19.45):
    f=(lambda x:np.r_[res(x),(x[6]-fixo)/.001]) if fixo else res
    s=least_squares(f,x0,x_scale='jac');C=np.linalg.pinv(s.jac.T@s.jac);sd=np.sqrt(np.diag(C));x=s.x
    print('plano','livre' if not fixo else fixo,'custo',round(2*s.cost,1),'| pose 49 (az,el,du)',x[:3].round(3),'48',x[3:6].round(3))
    print('  u guarda %.3f ± %.3f; pé da mureta %.3f ± %.3f; corrimão a %.3f; piso %.3f; topo do rodapé %.3f'%(x[6],sd[6],x[7],sd[7],x[8],x[22],x[23]))
    print('  v',x[9:12].round(3),sd[9:12].round(3));print('  acima do piso',{n:round(z-x[22],3) for n,z in zip(N,x[12:22])});print('  ± ',sd[12:22].round(3))
    print('  faixa 30 em',x[24].round(3),'48 em',(P[48][0]+x[5]).round(3));r,nm=res(x,True);print('  piores',sorted([(round(a,1),b) for a,b in zip(r,nm)],key=lambda t:-abs(t[0]))[:5])

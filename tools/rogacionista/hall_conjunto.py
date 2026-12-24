# Ajuste único das poses do hall e do corredor norte (esferas 1, 3, 6, 7 e 8) pelo chão, com a 9 e a 10 fixas no quadro do pátio (24/12/2026). Uso: hall_conjunto.py
# Leituras: pontos do chão (lajotas rosa, soleira do portão, faixa tátil, tapete, faixa preta e pés das catracas, ralos, capacho, pedestal, armários) na planta retificada em z 0
# de cada esfera, com a pose ANTIGA dela (P0). O ajuste gira e desloca cada planta. Imprime as poses, os resíduos, a variante com escala livre e a prova de retirar uma esfera por vez.
# Adotadas em poses_entrada.json: a 7 e a 8 (cel208). As da 1, 3 e 6 pedem a frente do hall 0,84 m ao norte (portão em v -45,94, não -45,10) e NÃO foram aplicadas: ver ROGACIONISTA_ESTADO.md
import numpy as np
from scipy.optimize import least_squares
P0={1:(8.55,-45.85,175.2,1.8),3:(8.45,-43.,264.9,1.8),6:(11.1,-41.1,165.3,1.8),7:(6.83,-40.,261.2,1.8),8:(11.35,-34.9,84.,1.8),9:(7.311,-29.785,260.685,1.8),10:(9.576,-23.102,174.901,1.8)}
N=None
# leituras no quadro da pose atual de cada esfera (chão z 0); None = coordenada não lida
OBS={
'rosa_NO':{1:(7.753,-43.394),3:(7.759,-43.600),6:(7.900,-43.759),7:(7.776,-44.118)},
'rosa_NE':{1:(9.094,-43.394),3:(9.029,-43.600),6:(9.180,-43.759)},
'rosa_SO':{1:(7.753,-42.488),3:(7.759,-42.729),6:(7.900,-42.912),7:(7.776,-43.259)},
'rosa_SE':{1:(9.094,-42.488),3:(9.029,-42.729),6:(9.180,-42.912),7:(9.030,-43.259)},
'rosaO_SE':{1:(6.853,-42.018),3:(6.894,-42.288),7:(6.912,-42.829)},
'soleira':{1:(8.206,-45.153),3:(8.194,-45.318),6:(8.341,-45.430),7:(8.200,-45.806)},
'faixa_N':{1:(7.441,-44.470),3:(7.459,-44.641),6:(7.606,-44.770),7:(7.468,-45.141)},
'tapete_NO':{1:(12.424,-40.871),3:(12.229,-41.206),6:(12.318,-41.459)},
'tapete_NE':{1:(13.112,-40.829),3:(12.912,-41.165),6:(12.988,-41.412)},
'tapete_SE':{1:(13.071,-39.835),3:(12.841,-40.206),6:(12.924,-40.488),8:(13.212,-40.435)},
'tapete_SO':{1:(12.371,-39.876),3:(12.165,-40.247),6:(12.253,-40.535),8:(12.600,-40.494)},
'preta_NO':{3:(9.041,-38.753),6:(8.929,-39.071),8:(9.288,-38.988)},
'preta_SO':{6:(8.929,-38.629),8:(9.288,-38.565)},
'catr1':{3:(9.559,N),6:(9.635,N),8:(9.988,N)},'catr2':{3:(10.406,N),6:(10.465,N),8:(10.812,N)},'catr3':{3:(11.218,N),6:(11.318,N),8:(11.618,N)},
'catr4':{6:(12.118,N),8:(12.394,N)},'catr5':{6:(12.930,N),8:(13.170,N)},
'T_NO':{3:(7.076,-36.770),7:(7.135,-37.359),9:(7.270,-37.482)},'T_SO':{7:(7.135,-36.629),9:(7.270,-36.776)},'T_faixaL':{7:(7.612,N),9:(7.735,N)},
'Tpeq_NO':{3:(5.835,-36.770),7:(5.935,-37.359)},
'pilar_O':{7:(5.640,-35.45),9:(5.760,-35.42)},'pilar_q':{7:(6.200,N),9:(6.320,N)},'viga_L':{7:(8.380,-35.45),9:(8.500,-35.42)},
'ralo':{8:(12.730,-32.440),9:(12.545,-32.980),10:(12.505,-32.980)},'ralo2':{8:(12.940,-27.490),9:(12.780,-27.920),10:(12.760,-27.815)},
'cap_NO':{8:(13.170,-28.200),9:(13.010,-28.630),10:(12.980,-28.520)},'ped_N':{8:(11.310,-27.800),9:(11.110,-28.220)},
'arm_frente':{8:(9.370,N),9:(9.110,N),10:(9.050,N)},
}
LIV=[1,3,6,7,8];FIX=[9,10]
def aj(escala,livre=LIV,fora=()):
    nomes=[n for n in OBS if n not in fora];k=4 if escala else 3;nE=len(livre)
    def desc(x):
        T={e:(0,0,0,1.) for e in FIX}
        for i,e in enumerate(livre):T[e]=(*x[k*i:k*i+3],1+(x[k*i+3] if escala else 0))
        return T
    def pt(e,p,T):
        u0,v0,_,_=P0[e];a,b,t,s=T[e];x,y=p;x0=u0 if x is None else x;y0=v0 if y is None else y;c,q=np.cos(t),np.sin(t);X,Y=(x0-u0)*s,(y0-v0)*s;return u0+a+c*X-q*Y,v0+b+q*X+c*Y
    def res(x,det=False):
        T=desc(x);r=[];D=[]
        for n in nomes:
            for j in(0,1):
                o={e:p for e,p in OBS[n].items() if p[j] is not None}
                if len(o)<2:continue
                q={e:pt(e,p,T)[j] for e,p in o.items()};d={e:1/(.02+.012*np.hypot((p[0] or 0)-P0[e][0],(p[1] if p[1] is not None else -38)-P0[e][1])) for e,p in o.items()}
                m=sum(q[e]*d[e]**2 for e in q)/sum(d[e]**2 for e in q)
                for e in q:r.append((q[e]-m)*d[e]);D.append((n,'uv'[j],e,q[e]-m,m))
        if escala:r+=[x[k*i+3]/.03 for i in range(nE)]
        r+=[x[k*i+2]/np.radians(1.) for i in range(nE)]
        return D if det else np.array(r)
    s=least_squares(res,np.zeros(k*nE),loss='soft_l1');J=s.jac;C=np.linalg.pinv(J.T@J);return s,desc(s.x),res(s.x,True),np.sqrt(np.diag(C)),k
if __name__=='__main__':
    for esc in(False,True):
        s,T,D,dp,k=aj(esc);print('\nescala livre' if esc else 'altura fixa','custo %.1f  RMS %.3f m'%(s.cost,np.sqrt(np.mean([d[3]**2 for d in D]))))
        for i,e in enumerate(LIV):
            a,b,t,sc=T[e];u,v,h,c=P0[e];print(f'  {e}: du {a:+.3f} dv {b:+.3f} (±{dp[k*i]:.3f} ±{dp[k*i+1]:.3f}) rumo {np.degrees(t):+.2f}° escala {sc:.3f} → ({u+a:.3f},{v+b:.3f})')
        print('  piores:',[(n,j,e,round(d,3)) for n,j,e,d,m in sorted(D,key=lambda q:-abs(q[3]))[:10]])
        if not esc:
            M={};[M.setdefault(n,{}).__setitem__(j,round(m,2)) for n,j,e,d,m in D];print('  pontos',M)
    for e in LIV:
        # valida: retira uma esfera por vez
        liv=[q for q in LIV if q!=e];sv={n:dict(o) for n,o in OBS.items()}
        for o in OBS.values():o.pop(e,None)
        s,T,D,dp,k=aj(False,liv);print('sem a',e,{q:(round(T[q][0],2),round(T[q][1],2)) for q in liv})
        for n in OBS:OBS[n]=sv[n]

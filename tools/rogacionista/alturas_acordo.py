# Junta as saídas de alturas_arestas.py: por peça (plano e altura), o dz em que as esferas concordam (23/12/2026).
# Uma leitura vale quando o pico tem fração >= FMIN e pelo menos o dobro da mediana da curva (senão a peça encosta em qualquer linha da foto).
# Uso: alturas_acordo.py a.json b.json ... [--min 0.3] [--so-erro 0.03]
import sys,json
a=sys.argv[1:];op=lambda n,p:float(a[a.index(n)+1]) if n in a else p
FM,SE=op('--min',.3),op('--so-erro',0.);D={}
for f in [x for x in a if x.endswith('.json')]:
    for e,ch,n,dz,fr,f0,md,di,_ in json.load(open(f)):
        if fr>=FM and fr>=2*md and abs(dz)<.19:D.setdefault(tuple(ch),[]).append((e,n,dz,fr,f0,di))
# funde chaves vizinhas (mesma peça dividida pelo arredondamento)
ks=sorted(D);R=[];us=set()
for k in ks:
    if k in us:continue
    g=[q for q in ks if q not in us and q[0]==k[0] and abs(q[1]-k[1])<=.07 and abs(q[2]-k[2])<=.035];us|=set(g);best={}
    for q in g:
        for x in D[q]:
            if x[0] not in best or x[1]*x[3]>best[x[0]][1]*best[x[0]][3]:best[x[0]]=x
    R.append((k,list(best.values())))
for k,L in sorted(R,key=lambda r:(r[0][2],r[0][0],r[0][1])):
    dz=sorted(x[2] for x in L);m=dz[len(dz)//2] if len(dz)%2 else (dz[len(dz)//2]+dz[len(dz)//2-1])/2;am=dz[-1]-dz[0]
    if len(L)<2 or abs(m)<SE:continue
    print(f"z {k[2]:5.2f}  {k[0]} {k[1]:7.2f}  dz {m:+.3f}  amplitude {am:.2f}  {'ACORDO' if am<=.05 else 'discorda'}  "+'  '.join(f'{x[0]}:{x[2]:+.2f} ({x[3]:.2f}/{x[4]:.2f}; {x[1]}; {x[5]:.0f} m)' for x in sorted(L)))

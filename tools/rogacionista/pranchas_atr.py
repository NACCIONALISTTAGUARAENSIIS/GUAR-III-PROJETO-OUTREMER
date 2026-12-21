# Uso (raiz do repositório): pranchas_atr.py modelo.glb saida.txt.json prefixo [grupos 0,5,...] (21/12/2026). Pranchas de triagem do atravessa.py: por grupo, as vistas dos dois lados do corte (pontos de vista mais próximos que veem cada lado)
import sys,json,numpy as np,cv2
from vista import Vista
J=json.load(open(sys.argv[2]));V=Vista(sys.argv[1]);SA=sys.argv[3];sel=[int(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else range(len(J))
L0=open('tools/rogacionista/modelo_patio.py',encoding='utf-8').read().split('\n');pr=[];k=0
for i in sel:
    g=J[i];L=[]
    for v,q in ((g['v1'],g['q1']),(g['v2'],g['q2'])):
        d=np.linalg.norm(np.array(q)-v);fov=max(25,min(80,np.degrees(2*np.arctan(1.2/max(d,.3)))))
        im=V.img(v,q,fov=fov,W=360,H=260,marcas=[(q,(0,0,255),9)]);L.append(im)
    t=np.concatenate(L,1);bar=np.full((34,t.shape[1],3),255,np.uint8)
    cv2.putText(bar,f"#{i} L{g['la']}xL{g['lb']} fura {g['fura']} vistos {g['vistos']} em ({g['m'][0]:.2f};{g['m'][1]:.2f};{g['m'][2]:.2f})",(4,14),0,.45,(0,0,0),1)
    cv2.putText(bar,f"A {L0[g['la']-1].strip()[:52]} | B {L0[g['lb']-1].strip()[:52]}",(4,29),0,.33,(80,0,0),1)
    pr.append(np.concatenate([bar,t],0))
    if len(pr)==4:cv2.imwrite(f'{SA}_{k:03d}.jpg',np.concatenate(pr,0));pr=[];k+=1
if pr:cv2.imwrite(f'{SA}_{k:03d}.jpg',np.concatenate(pr,0))

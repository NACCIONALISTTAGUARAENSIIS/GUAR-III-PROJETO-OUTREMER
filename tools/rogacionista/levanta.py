import json,math,sys,numpy as np,collections
sys.path.insert(0,sys.argv[2]);from comum import *
O=sys.argv[1];B=Base(O);PL=json.load(open(B.R+'/planos.json'));a=math.radians(AX);ux,uy=math.sin(a),math.cos(a);vx,vy=math.cos(a),-math.sin(a)
uv=lambda x,y:(x*ux+y*uy,x*vx+y*vy)
# telhado do pátio na foto aérea (pixels da imagem de 13 px/m, origem x=-32,y=54)
C=[(310,360),(630,315),(672,690),(352,725)];P=[(-32+p/13,54-q/13) for p,q in C];U=[uv(*p) for p in P];print('telhado do pátio em (u,v):',[(round(a_,1),round(b,1)) for a_,b in U])
sel={0:[10,12,13,14,15,16],1:[43,44,45,46,47,48]}
for nv,ii in sel.items():
    Lu=[];Lv=[]
    for i in ii:
        k=B.o[i];p=B.PF[k];cu,cv=uv(p['x'],p['y'])
        print('nível',nv,'esfera',i,B.cat[k]['amb'][:10],'cam u,v',round(cu,1),round(cv,1),'rumo',round(p['h']%360,1),'tetos',[round(c+B.alt(k),2) for c in PL[k]['teto']])
        Lu+=[(round(cu+c,2),round(a_,0),i) for c,a_ in PL[k]['u'] if a_>=2];Lv+=[(round(cv+c,2),round(a_,0),i) for c,a_ in PL[k]['v'] if a_>=2]
    for nm,L in (('u',Lu),('v',Lv)):
        L.sort();G=[];
        for x,ar,i in L:
            if G and x-G[-1]['f']<.45:g=G[-1];g['s']+=x*ar;g['a']+=ar;g['f']=x;g['i'].add(i)
            else:G.append(dict(s=x*ar,a=ar,f=x,i={i}))
        print(' planos',nm,[(round(g['s']/g['a'],2),int(g['a']),sorted(g['i'])) for g in G if g['a']>=8])
E=json.load(open(B.R+'/contorno_gdf.json'));print('contorno GDF u',round(min(uv(*p)[0] for r in E for p in r),1),round(max(uv(*p)[0] for r in E for p in r),1),'v',round(min(uv(*p)[1] for r in E for p in r),1),round(max(uv(*p)[1] for r in E for p in r),1))

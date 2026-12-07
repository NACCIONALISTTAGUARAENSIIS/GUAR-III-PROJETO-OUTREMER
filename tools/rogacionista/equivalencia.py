# Teste de equivalência do modelo: compara dois GLB gerados por modelo_patio.py (e os CSV de peças), malha por malha.
# Serve para provar que uma mudança de formato (código → tabela de medidas e de peças) não alterou a geometria.
# Compara: nomes e ordem das malhas e nós, número de vértices e triângulos, índices (exatos), posições e cores
# (tolerância TOL, por arredondamento de ponto flutuante: 3,37+3,0 calculado no código pode diferir no último bit de
# 6,37 lido da tabela), demais atributos, extensões (instâncias), imagens de textura (hash) e o CSV de peças (exato).
# Uso: equivalencia.py antes.glb depois.glb [antes.csv depois.csv] [TOL=1e-5]
import sys,json,struct,hashlib,numpy as np
A,B=sys.argv[1],sys.argv[2];CSV=sys.argv[3:5] if len(sys.argv)>4 else None;TOL=float(sys.argv[5]) if len(sys.argv)>5 else 1e-5
def le(p):
    b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);bn=b[20+n+8:];return J,bn
def acc(J,bn,i):
    x=J['accessors'][i];v=J['bufferViews'][x['bufferView']];tp={5126:'f4',5125:'u4',5123:'u2',5121:'u1'}[x['componentType']]
    c={'VEC3':3,'SCALAR':1,'VEC2':2,'VEC4':4}[x['type']];return np.frombuffer(bn,tp,x['count']*c,v.get('byteOffset',0)).reshape(-1,c)
(Ja,ba),(Jb,bb)=le(A),le(B);falhas=[];maxdif=0.
ma=[m['name'] for m in Ja['meshes']];mb=[m['name'] for m in Jb['meshes']]
if ma!=mb:falhas.append(f'malhas diferentes: {len(ma)} contra {len(mb)}; só antes {sorted(set(ma)-set(mb))[:10]}, só depois {sorted(set(mb)-set(ma))[:10]}')
else:
    for i,(m1,m2) in enumerate(zip(Ja['meshes'],Jb['meshes'])):
        p1,p2=m1['primitives'][0],m2['primitives'][0]
        if sorted(p1['attributes'])!=sorted(p2['attributes']):falhas.append(f"{m1['name']}: atributos {sorted(p1['attributes'])} contra {sorted(p2['attributes'])}");continue
        for at in ['indices']+sorted(p1['attributes']):
            x=acc(Ja,ba,p1[at] if at=='indices' else p1['attributes'][at]);y=acc(Jb,bb,p2[at] if at=='indices' else p2['attributes'][at])
            if x.shape!=y.shape:falhas.append(f"{m1['name']}.{at}: forma {x.shape} contra {y.shape}");continue
            if x.dtype.kind=='f':
                d=float(np.abs(x.astype('f8')-y.astype('f8')).max()) if x.size else 0.;maxdif=max(maxdif,d)
                if d>TOL:k=int(np.abs(x.astype('f8')-y.astype('f8')).max(1).argmax());falhas.append(f"{m1['name']}.{at}: diferença máxima {d:.3g} (elemento {k}: {x[k]} contra {y[k]})")
            elif not np.array_equal(x,y):falhas.append(f"{m1['name']}.{at}: inteiros diferentes ({int((x!=y).sum())} posições)")
    for i,(n1,n2) in enumerate(zip(Ja['nodes'],Jb['nodes'])):
        e1,e2=n1.get('extensions'),n2.get('extensions')
        if (e1 is None)!=(e2 is None):falhas.append(f'nó {i}: instâncias só de um lado');continue
        if e1:
            for at in e1['EXT_mesh_gpu_instancing']['attributes']:
                x=acc(Ja,ba,e1['EXT_mesh_gpu_instancing']['attributes'][at]);y=acc(Jb,bb,e2['EXT_mesh_gpu_instancing']['attributes'][at])
                d=float(np.abs(x-y).max()) if x.shape==y.shape else 1e9;maxdif=max(maxdif,d)
                if d>TOL:falhas.append(f'nó {i}: instância {at} difere ({d:.3g})')
def imgs(J,bn):
    return [hashlib.sha1(bn[J['bufferViews'][im['bufferView']].get('byteOffset',0):J['bufferViews'][im['bufferView']].get('byteOffset',0)+J['bufferViews'][im['bufferView']]['byteLength']]).hexdigest() for im in J.get('images',[])]
if imgs(Ja,ba)!=imgs(Jb,bb):falhas.append(f"texturas diferentes ({len(Ja.get('images',[]))} contra {len(Jb.get('images',[]))})")
if [m.get('pbrMetallicRoughness') for m in Ja.get('materials',[])]!=[m.get('pbrMetallicRoughness') for m in Jb.get('materials',[])]:falhas.append('materiais diferentes')
if CSV:
    c1,c2=open(CSV[0]).read(),open(CSV[1]).read()
    if c1!=c2:
        l1,l2=c1.splitlines(),c2.splitlines();dif=[(i,a,b) for i,(a,b) in enumerate(zip(l1,l2)) if a!=b]
        falhas.append(f'CSV de peças difere: {len(l1)} contra {len(l2)} linhas; primeira diferença na linha {dif[0][0] if dif else min(len(l1),len(l2))}')
nt=sum(acc(Ja,ba,m['primitives'][0]['indices']).size//3 for m in Ja['meshes'])
print(f'{len(ma)} malhas, {nt} triângulos; maior diferença de ponto flutuante {maxdif:.3g} (tolerância {TOL:g})')
if falhas:
    print('NÃO EQUIVALENTE:');[print('  -',f) for f in falhas[:40]];sys.exit(1)
print('EQUIVALENTE')

# Baixa 0,165 m o corredor sul e o que está no nível dele, e abre o rebaixo da faixa vermelha, num GLB já gravado (27/12/2026; revogável): a chave é geo.NIVEL_SUL, e com 0 nada é tocado.
# O gerador chama aplica() depois do bloco_oeste. Uso avulso: nivel_sul.py ENTRADA.glb SAIDA.glb DZ
# O gerador desenha tudo com o corredor no zero; aqui cada triângulo é cortado nas bordas das zonas de geo.NIVEL_ZONAS (na face de uma parede, ou onde há degrau de verdade) e a parte de dentro desce. Face no plano da borda: desce se a peça a que ela pertence, do lado oposto à normal, está dentro.
# Peça contínua que cruza o degrau (mureta, vigas) é partida nele já no gerador, para que cada metade tenha a sua ponta.
# Sob o piso de cima a descida diminui entre 2,75 e 3,0 m até a do forro de cada zona (corredor 0,065: medido a 3,10 do piso dele; laboratório, alcova e corredorzinho 0,08: 3,07 a 3,10 do corredor; salas laranja e rosa 0,165: 3,00 do próprio piso) e morre a 3,08, dentro da laje. O pátio coberto desce inteiro, com o telhado.
import sys,json,struct,numpy as np,geo
AZ,AZE,VM,VME,AZU=(.10,.36,.58),(.07,.28,.50),(.62,.17,.11),(.36,.10,.07),(.9,.88,.8)
SENT=1  # sentido dos triângulos gravados em (u, v, z): +1 = normal para fora da peça (volume com sinal de uma caixa isolada)
def degraus(dz):
    "faces verticais nos desníveis à vista, em (u, v, z) do modelo gravado, com a cor"
    v0,v1=geo.REB_V;(a0,b0),(a1,b1)=geo.REB_N,geo.REB_S;n=geo.REB_DN*dz/geo.NIV0;h=3.-.065*dz/geo.NIV0;F=lambda p,q,zp,zq,c,t=0.:([(*p,zp),(*q,zq),(*q,t),(*p,t)],c)
    return [F((-19.65,v1),(-19.26,v1),-dz,-dz,AZU),F((-19.26,v1),(a1,v1),-dz,-dz,AZ),F((b1,v1),(-14.58,v1),-dz,-dz,AZ),F((-14.58,v1),(-14.58,16.58),-dz,-dz,AZE),F((a0,v0),(a1,v1),-n,-dz,VME,.016),F((b0,v0),(b1,v1),-n,-dz,VM,.016),F((a0,v0),(b0,v0),-n,-n,VM,.016),([(-18.7,v1,h),(-14.58,v1,h),(-14.58,v1,3.),(-18.7,v1,3.)],(.87,.85,.76)),([(-19.8,v1,3.05-.024375*dz/geo.NIV0),(-18.7,v1,3.05-.024375*dz/geo.NIV0),(-18.7,v1,3.05),(-19.8,v1,3.05)],(.87,.85,.76)),F((-19.72,53.44),(-14.575,53.44),-dz,-dz,(.42,.38,.33))]  # as três últimas: ressalto de 6,5 cm do forro, de 2,4 cm da telha translúcida (que ali substitui o forro) e face entre o piso de dentro e o de fora sob o portão do fundo
def corta(P,A,pl):
    "divide triângulos (n,3,3), com atributos (n,3,k), pelo semiplano pl = (a, b, c): a·u + b·v + c >= 0; devolve dentro e fora"
    d=P[...,0]*pl[0]+P[...,1]*pl[1]+pl[2];d[np.abs(d)<1e-4]=0.;N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);no=(d==0).all(1)&(SENT*(N[:,0]*pl[0]+N[:,1]*pl[1])<0);den=(d>=0).all(1)&(d>0).any(1)|no;fo=(d<=0).all(1)&~den;x=~den&~fo;R=[[P[den]],[P[fo]]];Q=[[A[den]],[A[fo]]]
    M=np.concatenate([P,A],2)
    for t,e in zip(M[x],d[x]):
        for s,g in ((0,1.),(1,-1.)):
            q=[]
            for i in range(3):
                j=(i+1)%3
                if e[i]*g>=0:q.append(t[i])
                if e[i]*e[j]<0:q.append(t[i]+e[i]/(e[i]-e[j])*(t[j]-t[i]))
            if len(q)>2:
                T=np.array([(q[0],q[i],q[i+1]) for i in range(1,len(q)-1)]);R[s].append(T[...,:3]);Q[s].append(T[...,3:])
    return (np.concatenate(R[0]),np.concatenate(Q[0])),(np.concatenate(R[1]),np.concatenate(Q[1]))
def desce(P,A,dz):
    "P, A: triângulos; devolve a sopa nova"
    fora=(P,A);sai=[]
    for z in geo.NIVEL_ZONAS:
        P,A=fora;pol=np.array(z['pol'],float);lo,hi=P.min(1),P.max(1);t=(hi[:,0]>pol[:,0].min()-1e-4)&(lo[:,0]<pol[:,0].max()+1e-4)&(hi[:,1]>pol[:,1].min()-1e-4)&(lo[:,1]<pol[:,1].max()+1e-4)&(lo[:,2]<z['zmax'])&(lo[:,2]>=z.get('zmin',-9.))
        if z.get('piso'):t&=hi[:,2]<z['zmax']
        resto=[(P[~t],A[~t])];d=(P[t],A[t]);n=len(pol)
        for i in range(n):
            if not len(d[0]):break
            (u0,v0),(u1,v1)=pol[i],pol[(i+1)%n];d,f=corta(*d,(v0-v1,u1-u0,u0*v1-u1*v0)/np.hypot(u1-u0,v1-v0));resto.append(f)
        if len(d[0]):Q=d[0].copy();Q[...,2]+=geo.nivel_dz(Q,z,dz);sai.append((Q,d[1]))
        fora=tuple(np.concatenate([r[k] for r in resto]) for k in (0,1))
    sai.append(fora);return tuple(np.concatenate([r[k] for r in sai]) for k in (0,1))
def aplica(ent,sai,dz,fala=True):
    if not dz:return
    b=open(ent,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);bn=b[20+n+8:];NC={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1};novo={};conta=[0,0];posto=False
    def ac(i):x=J['accessors'][i];w=J['bufferViews'][x['bufferView']];return np.frombuffer(bn,'<u4' if x['componentType']==5125 else '<f4',x['count']*NC[x['type']],w.get('byteOffset',0)+x.get('byteOffset',0)).reshape(x['count'],-1)
    def uvz(P):u,v=geo.en_para_uv(P[:,0].astype(float),-P[:,2].astype(float));return np.stack([u,v,P[:,1]],1)
    grupos={}
    for no,m in zip(J['nodes'],J['meshes']):
        if 'extensions' in no:i=no['extensions']['EXT_mesh_gpu_instancing']['attributes']['TRANSLATION'];q=uvz(ac(i));q[:,2]+=geo.nivel_ponto(q,dz);novo[i]=geo.W3(q).astype('<f4')
        else:grupos.setdefault(m['primitives'][0]['attributes']['POSITION'],[]).append(m['primitives'][0])
    for ip,prims in grupos.items():
        V=uvz(ac(ip));at=[(k,i) for k,i in prims[0]['attributes'].items() if k!='POSITION'];X=np.concatenate([ac(i).astype(float) for _,i in at],1) if at else np.zeros((len(V),0));cor=[k for k,_ in at]==['COLOR_0'] and X.shape[1]==3 and len(prims)>1
        nV=[V];nX=[X];b0=len(V);IN=[]
        for g,p in enumerate(prims):
            I=ac(p['indices']).reshape(-1,3).astype(np.int64);T=V[I];lo,hi=T.min(1),T.max(1);t=np.zeros(len(I),bool)
            for z in geo.NIVEL_ZONAS:q=np.array(z['pol'],float);t|=(hi[:,0]>q[:,0].min()-1e-4)&(lo[:,0]<q[:,0].max()+1e-4)&(hi[:,1]>q[:,1].min()-1e-4)&(lo[:,1]<q[:,1].max()+1e-4)&(lo[:,2]<z['zmax'])
            conta[0]+=int(t.sum());P,A=desce(T[t],X[I[t]],dz) if t.any() else (np.zeros((0,3,3)),np.zeros((0,3,X.shape[1])))
            if cor and g==0:
                for q,c in degraus(dz):q=np.array(q);P=np.concatenate([P,q[[[0,1,2],[0,2,3]]]]);A=np.concatenate([A,np.tile(np.array(c)**2.2,(2,3,1))])
                posto=True
            conta[1]+=len(P);nV.append(P.reshape(-1,3));nX.append(A.reshape(3*len(P),X.shape[1]));IN.append(np.concatenate([I[~t],b0+np.arange(3*len(P)).reshape(-1,3)]));b0+=3*len(P)
        V=np.concatenate(nV);X=np.concatenate(nX);usa,inv=np.unique(np.concatenate(IN).ravel(),return_inverse=True);k=0
        for g,I in enumerate(IN):novo[prims[g]['indices']]=inv[k:k+I.size].reshape(-1,1).astype('<u4');k+=I.size
        novo[ip]=geo.W3(V[usa]).astype('<f4');k=0
        for _,i in at:w=NC[J['accessors'][i]['type']];novo[i]=X[usa][:,k:k+w].astype('<f4');k+=w
    assert posto,'as faces dos degraus não foram postas: a malha das peças mudou de forma'
    troca={J['accessors'][i]['bufferView']:i for i in novo};B=bytearray()
    for w,bv in enumerate(J['bufferViews']):
        d=novo[troca[w]].tobytes() if w in troca else bn[bv.get('byteOffset',0):bv.get('byteOffset',0)+bv['byteLength']]
        while len(B)%4:B.append(0)
        bv['byteOffset']=len(B);bv['byteLength']=len(d);B+=d
    for i,a in novo.items():
        x=J['accessors'][i];x['count']=len(a);x.pop('byteOffset',None)
        if 'min' in x:x['min']=a.min(0).tolist();x['max']=a.max(0).tolist()
    while len(B)%4:B.append(0)
    J['buffers'][0]['byteLength']=len(B);j=json.dumps(J,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
    with open(sai,'wb') as f:f.write(struct.pack('<III',0x46546C67,2,28+len(j)+len(B))+struct.pack('<I',len(j))+b'JSON'+j+struct.pack('<I',len(B))+b'BIN\0'+bytes(B))
    if fala:print('nível sul: %.2f m para baixo; %d triângulos nas zonas, %d depois do corte'%(dz,*conta))
if __name__=='__main__':aplica(sys.argv[1],sys.argv[2],float(sys.argv[3]))

# Desloca o bloco oeste num GLB já gravado pelo gerador (24/12/2026; revogável): a chave é geo.BLOCO_O_DU, e com 0 nada é tocado. O gerador chama aplica() depois de gravar.
# Uso avulso: bloco_oeste.py ENTRADA.glb SAIDA.glb DU
# Triângulo comprido (mais de CURTO em v) fica inteiro do lado da divisa em que está, ou é cortado nela se a atravessa (lajes, forros e faixas do corredor, de até 50 m): senão, com uma
# ponta parada e a outra andando, a peça entorta. Exceção: a faixa pintada no chão (v -4,3 a 15,75), contínua nas fotos: inclina 1 grau em vez de ganhar um degrau de 0,40 m. Os vértices da divisa são separados, um por lado; os curtos (tampas, trechos da parede ao longo de u) seguem a regra por vértice.
import sys,json,struct,numpy as np,geo
CURTO=.5;TOL=.1;FIM17=7.58  # fim da parede de fora da Sala 17; dali para o sul começa outro piso
# Fundo do piso nas emendas: 6 mm abaixo, cor (sRGB) do piso dali. Vizinhos com quebras em lugares diferentes deixavam 4 frestas de 0,01 a 0,11 m² (fendas_divisa.py)
FUNDO=[(-19.6,-14.36,5.,7.7,(.16,.42,.66)),(-13.1,-12.6,-27.75,-27.6,(.70,.66,.60)),(-13.,-11.3,-.42,-.30,(.70,.66,.60))]
def corta(V,X,tri,v0):
    "corta os triângulos tri pelo plano v=v0; devolve vértices e atributos novos e os índices de cada lado (norte, sul)"
    nV=[];nX=[];lado=[[],[]];b=len(V)
    for t in tri:
        for s,g in ((0,lambda a:a<=0),(1,lambda a:a>=0)):
            q=[]
            for i in range(3):
                a,c=t[i],t[(i+1)%3];da,dc=V[a,1]-v0,V[c,1]-v0
                if g(da):q.append((V[a],[x[a] for x in X]))
                if da*dc<0:f=da/(da-dc);q.append((V[a]+f*(V[c]-V[a]),[x[a]+f*(x[c]-x[a]) for x in X]))
            if len(q)<3 or max(abs(p[0][1]-v0) for p in q)<1e-6:continue
            k=b+len(nV);nV+=[p[0] for p in q];nX+=[p[1] for p in q];lado[s]+=[(k,k+i,k+i+1) for i in range(1,len(q)-1)]
    return nV,nX,lado
def aplica(ent,sai,du,fala=True):
    if not du:return
    b=open(ent,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);bn=b[20+n+8:];NC={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1};novo={}
    def ac(i):x=J['accessors'][i];w=J['bufferViews'][x['bufferView']];return np.frombuffer(bn,'<u4' if x['componentType']==5125 else '<f4',x['count']*NC[x['type']],w.get('byteOffset',0)+x.get('byteOffset',0)).reshape(x['count'],-1)
    def uvz(P):u,v=geo.en_para_uv(P[:,0].astype(float),-P[:,2].astype(float));return np.stack([u,v,P[:,1]],1)
    grupos={};ncort=0;postos=False
    for no,m in zip(J['nodes'],J['meshes']):
        if 'extensions' in no:
            i=no['extensions']['EXT_mesh_gpu_instancing']['attributes']['TRANSLATION'];novo[i]=geo.W3(geo.bloco_O(uvz(ac(i)),du)).astype('<f4')
        else:grupos.setdefault(m['primitives'][0]['attributes']['POSITION'],[]).append(m['primitives'][0])  # malhas que dividem os mesmos vértices (peças e folhas do portão)
    for ip,prims in grupos.items():
        V=uvz(ac(ip));at=[(k,i) for k,i in prims[0]['attributes'].items() if k!='POSITION'];X=[ac(i).astype(float) for _,i in at];IS=[ac(p['indices']).reshape(-1,3).astype(np.int64) for p in prims]
        # quatro cópias dos vértices: regra por vértice; norte da divisa; sul dela; piso junto à biblioteca e à Sala 17, onde só a espessura da parede encurta
        n=len(V);W=np.concatenate([geo.bloco_O(V,du),geo.bloco_O(V,du,99.),V,geo.bloco_O(V,du,None,True)]);X=[np.concatenate([x]*4) for x in X];nV=[];nX=[];IN=[]
        meio=lambda a:np.where(a[:,:1]>-14.9,geo.bloco_O(a,du,99.),a)  # sul da divisa mas ao lado da Sala 17 (até FIM17): a borda leste acompanha a parede dela, a oeste fica
        for I in IS:
            Q=V[I];lo,hi,c=Q.min(1),Q.max(1),Q.mean(1);fim=geo.bloco_O_fim(c[:,0],c[:,1],c[:,2]);cob=(lo[:,2]>5.8)&(hi[:,2]<6.8);fim=np.where(cob&(hi[:,1]>7.),4.88,fim)  # cobertura do corredor de cima: começa em v 4,9
            zona=(hi[:,1]>2.)&(lo[:,1]>-6.)&(lo[:,1]<60.)&(lo[:,0]<-9.)&(hi[:,0]>-26.)&(hi[:,0]-lo[:,0]<30.);longo=zona&(hi[:,1]-lo[:,1]>CURTO)
            N=longo&(hi[:,1]<=fim+TOL);Su=(longo&~N&(lo[:,1]>=fim-TOL))|(zona&~longo&cob&(lo[:,1]>4.85));cr=longo&~N&~Su&~((hi[:,2]<.06)&(lo[:,1]<0.));cr|=longo&Su&(lo[:,1]<FIM17-TOL)&(fim<FIM17)&(hi[:,0]>-14.9)
            pa=(hi[:,2]<.06)&~Su&~cr&(c[:,0]<-9.)&(c[:,0]>-22.)&(((c[:,1]>-.45)&(lo[:,1]>-1.))|((c[:,1]<-27.55)&(c[:,1]>-45.)))
            N&=~pa;K=I.copy();K[N]+=n;K[Su]+=2*n;K[pa]+=3*n;fica=[K[~cr]]
            for v0 in np.unique(fim[cr]):
                a,x,l=corta(V,[y[:n] for y in X],I[cr&(fim==v0)],float(v0));a=np.array(a).reshape(-1,3);partes=[(a,x,np.array(l[0],int).reshape(-1,3)-n,'norte')];s=np.array(l[1],int).reshape(-1,3)-n
                if v0<FIM17 and len(s):
                    b2,x2,l2=corta(a,[np.array([y[z] for y in x]) for z in range(len(at))],s,FIM17);b2=np.array(b2).reshape(-1,3);partes+=[(b2,x2,np.array(l2[k_],int).reshape(-1,3)-len(a),r) for k_,r in ((0,'meio'),(1,'sul'))]
                elif len(s):partes.append((a,x,s,'sul'))
                for a_,x_,t_,r in partes:
                    if len(t_):fica.append(t_+4*n+len(nV));nV+=(geo.bloco_O(a_,du,99.) if r=='norte' else meio(a_) if r=='meio' else a_).tolist();nX+=x_
                ncort+=int((cr&(fim==v0)).sum())
            IN.append(np.concatenate(fica))
        W=np.concatenate([W,np.array(nV).reshape(-1,3)]);X=[np.concatenate([X[z]]+([np.array([y[z] for y in nX])] if nX else [])) for z in range(len(at))]
        usa,inv=np.unique(np.concatenate(IN).ravel(),return_inverse=True);k=0
        for g,I in enumerate(IN):novo[prims[g]['indices']]=inv[k:k+I.size].reshape(-1,1).astype('<u4');k+=I.size
        novo[ip]=geo.W3(W[usa]).astype('<f4')
        for z,(_,i) in enumerate(at):novo[i]=X[z][usa].astype('<f4')
        if [k_ for k_,_ in at]==['COLOR_0'] and X[0].shape[1]==3 and len(prims)>1:  # a malha das peças (a que as folhas do portão dividem)
            q0=len(novo[ip]);R=np.array([[(a_,c_,-.006),(b_,c_,-.006),(b_,d_,-.006),(a_,d_,-.006)] for a_,b_,c_,d_,_ in FUNDO]).reshape(-1,3);novo[ip]=np.concatenate([novo[ip],geo.W3(R).astype('<f4')])
            novo[at[0][1]]=np.concatenate([novo[at[0][1]],np.repeat(np.array([f[4] for f in FUNDO])**2.2,4,0).astype('<f4')]);g=prims[0]['indices'];novo[g]=np.concatenate([novo[g],(q0+np.arange(len(FUNDO))[:,None]*4+np.array([0,1,2,0,2,3])).reshape(-1,1).astype('<u4')]);postos=True
    assert postos,'fundo do piso não foi posto: a malha das peças mudou de forma'
    # regrava: cada accessor trocado leva a sua bufferView; as demais são copiadas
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
    if fala:print('bloco oeste: %.2f m para leste; %d triângulos cortados na divisa'%(du,ncort))
if __name__=='__main__':aplica(sys.argv[1],sys.argv[2],float(sys.argv[3]))

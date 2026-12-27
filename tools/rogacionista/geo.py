# Geometria canônica do piloto Rogacionista. Toda ferramenta ativa importa daqui (import geo); não copiar estas contas.
#
# Referencial do prédio: u = leste girado (rumo AX = 83,1°), v = sul girado, z para cima, em metros; z = 0 no piso do térreo.
# Ângulos da foto: az em graus, de -180 a 180, relativo à esfera (rumo de bússola = az + h, h = rumo da esfera);
# el em graus, positivo para cima. Na foto equirretangular, x = (az + 180)/360·W e y = (90 − el)/180·H.
#
# Inclinação da foto: cada esfera tem (A, B) em graus (data/rogacionista/inclinacao.json). Até 12/2026 as ferramentas usavam a
# forma linear  az_foto = az + tan(el)(A cos az + B sin az),  el_foto = el + B cos az − A sin az,  que é a primeira ordem de uma
# rotação pequena ω = (−A, −B, 0) no referencial da câmera (x para az = 0, y para az = 90°, z para cima). Aqui a rotação é
# aplicada exatamente (fórmula de Rodrigues): concorda com a forma linear a menos de termos de 2ª ordem (com |el| ≤ 60°: 0,07°
# com 2° num eixo, 0,14° com 2° nos dois, 0,108° na maior inclinação gravada, A −2,27 e B 1,04; medidos em 08/12/2026 por
# testa_geo.py) e continua certa perto do zênite e do nadir, onde a forma linear explode com tan(el) e as ferramentas cortavam a
# elevação em ±80° (com |el| de 80° a 89°, a forma linear cortada erra até 2,2°). A inversa é a transposta.
# (Até 08/12/2026 este cabeçalho dizia "cerca de 0,03°" e "até cerca de 1°", estimativas que não tinham sido medidas.)
import json,math,os,numpy as np

RAIZ=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DADOS=os.path.join(RAIZ,'data','rogacionista')
AX=83.1                      # rumo de bússola do eixo u
# Alturas do prédio principal (23/12/2026). Tudo ali foi lido com a câmera a 1,75 m do piso, valor "provado" com pedestais de 1,70 m de lado que
# medem 1,39. O ajuste do pátio (patio_conjunto.py) e as arestas das fotos (pose_arestas.py, sem os pedestais) dão 1,80 no térreo e 5,206 no andar
# de cima. Uma altura lida do térreo com 1,75 está 5 cm baixa; uma lida do andar de cima, 8,6 cm; o piso do térreo não muda. Entre um caso e outro, interpola.
# O gerador e medidas.csv guardam as alturas de LEITURA; z_modelo() as leva às do MODELO, ao gravar os vértices. z_leitura() é a inversa, para passar
# ao gerador uma altura medida com as poses de hoje. Fora do prédio principal (portal, passagem oeste, ginásio) as fotos não pedem a correção, e ela não se aplica.
FF_LEITURA=3.37              # piso a piso como o gerador o usa (altura de leitura)
_ZL=(0.,.9,2.8,3.37,3.6,4.1,5.,12.);_ZM=(0.,.95,2.85,3.406,3.65,4.175,5.086,12.086)
# O prédio principal: v <= 18 (vão entre ele e o ginásio) e u >= -13,0 (parede das salas a oeste); ao norte de v -4,4, u >= -14,65, a borda do
# telhado, para a cobertura ficar inteira. A oeste de u -4, v <= 10: dali para o sul é a ala da cantina, lida pelas esferas 22, 52 e 53. O portal, a
# passarela, a rampa e os corredores a oeste ficam de fora. As divisas passam onde cortam menos peças acima de 0,3 m: a primeira escolha, u -14,65 em
# toda a extensão, cortava o corredor oeste de cima e o torcia (a 53 piorou, e foi como apareceu).
def no_predio(u,v):
    u=np.asarray(u,float);v=np.asarray(v,float);return (u>=np.where(v<-4.4,-14.65,-13.))&(v<=np.where(u<-4.,10.,18.))
def _zz(z,de,para):
    z=np.asarray(z,float);return np.where((z<=0)|(z>=12),z+np.where(z>=12,para[-1]-de[-1],0.),np.interp(z,de,para))
def z_modelo(p):
    "pontos (…, 3) com altura de leitura → os mesmos pontos com a altura do modelo"
    p=np.array(p,float);p[...,2]=np.where(no_predio(p[...,0],p[...,1]),_zz(p[...,2],_ZL,_ZM),p[...,2]);return p
def z_leitura(p):
    "inversa de z_modelo(); aceita também só a altura, de um ponto do prédio principal"
    if np.ndim(p)==0:return float(_zz(p,_ZM,_ZL))
    p=np.array(p,float);p[...,2]=np.where(no_predio(p[...,0],p[...,1]),_zz(p[...,2],_ZM,_ZL),p[...,2]);return p
# Deslocamento do bloco oeste para leste, em metros (24/12/2026, a pedido do usuário, REVOGÁVEL: 0. devolve o modelo cel196, vértice por vértice).
# O gerador, os CSV e poses_entrada.json continuam no quadro de antes; bloco_O() é aplicado ao gravar os vértices e em pose(). Andam juntos a rampa coberta, o patamar, a escada externa,
# a chapa azul e a face de fora da fachada oeste, com as esferas 5, 17 e 49. O encurtamento cai onde nenhuma foto mede: na espessura impossível das paredes oeste da biblioteca e da
# Sala 17 (1,5 a 1,9 m entre a face lida por dentro e a lida por fora), nas salas W (nunca fotografadas por dentro) e na passarela. Ao sul para nos dentes que a parede oeste já tem
# (v 6,3 no térreo e 4,9 em cima): dali em diante o corredor está preso ao ginásio, que a foto aérea confirma no lugar. A oeste do muro volta a zero (u -22 a -26).
BLOCO_O_DU=float(os.environ.get('BLOCO_O_DU',.4))
def bloco_O_fim(u,v,z):
    "v em que o deslocamento acaba, ao sul, para um ponto em (u, v, z)"
    u=np.asarray(u,float);z=np.asarray(z,float);return np.where((z>6.8)&(u>-16.5),9.6,np.where(u>-14.9,7.65,np.where(z>2.9,np.where(u>-18.8,4.88,np.where((u<-19.9)&(z<3.05),6.5,5.32)),np.where(u<-19.9,6.5,6.30))))
def bloco_O_fracao(u,v,z,fim=None,parede=False):
    "parte do deslocamento em cada ponto, de 0 a 1; fim: divisa sul já escolhida para a peça inteira; parede: encurta só na espessura da parede oeste (bloco_oeste.py)"
    u=np.asarray(u,float);v=np.asarray(v,float);z=np.asarray(z,float);r=lambda a,b:np.clip((a-u)/(a-b),0.,1.)
    norte=np.where(z>3.2,-28.35,np.where(u>-12.95,-27.69,-27.75))
    f=np.where((not parede)&(v>norte)&(v<np.where(z<3.75,-.38,-.45))&(z<np.where(v<-4.25,7.3,6.6)),r(-9.,-13.),np.where((v<-28.35)&(z>3.2)&(z<7.6),r(-13.55,-14.05),r(-12.95,-13.95)))  # biblioteca de cima: a 42 mede por dentro até u -13,5; vale até o topo da fachada norte (7,47), abaixo da emenda do telhado (7,69)
    return np.where(v>(bloco_O_fim(u,v,z) if fim is None else fim),0.,f)*np.where((z<.06)&(u<-20.2),0.,np.clip((u+26.)/4.,0.,1.))  # pintura do chão fora do muro não anda
def bloco_O(p,du=None,fim=None,parede=False):
    "pontos (…, 3) do quadro do gerador, com altura do modelo → quadro do modelo gravado"
    du=BLOCO_O_DU if du is None else du;p=np.array(p,float)
    if du:p[...,0]=p[...,0]+du*bloco_O_fracao(p[...,0],p[...,1],p[...,2],fim,parede)
    return p
# FUNDO_NOVO (27/12/2026): fundo do lote pela foto aérea de 2016 e pela esfera 38: o telhado do pátio coberto vai de u −16,2 a 26,5 (hoje −14,6 a 22,7), a ala oeste de cima acaba em v 49,7 (hoje 53) e o último vão do corredor fica sem laje, com grade deitada.
# **Desligado:** aparece por fora, e o exterior está congelado; espera autorização
FUNDO_NOVO=int(os.environ.get('FUNDO_NOVO',0))
# Nível do corredor sul (27/12/2026; interior; revogável: NIVEL_SUL=0 devolve o piso plano). O corredor, a sala laranja, a sala rosa e o pátio coberto estão 0,165 m abaixo do tablado da passagem, que é o zero do modelo;
# a alcova, o corredorzinho, o laboratório e o ginásio estão no zero, a 2,5 cm (ginasio_nivel.py, alcova_conjunto.py: 0,14 acima do corredor). O gerador desenha o corredor no zero, e a alcova e o laboratório a 0,14; nivel_sul.py desce o conjunto ao gravar.
# Altura do degrau: 0,165 +- 0,003 m em 14 azimutes da 26, por gradiente (era 0,14, de quatro pontos à mão); concordam o forro (3,08 a 3,10 do corredor contra 2,93 do tablado: 0,15 a 0,17) e o centro das janelas altas da sala rosa (2,335 contra 2,165).
# Degrau em v 15,96: pé a 15,95 a 16,00 no lado oeste e 16,06 a 16,09 no leste pela 26; topo a 15,86 a 15,96 pela 22, mais longe. Rebaixo da faixa vermelha entre os dois tablados: 0,11 m na ponta norte (17), 0,165 na sul (26).
NIVEL_SUL=float(os.environ.get('NIVEL_SUL',.165));NIV0=.165;NIV_Z=2.75  # NIV0: a altura para a qual os tetos abaixo valem; NIV_Z: até aqui desce tudo por igual (vergas e tetos baixos medidos do piso do corredor)
REB_V=(-4.2,15.96);REB_N,REB_S=(-16.78,-15.27),(-17.18,-15.65);REB_DN=.11  # rebaixo no modelo gravado: v das pontas; u das bordas (oeste, leste) na ponta norte e na sul; fundo na norte
_ret=lambda a,b,c,d:((a,c),(b,c),(b,d),(a,d))
_PE=26.58 if FUNDO_NOVO else 22.78
NIVEL_ZONAS=[  # polígonos convexos em (u, v), anti-horários. As bordas passam pela face de uma parede ou pelo degrau: a face que está no plano da borda vai com a peça a que pertence (pela normal), e a parede desce inteira
    dict(nome='rebaixo',pol=((REB_N[0],REB_V[0]),(REB_N[1],REB_V[0]),(REB_S[1],REB_V[1]),(REB_S[0],REB_V[1])),zmax=.06,piso=1),
    dict(nome='patio',pol=_ret(-14.575,_PE,48.30,53.33),zmax=4.6,rigido=1),
    dict(nome='beiral',pol=_ret(-14.575,_PE,53.33,54.3),zmax=4.6,zmin=.1,rigido=1),
    dict(nome='corredor',pol=_ret(-19.72,-14.58,REB_V[1],48.30),zmax=3.08,teto=.065),
    dict(nome='corredor, fim',pol=_ret(-19.72,-14.575,48.30,53.44),zmax=3.08,teto=.065),
    dict(nome='salas laranja e rosa',pol=_ret(-14.58,-7.59,16.58,30.98),zmax=3.08,teto=.165),
    dict(nome='alcova e laboratório',pol=_ret(-14.58,-7.59,30.98,48.30),zmax=3.08,teto=.08),
    dict(nome='borda da alcova',pol=_ret(-7.59,-7.32,31.05,36.02),zmax=3.08,teto=.08)]
def nivel_dz(p,zona,dz=None):
    "descida (negativa) dos pontos (…, 3) que estão na zona"
    e=(NIVEL_SUL if dz is None else dz)/NIV0;p=np.asarray(p,float);z=p[...,2]
    if zona['nome']=='rebaixo':return -e*(REB_DN+(NIV0-REB_DN)*np.clip((p[...,1]-REB_V[0])/(REB_V[1]-REB_V[0]),0.,1.))
    if zona.get('rigido'):return np.where(z<zona['zmax'],-e*NIV0,0.)
    r=-e*np.interp(z,(NIV_Z,3.,3.08),(NIV0,zona['teto'],0.))  # teto: descida da face de baixo do forro (desenhada em 3,00), pela altura medida em cada zona e pela auditoria
    return r+(e*.025*np.clip((p[...,0]+7.59)/.27,0.,1.)*(z<2.6) if zona['nome']=='borda da alcova' else 0.)  # a faixa de granito vence os 2,5 cm entre a alcova e o corredor azul da quadra
def nivel_ponto(p,dz=None):
    "descida dos pontos (…, 3) do modelo gravado, pela primeira zona que os contém"
    p=np.asarray(p,float);r=np.zeros(p.shape[:-1]);feito=np.zeros(p.shape[:-1],bool)
    for z in NIVEL_ZONAS:
        q=np.array(z['pol'],float);d=(p[...,2]<z['zmax'])&(p[...,2]>=z.get('zmin',-9.))&~feito
        for (a,b),(c,e) in zip(q,np.roll(q,-1,0)):d=d&((c-a)*(p[...,1]-b)-(e-b)*(p[...,0]-a)>=0)
        r=np.where(d,nivel_dz(p,z,dz),r);feito=feito|d
    return r
NIVEL_ESFERAS=(25,26,27,28,31,32,33,34,35,36,37,38)  # alturas lidas a partir do corredor; a 17 e a 22 já contam do tablado, a 29 e a 30, da quadra
FF=3.406                     # piso a piso entre o térreo e o andar de cima, no modelo
Z_TERREO,Z_MEZANINO=1.80,5.206  # z padrão da câmera para esferas sem z próprio (tripé de 1,80, ver acima)
MEZANINO=(43,44,45,46,47,48)  # esferas do ajuste do pátio tiradas do mezanino
_a=math.radians(AX);UX,UY=math.sin(_a),math.cos(_a);VX,VY=math.cos(_a),-math.sin(_a)  # (u,v) → (leste, norte)

_cache={}
def _json(nome):
    if nome not in _cache:_cache[nome]=json.load(open(os.path.join(DADOS,nome)))
    return _cache[nome]

def recarrega():
    "esquece os dados lidos (poses e inclinação), para ferramentas que regravam esses arquivos"
    _cache.clear()

# ---------------- inclinação ----------------
def inclinacao(e):
    "(A, B) da esfera e, em graus. Valores fixados à mão (esfera 46) estão no próprio arquivo, com o medido ao lado."
    d=_json('inclinacao.json')[str(int(e))];return float(d['A']),float(d['B'])

def _gira(d,A,B):
    "gira os vetores d (…, 3) pela rotação ω = (−A, −B, 0) graus (Rodrigues); A e B podem ser escalares ou arrays (um por vetor)"
    wx=np.radians(-np.asarray(A,float))[...,None];wy=np.radians(-np.asarray(B,float))[...,None];w=np.concatenate(np.broadcast_arrays(wx,wy,np.zeros_like(wx)),-1)
    t2=(w*w).sum(-1,keepdims=True);t=np.sqrt(t2);pq=t2<1e-24
    s=np.where(pq,1.,np.sin(t)/np.where(pq,1.,t));c=np.where(pq,.5,(1-np.cos(t))/np.where(pq,1.,t2))
    return d*np.cos(t)+np.cross(w,d)*s+w*(w*d).sum(-1,keepdims=True)*c

def _vec(az,el):
    a=np.radians(np.asarray(az,float));e=np.radians(np.asarray(el,float))
    return np.stack([np.cos(e)*np.cos(a),np.cos(e)*np.sin(a),np.sin(e)],-1)

def _ang(d):
    az=np.degrees(np.arctan2(d[...,1],d[...,0]));el=np.degrees(np.arctan2(d[...,2],np.hypot(d[...,0],d[...,1])))
    return (az+180)%360-180,el

def _sai(az,el):
    return (float(az),float(el)) if np.ndim(az)==0 else (az,el)

def nivel_para_foto(az,el,A,B):
    "direção nivelada (az, el) → coordenadas na foto inclinada (az_foto, el_foto). Escalares ou arrays; A, B escalares ou arrays."
    if np.ndim(A)==0 and np.ndim(B)==0 and A==0 and B==0:return az,el
    return _sai(*_ang(_gira(_vec(az,el),A,B)))

def foto_para_nivel(azp,elp,A,B):
    "coordenadas na foto inclinada → direção nivelada; inversa exata de nivel_para_foto (rotação por −ω, a transposta)"
    if np.ndim(A)==0 and np.ndim(B)==0 and A==0 and B==0:return azp,elp
    return _sai(*_ang(_gira(_vec(azp,elp),-np.asarray(A,float),-np.asarray(B,float))))

def nivel_para_foto_linear(az,el,A,B,lim=80.):
    "forma linear antiga, só para comparação e testes"
    r=np.radians(az);return az+np.tan(np.radians(np.clip(el,-lim,lim)))*(A*np.cos(r)+B*np.sin(r)),el+B*np.cos(r)-A*np.sin(r)

# ---------------- poses ----------------
# Varanda da entrada (24/12/2026; revogável): 1 usa a pose da 4 medida por pose_esfera4.py (pontos do chão comuns com a 2) e a varanda refeita em modelo_patio.py;
# VARANDA_NOVA=0 devolve a pose antiga (poses_entrada.json: -5,00; -42,40; 267,0) e a varanda do cel202, byte a byte
VARANDA_NOVA=int(os.environ.get('VARANDA_NOVA',1));VARANDA_POSE4=(-3.83,-43.10,265.66,1.80)
# Linha da frente do colégio (24/12/2026; autorizada pelo usuário; revogável): 1 usa as poses das esferas 0 a 6 medidas em conjunto por frente_conjunto.py (1, 2, 3 e 6: primeira versão
# do ajuste, com a altura presa, menos na 1; 0 e 4: linha CONDICIONADO, com a rua 0,14 m abaixo do hall, as colunas do portão e os montantes da cerca) e leva o portão, a cerca, a varanda, a marquise e a parede leste do hall para o lugar em modelo_patio.py; FRENTE_NOVA=0 devolve o cel209, byte a byte
FRENTE_NOVA=int(os.environ.get('FRENTE_NOVA',1))
FRENTE_DV=-.72*FRENTE_NOVA  # portão, cerca e varanda: faces das colunas em v -45,72 (2, 3 e 6) e -45,87 (1), eixo em -45,82 (era -45,10); a parede da varanda não anda com ela: foi relida em v -40,98
# Rua, meio-fio, calçada, zebra e vagas (24/12/2026; autorizada pelo usuário; revogável): 1 desenha a rua medida por rua_conjunto.py; RUA_NOVA=0 devolve o cel218, byte a byte. Só vale com FRENTE_NOVA=1
RUA_NOVA=int(os.environ.get('RUA_NOVA',1))*FRENTE_NOVA
RUA_BORDA,RUA_PE_S=-47.70,-58.04  # borda da calçada do colégio e pé da guia do canteiro
def z_rua(v):
    "altura do chão da rua (m, contada do piso do hall): desce 20 mm/m do meio-fio do colégio até o canteiro; dali para o norte é suposta plana"
    return -.123+.0203*(max(float(v),RUA_PE_S)+47.7)
# Grupo a oeste da entrada (27/12/2026; autorizado pelo usuário; revogável): boca da rampa coberta, ponta norte e postes da chapa azul, portão azul fechado, vasos, ponta da faixa vermelha,
# letreiro e borda oeste da marquise, cerca entre os portões e a pose da esfera 5 (oeste_conjunto.py), 0,7 a 1,0 m para o norte. OESTE_NOVO=0 devolve o cel222, byte a byte. Só vale com FRENTE_NOVA=1
OESTE_NOVO=int(os.environ.get('OESTE_NOVO',1))*FRENTE_NOVA
OESTE_POSE5=(-16.74,-42.72,84.45,1.75)  # quadro do gerador; o u não mudou. O rumo é o que deixa as bordas da faixa vermelha paralelas ao prédio (resíduo de 1 cm)
FRENTE_POSES={0:(6.555,-57.059,167.38,2.813),1:(8.668,-46.530,174.96,1.709),2:(4.690,-43.986,87.36,1.80),3:(8.622,-43.595,264.68,1.80),4:(-3.674,-43.562,264.77,1.80),6:(11.160,-41.493,165.18,1.80)}
def pose_gerador(e):
    """(u, v, h, z) da esfera e. Regra única: poses_entrada.json, se a esfera estiver lá; senão ajuste_patio.json (u, v, h) com
    z = Z_MEZANINO para as esferas do mezanino e Z_TERREO para as demais."""
    e=int(e);PE=_json('poses_entrada.json')
    if FRENTE_NOVA and e in FRENTE_POSES and (e!=4 or VARANDA_NOVA):return FRENTE_POSES[e]
    if e==4 and VARANDA_NOVA:return VARANDA_POSE4
    if e==5 and OESTE_NOVO:return OESTE_POSE5
    if str(e) in PE:u,v,h,z=PE[str(e)];return float(u),float(v),float(h),float(z)
    u,v,h=_json('ajuste_patio.json')['esferas'][str(e)]
    return float(u),float(v),float(h),(Z_MEZANINO if e in MEZANINO else Z_TERREO)

def pose(e):
    "(u, v, h, z) da esfera e no modelo gravado: a de pose_gerador(), levada por bloco_O() (só muda a oeste: 5, 17 e 49), e com a altura contada do zero do modelo (NIVEL_ESFERAS). O gerador usa pose_gerador()."
    u,v,h,z=pose_gerador(e);return float(bloco_O((u,v,z))[0]),v,h,z-(NIVEL_SUL if int(e) in NIVEL_ESFERAS else 0.)

def pose_teste(e):
    """como pose(e), mas se a variável de ambiente POSES apontar para um arquivo no formato de poses_entrada.json, as esferas
    que estiverem nele usam a pose de lá (teste de hipótese). As outras seguem a regra de pose()."""
    arq=os.environ.get('POSES')
    if arq:
        P=json.load(open(arq))
        if str(int(e)) in P:u,v,h,z=P[str(int(e))];return float(u),float(v),float(h),float(z)
    return pose(e)

def esferas_com_pose():
    return sorted({int(k) for k in _json('poses_entrada.json')}|{int(k) for k in _json('ajuste_patio.json')['esferas']})

# ---------------- direções e pontos ----------------
def az_el_de(U,V,Z,u,v,h,z):
    "ponto (U, V, Z) do prédio visto da câmera em (u, v, z) com rumo h → (az, el) nivelados, relativos à esfera"
    d0=np.asarray(U,float)-u;d1=np.asarray(V,float)-v
    az=(np.degrees(np.arctan2(d1,d0))+AX-h+180)%360-180;el=np.degrees(np.arctan2(np.asarray(Z,float)-z,np.hypot(d0,d1)))
    return az,el

def direcao(az,el,h):
    "(az, el) nivelados de uma esfera de rumo h → vetor unitário (u, v, z) no prédio"
    th=np.radians(np.asarray(az,float)-AX+h);e=np.radians(np.asarray(el,float))
    return np.stack([np.cos(e)*np.cos(th),np.cos(e)*np.sin(th),np.sin(e)],-1)

def uv_para_en(u,v):
    u=np.asarray(u,float);v=np.asarray(v,float);return u*UX+v*VX,u*UY+v*VY

def en_para_uv(E,N):
    E=np.asarray(E,float);N=np.asarray(N,float);return E*UX+N*UY,E*VX+N*VY

def W3(p):
    "(u, v, z) → three.js/glTF (leste, cima, −norte). Atenção: é uma reflexão (determinante −1); inverte o sentido dos triângulos"
    p=np.asarray(p,float);E,N=uv_para_en(p[...,0],p[...,1]);return np.stack([E,p[...,2],-N],-1)

# ---------------- pixels da foto equirretangular ----------------
def foto_px(azp,elp,W,H):
    return (np.asarray(azp,float)+180)/360*W,(90-np.asarray(elp,float))/180*H

def px_foto(x,y,W,H):
    return np.asarray(x,float)/W*360-180,90-np.asarray(y,float)/H*180

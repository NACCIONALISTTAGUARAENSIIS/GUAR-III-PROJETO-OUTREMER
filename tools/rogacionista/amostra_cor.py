import sys,json,numpy as np,cv2
O=sys.argv[1];K=json.load(open(f'{O}/rog/ordem_folha.json'))
def cor(e,az,el,r=14):
    im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');H,W=im.shape[:2];x=int((az+180)/360*W);y=int((90-el)/180*H);q=im[y-r:y+r,x-r:x+r][...,::-1].reshape(-1,3);return tuple(np.round(np.median(q,0)/255,2).tolist())
for nome,e,az,el in [('parede mez 47',47,30,15),('parede mez 47b',47,20,5),('dado mez 47',47,28,-20),('parede 13 bloco',13,-90,8),('parede 13 bloco b',13,-75,12),('parapeito 10',10,-90,28),('parede terreo 10',10,-85,0),('dado terreo 10',10,-90,-13),('faixa alta 10',10,-90,11),('forro 10',10,-90,17),('forro 13',13,160,6),('fech 10',10,70,23),('fech 43',43,40,20),('cob 13 centro',13,-90,33),('cob 13 flanco',13,-60,33),('faixa azul 13',13,-90,23),('aleta 43',43,-52,-20),('coluna 10',10,-20,10),('ped 10',10,-12,-11),('degrau 10',10,88,-14),('capa escada 10',10,80,-1),('vaso 10',10,-20,-14),('piso 13',13,-90,-22),('piso 10',10,60,-30),('granilite 16',16,0,-40),('ceramica 10',10,170,-30),('mez 47',47,60,-35)]:
    print(nome,cor(e,az,el))

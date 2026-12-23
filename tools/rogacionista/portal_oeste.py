# Portal oeste e chapa azul (segunda pele), por leituras nas esferas 17, 15 e 5 (23/12/2026). Uso: portal_oeste.py   (só lê poses e inclinação; as leituras são pixels convertidos em az e el da foto)
# Chão: a leitura do contato com o piso dá (u, v), com o piso em z 0. Alturas: a leitura cruzada com um plano u ou v conhecido dá z e a outra coordenada.
# Prova interna: peças horizontais (topo do portão, trilho, barrado, janela) lidas nas duas pontas têm de dar a mesma altura; a largura da folha tem de ser a do vão que ela fecha.
import numpy as np,geo
def raio(e,a,el):
    u,v,h,z=geo.pose(e);X,Y=geo.foto_para_nivel(np.array([a],float),np.array([el],float),*geo.inclinacao(e));return np.array([u,v,z]),np.ravel(geo.direcao(X,Y,h))
def chao(e,a,el,z0=0.):o,d=raio(e,a,el);return o+(z0-o[2])/d[2]*d
def plano(e,a,el,eixo,c):o,d=raio(e,a,el);k='uv'.index(eixo);return o+(c-o[k])/d[k]*d
CHAO=[(17,'poste 1 da chapa',-62.62,-30.72),(17,'poste 2',-79.91,-14.96),(17,'poste 3',-84.82,-9.72),(17,'poste 4',-86.87,-7.32),(17,'poste 5',-88.16,-5.90),
 (5,'poste A (norte)',43.60,-29.52),(5,'poste B',71.43,-12.69),(5,'poste C',77.50,-8.50),(5,'poste D',80.79,-5.86),(5,'poste E',82.43,-4.50),(5,'poste F',83.54,-3.54),(5,'poste G',84.31,-2.93),
 (5,'parede azul, pé',46.60,-26.70),(5,'parede azul, pé',61.60,-17.82),(5,'parede azul, pé',72.07,-11.64),(5,'parede azul, pé',77.79,-7.60),(5,'parede azul, fim',80.14,-6.03),(5,'tubo de descida',39.3,-31.3),
 (17,'pilar 1, NO',-38.71,-27.77),(17,'pilar 1, SO',-27.91,-30.34),(17,'pilar 1, SE',-25.86,-27.57),(17,'montante fixo, pé S',-22.94,-28.),(17,'pilar 2, NO',-18.14,-13.43),(17,'pilar 2, SO',-12.34,-13.66),(15,'pilar 2, SE',7.28,-10.10),(15,'pilar 2, NE',11.42,-10.38),
 (17,'parede norte do recuo',-26.29,-15.66),(17,'parede norte do recuo',-20.43,-12.),(17,'parede norte do recuo',-18.29,-10.57),(17,'mesinha, pé',-25.43,-15.49),(17,'mesinha, pé',-22.43,-15.86),(17,'mesinha, pé',-21.06,-14.63),(17,'piso azul/cinza',-43.13,-24.72),(17,'piso azul/cinza',-66.22,-33.60),(15,'portão fechado, pé',1.43,-6.53)]
PL=[(17,'portão, topo S',-39.48,12.56,'u',-13.32),(17,'portão, topo N',-63.72,7.16,'u',-13.32),(17,'portão, pé N',-63.36,-17.08,'u',-13.32),(17,'portão, travessa S',-39.48,-6.88,'u',-13.32),(17,'trilho, topo S',-39.48,14.96,'u',-13.32),(17,'trilho, topo N',-64.20,8.07,'u',-13.32),(17,'pendural, pé',-57.19,10.40,'u',-13.32),(17,'pendural, topo',-57.19,16.64,'u',-13.32),
 (17,'janela, topo S',-46.80,7.04,'u',-13.12),(17,'janela, topo N (cortada pelo poste)',-66.24,4.04,'u',-13.12),(17,'janela, base S',-46.80,-8.56,'u',-13.12),(17,'barrado azul S',-43.20,-9.23,'u',-13.12),(17,'barrado azul N',-62.16,-6.35,'u',-13.12),(17,'aparelho de ar, topo S',-64.08,13.52,'u',-13.12),(17,'aparelho de ar, base S',-64.08,7.04,'u',-13.12),
 (17,'pilar 1, barrado',-38.40,-10.84,'u',-13.65),(17,'pilar 1, barrado',-28.43,-11.71,'u',-13.65),(17,'montante fixo, topo',-23.86,14.86,'u',-13.28),(17,'viga cinza, base',-15.14,16.14,'u',-13.12),(17,'viga cinza, topo',-15.14,17.14,'u',-13.12),(17,'pilar 2, barrado',-15.29,-4.23,'u',-8.7),(15,'pilar 2, barrado',9.09,-3.02,'u',-8.35),
 (15,'portão fechado, topo S',-5.02,3.96,'u',-13.32),(15,'portão fechado, topo N',6.84,4.04,'u',-13.32),(15,'grade de cima, fim N',3.56,7.45,'u',-13.),(15,'fresta para fora, O',11.27,2.71,'u',-13.32),(15,'fresta para fora, L',11.79,2.71,'u',-13.32),
 (17,'chapa, quina de baixo',-66.5,-15.5,'v',-4.3),(17,'chapa, borda a 2,6 m',-71.5,18.8,'v',-4.3),(17,'poste 1, no alto',-69.9,18.8,'v',-4.5)]
if __name__=='__main__':
    print('contato com o chão');[print(f'  {e:2d} {n:26s} u {p[0]:7.2f} v {p[1]:7.2f}') for e,n,a,b in CHAO for p in (chao(e,a,b),)]
    print('sobre um plano');[print(f'  {e:2d} {n:36s} {k}={c:<7} u {p[0]:7.2f} v {p[1]:7.2f} z {p[2]:5.2f}') for e,n,a,b,k,c in PL for p in (plano(e,a,b,k,c),)]
    print('chapa pela 5, quina norte a z 1,05:',chao(5,38.2,-17.6,1.05).round(2),'; fecho branco junto da parede:',chao(5,33.6,-14.3,1.05).round(2))
    print('borda de cima contra o céu, a z 7,8 (5):',*[chao(5,a,e,7.8).round(2).tolist() for a,e in ((83.2,30.),(87.4,9.))],' (17):',chao(17,-91.,18.,7.8).round(2).tolist())
    p=[chao(17,a,b)[1] for e,n,a,b in CHAO if e==17 and n.startswith('poste')];k=np.arange(5);m,b=np.polyfit(k,p,1);A=chao(5,43.6,-29.52)[1]
    print(f'postes: passo pela 17 {-m:.2f} m; do poste 1 (17) ao poste A (5), 8 vãos de {(p[0]-A)/8:.3f} m')
    # pilar 2 pelas duas esferas: câmera da 15 calibrada no portão (u −13,32), espessura de 0,35 suposta (a do pilar 1)
    o=geo.pose(15);D=(o[0]-chao(15,1.43,-6.53)[0]);f=(o[0]+13.32)/D;L=o[0]-(o[0]-chao(15,7.28,-10.10)[0])*f;print(f'15: escala {f:.3f} (câmera a {1.75*f:.2f} m sobre o piso do corredor); pilar 2, face leste u {L:.2f}; face oeste pela 17, sem escala, u {chao(17,-15.2,-13.55)[0]:.2f}')

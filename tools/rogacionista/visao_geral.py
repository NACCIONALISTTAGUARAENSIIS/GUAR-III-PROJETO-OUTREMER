# Panorâmica reduzida com réguas leves: python visao_geral.py O esfera saida [el0 el1]
import sys,json,cv2
O,e,sai=sys.argv[1],int(sys.argv[2]),sys.argv[3];e0=float(sys.argv[4]) if len(sys.argv)>4 else -65;e1=float(sys.argv[5]) if len(sys.argv)>5 else 65
K=json.load(open(f'{O}/rog/ordem_folha.json'));im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');H,W=im.shape[:2];y0,y1=int((90-e1)/180*H),int((90-e0)/180*H);c=im[y0:y1];s=2000/W;c=cv2.resize(c,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
for az in range(-180,180,15):
    x=int((az+180)/360*W*s);cv2.line(c,(x,0),(x,10 if az%45 else 20),(255,0,255),1);cv2.putText(c,str(az),(x+2,32),0,.42,(255,0,255),1)
for el in range(int(e0//15*15),int(e1)+1,15):
    y=int(((90-el)/180*H-y0)*s)
    if 0<=y<c.shape[0]:cv2.line(c,(0,y),(14,y),(0,255,255),1);cv2.putText(c,str(el),(16,y+4),0,.42,(0,255,255),1)
cv2.imwrite(sai,c,[cv2.IMWRITE_JPEG_QUALITY,86])

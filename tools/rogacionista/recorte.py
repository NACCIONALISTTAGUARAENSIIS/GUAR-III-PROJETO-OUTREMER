# recorte equirretangular da foto em resolução total com régua de elevação: python recorte.py O indice az0 az1 el0 el1 saida
import sys,json
from PIL import Image,ImageDraw
O,i,a0,a1,e0,e1,sai=sys.argv[1],int(sys.argv[2]),*map(float,sys.argv[3:7]),sys.argv[7]
k=json.load(open(f'{O}/rog/ordem_folha.json'))[i];im=Image.open(f'{O}/rog/eqr/{k}.jpg').convert('RGB');W,H=im.size
x=lambda a:(a+180)/360*W;y=lambda e:(90-e)/180*H
c=im.crop((int(x(a0)),int(y(e1)),int(x(a1)),int(y(e0))));f=max(1,min(3,1500/max(c.size)));c=c.resize((int(c.width*f),int(c.height*f)),Image.BICUBIC);d=ImageDraw.Draw(c)
pa=W/360*f
st=1 if (e1-e0)<=30 else 2
e=int(e0)
while e<=e1:
    if e%st==0:
        v=(e1-e)*pa;cor=(255,255,0) if e%5==0 else (0,255,255);d.line([0,v,c.width,v],fill=cor,width=1);d.rectangle([0,v-6,28,v+6],fill='black');d.text((2,v-6),str(e),fill=cor)
    e+=1
a=int(a0)
while a<=a1:
    if a%5==0:
        u=(a-a0)*pa;d.line([u,0,u,14],fill=(255,0,255),width=2);d.text((u+2,14),str(a),fill=(255,0,255))
    a+=1
c.save(sai,quality=90);print(sai,c.size)

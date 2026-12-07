import json,sys
from PIL import Image,ImageDraw
O=sys.argv[1];inv=json.load(open(f'{O}/rog/inventario.json'));ids=sorted(inv,key=lambda k:(inv[k]['level'][1],-inv[k]['lat']))
json.dump(ids,open(f'{O}/rog/ordem_folha.json','w'))
w,h=660,330
for f in range(0,60,20):
    sh=Image.new('RGB',(w*4,h*5),'black');d=ImageDraw.Draw(sh)
    for i,k in enumerate(ids[f:f+20]):
        im=Image.open(f'{O}/rog/eqr/{k}.jpg').convert('RGB').resize((w,h));x,y=(i%4)*w,(i//4)*h;sh.paste(im,(x,y));d.rectangle([x,y,x+150,y+15],fill='black');d.text((x+3,y+2),f'{f+i} N{inv[k]["level"][1]} {k[-6:]}',fill='yellow')
    sh.save(f'{O}/an/folha{f//20}.jpg',quality=80)

# Extrai pontos SuperPoint de cada esfera em 8 vistas perspectivas de 90° (horizonte, sem a inclinação da foto).
# Guarda por esfera: azimute e elevação de cada ponto (no referencial nivelado da câmera) e descritores.
# Uso (python3 com PYTHONPATH=rog/pylib:ext/LightGlue): pontos_lg.py O esferas(sep. por vírgula ou all) saida_dir [lado_px=640] [max_pontos=2048]
import sys,os,json,math,numpy as np,cv2,torch
from lightglue import SuperPoint
O,ES,SA=sys.argv[1],sys.argv[2],sys.argv[3];N=int(sys.argv[4]) if len(sys.argv)>4 else 640;MK=int(sys.argv[5]) if len(sys.argv)>5 else 2048
torch.set_num_threads(4)
K=json.load(open(f'{O}/rog/ordem_folha.json'));INC=json.load(open('data/rogacionista/inclinacao.json'))
ids=list(range(len(K))) if ES=='all' else [int(x) for x in ES.split(',')]
os.makedirs(SA,exist_ok=True);ex=SuperPoint(max_num_keypoints=MK).eval()
f=N/2/math.tan(math.radians(45));xs=(np.arange(N)+.5-N/2)/f;X,Y=np.meshgrid(xs,xs)
for e in ids:
    if str(e) not in INC:print('sem inclinação',e);continue
    a,b=(-.75,.67) if e==46 else (INC[str(e)]['A'],INC[str(e)]['B']);im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');H,W=im.shape[:2];out={}  # 46: correção manual usada em todo o projeto
    for k in range(8):
        yaw=k*45.-180.
        # raio da vista: frente = yaw, x para a direita (azimute crescente), y para baixo
        d=np.stack([np.ones_like(X),X,-Y],-1);d/=np.linalg.norm(d,axis=-1,keepdims=True)
        az=yaw+np.degrees(np.arctan2(d[...,1],d[...,0]));el=np.degrees(np.arcsin(d[...,2]));az=(az+180)%360-180
        r=np.radians(az);az2=az+np.tan(np.radians(el))*(a*np.cos(r)+b*np.sin(r));el2=el+b*np.cos(r)-a*np.sin(r)
        v=cv2.remap(im,((az2+180)/360*W%W).astype('f4'),((90-el2)/180*H).astype('f4'),cv2.INTER_AREA if False else cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
        t=torch.from_numpy(cv2.cvtColor(v,cv2.COLOR_BGR2RGB)).permute(2,0,1).float()[None]/255.
        with torch.no_grad():r_=ex({'image':t})
        kp=r_['keypoints'][0].numpy();px=(kp[:,0]+.5-N/2)/f;py=(kp[:,1]+.5-N/2)/f
        dd=np.stack([np.ones_like(px),px,-py],-1);dd/=np.linalg.norm(dd,axis=-1,keepdims=True)
        out[f'kp{k}']=kp;out[f'ds{k}']=r_['descriptors'][0].numpy().astype('f2');out[f'sc{k}']=r_['keypoint_scores'][0].numpy()
        out[f'az{k}']=((yaw+np.degrees(np.arctan2(dd[:,1],dd[:,0]))+180)%360-180).astype('f4');out[f'el{k}']=np.degrees(np.arcsin(dd[:,2])).astype('f4')
    np.savez_compressed(f'{SA}/p{e}.npz',N=N,**out);print(e,sum(len(out[f'kp{k}']) for k in range(8)),flush=True)

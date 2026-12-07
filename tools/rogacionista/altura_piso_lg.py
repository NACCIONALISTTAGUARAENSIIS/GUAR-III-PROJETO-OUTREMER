# Altura de cada câmera acima do piso, sem supor o tripé: triangula os casamentos LightGlue de pares de esferas
# (poses atuais; a escala vem da distância horizontal entre as esferas) e toma os pontos do piso (os dois raios
# descendo mais de 15°, resíduo epipolar < 0,25°, paralaxe > 3°). A mediana de z desses pontos é o piso; a câmera fica
# z_câmera − z_piso acima dele. Uso: altura_piso_lg.py dir_casamentos par1 par2 ...   (par = 54-56)
import sys,json,math,numpy as np
AX=83.1;PE=json.load(open('data/rogacionista/poses_entrada.json'));AJ=json.load(open('data/rogacionista/ajuste_patio.json'))['esferas']
def pose(e):
    if str(e) in PE:u,v,h,z=PE[str(e)];return np.array([u,v,z]),h
    u,v,h=AJ[str(e)];return np.array([u,v,5.12 if e in (43,44,45,46,47,48) else 1.75]),h
def vec(az,el,h):
    th=np.radians(az-AX+h);e=np.radians(el);return np.stack([np.cos(e)*np.cos(th),np.cos(e)*np.sin(th),np.sin(e)],-1)
for par in sys.argv[2:]:
    a,b=map(int,par.split('-'));M=np.load(f'{sys.argv[1]}/m{a}-{b}.npz');FA,FB=M['FA'].astype('f8'),M['FB'].astype('f8')
    (ca,ha),(cb,hb)=pose(a),pose(b);ra=vec(FA[:,0],FA[:,1],ha);rb=vec(FB[:,0],FB[:,1],hb)
    t=cb-ca;tn=t/np.linalg.norm(t);n=np.cross(tn,rb);res=np.einsum('ij,ij->i',ra,n)/(np.linalg.norm(n,axis=1)+1e-9)
    w=ca-cb;B=np.einsum('ij,ij->i',ra,rb);D=ra@w;E=rb@w;den=1-B*B;la=(B*E-D)/den;lb=(E-B*D)/den
    X=(ca+la[:,None]*ra+cb+lb[:,None]*rb)/2;par_=np.degrees(np.arccos(np.clip(B,-1,1)))
    k=(FA[:,1]<-15)&(FB[:,1]<-15)&(np.abs(res)<.0044)&(par_>3)&(la>.3)&(lb>.3)
    if k.sum()<5:print(f'{par}: só {k.sum()} pontos de piso');continue
    z=X[k,2];zm=np.median(z);mad=np.median(np.abs(z-zm))*1.4826
    print(f'{par}: {k.sum():4d} pontos de piso, z mediano {zm:.3f} (±{mad:.3f}, erro da mediana ±{1.25*mad/math.sqrt(k.sum()):.3f}) → câmera {a} a {ca[2]-zm:.2f} m e {b} a {cb[2]-zm:.2f} m acima do piso')

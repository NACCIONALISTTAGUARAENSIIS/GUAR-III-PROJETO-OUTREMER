// Varredura de frestas no visualizador (13/12/2026). Roda no console de uma CÓPIA de visualizador.html com os ganchos
//   window.R=r;window.CENA=cena;window.TT=T;   (logo depois de window.CAM=cam;)
// e com o modo Modelo carregado (botão "Modelo"). PTS vem de frestas.py pontos (arquivo _visor.json servido ao lado da página).
// Para cada ponto de vista, as 6 faces de um cubo (90°, 512 px) com o fundo magenta; cada componente de fundo que NÃO toca a borda
// da imagem está cercado de peças: é uma fresta, um rasgo ou um vão (ou o céu entre barras de grade, legítimo). Grava o pixel
// semente e, a partir dele, quantos pixels de fundo há para a direita, a esquerda, cima e baixo (para frestas.py medir a largura).
// CUIDADO: o fit() do visualizador repõe cam.aspect na proporção da janela a cada redimensionamento; PREP força fov 90 e aspect 1
// antes de cada quadro (a primeira varredura, sem isso, saiu achatada e a reprojeção em Python não batia).
// readPixels devolve as linhas de baixo para cima (y = 0 embaixo), e frestas.py usa essa convenção.
// Fim: window.FIM === true; o resultado é window.OUT2 (mandar para o servidor ou copiar como JSON para frestas.py classifica).
window.PREP=function(i,f,N){const R=window.R,cam=window.CAM;R.setPixelRatio(1);R.setSize(N,N,false);cam.fov=90;cam.aspect=1;cam.near=.05;cam.far=400;cam.updateProjectionMatrix();
 const dirs=[[0,0],[90,0],[180,0],[270,0],[0,89.9],[0,-89.9]];const [nome,x,y,z]=PTS[i];cam.position.set(x,y,z);const [a,p]=dirs[f];
 cam.rotation.order='YXZ';cam.rotation.set(p*Math.PI/180,-a*Math.PI/180,0);cam.updateMatrixWorld();R.setClearColor(0xff00ff,1);R.clear();R.render(window.CENA,cam)};
window.SWEEP2=async function(i0,i1){const R=window.R,gl=R.getContext(),N=512;R.setAnimationLoop(null);
 const buf=new Uint8Array(N*N*4),mask=new Uint8Array(N*N),lab=new Int32Array(N*N),stack=new Int32Array(N*N);const out=window.OUT2=[];
 for(let i=i0;i<Math.min(i1,PTS.length);i++){for(let f=0;f<6;f++){PREP(i,f,N);gl.readPixels(0,0,N,N,gl.RGBA,gl.UNSIGNED_BYTE,buf);
   let nm=0;for(let k=0;k<N*N;k++){const m=(buf[4*k]>250&&buf[4*k+1]<5&&buf[4*k+2]>250)?1:0;mask[k]=m;lab[k]=0;nm+=m}if(!nm)continue;let L=0;
   for(let k=0;k<N*N;k++){if(!mask[k]||lab[k])continue;L++;let sp=0;stack[sp++]=k;lab[k]=L;let n=0,borda=false,x0=N,x1=0,y0=N,y1=0;
    while(sp){const q=stack[--sp];n++;const qx=q%N,qy=(q/N)|0;if(qx<x0)x0=qx;if(qx>x1)x1=qx;if(qy<y0)y0=qy;if(qy>y1)y1=qy;if(qx==0||qy==0||qx==N-1||qy==N-1)borda=true;
     if(qx<N-1&&mask[q+1]&&!lab[q+1]){lab[q+1]=L;stack[sp++]=q+1}if(qx>0&&mask[q-1]&&!lab[q-1]){lab[q-1]=L;stack[sp++]=q-1}
     if(qy<N-1&&mask[q+N]&&!lab[q+N]){lab[q+N]=L;stack[sp++]=q+N}if(qy>0&&mask[q-N]&&!lab[q-N]){lab[q-N]=L;stack[sp++]=q-N}}
    if(borda)continue;const sx=k%N,sy=(k/N)|0;
    const w=(dx,dy)=>{let x=sx,y=sy,s=0;while(x>=0&&y>=0&&x<N&&y<N&&mask[y*N+x]&&s<200){x+=dx;y+=dy;s++}return [x,y,s]};
    out.push([i,f,sx,sy,n,x1-x0+1,y1-y0+1,w(1,0),w(-1,0),w(0,1),w(0,-1)])}}
  window.PROG=i;if(i%5==0)await new Promise(r=>setTimeout(r,0))}
 window.FIM=true;return out.length};
// Uso: window.PTS=await fetch('pontos_visor.json').then(x=>x.json()); document.getElementById('bo').click(); (esperar o modelo)
//      window.FIM=false; SWEEP2(0,1e9);   e, ao fim, JSON.stringify(window.OUT2)

import * as T from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {TL,S,cl,lp,ss,rnd,M,add,outline,Bx,Cy,Sp,prism,tex,pic} from './world.js';
const {U,rx,rz,rh}=TL,nU=U.length,st=U[1];
// a point on the route, any distance, any number of laps
export function P(q){const o=Math.floor(q/S);let w=q-o*S,i=Math.floor(w/st),f=w/st-i;const a=i%nU,b=(i+1)%nU,wrap=i+1>=nU;if(wrap)f=(w-U[nU-1])/(S-U[nU-1]);const bx=wrap?0:rx[b],bz=wrap?0:rz[b],bh=wrap?TL.H:rh[b];return[lp(rx[a],bx,f),lp(rz[a],bz,f),lp(rh[a],bh,f)+o*TL.H]}
export const CRASH=[1,5,8,11,13,16];
const sA=TL.sc[3]+9,sB=TL.sc[5]-9; // the alley
export const HW=q=>{const w=((q%S)+S)%S;return lp(5,3.3,ss(sA-3,sA+3,w)*(1-ss(sB-3,sB+3,w)))};
export const OF=q=>{const w=((q%S)+S)%S;return lp(-1.7,0,ss(sA-3,sA+3,w)*(1-ss(sB-3,sB+3,w)))}; // road centre, sideways from our line
export const L=(q,l)=>{const[x,z,h]=P(q);return[x+Math.cos(h)*l,z-Math.sin(h)*l,h]};
const D4=[[0,1],[1,0],[0,-1],[-1,0]];
export function city(){const G=new T.Group(),bagm={};
 const put=(g,c,p,r=[0,0,0],s=1)=>{const m=new T.Matrix4().compose(new T.Vector3(...p),new T.Quaternion().setFromEuler(new T.Euler(...r,'YXZ')),new T.Vector3(...[].concat(s,s,s).slice(0,3)));const q=(g.index?g.toNonIndexed():g.clone()).applyMatrix4(m);for(const k of Object.keys(q.attributes))if(k!=='position'&&k!=='normal')q.deleteAttribute(k);(bagm[c]??=[]).push(q)};
 // ribbons laid along the route
 const strip=(a,b,l0,l1,y,c,step=.5)=>{const v=[],n=Math.max(1,Math.ceil((b-a)/step));let p=null;for(let i=0;i<=n;i++){const q=a+(b-a)*i/n,A=L(q,l0(q)),B=L(q,l1(q));if(p){const[a0,b0]=p;v.push(a0[0],y,-a0[1],b0[0],y,-b0[1],A[0],y,-A[1], b0[0],y,-b0[1],B[0],y,-B[1],A[0],y,-A[1])}p=[A,B]}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(v,3));g.computeVertexNormals();(bagm[c]??=[]).push(g)};
 put(new T.PlaneGeometry(900,900),'ground',[0,-.08,0],[-Math.PI/2,0,0]);
 const e=(k,d)=>q=>OF(q)+k*(HW(q)+d);
 for(const k of[-1,1]){strip(0,S,k<0?e(k,2.4):e(k,.18),k<0?e(k,.18):e(k,2.4),.02,'path');strip(0,S,k<0?e(k,.2):e(k,0),k<0?e(k,0):e(k,.2),.03,'kerb')}
 strip(0,S,e(-1,0),e(1,0),.04,'road');
 for(let q=2;q<S;q+=8)if(HW(q)>4.9){strip(q,q+3,x=>OF(x)-.07,x=>OF(x)+.07,.075,'line')}
 for(const k of[-1,1]){strip(0,S,x=>OF(x)+k*(HW(x)-.42),x=>OF(x)+k*(HW(x)-.3),.07,'line')}
 for(let i=0;i<520;i++){const q=rnd()*S,l=(rnd()-.5)*8.5*HW(q)/5;strip(q,q+2+rnd()*5,x=>OF(x)+l,x=>OF(x)+l+.06+rnd()*.1,.055,rnd()<.5?'road2':'road3',1.5)}
 // streets carrying straight on at each bend, with something at the end to hit
 const stubs=TL.V.map(([x,z,dx,dz],i)=>({x,z,dx,dz,i,l:CRASH.includes(i)?7.5:21}));
 const roads=[];for(let i=0;i<nU;i+=2)roads.push([rx[i]+Math.cos(rh[i])*OF(U[i]),rz[i]-Math.sin(rh[i])*OF(U[i]),HW(U[i])+2.5]);
 for(const s of stubs){const w=4.6,mx=s.x+s.dx*(s.l/2+3),mz=s.z+s.dz*(s.l/2+3),lx=s.dz*-1.0,lz=-s.dx*-1.0;put(new T.PlaneGeometry(1,1).rotateX(-Math.PI/2),'road',[mx+lx*1.2,.045,-(mz+lz*1.2)],[0,0,0],s.dx?[s.l,1,2*w]:[2*w,1,s.l]);for(let k=5;k<s.l+4;k+=1.5)roads.push([s.x+s.dx*k+lx*1.2,s.z+s.dz*k+lz*1.2,w+.6])}
 const boxes=[];const free=(x0,x1,z0,z1,pad=0)=>{for(const[x,z,r]of roads){const dx=Math.max(x0-x,0,x-x1),dz=Math.max(z0-z,0,z-z1);if(dx*dx+dz*dz<(r+pad)**2)return false}for(const b of boxes)if(x0<b[1]-.02&&x1>b[0]+.02&&z0<b[3]-.02&&z1>b[2]+.02)return false;return true};
 const wall=['w1','w2','w3','w4','w5'],SG=['KEBABS','CHIPPY','BARBERS','TANNING','VAPES','BOOKIES','CASH 4 GOLD','LAUNDRETTE','NAILS','PIZZA','OFF LICENCE','PET SHOP','MATTRESSES','CURRY'];
 const SC=['#ff3f7f','#22c7b8','#ffb52e','#7b5cff','#ff6a3d','#2f8fff'];let sn=0;const sgT={};const sign=(t,c)=>sgT[t+c]??=tex(512,96,(g,w,h)=>{g.fillStyle=c;g.fillRect(0,0,w,h);g.font='66px Archivo';g.fillStyle='#fffbe8';g.textAlign='center';g.textBaseline='middle';g.lineWidth=10;g.strokeStyle='#0d0a1e';g.lineJoin='round';g.strokeText(t,w/2,h/2+5,w-40);g.fillText(t,w/2,h/2+5,w-40)});
 // one building: box, windows on the sides you can see, shop along the bottom facing the road
 const build=(x0,x1,z0,z1,H,f,name,alley)=>{boxes.push([x0,x1,z0,z1]);const cx=(x0+x1)/2,cz=(z0+z1)/2,X=x1-x0,Z=z1-z0,w=wall[rnd()*5|0];put(Bx(X,H,Z),w,[cx,H/2,-cz]);put(Bx(X+.3,.35,Z+.3),'trim',[cx,H+.1,-cz]);if(rnd()<.5)put(Bx(1.6,1.5,1.6),'trim',[cx+X*.2,H+.9,-cz]);
  for(let d=0;d<4;d++){const[fx,fz]=D4[d],W=fx?Z:X,off=(fx?X:Z)/2+.04,n=Math.max(1,Math.floor((W-.8)/2)),ry=fx?Math.PI/2:0;if(d!==f&&rnd()<.12)continue;for(let y=(d===f&&!alley?4.6:2.2);y<H-1;y+=2.7)for(let i=0;i<n;i++){const u=(i-(n-1)/2)*(W-.6)/n;const px=cx+fx*off+(fx?0:u),pz=cz+fz*off+(fx?u:0);put(Bx(1.02,1.45,.09),rnd()<.36?(rnd()<.8?'lit':'lit2'):'glass',[px,y,-pz],[0,ry,0])}}
  if(f==null||alley)return;const[fx,fz]=D4[f],W=fx?Z:X,off=(fx?X:Z)/2,ry=Math.atan2(fx,-fz),at=(u,o,y)=>[cx+fx*(off+o)+(fx?0:u),y,-(cz+fz*(off+o)+(fx?u:0))],R=fx?Math.PI/2:0;put(Bx(W-.5,2.5,.1),rnd()<.75?'shop':'shop2',at(0,.03,1.35),[0,R,0]);for(let i=0;i<4;i++)put(Bx(.12,2.5,.16),'trim',at((i-1.5)*(W-.7)/3,.05,1.35),[0,R,0]);const c=SC[sn%6];const t=name||SG[sn%SG.length];sn++;
  pic(G,Math.min(W-.4,name?9:7.2),name?1.7:1.15,sign(t,c),{p:at(0,.14,name?3.6:3.25),r:[0,ry,0]});if(!name&&rnd()<.6)put(prism([[0,2.65],[1.1,2.35],[0,2.8]],()=>W/2-.4),rnd()<.5?'awn':'awn2',at(0,.05,0),[0,ry+Math.PI,0])};
 // the bank first: set back and turned a little so you can read it
 const bk=new T.Group();{const by=L(20.5,10.9);bk.position.set(by[0],0,-by[1]);bk.rotation.y=-.8;G.add(bk);const C='#f3dfb8';add(bk,Bx(9,7.2,6),C,{p:[0,3.6,-3],w:.06});add(bk,Bx(9.8,.5,7.4),C,{p:[0,.22,-2.6],w:.05});for(const x of[-3.6,-1.9,1.9,3.6])add(bk,Cy(.34,.4,4.6,14),'#fff3d6',{p:[x,2.75,.65],w:.045});add(bk,Bx(9.4,1.25,1.7),C,{p:[0,5.65,.4],w:.05});add(bk,prism([[-4.9,6.3],[4.9,6.3],[0,8.4]],()=>.8),C,{p:[0,0,.3],r:[0,Math.PI/2,0],w:.05});
  pic(bk,5.6,1.05,tex(560,105,(g,w,h)=>{g.font='100px Archivo';g.fillStyle='#8a2f3c';g.textAlign='center';g.textBaseline='middle';g.fillText('BANK',w/2,h/2+6)}),{p:[0,5.68,1.27]});add(bk,Bx(2.5,3.6,.1),'#2b2140',{p:[0,2.2,.03]});add(bk,Bx(2.1,3.3,.1),'#ffd873',{flat:1,p:[0,2.1,.06]});boxes.push([by[0]-3.6,by[0]+8,by[1]-6.5,by[1]+8.5],[5.5,26,-8,by[1]-5]);for(let i=0;i<4;i++)put(Cy(.13,.16,.95,10),'kerb',[5.3,.5,-(1.5+i*2.6)]);put(new T.PlaneGeometry(24,30).rotateX(-Math.PI/2),'path',[17.3,.01,-8])}
 const al=add(bk,Bx(.8,.8,.35),new T.MeshBasicMaterial({color:'#ff2b3d'}),{p:[2.75,4.1,.2],w:.04});
 // shops at the ends of those streets
 const EN={0:'CHIPPY',1:'DONUTS',2:'BATHROOMS',3:'SOFA WORLD',4:'PET SHOP',5:'FRUIT & VEG',6:'BAKERY',7:'POTTERY',8:'WEDDING CAKES',9:'POLICE STATION',10:'TROPHY SHOP',11:'MATTRESSES',12:'CRASH REPAIRS',13:'GLASS SHOP',14:'PILLOWS',15:'DRUM SHOP',16:'BALLOONS',17:'DONUTS'};
 for(const s of stubs){const k=s.l+3.4,lx=-s.dz,lz=s.dx,ox=s.x+lx*1.2,oz=s.z+lz*1.2,f=D4.findIndex(([a,b])=>a===-s.dx&&b===-s.dz);const a=ox+s.dx*k-Math.abs(lx)*7,b=ox+s.dx*(k+9)+Math.abs(lx)*7,c=oz+s.dz*k-Math.abs(lz)*7,d=oz+s.dz*(k+9)+Math.abs(lz)*7;const X0=Math.min(a,b),X1=Math.max(a,b),Z0=Math.min(c,d),Z1=Math.max(c,d);build(X0,X1,Z0,Z1,10+rnd()*5,f,EN[s.i])}
 // terraces of shops down both sides, wherever they fit
 for(let q=0;q<S;q+=1)for(const k of[-1,1]){const[x,z,h]=P(q),a=((Math.round(h/(Math.PI/2))%4)+4)%4;if(Math.abs(h-Math.round(h/(Math.PI/2))*Math.PI/2)>.02)continue;const[dx,dz]=D4[a],nx=dz*k,nz=-dx*k,o=OF(q)*k+HW(q)+2.55,tight=HW(q)<4;for(const W of[9.5,7,4.5]){const x0=x+nx*o,z0=z+nz*o,x1=x0+nx*8+dx*W,z1=z0+nz*8+dz*W;const bb=[Math.min(x0,x1),Math.max(x0,x1),Math.min(z0,z1),Math.max(z0,z1)];if(free(...bb)){const f=D4.findIndex(([p,r])=>p===-nx&&r===-nz);build(...bb,tight?11+rnd()*5:7+rnd()*9,f,null,tight);break}}}
 // corners: fill what is left with little blocks, then towers behind
 for(let i=0;i<9000;i++){const[x,z]=L(rnd()*S,(rnd()-.5)*70),W=4+rnd()*8,Z=4+rnd()*8,b=[x-W/2,x+W/2,z-Z/2,z+Z/2];if(free(...b,.4))build(...b,(i<2500?14:7)+rnd()*13,null)}
 // lamps, bins, market, washing
 const glow=[];for(let q=6,i=0;q<S-4;q+=21,i++){if(HW(q)<4.9)continue;const k=i%2?1:-1;const[x,z,h]=L(q,OF(q)+k*(HW(q)+1.2));if(roads.some(([a,b,r])=>Math.hypot(a-x,b-z)<r-1.9))continue;const ax=Math.cos(h)*-k,az=Math.sin(h)*k;put(Cy(.06,.1,6,8),'post',[x,3,-z]);put(Bx(1.8,.09,.12),'post',[x+ax*.8,5.95,-(z+az*.8)],[0,-h,0]);put(Bx(.8,.13,.28),'glow',[x+ax*1.5,5.86,-(z+az*1.5)],[0,-h,0]);glow.push([x+ax*1.5,z+az*1.5])}
 const M0=TL.sc[6]+8,M1=TL.sc[8]-8;for(let q=M0;q<M1;q+=4.6)for(const k of[-1,1]){if(Math.abs(q-TL.sc[7])<13)continue;const[x,z,h]=L(q,OF(q)+k*(HW(q)+1.15));put(Bx(1.5,.9,2.8),'wood',[x,.45,-z],[0,-h,0]);for(let i=0;i<14;i++){const c=['orange','red','lime'][(q*3+i/5|0)%3];const[a,b]=L(q-1.1+(i%5)*.55,OF(q)+k*(HW(q)+.75+(i/5|0)*.4));put(Sp(.2,4),c,[a,1.02+(i%2)*.05,-b])}for(const o of[-1.3,1.3]){const[a,b]=L(q+o,OF(q)+k*(HW(q)+.55));put(Cy(.04,.04,2.4,6),'post',[a,1.2,-b])}for(let i=0;i<5;i++){const[a,b]=L(q-1.2+i*.6,OF(q)+k*(HW(q)+1.1));put(Bx(1.9,.08,.6),i%2?'white':(q*7|0)%2?'awn':'awn2',[a,2.45,-b],[0,-h,k*.22])}}
 for(let q=sA;q<sB;q+=7){const mid=Math.abs(q-TL.sc[4])<9;if(mid)continue;const[x,z,h]=L(q,0);put(Bx(6+2*2.4,.03,.03),'post',[x,6.6,-z],[0,-h,0]);for(let i=0;i<6;i++){const[a,b]=L(q,-3.6+i*1.4);put(Bx(.8,.9+(i%3)*.3,.04),['white','awn','lit','awn2','shop2','red'][(i+(q|0))%6],[a,6-(i%3)*.15,-b],[0,-h,0])}for(const k of[-1,1]){const[a,b]=L(q+3,k*(HW(q)+1.1));put(Cy(.42,.36,1.1,12),k>0?'bin':'bin2',[a,.55,-b]);put(Cy(.46,.46,.12,12),'trim',[a,1.14,-b])}}
 const col={ground:'#1d1a38',road:'#343461',road2:'#3c3d6c',road3:'#2e2e58',line:'#cfd6ff',kerb:'#8d8fc0',path:'#4c4a7c',w1:'#7a4470',w2:'#4d4a8f',w3:'#8e4f5e',w4:'#3c5a8c',w5:'#66478e',trim:'#2a2550',glass:'#26305e',lit:'#ffd873',lit2:'#ff9ec7',shop:'#ffe9a8',shop2:'#8ff0e4',awn:'#ff3f7f',awn2:'#22c7b8',post:'#2a2550',glow:'#fff3c0',wood:'#a8693c',orange:'#ff9a2e',red:'#ff4455',lime:'#a8e04a',white:'#fff8ec',bin:'#3f9a6a',bin2:'#6d72a8'};
 const FL=['ground','road','road2','road3','line','kerb','path','lit','lit2','shop','shop2','glow','glass'],OU={w1:.07,w2:.07,w3:.07,w4:.07,w5:.07,trim:.04,awn:.03,awn2:.03,post:.025,wood:.03,bin:.03,bin2:.03,orange:.02,red:.02,lime:.02};
 for(const[c,l]of Object.entries(bagm)){const g=mergeGeometries(l);const fl=FL.includes(c);G.add(new T.Mesh(g,M(col[c],fl?{flat:1}:{d:1})));if(OU[c])G.add(outline(g,OU[c]))}
 // pools of lamp light on the road
 const pt=tex(128,128,(g)=>{const q=g.createRadialGradient(64,64,0,64,64,64);q.addColorStop(0,'rgba(255,214,140,.55)');q.addColorStop(1,'rgba(255,214,140,0)');g.fillStyle=q;g.fillRect(0,0,128,128)});for(const[x,z]of glow){const m=new T.Mesh(new T.PlaneGeometry(9,9),new T.MeshBasicMaterial({map:pt,transparent:true,depthWrite:false,blending:T.AdditiveBlending}));m.rotation.x=-Math.PI/2;m.position.set(x,.09,-z);G.add(m)}
 return{G,al,bk,stubs}}

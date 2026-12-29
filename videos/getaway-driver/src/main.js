import * as T from 'three';
import {TL,N,FPS,S,cl,lp,ss,back,hatch,cop,van,robber,bag,add,Sp,Bx,Cy,M,tex,outline} from './world.js';
import {city,P,L,OF,HW,CRASH} from './city.js';
const W=1080,H=1920,VH=1200,TT=N/FPS,TC=TL.TC;
const cv=document.createElement('canvas');cv.width=W;cv.height=H;const g=cv.getContext('2d');
const R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setPixelRatio(1);R.setSize(W,VH);R.autoClear=false;
const Sc=new T.Scene();Sc.fog=new T.Fog('#4a2a78',45,230);
Sc.background=tex(16,VH,(c,w,h)=>{const q=c.createLinearGradient(0,0,0,h*.5);[[0,'#0f0d33'],[.4,'#2f1d66'],[.72,'#8a3587'],[.92,'#f0627c'],[1,'#ff9a72']].forEach(([a,b])=>q.addColorStop(a,b));c.fillStyle=q;c.fillRect(0,0,w,h)});
Sc.add(new T.HemisphereLight('#c9c4ff','#6a4a9a',2.1));const sun=new T.DirectionalLight('#ffd0e4',1.9);Sc.add(sun);Sc.add(sun.target);
const cam=new T.PerspectiveCamera(50,W/VH,.4,900),mir=new T.PerspectiveCamera(30,3.4,.4,400);
const sky=new T.Group();Sc.add(sky);{let s=5;const r=()=>(s=(s*16807)%2147483647)/2147483647;
 const ring=(rad,h,y,f,o)=>{const t=tex(4096,256,f);t.wrapS=T.RepeatWrapping;const m=new T.Mesh(new T.CylinderGeometry(rad,rad,h,64,1,true),new T.MeshBasicMaterial({map:t,transparent:true,side:2,fog:false,depthWrite:false}));m.position.y=y;m.renderOrder=o;sky.add(m)};
 const line=(c,lit,mn,mx)=>(k,w,h)=>{let x=0;while(x<w){const b=26+r()*60,t=mn+r()*(mx-mn);k.fillStyle=c;k.fillRect(x,h-t,b+1,t);if(r()<.3)k.fillRect(x+b/2-2,h-t-22,4,24);k.fillStyle=lit;for(let X=x+6;X<x+b-8;X+=11)for(let Y=h-t+8;Y<h;Y+=14)if(r()<.33)k.fillRect(X,Y,5,7);x+=b}};
 ring(620,150,60,line('#6a2f80','#ff9ab0',50,190),-60);ring(560,120,42,line('#33205f','#ffd873',30,170),-59);
 const f=(gm,c,p)=>{const m=new T.Mesh(gm,new T.MeshBasicMaterial({color:c,fog:false,side:2,depthWrite:false}));m.position.set(...p);m.lookAt(0,40,0);m.renderOrder=-80;sky.add(m)};
 for(let i=0;i<120;i++){const a=r()*6.283,y=150+r()*330;f(new T.CircleGeometry(.8+r()*1.2,6),'#ffffff',[Math.sin(a)*700,y,Math.cos(a)*700])}
 for(const a of[-.35,1.9,3.8]){f(new T.CircleGeometry(30,40),'#fff3d0',[Math.sin(a)*690,225,-Math.cos(a)*690])}}
const C0=city();Sc.add(C0.G);
const us=hatch();Sc.add(us.g);
const h01=i=>{const x=Math.sin(i*127.1)*43758.5453;return x-Math.floor(x)};
const at=(a,t)=>{const f=((t*FPS)%N+N)%N,i=Math.floor(f),j=Math.min(i+1,N-1);return lp(a[i],a[j],f-i)};
const act=(X,t)=>X.some(([a,b])=>t>=a&&t<b),mod=t=>((t%TT)+TT)%TT;
const blobs=[];const blob=(w,l)=>{const m=new T.Mesh(new T.CircleGeometry(1,24),new T.MeshBasicMaterial({color:'#0d0a24',transparent:true,opacity:.55,depthWrite:false}));m.rotation.order='YXZ';m.rotation.x=-Math.PI/2;m.scale.set(w,l,1);Sc.add(m);return m};
const bu=blob(1.05,2.2);
const beam=new T.Mesh(new T.PlaneGeometry(7,15),new T.MeshBasicMaterial({map:tex(128,256,(c,w,h)=>{const q=c.createLinearGradient(0,h,0,0);q.addColorStop(0,'rgba(255,244,190,.6)');q.addColorStop(1,'rgba(255,244,190,0)');c.fillStyle=q;c.beginPath();c.moveTo(w*.38,h);c.lineTo(w*.62,h);c.lineTo(w,0);c.lineTo(0,0);c.fill()}),transparent:true,depthWrite:false,blending:T.AdditiveBlending}));beam.geometry.rotateX(-Math.PI/2);beam.geometry.translate(0,0,-9.2);beam.position.y=.1;Sc.add(beam);
const mk=()=>{const c=cop();c.sh=blob(1.1,2.3);Sc.add(c.g);return c};
const chase=[mk(),mk()],bin=CRASH.map(mk),park=[mk(),mk()];
const place=(c,x,z,h,vis=true)=>{c.g.visible=vis;if(c.sh){c.sh.visible=vis;c.sh.position.set(x,.1,-z);c.sh.rotation.y=-h}c.g.position.set(x,0,-z);c.g.rotation.y=-h};
// roadblock where the road carries straight on
{const v=TL.V[9],h=Math.atan2(v[2],v[3]),lx=-v[3],lz=v[2];[[-2.2,.5],[2.7,-.45]].forEach(([o,a],i)=>place(park[i],v[0]+v[2]*9.5+lx*(1.2+o),v[1]+v[3]*9.5+lz*(1.2+o),h+Math.PI/2+a))}
// cars coming the other way
const cars=TL.TR.map((q,i)=>{const c=van(['#22c7b8','#ff6a3d','#d8dcf5','#7b5cff','#ff3f7f'][i]);c.sh=blob(1.05,2.1);Sc.add(c.g);c.s0=at(TL.s,q.t);return c});
// the lads and the bag
const lads=[0,1,2].map(k=>{const r=robber(k);r.sh=blob(.42,.42);Sc.add(r.g);return r});
C0.bk.updateMatrixWorld(true);const BW=(x,y,z)=>new T.Vector3(x,y,z).applyMatrix4(C0.bk.matrixWorld);const sw=bag();C0.bk.add(sw);sw.position.set(-1.0,.47,.95);sw.rotation.y=-.1;sw.scale.setScalar(1.25);
// things to drive through
const HIT=[];const KIND={box:()=>[Bx(.75,.7,.75),'#c98f55'],fruit:i=>[Sp(.23,4),['#ff9a2e','#ff4455','#a8e04a'][i%3]],cone:()=>[Cy(.05,.26,.72,10),'#ff6a1f'],bin:i=>i?[Sp(.26,4),['#f4f0ff','#ffd23c','#8fe08a'][i%3]]:[Cy(.42,.36,1.1,12),'#3f9a6a']};
for(const[t,k]of[[14.45,'box'],[15.0,'bin'],[16.7,'box'],[17.35,'bin'],[22.65,'fruit'],[23.35,'box'],[24.0,'fruit'],[25.75,'fruit'],[26.35,'fruit'],[29.2,'box'],[41.2,'cone'],[43.95,'box'],[46.4,'cone'],[48.95,'bin'],[51.45,'cone'],[53.95,'fruit']]){const q=at(TL.s,t)+2.1,[x,z,h]=L(q,(h01(t)-.5)*.9),gr=[];const n=k==='fruit'?14:k==='cone'?5:7;for(let i=0;i<n;i++){const[ge,c]=KIND[k](i),o=new T.Group();add(o,ge,c,{w:.03});if(k==='cone')add(o,Cy(.15,.19,.16,10),'#ffffff',{p:[0,.02,0]});Sc.add(o);let u,v,y;if(k==='box'){u=(i%3-1)*.8;y=.36+(i/3|0)*.72;v=0;if(i>5)u=0}else if(k==='cone'){u=(i-2)*.75;y=.37;v=0}else if(k==='fruit'){u=(i%5-2)*.4;y=.28+(i/5|0)*.36;v=0}else{u=i?(h01(i)-.5)*.5:0;y=i?.6:.55;v=0}gr.push({o,u,v,y,a:h01(i*3+t),b:h01(i*7+t),c:h01(i*11+t)})}HIT.push({t,k,x,z,h,gr,sp:at(TL.v,t)*.447})}
// what comes out of each shop window
const CC={1:['#ff9ec7','#c98f55','#fff3d6'],5:['#ff9a2e','#a8e04a','#ff4455'],8:['#ffffff','#ffd0e4','#ff9ec7'],11:['#ffffff','#cfe0ff','#8d8fc0'],13:['#9fe8ff','#ffffff','#cdf6ff'],16:['#ff3f7f','#ffd23c','#22c7b8','#7b5cff']};
const CR=CRASH.map((k,i)=>{const T0=TC[k]-1.0,T1=TC[k]-.42,v=TL.V[k],h=Math.atan2(v[2],v[3]);const lx=-v[3],lz=v[2];const end=[v[0]+v[2]*9.2+lx*(TL.sg[k]>0?.4:2.6),v[1]+v[3]*9.2+lz*(TL.sg[k]>0?.4:2.6)];const s0=at(TL.s,T0)+7.5,st=L(s0,-3.1);const db=[];for(let j=0;j<(k===16?20:16);j++){const o=new T.Group();add(o,k===1?new T.TorusGeometry(.24,.12,8,14):k===11?Bx(1.1,.22,.7):k===13?Bx(.5,.5,.05):Sp(k===16?.38:.24,4),CC[k][j%CC[k].length],{w:.025});Sc.add(o);db.push(o)}return{k,T0,T1,h,end,st,db,c:bin[i]}});
// smoke: every puff is a pure function of time
const born=[];for(let t=2.9;t<4.4;t+=.045)born.push([t,'s',.55]);TC.forEach((q,i)=>{for(let t=q-.45;t<q+.75;t+=.04)born.push([t,'s',i>11?.72:.6])});for(let t=57.45;t<58.3;t+=.035)born.push([t,'s',.75]);for(let i=0;i<126;i++)born.push([i*.5+.1,'e',act(TL.A,i*.5+.1)?.17:.1]);
CR.forEach(c=>{for(let j=0;j<16;j++)born.push([c.T1+j*.07,'c',.9,c])});
const pg=new T.IcosahedronGeometry(1,2),pm=M('#cfc8f5'),pool=[];for(let i=0;i<110;i++){const o=new T.Group();o.add(new T.Mesh(pg,pm),outline(pg,.045));Sc.add(o);pool.push(o)}
const pos=t=>{const h=at(TL.h,t),l=at(TL.lat,t);return[at(TL.x,t)+Math.cos(h)*l,at(TL.z,t)-Math.sin(h)*l,h,at(TL.yaw,t)]};
const knock=t=>{let k=0;for(const q of HIT)if(t>=q.t&&t<q.t+.4)k+=Math.sin((t-q.t)*32)*Math.exp(-(t-q.t)*11)*.05;for(const q of CR)if(t>=q.T1&&t<q.T1+.5)k+=Math.sin((t-q.T1)*28)*Math.exp(-(t-q.T1)*9)*.07;return k};
const near=t=>ss(2.4,4,t)*(1-ss(56.2,57.6,t));
function runner(r,x,z,h,ph,run,y=0){r.g.visible=r.sh.visible=true;r.g.position.set(x,y,-z);r.sh.position.set(x,.1,-z);r.g.rotation.y=Math.PI/2-h;const a=Math.sin(ph)*run;r.L[0].h.rotation.z=a*1.0;r.L[1].h.rotation.z=-a*1.0;r.L[0].n.rotation.z=-Math.max(0,-Math.cos(ph))*1.3*run;r.L[1].n.rotation.z=-Math.max(0,Math.cos(ph))*1.3*run;r.A[0].h.rotation.z=-a*1.1;r.A[1].h.rotation.z=a*1.1;for(const q of r.A){q.n.rotation.z=1.5*run+.15;q.h.rotation.x=0}r.b.position.y=Math.abs(Math.cos(ph))*.07*run;r.b.rotation.z=-.16*run;r.b.rotation.y=0}
const ST=[[3.5,5.4],[5.0,6.8],[6.2,6.0]];
function robbers(t){const door=BW(0,0,1.4);lads.forEach((r,k)=>{r.g.visible=r.sh.visible=false;const seat=[1.45,.9-k*.75],stand=ST[k];
  const go=(A,B,u,ph)=>{const x=lp(A[0],B[0],u),z=lp(A[1],B[1],u);runner(r,x,z,Math.atan2(B[0]-A[0],B[1]-A[1]),ph,1)};const D=[door.x,-door.z];
  const a0=.05+k*.26,a1=1.45+k*.4;if(t>a0&&t<a1){go(D,seat,(t-a0)/(a1-a0),t*17+k)}
  const b0=58.75+k*.16,b1=b0+.6;if(t>=b0&&t<b1)go(seat,stand,(t-b0)/(b1-b0),t*17+k);
  const c0=61.25+k*.09,c1=62.6+k*.12;if(t>=b1&&t<c0){runner(r,stand[0],stand[1],0,0,0);const other=stand.map((v,i)=>v-ST[(k+1+(t>60.45?1:0))%3][i]);const face=Math.atan2(-other[0],-other[1]);r.g.rotation.y=Math.PI/2-lp(Math.PI,face,t<60.1?.25:.8);const up=ss(60.0,60.2,t);for(let i=0;i<2;i++){r.A[i].h.rotation.x=(i?-1:1)*up*.9;r.A[i].n.rotation.x=(i?-1:1)*up*1.1}if(t>60.95){r.b.position.y=back(0,.2,t-60.95)*.16*(1-ss(.2,.3,t-60.95));for(const q of r.A)q.h.rotation.z=2.6}}
  if(t>=c0&&t<c1)go(stand,D,(t-c0)/(c1-c0),t*19+k);
  us.lads[k].visible=t>a1-.05&&t<b0;us.lads[k].position.y=1.25+(k===1?.03:0)+Math.sin(t*9+k*2)*.012})}
function scene(t){const[x,z,h,yw]=pos(t),hc=at(TL.hc,t),v=at(TL.v,t),s=at(TL.s,t),kn=knock(t);
 us.g.position.set(x,0,-z);us.g.rotation.y=-(h+yw);us.b.rotation.x=-at(TL.pitch,t)+kn*.3;let hop=0;for(const a of[1.45,1.85,2.25,58.75,58.95,59.1])if(t>a)hop+=Math.sin((t-a)*20)*Math.exp(-(t-a)*7)*.035;us.b.position.y=Math.abs(kn)*.6+hop+Math.sin(t*2*Math.PI*9)*.0035;us.b.rotation.z=yw*.1;
 for(const w of us.wh){w.s.rotation.x=-(s*KU)%6.2832;w.h.rotation.y=w.front?cl(yw*1.0,-.6,.6):0}
 for(const l of us.lit)l.material.color.set(act(TL.B,t)||t<2.95||t>58.3?'#ff4358':'#a3202c');bu.position.set(x,.1,-z);bu.rotation.y=-(h+yw);beam.position.set(x,.1,-z);beam.rotation.y=-(h+yw);
 // the two that never give up
 const nr=near(t);chase.forEach((c,i)=>{const gp=-(i?17:11.5)-ss(0,1,1-nr)*60+Math.sin(t*(i?1.1:.8)+i*2)*2.5,q=s+gp;if(nr<.02||q<-12&&t<20){place(c,0,0,0,false);return}const[a,b,hh]=L(q,OF(q)*(i?1.6:.2)+Math.sin(t*1.7+i)*.4);const hf=P(q+3)[2],hb=P(q-3)[2];place(c,a,b,hh+(hf-hb)*.55)});
 // the ones that miss the bend
 CR.forEach((c,i)=>{const e=t-c.T1;if(t<c.T0-1.7||e>2.4){place(c.c,0,0,0,false);c.db.forEach(o=>o.visible=false);return}
  if(t<c.T0){const u=1-(c.T0-t)/1.7,q=s+lp(-19,7.5,u*u*(3-2*u)),[a,b,hh]=L(q,-3.1);place(c.c,a,b,hh);c.c.b.rotation.set(0,0,0);c.c.b.position.y=0;c.c.g.rotation.x=0}
  else{const u=cl((t-c.T0)/(c.T1-c.T0)),wob=Math.sin(u*9)*.16*u;place(c.c,lp(c.st[0],c.end[0],u),lp(c.st[1],c.end[1],u),c.h+wob);const k=e>0?Math.exp(-e*4):0;c.c.b.rotation.x=e>0?.13+k*.35:0;c.c.b.position.y=e>0?.1+k*.6*Math.abs(Math.sin(e*8)):0}
  c.db.forEach((o,j)=>{o.visible=e>0&&e<2;if(!o.visible)return;const a=h01(j+i*40),b=h01(j*3+i*40),d=h01(j*7+i*40),fl=c.k===16;const fw=-(1+a*7)*e,sd=(b-.5)*11*e,y=fl?1.2+d*2*e+e*2.2:Math.max(.2,1.4+(3+d*6)*e-9*e*e);const sx=Math.sin(c.h),cz=Math.cos(c.h);o.position.set(c.end[0]+sx*(fw+1.2)+cz*sd,y,-(c.end[1]+cz*(fw+1.2)-sx*sd));o.rotation.set(e*7*a,e*6*b,e*5)})});
 cars.forEach((c,i)=>{const q=TL.TR[i],d=(q.t-t)*15,on=t>q.t-3.4&&t<q.t+1.2;if(!on){place(c,0,0,0,false);return}const[a,b,hh]=L(c.s0+d,q.l);place(c,a,b,hh+Math.PI+Math.sin(cl((q.t-t)*3,0,3.14))*.12*Math.sign(q.l))});
 for(const q of HIT){const e=t-q.t,on=e>-3.2&&e<1.5;for(const p of q.gr){p.o.visible=on;if(!on)continue;const c=Math.cos(q.h),sn=Math.sin(q.h);let u=p.u,f=0,y=p.y;p.o.rotation.set(0,-q.h,0);if(e>0){u+=(p.a-.5)*9*e+p.u*3*e;f=q.sp*(.45+p.b*.85)*e*(1-e*.25);y=Math.max(.2,p.y+(2.5+p.c*5)*e-9.5*e*e);p.o.rotation.set(e*9*p.a,e*8*p.b,e*7*p.c)}p.o.position.set(q.x+c*u+sn*f,y,-(q.z-sn*u+c*f))}}
 robbers(t);
 const fl=Math.floor(t*8)%2;for(const c of[...chase,...bin,...park])c.bl.forEach((m,i)=>m.material.color.set(i===fl?'#7fd0ff':'#1b3fc0'));C0.al.material.color.set((t<4||t>62)&&Math.floor(t*6)%2?'#ffd0d4':'#ff2b3d');
 let n=0;for(const p of pool)p.visible=false;const cw=v/76,bk=7.4+cw*.7;const la=at(TL.lat,t),cxx=x-Math.cos(h)*la*.45,czz=z+Math.sin(h)*la*.45;
 cam.fov=50+cl((v-20)/56)*13;cam.up.set(Math.cos(hc)*yw*.045,1,Math.sin(hc)*yw*.045);cam.position.set(cxx-Math.sin(hc)*bk,2.75+kn,-(czz-Math.cos(hc)*bk));cam.lookAt(cxx+Math.sin(hc)*8,1.25+kn*.5,-(czz+Math.cos(hc)*8));cam.setViewOffset(W,VH,92,-95,W,VH);cam.updateProjectionMatrix();
 sun.position.set(x-Math.sin(hc)*6-3,9,-(z-Math.cos(hc)*6));sun.target.position.set(x,0,-z);sky.position.set(cam.position.x,0,cam.position.z);
 born.forEach(([t0,k,sz,cr],i)=>{const age=mod(t-t0),Lf=k==='e'?.8:k==='c'?1.3:.95;if(age>=Lf||n>=pool.length)return;const u=age/Lf,o=pool[n],a=h01(i),b=h01(i+500),sd=i%2?1:-1;let px,pz;if(k==='c'){px=cr.end[0]+(a-.5)*3-Math.sin(cr.h)*u*1.5;pz=-(cr.end[1]+(b-.5)*3-Math.cos(cr.h)*u*1.5)}else{const q=pos(t0),hh=q[2]+q[3],ox=k==='e'?.45:sd*.75,oz=k==='e'?2.05:1.35;px=q[0]+Math.cos(hh)*ox-Math.sin(hh)*oz+(a-.5)*1.1*u;pz=-q[1]+Math.sin(hh)*ox+Math.cos(hh)*oz+(b-.5)*1.1*u}
  const r=sz*(k==='e'?1:.32+a*.4)*Math.sqrt(cl(u*5+.05))*(1+u*.9)*(1-ss(.55,1,u))*(k==='c'?1:ss(1.6,5.6,Math.hypot(px-cam.position.x,pz-cam.position.z)));if(r<.012)return;n++;o.visible=true;o.position.set(px,.12+r*.7+u*(k==='c'?1.8:.6),pz);o.scale.setScalar(r)});
 // what the mirror sees: looking back down the road
 mir.position.set(x,1.75,-z);const hm=P(s-6)[2];mir.lookAt(x-Math.sin(lp(h,hm,.7))*10,1.35,-(z-Math.cos(lp(h,hm,.7))*10));mir.updateProjectionMatrix();us.g.visible=bu.visible=false;const pv=pool.map(p=>p.visible);pool.forEach(p=>p.visible=false);R.setViewport(0,0,476,140);R.setScissor(0,0,476,140);R.setScissorTest(true);R.clear();R.render(Sc,mir);mg.save();mg.setTransform(-1,0,0,1,476,0);mg.drawImage(R.domElement,0,VH-140,476,140,0,0,476,140);mg.restore();us.g.visible=bu.visible=true;pool.forEach((p,i)=>p.visible=pv[i]);
 R.setScissorTest(false);R.setViewport(0,0,W,VH);R.clear();R.render(Sc,cam)}
const mcv=document.createElement('canvas');mcv.width=476;mcv.height=140;const mg=mcv.getContext('2d');
const KU=Math.round(S/.32/(2*Math.PI))*2*Math.PI/S;
// ================= lanes, panel, words (2D) =================
const F=z=>`${z}px Archivo`,INK='#0d0a1e';
const LN={c:{b:[40,262],t:[352,420],c:'#38a3ff',l:'#d5eeff',L:TL.C,n:'CLUTCH'},b:{b:[560,738],t:[545,602],c:'#ff3b4e',l:'#ffd9dc',L:TL.B,n:'BRAKE'},g:{b:[744,922],t:[606,663],c:'#35d07f',l:'#d6ffe6',L:TL.A,n:'GAS'}};
const YB=1128,YT=452,LOOK=1.7,fp=dt=>{const p=dt/LOOK;return p*2.7/(1+p*1.7)};
const XY=(l,u,f)=>[lp(lp(l.b[0],l.b[1],u),lp(l.t[0],l.t[1],u),f),lp(YB,YT,f)];
const path=(p,c=true)=>{g.beginPath();p.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));if(c)g.closePath()};
const word=(s,x,y,z,c,o={})=>{g.font=F(z);g.textAlign=o.a||'left';g.textBaseline='alphabetic';g.lineJoin='round';g.lineWidth=o.w??z*.24;g.strokeStyle=INK;g.strokeText(s,x,y);g.fillStyle=c;g.fillText(s,x,y);return g.measureText(s).width};
const rr=(x,y,w,h,r)=>{g.beginPath();g.roundRect(x,y,w,h,r)};
const held=(L,t)=>{for(const[a,b]of L)if(t>=a&&t<b)return[a,b];return null};
const press=(L,t)=>{let m=0;for(const[a,b]of L)m=Math.max(m,ss(a-.05,a+.05,t)*(1-ss(b-.02,b+.08,t)));return m};
function lanes(t){for(const k of['c','b','g']){const l=LN[k];path([XY(l,0,0),XY(l,1,0),XY(l,1,1),XY(l,0,1)]);g.fillStyle='rgba(10,8,34,.46)';g.fill();g.strokeStyle=l.c;g.lineWidth=4;g.globalAlpha=.9;for(const u of[0,1]){path([XY(l,u,0),XY(l,u,1)],false);g.stroke()}g.globalAlpha=1;
  for(const[a0,b0]of l.L)for(const w of[0,TT]){const a=a0+w-t,b=b0+w-t;if(b<=0||a>=LOOK)continue;const f0=fp(cl(a,0,LOOK)),f1=fp(cl(b,0,LOOK)),on=a<=0;const e=.05;const A=XY(l,e,f0),B=XY(l,1-e,f0),C=XY(l,1-e,f1),Dd=XY(l,e,f1);const th=lp(20,3,f0);
   if(!on){path([A,B,[B[0],B[1]+th],[A[0],A[1]+th]]);g.fillStyle=l.c;g.fill();g.fillStyle='rgba(26,16,36,.35)';g.fill();g.strokeStyle=INK;g.lineWidth=lp(5,2,f0);g.stroke()}
   path([A,B,C,Dd]);const q=g.createLinearGradient(0,YB,0,YT);q.addColorStop(0,on?'#ffffff':l.l);q.addColorStop(on?.42:.2,l.c);g.fillStyle=q;g.fill();g.strokeStyle=INK;g.lineWidth=lp(6,2,f0);g.stroke();
   // arrows pointing down the lane at your foot
   const len=b0-a0,cnt=Math.max(1,Math.round(len/.5));for(let i=0;i<cnt;i++){const m=a0+w+(i+.5)*len/cnt-t,hw=Math.min(.12,len/cnt*.3);if(m-hw<=0||m+hw>=LOOK)continue;const fa=fp(m-hw),fb=fp(m+hw),fm=(fa*.55+fb*.45);const P=[XY(l,.25,fb),XY(l,.5,fm),XY(l,.75,fb),XY(l,.5,fa)];path(P);g.fillStyle='rgba(255,255,255,.88)';g.fill()}}
  // hit bar
  const h=held(l.L,t),A=XY(l,0,0),B=XY(l,1,0);rr(A[0],YB-4,B[0]-A[0],34,8);g.fillStyle=h?'#fff':l.c;g.fill();g.lineWidth=6;g.strokeStyle=INK;g.stroke();
  if(h){const e=t-h[0],mx=(A[0]+B[0])/2,hw=(B[0]-A[0])/2;const gl=g.createRadialGradient(mx,YB,10,mx,YB,190);gl.addColorStop(0,l.l+'cc');gl.addColorStop(1,l.c+'00');g.fillStyle=gl;g.globalAlpha=.75;g.fillRect(mx-190,YB-190,380,200);g.globalAlpha=1;
   g.strokeStyle='#fff';g.lineWidth=6;g.lineCap='round';for(let i=0;i<9;i++){const u=(e*3.2+h01(i+3))%1,an=-Math.PI*(.12+.76*h01(i+Math.floor(e*3.2+h01(i+3))*13)),r=30+u*130;g.globalAlpha=1-u;g.beginPath();g.moveTo(mx+Math.cos(an)*r*1.1,YB+Math.sin(an)*r);g.lineTo(mx+Math.cos(an)*(r+20)*1.1,YB+Math.sin(an)*(r+20));g.stroke()}g.globalAlpha=1;g.lineCap='butt'}}}
// the panel behind the pedals never changes, so it is drawn once
const panel=(()=>{const c=document.createElement('canvas');c.width=W;c.height=H-VH+40;const k=c.getContext('2d');const q=k.createLinearGradient(0,0,0,c.height);q.addColorStop(0,'#3a3a6e');q.addColorStop(.25,'#26264e');q.addColorStop(1,'#131230');k.fillStyle=q;k.fillRect(0,0,W,c.height);
 k.fillStyle='#4a4a86';k.fillRect(0,0,W,86);k.fillStyle='#6464a8';k.fillRect(0,0,W,12);k.fillStyle=INK;k.fillRect(0,-4,W,8);k.fillRect(0,84,W,7);
 // rubber mat
 k.fillStyle='#17163a';k.beginPath();k.roundRect(18,420,W-36,460,40);k.fill();k.lineWidth=6;k.strokeStyle=INK;k.stroke();k.strokeStyle='#27265a';k.lineWidth=10;for(let y=460;y<800;y+=34){k.beginPath();k.moveTo(50,y);k.lineTo(W-50,y);k.stroke()}
 // centre tunnel
 k.fillStyle='#3a3a72';k.beginPath();k.moveTo(300,91);k.lineTo(590,91);k.lineTo(610,800);k.lineTo(280,800);k.closePath();k.fill();k.lineWidth=7;k.strokeStyle=INK;k.stroke();return c})();
const PY=1180;
function pedal(x,y,w,h,c,p,k){const yy=y+p*20;g.fillStyle='#b9a9bb';g.strokeStyle=INK;g.lineWidth=6;g.fillRect(x-9,PY+90,18,yy-PY-80);g.strokeRect(x-9,PY+90,18,yy-PY-80);if(p>.02){const q=g.createRadialGradient(x,yy+h/2,20,x,yy+h/2,190);q.addColorStop(0,c+'cc');q.addColorStop(1,c+'00');g.globalAlpha=p;g.fillStyle=q;g.fillRect(x-190,yy+h/2-190,380,380);g.globalAlpha=1}
 rr(x-w/2,yy+12*(1-p),w,h,20);g.fillStyle=INK;g.fill();rr(x-w/2,yy,w,h,20);g.fillStyle=c;g.fill();if(p>0){g.globalAlpha=p*.45;g.fillStyle='#fff';g.fill();g.globalAlpha=1}g.lineWidth=7;g.strokeStyle=INK;g.stroke();g.lineCap='round';g.strokeStyle='rgba(255,255,255,.75)';g.lineWidth=8;for(let i=0;i<k;i++){const Y=yy+h*(i+1)/(k+1);g.beginPath();g.moveTo(x-w*.3,Y);g.lineTo(x+w*.3,Y);g.stroke()}g.lineCap='butt'}
// odd socks and sliders, joggers
function foot(x,y,rot,p,k){g.save();g.translate(x,y);g.rotate(rot);const sc=1-p*.035;g.scale(sc,sc);g.lineJoin='round';g.strokeStyle=INK;g.lineWidth=8;
 // leg
 g.beginPath();g.moveTo(-58,60);g.lineTo(-86,620);g.lineTo(86,620);g.lineTo(58,60);g.closePath();g.fillStyle='#8f97ab';g.fill();g.stroke();g.fillStyle='#fff';g.save();g.clip();g.fillRect(k?34:-60,60,9,600);g.fillRect(k?52:-42,60,9,600);g.restore();
 rr(-64,34,128,50,16);g.fillStyle='#737b91';g.fill();g.stroke();g.lineWidth=4;for(let i=-2;i<3;i++){g.beginPath();g.moveTo(i*22,42);g.lineTo(i*22,78);g.stroke()}g.lineWidth=8;
 // slider sole
 const m=k?1:-1;const sole=(e)=>{g.beginPath();g.moveTo(-46-e,40+e);g.bezierCurveTo(-58-e,-40,-70-e,-120,-62-e,-190);g.bezierCurveTo(-60-e,-258-e,-34,-284-e,2,-282-e);g.bezierCurveTo(44+e,-280-e,72+e,-240,66+e,-160);g.bezierCurveTo(62+e,-90,54+e,-30,46+e,40+e);g.quadraticCurveTo(0,66+e,-46-e,40+e);g.closePath()};
 sole(12);g.fillStyle='#2b2336';g.fill();g.stroke();sole(-4);g.fillStyle=k?'#ffd23c':'#fff3e6';g.fill();g.save();g.clip();
 if(k){// bananas... kept as chunky zigzags so they read at phone size
  g.strokeStyle='#ff6a1f';g.lineWidth=18;for(let Y=-270;Y<60;Y+=62){g.beginPath();for(let i=-4;i<5;i++)g.lineTo(i*24,Y+(i%2?22:0));g.stroke()}}
 else{g.fillStyle='#4a7fd6';for(let Y=-262;Y<60;Y+=64)g.fillRect(-90,Y,180,28)}
 g.fillStyle='rgba(26,16,36,.16)';g.fillRect(m>0?-90:30,-300,60,380);g.restore();g.strokeStyle=INK;g.lineWidth=7;sole(-4);g.stroke();
 if(!k){g.beginPath();g.ellipse(-30,-236,17,20,.3,0,7);g.fillStyle='#f0b890';g.fill();g.lineWidth=5;g.stroke()} // hole in the sock
 // strap
 g.lineWidth=8;g.beginPath();g.moveTo(-76,-196);g.quadraticCurveTo(0,-226,76,-190);g.lineTo(72,-98);g.quadraticCurveTo(0,-128,-72,-104);g.closePath();g.fillStyle='#e8447a';g.fill();g.stroke();g.strokeStyle='#fff';g.lineWidth=9;for(const o of[-26,0,26]){g.beginPath();g.moveTo(-58,-146+o);g.quadraticCurveTo(0,-172+o,58,-142+o);g.stroke()}g.restore()}
const GP=[[0,0],[-1,-1],[-1,1],[0,-1],[0,1],[1,-1]];
const GE=TL.GE;
function stick(t){let i=0;while(i<GE.length-1&&t>=GE[i+1][0]-.09)i++;if(!i)return[0,0];const u=ss(GE[i][0]-.09,GE[i][0]+.09,t),a=GP[GE[i-1][1]],b=GP[GE[i][1]];const P=[a,[a[0],0],[b[0],0],b];const f=u*3,k=Math.min(2,Math.floor(f));return[lp(P[k][0],P[k+1][0],f-k),lp(P[k][1],P[k+1][1],f-k)]}
function dash(t){g.drawImage(panel,0,PY);
 const pc=press(TL.C,t),pb=press(TL.B,t),pg_=press(TL.A,t);
 for(const[k,x,p]of[['c',151,pc],['b',649,pb],['g',833,pg_]]){word(LN[k].n,x,PY+58,40,p>.3?LN[k].c:'#fff3e0',{a:'center',w:11})}
 pedal(170,1318,150,150,LN.c.c,pc,3);pedal(655,1318,150,150,LN.b.c,pb,3);pedal(845,1296,96,236,LN.g.c,pg_,5);
 // rev counter
 const cx=446,cy=1398,r=118,rp=at(TL.rpm,t);g.beginPath();g.arc(cx,cy,r,0,7);g.fillStyle='#fff3e0';g.fill();g.lineWidth=11;g.strokeStyle=INK;g.stroke();const an=v=>Math.PI*(.75+1.5*v/7);g.lineWidth=15;g.strokeStyle='#ff3b4e';g.beginPath();g.arc(cx,cy,r-17,an(5.6),an(7));g.stroke();for(let i=0;i<8;i++){const a=an(i);g.strokeStyle=INK;g.lineWidth=6;g.beginPath();g.moveTo(cx+Math.cos(a)*(r-9),cy+Math.sin(a)*(r-9));g.lineTo(cx+Math.cos(a)*(r-27),cy+Math.sin(a)*(r-27));g.stroke();g.font=F(25);g.textAlign='center';g.textBaseline='middle';g.fillStyle=INK;g.fillText(i,cx+Math.cos(a)*(r-44),cy+Math.sin(a)*(r-44))}
 const a=an(rp/1000);g.strokeStyle='#e5232e';g.lineWidth=11;g.lineCap='round';g.beginPath();g.moveTo(cx+Math.cos(a)*32,cy+Math.sin(a)*32);g.lineTo(cx+Math.cos(a)*(r-24),cy+Math.sin(a)*(r-24));g.stroke();g.lineCap='butt';g.beginPath();g.arc(cx,cy,37,0,7);g.fillStyle=INK;g.fill();const gr=TL.gear[Math.floor(t*FPS)%N];g.font=F(48);g.fillStyle='#ffd23c';g.textAlign='center';g.textBaseline='middle';g.fillText(gr||'N',cx,cy+3);
 // gearstick
 const gx=446,gy=1624,sx=62,sy=54;rr(gx-122,gy-94,244,188,24);g.fillStyle='#17163a';g.fill();g.lineWidth=7;g.strokeStyle=INK;g.stroke();g.strokeStyle='#fff3e0';g.lineWidth=9;g.lineCap='round';for(const q of[-1,0,1]){g.beginPath();g.moveTo(gx+q*sx,gy-sy+14);g.lineTo(gx+q*sx,gy+sy-14);g.stroke()}g.beginPath();g.moveTo(gx-sx,gy);g.lineTo(gx+sx,gy);g.stroke();g.lineCap='butt';g.font=F(25);g.fillStyle='#fff3e0';['1','3','5','2','4','R'].forEach((s,i)=>g.fillText(s,gx+(i%3-1)*sx,gy+(i<3?-74:76)));
 const[qx,qy]=stick(t);const kx=gx+qx*sx,ky=gy+qy*(sy-14);g.beginPath();g.arc(kx+4,ky+8,34,0,7);g.fillStyle='rgba(0,0,0,.4)';g.fill();g.beginPath();g.arc(kx,ky,33,0,7);g.fillStyle='#d6f05a';g.fill();g.lineWidth=7;g.strokeStyle=INK;g.stroke();g.strokeStyle='#fff';g.lineWidth=5;g.save();g.beginPath();g.arc(kx,ky,29,0,7);g.clip();for(const q of[-1,1]){g.beginPath();g.arc(kx+q*40,ky,28,0,7);g.stroke()}g.restore(); // a tennis ball for a gear knob
 // feet: left lives by the clutch, right swings between brake and gas
 const lx=lp(150,166,pc),ly=lp(1716,1690,pc)+Math.sin(t*2*Math.PI/3)*2;foot(lx,ly+ (1-pc)*14,lp(-.03,.01,pc),pc,0);
 // where the right foot wants to be: next or current pedal
 let w=1;{const ev=[...TL.B.map(q=>[q[0],q[1],0]),...TL.A.map(q=>[q[0],q[1],1])].sort((a,b)=>a[0]-b[0]);let pv=ev[ev.length-1],nx=ev[0];for(let i=0;i<ev.length;i++)if(ev[i][0]<=t){pv=ev[i];nx=ev[i+1]||[ev[0][0]+TT,0,ev[0][2]]}const st=Math.max(Math.min(pv[1],1e3)-(pv[0]>t?TT:0),nx[0]-.24);w=lp(pv[2],nx[2],ss(st,Math.max(st+.08,nx[0]),t))}
 const p=Math.max(pb,pg_);foot(lp(712,866,w),lp(1724,1716,w)-p*14,lp(-.19,-.035,w),p,1)}
// ---- words
const TI=[[-.6,2.9,"GETAWAY",'DRIVER','play with your feet'],[3,7.4,'GO','GO GO!','clutch, gas, clutch, gas'],[7.5,12.4,'KICK','THE CLUTCH','brake, clutch, kick, kick'],[12.5,18.3,'DOWN','THE ALLEY','mind the bins'],[18.4,22.1,'LOSE','THEM','up through the gears'],[22.2,27.9,'THROUGH','THE MARKET','five a day'],[28,30.95,'ROAD','~BLOCK!','handbrake it left'],[31.05,33.95,'NOT','YET','keep shifting'],[34,39.2,'WRONG','WAY!','clutch, gas, and weave'],[39.3,44.9,'FASTER','','kick it round every bend'],[45,50.9,'FASTER','STILL',"don't lift"],[51,56.9,'LAST','BENDS','everything you have got'],[57.05,59.6,'LOST','THEM!','stop here'],[59.7,61.35,"WHO'S GOT",'THE BAG?',null],[61.4,62.3,'WAIT','HERE',null]];
const TH=['L','R'];TI[6][4]='handbrake it '+(TL.sg[9]>0?'right':'left');
const TO=[...CR.map((c,i)=>[c.T1+.05,'COPS BINNED: '+(i+1),'#2f8fff']),[15.05,'BIN DAY','#3f9a6a'],[22.7,'MIND THE MELONS','#ff6a3d']];
function star(x,y,r,f){g.beginPath();for(let i=0;i<10;i++){const a=-Math.PI/2+i*Math.PI/5,q=i%2?r*.45:r;g.lineTo(x+Math.cos(a)*q,y+Math.sin(a)*q)}g.closePath();g.lineJoin='round';g.lineWidth=9;g.strokeStyle=INK;g.stroke();g.fillStyle=f;g.fill()}
function words(t){for(const[a,b,x,y,sub]of TI)for(const w of[0,TT]){const e=t-a-w;if(e<0||e>b-a)continue;const z=back(0,.2,e)*(1-ss(b-a-.09,b-a,e));if(z<=.01)continue;g.save();g.translate(48,168);g.scale(z,z);g.rotate(-.02);let s=100;g.font=F(s);const J=y[0]==='~'?'':' ',yy=y.replace('~','');const tw=g.measureText(x+J+yy).width;if(tw>930)s*=930/tw;const q=word(x+J,0,0,s,'#f4f0ff');word(yy,q,0,s,'#ffd23c');if(sub)word(sub,2,56,38,'#f4f0ff',{w:11});g.restore()}
 for(const[a,s,c]of[[1,'3','#f4f0ff'],[1.65,'2','#f4f0ff'],[2.3,'1','#f4f0ff'],[3,'GO!','#3dff9e']]){const e=t-a;if(e<0||e>.62)continue;const z=back(0,.16,e)*(1-ss(.45,.62,e));if(z>.01){g.save();g.translate(560,590);g.scale(z,z);word(s,0,60,s==='GO!'?190:210,c,{a:'center',w:40});g.restore()}}
 // mirror
 {const k=ss(2.2,2.5,t)*(1-ss(57.5,57.8,t));if(k>.01){const x=278,y=338;g.save();g.translate(x,y);g.rotate(-.015);g.scale(k,k);rr(-238,-70,476,140,34);g.lineWidth=26;g.strokeStyle=INK;g.stroke();g.save();g.clip();g.drawImage(mcv,-238,-70);const q=g.createLinearGradient(-238,-70,100,70);q.addColorStop(0,'rgba(255,255,255,.22)');q.addColorStop(.3,'rgba(255,255,255,0)');g.fillStyle=q;g.fillRect(-238,-70,476,140);g.restore();g.lineWidth=12;g.strokeStyle='#6464a8';g.stroke();g.restore()}}
 {const v=Math.round(at(TL.v,t)),k=ss(2.9,3.2,t)*(1-ss(58.5,58.8,t));if(k>0){const x=892,y=372,sh=v>62?Math.sin(t*40)*2:0;g.save();g.translate(x+sh,y);g.scale(k,k);g.beginPath();g.arc(0,0,84,0,7);g.fillStyle='#fff8ec';g.fill();g.lineWidth=36;g.strokeStyle=INK;g.stroke();g.lineWidth=20;g.strokeStyle='#e5232e';g.stroke();g.font=F(74);g.textAlign='center';g.textBaseline='middle';g.fillStyle=INK;g.fillText(v,0,4);word('MPH',0,134,33,'#f4f0ff',{a:'center',w:11});g.restore()}}
 // how wanted you are
 {const lv=[2.6,12,22,30.2,42].filter(q=>t>q).length,k=ss(2.5,2.7,t)*(1-ss(57.2,57.5,t));if(k>0)for(let i=0;i<5;i++){const e=t-[2.6,12,22,30.2,42][i],p=e>0&&e<.4?1+Math.sin(e/.4*Math.PI)*.7:1;star(560+i*49,312,25*k*p,i<lv?(Math.floor(t*5)%2&&lv===5?'#fff':'#ffd23c'):'#3a3a6e')}}
 for(const[a,s,c]of TO){const e=t-a;if(e<0||e>1.25)continue;const z=back(0,.18,e)*(1-ss(1.1,1.25,e));if(z<=.01)continue;g.save();g.font=F(46);const w=g.measureText(s).width+60;g.translate(420,520);g.scale(z,z);g.rotate(-.04);rr(-w/2,-43,w,86,18);g.fillStyle=c;g.fill();g.lineWidth=9;g.strokeStyle=INK;g.stroke();g.textAlign='center';g.textBaseline='middle';g.fillStyle='#fff';g.fillText(s,0,4);g.restore()}}
window.frame=(n,q)=>{n=((n%N)+N)%N;const t=n/FPS;scene(t);g.globalAlpha=1;g.drawImage(R.domElement,0,0);
 // blue lights washing up the sides of the picture
 {let k=near(t)*.55;for(const c of CR)k=Math.max(k,(1-cl(Math.abs(t-c.T0)/1.4))*.95);if(k>0){const l=Math.floor(t*8)%2,q=g.createLinearGradient(l?0:W,0,l?330:W-330,0);q.addColorStop(0,`rgba(60,140,255,${.42*k})`);q.addColorStop(1,'rgba(60,140,255,0)');g.fillStyle=q;g.fillRect(0,0,W,VH)}}
 const v=at(TL.v,t),k=cl((v-38)/34);if(k>0){g.strokeStyle='#f4f0ff';g.lineCap='round';for(let i=0;i<30;i++){const u=(t*2.8+h01(i))%1,a=h01(i+Math.floor(t*2.8+h01(i))*17)*6.283,r=500+u*580;g.globalAlpha=k*.42*u;g.lineWidth=3+u*5;g.beginPath();g.moveTo(490+Math.cos(a)*r,470+Math.sin(a)*r);g.lineTo(490+Math.cos(a)*(r+70+110*u),470+Math.sin(a)*(r+70+110*u));g.stroke()}g.globalAlpha=1;g.lineCap='butt'}
 lanes(t);dash(t);words(t);return cv.toDataURL('image/jpeg',q||.95)};
window.ready=true;

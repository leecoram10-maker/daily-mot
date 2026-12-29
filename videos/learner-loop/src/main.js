import * as T from 'three';
import {TL,N,FPS,EV,D,cl,lp,ss,back,hatch,supercar,nan,world,add,Sp,M,RX,RW,tex} from './world.js';
const W=1080,H=1920,VH=1200;
const cv=document.createElement('canvas');cv.width=W;cv.height=H;const g=cv.getContext('2d');
const R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setPixelRatio(1);R.setSize(W,VH);
const S=new T.Scene();S.fog=new T.Fog('#ff9e6b',70,330);
S.background=tex(16,VH,(c,w,h)=>{const q=c.createLinearGradient(0,0,0,h*.36);[[0,'#3b2a6b'],[.35,'#7b3f8c'],[.65,'#d95f7c'],[.88,'#ff9e6b'],[1,'#ffcf8a']].forEach(([a,b])=>q.addColorStop(a,b));c.fillStyle=q;c.fillRect(0,0,w,h)});
S.add(new T.HemisphereLight('#ffe3c8','#8a6aa0',1.9));const sun=new T.DirectionalLight('#ffd9a0',2.3);sun.position.set(-3,6,4);S.add(sun);
const cam=new T.PerspectiveCamera(50,W/VH,.1,900);
// sky: sun, clouds, hills. Hung on the camera heading, so they turn with the roundabout.
const sky=new T.Group();S.add(sky);{const f=(gm,c,p,r)=>{const m=new T.Mesh(gm,new T.MeshBasicMaterial({color:c,fog:false,side:2,depthWrite:false}));m.position.set(...p);if(r)m.rotation.set(...r);sky.add(m);return m};
 f(new T.CircleGeometry(62,48),'#ffb56b',[-60,48,-640]);f(new T.CircleGeometry(44,48),'#fff0b8',[-60,48,-639]);
 let s=3;const r=()=>(s=(s*16807)%2147483647)/2147483647;for(let i=0;i<26;i++){const a=i/26*6.283+r()*.2,y=75+r()*150,d=620;const w=60+r()*110;for(let k=0;k<3;k++){const m=f(new T.PlaneGeometry(w*(1-k*.22),7-k),['#ff8f7a','#ffb08a','#c95a86'][i%3],[Math.sin(a+k*.03)*d,y+k*6,-Math.cos(a+k*.03)*d],[0,-a-k*.03,0])}}
 for(const[d,c,hh,n]of[[600,'#b0588a',46,40],[560,'#8a4a80',28,54]])for(let i=0;i<n;i++){const a=i/n*6.283;f(new T.CircleGeometry(hh*(1+r()*.7),20),c,[Math.sin(a)*d,-hh*.45,-Math.cos(a)*d],[0,-a,0]).scale.x=2.1}
 sky.children.forEach((m,i)=>m.renderOrder=-100+i*.01)}
const W0=world();const copies=[-1,0,1].map(k=>{const c=k?W0.G.clone():W0.G;c.position.z=-k*D;S.add(c);return c});
const us=hatch(),him=supercar(),ol=nan();S.add(us.g,him.g,ol.g);
const blob=(w,l)=>{const m=new T.Mesh(new T.CircleGeometry(1,28),new T.MeshBasicMaterial({color:'#2a1c3c',transparent:true,opacity:.5,depthWrite:false}));m.rotation.x=-Math.PI/2;m.scale.set(w,l,1);m.position.y=.03;S.add(m);return m};const bu=blob(1.05,2.2),bh=blob(1.2,2.45),bn=blob(.5,.4);
// puffs: tyre smoke, exhaust, sparks. Each one is a pure function of time, wrapped at the end.
const TT=N/FPS,at=(a,t)=>{const f=((t*FPS)%N+N)%N,i=Math.floor(f),j=Math.min(i+1,N-1);return lp(a[i],a[j],f-i)};
const pos=t=>[at(TL.x,t),at(TL.z,t),at(TL.h,t),at(TL.dr,t)];
const act=(L,t)=>L.some(([a,b])=>t>=a&&t<b);
const born=[];let q=0;const h01=i=>{const x=Math.sin(i*127.1)*43758.5453;return x-Math.floor(x)};
for(let t=5.95;t<8;t+=.05)born.push([t,'s',.55*(1-(t-6)/2.6)]);for(let t=27.75;t<35.3;t+=.034)born.push([t,'s',act(TL.A,t)?.8:.42]);for(let t=39.1;t<40.35;t+=.05)born.push([t,'s',.5]);for(let t=43.4;t<44.4;t+=.06)born.push([t,'s',.42]);for(let t=17.7;t<19.4;t+=.09)born.push([t,'s',.3]);
for(let t=5.95;t<7.6;t+=.06)born.push([t,'r',.5]);for(let t=59;t<60;t+=.06)born.push([t,'r',.55]);
for(let i=0;i<126;i++){const t=i*.5+.1;if(t<6||t>40.5&&t<43.4||t>57.6&&t<59.1||t>62)born.push([t,'e',act(TL.A,t)?.2:.11])}
const pg=new T.IcosahedronGeometry(1,2),pm=[M('#f3e6f2'),M('#ffd2b0')],pool=[];const spill=[];
import {outline} from './world.js';
for(let i=0;i<120;i++){const o=new T.Group(),m=new T.Mesh(pg,pm[0]);o.add(m,outline(pg,.045));S.add(o);pool.push(o)}
const TAU=2*Math.PI,SE=TL.s[N-1],KU=Math.round(SE/.32/TAU)*TAU/SE,KH=Math.round(D/.36/TAU)*TAU/D;
const spk=[];for(let i=0;i<40;i++){const m=new T.Mesh(new T.BoxGeometry(.05,.05,.22),new T.MeshBasicMaterial({color:'#ffe27a'}));S.add(m);spk.push(m)}

function scene(t){const [x,z,h,dr]=pos(t),hc=at(TL.hc,t),v=at(TL.v,t),s=at(TL.s,t);
 us.g.position.set(x,0,-z);us.g.rotation.y=-(h+dr);us.b.position.y=at(TL.heave,t);us.b.rotation.x=-at(TL.pitch,t);us.b.position.y+=v<1&&!(t>59.25&&t<61.95)?Math.sin(t*2*Math.PI*9)*.0035:0;us.b.rotation.z=dr*.09+Math.sin(t*2*Math.PI*2/3)*.004*cl(v/30);
 const st=-dr*1.1;for(const w of us.wh){w.s.rotation.x=-(s*KU)%6.2832;w.h.rotation.y=w.front?(dr>.05?dr*1.1:0):0}
 const br=act(TL.B,t)||t<5.2||t>58.4&&t<59||t>61.95;for(const l of us.lit)l.material.color.set(br?'#ff3b4e':'#a3202c');
 bu.position.set(x,.03,-z);bu.rotation.z=-(h+dr);
 // rival
 const rz=TL.rz[Math.floor(t*FPS)%N],vis=rz<9e3&&TL.gap[Math.floor(t*FPS)%N]<112;him.g.visible=bh.visible=vis;if(vis){const z2=at(TL.rz,t)>9e3?rz:at(TL.rz,t);const f=Math.floor(t*FPS),dz=z2-(at(TL.rz,(t-.034+TT)%TT)),stuck=t>18.6&&t<26,rv=t>60.5&&t<62.3;him.g.position.set(-3.25,0,-z2);him.b.rotation.x=stuck?.03+Math.sin(t*23)*.006:0;him.b.position.y=stuck?.09+Math.sin(t*31)*.012:t<6?Math.sin(t*2*Math.PI*12)*.003:0;for(const w of him.wh)w.s.rotation.x=stuck?-t*40:-(z2*KH)%6.2832;him.rev.forEach(m=>m.visible=rv);him.lit[0].material.color.set(rv||t<5.4||t>62.2||t>55.5&&t<58.9?'#ff5063':'#d8203a');bh.position.set(-3.25,.03,-z2)}
 // nan crosses left to right, stops to have words
 {const on=t>36&&t<47;ol.g.visible=bn.visible=on;const K=[[36,-7],[37.6,-6],[41.3,3.75],[43.2,3.75],[44.6,5.5],[47,7.5]];let i=0;while(i<4&&t>K[i+1][0])i++;const nx=lp(K[i][1],K[i+1][1],cl((t-K[i][0])/(K[i+1][0]-K[i][0]))),mv=t>41.3&&t<43.2?.12:1;const a=Math.sin(t*(t>43?19:11))*mv;ol.g.position.set(nx,0,-EV.zeb);const face=ss(41.2,41.5,t)-ss(42.95,43.2,t);ol.b.rotation.y=-face*1.35;ol.legs[0].rotation.z=a*.5;ol.legs[1].rotation.z=-a*.5;ol.b.position.y=Math.abs(a)*.03;ol.b.rotation.z=-.1;ol.arm.rotation.z=face*(1.35+Math.sin(t*2*Math.PI*3)*.5);ol.zf.position.set(Math.max(0,a)*.08,Math.max(0,a)*.04,0);bn.position.set(nx+.15,.03,-EV.zeb)}
 // lights
 const rd=t<5.98||t>51&&t<58.7||t>61.3,am=t>=5.1&&t<5.98||t>=50&&t<51||t>60.8&&t<=61.3,gn=t>=5.98&&t<50||t>=58.7&&t<=60.8;for(const l of W0.lamps)[rd,am,gn].forEach((o,i)=>l[i].material.color.set(o?['#ff2b3d','#ffb42e','#3dff9e'][i]:['#5a1a28','#5a4020','#17493a'][i]));
 // camera: follows the road, not the skid
 const back_=7.6+cl(v/112)*.9-ss(38.5,40,t)*.0,ch=2.75;const cx=x-Math.sin(hc)*back_,cz=-z+Math.cos(hc)*back_;
 const lx=x+Math.sin(hc)*8,lz=-z-Math.cos(hc)*8;const b=at(TL.heave,t)*.25;cam.fov=50+cl((v-30)/82)*9;cam.position.set(cx,ch+b,cz);cam.lookAt(lx,1.25+b*.6,lz);cam.setViewOffset(W,VH,92,-95,W,VH);cam.updateProjectionMatrix();
 sky.position.set(cam.position.x,0,cam.position.z);
 copies.forEach((c,i)=>{const k=i-1;c.visible=z>(k-1)*D+D-360&&z<(k+1)*D+20});
 let n=0,ns=0;for(const p of pool)p.visible=false;for(const p of spk)p.visible=false;
 born.forEach(([t0,k,sz],i)=>{const age=((t-t0)%TT+TT)%TT,L=k==='e'?.8:1.15;if(age>=L||n>=pool.length)return;const u=age/L,o=pool[n++],a=h01(i),b=h01(i+500),sd=i%2?1:-1;let X,Zz,hh;if(k==='r'){X=-3.25;Zz=at(TL.rz,t0);hh=0}else{const P=pos(t0);X=P[0];Zz=P[1];hh=P[2]+P[3]}if(t0>t+1e-9)Zz-=D;
  const ox=k==='e'?.45:sd*.75,oz=k==='e'?2.05:1.35;let px=X+Math.cos(hh)*ox-Math.sin(hh)*oz,pz=-Zz+Math.sin(hh)*ox+Math.cos(hh)*oz;px+=(a-.5)*1.1*u+sd*u*(k==='e'?0:.5);pz+=(k==='e'?.8*u:(b-.5)*1.2*u);const r=sz*(k==='e'?1:(.3+a*.38))*Math.sqrt(cl(u*5+.05))*(1+u*.9)*(1-ss(.55,1,u));const nr=Math.hypot(px-cam.position.x,pz-cam.position.z),r2=r*ss(1.6,5.6,nr);if(r2<.012)return;o.visible=true;o.position.set(px,.12+r*.7+u*(k==='e'?.35:.75),pz);o.scale.setScalar(r2)});
 if(t>18.6&&t<25.5&&vis)for(let i=0;i<24;i++){const a=(t*3+i/24*3)%1,k=h01(i+Math.floor(t*3+i/8)*31),k2=h01(i*3+7);const m=spk[ns++];m.visible=true;m.position.set(-3.25+(k-.5)*1.7,.15+a*k2*1.3-a*a*.9,-TL.rz[Math.floor(t*FPS)]+.6+a*2.2);m.rotation.x=-.6+a}
 R.render(S,cam)}

// ================= lanes, panel, words (2D) =================
const F=z=>`${z}px Archivo`,INK='#1a1024';
const LN={c:{b:[40,262],t:[352,420],c:'#38a3ff',l:'#d5eeff',L:TL.C,n:'CLUTCH'},b:{b:[560,738],t:[545,602],c:'#ff3b4e',l:'#ffd9dc',L:TL.B,n:'BRAKE'},g:{b:[744,922],t:[606,663],c:'#35d07f',l:'#d6ffe6',L:TL.A,n:'GAS'}};
const YB=1128,YT=452,LOOK=2.6,fp=dt=>{const p=dt/LOOK;return p*2.7/(1+p*1.7)};
const XY=(l,u,f)=>[lp(lp(l.b[0],l.b[1],u),lp(l.t[0],l.t[1],u),f),lp(YB,YT,f)];
const path=(p,c=true)=>{g.beginPath();p.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));if(c)g.closePath()};
const word=(s,x,y,z,c,o={})=>{g.font=F(z);g.textAlign=o.a||'left';g.textBaseline='alphabetic';g.lineJoin='round';g.lineWidth=o.w??z*.24;g.strokeStyle=INK;g.strokeText(s,x,y);g.fillStyle=c;g.fillText(s,x,y);return g.measureText(s).width};
const rr=(x,y,w,h,r)=>{g.beginPath();g.roundRect(x,y,w,h,r)};
const mod=t=>((t%TT)+TT)%TT;
const held=(L,t)=>{for(const[a,b]of L)if(t>=a&&t<b)return[a,b];return null};
const press=(L,t)=>{let m=0;for(const[a,b]of L)m=Math.max(m,ss(a-.05,a+.05,t)*(1-ss(b-.02,b+.08,t)));return m};
function lanes(t){for(const k of['c','b','g']){const l=LN[k];path([XY(l,0,0),XY(l,1,0),XY(l,1,1),XY(l,0,1)]);g.fillStyle='rgba(30,16,44,.42)';g.fill();g.strokeStyle=l.c;g.lineWidth=4;g.globalAlpha=.9;for(const u of[0,1]){path([XY(l,u,0),XY(l,u,1)],false);g.stroke()}g.globalAlpha=1;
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
const panel=(()=>{const c=document.createElement('canvas');c.width=W;c.height=H-VH+40;const k=c.getContext('2d');const q=k.createLinearGradient(0,0,0,c.height);q.addColorStop(0,'#5a3a4c');q.addColorStop(.25,'#3b2638');q.addColorStop(1,'#1f1424');k.fillStyle=q;k.fillRect(0,0,W,c.height);
 k.fillStyle='#8a5a56';k.fillRect(0,0,W,86);k.fillStyle='#a87062';k.fillRect(0,0,W,12);k.fillStyle=INK;k.fillRect(0,-4,W,8);k.fillRect(0,84,W,7);
 // rubber mat
 k.fillStyle='#2b1c2e';k.beginPath();k.roundRect(18,420,W-36,460,40);k.fill();k.lineWidth=6;k.strokeStyle=INK;k.stroke();k.strokeStyle='#3d2a40';k.lineWidth=10;for(let y=460;y<800;y+=34){k.beginPath();k.moveTo(50,y);k.lineTo(W-50,y);k.stroke()}
 // centre tunnel
 k.fillStyle='#6a4552';k.beginPath();k.moveTo(300,91);k.lineTo(590,91);k.lineTo(610,800);k.lineTo(280,800);k.closePath();k.fill();k.lineWidth=7;k.strokeStyle=INK;k.stroke();return c})();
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
const GE=[[0,0],[1.2,1],[8.2,2],[10.7,3],[12.95,4],[14.95,5],[19.1,2],[36.1,3],[39.6,1],[45.1,2],[47.1,3],[49.1,4],[51.1,5],[57,1],[61.1,0]];
function stick(t){let i=0;while(i<GE.length-1&&t>=GE[i+1][0]-.12)i++;if(!i)return[0,0];const u=ss(GE[i][0]-.12,GE[i][0]+.12,t),a=GP[GE[i-1][1]],b=GP[GE[i][1]];const P=[a,[a[0],0],[b[0],0],b];const f=u*3,k=Math.min(2,Math.floor(f));return[lp(P[k][0],P[k+1][0],f-k),lp(P[k][1],P[k+1][1],f-k)]}
function dash(t){g.drawImage(panel,0,PY);
 const pc=press(TL.C,t),pb=press(TL.B,t),pg_=press(TL.A,t);
 for(const[k,x,p]of[['c',151,pc],['b',649,pb],['g',833,pg_]]){word(LN[k].n,x,PY+58,40,p>.3?LN[k].c:'#fff3e0',{a:'center',w:11})}
 pedal(170,1318,150,150,LN.c.c,pc,3);pedal(655,1318,150,150,LN.b.c,pb,3);pedal(845,1296,96,236,LN.g.c,pg_,5);
 // rev counter
 const cx=446,cy=1398,r=118,rp=at(TL.rpm,t);g.beginPath();g.arc(cx,cy,r,0,7);g.fillStyle='#fff3e0';g.fill();g.lineWidth=11;g.strokeStyle=INK;g.stroke();const an=v=>Math.PI*(.75+1.5*v/7);g.lineWidth=15;g.strokeStyle='#ff3b4e';g.beginPath();g.arc(cx,cy,r-17,an(5.6),an(7));g.stroke();for(let i=0;i<8;i++){const a=an(i);g.strokeStyle=INK;g.lineWidth=6;g.beginPath();g.moveTo(cx+Math.cos(a)*(r-9),cy+Math.sin(a)*(r-9));g.lineTo(cx+Math.cos(a)*(r-27),cy+Math.sin(a)*(r-27));g.stroke();g.font=F(25);g.textAlign='center';g.textBaseline='middle';g.fillStyle=INK;g.fillText(i,cx+Math.cos(a)*(r-44),cy+Math.sin(a)*(r-44))}
 const a=an(rp/1000);g.strokeStyle='#e5232e';g.lineWidth=11;g.lineCap='round';g.beginPath();g.moveTo(cx+Math.cos(a)*32,cy+Math.sin(a)*32);g.lineTo(cx+Math.cos(a)*(r-24),cy+Math.sin(a)*(r-24));g.stroke();g.lineCap='butt';g.beginPath();g.arc(cx,cy,37,0,7);g.fillStyle=INK;g.fill();const gr=TL.gear[Math.floor(t*FPS)%N];g.font=F(48);g.fillStyle='#ffd23c';g.textAlign='center';g.textBaseline='middle';g.fillText(gr||'N',cx,cy+3);
 // gearstick
 const gx=446,gy=1624,sx=62,sy=54;rr(gx-122,gy-94,244,188,24);g.fillStyle='#2b1c2e';g.fill();g.lineWidth=7;g.strokeStyle=INK;g.stroke();g.strokeStyle='#fff3e0';g.lineWidth=9;g.lineCap='round';for(const q of[-1,0,1]){g.beginPath();g.moveTo(gx+q*sx,gy-sy+14);g.lineTo(gx+q*sx,gy+sy-14);g.stroke()}g.beginPath();g.moveTo(gx-sx,gy);g.lineTo(gx+sx,gy);g.stroke();g.lineCap='butt';g.font=F(25);g.fillStyle='#fff3e0';['1','3','5','2','4','R'].forEach((s,i)=>g.fillText(s,gx+(i%3-1)*sx,gy+(i<3?-74:76)));
 const[qx,qy]=stick(t);const kx=gx+qx*sx,ky=gy+qy*(sy-14);g.beginPath();g.arc(kx+4,ky+8,34,0,7);g.fillStyle='rgba(0,0,0,.4)';g.fill();g.beginPath();g.arc(kx,ky,33,0,7);g.fillStyle='#d6f05a';g.fill();g.lineWidth=7;g.strokeStyle=INK;g.stroke();g.strokeStyle='#fff';g.lineWidth=5;g.save();g.beginPath();g.arc(kx,ky,29,0,7);g.clip();for(const q of[-1,1]){g.beginPath();g.arc(kx+q*40,ky,28,0,7);g.stroke()}g.restore(); // a tennis ball for a gear knob
 // feet: left lives by the clutch, right swings between brake and gas
 const lx=lp(150,166,pc),ly=lp(1716,1690,pc)+Math.sin(t*2*Math.PI/3)*2;foot(lx,ly+ (1-pc)*14,lp(-.03,.01,pc),pc,0);
 // where the right foot wants to be: next or current pedal
 let w=1;{const ev=[...TL.B.map(q=>[q[0],q[1],0]),...TL.A.map(q=>[q[0],q[1],1])].sort((a,b)=>a[0]-b[0]);let pv=ev[ev.length-1],nx=ev[0];for(let i=0;i<ev.length;i++)if(ev[i][0]<=t){pv=ev[i];nx=ev[i+1]||[ev[0][0]+TT,0,ev[0][2]]}const st=Math.max(Math.min(pv[1],1e3)-(pv[0]>t?TT:0),nx[0]-.24);w=lp(pv[2],nx[2],ss(st,Math.max(st+.08,nx[0]),t))}
 const p=Math.max(pb,pg_);foot(lp(712,866,w),lp(1724,1716,w)-p*14,lp(-.19,-.035,w),p,1)}
// ---- words
const TI=[[-0.9,6.3,'PLAY WITH','YOUR FEET',null],[6.4,16.4,'SHIFT','UP','off the gas, clutch, gas again'],[16.5,25.9,'SPEED','BUMPS','brake, clutch, gas'],[26,35.6,'ROUND','~ABOUT','kick the clutch, keep it sliding'],[35.7,37.9,'EASY','NOW','back into 3rd'],[38,43.3,'NAN!','STOP!','both feet down'],[43.4,54.3,'FULL','GAS','keep your foot in'],[54.4,58.7,'RED','LIGHT','brake first, clutch as you stop'],[59.2,60.95,'YOU','STALLED','clutch up too early'],[61,61.95,'ONE MORE','TIME?',null]];
const FA=[[20.5,'TOO LOW',-1],[29.9,'MISSED THE EXIT'],[33,'MISSED IT AGAIN'],[42,'SCARED A NAN'],[53,'112 IN A 30'],[59.35,'STALLED IT']];
function words(t){for(const[a,b,x,y,sub]of TI)for(const w of[0,TT]){const e=t-a-w;if(e<0||e>b-a)continue;const z=back(0,.24,e)*(1-ss(b-a-.12,b-a,e));if(z<=.01)continue;const two=x==='PLAY WITH';g.save();g.translate(48,two?176:190);g.scale(z,z);g.rotate(-.02);if(two){word(x,0,0,104,'#fff3e0');word(y,0,108,104,'#ffd23c')}else{let s=94;g.font=F(s);const J=y[0]==='~'?'':' ',yy=y.replace('~','');const tw=g.measureText(x+J+yy).width;if(tw>760)s*=760/tw;const q=word(x+J,0,0,s,'#fff3e0');word(yy,q,0,s,'#ffd23c');if(sub)word(sub,2,54,37,'#fff3e0',{w:11})}g.restore()}
 // countdown in time with the revs
 for(const[a,s,c]of[[3,'3','#fff3e0'],[4,'2','#fff3e0'],[5,'1','#fff3e0'],[6,'GO!','#3dff9e']]){const e=t-a;if(e<0||e>.8)continue;const z=back(0,.2,e)*(1-ss(.6,.8,e));if(z>.01){g.save();g.translate(560,560);g.scale(z,z);word(s,0,60,s==='GO!'?190:220,c,{a:'center',w:40});g.restore()}}
 // speed, on a proper road sign
 {const v=Math.round(at(TL.v,t)),k=ss(5.9,6.2,t)*(1-ss(58.6,58.9,t));if(k>0){const x=892,y=350,sh=v>70?Math.sin(t*40)*2:0;g.save();g.translate(x+sh,y);g.scale(k,k);g.beginPath();g.arc(0,0,86,0,7);g.fillStyle='#fff8ec';g.fill();g.lineWidth=36;g.strokeStyle=INK;g.stroke();g.lineWidth=20;g.strokeStyle='#e5232e';g.stroke();g.font=F(v>99?62:76);g.textAlign='center';g.textBaseline='middle';g.fillStyle=INK;g.fillText(v,0,4);word('MPH',0,136,34,'#fff3e0',{a:'center',w:11});g.restore()}}
 // driving test faults
 for(const[a,s,m]of FA){const e=t-a;if(e<0||e>1.5)continue;const z=back(0,.2,e)*(1-ss(1.35,1.5,e));if(z<=.01)continue;g.save();g.font=F(40);const w=g.measureText(s).width+(m?56:190);g.translate(m?190:330,m?600:390);g.scale(z,z);g.rotate(-.03);rr(-w/2,-38,w,76,16);g.fillStyle=m?'#ff6a1f':'#fff8ec';g.fill();g.lineWidth=8;g.strokeStyle=INK;g.stroke();g.textBaseline='middle';g.textAlign='left';if(!m){rr(-w/2,-38,140,76,16);g.fillStyle='#e5232e';g.fill();g.stroke();g.fillStyle='#fff';g.font=F(32);g.fillText('FAULT',-w/2+13,3)}g.font=F(40);g.fillStyle=m?'#fff':INK;g.fillText(s,-w/2+(m?28:160),3);g.restore()}
 // the stamp
 {const e=t-59.75;if(e>0&&e<1.3){const z=e<.13?lp(2.4,1,e/.13):1;g.save();g.globalAlpha=cl(e*12)*(1-ss(1.1,1.3,e));g.translate(560,600);g.rotate(-.13);g.scale(z,z);rr(-330,-88,660,176,22);g.fillStyle='#fff8ec';g.fill();g.lineWidth=16;g.strokeStyle='#e5232e';g.stroke();g.font=F(92);g.textAlign='center';g.textBaseline='middle';g.fillStyle='#e5232e';g.fillText('TEST FAILED',0,8,600);g.restore()}}}
window.frame=(n,q)=>{n=((n%N)+N)%N;const t=n/FPS;scene(t);g.drawImage(R.domElement,0,0);
 // speed lines at the edges
 const v=at(TL.v,t),k=cl((v-55)/57);if(k>0){g.strokeStyle='#fff3e0';g.lineCap='round';for(let i=0;i<22;i++){const u=(t*2.3+h01(i))%1,a=h01(i+Math.floor(t*2.3+h01(i))*17)*6.283,r=520+u*560;g.globalAlpha=k*.4*u;g.lineWidth=3+u*5;g.beginPath();g.moveTo(500+Math.cos(a)*r,430+Math.sin(a)*r);g.lineTo(500+Math.cos(a)*(r+60+90*u),430+Math.sin(a)*(r+60+90*u));g.stroke()}g.globalAlpha=1;g.lineCap='butt'}
 lanes(t);
 // stalled: everything dims, then comes back before the join
 const dim=(ss(59.2,59.5,t)-ss(61.2,61.9,t))*.38;dash(t);if(dim>0){g.fillStyle=`rgba(22,10,34,${dim})`;g.fillRect(0,0,W,H)}
 words(t);return cv.toDataURL('image/jpeg',q||.95)};
window.ready=true;

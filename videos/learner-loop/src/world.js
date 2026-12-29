import * as T from 'three';
import {mergeGeometries,mergeVertices} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
export const TL=window.TL,N=1890,FPS=30,EV=TL.ev,D=TL.D;
export const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lp=(a,b,u)=>a+(b-a)*u,ss=(a,b,x)=>{const u=cl((x-a)/(b-a));return u*u*(3-2*u)};
export const back=(a,b,x)=>{const u=cl((x-a)/(b-a)),c=1.8;return 1+(c+1)*(u-1)**3+c*(u-1)**2};
let sd=7;export const rnd=()=>{sd=(sd*1103515245+12345)%2147483648;return sd/2147483648};
const ramp=new T.DataTexture(new Uint8Array([110,175,255]),3,1,T.RedFormat);ramp.minFilter=ramp.magFilter=T.NearestFilter;ramp.needsUpdate=true;
const mc={};export const M=(c,o={})=>mc[c+JSON.stringify(o)]??=o.flat?new T.MeshBasicMaterial({color:c,side:2,fog:o.fog!==false}):new T.MeshToonMaterial({color:c,gradientMap:ramp,side:o.d?2:0});
const oc={};const OM=w=>oc[w]??=(()=>{const m=new T.MeshBasicMaterial({color:0x1a1024,side:T.BackSide});m.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <begin_vertex>',`vec3 transformed=position+normal*${w.toFixed(4)};`)};m.customProgramCacheKey=()=>'o'+w;return m})();
export function outline(g,w){let q=g.clone();for(const k of Object.keys(q.attributes))if(k!=='position')q.deleteAttribute(k);q=mergeVertices(q,1e-3);q.computeVertexNormals();return new T.Mesh(q,OM(w))}
export function add(p,g,c,o={}){const m=new T.Mesh(g,c.isMaterial?c:M(c,o));if(o.p)m.position.set(...o.p);if(o.r)m.rotation.set(...o.r);if(o.s)m.scale.set(...[].concat(o.s,o.s,o.s).slice(0,3));p.add(m);if(o.w){const l=outline(g,o.w);l.position.copy(m.position);l.rotation.copy(m.rotation);l.scale.copy(m.scale);p.add(l);m.userData.l=l}return m}
export const Bx=(x,y,z)=>new T.BoxGeometry(x,y,z),Cy=(a,b,h,n=12)=>new T.CylinderGeometry(a,b,h,n),Sp=(r,n=10)=>new T.IcosahedronGeometry(r,n>8?2:1);
// side profile [z,y] swept across the width; hw(y) = half width there. Convex only.
export function prism(pr,hw){const v=[],q=(a,b,c)=>v.push(...a,...b,...c),L=pr.map(([z,y])=>[-hw(y,z),y,z]),R=pr.map(([z,y])=>[hw(y,z),y,z]),n=pr.length;for(let i=0;i<n;i++){const j=(i+1)%n;q(L[i],R[i],L[j]);q(R[i],R[j],L[j])}for(let i=1;i<n-1;i++){q(L[0],L[i],L[i+1]);q(R[0],R[i+1],R[i])}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(v,3));g.computeVertexNormals();return g}
export function tex(w,h,f){const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t}
export const pic=(p,w,h,t,o={})=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:t,transparent:true,side:2,alphaTest:.3}));m.position.set(...o.p);if(o.r)m.rotation.set(...o.r);p.add(m);return m};
const txt=(g,s,x,y,z,c)=>{g.font=`${z}px Archivo`;g.fillStyle=c;g.textAlign='center';g.textBaseline='middle';g.fillText(s,x,y)};
export const plate=s=>tex(320,80,(g,w,h)=>{g.fillStyle='#ffd23c';g.fillRect(0,0,w,h);g.lineWidth=8;g.strokeStyle='#1a1024';g.strokeRect(0,0,w,h);txt(g,s,w/2,h/2+4,54,'#1a1024')});
const Lp=tex(128,128,(g,w,h)=>{g.fillStyle='#fff';g.fillRect(0,0,w,h);g.strokeStyle='#1a1024';g.lineWidth=6;g.strokeRect(0,0,w,h);g.fillStyle='#e5232e';g.fillRect(38,24,20,80);g.fillRect(38,84,56,20)});
const roof=tex(420,130,(g,w,h)=>{g.fillStyle='#fff';g.fillRect(0,0,w,h);txt(g,'LEARNER',w/2+44,h/2+4,56,'#1a1024');g.fillStyle='#e5232e';g.fillRect(24,26,20,80);g.fillRect(24,86,50,20)});

function wheels(p,r,x,zs,wd){return zs.map((z,i)=>[-1,1].map(q=>{const h=new T.Group();h.position.set(q*x,r,z);p.add(h);const s=new T.Group();h.add(s);add(s,Cy(r,r,wd,16),'#241c30',{r:[0,0,Math.PI/2],w:.025});add(s,Cy(r*.58,r*.58,wd+.03,8),'#c9c4d4',{r:[0,0,Math.PI/2]});for(const a of[0,1.05,2.1])add(s,Bx(wd+.05,r*.16,r*1.1),'#6b6478',{r:[a,0,0]});return{h,s,front:i===0}})).flat()}
// ours: a tired little hatchback, one door off another car
export function hatch(){const g=new T.Group(),b=new T.Group();g.add(b);const Y='#f4cf5e',w=.035;
 add(b,prism([[-1.95,.42],[1.75,.36],[1.8,.95],[1.62,1.0],[-1.2,1.02],[-1.95,.86]].map(([z,y])=>[z,y]),y=>y<.5?.78:y>.93?.82:.86),Y,{w});
 const hw=y=>lp(.8,.62,(y-1)/.62);add(b,prism([[-.95,1],[1.62,1],[1.2,1.6],[-.25,1.62]],hw),Y,{w});
 // glass
 const Q=(a,c)=>{const v=[a[0],a[1],a[2],a[0],a[2],a[3]].flat(),q=new T.BufferGeometry();q.setAttribute('position',new T.Float32BufferAttribute(v,3));q.computeVertexNormals();b.add(new T.Mesh(q,M(c,{flat:1})))};
 const re=(x,y)=>[x,y,1.62-(y-1)/.6*.42+.03];Q([re(-.66,1.08),re(.66,1.08),re(.53,1.52),re(-.53,1.52)],'#5b7fa6');Q([re(-.66,1.08),re(-.3,1.08),re(-.1,1.52),re(-.53,1.52)],'#7ea3c4');
 for(const q of[-1,1]){const sx=y=>q*(hw(y)+.015);Q([[sx(1.08),1.08,-.68],[sx(1.08),1.08,.28],[sx(1.52),1.52,.28],[sx(1.52),1.52,-.18]],'#5b7fa6');Q([[sx(1.08),1.08,.38],[sx(1.08),1.08,1.38],[sx(1.52),1.52,1.12],[sx(1.52),1.52,.38]],'#486a90');Q([[q*.868,.5,-.62],[q*.868,.5,.34],[q*.845,.94,.34],[q*.845,.94,-.62]],q<0?'#4a7fd6':'#d9b04a');add(b,Bx(.03,.05,.18),'#1a1024',{p:[q*.87,.82,.2]});
  add(b,Bx(.2,.15,.1),q<0?'#1a1024':Y,{p:[q*.95,1.1,-.62],w:.02});add(b,Bx(.17,.3,.07),'#1a1024',{p:[q*.7,.78,1.79]});}
 // two heads in the back window: red cap driver (UK right), instructor (left)
 const hd=new T.Group();b.add(hd);const hz=re(0,1.25)[2]+.02;for(const[x,c]of[[.3,'#d8332f'],[-.3,'#3a3140']]){add(hd,new T.CircleGeometry(.11,16),x>0?'#e8b48c':'#d9a27c',{flat:1,p:[x,1.27,hz-.0]});add(hd,new T.CircleGeometry(.12,16,0,Math.PI),c,{flat:1,p:[x,1.29,hz+.004]});add(hd,new T.PlaneGeometry(.34,.13),x>0?'#1f8f80':'#b9b3c4',{flat:1,p:[x,1.13,hz+.09]})}hd.rotation.x=0;
 const lit=[];for(const q of[-1,1]){lit.push(add(b,Bx(.15,.26,.09),new T.MeshBasicMaterial({color:'#a3202c'}),{p:[q*.7,.78,1.8]}))}
 const rev=add(b,Bx(.1,.06,.1),'#efe9f5',{flat:1,p:[-.52,.6,1.8]});
 add(b,Bx(1.66,.2,.16),'#3a3346',{p:[0,.46,1.82],w:.025});pic(b,.62,.155,plate('L3 ARN'),{p:[0,.68,1.835]});pic(b,.27,.27,Lp,{p:[.42,.86,1.8],r:[0,0,.12]});pic(b,.27,.27,Lp,{p:[-.42,.55,1.925],r:[0,0,-.1]});
 add(b,Cy(.05,.05,.25,8),'#8a8496',{p:[.45,.3,1.9],r:[Math.PI/2,0,0],w:.02});
 // roof sign
 add(b,prism([[-.12,1.62],[.12,1.62],[.05,1.98],[-.05,1.98]],()=>.5),'#ffffff',{p:[0,.03,.35],w:.03});pic(b,.94,.29,roof,{p:[0,1.83,.46],r:[-.19,0,0]});
 // gaffer tape on the bumper, dents
 add(b,Bx(.3,.22,.01),'#b9b3c4',{p:[.62,.46,1.91],r:[0,0,.3]});
 const wh=wheels(g,.32,.78,[-1.25,1.15],.22);return{g,b,wh,lit,rev}}
export function supercar(){const g=new T.Group(),b=new T.Group();g.add(b);const O='#ff6a1f',w=.035;
 add(b,prism([[-2.2,.3],[2.05,.3],[2.12,.72],[1.9,.88],[.2,.86],[-1.5,.66],[-2.25,.42]],y=>y<.4?.92:.98),O,{w});
 const hw=y=>lp(.82,.56,(y-.8)/.42);add(b,prism([[-.95,.76],[1.75,.86],[.55,1.2],[-.1,1.2]],hw),'#241c30',{w});add(b,prism([[-.12,1.18],[.55,1.18],[.5,1.225],[-.08,1.225]],()=>.57),O,{});
 for(const q of[-1,1])add(b,prism([[.3,.84],[1.9,.86],[.5,1.16]],()=>.05),O,{p:[q*.72,0,0],w:.02});
 for(let i=0;i<4;i++)add(b,Bx(1.05,.035,.14),'#4a4258',{p:[0,.95+.065*(3-i)*.9,1.6-.0-(3-i)*.24]});
 add(b,Bx(1.9,.05,.34),'#241c30',{p:[0,1.24,2.0],w:.025});for(const q of[-1,1])add(b,Bx(.06,.38,.2),'#241c30',{p:[q*.62,1.04,1.95]});
 const lit=[add(b,Bx(1.8,.07,.06),new T.MeshBasicMaterial({color:'#ff2b3d'}),{p:[0,.72,2.11]})];add(b,Bx(1.7,.26,.06),'#241c30',{p:[0,.52,2.1]});pic(b,.56,.14,plate('T00 FA5T'),{p:[0,.52,2.14]});
 for(const x of[-.32,-.14,.14,.32])add(b,Cy(.07,.07,.12,10),'#c9c4d4',{p:[x,.34,2.12],r:[Math.PI/2,0,0],w:.015});
 const rev=[-1,1].map(q=>add(b,Bx(.12,.07,.06),new T.MeshBasicMaterial({color:'#ffffff'}),{p:[q*.7,.58,2.13]}));
 const wh=wheels(g,.36,.88,[-1.4,1.3],.3);return{g,b,wh,lit,rev}}
export function nan(){const g=new T.Group(),b=new T.Group();g.add(b);const w=.022;
 add(b,Cy(.2,.36,.75,10),'#b8579b',{p:[0,.72,0],w});add(b,Sp(.24),'#b8579b',{p:[.02,1.08,0],s:[1,.8,.95],w});add(b,Sp(.19),'#f0c3a0',{p:[.12,1.36,0],w});add(b,Sp(.2),'#e9e4f0',{p:[.05,1.43,0],s:[1,.9,1.05],w});add(b,Sp(.1),'#e9e4f0',{p:[-.13,1.56,0],w});add(b,Sp(.05),'#e8a080',{p:[.32,1.35,0]});
 for(const z of[-.08,.08]){add(b,new T.TorusGeometry(.055,.013,6,14),'#1a1024',{p:[.29,1.4,z*1.1],r:[0,Math.PI/2,0]})}
 const legs=[-1,1].map(q=>{const l=new T.Group();l.position.set(0,.4,q*.1);g.add(l);add(l,Cy(.05,.05,.36,8),'#e3b594',{p:[0,-.17,0],w:.015});add(l,Bx(.2,.09,.11),'#5b3b2e',{p:[.05,-.35,0],w:.015});return l});
 const arm=new T.Group();arm.position.set(.05,1.05,.24);b.add(arm);add(arm,Cy(.055,.06,.5,8),'#b8579b',{p:[.2,-.08,0],r:[0,0,1.9],w:.018});add(arm,Sp(.06),'#f0c3a0',{p:[.45,-.16,0]});const bag=add(arm,Bx(.26,.2,.1),'#2f6f5e',{p:[.45,-.36,0],w:.02});
 const zf=new T.Group();g.add(zf);for(const z of[-.24,.24]){for(const x of[.42,.72])add(zf,Cy(.02,.02,.84,6),'#d8d4e2',{p:[x,.42,z],w:.012});add(zf,Bx(.34,.04,.04),'#d8d4e2',{p:[.57,.84,z],w:.012})}add(zf,Bx(.04,.04,.5),'#d8d4e2',{p:[.72,.6,0],w:.012});
 return{g,b,legs,arm,zf}}

// ---------- the road, which joins back on to itself ----------
export const RX=-1.8,RW=4.3; // centre and half width: two lanes
const flat=(w,l)=>{const g=new T.PlaneGeometry(w,l);g.rotateX(-Math.PI/2);return g};
const tri=(c)=>tex(200,190,(g)=>{g.beginPath();g.moveTo(100,8);g.lineTo(192,178);g.lineTo(8,178);g.closePath();g.fillStyle='#fff';g.fill();g.lineWidth=18;g.lineJoin='round';g.strokeStyle='#e5232e';g.stroke();c(g)});
const S_bump=tri(g=>{g.fillStyle='#1a1024';g.beginPath();g.arc(100,150,42,Math.PI,0);g.fill()}),S_rab=tri(g=>{g.strokeStyle='#1a1024';g.lineWidth=12;for(let i=0;i<3;i++){g.beginPath();g.arc(100,122,30,i*2.094,i*2.094+1.4);g.stroke()}}),S_old=tri(g=>{g.fillStyle='#1a1024';for(const x of[82,120]){g.beginPath();g.arc(x,92,10,0,7);g.fill();g.fillRect(x-9,102,18,56)}g.fillRect(134,112,5,46)});
const chev=tex(128,128,(g)=>{g.fillStyle='#1a1024';g.fillRect(0,0,128,128);g.fillStyle='#fff';g.beginPath();g.moveTo(80,14);g.lineTo(30,64);g.lineTo(80,114);g.lineTo(106,114);g.lineTo(56,64);g.lineTo(106,14);g.fill()});
export function world(){const G=new T.Group(),bag={};const put=(g,c,p,r=[0,0,0],s=1)=>{const m=new T.Matrix4().compose(new T.Vector3(...p),new T.Quaternion().setFromEuler(new T.Euler(...r)),new T.Vector3(...[].concat(s,s,s).slice(0,3)));let q=(g.index?g.toNonIndexed():g.clone()).applyMatrix4(m);for(const k of Object.keys(q.attributes))if(k!=='position'&&k!=='normal')q.deleteAttribute(k);(bag[c]??=[]).push(q);return q};
 const r0=EV.ring0+9,cz=EV.cz,cx=EV.cx,R=EV.R,Ri=R-3,Ro=R+5.2;
 const inRing=(z,m=0)=>Math.abs(z-cz)<Ro+m;
 // two straights with the roundabout between
 for(const[a,b]of[[0,cz-Ro+2.2],[cz+Ro-2.2,D]]){const m=(a+b)/2,l=b-a+.02;put(flat(2*RW,l),'road',[RX,.0,-m]);for(const q of[-1,1]){put(flat(.14,l),'line',[RX+q*(RW-.35),.012,-m]);put(Bx(.24,.14,l),'kerb',[RX+q*(RW+.1),.05,-m]);put(flat(2.1,l),'path',[RX+q*(RW+1.25),.1,-m])}}
 put(new T.CircleGeometry(Ro,64),'road',[cx,.006,-cz],[-Math.PI/2,0,0]);put(new T.RingGeometry(Ro,Ro+.24,64),'kerb',[cx,.002,-cz],[-Math.PI/2,0,0]);put(new T.RingGeometry(Ro+.24,Ro+2.4,64),'path',[cx,.001,-cz],[-Math.PI/2,0,0]);
 for(let i=0;i<28;i++){const a=i/28*6.2832,o=R+1.9;put(flat(.13,.9),'line',[cx+Math.cos(a)*o,.02,-cz+Math.sin(a)*o],[0,-a,0])}
 for(const z of[cz-Ro+1.6,cz+Ro-1.6])for(let i=0;i<9;i++)put(flat(.6,.22),'line',[RX-RW+.7+i*.94,.02,-z]);
 put(Cy(Ri,Ri+.12,.22,48),'kerb',[cx,.11,-cz]);put(Cy(Ri-.35,Ri-.35,.24,48),'grass',[cx,.14,-cz]);put(Sp(1,10),'grass',[cx,.1,-cz],[0,0,0],[Ri*.72,.9,Ri*.72]);
 // the island centrepiece: a giant traffic cone
 put(Bx(2.6,.22,2.6),'cone',[cx,1.02,-cz]);put(Cy(.22,1.0,3.4,24),'cone',[cx,2.75,-cz]);put(Cy(.565,.78,.72,24),'white',[cx,2.75,-cz],[0,0,0],1.05);
 for(let i=0;i<22;i++){const a=i/22*6.2832;put(Sp(.24,4),i%3?'pink':'white',[cx+Math.cos(a)*(Ri-.9),.42,-cz+Math.sin(a)*(Ri-.9)])}
 for(let i=0;i<8;i++){const a=i/8*6.2832+.2;const m=pic(G,1.25,1.25,chev,{p:[cx+Math.cos(a)*(Ri-.45),1.05,-cz+Math.sin(a)*(Ri-.45)],r:[0,Math.PI/2-a,0]});put(Cy(.05,.05,.7,6),'post',[m.position.x-Math.cos(a)*.05,.5,m.position.z-Math.sin(a)*.05])}
 // lane dashes: whole number of them round the loop
 const nd=Math.round(D/9);for(let i=0;i<nd;i++){const z=(i+.5)*D/nd;if(!inRing(z,-1)&&z>6&&z<D-1&&Math.abs(z-EV.zeb)>6)put(flat(.13,3.4),'line',[RX,.012,-z])}
 put(flat(2*RW-.8,.32),'line',[RX,.013,-EV.stop]);
 // tarmac streaks
 for(let i=0;i<620;i++){const z=rnd()*D;if(inRing(z,1))continue;put(flat(.05+rnd()*.16,2+rnd()*7),rnd()<.5?'road2':'road3',[RX+(rnd()-.5)*2*(RW-.6),.006,-z])}
 for(const z of EV.bump){const g=Cy(1,1,2*RW-.5,20);put(g,'road3',[RX,-.02,-z],[0,0,Math.PI/2],[.17,1,1.15]);for(let i=0;i<5;i++)put(new T.PlaneGeometry(.75,.8),'line',[RX-RW+1.1+i*1.62,.115,-z+.78],[-1.42,0,0])}
 for(let i=0;i<8;i++)put(flat(.62,3),'line',[RX-RW+.55+i*1.07,.014,-EV.zeb]);
 for(const q of[-1,1]){const x=RX+q*(RW+.6);for(let k=0;k<6;k++)put(Cy(.07,.07,.42,10),k%2?'white':'dark',[x,.3+k*.42,-EV.zeb-q*1.9]);put(Sp(.26),'beacon',[x,2.95,-EV.zeb-q*1.9])}
 const sign=(t,z)=>{pic(G,1.35,1.28,t,{p:[RX+RW+1.3,2.35,-z]});pic(G,1.35,1.28,t,{p:[RX-RW-1.3,2.35,-z]});for(const q of[-1,1])put(Cy(.05,.05,2.3,6),'post',[RX+q*(RW+1.3),1.15,-z-.06])};
 sign(S_bump,EV.bump[0]-34);sign(S_rab,EV.ring0-14);sign(S_old,EV.zeb-46);
 // verge, hedges, trees, houses, lamps
 put(flat(400,D+.1),'grass',[0,-.03,-D/2]);
 const clear=(z,m)=>Math.abs(z-cz)>Ro+m;
 for(let z=1.5;z<D-1;z+=3){for(const q of[-1,1]){if(!clear(z,1.5))continue;if(q>0&&z<16&&z>8)continue;put(Bx(1,.9+rnd()*.25,3.02),rnd()<.5?'hedge':'hedge2',[RX+q*(RW+3.1),.45,-z])}}
 for(let i=0;i<26;i++){const a=i/26*6.2832,x=cx+Math.cos(a)*(Ro+3.6),z=cz+Math.sin(a)*(Ro+3.6);if(Math.abs(x-RX)<RW+2.6)continue;put(Sp(1.05,4),i%2?'hedge':'hedge2',[x,.6,-z])}
 const tree=(x,z,s)=>{put(Cy(.16*s,.24*s,2.2*s,7),'trunk',[x,1.1*s,-z]);put(Sp(1.35*s,4),'leaf',[x,3*s,-z]);put(Sp(.95*s,4),'leaf2',[x+.7*s,3.7*s,-z+.3]);put(Sp(.85*s,4),'leaf',[x-.7*s,3.6*s,-z-.2])};
 const roofs=['roofA','roofB'],walls=['brick','cream','brick2'];
 const house=(x,z,q)=>{const w=walls[rnd()*3|0],r=roofs[rnd()*2|0],W=6.5,H=4.6,L=9;put(Bx(W,H,L),w,[x,H/2,-z]);put(prism([[-L/2-.3,H],[L/2+.3,H],[L/2+.3,H+.12],[.01,H+2.6],[-.01,H+2.6],[-L/2-.3,H+.12]],()=>W/2+.35),r,[x,0,-z]);put(Bx(.8,1.6,.8),w,[x,H+2.3,-z-1.2]);
  for(const f of[-1,1])for(const y of[1.5,3.4]){put(Bx(.08,1.15,1.7),rnd()<.55?'lit':'glass',[x-q*(W/2+.03),y,-z+f*2.6]);put(Bx(1.5,1.1,.08),rnd()<.55?'lit':'glass',[x+f*1.6,y,-z+L/2+.03])}put(Bx(.1,2,1),'door',[x-q*(W/2+.03),1,-z])};
 for(let z=9;z<D-7;z+=17)for(const q of[-1,1]){if(!clear(z,9)){continue}const k=rnd();if(k<.62)house(RX+q*(RW+10.5+rnd()*2),z+rnd()*3,q);else{tree(RX+q*(RW+7+rnd()*3),z,1.1+rnd()*.5);tree(RX+q*(RW+10+rnd()*4),z+6,1+rnd()*.7)}if(rnd()<.45)tree(RX+q*(RW+5),z+8.5,.85+rnd()*.3)}
 for(let i=0;i<70;i++){const q=i%2?1:-1;tree(RX+q*(24+rnd()*30),rnd()*D,1.6+rnd()*1.2)}
 const nl=Math.round(D/26);for(let i=0;i<nl;i++){const z=(i+.62)*D/nl;if(!clear(z,1))continue;const q=i%2?1:-1,x=RX+q*(RW+1.9);put(Cy(.07,.1,6.2,8),'post',[x,3.1,-z]);put(Bx(1.7,.09,.1),'post',[x-q*.8,6.15,-z]);put(Bx(.7,.12,.24),'glow',[x-q*1.5,6.06,-z])}
 const col={road:'#5d4f6e',road2:'#665878',road3:'#544763',line:'#fff3e0',kerb:'#b9a9bb',path:'#95839c',grass:'#6f9a4c',white:'#fff8ec',dark:'#241c30',cone:'#ff6a1f',pink:'#ff7fa8',post:'#5b5068',beacon:'#ffb42e',hedge:'#4f8246',hedge2:'#446f42',trunk:'#6b4634',leaf:'#6b9a45',leaf2:'#86b04f',brick:'#b8604c',brick2:'#a05570',cream:'#f0cfa0',roofA:'#6a4260',roofB:'#4f3f63',glass:'#5b7fa6',lit:'#ffd873',door:'#2f6f8e',glow:'#fff0b8'};
 for(const[c,l]of Object.entries(bag)){const g=mergeGeometries(l);const fl=['line','glow','lit','beacon','road','road2','road3'].includes(c);const m=new T.Mesh(g,fl?M(col[c],{flat:1}):M(col[c],{d:1}));G.add(m);if(['cone','brick','brick2','cream','roofA','roofB','leaf','leaf2','post','white','hedge','hedge2','trunk'].includes(c))G.add(outline(g,c[0]==='r'||c==='brick'||c==='cream'||c==='brick2'||c.startsWith('leaf')?.06:.03))}
 // traffic light, just past the line on both sides
 const lamps=[];for(const q of[-1,1]){const g=new T.Group();g.position.set(RX+q*(RW+.75),0,-(EV.stop+7.5));G.add(g);add(g,Cy(.07,.09,3,8),'#3a3346',{p:[0,1.5,0],w:.02});add(g,Bx(.62,1.75,.3),'#241c30',{p:[0,3.5,0],w:.05});add(g,Bx(.8,1.93,.04),'#fff8ec',{p:[0,3.5,-.17]});lamps.push([4.05,3.5,2.95].map(y=>add(g,new T.CircleGeometry(.21,20),new T.MeshBasicMaterial({color:'#333'}),{p:[0,y,.16]})))}
 return{G,lamps}}

import * as T from 'three';
import {mergeGeometries,mergeVertices} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
export const TL=window.TL,N=1890,FPS=30,S=TL.S;
export const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lp=(a,b,u)=>a+(b-a)*u,ss=(a,b,x)=>{const u=cl((x-a)/(b-a));return u*u*(3-2*u)};
export const back=(a,b,x)=>{const u=cl((x-a)/(b-a)),c=1.8;return 1+(c+1)*(u-1)**3+c*(u-1)**2};
let sd=7;export const rnd=()=>{sd=(sd*1103515245+12345)%2147483648;return sd/2147483648};
const ramp=new T.DataTexture(new Uint8Array([95,165,255]),3,1,T.RedFormat);ramp.minFilter=ramp.magFilter=T.NearestFilter;ramp.needsUpdate=true;
const mc={};export const M=(c,o={})=>mc[c+JSON.stringify(o)]??=o.flat?new T.MeshBasicMaterial({color:c,side:2,fog:o.fog!==false}):new T.MeshToonMaterial({color:c,gradientMap:ramp,side:o.d?2:0});
const oc={};const OM=w=>oc[w]??=(()=>{const m=new T.MeshBasicMaterial({color:0x0d0a1e,side:T.BackSide});m.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <begin_vertex>',`vec3 transformed=position+normal*${w.toFixed(4)};`)};m.customProgramCacheKey=()=>'o'+w;return m})();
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
 const lads=[-.52,-.02,.52].map((x,i)=>{const h=new T.Group();h.position.set(x,1.25+(i===1?.03:0),hz+.03);b.add(h);add(h,new T.CircleGeometry(.125,18),'#17142b',{flat:1});add(h,new T.PlaneGeometry(.15,.05),'#f0c3a0',{flat:1,p:[0,.03,.004]});for(const q of[-1,1])add(h,new T.CircleGeometry(.018,8),'#17142b',{flat:1,p:[q*.035,.03,.008]});add(h,new T.PlaneGeometry(.3,.12),'#f4f0ff',{flat:1,p:[0,-.16,.02]});add(h,new T.PlaneGeometry(.3,.03),'#17142b',{flat:1,p:[0,-.15,.024]});return h});
 const lit=[];for(const q of[-1,1]){lit.push(add(b,Bx(.15,.26,.09),new T.MeshBasicMaterial({color:'#a3202c'}),{p:[q*.7,.78,1.8]}))}
 const rev=add(b,Bx(.1,.06,.1),'#efe9f5',{flat:1,p:[-.52,.6,1.8]});
 add(b,Bx(1.66,.2,.16),'#3a3346',{p:[0,.46,1.82],w:.025});pic(b,.62,.155,plate('L3 ARN'),{p:[0,.68,1.835]});pic(b,.27,.27,Lp,{p:[.42,.86,1.8],r:[0,0,.12]});pic(b,.27,.27,Lp,{p:[-.42,.55,1.925],r:[0,0,-.1]});
 add(b,Cy(.05,.05,.25,8),'#8a8496',{p:[.45,.3,1.9],r:[Math.PI/2,0,0],w:.02});
 // roof sign
 add(b,prism([[-.12,1.62],[.12,1.62],[.05,1.98],[-.05,1.98]],()=>.5),'#ffffff',{p:[0,.03,.35],w:.03});pic(b,.94,.29,roof,{p:[0,1.83,.46],r:[-.19,0,0]});
 // gaffer tape on the bumper, dents
 add(b,Bx(.3,.22,.01),'#b9b3c4',{p:[.62,.46,1.91],r:[0,0,.3]});
 const wh=wheels(g,.32,.78,[-1.25,1.15],.22);return{g,b,wh,lit,rev,lads,hd}}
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

const pol=tex(420,80,(g,w,h)=>{for(let i=0;i<10;i++)for(let j=0;j<2;j++){g.fillStyle=(i+j)%2?'#ffe14a':'#2456d8';g.fillRect(i*42,j*40,42,40)}});
const pw=tex(300,80,(g,w,h)=>{g.fillStyle='#f6f7ff';g.fillRect(0,0,w,h);g.font='54px Archivo';g.fillStyle='#2456d8';g.textAlign='center';g.textBaseline='middle';g.fillText('POLICE',w/2,h/2+4)});
export function cop(){const g=new T.Group(),b=new T.Group();g.add(b);const Y='#f6f7ff',w=.035;
 add(b,prism([[-2.15,.38],[2.05,.38],[2.1,.92],[1.95,1.0],[-1.0,1.0],[-2.1,.86]],y=>y<.5?.84:.9),Y,{w});const hw=y=>lp(.84,.64,(y-1)/.52);add(b,prism([[-.85,1],[1.55,1],[1.0,1.5],[-.2,1.5]],hw),Y,{w});
 const Q=(a,c)=>{const v=[a[0],a[1],a[2],a[0],a[2],a[3]].flat(),q=new T.BufferGeometry();q.setAttribute('position',new T.Float32BufferAttribute(v,3));q.computeVertexNormals();b.add(new T.Mesh(q,M(c,{flat:1})))};
 const re=(x,y)=>[x,y,1.55-(y-1)/.5*.55+.03],fe=(x,y)=>[x,y,-.85+(y-1)/.5*.65-.03];Q([re(-.7,1.07),re(.7,1.07),re(.57,1.43),re(-.57,1.43)],'#3a5688');Q([fe(-.7,1.07),fe(.7,1.07),fe(.57,1.43),fe(-.57,1.43)],'#6f93c4');
 for(const q of[-1,1]){const sx=y=>q*(hw(y)+.015);Q([[sx(1.08),1.08,-.6],[sx(1.08),1.08,1.3],[sx(1.43),1.43,.98],[sx(1.43),1.43,-.14]],'#3a5688');pic(b,3.4,.42,pol,{p:[q*.915,.72,0],r:[0,Math.PI/2,0]});add(b,Bx(.34,.16,.06),'#fff6c8',{flat:1,p:[q*.6,.74,-2.14]});add(b,Bx(.3,.16,.06),'#ff2b3d',{flat:1,p:[q*.64,.8,2.1]})}
 pic(b,.9,.24,pw,{p:[0,.8,2.125]});pic(b,.9,.24,pw,{p:[0,.93,-1.62],r:[-1.45,Math.PI,0]});add(b,Bx(1.76,.2,.14),'#1c1a38',{p:[0,.44,2.08],w:.02});add(b,Bx(1.76,.24,.14),'#1c1a38',{p:[0,.44,-2.12],w:.02});
 const bl=[-1,1].map(q=>add(b,Bx(.5,.17,.24),new T.MeshBasicMaterial({color:'#2b6bff'}),{p:[q*.29,1.6,.35],w:.025}));
 const wh=wheels(g,.34,.82,[-1.35,1.3],.24);return{g,b,wh,bl}}
export function van(col,c2='#3a5688'){const g=new T.Group(),b=new T.Group();g.add(b);add(b,prism([[-1.95,.36],[1.95,.36],[1.95,.95],[-1.1,1],[-1.95,.84]],y=>.84),col,{w:.035});add(b,prism([[-1.0,1],[1.7,.95],[1.35,1.5],[-.3,1.5]],y=>lp(.8,.64,(y-1)/.5)),c2,{w:.03});for(const q of[-1,1]){add(b,Bx(.36,.2,.06),'#fff6c8',{flat:1,p:[q*.56,.72,-1.97]});add(b,Bx(.26,.2,.06),'#ff2b3d',{flat:1,p:[q*.62,.75,1.97]})}wheels(g,.33,.78,[-1.25,1.2],.22);return{g,b}}
export function robber(k){const g=new T.Group(),b=new T.Group();g.add(b);const w=.022,sc=[1,1.14,.86][k],fat=[1,.86,1.25][k];g.scale.setScalar(sc*1.12);
 for(let i=0;i<5;i++)add(b,Cy((.2-.008*i)*fat,(.21-.008*i)*fat,.115,12),i%2?'#17142b':'#f4f0ff',{p:[0,.8+i*.115,0],w:i%4?0:.0});b.add(outline(new T.CylinderGeometry(.165*fat+.01,.215*fat,.58,12).translate(0,1.03,0),w));
 add(b,Sp(.21),'#17142b',{p:[0,1.52,0],s:[1,1.12,1],w});add(b,Bx(.05,.11,.27),'#f0c3a0',{p:[.185,1.55,0]});for(const q of[-1,1]){add(b,Sp(.045,4),'#ffffff',{p:[.21,1.555,q*.07]});add(b,Sp(.022,4),'#0d0a1e',{p:[.25,1.555,q*.07]})}
 const L=[-1,1].map(q=>{const h=new T.Group();h.position.set(0,.76,q*.1*fat);g.add(h);add(h,Cy(.075,.06,.4,8),'#3b4a86',{p:[0,-.2,0],w:.018});const n=new T.Group();n.position.y=-.4;h.add(n);add(n,Cy(.06,.05,.34,8),'#3b4a86',{p:[0,-.16,0],w:.018});add(n,Bx(.25,.09,.12),'#ffffff',{p:[.06,-.33,0],w:.015});return{h,n}});
 const A=[-1,1].map(q=>{const h=new T.Group();h.position.set(0,1.28,q*.21*fat);b.add(h);add(h,Cy(.055,.05,.32,8),'#f4f0ff',{p:[0,-.15,0],w:.016});add(h,Bx(.12,.06,.12),'#17142b',{p:[0,-.13,0]});const n=new T.Group();n.position.y=-.3;h.add(n);add(n,Cy(.05,.045,.28,8),'#17142b',{p:[0,-.12,0],w:.016});add(n,Sp(.06,4),'#17142b',{p:[0,-.28,0]});return{h,n}});
 return{g,b,L,A}}
export function bag(){const g=new T.Group();add(g,Sp(.42),'#c9a26a',{p:[0,.36,0],s:[1.15,.85,.95],w:.03});add(g,Cy(.1,.17,.2,10),'#c9a26a',{p:[0,.76,0],w:.025});add(g,Cy(.12,.12,.05,10),'#6b4634',{p:[0,.72,0]});pic(g,.62,.34,tex(200,110,(c)=>{c.font='70px Archivo';c.fillStyle='#2b1a10';c.textAlign='center';c.textBaseline='middle';c.fillText('SWAG',100,58,190)}),{p:[0,.4,.42]});add(g,new T.PlaneGeometry(.24,.12),'#8fe08a',{flat:1,p:[.1,.92,.06],r:[0,0,.5]});add(g,new T.PlaneGeometry(.24,.12),'#7ccf78',{flat:1,p:[-.1,.9,.05],r:[0,0,-.4]});return g}

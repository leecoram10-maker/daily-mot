// Silverback Steve in low-poly 3D. Same pose interface as the Guy rig (videos/di-insurance/src/rig.js), so he drops into the gym scenes.
// Everything you might want to change about him is in LOOK.
import * as T from 'three';
export const LOOK={
 // colours
 fur:'#3b3d49',furD:'#292b35',silver:'#b4bac6',skin:'#7d808d',skinD:'#5f626f',muzzle:'#8f929e',eye:'#8a4d1c',vest:'#f7c325',gold:'#ffc22e',goldD:'#d9920f',shorts:'#17181e',trim:'#f7c325',
 // build (metres)
 torso:.84,sh:.47,arm:.42,fore:.41,leg:.33,shin:.33,bulk:1,armSize:1.13,legSize:1,belly:1,chest:1,
 // head
 head:1.06,brow:1,nose:1,muzzleSize:1.04,ear:1,eyeSize:1.3,
 // extras
 hand:1.5,foot:1.12,chain:1.15};
export const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z);
const lerp=(a,b,u)=>a+(b-a)*u,clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),PI=Math.PI,Y=V(0,1,0);
const bump=(x,c,w)=>Math.exp(-(((x-c)/w)**2));
/* smooth curve through [x,y] keys */
const key=(ks)=>(x)=>{if(x<=ks[0][0])return ks[0][1];for(let i=1;i<ks.length;i++)if(x<=ks[i][0]){const[a,p]=ks[i-1],[b,q]=ks[i],u=(x-a)/(b-a),m=j=>{const l=ks[Math.max(0,j-1)],r=ks[Math.min(ks.length-1,j+1)];return(r[1]-l[1])/(r[0]-l[0])};const h=b-a,u2=u*u,u3=u2*u;return(2*u3-3*u2+1)*p+(u3-2*u2+u)*h*m(i-1)+(3*u2-2*u3)*q+(u3-u2)*h*m(i)}return ks.at(-1)[1]};
const M=(c,o={})=>new T.MeshLambertMaterial({color:c,flatShading:true,side:T.DoubleSide,...o});
const mk=(g,m,p=[0,0,0],r=[0,0,0],s=[1,1,1])=>{const o=new T.Mesh(g,m);o.position.set(...p);o.rotation.set(...r);o.scale.set(...s);o.castShadow=o.receiveShadow=true;return o};
const ico=(r,m,p,s,d=1,rot)=>mk(new T.IcosahedronGeometry(r,d),m,p,rot,s);
const geo=(pts,idx)=>{const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pts.flatMap(p=>[p.x,p.y,p.z]),3));g.setIndex(idx);g.computeVertexNormals();return g};
/* surface S(a,y): a is the angle round the body, 0 at the front. loft = the whole thing, patch = a piece of it lifted off the surface */
const loft=(S,ys,n,m)=>{const pts=[],idx=[];ys.forEach(y=>{for(let k=0;k<n;k++)pts.push(S(k/n*2*PI,y))});for(let i=0;i<ys.length-1;i++)for(let k=0;k<n;k++){const a=i*n+k,b=i*n+(k+1)%n;idx.push(a,b,b+n,a,b+n,a+n)}
 for(const e of[0,ys.length-1]){const c=pts.slice(e*n,e*n+n).reduce((q,p)=>q.add(p),V()).divideScalar(n);pts.push(c);for(let k=0;k<n;k++)idx.push(pts.length-1,e*n+k,e*n+(k+1)%n)}return mk(geo(pts,idx),m)};
const normal=(S,a,y)=>{const e=.01,p=S(a+e,y).sub(S(a-e,y)),q=S(a,y+e).sub(S(a,y-e));return p.cross(q).normalize()};
const patch=(S,ys,L,R,cols,pad,m)=>{const pts=[],idx=[],r=ys.length,c=cols+1,put=(l)=>ys.forEach(y=>{const a=L(y),b=R(y);for(let k=0;k<c;k++){const u=lerp(a,b,k/cols),p=S(u,y);pts.push(p.addScaledVector(normal(S,u,y),l))}});put(pad);put(-.012);
 const q=(a,b,d,e)=>idx.push(a,b,d,a,d,e),o=r*c;for(let i=0;i<r-1;i++){for(let k=0;k<cols;k++){const a=i*c+k;q(a,a+1,a+1+c,a+c)}for(const k of[0,cols]){const a=i*c+k;q(a,a+c,a+c+o,a+o)}}
 for(const i of[0,r-1])for(let k=0;k<cols;k++){const a=i*c+k;q(a,a+1,a+1+o,a+o)}return mk(geo(pts,idx),m)};
const range=(a,b,n)=>[...Array(n+1)].map((_,i)=>lerp(a,b,i/n));
function seg(o,a,b){const d=b.clone().sub(a),l=Math.max(d.length(),1e-4);o.position.copy(a);o.quaternion.setFromUnitVectors(Y,d.divideScalar(l));o.scale.y=l}
function ik(a,t,l1,l2,pole){const d=t.clone().sub(a),L=clamp(d.length(),Math.abs(l1-l2)+.02,(l1+l2)*.998);d.normalize();const end=a.clone().addScaledVector(d,L),x=(l1*l1-l2*l2+L*L)/(2*L),h=Math.sqrt(Math.max(0,l1*l1-x*x));const p=pole.clone().addScaledVector(d,-pole.dot(d));if(p.lengthSq()<1e-6)p.set(0,0,1).addScaledVector(d,-d.z);p.normalize();return[a.clone().addScaledVector(d,x).addScaledVector(p,h),end]}

export class Steve{
 constructor(sc,look={}){
  const o=this.o={...LOOK,...look},B=o.bulk;this.root=new T.Group();sc.add(this.root);const add=m=>{this.root.add(m);return m};
  const C=this.mats={};for(const k of['fur','furD','silver','skin','skinD','muzzle','vest','gold','goldD','shorts','trim'])C[k]=M(o[k]);C.ink=new T.MeshBasicMaterial({color:'#14151b',side:2});C.nail=M('#3a3c46');
  C.gold.emissive.set('#5a3a00');C.goldD.emissive.set('#3a2200');
  // ---- torso: y runs from the hips (0) to the base of the neck
  const H=o.torso,wd=key([[-.14,.17],[-.05,.27],[.1,.315],[.3,.34],[.5,.42],[.66,.445],[.77,.36],[.84,.22],[.9,.16]]),fr=key([[-.14,.13],[-.05,.21],[.1,.275],[.3,.285],[.5,.285],[.66,.25],[.77,.18],[.84,.14],[.9,.12]]),bk=key([[-.14,.14],[-.05,.21],[.1,.22],[.3,.25],[.5,.31],[.66,.33],[.77,.28],[.84,.19],[.9,.13]]);
  const S=this.S=(a,y)=>{const k=y/H*.84,s=Math.sin(a),c=Math.cos(a),e=.86,w=wd(k)*B,sg=(v,p)=>Math.sign(v)*Math.abs(v)**p;let z=(c>0?fr(k)*lerp(1,o.belly,bump(k,.14,.2)):bk(k))*B*sg(c,e),x=w*sg(s,e);
   if(c>0){const aa=Math.abs(Math.atan2(s,c));z+=o.chest*(.085*bump(aa,.55,.40)*bump(k,.58,.12)-.05*bump(aa,0,.13)*bump(k,.57,.15))}else{const aa=PI-Math.abs(Math.atan2(s,c));z-=.035*bump(aa,.6,.4)*bump(k,.58,.2)-.03*bump(aa,0,.16)*bump(k,.5,.3)}
   return V(x,y,z)};
  const t=this.torso=add(new T.Group()),h=v=>v*H/.84;
  t.add(loft(S,range(h(-.13),h(.9),15),24,C.fur));
  // bare chest
  t.add(patch(S,range(h(.16),h(.82),14),y=>-key([[.16,.5],[.35,1.0],[.6,1.12],[.72,1.0],[.82,.9]])(y/H*.84),y=>key([[.16,.5],[.35,1.0],[.6,1.12],[.72,1.0],[.82,.9]])(y/H*.84),16,.006,C.skin));
  // silver back: a saddle with a ragged hem, built in strips
  for(let i=-7;i<7;i++){const a0=PI+i*.235,a1=a0+.235,m=(i+.5),ragged=(i&1?.0:.075),lo=.16+.010*m*m*.55+ragged;t.add(patch(S,range(h(lo),h(.88),6),y=>{const u=clamp((y/H*.84-lo)/.09);return lerp((a0+a1)/2-.01,a0,u)},y=>{const u=clamp((y/H*.84-lo)/.09);return lerp((a0+a1)/2+.01,a1,u)},2,.016,C.silver))}
  // stringer vest: full band below the arms, two thin straps in front, racer back
  const vp=.03,ys=(a,b,n)=>range(h(a),h(b),n),q=f=>y=>f(y/H*.84);
  const ou=key([[.28,PI/2],[.4,1.16],[.52,.90],[.66,.80],[.76,.84],[.85,.98]]),nk=key([[.40,0.0],[.43,.16],[.5,.33],[.62,.46],[.74,.56],[.85,.66]]);
  t.add(patch(S,ys(-.03,.4,6),q(k=>-ou(k)),q(ou),12,vp,C.vest));
  for(const s of[1,-1])t.add(patch(S,ys(.4,.85,8),q(k=>s*nk(k)),q(k=>s*ou(k)),4,vp,C.vest));
  const rb=key([[.28,PI/2],[.34,1.0],[.43,.36],[.52,.17],[.62,.16]]);
  t.add(patch(S,ys(-.03,.62,11),q(k=>PI-rb(k)),q(k=>PI+rb(k)),12,vp,C.vest));
  const sa=key([[.62,0],[.7,.1],[.78,.55],[.85,1.3]]),sb=key([[.62,.16],[.7,.3],[.78,.86],[.85,1.75]]);
  for(const s of[1,-1])t.add(patch(S,ys(.62,.85,6),q(k=>PI+s*sa(k)),q(k=>PI+s*sb(k)),3,vp,C.vest));
  // shorts + waistband
  t.add(patch(S,ys(-.135,.0,4),()=>-PI,()=>PI,24,.045,C.shorts));
  // gold chain: links laid along the chest, every other one turned on its side
  this.chain=new T.Group();t.add(this.chain);if(o.chain){const at=u=>{const x=.2*u,y=h(.825-.30*(1-Math.abs(u)**2.2));let a=0,b=PI/2;for(let i=0;i<30;i++){const c=(a+b)/2;if(S(c,y).x<Math.abs(x))a=c;else b=c}const g=(u<0?-1:1)*a;return S(g,y).addScaledVector(normal(S,g,y),.05+.02*o.chain)},pt=[];let last,acc=0;for(let i=0;i<=1200;i++){const p=at(lerp(-1.04,1.04,i/1200));if(last)acc+=p.distanceTo(last);pt.push([p,acc]);last=p}
   const pitch=.05*o.chain,n=Math.round(acc/pitch);for(let i=0;i<=n;i++){const k=clamp(pt.findIndex(p=>p[1]>=acc*i/n-1e-4),1,1199),l=mk(new T.TorusGeometry(.026*o.chain,.0095*o.chain,6,10),i%2?C.gold:C.goldD,pt[k][0].toArray());const d=pt[k+1][0].clone().sub(pt[k-1][0]).normalize(),f=V(pt[k][0].x*.9,.1,1);f.addScaledVector(d,-f.dot(d)).normalize();const u=f.clone().cross(d);l.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(d,u.negate(),f.negate()));l.rotateX(i%2?.35:-.9);l.scale.set(1.35,.85,1);this.chain.add(l)}}
  // ---- limbs: unit-length shapes stretched between joints
  const limb=(ks,n,m,sz)=>{const f=key(ks);return mk(new T.LatheGeometry(range(0,1,8).map(y=>new T.Vector2(f(y)*sz,y)),n),m)},A=o.armSize,G=o.legSize;
  const cap=()=>{const g=new T.Group(),R=.172*A,n=20,pts=[V(0,R*1.02,0)],idx=[];const rows=[.45,.85,1.15];rows.forEach((th,i)=>{for(let k=0;k<n;k++){const u=k/n*2*PI,e=i===2?th+(k%2?[.42,.28,.5,.34,.24][(k>>1)%5]:-.06):th,r=R*(i===2&&k%2?1.05:1.02);pts.push(V(Math.sin(e)*Math.sin(u)*r,Math.cos(e)*r,Math.sin(e)*Math.cos(u)*r))}});for(let k=0;k<n;k++)idx.push(0,1+k,1+(k+1)%n);for(let i=0;i<2;i++)for(let k=0;k<n;k++){const a=1+i*n+k,b=1+i*n+(k+1)%n;idx.push(a,b,b+n,a,b+n,a+n)}g.add(mk(geo(pts,idx),C.silver));return g};
  this.arms=[1,-1].map(s=>{const a={s,sh:add(ico(.165*A,C.fur,[0,0,0],[1,1,1],2)),cap:add(cap()),up:add(limb([[0,.098],[.3,.135],[.55,.145],[.85,.135],[1,.12]],9,C.fur,A)),el:add(ico(.1*A,C.fur)),fo:add(limb([[0,.078],[.15,.088],[.45,.122],[.75,.138],[1,.098]],9,C.fur,A)),cf:add(limb([[0,.07],[1,.082]],9,C.skinD,A)),ha:add(this.hand(s))};
   a.tuft=[0,1,2].map(i=>{const c=mk(new T.ConeGeometry(.045*A,.15*A,4),C.furD);c.geometry.translate(0,.05*A,0);return add(c)});return a});
  this.legs=[1,-1].map(s=>({s,hp:add(ico(.16*G,C.shorts,[0,0,0],[1,1,1],2)),th:add(limb([[0,.108],[.35,.15],[.7,.168],[1,.155]],9,C.fur,G)),sho:add(limb([[0,.186],[.5,.19],[1,.175]],10,C.shorts,G)),tr:add(limb([[0,.19],[1,.19]],10,C.trim,G)),kn:add(ico(.112*G,C.fur)),sn:add(limb([[0,.082],[.3,.1],[.65,.128],[1,.105]],9,C.fur,G)),ft:add(this.foot(s))}));
  // ---- head: y=0 is just under the eyes
  const hd=this.head=add(new T.Group());hd.scale.setScalar(o.head);
  const hw=key([[-.27,.08],[-.22,.15],[-.15,.2],[-.05,.232],[.05,.23],[.15,.212],[.23,.182],[.3,.135],[.35,.075],[.375,.015]]),hf=key([[-.27,.07],[-.2,.14],[-.1,.19],[.0,.205],[.08,.215],[.16,.19],[.25,.14],[.32,.085],[.375,.01]]),hb=key([[-.27,.1],[-.15,.2],[0,.225],[.15,.24],[.25,.215],[.32,.15],[.375,.02]]);
  const HS=this.HS=(a,y)=>V(hw(y)*Math.sin(a),y,(Math.cos(a)>0?hf(y):hb(y))*Math.cos(a));
  hd.add(loft(HS,range(-.27,.375,13),20,C.fur));
  // grey face, dipping in the middle of the forehead
  for(const s of[1,-1]){const top=.175,e=key([[-.2,.9],[-.05,1.0],[.06,1.0],[.12,.86],[top,.50]]),i=key([[.11,0],[.13,.06],[top,.34]]);if(s>0)hd.add(patch(HS,range(-.2,.11,7),y=>-e(y),e,12,.012,C.skin));hd.add(patch(HS,range(.11,top,4),y=>s*i(y),y=>s*e(y),6,.012,C.skin))}
  // silver sideburns with ragged edges
  for(const s of[1,-1]){const fr2=key([[-.235,.95],[-.16,1.0],[.0,1.12],[.045,1.18]]),bb=[1.05,1.55,1.3,1.85,1.5,2.05,1.72,1.86],ry=[-.235,-.165,-.155,-.09,-.08,-.015,-.005,.045];hd.add(patch(HS,ry,y=>s*fr2(y),y=>s*bb[ry.indexOf(y)],3,.034,C.silver));
   for(let i=0;i<4;i++)hd.add(mk(new T.ConeGeometry(.05,.13,4),C.silver,[s*(.252-.009*i*i),-.035-.062*i,.02+.012*i],[0,0,s*(PI+.42)],[.8,1,1.6]))}
  // ears
  for(const s of[1,-1]){const e=new T.Group();e.position.set(s*.25,.03,-.05);e.rotation.y=s*.5;e.scale.setScalar(o.ear);e.add(ico(.066,C.skinD,[s*.018,0,0],[1,1.15,.42],2),ico(.044,C.skin,[s*.02,0,.02],[1,1.15,.35],2));hd.add(e)}
  // muzzle
  const mz=this.mz=new T.Group();mz.position.set(0,-.137,.13);hd.add(mz);const ms=o.muzzleSize,MX=.168*ms,MY=.112*ms,MZ=.17*ms;this.MS=(x,y)=>{const k=1-(x/MX)**2-(y/MY)**2;return V(x,y,MZ*Math.sqrt(Math.max(.0,k))*(1-.12*clamp(y/MY,0,1)))};
  {const g=new T.IcosahedronGeometry(1,3);const p=g.attributes.position;for(let i=0;i<p.count;i++){const y=p.getY(i);p.setXYZ(i,p.getX(i)*MX,y*MY,p.getZ(i)*MZ*(1-.12*clamp(y,0,1)))}g.computeVertexNormals();mz.add(mk(g,C.muzzle))}
  // whisker dots
  for(const s of[1,-1])for(const[x,y]of[[.1,.018],[.118,.0],[.096,-.006]]){const p=this.MS(s*x*ms,y*ms);const d=mk(new T.SphereGeometry(.0052,6,4),C.skinD,p.toArray());d.castShadow=false;mz.add(d)}
  // nose
  const ns=this.nose=new T.Group();ns.position.set(0,-.052,.262);ns.scale.setScalar(o.nose);hd.add(ns);ns.add(ico(.046,C.skinD,[0,.022,.0],[.95,1.0,.95],2),ico(.045,C.skinD,[.044,-.004,-.004],[1.05,.82,.85],2),ico(.045,C.skinD,[-.044,-.004,-.004],[1.05,.82,.85],2));for(const s of[1,-1]){const n=mk(new T.SphereGeometry(.0185,10,8),C.ink,[s*.04,-.006,.028],[.1,s*.35,s*.25],[1.1,.74,.5]);n.castShadow=false;ns.add(n)}
  // eyes: white, iris, pupil, heavy top lid, bag underneath
  const irM=new T.MeshBasicMaterial({color:o.eye}),wh=M('#fbfaf4',{emissive:'#6b6a66',flatShading:false}),wt=new T.MeshBasicMaterial({color:'#fff'});
  this.eyes=[1,-1].map(s=>{const g=new T.Group();g.position.set(s*.088,.03,.184);g.rotation.y=s*.28;g.scale.setScalar(o.eyeSize);hd.add(g);const R=.05;
   const ball=mk(new T.SphereGeometry(R,20,14),wh,[0,0,0],[0,0,0],[1.08,.72,.6]);ball.castShadow=false;g.add(ball);const ir=new T.Group();g.add(ir);const disc=(r,m,z)=>{const d=mk(new T.CircleGeometry(r,18),m,[0,0,z]);d.castShadow=d.receiveShadow=false;ir.add(d);return d};disc(.0215,irM,.0015);const pu=disc(.0125,C.ink,.0025);const gl=disc(.0052,wt,.0035);gl.position.x=-.008;gl.position.y=.006;
   const half=()=>new T.SphereGeometry(R*1.07,18,8,0,2*PI,0,PI/2),lid=new T.Group();lid.scale.set(1.1,.75,.68);const l=mk(half(),C.skinD);l.castShadow=false;lid.add(l);const rim=mk(new T.TorusGeometry(R*1.07,.0045,5,24,PI),C.ink,[0,0,0],[PI/2,0,0]);rim.castShadow=false;lid.add(rim);g.add(lid);
   const low=new T.Group();low.scale.set(1.1,.75,.66);const lw=mk(half(),C.skin);lw.castShadow=false;low.add(lw);const r2=rim.clone();low.add(r2);low.rotation.x=PI;g.add(low);
   return{g,ir,pu,lid,low}});
  // brows: two fat slabs
  this.brows=[1,-1].map(s=>{const b=new T.Group(),n=7,pts=[],idx=[],W=.19;for(let i=0;i<=n;i++){const u=i/n,x=lerp(-.004,W,u),arch=.026*Math.sin(PI*Math.min(1,u*1.05))-.018*u*u,th=.044*(.72+.5*Math.sin(PI*(.12+.72*u))),z=-.62*Math.max(0,x-.03)**1.45*1.6;for(const[yy,zz]of[[th,-.02],[th*.75,.032],[-th*.5,.04],[-th,.0],[-th,-.05],[th,-.06]])pts.push(V(s*x,arch+yy,z+zz))}for(let i=0;i<n;i++)for(let k=0;k<6;k++){const a=i*6+k,c=i*6+(k+1)%6;idx.push(a,c,c+6,a,c+6,a+6)}for(const i of[0,n])for(let k=1;k<5;k++)idx.push(i*6,i*6+k,i*6+k+1);
   b.add(mk(geo(pts,idx),C.furD));b.scale.setScalar(o.brow);hd.add(b);return b});
  // mouth: a strip that follows the muzzle and is rebuilt each frame
  const strip=(m)=>{const g=new T.BufferGeometry(),N=16;g.setAttribute('position',new T.Float32BufferAttribute(new Float32Array((N+1)*6),3));const ix=[];for(let i=0;i<N;i++)ix.push(i*2,i*2+1,i*2+3,i*2,i*2+3,i*2+2);g.setIndex(ix);const o=new T.Mesh(g,m);o.frustumCulled=false;mz.add(o);return o};
  this.mm=strip(C.ink);this.tongue=strip(new T.MeshBasicMaterial({color:'#a8434a',side:2}));this.teeth=strip(new T.MeshBasicMaterial({color:'#fbfaf4',side:2}));this.lip=strip(C.skinD);
  this.reset()}
 hand(s){const o=this.o,C=this.mats,g=new T.Group();g.add(ico(.072,C.skinD,[0,.055,0],[1.02,1.1,.62],1));g.f=[];
  for(let i=0;i<4;i++){const a=new T.Group();a.position.set(lerp(-.05,.05,i/3),.112-.006*Math.abs(i-1.5),0);const l=[.062,.072,.07,.056][i];a.add(mk(new T.CylinderGeometry(.0175,.0195,l,6),C.skinD,[0,l/2,0]));const b=new T.Group();b.position.y=l;b.add(ico(.0185,C.skinD),mk(new T.CylinderGeometry(.0135,.0175,l*.8,6),C.skinD,[0,l*.4,0]),mk(new T.BoxGeometry(.016,.018,.006),C.nail,[0,l*.72,-.0135]));a.add(b);g.add(a);g.f.push([a,b])}
  const th=new T.Group();th.position.set(s*.058,.045,.012);th.add(mk(new T.CylinderGeometry(.0175,.022,.085,6),C.skinD,[0,.04,0]));th.rotation.set(.35,0,-s*.75);g.add(th);g.th=th;g.scale.setScalar(o.hand);return g}
 foot(s){const o=this.o,C=this.mats,g=new T.Group();g.add(mk(new T.CylinderGeometry(.078,.1,.1,8),C.skinD,[0,.055,0],[0,0,0],[1,1,1.05]),mk(new T.BoxGeometry(.165,.07,.2),C.skinD,[0,.035,.1]),mk(new T.CylinderGeometry(.08,.115,.05,4),C.skinD,[0,.08,.085],[.28,PI/4,0],[1,1,1.25]));
  for(let i=0;i<4;i++){const x=s*(-.045+.04*i),l=.07-.008*i;g.add(mk(new T.BoxGeometry(.035,.045,l),C.skinD,[x+s*.012,.024,.2+l/2-.01*i]),mk(new T.BoxGeometry(.022,.006,.02),C.nail,[x+s*.012,.048,.2+l-.014-.01*i]))}
  g.add(mk(new T.BoxGeometry(.045,.05,.1),C.skinD,[-s*.095,.027,.15],[0,-s*.35,0]));g.scale.setScalar(o.foot);return g}
 reset(){this.root.visible=false}
 get standY(){return this.o.leg+this.o.shin+.1}
 set(p){
  const o=this.o;this.root.visible=true;p={pos:[0,this.standY,0],yaw:0,pitch:0,roll:0,head:[0,0,0],look:[0,0],lid:[.36,.56],brow:[0,0],raise:[.9,0],m:{w:.2,h:0,c:-1},t:0,...p};
  const q=new T.Quaternion().setFromEuler(new T.Euler(p.pitch,p.yaw,p.roll,'YXZ')),hip=V(...p.pos),yq=new T.Quaternion().setFromAxisAngle(Y,p.yaw),B=a=>V(...a).applyQuaternion(q).add(hip),D=a=>V(...a).applyQuaternion(q);
  this.torso.position.copy(hip);this.torso.quaternion.copy(q);const br=p.breath?1+.012*Math.sin(p.t*p.breath):1;this.torso.scale.set(br,1,br);
  const hq=q.clone().multiply(new T.Quaternion().setFromEuler(new T.Euler(...p.head,'YXZ'))),hc=B([0,o.torso+.02,.1]).add(V(0,.2*o.head,.03).applyQuaternion(hq));
  this.head.position.copy(hc);this.head.quaternion.copy(hq);this.headC=hc.clone();
  const W=h=>h.w?V(...h.w):h.b?B(h.b):h.h?V(...h.h).multiplyScalar(o.head).applyQuaternion(hq).add(hc):null;this.wrist=[];
  this.arms.forEach((a,i)=>{const s=a.s,k=i?p.hR:p.hL,sh=B([s*o.sh*o.bulk,o.torso*.79+(p.shrug||0),-.01]),t=k?W(k):B([s*(o.sh+.17),o.torso*.79-(o.arm+o.fore)*.955,.07]),pole=k&&k.pole?D(k.pole):D([s*.7,-.3,-.6]),[e,w]=ik(sh,t,o.arm,o.fore,pole);
   a.sh.position.copy(sh);a.cap.position.copy(sh);const ud=sh.clone().sub(e).normalize();a.sh.quaternion.setFromUnitVectors(Y,ud);a.cap.quaternion.copy(q).multiply(new T.Quaternion().setFromEuler(new T.Euler(0,0,-s*.55))).slerp(a.sh.quaternion,.35);
   seg(a.up,e,sh);a.el.position.copy(e);seg(a.fo,w,e);seg(a.cf,w.clone().lerp(e,-.04),w.clone().lerp(e,.1));
   const fd=w.clone().sub(e).normalize(),out=e.clone().sub(sh.clone().lerp(w,.5));if(out.lengthSq()<1e-5)out.copy(D([0,0,-1]));out.addScaledVector(fd,-out.dot(fd)).normalize();a.tuft.forEach((c,j)=>{c.position.copy(e).addScaledVector(fd,.035+.075*j).addScaledVector(out,.085*o.armSize);c.quaternion.setFromUnitVectors(Y,out.clone().multiplyScalar(.5).addScaledVector(fd,.85).normalize())});
   a.ha.position.copy(w);const dir=k&&k.dir?V(...k.dir).normalize():fd,z=k&&k.face?V(...k.face):D([-s*.75,0,-.66]);z.addScaledVector(dir,-z.dot(dir)).normalize();a.ha.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(dir.clone().cross(z),dir,z));
   const cu=k&&k.curl!=null?k.curl:.42;a.ha.f.forEach(([m,n],j)=>{m.rotation.x=cu*(1.45+.05*j);n.rotation.x=cu*1.9});a.ha.th.rotation.x=.35+cu*.7;this.wrist[i]=w.clone().addScaledVector(dir,.1*o.hand)});
  this.legs.forEach((l,i)=>{const s=l.s,k=i?p.fR:p.fL,hj=B([s*.165*o.bulk,-.045,0]),fw=k?V(...(k.w||k)):V(s*.25,0,.02).applyQuaternion(yq).add(V(hip.x,0,hip.z)),fy=(k&&k.yaw!=null?k.yaw:p.yaw)+s*.3,an=fw.clone().add(V(0,.1*o.foot,0)),[e,w]=ik(hj,an,o.leg,o.shin,k&&k.pole?V(...k.pole):V(s*.45,.1,1).applyQuaternion(yq));
   l.hp.position.copy(hj);seg(l.th,e,hj);seg(l.sho,hj.clone().lerp(e,.72),hj);seg(l.tr,hj.clone().lerp(e,.74),hj.clone().lerp(e,.64));l.kn.position.copy(e);seg(l.sn,w,e);l.ft.position.copy(w).add(V(0,-.1*o.foot,0));l.ft.rotation.set(k&&k.pitch||0,fy,0,'YXZ')});
  // face. lid: 0 open, 1 shut (one number or [left,right]). brow:[height, anger]. raise: extra height per brow
  const two=v=>Array.isArray(v)?v:[v,v],lid=two(p.lid),ra=two(p.raise);
  this.eyes.forEach((e,i)=>{const L=clamp(lid[i]);e.lid.rotation.x=lerp(-.95,.72,L);e.low.rotation.x=PI+lerp(.72,.0,clamp((L-.75)*4))*1;const lx=clamp(p.look[0],-1,1)*.024,ly=clamp(p.look[1],-1,1)*.014,R=.05;const k=1-(lx/(R*1.08))**2-(ly/(R*.72))**2;e.ir.position.set(lx,ly,R*.6*Math.sqrt(Math.max(.1,k))+.0022);e.ir.rotation.set(-ly*12,lx*14,0);e.pu.scale.setScalar(p.pupil||1)});
  this.brows.forEach((b,i)=>{const s=i?-1:1;b.position.set(s*.012,.098+.022*p.brow[0]+.034*ra[i],.226);b.rotation.z=s*(.10+.3*p.brow[1]-.12*ra[i])});
  const m=p.m,w=m.w*o.muzzleSize,hh=m.h||0,cy=-.03*o.muzzleSize-(.0),top=x=>cy+(m.c||0)*.034*(x*x-.25)*1.0+hh*.35*(1-x*x),fill=(ob,a,b,wd,lift)=>{const P=ob.geometry.attributes.position;for(let i=0;i<=16;i++){const x=lerp(-1,1,i/16),X=x*wd/2;[a(x),b(x)].forEach((y,j)=>{const v=this.MS(X,y);P.setXYZ(i*2+j,v.x*1.004,v.y,v.z+lift)})}P.needsUpdate=true};
  const th=.0058,round=x=>Math.sqrt(Math.max(0,1-x**4)),low=x=>top(x)-hh*(1-x*x)**.6;
  fill(this.mm,x=>top(x)+th*round(x),x=>low(x)-th*round(x),w,.006);const open=hh>.022;this.teeth.visible=open&&m.t!==false;this.tongue.visible=open;if(open){fill(this.teeth,top,x=>Math.max(low(x),top(x)-Math.min(.017,hh*.35)),w*.84,.0085);fill(this.tongue,x=>Math.min(top(x),low(x)+hh*.34*(1-x*x)),low,w*.6,.0075)}
  fill(this.lip,x=>low(x)-.026+.006*x*x,x=>low(x)-.026+.006*x*x-.006*round(x),w*.42,.004);
 }}

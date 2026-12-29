// Low-poly character rig. Every joint is placed in world space each frame, limbs solved with 2-bone IK.
import * as T from 'three';
export const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z);
export const lerp=(a,b,u)=>a+(b-a)*u, clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const ss=(a,b,x)=>{const u=clamp((x-a)/(b-a));return u*u*(3-2*u)};
export const back=(a,b,x)=>{const u=clamp((x-a)/(b-a));const c=1.9;return 1+(c+1)*Math.pow(u-1,3)+c*Math.pow(u-1,2)};
const cache={};
export const mat=(c,o={})=>{const k=c+JSON.stringify(o);return cache[k]??=new T.MeshLambertMaterial({color:c,flatShading:true,...o})};
export const glow=(c)=>cache['g'+c]??=new T.MeshBasicMaterial({color:c});
export function mesh(g,m,p=[0,0,0],r=[0,0,0],s=[1,1,1]){const o=new T.Mesh(g,typeof m==='string'?mat(m):m);o.position.set(...p);o.rotation.set(...r);o.scale.set(...s);o.castShadow=o.receiveShadow=true;return o}
export const box=(w,h,d,m,p,r)=>mesh(new T.BoxGeometry(w,h,d),m,p,r);
export const cyl=(a,b,h,m,p,r,n=8)=>mesh(new T.CylinderGeometry(a,b,h,n),m,p,r);
export const ico=(r,m,p,s,d=1)=>mesh(new T.IcosahedronGeometry(r,d),m,p,[0,0,0],s);
const Y=V(0,1,0);
export function seg(o,a,b){const d=b.clone().sub(a),l=Math.max(d.length(),1e-4);o.position.copy(a).addScaledVector(d,.5);o.quaternion.setFromUnitVectors(Y,d.divideScalar(l));o.scale.y=l}
function ik(a,t,l1,l2,pole){let d=t.clone().sub(a);let L=clamp(d.length(),Math.abs(l1-l2)+.02,(l1+l2)*.998);d.normalize();const end=a.clone().addScaledVector(d,L);
 const x=(l1*l1-l2*l2+L*L)/(2*L),h=Math.sqrt(Math.max(0,l1*l1-x*x));let p=pole.clone().addScaledVector(d,-pole.dot(d));if(p.lengthSq()<1e-6)p=V(0,0,1).addScaledVector(d,-d.z);p.normalize();
 return[a.clone().addScaledVector(d,x).addScaledVector(p,h),end]}

export class Guy{
 constructor(sc,o){
  this.o=o={skin:'#e8b48c',shirt:'#2aa7a0',shorts:'#2b3040',shoes:'#f2f2f2',hair:'#4a2f22',sh:.2,torso:.56,arm:.3,fore:.29,leg:.44,shin:.44,r:1,head:1,vest:false,style:'short',nose:'#d99a72',...o};
  this.root=new T.Group();sc.add(this.root);this.skinM=new T.MeshLambertMaterial({color:o.skin,flatShading:true});this.base=new T.Color(o.skin);this.headM=new T.MeshLambertMaterial({color:o.skin,flatShading:true});this.noseM=new T.MeshLambertMaterial({color:o.nose,flatShading:true});this.nbase=new T.Color(o.nose);
  const S=this.skinM,R=o.r,add=(m)=>{this.root.add(m);return m};
  // torso (hip-origin)
  this.torso=add(new T.Group());const tw=o.sh;
  const chest=mesh(new T.CylinderGeometry(1.06,.8,1,8,1),o.shirt,[0,o.torso*.52,0],[0,Math.PI/8,0],[tw*1.02,o.torso*.98,.135*R]);this.torso.add(chest);
  this.torso.add(mesh(new T.CylinderGeometry(1.04,1.09,1,8),o.shorts,[0,-.02,0],[0,Math.PI/8,0],[tw*.8,.17,.13*R]));
  this.pecs=[1,-1].map(s=>{const p=box(1,1,1,o.shirt,[s*tw*.195,o.torso*.77,.12*R],[-.1,0,0]);this.torso.add(p);return p});
  if(o.vest){this.torso.add(mesh(new T.CylinderGeometry(.55,1,1,8),S,[0,o.torso*1.0,0],[0,Math.PI/8,0],[tw*.9,.07,.12*R]))}
  else this.torso.add(mesh(new T.CylinderGeometry(.5,1.03,1,8),o.shirt,[0,o.torso*1.03,0],[0,Math.PI/8,0],[tw*1.0,.08,.13*R]));
  if(o.logo)this.torso.add(box(.12,.05,.02,o.logo,[0,o.torso*.62,.135*R]));
  // limbs
  const c=(a,b,m)=>add(mesh(new T.CylinderGeometry(a,b,1,6),m));const AM=o.long?mat(o.shirt):S,LM=o.pants?mat(o.pants):S;const slv=o.vest?S:o.shirt;
  this.arms=[1,-1].map(()=>({sh:add(ico(.072*R,slv,[0,0,0],[1.1,1.1,1.1])),up:c(.05*R,.062*R,AM),sl:o.vest?null:c(.07*R,.074*R,o.shirt),el:add(ico(.05*R,AM)),fo:c(o.long?.046*R:.036*R,.052*R,AM),ha:add(this.hand(S,R))}));
  this.legs=[1,-1].map(()=>({th:c(.062*R,.088*R,LM),sho:c(.098*R,.1*R,o.shorts),kn:add(ico(.064*R,LM)),sn:c(o.pants?.06*R:.045*R,.062*R,LM),so:c(.05*R,.05*R,o.pants||'#ffffff'),ft:add(this.foot(o.shoes,R))}));
  this.neck=c(.06*R,.066*R,this.headM);
  // head
  const h=this.head=add(new T.Group());const H=this.hs=o.head;h.scale.setScalar(H);
  const HM=this.headM;const sk=mesh(new T.LatheGeometry([[0,-.085],[.085,-.08],[.118,-.045],[.142,.02],[.162,.1],[.172,.17],[.165,.24],[.13,.3],[0,.33]].map(a=>new T.Vector2(...a)),10),HM,[0,0,0],[0,Math.PI/10,0],[1.02,1,1]);h.add(sk);
  h.add(box(.035,.075,.05,HM,[.172,.11,0]),box(.035,.075,.05,HM,[-.172,.11,0]));
  this.nose=mesh(new T.ConeGeometry(.032,.085,5),this.noseM,[0,.088,.17],[.32,0,0]);h.add(this.nose);
  this.eyes=[1,-1].map(s=>{const g=new T.Group();g.position.set(s*.068,.15,.148);const e=new T.Group();e.scale.set(1,1,.55);const w=ico(.05,mat('#ffffff',{emissive:'#555555'}),[0,0,0],[1,1,1],2);const p=ico(.021,glow('#111111'),[0,0,.026],[1,1,.5],2);w.castShadow=p.castShadow=false;const lid=mesh(new T.SphereGeometry(.0535,12,5,0,Math.PI*2,0,Math.PI/2),new T.MeshLambertMaterial({color:o.skin,flatShading:true,side:2}));lid.castShadow=lid.receiveShadow=false;e.add(w,lid);g.add(e,p);h.add(g);return{g,w,p,lid}});
  this.brows=[1,-1].map(s=>{const b=box(.082,.02,.03,o.brow||o.hair,[s*.07,.23,.162]);h.add(b);return b});
  this.mouth=new T.Group();this.mouth.position.set(0,-.008,o.beard?.178:.13);this.mouth.rotation.x=.2;h.add(this.mouth);
  this.mm=box(1,1,.03,glow('#5d1512'));this.teeth=box(1,1,.012,glow('#ffffff'),[0,0,.012]);this.mc=[1,-1].map(()=>box(.034,.016,.03,glow('#5d1512')));this.mm.castShadow=false;this.mouth.add(this.mm,this.teeth,...this.mc);
  this.hair=new T.Group();h.add(this.hair);this.mkHair(o);
  // disguise
  this.hat=new T.Group();this.hat.add(cyl(.31,.32,.022,o.hat||'#5b4632',[0,0,0],[0,0,0],12),mesh(new T.CylinderGeometry(.155,.195,.17,9),o.hat||'#5b4632',[0,.09,0]),mesh(new T.CylinderGeometry(.198,.2,.045,9),'#1d1a1a',[0,.03,0]));this.hat.position.set(0,.235,-.005);this.hat.rotation.x=-.1;h.add(this.hat);
  const mk=(sc)=>{const g=new T.Group();for(const s of[1,-1]){g.add(mesh(new T.ConeGeometry(.036,.13,5),o.stache||'#2a1a12',[s*.05,-.004,0],[0,0,s*(-Math.PI/2-.28)],[1,1,.6]));g.add(mesh(new T.ConeGeometry(.018,.07,5),o.stache||'#2a1a12',[s*.106,.012,0],[0,0,s*(-.75)],[1,1,.6]))}g.scale.setScalar(sc);return g};
  this.stache=mk(o.stacheScale||1);h.add(this.stache);
  // sweat
  this.sweat=[...Array(7)].map(()=>{const d=mesh(new T.OctahedronGeometry(.018),glow('#9adcf7'),[0,0,0],[0,0,0],[.8,1.5,.8]);d.castShadow=false;h.add(d);return d});
  if(o.suit){const z=.128*R,tz=o.torso;this.torso.add((()=>{const s=new T.Shape();s.moveTo(-.075*R,0);s.lineTo(.075*R,0);s.lineTo(0,-.27);return mesh(new T.ExtrudeGeometry(s,{depth:.02,bevelEnabled:false}),'#ffffff',[0,tz*.985,z+.004],[-.06,0,0])})(),box(.038,.24,.02,o.suit,[0,tz*.74,z+.026]),box(.055,.04,.03,o.suit,[0,tz*.95,z+.02]),ico(.028,'#ffffff',[.1*R,tz*.8,z+.01]))}
  if(o.collar)this.torso.add(mesh(new T.CylinderGeometry(.088*R,.092*R,.05,10),'#ffffff',[0,o.torso*1.06,.005]));
  if(o.beard){const b=o.beard;h.add(mesh(new T.LatheGeometry([[.05,-.125],[.105,-.1],[.135,-.05],[.156,.02],[.168,.07]].map(a=>new T.Vector2(...a)),10,-1.95,3.9),mat(b,{side:2}),[0,-.012,0],[0,0,0],[1.04,1,1.0]));this.beard=1}
  this.tears=[...Array(8)].map(()=>{const d=mesh(new T.OctahedronGeometry(.017),glow('#7fd3f7'),[0,0,0],[0,0,0],[.8,1.7,.6]);d.castShadow=false;h.add(d);return d});
  this.cap=new T.Group();const cm=mat(o.cap||'#d8483e',{side:2});this.cap.add(mesh(new T.LatheGeometry([[.194,.225],[.192,.27],[.165,.335],[.1,.375],[0,.388]].map(a=>new T.Vector2(...a)),10),cm,[0,0,0],[0,Math.PI/10,0]),mesh(new T.CylinderGeometry(.15,.15,.018,12),cm,[0,.232,.155],[.1,0,0],[1,1,1.05]),ico(.018,cm,[0,.39,0]));h.add(this.cap);
  if(o.fin){this.fin=mesh(new T.ConeGeometry(.2,.46,4),'#93a9c0',[0,o.torso*.72,-.3],[-.95,0,0],[.22,1,1]);const g=new T.Group();g.add(this.fin);this.torso.add(g)}
  if(o.bun)this.hair.add(ico(.08,o.hair,[0,.32,-.1]));
  if(o.band)h.add(mesh(new T.CylinderGeometry(.186,.195,.05,10),o.band,[0,.272,0],[-.05,Math.PI/10,0],[1.03,1,1]));
  this.pods=box(.03,.06,.03,'#ffffff',[-.178,.08,.02]);this.pods2=box(.03,.06,.03,'#ffffff',[.178,.08,.02]);h.add(this.pods,this.pods2);
  this.reset()}
 hand(S,R){const g=new T.Group();g.add(ico(.05*R,S,[0,.035,0],[.85,1.15,.6]));const f=new T.Group();for(const s of[1,-1])f.add(mesh(new T.CylinderGeometry(.013*R,.016*R,.12,5),S,[s*.026,.125,0],[0,0,-s*.2]));g.add(f);const mt=box(.072*R,.075*R,.04*R,S,[0,.085*R,0]);g.add(mt);g.mitt=mt;const p=mesh(new T.CylinderGeometry(.013*R,.016*R,.12,5),S,[0,.13,0]);g.add(p);const th=mesh(new T.CylinderGeometry(.013*R,.016*R,.07,5),S,[.045,.05,.01],[0,0,-.9]);g.add(th);g.two=f;g.one=p;return g}
 foot(m,R){const g=new T.Group();g.add(box(.1*R,.075,.25*R,m,[0,.04,.055]));g.add(box(.104*R,.025,.255*R,'#d8d8d8',[0,.0125,.055]));return g}
 mkHair(o){const h=this.hair,m=o.hair;const cap=(fr=.262,sd=.17,bk=.03,pad=.013)=>{// shell that follows the head facets, with a clean stepped hairline
   const HP=[[-.08,.085],[-.045,.118],[.02,.142],[.1,.162],[.17,.172],[.24,.165],[.3,.13],[.33,.0]],rad=y=>{for(let i=1;i<HP.length;i++)if(y<=HP[i][0]){const u=(y-HP[i-1][0])/(HP[i][0]-HP[i-1][0]);return HP[i-1][1]+(HP[i][1]-HP[i-1][1])*u}return 0};
   const n=10,pos=[],R=(y)=>y>=.33?0:rad(y)+pad,Yy=y=>y>=.3?y+pad*1.4:y,P=(k,y)=>{const a=(k+.5)*2*Math.PI/n,r=R(y);return[Math.sin(a)*r*1.02,Yy(y),Math.cos(a)*r]},I=(k,y)=>{const a=(k+.5)*2*Math.PI/n,r=rad(y)*.97;return[Math.sin(a)*r*1.02,y,Math.cos(a)*r]};
   const quad=(a,b,c,d)=>pos.push(...a,...b,...c,...a,...c,...d);
   for(let k=0;k<n;k++){const mid=Math.abs((((k+1)*36+180)%360)-180),lo=mid<20?fr:mid<50?fr-.012:mid<80?sd:mid<120?sd-.05:bk;const ys=[lo,...[.1,.17,.24,.3,.33].filter(y=>y>lo+.01)];
    for(let q=0;q<ys.length-1;q++)quad(P(k,ys[q]),P(k+1,ys[q]),P(k+1,ys[q+1]),P(k,ys[q+1]));quad(I(k,lo),I(k+1,lo),P(k+1,lo),P(k,lo));
    for(const e of[k,k+1])quad(I(e,lo),P(e,lo),P(e,.24),I(e,.24))}
   const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.computeVertexNormals();h.add(mesh(g,mat(m,{side:2})))};
  if(o.style==='short'){cap();h.add(mesh(new T.ConeGeometry(.07,.15,4),m,[.055,.33,.1],[1.0,.3,-.5]),mesh(new T.ConeGeometry(.06,.13,4),m,[-.05,.33,.1],[1.0,0,.5]))}
  if(o.style==='flat'){cap(.27,.14,.04);h.add(mesh(new T.CylinderGeometry(.175,.17,.13,8),m,[0,.335,-.015],[-.08,Math.PI/8,0]))}
  if(o.style==='buzz')cap(.255,.15,.05,.008);
  if(o.style==='long'){cap(.262,.09,-.06,.018);h.add(box(.29,.3,.09,m,[0,.03,-.14]))}
  if(o.style==='curly'){cap();for(let i=0;i<12;i++){const a=i*2.4,y=.22+.13*(i/12);h.add(ico(.075,m,[Math.cos(a)*.13*(1-i/18),y,Math.sin(a)*.12*(1-i/18)-.03]))}}}
 only(list){this.root.children.forEach(c=>c.visible=list.includes(c))}
 reset(){this.root.visible=false;this.p={pos:[0,.93,0],yaw:0,pitch:0,roll:0}}
 set(p){
  const o=this.o,R=o.r;this.root.visible=true;this.root.children.forEach(c=>c.visible=true);if(this.bc)this.bc.forEach(b=>b.visible=false);
  p={yaw:0,pitch:0,roll:0,head:[0,0,0],look:[0,0],lid:0,eye:1,pupil:1,brow:[0,0],m:{w:.07,h:.012,c:0},flush:0,flushC:'#e0302a',sweat:0,t:0,pecs:[1,1],hat:false,stache:false,pods:false,...p};
  const q=new T.Quaternion().setFromEuler(new T.Euler(p.pitch,p.yaw,p.roll,'YXZ')),hip=V(...p.pos),yq=new T.Quaternion().setFromAxisAngle(Y,p.yaw);
  const B=(a)=>V(...a).applyQuaternion(q).add(hip), D=(a)=>V(...a).applyQuaternion(q);
  this.torso.position.copy(hip);this.torso.quaternion.copy(q);this.torso.scale.set(1,p.breath?1+.012*Math.sin(p.t*p.breath):1,1);
  this.pecs.forEach((x,i)=>{const k=p.pecs[i],q=k-1;x.visible=k>1.01;x.scale.set(o.sh*.375*(1+.3*q)*(o.pk||1),.15*(1+.35*q)*(o.pk?1.5:1),.055*R*(1+1.6*q));x.position.z=.112*R+.05*q;x.position.x=(i?-1:1)*o.sh*(.195+.05*q)*(o.pk||1)});
  const nb=B([0,o.torso+.03,0]),hq=q.clone().multiply(new T.Quaternion().setFromEuler(new T.Euler(p.head[0],p.head[1],p.head[2],'YXZ')));
  const hc=nb.clone().add(D([0,.05,.01])).add(V(0,.045*this.hs,0).applyQuaternion(hq));
  this.head.position.copy(hc);this.head.quaternion.copy(hq);seg(this.neck,B([0,o.torso-.05,0]),hc.clone().add(V(0,.02,0).applyQuaternion(hq)));
  this.headC=hc.clone().add(V(0,.12*this.hs,0).applyQuaternion(hq));
  const W=(h)=>h.w?V(...h.w):h.b?B(h.b):h.h?V(...h.h).multiplyScalar(this.hs).applyQuaternion(hq).add(hc):null;
  this.wrist=[];
  this.arms.forEach((a,i)=>{const s=i?-1:1,k=i?p.hR:p.hL,sh=B([s*(o.sh+.012),o.torso-.055+(p.shrug||0),0]);const t=k?W(k):B([s*(o.sh+.075),o.torso-.06-(o.arm+o.fore)*.97,.05]);
   const pole=k&&k.pole?D(k.pole):D([s*.6,-.5,-.5]);const[e,w]=ik(sh,t,o.arm,o.fore,pole);
   a.sh.position.copy(sh);a.sh.quaternion.copy(q);seg(a.up,e,sh);if(a.sl)seg(a.sl,sh.clone().lerp(e,.62),sh);a.el.position.copy(e);seg(a.fo,w,e);
   a.ha.position.copy(w);const dir=k&&k.dir?V(...k.dir).normalize():w.clone().sub(e).normalize();
   const z=(k&&k.face?V(...k.face):D([0,0,1]));z.addScaledVector(dir,-z.dot(dir));if(z.lengthSq()<1e-4)z.set(0,1,0).addScaledVector(dir,-dir.y);z.normalize();const x=dir.clone().cross(z);a.ha.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(x,dir,z));
   a.ha.two.visible=!!(k&&k.two);a.ha.one.visible=!!(k&&k.one);a.ha.mitt.visible=!(k&&(k.one||k.two));this.wrist[i]=w.clone().addScaledVector(dir,.05)});
  this.legs.forEach((l,i)=>{const s=i?-1:1,k=i?p.fR:p.fL,hj=B([s*o.sh*.44,-.04,0]);
   const fw=k?V(...(k.w||k)):V(s*o.sh*.62,0,.0).applyQuaternion(yq).add(V(hip.x,0,hip.z));const fy=(k&&k.yaw!=null?k.yaw:p.yaw)+s*.14,fp=k&&k.pitch||0;
   const an=fw.clone().add(V(0,.09,0));const[e,w]=ik(hj,an,o.leg,o.shin,k&&k.pole?V(...k.pole):V(s*.12,.15,1).applyQuaternion(yq));
   seg(l.th,e,hj);seg(l.sho,hj.clone().lerp(e,.55),hj);l.kn.position.copy(e);seg(l.sn,w,e);seg(l.so,w.clone().lerp(e,.02),w.clone().lerp(e,.26));l.ft.position.copy(w).add(V(0,-.09,0));l.ft.rotation.set(fp,fy,0,'YXZ')});
  // face
  this.skinM.color.copy(this.base);this.headM.color.copy(this.base).lerp(new T.Color(p.flushC),p.flush);this.noseM.color.copy(this.nbase).lerp(new T.Color(p.flushC),p.flush*.9);
  this.eyes.forEach((e,i)=>{const s=i?-1:1;const wink=p.twitch&&i?p.twitch:0;e.g.scale.set(p.eye,p.eye,1);e.p.position.x=clamp(p.look[0],-1,1)*.022;e.p.position.y=clamp(p.look[1],-1,1)*.02;e.p.scale.set(p.pupil,p.pupil,.5);const L=clamp(p.lid+wink);e.lid.visible=L>.03;e.p.visible=L<.56;e.lid.rotation.x=lerp(-1.35,1.62,L);e.lid.material.color.copy(this.headM.color).multiplyScalar(.93)});
  this.brows.forEach((b,i)=>{const s=i?-1:1;b.position.y=Math.min(.206+p.brow[0]*.022+(p.eye-1)*.05,p.cap&&!p.capYaw?.21-.028*Math.abs(p.brow[1]):9);b.rotation.z=-s*p.brow[1]*.55});
  const m=p.m,mw=m.w,mh=Math.max(m.h,.012);this.mm.scale.set(mw,mh,1);this.teeth.visible=!!m.t;this.teeth.scale.set(mw*.86,Math.min(mh*.42,.03),1);this.teeth.position.y=mh*.22;this.mc.forEach((c,i)=>{const s=i?-1:1;c.visible=Math.abs(m.c)>.05;c.position.set(s*(mw/2+.008),m.c*.014,0);c.rotation.z=s*m.c*.75});
  
  this.hat.visible=p.hat;this.hair.visible=!p.hat;this.cap.visible=!!p.cap;this.cap.rotation.y=p.capYaw||0;if(this.o.style==='short')this.hair.children.slice(1).forEach(c=>c.visible=!p.cap);this.tears.forEach((d,i)=>{d.visible=!!p.tears&&p.tears>(i%4)/4;const u=(p.t*.9+(i%4)*.25)%1,q=i<4?1:-1;d.position.set(q*(.075+.02*u),.115-.2*u,.172-.03*u)});this.hat.rotation.z=p.hatTilt||0;
  this.stache.visible=!!p.stache;const st=p.st||{};this.stache.position.set(st.x||0,.036+(st.y||0),.166+(st.z||0));this.stache.rotation.z=st.r||0;
  this.sweat.forEach((d,i)=>{d.visible=p.sweat>i/7;const u=(p.t*1.3+i*.37)%1,s=i%2?1:-1;d.position.set(s*(.12+.2*u)*(1+(i%3)*.15),.26+.15*u-.35*u*u+(i%3)*.03,.1);});
  this.pods.visible=p.pods===true||p.pods===1;this.pods2.visible=p.pods===true;
 }}

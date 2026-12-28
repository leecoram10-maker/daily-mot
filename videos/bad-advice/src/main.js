import * as T from 'three';import {Guy,V,lerp,clamp,ss,back,mesh,box,cyl,ico,mat,glow,seg} from './rig.js';import {gym,Bench,sign} from './gym.js';
const TL=window.TL,P=TL.phrases,WD=TL.words,ENV=TL.env,FPS=30,PI=Math.PI;
const W=1080,H=1920;const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setPixelRatio(1);r.setSize(W,H);r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;
const sc=new T.Scene();sc.background=new T.Color('#cfd8df');const cam=new T.PerspectiveCamera(40,W/H,.03,60);
const hemi=new T.HemisphereLight('#ffffff','#7b7f8c',1.75);sc.add(hemi);const sun=new T.DirectionalLight('#fff1dc',2.3);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);sun.shadow.bias=-.0006;sun.shadow.normalBias=.02;Object.assign(sun.shadow.camera,{left:-4,right:4,top:4,bottom:-4,near:.5,far:20});sc.add(sun,sun.target);
const G=gym(sc);const BN=[0,-2.5,2.5,-5,5].map((x,i)=>new Bench(sc,x,0,['#d8483e','#2f6fd0','#2f9c95','#f0b429','#8a5bd6'][i]));const B0=BN[0];
const me=new Guy(sc,{shirt:'#28a69d',shorts:'#252b3a',hair:'#3b261c',skin:'#f0be98',nose:'#dd9c76',sh:.195,hat:'#4a3a2c',stache:'#2a1a12',stacheScale:1.15,style:'short',cap:'#d8483e'});
const him=new Guy(sc,{shirt:'#e5532d',vest:true,shorts:'#1c1e24',hair:'#d9b04a',brow:'#a87f2a',skin:'#d99a6c',nose:'#c07f52',sh:.285,torso:.64,arm:.33,fore:.31,leg:.46,shin:.46,r:1.32,head:1.08,style:'flat',shoes:'#e5532d',hat:'#27406b',stache:'#7a3b12',stacheScale:1.45});
const c2=document.createElement('canvas');c2.width=W;c2.height=H;const x=c2.getContext('2d');document.body.append(c2);

let T0=0;const env=(t)=>{const f=clamp(t,0,TL.total-.05)*FPS,i=Math.floor(f);return lerp(ENV[i]||0,ENV[i+1]||0,f-i)};
const talk=(t,a,b,o={})=>{const e=t>=P[a].s-.03&&t<=P[b].e+.05?clamp(env(t)*1.25):0;return{w:lerp(o.w||.085,.1,e*.4),h:.012+.075*e,c:o.c??0,t:e>.35}};
const wsf=(p,re)=>{const w=WD.find(w=>w.p===p&&re.test(w.w));return w.s};
const hide=(...a)=>a.forEach(i=>{BN[i].g.visible=BN[i].bar.visible=false});
const shot=(pos,tgt,fov=38,o={})=>{cam.up.set(...(o.up||[0,1,0]));cam.position.set(...pos);if(o.shake){const k=o.shake,t=T0;cam.position.x+=k*Math.sin(t*47);cam.position.y+=k*Math.sin(t*61+1)}cam.fov=fov;cam.lookAt(...tgt);if(o.roll)cam.rotateZ(o.roll);cam.updateProjectionMatrix()};
const mix3=(a,b,u)=>a.map((v,i)=>lerp(v,b[i],u));
const light=(c=[0,1,0],d=[2.6,5.2,4.2])=>{sun.target.position.set(...c);sun.position.set(c[0]+d[0],c[1]+d[1],c[2]+d[2])};
const breathe=(t,k=2.2)=>Math.sin(t*k);const blink=(t,s=0)=>{const u=(t+s)%2.7;return u<.13?Math.sin(u/.13*PI):0};
// ---- pose helpers ----
const lie=(g,b,t,o={})=>{const h=.645,by=o.bar??1.12,tilt=o.tilt||0,bz=o.bz??-.3;const gx=.4*(g.o.sh/.195)**.6;if(o.hold!==false)b.lift(by,bz,tilt);const hw=(s)=>({w:[b.x+s*gx,by-.035+s*gx*Math.tan(tilt),b.z+bz],dir:[0,1,.12],face:[0,0,1],pole:[s*.9,-.3,-.55]});
 g.set({pos:[b.x,h,b.z+.2],pitch:-PI/2,t,fL:{w:[b.x+.3,0,b.z+.68],yaw:.2,pole:[.35,1,.35]},fR:{w:[b.x-.3,0,b.z+.68],yaw:-.2,pole:[-.35,1,.35]},hL:hw(1),hR:hw(-1),head:[.16,0,0],...o.g})};
const lifter=(i,b,t,ph,sp=2.4)=>{const u=.5+.5*Math.sin(t*sp+ph);lie(N[i],b,t,{bar:lerp(.86,1.17,u),g:{lid:.2,brow:[-.3,-.5],m:{w:.08,h:.03+.03*(1-u),c:-.5,t:1},flush:.15*(1-u)}})};
const walk=(g,X,Z,yaw,ph,o={})=>{const f=V(Math.sin(yaw),0,Math.cos(yaw)),st=o.st||.32,h=g.o.leg+g.o.shin+.045,sx=V(Math.cos(yaw),0,-Math.sin(yaw));const ft=(s,p)=>{const a=Math.sin(p)*st,l=Math.max(0,Math.cos(p))*.12;return{w:[X+f.x*a+sx.x*s*.1,l,Z+f.z*a+sx.z*s*.1],pitch:l*1.6}};const sw=Math.sin(ph)*.24;const al=(g.o.arm+g.o.fore)*.93;
 g.set({pos:[X,h+Math.abs(Math.cos(ph))*.025,Z],yaw,pitch:.05,t:T0,fL:ft(1,ph),fR:ft(-1,ph+PI),hL:{b:[g.o.sh+.1,g.o.torso-.05-al,-sw+.05]},hR:{b:[-g.o.sh-.1,g.o.torso-.05-al,sw+.05]},...o.g})};
const folded={hL:{b:[-.13,.36,.29],pole:[1,-.6,.1],dir:null},hR:{b:[.15,.42,.27],pole:[-1,-.6,.1]}};delete folded.hL.dir;
const stand=(g,X,Z,yaw,o={})=>g.set({pos:[X,g.o.leg+g.o.shin+.065+(o.dy||0),Z],yaw,t:T0,...o});
const sit=(g,X,Z,yaw,o={})=>{const f=[Math.sin(yaw),Math.cos(yaw)],s=[Math.cos(yaw),-Math.sin(yaw)];const k=g.o.leg*.93,q=g.o.sh*.85;g.set({pos:[X,.62,Z],yaw,t:T0,fL:{w:[X+f[0]*k+s[0]*q,0,Z+f[1]*k+s[1]*q]},fR:{w:[X+f[0]*k-s[0]*q,0,Z+f[1]*k-s[1]*q]},...o})};
const hud=[];// {txt,bg,fg,x,y,s,r}
const tag=(txt,t,t0,o={})=>{if(t<t0)return;const k=back(0,.22,t-t0);hud.push({txt,k,bg:'#d8483e',fg:'#fff',x:W/2,y:330,fs:78,r:-.04,...o})};
const PANIC=(t,u)=>({eye:lerp(1.05,1.36,u),pupil:lerp(1,.5,u),brow:[lerp(.2,1.1,u),.75*u],m:{w:lerp(.07,.13,u),h:lerp(.015,.045,u),c:-1,t:u>.4},sweat:u,look:[.12*Math.sin(t*31)*u,0]});
const her=new Guy(sc,{shirt:'#e0559b',shorts:'#2b2540',hair:'#5a2d1a',style:'long',bun:1,sh:.17,torso:.52,leg:.45,shin:.45,r:.86,skin:'#e9b48e',shoes:'#ffffff'});
const lad=new Guy(sc,{shirt:'#8a5bd6',shorts:'#2b3040',hair:'#6b3a1e',style:'curly',skin:'#d99a6c',nose:'#c07f52',sh:.19,shoes:'#f0b429'});
const N=[{shirt:'#4f8f86',hair:'#1d1a1a',skin:'#8d5a3b',nose:'#74472c',style:'buzz',sh:.23,r:1.12},{shirt:'#3a6fd8',hair:'#c9632e',skin:'#f2c9a8',style:'short',sh:.22},{shirt:'#dfe4e8',hair:'#22222a',skin:'#c98d5e',nose:'#ad7446',style:'flat',sh:.24,r:1.15,vest:true}].map(c=>new Guy(sc,c));
const CAST=[me,him,her,lad];
const PROPS=[];const prop=()=>{const g=new T.Group();sc.add(g);PROPS.push(g);return g};
// ---- numbered dumbbells: grip along x, number on every face
const KG={8:['#e0559b',.055,.075],12:['#f0b429',.072,.095],14:['#8a5bd6',.075,.098],16:['#3a6fd8',.078,.1],20:['#2f9c95',.082,.105],22:['#4b5563',.085,.108],34:['#d8483e',.11,.14]};
const numTex=(n,bg,cells,rot)=>{const c=document.createElement('canvas');c.width=128*cells;c.height=128;const x=c.getContext('2d');x.fillStyle=bg;x.fillRect(0,0,c.width,128);x.fillStyle='#fff';x.textAlign='center';x.textBaseline='middle';x.font=`${cells>1?66:58}px Archivo`;for(let i=0;i<cells;i++){x.save();x.translate(128*i+64,64);x.rotate(rot);x.fillText(n,0,4);x.restore()}const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t};
const makeDB=(n,[c,r,l])=>{const g=new T.Group();const side=new T.MeshLambertMaterial({map:numTex(n,c,6,-PI/2),flatShading:true});g.add(cyl(.02,.02,.17,'#d5dbe0',[0,0,0],[0,0,PI/2]));
 for(const s of[1,-1]){const h=new T.Mesh(new T.CylinderGeometry(r,r,l,6),[side,mat('#22262c'),mat('#22262c')]);h.castShadow=h.receiveShadow=true;h.rotation.set(0,0,-PI/2);h.position.x=s*(.075+l/2);g.add(h);
  const f=new T.Mesh(new T.CircleGeometry(r*.8,20),new T.MeshLambertMaterial({map:numTex(n,c,1,0)}));f.rotation.y=s*PI/2;f.position.x=s*(.075+l+.003);g.add(f)}
 g.r=r;return g};
const DB={};for(const k in KG)DB[k]=[0,1].map(()=>{const g=makeDB(k,KG[k]);sc.add(g);PROPS.push(g);return g});
const setX=(o,ax)=>{const a=V(...ax).normalize();const up=Math.abs(a.y)>.9?V(0,0,1):V(0,1,0);const z=a.clone().cross(up).normalize(),y=z.clone().cross(a);o.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(a,y,z))};
const hold=(k,g,i,ax=[1,0,0],d=[0,0,0])=>{const o=DB[k][i];o.visible=true;o.position.copy(g.wrist[i]).add(V(...d));setX(o,ax);return o};
const drop=(k,i,p,ax=[1,0,0])=>{const o=DB[k][i];o.visible=true;o.position.set(p[0],p[1]==null?DB[k][i].r*.87:p[1],p[2]);setX(o,ax);return o};
// ---- flat benches
const flat=[0,1.3,-2.3].map((X,i)=>{const g=new T.Group();g.position.set(X,0,0);sc.add(g);g.add(box(.3,.09,1.25,['#2f9c95','#d8483e','#8a5bd6'][i],[0,.46,.02]),box(.08,.42,.08,'#33383f',[0,.21,-.42]),box(.08,.42,.08,'#33383f',[0,.21,.46]),box(.5,.05,.08,'#33383f',[0,.03,.46]),box(.5,.05,.08,'#33383f',[0,.03,-.42]));return g});
// ---- the rack: swap the plain one for one with numbers on
G.room.children.filter(c=>c.position.z<-4.4&&c.position.z>-4.75&&c.position.y<1.1).forEach(c=>c.visible=false);
const rack=new T.Group();sc.add(rack);const RK={};for(const X of[-3.1,3.1])rack.add(box(.08,1.15,.5,'#33383f',[X,.58,-4.6]));
[[.86,[12,14,16,18,20,22,24,26,28]],[.4,[30,32,34,36,38,40,42,44,46]]].forEach(([y,ws])=>{rack.add(box(6.2,.06,.46,'#33383f',[0,y,-4.6]));ws.forEach((w,i)=>{const X=-2.6+.65*i,r=.062+.0023*(w-12),g=RK[w]=new T.Group();rack.add(g);const d=makeDB(w,[KG[w]?KG[w][0]:['#4b5563','#2f9c95','#8a5bd6'][i%3],r,.1+.002*(w-12)]);if(KG[w]){d.children.forEach(()=>0)}for(const s of[1,-1]){const e=d.clone();e.rotation.y=-PI/2;e.position.set(X+s*(r+.012),y+.03+r*.87,-4.6);g.add(e)}
  const p=sign(.2,.085,String(w),'#16202c','#fff');p.position.set(X,y-.01,-4.355);rack.add(p)})});
// ---- headphones
const cans=prop();{const m='#16202c';cans.add(mesh(new T.TorusGeometry(.2,.02,6,16,PI),m,[0,0,0],[0,0,0],[1,1.52,1]));for(const s of[1,-1])cans.add(cyl(.075,.075,.06,m,[s*.2,-.01,0],[0,0,PI/2],10),cyl(.055,.055,.07,'#2fd3c6',[s*.205,-.01,0],[0,0,PI/2],10));cans.scale.setScalar(1.1)}
const wear=(g)=>{cans.visible=true;cans.position.copy(g.headC).add(V(0,-.02,0).applyQuaternion(g.head.quaternion));cans.quaternion.copy(g.head.quaternion)};
const neck=(g)=>{cans.visible=true;cans.quaternion.copy(g.torso.quaternion);cans.rotateX(-1.95);cans.position.copy(V(0,g.o.torso+.015,.07).applyQuaternion(g.torso.quaternion).add(g.torso.position))};
// ---- you live here now
const home=[()=>{const g=prop();g.add(cyl(.13,.15,.04,'#33383f',[0,.02,0]),cyl(.016,.016,1.45,'#33383f',[0,.74,0]),mesh(new T.CylinderGeometry(.13,.22,.27,10,1,true),new T.MeshBasicMaterial({color:'#ffe3a0',side:2}),[0,1.53,0]));return g},()=>{const g=prop();g.add(cyl(.17,.12,.26,'#d8483e',[0,.13,0]));for(let i=0;i<9;i++){const a=i*2.4;g.add(mesh(new T.ConeGeometry(.06,.62,4),'#3f9b55',[Math.cos(a)*.12,.52,Math.sin(a)*.12],[Math.sin(a)*.42,0,-Math.cos(a)*.42],[1,1,.4]))}return g},()=>{const g=prop();const s=sign(.86,.42,'HOME','#a8733c','#3b2413');s.rotation.x=-PI/2;s.position.y=.025;g.add(s);return g},()=>{const g=prop();g.add(box(.34,.06,.34,'#6b3a1e',[0,.5,0]),box(.05,.48,.05,'#6b3a1e',[0,.24,0]),box(.3,.03,.3,'#6b3a1e',[0,.015,0]),cyl(.05,.045,.11,'#fff',[.06,.58,.02]),mesh(new T.TorusGeometry(.03,.009,5,8),'#fff',[.12,.58,.02]),box(.13,.17,.02,'#f0b429',[-.08,.62,-.05],[-.15,0,0]),box(.1,.13,.01,'#8fe3ff',[-.08,.62,-.036],[-.15,0,0]));return g}].map(f=>f());
// extras
const rays=prop();for(let i=0;i<9;i++){const m=mesh(new T.PlaneGeometry(.18+.12*(i%3),5),new T.MeshBasicMaterial({color:'#fff0b8',transparent:true,opacity:.26,side:2,depthWrite:false}));m.castShadow=m.receiveShadow=false;m.position.y=2.5;const g=new T.Group();g.rotation.z=(i-4)*.33;g.add(m);rays.add(g)}
const stars=[...Array(10)].map((_,i)=>{const g=prop();g.add(mesh(new T.OctahedronGeometry(.045,0),glow(i%2?'#ffe27a':'#ffffff'),[0,0,0],[0,0,0],[1,1.6,.6]));return g});
const bang=(p,q,k=1)=>stars.forEach((g,i)=>{if(q<0||q>.35)return;g.visible=true;const a=i*PI*2/10+.3;g.position.set(p[0]+Math.cos(a)*(.08+1.5*q)*k,p[1]+Math.sin(a)*(.08+1.5*q)*k,p[2]+.05);g.rotation.z=a-PI/2;g.scale.setScalar(k*(1-q/.35)+.01)});
const st=(g)=>({hL:hang(g,1),hR:hang(g,-1)});

// ---- the poster: the right way ticked, and one that looks an awful lot like him crossed out
G.room.remove(G.s1);const POS=[0,2.32,-4.9];{const c=document.createElement('canvas');c.width=1200;c.height=880;const x=c.getContext('2d');x.fillStyle='#fdf6e6';x.fillRect(0,0,1200,880);x.fillStyle='#16202c';x.fillRect(0,0,1200,170);x.fillStyle='#f0b429';x.font='112px Archivo';x.textAlign='center';x.textBaseline='middle';x.fillText('HOW TO CURL',600,92);x.fillStyle='#d8d0bd';x.fillRect(596,200,8,650);x.lineCap='round';x.lineJoin='round';
 const ln=(c,w,p)=>{x.strokeStyle=c;x.lineWidth=w;x.beginPath();p.forEach((q,i)=>i?x.lineTo(...q):x.moveTo(...q));x.stroke()},dot=(c,X,Y,r)=>{x.fillStyle=c;x.beginPath();x.arc(X,Y,r,0,7);x.fill()},db=(X,Y)=>{ln('#cfd5db',12,[[X-45,Y],[X+45,Y]]);ln('#d8483e',40,[[X-46,Y],[X-40,Y]]);ln('#d8483e',40,[[X+40,Y],[X+46,Y]])};
 // right
 {const X=250;ln('#e8b48c',34,[[X-28,620],[X-32,800]]);ln('#e8b48c',34,[[X+28,620],[X+32,800]]);ln('#252b3a',62,[[X-24,600],[X-28,660]]);ln('#252b3a',62,[[X+24,600],[X+28,660]]);ln('#28a69d',112,[[X,430],[X,565]]);for(const s of[1,-1]){ln('#e8b48c',32,[[X+s*78,410],[X+s*84,535],[X+s*98,425]]);db(X+s*108,405)}dot('#e8b48c',X,310,56);ln('#3b261c',34,[[X-36,272],[X+36,272]]);dot('#111',X-20,312,7);dot('#111',X+20,312,7);ln('#5d1512',8,[[X-18,336],[X,342],[X+18,336]])}
 // wrong
 {const X=850;ln('#d99a6c',38,[[X-10,620],[X-55,800]]);ln('#d99a6c',38,[[X+20,620],[X+50,800]]);ln('#1c1e24',70,[[X-10,600],[X-24,655]]);ln('#1c1e24',70,[[X+20,600],[X+34,655]]);ln('#e5532d',120,[[X+5,570],[X-40,430]]);ln('#d99a6c',36,[[X-105,395],[X-205,400],[X-190,290]]);ln('#d99a6c',36,[[X+30,380],[X+130,340],[X+120,235]]);db(X-190,270);db(X+120,215);dot('#d99a6c',X-62,318,58);ln('#d9b04a',44,[[X-104,272],[X-28,262]]);dot('#fff',X-82,312,15);dot('#fff',X-40,308,15);dot('#111',X-82,312,7);dot('#111',X-40,308,7);ln('#5d1512',14,[[X-88,346],[X-62,354],[X-36,342]])}
 ln('#2fa85a',38,[[410,720],[455,775],[545,640]]);ln('#d8483e',38,[[1030,650],[1140,770]]);ln('#d8483e',38,[[1140,650],[1030,770]]);
 const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=16;const g=new T.Group();g.add(box(2.36,1.75,.03,'#e9ecef',[0,0,-.02]),new T.Mesh(new T.PlaneGeometry(2.3,1.687),new T.MeshBasicMaterial({map:t})));g.position.set(...POS);sc.add(g)}
// earphones
me.pods.scale.set(1.15,1.15,1.15);me.pods2.scale.set(1.15,1.15,1.15);lad.pods.scale.set(1.15,1.15,1.15);lad.pods2.scale.set(1.15,1.15,1.15);
const bud=prop();bud.add(ico(.024,'#ffffff',[0,.03,0],[1,1,1],2),box(.022,.07,.022,'#ffffff',[0,-.015,0]),box(.024,.012,.024,'#c9ced4',[0,-.05,0]));
// popcorn, spine, squat rack, days of the week
const pop=prop();pop.add(mesh(new T.CylinderGeometry(.085,.062,.17,4),'#d8483e',[0,0,0],[0,PI/4,0]),box(.03,.168,.125,'#fff',[0,.001,0]));for(let i=0;i<11;i++)pop.add(ico(.026,'#fff1b8',[Math.cos(i*2.4)*.045,.095+.02*(i%3),Math.sin(i*2.4)*.045]));
const vert=[...Array(9)].map(()=>{const g=prop();g.add(box(.062,.036,.03,glow('#ffffff')),box(.125,.014,.02,glow('#e4ecf5')));return g});const ouch=prop();ouch.add(mesh(new T.CircleGeometry(.085,20),new T.MeshBasicMaterial({color:'#ff3b30',transparent:true,opacity:.75,depthWrite:false})));
const sq=prop();for(const s of[1,-1])sq.add(box(.09,2.25,.09,'#d8483e',[s*.66,1.12,-.3]),box(.09,2.25,.09,'#d8483e',[s*.66,1.12,-1.2]),box(.09,.07,.95,'#33383f',[s*.66,.04,-.75]),box(.09,.07,.95,'#33383f',[s*.66,2.22,-.75]),box(.07,.05,.16,'#33383f',[s*.66,1.36,-.2]));sq.add(box(1.4,.08,.08,'#33383f',[0,2.22,-1.2]));
const bar=prop();bar.add(cyl(.018,.018,2.1,'#d5dbe0',[0,0,0],[0,0,PI/2]));for(const s of[1,-1])bar.add(cyl(.21,.21,.06,'#2f6fd0',[s*.84,0,0],[0,0,PI/2],12),cyl(.15,.15,.05,'#f0b429',[s*.91,0,0],[0,0,PI/2],12));
const days=['MONDAY','TUESDAY','WEDNESDAY','THURSDAY'].map((d,i)=>{const g=prop();g.add(box(1.0,.8,.04,'#ffffff',[0,-.02,-.03]));const a=sign(.94,.3,d,i===3?'#d8483e':'#16202c','#fff'),n=sign(.94,.42,String(4+i),'#ffffff','#16202c');a.position.set(0,.2,.01);n.position.set(0,-.18,.005);g.add(a,n);return g});
const jet=[...Array(9)].map(()=>{const g=prop();const m=ico(.02,glow('#8fdcff'));m.castShadow=false;g.add(m);return g});
let batt=0;
// ---- helpers for this one ----
const S=[];const at=(t,f)=>S.push([t,f]);const TOTAL=TL.total,E=i=>P[i].e,A_=i=>P[i].s;const BG=sc.background;
const lerp3=(a,b,u)=>a.map((v,i)=>lerp(v,b[i],u));
const ANG=(g)=>g.o.torso-.05-(g.o.arm+g.o.fore)*.93;const hang=(g,s,o=.08,z=.05)=>({b:[s*(g.o.sh+o),ANG(g),z]});
const FLAT={lid:.3,brow:[.05,0],m:{w:.07,h:.013,c:-.2}};const SMUG={lid:.4,brow:[.35,-.35],m:{w:.085,h:.014,c:.9}};
const KEEN={lid:0,eye:1.22,pupil:.72,brow:[.8,0],m:{w:.13,h:.03,c:1,t:1}};
const bg=(t,o={})=>{hide(0,1,2);flat[0].visible=flat[2].visible=false;lifter(0,BN[3],t,3,2.7);lifter(1,BN[4],t,4.4,2);if(!o.noTm)walk(N[2],-4.7,-3.55,PI,t*9);if(!o.noHer)walk(her,4.7,-3.55,PI,t*8.2+1)};
const RED=(t,u)=>({flush:.75*u,sweat:u,brow:[lerp(.2,-.1,u),.9*u],lid:.25*u,m:{w:.12,h:.03+.03*u,c:-1,t:1}});
const w_=(p,re)=>wsf(p,re);

// ---- three ways to curl. ph drives the rep, k is the dumbbell key
const spot=(g,X,Z,yaw,dz=0)=>[X+Math.sin(yaw)*dz,g.o.leg+g.o.shin+.045,Z+Math.cos(yaw)*dz];
const elb=(g,s,a,fwd=0,out=.05)=>{const e=[s*(g.o.sh+out),g.o.torso-.055-g.o.arm*Math.cos(fwd),g.o.arm*Math.sin(fwd)];return{b:[e[0],e[1]-g.o.fore*.97*Math.cos(a),e[2]+g.o.fore*.97*Math.sin(a)],pole:[0,-.2,-1]}};
const ax=(yaw)=>[Math.cos(yaw),0,-Math.sin(yaw)];
const grip=(g,k,yaw,o)=>{if(k)for(const i of[0,1])hold(k,g,i,ax(yaw),o)};
const mine=(X,Z,yaw,ph,o={})=>{const a=i=>1.35+.75*Math.sin(ph+i*PI),q=Math.sin(ph);const p=spot(me,X,Z,yaw);p[0]+=.035*q*Math.cos(yaw);p[1]-=.035+.03*Math.abs(q);me.set({pos:p,yaw:yaw+.09*q,pitch:.03,roll:.11*q,t:T0,cap:true,pods:true,hL:elb(me,1,a(0),.45+.25*q,.1),hR:elb(me,-1,a(1),.45-.25*q,.1),fL:{w:[X+.16*Math.cos(yaw),0,Z-.16*Math.sin(yaw)]},fR:{w:[X-.16*Math.cos(yaw),0,Z+.16*Math.sin(yaw)]},...o});grip(me,o.k===null?null:'12',yaw)};
const bad=(g,X,Z,yaw,ph,k,o={})=>{const u=.5-.5*Math.cos(ph),r=(g.o.arm+g.o.fore)/.59,{amp=1,twist=0,...rest}=o;const hd=s=>({b:[s*(g.o.sh+lerp(.21,.25,u)*r),lerp(.03,.60,u)*r+(g.o.torso-.56),(lerp(-.16,.2,u)+.2*Math.sin(PI*u))*r],pole:[s,.55,-.25]});const p=spot(g,X,Z,yaw,lerp(-.07,.13,u)*amp);p[1]-=.05;
 const c=Math.cos(yaw),s=Math.sin(yaw),w=.21;g.set({pos:p,yaw:yaw+twist,pitch:lerp(.3,-.42,u)*amp,roll:0,t:T0,cap:g===me,fL:{w:[X+w*c,0,Z-w*s]},fR:{w:[X-w*c,0,Z+w*s]},hL:hd(1),hR:hd(-1),...rest,head:rest.head||[lerp(-.25,.35,u),0,0]});grip(g,k,yaw)};
const good=(g,X,Z,yaw,ph,k,o={})=>{const u=.5-.5*Math.cos(ph),a=lerp(.12,2.25,u);g.set({pos:spot(g,X,Z,yaw),yaw,t:T0,hL:elb(g,1,a),hR:elb(g,-1,a),...o});grip(g,k,yaw)};
const CROOK=(k=1)=>({roll:.27*k,pitch:.12*k,head:[0,-.1*k,-.34*k]});
const SING=(l)=>({lid:.96,brow:[.9,.2],m:{w:.09+.03*Math.sin(l*9),h:.02+.045*Math.abs(Math.sin(l*7)),c:.9,t:1}});
const HURT=(l,k=1)=>({eye:1+.3*k,pupil:lerp(1,.5,k),brow:[.9*k,.95*k],lid:0,m:{w:.13,h:.035+.01*Math.sin(l*40),c:-1,t:1},sweat:k,flush:.35*k});
const KS=(g,X,Z,yaw,o={})=>stand(g,X,Z,yaw,{hL:hang(g,1,.12),hR:hang(g,-1,.12),...KEEN,...o});
const FOLD=(g)=>({hL:{b:[-.17,.4,.33],pole:[1,-.6,.1]},hR:{b:[.19,.46,.31],pole:[-1,-.6,.1]}});
const ear=(g,s=1)=>g.headC.clone().add(V(s*.2,-.04,.03).applyQuaternion(g.head.quaternion));
const score=(n,t,t0,o={})=>tag('FORM: '+n+'/10',t,t0,{y:1590,fs:100,...o});
const L0=[.4,1,.3];
// ---- 0-3 happy
at(0,(t,l)=>{bg(t);light(L0);mine(0,.4,.12,l*7+.6,{...SING(l),lid:.3,look:[.3,.2],head:[.05,.1,.16*Math.sin(l*7)]});shot([.35,1.5,lerp(3.35,2.95,l/1.4)],[.02,1.17,.4],40)});
at(A_(1)-.1,(t,l)=>{bg(t);light(L0);mine(0,.4,.12,l*13,{...SMUG,head:[.05,.1,.2*Math.sin(l*13)]});shot([1.75,1.35,1.95],[0,1.2,.4],38);score(3,t,A_(1))});
at(A_(2)-.1,(t,l)=>{bg(t);light(L0);mine(0,.4,.0,l*8,{...SING(l),head:[-.12,.12*Math.sin(l*4),.2*Math.sin(l*8)]});shot([0,1.72,lerp(1.95,1.75,l)],[0,1.6,.4],38);tag('VIBES: 10/10',t,A_(2)+.1,{y:1270,fs:92,bg:'#2fa85a'});fx.capY=.8});
// ---- here he comes
at(A_(3)-.13,(t,l)=>{bg(t);light(L0);mine(-.25,.6,.1,l*7,{...SING(l),lid:.5,head:[.0,.0,.16*Math.sin(l*7)]});const u=clamp(l/1.15);walk(him,lerp(.85,.52,u),lerp(-3.6,-.45,u),-.12,l*9,{st:.36,g:{...KEEN,look:[-.6,0]}});shot([.12,1.5,3.7],[.1,1.18,.3],38)});
const pull=w_(4,/out/i)-.1;
at(A_(4)-.14,(t,l)=>{bg(t);light(L0);const r=ss(0,.75,l),k=ss(pull,pull+.3,t);mine(-.3,.4,.05,Math.min(l,1)*7*(1-.0),{...SING(Math.min(l,1)),lid:lerp(.96,0,ss(pull-.05,pull+.08,t)),eye:lerp(1,1.25,k),pupil:lerp(1,.6,k),look:[k,0],head:[.0,.0,.16*Math.sin(Math.min(l,1)*7)*(1-k)],pods:t<pull?true:1,...(k>.1?{m:{w:.06,h:.02,c:-.3},brow:[.8,.4]}:{})});const e=ear(me);
 him.set({pos:[.62,.985,.3],yaw:-1.15,pitch:.12,t,...KEEN,head:[0,-.1,0],look:[.1,0],hL:{w:[lerp(lerp(.45,e.x+.09,r),e.x+.27,k),lerp(lerp(1.2,e.y-.02,r),e.y+.06,k),lerp(.6,e.z+.05,r)+.12*k],dir:[-1,.15,0],face:[0,0,1],pole:[0,-1,.3]},hR:hang(him,-1,.1)});if(t>=pull){bud.visible=true;bud.position.copy(him.wrist[0]).add(V(-.075,.02,.02));bud.rotation.set(0,0,.3)}shot([.08,1.6,lerp(3.25,2.85,l/1.6)],[.13,1.38,.35],46);fx.capY=.76});
at(A_(5)-.14,(t,l)=>{bg(t);light(L0);const k=back(0,.25,l);stand(me,0,.3,0,{cap:true,pods:1,...FLAT,lid:.0,eye:1.2,pupil:.7,brow:[.3,.6],look:[.55,-.35],head:[.1,.25,0],m:{w:.05,h:.013,c:-.6}});him.set({pos:[.68,.96,.62],yaw:-1.7,t,hL:{w:[.155,1.40,.92],dir:[-.25,1,0],face:[0,0,1],pole:[0,-1,0]}});him.only([him.arms[0].fo,him.arms[0].ha,him.arms[0].el,him.arms[0].up]);bud.visible=true;bud.position.set(.115,1.535+.004*Math.sin(l*20),.95);bud.scale.setScalar(1.25*k);shot([.03,1.62,lerp(1.95,1.8,l)],[.06,1.57,.3],36);fx.capY=.8});
const TIP=(g,p,t,l,o={})=>{g.set({pos:[0,g.o.leg+g.o.shin+.02,.35],yaw:0,pitch:.16,t,...KEEN,eye:1.25,m:{...talk(t,p,p,{w:.12,c:1}),c:1},head:[-.16+.03*Math.sin(l*9),0,.1*Math.sin(l*2.2)],brow:[1,0],hL:{w:[g===me?.11:.2,(g===me?1.27:1.40),.72],dir:[-.2,1,0],face:[0,0,1],pole:[1,-.6,0]},hR:hang(g,-1,.1),...o});bud.visible=true;bud.position.copy(g.wrist[0]).add(V(-.02,.125,.03));bud.scale.setScalar(1.2);const y=g.headC.y,X=g.headC.x*.6+.03;shot([X,y-.02,lerp(2.15,1.8,ss(0,1,l))],[X,y-.12,.45],38);fx.capY=.8};
at(A_(6)-.13,(t,l)=>{bg(t);light(L0);TIP(him,6,t,l)});
// ---- yeah
at(A_(7)-.14,(t,l)=>{bg(t);light(L0);const n=Math.sin(clamp(l/1)*PI*4)*.12;stand(me,0,.4,.12,{cap:true,pods:1,...SMUG,lid:.0,eye:1.05,brow:[.7,0],m:{w:.12,h:.03,c:1,t:1},head:[n,.15,0],look:[.6,.15],...st(me)});grip(me,'12',.12);him.set({pos:[.72,.985,.0],yaw:-.9,t,...KEEN,look:[-.3,-.2],...st(him)});shot([.3,1.5,lerp(3.7,3.5,l)],[.3,1.25,.3],42)});
at(A_(8)-.13,(t,l)=>{bg(t);light(L0);const u=ss(.3,1.7,l),w=l>1.5?.18*Math.abs(Math.sin(l*23)):0;stand(me,0,.4,0,{cap:true,pods:1,lid:.05,eye:lerp(1.05,1.15,u),pupil:lerp(.9,.55,u),brow:[lerp(.7,.1,u),lerp(0,.7,u)],look:[.45*(1-u),0],head:[0,0,.03*u],m:{w:lerp(.13,.1,u),h:.03,c:lerp(1,.55,u),t:1},twitch:w,sweat:.35*u});shot([0,1.68,lerp(2.1,1.42,u)],[0,1.6,.4],37);fx.vig=.6*u;fx.capY=.82});
// ---- the lesson
const demo=(t,ph,o={})=>bad(him,.15,.2,0,ph,'34',{...KEEN,...o});
at(A_(9)-.13,(t,l)=>{bg(t);light(L0);const k=back(.02,.3,l);const f=s=>({b:[s*lerp(.42,.58,k),lerp(.1,.52,k),lerp(.1,.18,k)],pole:[s,.6*k,-.2]});him.set({pos:[0,.96,.2],yaw:0,t,...KEEN,m:talk(t,9,9,{c:.9,w:.12}),hL:f(1),hR:f(-1)});grip(him,'34',0);shot([0,1.35,lerp(3.5,3.25,l)],[0,1.25,.2],38)});
at(A_(10)-.13,(t,l)=>{bg(t);light(L0);const k=back(.02,.4,l);const h=s=>({b:[s*.5,.45,.25],pole:[s,.5,-.2]});him.set({pos:[.1,.95,.2+.16*k],yaw:0,pitch:-.62*k,t,...KEEN,m:talk(t,10,10,{c:.9,w:.12}),head:[.45*k,.35,0],fL:{w:[.33,0,.2]},fR:{w:[-.13,0,.2]},hL:h(1),hR:h(-1)});grip(him,'34',0);shot([2.7,1.25,1.7],[.08,1.12,.05],40)});
at(A_(11)-.13,(t,l)=>{bg(t);light(L0);const ph=l*11;demo(t,ph,{m:talk(t,11,11,{c:.9,w:.13})});const d=Math.max(0,Math.sin(ph));shot([-.5,.75,2.75],[.1,1.28,.2],46,{shake:.012*d});});
// ---- it's wrong
at(A_(12)-.13,(t,l)=>{bg(t);light(L0);stand(me,0,.4,0,{cap:true,pods:1,...FLAT,lid:.35,look:[.75*Math.sin(l*6),.35*Math.cos(l*6)],...st(me)});grip(me,'12',0);shot([0,1.55,lerp(2.55,2.4,l)],[0,1.45,.4],36)});
at(A_(13)-.13,(t,l)=>{bg(t);light(L0);stand(me,0,.4,0,{cap:true,pods:1,...FLAT,lid:.12,brow:[.0,-.5],look:[0,0],m:{w:.06,h:.014,c:-.6}});shot([0,1.7,lerp(1.75,1.32,ss(0,.8,l))],[0,1.63,.4],36);fx.capY=.8});
const pw=w_(14,/poster/i),pz=w_(14,/wrong/i);
at(A_(14)-.13,(t,l)=>{bg(t);light([0,1.2,-3],[2.2,3.6,3.6]);const u=ss(pw-.1,pw+.5,t),z=ss(pz-.25,pz+.05,t);bad(him,.95,-3.35,-.0,l*6.6,'34',KEEN);shot(lerp3(lerp3([.6,1.45,1.0],[.4,1.75,.9],u),[.42,2.2,-2.6],z),lerp3(lerp3([.75,1.35,-3.4],[.42,1.75,-4],u),[.5,2.2,-4.9],z),lerp(42,38,z));fx.capY=.8;if(z>.5)him.reset(),DB[34].forEach(o=>o.visible=false)});
at(A_(15)-.13,(t,l)=>{bg(t);light(L0);KS(him,0,.3,0,{pitch:.1,head:[-.1,0,.12*ss(0,.7,l)],eye:1.35,brow:[1.1,0]});const y=him.headC.y;shot([0,y,lerp(1.7,1.15,ss(0,.75,l))],[0,y,.4],38);fx.capY=.82});
at(A_(16)-.13,(t,l)=>{bg(t);light(L0);bad(me,-.35,.4,.05,l*7,'12',{pods:1,...FLAT,lid:.2,look:[.8,0],brow:[.4,.7],m:{w:.08,h:.016,c:-.8}});KS(him,.72,-.05,-.75,{head:[.08+.1*Math.sin(l*9),0,0],...FOLD(him)});shot([.1,1.4,lerp(3.9,3.65,l)],[.12,1.12,.2],46)});
at(A_(17)-.13,(t,l)=>{bg(t);light(L0);const c=Math.abs(Math.sin(l*13))*.13;KS(him,0,.3,0,{m:talk(t,17,17,{c:1,w:.13}),brow:[1,0],hL:{b:[.02+c,.52,.36],dir:[-.2,1,.2],face:[-1,0,0],pole:[1,-.4,0]},hR:{b:[-.02-c,.52,.36],dir:[.2,1,.2],face:[1,0,0],pole:[-1,-.4,0]},head:[.08*Math.sin(l*13),0,0]});shot([-.25,1.35,2.55],[0,1.45,.3],38)});
at(A_(18)-.13,(t,l)=>{bg(t);light(L0);him.set({pos:[.55,.95,.35],yaw:-.75,pitch:.2,t,...KEEN,eye:1.25,m:talk(t,18,18,{c:1,w:.12}),look:[-.3,-.1],hL:{b:[.3,.5,.4],one:true,dir:[-.8,.2,.5]},hR:hang(him,-1)});bad(me,-.32,.4,.1,l*7,'12',{pods:1,...HURT(l,.5),look:[.7,.2]});shot([.08,1.6,3.0],[.1,1.38,.35],41);fx.capY=.8});
at(A_(19)-.13,(t,l)=>{bg(t);light(L0);const k=ss(.1,1,l);bad(me,0,.4,0,l*5,'12',{pods:1,amp:.75,...HURT(l,k),m:{w:.13,h:lerp(.02,.05,k),c:-1,t:1}});const h=me.headC;shot([0,1.6,lerp(2.2,1.8,l)],[0,1.5,.4],38,{shake:.004*k});fx.capY=.82});
const sp=w_(20,/spine/i)-.12;
at(A_(20)-.13,(t,l)=>{bg(t);light([0,1,-.4],[1.8,4.2,-4.2]);const k=back(sp,sp+.16,t)*(t>sp);bad(me,0,-.5,0,Math.min(l,sp-A_(20)+.13)*7+2.2,'12',{pods:1,twist:.0,roll:.22*k});const Q=me.torso.quaternion,o=me.torso.position;vert.forEach((g,i)=>{g.visible=true;const z=k*[0,.0,.05,-.06,.07,-.05,.04,.0,0][i];g.position.copy(V(z,.03+i*.062,-.155).applyQuaternion(Q).add(o));g.quaternion.copy(Q);g.rotateZ(z*5)});if(k){ouch.visible=true;ouch.position.copy(V(0,.23,-.18).applyQuaternion(Q).add(o));ouch.quaternion.copy(Q);ouch.rotateY(PI);ouch.scale.setScalar(1+.35*Math.sin(l*18));const p=ouch.position;bang([p.x,p.y,p.z-.1],t-sp,.9);tag('CRACK',t,sp,{x:300,y:430,fs:100,r:-.14})}shot([.25,1.5,lerp(-2.95,-2.75,l)],[0,1.17,-.5],36,{shake:k?.02*Math.exp(-(t-sp)*6):0});fx.capY=.8});
// ---- until he leaves
const lv=w_(21,/until/i);
at(A_(21)-.14,(t,l)=>{bg(t);light(L0);const q=t>lv;bad(me,-.35,.45,.05,l*6.2,'12',{pods:1,...FLAT,lid:.1,look:[q?1:.0,0],brow:[.5,.8],sweat:.5,flush:.2,m:{w:.08,h:.02,c:-1,t:1},head:[.05,q?.35:0,0]});KS(him,.75,-.1,-.6,{...FOLD(him),head:[.08+.08*Math.sin(l*7),0,0],look:[-.4,0]});shot([.12,1.42,lerp(4.0,3.6,l/2.2)],[.14,1.12,.2],46)});
const sd=w_(22,/down/i);
at(A_(22)-.2,(t,l)=>{bg(t);light([.9,.8,.2]);const u=ss(.05,.62,l),b=t>sd+.1;sit(him,1.0,.1,-.55,{...KEEN,pos:[1.0,lerp(.98,.62,u),lerp(.3,.1,u)],head:[0,0,0],look:[-.5,.1],hL:b?{b:[.03,.24,.36],pole:[1,-.4,0]}:hang(him,1),hR:{b:[-.1,b?.24+.36*Math.max(0,Math.sin((t-sd)*9)):.24,.36],pole:[-1,-.4,0]},m:b?{w:.1,h:.02+.04*Math.abs(Math.sin(t*16)),c:.8,t:1}:KEEN.m});if(b){pop.visible=true;pop.position.copy(V(.03,.33,.42).applyQuaternion(him.torso.quaternion).add(him.torso.position));pop.scale.setScalar(1.25*back(sd+.1,sd+.3,t))}bad(me,-.35,.3,.1,l*6.2,'12',{pods:1,...HURT(l,.6),look:[1,-.2],head:[.05,.35,0]});flat[1].position.x=1.0;shot([.3,1.4,3.9],[.28,1.02,.2],46)});
at(A_(23)-.14,(t,l)=>{bg(t);light(L0);const n=Math.min(10,1+Math.floor(l/.118)),c=n%3;bad(me,0,.4,0,l*20,'12',{pods:1,...HURT(l,.5+.05*n),flush:.07*n});shot([[0,1.3,3.0],[1.9,1.4,2.2],[-1.7,.9,2.3]][Math.floor(l/.36)%3],[0,1.2,.4],38);tag('REP '+n,1,0,{y:1590,fs:110})});
const ck=w_(24,/clicks/i)-.1;
at(A_(24)-.14,(t,l)=>{bg(t);light(L0);const q=t-ck,k=q>0?back(ck,ck+.14,t):0;const p0=2.6;bad(me,0,.4,0,p0+Math.min(l,ck-A_(24)+.14)*2.5,'12',{pods:1,...HURT(l,q>0?1:.4),...(q>0?{eye:1.45,pupil:.35,m:{w:.05,h:.05,c:0}}:{}),roll:.3*k});if(q>0){const h=me.headC;bang([h.x+.22,h.y-.28,h.z+.05],q,.8);tag('*CLICK*',t,ck,{x:760,y:470,fs:96,r:.1})}shot([.1,1.45,q>0?2.75:3.1],[-.1,1.32,.4],40,{shake:q>0?.02*Math.exp(-q*7):0});fx.capY=.82});
at(A_(25)-.14,(t,l)=>{bg(t);light(L0);const w=.02*Math.sin(l*30);me.set({pos:[0,.9,.4],yaw:0,t,cap:true,pods:1,...HURT(l,.9),roll:.34+w,pitch:.14,head:[0,0,-.55],look:[.8*Math.sin(l*7),0],hL:{b:[.42,.35,.12],pole:[1,.5,0]},hR:{b:[-.34,.5,.25],pole:[-1,.5,0]},fL:{w:[.2,0,.4]},fR:{w:[-.2,0,.42]}});grip(me,'12',0);shot([0,1.3,lerp(3.4,3.1,l)],[-.05,1.12,.4],38)});
at(A_(26)-.14,(t,l)=>{bg(t);light(L0);const k=back(.1,.35,l);him.set({pos:[.36,.97,.1],yaw:-.12,t,...KEEN,m:talk(t,26,26,{c:1,w:.12}),brow:[1,0],hR:{b:[-.26,lerp(.2,.62,k),.34],dir:[0,1,.1],pole:[-1,-.6,0],one:true},hL:hang(him,1)});me.set({pos:[-.55,.88,-.55],yaw:.25,t,cap:true,pods:1,...HURT(l,.9),roll:.36,pitch:.16,head:[0,0,-.55],look:[1,0],hL:{b:[.42,.35,.12],pole:[1,.5,0]},hR:{b:[-.34,.5,.25],pole:[-1,.5,0]}});grip(me,'12',.25);shot([0,1.5,3.35],[-.02,1.25,0],42);score(0,t,w_(26,/already/i))});
// ---- you can't get away from him
const RX=0,RZ=-1.6;const rackAt=(on)=>{sq.visible=true;sq.position.set(RX,0,RZ);bar.visible=true;if(!on)bar.position.set(RX,1.41,RZ-.2)};
at(A_(27)-.14,(t,l)=>{bg(t);light([0,1,-.6]);rackAt();const u=clamp(l/1.5),Z=lerp(1.5,-.55,u);walk(me,lerp(-.5,-.05,u),Z,PI-.2,l*8.5,{g:{cap:true,pods:1,...CROOK(1.1),...FLAT}});shot([.75,1.65,3.1],[-.05,1.15,-.8],40)});
at(A_(28)-.14,(t,l)=>{bg(t);light([0,1,-1.2]);rackAt();const k=back(.05,.32,l);him.set({pos:[lerp(1.6,.4,k),.985,RZ-.72],yaw:.0,roll:.2*k,t,...KEEN,eye:1.3,head:[0,-.1,-.15],look:[-.4,0],hR:{b:[-.42,.62,.4],pole:[-1,.2,0]},hL:hang(him,1)});stand(me,-.42,-.75,2.75,{cap:true,pods:1,...CROOK(1),...st(me)});shot([.35,1.55,lerp(1.75,1.35,ss(0,.9,l))],[.05,1.38,-1.6],40)});
const SQ=(t,l,o={})=>{const d=o.dip||0;me.set({pos:[0,.93-.3*d+(o.up||0),-.75],yaw:0,t,cap:true,pods:1,roll:.13+.05*Math.sin(l*8),pitch:.12+.25*d,fL:{w:[.22,o.up||0,-.75],pitch:(o.up||0)*6,yaw:.3},fR:{w:[-.22,o.up||0,-.75],pitch:(o.up||0)*6,yaw:-.3},hL:{b:[.34,.5,-.1],pole:[1,-1,0],dir:[0,1,0]},hR:{b:[-.34,.5,-.1],pole:[-1,-1,0],dir:[0,1,0]},...o.g});sq.visible=bar.visible=true;sq.position.set(0,0,-1.15);const Q=me.torso.quaternion;bar.position.copy(V(0,.52,-.14).applyQuaternion(Q).add(me.torso.position));bar.quaternion.copy(Q)};
at(A_(29)-.13,(t,l)=>{bg(t);light([0,.8,-.6]);const u=.1*back(.12,.4,l)+.004*Math.sin(l*40);SQ(t,l,{up:u,g:HURT(l,.7)});shot([.7,.42,1.0],[.05,.42,-.72],42);fx.capY=.8;});
at(A_(30)-.13,(t,l)=>{bg(t);light([0,1,-.6]);const k=ss(.05,.3,l);SQ(t,l,{up:.1,dip:.25*ss(.2,.8,l),g:{...HURT(l,.8),lid:k,twitch:.0,head:[-.05,0,-.1+.06*Math.sin(l*12)]}});KS(him,.62,-1.75,-.35,{m:talk(t,30,30,{c:1,w:.12}),head:[.08*Math.sin(l*9),0,0]});shot([.1,1.55,lerp(1.65,1.45,l)],[.1,1.45,-.8],40,{roll:.04*Math.sin(l*8)});fx.capY=.82});
const FZ=-.6;const drink=(t,l,o={})=>{hide(0,1,2,3,4);flat.forEach(f=>f.visible=false);G.mach.visible=false;walk(her,4.7,-3.55,PI,t*8.2+1);light([6,1,-.4],[-1.6,4.2,4]);const X=6.28;me.set({pos:[X-.38,.86,FZ],yaw:PI/2,pitch:.78,roll:0,t,cap:true,capYaw:PI,pods:1,lid:.6,head:[-.35,0,0],m:{w:.05,h:.03,c:0},fL:{w:[X-.5,0,FZ-.14]},fR:{w:[X-.5,0,FZ+.14]},hL:{w:[X+.28,1.17,FZ-.24],dir:[1,0,0]},hR:{w:[X+.28,1.17,FZ+.24],dir:[1,0,0]},...o});if(o.jet!==0)jet.forEach((g,i)=>{g.visible=true;const u=(i/9+l*2.2)%1;g.position.set(lerp(6.70,6.42,u),1.2+.75*u*(1-u)+.09*u,FZ+.02)})};
at(A_(31)-.14,(t,l)=>{drink(t,l,{});shot([lerp(4.9,5.05,l/1.5),1.5,2.35],[6.15,1.18,-.55],42)});
const nk=w_(32,/neck/i);
at(A_(32)-.14,(t,l)=>{const k=back(0,.28,l);drink(t,l,{lid:0,eye:1.25,pupil:.6,look:[-1,0],brow:[.6,.4],head:[-.35,-.5,0]});him.set({pos:[lerp(4.6,5.38,k),.98,FZ-.42],yaw:.95,pitch:.15,roll:-.1*k,t,...KEEN,m:talk(t,32,32,{c:-.3,w:.11}),brow:[.7,.6],head:[.1,0,.06*Math.sin(l*8)],hL:{b:[.3,.42,.42],one:t>nk-.1,dir:[1,.1,.2]},hR:hang(him,-1)});shot([5.35,1.6,lerp(2.65,2.5,l)],[5.88,1.22,-.6],45);fx.capY=.8});
// ---- it spreads
at(A_(33)-.14,(t,l)=>{hide(0,1,2);flat.forEach(f=>f.visible=false);lifter(1,BN[4],t,4.4,2);light([0,1,-.4]);const T=ss(.15,.55,l);const ST={eye:1.12,brow:[.4,.2],m:{w:.06,h:.014,c:-.2}};stand(her,-.62,-.1,.2,{...ST,head:[0,.6*(1-T),0],...st(her)});hold('8',her,0,[0,0,1]);hold('8',her,1,[0,0,1]);stand(N[0],.02,-.65,0,{...ST,head:[0,-.8*(1-T),0],hL:{b:[.0,.28,.3]},hR:{b:[-.05,.36,.3]}});stand(N[2],.66,-.15,-.2,{...ST,head:[0,-.9*(1-T),0],...st(N[2])});hold('22',N[2],0,[0,0,1]);hold('22',N[2],1,[0,0,1]);shot([0,1.5,lerp(4.0,3.6,l)],[0,1.2,-.3],42)});
at(A_(34)-.14,(t,l)=>{hide(0,1,2);flat.forEach(f=>f.visible=false);lifter(1,BN[4],t,4.4,2);light([0,1,-.4]);stand(N[0],0,-.4,0,{eye:1.1,brow:[.3,-.2],m:{w:.08,h:.014,c:-.3},lid:.1,head:[.14*Math.sin(l*7.5),0,.05],hL:{b:[-.05,.3,.3]},hR:{b:[.05,.38,.3],pole:[-1,-.5,0]}});const y=N[0].headC.y;shot([0,y,lerp(1.6,1.0,ss(0,.9,l))],[0,y-.06,-.4],36);tag('OH NO',t,w_(34,/nod/i)+.1,{y:1270,fs:100});fx.capY=.8});
at(A_(35)-.14,(t,l)=>{bg(t);light([0,1.4,1]);const n=l<.13?0:l<.24?1:l<.35?2:3;const g=days[n];g.visible=true;g.position.set(0,1.62,.9);g.scale.setScalar(n===3?lerp(.8,1,back(.35,.55,l)):.8);g.rotation.z=[.05,-.05,.04,-.02][n];shot([0,1.6,3.55],[0,1.5,.9],38);fx.capY=.76});
const GYM=(t,l,sp=5.6)=>{hide(0,1,2,3,4);flat.forEach(f=>f.visible=false);G.mach.visible=false;light([0,1,-.8]);const Z={lid:.97};const C=[[me,0,.35,'12',{pods:1,...CROOK(0)}],[her,-.98,-.25,'8'],[N[0],.98,-.25,'20'],[N[1],-.52,-1.35,'16'],[N[2],.52,-1.35,'22']];C.forEach(([g,X,zz,k,o],i)=>bad(g,X,zz,0,l*sp+(i?i*.25:0),k,{...Z,m:{w:.1,h:.03,c:.8,t:1},brow:[.6,0],...o}))};
at(A_(36)-.12,(t,l)=>{GYM(t,l);shot([0,lerp(1.9,2.35,l/1.5),lerp(3.7,5.5,ss(0,1.3,l))],[0,1.05,-.4],42)});
at(A_(37)-.13,(t,l)=>{GYM(t,l,6);shot([lerp(-1.6,-1.2,l),1.3,2.45],[.05,1.15,-.35],42)});
at(A_(38)-.13,(t,l)=>{GYM(t,l,6);const h=her.headC;shot([-1.0+.12*l,1.55,1.15],[-.9,1.42,-.4],38);fx.capY=.8});
at(A_(39)-.13,(t,l)=>{GYM(t,l,9.5);const u=ss(.28,.8,l);if(l>.28){const o=DB[8][0];o.position.set(lerp(-.7,.12,u),lerp(1.5,1.3,u)+.5*u*(1-u),lerp(-.1,3.0,u));o.rotation.set(l*14,l*9,0)}KS(him,1.5,.55,-.75,{hL:{b:[.4,.75+.15*Math.sin(l*19),.3],one:true,pole:[1,0,0],dir:[0,1,0]},hR:{b:[-.4,.75-.15*Math.sin(l*19),.3],one:true,pole:[-1,0,0],dir:[0,1,0]}});shot([.15,.8,3.75],[.2,1.25,-.3],44,{shake:.008})});
// ---- the new lad
const CHAOS=(t,l)=>{hide(0,1,2,3,4);flat.forEach(f=>f.visible=false);[[her,-1.35,-2.4,'8'],[N[0],1.35,-2.6,'20'],[N[1],-.55,-3.1,'16'],[N[2],.6,-3.3,'22']].forEach(([g,X,Z,k],i)=>bad(g,X,Z,0,l*6+i*.7,k,{lid:.97,m:{w:.1,h:.03,c:.8,t:1}}))};
const GLOW=(x,y,z,k=1)=>{rays.visible=true;rays.position.set(x,y,z);rays.rotation.z=.12*Math.sin(T0*1.2);rays.scale.setScalar(k)};
const CALM={lid:.12,brow:[.1,0],m:{w:.07,h:.013,c:.35}};
at(A_(40)-.16,(t,l)=>{CHAOS(t,l);light([0,1,0]);const u=clamp(l/1.45);walk(lad,lerp(-.7,0,u),lerp(-1.6,.75,u),.28*(1-u),l*8,{g:{pods:true,...CALM}});for(const i of[0,1])hold('14',lad,i,[0,0,1]);shot([0,1.45,3.9],[0,1.12,-.2],38)});
at(A_(41)-.14,(t,l)=>{CHAOS(t,l);light(L0);good(lad,0,.5,0,l*5.2,'14',{pods:true,...CALM});GLOW(0,.3,-.7,.9);shot([.0,1.35,lerp(3.3,3.05,l)],[0,1.15,.5],38)});
at(A_(42)-.14,(t,l)=>{CHAOS(t,l);light(L0);good(lad,0,.5,.0,l*4.2+.6,'14',{pods:true,...CALM});GLOW(0,.3,-.7,.9);shot([lerp(1.35,1.15,l),1.3,2.25],[.04,1.27,.5],38);score(10,t,A_(42)+.15,{bg:'#2fa85a'});});
const lvE=E(43)+.05;
at(A_(43)-.15,(t,l)=>{bg(t);light(L0);const u=ss(.5,1.9,l),tw=.5*Math.max(0,Math.sin(l*(l>1?31:17)))*ss(.6,.9,l);me.set({pos:[0,.9,.4],yaw:0,t,cap:true,pods:1,roll:.2,pitch:.08,head:[0,0,-.24+.03*Math.sin(l*26)*u],lid:0,eye:lerp(1.05,1.4,u),pupil:lerp(.9,.45,u),brow:[lerp(.1,1,u),lerp(.5,-.1,u)],look:[lerp(-.9,.0,ss(1.15,1.35,l)),0],twitch:tw,m:{w:lerp(.05,.12,u),h:lerp(.013,.02,u),c:lerp(-.8,1,ss(1.2,1.8,l))},sweat:.7*u,...st(me)});const h=me.headC;shot([h.x,1.6,lerp(2.1,1.18,ss(0,1.9,l))],[h.x*.9,h.y-.02,.4],38,{shake:.003*u});fx.vig=.7*u;fx.capY=.82});
at(A_(44)-.12,(t,l)=>{CHAOS(t,l);light(L0);good(lad,-.28,.6,.08,l*5.2+1,'14',{pods:true,...CALM});const u=clamp(l/.95);walk(me,lerp(1.05,.62,u),lerp(-2.6,-.2,u),-.15,l*9.5,{st:.36,g:{cap:true,pods:1,...CROOK(.7),...KEEN,look:[-.6,0]}});shot([.12,1.5,3.7],[.1,1.18,.3],38)});
const pul=w_(45,/out/i)-.1;
at(A_(45)-.13,(t,l)=>{CHAOS(t,l);light(L0);const r=ss(0,.7,l),k=ss(pul,pul+.3,t);good(lad,-.3,.4,.05,Math.min(l,1)*5+1,'14',{pods:t<pul?true:1,...CALM,...(k>.05?{lid:0,eye:lerp(1,1.25,k),pupil:lerp(1,.6,k),look:[k,0],brow:[.8,.4],m:{w:.06,h:.02,c:-.3}}:{})});const e=ear(lad);
 me.set({pos:[.45,.93,.3],yaw:-1.15,pitch:.12,roll:.05,t,cap:true,pods:1,...KEEN,head:[0,-.1,0],look:[.1,0],hL:{w:[lerp(lerp(.35,e.x+.09,r),e.x+.25,k),lerp(lerp(1.1,e.y-.02,r),e.y+.05,k),lerp(.6,e.z+.05,r)+.12*k],dir:[-1,.15,0],face:[0,0,1],pole:[0,-1,.3]},hR:hang(me,-1,.1)});if(t>=pul){bud.visible=true;bud.position.copy(me.wrist[0]).add(V(-.075,.02,.02));bud.rotation.set(0,0,.3)}shot([.03,1.58,lerp(3.1,2.7,l/1.6)],[.05,1.38,.35],46);fx.capY=.76});
at(A_(46)-.13,(t,l)=>{CHAOS(t,l);light(L0);TIP(me,46,t,l,{cap:true,pods:1,roll:.1})});
// ---- the poster, and a proud teacher
at(E(46)+.22,(t,l)=>{light([0,1,-2],[2,4,4]);hide(0,1,2,3,4);flat.forEach(f=>f.visible=false);const u=ss(.35,.8,l);stand(me,.42,-2.0,-.55,{cap:true,pods:1,...KEEN,look:[-.4,0],roll:.08,hR:hang(me,-1),hL:{b:[.24,.42,.3],dir:[-.2,1,.1]}});stand(lad,-.42,-1.7,lerp(.7,2.75,ss(.3,.5,l)-ss(.85,.98,l)),{pods:1,...FLAT,lid:0,eye:1.2,pupil:.6,brow:[.7,.5],look:[lerp(.2,.9,u),lerp(0,.9,u)],head:[-.22*u*(l<.9?1:0),.1,0],m:{w:.05,h:.014,c:-.6},...st(lad)});for(const i of[0,1])hold('14',lad,i,[0,0,1]);shot([0,1.75,lerp(1.5,1.15,l)],[0,1.72,-2.4],40);fx.capOff=l>.15});
at(E(46)+1.42,(t,l)=>{bg(t);light(L0);const w=ss(.55,.85,l),s=Math.sin(l*7);him.set({pos:[0,.98,.3],yaw:0,t,lid:.12,eye:1.2,pupil:.95,brow:[1,.85],m:{w:.1,h:.016,c:.75+.2*s},tears:.8,head:[-.06,0,.12],look:[-.2,.15],hL:{b:[.02,.44,.27],pole:[1,-.6,0],dir:[-1,.25,.1]},hR:w>.02?{b:[lerp(-.38,-.15,w)+.02*Math.sin(l*16)*w,lerp(.15,.86,w),lerp(.1,.33,w)],dir:[.4,1,0],one:true,pole:[-1,-.4,0]}:hang(him,-1)});const y=him.headC.y;shot([0,y-.08,lerp(2.15,1.8,ss(0,1.7,l))],[0,y-.12,.3],38);tag('SO PROUD',t,E(46)+2.0,{y:1610,fs:110});fx.capOff=true});
S.push([TOTAL,null]);
const fx={};
// ---- captions ----
const caps=[];{let cur=null;const flush=()=>{if(cur)caps.push(cur);cur=null};for(const w of WD){const tx=w.w.replace(/["]/g,'').toUpperCase().replace(/(\d)S/,'$1s');const j=cur&&cur.p===w.p&&!/[.,?]$/.test(cur.x)&&(cur.x+' '+tx).length<=11&&(cur.e-cur.s<.34||w.e-w.s<.14);if(j){cur.x+=' '+tx;cur.e=w.e}else{flush();cur={x:tx,s:w.s,e:w.e,p:w.p}}}flush();caps.forEach((c,i)=>{const n=caps[i+1];c.x=c.x.replace(/([^.])[.,]$/,'$1');c.end=n?Math.min(n.s,c.e+.28):c.e+.3;const cut=S.find(q=>q[1]&&q[0]>c.e-.2&&q[0]<c.end);if(cut&&n)c.end=Math.max(cut[0],c.s+.12)})}
window.caps=caps;
const rr=(a,b,w,h,q)=>{x.beginPath();x.roundRect(a,b,w,h,q)};
function overlay(t){
 const g=x.createRadialGradient(W/2,H*.46,H*.3,W/2,H*.5,H*.66);g.addColorStop(0,'rgba(10,12,24,0)');g.addColorStop(1,`rgba(10,12,24,${.42+(fx.vig||0)*.5})`);x.fillStyle=g;x.fillRect(0,0,W,H);
 for(const h of hud){x.save();x.translate(h.x,h.y);x.rotate(h.r);x.scale(h.k,h.k);x.font=`${h.fs}px Archivo`;const w=x.measureText(h.txt).width+72,hh=h.fs*1.55;if(h.tail){x.fillStyle=h.bg;x.beginPath();x.moveTo(h.tail*w*.18-34,hh/2-14);x.lineTo(h.tail*w*.18+34,hh/2-14);x.lineTo(h.tail*w*.30,hh/2+74);x.fill()}x.fillStyle='rgba(0,0,0,.35)';rr(-w/2+7,-hh/2+10,w,hh,24);x.fill();x.fillStyle=h.bg;rr(-w/2,-hh/2,w,hh,24);x.fill();x.lineWidth=7;x.strokeStyle='#fff';x.stroke();x.fillStyle=h.fg;x.textAlign='center';x.textBaseline='middle';x.fillText(h.txt,0,h.fs*.06);x.restore()}
 if(batt>0){const L=1-batt,X=W/2,Y=330;x.save();x.translate(X,Y);x.lineWidth=16;x.strokeStyle='#fff';x.fillStyle='#16202c';rr(-190,-80,380,160,26);x.fill();x.stroke();x.fillStyle='#fff';rr(200,-32,26,64,8);x.fill();x.fillStyle='#d8483e';rr(-172,-62,Math.max(8,344*(.22*L+.0)),124,12);x.fill();x.fillStyle='#fff';x.font='84px Archivo';x.textAlign='center';x.textBaseline='middle';x.fillText(Math.round(12*L)+'%',0,6);x.restore()}
 const c=caps.find(c=>t>=c.s-.02&&t<c.end);if(c&&!fx.capOff){const k=.86+.14*back(0,.12,t-c.s+.02);x.save();x.translate(W/2,H*(fx.capY||.685));x.rotate(-.02);let fs=124*(fx.capS||1);x.font=`${fs}px Archivo`;const w=x.measureText(c.x).width;if(w>W*.86)fs*=W*.86/w;x.scale(k,k);x.font=`${fs}px Archivo`;x.textAlign='center';x.textBaseline='middle';x.lineJoin='round';x.lineWidth=fs*.3;x.strokeStyle='#0b0d14';x.strokeText(c.x,0,fs*.055);x.strokeText(c.x,0,0);x.fillStyle='#fff';x.fillText(c.x,0,0);x.restore()}}
window.shotStarts=S.map(s=>s[0]);
window.frame=(n,q=.95,type='image/jpeg')=>{const t=n/FPS+1e-4;T0=t;hud.length=0;batt=0;fx.vig=0;fx.capY=0;fx.capS=1;fx.capOff=false;
 [...CAST,...N].forEach(g=>g.reset());BN.forEach(b=>b.rest());PROPS.forEach(o=>{o.visible=false;o.scale.setScalar(o===cans?1.1:1)});flat.forEach((f,i)=>{f.visible=true;f.position.x=[0,1.3,-2.3][i]});rack.visible=true;Object.values(RK).forEach(g=>g.visible=true);G.clock.visible=false;G.mach.visible=true;G.leaf.rotation.y=0;sun.castShadow=true;hemi.intensity=1.75;sun.intensity=2.3;
 let i=S.length-2;while(i>0&&t<S[i][0])i--;S[i][1](t,t-S[i][0],(t-S[i][0])/(S[i+1][0]-S[i][0]));G.front.visible=cam.position.z<6.4;r.render(sc,cam);x.drawImage(r.domElement,0,0);if(!window.NOHUD)overlay(t);return type?c2.toDataURL(type,q):0};
document.fonts.load('80px Archivo').then(()=>{window.ready=1});

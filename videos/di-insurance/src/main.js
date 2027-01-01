import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';import {SPEC,make as makeBike} from './bikes.js';
import * as T from 'three';import {Guy,V,lerp,clamp,ss,back,mesh,box,cyl,ico,mat,glow,seg} from './rig.js';import {gym,Bench,sign} from './gym.js';
const TL=window.TL,P=TL.phrases,WD=TL.words,ENV=TL.env,FPS=30,PI=Math.PI;
const W=1080,H=1920;const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setPixelRatio(1);r.setSize(W,H);r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;
const sc=new T.Scene();sc.background=new T.Color('#cfd8df');const cam=new T.PerspectiveCamera(40,W/H,.03,60);
const hemi=new T.HemisphereLight('#ffffff','#7b7f8c',1.75);sc.add(hemi);const sun=new T.DirectionalLight('#fff1dc',2.3);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);sun.shadow.bias=-.0006;sun.shadow.normalBias=.02;Object.assign(sun.shadow.camera,{left:-4,right:4,top:4,bottom:-4,near:.5,far:20});sc.add(sun,sun.target);
const G=gym(sc);const BN=[0,-2.5,2.2,-5,5].map((x,i)=>new Bench(sc,x,0,['#d8483e','#2f6fd0','#2f9c95','#f0b429','#8a5bd6'][i]));const B0=BN[0];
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


// ---- drawn picture on a panel
const pic=(w,h,k,f)=>{const c=document.createElement('canvas');c.width=w*k;c.height=h*k;const x=c.getContext('2d');f(x,c.width,c.height,{ln:(cl,wd,p)=>{x.lineCap=x.lineJoin='round';x.strokeStyle=cl;x.lineWidth=wd;x.beginPath();p.forEach((q,i)=>i?x.lineTo(...q):x.moveTo(...q));x.stroke()},dot:(cl,X,Y,r)=>{x.fillStyle=cl;x.beginPath();x.arc(X,Y,r,0,7);x.fill()}});const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=16;return new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:t}))};
// the photo on the gym wall. look at the top corners
const photo=prop();photo.add(box(1.5,1.9,.05,'#f0b429',[0,0,-.03]),pic(1.4,1.8,600,(x,W,H,d)=>{x.fillStyle='#fdf6e6';x.fillRect(0,0,W,H);x.fillStyle='#d8483e';x.fillRect(0,0,W,170);x.fillStyle='#fff';x.textAlign='center';x.textBaseline='middle';x.font='88px Archivo';x.fillText('GYM LEGEND',W/2,92);x.fillStyle='#8fd0ea';x.fillRect(50,210,W-100,660);x.save();x.beginPath();x.rect(50,210,W-100,660);x.clip();
 d.ln('#28a69d',250,[[W/2,900],[W/2,770]]);for(const s of[1,-1])d.ln('#f0be98',62,[[W/2+s*150,800],[W/2+s*215,650],[W/2+s*165,440]]);d.dot('#f0be98',W/2,600,105);d.ln('#d8483e',90,[[W/2-65,530],[W/2+65,530]]);for(const s of[1,-1]){d.dot('#fff',W/2+s*38,600,28);d.dot('#111',W/2+s*38,602,12)}d.ln('#5d1512',18,[[W/2-45,655],[W/2,672],[W/2+45,655]]);
 d.ln('#d5dbe0',20,[[0,430],[W,430]]);for(const s of[1,-1]){d.ln('#22262c',60,[[W/2+s*335,330],[W/2+s*335,530]]);d.ln('#d99a6c',100,[[W/2+s*85,190],[W/2+s*85,385]]);d.ln('#d99a6c',70,[[W/2+s*60,425],[W/2+s*110,425]])}x.restore();
 x.fillStyle='#16202c';x.font='150px Archivo';x.fillText('100KG',W/2,960);x.fillStyle='#d8483e';x.font='76px Archivo';x.fillText('"ALL HIM"',W/2,1046)}));
// ---- a piano
const piano=prop();piano.add(box(1.5,.95,.42,'#4a2618',[0,.1,-.1]),box(1.56,.06,.5,'#6b3a1e',[0,.6,-.08]),box(1.5,.12,.34,'#4a2618',[0,-.12,.22]),box(1.36,.03,.22,'#ffffff',[0,-.045,.26]),box(1.3,.34,.02,'#6b3a1e',[0,.28,.12]));for(let i=0;i<17;i++)if(i%7!==2&&i%7!==6)piano.add(box(.038,.03,.13,'#111318',[-.62+i*.0775,-.02,.22]));for(let i=1;i<18;i++)piano.add(box(.005,.032,.22,'#b8bcc4',[-.68+i*.0756,-.044,.262]));for(const s of[1,-1])piano.add(box(.1,.5,.1,'#6b3a1e',[s*.68,-.35,.3]));
const phone=prop();phone.add(box(.085,.16,.014,'#16202c'),mesh(new T.PlaneGeometry(.074,.145),glow('#5fe0c8'),[0,0,.009]));
const conf=[...Array(46)].map((_,i)=>{const g=prop();const m=mesh(new T.PlaneGeometry(.055,.035),new T.MeshBasicMaterial({color:['#f0b429','#d8483e','#2fa85a','#2f6fd0','#e0559b','#fff'][i%6],side:2}));m.castShadow=m.receiveShadow=false;g.add(m);return g});
const party=(q,c,sp=1.5)=>conf.forEach((g,i)=>{const a=i*2.39,h=(i*37%46)/46;g.visible=true;g.position.set(c[0]+Math.cos(a)*sp*(.3+.7*h),c[1]+((h*7.3+5-q*(.7+.5*h))%2.3),c[2]+Math.sin(a)*sp*.7);g.rotation.set(q*6+i,q*5+i*2,i)});
// ---- the competition hall
const hall=prop();{const h=hall,nv='#1c2550';h.add(box(12,.1,7,'#2b335c',[0,-.05,.4]),box(14,.1,9,'#12172e',[0,-.35,8]),box(14,6,.1,nv,[0,3,-3.2]),box(16,7,.1,'#10152b',[0,3,11.5]),box(12,.3,.06,'#f0b429',[0,-.15,3.9]));for(let i=0;i<19;i++)h.add(cyl(.34,.34,5.6,i%2?'#a52a3a':'#8a2030',[-6.1+i*.68,2.8,-3.0],[0,0,0],7));for(const s of[1,-1])h.add(box(.1,6,16,nv,[s*6.8,3,4]));
 const a=sign(2.3,.95,'BENCH\nCHAMPIONSHIP','#16202c','#f0b429');a.position.set(0,3.2,-2.55);h.add(a);h.traverse(o=>{o.castShadow=false})}
const beams=prop();for(const[X,r]of[[-2.1,.45],[2.1,-.45],[0,0]]){const m=mesh(new T.CylinderGeometry(.08,.85,5.4,14,1,true),new T.MeshBasicMaterial({color:'#fff3c4',transparent:true,opacity:.07,depthWrite:false}),[X*.6,2.7,-1.95],[0,0,r]);m.castShadow=m.receiveShadow=false;beams.add(m)}
const lamps=[-1,0,1].map(i=>{const g=prop();const off=cyl(.17,.17,.06,'#3a2226',[0,0,0],[PI/2,0,0],18),on=mesh(new T.CylinderGeometry(.17,.17,.07,18),glow('#ff2d2d'),[0,0,.01],[PI/2,0,0]),hal=mesh(new T.CircleGeometry(.34,24),new T.MeshBasicMaterial({color:'#ff4a3a',transparent:true,opacity:.35,depthWrite:false}),[0,0,.05]);on.castShadow=hal.castShadow=false;g.add(box(.46,.46,.05,'#16202c',[0,0,-.03]),off,on,hal);g.on=v=>{on.visible=hal.visible=v};g.position.set(i*.55,2.35,-2.5);return g});
const table=prop();table.add(box(1.5,.07,.6,'#6b3a1e',[0,.76,0]),box(1.44,.72,.04,'#d8483e',[0,.38,.27]));{const s=sign(.8,.26,'JUDGE','#16202c','#fff');s.position.set(0,.45,.31);table.add(s)}
const cup=prop();cup.add(mesh(new T.CylinderGeometry(.16,.07,.24,9),'#f0b429',[0,.3,0]),cyl(.03,.03,.12,'#f0b429',[0,.13,0]),box(.2,.09,.2,'#16202c',[0,.04,0]));for(const s of[1,-1])cup.add(mesh(new T.TorusGeometry(.075,.018,5,9),'#f0b429',[s*.17,.32,0]));
const banner=prop();{const b=pic(1.9,.72,420,(x,W,H)=>{x.fillStyle='#fffdf4';x.fillRect(0,0,W,H);x.textAlign='center';x.textBaseline='middle';x.fillStyle='#d8483e';x.font='118px Archivo';x.fillText("THAT'S MY",W/2,95);x.fillStyle='#2f6fd0';x.fillText('GRANDSON',W/2,220);x.fillStyle='#e0559b';for(const X of[52,W-52]){x.beginPath();x.arc(X-13,H/2-8,17,0,7);x.arc(X+13,H/2-8,17,0,7);x.fill();x.beginPath();x.moveTo(X-29,H/2);x.lineTo(X+29,H/2);x.lineTo(X,H/2+36);x.fill()}});b.material.side=2;banner.add(b,box(1.94,.76,.012,'#fffdf4',[0,0,-.012]))}
const folk=[...Array(24)].map((_,i)=>{const g=prop();const c=['#2f9c95','#d8483e','#8a5bd6','#f0b429','#2f6fd0','#e0559b','#dfe4e8'][i*3%7],s=['#e8b48c','#8d5a3b','#d99a6c','#f2c9a8'][i%4],hr=['#2a1a12','#6b3a1e','#c9632e','#1d1a1a','#d9b04a'][i%5];g.add(cyl(.2,.25,.8,c,[0,.4,0]),ico(.17,s,[0,1.02,0],[1,1.15,1]),mesh(new T.SphereGeometry(.185,8,5,0,PI*2,0,PI/2),hr,[0,1.06,.02]));for(const q of[1,-1])g.add(ico(.04,mat('#fff',{emissive:'#555'}),[q*.062,1.05,-.15]),ico(.017,glow('#111'),[q*.062,1.05,-.187]));g.ar=[1,-1].map(q=>{const a=new T.Group();a.position.set(q*.22,.74,0);a.add(cyl(.045,.05,.5,s,[0,.25,0]));g.add(a);return a});return g});
const nan=new Guy(sc,{shirt:'#b08ad8',shorts:'#6a4d8c',pants:'#6a4d8c',hair:'#e9e9ee',brow:'#c9c9d2',style:'curly',skin:'#f0c4a4',nose:'#e0a586',sh:.17,torso:.5,leg:.36,shin:.36,arm:.27,fore:.27,shoes:'#e0559b',long:true});{for(const s of[1,-1])nan.head.add(mesh(new T.TorusGeometry(.066,.009,6,14),'#d8483e',[s*.07,.15,.2]));nan.head.add(box(.03,.01,.01,'#d8483e',[0,.15,.205]))}
const judge=new Guy(sc,{shirt:'#22262c',shorts:'#22262c',pants:'#22262c',long:true,suit:'#d8483e',hair:'#8b8f98',brow:'#6b6f78',style:'buzz',stache:'#8b8f98',stacheScale:1.2,skin:'#e8b48c',sh:.22,shoes:'#111318'});CAST.push(nan,judge);
const pl=prop();pl.add(cyl(.235,.235,.055,'#d8483e',[0,0,0],[0,0,PI/2],12),cyl(.05,.05,.06,'#22262c',[0,0,0],[0,0,PI/2],10));
const cone=prop();{const m=mesh(new T.CylinderGeometry(.18,.62,4.6,20,1,true),new T.MeshBasicMaterial({color:'#fff3c4',transparent:true,opacity:.2,side:2,depthWrite:false}),[0,2.3,0]),f=mesh(new T.CircleGeometry(.62,24),new T.MeshBasicMaterial({color:'#fff3c4',transparent:true,opacity:.5,depthWrite:false}),[0,.012,0],[-PI/2,0,0]);m.castShadow=m.receiveShadow=f.castShadow=false;cone.add(m,f)}
const btn=prop();btn.add(cyl(.09,.1,.04,'#16202c',[0,.02,0],[0,0,0],14),cyl(.065,.065,.04,'#ff2d2d',[0,.05,0],[0,0,0],14));
// ---- the squat rack. he stands in front of it, facing us
const cage=prop();for(const q of[1,-1])cage.add(box(.08,2.25,.08,'#d8483e',[q*.5,1.12,-.55]),box(.08,2.25,.08,'#d8483e',[q*.5,1.12,-1.25]),box(.07,.07,1.1,'#33383f',[q*.5,.035,-.75]),box(.06,.06,.7,'#d8483e',[q*.5,2.2,-.9]),box(.09,.05,.16,'#f0b429',[q*.5,1.4,-.47]),box(.09,.1,.03,'#f0b429',[q*.5,1.45,-.4]));cage.add(box(1.06,.09,.08,'#d8483e',[0,2.2,-.55]),box(1.06,.07,.07,'#33383f',[0,2.2,-1.25]));
{const g=sign(.62,.17,'SQUATS','#16202c','#f0b429');g.position.set(0,2.2,-.5);cage.add(g)}
const PC=['#d8483e','#2f6fd0','#f0b429','#2fa85a','#8a5bd6'];
const plate=(c,r=.235)=>{const g=new T.Group();g.add(cyl(r,r,.046,c,[0,0,0],[0,0,PI/2],14),cyl(r*.62,r*.62,.05,'#22262c',[0,0,0],[0,0,PI/2],14),cyl(.05,.05,.056,'#cfd5db',[0,0,0],[0,0,PI/2],10));return g};
const SB=prop();SB.add(cyl(.016,.016,1.3,'#d5dbe0',[0,0,0],[0,0,PI/2]),cyl(.026,.026,.42,'#d5dbe0',[.82,0,0],[0,0,PI/2]),cyl(.026,.026,.42,'#d5dbe0',[-.82,0,0],[0,0,PI/2]));SB.p=[1,-1].map(q=>PC.map((c,i)=>{const g=plate(c);g.position.x=q*(.65+i*.056);SB.add(g);return g}));
const load=(a,b=a)=>{SB.p[0].forEach((g,i)=>g.visible=i<a);SB.p[1].forEach((g,i)=>g.visible=i<b)};
const racked=(a,b)=>{cage.visible=SB.visible=true;SB.position.set(0,1.45,-.47);SB.rotation.set(0,0,0);load(a,b)};
const PL=PC.map(c=>{const g=prop();g.add(plate(c));return g});
const giant={sh:.37,torso:.76,arm:.38,fore:.36,leg:.52,shin:.52,r:1.65};
const big=new Guy(sc,{shirt:'#e5532d',vest:true,shorts:'#1c1e24',hair:'#d9b04a',brow:'#a87f2a',skin:'#d99a6c',nose:'#c07f52',...giant,head:1.12,style:'flat',shoes:'#e5532d'});
const NAN=new Guy(sc,{shirt:'#b08ad8',vest:true,shorts:'#6a4d8c',hair:'#e9e9ee',brow:'#c9c9d2',style:'curly',skin:'#f0c4a4',nose:'#e0a586',...giant,sh:.42,torso:.84,r:1.85,leg:.56,shin:.56,head:1.2,shoes:'#e0559b'});
{for(const q of[1,-1])NAN.head.add(mesh(new T.TorusGeometry(.066,.009,6,14),'#d8483e',[q*.07,.15,.2]));NAN.head.add(box(.03,.01,.01,'#d8483e',[0,.15,.205]))}
const ME={hair:'#3b261c',skin:'#f0be98',nose:'#dd9c76',sh:.195,style:'short',cap:'#d8483e',stache:'#2a1a12',hat:'#4a3a2c'};
const stf=new Guy(sc,{...ME,shirt:'#2f6fd0',shorts:'#252b3a',cap:'#2f6fd0'});{const g=sign(.24,.085,'STAFF','#fff','#2f6fd0');g.position.set(0,.36,.145);stf.torso.add(g)}
const mgr=new Guy(sc,{...ME,shirt:'#22262c',long:true,suit:'#d8483e',shorts:'#252b3a'});
const skinny=g=>g.legs.forEach(l=>[l.th,l.sn].forEach(m=>{m.scale.x=m.scale.z=.5}));
const badge=prop();{const b=sign(.2,.075,'MANAGER','#f0b429','#16202c');badge.add(b)}
const shed=prop();shed.add(box(1.15,1.75,1,'#9a6a3c',[0,.88,0]));for(let i=0;i<8;i++)shed.add(box(.012,1.75,.02,'#7a5029',[-.5+i*.143,.88,.505]));shed.add(box(.46,1.3,.03,'#6b4322',[0,.66,.51]),box(.05,.05,.05,'#f0b429',[.16,.68,.54]));for(const q of[1,-1])shed.add(box(.8,.06,1.15,'#4b5563',[q*.31,1.97,0],[0,0,-q*.62]));shed.add(box(.62,.3,.96,'#9a6a3c',[0,1.86,0]));
const goat=prop();{const w='#efeadb',d='#6b5a44';goat.add(ico(.3,w,[0,.62,0],[.72,.78,1.25]));for(const a of[1,-1])for(const b of[1,-1])goat.add(cyl(.035,.03,.42,w,[a*.12,.22,b*.22]),box(.075,.06,.09,d,[a*.12,.03,b*.22+.01]));goat.add(cyl(.09,.12,.34,w,[0,.86,.32],[.5,0,0]));const h=goat.h=new T.Group();h.position.set(0,1.04,.42);h.add(ico(.13,w,[0,0,0],[.85,.95,1]),box(.13,.11,.2,w,[0,-.03,.14]),box(.05,.02,.02,'#d98a8a',[0,.0,.245]));for(const q of[1,-1])h.add(mesh(new T.ConeGeometry(.03,.26,5),d,[q*.06,.19,-.05],[-.5,0,-q*.2]),box(.14,.05,.02,w,[q*.16,.05,-.02],[0,0,-q*.35]),ico(.042,mat('#fff',{emissive:'#555'}),[q*.075,.05,.09]),box(.034,.012,.012,glow('#111'),[q*.079,.05,.13]));const j=goat.j=new T.Group();j.position.set(0,-.09,.06);j.add(box(.11,.03,.18,'#c9b99a',[0,-.015,.08]),mesh(new T.ConeGeometry(.04,.16,5),w,[0,-.1,.12],[PI,0,0]));h.add(box(.1,.012,.16,'#5d1512',[0,-.088,.14]),j);goat.add(h)}
const shirt=prop();{shirt.add(box(.44,.5,.05,'#2f6fd0',[0,0,0]),box(.2,.15,.05,'#2f6fd0',[.29,.17,0],[0,0,.55]),box(.2,.15,.05,'#2f6fd0',[-.29,.17,0],[0,0,-.55]));const g=sign(.3,.11,'STAFF','#fff','#2f6fd0');g.position.set(0,.04,.05);shirt.add(g)}
const eom=prop();eom.add(box(1.5,1.9,.05,'#f0b429',[0,0,-.03]),pic(1.4,1.8,600,(x,W,H,d)=>{x.fillStyle='#fdf6e6';x.fillRect(0,0,W,H);x.fillStyle='#2f6fd0';x.fillRect(0,0,W,230);x.fillStyle='#fff';x.textAlign='center';x.textBaseline='middle';x.font='92px Archivo';x.fillText('EMPLOYEE',W/2,72);x.fillText('OF THE MONTH',W/2,168);x.fillStyle='#8fd0ea';x.fillRect(80,270,W-160,570);x.save();x.beginPath();x.rect(80,270,W-160,570);x.clip();
 d.ln('#2f6fd0',300,[[W/2,1000],[W/2,850]]);d.ln('#f0be98',90,[[W/2,720],[W/2,660]]);x.fillStyle='#f0be98';x.beginPath();x.ellipse(W/2,560,125,150,0,0,7);x.fill();d.ln('#2f6fd0',95,[[W/2-90,440],[W/2+90,440]]);d.ln('#1f4e9c',30,[[W/2-120,488],[W/2+120,488]]);for(const s of[1,-1]){d.dot('#fff',W/2+s*48,555,34);d.dot('#111',W/2+s*48,560,13);d.ln('#f0be98',18,[[W/2+s*48-30,532],[W/2+s*48+30,532]])}d.ln('#5d1512',16,[[W/2-52,662],[W/2,646],[W/2+52,662]]);x.restore();
 x.fillStyle='#16202c';x.font='70px Archivo';x.fillText('"I ONLY CAME',W/2,910);x.fillText('TO SQUAT"',W/2,1000)}));
const towel=prop();towel.add(box(.5,.36,.03,'#ffffff',[0,-.14,.02]),box(.5,.04,.034,'#2f6fd0',[0,-.26,.02]));
const tree=prop();tree.add(cyl(.07,.07,.3,'#6b3a1e',[0,.15,0]));[[.62,.8,.6],[.5,.7,1.05],[.36,.6,1.5]].forEach(([r,h,y])=>tree.add(mesh(new T.ConeGeometry(r,h,8),'#2f8a4a',[0,y,0])));tree.add(mesh(new T.OctahedronGeometry(.12,0),glow('#ffe27a'),[0,1.88,0]));for(let i=0;i<22;i++){const a=i*2.4,y=.35+i*.062,r=.62*(1-(y-.2)/1.75)+.02;tree.add(ico(.045,glow(['#ff4a3a','#f0b429','#5fb4ff','#fff'][i%4]),[Math.cos(a)*r,y,Math.sin(a)*r]))}
const santa=prop();santa.add(cyl(.185,.19,.07,'#fff',[0,0,0],[0,0,0],12),mesh(new T.ConeGeometry(.175,.34,10),'#d8483e',[.02,.18,-.01],[-.12,0,-.16]),ico(.05,'#fff',[.075,.35,-.03]));
CAST.push(big,NAN,stf,mgr);
const noSh=g=>g.traverse(o=>{o.castShadow=false});
const rnd=(i,k=1)=>{const n=Math.sin(i*127.1+k*311.7)*43758.5453;return n-Math.floor(n)};
// ---- the man in the dressing gown
const specs=(g,c)=>{for(const q of[1,-1])g.head.add(mesh(new T.TorusGeometry(.066,.009,6,14),c,[q*.07,.15,.2]));g.head.add(box(.03,.012,.012,c,[0,.15,.205]))};
const robe=(g,c,tr,o={})=>{const R=g.o.r,t=g.o.torso,h=o.h||.62;g.torso.add(mesh(new T.CylinderGeometry(.92,1.35,h,9,1,true),mat(c,{side:2}),[0,-h/2+.05,0],[0,PI/8,0],[g.o.sh*1.02,1,.31*R]),mesh(new T.CylinderGeometry(1.34,1.38,.05,9,1,true),mat(tr,{side:2}),[0,-h+.06,0],[0,PI/8,0],[g.o.sh*1.03,1,.313*R]));
 if(o.belt){g.torso.add(mesh(new T.CylinderGeometry(.99,.99,.06,9),tr,[0,.09,0],[0,PI/8,0],[g.o.sh*.99,1,.145*R]),box(.04,.26,.02,tr,[.04,-.06,.17*R],[-.12,0,.12]),box(.04,.22,.02,tr,[-.035,-.04,.17*R],[-.12,0,-.14]));for(const q of[1,-1])g.torso.add(box(.055,t*.92,.03,tr,[q*.06,t*.58,.142*R],[-.02,0,-q*.17]));g.torso.add(box(.1,.14,.02,tr,[.13,t*.25,.13*R]))}};
const RB='#8a2f4b',RT='#f3d3b0';
const mkHost=(o={})=>{const g=new Guy(sc,{shirt:RB,long:true,shorts:RB,shoes:'#6fb1dd',hair:'#8b8f98',brow:'#6b6f78',stache:'#8b8f98',stacheScale:1.2,style:'buzz',skin:'#f2c4a0',nose:'#e29f80',sh:.22,r:1.1,torso:.57,...o});specs(g,'#2b303a');return g};
const host=mkHost({pants:RB});robe(host,RB,RT,{belt:1});for(const f of host.legs)f.ft.add(ico(.045,'#ffffff',[0,.1,.13]));
const hostH=mkHost({shirt:'#f0b429',long:false,shorts:'#2f6fd0'}),hostW=mkHost({shirt:'#22262c',shorts:'#22262c',pants:'#22262c',suit:'#8a5bd6',shoes:'#111318'}),hostX=mkHost({shirt:'#2fa85a',shorts:'#4b5563',pants:'#4b5563'});
const mkWife=(o={})=>new Guy(sc,{shirt:'#7fc7bd',long:true,shorts:'#7fc7bd',shoes:'#e0559b',hair:'#b5602c',brow:'#8a4420',style:'long',skin:'#f0be98',nose:'#dd9c76',sh:.175,torso:.52,leg:.41,shin:.41,r:.92,...o});
const wife=mkWife({pants:'#7fc7bd'});robe(wife,'#7fc7bd','#ffffff',{h:.7});for(const[X,Y,Z]of[[-.12,.3,.12],[0,.34,.12],[.12,.3,.12],[-.16,.34,-.01],[0,.38,0],[.16,.34,-.01],[-.17,.2,-.06],[.17,.2,-.06]])wife.head.add(cyl(.042,.042,.1,'#e0559b',[X,Y,Z],[0,0,PI/2],8),cyl(.046,.046,.02,'#ff9ccd',[X,Y,Z],[0,0,PI/2],8));
const wifeH=mkWife({shirt:'#e0559b',long:false,shorts:'#ffffff'}),wifeW=mkWife({shirt:'#ffffff',shorts:'#ffffff'}),wifeX=mkWife({shirt:'#d8483e',shorts:'#2b2540',pants:'#2b2540'});robe(wifeW,'#ffffff','#f4f0e6',{h:.82});wifeW.head.add(mesh(new T.CylinderGeometry(.2,.34,.72,10,1,true,PI*.55,PI*.9),mat('#ffffff',{side:2}),[0,.0,-.02]),mesh(new T.TorusGeometry(.17,.022,6,14),'#ffd1ea',[0,.3,0],[PI/2,0,0]));
const ME2={shirt:'#28a69d',shorts:'#252b3a',hair:'#3b261c',skin:'#f0be98',nose:'#dd9c76',sh:.195,style:'short',cap:'#d8483e'};
const meR=new Guy(sc,{...ME2,shirt:RB,long:true,shorts:RB});robe(meR,RB,RT,{belt:1});
CAST.push(host,hostH,hostW,hostX,wife,wifeH,wifeW,wifeX,meR);
// ---- his kitchen
const kit=prop();{const a=new T.Group(),w='#cfe6dc',c='#5f9c8c';a.add(box(9,.1,8,'#d9c2a0',[0,-.05,.8]),box(9,3.2,.1,w,[0,1.6,-2.1]));for(let i=0;i<30;i++)a.add(box(.012,.02,6,'#c4aa85',[-4.4+i*.3,-.005,.8]));for(let i=0;i<24;i++)for(let j=0;j<3;j++)a.add(box(.28,.18,.02,(i+j)%2?'#ffffff':'#eef6f2',[-3.5+i*.3,1.06+j*.2,-2.03]));
 a.add(box(7,.86,.6,c,[0,.43,-1.75]),box(7.1,.06,.68,'#8a5a32',[0,.92,-1.73]));for(let i=0;i<9;i++)a.add(box(.68,.66,.02,'#6fb09f',[-2.9+i*.74,.46,-1.44]),box(.16,.025,.03,'#f0b429',[-2.9+i*.74,.7,-1.42]));
 for(const X of[-2.05,-1.25,1.25,2.05])a.add(box(.76,.75,.36,c,[X,2.2,-1.9]),box(.66,.65,.02,'#6fb09f',[X,2.2,-1.71]),box(.025,.14,.03,'#f0b429',[X+.24,2.0,-1.69]));
 a.add(box(1.2,.05,.3,'#8a5a32',[0,2.0,-1.93]));noSh(a);kit.add(a);[['#d8483e',-.45],['#f0b429',-.25],['#2f6fd0',-.05]].forEach(([k,X])=>kit.add(cyl(.07,.07,.17,k,[X,2.11,-1.92]),cyl(.075,.075,.02,'#fff',[X,2.2,-1.92])));kit.add(cyl(.09,.07,.12,'#a8622a',[.35,2.08,-1.92]),ico(.14,'#3f9b55',[.35,2.24,-1.92]));
 kit.add(box(.32,.2,.16,'#d5dbe0',[-.75,1.05,-1.75]),box(.24,.03,.02,'#22262c',[-.75,1.16,-1.75]),cyl(.08,.1,.2,'#d8483e',[.8,1.05,-1.75]),mesh(new T.TorusGeometry(.06,.012,5,10,PI),'#22262c',[.8,1.16,-1.75]))}
// the fridge, with the address on it if you're quick
const fridge=prop();{const f=fridge;f.add(box(.86,1.9,.7,'#f1ede2',[0,.95,0]),box(.87,.02,.71,'#c9c3b2',[0,1.25,0]),box(.03,.3,.04,'#9aa1ab',[-.34,1.5,.37]),box(.03,.3,.04,'#9aa1ab',[-.34,1.0,.37]));const p=pic(.34,.42,500,(x,W,H)=>{x.fillStyle='#fff';x.fillRect(0,0,W,H);x.fillStyle='#d8483e';x.font='34px Archivo';x.textAlign='center';x.fillText('BINS: TUESDAY',W/2*1,60*.9,W*.9);x.fillStyle='#16202c';x.font='78px Archivo';x.fillText('No. 14',W/2,140,W*.9);x.fillStyle='#9aa1ab';for(let i=0;i<2;i++)x.fillRect(20,168+i*20,W-40,8)});p.position.set(.08,1.55,.357);f.add(p,ico(.025,'#2f6fd0',[.08,1.75,.37]))}
// the island he cooks at
const isl=prop();isl.add(box(1.9,.86,.66,'#5f9c8c',[0,.43,0]),box(2.02,.06,.78,'#8a5a32',[0,.9,0]),box(.62,.02,.52,'#16181d',[.12,.94,0]));for(const q of[-.6,0,.6])isl.add(box(.54,.66,.02,'#6fb09f',[q,.45,.335]),box(.16,.025,.03,'#f0b429',[q,.7,.35]));
const pan=prop();pan.add(cyl(.2,.17,.05,'#22262c',[0,.025,0],[0,0,0],16),cyl(.18,.18,.012,'#3a404c',[0,.046,0],[0,0,0],16),box(.05,.025,.3,'#6b3a1e',[0,.04,.32]));
const mkEgg=()=>{const g=prop();g.add(mesh(new T.CylinderGeometry(.075,.08,.014,9),'#ffffff',[0,0,0],[0,.3,0],[1.1,1,.95]),mesh(new T.SphereGeometry(.034,10,6),'#ffb31a',[.005,.012,0],[0,0,0],[1,.7,1]));return g};const eggs=[mkEgg(),mkEgg()];
const shell=[0,1].map(()=>{const g=prop();g.add(ico(.05,'#f3d9bd',[0,0,0],[1,1.3,1],2));return g});
const slice=prop();slice.add(cyl(.01,.012,.24,'#6b3a1e',[0,0,0]),box(.085,.12,.012,'#c5ccd4',[0,.18,0]),cyl(.006,.006,.08,'#c5ccd4',[0,.13,0]));
const whisk=prop();whisk.add(cyl(.018,.02,.17,'#d8483e',[0,-.02,0]));for(let i=0;i<4;i++)whisk.add(mesh(new T.TorusGeometry(.055,.0045,5,18),new T.MeshLambertMaterial({color:'#dfe6ec',emissive:'#39424c'}),[0,.15,0],[0,i*PI/4,0],[1,1.65,1]));
const fork=prop();{const m=new T.MeshLambertMaterial({color:'#dfe6ec',emissive:'#39424c'});fork.add(mesh(new T.BoxGeometry(.018,.17,.008),m),mesh(new T.BoxGeometry(.06,.02,.008),m,[0,.09,0]));for(let i=0;i<4;i++)fork.add(mesh(new T.BoxGeometry(.008,.07,.008),m,[-.026+i*.0173,.13,0]))}
const dish=prop();dish.add(cyl(.17,.11,.02,'#ffffff',[0,0,0],[0,0,0],18),cyl(.12,.12,.004,'#dbe7ef',[0,.011,0],[0,0,0],18));
const table2=prop();table2.add(box(1.35,.05,.75,'#a8733c',[0,.76,0]),cyl(.05,.05,.74,'#7a4d26',[0,.37,0]),cyl(.26,.28,.04,'#7a4d26',[0,.02,0]));
const mkMug=(txt,bg,fg)=>{const c=document.createElement('canvas');c.width=1024;c.height=320;const x=c.getContext('2d');x.fillStyle=bg;x.fillRect(0,0,1024,320);x.fillStyle=fg;x.textAlign='center';x.textBaseline='middle';x.font=(txt.length>3?108:140)+'px Archivo';x.fillText(txt,512,165);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=16;const g=prop();g.add(mesh(new T.CylinderGeometry(.05,.047,.115,24,1,true,PI),new T.MeshLambertMaterial({map:t}),[0,.0575,0]),cyl(.049,.049,.004,'#8a4f22',[0,.1,0],[0,0,0],20),mesh(new T.TorusGeometry(.032,.009,6,12),bg,[.07,.058,0]));return g};
const mHis=mkMug('HIS','#2f6fd0','#fff'),mHers=mkMug('HERS','#e0559b','#fff');
const keys=prop();keys.add(mesh(new T.TorusGeometry(.035,.006,6,16),'#c5ccd4',[0,0,0]),box(.02,.1,.008,'#f0b429',[-.012,-.085,0],[0,0,-.15]),box(.02,.1,.008,'#d5dbe0',[.03,-.08,.006],[0,0,.3]),cyl(.062,.062,.014,'#d8483e',[0,-.17,.004],[PI/2,0,0],18));{const p=pic(.1,.07,900,(x,W,H)=>{x.fillStyle='#d8483e';x.fillRect(0,0,W,H);x.fillStyle='#fff';x.textAlign='center';x.textBaseline='middle';x.font='62px Archivo';x.fillText('12',W/2,H/2+2)});p.position.set(0,-.17,.0125);p.scale.setScalar(.85);keys.add(p)}
// the wrong drawer
const drawer=prop();{const d=drawer;d.add(box(1.15,.03,.8,'#e8d6b8',[0,0,0]),box(1.2,.24,.04,'#5f9c8c',[0,.08,.42]),box(1.2,.2,.03,'#e8d6b8',[0,.08,-.4]),box(.03,.2,.82,'#e8d6b8',[.59,.08,0]),box(.03,.2,.82,'#e8d6b8',[-.59,.08,0]),box(.2,.03,.03,'#f0b429',[0,.1,.46]));
 d.add(mesh(new T.TorusGeometry(.09,.035,8,16),'#f0b429',[-.36,.05,.12],[PI/2,0,0]),box(.2,.02,.3,'#d8483e',[.3,.03,-.12],[0,.3,0]),box(.2,.02,.3,'#2fa85a',[.36,.05,-.05],[0,-.25,0]),box(.12,.05,.06,'#2f6fd0',[.1,.04,.22],[0,.5,0]));for(let i=0;i<6;i++)d.add(cyl(.02,.02,.09,i%2?'#16202c':'#f07a1f',[-.2+rnd(i)*.35,.04,-.25+rnd(i,2)*.4],[PI/2,0,i*1.3],8));for(let i=0;i<3;i++)d.add(mesh(new T.TorusGeometry(.05,.008,5,12),'#8a5bd6',[-.05+i*.05,.035,.02+i*.06],[PI/2,0,0]));const s=sign(.26,.12,'PIZZA','#d8483e','#fff');s.rotation.x=-PI/2;s.rotation.z=.25;s.position.set(-.3,.06,-.2);d.add(s)}
// ---- his front room
const lng=prop();{const a=new T.Group();a.add(box(12,.1,8,'#8c6d57',[0,-.05,.8]),box(12,3.4,.1,'#f0dcae',[0,1.7,-1.9]));for(let i=0;i<40;i++)a.add(box(.11,3.4,.02,'#e6cd96',[-5.9+i*.3,1.7,-1.845]));a.add(box(12,.16,.05,'#ffffff',[0,.08,-1.82]),box(12,.05,.05,'#fff',[0,2.95,-1.82]));noSh(a);lng.add(a)}
const rug=prop();rug.add(box(2.6,.02,1.5,'#d8483e',[0,.01,.3]),box(2.3,.022,1.2,'#f3d3b0',[0,.012,.3]));
const sofa=prop();{const c='#3f6f9c',d='#355f87';sofa.add(box(2.15,.3,.82,c,[0,.25,0]),box(2.15,.62,.22,d,[0,.62,-.36]),box(.24,.42,.84,d,[1.08,.42,0]),box(.24,.42,.84,d,[-1.08,.42,0]));for(const q of[-.48,.48])sofa.add(box(.92,.13,.68,'#4c80b0',[q,.45,.06]));sofa.add(box(.42,.3,.12,'#f0b429',[-.76,.62,.02],[-.5,.0,.1]))}
const stair=prop();for(let i=0;i<9;i++){stair.add(box(.95,.2,.3,'#a8733c',[0,.1+i*.2,-i*.3]),box(.6,.205,.305,'#d8483e',[0,.1+i*.2,-i*.3+.002]))}for(let i=0;i<9;i++)stair.add(cyl(.018,.018,.8,'#fff',[-.46,.6+i*.2,-i*.3]));{const r=box(.05,.06,3.3,'#8a5a32',[-.46,1.8,-1.2]);r.rotation.x=.588;stair.add(r)}
// the door that is not the stairs
const cup2=prop();{const g=cup2;g.add(box(.12,2.3,.16,'#fff',[-.56,1.15,0]),box(.12,2.3,.16,'#fff',[.56,1.15,0]),box(1.24,.12,.16,'#fff',[0,2.3,0]));const l=g.leaf=new T.Group();l.position.set(-.5,0,.02);l.add(box(1,2.2,.05,'#ffffff',[.5,1.12,0]),box(.7,.8,.02,'#e6e2d6',[.5,1.65,.03]),box(.7,.8,.02,'#e6e2d6',[.5,.65,.03]),ico(.04,'#f0b429',[.9,1.05,.06]));g.add(l);g.dk=mesh(new T.PlaneGeometry(1,2.2),glow('#1c1a22'),[0,1.12,-.04]);g.add(g.dk)}
const junk=prop();{const g=junk;g.add(box(.05,2.5,2,'#4a3f52',[-.62,1.25,0]),box(.05,2.5,2,'#4a3f52',[.62,1.25,0]),box(1.3,.04,.34,'#6b5a72',[0,2.02,.3]))}
const mop=prop();mop.add(cyl(.018,.018,1.5,'#f0b429',[0,.95,0]));for(let i=0;i<9;i++)mop.add(cyl(.016,.02,.3,'#eef0f2',[Math.cos(i*.7)*.07,.12,Math.sin(i*.7)*.07],[Math.sin(i*.7)*.4,0,-Math.cos(i*.7)*.4]));
const hoov=prop();hoov.add(cyl(.17,.2,.3,'#d8483e',[0,.2,0],[0,0,0],12),ico(.17,'#22262c',[0,.36,0],[1,.6,1]),ico(.04,mat('#fff',{emissive:'#666'}),[.07,.38,.13]),ico(.04,mat('#fff',{emissive:'#666'}),[-.07,.38,.13]),ico(.018,glow('#111'),[.07,.38,.165]),ico(.018,glow('#111'),[-.07,.38,.165]),mesh(new T.TorusGeometry(.05,.015,5,10,PI),'#111',[0,.27,.18],[0,0,PI]));
const coats=prop();coats.add(box(.7,.06,.05,'#8a5a32',[0,1.95,0]),box(.4,.95,.16,'#e0559b',[-.16,1.42,.08]),box(.11,.7,.14,'#e0559b',[-.41,1.5,.08],[0,0,-.1]),box(.11,.7,.14,'#e0559b',[.08,1.5,.08],[0,0,.1]),box(.16,.12,.17,'#ffd1ea',[-.16,1.86,.09]));
// ---- photographs, taken by actually standing them there
const SNT=[];const snapT=()=>{const c=document.createElement('canvas');c.width=720;c.height=840;const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=16;const o={c,t};SNT.push(o);return o};
const frm=(w,col,cap)=>{const o=snapT(),g=prop(),h=w*840/720;g.add(box(w+.1,h+.1+(cap?.16:0),.05,col,[0,cap?-.08:0,-.03]),box(w+.03,h+.03,.02,'#ffffff',[0,0,-.008]));const p=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:o.t}));p.position.z=.006;g.add(p);if(cap){const s=sign(w,.13,cap,col,'#fff');s.children[0].visible=false;s.position.set(0,-h/2-.095,.004);g.add(s)}g.o=o;return g};
const PH=[frm(.62,'#7a4a22'),frm(.62,'#f0b429'),frm(.62,'#d5dbe0'),frm(.62,'#2f6fd0')];
const PS=[frm(.62,'#f0b429','STEVE IN SPAIN'),frm(.62,'#d8483e',"STEVE'S FIRST XMAS"),frm(.62,'#e0559b','UNCLE STEVE'),frm(.62,'#7a4a22','THE THREE OF US')];
const beach=prop();{const g=beach;const a=new T.Group();a.add(box(12,.1,5,'#f3d58f',[0,-.05,0]),box(12,.9,.1,'#2f9ad0',[0,.45,-2.6]),box(12,.05,.12,'#fff',[0,.05,-2.45]),cyl(.45,.45,.05,glow('#ffe27a'),[1.1,2.9,-3],[PI/2,0,0],20));a.add(cyl(.05,.08,2.2,'#a8733c',[-1.25,1.1,-1.3],[0,0,.1]));for(let i=0;i<7;i++){const r=i*PI*2/7;a.add(mesh(new T.ConeGeometry(.16,1.1,4),'#3f9b55',[-1.36+Math.cos(r)*.45,2.2,-1.3+Math.sin(r)*.45],[Math.sin(r)*1.75,0,-Math.cos(r)*1.75],[1,1,.35]))}noSh(a);g.add(a)}
const altar=prop();{const a=new T.Group();a.add(box(12,.1,5,'#cfd5db',[0,-.05,0]),box(12,4,.1,'#e7ddf2',[0,2,-2]));for(let i=0;i<26;i++){const r=i/25*PI;a.add(ico(.13,['#ff9ccd','#ffffff','#e0559b','#3f9b55'][i%4],[Math.cos(r)*1.05,1.15+Math.sin(r)*1.15,-1]))}for(const q of[1,-1])for(let i=0;i<8;i++)a.add(ico(.12,['#ff9ccd','#fff','#3f9b55'][i%3],[q*1.05,.1+i*.14,-1]));noSh(a);altar.add(a)}
const baby=prop();baby.add(ico(.17,'#9fd4f0',[0,0,0],[1.35,.8,.8]),ico(.085,'#f2c9a8',[.2,.06,.03]),ico(.02,glow('#111'),[.17,.08,.11],[1,.4,.5]),ico(.02,glow('#111'),[.235,.08,.11],[1,.4,.5]),ico(.016,glow('#8a3a3a'),[.2,.03,.115]));
// ---- a window, and what is over the road
const win=prop();{const g=win,w='#f0dcae';const a=new T.Group();a.add(box(6,1.0,.12,w,[0,.5,0]),box(6,1.4,.12,w,[0,2.95,0]),box(2.2,3.4,.12,w,[-1.95,1.7,0]),box(2.2,3.4,.12,w,[1.95,1.7,0]),box(1.8,.07,.22,'#fff',[0,1.0,.04]),box(1.8,.07,.16,'#fff',[0,2.27,0]),box(.07,1.3,.16,'#fff',[-.87,1.63,0]),box(.07,1.3,.16,'#fff',[.87,1.63,0]));for(const q of[1,-1])for(let i=0;i<4;i++)a.add(cyl(.06,.07,1.6,i%2?'#d8483e':'#c23c33',[q*(.8+i*.1),1.6,.14],[0,0,0],7));a.add(box(2.6,.05,.05,'#8a5a32',[0,2.42,.14]));noSh(a);g.add(a);g.a=a}
const road=prop();{const g=road,a=new T.Group();a.add(box(30,.1,26,'#7fbf6a',[0,-.55,-9]),box(30,.1,2.6,'#4d535e',[0,-.48,-4.6]),box(30,.1,.7,'#c5ccd4',[0,-.46,-6.4]));for(let i=0;i<9;i++)a.add(box(.7,.1,.09,'#fff',[-7+i*1.7,-.47,-4.6]));noSh(a);g.add(a);
 const H=(X,br,dr,n,big)=>{const h=new T.Group();h.position.set(X,-.5,-8.4);const roof=new T.Shape();roof.moveTo(-1.95,0);roof.lineTo(1.95,0);roof.lineTo(0,1.35);h.add(box(3.6,2.9,1.4,br,[0,1.45,0]),mesh(new T.ExtrudeGeometry(roof,{depth:1.6,bevelEnabled:false}),'#4a3f52',[0,2.88,-.8]),box(.4,.9,.4,br,[1.05,3.8,-.1]),box(.86,1.75,.06,'#fff',[-.75,.87,.72]),box(.7,1.62,.06,dr,[-.75,.81,.75]),ico(.04,'#f0b429',[-.5,.8,.8]));for(const[x1,y1,w1,h1]of[[.75,.95,1.1,.8],[.75,2.2,.95,.7],[-.75,2.3,.8,.65]])h.add(box(w1+.12,h1+.12,.05,'#fff',[x1,y1,.72]),mesh(new T.PlaneGeometry(w1,h1),glow(n==12?'#35506b':'#ffe9a8'),[x1,y1,.755]));const s=sign(.5,.36,String(n),'#16202c','#fff');s.position.set(-.75,1.13,.81);h.add(s);if(n==12){const b=new T.Group();b.add(box(.42,.75,.42,'#2fa85a',[0,.38,0]),box(.46,.07,.48,'#2a8a4a',[0,.78,0]));b.position.set(.1,0,1.25);h.add(b);for(let i=0;i<4;i++)h.add(cyl(.05,.05,.2,'#fff',[-1.35+i*.13,.1,1.0]))}g.add(h)};H(0,'#b5654a','#d8483e',12);H(-4.1,'#c9a27a','#2f6fd0',10);H(4.1,'#a3785f','#2fa85a',16)}
const stk=prop();{const t=box(.14,.02,.14,'#fff');stk.add(t);stk.visible=false}
const mud=[0,1].map(()=>{const g=prop();for(let i=0;i<5;i++)g.add(ico(.02+rnd(i)*.02,'#5a3a1c',[-.03+rnd(i,2)*.07,-.02+rnd(i,4)*.05,.0],[1.2,1,.5]));return g});
const steam=[0,1,2].map(i=>{const m=mesh(new T.IcosahedronGeometry(.02,1),new T.MeshBasicMaterial({color:'#fff',transparent:true,opacity:.35,depthWrite:false}));m.castShadow=false;const g=prop();g.add(m);return g});
// ---- the bloke with the ladder
const bug=new Guy(sc,{shirt:'#23262f',long:true,shorts:'#23262f',pants:'#2d313c',shoes:'#111318',hair:'#23262f',brow:'#3a2a20',beard:'#5a4436',style:'buzz',skin:'#efc09a',nose:'#dc9a72',sh:.23,r:1.12,torso:.58});
bug.head.add(mesh(new T.LatheGeometry([[.196,.2],[.2,.27],[.176,.35],[.11,.41],[0,.43]].map(a=>new T.Vector2(...a)),10),mat('#16181f',{side:2}),[0,0,0],[0,PI/10,0]),mesh(new T.CylinderGeometry(.206,.206,.06,10),'#2d313c',[0,.225,0],[0,PI/10,0]));
for(const a of bug.arms)a.ha.traverse(o=>{if(o.isMesh)o.material=mat('#f0b429')});
const nbr=new Guy(sc,{shirt:'#8a5bd6',long:true,shorts:'#4b5563',pants:'#4b5563',hair:'#d9d9e0',brow:'#a9a9b4',style:'curly',skin:'#f2c9a8',nose:'#dfa286',sh:.18,r:1,torso:.52,leg:.38,shin:.38});specs(nbr,'#e0559b');
CAST.push(bug,nbr);
// ---- round the back
const DW='#b5654a',DL='#9a4f38';
const winF=(a,X,Y0,w,h,z,c)=>{a.add(box(w+.16,h+.16,.08,'#ffffff',[X,Y0,z]),mesh(new T.PlaneGeometry(w,h),glow(c),[X,Y0,z+.045]),box(w+.3,.07,.16,'#ffffff',[X,Y0-h/2-.08,z+.05]))};
const bk=prop();{const a=new T.Group();a.add(box(9,6.4,.2,DW,[0,3.2,-1.7]),box(12,.1,9,'#6faa5f',[0,-.05,2.5]),box(6,.04,2.4,'#a9adb8',[0,.0,-.5]));for(let j=0;j<32;j++)a.add(box(9,.012,.02,DL,[0,.1+j*.2,-1.6]));for(let i=0;i<70;i++)a.add(box(.24,.17,.012,i%3?'#a85a41':'#c27257',[-4.2+Math.floor(rnd(i)*34)*.25,.2+Math.floor(rnd(i,2)*30)*.2,-1.598]));
 a.add(cyl(.05,.05,6.2,'#ffffff',[-1.05,3.1,-1.53]));
 a.add(box(.95,2.1,.08,'#ffffff',[1.95,1.05,-1.58]),box(.8,1.95,.09,'#d8483e',[1.95,1.02,-1.57]),box(.5,.6,.02,'#8fc3dd',[1.95,1.5,-1.52]),box(.95,.12,.5,'#c5ccd4',[1.95,.06,-1.35]));noSh(a);g0(a)}
function g0(a){bk.add(a);const fr=bk.fr=new T.Group();winF(fr,0,3.2,1.25,1.1,-1.63,'#3a4675');winF(fr,-2.4,1.5,1.4,1.0,-1.63,'#3a4675');winF(fr,2.1,3.2,1.0,1.0,-1.63,'#3a4675');noSh(fr);bk.add(fr);const ho=bk.ho=new T.Group();for(const[X,Y0,w,h]of[[0,3.2,1.35,1.2],[-2.4,1.5,1.5,1.1],[2.1,3.2,1.1,1.1]])ho.add(mesh(new T.PlaneGeometry(w,h),glow('#3a4675'),[X,Y0,-1.59]));bk.add(ho);
 for(const q of[1,-1]){bk.fr.add(box(.06,1.1,.5,'#ffffff',[q*.68,3.2,-1.4],[0,q*.5,0]))}}
const mkLad=(H,W2,ys)=>{const g=prop();for(const q of[1,-1])g.add(box(.05,H,.06,'#d5dbe0',[q*W2,H/2,0]));for(const y of ys)g.add(cyl(.018,.018,W2*2,'#aeb6c0',[0,y,0],[0,0,PI/2],8));return g};
const lad1=mkLad(3.15,.21,[.25,.52,.79,1.06,1.33,1.6,1.87,2.14,2.41,2.68,2.95]);
const lad2=mkLad(3.2,.25,[.3,.65,1.0,2.6]);
// ---- your own garden, which you have not recognised
const yard=prop();{const a=new T.Group();a.add(box(14,.1,9,'#6faa5f',[0,-.05,-1]));for(let i=0;i<34;i++)a.add(box(.24,1.5+.05*(i%2),.06,i%2?'#a8733c':'#9a6733',[-4.6+i*.28,.75,-2.6]));a.add(box(9.6,.08,.08,'#8a5a2e',[0,.4,-2.55]),box(9.6,.08,.08,'#8a5a2e',[0,1.15,-2.55]));
 a.add(box(.9,1.6,.08,'#2f9c95',[1.15,.82,-2.52]));const n=sign(.34,.26,'12','#16202c','#fff');n.position.set(1.15,1.28,-2.46);a.add(n);
 a.add(cyl(.45,.45,.04,glow('#fdf3cf'),[-1.0,3.0,-4.4],[PI/2,0,0],18));for(let i=0;i<14;i++)a.add(ico(.022,glow('#fff'),[-2.4+rnd(i,5)*4.8,2.3+rnd(i,6)*2,-4.5]));
 for(const[X,h]of[[-2.6,1.4],[2.7,1.7]])a.add(cyl(.09,.12,h,'#7a4d26',[X,h/2,-3.4]),ico(.8,'#3f8a4c',[X,h+.6,-3.5]));
 // the washing line. look who it belongs to
 a.add(cyl(.03,.03,2,'#c5ccd4',[-1.75,1,-1.7]),cyl(.007,.007,3.4,'#fff',[-.05,1.95,-1.7],[0,0,PI/2],5),cyl(.03,.03,2,'#c5ccd4',[1.7,1,-1.7]));
 for(const X of[.62]){a.add(box(.3,.42,.03,'#1f8a82',[X,1.72,-1.7]),box(.12,.16,.03,'#1f8a82',[X-.18,1.85,-1.7],[0,0,-.5]),box(.12,.16,.03,'#1f8a82',[X+.18,1.85,-1.7],[0,0,.5]))}
 a.add(box(.34,.32,.03,'#252b3a',[1.15,1.77,-1.7]));for(const X of[-.56,-1.0]){a.add(mesh(new T.SphereGeometry(.13,9,6,0,PI*2,0,PI/2),'#d8483e',[X,1.8,-1.7]),cyl(.1,.1,.02,'#d8483e',[X,1.8,-1.6]),box(.025,.07,.03,'#f0d9a8',[X,1.95,-1.7]))}noSh(a);yard.add(a)}
const lowf=prop();{const a=new T.Group();a.add(box(14,.1,9,'#6faa5f',[0,-.05,-1]),box(14,4,.1,'#5b699f',[0,2,-4.6]));for(let i=0;i<34;i++)a.add(box(.24,1.02+.05*(i%2),.06,i%2?'#a8733c':'#9a6733',[-4.6+i*.28,.5,0]));for(const X of[-1.6,1.5])a.add(box(2.1,2.4,1,DW,[X,1.2,-4]),mesh(new T.ConeGeometry(1.7,1,4),'#4a3f52',[X,2.9,-4],[0,PI/4,0]),mesh(new T.PlaneGeometry(.6,.6),glow('#ffe9a8'),[X,1.7,-3.45]));noSh(a);lowf.add(a)}
// ---- the street and the van
const av=prop();{const a=new T.Group();a.add(box(18,.1,5,'#4d535e',[0,-.1,1.5]),box(18,.14,1.8,'#b9bec6',[0,-.05,-1.7]),box(18,.1,8,'#6faa5f',[0,-.06,-6]));for(let i=0;i<22;i++)a.add(ico(.42,i%2?'#3f8a4c':'#367a43',[-5+i*.48,.42,-2.7],[1,1.1,.8]));for(const[X,c,d]of[[-3.3,DW,'#2fa85a'],[.3,'#c9a27a','#2f6fd0'],[3.9,'#a3785f','#f0b429']])a.add(box(3.0,3.2,1,c,[X,1.6,-5]),mesh(new T.ConeGeometry(2.35,1.4,4),'#4a3f52',[X,3.85,-5],[0,PI/4,0]),mesh(new T.PlaneGeometry(.75,.7),glow('#ffe9a8'),[X-.65,2.3,-4.48]),mesh(new T.PlaneGeometry(.75,.7),glow('#35506b'),[X+.65,2.3,-4.48]));noSh(a);av.add(a);av.add(cyl(.04,.05,3.6,'#3b4454',[-1.5,1.8,-1.9]),box(.5,.06,.12,'#3b4454',[-1.3,3.6,-1.9]),box(.24,.05,.1,glow('#ffe27a'),[-1.12,3.55,-1.9]))}
const vn=prop();{const g=vn,w='#f4f6f8';g.add(box(3.1,1.75,1.5,w,[-.75,1.3,0]),box(4.6,.14,1.54,'#22262c',[0,.36,0]),box(.98,.62,1.5,w,[1.28,.72,0]),box(.55,.42,1.46,w,[2.0,.62,0]),box(.95,.07,1.44,w,[1.22,1.98,0]),box(.1,.05,1.44,'#22262c',[1.75,1.05,0]),box(.06,1.0,1.4,'#3b4454',[.83,1.5,0]),box(.9,.95,.04,'#2b303a',[1.28,1.5,-.7]));
 for(const z of[.71])g.add(box(.07,1.02,.06,w,[1.9,1.5,z],[0,0,.3]),box(.07,1.0,.06,w,[.86,1.5,z]));
 for(const X of[-1.45,1.45])g.add(cyl(.35,.35,.2,'#16181d',[X,.34,.72],[PI/2,0,0],14),cyl(.18,.18,.22,'#c5ccd4',[X,.34,.72],[PI/2,0,0],8));
 g.add(ico(.08,glow('#fff6cf'),[2.27,.68,.55],[.4,1,1]),box(.18,.04,.03,'#22262c',[.98,.92,.76]));const s1=sign(2.5,.42,"NICK'S REMOVALS",'#d8483e','#fff');s1.position.set(-.78,1.5,.765);g.add(s1);const s2=sign(1.5,.2,'WE TAKE ANYTHING',w,'#16202c');s2.children[0].visible=false;s2.position.set(-.78,1.14,.77);g.add(s2);
 g.gl=mesh(new T.PlaneGeometry(.95,.88),new T.MeshBasicMaterial({color:'#bfe6ff',transparent:true,opacity:.5,depthWrite:false}),[1.36,1.48,.7]);g.gl.castShadow=false;g.add(g.gl)}
// ---- your things
const telly=prop();telly.add(box(1.05,.64,.05,'#16181d'),mesh(new T.PlaneGeometry(.98,.56),glow('#2b3350'),[0,.01,.027]),mesh(new T.PlaneGeometry(.16,.7),glow('#46517a'),[-.2,.01,.029],[0,0,-.6],[1,.72,1]),box(.3,.03,.16,'#16181d',[0,-.36,0]),box(.05,.07,.04,'#16181d',[0,-.33,0]));
const cons=prop();cons.add(box(.34,.08,.26,'#ffffff'),box(.36,.02,.28,'#16181d',[0,0,0]),box(.05,.012,.02,glow('#5fb4ff'),[.1,.022,.14]));
const padd=prop();padd.add(box(.17,.07,.05,'#ffffff'),ico(.042,'#ffffff',[-.085,-.03,0],[.8,1.3,.8]),ico(.042,'#ffffff',[.085,-.03,0],[.8,1.3,.8]),cyl(.018,.018,.02,'#16181d',[-.035,-.01,.03],[PI/2,0,0]),cyl(.018,.018,.02,'#16181d',[.035,-.01,.03],[PI/2,0,0]),ico(.01,glow('#ff4a3a'),[.07,.015,.028]),ico(.01,glow('#5fb4ff'),[.055,.0,.028]),box(.03,.012,.01,glow('#16181d'),[-.06,.01,.028]),box(.012,.03,.01,glow('#16181d'),[-.06,.01,.028]));
const mkTr=()=>{const g=prop();g.add(box(.12,.09,.27,'#2f6fd0',[0,.08,0]),box(.12,.08,.13,'#2f6fd0',[0,.15,-.07]),box(.13,.04,.3,'#ffffff',[0,.02,0]),box(.125,.03,.1,'#f0b429',[0,.1,.0],[.5,0,0]),box(.05,.02,.12,'#ffffff',[0,.13,.05]),box(.09,.02,.06,'#16202c',[0,.195,-.07]));return g};const trn=[mkTr(),mkTr()];
const box0=prop();box0.add(box(.3,.22,.2,'#a8733c'),box(.31,.03,.21,'#8a5a2e',[0,.06,0]),box(.31,.03,.21,'#8a5a2e',[0,-.06,0]));
const pmF=frm(.46,'#f0b429');
const crow=prop();crow.add(cyl(.018,.018,.62,'#d8483e',[0,0,0]),cyl(.018,.018,.13,'#d8483e',[.045,.33,0],[0,0,-1.0]),box(.04,.09,.012,'#d8483e',[0,-.33,0]));
const torch=prop();torch.add(cyl(.028,.028,.18,'#3b4454',[0,-.06,0]),cyl(.048,.03,.07,'#22262c',[0,.06,0]),cyl(.044,.044,.01,glow('#fff6cf'),[0,.098,0]));
const door12=prop();{door12.add(box(.8,1.75,.06,'#d8483e'),box(.5,.5,.02,'#c23c33',[0,-.45,.03]),ico(.035,'#f0b429',[.3,-.02,.06]),box(.26,.05,.02,'#f0b429',[0,.05,.04]));const n=sign(.36,.26,'12','#16202c','#fff');n.position.set(0,.45,.045);door12.add(n)}
const pig=prop();pig.add(ico(.075,'#8f98a8',[0,.07,0],[.85,.85,1.35]),ico(.045,'#6c7690',[0,.155,.07]),mesh(new T.ConeGeometry(.014,.04,5),'#f0b429',[0,.15,.125],[PI/2,0,0]),box(.06,.015,.11,'#6c7690',[0,.08,-.12],[.2,0,0]),ico(.011,glow('#ff8a3a'),[.034,.165,.085]),ico(.011,glow('#ff8a3a'),[-.034,.165,.085]));
// ---- biscuit
const dog=prop();{const c='#c98a4a',d='#8a5a2e',l='#f3d9b0';dog.add(box(.23,.23,.44,c,[0,.33,0]),box(.18,.05,.4,l,[0,.215,0]));for(const[X,Z]of[[.08,.16],[-.08,.16],[.08,-.17],[-.08,-.17]])dog.add(box(.065,.24,.075,c,[X,.12,Z]),box(.07,.05,.1,l,[X,.025,Z+.01]));
 const t=dog.tl=new T.Group();t.position.set(0,.41,-.22);t.add(cyl(.018,.03,.24,d,[0,.1,-.05],[-.45,0,0],6));dog.add(t);
 const h=dog.hd=new T.Group();h.position.set(0,.46,.24);h.add(box(.24,.22,.2,c,[0,.1,0]),box(.13,.1,.15,l,[0,.05,.15]),ico(.032,glow('#1a1412'),[0,.095,.23],[1.2,.9,.8]),box(.075,.19,.05,d,[.145,.08,0],[0,0,.18]),box(.075,.19,.05,d,[-.145,.08,0],[0,0,-.18]));for(const q of[1,-1])h.add(ico(.034,mat('#fff',{emissive:'#666'}),[q*.06,.145,.1],[1,1.1,.6],2),ico(.02,glow('#111'),[q*.055,.145,.122],[1,1,.5],2));
 const g=dog.tg=box(.055,.012,.13,'#ff7f93',[0,.0,.23]);h.add(g);dog.add(h);dog.add(mesh(new T.CylinderGeometry(.135,.145,.05,8),'#d8483e',[0,.42,.2],[.5,0,0]));const m=dog.md=new T.Group();m.position.set(0,.29,.3);m.add(cyl(.074,.074,.014,'#f0b429',[0,0,0],[PI/2,0,0],16));const p=pic(.128,.05,1400,(x,W,H)=>{x.fillStyle='#f0b429';x.fillRect(0,0,W,H);x.fillStyle='#16202c';x.textAlign='center';x.textBaseline='middle';x.font='40px Archivo';x.fillText('BISCUIT',W/2,H/2+2,W*.94)});p.position.z=.0125;m.add(p);dog.nm=p;dog.add(m)}
// ---- the woman driving, and danny
const gf=new Guy(sc,{shirt:'#ff7f93',long:true,shorts:'#3b4a6b',pants:'#3b4a6b',shoes:'#ffffff',hair:'#2e1d33',brow:'#2e1d33',style:'long',skin:'#e8b088',nose:'#cf8f68',sh:.175,torso:.53,r:.94});for(const q of[1,-1])gf.head.add(mesh(new T.TorusGeometry(.03,.007,6,12),'#f0b429',[q*.185,.0,.02]));
const HD='#7d4fd0',dan=new Guy(sc,{shirt:HD,long:true,shorts:'#3b4a6b',pants:'#3b4a6b',shoes:'#f0b429',hair:'#d0601f',brow:'#a84a14',style:'curly',skin:'#f6cfae',nose:'#e8a27c',sh:.2,r:1.04,torso:.55});
dan.torso.add(box(.43,.07,.245,'#ffffff',[0,.3,0]),box(.3,.12,.12,'#6a40b8',[0,.54,-.12],[.3,0,0]),box(.012,.16,.02,'#ffffff',[.05,.42,.135]),box(.012,.16,.02,'#ffffff',[-.05,.42,.135]));
CAST.push(gf,dan);
// ---- inside the taxi, seen through the windscreen. driver on your left
const cab=prop();{const a=new T.Group(),d='#3a3f4c',e='#2b2f3a';
 for(const X of[-.33,.33])a.add(box(.5,.72,.14,d,[X,.92,-.2],[-.08,0,0]),box(.27,.2,.11,d,[X,1.42,-.27]),box(.05,.12,.05,'#9aa1ab',[X,1.29,-.26]));
 a.add(box(1.5,.62,.2,'#4b5163',[0,.86,-1.12]),box(1.5,.12,.5,'#4b5163',[0,.6,-.9]),box(1.7,.75,.05,'#f0b429',[0,.55,-1.5]),box(1.7,.06,.5,e,[0,.98,-1.4]));
 a.add(box(1.75,.07,2.4,'#d9d3c6',[0,2.0,-.45]),box(1.75,.12,.08,'#f0b429',[0,1.96,.75]));
 for(const q of[1,-1])a.add(box(.07,1.05,.09,'#f0b429',[q*.84,1.5,.72],[-.12,0,0]),box(.06,1.1,.09,'#d9d3c6',[q*.82,1.5,-.32]),box(.07,1.0,.1,'#d9d3c6',[q*.74,1.5,-1.42]),box(.06,.72,2.3,d,[q*.83,.66,-.4]),box(.08,.05,2.2,e,[q*.82,1.02,-.4]));
 a.add(box(1.8,.36,.3,e,[0,.8,.72]),box(1.8,.05,.36,'#22262c',[0,.985,.72]),box(1.9,.3,.5,'#f0b429',[0,.72,1.1]));
 a.add(mesh(new T.TorusGeometry(.17,.02,8,22),'#16181d',[-.33,1.05,.5],[-.45,0,0]),box(.3,.03,.02,'#16181d',[-.33,1.05,.5],[-.45,0,0]));
 a.add(box(.3,.09,.03,'#16181d',[0,1.86,.55]),box(.02,.12,.02,'#16181d',[0,1.93,.56]));noSh(a);cab.add(a)}
// ---- what goes past the back window
const pas=prop();{const a=new T.Group();a.add(box(4.6,.1,60,'#5a606c',[0,-.4,-30]),box(60,.1,60,'#7fbf6a',[0,-.46,-30]));a.add(cyl(1.1,1.1,.1,glow('#fff1b8'),[1.6,6.4,-40],[PI/2,0,0],18));noSh(a);pas.add(a);pas.k=[];for(let i=0;i<14;i++){const g=new T.Group(),q=i%2?1:-1;if(i%4<2)g.add(cyl(.1,.14,1.6,'#7a4d26',[0,.4,0]),ico(1.0,i%3?'#3f9b55':'#4bab5f',[0,1.9,0]),ico(.7,'#58b86b',[.4,2.5,.1]));else g.add(box(2.4,2.8,2.2,['#b5654a','#c9a27a','#a3785f'][i%3],[0,1,0]),mesh(new T.ConeGeometry(2.1,1.3,4),'#4a3f52',[0,3.0,0],[0,PI/4,0]),mesh(new T.PlaneGeometry(.7,.7),glow('#ffe9a8'),[-q*.5,1.4,1.12]));noSh(g);g.userData={q,o:i*2.1,w:i%4<2?3.3:4.6};pas.add(g);pas.k.push(g)}for(let i=0;i<10;i++){const m=box(.14,.02,1.1,'#ffffff',[0,-.34,0]);m.userData={q:0,o:i*2.94,w:0};m.castShadow=false;pas.add(m);pas.k.push(m)}
 pas.go=(t,v=7)=>pas.k.forEach(g=>{const D=29.4;g.position.z=-2.6-((t*v+g.userData.o)%D);g.position.x=g.userData.q*g.userData.w})}
// ---- the taxi from the pavement
const tx=prop();{const g=tx,w='#f0b429';g.add(box(3.7,.42,1.55,w,[0,.5,0]),box(3.76,.12,1.6,'#22262c',[0,.3,0]),box(1.0,.1,1.5,w,[1.3,.74,0]),box(.5,.1,1.5,w,[-1.6,.74,0]),box(1.75,.07,1.36,w,[-.3,1.55,0]));
 for(const z of[.68,-.68])for(const[X,r]of[[.74,.42],[-.28,0],[-1.25,-.28]])g.add(box(.07,.82,.05,w,[X,1.14,z],[0,0,r]));g.add(box(.05,.78,1.3,'#8fb6cc',[-1.36,1.14,0],[0,0,-.28]));
 for(let i=0;i<19;i++)for(let j=0;j<2;j++)g.add(box(.19,.075,.012,(i+j)%2?'#16181d':'#ffffff',[-1.72+i*.19,.56+j*.075,.782]));
 for(const X of[-1.15,1.15])g.add(cyl(.32,.32,.2,'#16181d',[X,.32,.7],[PI/2,0,0],14),cyl(.17,.17,.22,'#c5ccd4',[X,.32,.7],[PI/2,0,0],8),cyl(.32,.32,.2,'#16181d',[X,.32,-.7],[PI/2,0,0],14));
 g.add(box(.78,.27,.24,'#16181d',[-.3,1.72,0]));const s=sign(.72,.22,'TAXI','#fff6cf','#16181d');s.position.set(-.3,1.72,.13);g.add(s);g.add(ico(.09,glow('#fff6cf'),[1.86,.56,.55],[.4,1,1]),box(.18,.04,.03,'#22262c',[-.1,.72,.79]),box(.4,.62,.12,'#3a3f4c',[-.25,.95,.2]))}
// ---- the hoodie on the back seat. have a think about whose it is
const hod=prop();hod.add(box(.4,.3,.14,HD,[0,.02,0]),box(.41,.055,.145,'#ffffff',[0,.0,0]),box(.24,.12,.12,'#6a40b8',[0,.2,-.01]),box(.11,.3,.1,HD,[.24,-.0,.03],[0,0,.35]),box(.11,.3,.1,HD,[-.24,-.0,.03],[0,0,-.35]),box(.012,.12,.02,'#fff',[.04,.1,.075]),box(.012,.12,.02,'#fff',[-.04,.1,.075]));
// ---- photos and phones
const mir=frm(.2,'#ffffff');mir.add(cyl(.003,.003,.12,'#22262c',[0,.2,-.02],[0,0,0],5));
const dft=snapT();
const mkPh=(name,tex)=>{const g=prop();g.add(box(.36,.7,.035,'#16181d'),mesh(new T.PlaneGeometry(.325,.655),glow('#26304f'),[0,0,.019]));const m=new T.Mesh(new T.PlaneGeometry(.23,.268),new T.MeshBasicMaterial({map:tex.t}));m.position.set(0,.03,.022);g.add(m);const p=pic(.32,.12,1400,(x,W,H)=>{x.fillStyle='#26304f';x.fillRect(0,0,W,H);x.fillStyle='#fff';x.textAlign='center';x.textBaseline='middle';x.font='110px Archivo';x.fillText(name,W/2,H/2,W*.92)});p.position.set(0,.245,.022);g.add(p,cyl(.036,.036,.006,glow('#e5453a'),[-.08,-.21,.022],[PI/2,0,0],18),cyl(.036,.036,.006,glow('#2fbf62'),[.08,-.21,.022],[PI/2,0,0],18));g.pt=m;return g};
const pB=mkPh('BABE ♥',mir.o),pD=mkPh('DANNY',dft);
const cp=prop();cp.add(mesh(new T.SphereGeometry(.17,10,6,0,PI*2,0,PI/2),'#d8483e',[0,0,0]),cyl(.14,.14,.02,'#d8483e',[0,.0,.14],[.1,0,0],12),ico(.02,'#d8483e',[0,.17,0]));
const cake=prop();cake.add(cyl(.17,.17,.12,'#fff',[0,.06,0],[0,0,0],14),cyl(.175,.175,.03,'#ff9ccd',[0,.115,0],[0,0,0],14),cyl(.012,.012,.1,'#5fb4ff',[0,.18,0]),ico(.022,glow('#ffb31a'),[0,.25,0],[.8,1.5,.8]));
const eat=prop();{const a=new T.Group();a.add(box(9,.1,6,'#6b3f4c',[0,-.05,0]),box(9,4,.1,'#a3455a',[0,2,-1.6]),box(9,1,.04,'#7a2f42',[0,.5,-1.54]));for(const X of[-.95,.95])a.add(box(.5,.62,.03,'#f0b429',[X,2.0,-1.54]),box(.42,.54,.04,'#2f6f8c',[X,2.0,-1.535]));for(let i=0;i<9;i++)a.add(ico(.045,glow('#ffe9a8'),[-1.6+i*.4,2.75-.12*Math.sin(i/8*PI),-1.45]));noSh(a);eat.add(a);eat.add(box(.44,.62,.06,'#7a4d26',[0,.98,-.62]),box(.44,.05,.42,'#7a4d26',[0,.55,-.4]))}
// ---- one week later
const wal=prop();{const a=new T.Group();a.add(box(12,5,.2,'#c9a27a',[0,2.4,-.6]),box(12,.1,5,'#b9bec6',[0,-.05,1.5]));for(let i=0;i<90;i++)a.add(box(.34,.15,.012,['#bd9268','#d3b089','#c49a70'][i%3],[-3+Math.floor(rnd(i,3)*18)*.36,.12+Math.floor(rnd(i,4)*18)*.18,-.498]));noSh(a);wal.add(a)}
const pst=pic(.62,.86,1500,(x,W,H,u)=>{x.fillStyle='#fdf6e0';x.fillRect(0,0,W,H);x.textAlign='center';x.textBaseline='middle';x.fillStyle='#d8483e';x.font='178px Archivo';x.fillText('WANTED',W/2,118,W*.9);x.fillStyle='#16202c';x.font='62px Archivo';x.fillText('HAVE YOU SEEN THIS MAN?',W/2,232,W*.9);
 const X=W/2,c='#16202c';x.lineWidth=11;x.strokeStyle=c;x.lineJoin='round';const P2=(f,p)=>{x.fillStyle=f;x.beginPath();p.forEach((q,i)=>i?x.lineTo(X+q[0],q[1]):x.moveTo(X+q[0],q[1]));x.closePath();x.fill();x.stroke()};
 P2('#28a69d',[[-250,1010],[-205,868],[-70,825],[80,822],[210,872],[246,1010]]);P2('#f0be98',[[-140,480],[-148,700],[-88,828],[82,832],[150,700],[136,470]]);P2('#d8483e',[[-172,520],[-158,405],[-90,335],[60,328],[150,395],[176,512]]);P2('#d8483e',[[-60,505],[-40,470],[190,474],[262,528],[150,540]]);
 for(const q of[-66,64]){x.fillStyle='#fff';x.beginPath();x.arc(X+q,598,50,0,7);x.fill();x.stroke();x.fillStyle=c;x.beginPath();x.arc(X+q+8,606,17,0,7);x.fill()}u.ln(c,13,[[X-122,540],[X-28,522]].map(q=>[q[0],q[1]+4]));u.ln(c,11,[[X-4,640],[X+18,692],[X-12,696]]);P2('#7a1414',[[-72,740],[70,730],[52,778],[-50,782]]);u.ln('#fff',12,[[X-48,752],[X+48,745]]);
 x.fillStyle='#16202c';x.fillRect(0,1040,W,H-1040);x.fillStyle='#fff';x.font='88px Archivo';x.fillText('RUINED MY LIFE',W/2,1112,W*.9);x.fillStyle='#ffd23f';x.font='92px Archivo';x.fillText('REWARD: £5',W/2,1222,W*.9)});sc.add(pst);PROPS.push(pst);
const mt=prop();mt.add(box(.3,.16,.08,'#16181d'));
// ---- two identical bags
const bagc=(op)=>{const g=prop(),y='#f0b429',d='#16202c';g.add(box(.7,.3,.32,y,[0,.17,0]),cyl(.165,.165,.06,d,[.37,.17,0],[0,0,PI/2],8),cyl(.165,.165,.06,d,[-.37,.17,0],[0,0,PI/2],8),box(.07,.31,.335,d,[.2,.17,0]),box(.07,.31,.335,d,[-.2,.17,0]));for(const q of[1,-1])g.add(mesh(new T.TorusGeometry(.13,.014,6,12,PI),d,[0,.27,q*.165],[q*.35,0,0]));
 if(op){g.add(box(.6,.012,.24,'#0c0f15',[0,.324,0]),box(.62,.02,.14,y,[0,.36,.19],[.7,0,0]),box(.62,.02,.14,y,[0,.36,-.19],[-.7,0,0]))}else{g.add(box(.6,.03,.03,'#cfd5db',[0,.325,0]),box(.03,.05,.05,'#ffffff',[.26,.33,.03]))}
 const s=sign(1.04,.4,'GYM',d,'#ffffff');s.scale.setScalar(.27);s.position.set(0,.16,.172);g.add(s);return g};
const bgA=bagc(0),bgO=bagc(1),bgB=bagc(0);
const csh=prop();for(let i=0;i<4;i++)csh.add(box(.24,.045,.12,i%2?'#5fae6b':'#79c684',[(i%2)*.012,.03+i*.047,0]),box(.05,.047,.124,'#ffffff',[(i%2)*.012,.03+i*.047,0]));
const mkWig=()=>{const w=new Guy(sc,{...ME2}),g=prop();w.reset();w.hair.position.set(0,-.25,0);g.add(w.hair);return g};const wig=mkWig();
const fot=frm(.34,'#ffffff'),fam=frm(.62,'#7a4a22');
const shk=prop();shk.add(cyl(.062,.052,.2,'#c9dfe6',[0,.1,0],[0,0,0],12),cyl(.064,.054,.12,'#7f9b3c',[0,.062,0],[0,0,0],12),cyl(.068,.068,.05,'#d8483e',[0,.22,0],[0,0,0],12),cyl(.022,.022,.05,'#d8483e',[.02,.265,0]));{const q=sign(.9,.45,'MAR','#ffffff','#16202c');q.scale.setScalar(.1);q.position.set(0,.13,.068);shk.add(q)}
const fum=[...Array(7)].map((_,i)=>{const g=prop(),m=mesh(new T.IcosahedronGeometry(.05,1),new T.MeshBasicMaterial({color:i%2?'#a6c94a':'#c8e070',transparent:true,opacity:.75}));m.castShadow=false;g.add(m);return g});
const bnch=prop();bnch.add(box(1.5,.06,.42,'#8a5a32',[0,.62,0]));for(const q of[1,-1])bnch.add(box(.07,.6,.36,'#33383f',[q*.6,.3,0]));
// ---- him, her, next door
const imp=new Guy(sc,{shirt:'#28a69d',shorts:'#252b3a',hair:'#3b261c',brow:'#d9772e',stache:'#d9772e',stacheScale:1.5,skin:'#f4cdb4',nose:'#ef9a86',sh:.215,torso:.54,leg:.4,shin:.4,style:'short',shoes:'#ffffff'});
const mum=new Guy(sc,{shirt:'#e0559b',long:true,shorts:'#3b4a6b',pants:'#3b4a6b',shoes:'#ff9cc4',hair:'#8a4b2c',brow:'#6d3a20',style:'curly',skin:'#f0be98',nose:'#dd9c76',sh:.18,torso:.5,leg:.37,shin:.37});specs(mum,'#f0b429');mum.torso.add(box(.26,.36,.02,'#ffffff',[0,.24,.135]),box(.2,.02,.02,'#ffffff',[0,.44,.12]));
const son=new Guy(sc,{shirt:'#e5532d',shorts:'#2b3040',hair:'#e8d27a',brow:'#b89a3a',style:'flat',skin:'#f2c9a8',nose:'#dfa286',sh:.21,leg:.46,shin:.46});
const bos=new Guy(sc,{shirt:'#22262c',long:true,suit:'#2f6fd0',shorts:'#22262c',pants:'#22262c',shoes:'#16181d',hair:'#c9c9d2',brow:'#a9a9b4',style:'flat',skin:'#8d5a3b',nose:'#74472c',sh:.23,r:1.1});
CAST.push(imp,mum,son,bos);
const glv=[0,1].map(()=>{const g=prop();g.add(ico(.075,'#ffd23f',[0,.04,0],[.9,1.2,.8]),cyl(.06,.075,.12,'#ffd23f',[0,-.06,0],[0,0,0],10));for(const s of[1,0,-1])g.add(cyl(.018,.02,.11,'#ffd23f',[s*.035,.14,0],[0,0,-s*.2],6));return g});
const spg=prop();spg.add(box(.17,.07,.1,'#ffd23f',[0,0,0]),box(.172,.025,.102,'#3f9b55',[0,.045,0]));
const chr=prop();{const c='#a8503c',d='#8f4030';chr.add(box(.8,.32,.74,c,[0,.24,0]),box(.84,.95,.2,d,[0,.7,-.34]),box(.17,.34,.78,d,[.42,.5,.02]),box(.17,.34,.78,d,[-.42,.5,.02]),box(.6,.12,.62,'#bd6450',[0,.46,.04]))}
const slp=[0,1].map(()=>{const g=prop();g.add(box(.15,.1,.27,'#2f6fd0',[0,.05,.06]),ico(.055,'#ffffff',[0,.115,.13]),box(.16,.02,.29,'#ffffff',[0,.01,.06]));return g});
const las=prop();las.add(cyl(.19,.13,.02,'#ffffff',[0,.01,0],[0,0,0],18),box(.2,.03,.16,'#d8483e',[0,.035,0]),box(.205,.02,.165,'#ffe08a',[0,.06,0]),box(.2,.03,.16,'#c23c2c',[0,.085,0]),box(.21,.025,.17,'#ffd45e',[0,.112,0]));
const cal=pic(.95,1.15,900,(x,W,H)=>{x.fillStyle='#fffaf0';x.fillRect(0,0,W,H);x.fillStyle='#d8483e';x.fillRect(0,0,W,190);x.fillStyle='#fff';x.textAlign='center';x.textBaseline='middle';x.font='120px Archivo';x.fillText('TUESDAYS',W/2,102,W*.88);['APRIL','MAY','JUNE','JULY','AUGUST'].forEach((m,i)=>{const y=275+i*160;x.fillStyle='#16202c';x.textAlign='left';x.font='74px Archivo';x.fillText(m,50,y);for(let k=0;k<4;k++){x.lineWidth=16;x.lineCap='round';x.strokeStyle='#28a69d';const X=440+k*110;x.beginPath();x.moveTo(X-28,y);x.lineTo(X-6,y+24);x.lineTo(X+34,y-32);x.stroke()}})});const calp=prop();calp.add(box(1.0,1.2,.03,'#d5c7a8',[0,0,-.02]),cal);
const dr=prop();dr.lf=new T.Group();dr.add(box(2.8,2.6,.03,glow('#a9dcf2'),[0,1.3,-.78]),box(2.8,.6,.035,glow('#7fbf6a'),[0,.3,-.77]));for(const q of[1,-1])dr.add(box(3,3.4,.1,'#f0dcae',[q*2.05,1.7,-.02]));dr.add(box(1.2,1.2,.1,'#f0dcae',[0,2.8,-.02]));for(const q of[1,-1])dr.add(box(.1,2.15,.12,'#ffffff',[q*.55,1.07,0]));dr.add(box(1.2,.1,.12,'#ffffff',[0,2.18,0]),dr.lf);dr.lf.add(box(.98,2.08,.06,'#d8483e',[0,1.04,0]),box(.34,.6,.07,'#e0655a',[.2,1.5,0]),box(.34,.6,.07,'#e0655a',[-.2,1.5,0]),box(.76,.6,.07,'#e0655a',[0,.6,0]),ico(.04,'#f0b429',[.38,1.02,.06]));
// ---- the bikes. each one points down +z
const bar_=(g,a,b,r,c)=>{const p=V(...a),q=V(...b),m=mesh(new T.CylinderGeometry(r,r,p.distanceTo(q),7),c);m.position.copy(p).add(q).multiplyScalar(.5);m.quaternion.setFromUnitVectors(V(0,1,0),q.sub(p).normalize());g.add(m);return m};
const whl=(R,w,ty,rim,n=6)=>{const g=new T.Group();g.add(mesh(new T.TorusGeometry(R-w,w,7,20),ty,[0,0,0],[0,PI/2,0]));const h=mesh(new T.TorusGeometry(R-w*2,w*.35,5,18),rim,[0,0,0],[0,PI/2,0]);g.add(h,cyl(w*.8,w*.8,w*2.2,rim,[0,0,0],[0,0,PI/2],8));for(let i=0;i<n;i++)g.add(box(.014,(R-w)*2-.02,.014,rim,[0,0,0],[i*PI/n,0,0]));return g};
const goog=(y,z,k=1)=>{const g=new T.Group();g.p=[1,-1].map(s=>{const w=ico(.065*k,mat('#ffffff',{emissive:'#555555'}),[s*.075*k,y,z],[1,1,.6],2),p=ico(.03*k,glow('#111111'),[s*.075*k,y,z+.034*k],[1,1,.5],2);g.add(w,p);return p});g.visible=false;return g};
const BKS=[];const fin=(g,o)=>{Object.assign(g,o);g.rotation.order='YXZ';g.rz=()=>{g.fw.visible=g.rw.visible=true;g.fw.rotation.x=g.rw.rotation.x=0;g.ey.visible=false;g.ey.p.forEach((p,i)=>p.position.x=(i?-1:1)*.075*(o.ek||1));if(g.sk)g.sk.visible=true;if(g.ba)g.ba.visible=true};BKS.push(g);return g};
const moto=(o)=>{const g=prop(),R=o.R,d='#16181d',m='#aab2ba',c=o.c,e=o.e;const fw=whl(R,.05,d,o.rim||m),rw=whl(R,.058,d,o.rim||m);fw.position.set(0,R,.62);rw.position.set(0,R,-.62);g.add(fw,rw);
 for(const q of[1,-1]){bar_(g,[q*.075,R,.62],[q*.075,.66,.48],.02,m);bar_(g,[q*.075,.64,.485],[q*.075,1.0,.36],.03,o.fk||'#f0b429');bar_(g,[q*.075,.36,-.1],[q*.075,R,-.62],.03,m);bar_(g,[q*.05,.92,.36],[q*.07,.36,.12],.026,o.fr||d);bar_(g,[q*.05,.92,.36],[q*.06,.78,-.25],.026,o.fr||d);bar_(g,[q*.02,1.0,.36],[q*.31,1.08,.31],.016,d);g.add(cyl(.026,.026,.13,e,[q*.33,1.085,.3],[0,q*.25,PI/2]),box(.02,.17,.3,c,[q*.1,.72,.14],[-.2,q*.1,0]),box(.02,.15,.34,e,[q*.09,.72,-.38],[.22,-q*.05,0]))}
 const ba=new T.Group();ba.add(box(.15,.34,.27,'#2b303a',[0,.56,.07],[-.15,0,0]),box(.155,.09,.2,e,[0,.6,.07],[-.15,0,0]));g.add(ba);
 g.add(cyl(.11,.11,.2,'#3a404a',[0,.36,-.13],[0,0,PI/2],10),cyl(.06,.06,.23,m,[0,.36,-.13],[0,0,PI/2],10),box(.15,.075,.62,d,[0,.83,-.22],[.03,0,0]),box(.13,.025,.36,c,[0,.86,-.62],[.35,0,0]),box(.14,.025,.42,c,[0,R*2+.1,.66],[-.12,0,0]),box(.17,.21,.03,c,[0,.94,.45],[-.2,0,0]),ico(.05,glow('#fff6cf'),[0,.94,.47],[1,1,.4]),cyl(.014,.014,.36,m,[0,.3,-.06],[0,0,PI/2]));
 const sk=new T.Group();bar_(sk,[0,.44,-.36],[0,.76,-.3],.018,m);for(let i=0;i<6;i++)sk.add(mesh(new T.TorusGeometry(.042,.011,5,10),'#f0b429',[0,.5+i*.042,-.35+i*.008],[PI/2,0,0]));g.add(sk);
 const ey=goog(.97,.5);g.add(ey);if(o.n){for(const q of[1,-1]){const s=sign(1.0,.32,o.n,e,o.nf||'#ffffff');s.scale.setScalar(.27);s.children[0].visible=false;s.position.set(q*.142,.73,.12);s.rotation.y=q*PI/2;g.add(s)}}
 return fin(g,{fw,rw,ey,sk,ba,sy:.86,sz:-.2,gx:.33,gy:1.08,gz:.3,py:.3,pz:-.06,R})};
const yoz=moto({R:.27,c:'#58b947',e:'#16202c',n:'YOZMA',fk:'#58b947'}),vip=moto({R:.27,c:'#d8483e',e:'#16202c',n:'VIPCOO',fk:'#d8483e'}),fal=moto({R:.33,c:'#ff8a1f',e:'#22262e',n:'79BIKE',rim:'#ff8a1f'}),tal=moto({R:.33,c:'#2b3038',e:'#2fb7c9',n:'TALARIA',fk:'#2fb7c9',fr:'#6b7480'});
// your dad's effort
const mtb=(()=>{const g=prop(),R=.36,d='#16181d',m='#aab2ba',c='#2f6fd0';const fw=whl(R,.034,d,m),rw=whl(R,.034,d,m);fw.position.set(0,R,.64);rw.position.set(0,R,-.56);g.add(fw,rw);const Y0=.98,Z0=.44;
 for(const q of[1,-1]){bar_(g,[q*.055,R,.64],[q*.055,Y0-.16,Z0+.06],.018,m);bar_(g,[q*.05,.34,-.06],[q*.05,R,-.56],.016,c);bar_(g,[q*.03,.82,-.2],[q*.05,R,-.56],.014,c);bar_(g,[0,1.06,Z0-.02],[q*.34,1.1,Z0-.06],.015,d);g.add(cyl(.024,.024,.12,d,[q*.33,1.1,Z0-.06],[0,0,PI/2]))}
 bar_(g,[0,Y0-.02,Z0],[0,.82,-.2],.026,c);bar_(g,[0,Y0-.12,Z0+.02],[0,.34,-.06],.034,c);bar_(g,[0,.34,-.06],[0,.94,-.25],.024,c);bar_(g,[0,Y0-.16,Z0+.06],[0,1.07,Z0-.03],.028,d);g.add(box(.13,.05,.26,d,[0,.97,-.27]));
 g.add(cyl(.02,.02,.3,m,[0,.34,-.06],[0,0,PI/2]),cyl(.09,.09,.03,m,[.07,.34,-.06],[0,0,PI/2],12));
 // the engineering
 const ba=new T.Group();ba.add(box(.17,.2,.24,'#8b8f98',[0,.4,.1],[-.6,0,0]),box(.14,.3,.15,'#c9a26a',[0,.68,.12],[-.7,0,0]),box(.15,.05,.16,'#d9dde2',[0,.6,.07],[-.7,0,0]),box(.15,.05,.16,'#d9dde2',[0,.76,.17],[-.7,0,0]));bar_(ba,[.08,.5,.06],[.16,.62,-.02],.009,'#ff4a3a');bar_(ba,[.16,.62,-.02],[.07,.78,-.1],.009,'#ff4a3a');bar_(ba,[-.08,.5,.06],[-.17,.7,.1],.009,'#ffd23f');bar_(ba,[-.17,.7,.1],[-.04,1.02,.34],.009,'#ffd23f');g.add(ba);
 const ey=goog(.93,.56,.8);g.add(ey);return fin(g,{fw,rw,ey,ba,ek:.8,sy:1.0,sz:-.26,gx:.33,gy:1.1,gz:.38,py:.26,pz:-.06,R,pd:.12})})();
// the one you got
const bsk=(()=>{const g=prop(),R=.36,d='#33383f',m='#e6eaee',c='#8fd3c4';const fw=whl(R,.032,d,m,8),rw=whl(R,.032,d,m,8);fw.position.set(0,R,.62);rw.position.set(0,R,-.56);g.add(fw,rw);for(const[z,a]of[[.62,.25],[-.56,-.15]])g.add(mesh(new T.TorusGeometry(R+.035,.02,5,14,PI),c,[0,R,z],[0,PI/2,0],[1,1,2.2]));
 for(const q of[1,-1]){bar_(g,[q*.05,R,.62],[q*.04,.86,.46],.016,m);bar_(g,[q*.05,.34,-.06],[q*.05,R,-.56],.016,c);bar_(g,[q*.03,.76,-.22],[q*.05,R,-.56],.014,c);bar_(g,[0,1.08,.4],[q*.27,1.16,.36],.014,m);bar_(g,[q*.27,1.16,.36],[q*.3,1.14,.18],.014,m);g.add(cyl(.024,.024,.14,'#8a5a32',[q*.302,1.138,.14],[PI/2-.1,0,0]))}
 bar_(g,[0,.82,.47],[0,.36,-.04],.034,c);bar_(g,[0,.7,.43],[0,.36,-.1],.022,c);bar_(g,[0,.34,-.06],[0,.92,-.26],.022,c);bar_(g,[0,.8,.47],[0,1.1,.39],.024,m);g.add(box(.2,.07,.26,'#8a5a32',[0,.95,-.28]),cyl(.02,.02,.3,m,[0,.34,-.06],[0,0,PI/2]),cyl(.1,.1,.03,c,[.07,.34,-.06],[0,0,PI/2],12),box(.16,.05,.34,m,[0,.79,-.6]));
 const ba=new T.Group(),w='#c9965a';ba.add(box(.36,.03,.26,w,[0,.86,.7]));for(let i=0;i<3;i++)for(const q of[1,-1])ba.add(box(.4,.045,.02,i%2?w:'#a8773f',[0,.91+i*.06,.7+q*.14]),box(.02,.045,.29,i%2?'#a8773f':w,[q*.19,.91+i*.06,.7]));ba.add(cyl(.035,.03,.42,'#e0a95c',[-.09,1.1,.7],[.1,0,.35],7));for(const[X,Z,k]of[[.08,.66,'#ff7f93'],[.13,.74,'#ffd23f'],[.03,.76,'#ffffff']])ba.add(cyl(.008,.008,.2,'#3f9b55',[X,1.02,Z]),ico(.045,k,[X,1.14,Z]));g.add(ba);
 g.bl=ico(.042,'#d5dbe0',[.13,1.17,.38],[1,.8,1]);g.add(g.bl,ico(.045,glow('#fff6cf'),[0,.84,.53],[1,1,.6]));
 const ey=goog(.9,.9);g.add(ey);return fin(g,{fw,rw,ey,ba,sy:.99,sz:-.28,gx:.302,gy:1.14,gz:.14,py:.26,pz:-.06,R,pd:.12})})();
// ---- people
const jump=(g,c='#ffffff')=>{const o=g.o,rg=(y,h,k)=>g.torso.add(mesh(new T.CylinderGeometry(1,1,1,8,1),k,[0,o.torso*y,0],[0,PI/8,0],[o.sh*(.8+.26*y)*1.02+.012,h,.135*(o.r||1)*(.82+.24*y)+.007]));rg(.28,.03,c);rg(.36,.03,'#2f8a4a');rg(.44,.03,c);g.torso.add(mesh(new T.ConeGeometry(.075,.16,4),'#2f8a4a',[0,o.torso*.72,.148],[0,PI/4,0],[1,1,.25]),ico(.02,glow('#ffe27a'),[0,o.torso*.72+.09,.155]));return g};
const UO={...ME2,shirt:'#c8372d',long:true,shorts:'#3b4a6b',pants:'#3b4a6b',shoes:'#ffffff'};
const u=jump(new Guy(sc,UO)),tl=jump(new Guy(sc,{...UO,torso:.8,leg:.72,shin:.72,arm:.3,fore:.29}));
const dad=new Guy(sc,{shirt:'#6f8f4e',long:true,shorts:'#8a6a48',pants:'#8a6a48',shoes:'#5a3a22',hair:'#a9adb5',brow:'#8b8f98',stache:'#a9adb5',stacheScale:1.3,style:'buzz',skin:'#f0be98',nose:'#e08d74',sh:.23,r:1.22,torso:.56});
const NAVY='#1f2b4d',cop=new Guy(sc,{shirt:NAVY,long:true,shorts:NAVY,pants:NAVY,shoes:'#111318',sh:.225,r:1.08,hair:'#8a5a2e',brow:'#6b4220',stache:'#8a5a2e',stacheScale:1.35,style:'buzz',skin:'#f0be98',nose:'#dd9c76',torso:.58});
{const g=cop,m=mat('#16203c',{side:2}),h=new T.Group();h.add(mesh(new T.LatheGeometry([[.25,.225],[.2,.245],[.198,.33],[.17,.45],[.1,.525],[0,.545]].map(a=>new T.Vector2(...a)),12),m),mesh(new T.CylinderGeometry(.202,.204,.03,12),'#0b0d14',[0,.262,0]),ico(.028,'#d5dbe0',[0,.56,0]),mesh(new T.OctahedronGeometry(.062,0),glow('#e6ebf0'),[0,.37,.185],[-.18,0,0],[1,1.15,.35]));h.rotation.x=-.05;g.head.add(h);g.torso.add(mesh(new T.CylinderGeometry(1.02,.86,1,8,1),'#d9e83a',[0,.32,0],[0,PI/8,0],[.246,.42,.158]),mesh(new T.CylinderGeometry(1,1,1,8,1),'#dfe6ea',[0,.24,0],[0,PI/8,0],[.232,.05,.153]))}
u.mk=new T.Group();u.mk.add(box(.24,.12,.05,'#9fdcf0',[0,-.005,.165],[.1,0,0]),mesh(new T.LatheGeometry([[.196,.215],[.2,.27],[.17,.36],[.09,.4],[0,.41]].map(a=>new T.Vector2(...a)),10),mat('#5fbfa8',{side:2})));u.head.add(u.mk);
dad.mk=new T.Group();dad.mk.add(box(.24,.12,.06,'#9fdcf0',[0,-.005,.17],[.1,0,0]),mesh(new T.LatheGeometry([[.196,.215],[.2,.27],[.17,.36],[.09,.4],[0,.41]].map(a=>new T.Vector2(...a)),10),mat('#5fbfa8',{side:2})));dad.head.add(dad.mk);
CAST.push(u,tl,dad,cop);
// ---- bits
const lan=prop();{const a=new T.Group();a.add(box(60,.1,40,'#eef3f7',[0,-.06,-14]),box(60,.1,2.6,'#565d6b',[0,-.045,0]),box(60,.02,.1,'#ffffff',[0,.008,-1.12]),box(60,.02,.1,'#ffffff',[0,.008,1.12]));for(let i=0;i<9;i++)a.add(mesh(new T.IcosahedronGeometry(4,1),i%2?'#dfe8ef':'#f4f8fb',[-20+i*5,-1.6,-22-(i%3)*3],[0,i,0],[1.3,.9,1]));noSh(a);lan.add(a);lan.it=[];
 const add=(o,L,X)=>{lan.add(o);lan.it.push([o,L,X])};for(let i=0;i<12;i++){add(box(.6,.012,.09,'#ffffff',[0,.01,0]),21.6,i*1.8);const p=new T.Group();p.add(box(.09,.75,.09,'#8a6a48',[0,.37,-1.9]),box(1.8,.08,.05,'#9a7a56',[.9,.6,-1.9]),box(1.8,.08,.05,'#9a7a56',[.9,.35,-1.9]),box(.13,.05,.13,'#ffffff',[0,.77,-1.9]));add(p,21.6,i*1.8)}
 for(let i=0;i<7;i++){const p=new T.Group(),k=1+.3*(i%3);p.add(cyl(.12,.14,.6,'#6b3a1e',[0,.3,0]),mesh(new T.ConeGeometry(.9,1.4,7),'#3f8f5f',[0,1.2,0]),mesh(new T.ConeGeometry(.7,1.2,7),'#f4f8fb',[0,1.95,0]),mesh(new T.ConeGeometry(.45,.9,7),'#3f8f5f',[0,2.5,0]),mesh(new T.ConeGeometry(.3,.6,7),'#ffffff',[0,2.85,0]));p.scale.setScalar(k);p.position.z=-4.5-(i%2)*2;noSh(p);add(p,25,i*3.57)}
 lan.go=d=>lan.it.forEach(([o,L,X])=>{o.position.x=((X-d)%L+L)%L-L/2})}
const flk=[...Array(80)].map(()=>{const g=prop(),m=mesh(new T.IcosahedronGeometry(.022,0),glow('#ffffff'));m.castShadow=false;g.add(m);return g});
const pod=prop();pod.dk=new T.Group();pod.add(cyl(1.25,1.32,.16,'#ffffff',[0,.08,0],[0,0,0],28),cyl(1.33,1.38,.07,'#16202c',[0,.035,0],[0,0,0],28));
const flr=prop();flr.add(box(30,.1,20,mat('#ffffff',{emissive:'#010101'}),[0,-.05,0]));flr.m=flr.children[0].material;
const gft=(c,r,w,h)=>{const g=prop();g.add(box(w,h,w,c,[0,h/2,0]),box(w*.2,h+.01,w+.01,r,[0,h/2,0]),box(w+.01,h+.01,w*.2,r,[0,h/2,0]));for(const q of[1,-1])g.add(mesh(new T.TorusGeometry(.07,.022,5,10),r,[q*.07,h+.05,0],[0,.4*q,0]));return g};
const gf1=gft('#2f6fd0','#ffd23f',.42,.38),gf2=gft('#d8483e','#ffffff',.34,.5),gf3=gft('#2f8a4a','#ff7f93',.5,.26);
const btB=prop();btB.add(box(.3,.36,.18,'#22262e',[0,.18,0]),box(.31,.13,.19,'#ffd23f',[0,.27,0]),cyl(.03,.03,.05,'#d8483e',[.08,.38,0]),cyl(.03,.03,.05,'#2f6fd0',[-.08,.38,0]));
btB.sg={};for(const k of['48V','60V','72V','23Ah']){const s=sign(1.0,.42,k,'#ffd23f','#16202c');s.scale.setScalar(.26);s.children[0].visible=false;s.position.set(0,.27,.098);btB.add(s);btB.sg[k]=s}
const tbr=prop();tbr.add(cyl(.028,.032,.3,'#ffffff',[0,0,0],[0,0,0],10),cyl(.034,.034,.12,'#2fb7c9',[0,-.05,0],[0,0,0],10),cyl(.012,.012,.12,'#ffffff',[0,.2,0]),box(.03,.07,.04,'#5fd0e0',[0,.27,.02]));
const zap=[...Array(8)].map((_,i)=>{const g=prop();const m=mesh(new T.OctahedronGeometry(.05,0),glow(i%2?'#ffe27a':'#7fe3ff'),[0,0,0],[0,0,0],[.45,1.7,.45]);m.castShadow=false;g.add(m);return g});
const chg=prop();chg.add(box(.26,.12,.16,'#22262e',[0,.06,0]),ico(.025,glow('#ff3a2a'),[.08,.12,.05]));
const dskA=[0,1].map(()=>{const g=prop();g.add(box(.72,.05,.5,'#b98a55',[0,.62,0]),box(.3,.012,.24,'#ffffff',[0,.652,.04],[0,.1,0]));for(const q of[1,-1])g.add(box(.04,.6,.4,'#7f8a96',[q*.31,.3,0]));for(let i=0;i<4;i++)g.add(box(.2,.004,.012,'#5b7fb0',[0,.662,-.03+i*.045],[0,.1,0]));return g});
const brd=prop();{const s=sign(2.0,.9,'E-BIKE EXAM','#2d5a45','#ffffff');brd.add(s,box(2.1,1.0,.04,'#8a5a32',[0,0,-.05]))}
const bmp=prop();bmp.add(mesh(new T.CylinderGeometry(.3,.3,2.4,16),'#ffd23f',[0,-.16,0],[PI/2,0,0]));for(const z of[-.8,0,.8])bmp.add(mesh(new T.CylinderGeometry(.302,.302,.36,16),'#16202c',[0,-.16,z],[PI/2,0,0]));
const lds=prop();{const s=sign(2.3,1.0,'LEEDS','#1f6f4a','#ffffff');s.position.set(0,1.75,0);const s2=sign(1.7,.3,'WELCOME TO','#1f6f4a','#ffffff');s2.position.set(0,2.45,0);lds.add(s,s2);for(const q of[1,-1])lds.add(box(.1,2.2,.08,'#8f98a3',[q*.8,1.1,-.08]))}
const opt=prop();opt.add(box(.8,.08,1.9,'#e6eef2',[0,.5,0]),box(.84,.1,1.94,'#4fb0a0',[0,.44,0]),box(.3,.44,.5,'#8f98a3',[0,.2,0]));
const olm=prop();olm.add(cyl(.03,.03,.9,'#d5dbe0',[0,.5,0]),mesh(new T.CylinderGeometry(.14,.42,.2,14),'#e6eaee',[0,0,0]),cyl(.36,.36,.03,glow('#fffbe0'),[0,-.1,0],[0,0,0],16));
const ecg=prop();{const s=pic(.9,.6,700,(x,W,H,q)=>{x.fillStyle='#0d1f1a';x.fillRect(0,0,W,H);q.ln('#4dff9a',12,[[0,210],[130,210],[165,150],[205,300],[245,80],[290,250],[320,210],[440,210],[475,150],[515,300],[555,80],[600,250],[630,210]]);x.fillStyle='#4dff9a';x.font='60px Archivo';x.fillText('48%',30,385)});ecg.add(box(1.0,.7,.1,'#d5dbe0',[0,0,-.06]),s,cyl(.03,.03,1.4,'#8f98a3',[0,-1.0,-.06]))}
const spn=prop();spn.add(cyl(.014,.014,.26,'#c5ccd4',[0,.1,0]),mesh(new T.TorusGeometry(.04,.016,6,10,4.6),'#c5ccd4',[0,.26,0],[0,0,-.8]));
const spr=prop();spr.add(cyl(.018,.018,.42,'#aab2ba',[0,0,0]));for(let i=0;i<8;i++)spr.add(mesh(new T.TorusGeometry(.055,.014,5,12),'#f0b429',[0,-.15+i*.042,0],[PI/2+.12,0,0]));
const blt=[0,1,2,3,4].map(()=>{const g=prop();g.add(cyl(.03,.03,.03,'#aab2ba',[0,.04,0],[0,0,0],6),cyl(.014,.014,.09,'#aab2ba',[0,-.01,0]));return g});
const bow=prop();for(const q of[1,-1])bow.add(mesh(new T.TorusGeometry(.13,.04,6,12),'#d8483e',[q*.14,0,0],[0,.5*q,0],[1,.7,1]));bow.add(ico(.06,'#d8483e'),box(.07,.3,.02,'#d8483e',[.07,-.17,0],[0,0,.25]),box(.07,.3,.02,'#d8483e',[-.07,-.17,0],[0,0,-.25]));
const whR=prop();whR.add(whl(.33,.058,'#16181d','#aab2ba'));const gfB=gft('#d8483e','#ffffff',1.0,.95);
// ---- your bike
const myb=moto({R:.3,c:'#ffc629',e:'#22262e',fk:'#ffc629'});{const g=myb;for(const q of[1,-1]){const s=sign(1.2,.62,'BEST SON',"#ffffff",'#d8483e');s.scale.setScalar(.2);s.children[0].visible=false;s.position.set(q*.142,.74,.13);s.rotation.y=q*PI/2;g.add(s);for(const[a,y,z,L]of[[.5,.70,-.37,.2],[.62,.735,-.35,.13],[.42,.755,-.41,.1]])g.add(box(.012,.011,L,'#f4f6f8',[q*.102,y,z],[a,0,0]))}g.bl=ico(.045,'#e6ebf0',[.17,1.1,.35],[1,.75,1]);g.add(g.bl,cyl(.05,.05,.014,'#d8483e',[.17,1.085,.35]))}
const gsh=()=>{};
const ham=prop();ham.add(cyl(.02,.024,.55,'#a8733c',[0,.1,0],[0,0,0],8),box(.24,.11,.11,'#8f98a3',[0,.4,0]),cyl(.068,.068,.06,'#aab2ba',[.14,.4,0],[0,0,PI/2],8),box(.12,.05,.08,'#8f98a3',[-.16,.4,0]));
const lst=frm(.62,'#ffffff');
const pho=prop();{pho.add(box(1.06,2.02,.07,'#16202c',[0,0,-.04]),box(.98,1.94,.01,'#ffffff',[0,0,0]));const p=new T.Mesh(new T.PlaneGeometry(.94,.94*840/720),new T.MeshBasicMaterial({map:lst.o.t}));p.position.set(0,.37,.008);pho.add(p);const q=pic(.94,.72,900,(x,W,H)=>{x.fillStyle='#ffffff';x.fillRect(0,0,W,H);x.fillStyle='#16202c';x.textBaseline='middle';x.textAlign='left';x.font='118px Archivo';x.fillText('£400',30,75);x.font='56px Archivo';x.fillText('E-BIKE. HARDLY USED',30,180,W-60);x.fillStyle='#d8483e';x.fillText('NO TIME WASTERS',30,262,W-60);x.fillStyle='#7d8794';x.font='44px Archivo';x.fillText('Seller: SUSAN_67',30,345);x.fillStyle='#2f6fd0';x.beginPath();x.roundRect(30,430,W-60,150,36);x.fill();x.fillStyle='#fff';x.textAlign='center';x.font='66px Archivo';x.fillText('MESSAGE SELLER',W/2,508)});q.position.set(0,-.575,.009);pho.add(q)}
const cht=prop();cht.add(box(1.06,2.02,.07,'#16202c',[0,0,-.04]),box(.98,1.94,.01,'#e8eef4',[0,0,0]),box(.98,.24,.012,'#2f6fd0',[0,.85,.003]));{const h=sign(.98,.24,'SUSAN_67','#2f6fd0','#ffffff');h.children[0].visible=false;h.position.set(.0,.85,.014);cht.add(h);const bub=(t,c,f,X,Y,w)=>{const s=sign(w,.24,t,c,f);s.children[0].visible=false;s.position.set(X,Y,.012);cht.add(s);return s};cht.a=bub('STILL AVAILABLE?','#2fa85a','#ffffff',.06,.42,.8);cht.b=bub('YES MATE','#ffffff','#16202c',-.17,.06,.56);cht.c=bub('. . .','#ffffff','#7d8794',-.3,.06,.28)}
const lock=prop();lock.add(mesh(new T.TorusGeometry(.17,.03,7,14,4.4),'#33383f',[0,.03,0],[PI/2,0,.6]),box(.14,.07,.1,'#f0b429',[.12,.05,.14],[0,.5,0]));
const puf=[...Array(8)].map(()=>{const g=prop(),m=mesh(new T.IcosahedronGeometry(.12,1),new T.MeshBasicMaterial({color:'#d5dbe0',transparent:true,opacity:.8}));m.castShadow=false;g.add(m);return g});
const note=prop();note.add(box(.24,.32,.006,'#ffffff'));{const s=sign(.9,.3,'£380',"#ffffff",'#d8483e');s.scale.setScalar(.24);s.children[0].visible=false;s.position.set(0,.05,.006);note.add(s);for(let i=0;i<3;i++)note.add(box(.16,.012,.002,'#7d8794',[0,-.03-i*.04,.005]))}
const rsn=prop();{const s=sign(1.9,.62,'ELM ROAD','#ffffff','#16202c');rsn.add(s);for(const q of[1,-1])rsn.add(box(.08,1.5,.08,'#33383f',[q*.7,-.9,-.05]))}
const clo=[['#e0559b',.0],['#5fb4ff',-.25],['#ffffff',-.5]].map(([c,z])=>{const g=prop();g.add(box(.42,.02,.2,c,[0,.0,0]),box(.02,.34,.2,c,[.21,-.16,0]),box(.02,.34,.2,c,[-.21,-.16,0]));g.zz=z;return g});
// ---- have a go
const ebk=moto({R:.3,c:'#ff6a2a',e:'#22262e',fk:'#ff6a2a',n:'FAST'});
const pst2=new Guy(sc,{shirt:'#d8483e',shorts:'#2b3040',hair:'#8a5a2e',brow:'#6b4220',style:'buzz',skin:'#e8b48c',cap:'#b5342b',sh:.21,shoes:'#22262c'});{const g=pst2;g.torso.add(box(.34,.26,.14,'#c8372d',[.1,.12,-.22]));bar_(g.torso,[-.17,.55,.12],[.2,.1,.13],.018,'#7a1f18')}
const vic=new Guy(sc,{shirt:'#1d2027',long:true,shorts:'#1d2027',pants:'#1d2027',shoes:'#0f1115',collar:1,hair:'#d9d9e0',brow:'#b5b5bf',style:'buzz',skin:'#f2c4a0',nose:'#e29f80',sh:.2,r:1.1,torso:.57});vic.torso.add(box(.1,.055,.03,'#ffffff',[0,.565,.12]),box(.025,.17,.02,'#f0b429',[0,.32,.165]),box(.1,.025,.02,'#f0b429',[0,.35,.165]));
const kid=new Guy(sc,{shirt:'#8ad04a',shorts:'#2f6fd0',hair:'#c9632e',brow:'#a84a14',style:'short',skin:'#f6cfae',nose:'#e8a27c',sh:.15,torso:.4,leg:.3,shin:.3,arm:.23,fore:.23,r:.88,head:1.08,cap:'#2f6fd0',shoes:'#ffffff'});
CAST.push(pst2,vic,kid);
const bagS=[0,1].map(i=>{const g=prop(),c=i?'#ffd23f':'#5fb4ff';g.add(box(.3,.34,.18,c,[0,.17,0]),mesh(new T.TorusGeometry(.08,.012,5,10,PI),c,[0,.34,0]),i?cyl(.035,.03,.3,'#d9a05a',[.06,.4,0],[0,0,-.25],7):ico(.07,'#58b947',[-.05,.37,0]),i?ico(.05,'#d8483e',[-.07,.36,0]):cyl(.04,.04,.2,'#ffffff',[.07,.4,0],[0,0,0],8));return g});
const ltr=[...Array(9)].map(()=>{const g=prop();g.add(box(.2,.13,.01,'#ffffff'),box(.035,.04,.012,'#d8483e',[.065,.03,0]));return g});
const mkCar=(c,pol)=>{const g=prop(),gl=new T.MeshBasicMaterial({color:'#bfe6ff',transparent:true,opacity:.28,depthWrite:false}),d='#1b1e25';g.add(box(3.7,.46,1.5,c,[0,.62,0]),box(3.5,.16,1.46,d,[0,.34,0]),box(1.0,.1,1.42,c,[1.25,.89,0],[0,0,-.06]),box(.62,.1,1.42,c,[-1.5,.9,0]),box(1.75,.07,1.34,c,[-.2,1.74,0]),box(1.8,.05,1.3,d,[-.2,.82,0]));
 for(const z of[.66,-.66])g.add(box(.07,.92,.06,c,[.86,1.33,z],[0,0,.42]),box(.07,.88,.06,c,[-.35,1.3,z]),box(.07,.92,.06,c,[-1.22,1.33,z],[0,0,-.3]));
 for(const X of[-1.15,1.15])for(const z of[.7,-.7])g.add(cyl(.34,.34,.18,'#16181d',[X,.34,z],[PI/2,0,0],14),cyl(.18,.18,.2,'#c5ccd4',[X,.34,z],[PI/2,0,0],8));
 for(const z of[.55,-.55])g.add(box(.05,.14,.3,glow('#fff6cf'),[1.85,.7,z]),box(.05,.14,.26,glow('#ff5a4a'),[-1.85,.7,z]));
 for(const[X,w]of[[.24,1.0],[-.76,.72]]){const p=mesh(new T.PlaneGeometry(w,.72),gl,[X,1.32,.67]);p.castShadow=false;g.add(p)}
 g.add(box(.5,.5,.5,'#33383f',[-.2,1.05,-.33]),mesh(new T.TorusGeometry(.15,.02,6,14),'#16181d',[.62,1.1,.33],[0,PI/2-.3,0]));
 if(pol){for(let i=0;i<10;i++)for(let k=0;k<2;k++)g.add(box(.36,.13,.02,(i+k)%2?'#2456c8':'#ffe11f',[-1.64+i*.364,.55+k*.13,.76]));const s=sign(1.0,.2,'POLICE','#ffffff','#2456c8');s.children[0].visible=false;s.position.set(-.05,.75,.785);g.add(s);
  g.bA=mesh(new T.BoxGeometry(.2,.15,.5),glow('#2a6bff'),[-.2,1.86,.33]);g.bB=mesh(new T.BoxGeometry(.2,.15,.5),glow('#2a6bff'),[-.2,1.86,-.33]);g.hA=mesh(new T.IcosahedronGeometry(.32,1),new T.MeshBasicMaterial({color:'#5a9bff',transparent:true,opacity:.45,depthWrite:false}),[-.2,1.88,.33]);g.hB=g.hA.clone();g.hB.position.z=-.33;[g.bA,g.bB,g.hA,g.hB].forEach(m=>m.castShadow=false);g.add(box(.26,.05,1.3,d,[-.2,1.79,0]),g.bA,g.bB,g.hA,g.hB)}
 return g};
const pcar=mkCar('#f4f6f8',1),aud=mkCar('#7d8794',0);
const shp=prop();{const a=new T.Group(),b='#c98b6a';a.add(box(18,4.6,.2,b,[0,2.3,-1.3]),box(18,.1,4.0,'#c5c9ce',[0,-.05,.7]),box(18,.14,.16,'#a7adb5',[0,-.05,2.72]),box(18,.1,9,'#565d6b',[0,-.1,7.2]));for(let i=0;i<8;i++)a.add(box(.02,.012,4,'#a7adb5',[-7+i*2,.003,.7]));for(let i=0;i<90;i++)a.add(box(.3,.11,.02,i%2?'#d9a07f':'#b87a5a',[-8.6+((i*37)%172)/10,.3+((i*23)%42)/10,-1.19]));
 a.add(box(4.9,2.9,.12,'#2f8a4a',[0,1.45,-1.18]),box(2.5,1.75,.04,glow('#ffe9a8'),[-.95,1.45,-1.1]),box(1.0,2.2,.05,'#1f6f3a',[1.35,1.1,-1.1]),box(.74,1.3,.03,glow('#ffe9a8'),[1.35,1.4,-1.06]),box(.05,.3,.06,'#f0b429',[.98,1.0,-1.04]));
 for(let k=0;k<2;k++){a.add(box(2.4,.05,.12,'#8a5a32',[-.95,.98+k*.72,-1.05]));for(let i=0;i<9;i++)a.add(cyl(.075,.075,.26+.06*(i%3),['#d8483e','#5fb4ff','#ffd23f','#58b947','#e0559b'][(i*3+k)%5],[-1.95+i*.25,1.15+k*.72,-1.04],[0,0,0],8))}
 for(let i=0;i<12;i++)a.add(box(.408,.05,.85,i%2?'#ffffff':'#d8483e',[-2.24+i*.408,2.58,-.78],[.42,0,0]));
 for(let i=-1;i<2;i+=2)a.add(box(1.2,1.4,.06,'#ffffff',[i*4.6,1.7,-1.18]),box(1.05,1.25,.05,glow('#a9dcf2'),[i*4.6,1.7,-1.15]));
 noSh(a);const s=sign(3.6,.62,'CORNER SHOP','#16202c','#ffffff');s.position.set(0,3.2,-1.1);shp.add(a,s)}
const smr=prop();{const a=new T.Group();a.add(box(60,.1,40,'#7cc46a',[0,-.06,-14]),box(60,.1,2.8,'#565d6b',[0,-.045,0]),box(60,.02,.1,'#ffffff',[0,.008,1.25]),box(60,.06,.9,'#c5c9ce',[0,-.01,-1.9]));for(let i=0;i<9;i++)a.add(mesh(new T.IcosahedronGeometry(4,1),i%2?'#6ab55a':'#8bd07a',[-20+i*5,-1.6,-24-(i%3)*3],[0,i,0],[1.3,.9,1]));noSh(a);smr.add(a);smr.it=[];const add=(o,L,X)=>{smr.add(o);smr.it.push([o,L,X])};
 for(let i=0;i<12;i++){add(box(.6,.012,.09,'#ffffff',[0,.01,-.9]),21.6,i*1.8);const p=new T.Group();p.add(box(1.5,.55,.35,i%2?'#4f9f4a':'#5bb056',[0,.27,-2.7]));noSh(p);add(p,21.6,i*1.8)}
 for(let i=0;i<7;i++){const p=new T.Group();p.add(cyl(.12,.15,1.3,'#7a4a22',[0,.65,0]),ico(.8,i%2?'#4faa50':'#63bf5c',[0,1.9,0],[1,1.05,1]),ico(.5,'#7bcf6c',[.4,2.3,.1]));p.scale.setScalar(1+.2*(i%3));p.position.z=-4.2-(i%2)*1.6;noSh(p);add(p,28,i*4)}
 for(let i=0;i<5;i++){const p=new T.Group(),c=['#c98b6a','#e3c9a2','#b5654a','#d9b48a','#cfa27c'][i];p.add(box(3.4,2.8,2,c,[0,1.4,0]),mesh(new T.ConeGeometry(2.7,1.4,4),'#7a4a3a',[0,3.45,0],[0,PI/4,0]),box(.7,1.5,.06,['#d8483e','#2f6fd0','#f0b429','#2f9c95','#8a5bd6'][i],[.9,.75,1.02]),box(1.2,.9,.06,'#fff2c4',[-.6,1.6,1.02]));p.position.z=-8;noSh(p);add(p,30,i*6)}
 smr.go=d=>smr.it.forEach(([o,L,X])=>{o.position.x=((X-d)%L+L)%L-L/2})}
const mkBld=(c,r,t,sb,sf)=>{const g=prop();g.add(box(5,2.5,1.4,c,[0,1.25,0]),box(5.3,.3,1.6,r,[0,2.6,0]),box(.9,1.5,.06,'#3b4454',[0,.75,.72]));for(const X of[-1.9,-1.05,1.05,1.9])g.add(box(.6,.8,.06,glow('#fff2c4'),[X,1.1,.72]));const s=sign(3.4,.8,t,sb,sf);s.position.set(0,2.98,.6);g.add(s,box(.1,.5,.1,'#3b4454',[-1,2.8,.4]),box(.1,.5,.1,'#3b4454',[1,2.8,.4]));noSh(g);return g};
const bSc=mkBld('#c9714f','#7a4a3a','SCHOOL','#2f6fd0','#ffffff'),bBi=mkBld('#8a5bd6','#ffd23f','BINGO','#e0559b','#fff27a');for(let i=0;i<14;i++)bBi.add(ico(.07,glow(i%2?'#fff6cf':'#ffd23f'),[-1.95+i*.3,2.68,.84]));
// ---- the street
const hs=prop();{const a=new T.Group(),b='#b5654a',D=(X,c,n,l)=>{for(const q of[1,-1])a.add(box(.1,2.2,.3,'#ffffff',[X+q*.52,1.1,.02]));a.add(box(1.14,.12,.3,'#ffffff',[X,2.24,.02]),box(1.3,.12,.6,'#c9c3b8',[X,.04,.35]));const g=new T.Group();g.position.set(X-.47,.1,0);g.add(box(.94,2.06,.08,c,[.47,1.03,0]),box(.3,.55,.1,l,[.27,1.5,0]),box(.3,.55,.1,l,[.67,1.5,0]),box(.7,.55,.1,l,[.47,.6,0]),box(.24,.05,.06,'#f0b429',[.47,1.08,.06]),ico(.035,'#f0b429',[.84,1.05,.07]));const s=sign(.8,.64,n,'#16202c','#ffffff');s.scale.setScalar(.27);s.position.set(.47,1.88,.055);g.add(s);hs.add(g);return g};
 hs.d12=D(-1.5,'#d8483e','12','#e0655a');hs.d14=D(1.5,'#2f6fd0','14','#5a90e0');
 for(const [X,w] of[[-4.6,5.0],[0,1.84],[4.6,5.0]])a.add(box(w,2.3,.2,b,[X,1.15,-.05]));a.add(box(14,2.6,.2,b,[0,3.6,-.05]),box(14,.1,3,'#e3c9a2',[0,-.06,-1.5]),box(14,4,.1,glow('#f0dcae'),[0,2,-2.6]));
 for(let i=0;i<60;i++){const X=-3.4+((i*37)%68)/10,Y=2.45+((i*23)%20)/10;a.add(box(.3,.11,.02,i%2?'#c47a5e':'#a2553c',[X,Y,.056]))}for(let i=0;i<14;i++)a.add(box(.26,.11,.02,i%2?'#c47a5e':'#a2553c',[-.7+((i*5)%9)*.17,.3+((i*7)%14)*.14,.056]));
 winF(a,-3.2,1.5,1.2,1.1,.07,'#ffe9a8');winF(a,3.2,1.5,1.2,1.1,.07,'#ffe9a8');
 a.add(box(18,.1,7,'#6faa5f',[0,-.05,3.5]),box(1.1,.03,6.6,'#bfc3c9',[-1.5,.005,3.6]),box(1.1,.03,6.6,'#bfc3c9',[1.5,.005,3.6]),box(18,.1,8,'#565d6b',[0,-.06,11]));
 for(let i=-2;i<3;i++){const X=i*4.2;a.add(box(3.7,3.2,.3,['#c98b6a','#d9b48a','#b5654a','#cfa27c','#c27257'][i+2],[X,1.6,16]),mesh(new T.ConeGeometry(2.7,1.5,4),'#7a4a3a',[X,3.9,16],[0,PI/4,0]),box(.8,1.7,.1,'#3f6f9c',[X+.9,.85,15.8]),box(1.2,.9,.1,'#fff2c4',[X-.7,1.7,15.8]))}
 for(const [X,w] of[[-4.6,5.0],[0,1.84],[4.6,5.0]])a.add(box(w,3.4,.03,'#f0dcae',[X,1.7,-.17]));a.add(box(14,1.2,.03,'#f0dcae',[0,2.9,-.17]));
 noSh(a);hs.add(a)}
const ext=prop();{const b='#9a5f4c',a=new T.Group(),gw=glow('#efe5d3');a.add(box(14,.1,9,'#565d6b',[0,-.05,4.5]),box(5,4.6,.2,b,[-3.75,2.3,0]),box(5,4.6,.2,b,[3.75,2.3,0]),box(2.5,.95,.2,b,[0,.475,0]),box(2.5,1.85,.2,b,[0,3.675,0]));
 for(let i=0;i<46;i++){const X=-2.4+((i*37)%49)/10,Y=.12+((i*23)%43)/10;if(Math.abs(X)<1.5&&Y>.7&&Y<2.95)continue;a.add(box(.36,.13,.02,i%2?'#ad705b':'#874f3e',[X,Y,.105]))}
 for(const q of[1,-1])a.add(box(.08,1.9,.3,'#e9ecef',[q*1.25,1.85,0]));a.add(box(2.6,.08,.34,'#e9ecef',[0,.93,0]),box(2.6,.08,.3,'#e9ecef',[0,2.78,0]));
 a.add(box(9,.1,4.2,'#6f7986',[0,-.05,-2.15]));for(const m of[box(9,4,.1,gw,[0,2,-4]),box(9,.45,.02,glow('#3cb0a8'),[0,1.05,-3.94]),box(9,.08,.02,glow('#f0b429'),[0,1.32,-3.94]),box(9,.1,4.2,glow('#c9d0d8'),[0,3.6,-2.15])])a.add(m);
 noSh(a);ext.add(a);const s=sign(1.5,.5,'THE GYM','#16202c','#f0b429');s.position.set(0,3.25,.14);ext.add(s)}
const rn=[...Array(90)].map((_,i)=>{const g=prop();const m=mesh(new T.BoxGeometry(.011,.24,.011),new T.MeshBasicMaterial({color:'#bfe0f5',transparent:true,opacity:.75}));m.castShadow=m.receiveShadow=false;g.add(m);return g});

let batt=0;
// ---------------- props for this film
sc.environment=null;
const mkG=(o)=>{const g=new Guy(sc,o);CAST.push(g);return g};
const jbk=mkG({shirt:'#f4f6f8',shorts:'#3f69a8',pants:'#3f69a8',shoes:'#6b4a2f',hair:'#7a4b2a',skin:'#f0be98',nose:'#dd9c76',style:'short',sh:.215,r:1.05});jbk.torso.add(cyl(.17,.17,.05,'#5a3a22',[0,-.02,0],[0,0,0],8),box(.07,.055,.03,'#e0b84a',[0,-.02,.165]));
const own=mkG({shirt:'#22262e',shorts:'#4b5563',pants:'#4b5563',shoes:'#16181d',hair:'#a9adb5',brow:'#8b8f98',stache:'#a9adb5',stacheScale:1.3,style:'buzz',skin:'#e8b48c',sh:.245,r:1.25,torso:.58});
const sqr=prop();{const f='#d8483e';for(const s of[1,-1])for(const z of[.0,-1.0])sqr.add(box(.09,2.3,.09,f,[s*.72,1.15,z]));for(const s of[1,-1])sqr.add(box(.09,.09,1.1,f,[s*.72,2.28,-.5]),box(.09,.09,1.3,f,[s*.72,.05,-.45]),box(.1,.06,.2,'#33383f',[s*.72,1.36,.1]),box(.1,.12,.04,'#33383f',[s*.72,1.41,.19]));sqr.add(box(1.5,.09,.09,f,[0,2.28,0]),box(1.5,.09,.09,f,[0,2.28,-1]),box(1.5,.3,.05,'#16202c',[0,2.28,.06]));const q=sign(1.4,.26,'SQUAT RACK','#16202c','#ffffff');q.position.set(0,2.28,.1);sqr.add(q)}
const sbr=prop();sbr.add(cyl(.018,.018,2.15,'#d5dbe0',[0,0,0],[0,0,PI/2]));sbr.p=[1,-1].map(s=>[[.27,.84,'#d8483e'],[.27,.92,'#2f6fd0'],[.21,.99,'#f0b429']].map(([R,d,c])=>{const m=cyl(R,R,.07,c,[s*d,0,0],[0,0,PI/2],18);sbr.add(m);return m}));
const lgp=prop();{const d='#33383f',y='#f0b429';lgp.add(box(2.7,.1,.7,d,[0,.05,0]),box(.55,.12,.6,'#d8483e',[-.62,.42,0]),box(.12,.95,.6,'#d8483e',[-1.02,.85,0],[0,0,.4]),box(.1,.4,.5,d,[-.65,.22,0]));for(const z of[.3,-.3])lgp.add(box(2.0,.07,.07,d,[.5,.95,z],[0,0,.62]));lgp.sl=new T.Group();lgp.sl.add(box(.09,1.0,.95,y,[0,0,0],[0,0,.62]));for(const s of[1,-1])lgp.sl.add(cyl(.28,.28,.14,'#22262c',[.1,.12,s*.62],[PI/2,0,0],16),cyl(.2,.2,.1,'#d8483e',[.1,.12,s*.75],[PI/2,0,0],16));lgp.add(lgp.sl)}
const tdm=prop();{tdm.add(box(2.2,.18,.9,'#2b3038',[0,.1,0]),box(2.0,.02,.66,'#14171b',[0,.2,0]));tdm.st=[...Array(8)].map((_,i)=>{const m=box(.05,.006,.66,'#4b5563',[0,.213,0]);tdm.add(m);return m});for(const z of[.4,-.4])tdm.add(box(.07,1.2,.07,'#cfd5db',[1.0,.7,z]),box(.6,.05,.05,'#cfd5db',[.75,1.12,z]));tdm.add(box(.1,.42,.95,'#2b3038',[1.05,1.38,0],[0,0,-.25]))}
const hol=prop();{hol.add(box(9,4,.1,'#e9dfcf',[0,2,0]),box(9,.5,.02,'#2f9c95',[0,.95,.06]),box(9,.14,.04,'#3a424d',[0,.07,.06]));const k=glow('#a9dcf2'),e=mat('#8a7d68');for(const[m,s,z]of[[e,1.13,.075],[k,1,.09]])hol.add(mesh(new T.CircleGeometry(.23*s,14),m,[0,1.86,z]),mesh(new T.PlaneGeometry(.52*s,.8*s),m,[0,1.28,z]),mesh(new T.PlaneGeometry(.18*s,.85*s),m,[.42,1.62,z],[0,0,-.75]),mesh(new T.PlaneGeometry(.18*s,.85*s),m,[-.42,1.62,z],[0,0,.75]),mesh(new T.PlaneGeometry(.2*s,.95*s),m,[.26,.6,z],[0,0,.32]),mesh(new T.PlaneGeometry(.2*s,.95*s),m,[-.26,.6,z],[0,0,-.32]));noSh(hol)}
const brk=[...Array(18)].map((_,i)=>{const g=prop();g.add(box(.14+.05*(i%3),.1,.1,i%2?'#e9dfcf':'#c9bda8'));return g});
const tkt=prop();{const s=sign(1.5,.8,'No. 412','#ffffff','#16202c','SQUAT RACK');s.children[0].visible=false;tkt.add(box(1.6,.95,.02,'#ffffff',[0,0,-.015]),s,box(1.6,.07,.025,'#d8483e',[0,.44,-.01]));for(let i=0;i<11;i++)tkt.add(cyl(.045,.045,.05,'#2f6fd0',[-.75+i*.15,-.49,0],[PI/2,0,0],10))}
const nsv=prop();{const s=sign(2.2,.9,'NOW SERVING\n003','#16202c','#ff5a4a');nsv.add(s)}
const clp=prop();clp.add(box(.3,.4,.02,'#8a5a32'),box(.26,.34,.012,'#ffffff',[0,-.015,.012]),box(.1,.04,.03,'#aab1ba',[0,.19,.015]));for(let i=0;i<6;i++)clp.add(box(.19,.012,.004,i===4?'#d8483e':'#7d8794',[0,.1-i*.045,.02]));
const mgy=prop();{const a=new T.Group(),b='#8f98a3';a.add(box(24,.1,24,'#565d6b',[0,-.05,8]),box(24,.12,1.8,'#c5c9ce',[0,-.02,.7]),box(5.4,4.6,.2,b,[-3.6,2.3,-.3]),box(16,4.6,.2,b,[8.9,2.3,-.3]),box(1.8,2.2,.2,b,[0,3.5,-.3]),box(16,4.6,.2,b,[-14.2,2.3,-.3]));for(let i=0;i<14;i++)a.add(box(.06,4.6,.05,'#7d8794',[-11+i*1.7,2.3,-.19]));a.add(box(1.8,2.4,.1,'#fff2c4',[0,1.2,-.6]),box(.08,2.4,.24,'#16202c',[-.9,1.2,-.25]),box(.08,2.4,.24,'#16202c',[.9,1.2,-.25]),box(1.9,.1,.26,'#16202c',[0,2.42,-.25]));const s=sign(4.0,1.1,'THE GYM','#d8483e','#ffffff');s.position.set(0,3.35,-.1);a.add(s);for(let i=0;i<8;i++)a.add(box(.09,.012,3.6,'#ffffff',[-7.6+i*2.2,.006,6.5]));noSh(a);a.traverse(o=>{o.receiveShadow=true});mgy.add(a)}
const cr2=mkCar('#2f6fd0',0),cr3=mkCar('#d8483e',0),cr4=mkCar('#f0b429',0);
const tmb=prop();for(let i=0;i<16;i++)tmb.add(mesh(new T.TorusGeometry(.2+.012*(i%4),.008,4,12),'#b08d57',[0,0,0],[i*.7,i*1.1,i*.4]));
const shoe=()=>{const g=prop();g.add(box(.13,.045,.34,'#ffffff',[0,.022,0]),box(.12,.08,.32,'#e5532d',[0,.085,-.005]),box(.12,.09,.15,'#e5532d',[0,.16,-.085]),box(.07,.02,.12,'#ffffff',[0,.135,.05],[.25,0,0]),box(.126,.03,.06,'#ffffff',[0,.09,-.06]));return g};const so1=shoe(),so2=shoe();
// big flat faces that cross the camera plane can drop out for one frame: split them up
for(const g of[G.room,G.front,flr,mgy,hol])g?.traverse(o=>{const p=o.geometry?.parameters;if(!p||!/Box|Plane/.test(o.geometry.type))return;const n=v=>Math.max(1,Math.min(32,Math.ceil((v||0)/.6)));if(Math.max(p.width,p.height,p.depth||0)<3)return;o.geometry=/Box/.test(o.geometry.type)?new T.BoxGeometry(p.width,p.height,p.depth,n(p.width),n(p.height),n(p.depth)):new T.PlaneGeometry(p.width,p.height,n(p.width),n(p.height))});
// ---------------- pinned
const PBN=new Bench(sc,0,0,'#d8483e');PROPS.push(PBN.g,PBN.bar);const mclp=[1,-1].map(s=>{const m=box(.05,.1,.1,glow('#ff3b30'),[s*.995,0,0]);PBN.bar.add(m);return m});
const pl50=[];for(const s of[1,-1]){const q=sign(.2,.12,'50','#22262c','#ffffff');q.children[0].visible=false;q.position.set(s*.82,.13,.24);pl50.push(q);PBN.bar.add(q)}
const cln=mkG({shirt:'#f0b429',shorts:'#33506b',pants:'#33506b',shoes:'#22262c',hair:'#4a4a52',brow:'#3a3a42',stache:'#4a4a52',stacheScale:1.1,style:'flat',skin:'#c98d5e',nose:'#ad7446',sh:.215,r:1.1});
const blk=mkG({shirt:'#2b3040',vest:true,shorts:'#d8483e',shoes:'#ffffff',hair:'#1d1a1a',skin:'#e0a47a',nose:'#c98a62',style:'buzz',sh:.25,r:1.25,torso:.55});
const hvr=prop();hvr.add(cyl(.2,.23,.3,'#d8483e',[0,.22,0],[0,0,0],12),cyl(.17,.2,.1,'#22262c',[0,.42,0],[0,0,0],12),box(.12,.05,.05,'#22262c',[0,.5,0]));for(const s of[1,-1])hvr.add(cyl(.07,.07,.04,'#22262c',[s*.2,.07,0],[0,0,PI/2],10));
const htb=prop();htb.tb=mesh(new T.CylinderGeometry(.022,.022,1,7),'#cfd5db');htb.hd=box(.36,.06,.14,'#22262c');htb.add(htb.tb,htb.hd);
const nwin=prop();nwin.gl=new T.MeshBasicMaterial({color:'#131a3d'});{const m=mesh(new T.PlaneGeometry(5,2.3,10,6),nwin.gl,[0,0,0]);m.castShadow=false;nwin.add(m,box(5.2,.1,.1,'#ffffff',[0,1.17,0]),box(5.2,.1,.1,'#ffffff',[0,-1.17,0]));for(const q of[-2.55,-.85,.85,2.55])nwin.add(box(.08,2.4,.08,'#ffffff',[q,0,.02]))}
const bst=[...Array(5)].map((_,j)=>{const g=prop();g.m=new T.MeshBasicMaterial({color:'#fff',transparent:true,depthWrite:false});g.d=[...Array(30)].map((_,i)=>{const m=mesh(new T.IcosahedronGeometry(.04,0),g.m);m.castShadow=m.receiveShadow=false;g.add(m);return m});return g});
const BCL=['#ff4f6d','#ffd23f','#4fd8ff','#b57bff','#6dff8b'];
const bph=prop();{bph.add(box(.95,1.75,.09,'#16202c'));const f=sign(.84,1.6,'MUM','#2b3a67','#ffffff');f.children[0].visible=false;f.position.set(0,0,.052);bph.add(f);bph.bt=mesh(new T.CircleGeometry(.13,20),glow('#39d56b'),[.2,-.55,.06]);bph.add(bph.bt,mesh(new T.CircleGeometry(.13,20),glow('#ff4a3d'),[-.2,-.55,.06]))}
const stl=prop();stl.add(box(.3,.05,.3,'#8a5a32',[0,.6,0]),cyl(.03,.03,.6,'#33383f',[0,.3,0]),box(.26,.04,.26,'#33383f',[0,.02,0]));
const grv=prop();grv.add(box(1.7,1.5,.25,'#9aa3ad',[0,.75,0]),cyl(.85,.85,.25,'#9aa3ad',[0,1.5,0],[PI/2,0,0],24),box(2.1,.16,.6,'#7d8794',[0,.08,0]));{const q=sign(1.5,1.0,'DIED DOING\nWHAT HE LOVED','#9aa3ad','#2b3040');q.children[0].visible=false;q.position.set(0,1.2,.14);grv.add(q)}
// ---------------- what it cost
sc.environment=new T.PMREMGenerator(r).fromScene(new RoomEnvironment(),.04).texture;sc.environmentIntensity=.32;
const EB=prop();EB.b=makeBike('ss3');EB.add(EB.b);
const wtc=prop();{const a=mat('#ffc832',{emissive:'#5a3d00'});wtc.add(mesh(new T.TorusGeometry(.043,.012,6,14),a,[0,0,0],[PI/2,0,0]),cyl(.037,.037,.022,a,[0,0,.05],[PI/2,0,0],14),cyl(.028,.028,.024,glow('#ffffff'),[0,0,.052],[PI/2,0,0],14),box(.005,.02,.004,'#16202c',[0,.008,.066]),box(.016,.005,.004,'#16202c',[.006,0,.066]))}
const gln=prop();for(const q of[0,1])gln.add(mesh(new T.OctahedronGeometry(.05),glow('#ffffff'),[0,0,0],[0,0,q*PI/2],[.16,1.3,.16]));
const sld=prop();{const s=sign(1.5,.8,'SOLD','#2f8a4a','#ffffff');s.scale.setScalar(.36);sld.add(s)}
const phs=prop();phs.add(box(.36,.66,.035,'#16202c'),box(.33,.62,.006,glow('#ffffff'),[0,0,.018]));{const a=sign(1,.42,'SOLD','#2f8a4a','#ffffff');a.scale.setScalar(.3);a.position.set(0,.16,.024);const b=sign(1,.5,'£400','#ffffff','#16202c');b.children[0].visible=false;b.scale.setScalar(.31);b.position.set(0,-.04,.024);phs.add(a,b,box(.26,.07,.006,glow('#2f6fd0'),[0,-.22,.022]))}
const pmp=prop();pmp.h=new T.Group();pmp.h.add(cyl(.012,.012,.5,'#c5ccd4',[0,.25,0]),box(.32,.045,.05,'#16202c',[0,.5,0]));pmp.add(box(.3,.03,.14,'#16202c',[0,.015,0]),cyl(.04,.045,.5,'#d8483e',[0,.27,0]),pmp.h);
const hos=prop();hos.m=cyl(.012,.012,1,'#16202c');hos.add(hos.m);
const wsh=prop();{wsh.add(box(1.0,1.2,.8,'#f4f6f8',[0,.6,0]),box(.98,.16,.02,'#d5dbe0',[0,1.08,.405]),cyl(.05,.05,.04,'#8f98a3',[.34,1.08,.42],[PI/2,0,0],12),box(.26,.09,.03,'#ffffff',[-.3,1.08,.41]),box(.12,.06,.02,glow('#ff5a4a'),[.08,1.08,.415]),cyl(.36,.36,.04,'#22262e',[0,.54,.40],[PI/2,0,0],24));wsh.rg=mesh(new T.TorusGeometry(.36,.05,8,28),'#c5ccd4',[0,.54,.42]);wsh.gs=mesh(new T.CircleGeometry(.34,24),new T.MeshBasicMaterial({color:'#7fd0ee',transparent:true,opacity:.3,depthWrite:false}),[0,.54,.62]);wsh.gs.castShadow=false;wsh.add(wsh.rg,wsh.gs)}
const bbl=[...Array(16)].map((_,i)=>{const g=prop(),o=ico(.05+.03*(i%3),new T.MeshLambertMaterial({color:'#ffffff',transparent:true,opacity:.85,emissive:'#666'}));o.castShadow=false;g.add(o);return g});
const byr=new Guy(sc,{shirt:'#f28c1b',long:true,shorts:'#26304a',pants:'#26304a',shoes:'#8a5a32',hair:'#6b3a1e',brow:'#6b3a1e',beard:'#7a4526',style:'buzz',skin:'#f0be98',nose:'#e08d74',sh:.25,r:1.24,torso:.6});byr.torso.add(box(.5,.05,.02,glow('#e8f0c0'),[0,.3,.176]),box(.05,.5,.02,glow('#e8f0c0'),[.13,.32,.186]),box(.05,.5,.02,glow('#e8f0c0'),[-.13,.32,.186]));
const bkid=new Guy(sc,{shirt:'#2f6fd0',shorts:'#d8483e',hair:'#8a4b2c',brow:'#6d3a20',style:'short',skin:'#f4cdb4',nose:'#ef9a86',sh:.15,torso:.36,arm:.21,fore:.2,leg:.27,shin:.27,r:.86,head:1.0,shoes:'#ffffff'});bkid.head.add(mesh(new T.ConeGeometry(.11,.3,10),'#ffd23f',[0,.45,0],[0,0,.1]),ico(.045,'#d8483e',[-.02,.61,0]));bkid.torso.add((()=>{const s=sign(.5,.5,'8','#ffd23f','#16202c');s.scale.setScalar(.34);s.position.set(.0,.2,.125);return s})());
CAST.push(byr,bkid);
const vsg=sign(2.6,.8,'DAZ PLASTERING','#f4f6f8','#2f6fd0');vsg.children[0].visible=false;const vsp=prop();vsp.add(box(2.7,.95,.02,'#f4f6f8',[0,0,0]));vsg.position.set(0,0,.02);vsp.add(vsg);
const cnf=[...Array(30)].map((_,i)=>{const g=prop(),o=box(.05,.07,.008,glow(['#ffd23f','#d8483e','#2f6fd0','#39b85f','#e0559b'][i%5]));o.castShadow=false;g.add(o);return g});
// ---------------- the test ride
const thf=mkG({shirt:'#33363f',long:true,shorts:'#23262f',pants:'#23262f',shoes:'#e8e8ea',hair:'#191516',brow:'#191516',style:'flat',skin:'#dba377',nose:'#c08657',sh:.2,r:1.0});
const rdad=mkG({shirt:'#8ad04a',long:true,shorts:'#3b4a6b',pants:'#3b4a6b',shoes:'#8a5a32',hair:'#c9632e',brow:'#a84a14',beard:'#c9632e',style:'short',skin:'#f6cfae',nose:'#e8a27c',sh:.23,r:1.15,torso:.57});
const vml=prop();vml.add(box(1.0,1.9,.08,'#16202c'),box(.92,1.8,.01,glow('#26325e'),[0,0,.045]));{const a=sign(1.6,.6,'BIKE BLOKE','#26325e','#ffffff');a.children[0].visible=false;a.scale.setScalar(.52);a.position.set(0,.58,.06);const b=sign(1.6,.6,'VOICEMAIL','#d8483e','#ffffff');b.scale.setScalar(.53);b.position.set(0,.02,.06);vml.add(a,b,mesh(new T.CircleGeometry(.13,20),glow('#ff4a3d'),[0,-.6,.06]))}
const FF=()=>{const g=new T.Group();g.add(box(.052,.032,.17,'#e58a2a'),box(.044,.036,.16,'#f0a03c'));return g};
const ffp=prop();for(let i=0;i<4;i++){const f=FF();f.position.set(-.1+i*.067,0,.01*(i%2));f.rotation.y=.12*((i%3)-1);ffp.add(f)}
const rmt=prop();rmt.add(box(.05,.17,.025,'#16181d'),mesh(new T.CircleGeometry(.012,8),glow('#ff3a2a'),[0,.06,.014]));for(let i=0;i<6;i++)rmt.add(box(.01,.01,.004,'#aab2ba',[(i%2)*.02-.01,.02-(i>>1)*.025,.014]));
const blkt=prop();{const c=mat('#d8483e',{side:2}),d=mat('#f3d3b0',{side:2});blkt.add(mesh(new T.CylinderGeometry(.13,.27,.3,12,1,true,.42,PI*2-.84),c,[0,.19,0]),mesh(new T.CylinderGeometry(.27,.38,.34,12,1,true,.42,PI*2-.84),c,[0,-.13,.02]),mesh(new T.CylinderGeometry(.275,.29,.05,12,1,true,.42,PI*2-.84),d,[0,.03,0]),mesh(new T.CylinderGeometry(.355,.39,.05,12,1,true,.42,PI*2-.84),d,[0,-.24,.02]))}
const tnr=prop();tnr.add(box(.42,.22,.008,'#d98a3d'),box(.38,.18,.01,'#f0b878'));{const s=sign(1,.6,'£10','#f0b878','#7a3b12');s.children[0].visible=false;s.scale.setScalar(.3);s.position.set(0,0,.012);tnr.add(s)}
const dpn=prop();dpn.add(box(2.78,2.58,.01,glow('#3d4c8c'),[0,1.3,-.755]),box(2.78,.6,.012,glow('#35603f'),[0,.3,-.75]));
const wpl=prop();wpl.add(box(.9,.02,.55,'#cfd5db'));
// ---------------- hold mi hat
const YLW='#c8ea3c',NV='#1f2b4d';
const mkPH=()=>{const g=new T.Group();g.add(cyl(.2,.2,.07,NV,[0,.25,0],[0,PI/10,0],10),mesh(new T.CylinderGeometry(.255,.2,.075,10),NV,[0,.322,-.005],[.07,PI/10,0]),mesh(new T.CylinderGeometry(.245,.255,.02,10),NV,[0,.368,-.008],[.07,PI/10,0]),mesh(new T.CylinderGeometry(.16,.16,.018,14),'#0d0f14',[0,.222,.15],[.16,0,0],[1,1,.95]));for(let i=0;i<20;i++)for(let k=0;k<2;k++){const a=(i+.5)/20*PI*2;g.add(box(.064,.027,.008,(i+k)%2?'#ffffff':'#16181d',[Math.sin(a)*.2,.236+k*.027,Math.cos(a)*.2],[0,a,0]))}g.add(mesh(new T.OctahedronGeometry(.04),glow('#f3f6fa'),[0,.318,.236],[0,0,0],[.9,1.15,.35]),ico(.014,glow('#2f6fd0'),[0,.318,.25]));return g};
const HV=(g,R)=>{const z=.14*R;g.torso.add(box(g.o.sh*1.72,.055,.02,glow('#eef2f5'),[0,.17,z+.004]),box(.05,.5,.02,glow('#eef2f5'),[g.o.sh*.62,.32,z+.012]),box(.05,.5,.02,glow('#eef2f5'),[-g.o.sh*.62,.32,z+.012]));const s=sign(1,.34,'POLICE','#1f2b4d','#ffffff');s.children[0].visible=false;s.scale.setScalar(.215);s.position.set(0,.37,z+.022);s.rotation.x=-.05;g.torso.add(s)};
const mej=mkG({shirt:YLW,long:true,shorts:'#252b3a',hair:'#3b261c',skin:'#f0be98',nose:'#dd9c76',sh:.205,r:1.06,style:'short',cap:'#d8483e'});HV(mej,1.06);
const CPO={shirt:'#f4f6f8',shorts:NV,pants:NV,shoes:'#111318',sh:.225,r:1.08,hair:'#8a5a2e',brow:'#6b4220',stache:'#8a5a2e',stacheScale:1.35,style:'buzz',skin:'#f0be98',nose:'#dd9c76',torso:.58};
const cpj=mkG({...CPO,shirt:YLW,long:true}),cpo=mkG(CPO),cps=mkG(CPO);HV(cpj,1.08);for(const g of[cpo,cps])g.torso.add(box(.055,.32,.02,'#16181d',[0,.37,.15]),box(.06,.05,.03,'#16181d',[0,.54,.14]));
cps.legs[1].ft.clear();cps.legs[1].ft.add(box(.09,.06,.22,'#ffffff',[0,.035,.045]),box(.092,.062,.06,'#d8483e',[0,.036,.135]),box(.094,.02,.03,'#2f6fd0',[0,.055,.05]));cps.legs[1].so.material=mat('#ffffff');
const ofa=mkG({...CPO,shirt:YLW,long:true,skin:'#8a5a3a',nose:'#744a2e',hair:'#1d1512',brow:'#1d1512',sh:.24,r:1.15}),ofb=mkG({...CPO,shirt:YLW,long:true,skin:'#f4cdb4',nose:'#ef9a86',hair:'#c9632e',brow:'#a84a14',sh:.2,r:1.0,torso:.54});HV(ofa,1.15);HV(ofb,1);
const hT=[me,mej,cpj,cpo].map(g=>{const p=prop();p.add(mkPH());g.head.add(p);return p}),hH=prop();{const q=mkPH();q.position.y=-.29;hH.add(q)}ofa.head.add(mkPH());ofb.head.add(mkPH());
const jck=prop();jck.add(box(.42,.44,.06,YLW),box(.43,.05,.07,glow('#eef2f5'),[0,-.1,0]),box(.14,.42,.06,YLW,[.25,-.02,0],[0,0,.22]),box(.14,.42,.06,YLW,[-.25,-.02,0],[0,0,-.22]));{const s=sign(1,.34,'POLICE',NV,'#ffffff');s.children[0].visible=false;s.scale.setScalar(.3);s.position.set(0,.08,.04);jck.add(s)}
const rad=prop();{rad.add(box(.075,.16,.045,'#22262e'),cyl(.009,.011,.13,'#111318',[.024,.14,0]),cyl(.014,.014,.025,'#f0b429',[-.02,.092,0]),box(.05,.035,.005,glow('#5fe0c8'),[0,.045,.024]));for(let i=0;i<4;i++)rad.add(box(.048,.006,.005,'#5b6472',[0,.005-i*.014,.024]));rad.lt=ico(.008,glow('#ff3a2a'),[.026,.07,.022]);rad.add(rad.lt)}
const cuf=prop();cuf.add(mesh(new T.TorusGeometry(.055,.013,6,14),'#d5dbe0',[.065,0,0],[PI/2,0,0]),mesh(new T.TorusGeometry(.055,.013,6,14),'#d5dbe0',[-.065,0,0],[PI/2,0,0]),box(.04,.014,.014,'#8f98a3'));
const bsh=prop();bsh.add(box(.13,.03,.34,'#33383f',[0,.015,0]),box(.12,.07,.32,'#15171c',[0,.065,-.005]),box(.12,.09,.16,'#15171c',[0,.135,-.08]),box(.08,.02,.1,'#4b5563',[0,.115,.05],[.25,0,0]));
const pc2=mkCar('#f4f6f8',1),pc3=mkCar('#f4f6f8',1);
for(const c of[pcar,pc2,pc3]){for(let i=0;i<6;i++)for(let k=0;k<2;k++)c.add(box(.02,.1,.245,(i+k)%2?'#2456c8':'#ffe11f',[1.862,.82-k*.1,-.612+i*.245]));c.add(box(.03,.13,.8,'#16181d',[1.862,.55,0]),box(.05,.17,.26,'#16181d',[1.856,.55,.57]),box(.05,.17,.26,'#16181d',[1.856,.55,-.57]),mesh(new T.CylinderGeometry(.07,.07,.03,14),glow('#fffbe0'),[1.885,.55,.57],[0,0,PI/2]),mesh(new T.CylinderGeometry(.07,.07,.03,14),glow('#fffbe0'),[1.885,.55,-.57],[0,0,PI/2]),box(.03,.1,.42,'#ffffff',[1.875,.4,0]));const s=sign(1.0,.2,'POLICE','#f4f6f8','#2456c8');s.children[0].visible=false;s.rotation.set(-PI/2,0,PI/2);s.position.set(1.3,.975,0);const q=new T.Group();q.add(s);c.add(q);const w=mesh(new T.PlaneGeometry(1.3,.85),new T.MeshBasicMaterial({color:'#9fd0ea',transparent:true,opacity:.45,side:2,depthWrite:false}),[.86,1.33,0],[0,PI/2,0]);w.castShadow=false;c.add(w)}
// ---------------- granny
CAST.push(nan);const GLS=nan.head.children.slice(-3);
const ENG=new T.Group();
const scr=prop();{const R='#d8483e',D='#22262e';scr.rotation.order='YZX';const S_=box;scr.add(box(.98,.06,.44,D,[.02,.2,0]),box(.5,.05,.4,'#4b5563',[.14,.235,0]),box(.42,.26,.4,R,[-.3,.36,0]),box(.3,.24,.44,R,[.44,.33,0],[0,0,-.25]),cyl(.03,.03,.14,D,[-.28,.52,0]),box(.42,.09,.44,D,[-.24,.61,0]),box(.09,.5,.42,D,[-.47,.87,0],[0,0,.14]),box(.3,.04,.05,D,[-.24,.8,.25]),box(.3,.04,.05,D,[-.24,.8,-.25]),cyl(.025,.03,.74,D,[.36,.66,0],[0,0,.3],8),box(.05,.1,.2,D,[.25,.98,0],[0,0,.3]),cyl(.016,.016,.52,'#c5ccd4',[.24,.99,0],[PI/2,0,0],8),cyl(.022,.022,.1,R,[.24,.99,.24],[PI/2,0,0],8),cyl(.022,.022,.1,R,[.24,.99,-.24],[PI/2,0,0],8),cyl(.055,.05,.05,glow('#fff6cf'),[.6,.5,0],[0,0,PI/2],12));
 scr.wh=[[-.38,.15,.25],[-.38,.15,-.25],[.44,.13,.22],[.44,.13,-.22]].map(([x,r,z])=>{const g=new T.Group();g.position.set(x,r,z);g.add(cyl(r,r,.09,'#16181d',[0,0,0],[PI/2,0,0],14),cyl(r*.55,r*.55,.1,'#d5dbe0',[0,0,0],[PI/2,0,0],6));scr.add(g);return g});
 const b=new T.Group(),c='#e9ecef';for(let i=0;i<5;i++)b.add(box(.3,.012,.36,c,[0,.02+i*.055,0]));b.children.forEach(o=>o.visible=false);for(let i=0;i<4;i++)for(const q of[1,-1])b.add(box(.3,.014,.012,c,[0,.03+i*.07,q*.17]),box(.012,.014,.34,c,[q*.15,.03+i*.07,0]));for(let i=0;i<5;i++)for(const q of[1,-1])b.add(box(.012,.24,.012,c,[-.15+i*.075,.13,q*.17]),box(.012,.24,.012,c,[q*.15,.13,-.16+i*.08]));b.add(box(.3,.012,.34,c,[0,.01,0]));b.position.set(.56,.6,0);scr.add(b);
 scr.add(cyl(.008,.008,1.25,'#ffffff',[-.52,1.1,-.2]));scr.fl=mesh(new T.PlaneGeometry(.3,.2,4,1),mat('#f28c1b',{side:2}),[-.68,1.62,-.2]);scr.add(scr.fl);
 scr.ex=new T.Group();for(const q of[.13,-.13])scr.ex.add(cyl(.06,.045,.34,'#aab2ba',[-.66,.34,q],[0,0,PI/2-.12],10),cyl(.045,.045,.02,'#16181d',[-.835,.362,q],[0,0,PI/2-.12],10));scr.ex.add(box(.16,.13,.3,'#8f98a3',[-.52,.3,0]));scr.add(scr.ex);
 scr.fr=[.13,-.13].map(q=>{const g=new T.Group();g.position.set(-.85,.36,q);for(const[r,l,c]of[[.085,.62,'#ff5a1f'],[.06,.44,'#ffae1f'],[.035,.26,'#fff3a8']]){const m=mesh(new T.ConeGeometry(r,l,8),glow(c),[-l/2,0,0],[0,0,PI/2]);m.castShadow=false;g.add(m)}scr.add(g);return g})}
const gshp=prop();{const a=bagS[0].clone(),b=bagS[1].clone();a.visible=b.visible=true;a.position.set(0,0,.09);b.position.set(.02,0,-.1);gshp.add(a,b)}
const gls2=prop();for(const s of[1,-1])gls2.add(mesh(new T.TorusGeometry(.066,.009,6,14),'#d8483e',[s*.07,0,0]));gls2.add(box(.03,.01,.01,'#d8483e'),box(.01,.01,.14,'#d8483e',[.136,0,-.07]),box(.01,.01,.14,'#d8483e',[-.136,0,-.07]));
const tth=prop();for(const q of[1,-1]){tth.add(mesh(new T.TorusGeometry(.05,.016,6,12,PI),'#ef7f93',[0,q*.024,0],[-PI/2,0,0]));for(let i=0;i<7;i++){const a=PI*(i+.5)/7;tth.add(box(.02,.026,.014,glow('#ffffff'),[Math.cos(a)*.05,q*.008,Math.sin(a)*.05],[0,PI/2-a,0]))}}
const RDC={shirt:'#d8483e',long:true,shorts:'#d8483e',pants:'#d8483e',shoes:'#16181d'};
const pt1=mkG({...RDC,hair:'#1d1512',skin:'#8a5a3a',nose:'#744a2e',style:'buzz',sh:.22,r:1.08}),pt2=mkG({...RDC,hair:'#c9632e',brow:'#a84a14',skin:'#f4cdb4',nose:'#ef9a86',style:'buzz',sh:.2,r:1});for(const g of[pt1,pt2]){const s=sign(1,.34,'GRANNY','#ffffff','#d8483e');s.children[0].visible=false;s.scale.setScalar(.26);s.position.set(0,.37,.165);g.torso.add(s);g.head.add(mesh(new T.TorusGeometry(.2,.018,6,18,PI),'#16181d',[0,.16,-.01]),cyl(.065,.065,.05,'#16181d',[.19,.12,0],[0,0,PI/2],12),cyl(.065,.065,.05,'#16181d',[-.19,.12,0],[0,0,PI/2],12),cyl(.045,.045,.055,'#f0b429',[.193,.12,0],[0,0,PI/2],12),cyl(.045,.045,.055,'#f0b429',[-.193,.12,0],[0,0,PI/2],12),cyl(.008,.008,.17,'#16181d',[.15,.02,.1],[1.1,0,-.3]),ico(.018,'#16181d',[.11,-.015,.18]))}
const yth=mkG({shirt:'#f0b429',long:true,shorts:'#22262e',pants:'#22262e',shoes:'#ffffff',hair:'#1d1512',skin:'#a86f47',nose:'#8d5836',style:'curly',sh:.19,r:1});
const EB2=prop();EB2.b=makeBike('kom');EB2.add(EB2.b);EB.rotation.order=EB2.rotation.order='YZX';
const obd=prop();{const s=sign(1.5,1.1,'GRANNY  1/100\nYUH  500/1','#1f2a24','#ffffff');obd.add(box(1.66,1.26,.05,'#8a5a32',[0,0,-.03]),s);s.children[0].visible=false}
const nte=[...Array(8)].map(()=>{const g=prop();g.add(box(.3,.16,.008,'#e0637a'),box(.27,.13,.01,'#f2a5b3'));const s=sign(1,.6,'£50','#f2a5b3','#7a1f3a');s.children[0].visible=false;s.scale.setScalar(.21);s.position.z=.012;g.add(s);return g});
const tlt=prop();tlt.add(box(.5,1.35,.2,'#16181d'),cyl(.05,.05,1.4,'#33383f',[0,-1.3,-.05]));tlt.l=['#ff3a2a','#ffb01f','#39e06b'].map((c,i)=>{const on=mesh(new T.CircleGeometry(.16,20),glow(c),[0,.42-i*.42,.115]),off=mesh(new T.CircleGeometry(.16,20),glow('#2f343c'),[0,.42-i*.42,.11]);tlt.add(on,off);return on});
const chk=prop();for(let i=0;i<4;i++)for(let k=0;k<14;k++)chk.add(box(.2,.012,.2,(i+k)%2?'#ffffff':'#16181d',[-.3+i*.2,.008,-1.3+k*.2]));
const fin_=prop();{const s=sign(3.2,.6,'FINISH','#16202c','#ffffff');fin_.add(s);s.position.set(0,2.55,0);for(const q of[1,-1])fin_.add(box(.1,2.9,.1,'#d8483e',[q*1.66,1.4,-.03]))}
const tcp=prop();tcp.add(cyl(.09,.06,.02,'#ffffff',[0,-.05,0],[0,0,0],14),cyl(.055,.035,.075,'#ffffff',[0,0,0],[0,0,0],12),cyl(.048,.048,.006,'#8a4b22',[0,.036,0],[0,0,0],12),mesh(new T.TorusGeometry(.022,.007,6,10),'#ffffff',[.06,0,0]),cyl(.057,.055,.014,'#e0559b',[0,.02,0],[0,0,0],12));
const knt=prop();{const a=cyl(.007,.007,.36,'#c5ccd4',[.05,.04,0],[0,0,-.75],6),b=cyl(.007,.007,.36,'#c5ccd4',[-.05,.04,0],[0,0,.75],6);knt.n=[a,b];knt.add(a,b,ico(.014,'#f0b429',[.17,.16,0]),ico(.014,'#f0b429',[-.17,.16,0]));for(let i=0;i<7;i++)knt.add(box(.2,.05,.03,i%2?'#8a5bd6':'#f0b429',[0,-.05-i*.05,.02+.006*i*i]))}
const grg=prop();{const b='#c98b6a',w=3.3;grg.add(box(3,4.2,.3,b,[-w/2-1.5,2.1,0]),box(3,4.2,.3,b,[w/2+1.5,2.1,0]),box(w,.8,.3,b,[0,3.8,0]),box(w+.3,.12,.36,'#ffffff',[0,3.4,.02]),box(.12,3.4,.36,'#ffffff',[w/2+.06,1.7,.02]),box(.12,3.4,.36,'#ffffff',[-w/2-.06,1.7,.02]),box(w+.4,3.6,.1,'#3b4a6b',[0,1.8,-2.2]),box(.1,3.5,2.2,'#33405e',[w/2+.1,1.75,-1.1]),box(.1,3.5,2.2,'#33405e',[-w/2-.1,1.75,-1.1]),box(w+.3,.1,2.2,'#4b5563',[0,-.02,-1.1]),box(10,.1,8,'#8b929c',[0,-.07,4]),box(10,.12,.5,'#7a4a3a',[0,4.2,.1]));for(const y of[1.16,2.26])grg.add(box(w+.1,.06,1.3,'#8a5a32',[0,y,-1.35]));for(const q of[-.8,.8])grg.add(box(.9,.05,.08,glow('#fff8dc'),[q,3.33,-.5]));
 const s=sign(2.3,.5,"GRANNY'S",'#e0559b','#ffffff');s.position.set(0,3.82,.18);grg.add(s);grg.traverse(o=>{o.castShadow=false});
 const src=['ss3','mx5','varg','lb2','kom'].map(k=>makeBike(k));grg.k=[];for(let r=0;r<3;r++)for(let c=0;c<4;c++){const m=src[(r*3+c*2+(r===2?1:0))%5].clone();m.rotation.order='YXZ';m.scale.setScalar(.86);m.position.set(-1.2+c*.8,r?(r*1.1+.09):.03,-1.25);m.rotation.y=-PI/2+.32;grg.add(m);grg.k.push(m)}
 grg.dr=new T.Group();for(let i=0;i<7;i++)grg.dr.add(box(w,.46,.06,i%2?'#e9ecef':'#dfe3e8',[0,.25+i*.485,-.1]));grg.add(grg.dr)}
// ---------------- marketplace
const BUY={shirt:'#8a6a48',long:true,shorts:'#4b5a46',pants:'#4b5a46',shoes:'#5a3a22',hair:'#a9a39a',brow:'#77716a',stache:'#8f8a82',stacheScale:1.5,style:'buzz',skin:'#e8b48c',nose:'#d48a66',sh:.21,r:1.12,torso:.55};
const buy=mkG({...BUY,hat:'#6b7a4a'}),cous=mkG({...BUY,shirt:'#2f8a7a',hat:'#b5342b',hair:'#5a3a22',stache:'#5a3a22',brow:'#5a3a22'});
for(const g of[buy,cous])g.torso.add(box(.07,.5,.02,'#f4e6c8',[0,.3,.17]),ico(.02,'#5a3a22',[0,.42,.185]),ico(.02,'#5a3a22',[0,.3,.19]),ico(.02,'#5a3a22',[0,.18,.19]));
// big phones: who it is, and what they said. side 0 them, 1 you
const wrap=(x,tx,mw)=>{const o=[];let c='';for(const w of tx.split(' ')){if(c&&x.measureText(c+' '+w).width>mw){o.push(c);c=w}else c=c?c+' '+w:w}o.push(c);return o};
const rrQ=(x,c,X,Y,w,h,r)=>{x.fillStyle=c;x.beginPath();x.roundRect(X,Y,w,h,r);x.fill()};
const PHONE=(f)=>{const g=prop();g.add(box(1.06,2.02,.07,'#16202c',[0,0,-.04]));const m=pic(.98,1.94,740,f);m.position.z=.002;g.add(m);return g};
const AVQ=['#2f8a4a','#e0559b','#f28c1b','#8a5bd6','#2456c8','#4b5a46'];
const CHAT=(nm,c,ms,ft)=>PHONE((x,W,H,d)=>{x.fillStyle='#ffffff';x.fillRect(0,0,W,H);x.fillStyle='#eef1f5';x.fillRect(0,0,W,300);d.dot(c,95,100,58);x.textBaseline='middle';x.textAlign='center';x.fillStyle='#fff';x.font='64px Archivo';x.fillText(nm[0],95,104);x.textAlign='left';x.fillStyle='#16202c';x.font='62px Archivo';x.fillText(nm,180,104);rrQ(x,'#ffffff',30,185,W-60,95,20);x.fillStyle='#16202c';x.font='44px Archivo';x.fillText('E-BIKE',55,234);x.fillStyle='#2f8a4a';x.textAlign='right';x.fillText('£2,000',W-55,234);
 let Y=350;for(const[s,tx]of ms){const fs=tx.length<9?118:76;x.font=`${fs}px Archivo`;const L=wrap(x,tx,W*.66),w=Math.max(...L.map(l=>x.measureText(l).width))+80,h=L.length*fs*1.2+64,X=s?W-w-30:30;rrQ(x,s?'#2f6fd0':'#e3e7ec',X,Y,w,h,46);x.fillStyle=s?'#fff':'#16202c';x.textAlign='left';L.forEach((l,i)=>x.fillText(l,X+40,Y+32+fs*1.2*(i+.52)));Y+=h+34}
 if(ft){x.fillStyle='#7d8794';x.font='42px Archivo';x.textAlign='right';x.fillText(ft,W-36,Y+18)}rrQ(x,'#eef1f5',30,H-120,W-60,84,42)});
const Q0=CHAT('Trevor',AVQ[0],[[0,'Is this item still available?']]),Q1=CHAT('Trevor',AVQ[0],[[0,'Is this item still available?'],[1,'Yes']],'Seen 3 weeks ago'),Q2=CHAT('Gaz',AVQ[2],[[0,"What's your lowest price?"]]),Q3=CHAT('Gaz',AVQ[2],[[0,"What's your lowest price?"],[1,'£2,000'],[0,'£50']]),Q4=CHAT('Snakey Steve',AVQ[3],[[0,'Would you swap it?'],[1,'For what?'],[0,'Lizard']]),Q5=CHAT('Carmen',AVQ[1],[[0,'Hola! Can you deliver?']]),Q6=CHAT('Keith',AVQ[5],[[0,"I'm outside"]]),Q7=CHAT('Keith',AVQ[5],[[0,'Is this item still available?']]);
const QL=PHONE((x,W,H,d)=>{x.fillStyle='#ffffff';x.fillRect(0,0,W,H);x.fillStyle='#a9dcf2';x.fillRect(0,0,W,690);x.fillStyle='#7fbf6a';x.fillRect(0,540,W,150);const c='#16181d';for(const X of[200,530]){x.strokeStyle=c;x.lineWidth=34;x.beginPath();x.arc(X,500,98,0,7);x.stroke();d.dot('#aab2ba',X,500,24)}d.ln('#aab2ba',26,[[200,500],[330,480]]);d.ln('#f0b429',26,[[530,500],[455,250]]);x.fillStyle='#1d6bff';x.beginPath();x.moveTo(270,290);x.lineTo(470,280);x.lineTo(430,440);x.lineTo(310,500);x.fill();d.ln(c,38,[[130,250],[330,272]]);d.ln(c,24,[[400,215],[500,225]]);
 x.textBaseline='middle';x.textAlign='left';x.fillStyle='#16202c';x.font='128px Archivo';x.fillText('£2,000',36,790);x.font='72px Archivo';x.fillText('E-BIKE',36,915);x.fillStyle='#d8483e';x.font='54px Archivo';x.fillText('Listed 4 seconds ago',36,1010,W-72);rrQ(x,'#2f6fd0',36,1090,W-72,130,26);x.fillStyle='#fff';x.textAlign='center';x.font='60px Archivo';x.fillText('Message seller',W/2,1158)});
const tmbQ=prop();{const s=sign(1.0,.85,'TREVOR\n2027 - 2027','#8f98a3','#2b3038');s.children[0].visible=false;s.position.set(0,.8,.125);tmbQ.add(box(1.15,1.1,.22,'#8f98a3',[0,.55,0]),mesh(new T.CylinderGeometry(.575,.575,.22,20,1,false,0,PI*2),'#8f98a3',[0,1.1,0],[PI/2,0,0]),box(1.4,.14,.4,'#7d8794',[0,.07,0]),s);const q=sign(1.0,.2,'"IS IT STILL AVAILABLE?"','#8f98a3','#2b3038');q.children[0].visible=false;q.position.set(0,.4,.126);tmbQ.add(q);for(const[a,c]of[[-.45,'#e0559b'],[-.3,'#f0b429'],[-.38,'#ffffff']])tmbQ.add(cyl(.008,.008,.16,'#3f8a3a',[a,.1,.35]),ico(.05,c,[a,.2,.35]))}
// him. he has had enough
const liz=prop();{const g='#7ab648',k='#5f9a36',I=new T.IcosahedronGeometry(1,1);liz.hd=new T.Group();liz.hd.position.set(.36,.27,0);liz.add(mesh(I,g,[0,.17,0],[0,0,0],[.33,.13,.17]),mesh(I,'#d8e6a0',[0,.13,0],[0,0,0],[.28,.11,.14]));let p=[-.28,.15];for(let i=0;i<7;i++){liz.add(mesh(I,i%2?g:k,[p[0],p[1],.02*i*Math.sin(i)],[0,0,0],[.09,.075-.008*i,.075-.008*i]));p=[p[0]-.1,Math.max(.03,p[1]-.02)]}
 for(const z of[1,-1])for(const X of[.2,-.18])liz.add(cyl(.028,.022,.16,g,[X,.1,z*.17],[-z*.7,0,0],7),box(.1,.02,.07,k,[X+.03,.012,z*.23]));for(let i=0;i<6;i++)liz.add(mesh(new T.ConeGeometry(.028,.08,5),'#f0b429',[.22-i*.09,.3-.012*Math.abs(i-2),0]));
 liz.hd.add(mesh(I,g,[0,0,0],[0,0,0],[.19,.13,.15]),mesh(I,g,[.13,-.03,0],[0,0,0],[.13,.075,.11]));for(const z of[1,-1]){liz.hd.add(ico(.07,'#ffffff',[.075,.08,z*.085]),ico(.03,glow('#111111'),[.125,.05,z*.105]),mesh(I,k,[.07,.115,z*.085],[z*.25,0,-.25],[.085,.05,.082]))}liz.hd.add(box(.02,.014,.14,'#3d5f22',[.245,-.045,0]),box(.05,.014,.02,'#3d5f22',[.225,-.06,.075],[0,0,.6]),box(.05,.014,.02,'#3d5f22',[.225,-.06,-.075],[0,0,.6]));liz.add(liz.hd)}
const spnQ=prop();{const a=new T.Group();a.add(box(20,.1,7,'#f2dca0',[0,-.05,1]),box(30,.1,12,'#2f9fd0',[0,-.06,-8]),box(30,.02,.3,'#ffffff',[0,.0,-2.5]),mesh(new T.CircleGeometry(1.1,24),glow('#ffe066'),[1.6,5.0,-13]),cyl(.03,.03,2.4,'#ffffff',[-.95,1.2,-.5],[0,0,.08]));for(let i=0;i<8;i++)a.add(mesh(new T.ConeGeometry(1.1,.5,8,1,true,i*PI/4,PI/4),mat(i%2?'#ffffff':'#d8483e',{side:2}),[-1.04,2.4,-.5],[0,0,.08]));const s=sign(1.15,.42,'SPAIN','#d8483e','#ffd23f');s.position.set(.66,1.0,-.9);a.add(s,cyl(.03,.03,.9,'#8a5a32',[.66,.4,-.95]));noSh(a);spnQ.add(a)}
const wnd=prop();{wnd.w=new T.Group();const b='#b5654a';wnd.w.add(box(4,6,.2,b,[-2.75,1.6,0]),box(4,6,.2,b,[2.75,1.6,0]),box(1.6,1.4,.2,b,[0,.1,0]),box(1.6,2,.2,b,[0,3.25,0]),box(3,4,.1,'#3a3f4d',[0,1.5,-1.4]));for(let i=0;i<50;i++){const X=-1.5+((i*37)%60)/20,Y=((i*23)%64)/20;if(Math.abs(X)<1&&Y>.65&&Y<2.4)continue;wnd.w.add(box(.28,.1,.02,i%2?'#c47a5e':'#a2553c',[X,Y,.105]))}wnd.add(wnd.w);
 for(const q of[1,-1])wnd.add(box(.09,1.55,.26,'#ffffff',[q*.76,1.53,.02]));wnd.add(box(1.6,.09,.26,'#ffffff',[0,2.27,.02]),box(1.75,.09,.34,'#ffffff',[0,.79,.04]));wnd.c=[1,-1].map(q=>{const g=new T.Group();for(let i=0;i<4;i++)g.add(box(.1,1.44,.05,i%2?'#e0b84a':'#f0cf6a',[-q*i*.095,0,i%2*.02]));g.position.set(q*.68,1.53,-.12);wnd.add(g);return g})}
const gat=prop();{const a=new T.Group();for(let i=0;i<16;i++){const X=-2.4+i*.32;if(Math.abs(X)<.6)continue;a.add(box(.14,.8,.05,'#ffffff',[X,.4,0]),mesh(new T.ConeGeometry(.1,.1,4),'#ffffff',[X,.85,0],[0,PI/4,0]))}for(const q of[1,-1])a.add(box(1.9,.08,.04,'#e9ecef',[q*1.6,.3,-.04]),box(1.9,.08,.04,'#e9ecef',[q*1.6,.62,-.04]),box(.16,1.05,.16,'#ffffff',[q*.66,.52,0]),ico(.1,'#ffffff',[q*.66,1.1,0]));gat.add(a)}
const ten=[...Array(5)].map(()=>{const g=prop();g.add(box(.3,.16,.008,'#c98a4a'),box(.27,.13,.01,'#f0c48a'));const s=sign(1,.6,'£10','#f0c48a','#7a4312');s.children[0].visible=false;s.scale.setScalar(.21);s.position.z=.012;g.add(s);return g});
const walQ=prop();walQ.add(box(.26,.17,.05,'#6b4220',[0,0,0]),box(.26,.03,.055,'#4f2f14',[0,.07,0]));
const hrt=[0,1,2].map(()=>{const g=prop(),c=glow('#ff4d6d');g.add(mesh(new T.CircleGeometry(.5,16),c,[-.35,.3,0]),mesh(new T.CircleGeometry(.5,16),c,[.35,.3,0]),mesh(new T.CircleGeometry(.92,3),c,[0,-.32,0],[0,0,-PI/2]));return g});
const SLB=prop();SLB.add(box(1.3,.6,.9,'#ffffff',[-.28,.3,2.4]),box(1.4,.06,1,'#e9ecef',[-.28,.57,2.4]));
const brdQ=new T.Group();{const I=new T.IcosahedronGeometry(1,1),c='#c9ccd2';brdQ.add(mesh(I,c,[0,-.25,.13],[0,0,0],[.16,.24,.08]),mesh(I,c,[.14,-.06,.1],[0,0,.2],[.055,.14,.08]),mesh(I,c,[-.14,-.06,.1],[0,0,-.2],[.055,.14,.08]),mesh(I,c,[0,-.48,.13],[0,0,0],[.07,.16,.05]))}me.head.add(brdQ);brdQ.visible=false;
// ---------------- di puncture
const mec=mkG({shirt:'#2f8a4a',long:true,shorts:'#2f8a4a',pants:'#2f8a4a',shoes:'#22262e',hair:'#1d1512',brow:'#1d1512',beard:'#1d1512',style:'buzz',skin:'#8a5a3a',nose:'#744a2e',sh:.24,r:1.16,torso:.58});mec.torso.add(box(.06,.56,.02,'#f0b429',[.13,.3,.165]),box(.06,.56,.02,'#f0b429',[-.13,.3,.165]));{const s=sign(1,.34,'DEXTER','#ffffff','#2f8a4a');s.children[0].visible=false;s.scale.setScalar(.2);s.position.set(0,.4,.19);mec.torso.add(s)}
const vdm=mkG({shirt:'#f0b429',long:true,shorts:'#22262e',pants:'#22262e',shoes:'#ffffff',hair:'#c9632e',brow:'#a84a14',style:'flat',skin:'#f4cdb4',nose:'#ef9a86',sh:.2,r:1});
const TYC='#1b1d21';
// tyres of our own, so they can go down
const mkTy=(R,w)=>{const g=new T.Group(),src=makeBike('ss3').userData[R>.335?'fw':'rw'];g.k=-1;g.R=R;g.r=w*.46;g.m=[0,1].map(i=>{const m=src.children[i].clone();m.geometry=m.geometry.clone();m.b=m.geometry.attributes.position.array.slice();g.add(m);return m});
 g.go=k=>{if(k===g.k)return;g.k=k;const s=.09*k,fl=-(R-s);for(const m of g.m){const a=m.geometry.attributes.position,b=m.b;for(let i=0;i<a.count;i++){const x=b[i*3],y=b[i*3+1],z=b[i*3+2];const e=Math.max(0,fl-y),n=clamp((-y-R*.55)/(R*.45))*k;a.setXYZ(i,x*(1+.05*n),y+e*.97,z*(1+1.5*n*n))}a.needsUpdate=true;m.geometry.computeVertexNormals()}};return g};
const EU=EB.b.userData,tyF=mkTy(.345,.078),tyR=mkTy(.325,.09);for(const q of['fw','rw'])EU[q].children.slice(0,2).forEach(m=>m.visible=false);EU.front.add(tyF);tyF.position.copy(EU.fw.position);EB.b.add(tyR);tyR.position.copy(EU.rw.position);
// the bike with its tyres in whatever state they are in. r,f: 0 = up, 1 = flat. off = no front wheel
const TY=(r,f,off=0)=>{tyR.go(r);tyF.go(f);EU.fw.visible=tyF.visible=!off;const a=.09*r,b=.09*f;return[-(a+b)/2,(a-b)/1.29]};
const BYK=(X,Z,ry=0,o={})=>{const[y,p]=TY(o.r??1,o.f??0,o.off);EU.steer(o.st||0);EU.spin(0);at_(EB,[X,y+(o.y||0),Z],[0,ry,p+(o.p||0)]);EB.updateMatrixWorld(true);return q=>EB.localToWorld(V(...q)).toArray()};
const wh1=prop();{const s=makeBike('ss3').userData.fw;s.position.set(0,0,0);wh1.add(s)}
const tyO=prop();{const s=makeBike('ss3').userData.fw;for(const i of[0,1])tyO.add(s.children[0]);}
const ALV=new T.MeshLambertMaterial({color:'#dfe6ec',emissive:'#4a5560'});
const spo=prop();{const I=new T.IcosahedronGeometry(1,2);spo.add(mesh(new T.CylinderGeometry(.011,.016,.24,8),ALV,[0,0,0]),mesh(I,ALV,[0,-.13,0],[0,0,0],[.022,.03,.012]),mesh(I,ALV,[0,.17,0],[0,0,0],[.048,.068,.018]),mesh(I,'#9aa6b2',[0,.17,.008],[0,0,0],[.036,.054,.014]))}
const spb=prop();{const I=new T.IcosahedronGeometry(1,2);spb.add(mesh(new T.CylinderGeometry(.011,.016,.14,8),ALV,[0,-.05,0]),mesh(new T.CylinderGeometry(.011,.011,.12,8),ALV,[.045,.045,0],[0,0,-1.05]),mesh(I,ALV,[.12,.05,0],[0,0,-2.2],[.048,.068,.018]))}
const snw=prop();{const b='#d9a05c',c='#f4dcae',h=(y)=>[box(.2,.035,.17,b,[0,y,0]),box(.18,.037,.15,c,[0,y,0])];snw.add(...h(.04),...h(-.04),box(.21,.016,.18,'#5fae3c',[0,.014,0],[0,.1,0]),box(.19,.018,.16,'#e07a6a',[0,-.006,0]),box(.2,.01,.17,'#ffd23f',[0,-.018,0],[0,-.15,0]))}
const cdm=prop();{cdm.add(box(.2,.34,.06,'#16202c'),box(.17,.13,.01,glow('#dff6e4'),[0,.08,.031]),box(.16,.03,.07,'#f4f6f8',[0,.18,-.005]));const s=sign(1,.6,'£160','#dff6e4','#16202c');s.children[0].visible=false;s.scale.setScalar(.16);s.position.set(0,.08,.038);cdm.add(s);for(let i=0;i<9;i++)cdm.add(box(.036,.026,.014,'#8f98a3',[-.05+(i%3)*.05,-.025-(i/3|0)*.038,.034]));cdm.add(box(.036,.022,.014,glow('#ff5a4a'),[-.05,-.142,.034]),box(.036,.022,.014,glow('#39d56b'),[.05,-.142,.034]))}
const crt=prop();for(const y of[.05,.14,.23])for(const q of[1,-1])crt.add(box(.5,.055,.03,'#2f6fd0',[0,y,q*.19]),box(.03,.055,.38,'#2f6fd0',[q*.235,y,0]));crt.add(box(.5,.03,.4,'#2456a8',[0,.265,0]));
const wks=prop();{const a=new T.Group(),w='#dfe7e4';a.add(box(12,5,.2,w,[0,2.4,-1.5]),box(12,1.05,.03,'#2f8a7a',[0,.52,-1.38]),box(12,.06,.05,'#f0b429',[0,1.07,-1.37]),box(12,.1,8,'#9aa3ad',[0,-.05,2.4]));for(let i=0;i<9;i++)a.add(box(.015,.012,8,'#87909a',[-4+i,.0,2.4]));
 a.add(box(1.9,.95,.04,'#c79a62',[-.95,1.72,-1.37]),box(1.9,.95,.04,'#c79a62',[1.45,1.72,-1.37]));
 for(let i=0;i<7;i++){const X=-1.75+i*.27,h=.28+.07*(i%3);a.add(cyl(.018,.018,h,i%2?'#c5ccd4':'#8f98a3',[X,1.78,-1.32]),mesh(new T.TorusGeometry(.045,.018,6,10,4.6),i%2?'#c5ccd4':'#8f98a3',[X,1.78+h/2+.04,-1.32],[0,0,-.8]),box(.04,.13,.03,['#d8483e','#2f6fd0','#f0b429'][i%3],[X,1.78-h/2,-1.32]))}
 for(let i=0;i<3;i++)a.add(mesh(new T.TorusGeometry(.27,.055,8,24),TYC,[.85+i*.6,1.72,-1.28]));
 noSh(a);wks.add(a);const s=sign(2.5,.46,"DEXTER'S BIKES",'#2f8a4a','#ffffff');s.position.set(0,3.02,-1.34);wks.add(s);wks.sd=s;const p=sign(1.5,.36,'PUNCTURE £80','#d8483e','#ffffff');p.position.set(0,2.5,-1.33);wks.add(p);wks.sp=p}
const QV=PHONE((x,W,H,d)=>{x.fillStyle='#ffffff';x.fillRect(0,0,W,H);x.fillStyle='#16202c';x.fillRect(0,0,W,620);d.ln(TYC,54,[[W/2,0],[W/2,0]]);x.strokeStyle='#4b5563';x.lineWidth=46;x.beginPath();x.arc(W/2,310,200,0,7);x.stroke();x.strokeStyle='#8f98a3';x.lineWidth=14;x.beginPath();x.arc(W/2,310,160,0,7);x.stroke();d.dot('#d8483e',W/2,310,92);x.fillStyle='#fff';x.beginPath();x.moveTo(W/2-28,262);x.lineTo(W/2+52,310);x.lineTo(W/2-28,358);x.fill();x.fillStyle='#d8483e';x.fillRect(0,600,W*.1,20);
 x.textBaseline='middle';x.textAlign='left';x.fillStyle='#16202c';x.font='84px Archivo';['FIX A PUNCTURE','IN 5 MINUTES!'].forEach((s,i)=>x.fillText(s,36,710+i*96,W-72));x.fillStyle='#2f8a4a';x.font='66px Archivo';x.fillText('(SO EASY)',36,905);x.fillStyle='#7d8794';x.font='48px Archivo';x.fillText('Bike Tips Barry',36,1000);for(let i=0;i<3;i++){rrQ(x,'#e3e7ec',36,1070+i*115,170,90,14);rrQ(x,'#e3e7ec',230,1082+i*115,400,26,10);rrQ(x,'#e3e7ec',230,1124+i*115,260,22,10)}});
const lmp=new T.Group(),grsQ=new T.Group();lmp.add(mesh(new T.IcosahedronGeometry(1,2),'#e0442f',[0,.222,.165],[0,0,0],[.045,.05,.055]),mesh(new T.IcosahedronGeometry(1,1),'#ff7a5c',[0,.232,.212],[0,0,0],[.02,.022,.016]));
for(const q of[1,-1])grsQ.add(mesh(new T.IcosahedronGeometry(1,1),'#14161a',[q*.186,.118,.008],[0,0,0],[.013,.026,.03]),mesh(new T.IcosahedronGeometry(1,1),'#14161a',[q*.184,.088,.02],[0,0,0],[.012,.014,.018]));grsQ.add(box(.07,.018,.01,'#22252b',[.1,.055,.15],[0,.55,.3]),box(.06,.016,.01,'#22252b',[-.1,.075,.15],[0,-.55,-.2]),box(.05,.016,.01,'#22252b',[-.11,.045,.143],[0,-.6,-.2]));me.head.add(lmp,grsQ);lmp.visible=grsQ.visible=false;
const zip=(a,b)=>{const A=V(...a),B=V(...b),d=B.clone().sub(A);hos.visible=true;hos.position.copy(A).addScaledVector(d,.5);hos.quaternion.setFromUnitVectors(V(0,1,0),d.clone().normalize());hos.scale.set(1,d.length(),1)};
// ---------------- parcel
const dlvQ=mkG({shirt:'#7a4b2a',long:true,shorts:'#5e3920',pants:'#5e3920',shoes:'#22262e',hair:'#4a4a52',brow:'#3a3a42',stache:'#4a4a52',stacheScale:1.1,style:'short',cap:'#7a4b2a',skin:'#dba377',nose:'#c08657',sh:.21,r:1.08});dlvQ.torso.add(box(.1,.06,.02,'#f0b429',[.1,.4,.15]));
const rcp=(a,b,c)=>pic(.3,.34,1600,(x,W,H)=>{x.fillStyle='#ffffff';x.fillRect(0,0,W,H);x.fillStyle='#16202c';x.textAlign='center';x.textBaseline='middle';x.font='54px Archivo';x.fillText(a,W/2,54,W-40);x.fillRect(28,96,W-56,7);x.font='46px Archivo';x.textAlign='left';x.fillText(b,30,150,W-60);x.fillStyle='#c3cad2';x.fillRect(30,196,W*.55,16);x.fillRect(30,226,W*.4,16);x.fillStyle='#d8483e';x.fillRect(0,268,W,H-268);x.fillStyle='#ffffff';x.textAlign='center';x.font='44px Archivo';x.fillText('TOTAL',W/2,308);x.font='190px Archivo';x.fillText(c,W/2,430,W-36)});
const PBX=(c,tp,e,r)=>{const g=prop();g.add(box(.5,.4,.36,c),box(.1,.404,.364,tp),box(.504,.02,.364,e,[0,.19,0]));if(r){r.position.set(0,-.01,.186);g.add(r);for(const q of[1,-1])g.add(box(.09,.035,.006,'#f0e2b4',[q*.13,.155,.188],[0,0,-q*.6]))}return g};
const pbx1=PBX('#c08a4e','#e2c48a','#a8733c',rcp("DEXTER'S BIKES",'1 x BIKE PART','£400'));
const pbx2=PBX('#2b2f3a','#f0b429','#16202c',rcp('POSH BAGS','1 x HANDBAG','£900'));
const lblQ=sign(1.3,.5,'FOR: HER','#ffffff','#e0559b');{lblQ.children[0].visible=false;lblQ.scale.setScalar(.3);lblQ.position.set(0,-.01,-.19);lblQ.rotation.y=PI;pbx2.add(lblQ)}
const hbg=prop();{const c='#e0559b',y='#f0b429';hbg.add(mesh(new T.CylinderGeometry(.17,.23,.27,4),c,[0,0,0],[0,PI/4,0],[1,1,.5]),box(.27,.1,.19,'#c43d82',[0,.09,0]),box(.05,.06,.21,y,[0,.045,0]),mesh(new T.TorusGeometry(.11,.014,7,18,PI),y,[0,.13,0]));for(const q of[1,-1])hbg.add(ico(.022,y,[q*.11,.13,.02]))}
const rcL=prop();{const r=rcp('POSH BAGS','1 x HANDBAG','£900');rcL.add(r)}
const ctb=prop();ctb.add(box(1.05,.06,.5,'#a8733c',[0,.42,0]),box(.9,.03,.4,'#8a5a2e',[0,.16,0]));for(const a of[1,-1])for(const b of[1,-1])ctb.add(box(.07,.42,.07,'#8a5a2e',[a*.46,.21,b*.2]));
const mtrQ=prop();mtrQ.add(cyl(.2,.2,.16,'#aab2ba',[0,0,0],[PI/2,0,0],14),cyl(.15,.15,.2,'#3a4049',[0,0,0],[PI/2,0,0],12),cyl(.05,.05,.26,'#f0b429',[0,0,0],[PI/2,0,0],8),box(.1,.08,.12,'#2f6fd0',[.2,.02,0]));for(let i=0;i<10;i++)mtrQ.add(box(.03,.05,.17,'#8f98a3',[Math.cos(i*.628)*.21,Math.sin(i*.628)*.21,0],[0,0,i*.628]));
const toeQ=prop();toeQ.add(mesh(new T.IcosahedronGeometry(1,2),'#ff2a1f',[0,0,0],[0,0,0],[.075,.065,.085]));
const QC=PHONE((x,W,H,d)=>{x.fillStyle='#2f8a7a';x.fillRect(0,0,W,H);x.textAlign='center';x.textBaseline='middle';x.fillStyle='#bfe6dd';x.font='62px Archivo';x.fillText('CALLING...',W/2,200);x.fillStyle='#fff';x.font='190px Archivo';x.fillText('£400',W/2,400,W-60);d.dot('#ffffff',W/2,720,120);d.dot('#2f8a7a',W/2,690,46);x.fillStyle='#2f8a7a';x.beginPath();x.arc(W/2,810,78,PI,0);x.fill();d.dot('#d8483e',W/2,H-210,92);x.fillStyle='#fff';x.fillRect(W/2-46,H-224,92,28)});

// ---------------- mum borrow it
const mumQ=mkG({shirt:'#8a5bd6',long:true,shorts:'#5b3a9c',pants:'#5b3a9c',shoes:'#f0b429',hair:'#8d8a92',brow:'#77747c',style:'curly',skin:me.o.skin,nose:me.o.nose,sh:.18,r:1.06,torso:.5,leg:.38,shin:.38});
mumQ.torso.add(mesh(new T.TorusGeometry(.105,.016,6,16),'#ffffff',[0,.5,.03],[PI/2-.35,0,0]),box(.05,.05,.02,'#f0b429',[.1,.38,.15]));
for(const s of[1,-1])mumQ.head.add(mesh(new T.TorusGeometry(.07,.009,6,14),'#f0b429',[s*.074,.15,.205]),ico(.018,'#ffffff',[s*.2,.06,.01]));
const chH=new T.Group();{const c='#e0559b',d='#b93a7c',y='#ffd23f';chH.add(cyl(.4,.42,.025,c,[0,0,0],[0,0,0],20),cyl(.19,.225,.16,c,[0,.085,0],[0,0,0],14),cyl(.226,.23,.05,d,[0,.03,0],[0,0,0],14),ico(.05,y,[.17,.07,.2]));for(let i=0;i<7;i++){const a=i/7*PI*2;chH.add(mesh(new T.IcosahedronGeometry(1,1),'#ffffff',[.17+Math.cos(a)*.075,.07+Math.sin(a)*.075,.19],[0,0,0],[.042,.042,.022]))}for(let i=0;i<3;i++)chH.add(mesh(new T.ConeGeometry(.035,.34,5),['#8a5bd6','#ffffff','#4fd8ff'][i],[-.17-.03*i,.2,.02-.05*i],[0,0,.5+.22*i]));chH.position.set(0,.285,-.01);chH.rotation.set(-.1,0,.06);mumQ.head.add(chH)}
const mudQ=new T.Group();{const m='#5a3a22',I=new T.IcosahedronGeometry(1,1);for(const[x,y,z,a,b]of[[.12,.02,.165,.045,.03],[-.13,.1,.165,.035,.045],[.03,.27,.17,.05,.025],[-.07,-.07,.165,.035,.022],[.16,.2,.13,.03,.035]])mudQ.add(mesh(I,m,[x,y,z],[0,0,0],[a,b,.016]));mumQ.head.add(mudQ)}
// two mirrors, for now
const MIR=[1,-1].map((s,i)=>{const g=new T.Group(),p=EU.grip[i];g.add(cyl(.009,.009,.2,'#16181d',[0,.1,0]),mesh(new T.IcosahedronGeometry(1,1),'#16181d',[0,.22,s*.02],[0,0,0],[.022,.06,.085]),mesh(new T.IcosahedronGeometry(1,1),'#bfe6ff',[-.014,.22,s*.02],[0,0,0],[.014,.05,.072]));g.position.set(p[0]+.03,p[1]+.02,p[2]*.68);EU.front.add(g);return g});
const binQ=prop();binQ.add(box(.5,.8,.5,'#2f8a4a',[0,.5,0]),box(.56,.07,.58,'#246b3a',[0,.93,0]),box(.3,.05,.06,'#16181d',[0,.9,-.3]),cyl(.09,.09,.6,'#16181d',[0,.1,-.2],[0,0,PI/2],12));{const s=sign(1,.6,'14','#2f8a4a','#ffffff');s.children[0].visible=false;s.scale.setScalar(.32);s.position.set(0,.55,.256);binQ.add(s)}
const rubQ=[...Array(8)].map((_,i)=>{const g=prop();g.add(i%2?box(.13,.09,.1,['#f0b429','#d8483e','#ffffff','#4fd8ff'][i>>1]):ico(.085,['#2b2f3a','#ffd23f','#e9ecef','#8bd07a'][i>>1]));return g});
const busQ=prop();{const r='#d8483e',w='#f4f0e6',g=new T.Group();g.add(box(6.4,1.05,1.7,r,[0,.85,0]),box(6.4,.12,1.72,w,[0,1.36,0]),box(6.4,.55,1.7,r,[0,2.5,0]),box(6.4,1,.06,'#7d4a3a',[0,1.8,-.8]),box(6.2,.1,1.6,'#33383f',[0,.36,0]));for(let i=0;i<6;i++)for(const q of[1,-1])g.add(box(.1,.9,.06,r,[-3.15+i*1.26,1.8,q*.82]));
 for(const X of[-2.1,2.1])for(const q of[1,-1])g.add(cyl(.42,.42,.16,'#16181d',[X,.42,q*.8],[PI/2,0,0],18),cyl(.2,.2,.18,'#c5ccd4',[X,.42,q*.8],[PI/2,0,0],10));g.add(box(.06,.14,.28,glow('#fffbe0'),[3.2,.65,.55]),box(.06,.14,.28,glow('#fffbe0'),[3.2,.65,-.55]));noSh(g);busQ.add(g);const s=sign(2.2,.36,'14 TOWN','#16202c','#ffd23f');s.children[0].visible=false;s.position.set(1.6,2.5,.86);busQ.add(s)}
const YTC=['#f0b429','#2f6fd0','#2f8a4a','#f4f6f8','#16202c','#ff7a2a','#28a69d','#d8483e','#8a5bd6','#9aa3ad'];
const YT=YTC.map((c,i)=>i?mkG({shirt:c,long:true,shorts:'#22262e',pants:'#22262e',shoes:'#ffffff',hair:['#1d1512','#8a5a2e','#3b261c','#c9632e'][i%4],skin:['#a86f47','#f2c9a8','#8a5a3a','#f4cdb4'][i%4],nose:['#8d5836','#dfa286','#744a2e','#ef9a86'][i%4],style:['curly','short','buzz','flat'][i%4],sh:.19,r:1,cap:c}):yth);
const YB=YT.map((_,i)=>{const g=prop();g.b=makeBike(['ss3','mx5','varg','lb2','kom'][i%5]);g.add(g.b);g.rotation.order='YZX';return g});
const ntQ=prop();{const s=sign(1,.72,'GONE FI\nMILK','#fff6c9','#16202c');s.children[0].visible=false;s.position.y=.62;ntQ.add(s,box(1.04,.76,.02,'#e6cf7a',[0,.62,-.03]),box(.05,.5,.05,'#8a5a32',[0,.1,-.04]))}
const QMV=PHONE((x,W,H,d)=>{x.fillStyle='#16202c';x.fillRect(0,0,W,H);x.fillStyle='#8fd3ff';x.fillRect(0,230,W,760);x.fillStyle='#7cc46a';x.fillRect(0,760,W,230);d.dot('rgba(22,32,44,.82)',W/2,610,150);x.fillStyle='#fff';x.beginPath();x.moveTo(W/2-50,525);x.lineTo(W/2-50,695);x.lineTo(W/2+95,610);x.fill();x.textAlign='center';x.textBaseline='middle';x.font='88px Archivo';x.fillText('YUH MATE',W/2,125);x.fillStyle='#2f8a4a';x.beginPath();x.roundRect(36,1060,W-72,300,40);x.fill();x.fillStyle='#fff';x.font='80px Archivo';x.fillText('BRO... IS DAT',W/2,1155,W-110);x.fillText('YUH MUMMA?',W/2,1265,W-110)});

// ---------------- di insurance
const insQ=mkG({shirt:'#4b5563',long:true,suit:'#2f6fd0',shorts:'#33383f',pants:'#33383f',shoes:'#16181d',hair:'#3a2a20',brow:'#3a2a20',style:'bald',skin:'#c98f62',nose:'#ad744b',sh:.215,r:1.1,torso:.57});
const clpQ=prop();{clpQ.add(box(.27,.36,.014,'#8a5a32'),box(.24,.31,.006,'#ffffff',[0,-.012,.009]),box(.09,.035,.02,'#aab2ba',[0,.165,.012]));const s=sign(1,.36,'CLAIM','#ffffff','#2f6fd0');s.children[0].visible=false;s.scale.setScalar(.2);s.position.set(0,.09,.014);clpQ.add(s);for(let i=0;i<5;i++)clpQ.add(box(.17-.03*(i%2),.008,.002,'#9aa3ad',[-.01,.03-i*.038,.0135]))}
const clpB=prop();clpB.add(box(1.16,1.56,.05,'#8a5a32',[0,0,-.03]),box(.4,.15,.08,'#aab2ba',[0,.77,.02]),pic(1.04,1.38,700,(x,W,H)=>{x.fillStyle='#ffffff';x.fillRect(0,0,W,H);x.textAlign='left';x.textBaseline='middle';x.fillStyle='#2f6fd0';x.font='92px Archivo';x.fillText('NOTES',50,150);x.fillRect(50,210,W-100,8);x.fillStyle='#16202c';x.font='76px Archivo';x.fillText('1 GRANNY',50,350,W-90);x.fillText('HANDLEBARS',50,490,W-90);x.fillStyle='#d8483e';clpB.y0=0;x.fillText('ARTHRITIS',50,650,W-90);x.strokeStyle='#d8483e';x.lineWidth=9;x.lineCap='round';x.beginPath();x.moveTo(50,706);x.quadraticCurveTo(300,690,560,712);x.stroke()}));
const penQ=prop();penQ.add(cyl(.02,.02,.5,'#2f6fd0',[0,.27,0]),mesh(new T.ConeGeometry(.02,.06,8),'#16202c',[0,0,0],[PI,0,0]));
// a sheet, with something under it
const shM=(()=>{const lin=(p,x)=>{for(let i=1;i<p.length;i++)if(x<=p[i][0])return lerp(p[i-1][1],p[i][1],(x-p[i-1][0])/(p[i][0]-p[i-1][0]));return p.at(-1)[1]};const HP_=[[-1.1,.7],[-.95,.92],[-.5,.98],[-.1,1.0],[.12,1.04],[.24,1.24],[.46,1.24],[.6,1.1],[.8,.86],[1.1,.74]];
 const xs=[];for(let i=0;i<=30;i++)xs.push(-1.08+i*.072);const C=xs.map((x,k)=>{const h=lin(HP_,x),b=Math.exp(-(((x-.34)/.2)**2)),zt=.09+.25*b,hem=.17+.03*Math.sin(x*17),zh=Math.max(.34,zt+.07),f=s=>.05*Math.sin(x*21+s*1.3);const R=[];for(const s of[-1,1]){const e=[[h,zt*s],[h-.07,(zt+.03)*s],[lerp(h,hem,.45),lerp(zt+.03,zh,.45)*s+f(s)*.5*s],[hem,(zh+f(s))*s]];R.push(...(s<0?e.reverse():e))}R.splice(4,0,[h+.015-.05*b,0]);return R.map(([y,z])=>[x,y,z])});
 const cap=(c,q)=>c.map(([x,y,z])=>[x+q*.06,.17,z*.8]);const A=[cap(C[0],-1),...C,cap(C.at(-1),1)],P=[];for(let i=0;i<A.length-1;i++)for(let j=0;j<A[0].length-1;j++){const a=A[i][j],b=A[i+1][j],c=A[i+1][j+1],d=A[i][j+1];P.push(...a,...c,...b,...a,...d,...c)}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.computeVertexNormals();return new T.Mesh(g,new T.MeshLambertMaterial({color:'#f6f3ff',side:2,flatShading:true}))})();shM.castShadow=shM.receiveShadow=true;
const shQ=prop();shQ.add(shM);
// what turns a sheet into a granny
const gyQ=prop();{const h=chH.clone();h.visible=true;h.position.set(0,.2,0);h.rotation.set(-.05,0,.05);gyQ.add(h);for(const s of[1,-1])gyQ.add(mesh(new T.TorusGeometry(.085,.012,6,16),'#16181d',[s*.092,.05,.43]));gyQ.add(box(.03,.014,.014,'#16181d',[0,.05,.44]))}
const lgQ=prop();{const m=new T.MeshBasicMaterial({color:'#fff3a8',transparent:true,opacity:.42,depthWrite:false,side:2}),c=new T.Mesh(new T.CylinderGeometry(.1,.75,2.2,20,1,true),m);c.rotation.z=PI/2;c.position.x=1.1;c.castShadow=false;lgQ.add(c);lgQ.add(mesh(new T.IcosahedronGeometry(.13,2),glow('#fffbe0')));noSh(lgQ)}
const QW=PHONE((x,W,H,d)=>{x.fillStyle='#ffffff';x.fillRect(0,0,W,H);x.fillStyle='#a9dcf2';x.fillRect(0,210,W,720);x.fillStyle='#7cc46a';x.fillRect(0,760,W,170);d.dot('#d8483e',90,105,56);x.textBaseline='middle';x.textAlign='left';x.fillStyle='#16202c';x.font='72px Archivo';x.fillText('YUH',170,105);const w=(X,Y)=>{d.dot('#16181d',X,Y,92);d.dot('#aab2ba',X,Y,56);d.dot('#16181d',X,Y,12)};w(250,790);w(480,600);d.ln('#1d6bff',44,[[250,790],[330,610],[480,600]]);d.ln('#28a69d',62,[[285,590],[335,420]]);d.ln('#f0be98',28,[[335,440],[445,470]]);d.dot('#f0be98',350,355,58);x.fillStyle='#d8483e';x.beginPath();x.arc(350,345,62,PI,0);x.fill();x.textAlign='center';x.fillStyle='#16202c';x.font='92px Archivo';x.fillText('HAPPY',W/2,1040);x.fillStyle='#d8483e';x.fillText('WEDNESDAY!',W/2,1160,W-60);d.dot('#ff4d6d',110,1310,34);x.fillStyle='#4b5563';x.font='56px Archivo';x.textAlign='left';x.fillText('412 LIKES',170,1312)});
const swpQ=[0,1,2].map(i=>{const g=prop();g.add(mesh(new T.ConeGeometry(.05,.3,5),'#3f9b55',[0,.15,0]),ico(.07,['#ff4d6d','#ffd23f','#8a5bd6'][i],[0,.33,0]));return g});
// ---- helpers for this one ----
const S=[];const at=(t,f)=>S.push([t,f]);const TOTAL=TL.total,E=i=>P[i].e,A_=i=>P[i].s;const BG=sc.background;
const lerp3=(a,b,u)=>a.map((v,i)=>lerp(v,b[i],u));
const ANG=(g)=>g.o.torso-.05-(g.o.arm+g.o.fore)*.93;const hang=(g,s,o=.08,z=.05)=>({b:[s*(g.o.sh+o),ANG(g),z]});
const FLAT={lid:.3,brow:[.05,0],m:{w:.07,h:.013,c:-.2}};const SMUG={lid:.4,brow:[.35,-.35],m:{w:.085,h:.014,c:.9}};
const KEEN={lid:0,eye:1.22,pupil:.72,brow:[.8,0],m:{w:.13,h:.03,c:1,t:1}};
const bg=(t,o={})=>{hide(0,1,2);flat[0].visible=flat[2].visible=false;lifter(0,BN[3],t,3,2.7);lifter(1,BN[4],t,4.4,2);if(!o.noTm)walk(N[2],-4.7,-3.55,PI,t*9);if(!o.noHer)walk(her,4.7,-3.55,PI,t*8.2+1)};
const RED=(t,u)=>({flush:.75*u,sweat:u,brow:[lerp(.2,-.1,u),.9*u],lid:.25*u,m:{w:.12,h:.03+.03*u,c:-1,t:1}});
const w_=(p,re)=>wsf(p,re);


const spot=(g,X,Z)=>[X,g.o.leg+g.o.shin+.045,Z];
const KEENT=(t,p,o={})=>({...KEEN,eye:1.25,brow:[1,0],m:{...talk(t,p,p,{w:.13,c:1}),c:1},...o});
const HURT=(l,k=1)=>({eye:1+.3*k,pupil:lerp(1,.5,k),brow:[.9*k,.95*k],lid:0,m:{w:.13,h:.035+.01*Math.sin(l*40),c:-1,t:1},sweat:k,flush:.35*k});
const CROSS={hL:{b:[-.17,.4,.33],pole:[1,-.6,.1]},hR:{b:[.19,.46,.31],pole:[-1,-.6,.1]}};
const LG=[0,1,-.2];
// the gym behind them. nb: she is on the next bench
const gymBg=(t,o={})=>{hide(1);BN[2].x=o.her||2.2;BN[2].g.position.x=BN[2].x;BN[2].rest();if(!o.her)hide(2);flat.forEach(f=>f.visible=false);lifter(0,BN[3],t,3,2.7);walk(N[2],-4.7,-3.55,PI,t*9);if(!o.noLad)walk(lad,4.7,-3.55,PI,t*8.2+1)};
const herLift=(t,o={})=>{const u=.5+.5*Math.sin(t*3.4);lie(her,BN[2],t,{bar:lerp(.88,1.12,u),g:{...FLAT,lid:.2,m:{w:.05,h:.013,c:.4},...o}})};
const me_=(t,y,o={},b={})=>lie(me,B0,t,{bar:y,...b,g:{cap:true,...o}});
// the spotter, hauling. u: 0 bar on chest, 1 locked out
const BY=u=>lerp(.86,1.19,u);
const haul=(t,y,o={},bz=-.3)=>{const u=clamp((y-.86)/.33);him.set({pos:[0,lerp(.86,.975,u),lerp(-1.2,-1.0,u)],pitch:lerp(.98,.42,u),yaw:0,t,hL:{w:[.21,y+.045,bz-.03],dir:[0,-1,.35],face:[0,0,1],pole:[1,.4,-.4]},hR:{w:[-.21,y+.045,bz-.03],dir:[0,-1,.35],face:[0,0,1],pole:[-1,.4,-.4]},fL:{w:[.2,0,-1.12]},fR:{w:[-.2,0,-1.12]},head:[lerp(-.55,-.2,u),0,0],...KEEN,...o})};
const rep=(l,sp=5,ph=0)=>.5-.5*Math.cos(l*sp+ph);
const YELL=(t,k=0)=>({lid:0,eye:1.25,pupil:.6,brow:[.3,-.6],flush:k,sweat:k,m:{w:.13,h:false?.065+.075*clamp(env(t)*1.3):.03,c:.4,t:1}});
const REST={hL:{w:[.24,.66,-.74],pole:[1,.1,.1]},hR:{w:[-.24,.66,-.74],pole:[-1,.1,.1]}};
const boxed=(t,l,hl)=>{};
const cheer=(g,X,Z,yaw,ph,o={})=>{const j=Math.abs(Math.sin(T0*8+ph));stand(g,X,Z,yaw,{dy:.13*j,lid:0,eye:1.15,brow:[1,0],m:{w:.12,h:.05+.03*j,c:.8,t:1},hL:{b:[.3,g.o.torso+.42+.05*j,.12],pole:[1,0,0],dir:[0,1,0]},hR:{b:[-.3,g.o.torso+.42-.05*j,.12],pole:[-1,0,0],dir:[0,1,0]},...o})};


const put_=(i,x,z=0)=>{const b=BN[i];b.x=x;b.z=z;b.g.position.set(x,0,z);b.rest()};
const room=(t,o={})=>{hide(0,1,2);flat.forEach(f=>f.visible=false);if(o.bare){hide(3,4);G.mach.visible=false}else{put_(3,-2.5,-1.9);put_(4,2.5,-1.9);lifter(0,BN[3],t,3,2.7);lifter(1,BN[4],t,4.4,2);walk(N[2],-4.7,-3.55,PI,t*9);if(!o.noHer)walk(her,4.7,-3.55,PI,t*8.2+1)}};
const FW=[];P.forEach((p,i)=>WD.forEach(w=>{if(w.p===i&&/fuck|bludc/i.test(w.w))FW.push(w.s)}));
const LC=[0,1,-.1];
// squat with the bar on the back. u: 0 stood, 1 deep
const squat=(g,u,o={},n=1,X=0,Z=0)=>{const H=g.o.leg+g.o.shin+.065,h=lerp(H,H*.5,u),pt=.12+.5*u,hz=Z-.03-.3*u*(g.o.leg/.45),bz=-.1*(g.o.r||1)**.5,ty=g.o.torso-.0;const by=h+ty*Math.cos(pt)-bz*Math.sin(pt)*1,bzz=hz+ty*Math.sin(pt)+bz*Math.cos(pt);
 SB.visible=true;SB.position.set(X,by,bzz);SB.rotation.set(0,0,o.tilt||0);load(n);const gx=Math.min(.5,g.o.sh*1.3+.12);const hw=s=>({w:[X+s*gx,by-.02+s*gx*Math.tan(o.tilt||0),bzz+.02],dir:[0,1,-.1],face:[0,0,1],pole:[s*.5,-1,-.5]});
 g.set({pos:[X,h,hz],pitch:pt,yaw:0,t:T0,fL:{w:[X+g.o.sh*1.0,0,Z],yaw:.35,pole:[.55,.1,1]},fR:{w:[X-g.o.sh*1.0,0,Z],yaw:-.35,pole:[-.55,.1,1]},hL:hw(1),hR:hw(-1),head:[-pt*.8,0,0],...o})};
const held=(g,i,n,o={})=>{const p=PL[n];p.visible=true;const a=g.wrist[0],b=g.wrist[1];p.position.copy(a).add(b).multiplyScalar(.5);if(o.d)p.position.add(V(...o.d));p.rotation.set(0,o.yaw??PI/2,0);return p};
const CARRY=(d=.2)=>({hL:{b:[d,.2,.36],pole:[1,-.5,-.2],dir:[-.2,.3,1]},hR:{b:[-d,.2,.36],pole:[-1,-.5,-.2],dir:[.2,.3,1]}});
const MAD=(t,p,q=p)=>({lid:.12,eye:1.25,pupil:.55,brow:[-.1,-1],flush:.75,m:{...talk(t,p,q,{w:.12,c:-.5}),t:1}});
const TIRED=(l)=>({lid:.45,brow:[.2,.8],sweat:1,flush:.35,m:{w:.08,h:.03+.02*Math.abs(Math.sin(l*8)),c:-.3}});
const face=(g,l,o={})=>{const h=g.headC;shot([h.x+(o.x||0),h.y+(o.y||0),h.z+lerp(o.d||1.4,(o.d||1.4)-.12,l)],[h.x,h.y+(o.ty??-.13),h.z],o.fov||42,o.s||{})};

// ---- breakfast
let SK=-1;
const EMPTY=()=>{G.room.visible=false;G.mach.visible=false;rack.visible=false;hide(0,1,2,3,4);flat.forEach(f=>f.visible=false);hemi.intensity=1.9;sun.intensity=2.0};
const MINT=new T.Color('#cfe6dc'),CRM=new T.Color('#f0dcae'),SKY=new T.Color('#a9dcf2'),NGT=new T.Color('#141a33');
const KIT=(i=1)=>{EMPTY();kit.visible=true;isl.visible=!!i;sc.background=MINT;light([0,1,-.3])};
const LNG=()=>{EMPTY();lng.visible=true;sc.background=CRM;light([0,1,-.3])};
const SHY=(l,k=0)=>({lid:0,eye:1.12+.12*k,pupil:lerp(.95,.55,k),brow:[.7+.2*k,.45+.3*k],sweat:k,look:[.12*Math.sin(l*9)*k,0],m:{w:.135,h:.036+.006*Math.sin(l*20),c:1,t:1}});
const HUH=(l,k=1)=>({lid:0,eye:1.12+.2*k,pupil:lerp(.9,.5,k),brow:[.9,.7*k],m:{w:.07,h:.03+.02*k,c:-.5}});
const SUS=(l)=>({lid:.42,eye:1.1,pupil:.85,brow:[-.15,-.75],m:{w:.08,h:.014,c:-.7}});
const LAUGH=(l)=>({lid:.35+.15*Math.sin(l*18),eye:1.1,brow:[.9,.35],m:{w:.14,h:.055+.02*Math.sin(l*18),c:1,t:1}});
// the smile never moves. that is the problem
const GRIN=(l)=>({stache:true,lid:0,eye:1.14,pupil:.72,brow:[.75,.05],m:{w:.15,h:.032,c:1,t:1}});
const say=(t,p,o={})=>({...GRIN(0),m:{...talk(t,p,p,{w:.12}),c:.9},...o});
const COOK=(l,o={})=>{fx.capY=.8;pan.visible=true;pan.position.set(.12,.95,.02);eggs.forEach((e,i)=>{e.visible=true;e.position.set(.05+i*.14,1.005,.02+(i?.03:-.02));e.rotation.set(0,i,0)});steam.forEach((g,i)=>{const u=(T0*.8+i/3)%1;g.visible=true;g.position.set(.12+.05*Math.sin(u*6+i*2),1.03+.32*u,.02);g.scale.setScalar(.7+1.6*u*(1-u)+.01)})};
const hld=(o,g,i,d=[0,0,0],r=[0,0,0])=>{o.visible=true;o.position.copy(g.wrist[i]).add(V(...d));o.rotation.set(...r);return o};
const cookPose=(l)=>({hR:{b:[-.2,.24+.02*Math.sin(l*8),.4],pole:[-1,-.4,0],dir:[.2,.1,1]},hL:{b:[.27,.34+.05*Math.sin(l*8),.34],pole:[1,-.4,0],dir:[0,.4,1]}});
const st1=(g)=>st(g);

const DSK=new T.Color('#5a6aa6'),BLK=new T.Color('#0d1020');
const DUSK=(c=[0,1,0],d=[2.2,5,4.6])=>{EMPTY();sc.background=DSK;hemi.intensity=1.65;sun.intensity=1.9;light(c,d)};
const YD=()=>{DUSK();yard.visible=true};
const BK=()=>{DUSK([0,2,-1],[2.4,4,5]);bk.visible=true;bk.ho.visible=false;lad1.visible=true;lad1.position.set(0,0,-.35);lad1.rotation.set(-.39,0,0)};
const AV=()=>{DUSK();av.visible=true};
const CHF=(l)=>({lid:.05,eye:1.1,brow:[.8,.1],m:{w:.13,h:.03,c:1,t:1}});
const SLY=(l)=>({lid:.3,eye:1.08,pupil:.85,look:[.6*Math.sin(l*4),0],brow:[.3,-.35],m:{w:.12,h:.024,c:.9,t:1}});
const GRP=(o={})=>({hL:{b:[.25,.36,.33],pole:[1,-.6,0],dir:[0,1,.1]},hR:{b:[-.25,.3,.33],pole:[-1,-.6,0],dir:[0,1,.1]},...o});
// you, seen from the wall's side, through the ladder
const THRU=(l,o={})=>{YD();lad2.visible=true;lad2.position.set(0,0,.36);lad2.rotation.set(.03,0,0);stand(me,0,0,0,{cap:true,...GRP(),...o})};
// him, half out of the upstairs window
const WB=(t,l,o={})=>{BK();bug.set({pos:[0,2.72,-1.72],yaw:0,pitch:.32,t,...SLY(l),fL:{w:[.1,1.95,-2.35]},fR:{w:[-.1,1.95,-2.35]},...o,head:o.head||[.0,0,0]})};
const WS=(l,d=1.95,o={})=>shot([o.x||.05,3.32,-1.35+d-.1*l],[0,3.12,-1.35],44);
const rch=(X,Y0,Z,w=.2)=>({hL:{w:[X+w,Y0,Z],pole:[1,-.3,.2],dir:[-.2,-.2,1]},hR:{w:[X-w,Y0,Z],pole:[-1,-.3,.2],dir:[.2,-.2,1]}});
const WIDE=(l,k=0)=>{shot([lerp(3.9,3.6,k),2.15,lerp(3.9,3.6,k)],[.05,1.95,-.75],42);fx.capY=.8};
const at_=(o,p,r=[0,0,0],k=1)=>{o.visible=true;o.position.set(...p);o.rotation.set(...r);o.scale.setScalar(k);return o};
const DOG=(p,yaw,l,o={})=>{at_(dog,p,[o.rx||0,yaw,o.rz||0],o.k||1);dog.nm.visible=T0>=A_(26)-.06;dog.tl.rotation.set(0,0,.75*Math.sin(l*26));dog.hd.rotation.set(o.hx||0,o.hy||0,(o.hz||0)+.08*Math.sin(l*9));dog.tg.visible=o.tg!==0;dog.tg.scale.set(1,1,o.tl||1);dog.tg.rotation.x=.5+.3*Math.sin(l*22)};
const bothH=(X,Y0,Z=.3)=>({hL:{b:[X,Y0,Z],pole:[1,-.5,0],dir:[0,.6,.6]},hR:{b:[-X,Y0,Z],pole:[-1,-.5,0],dir:[0,.6,.6]}});

const LATE=new T.Color('#9fd0ea');
const CAB=(t,o={})=>{EMPTY();sc.background=LATE;light([0,1.2,0],[1.6,3.4,5.5]);cab.visible=pas.visible=true;pas.go(t,o.v??7);hod.visible=true;hod.position.set(.0,1.3,-1.0);hod.rotation.set(-.12,0,.05);mir.visible=true;mir.position.set(0,1.665,.55);mir.scale.setScalar(.66);mir.rotation.set(0,.12*Math.sin(t*2.6),.09*Math.sin(t*3.1));const by=(o.v===0?.0:.006*Math.sin(t*17));cab.position.y=by};
const HB={fL:{w:[-.23,.1,.55]},fR:{w:[-.43,.1,.55]}},MB={fL:{w:[.43,.1,.55]},fR:{w:[.23,.1,.55]}};
const DRV=(t,o={})=>gf.set({pos:[-.33,.7,-.03],yaw:0,t,...HB,hL:{w:[-.19,1.09,.47],pole:[1,-.6,0],dir:[-.2,.6,.6]},hR:{w:[-.47,1.09,.47],pole:[-1,-.6,0],dir:[.2,.6,.6]},...o});
const PSG=(t,o={})=>me.set({pos:[.33,.66,-.03],yaw:0,t,cap:true,...MB,hL:{w:[.43,.86,.36],pole:[1,-.4,0]},hR:{w:[.23,.86,.36],pole:[-1,-.4,0]},...o});
const TWO=(l,d=2.75)=>{shot([.03*Math.sin(l*1.3),1.47,d-.12*l],[0,1.36,0],42);fx.capY=.775};
const HERF=(l,d=1.75,o={})=>{mir.visible=false;const h=gf.headC;shot([h.x+(o.x||.05),h.y+.02,h.z+d-.1*l],[h.x+(o.tx||.04),h.y-.11,h.z],42)};
const MEF=(l,d=1.75)=>{mir.visible=false;const h=me.headC;shot([h.x-.05,h.y+.02,h.z+d-.1*l],[h.x-.04,h.y-.11,h.z],42)};
const CRY=(l,o={})=>({tears:1,lid:.3,eye:1.1,brow:[.5,.95],flush:.45,m:{w:.11,h:.035+.02*Math.sin(l*13),c:-1,t:1},head:[.08+.03*Math.sin(l*15),0,.05*Math.sin(l*5)],...o});
const DAY=()=>{EMPTY();sc.background=LATE;light([0,1,0],[2.2,5,4.6])};
const ST=()=>{DAY();av.visible=true};
const TXI=(X,t,o={})=>{at_(tx,[X,.012*Math.sin(t*22)*(o.mv??.4),.3]);gf.set({pos:[X+.02,.42,.52],yaw:PI/2,t,head:[0,-1.15,0],fL:{w:[X+.45,.35,.4]},fR:{w:[X+.45,.35,.6]},hL:{w:[X+.42,.95,.38]},hR:{w:[X+.42,.92,.62]},...o.g})};
const SOF=(X,l,z=.75)=>{sofa.visible=true;sofa.position.set(X,.72+.02*Math.sin(l*16),z);sofa.rotation.set(0,0,-.06);sofa.scale.setScalar(.62)};
const HOME=()=>{LNG();sofa.visible=true;sofa.position.set(0,0,-.75)};
const EAR=(g,i)=>{const s=i?-1:1;return{b:[s*.21,.72,.1],pole:[s,-.3,0],dir:[0,1,0]}};
const NOD=(l)=>.1*Math.sin(l*12);
// ---------------- story
const F=E(41)+.12;
const HL=(g,o={})=>({hL:hang(g,1),hR:hang(g,-1),...o});
const TK=(t,p,c=.2)=>({m:{...talk(t,p,p,{w:.11}),c}});
const CL=(g,l,d=1.65,x=0,y=0)=>{const h=g.headC;shot([h.x+x,h.y+.02+y,h.z+d-.14*l],[h.x+x*.6,h.y-.13+y,h.z],42)};
const OHNO=(l,k=1)=>({lid:0,eye:1.1+.22*k,pupil:lerp(.85,.42,k),brow:[1.1,.8],sweat:k,m:{w:.085,h:.03,c:-.8}});
const DEAD=(l,o={})=>({lid:.34+.5*blink(T0,.4),eye:1.05,pupil:.9,brow:[0,-.05],m:{w:.07,h:.013,c:-.15},...o});
const FRT=(k=0)=>{EMPTY();hs.visible=true;sc.background=k?DSK:LATE;hemi.intensity=k?1.35:1.75;sun.intensity=k?1.0:2.1;light([0,1,1.8],[1.8,4.4,4.6]);hs.d12.rotation.y=hs.d14.rotation.y=0;fx.capY=.86;if(k)fx.dark=.28};
const ROAD=(k=0)=>{FRT(k);light([0,1,8],[2.2,5,-5])};
const HM=(k=0)=>{LNG();rug.visible=true;fx.capY=.86;if(k){sc.background=new T.Color('#c9a878');hemi.intensity=1.45;sun.intensity=1.5}};
const HEADH={hL:{h:[.19,.2,.06],pole:[1,.2,-.2],dir:[-.3,1,0]},hR:{h:[-.19,.2,.06],pole:[-1,.2,-.2],dir:[.3,1,0]}};
const T2={y:430,fs:120};
const EAR2=EAR;
// riding the bike, facing +x
const RD=(g,X,Z,o={})=>{const p=o.p||0,wh=o.wh||0;at_(EB,[X-.645*(1-Math.cos(wh))-.325*Math.sin(wh)*0,(o.y||0)+.645*Math.sin(wh)+.325*(1-Math.cos(wh)),Z],[o.r||0,0,p+wh]);const u=EB.b.userData;u.steer(o.st||0);u.spin(X/.33+(o.sp||0));EB.updateMatrixWorld(true);const L=q=>EB.localToWorld(V(...q)).toArray(),gr=u.grip.map(q=>{const v=V(...q);u.front.updateMatrix();return EB.localToWorld(v.applyMatrix4(u.front.matrix)).toArray()});const h=L([u.hip[0],u.hip[1]+.06,0]);
 g.set({pos:h,yaw:PI/2,pitch:.32-wh*.8,t:T0,fL:{w:L([u.peg[1][0],u.peg[1][1],-.155]),pole:[1,.4,-.2]},fR:{w:L([u.peg[0][0],u.peg[0][1],.155]),pole:[1,.4,.2]},hL:{w:gr[1],pole:[-.3,.2,-1],dir:[.6,-.3,.3]},hR:{w:gr[0],pole:[-.3,.2,1],dir:[.6,-.3,-.3]},...o.g})};
const STR=(d=0)=>{EMPTY();smr.visible=true;sc.background=SKY;hemi.intensity=1.8;sun.intensity=2.1;light([0,1,0],[1.8,4.4,4.6]);smr.go(d);fx.capY=.86};
const JB=(t)=>.012*Math.sin(t*44);
const LIT=(t,c=pcar)=>{const a=Math.sin(t*26)>0;c.bA.visible=c.hA.visible=a;c.bB.visible=c.hB.visible=!a};
const PUFF=(X,Y,Z,l,k=1)=>puf.forEach((g,i)=>{const w=(l*2.2+i/8)%1;at_(g,[X-1.1*w*k,Y+.35*w,Z+.25*((i%3)-1)*w],[w*3,0,0],(.4+1.1*w)*k)});
const GAPE={w:.1,h:.09,c:-.1};
const YOU=(X,Z,yaw,o={})=>{brdQ.visible=false;lmp.visible=grsQ.visible=false;return stand(me,X,Z,yaw,{cap:true,...HL(me),...o})};
// anything on wheels, facing any way: a = the rear axle it pivots on
const PLC=(B,X,Z,ry,wh,a,y=0)=>{const c=Math.cos(wh),s=Math.sin(wh),dx=a[0]-(c*a[0]-s*a[1]),dy=a[1]-(s*a[0]+c*a[1]);at_(B,[X+dx*Math.cos(ry),y+dy,Z-dx*Math.sin(ry)],[0,ry,wh]);B.updateMatrixWorld(true);const q=new T.Quaternion().setFromAxisAngle(V(0,1,0),ry);return{L:p=>B.localToWorld(V(...p)).toArray(),D:p=>V(...p).applyQuaternion(q).toArray()}};
const RG=(B,g,X,Z,ry,o={})=>{const wh=o.wh||0,{L,D}=PLC(B,X,Z,ry,wh,[-.645,.325],o.y||0),u=B.b.userData;u.steer(o.st||0);u.spin(o.sp||0);B.updateMatrixWorld(true);if(!g)return;const gr=u.grip.map(p=>{u.front.updateMatrix();return B.localToWorld(V(...p).applyMatrix4(u.front.matrix)).toArray()});
 g.set({pos:L([u.hip[0],u.hip[1]+.06,0]),yaw:PI/2+ry,pitch:.32-wh*.8,t:T0,fL:{w:L([u.peg[1][0],u.peg[1][1],-.155]),pole:D([1,.4,-.2])},fR:{w:L([u.peg[0][0],u.peg[0][1],.155]),pole:D([1,.4,.2])},hL:{w:gr[1],pole:[-.6,.2,0],dir:D([.6,-.3,.3])},hR:{w:gr[0],pole:[.6,.2,0],dir:D([.6,-.3,-.3])},...o.g})};


const PHH={b:[-.1,.3,.34],pole:[-1,-.6,0],dir:[0,1,.15]};
const PX=(q,t,l,t0=-1)=>{HM();const k=t0<0?1:back(0,.2,t-t0);at_(q,[0,1.56,1.1],[0,.05*Math.sin(l*2.2),.015*Math.sin(l*3)],.9+.1*k);shot([0,1.55,4.35-.2*l],[0,1.5,1.1],42)};
const DUO=(q,t,l,o={})=>{HM();YOU(.5,-.25,-.2,{hR:PHH,...o});HP(me);at_(q,[-.325,1.55,.55],[0,.14,.03+.012*Math.sin(l*9)*Math.exp(-l*3)],.76);shot([.03,1.55,4.5-.25*l],[.03,1.36,0],42)};
const HP=(g)=>hld(phone,g,1,[0,.07,.03],[-.25,0,0]);
const SHOP=(a=1,b=1)=>{EMPTY();wks.visible=true;wks.sd.visible=!!a;wks.sp.visible=!!b;sc.background=new T.Color('#dfe7e4');hemi.intensity=1.7;sun.intensity=2.0;light([0,1,1],[1.8,4.4,4.6]);fx.capY=.86};
const MC=(X,Z,yaw,o={})=>stand(mec,X,Z,yaw,{...HL(mec),...o});
const CALM={lid:.36,eye:1.04,brow:[.25,0],m:{w:.085,h:.014,c:.5}};
const SNH={b:[-.2,.42,.33],pole:[-1,-.5,0],dir:[.1,1,.2]};
const SNW=(g=mec,i=1)=>hld(snw,g,i,[0,.085,.06],[.5,0,0]);
const HIP={hL:{b:[.27,.1,.03],pole:[1,.2,-.4],dir:[-1,-.2,.2]},hR:{b:[-.27,.1,.03],pole:[-1,.2,-.4],dir:[1,-.2,.2]}};
const FAN=(g,n,i=0)=>{const a=g.wrist[i];for(let k=0;k<n;k++)at_(ten[k],[a.x-.05+.03*k,a.y+.11+.008*k,a.z+.05+.01*k],[0,0,.35-.17*k],.9)};
const SHK=(l,k=1)=>({lid:.15,eye:1.2,pupil:.6,brow:[-.1,-1],flush:.55*k,sweat:.8,m:{w:.13,h:.045,c:-.3,t:1},head:[.05,0,.05*Math.sin(l*34)*k]});
const PAY=(t,l,o={},m={})=>{SHOP();BYK(.1,-.55,-.15,{r:o.r??0,f:o.f??0});MC(-.5,.75,.5,{...CALM,hR:SNH,hL:{w:[-.1,1.1,1.15],pole:[.4,-1,0],dir:[1,.1,.2],face:[0,1,0]},...m});SNW();YOU(.5,.75,-.5,{hR:{w:[.17,1.1,1.12],pole:[-.4,-1,0],dir:[-.6,.6,.2],one:false},...o.y});FAN(me,5,1)};

const DRC={lid:0,eye:1.3,pupil:.55,brow:[1,.9],m:{w:.07,h:.05,c:-.4}};
const INT=()=>{HM()};
const SOFQ=(t,l,a={},b={})=>{INT();at_(sofa,[0,0,-.85],[0,0,0],1.12);sit(gf,-.42,-.62,.16,{...HL(gf),...SUS(l),hL:{b:[.12,.05,.42],pole:[1,0,-.3]},hR:{b:[-.12,.05,.42],pole:[-1,0,-.3]},look:[.7,0],head:[0,.3,0],...a});brdQ.visible=false;lmp.visible=grsQ.visible=false;sit(me,.45,-.62,-.16,{cap:true,...HL(me),hL:{b:[.14,.05,.42],pole:[1,0,-.3]},hR:{b:[-.14,.05,.42],pole:[-1,0,-.3]},...b})};
const GF=(X,Z,yaw,o={})=>stand(gf,X,Z,yaw,{...HL(gf),...o});
// a box in somebody's arms. turn: 0 = receipt facing away from them, PI = receipt against the chest
const ARMB=(y=.22,z=.4,w=.26)=>({hL:{b:[w,y,z],pole:[1,-.4,-.2],dir:[-.3,.3,1]},hR:{b:[-w,y,z],pole:[-1,-.4,-.2],dir:[.3,.3,1]}});
const BXH=(o,g,yaw,turn=0,k=1,d=[0,0,0],r=0)=>{const a=g.wrist[0],b=g.wrist[1];at_(o,[(a.x+b.x)/2+d[0],(a.y+b.y)/2+.06+d[1],(a.z+b.z)/2+d[2]],[0,yaw+turn,r],k)};
const DV=(X,Z,yaw,o={})=>stand(dlvQ,X,Z,yaw,{cap:true,...HL(dlvQ),...KEEN,...o});
const HUG=(l,k=0)=>({...ARMB(.27+k,.34,.235)});
const EARH={h:[-.2,.1,.05],pole:[-1,-.3,0],dir:[.1,1,.1]};
const EARP=(g)=>{const h=g.headC;at_(phone,[h.x-.205,h.y+.02,h.z+.06],[0,-PI/2,.1],1)};
const DOOR=(o={})=>{FRT();hs.d14.rotation.y=-1.75;};

// ---- her
const SOFQ2=(t,l,b={},k=0)=>{HM(k);at_(sofa,[0,0,-.85],[0,0,0],1.12);HAT();sit(me,0,-.62,0,{cap:true,...HL(me),hL:{b:[.14,.05,.42],pole:[1,0,-.3]},hR:{b:[-.14,.05,.42],pole:[-1,0,-.3]},...b});shot([0,1.5,4.3-.2*l],[0,1.12,-.3],42)};
const HAT=(h=1,m=0)=>{chH.visible=!!h;mudQ.visible=!!m;brdQ.visible=false;lmp.visible=grsQ.visible=false};
const MIRS=(a=1,b=1)=>{MIR[0].visible=!!a;MIR[1].visible=!!b};
const MU=(X,Z,yaw,o={},h=1,m=0)=>{HAT(h,m);return stand(mumQ,X,Z,yaw,{...HL(mumQ),...o})};
const MG=(X,Z,ry,o={},h=1,m=0)=>{HAT(h,m);RG(EB,mumQ,X,Z,ry,o)};
const COOL={lid:.3,eye:1.1,brow:[.5,-.3],m:{w:.12,h:.03,c:1,t:1}};
const WILD=(l)=>({lid:0,eye:1.25,brow:[1,.2],m:{w:.14,h:.05+.02*Math.sin(l*20),c:1,t:1}});

const GCOLD={lid:.42,eye:1.04,brow:[-.2,-.5],m:{w:.07,h:.013,c:-.55}};
const IN=(X,Z,yaw,o={},c=1)=>{const g=stand(insQ,X,Z,yaw,{...HL(insQ),hL:{b:[.1,.2,.33],pole:[1,-.5,0],dir:[-.6,.4,.3]},...o});if(c){const w=insQ.wrist[0];at_(clpQ,[w.x-.06*Math.cos(yaw)+.05*Math.sin(yaw),w.y+.09,w.z+.05*Math.cos(yaw)+.06*Math.sin(yaw)],[-.55,yaw+(c>1?PI:0),0],1.05)}return g};
const STERN={lid:.34,eye:1.06,brow:[-.05,-.65],m:{w:.07,h:.013,c:-.5}};
const KI=()=>{KIT(0);fx.capY=.86;HAT();MIRS(0,0)};
const BX=[-.05,-.72,-.72];
// the patient. u: sheet lifted 0..1, h: hat on, k: headlight
const PAT=(t,o={})=>{const[X,Z,R]=o.p||BX,u=o.u||0,sk=o.sk?.012*Math.sin(t*70):0;RG(EB,null,X+sk,Z,R,{st:0});if(u<1){at_(shQ,[X+sk-.9*u*u,2.3*u,Z+.5*u],[0,R,-.9*u],1);if(o.h!==0){const q=V(.34,1.13,0).applyAxisAngle(V(0,1,0),R),k=o.hk??1;at_(gyQ,[X+sk+q.x-.9*u*u,q.y+2.5*u+1.2*(1-k),Z+q.z+.5*u],[0,0,.5*u],1.05)}}if(o.k){const q=V(.72,1.0,0).applyAxisAngle(V(0,1,0),R);at_(lgQ,[X+q.x,q.y,Z+q.z+.1],[0,R,-.05],o.k)}};
const CO=(l,g=insQ,d=1.65,x=0,y=0)=>CL(g,l,d,x,y);
const NN=(X,Z,yaw,o={})=>{GLS.forEach(q=>q.visible=true);return stand(nan,X,Z,yaw,{...HL(nan),...o})};
const ONPH=(o={})=>{const r=YOU(.62,.35,-.25,{hR:EARH,...o});EARP(me);return r};
// the lie
const TRI=(t,l,a={},b={},p={})=>{KI();PAT(t,p);YOU(.82,.15,-.55,a);IN(-.88,.15,.6,b)};
at(0,(t,l)=>{KI();PAT(t,{u:1,p:[-.28,-.62,-.55]});ONPH({...CRY(l),...{m:{...talk(t,0,0,{w:.12}),c:-.8,t:1}},head:[-.05,-.15,.06*Math.sin(l*5)],hL:{b:[.2,.5,.3],pole:[1,-.5,0],dir:[0,1,.1]}});shot([.05,1.55,4.6-.25*l],[.05,1.12,0],42);tag('STOLEN',t,w_(0,/thief/i)-.05,{y:255,fs:170})});
at(A_(1)-.05,(t,l)=>{KI();PAT(t,{u:1,p:[0,-.3,-.75]});ONPH({...SMUG,look:[-.8,-.3],head:[.05,-.3,0]});me.root&&0;shot([.1,1.6,5.0-.3*l],[.1,1.22,-.2],42);tag('IN DI KITCHEN',t,w_(1,/kitchen/i)-.05,{y:255,fs:106,bg:'#2f8a4a'})});
at(A_(2)-.05,(t,l)=>{KI();const k=ss(0,.4,l);PAT(t,{u:1-k,h:0,p:[-.1,-.3,-.72]});YOU(.95,.0,-.7,{...DRC,look:[-.6,-.4],head:[.1,-.2,0],hR:{b:[-.1,.75-.45*k,.45],pole:[-1,-.3,0],dir:[0,.5,1]}});shot([.05,1.5,4.9-.2*l],[.05,.98,-.2],42)});
at(A_(3)-.05,(t,l)=>{KI();PAT(t,{h:0});YOU(.5,.3,0,{...DRC,sweat:1,look:[.9,0],head:[0,.65,0]});CL(me,l,1.9,-.15);tag('DING DONG!',t,A_(3),{y:255,fs:130,bg:'#f0b429',fg:'#16202c'})});
at(A_(4)-.05,(t,l)=>{DOOR();IN(1.5,1.3,0,{...STERN,lid:.2,m:{w:.1,h:.016,c:.5}});CL(insQ,l,2.15,0,-.08);tag('INSURANCE',t,A_(4)+.1,{y:255,fs:130,bg:'#2f6fd0'})});
at(A_(5)-.05,(t,l)=>{TRI(t,l,{...SHY(l,.6),look:[.3,0]},{...STERN,...TK(t,5,-.3),look:[.7,-.4],head:[.1,.1,0],hR:{b:[-.02,.34,.5],pole:[-1,-.4,0],dir:[.3,.1,1],one:true}},{h:0});shot([0,1.55,5.6-.25*l],[0,1.1,-.2],42)});
at(A_(6)-.05,(t,l)=>{KI();const k=ss(.2,.42,l);PAT(t,{hk:k,sk:0,p:[-.35,-.35,-.72]});YOU(.72,.1,-.35,{...SHY(l,1),...TK(t,6,1),sweat:1,hR:{w:[lerp(.4,.12,k),lerp(1.9,1.48,k),.1],pole:[-1,.2,0],dir:[-.8,-.3,.2]}});shot([.15,1.55,4.1-.2*l],[.15,1.2,0],42);tag('GRANNY',t,w_(6,/granny/i)-.05,{y:255,fs:160,bg:'#e0559b'})});
at(A_(7)-.05,(t,l)=>{KI();const q=t>w_(7,/handle/i)-.08;PAT(t);if(!q){IN(-.1,1.0,0,{...STERN,...TK(t,7,-.5),look:[.3,0]});CL(insQ,l,1.75)}else{const a=gyQ.position;shot([a.x+.1,a.y+.05,a.z+3.0-.2*l],[a.x,a.y-.12,a.z],42);tag('HANDLEBARS',t,w_(7,/handle/i)-.05,{y:255,fs:122})}});
at(A_(8)-.05,(t,l)=>{KI();PAT(t);YOU(.25,.9,0,{...SHY(l,1),...TK(t,8,.8),sweat:1,head:[0,.05*Math.sin(l*12),.1],hL:{b:[.34,.42,.3],pole:[1,-.4,0],dir:[.2,1,.2]},hR:{b:[-.34,.42,.3],pole:[-1,-.4,0],dir:[-.2,1,.2]}});CL(me,l*.6,1.9);tag('ARTHRITIS',t,w_(8,/arth/i)-.05,{y:255,fs:135,bg:'#2f8a4a'})});
at(A_(9)-.05,(t,l)=>{KI();at_(clpB,[0,1.5,1.0],[0,0,.02*Math.sin(l*4)],1);at_(penQ,[-.38+.8*clamp(l/.95),1.31+.03*Math.sin(l*34),1.06],[.5,0,-.55],1);shot([0,1.5,3.75-.2*l],[0,1.45,1],42)});
// the questions
at(A_(10)-.05,(t,l)=>{KI();PAT(t);IN(-.05,1.0,0,{...STERN,...TK(t,10,-.3)});CL(insQ,l*.6,1.85)});
at(A_(11)-.05,(t,l)=>{KI();PAT(t);YOU(.2,.9,0,{...SMUG,...TK(t,11,1),...HIP,lid:.3});CL(me,l*.6,1.85);tag('TUESDAY',t,w_(11,/tues/i)-.05,{y:255,fs:150,bg:'#2f8a4a'})});
at(A_(12)-.05,(t,l)=>{const q=t>w_(12,/wheelie/i)-.2;if(!q){KI();PAT(t);IN(-.05,1.0,0,{...STERN,...TK(t,12,-.5),hR:{b:[-.24,.38,.36],pole:[-1,-.5,0],dir:[0,1,.2]}});const w=insQ.wrist[1];at_(phone,[w.x,w.y+.08,w.z+.03],[-.1,.1,0],1.15);CL(insQ,l*.5,1.85)}else{STR(t*24);HAT();MIRS(0,0);RD(me,0,.35,{sp:t*40,wh:.55+.04*Math.sin(l*7),y:JB(t),g:{cap:true,...KEEN,head:[.05,-1.0,0]}});PUFF(-1.05,.12,.35,l,1);shot([-.05,1.6,6.3-.3*l],[-.05,1.25,.3],42,{shake:.012});tag('WEDNESDAY',t,w_(12,/wednes/i)-.05,{y:255,fs:132})}});
at(A_(13)-.05,(t,l)=>{KI();PAT(t);YOU(.2,.9,0,{...SHY(l,1),...TK(t,13,.6),sweat:1,look:[.8*Math.sin(l*7),0]});CL(me,l*.6,1.7)});
at(A_(14)-.05,(t,l)=>{const q=t>w_(14,/happy/i)-.2;if(!q){KI();PAT(t);IN(-.05,1.0,0,{...STERN,...TK(t,14,-.5)});CL(insQ,l*.5,1.6)}else{KI();at_(QW,[0,1.6,1.0],[0,.06*Math.sin(l*2),0],.93);shot([0,1.5,4.35-.25*l],[0,1.45,1],42)}});
at(A_(15)-.05,(t,l)=>{KI();PAT(t);YOU(.2,.9,0,{...OHNO(l,1),sweat:1,flush:.3,head:[0,0,.03*Math.sin(l*36)]});CL(me,l,1.4)});
at(A_(16)-.05,(t,l)=>{KI();PAT(t);IN(-.05,1.0,0,{...STERN,...TK(t,16,-.3),lid:.45});CL(insQ,l*.6,1.85);tag('DI THIEF',t,w_(16,/thief/i)-.05,{y:255,fs:150})});
at(A_(17)-.05,(t,l)=>{KI();PAT(t);YOU(.2,.9,0,{...DRC,eye:1.38,sweat:1,m:GAPE,look:[1*Math.sin(l*16),.3*Math.cos(l*11)],head:[0,.5*Math.sin(l*16),0],...HEADH});CL(me,0,1.75)});
at(A_(18)-.05,(t,l)=>{TRI(t,l,{...DRC,...TK(t,18,0),sweat:1,look:[-.6,0],head:[0,-.2,0],hR:{b:[-.1,.4,.5],pole:[-1,-.4,0],dir:[-.2,.2,1],one:true}},{...STERN,lid:.5,look:[.3,-.9],head:[.3,0,0]});shot([0,1.55,5.6-.25*l],[0,1.1,-.2],42)});
at(A_(19)-.05,(t,l)=>{KI();PAT(t);IN(-.05,1.0,0,{...STERN,look:[0,-.7],lid:.5,head:[.28,0,0]});const h=insQ.headC;shot([h.x,h.y+.34,h.z+1.25-.1*l],[h.x,h.y+.13,h.z],42);tag('BALD HEAD',t,A_(19),{y:255,fs:135})});
at(A_(20)-.05,(t,l)=>{KI();PAT(t);IN(-.05,1.0,0,{...STERN,hL:hang(insQ,1)},0);const h=insQ.headC;shot([h.x,h.y-.42,h.z+1.2-.1*l],[h.x,h.y-.42,h.z],42);tag('BLUE TIE',t,A_(20),{y:255,fs:150})});
at(A_(21)-.05,(t,l)=>{KI();PAT(t);IN(-.05,1.0,0,{...STERN,hL:{b:[.06,.3,.36],pole:[1,-.5,0],dir:[-.6,.4,.3]}});const h=clpQ.position;clpQ.rotation.x=-.1;shot([h.x,h.y+.04,h.z+1.35-.1*l],[h.x,h.y,h.z],42);tag('CLIPBOARD',t,A_(21),{y:255,fs:135})});
at(A_(22)-.05,(t,l)=>{KI();PAT(t);const k=ss(.2,.5,l),u=ss(1.05,1.25,l);IN(-.05,1.0,0,{lid:.1,eye:1.12+.1*u,pupil:.8,brow:[.1+.3*u,-.6*u],look:[.3*k*(1-u),-.95*k*(1-u)],head:[.34*k*(1-u),.1*k,0],m:{w:.06,h:.013,c:-.4},hL:{b:[.08,.28,.36],pole:[1,-.5,0],dir:[-.6,.4,.3]}});CL(insQ,l*.4,1.9,0,-.08)});
// signs of life
at(A_(23)-.05,(t,l)=>{const q=t>w_(23,/beep/i)-.1;KI();PAT(t,{sk:q});const b=q&&Math.sin(t*26)>-.3;shot([0,1.5,4.0-.3*l],[.02,1.0,-.6],42,{shake:q?.006:0});if(q)tag('BEEP!',t,w_(23,/beep/i)-.05,{y:255,fs:200,bg:b?'#d8483e':'#f0b429'})});
at(A_(24)-.05,(t,l)=>{KI();PAT(t,{sk:1,p:[-.4,-.35,-.72]});YOU(.72,.1,-.3,{...SHY(l,1),...TK(t,24,1),sweat:1,hR:{w:[.12,1.15,.25],pole:[-1,-.2,0],dir:[-1,0,.2]}});shot([.15,1.55,3.9-.2*l],[.15,1.2,0],42);tag('PACEMAKER',t,w_(24,/pace/i)-.05,{y:255,fs:130,bg:'#2f8a4a'})});
at(A_(25)-.05,(t,l)=>{const k=clamp((t-w_(25,/head/i)+.06)/.08);KI();PAT(t,{sk:1,k:k?(.9+.1*Math.sin(t*60)):0});shot([0,1.5,4.6-.2*l],[.05,1.0,-.5],42)});
at(A_(26)-.05,(t,l)=>{KI();PAT(t,{k:1,p:[-.45,-.5,-.95]});YOU(.68,.25,-.25,{...CRY(l),...{m:{...talk(t,26,26,{w:.13}),c:-.3,t:1}},tears:.6,look:[0,.8],head:[-.22,0,0],hL:{b:[.34,.72,.15],pole:[1,-.2,0],dir:[.2,1,0]},hR:{b:[-.34,.72,.15],pole:[-1,-.2,0],dir:[-.2,1,0]}});shot([.18,1.6,4.3-.2*l],[.18,1.28,0],42);tag('DI LIGHT',t,w_(26,/light/i)-.05,{y:235,fs:130,bg:'#f0b429',fg:'#16202c'})});
at(A_(27)-.05,(t,l)=>{KI();PAT(t);const k=clamp(l/1.1);walk(nan,lerp(-1.9,-.05,k),.85,lerp(PI/2,.2,ss(.75,1,k)),l*13,{st:.2,g:{...GCOLD,head:[0,-.5*(1-ss(.6,1,k)),0]}});GLS.forEach(q=>q.visible=true);if(l>.9)hld(tcp,nan,1,[.05,.05,.06]);YOU(1.0,-.35,-.5,{...DRC,look:[-.7,-.2],head:[.05,-.25,0],m:GAPE});shot([0,1.5,4.9-.2*l],[0,1.08,0],42);tag('REAL GRANNY',t,w_(27,/real/i)-.05,{y:255,fs:112,bg:'#8a5bd6'})});
at(A_(28)-.05,(t,l)=>{KI();PAT(t);const f=t>FW[0]-.06;NN(-.05,.85,0,{...MAD(t,28),flush:f?.9:.4,lid:f?.05:.2,eye:f?1.35:1.15,head:[f?-.1:0,0,f?.04*Math.sin(l*30):0],hL:{b:[.32,f?.48:.1,.2],pole:[1,-.4,0],dir:[.2,1,.2]},hR:{b:[-.32,f?.48:.1,.2],pole:[-1,-.4,0],dir:[-.2,1,.2]}});CL(nan,0,f?1.4:1.8);if(f)cam.position.x+=.014*Math.sin(t*61)});
// the truth
at(A_(29)-.05,(t,l)=>{const u=ss(w_(29,/off/i)-.1,w_(29,/off/i)+.5,t);KI();PAT(t,{u:Math.min(u,.999)});YOU(.95,.0,-.55,{...OHNO(l,1),look:[-.6,0]});NN(-.38,-1.3,0,{...GCOLD,look:[.3,0]});IN(-.95,.05,.6,{...STERN,look:[.5,-.1+.8*u],hR:{b:[.05,lerp(.2,.75,u),.5],pole:[-1,-.3,0],dir:[.3,.5,1]}});shot([0,1.6,5.3-.25*l],[0,1.15,-.2],42)});
at(A_(30)-.05,(t,l)=>{KI();PAT(t,{u:1,p:[0,-.3,-.72]});YOU(.92,-.35,-.35,{...DRC,look:[-.9,0],head:[0,-.1,0],m:{w:.05,h:.013,c:-.4}});IN(-.92,-.35,.35,{...STERN,lid:.05,eye:1.2,look:[.4,-.5]});NN(-.38,-1.3,0,{...GCOLD,look:[.7*Math.sin(l*5),0]});shot([0,1.55,5.2-.2*l],[0,1.05,-.2],42);at_(shQ,[-1.5,-.95,.2],[0,.4,0],.9)});
at(A_(31)-.05,(t,l)=>{KI();PAT(t,{u:1,p:[.15,-.2,-.72]});const k=ss(.1,.5,l);IN(-.62,-.15,.55,{...STERN,lid:0,eye:1.2,pupil:.7,brow:[.8*k,.2],look:[.6,-.7],head:[.28,.15,0],m:{w:.06,h:.02+.02*k,c:-.4}});shot([-.08,1.5,4.1-.3*l],[-.08,1.08,-.1],42)});
at(A_(32)-.05,(t,l)=>{KI();PAT(t,{u:1});const k=ss(.25,.45,l);IN(-.05,1.0,0,{lid:0,eye:1.2,pupil:.7,brow:[.7,.4],look:[lerp(-.6,.9,k),lerp(-.7,0,k)],head:[lerp(.2,0,k),lerp(-.15,.3,k),0],m:{w:.06,h:.014,c:-.5},hL:hang(insQ,1)},0);CL(insQ,l*.5,1.65)});
at(A_(33)-.05,(t,l)=>{KI();PAT(t,{u:1});IN(-.05,1.0,0,{...OHNO(l,1),sweat:1,head:[0,0,.03*Math.sin(l*36)],hL:hang(insQ,1)},0);CL(insQ,l,1.45)});
at(A_(34)-.05,(t,l)=>{KI();PAT(t,{u:1});IN(-.05,1.0,0,{...OHNO(l,.7),sweat:1,m:{...talk(t,34,34,{w:.1}),c:-.5},hL:hang(insQ,1)},0);CL(insQ,l*.5,1.8)});
at(A_(35)-.05,(t,l)=>{KI();PAT(t,{u:1});YOU(.2,.9,0,{...KEEN,lid:.15,...TK(t,35,.7),hL:{b:[.34,.3,.3],pole:[1,-.4,0],dir:[.4,.5,.6]},hR:{b:[-.34,.3,.3],pole:[-1,-.4,0],dir:[-.4,.5,.6]}});CL(me,l*.5,1.95);if(t>w_(35,/cash/i)-.1)tag('CASH',t,w_(35,/cash/i)-.05,{y:255,fs:180,bg:'#2f8a4a'})});
at(A_(36)-.05,(t,l)=>{KI();PAT(t,{u:1,p:[.15,-.2,-.72]});IN(-.62,-.15,.35,{...DRC,...TK(t,36,-.6),sweat:.7,look:[.3,-.1],hR:{b:[.0,.3,.5],pole:[-1,-.4,0],dir:[.5,-.1,1],one:true}});shot([-.08,1.55,4.1-.25*l],[-.08,1.12,-.1],42);tag('MY BIKE',t,w_(36,/my/i)-.05,{y:255,fs:160})});
at(A_(37)-.05,(t,l)=>{KI();PAT(t,{u:1});YOU(.2,.9,0,{...HUH(l,.8),...TK(t,37,-.2),head:[0,-.1,.14]});CL(me,l*.5,1.75)});
at(A_(38)-.05,(t,l)=>{KI();PAT(t,{u:1});IN(-.05,1.0,0,{...SHY(l,1),...TK(t,38,.9),sweat:1,look:[t>w_(38,/tell/i)?-.8:.4,.2],head:[.08,-.15,.1],hL:hang(insQ,1)},0);CL(insQ,l*.5,1.6)});
at(A_(39)-.05,(t,l)=>{KI();PAT(t,{u:1});const f=t>FW[1]-.06;YOU(.2,.9,0,{...MAD(t,39),flush:f?1:.5,eye:1.36,lid:f?.05:.15,pitch:f?.14:.03,head:[-.1,0,.045*Math.sin(l*30)],hL:{b:[.36,.55,.2],pole:[1,-.4,0],dir:[.2,1,.2]},hR:{b:[-.36,.55,.2],pole:[-1,-.4,0],dir:[-.2,1,.2]}});CL(me,0,f?1.45:1.9);if(f)cam.position.x+=.016*Math.sin(t*61);if(t>w_(39,/too/i)-.1)tag('YUH TOO?!',t,w_(39,/too/i)-.05,{y:255,fs:140})});
at(A_(40)-.05,(t,l)=>{const u=1-ss(.25,1.0,l);KI();PAT(t,{u});YOU(.95,.0,-.55,{...DRC,look:[-.6,0]});NN(-.38,-1.3,0,{...GCOLD,look:[.3,0]});IN(-.95,.05,.6,{...FLAT,look:[.5,.4*u],hR:{b:[.05,lerp(.2,.75,u),.5],pole:[-1,-.3,0],dir:[.3,.5,1]}});shot([0,1.6,5.3-.25*l],[0,1.15,-.2],42)});
at(A_(41)-.05,(t,l)=>{KI();PAT(t);IN(-.05,1.0,0,{lid:.4,brow:[.6,.9],...TK(t,41,-.5),head:[.08,0,.08],hR:{b:[-.02,.34,.27],pole:[-1,-.5,0],dir:[1,.3,0]},hL:hang(insQ,1)},0);CL(insQ,l*.5,1.8)});
at(F,(t,l)=>{KI();PAT(t);const S_={lid:.75,brow:[.5,.8],look:[0,-.8],head:[.35,0,0],m:{w:.06,h:.013,c:-.6}};YOU(.9,.0,-.4,{...S_,hL:{b:[.05,.02,.24],pole:[1,-.3,0]},hR:{b:[-.05,.02,.24],pole:[-1,-.3,0]}});IN(-.92,.0,.4,S_);NN(-.4,-1.3,0,{...GCOLD,look:[0,-.5]});swpQ.forEach((g,i)=>at_(g,[-.3+i*.3,0,.55],[0,0,.15*(i-1)],1));shot([0,1.55,5.6-.15*l],[0,1.08,-.2],42);tag('CLAIM PAID',t,F+.1,{y:255,fs:125,bg:'#2f8a4a'})});
S.push([TOTAL,null]);
let snapped=1;const SNF={},takeSnaps=()=>{};
const fx={};
// ---- captions ----
const caps=[];{let cur=null;const flush=()=>{if(cur)caps.push(cur);cur=null};for(const w of WD){const tx=w.w.replace(/["]/g,'').toUpperCase().replace('FUCK','F**K').replace('BLUDCLAAT','BL**DCL**T').replace('SHIT','SH*T').replace(/(\d)S/,'$1s');const j=cur&&!/\*\*/.test(cur.x+tx)&&cur.p===w.p&&!/[.,?]$/.test(cur.x)&&(cur.x+' '+tx).length<=11&&(cur.e-cur.s<.34||w.e-w.s<.14);if(j){cur.x+=' '+tx;cur.e=w.e}else{flush();cur={x:tx,s:w.s,e:w.e,p:w.p}}}flush();caps.forEach((c,i)=>{const n=caps[i+1];c.x=c.x.replace(/([^.])[.,]$/,'$1');c.end=n?Math.min(n.s,c.e+.28):c.e+.3;const cut=S.find(q=>q[1]&&q[0]>c.e-.2&&q[0]<c.end);if(cut&&n)c.end=Math.max(cut[0],c.s+.12)})}
window.caps=caps;
const rr=(a,b,w,h,q)=>{x.beginPath();x.roundRect(a,b,w,h,q)};
function overlay(t){
 if(fx.dark>0){x.fillStyle=`rgba(7,10,38,${.72*fx.dark})`;x.fillRect(0,0,W,H)}
 const g=x.createRadialGradient(W/2,H*.46,H*.3,W/2,H*.5,H*.66);g.addColorStop(0,'rgba(10,12,24,0)');g.addColorStop(1,`rgba(10,12,24,${.42+(fx.vig||0)*.5})`);x.fillStyle=g;x.fillRect(0,0,W,H);
 for(const h of hud){x.save();x.translate(h.x,h.y);x.rotate(h.r);x.scale(h.k,h.k);x.font=`${h.fs}px Archivo`;const w=x.measureText(h.txt).width+72,hh=h.fs*1.55;if(h.tail){x.fillStyle=h.bg;x.beginPath();x.moveTo(h.tail*w*.18-34,hh/2-14);x.lineTo(h.tail*w*.18+34,hh/2-14);x.lineTo(h.tail*w*.30,hh/2+74);x.fill()}x.fillStyle='rgba(0,0,0,.35)';rr(-w/2+7,-hh/2+10,w,hh,24);x.fill();x.fillStyle=h.bg;rr(-w/2,-hh/2,w,hh,24);x.fill();x.lineWidth=7;x.strokeStyle='#fff';x.stroke();x.fillStyle=h.fg;x.textAlign='center';x.textBaseline='middle';x.fillText(h.txt,0,h.fs*.06);x.restore()}
 if(batt>0){const L=1-batt,X=W/2,Y=330;x.save();x.translate(X,Y);x.lineWidth=16;x.strokeStyle='#fff';x.fillStyle='#16202c';rr(-190,-80,380,160,26);x.fill();x.stroke();x.fillStyle='#fff';rr(200,-32,26,64,8);x.fill();x.fillStyle='#d8483e';rr(-172,-62,Math.max(8,344*(.22*L+.0)),124,12);x.fill();x.fillStyle='#fff';x.font='84px Archivo';x.textAlign='center';x.textBaseline='middle';x.fillText(Math.round(12*L)+'%',0,6);x.restore()}
 const c=caps.find(c=>t>=c.s-.02&&t<c.end);if(c&&!fx.capOff){const FK=/\*\*/.test(c.x),k=FK?1+.55*Math.exp(-Math.max(0,t-c.s)*13):.86+.14*back(0,.12,t-c.s+.02);x.save();x.translate(W/2,H*(fx.capY||.685));x.rotate(FK?-.05+.035*Math.sin(t*70)*Math.exp(-Math.max(0,t-c.s)*6):-.02);let fs=(FK?196:124)*(fx.capS||1);x.font=`${fs}px Archivo`;const w=x.measureText(c.x).width;if(w>W*.86)fs*=W*.86/w;const kk=Math.min(k,Math.max(1,W*.9/Math.min(w,W*.86)));x.scale(FK?kk:k,FK?kk:k);x.font=`${fs}px Archivo`;x.textAlign='center';x.textBaseline='middle';x.lineJoin='round';if(FK){x.lineWidth=fs*.42;x.strokeStyle='#fff';x.strokeText(c.x,0,0)}x.lineWidth=fs*.3;x.strokeStyle='#0b0d14';x.strokeText(c.x,0,fs*.055);x.strokeText(c.x,0,0);x.fillStyle=FK?'#ff3324':'#fff';x.fillText(c.x,0,0);x.restore()}}
window.shotStarts=S.map(s=>s[0]);
window.frame=(n,q=.95,type='image/jpeg')=>{if(!snapped){snapped=1;takeSnaps()}const t=n/FPS+1e-4;T0=t;hud.length=0;[keys,phone,whisk,fork,mop,cup2.leaf,win,...PH,...PS,...eggs,sofa,vn,slice,mHis,mHers,santa,baby].forEach(o=>o.rotation.set(0,0,0));lng.position.z=0;sofa.scale.setScalar(1);bk.fr.visible=true;vn.gl.position.y=1.48;box0.scale.setScalar(1);[hod,mir,tx,pB,pD,cp,pst,cab].forEach(o=>o.rotation.set(0,0,0));cab.position.set(0,0,0);pB.pt.visible=true;cup2.dk.visible=true;batt=0;fx.vig=0;fx.capY=0;fx.capS=1;fx.capOff=false;fx.dark=0;G.clock.scale.setScalar(1);sc.background=BG;badge.rotation.set(0,0,0);
 [...CAST,...N].forEach(g=>g.reset());BKS.forEach(b=>b.rz());u.mk.visible=dad.mk.visible=false;BN.forEach(b=>b.rest());PROPS.forEach(o=>{o.visible=false;o.scale.setScalar(1)});flat.forEach((f,i)=>{f.visible=true;f.position.x=[0,1.3,-2.3][i]});rack.visible=true;Object.values(RK).forEach(g=>g.visible=true);G.s1.visible=true;table.rotation.y=0;G.clock.visible=false;G.mach.visible=true;G.room.visible=true;sc.background=BG;lamps.forEach(l=>l.on(false));folk.forEach(f=>f.rotation.set(0,0,0));phone.rotation.set(0,0,0);piano.rotation.set(0,0,0);G.leaf.rotation.y=0;sun.castShadow=true;sun.color.set('#fff1dc');hemi.intensity=1.75;sun.intensity=2.3;
 if(SK>=0){SNF[SK]();r.render(sc,cam);return}let i=S.length-2;while(i>0&&t<S[i][0])i--;S[i][1](t,t-S[i][0],(t-S[i][0])/(S[i+1][0]-S[i][0]));{const q=FW.map(f=>t-f+.03).find(d=>d>=0&&d<.6);if(q!=null){const e=Math.exp(-q*7);cam.fov*=1-.13*e;cam.updateProjectionMatrix();cam.position.x+=.022*e*Math.sin(t*90);cam.position.y+=.022*e*Math.sin(t*113)}}G.front.visible=cam.position.z<6.4;r.render(sc,cam);x.drawImage(r.domElement,0,0);if(!window.NOHUD)overlay(t);return type?c2.toDataURL(type,q):0};
document.fonts.load('80px Archivo').then(()=>{window.ready=1});

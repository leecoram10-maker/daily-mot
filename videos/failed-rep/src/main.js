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
// ---- things for a man who will not ask
const gas=[...Array(9)].map((_,i)=>{const g=prop();const m=mesh(new T.IcosahedronGeometry(.13,1),new T.MeshLambertMaterial({color:['#9ccc3c','#b6dc5a','#84b52c'][i%3],transparent:true,opacity:.72,flatShading:true}));m.castShadow=false;g.add(m);return g});
const clip=[1,-1].map(()=>{const g=prop();g.add(cyl(.05,.05,.05,'#2fa85a',[0,0,0],[0,0,PI/2],10),box(.03,.14,.03,'#2fa85a',[0,.09,0]),box(.05,.03,.05,'#16202c',[0,.16,0]));return g});
const clipsOn=()=>clip.forEach((g,i)=>{g.visible=true;const s=i?-1:1;g.position.copy(V(s*1.0,0,0).applyQuaternion(B0.bar.quaternion).add(B0.bar.position));g.quaternion.copy(B0.bar.quaternion)});
const exit=prop();{exit.add(box(2.6,2.7,.08,'#2f6fd0',[0,1.35,0]),box(.05,2.7,.1,'#1c4a94',[0,1.35,.01]));for(const s of[1,-1])exit.add(box(.7,.85,.02,'#16202c',[s*.6,1.95,.05]),box(.05,.5,.07,'#cfd5db',[s*.17,1.2,.08]));const c=sign(.62,.26,'CLOSED','#d8483e','#fff');c.position.set(0,1.78,.09);exit.add(c)}
const sh_=mesh(new T.TorusGeometry(.085,.021,6,14,PI),'#cfd5db',[0,.17,0]);{const g=new T.Group();g.position.set(0,1.2,.16);g.add(box(.27,.22,.09,'#f0b429',[0,-.03,0]),cyl(.028,.028,.1,'#16202c',[0,-.01,0],[PI/2,0,0]),box(.02,.07,.1,'#16202c',[0,-.05,0]),sh_);exit.add(g)}
const clnr=new Guy(sc,{shirt:'#3a6fd8',shorts:'#27406b',pants:'#27406b',hair:'#8b8f98',brow:'#6b6f78',style:'short',skin:'#d99a6c',nose:'#c07f52',sh:.2,shoes:'#111318'});
const hoov=prop();hoov.add(box(.34,.1,.24,'#d8483e',[0,.06,0]),box(.2,.34,.16,'#d8483e',[-.0,.3,.1],[.35,0,0]),cyl(.018,.018,.72,'#33383f',[0,.72,.32],[.55,0,0]));
const pt=new Guy(sc,{shirt:'#16202c',shorts:'#33383f',hair:'#2a1a12',style:'short',skin:'#c98d5e',nose:'#ad7446',sh:.25,r:1.15,logo:'#f0b429',shoes:'#f0b429'});
const board=prop();board.add(box(.24,.32,.02,'#6b3a1e'),box(.2,.27,.012,'#fff',[0,-.01,.012]),box(.09,.04,.03,'#cfd5db',[0,.15,.01]));
const mum=new Guy(sc,{shirt:'#c96a8e',shorts:'#4a4f7a',pants:'#4a4f7a',long:true,hair:'#8b8f98',brow:'#7a4526',style:'long',skin:'#f0be98',nose:'#dd9c76',sh:.18,torso:.52,leg:.4,shin:.4,shoes:'#6b3a1e'});
for(const q of[1,-1])mum.head.add(ico(.022,'#f0b429',[q*.185,-.06,.02]));const bag=prop();bag.add(box(.26,.2,.1,'#6b3a1e',[0,0,0]),mesh(new T.TorusGeometry(.08,.012,5,10,PI),'#4a2618',[0,.1,0]),box(.05,.04,.11,'#f0b429',[0,.04,0]));
const old=new Guy(sc,{shirt:'#8b7f6a',shorts:'#4b4a44',hair:'#e6e6ea',brow:'#e6e6ea',style:'none',beard:'#e6e6ea',skin:'#e6c3a6',nose:'#d3a283',sh:.17,r:.85});
const lb=prop();for(let i=0;i<7;i++){const k=i-3,c=mesh(new T.CylinderGeometry(.045,.02,.8-.06*Math.abs(k),5),i%2?'#e6e6ea':'#d2d2d9',[k*.035,-.015*Math.abs(k),.38-.03*Math.abs(k)],[-PI/2,0,0]);lb.add(c);}
const lbset=x=>{lb.position.set(x,old.headC.y+.05,old.headC.z+.17);lb.rotation.set(.06-.12*clamp(env(T0)*1.3)*(T0>A_(46)-.2||T0<A_(44)-.13?1:0),0,0)};
const webs=[0,1].map(()=>{const g=prop();const m=pic(.62,.5,500,(x,W,H)=>{x.strokeStyle='rgba(255,255,255,.95)';x.lineWidth=4;const c=[W*.5,H*.04],R=[];for(let i=0;i<8;i++){const a=PI*(.04+.92*i/7);R.push([Math.cos(a)*W*.48,Math.sin(a)*H*.92])}R.forEach(p=>{x.beginPath();x.moveTo(...c);x.lineTo(c[0]+p[0],c[1]+p[1]);x.stroke()});for(const k of[.25,.45,.65,.85]){x.beginPath();R.forEach((p,i)=>{const q=[c[0]+p[0]*k,c[1]+p[1]*k];if(!i)x.moveTo(...q);else{const o=R[i-1];x.quadraticCurveTo(c[0]+(o[0]+p[0])/2*k*.88,c[1]+(o[1]+p[1])/2*k*.88,...q)}});x.stroke()}});m.material.transparent=true;m.material.side=2;m.material.depthWrite=false;m.position.y=-.24;g.add(m);return g});
const skel=new Guy(sc,{shirt:'#efeadb',shorts:'#d9d2bd',hair:'#efeadb',style:'none',skin:'#efeadb',nose:'#3a3630',sh:.13,r:.55,torso:.54,shoes:'#d8483e'});for(let i=0;i<5;i++)skel.torso.add(box(.2,.022,.03,'#4a463c',[0,.16+i*.075,.06]));
const bird=prop();bird.add(ico(.055,'#f0b429',[0,0,0],[1,.95,1.15]),ico(.04,'#f0b429',[0,.055,.03]),mesh(new T.ConeGeometry(.014,.04,4),'#e5732d',[0,.052,.08],[PI/2,0,0]),ico(.009,glow('#111'),[.02,.066,.06]),ico(.009,glow('#111'),[-.02,.066,.06]));
const plq=prop();{plq.add(box(.05,.72,.05,'#cfd5db',[0,.36,-.06]),box(.4,.04,.3,'#33383f',[0,.02,-.06]),box(1.02,.6,.05,'#6b3a1e',[0,.82,-.03]));const s=sign(.9,.48,'STILL ON\nHIS LAST SET','#f0b429','#3b2413');s.position.set(0,.82,.02);plq.add(s)}
// his beard, by the day
const bd=new T.Group();me.head.add(bd);{const m=mat('#3b261c',{side:2});bd.add(mesh(new T.LatheGeometry([[.03,-.17],[.1,-.13],[.14,-.06],[.158,.02],[.17,.075]].map(a=>new T.Vector2(...a)),10,-1.95,3.9),m,[0,-.012,0],[0,0,0],[1.05,1,1.03]));for(let i=0;i<5;i++)bd.add(mesh(new T.ConeGeometry(.05,.16,5),m,[(i-2)*.05,-.17-.02*(2-Math.abs(i-2)),.09],[PI,0,0]))}
for(const c of[['#c9632e',N[1]],['#1d1a1a',N[0]]]){const m=mat(c[0],{side:2}),g=new T.Group();g.name='late';g.add(mesh(new T.LatheGeometry([[.03,-.17],[.1,-.13],[.14,-.06],[.158,.02],[.17,.075]].map(a=>new T.Vector2(...a)),10,-1.95,3.9),m,[0,-.012,0],[0,0,0],[1.05,1,1.03]));c[1].head.add(g);c[1].late=g}
CAST.push(clnr,pt,mum,old,skel);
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


const spot=(g,X,Z)=>[X,g.o.leg+g.o.shin+.045,Z];
const KEENT=(t,p,o={})=>({...KEEN,eye:1.25,brow:[1,0],m:{...talk(t,p,p,{w:.13,c:1}),c:1},...o});
const HURT=(l,k=1)=>({eye:1+.3*k,pupil:lerp(1,.5,k),brow:[.9*k,.95*k],lid:0,m:{w:.13,h:.035+.01*Math.sin(l*40),c:-1,t:1},sweat:k,flush:.35*k});
const CROSS={hL:{b:[-.17,.4,.33],pole:[1,-.6,.1]},hR:{b:[.19,.46,.31],pole:[-1,-.6,.1]}};
const LG=[0,1,-.2];
// the gym behind them. nb: she is on the next bench
const put_=(i,x,z=0)=>{const b=BN[i];b.x=x;b.z=z;b.g.position.set(x,0,z);b.rest()};
const gymBg=(t,o={})=>{[0,-2.5,2.2,-5,5].forEach((x,i)=>put_(i,x));hide(1);BN[2].x=o.her||2.2;BN[2].g.position.x=BN[2].x;BN[2].rest();if(!o.her)hide(2);flat.forEach(f=>f.visible=false);lifter(0,BN[3],t,3,2.7);walk(N[2],-4.7,-3.55,PI,t*9);if(!o.noLad)walk(lad,4.7,-3.55,PI,t*8.2+1)};
const herLift=(t,o={})=>{const u=.5+.5*Math.sin(t*3.4);lie(her,BN[2],t,{bar:lerp(.88,1.12,u),g:{...FLAT,lid:.2,m:{w:.05,h:.013,c:.4},...o}})};
const me_=(t,y,o={},b={})=>lie(me,B0,t,{bar:y,...b,g:{cap:true,...o}});
// the spotter, hauling. u: 0 bar on chest, 1 locked out
const BY=u=>lerp(.86,1.19,u);
const haul=(t,y,o={},bz=-.3)=>{const u=clamp((y-.86)/.33);him.set({pos:[0,lerp(.86,.975,u),lerp(-1.2,-1.0,u)],pitch:lerp(.98,.42,u),yaw:0,t,hL:{w:[.21,y+.045,bz-.03],dir:[0,-1,.35],face:[0,0,1],pole:[1,.4,-.4]},hR:{w:[-.21,y+.045,bz-.03],dir:[0,-1,.35],face:[0,0,1],pole:[-1,.4,-.4]},fL:{w:[.2,0,-1.12]},fR:{w:[-.2,0,-1.12]},head:[lerp(-.55,-.2,u),0,0],...KEEN,...o})};
const rep=(l,sp=5,ph=0)=>.5-.5*Math.cos(l*sp+ph);
const YELL=(t,k=0)=>({lid:0,eye:1.25,pupil:.6,brow:[.3,-.6],flush:k,sweat:k,m:{w:.13,h:[10,14,16,42].some(p=>t>=P[p].s-.04&&t<P[p].e+.12)?.065+.075*clamp(env(t)*1.3):.03,c:.4,t:1}});
const REST={hL:{w:[.24,.66,-.74],pole:[1,.1,.1]},hR:{w:[-.24,.66,-.74],pole:[-1,.1,.1]}};
const boxed=(t,l,hl)=>{};
const cheer=(g,X,Z,yaw,ph,o={})=>{const j=Math.abs(Math.sin(T0*8+ph));stand(g,X,Z,yaw,{dy:.13*j,lid:0,eye:1.15,brow:[1,0],m:{w:.12,h:.05+.03*j,c:.8,t:1},hL:{b:[.3,g.o.torso+.42+.05*j,.12],pole:[1,0,0],dir:[0,1,0]},hR:{b:[-.3,g.o.torso+.42-.05*j,.12],pole:[-1,0,0],dir:[0,1,0]},...o})};


// ---- stuck. b: how hard he is trying
const FL=(l,b)=>({fL:{w:[.32+.08*b*Math.sin(l*19),.2*b*Math.max(0,Math.sin(l*19)),.78],pole:[.5,1,.3]},fR:{w:[-.32-.08*b*Math.cos(l*17),.2*b*Math.max(0,Math.cos(l*19)),.78],pole:[-.5,1,.3]}});
const STUCK=(t,l,b=0,o={},c={})=>{me_(t,.865+.012*b*Math.sin(l*24),{lid:.25,look:[0,.4],brow:[.1,.5],m:{w:.07,h:.013,c:-.6},head:[.75,.04*b*Math.sin(l*21),0],...(b?{...HURT(l,.4+.6*b),flush:.8*b,lid:.05}:{}),...FL(l,b),...o},{tilt:.04*b*Math.sin(l*13),...c})};
const GRIN={lid:0,eye:1.2,pupil:.6,brow:[.9,.4],m:{w:.13,h:.026,c:.6,t:1},sweat:.8,flush:.6};
const CLOSED={lid:.97,brow:[.4,-.1],m:{w:.06,h:.013,c:.4}};
const FRONT=(l,k=0)=>shot([1.0,1.5,lerp(2.85,2.65,l)],[0,.93,-.35],42);
const FACE=(l,x=.3,z=1.0,o)=>shot([x,1.42,lerp(z,z-.12,l)],[0,.86,-.47],42,o);
const TOP=(l,h=2.55)=>shot([0,h-.08*l,-.05],[0,.6,-.28],44,{up:[0,0,-1]});
const curl=(g,X,Z,yaw,ph,k,o={})=>{const a=i=>1.35+.95*Math.sin(ph+i*PI);const e=(s,a)=>({b:[s*(g.o.sh+.06),g.o.torso-.055-g.o.arm-g.o.fore*.97*Math.cos(a),g.o.fore*.97*Math.sin(a)],pole:[0,-.2,-1]});g.set({pos:spot(g,X,Z),yaw,t:T0,hL:e(1,a(0)),hR:e(-1,a(1)),...o});for(const i of[0,1])hold(k,g,i,[Math.cos(yaw),0,-Math.sin(yaw)])};
const day=(n,t,t0)=>tag('DAY '+n,t,t0,{y:380,fs:150,r:-.05,bg:'#16202c',fg:'#f0b429'});
const spores=(t,q)=>gas.forEach((g,i)=>{if(q<0)return;const a=i*2.4,u=clamp(q/1.1);g.visible=true;g.position.set(.12*Math.cos(a)+.55*u*Math.cos(a),.52+.12*(i%3)+.35*u*(i%2?1:.4),.55+.25*Math.sin(a)+.5*u);g.scale.setScalar((.35+.75*back(0,.5,q))*(1-.75*ss(.6,1.3,q)))});
// ---- one more
at(0,(t,l)=>{gymBg(t);light(LG);const w=w_(1,/four/i);me_(t,BY(rep(l,6.2,2.6)),{...SMUG,lid:.1,head:[.4,0,0],m:{w:.09,h:.02,c:.3,t:1}});shot([1.05,1.5,lerp(3.4,2.85,l/2)],[0,.98,-.4],42)});
at(A_(1)-.12,(t,l)=>{gymBg(t);light(LG);me_(t,BY(1-.2*Math.sin(PI*ss(0,.6,l))),{...SMUG,lid:.2,brow:[.5,-.3],head:[.55,0,0]});shot([-.55,1.45,lerp(1.6,1.4,l)],[0,1.0,-.45],44);tag('REP 4',t,A_(1),{y:1590,fs:115,bg:'#2fa85a'})});
at(A_(2)-.12,(t,l)=>{gymBg(t);light(LG);const L=ss(A_(3)-.05,E(3)+.1,t);me_(t,lerp(1.19,.865,L),{...SMUG,lid:lerp(.1,.5,L),brow:[.6,-.3],head:[.6,0,0],m:{w:.1,h:.014,c:1}});shot(lerp3([.35,1.45,1.25],[.95,1.5,2.7],ss(.2,1.3,l)),lerp3([0,.95,-.45],[0,.95,-.35],ss(.2,1.3,l)),42);tag('REP 5',t,A_(2),{y:1590,fs:115,bg:'#2fa85a'})});
const mv=w_(4,/fuck/i);
at(A_(4)-.13,(t,l)=>{gymBg(t);light(LG);const k=ss(mv-.1,mv+.12,t),e=t<mv?ss(0,.3,l):1;STUCK(t,l,.35*e+.65*k,{eye:lerp(1.05,1.45,k),pupil:lerp(.8,.4,k),lid:0,look:[0,.2]});shot(lerp3([.32,1.45,1.35],[.12,1.35,.62],k),[0,.87,-.47],42,{shake:.01*k});tag('REP 5?',t,w_(4,/move/i),{y:1590,fs:115})});
at(A_(5)-.13,(t,l)=>{gymBg(t);light(LG);STUCK(t,l,t<A_(6)-.05?1:0,t<A_(6)-.05?{}:{lid:.1,look:[.6*Math.sin(l*7),.2]});FRONT(l)});
at(A_(7)-.13,(t,l)=>{gymBg(t);light(LG);STUCK(t,l*1.3,1,{flush:lerp(.5,1,l),flushC:'#a01468',...FL(l*1.4,1.6),lid:.95,m:{w:.14,h:.06,c:-1,t:1}});FACE(l,-.3,.95,{shake:.012})});
const ft=w_(8,/fart/i);
at(A_(8)-.3,(t,l)=>{gymBg(t);light([0,1,.4]);const q=t-ft;STUCK(t,l,q<0?.6:0,q<0?{}:{lid:0,eye:1.35,pupil:.45,brow:[1,.2],look:[0,0],m:{w:.045,h:.014,c:-.3}});spores(t,q);curl(him,.95,-1.7,-.35,l*4,'22',{...KEEN,...(q>.35?{brow:[-.2,-.5],lid:.25,m:{w:.06,h:.013,c:-1},look:[-.8,-.3],head:[.1,-.35,0]}:{lid:.2,eye:1,brow:[0,0],m:{w:.06,h:.013,c:.2}})});shot([-.75,1.15,lerp(3.2,3.0,l)],[.12,.88,-.4],42,{shake:q>0&&q<.4?.012:0})});
// ---- just ask
at(A_(9)-.13,(t,l)=>{gymBg(t);light(LG);STUCK(t,l,0,{look:[.9,.5],head:[.75,.35,0],lid:0,eye:1.1});curl(him,.98,-.45,-.5,l*5,'22',{lid:.2,brow:[0,0],m:{w:.07,h:.013,c:.2}});const k=back(.25,.5,l);tag('2 FEET AWAY',t,A_(9)+.35,{y:1590,fs:88,bg:'#16202c',fg:'#f0b429'});shot([-.55,1.6,lerp(3.4,3.2,l)],[.38,1.08,-.4],44)});
at(A_(10)-.13,(t,l)=>{gymBg(t);light(LG);const o=ss(.35,.6,l)-ss(.95,1.15,l);STUCK(t,l,0,{lid:0,eye:1.2,pupil:.7,look:[.9,.2],brow:[.9,.6],head:[.75,.4,0],m:{w:lerp(.06,.08,o),h:lerp(.013,.05,o),c:-.2},sweat:.5});FACE(l,.42,1.05)});
at(A_(11)-.13,(t,l)=>{gymBg(t);light(LG);const k=ss(.1,.5,l);STUCK(t,l,0,{lid:.3*k,look:[0,0],brow:[-.2,-.85*k],head:[.8,0,0],m:{w:.07,h:.014,c:-.9}});shot([.0,1.45,lerp(.75,.42,ss(0,1,l))],[0,.88,-.48],42);fx.vig=.7*k});
at(A_(12)-.13,(t,l)=>{gymBg(t);light(LG);const e=w_(12,/close/i),k=ss(e,e+.35,t);STUCK(t,l,0,{...CLOSED,lid:lerp(.0,.97,k),brow:[lerp(.8,.4,k),lerp(.5,-.1,k)],look:[.4*(1-k),0],m:{w:.06,h:.013,c:lerp(-.5,.4,k)}});FACE(l,-.25,.85)});
at(A_(13)-.13,(t,l)=>{gymBg(t);light(LG);const w=.5+.5*Math.sin(l*6);STUCK(t,l,0,{...CLOSED,m:{w:.03,h:.02+.012*w,c:0},head:[.75,0,.08*Math.sin(l*3)],fL:{w:[.32,.0,.78],pitch:-.35*Math.max(0,Math.sin(l*9)),pole:[.5,1,.3]}});stand(him,.26,-1.3,-.15,{...st(him),lid:.1,eye:1.1,look:[-.4,-.7],brow:[.7,.3],head:[.3,0,.12],m:{w:.06,h:.013,c:-.3}});tag('LONG PAUSE',t,w_(13,/long/i),{y:1590,fs:100,bg:'#2fa85a'});FRONT(l)});
// ---- slow reps
const over=(t,l,o={})=>{him.set({pos:[.1,.955,-1.22],pitch:.62,yaw:0,t,lid:.05,eye:1.1,look:[0,-.4],brow:[.8,.4],head:[.1,0,.08],hL:{b:[.24,.05,.3],pole:[1,.1,-.2]},hR:{b:[-.24,.05,.3],pole:[-1,.1,-.2]},m:{w:.07,h:.013,c:-.3},...o})};
at(A_(14)-.13,(t,l)=>{gymBg(t);light(LG,[.6,3.4,3.2]);STUCK(t,l,0,CLOSED);over(t,l,{m:talk(t,14,14,{c:.1,w:.08})});const h=him.headC;shot([.05,h.y-.18,h.z+lerp(1.5,1.35,l)],[.05,h.y-.12,h.z],42);fx.capY=.78});
at(A_(15)-.13,(t,l)=>{gymBg(t);light(LG);const e=ss(0,.2,l);STUCK(t,l,.12,{...GRIN,lid:lerp(.97,0,e),m:{...talk(t,15,16,{w:.12,c:.6}),t:1},head:[.75,0,.04*Math.sin(l*30)]});FACE(l,.18,.8);fx.capY=.72});
at(A_(17)-.13,(t,l)=>{gymBg(t);light([0,1,.4]);const r=t>A_(18)-.1,k=back(A_(18)-.1,A_(18)+.12,t)*(r?1:0);stand(him,0,.3,0,{lid:.25,brow:[.2,-.3],look:[0,-.3],m:r?talk(t,18,18,{c:-.4,w:.08}):{w:.09,h:.013,c:-.7},head:[.05+.16*Math.abs(Math.sin(l*7))*(r?0:1),0,0],hL:hang(him,1),hR:r?{b:[lerp(-.38,.06,k),lerp(.2,.42,k),.3],pole:[-1,-.4,0],dir:[1,.3,0]}:hang(him,-1)});const y=him.headC.y;shot([0,y-.1,lerp(2.45,2.15,l)],[0,y-.18,.3],40);fx.capY=.76});
at(A_(19)-.13,(t,l)=>{gymBg(t);light(LG);const u=clamp(l/1.1);STUCK(t,l,0,{lid:0,eye:1.3,pupil:.5,look:[lerp(.3,1,u),.6],head:[.75,.45*u,0],brow:[1,.9],m:{w:.06,h:.02,c:-1},sweat:.5});walk(him,lerp(.55,1.15,u),lerp(-1.35,-3.4,u),2.85,l*9,{});shot([-.75,1.55,lerp(2.5,2.3,l)],[.22,1.02,-.6],44)});
// ---- the clips
at(A_(20)-.13,(t,l)=>{gymBg(t);light(LG);const s=Math.sin(l*9);STUCK(t,l,.6,{},{tilt:.3*s,bz:-.3});me.p.x;clipsOn();shot([0,1.55,lerp(3.3,3.1,l)],[0,.95,-.3],44,{roll:-.05*s})});
at(A_(21)-.13,(t,l)=>{gymBg(t);light([-.6,1,0]);const h=w_(21,/clips/i),k=ss(h-.2,h,t);clip[1].visible=true;clip[1].position.set(lerp(-1.4,-1.0,k),1.105,-.65);B0.bar.position.x=.015*Math.sin(l*50)*(t>h?Math.exp(-(t-h)*9):0);
 me.set({pos:[-1.52,.9,-.4],yaw:1.3,pitch:.14,t,cap:true,...SMUG,brow:[.9,-.3],look:[-.2,0],head:[0,-.75,0],hR:{w:[lerp(-1.48,-1.08,k),1.1,-.58],dir:[.6,.6,-.3],pole:[0,-1,.4]},hL:{w:[-.86,1.2,-.42],dir:[0,1,-.3],pole:[0,-1,.4]}});if(t>h)bang([-1.0,1.2,-.35],t-h,.7);tag('EARLIER',t,A_(21)-.1,{y:1590,fs:110,bg:'#16202c'});shot([-.75,1.5,2.7],[-1.12,1.15,-.6],42)});
at(A_(22)-.13,(t,l)=>{gymBg(t);light(LG);const d=w_(22,/fuck/i),k=ss(d-.12,d+.06,t);clipsOn();STUCK(t,l,0,{lid:lerp(.4,.55,k),look:[lerp(-.9,0,k),0],brow:[-.1,-.2],head:[.78,lerp(-.4,0,k),0],m:{w:.08,h:.013,c:-1}});shot(lerp3([.0,1.42,1.05],[0,1.42,.5],k),[0,.88,-.47],42,{shake:t>d?.012*Math.exp(-(t-d)*5):0});tag('IDIOT',t,w_(22,/you/i),{y:1590,fs:125})});
// ---- an hour
at(A_(23)-.13,(t,l)=>{gymBg(t);light(LG);clipsOn();STUCK(t,l*3,.0,{lid:.4+.3*Math.sin(l*8),look:[.7*Math.sin(l*9),.3]});G.clock.visible=true;G.clock.position.set(0,1.85,-1.5);G.clock.scale.setScalar(1.15);const mn=ss(.1,1.15,l)*60;G.mh.rotation.z=-mn/60*2*PI;G.hh.rotation.z=-(5/12+mn/720)*2*PI;walk(her,lerp(-1.6,1.6,(l*1.4)%1),-2.4,PI/2,l*20);shot([.3,1.5,lerp(3.6,3.4,l)],[0,1.08,-.6],42)});
at(A_(24)-.13,(t,l)=>{gymBg(t,{noLad:1});light(LG);clipsOn();STUCK(t,l,.0,{...GRIN,look:[-.9,.4],head:[.75,-.4,0],lid:.1});const n=Math.sin(l*8);lad.set({pos:[-.86,.9,-.35],yaw:.75,pitch:.18,t,pods:true,lid:.05,eye:1.1,brow:[.7,.1],look:[.2,-.5],m:talk(t,24,24,{c:.2,w:.08}),head:[.12,.1,.05*n],hL:{b:[.18,.36+.03*n,.42],one:true,dir:[.3,-.3,.9],pole:[1,-.5,0]},hR:hang(lad,-1)});shot([.55,1.6,lerp(3.3,3.05,l/2)],[-.32,1.1,-.35],42)});
at(A_(25)-.13,(t,l)=>{gymBg(t);light(LG);clipsOn();const o=w_(25,/one/i),k=back(o-.1,o+.15,t)*(t>o-.1);STUCK(t,l,.05,{...GRIN,look:[-.5,.1],m:{...talk(t,25,25,{w:.11,c:.7}),t:1},hR:{w:[-.34,lerp(.86,1.12,k),lerp(-.28,-.12,k)],one:k>.3,dir:[0,1,.15],pole:[-1,-.2,-.4]}});FACE(l,.0,1.25);fx.capY=.74});
// ---- closed
at(A_(26)-.13,(t,l)=>{gymBg(t,{noLad:1});N.forEach(n=>n.reset());hide(3,4);clipsOn();light(LG);const f=w_(26,/off/i)-.05;fx.dark=t>f?1:(l>.3&&l<.36||l>.5&&l<.56?.6:0);STUCK(t,l,0,{lid:0,eye:1.3,pupil:.55,look:[t>f?0:.5,1],brow:[1,.6],m:{w:.05,h:.02,c:-.4}});shot([.9,1.75,lerp(3.0,3.2,l)],[0,.95,-.4],42)});
const lk=w_(27,/locks/i);
at(A_(27)-.13,(t,l)=>{gymBg(t,{noLad:1});N.forEach(n=>n.reset());hide(0,1,2,3,4);light([0,1.3,.4]);fx.dark=.75;exit.visible=true;fx.capY=.82;exit.position.set(0,0,-.2);const k=back(lk-.12,lk+.06,t)*(t>lk-.12);sh_.position.y=lerp(.17,.085,k);shot([.1,1.4,lerp(2.1,t>lk-.15?1.35:1.75,ss(0,.8,l))],[0,1.36,-.2],42,{shake:t>lk?.02*Math.exp(-(t-lk)*8):0})});
// ---- day two
at(A_(28)-.13,(t,l)=>{gymBg(t,{noLad:1});light(LG);clipsOn();fx.dark=.75*(1-ss(0,.45,l));STUCK(t,l,0,{lid:.45,look:[0,.2],brow:[0,.6]});TOP(l);day(2,t,A_(28)-.02)});
at(A_(29)-.13,(t,l)=>{gymBg(t);light(LG);clipsOn();const s=Math.sin(l*6.5),up=.22;STUCK(t,l,0,{lid:.35,look:[.4*s,-.6],brow:[.2,.3],head:[.85,0,0],fL:{w:[.32,up,.95],pole:[.5,1,.3]},fR:{w:[-.32,up,.95],pole:[-.5,1,.3]}});const X=.62+.0*s;hoov.visible=true;hoov.position.set(.05+.34*s,0,.72);hoov.rotation.y=PI/2;stand(clnr,.86,.62,-1.45,{lid:.4,brow:[-.1,-.1],look:[-.1,-.5],m:{w:.03,h:.02,c:0},head:[.15,.05*s,.05*s],pitch:.12,hL:{w:[.6+.3*s,.98,.76],pole:[0,-1,1]},hR:{w:[.64+.3*s,.9,.6],pole:[0,-1,-1]}});shot([-.2,1.6,lerp(4.4,4.2,l)],[.36,.92,.1],42)});
// ---- day four
const CLASS=(t)=>{[[lad,-.52,1.55,2.9],[her,.92,1.5,-2.8]].forEach(([g,X,Z,y],i)=>stand(g,X,Z,y,{...st(g),lid:.1,head:[.12+.08*Math.sin(t*5+i),0,0]}))};
at(A_(30)-.13,(t,l)=>{gymBg(t,{noLad:1});light(LG);clipsOn();STUCK(t,l,0,{lid:.5,look:[.3,.3],brow:[.1,.7]});shot([-.8,1.5,lerp(2.0,1.85,l)],[0,.9,-.4],42);day(4,t,A_(30)-.02)});
const PTP=(t,l,p,o={})=>{pt.set({pos:[.72,.96,-.72],yaw:-.12,pitch:.05,t,...KEEN,brow:[.8,-.1],m:{...talk(t,p,p,{w:.11,c:.7}),c:.7},look:[-.1,-.1],hR:{b:[-.42,.42+.03*Math.sin(l*9),.36],one:true,dir:[-.7,-.25,.7],pole:[-1,-.3,0]},hL:{b:[.18,.3,.3],pole:[1,-.4,0]},...o});board.visible=true;board.position.copy(pt.wrist[0]).add(V(-.05,.05,.03));board.rotation.set(-.5,-.1,0)};
at(A_(31)-.13,(t,l)=>{gymBg(t,{noLad:1});light([0,1,.2]);clipsOn();STUCK(t,l,0,{lid:.35,look:[.6,.5],brow:[0,.6],head:[.75,.2,0]});PTP(t,l,99&&31,{pos:[.46,.96,-.8],m:{w:.1,h:.02+.04*Math.abs(Math.sin(l*11)),c:.6,t:1}});CLASS(t);shot([lerp(.2,.05,l/2.6),1.95,lerp(5.0,4.5,l/2.6)],[.14,1.05,-.1],44)});
at(A_(32)-.13,(t,l)=>{gymBg(t);light(LG);clipsOn();STUCK(t,l,.1,{lid:.2,look:[.9,.3],brow:[-.1,-.2],head:[.75,.25,0],m:{w:.07,h:.013,c:-.9}});PTP(t,l,t<A_(33)-.05?32:33);const k=ss(A_(33)-.1,A_(33)+.25,t);shot(lerp3([-.35,1.6,2.6],[.25,1.6,1.7],k),lerp3([.25,1.2,-.5],[.62,1.5,-.6],k),42);tag('TENSION: 96 HRS',t,w_(33,/tension/i),{y:1590,fs:86,bg:'#2fa85a'})});
// ---- day nine
at(A_(34)-.13,(t,l)=>{gymBg(t);light(LG);clipsOn();STUCK(t,l,0,{lid:.55,look:[0,.2],brow:[0,.5]});TOP(l,2.4);day(9,t,A_(34)-.02)});
at(A_(35)-.13,(t,l)=>{gymBg(t);light(LG);clipsOn();const b=w_(35,/beard/i),k=back(b,b+.25,t)*(t>b);STUCK(t,l,0,{lid:.35,look:[0,-.7*k],brow:[lerp(.1,.8,k),.3],head:[.9,0,0]});if(k>0){bird.visible=true;const q=V(.09,-.2,.2).applyQuaternion(me.head.quaternion).add(me.headC);bird.position.copy(q).add(V(0,.02+.05*k,0));bird.scale.setScalar(k);bird.rotation.set(0,.4+.5*Math.sin(l*8),0)}shot([.34,1.95,lerp(.5,.42,l)],[.01,.82,-.36],42)});
at(A_(36)-.13,(t,l)=>{gymBg(t);light([0,1,.5]);clipsOn();const k=ss(.1,.8,l);STUCK(t,l,0,{lid:.4,look:[0,-.3],head:[.9,0,0]});plq.visible=true;plq.position.set(0,0,1.1);shot(lerp3([.5,1.75,4.5],[.12,1.5,3.95],k),lerp3([0,.75,.2],[0,.78,.6],k),42);if(t>E(36)-.1)party(l,[0,-.3,.8],1);fx.capY=.8});
// ---- mum
at(A_(37)-.13,(t,l)=>{gymBg(t);light(LG);clipsOn();const u=ss(0,.7,l);STUCK(t,l,0,{lid:0,eye:1.2,look:[.9,.4],brow:[.9,.5],head:[.8,.4,0]});if(u<1)walk(mum,lerp(1.6,.78,u),lerp(-.1,-.35,u),-1.2,l*9,{});else stand(mum,.78,-.35,-1.2,{...st(mum),brow:[.7,.6],m:{w:.07,h:.013,c:.4}});bag.visible=true;bag.position.copy(mum.wrist[0]).add(V(0,-.17,0));shot([-.6,1.55,lerp(3.3,3.1,l)],[.3,1.05,-.35],42)});
at(A_(38)-.13,(t,l)=>{gymBg(t);light([.5,1,0]);clipsOn();STUCK(t,l,0,{});stand(mum,.62,-.35,-.75,{pitch:.18,lid:.12,eye:1.1,brow:[.6,.9],look:[-.4,-.4],m:talk(t,38,38,{c:-.1,w:.07}),head:[.05,0,.14],hL:{b:[.05,.34,.27],pole:[1,-.5,0]},hR:{b:[-.05,.36,.28],pole:[-1,-.5,0]}});const h=mum.headC;shot([h.x-.75,h.y+.02,h.z+lerp(1.6,1.45,l)],[h.x-.02,h.y-.12,h.z],42);fx.capY=.78});
const gf=w_(40,/fuck/i);
at(A_(39)-.13,(t,l)=>{gymBg(t);light(LG);clipsOn();const k=ss(A_(40)-.05,gf+.05,t);const e=clamp(env(t)*1.3);STUCK(t,l,.2+.8*k,{lid:0,eye:lerp(1.15,1.4,k),pupil:lerp(.7,.4,k),look:[.4*(1-k),0],brow:[lerp(.2,-.1,k),-.7],flush:lerp(.3,1,k),head:[.85+.05*Math.sin(l*31)*k,.25*(1-k),0],m:{w:.13,h:.03+.1*e,c:-.4,t:1}});shot(lerp3([.35,1.45,.85],[.05,1.38,.42],k),[0,.88,-.48],42,{shake:.016*k});fx.capY=.76});
// ---- the next bench along
const OLDB=(t,l,o={})=>{put_(2,2.05);BN[2].g.visible=BN[2].bar.visible=true;lie(old,BN[2],t,{bar:.86,g:{lid:.3,eye:1.05,look:[-.5,.2],brow:[.3,.6],head:[.8,-.5,0],m:{w:.05,h:.013,c:-.3},fL:{w:[2.05+.3,0,.75],pole:[.5,1,.3]},fR:{w:[2.05-.3,0,.75],pole:[-.5,1,.3]},...o}});lb.visible=true;lbset(2.05);webs.forEach((w,i)=>{w.visible=true;w.position.set([1.28,2.82][i],1.0,-.33);w.rotation.set(0,i?-.25:.25,0)})};
at(A_(41)-.13,(t,l)=>{gymBg(t,{noLad:1});N.forEach(n=>n.reset());hide(3,4);light(LG);clipsOn();fx.dark=.32;const v=w_(41,/voice/i),k=ss(v-.1,v+.3,t);STUCK(t,l,0,{lid:0,eye:lerp(1.05,1.3,k),pupil:lerp(.9,.5,k),look:[k,.1],brow:[.7,.4],head:[.8,.15*k,0],m:{w:.05,h:.013,c:-.3}});FACE(l,.0,.85)});
at(A_(42)-.13,(t,l)=>{gymBg(t,{noLad:1});N.forEach(n=>n.reset());hide(3,4);light([1.2,1,-.2]);clipsOn();fx.dark=.32;STUCK(t,l,0,{lid:0,eye:1.2,look:[1,.1],head:[.8,.55,0],brow:[.8,.4]});OLDB(t,l);const k=ss(.1,1.05,l);shot(lerp3([.1,1.6,1.75],[1.55,1.6,2.3],k),lerp3([0,.88,-.4],[1.98,.9,-.35],k),44)});
at(A_(43)-.13,(t,l)=>{gymBg(t,{noLad:1});N.forEach(n=>n.reset());hide(3,4);light([2,1,-.2]);clipsOn();fx.dark=.25;STUCK(t,l,0,{});OLDB(t,l,{m:talk(t,43,43,{w:.06,c:0}),lid:.15,eye:1.15});shot([1.55,1.5,lerp(.95,.8,l)],[2.02,.86,-.42],44);fx.capY=.74});
at(A_(44)-.13,(t,l)=>{gymBg(t,{noLad:1});N.forEach(n=>n.reset());hide(3,4);light(LG);clipsOn();fx.dark=.25;OLDB(t,l);const q=t>A_(45)-.1;STUCK(t,l,.05,{...GRIN,lid:.1,look:[.8,0],head:[.78,.4,.0],flush:.3,m:{...talk(t,44,45,{w:.1,c:.7}),c:.7}});shot([.42,1.45,lerp(.85,.72,l)],[0,.87,-.47],42);fx.capY=.74});
at(A_(46)-.2,(t,l)=>{gymBg(t,{noLad:1});N.forEach(n=>n.reset());hide(3,4);light([2,1,-.2]);clipsOn();fx.dark=.25;STUCK(t,l,0,{});OLDB(t,l,{m:talk(t,46,46,{w:.06,c:.5}),lid:.35,head:[.8+.08*Math.sin(l*9),-.5,0]});shot([1.6,1.5,lerp(.8,.72,l)],[2.02,.86,-.42],44);fx.capY=.74});
// ---- all of them
const F=E(46)+.2;
at(F,(t,l)=>{gymBg(t,{noLad:1});N.forEach(n=>n.reset());G.mach.visible=false;const X=[-3.3,-1.15,1.0,3.15,5.3];[0,2,4,1,3].forEach((b,i)=>{put_(b,X[i])});light([-1,1,-.2],[-2.2,4.6,3.6]);fx.dark=.12;const pz=(b,o)=>({lid:.35,look:[-.3,.4],brow:[.1,.6],m:{w:.06,h:.013,c:-.4},head:[.85,-.2,0],fL:{w:[b.x+.3,0,.75],pole:[.5,1,.3]},fR:{w:[b.x-.3,0,.75],pole:[-.5,1,.3]},...o});
 lie(me,BN[0],t,{bar:.865+.014*Math.max(0,Math.sin(l*5+1)),g:pz(BN[0],{cap:true,lid:0,eye:1.3,pupil:.5,look:[.9,.5],head:[.75,.6,0],brow:[1,.4]})});lie(old,BN[2],t,{bar:.86+.014*Math.max(0,Math.sin(l*2.6+2)),g:pz(BN[2],{})});lb.visible=true;lbset(BN[2].x);
 lie(N[1],BN[1],t,{bar:.87+.014*Math.max(0,Math.sin(l*3.7+3)),g:pz(BN[1],{lid:.6})});lie(N[0],BN[3],t,{bar:.88+.014*Math.max(0,Math.sin(l*4.3+4)),g:pz(BN[3],{lid:.2})});lie(skel,BN[4],t,{bar:.84+.014*Math.max(0,Math.sin(l*3.1+5)),g:pz(BN[4],{lid:0,pupil:2.1,m:{w:.09,h:.03,c:.4,t:1}})});webs[0].visible=true;webs[0].position.set(X[1]+.75,1.0,-.33);webs[0].rotation.set(0,-.5,0);webs[1].visible=true;webs[1].position.set(X[2]+.72,1.0,-.33);webs[1].rotation.set(0,-.6,0);
 const k=ss(.05,1.7,l);const dr=Math.max(0,l-1)*.07;shot(lerp3([-3.35,1.5,1.25],[-6.1+dr*.4,2.75+dr,2.3+dr],k),lerp3([-2.7,.9,-.4],[-.9,.42,-.4],k),lerp(44,62,k));fx.capOff=true;
 tag('SEND THIS TO THE MATE WHO',t,F+.75,{y:1370,fs:58,bg:'#ffffff',fg:'#16202c',r:-.03});tag('NEVER ASKS FOR A SPOT',t,F+.95,{y:1490,fs:66,r:-.03})});
S.push([TOTAL,null]);
const fx={};
// ---- captions ----
const caps=[];{let cur=null;const flush=()=>{if(cur)caps.push(cur);cur=null};for(const w of WD){const tx=w.w.replace(/["]/g,'').toUpperCase().replace('FUCKING','F**KING').replace(/(\d)S/,'$1s');const j=cur&&cur.p===w.p&&!/[.,?]$/.test(cur.x)&&(cur.x+' '+tx).length<=11&&(cur.e-cur.s<.34||w.e-w.s<.14);if(j){cur.x+=' '+tx;cur.e=w.e}else{flush();cur={x:tx,s:w.s,e:w.e,p:w.p}}}flush();caps.forEach((c,i)=>{const n=caps[i+1];c.x=c.x.replace(/([^.])[.,]$/,'$1');c.end=n?Math.min(n.s,c.e+.28):c.e+.3;const cut=S.find(q=>q[1]&&q[0]>c.e-.2&&q[0]<c.end);if(cut&&n)c.end=Math.max(cut[0],c.s+.12)})}
window.caps=caps;
const rr=(a,b,w,h,q)=>{x.beginPath();x.roundRect(a,b,w,h,q)};
function overlay(t){
 if(fx.dark>0){x.fillStyle=`rgba(7,10,38,${.72*fx.dark})`;x.fillRect(0,0,W,H)}
 const g=x.createRadialGradient(W/2,H*.46,H*.3,W/2,H*.5,H*.66);g.addColorStop(0,'rgba(10,12,24,0)');g.addColorStop(1,`rgba(10,12,24,${.42+(fx.vig||0)*.5})`);x.fillStyle=g;x.fillRect(0,0,W,H);
 for(const h of hud){x.save();x.translate(h.x,h.y);x.rotate(h.r);x.scale(h.k,h.k);x.font=`${h.fs}px Archivo`;const w=x.measureText(h.txt).width+72,hh=h.fs*1.55;if(h.tail){x.fillStyle=h.bg;x.beginPath();x.moveTo(h.tail*w*.18-34,hh/2-14);x.lineTo(h.tail*w*.18+34,hh/2-14);x.lineTo(h.tail*w*.30,hh/2+74);x.fill()}x.fillStyle='rgba(0,0,0,.35)';rr(-w/2+7,-hh/2+10,w,hh,24);x.fill();x.fillStyle=h.bg;rr(-w/2,-hh/2,w,hh,24);x.fill();x.lineWidth=7;x.strokeStyle='#fff';x.stroke();x.fillStyle=h.fg;x.textAlign='center';x.textBaseline='middle';x.fillText(h.txt,0,h.fs*.06);x.restore()}
 if(batt>0){const L=1-batt,X=W/2,Y=330;x.save();x.translate(X,Y);x.lineWidth=16;x.strokeStyle='#fff';x.fillStyle='#16202c';rr(-190,-80,380,160,26);x.fill();x.stroke();x.fillStyle='#fff';rr(200,-32,26,64,8);x.fill();x.fillStyle='#d8483e';rr(-172,-62,Math.max(8,344*(.22*L+.0)),124,12);x.fill();x.fillStyle='#fff';x.font='84px Archivo';x.textAlign='center';x.textBaseline='middle';x.fillText(Math.round(12*L)+'%',0,6);x.restore()}
 const c=caps.find(c=>t>=c.s-.02&&t<c.end);if(c&&!fx.capOff){const k=.86+.14*back(0,.12,t-c.s+.02);x.save();x.translate(W/2,H*(fx.capY||.685));x.rotate(-.02);let fs=124*(fx.capS||1);x.font=`${fs}px Archivo`;const w=x.measureText(c.x).width;if(w>W*.86)fs*=W*.86/w;x.scale(k,k);x.font=`${fs}px Archivo`;x.textAlign='center';x.textBaseline='middle';x.lineJoin='round';x.lineWidth=fs*.3;x.strokeStyle='#0b0d14';x.strokeText(c.x,0,fs*.055);x.strokeText(c.x,0,0);x.fillStyle='#fff';x.fillText(c.x,0,0);x.restore()}}
window.shotStarts=S.map(s=>s[0]);
window.frame=(n,q=.95,type='image/jpeg')=>{const t=n/FPS+1e-4;T0=t;hud.length=0;batt=0;fx.vig=0;fx.capY=0;fx.capS=1;fx.capOff=false;fx.dark=0;bd.visible=t>A_(34)-.13;me.mouth.position.z=t>A_(34)-.13?.178:.13;N[0].late.visible=N[1].late.visible=t>E(46);[N[0],N[1]].forEach(n=>n.mouth.position.z=t>E(46)?.178:.13);G.clock.scale.setScalar(1);bird.scale.setScalar(1);
 [...CAST,...N].forEach(g=>g.reset());BN.forEach(b=>b.rest());PROPS.forEach(o=>{o.visible=false;o.scale.setScalar(1)});flat.forEach((f,i)=>{f.visible=true;f.position.x=[0,1.3,-2.3][i]});rack.visible=true;Object.values(RK).forEach(g=>g.visible=true);G.s1.visible=true;table.rotation.y=0;G.clock.visible=false;G.mach.visible=true;G.room.visible=true;sc.background=BG;lamps.forEach(l=>l.on(false));folk.forEach(f=>f.rotation.set(0,0,0));phone.rotation.set(0,0,0);piano.rotation.set(0,0,0);G.leaf.rotation.y=0;sun.castShadow=true;hemi.intensity=1.75;sun.intensity=2.3;
 let i=S.length-2;while(i>0&&t<S[i][0])i--;S[i][1](t,t-S[i][0],(t-S[i][0])/(S[i+1][0]-S[i][0]));G.front.visible=cam.position.z<6.4;r.render(sc,cam);x.drawImage(r.domElement,0,0);if(!window.NOHUD)overlay(t);return type?c2.toDataURL(type,q):0};
document.fonts.load('80px Archivo').then(()=>{window.ready=1});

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
const gymBg=(t,o={})=>{hide(1);BN[2].x=o.her||2.2;BN[2].g.position.x=BN[2].x;BN[2].rest();if(!o.her)hide(2);flat.forEach(f=>f.visible=false);lifter(0,BN[3],t,3,2.7);walk(N[2],-4.7,-3.55,PI,t*9);if(!o.noLad)walk(lad,4.7,-3.55,PI,t*8.2+1)};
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

// ---- the plan
at(0,(t,l)=>{gymBg(t);light([0,1,.6]);const s=Math.sin(l*11),h=w_(0,/hundred/i);const k=ss(h-.1,h+.12,t);
 stand(me,0,.95,.0,{cap:true,...SMUG,dy:.02*Math.abs(s),roll:.05*s,head:[-.05,0,.16*s],m:talk(t,9,9,{c:.9,w:.09}),hL:{b:[.36+.1*s,lerp(.2,.62,k),.12+.12*s],pole:[1,-.3,0],dir:[lerp(.2,-.5,k),lerp(-1,1,k),.1]},hR:{b:[-.36+.1*s,lerp(.2,.62,k),.12-.12*s],pole:[-1,-.3,0],dir:[lerp(-.2,.5,k),lerp(-1,1,k),.1]}});
 shot([.35,1.15,lerp(4.1,3.55,l/2)],[0,1.17,.3],42);tag('100 KG',t,h,{y:1590,fs:120})});
at(A_(1)-.13,(t,l)=>{gymBg(t);light([0,1,.6]);const k=ss(.35,.8,l);stand(me,0,.95,0,{cap:true,...SMUG,lid:lerp(.35,0,k),eye:lerp(1,1.2,k),brow:[lerp(.35,.5,k),lerp(-.35,.7,k)],look:[lerp(0,.8,k),0],head:[0,.1*k,0],m:{w:.08,h:.014,c:lerp(.9,-.7,k)}});shot([0,1.62,lerp(2.75,2.45,l)],[0,1.52,.9],38);tag('REAL MAX: 70',t,w_(1,/seventy/i),{y:1590,fs:96,bg:'#16202c',fg:'#f0b429'});fx.capY=.72});
// ---- the reason
at(A_(2)-.13,(t,l)=>{gymBg(t,{her:1.42});B0.bar.visible=false;light([.6,1,0]);herLift(t);const k=ss(.5,.85,l);sit(me,-.12,.42,.1,{cap:true,...FLAT,lid:0,eye:lerp(1,1.3,k),pupil:lerp(1,.75,k),look:[lerp(0,1,k),0],head:[0,.75*k,0],brow:[.9*k,0],m:{w:.05,h:.012+.03*k,c:0}});shot([lerp(.45,.6,l/1.6),1.75,lerp(4.75,4.45,l/1.6)],[.5,.98,0],44)});
at(A_(3)-.13,(t,l)=>{gymBg(t);light([.6,1,0]);const h=w_(3,/hundred/i),k=ss(h-.25,h,t);pl.visible=true;pl.position.set(lerp(1.5,1.0,k),1.105,-.65);B0.bar.position.x=.02*Math.sin(l*50)*(t>h?Math.exp(-(t-h)*8):0);
 me.set({pos:[lerp(1.78,1.55,k),.9,-.42],yaw:-1.35,pitch:.12+.12*k,t,cap:true,...SMUG,brow:[.8,-.3],look:[.2,0],head:[0,.75,0],hL:{w:[lerp(1.62,1.07,k),1.0,-.45],dir:[-.3,1,0],pole:[0,-1,.4]},hR:{w:[lerp(1.62,1.07,k),1.2,-.82],dir:[-.3,1,0],pole:[0,-1,-.4]}});
 shot([.75,1.5,2.7],[1.2,1.15,-.6],44,{shake:t>h?.02*Math.exp(-(t-h)*8):0});if(t>h)bang([.98,1.2,-.35],t-h,.8);tag('100 KG',t,h,{y:1590,fs:120})});
// ---- him
at(A_(4)-.13,(t,l)=>{gymBg(t);light([0,1,.6]);const sw=w_(4,/bloke/i),k=back(sw-.05,sw+.28,t);const p=Math.max(0,Math.sin(l*12))*(t<sw?1:0);
 stand(him,.36,.35,lerp(PI,-.35,k),{...KEEN,...st(him),head:[0,lerp(0,-.3,k),0],look:[-.4,-.2]});
 stand(me,-.42,.55,.75,{cap:true,...FLAT,lid:.1,brow:[.6,.2],m:talk(t,4,4,{c:.4}),hL:{b:[.2,lerp(.44,.4,k)+.05*p,.42-.03*k],dir:[.1,.7,.6],pole:[1,-.6,0],one:true},hR:hang(me,-1)});shot([-.05,1.5,lerp(4.0,3.7,l)],[0,1.22,.35],44)});
at(A_(5)-.13,(t,l)=>{gymBg(t);light([0,1,.6]);const c=Math.abs(Math.sin(l*9))*.09;stand(him,0,.35,0,{pitch:.1,...KEEN,eye:lerp(1.2,1.4,ss(0,1.4,l)),brow:[1.1,-.2*ss(.3,1.3,l)],head:[-.1,0,.22*ss(.2,1.2,l)],twitch:l>1.05&&l<1.25?.6:0,hL:{b:[.06+c,.4,.36],dir:[-1,.3,0],pole:[1,-.4,0]},hR:{b:[-.06-c,.4,.36],dir:[1,.3,0],pole:[-1,-.4,0]}});const y=him.headC.y;shot([0,y-.12,lerp(2.55,1.62,ss(0,1.7,l))],[0,y-.14,.4],38);fx.vig=.8*ss(.2,1.5,l);fx.capY=.78});
// ---- unrack
at(A_(6)-.13,(t,l)=>{gymBg(t);light(LG);const k=ss(.3,.75,l),z=lerp(-.65,-.3,k),y=1.125+.055*Math.sin(PI*k);me_(t,y,{...FLAT,lid:.1,brow:[.5,-.4],m:{w:.09,h:.02,c:-.3,t:1},head:[.25,0,0]},{bz:z});him.set({pos:[0,.975,-1.12],pitch:.36,yaw:0,t,...KEEN,head:[.1,0,0],look:[0,-.5],hL:{w:[.24,y+.2,z-.02],dir:[0,-.4,1],pole:[1,-.4,0]},hR:{w:[-.24,y+.2,z-.02],dir:[0,-.4,1],pole:[-1,-.4,0]}});shot([1.05,1.55,lerp(3.15,2.95,l)],[0,1.05,-.5],42)});
const PIANO=(t,l,tp,hl)=>{const q=t-tp,k=clamp(1+q/.24),y=q<0?lerp(3.4,1.02,k*k):1.02-.05*Math.exp(-q*9)*Math.cos(q*34);piano.visible=true;piano.position.set(0,y,-.12);piano.rotation.z=q>0?.05*Math.sin(q*30)*Math.exp(-q*5):.12;const h=q>0;me_(t,1.1,{...HURT(l,h?1:.6),eye:h?1.45:1.25,pupil:.4,m:h?{w:.13,h:.09,c:-.6,t:1}:{w:.07,h:.03,c:0},head:[.75,0,h?.06*Math.sin(q*34):0],...(h?{hL:{w:[.72,.85+.04*Math.sin(q*30),-.42],pole:[0,1,0]},hR:{w:[-.72,.85-.04*Math.sin(q*30),-.42],pole:[0,1,0]},fL:{w:[.34,.32*Math.exp(-q*3)+.05*Math.abs(Math.sin(q*18)),.95],pole:[.4,1,.3]},fR:{w:[-.34,.32*Math.exp(-q*3)+.05*Math.abs(Math.cos(q*18)),.95],pole:[-.4,1,.3]}}:{})},{hold:false});B0.bar.visible=false;if(h){bang([0,1.0,.35],q,1.5)}};
const p1=w_(7,/piano/i);
at(A_(7)-.13,(t,l)=>{gymBg(t);light(LG);if(t<p1-.24){const k=ss(.05,.5,l);me_(t,lerp(1.18,.9,k*k),{...HURT(l,k),head:[.3,0,0]},{tilt:.05*Math.sin(l*30)*k});shot([1.05,1.4,2.7],[0,.95,-.35],42);him.set({pos:[0,.975,-1.12],pitch:.36,yaw:0,t,...KEEN,head:[.1,0,0],look:[0,-.5],hL:{w:[.24,1.3,-.4],dir:[0,-.4,1],pole:[1,-.4,0]},hR:{w:[-.24,1.3,-.4],dir:[0,-.4,1],pole:[-1,-.4,0]}})}else{PIANO(t,l,p1);stand(him,0,-1.3,0,{...KEEN,...st(him)});shot([1.15,1.6,3.1],[0,1.0,-.2],44,{shake:t>p1?.05*Math.exp(-(t-p1)*6):0})}});
const s1=w_(8,/stops/i);
at(A_(8)-.13,(t,l)=>{gymBg(t);light(LG);const k=t<s1?ss(0,.4,l):1,o=ss(s1+.15,s1+.35,t);me_(t,lerp(.99,.875,k)+(t>s1?.004*Math.sin(l*40):0),{...HURT(l,.8),lid:lerp(1,.0,o),eye:lerp(1,1.25,o),look:[.0,.7*o],head:[.62,0,.1],m:{w:.1,h:lerp(.03,.014,o),c:lerp(-1,-.3,o),t:o<.5}});shot([.62,1.5,lerp(1.05,.9,l)],[0,.83,-.45],42);});
const RP=(t,l,y,o={},h={})=>{me_(t,y,o);haul(t,y,h)};
at(A_(9)-.13,(t,l)=>{gymBg(t);light(LG);const k=ss(.1,1.25,l);RP(t,l,BY(k),{lid:0,eye:1.2,pupil:.7,brow:[1,.3],look:[0,.9],head:[.5,0,.0],m:{w:.05,h:.018,c:0}},{...YELL(t,.25),m:{w:.12,h:.03,c:-.2,t:1}});shot(lerp3([.6,1.15,1.7],[.45,1.35,2.75],k),lerp3([0,.88,-.4],[0,1.22,-.6],k),42)});
at(A_(10)-.13,(t,l)=>{gymBg(t);light(LG,[.8,3.5,3.4]);const y=1.17+.012*Math.sin(l*34);RP(t,l,y,{lid:0,eye:1.2,look:[0,.9]},{...YELL(t,.35),head:[-.05,0,.05*Math.sin(l*19)]});const h=him.headC;shot([.0,h.y-.32,lerp(1.05,.85,l)],[0,h.y-.07,h.z],42,{shake:.012});fx.capY=.8});
// ---- it is not you
at(A_(11)-.13,(t,l)=>{gymBg(t);light(LG);const y=BY(.72+.28*rep(l,4.2,2.2));RP(t,l,y,{lid:.3,eye:1.02,look:[.15,-.3],brow:[.0,0],m:{w:.07,h:.013,c:-.35},head:[.85,.1,0]},YELL(t,.4));shot([.22,1.3,lerp(1.75,1.55,l)],[.0,1.2,-.5],50);tag('YOUR EFFORT: 3%',t,w_(11,/not/i),{y:1590,fs:90})});
at(A_(12)-.13,(t,l)=>{gymBg(t);light(LG,[4.4,4.4,1.6]);const y=BY(rep(l,4.6,.4))+.03;RP(t,l,y,{...FLAT,look:[0,.6],head:[.4,0,0]},{...YELL(t,.5),m:{w:.12,h:.04,c:-1,t:1}});shot([lerp(3.3,3.0,l),1.3,.55],[0,1.05,-.55],44);tag('HIS NEW PB',t,w_(12,/deadlift/i)+.15,{y:1590,fs:100,bg:'#2fa85a'})});
at(A_(13)-.11,(t,l)=>{gymBg(t);light(LG);RP(t,l,BY(ss(.0,.42,l)),{...FLAT,look:[0,.6],head:[.4,0,0]},YELL(t,.5));shot([-1.0,1.5,2.7],[0,1.12,-.5],42);tag('REP 2',t,A_(13),{y:1590,fs:115})});
const face=(t,l,k,z)=>{gymBg(t);light(LG,[.8,3.5,3.4]);const y=1.15+.02*Math.sin(l*36);RP(t,l,y,{lid:0},{...YELL(t,k),flushC:k>.8?'#b01860':'#e0302a',head:[-.1,0,.08*Math.sin(l*23)]});const h=him.headC;shot([z*.25,h.y-.1,h.z+z],[0,h.y-.08,h.z],40,{shake:.014});fx.capY=.8};
at(A_(14)-.11,(t,l)=>face(t,l,.65,lerp(1.5,1.3,l)));
at(A_(15)-.11,(t,l)=>{gymBg(t);light(LG);RP(t,l,BY(ss(.0,.42,l)),{lid:.45,...{brow:[0,0],m:{w:.06,h:.013,c:.1}},look:[.4,.2],head:[.5,.3,0]},YELL(t,.7));shot([1.25,.95,2.2],[0,1.1,-.5],44);tag('REP 3',t,A_(15),{y:1590,fs:115})});
at(A_(16)-.11,(t,l)=>face(t,l,.95,lerp(1.25,1.0,l)));
// ---- hands off
at(A_(17)-.13,(t,l)=>{gymBg(t);light(LG);const g=w_(17,/go/i),k=ss(g-.12,g+.2,t),y=BY(lerp(.75,1,ss(0,.8,l)));const gx=.4;const hd=s=>({w:[lerp(s*gx,s*.62,k),lerp(y-.035,y-.06,k),lerp(-.3,-.05,k)],dir:[s*.5*k,1,.1],face:[0,0,1],pole:[s*.9,-.3,-.55]});RP(t,l,y,{lid:0,eye:1.15,brow:[.9,0],look:[0,.7],head:[.5,0,0],m:{w:.05,h:.02,c:0},hL:hd(1),hR:hd(-1)},{...YELL(t,.8),m:{w:.12,h:.04,c:-1,t:1}});shot([.7,1.45,2.7],[0,1.1,-.45],42)});
at(A_(18)-.13,(t,l)=>{gymBg(t);light(LG);RP(t,l,BY(rep(l,5,2.4)),{lid:.35,brow:[.2,-.1],look:[.2,-.2],head:[.75,.2,0],m:{w:.08,h:.014,c:.7},...REST,fL:{w:[.02,.36,.98],pole:[.3,1,.2]}},{...YELL(t,.9),m:{w:.12,h:.05,c:-1,t:1}});shot([1.1,1.55,2.45],[0,.98,-.35],44)});
at(A_(19)-.13,(t,l)=>{gymBg(t);light(LG);RP(t,l,BY(rep(l,6.4,.3))+.06,{lid:.45,brow:[.1,0],look:[-.8,.2],head:[.6,-.45,0],m:{w:.07,h:.013,c:.5},hL:REST.hL,hR:{w:[-.46,.98+.006*Math.sin(l*14),-.22],dir:[.3,1,-.2],pole:[-1,-.2,.4]}},{...YELL(t,1),flushC:'#a01468',m:{w:.13,h:.06,c:-1,t:1}});phone.visible=true;phone.position.copy(me.wrist[1]).add(V(.05,.07,0));phone.rotation.set(.75,-.5,0);phone.scale.setScalar(1.25);shot([-1.35,1.55,2.15],[-.02,1.08,-.45],44)});
// ---- ten
at(A_(20)-.13,(t,l)=>{gymBg(t);light(LG);const k=ss(0,.35,l),z=lerp(-.3,-.65,k);me_(t,1.12,{...SMUG,head:[.5,0,0],lid:.1,m:{w:.12,h:.03,c:1,t:1},hL:{w:[.5,1.1,-.35],pole:[1,0,0]},hR:{w:[-.5,1.1,-.35],pole:[-1,0,0]}},{bz:z,hold:true});haul(t,1.13,{...YELL(t,1),flushC:'#a01468',pitch:.3,head:[-.2,0,0]},z);shot([.8,1.35,lerp(3.0,2.7,l)],[0,1.15,-.5],42,{shake:l>.35?.03*Math.exp(-(l-.35)*9):0});tag('10 REPS',t,w_(20,/ten/i)+.05,{y:1590,fs:125,bg:'#2fa85a'})});
at(A_(21)-.13,(t,l)=>{gymBg(t,{noLad:1});hide(3,4);N[0].reset();N[2].reset();light([0,1,.2]);me.set({pos:[0,.62,.45],yaw:0,t,cap:true,...KEEN,hL:{b:[.34,.92+.05*Math.sin(l*16),.05],pole:[1,0,0],dir:[0,1,0]},hR:{b:[-.34,.92-.05*Math.sin(l*16),.05],pole:[-1,0,0],dir:[0,1,0]},fL:{w:[.2,0,.88]},fR:{w:[-.2,0,.88]}});cheer(her,-.68,-.35,.3,0);cheer(N[0],.7,-.4,-.3,1.2);cheer(N[1],-.98,-1.25,.2,2);cheer(N[2],1.05,-1.35,-.2,.6);cheer(lad,.42,-1.7,0,2.6);him.set({pos:[-.2,.9,-1.35],yaw:.2,pitch:1.05,t,flush:1,flushC:'#a01468',sweat:1});party(l,[0,.2,.2],1.35);shot([0,1.6,lerp(4.6,4.1,l/1.9)],[0,1.1,-.2],44,{shake:.008})});
// ---- was that all you
const HERT=(t,l)=>{stand(her,0,.75,0,{lid:0,eye:1.18,brow:[.9,0],head:[0,0,.12],m:{...talk(t,22,22,{c:.8,w:.08}),c:.8},hL:{b:[.06,.32,.3],pole:[1,-.6,0]},hR:{b:[-.06,.32,.3],pole:[-1,-.6,0]}})};
at(A_(22)-.12,(t,l)=>{gymBg(t);light([0,1,.6]);HERT(t,l);const y=her.headC.y;shot([.12,y+.02,lerp(2.55,2.3,l)],[0,y-.1,.75],38);fx.capY=.78});
at(A_(23)-.12,(t,l)=>{gymBg(t);light([0,1,.6]);sit(me,0,.42,0,{cap:true,lid:0,eye:1.3,pupil:.5,brow:[.7,.7],m:{w:.05,h:.013,c:-.5},head:[-.08+.05*ss(.25,.4,l)-.05*ss(.4,.6,l),0,0],look:[.0,.3],sweat:.5});const y=me.headC.y;shot([0,y+.05,lerp(1.75,1.6,l)],[0,y-.1,.4],40);fx.capY=.8});
at(A_(24)-.13,(t,l)=>{gymBg(t);light(LG);const k=ss(.2,.5,l);sit(me,-.05,.45,.1,{cap:true,lid:0,eye:1.2,pupil:.6,look:[.9*k,0],head:[0,1.15*k,0],brow:[.7,.6],m:{w:.06,h:.013,c:-.6},sweat:.4});const p=Math.sin(l*12);him.set({pos:[.72,.9,-.75],yaw:-.25,pitch:.95+.05*p,t,flush:1,flushC:'#a01468',sweat:1,lid:.5,brow:[.4,.9],m:{w:.1,h:.05+.02*p,c:-.5,t:1},head:[-.35,0,0],hL:{w:[.95,.56,-.38],pole:[1,.4,0]},hR:{w:[.42,.56,-.42],pole:[-1,.4,0]}});shot([-.05,1.45,lerp(3.3,3.1,l)],[.25,1.0,-.2],42)});
const WHEEZE=(t,l,k,o={})=>{const p=Math.sin(l*12)*(1-k*.6);him.set({pos:[0,.93,.1],yaw:0,pitch:lerp(.95,.5,k)+.04*p,t,flush:lerp(1,.75,k),flushC:'#a01468',sweat:1,lid:lerp(.7,.05,k),eye:lerp(1,1.15,k),brow:[.4,.8*(1-k)],m:{w:.1,h:.04+.015*p,c:-.2,t:1},head:[lerp(.2,-.45,k),0,0],hL:{w:[.27,.6,.5],pole:[1,.4,0]},hR:{w:[-.27,.6,.5],pole:[-1,.4,0]},...o});const h=him.headC;return h};
at(A_(25)-.13,(t,l)=>{gymBg(t);light([0,1,.4]);const h=WHEEZE(t,l,ss(.2,.6,l));shot([0,1.42,lerp(2.75,2.55,l)],[0,1.3,.4],40);fx.capY=.76});
const wk=w_(26,/winks/i);
at(A_(26)-.13,(t,l)=>{gymBg(t);light([0,1,.4]);const w=ss(wk-.02,wk+.07,t)*(1-ss(wk+.42,wk+.5,t));const h=WHEEZE(t,l,1,{flush:.6,twitch:w,m:{w:.1,h:.018,c:1},brow:[.4,-.1],head:[-.45,0,.14*w]});shot([0,h.y+.03,h.z+lerp(1.2,.95,ss(0,.5,l))],[0,h.y-.03,h.z],40);if(w>.5||t>wk)bang([h.x-.1,h.y+.05,h.z+.22],t-wk,.45);fx.capY=.8});
at(A_(27)-.13,(t,l)=>{gymBg(t);light([0,1,.4]);const k=back(0,.35,l);sit(me,0,.45,.0,{cap:true,...SMUG,lid:.45,roll:.12*k,head:[-.1,0,.12*k],m:{...talk(t,27,27,{c:.9}),c:.9},hL:{b:[.33,.3,-.2]},hR:{b:[-.2,.05,.3]}});const y=me.headC.y;shot([.1,y,lerp(2.35,2.2,l)],[0,y-.12,.4],40);fx.capY=.78});
at(A_(28)-.12,(t,l)=>{gymBg(t);light([0,1,.4]);const b=ss(.1,.3,l)*(1-ss(.35,.5,l));sit(me,0,.45,0,{cap:true,...SMUG,lid:.5,brow:[.9,-.2],m:{...talk(t,28,28,{c:1}),c:1},hR:{b:[lerp(-.2,-.24,b),lerp(.3,.36,b),.27],pole:[-1,-.2,0],dir:[1,.3,0]},hL:{b:[.33,.1,.2]},head:[-.12,-.18,.05]});const y=me.headC.y;shot([-.1,y,lerp(1.5,1.3,l)],[0,y-.05,.4],40);tag('LIAR',t,E(28)-.05,{y:1730,fs:120});fx.capY=.8});
// ---- fame
at(A_(29)-.14,(t,l)=>{hide(0,1,2,3,4);flat.forEach(f=>f.visible=false);G.s1.visible=false;light([0,1.4,-3.6],[1.6,3.4,4]);photo.visible=true;photo.position.set(.0,2.3,-4.9);const k=ss(.6,2.0,l);stand(me,-.98,-3.9,.35,{cap:true,...SMUG,hL:{b:[.34,.72,.16],one:true,dir:[.5,1,-.3],pole:[1,-.3,0]},hR:hang(me,-1),look:[0,0]});const j=Math.abs(Math.sin(l*8));stand(lad,.75,-3.95,-2.7,{dy:.06*j,...KEEN,...st(lad)});shot(lerp3([.25,1.75,.6],[.0,2.2,-1.75],k),lerp3([0,1.65,-4.6],[0,1.98,-4.9],k),42);fx.capY=.83});
// ---- the competition
const DARK=new T.Color('#0d1226');
const HALL=(t,o={})=>{G.room.visible=false;G.mach.visible=false;rack.visible=false;hide(1,2,3,4);flat.forEach(f=>f.visible=false);sc.background=DARK;hall.visible=true;hemi.intensity=1.25;sun.intensity=2.4;if(!o.noBeam)beams.visible=true;if(!o.noLamp)lamps.forEach(g=>g.visible=true)};
const CROWD=(l,m,o={})=>folk.forEach((g,i)=>{const r=Math.floor(i/6),c=i%6,X=(c-2.5)*.62+(c>2?.16:-.16)+(r%2?.1:-.1);if(o.skip&&o.skip(r,c))return;g.visible=true;const j=Math.abs(Math.sin(T0*7+i*1.7))*m;g.position.set(X,-.25+r*.3+.12*j,5+r*.8);g.scale.setScalar(1.25);g.rotation.set(0,(o.turn||0)*(X>0?1:-1),.08*Math.sin(T0*6+i)*m);g.ar.forEach((a,q)=>{const s=q?-1:1;a.rotation.z=m>.05?-s*(.25+.3*Math.sin(T0*9+i+q)):-s*2.75;a.scale.setScalar(m>.05?1:.8)})});
const JUDGE=(t,o={})=>{table.visible=true;table.position.set(0,0,2.75);table.rotation.y=PI;stand(judge,0,3.3,PI,{stache:true,lid:.35,brow:[-.3,-.55],m:{w:.06,h:.013,c:-.6},hL:{w:[-.3,.84,2.85],dir:[.6,0,-1]},hR:{w:[.3,.84,2.85],dir:[-.6,0,-1]},...o})};
const NAN=(t,l,up,o={})=>{const j=Math.abs(Math.sin(l*8))*up;nan.set({pos:[0,.82+.1*j,4.05],yaw:PI,t,lid:.05,eye:lerp(1.1,1.2,up),brow:[lerp(.1,.9,up),lerp(.8,0,up)],m:up>.5?{w:.11,h:.05+.02*j,c:1,t:1}:{w:.06,h:.013,c:-.9},hL:{b:[.36,lerp(.08,.86,up),.24],pole:[1,-.2,0],dir:[0,1,0]},hR:{b:[-.36,lerp(.08,.86,up),.24],pole:[-1,-.2,0],dir:[0,1,0]},...o});banner.visible=true;banner.scale.setScalar(.8);banner.rotation.set(0,PI,.04*Math.sin(l*8)*up);banner.position.set(0,lerp(.62,2.12,up)+.1*j,3.72)};
const LH=(z=0)=>light([0,1,z],[1.6,4.6,4]),LB=(z=4)=>light([0,1,z],[1.4,3.8,-5]);
at(A_(30)-.14,(t,l)=>{HALL(t);LH();const c=w_(30,/competition/i),u=clamp(l/1.7);walk(me,0,lerp(-2.2,.75,u),0,l*8,{g:{cap:true,...KEEN,look:[.5*Math.sin(l*5),.2]}});if(u>=1)stand(me,0,.75,0,{cap:true,...KEEN,...st(me)});party(l*.7,[0,.9,.0],2.0);shot([0,1.35,lerp(4.7,4.1,l/2)],[0,1.72,-.6],46)});
at(A_(31)-.12,(t,l)=>{HALL(t,{noBeam:1,noLamp:1});LB(6);CROWD(l,1);party(l,[0,.3,5],2);shot([lerp(-.25,.25,l),1.95,1.75],[0,1.25,6.2],50)});
at(A_(32)-.12,(t,l)=>{HALL(t,{noBeam:1,noLamp:1});LB(3);CROWD(l,.8);JUDGE(t,{head:[.05,0,0],lid:lerp(.2,.45,ss(.3,.6,l))});shot([0,1.5,lerp(.55,.8,l)],[0,1.3,3.2],44)});
at(A_(33)-.12,(t,l)=>{HALL(t,{noBeam:1,noLamp:1});LB(4);CROWD(l,.8);NAN(t,l,1);shot([.1,1.55,lerp(-.25,.15,l)],[0,1.5,4],46)});
const ns=w_(34,/no$/i);
at(A_(34)-.14,(t,l)=>{HALL(t);LH();const k=ss(.35,.65,l),k2=ss(ns+.25,ns+.5,t);stand(me,-.34,.35,lerp(0,-2.7,k)+2.7*k2,{cap:true,...PANIC(t,.2+.7*k2),look:[0,0],...st(me)});cone.visible=true;cone.position.set(0,0,-1.25);cone.scale.setScalar(1+.03*Math.sin(l*5));shot([.2,1.65,lerp(4.1,3.8,l)],[-.05,1.2,-.4],42);tag('WHERE IS HE',t,w_(34,/spotter/i)+.1,{y:1590,fs:100,bg:'#16202c'})});
at(A_(35)-.13,(t,l)=>{HALL(t);LH();const k=ss(0,.7,l);me.set({pos:[0,.645,lerp(.42,.2,k)],pitch:-PI/2*k,yaw:0,t,cap:true,...PANIC(t,.7),head:[.35*k,0,0],hL:{w:[.4,lerp(.7,1.06,k),lerp(.4,-.5,k)],pole:[.9,-.3,-.4]},hR:{w:[-.4,lerp(.7,1.06,k),lerp(.4,-.5,k)],pole:[-.9,-.3,-.4]},fL:{w:[.3,0,.75],yaw:.2,pole:[.35,1,.35]},fR:{w:[-.3,0,.75],yaw:-.2,pole:[-.35,1,.35]}});shot([1.15,1.6,lerp(3.0,2.8,l)],[0,.95,-.3],42)});
at(A_(36)-.13,(t,l)=>{HALL(t);LH();const k=ss(.25,.8,l);me_(t,1.125+.05*Math.sin(PI*k),{...PANIC(t,.9),head:[.6,0,0]},{bz:lerp(-.65,-.3,k),tilt:.03*Math.sin(l*36)*k});shot([-.75,1.5,lerp(1.95,1.75,l)],[0,.98,-.4],42,{shake:.004})});
const p2=w_(37,/piano/i)+.04;
at(A_(37)-.24,(t,l)=>{HALL(t);LH();PIANO(t,l,p2);shot([1.15,1.6,3.1],[0,1.0,-.2],44,{shake:t>p2?.06*Math.exp(-(t-p2)*6):0})});
const STUCK=(t,l,o={})=>{const w=Math.sin(l*24);me_(t,.865+.006*w,{...HURT(l,1),flush:.8,head:[.8,.05*w,0],lid:.1,fL:{w:[.32+.08*Math.sin(l*19),.2*Math.max(0,Math.sin(l*19)),.8],pole:[.5,1,.3]},fR:{w:[-.32-.08*Math.cos(l*17),.2*Math.max(0,Math.cos(l*19)),.8],pole:[-.5,1,.3]},...o},{tilt:.05*Math.sin(l*13)})};
at(A_(38)-.13,(t,l)=>{HALL(t);LH();STUCK(t,l);shot([.8,1.75,lerp(1.95,1.7,l)],[0,.78,-.2],44)});
at(A_(39)-.13,(t,l)=>{HALL(t,{noBeam:1,noLamp:1});LB(6);CROWD(l,0);JUDGE(t,{lid:l>1&&l<1.13?1:.1,brow:[.1,0],m:{w:.05,h:.012,c:-.2},look:[0,-.3]});shot([0,1.75,lerp(-.1,.6,ss(0,1.8,l))],[0,1.28,4.4],46);fx.vig=.7*ss(0,.8,l)});
at(A_(40)-.13,(t,l)=>{HALL(t,{noBeam:1,noLamp:1});LB(4);CROWD(l,0);const a=w_(40,/lowers/i);NAN(t,0,1-ss(a-.05,a+.75,t),{look:[0,-.3]});shot([.05,1.5,lerp(.3,.5,ss(.4,1.6,l))],[0,1.4,4],44)});
// ---- running
const rn=w_(41,/running/i),bk=w_(41,/hear/i);
at(A_(41)-.13,(t,l)=>{HALL(t);LH();const k=ss(1.1,1.5,l);STUCK(t,l*.35,{look:[0,lerp(0,-.8,k)],eye:lerp(1.15,1.4,k),pupil:lerp(.6,.45,k),brow:[lerp(.6,1,k),lerp(.9,.2,k)],head:[.85,0,0],m:{w:.08,h:.02,c:lerp(-1,-.2,k)}});shot([.28,1.42,lerp(1.05,.75,ss(0,1.8,l))],[0,.86,-.45],42)});
at(bk-.12,(t,l)=>{HALL(t,{noBeam:1,noLamp:1});LB(6);CROWD(l,0);folk.forEach((g,i)=>{const r=Math.floor(i/6),c=i%6,Z=lerp(9.2,3.9,clamp(l/1.05));if((c===2||c===3)){const d=Math.max(0,g.position.z-Z+.4);const u=clamp(d/1.1),s=c===3?1:-1;g.position.x+=s*(.55*u+.0);g.position.y+=1.1*Math.sin(PI*Math.min(1,u*.9))*(u>0?1:0);g.rotation.z=-s*1.9*u;}else g.rotation.y=(g.position.x>0?1:-1)*.7*ss(.1,.4,l)});const u=clamp(l/1.05),Z=lerp(9.0,3.9,u);walk(him,0,Z,PI,l*17,{st:.42,g:{...YELL(t,.3),brow:[.4,-.9],pitch:.28,pos:[0,1.0+clamp((Z-4.6)/.8)*.3*Math.min(3.2,Math.max(1,(Z-4.2)/.8))*.9+.05*Math.abs(Math.sin(l*17)),Z],hL:{b:[.34,.42,.3*Math.sin(l*17)],pole:[.4,-.4,-1]},hR:{b:[-.34,.42,-.3*Math.sin(l*17)],pole:[-.4,-.4,-1]},fL:undefined,fR:undefined}});shot([.1,1.85,lerp(1.5,1.1,l)],[0,1.45,6],46,{shake:.014})});
// ---- all him
at(A_(42)-.13,(t,l)=>{HALL(t,{noBeam:1,noLamp:1});LB(2.5);CROWD(l,.2);JUDGE(t,{lid:0,eye:1.4,pupil:.4,brow:[1.1,.3],m:{w:.06,h:.05,c:0},pos:[0,lerp(.93,.62,ss(.1,.35,l)),3.3],hL:{w:[-.2,lerp(.84,1.35,ss(.1,.35,l)),3.1]},hR:{w:[.2,lerp(.84,1.35,ss(.1,.35,l)),3.1]}});const u=clamp(l/1.1),Z=lerp(3.5,1.55,u),Y=1.62+.34*Math.sin(PI*(.2+.7*u));const f=s=>({w:[s*.2,Y-.18+.1*Math.sin(l*20)*s,Z+.95],pitch:1.4,pole:[0,-1,0]});him.set({pos:[0,Y,Z],yaw:PI,pitch:1.18,t,...YELL(t,.3),brow:[.8,-.3],eye:1.35,head:[-1.0,0,0],hL:{b:[.4,.98,.2],pole:[1,0,0]},hR:{b:[-.4,.98,.2],pole:[-1,0,0]},fL:f(-1),fR:f(1)});shot([.45,1.35,lerp(-1.15,-1.35,u)],[0,1.62,2.4],50,{shake:.012});fx.capY=.665});
const X0=E(42)+.12;
const ONE=(t,l,k,o={})=>{const y=lerp(.87,2.28,k);B0.lift(y,lerp(-.3,-.55,k),.06*Math.sin(l*8)*k);him.set({pos:[.0,.975,-1.0],yaw:0,pitch:lerp(.6,.0,k),t,...KEEN,...o,hR:{w:[-.16,y-.05,lerp(-.33,-.58,k)],dir:[0,lerp(-1,1,k),.1],pole:[-1,.2,0]},hL:k>.6?{b:[.33,.06,.06],pole:[1,.1,-.2],dir:[-1,0,0]}:hang(him,1)});lie(me,B0,t,{hold:false,g:{cap:true,lid:0,eye:1.35,pupil:.45,brow:[1,.4],head:[.8,0,0],look:[0,.8],m:{w:.06,h:.045,c:0},sweat:.5,hL:{w:[.5,.62,-.1],pole:[1,0,0]},hR:{w:[-.5,.62,-.1],pole:[-1,0,0]}}})};
at(X0,(t,l)=>{HALL(t);LH();ONE(t,l,back(.05,.4,l));shot([.25,1.35,lerp(4.3,4.0,l)],[0,1.42,-.6],44,{shake:l<.6?.02*Math.exp(-l*5):0});fx.capOff=true});
at(X0+1.0,(t,l)=>{HALL(t,{noBeam:1,noLamp:1});LB(3);CROWD(l,0);const k=ss(.28,.36,l)*(1-ss(.45,.55,l));JUDGE(t,{lid:.4,brow:[-.5,-.8],hR:{w:[.18,lerp(1.05,.86,k)+(l>.55?-.1:0),2.7],dir:[-.3,-.6,-1],one:true}});btn.visible=true;btn.position.set(.16,.8,2.6);shot([0,1.5,lerp(.95,1.1,l)],[0,1.3,3.2],42);fx.capOff=true});
at(X0+1.65,(t,l)=>{HALL(t);LH();lamps.forEach((g,i)=>g.on(l>.08+i*.17));ONE(t,l+1,1,{lid:0,look:[0,1],head:[-.2,0,0],m:{w:.1,h:.02,c:lerp(1,-.8,ss(.3,.6,l))}});B0.bar.position.y=2.0;B0.bar.visible=false;him.set({pos:[0,.975,-1.0],yaw:lerp(0,2.4,ss(.15,.5,l)),t,...KEEN,...st(him)});shot([0,2.05,lerp(1.5,1.2,l)],[0,2.08,-2.4],42);tag('NO LIFT',t,X0+2.1,{y:1330,fs:140});fx.capOff=true});
const F=X0+2.45;
at(F,(t,l)=>{HALL(t);LH(.6);lamps.forEach(g=>g.on(true));party(l,[0,.7,.6],1.6);const j=Math.abs(Math.sin(l*8));
 him.set({pos:[0,.985+.03*j,.35],yaw:0,t,lid:.1,eye:1.2,brow:[1,.7],tears:.9,m:{w:.13,h:.05,c:1,t:1},head:[-.12,0,.1*Math.sin(l*4)],hL:{b:[.13,1.13,.12],pole:[1,.2,0],dir:[-.2,1,0]},hR:{b:[-.13,1.13,.12],pole:[-1,.2,0],dir:[.2,1,0]}});cup.visible=true;cup.position.copy(him.wrist[0]).lerp(him.wrist[1],.5).add(V(0,.03,.02));cup.scale.setScalar(1.2);
 stand(me,-.62,.15,.35,{cap:true,...FLAT,lid:.25,look:[.8,.3],brow:[.1,.5],m:{w:.06,h:.013,c:-.8},head:[0,.35,0],...st(me)});
 nan.set({pos:[.64,.82+.1*j,.55],yaw:-.2,t,lid:0,eye:1.2,brow:[1,0],m:{w:.11,h:.06,c:1,t:1},hL:{b:[.3,.86,.1],pole:[1,0,0],dir:[0,1,0]},hR:{b:[-.3,.86,.1],pole:[-1,0,0],dir:[0,1,0]}});
 shot([0,1.6,lerp(4.75,4.4,l/2)],[0,1.38,0],44);fx.capOff=true;
 tag('SEND THIS TO YOUR',t,F+.35,{y:1340,fs:74,bg:'#ffffff',fg:'#16202c',r:-.03});tag('WORST SPOTTER',t,F+.5,{y:1475,fs:88,r:-.03})});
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
 [...CAST,...N].forEach(g=>g.reset());BN.forEach(b=>b.rest());PROPS.forEach(o=>{o.visible=false;o.scale.setScalar(1)});flat.forEach((f,i)=>{f.visible=true;f.position.x=[0,1.3,-2.3][i]});rack.visible=true;Object.values(RK).forEach(g=>g.visible=true);G.s1.visible=true;table.rotation.y=0;G.clock.visible=false;G.mach.visible=true;G.room.visible=true;sc.background=BG;lamps.forEach(l=>l.on(false));folk.forEach(f=>f.rotation.set(0,0,0));phone.rotation.set(0,0,0);piano.rotation.set(0,0,0);G.leaf.rotation.y=0;sun.castShadow=true;hemi.intensity=1.75;sun.intensity=2.3;
 let i=S.length-2;while(i>0&&t<S[i][0])i--;S[i][1](t,t-S[i][0],(t-S[i][0])/(S[i+1][0]-S[i][0]));G.front.visible=cam.position.z<6.4;r.render(sc,cam);x.drawImage(r.domElement,0,0);if(!window.NOHUD)overlay(t);return type?c2.toDataURL(type,q):0};
document.fonts.load('80px Archivo').then(()=>{window.ready=1});

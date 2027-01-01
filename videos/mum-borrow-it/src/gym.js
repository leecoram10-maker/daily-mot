import * as T from 'three';import {V,mat,glow,mesh,box,cyl,ico,seg} from './rig.js';
export function sign(w,h,txt,bg='#16202c',fg='#ffffff',sub){const c=document.createElement('canvas');const k=256;c.width=w*k;c.height=h*k;const x=c.getContext('2d');x.fillStyle=bg;x.fillRect(0,0,c.width,c.height);x.fillStyle=fg;x.textAlign='center';x.textBaseline='middle';const L=txt.split('\n');let fs=c.height/(L.length+(sub?1:0))*.72;x.font=`${fs}px Archivo`;const mw=Math.max(...L.map(l=>x.measureText(l).width));if(mw>c.width*.88)fs*=c.width*.88/mw;x.font=`${fs}px Archivo`;const n=L.length+(sub?.7:0);L.forEach((l,i)=>x.fillText(l,c.width/2,c.height*(i+.55)/n));if(sub){x.font=`${fs*.42}px Archivo`;x.fillText(sub,c.width/2,c.height*(L.length+.25)/n)}
 const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:t}));const g=new T.Group();g.add(box(w+.06,h+.06,.03,'#e9ecef',[0,0,-.02]),m);return g}
export class Bench{constructor(sc,x,z,col='#d8483e',plate='#22262c'){const g=this.g=new T.Group();g.position.set(x,0,z);sc.add(g);
  g.add(box(.3,.09,1.25,col,[0,.46,.02]),box(.08,.42,.08,'#33383f',[0,.21,-.45]),box(.08,.42,.08,'#33383f',[0,.21,.5]),box(.5,.05,.08,'#33383f',[0,.03,.5]),box(1.25,.05,.1,'#33383f',[0,.03,-.72]));
  for(const s of[1,-1]){g.add(box(.075,1.12,.075,'#cfd5db',[s*.6,.56,-.72]),box(.09,.05,.16,'#33383f',[s*.6,1.06,-.65]),box(.06,.12,.03,'#33383f',[s*.6,1.12,-.575]))}
  this.bar=new T.Group();sc.add(this.bar);this.bar.add(cyl(.016,.016,2.05,'#d5dbe0',[0,0,0],[0,0,Math.PI/2]));this.pl=[];for(const s of[1,-1]){for(const[r,d,c]of[[.235,.82,plate],[.2,.89,col],[.14,.945,'#f0b429']])this.bar.add(cyl(r,r,.055,c,[s*d,0,0],[0,0,Math.PI/2],12))}
  this.x=x;this.z=z;this.rest()}
 rest(){this.bar.position.set(this.x,1.105,this.z-.65);this.bar.rotation.set(0,0,0);this.g.visible=this.bar.visible=true}
 lift(y,z=-.3,tilt=0){this.bar.position.set(this.x,y,this.z+z);this.bar.rotation.set(0,0,tilt)}}
export function gym(sc){const G={};const room=new T.Group();sc.add(room);
 // floor tiles
 const c=document.createElement('canvas');c.width=c.height=512;const x=c.getContext('2d');x.fillStyle='#59616d';x.fillRect(0,0,512,512);let s=7;const rnd=()=>(s=(s*16807)%2147483647)/2147483647;const cs=['#6f7986','#4d5561','#7b8693','#4fa3b5'];for(let i=0;i<420;i++){x.fillStyle=cs[i%4===3&&i%3?1:i%4];const r=1+rnd()*2.4;x.fillRect(rnd()*512,rnd()*512,r,r)}x.strokeStyle='#49515c';x.lineWidth=5;x.strokeRect(0,0,512,512);
 const t=new T.CanvasTexture(c);t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(16,14);t.anisotropy=8;t.colorSpace=T.SRGBColorSpace;const f=new T.Mesh(new T.PlaneGeometry(16,14,32,28),new T.MeshLambertMaterial({map:t}));f.rotation.x=-Math.PI/2;f.receiveShadow=true;room.add(f);
 const wall='#e9dfcf',stripe='#2f9c95';
 room.add(box(16,3.8,.1,wall,[0,1.9,-5.05]),box(16,.5,.02,stripe,[0,1.25,-4.985]),box(16,.09,.02,'#f0b429',[0,1.58,-4.985]),box(16,.14,.04,'#3a424d',[0,.07,-4.98]));
 G.left=new T.Group();G.right=new T.Group();G.front=new T.Group();room.add(G.left,G.right,G.front);
 for(const[z,d]of[[-4.36,5.28],[3.16,7.68]])G.left.add(box(.1,3.8,d,'#dfd3c0',[-7.05,1.9,z]),box(.02,.5,d,stripe,[-6.985,1.25,z]),box(.02,.09,d,'#f0b429',[-6.985,1.58,z]));
 G.left.add(box(.1,1.65,1.04,'#dfd3c0',[-7.05,2.975,-1.2]));{const rm=mesh(new T.BoxGeometry(2.4,2.6,2.6),new T.MeshBasicMaterial({color:'#fff3cf',side:1}),[-8.3,1.302,-1.2]);rm.castShadow=rm.receiveShadow=false;G.left.add(rm)}
 G.right.add(box(.1,3.8,14,'#dfd3c0',[7.05,1.9,0]),box(.02,.5,14,stripe,[6.985,1.25,0]),box(.02,.09,14,'#f0b429',[6.985,1.58,0]));
 G.front.add(box(16,3.8,.1,wall,[0,1.9,6.6]),box(16,.5,.02,stripe,[0,1.25,6.535]),box(16,.09,.02,'#f0b429',[0,1.58,6.535]));
 G.ceil=new T.Group();room.add(G.ceil);G.ceil.add(mesh(new T.BoxGeometry(16,.1,14),mat('#8d97a3',{emissive:'#3a4048'}),[0,3.85,0]));for(let i=-2;i<=2;i++)for(let j=-1;j<=1;j++){const l=mesh(new T.BoxGeometry(.35,.05,2.2),glow('#ffffff'),[i*2.6,3.78,j*4]);l.castShadow=l.receiveShadow=false;G.ceil.add(l)}G.ceil.traverse(o=>o.castShadow=false);
 // windows + signs back wall
 for(const X of[-5.2,5.2]){room.add(box(2,1.2,.05,'#ffffff',[X,2.6,-4.97]));const w=mesh(new T.BoxGeometry(1.84,1.04,.05),glow('#a9dcf2'),[X,2.6,-4.95]);w.castShadow=false;room.add(w,box(.06,1.04,.07,'#ffffff',[X,2.6,-4.94]))}
 const s1=sign(3.4,.85,'NO EXCUSES','#16202c','#f0b429');s1.position.set(0,2.75,-4.94);room.add(s1);G.s1=s1;
 const s2=sign(1.7,1.0,'WIPE THE\nBENCH','#d8483e','#ffffff');s2.position.set(-2.85,2.6,-4.94);room.add(s2);
 const s3=sign(1.4,1.0,'RE-RACK\nWEIGHTS','#2f6fd0','#ffffff');s3.position.set(2.85,2.6,-4.94);room.add(s3);
 // dumbbell rack along back wall
 for(let r=0;r<2;r++){room.add(box(6,.06,.4,'#33383f',[0,.45+r*.42,-4.6],[.12,0,0]));for(let i=0;i<13;i++){const X=-2.75+i*.46,rr=.07+.0045*i,cc=['#22262c','#d8483e','#2f6fd0'][i%3];for(const d of[-.12,.12])room.add(cyl(rr,rr,.09,cc,[X,.56+r*.42,-4.6+d],[Math.PI/2,0,0],7));room.add(cyl(.018,.018,.2,'#cfd5db',[X,.56+r*.42,-4.6],[Math.PI/2,0,0],5))}}
 for(const X of[-3.1,3.1])room.add(box(.08,1.05,.45,'#33383f',[X,.52,-4.6]));
 // treadmills at back corners
 G.tm=[];for(const X of[-5.9,-4.7,4.7,5.9]){const g=new T.Group();g.position.set(X,0,-3.6);g.add(box(.75,.16,1.7,'#2b3038',[0,.1,0]),box(.55,.02,1.6,'#14171b',[0,.19,0]));for(const q of[1,-1])g.add(box(.06,1.15,.06,'#cfd5db',[q*.36,.7,-.75]));g.add(box(.78,.32,.08,'#2b3038',[0,1.3,-.75],[-.3,0,0]),box(.74,.04,.5,'#cfd5db',[0,1.05,-.55]));const sc2=mesh(new T.BoxGeometry(.4,.18,.02),glow('#5fe0c8'),[0,1.31,-.7],[-.3,0,0]);g.add(sc2);room.add(g);G.tm.push([X,-3.6])}
 // punch bag, balls, plants
 room.add(cyl(.2,.2,1.1,'#d8483e',[-6.1,1.35,1.6],[0,0,0],9),cyl(.012,.012,1.9,'#33383f',[-6.1,2.85,1.6]));room.add(ico(.34,'#f0b429',[6.2,.33,2.6]),ico(.3,'#2f9c95',[6.35,.3,1.8]));
 // clock (front of everything: moved per shot)
 const ck=G.clock=new T.Group();ck.add(cyl(.42,.42,.06,'#16202c',[0,0,0],[Math.PI/2,0,0],20));const face=mesh(new T.CircleGeometry(.37,24),glow('#ffffff'),[0,0,.035]);ck.add(face);for(let i=0;i<12;i++){const a=i*Math.PI/6;const k=mesh(new T.BoxGeometry(.025,.07,.01),glow('#16202c'),[Math.sin(a)*.31,Math.cos(a)*.31,.04],[0,0,-a]);ck.add(k)}G.mh=new T.Group();G.mh.add(mesh(new T.BoxGeometry(.028,.29,.01),glow('#16202c'),[0,.13,.05]));G.hh=new T.Group();G.hh.add(mesh(new T.BoxGeometry(.04,.19,.01),glow('#d8483e'),[0,.08,.045]));ck.add(G.mh,G.hh);ck.position.set(0,2.2,-4.93);room.add(ck);
 // toilets door on the left wall (built facing +x), inside group for easy filming
 const d=G.door=new T.Group();d.position.set(-6.94,0,-1.2);d.rotation.y=Math.PI/2;room.add(d);d.add(box(.1,2.25,.2,'#ffffff',[-.57,1.125,-.03]),box(.1,2.25,.2,'#ffffff',[.57,1.125,-.03]),box(1.24,.1,.2,'#ffffff',[0,2.2,-.03]));G.leaf=new T.Group();G.leaf.position.set(-.52,0,-.06);G.leaf.add(box(1.04,2.14,.05,'#2f6fd0',[.52,1.08,0]),box(.05,.3,.07,'#cfd5db',[.92,1.05,.03]));d.add(G.leaf);const ds=sign(1.1,.3,'TOILETS','#16202c','#ffffff');ds.position.set(0,2.55,.04);d.add(ds);
 // water fountain on right wall
 const w=G.fount=new T.Group();w.position.set(6.9,0,-.6);w.rotation.y=-Math.PI/2;room.add(w);w.add(box(.7,1.15,.36,'#cfd5db',[0,.58,.12]),box(.7,.9,.12,'#aab3bc',[0,1.6,.0]),box(.56,.05,.3,'#8b95a0',[0,1.16,.14]),cyl(.03,.03,.16,'#8b95a0',[0,1.68,.14],[Math.PI/2,0,0]),box(.24,.14,.02,'#5fe0c8',[0,1.9,.07]));
 // mystery machine
 const m=G.mach=new T.Group();m.position.set(3.9,0,2.4);sc.add(m);m.add(box(1.5,.08,.12,'#f0b429',[0,.05,-.6]),box(1.5,.08,.12,'#f0b429',[0,.05,.6]),box(.12,.1,1.3,'#f0b429',[0,.05,0]),box(.42,.1,.5,'#22262c',[0,.56,0]),box(.1,.5,.1,'#f0b429',[0,.3,0]),box(.42,.75,.1,'#22262c',[0,1.05,.3],[.06,0,0]),box(.12,2.1,.12,'#f0b429',[.62,1.08,.6]),box(.12,2.1,.12,'#f0b429',[-.62,1.08,.6]),box(1.36,.12,.12,'#f0b429',[0,2.1,.6]));for(let i=0;i<7;i++)m.add(box(.5,.085,.16,i<2?'#d8483e':'#33383f',[0,.2+i*.1,.62]));
 G.levers=[1,-1].map(q=>{const g=new T.Group();g.position.set(q*.5,1.75,.45);g.add(box(.07,.9,.07,'#cfd5db',[0,-.4,-.1],[.2,0,0]),cyl(.08,.08,.34,'#22262c',[-q*.06,-.8,-.22],[0,0,Math.PI/2]));m.add(g);return g});m.add(mesh(new T.TorusGeometry(.24,.04,5,10),'#d8483e',[0,1.95,-.62],[0,0,0]),box(.05,1.95,.05,'#cfd5db',[0,1.0,-.62]));
 G.room=room;return G}

import * as T from 'three';import {mat,glow,mesh,box,cyl,ico} from './rig.js';import {sign} from './gym.js';import {canvasTex} from './sets.js';
const tiles=(w,d,a,b,n,line)=>{const m=canvasTex(256,256,(x)=>{x.fillStyle=a;x.fillRect(0,0,256,256);if(b){x.fillStyle=b;x.fillRect(0,0,128,128);x.fillRect(128,128,128,128)}if(line){x.strokeStyle=line;x.lineWidth=6;for(const k of[0,128])x.strokeRect(k,0,128,128),x.strokeRect(k,128,128,128)}}).map;m.wrapS=m.wrapT=T.RepeatWrapping;m.repeat.set(w/n,d/n);const f=new T.Mesh(new T.PlaneGeometry(w,d),new T.MeshLambertMaterial({map:m}));f.receiveShadow=true;return f};
export function sets4(sc,S){const mk=(n,x)=>{const g=new T.Group();g.position.set(x,0,0);g.visible=false;sc.add(g);S[n]=g;g.X=x;return g};
 // ---- bathroom
 {const g=mk('bath',350);const f=tiles(8,8,'#eef2f4','#b9d6d8',.9);f.rotation.x=-Math.PI/2;g.add(f,box(8,6.4,.1,'#f0dfc6',[0,3.2,-1.6]),box(.1,6.4,8,'#e5d2b6',[-2.7,3.2,0]),box(.1,6.4,8,'#e5d2b6',[2.7,3.2,0]));
  const w=tiles(8,1.5,'#8fc7c4',null,.5,'#e8f5f4');w.position.set(0,.75,-1.54);g.add(w,box(8,.07,.05,'#ffffff',[0,1.52,-1.53]));
  // bath with a duck on the corner
  g.add(box(1.55,.56,.78,'#ffffff',[-1.35,.3,-1.08]),box(1.36,.04,.6,'#a9dcf2',[-1.35,.565,-1.08]),box(1.62,.06,.09,'#ffffff',[-1.35,.6,-.7]),box(1.62,.06,.09,'#ffffff',[-1.35,.6,-1.46]),box(.09,.06,.85,'#ffffff',[-2.12,.6,-1.08]),box(.09,.06,.85,'#ffffff',[-.58,.6,-1.08]));
  const dk=S.duck=new T.Group();dk.position.set(-.62,.64,-.72);dk.add(ico(.075,'#f0b429',[0,.06,0],[1.2,.85,1]),ico(.05,'#f0b429',[.03,.15,0]),mesh(new T.ConeGeometry(.02,.05,5),'#e07b2a',[.09,.145,0],[0,0,-Math.PI/2]),ico(.008,glow('#111111'),[.062,.17,.035]),ico(.008,glow('#111111'),[.062,.17,-.035]));dk.rotation.y=-.9;g.add(dk);
  for(let i=0;i<7;i++)g.add(cyl(.06,.075,2.0,i%2?'#e0559b':'#f3a6c0',[-2.45+i*.1,1.75,-.72],[0,0,0],6));g.add(cyl(.02,.02,2.1,'#cfd5db',[-1.6,2.78,-.72],[0,0,Math.PI/2]));
  // window, shelf and loo
  g.add(box(.95,.95,.06,'#ffffff',[.05,2.42,-1.53]));const wn=mesh(new T.BoxGeometry(.8,.8,.05),glow('#cfeaf6'),[.05,2.42,-1.51]);wn.castShadow=false;g.add(wn,box(.05,.8,.07,'#ffffff',[.05,2.42,-1.5]),box(.8,.05,.07,'#ffffff',[.05,2.42,-1.5]));
  g.add(cyl(.2,.15,.36,'#ffffff',[1.5,.2,-.9],[0,0,0],12),cyl(.25,.22,.09,'#ffffff',[1.5,.42,-.9],[0,0,0],14),cyl(.25,.25,.04,'#b98755',[1.5,.485,-.9],[0,0,0],14),box(.52,.44,.2,'#ffffff',[1.5,.72,-1.4]),box(.56,.05,.24,'#e9ecef',[1.5,.96,-1.4]),cyl(.055,.055,.12,'#ffffff',[2.0,.8,-1.48],[0,0,Math.PI/2],10));
  g.add(box(.7,.05,.2,'#b98755',[1.5,1.78,-1.48]));[['#d8483e',.24],['#2f9c95',.18],['#f0b429',.28],['#8a5bd6',.16]].forEach(([c,h],i)=>g.add(cyl(.045,.05,h,c,[1.27+i*.15,1.8+h/2,-1.48])));
  const p=sign(1.5,1.1,'SPLISH\nSPLASH\nREGRET','#fff3cf','#8a5a34');p.position.set(1.5,2.55,-1.52);p.scale.setScalar(.6);g.add(p);
  const mt=mesh(new T.CylinderGeometry(.7,.7,.025,18),'#e0559b',[0,.013,.62],[0,0,0],[1.1,1,.7]);g.add(mt)}
 // ---- school photo day
 {const g=mk('school',370);const b=canvasTex(1024,1024,(x)=>{x.fillStyle='#5d86b8';x.fillRect(0,0,1024,1024);const c=['#7ea6d3','#4c74a6','#92b6de','#5480b4'];for(let i=0;i<140;i++){x.globalAlpha=.3;x.fillStyle=c[i%4];x.beginPath();x.ellipse((i*397)%1024,(i*613)%1024,60+(i*37)%130,40+(i*53)%90,i,0,7);x.fill()}});const m=new T.Mesh(new T.PlaneGeometry(9,7),b);m.position.set(0,3,-1.3);g.add(m);const f=tiles(9,7,'#b98755','#b07f4e',.8);f.rotation.x=-Math.PI/2;g.add(f)}
 // ---- dark stage for the lie
 {const g=mk('stage',390);g.add(mesh(new T.BoxGeometry(14,.1,10),'#2b335c',[0,-.05,0]),mesh(new T.BoxGeometry(14,8,.1),'#1c2347',[0,4,-2.4]));for(let i=0;i<13;i++)g.add(cyl(.3,.3,8,i%2?'#8c2f3a':'#a93a46',[-3.6+i*.6,4,-2.2],[0,0,0],7));g.add(cyl(.72,.8,.22,'#f0b429',[.62,.11,-.1],[0,0,0],16),cyl(.66,.66,.03,'#fff3cf',[.62,.235,-.1],[0,0,0],16))}
 for(const n of['bath','school','stage'])S[n].traverse(o=>{const p=o.geometry&&o.geometry.parameters;if(p&&(p.height>=3||p.depth>=6))o.castShadow=false});
 return S}

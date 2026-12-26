import * as T from 'three';import {mat,glow,mesh,box,cyl,ico} from './rig.js';import {sign} from './gym.js';import {canvasTex} from './sets.js';
const floor=(w,d,a,b,n=1)=>{const m=canvasTex(256,256,(x)=>{x.fillStyle=a;x.fillRect(0,0,256,256);x.fillStyle=b;x.fillRect(0,0,128,128);x.fillRect(128,128,128,128)}).map;m.wrapS=m.wrapT=T.RepeatWrapping;m.repeat.set(w/n,d/n);const f=new T.Mesh(new T.PlaneGeometry(w,d),new T.MeshLambertMaterial({map:m}));f.rotation.x=-Math.PI/2;f.receiveShadow=true;return f};
export function sofa(c='#d9694a',c2='#e8805f'){const g=new T.Group();g.add(box(1.75,.26,.84,c,[0,.24,0]),box(1.75,.7,.2,c,[0,.72,-.36],[-.12,0,0]));for(const q of[1,-1])g.add(box(.76,.17,.74,c2,[q*.385,.42,.05]),box(.74,.44,.14,c2,[q*.385,.74,-.25],[-.16,0,0]),box(.2,.52,.88,c,[q*.92,.38,.02]),cyl(.1,.1,.88,c2,[q*.92,.64,.02],[Math.PI/2,0,0],10));for(const X of[-.85,.85])for(const Z of[-.32,.34])g.add(cyl(.035,.025,.12,'#5a3a24',[X,.06,Z]));return g}
// spider web drawn on a clear plane
export function web(w,h,corner){const c=document.createElement('canvas');c.width=c.height=512;const x=c.getContext('2d');x.strokeStyle='rgba(255,255,255,.95)';x.lineWidth=5;const cx=corner?0:256,cy=corner?0:256,n=corner?6:12,A=corner?Math.PI/2:Math.PI*2,R=corner?510:250;const at=(i,r)=>{const a=A*i/(corner?n-1:n);return[cx+Math.cos(a)*r,cy+Math.sin(a)*r]};for(let i=0;i<n;i++){x.beginPath();x.moveTo(cx,cy);x.lineTo(...at(i,R));x.stroke()}x.lineWidth=4;for(let k=1;k<7;k++){const r=R*k/6.6;for(let i=0;i<(corner?n-1:n);i++){const a=at(i,r),b=at(i+1,r),m=at(i+.5,r*.84);x.beginPath();x.moveTo(...a);x.quadraticCurveTo(...m,...b);x.stroke()}}
 const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:t,transparent:true,side:2,depthWrite:false,opacity:.9}));m.renderOrder=5;return m}
export function sets2(sc,S){const mk=(n,x)=>{const g=new T.Group();g.position.set(x,0,0);g.visible=false;sc.add(g);S[n]=g;g.X=x;return g};
 // ---- living room
 {const g=mk('home',170);g.add(floor(8,8,'#b98755','#b07f4e',.8),box(8,6,.1,'#d7e0c9',[0,3,-1.4]),box(.1,6,8,'#c9d4ba',[-2.6,3,0]),box(.1,6,8,'#c9d4ba',[2.6,3,0]),box(8,.14,.04,'#ffffff',[0,.07,-1.33]),box(8,3.4,.1,'#d7e0c9',[0,1.7,4.4]));
  const s=sofa();s.position.set(0,0,-.55);g.add(s);const ru=mesh(new T.CylinderGeometry(1.35,1.35,.02,18),'#efe6d6',[0,.012,.55],[0,0,0],[1,1,.7]);g.add(ru);
  // window (money leaves this way)
  g.add(box(1.0,1.15,.06,'#ffffff',[1.25,2.02,-1.33]));const w=mesh(new T.BoxGeometry(.86,1.0,.05),glow('#a9dcf2'),[1.25,2.02,-1.31]);w.castShadow=false;g.add(w,box(.05,1.0,.07,'#ffffff',[1.25,2.02,-1.3]),box(1.1,.06,.16,'#ffffff',[1.25,1.42,-1.28]));for(const q of[1,-1])g.add(box(.22,1.4,.06,'#d8577f',[1.25+q*.6,2.0,-1.24]));
  const p=sign(1.5,1.1,'LIVE\nLAUGH\nLIE DOWN','#fff3cf','#8a5a34');p.position.set(-.45,2.18,-1.31);p.scale.setScalar(.72);g.add(p);
  // lamp, side table, pizza boxes
  g.add(cyl(.14,.16,.04,'#33383f',[-1.45,.02,-.8]),cyl(.018,.018,1.5,'#33383f',[-1.45,.77,-.8]),mesh(new T.CylinderGeometry(.14,.24,.3,10),mat('#f0b429',{emissive:'#6b4a10'}),[-1.45,1.6,-.8]));
  for(let i=0;i<3;i++)g.add(box(.42,.05,.42,['#e9dfcf','#d9c7ad','#e9dfcf'][i],[1.35,.03+i*.055,.2],[0,.2*i-.1,0]));g.add(box(.05,.052,.16,'#d8483e',[1.35,.142,.42]));
  const cw=web(.8,.8,true);cw.position.set(-2.1,2.95,-1.3);g.add(cw)}
 // ---- front of the gym
 {const g=mk('front',190);g.add(mesh(new T.BoxGeometry(24,.1,5),'#c5cbd2',[0,-.05,0]),mesh(new T.BoxGeometry(24,.1,8),'#59616d',[0,-.09,6]),box(24,.12,.16,'#e9ecef',[0,0,2.5]),box(6.4,4.3,2,'#e9dfcf',[0,2.15,-2.6]),box(6.42,.6,2.02,'#2f9c95',[0,.3,-2.6]),box(6.6,.25,2.1,'#1f6f69',[0,4.35,-2.6]),box(2.1,2.5,.1,'#ffffff',[0,1.25,-1.6]));
  for(const q of[1,-1]){g.add(mesh(new T.BoxGeometry(.9,2.3,.06),glow('#bfe6f5'),[q*.48,1.18,-1.55]),box(.04,.5,.08,'#8b95a0',[q*.1,1.2,-1.49]),box(1.3,1.3,.08,'#ffffff',[q*2.15,1.55,-1.59]),mesh(new T.BoxGeometry(1.16,1.16,.06),glow('#bfe6f5'),[q*2.15,1.55,-1.56]),box(3.4,3.2,2,q>0?'#d9a27a':'#c9b79a',[q*5.1,1.6,-2.7]))}
  const s=sign(4.6,.85,'NO EXCUSES','#16202c','#f0b429');s.position.set(0,3.2,-1.52);s.scale.setScalar(.7);g.add(s);for(const X of[-3.4,3.5])g.add(cyl(.07,.09,1.5,'#7a5230',[X,.75,-.6]),ico(.62,'#3f9b55',[X,1.95,-.6],[1,1.2,1]));
  g.add(box(.09,1.1,.09,'#33383f',[1.25,.55,-1.2]),box(.26,.34,.07,'#16202c',[1.25,1.25,-1.2],[-.2,0,0]),mesh(new T.BoxGeometry(.2,.26,.02),glow('#d8483e'),[1.25,1.26,-1.16],[-.2,0,0]))}
 // ---- waiting on hold, forever
 {const g=mk('wait',210);g.add(floor(8,8,'#8b95a0','#7f8a95',1),box(8,3.6,.1,'#7f9a96',[0,1.8,-1.2]),box(8,.12,.04,'#e9ecef',[0,.06,-1.13]));g.add(box(.62,.1,.56,'#5b4a6b',[0,.47,-.2]),box(.62,.75,.1,'#5b4a6b',[0,.88,-.48],[-.08,0,0]));for(const X of[-.27,.27])for(const Z of[-.42,.04])g.add(box(.05,.44,.05,'#33383f',[X,.22,Z]));for(const X of[-.36,.36])g.add(box(.07,.06,.5,'#33383f',[X,.72,-.2]),box(.05,.26,.05,'#33383f',[X,.58,.0]));
  const p=sign(1.6,.95,'YOUR CALL IS\nIMPORTANT','#f3ead9','#16202c');p.position.set(.0,2.33,-1.12);p.scale.setScalar(.66);g.add(p);const a=web(1.1,1.1,true);a.position.set(-1.05,2.75,-1.1);g.add(a);const b=web(.7,.7);b.position.set(.62,.72,-.05);b.rotation.y=-.4;g.add(b);
  g.add(cyl(.13,.1,.24,'#c9632e',[-.85,.12,-.5]));for(let i=0;i<5;i++)g.add(cyl(.008,.012,.5,'#7a5a34',[-.85+Math.sin(i*1.3)*.09,.42-.03*i,-.5+Math.cos(i*1.3)*.09],[Math.cos(i*1.3)*.6,0,-Math.sin(i*1.3)*.6]))}
 // ---- the affair: candlelit dinner with a sofa
 {const g=mk('date',230);g.add(floor(9,9,'#5a2233','#4c1b2a',1),box(9,4,.1,'#7a2b41',[0,2,-1.9]));for(let i=0;i<15;i++)g.add(cyl(.17,.17,4,i%2?'#8c334b':'#6d2439',[-3.1+i*.44,2,-1.82],[0,0,0],7));
  g.add(cyl(.36,.36,.04,'#ffffff',[0,.8,0],[0,0,0],18),mesh(new T.CylinderGeometry(.36,.45,.55,14,1,true),mat('#ffffff',{side:2}),[0,.53,0]),cyl(.3,.34,.05,'#4a2f22',[0,.03,0]));
  for(const[X,h]of[[-.06,.3],[.07,.22]])g.add(cyl(.022,.022,h,'#fff3cf',[X,.82+h/2,-.05]),mesh(new T.ConeGeometry(.02,.07,6),glow('#ffc94a'),[X,.86+h,-.05]));for(const X of[-.24,.24])g.add(cyl(.045,.02,.1,'#d8483e',[X,1.0,.12]),cyl(.008,.008,.1,'#e9ecef',[X,.91,.12]),cyl(.04,.04,.01,'#e9ecef',[X,.86,.12]));
  g.add(box(.42,.06,.42,'#4a2f22',[-.74,.47,.1]),box(.05,.7,.42,'#4a2f22',[-.96,.8,.1]));for(const Z of[-.17,.17])for(const X of[-.91,-.57])g.add(box(.04,.45,.04,'#4a2f22',[X,.22,Z+.1]));
  const s=sofa('#d9694a','#e8805f');for(const q of[1,-1])s.add(mesh(new T.ConeGeometry(.1,.17,4),'#16202c',[q*.085,1.0,-.2],[0,0,q*Math.PI/2]));s.add(ico(.04,'#16202c',[0,1.0,-.17]));s.position.set(.62,0,-.5);s.rotation.y=-.62;s.scale.setScalar(.85);g.add(s);S.dsofa=s}
 for(const n of['home','date'])S[n].traverse(o=>{const p=o.geometry&&o.geometry.parameters;if(p&&p.height>=3)o.castShadow=false});
 return S}

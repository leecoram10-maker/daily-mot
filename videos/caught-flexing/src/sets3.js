import * as T from 'three';import {mat,glow,mesh,box,cyl,ico} from './rig.js';import {sign} from './gym.js';import {canvasTex} from './sets.js';
const rep=(w,h,m)=>{m.map.wrapS=m.map.wrapT=T.RepeatWrapping;m.map.repeat.set(w,h);return new T.MeshLambertMaterial({map:m.map})};
const floor=(w,d,a,b,n=1)=>{const f=new T.Mesh(new T.PlaneGeometry(w,d),rep(w/n,d/n,canvasTex(256,256,(x)=>{x.fillStyle=a;x.fillRect(0,0,256,256);x.fillStyle=b;x.fillRect(0,0,128,128);x.fillRect(128,128,128,128)})));f.rotation.x=-Math.PI/2;f.receiveShadow=true;return f};
export function poster(tex){const g=new T.Group();const m=mesh(new T.PlaneGeometry(.6,.84),tex);m.castShadow=false;g.add(m,box(.6,.84,.008,'#fff8e2',[0,0,-.006]));return g}
export function sets3(sc,S,POST){const mk=(n,x)=>{const g=new T.Group();g.position.set(x,0,0);g.visible=false;sc.add(g);S[n]=g;g.X=x;return g};const C=['#d8483e','#f0b429','#2f6fd0','#2f9c95','#e0559b','#8a5bd6','#5fb56e'];
 // ---- supermarket
 {const g=mk('shop',250);g.add(floor(12,16,'#eef1f3','#dfe5e9',1.2),box(12,6,.1,'#f4f6f8',[0,3,-4.6]),box(12,6,.1,'#f4f6f8',[0,3,6.4]),box(.1,6,12,'#e9edf0',[-4.4,3,0]),box(.1,6,12,'#e9edf0',[4.4,3,0]));
  for(const z of[-4.5,6.3]){g.add(box(12,.5,.05,'#1f7f3e',[0,2.75,z*.995]));const s=sign(2.9,.7,'BIG SHOP','#1f7f3e','#ffffff');s.position.set(0,3.02,z<0?-4.42:6.24);if(z>0)s.rotation.y=Math.PI;s.scale.setScalar(.8);g.add(s)}
  const shelf=(X,Z,ry,w)=>{const h=new T.Group();h.position.set(X,0,Z);h.rotation.y=ry;h.add(box(w,2.3,.1,'#cfd5db',[0,1.15,-.25]),box(w,.16,.6,'#aab3bc',[0,.08,0]));for(let k=0;k<4;k++){const y=.18+k*.53;h.add(box(w,.04,.55,'#e9ecef',[0,y,0]),box(w,.07,.02,'#f0b429',[0,y,.285]));for(let i=0;i*.27<w-.2;i++){const X=-w/2+.17+i*.27,c=C[(i*3+k*2)%7];(i+k)%3?h.add(box(.2,.3+.06*((i*k)%3),.2,c,[X,y+.2,.1])):h.add(cyl(.085,.085,.3,c,[X,y+.17,.1]))}}g.add(h)};
  shelf(-2.6,-1.2,Math.PI/2,5.4);shelf(2.6,-1.2,-Math.PI/2,5.4);shelf(0,-4.1,0,5);shelf(0,5.8,Math.PI,5);shelf(-2.9,3.6,Math.PI/2,3);shelf(2.9,3.6,-Math.PI/2,3);
  // the yoghurts
  const y=S.yog=new T.Group();g.add(y);y.add(box(1.3,.5,.62,'#2f6fd0',[0,.25,0]),box(1.34,.05,.66,'#ffffff',[0,.52,0]));for(let k=0;k<3;k++)for(let i=0;i<9-k;i++)for(let j=0;j<3-(k>1);j++){const X=(i-(8-k)/2)*.135,Z=(j-1+(k>1)*.5)*.17;y.add(cyl(.056,.045,.12,'#ffffff',[X,.605+k*.135,Z],[0,0,0],9),cyl(.059,.059,.012,C[(i+k)%5],[X,.67+k*.135,Z],[0,0,0],9))}
  for(const q of[1,-1]){const s=sign(1.2,.34,'YOGHURTS','#ffffff','#2f6fd0');s.position.set(0,.27,q*.325);if(q<0)s.rotation.y=Math.PI;s.scale.set(.75,.75,.5);y.add(s)}}
 // ---- hospital room
 {const g=mk('hosp',270);g.add(floor(9,9,'#dfe9ea','#d2dfe1',1),box(9,6,.1,'#cfe6e3',[0,3,-1.9]),box(9,.35,.03,'#8cc4bd',[0,1.25,-1.84]),box(.1,6,9,'#c3deda',[-2.7,3,0]),box(.1,6,9,'#c3deda',[2.7,3,0]),box(9,6,.1,'#cfe6e3',[0,3,4.6]));
  g.add(box(1.0,1.1,.06,'#ffffff',[-1.55,2.25,-1.83]),mesh(new T.BoxGeometry(.86,.96,.05),glow('#a9dcf2'),[-1.55,2.25,-1.81]),box(.05,.96,.07,'#ffffff',[-1.55,2.25,-1.8]));
  g.add(box(1.05,.16,2.15,'#e9ecef',[0,.42,-.55]),box(1.0,.2,2.1,'#ffffff',[0,.58,-.55]),box(1.08,.8,.08,'#8cc4bd',[0,.85,-1.68]),box(1.08,.45,.07,'#8cc4bd',[0,.62,.55]));for(const X of[-.46,.46])for(const Z of[-1.55,.45])g.add(cyl(.03,.03,.36,'#8b95a0',[X,.18,Z]));
  g.add(box(.72,.6,.16,'#ffffff',[0,1.0,-1.5],[-.5,0,0]));// pillow
  g.add(box(1.04,.14,1.28,'#5a8fd6',[0,.76,-.1]),box(1.05,.05,.24,'#ffffff',[0,.84,-.64]));const b=mesh(new T.CylinderGeometry(.2,.26,1.05,8),'#5a8fd6',[0,.78,-.12],[Math.PI/2,0,0],[1.5,1,.75]);g.add(b);
  // heart monitor
  const m=new T.Group();m.position.set(-.98,0,-1.3);m.rotation.y=.35;g.add(m);m.add(cyl(.02,.02,1.3,'#8b95a0',[0,.65,0]),cyl(.2,.22,.05,'#8b95a0',[0,.03,0]),box(.52,.42,.12,'#33383f',[0,1.45,0]));const mt=canvasTex(512,256,(x,w,h)=>{x.fillStyle='#0b1f1a';x.fillRect(0,0,w,h);x.strokeStyle='#54f0a0';x.lineWidth=11;x.lineJoin='round';x.beginPath();for(const k of[0,256]){const p=[[0,140],[90,140],[110,110],[130,140],[145,40],[165,220],[182,140],[256,140]];p.forEach((q,i)=>x[i||k?'lineTo':'moveTo'](k+q[0],q[1]))}x.stroke()});mt.map.wrapS=T.RepeatWrapping;mt.map.repeat.set(.5,1);S.ecg=mt.map;const sc2=mesh(new T.PlaneGeometry(.44,.34),mt,[0,1.45,.065]);sc2.castShadow=false;m.add(sc2);
  // drip
  g.add(cyl(.014,.014,1.9,'#cfd5db',[.82,.95,-1.45]),box(.3,.02,.02,'#cfd5db',[.82,1.9,-1.45]),box(.14,.22,.05,'#bfe6f5',[.72,1.75,-1.45]))}
 // ---- hospital way out
 {const g=mk('exit',290);g.add(mesh(new T.BoxGeometry(20,.1,9),'#c5cbd2',[0,-.05,3.9]),floor(20,5,'#dfe9ea','#d2dfe1',1));g.children[1].position.set(0,.004,-2.7);
  const w='#e6ded0';g.add(box(4,3.4,.16,w,[-2.65,1.7,-.2]),box(1.1,3.4,.16,w,[1.2,1.7,-.2]),box(3,3.4,.16,w,[4.35,1.7,-.2]),box(1.3,1.1,.16,w,[0,2.85,-.2]),box(1.2,1.05,.16,w,[2.3,.52,-.2]),box(1.2,.95,.16,w,[2.3,2.93,-.2]),box(12,.2,.5,'#8cc4bd',[0,3.45,-.1]));
  for(const X of[-.65,.65])g.add(box(.08,2.32,.22,'#ffffff',[X,1.16,-.2]));g.add(box(1.38,.08,.22,'#ffffff',[0,2.34,-.2]));const s=sign(3.4,.62,'HOSPITAL','#2f6fd0','#ffffff');s.position.set(-.36,2.84,-.08);s.scale.setScalar(.5);g.add(s);
  g.add(box(12,3.6,.1,'#cfe6e3',[0,1.8,-3.4]),box(12,.35,.03,'#8cc4bd',[0,1.25,-3.33]));
  for(const X of[1.72,2.88])g.add(box(.06,1.4,.2,'#ffffff',[X,1.75,-.2]));for(const Y of[1.05,2.45])g.add(box(1.22,.06,.2,'#ffffff',[2.3,Y,-.2]));const gl=new T.MeshLambertMaterial({color:'#bfe6f5',transparent:true,opacity:.22,depthWrite:false});const pn=mesh(new T.PlaneGeometry(1.14,1.36),gl,[2.3,1.75,-.12]);pn.castShadow=pn.receiveShadow=false;g.add(pn);
  const l=S.leaf2=new T.Group();l.position.set(-.6,0,-.1);const gp=mesh(new T.BoxGeometry(1.1,2.2,.02),new T.MeshLambertMaterial({color:'#bfe6f5',transparent:true,opacity:.35,depthWrite:false}),[.58,1.14,0]);gp.castShadow=false;l.add(gp);for(const X of[.05,1.12])l.add(box(.07,2.24,.05,'#2f6fd0',[X,1.14,0]));for(const Y of[.06,1.0,2.24])l.add(box(1.14,.07,.05,'#2f6fd0',[.58,Y,0]));g.add(l);
  for(const X of[-2.6,3.9])g.add(cyl(.22,.17,.4,'#c9632e',[X,.2,.35]),ico(.34,'#3f9b55',[X,.7,.35],[1,1.1,1]))}
 // ---- brick wall for the posters
 {const g=mk('wall',310);g.add(mesh(new T.BoxGeometry(24,.1,8),'#b9c0c8',[0,-.05,2]));const br=canvasTex(256,256,(x)=>{x.fillStyle='#cdb9a4';x.fillRect(0,0,256,256);for(let r=0;r<4;r++)for(let c=-1;c<3;c++){x.fillStyle=['#b5654a','#a95a41','#bd6d50'][(r*2+c+3)%3];x.fillRect(c*128+(r%2)*64+4,r*64+4,120,56)}});const w=new T.Mesh(new T.PlaneGeometry(12,4),rep(12/.9,4/.9,br));w.position.set(0,2,-.6);w.receiveShadow=true;g.add(w,box(12,.14,.5,'#8b95a0',[0,4.05,-.7]));
  S.posts=[];for(let r=0;r<3;r++)for(let c=0;c<5;c++){if(r===1&&c===2)continue;const p=poster(POST);p.position.set((c-2)*.74+((r*7+c*3)%5-2)*.018,.78+r*.95,-.58);p.rotation.z=((r*5+c*7)%7-3)*.025;g.add(p);S.posts.push(p)}
  g.add(cyl(.05,.07,3.6,'#33383f',[2.35,1.8,.1]),box(.4,.12,.2,'#33383f',[2.2,3.6,.1]))}
 // ---- top of the mountain
 {const g=mk('mount',330);const R=['#8b8f9b','#7c808d','#999dab'];g.add(mesh(new T.CylinderGeometry(1.5,3.2,2,7),R[0],[0,-1,0]));for(let i=0;i<9;i++){const a=i*.7+2.6;g.add(mesh(new T.ConeGeometry(1.1+.4*(i%3),2.4+.9*(i%2),5),R[i%3],[Math.sin(a)*(4.2+i%2),-1.6,-3.2+Math.cos(a)*2.2],[0,i,0]))}
  for(let i=0;i<8;i++)g.add(ico(.22+.09*(i%3),R[(i+1)%3],[Math.cos(i*.8)*1.35,.02,Math.sin(i*.8)*1.2],[1,.7,1],0));
  S.clouds=[];for(let i=0;i<9;i++){const c=new T.Group();for(let k=0;k<4;k++){const m=ico(.42+.14*(k%2),mat('#ffffff',{emissive:'#666666'}),[(k-1.5)*.46,.1*(k%2),0],[1,.75,.8]);m.castShadow=false;c.add(m)}c.position.set((i-4)*1.0,-.5+.3*(i%3)+(Math.abs(i-4)>2?.9:0),-2.2+(i%2)*.7);g.add(c);S.clouds.push(c)}}
 for(const n of['shop','hosp','exit'])S[n].traverse(o=>{const p=o.geometry&&o.geometry.parameters;if(p&&p.height>=3)o.castShadow=false});
 return S}

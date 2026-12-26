import * as T from 'three';import{mergeGeometries}from'three/addons/utils/BufferGeometryUtils.js';
import{W,H,makeHud,capAt}from'./hud.js';import{DUR,CRASH,ROOF,STOP,SNAP,TITLE,CAPS,SUBS,floorAt,visY,FT}from'./story.js';
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},mix=(a,b,u)=>a+(b-a)*u;
let seed=7;const R=()=>((seed=(seed*1664525+1013904223)>>>0)/4294967296),rr=(a,b)=>a+(b-a)*R();
const keys=(K)=>t=>{let i=0;while(i<K.length-2&&t>K[i+1][0])i++;return mix(K[i][1],K[i+1][1],sm(K[i][0],K[i+1][0],t))};
const wob=(t,s)=>Math.sin(t*1.7+s)*.5+Math.sin(t*2.9+s*2.3)*.3+Math.sin(t*5.3+s*4.1)*.2;
const jit=(t,s)=>Math.sin(t*11+s)*.5+Math.sin(t*17.3+s*3)*.5;
const out=document.createElement('canvas');out.width=W;out.height=H;const ctx=out.getContext('2d');const hud=makeHud(ctx);
const ren=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});ren.setSize(W,H);ren.autoClear=true;ren.shadowMap.enabled=true;ren.shadowMap.type=T.PCFShadowMap;ren.toneMapping=T.ACESFilmicToneMapping;
const V=(x,y,z)=>new T.Vector3(x,y,z),C=c=>new T.Color(c);
const lam=(c,o={})=>new T.MeshLambertMaterial({color:c,flatShading:true,...o});
const box=(w,h,d,m,x=0,y=0,z=0)=>{const b=new T.Mesh(new T.BoxGeometry(w,h,d),m);b.position.set(x,y,z);return b};
const canv=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t};
/* ---------- outside ---------- */
const S=new T.Scene(),cam=new T.PerspectiveCamera(75,W/H,.4,90000);S.fog=new T.FogExp2(0x9fbdd8,.0003);
const hemi=new T.HemisphereLight(0x9cc0ee,0x56627e,1.9),sun=new T.DirectionalLight(0xfff0d8,3.1);sun.position.set(-560,760,-300);sun.castShadow=true;Object.assign(sun.shadow.camera,{left:-520,right:520,top:520,bottom:-520,near:10,far:2200});sun.shadow.mapSize.set(4096,4096);sun.shadow.bias=-.0006;sun.shadow.normalBias=.6;sun.target.position.set(0,0,-260);S.add(hemi,sun,sun.target);
const P=90,Z0=-34; // block pitch; first cross street
const skyU={top:{value:C(0)},hor:{value:C(0)},low:{value:C(0)},star:{value:0},dip:{value:0},glow:{value:0}};
const sky=new T.Mesh(new T.SphereGeometry(80000,48,32),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,fog:false,uniforms:skyU,vertexShader:'varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
fragmentShader:`varying vec3 d;uniform vec3 top,hor,low;uniform float star,dip,glow;float h(vec3 p){return fract(sin(dot(p,vec3(12.9,78.2,37.7)))*43758.5);}
void main(){vec3 n=normalize(d);float e=asin(n.y)+dip;float k=mix(.42,.10,star);vec3 c=mix(hor,top,smoothstep(0.,1.,pow(clamp(e/k,0.,1.),.7)));c=mix(c,low,smoothstep(0.02,-.05,e)*(1.-star*.4));
vec3 q=n*190.;vec3 g=floor(q);float r=h(g);float s=step(.9925,r)*smoothstep(.45,.05,length(fract(q)-.5))*(.5+.5*fract(r*999.));c+=s*star*smoothstep(.08,.25,e);
vec3 sd=normalize(vec3(-.16,sin(-dip+.035),-1.));float a=acos(clamp(dot(n,sd),-1.,1.));c+=glow*(vec3(1.,.82,.6)*smoothstep(.036,.03,a)*1.3+vec3(1.,.55,.32)*exp(-a*5.)*.5);
gl_FragColor=vec4(c,1.);
#include <colorspace_fragment>
}`}));sky.frustumCulled=false;S.add(sky);
// ground: streets, pavements, lines and lawns drawn in the shader so it stays crisp from any height
const gm=lam(0xffffff);gm.onBeforeCompile=s=>{s.vertexShader='varying vec3 wP;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nwP=(modelMatrix*vec4(position,1.)).xyz;');s.fragmentShader='varying vec3 wP;float hh(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*45758.5);}float bnd(float x,float a){float w=fwidth(x)*.75+.02;return 1.-smoothstep(a-w,a+w,abs(x));}\n'+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
{vec2 p=vec2(wP.x,wP.z-(${Z0.toFixed(1)}));vec2 b=floor(p/${P}.);vec2 r=p-floor(p/${P}.+.5)*${P}.;float dd=length(wP.xz);
vec3 grass=mix(vec3(.13,.27,.065),vec3(.20,.36,.10),hh(floor(p/30.)));vec3 pave=vec3(.42,.43,.46);float sub=step(1050.,max(abs(b.x*${P}.+45.),abs(b.y*${P}.+45.)));
vec3 blk=mix(pave,grass,max(sub,step(.86,hh(b))));float field=smoothstep(2900.,3300.,dd);vec3 fc=mix(vec3(.24,.32,.12),vec3(.42,.37,.2),hh(floor(p/420.)));
float rx=bnd(r.x,8.),rz=bnd(r.y,8.);float rd=max(rx,rz);float wk=max(bnd(r.x,11.),bnd(r.y,11.));vec3 c=mix(blk,pave*1.15,wk*(1.-sub*.3));c=mix(c,vec3(.062,.064,.082),rd);
float nx=1.-bnd(r.y,12.),nz=1.-bnd(r.x,12.);c=mix(c,vec3(.75,.46,.06),max(bnd(abs(r.x)-.28,.12)*nx,bnd(abs(r.y)-.28,.12)*nz)*rd);
float dash=step(.55,fract(p.y/9.)),dx=step(.55,fract(p.x/9.));c=mix(c,vec3(.8),max(bnd(abs(r.x)-4.1,.09)*nx*dash,bnd(abs(r.y)-4.1,.09)*nz*dx)*rd);
float zx=bnd(abs(r.y)-10.,1.3)*step(.5,fract(r.x/1.4))*bnd(r.x,7.),zz=bnd(abs(r.x)-10.,1.3)*step(.5,fract(r.y/1.4))*bnd(r.y,7.);c=mix(c,vec3(.8),max(zx,zz)*smoothstep(1500.,300.,dd));
diffuseColor.rgb=mix(c,fc,field);}`)};
// near ground is a fine grid: on one huge sheet the road lines wobble from rounding error
const gridG=(near,far,n)=>{const p=[],ax=[-far,-far/3];for(let i=0;i<=n;i++)ax.push(-near+2*near*i/n);ax.push(far/3,far);const m=ax.length,ix=[];for(const y of ax)for(const x of ax)p.push(x,y,0);for(let j=0;j<m-1;j++)for(let i=0;i<m-1;i++){const a=j*m+i;ix.push(a,a+1,a+m,a+1,a+m+1,a+m)}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(ix);g.computeVertexNormals();return g};
const city=new T.Group();S.add(city);const gr=new T.Mesh(gridG(1500,30000,100),gm);gr.rotation.x=-Math.PI/2;gr.receiveShadow=true;city.add(gr);
// buildings: windows from world position
const bm=lam(0xffffff);bm.onBeforeCompile=s=>{s.vertexShader='varying vec3 wP;varying vec3 wN;varying float vH;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
mat4 mm=modelMatrix;
#ifdef USE_INSTANCING
mm=modelMatrix*instanceMatrix;
#endif
wP=(mm*vec4(position,1.)).xyz;wN=normalize(mat3(mm)*normal);vH=(mm*vec4(0.,.5,0.,1.)).y;`);s.fragmentShader='varying vec3 wP;varying vec3 wN;varying float vH;\n'+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
{vec3 n=abs(normalize(wN));if(n.y<.5){float u=n.x>n.z?wP.z:wP.x;vec2 c=vec2(u/3.2,wP.y/${FT});vec2 f=fract(c),w=fwidth(c)*.7+.01;float m=smoothstep(.16-w.x,.16+w.x,f.x)*smoothstep(.84+w.x,.84-w.x,f.x)*smoothstep(.24-w.y,.24+w.y,f.y)*smoothstep(.8+w.y,.8-w.y,f.y);float r=fract(sin(dot(floor(c),vec2(12.9,78.2)))*4375.5);m*=step(wP.y,vH-1.4)*step(4.,wP.y);vec3 g=mix(vec3(.035,.06,.12),vec3(.12,.21,.34),r*.8);diffuseColor.rgb=mix(diffuseColor.rgb,g,m);}}`)};
const bl=[],pal=[0xb9bfca,0x8d99ad,0xd8cdbd,0x6f7f9b,0xa8583f,0xc9b79c,0x4d5f80,0xe2e2e2,0x93503e,0x7c8aa3],hs=[],tr=[];
for(let i=-34;i<34;i++)for(let j=-38;j<14;j++){const x=(i+.5)*P,z=Z0+(j+.5)*P,d=Math.max(Math.abs(x),Math.abs(z)),r=Math.hypot(x,z);if((i==0||i==-1)&&j==0)continue;if(r>3000)continue;
 if(d<1050){if(R()<.12){for(let k=0;k<9;k++)tr.push([x+rr(-30,30),z+rr(-30,30),rr(5,8)]);continue}
  const near=Math.max(0,1-r/950),n=R()<.4?1:R()<.5?2:4;for(let k=0;k<n;k++){const w=n==1?rr(38,54):n==2?rr(26,31):rr(24,30),dp=n==1?rr(38,54):n==2?rr(44,58):rr(24,30);const h=Math.min(118,FT*Math.round(rr(3,9)+near*near*rr(2,26)+(R()<.08?14:0)))+.8;bl.push([x+(n==1?0:(k%2?-17:17)),h,z+(n==4?(k>1?-17:17):0),w,dp,pal[R()*pal.length|0]])}
  if(R()<.8)for(let k=0;k<4;k++)tr.push([x+(k%2?-1:1)*35.6,z+(k>1?-1:1)*rr(8,32),rr(3.6,5)])}
 else for(let k=0;k<8;k++){const hx=x+(k%4-1.5)*18,hz=z+(k>3?-20:20);if(R()<.9)hs.push([hx,hz,k>3?0:Math.PI]);if(R()<.55)tr.push([hx+9,z+rr(-9,9),rr(4,7)])}}
const inst=(g,m,n,f,sh=true)=>{const I=new T.InstancedMesh(g,m,n),o=new T.Object3D();for(let i=0;i<n;i++){o.rotation.set(0,0,0);const c=f(o,i);o.updateMatrix();I.setMatrixAt(i,o.matrix);if(c!=null)I.setColorAt(i,C(c))}I.castShadow=sh;I.receiveShadow=true;I.frustumCulled=false;return I};
const ub=new T.BoxGeometry(1,1,1);city.add(inst(ub,bm,bl.length,(o,i)=>{const b=bl[i];o.position.set(b[0],b[1]/2,b[2]);o.scale.set(b[3],b[1],b[4]);return b[5]}));
const rf=bl.flatMap(b=>[[b[0]+b[3]*.18,b[1]+1.5,b[2]-b[4]*.15,b[3]*.3,3,b[4]*.28],[b[0]-b[3]*.25,b[1]+1,b[2]+b[4]*.22,4,2,4]]);city.add(inst(ub,lam(0x6d778a),rf.length,(o,i)=>{const b=rf[i];o.position.set(b[0],b[1],b[2]);o.scale.set(b[3],b[4],b[5])}));
const roofG=new T.CylinderGeometry(.01,.72,1,4,1);roofG.rotateY(Math.PI/4);
city.add(inst(ub,lam(0xe4dfd8),hs.length,(o,i)=>{const h=hs[i];o.position.set(h[0],2.5,h[1]);o.scale.set(11,5,13)},false),inst(roofG,lam(0xffffff),hs.length,(o,i)=>{const h=hs[i];o.position.set(h[0],6.6,h[1]);o.scale.set(12.5,3.6,14.5);return[0x8a3b2c,0x35466b,0x6b3a2c,0x4a5570][i*7%4]},false));
const tg=new T.IcosahedronGeometry(1,0);city.add(inst(tg,lam(0x3f7d34),tr.length,(o,i)=>{const t=tr[i];o.position.set(t[0],t[2]*.95,t[1]);o.rotation.y=i;o.scale.set(t[2]*.55,t[2]*.62,t[2]*.55);return[0x3f8a35,0x4c9a3c,0x2f6e2e][i%3]}),inst(new T.CylinderGeometry(.22,.3,1,5),lam(0x4a3428),tr.length,(o,i)=>{const t=tr[i];o.position.set(t[0],t[2]*.25,t[1]);o.scale.y=t[2]*.5},false));
// hills
for(let i=0;i<26;i++){const a=-Math.PI*(i/25),h=new T.Mesh(new T.ConeGeometry(rr(900,1700),rr(170,420),7),lam(0xc9b8a0));h.position.set(Math.cos(a)*7200,60,Math.sin(a)*7200);city.add(h)}
// cars
const cg=(()=>{const a=(g,c)=>{g=g.toNonIndexed();const n=g.attributes.position.count,k=C(c),b=new Float32Array(n*3);for(let i=0;i<n;i++)b.set([k.r,k.g,k.b],i*3);g.setAttribute('color',new T.BufferAttribute(b,3));g.deleteAttribute('uv');return g},b=(w,h,d,x,y,z)=>new T.BoxGeometry(w,h,d).translate(x,y,z);const p=[a(b(1.9,.8,4.4,0,.8,0),0xffffff),a(b(1.65,.62,2.3,0,1.45,.2),0x1b2332),a(b(1.66,.1,2.1,0,1.8,.2),0xffffff),a(b(1.5,.16,.06,0,.95,2.22),0xff3018),a(b(1.5,.16,.06,0,.9,-2.22),0xfff2c0)];for(const x of[-.85,.85])for(const z of[-1.4,1.4])p.push(a(new T.CylinderGeometry(.38,.38,.3,8).rotateZ(Math.PI/2).translate(x,.38,z),0x111318));return mergeGeometries(p)})();
const cars=[];for(let i=0;i<420;i++){const ax=R()<.5,ln=Math.round(rr(-6,6)),dir=R()<.5?-1:1,la=(R()<.5?2.2:5.9)*dir;cars.push({ax,at:ln*P,la,dir,s:rr(9,15),o:rr(0,1100),c:[0x2566b8,0xd99a22,0xb5281f,0xe8e8ea,0x23262e,0x2f7a45,0x5fa8cf][R()*7|0]})}
for(let i=0;i<26;i++)cars.push({ax:false,at:0,la:i%2?2.2:-5.9,dir:i%2?1:-1,s:0,o:45+i*13,c:[0x2566b8,0xd99a22,0xb5281f,0xe8e8ea][i%4],v:1});
for(let i=0;i<9;i++)cars.push({ax:true,at:0,la:i%2?-3.4:3.4,dir:i%2?-1:1,s:8,o:(i%2?1:-1)*0+505+i*11,c:[0xd99a22,0x2566b8,0xb5281f,0xe8e8ea][i%4]});
const carI=inst(cg,new T.MeshLambertMaterial({vertexColors:true,flatShading:true}),cars.length,(o,i)=>cars[i].c,false);city.add(carI);const co=new T.Object3D();
const setCars=t=>{cars.forEach((c,i)=>{const s=c.v?9:c.s;let u=((c.o+s*t)%1100);u=c.dir>0?u:1100-u;if(c.ax){co.position.set(u-550,0,Z0+c.at-c.la);co.rotation.y=c.dir>0?-Math.PI/2:Math.PI/2}else{co.position.set(c.at+c.la,0,-u+90);co.rotation.y=c.dir>0?0:Math.PI;co.visible=true}if(!c.ax&&c.at==0&&co.position.z>-30)co.position.y=-50;co.updateMatrix();carI.setMatrixAt(i,co.matrix)});carI.instanceMatrix.needsUpdate=true};
// our own tower: two wings either side of the glass shaft, a numbered beam on every floor
const TOP=40*FT,own=new T.Group(),S2=new T.Scene();S2.add(own);for(const s of[-1,1])own.add(Object.assign(box(1,1,1,bm),{castShadow:true}));own.children.forEach((b,i)=>{const s=i?1:-1;b.scale.set(38,TOP+1,30);b.position.set(s*21.3,TOP/2+.5,9);b.material=bm.clone();b.material.onBeforeCompile=bm.onBeforeCompile;b.material.color.set(0xc3cad6);b.receiveShadow=true});
own.add(box(8,TOP,10,lam(0x39455e),0,TOP/2,9));const st=lam(0x7e93b3),bms=new T.Group();own.add(bms);
for(const s of[-1,1]){own.add(box(.14,TOP+4,.2,lam(0x9db2cf),s*1.28,TOP/2+2,-2.5))}
const plate=(txt,haz)=>canv(1024,128,(g,w,h)=>{g.fillStyle=haz?'#f0b323':'#22304d';g.fillRect(0,0,w,h);if(haz){g.fillStyle='#14161d';for(let x=-128;x<w;x+=128){g.beginPath();g.moveTo(x,h);g.lineTo(x+64,h);g.lineTo(x+192,0);g.lineTo(x+128,0);g.fill()}g.fillRect(262,10,500,108)}g.fillStyle=haz?'#ffd35a':'#fff';g.font='600 76px Mont';g.textAlign='center';g.letterSpacing='8px';g.fillText(txt,w/2,92)});
for(let f=2;f<=41;f++){const haz=f>40,y=haz?(floorAt(ROOF)-1)*FT+2.68:(f-1)*FT-.05;bms.add(box(4.2,.34,.3,st,0,y,-2.5));const p=new T.Mesh(new T.PlaneGeometry(1.9,.3),new T.MeshBasicMaterial({map:plate(haz?'NO ACCESS':'FLOOR '+f,haz),toneMapped:false}));p.material.color.set(0xd5dbe6);p.position.set(0,y,-2.34);bms.add(p);if(haz)bms.userData.haz=p}
// broken roof bits
const deb=[];for(let i=0;i<34;i++){const m=box(rr(.1,.7),rr(.06,.3),rr(.1,.5),lam([0x7e93b3,0xc3cad6,0xf0b323,0x39455e][i%4]));m.userData={x:rr(-1.9,1.9),z:rr(-4.5,-1.7),vx:rr(-2,2),vz:rr(-6,-1),vy:rr(3,13),r:rr(-9,9)};S.add(m);deb.push(m)}
// loose clouds below the deck, then a solid deck seen from above
const cm=lam(0xffffff,{emissive:0x9fb2cc,emissiveIntensity:.35}),puffs=[];const DECK=1800;
for(let i=0;i<46;i++){const x=rr(-900,900),y=rr(430,1650),z=-rr(130,1500),n=5+R()*5|0,s=rr(16,42);for(let k=0;k<n;k++)puffs.push([x+rr(-1.7,1.7)*s,y+rr(-.15,.4)*s,z+rr(-1,1)*s,s*rr(.6,1.2)])}
const pg=new T.IcosahedronGeometry(1,1),loose=inst(pg,cm,puffs.length,(o,i)=>{const p=puffs[i];o.position.set(p[0],p[1],p[2]);o.rotation.y=i;o.scale.set(p[3]*1.25,p[3]*.62,p[3])},false);loose.receiveShadow=false;city.add(loose);
const RE=150000,deck=new T.Group();S.add(deck);const dm=lam(0xf4f1f2,{emissive:0x6f86b5,emissiveIntensity:.25});deck.add(Object.assign(new T.Mesh(new T.SphereGeometry(RE,160,80,0,Math.PI*2,0,.45),dm),{frustumCulled:false}));deck.children[0].position.y=-RE;
{const N=5200;const I=inst(pg,dm,N,(o,i)=>{const r=80+Math.pow(R(),1.9)*26000,a=-Math.PI/2+rr(-1.25,1.25),x=Math.cos(a)*r,z=Math.sin(a)*r,s=rr(60,170)*(1+r/5200);o.position.set(x,-(r*r)/(2*RE)-s*.12,z);o.rotation.y=i;o.scale.set(s*rr(1,1.9),s*rr(.32,.62),s*rr(.9,1.5))},false);I.receiveShadow=false;deck.add(I)}
// plane and birds
const plane=new T.Group();{const w=lam(0xf2f4f8),n=lam(0x2456a8),r=lam(0xd8392a);const b=new T.Mesh(new T.CylinderGeometry(2.4,2.4,34,10).rotateZ(Math.PI/2),w),no=new T.Mesh(new T.ConeGeometry(2.4,5,10).rotateZ(-Math.PI/2),w),tl=new T.Mesh(new T.ConeGeometry(2.4,9,10).rotateZ(Math.PI/2),w);no.position.x=19.5;tl.position.x=-21.5;plane.add(b,no,tl);const wg=(x,z,l,c,m,y=0)=>{const g=box(c,.5,l,m,x-l*.22,y,z*l/2);g.rotation.y=z*.42;plane.add(g)};wg(4,1,22,5.5,w,-1);wg(4,-1,22,5.5,w,-1);wg(-20,1,8,3,n,1);wg(-20,-1,8,3,n,1);const f=box(5,8,.5,r,-22,5,0);f.rotation.z=.35;plane.add(f);for(const z of[-8,8]){const e=new T.Mesh(new T.CylinderGeometry(1.4,1.2,4.6,8).rotateZ(Math.PI/2),n);e.position.set(3,-2.6,z);plane.add(e)}for(let x=-13;x<15;x+=2)plane.add(box(.7,.8,4.96,lam(0x1b2740),x,.6,0));plane.add(box(33,.5,4.88,n,0,-.6,0));for(const z of[-8,8]){const t=new T.Mesh(new T.BoxGeometry(260,.7,.7),new T.MeshBasicMaterial({color:0xffffff,transparent:true,opacity:.5}));t.position.set(-132,-2.6,z);plane.add(t)}S.add(plane)}
const birds=[];for(let i=0;i<7;i++){const g=new T.Group(),m=lam(0x20283a);for(const s of[-1,1]){const w=new T.Group();w.add(box(1,.05,.34,m,s*.5,0,0));g.add(w)}g.add(box(.2,.18,.9,m));S.add(g);birds.push(g)}
/* ---------- inside the lift ---------- */
const N=new T.Scene(),nc=new T.PerspectiveCamera(75,W/H,.02,20);const nh=new T.HemisphereLight(0xa9c8f2,0x2b3350,1.5),ns=new T.DirectionalLight(0xfff0d8,2.6),nl=new T.PointLight(0xffe9c8,1.2,6,1.4);ns.position.set(-1.3,3.2,1.6);nl.position.set(0,2.3,0);ns.castShadow=true;Object.assign(ns.shadow.camera,{left:-1.6,right:1.6,top:1.6,bottom:-1.6,near:.1,far:8});ns.shadow.mapSize.set(1024,1024);ns.shadow.bias=-.002;ns.shadow.radius=3;N.add(nh,ns,nl);
const EY=V(0,1.65,.55),frm=lam(0x8fa9cb),dk=lam(0x1a2236),redm=lam(0xc9291c),wht=lam(0xe9edf3),skin=lam(0xe2a684),slv=lam(0x2a5ca8);
const sh=o=>{o.traverse(m=>{if(m.isMesh&&!m.userData.ns){m.castShadow=m.receiveShadow=true}});return o};const lift=new T.Group();N.add(lift);
lift.add(box(1.5,.08,1.9,dk,0,-.04,.2),box(1.3,.05,.06,frm,0,.03,-.74),box(1.3,.12,.1,frm,0,2.42,-.74));for(const s of[-1,1]){lift.add(box(.055,2.4,.07,frm,s*.6,1.2,-.74),box(.05,2.4,.05,frm,s*.68,1.2,.1),box(.04,.045,1.4,frm,s*.66,1,0))}
const rail=new T.Mesh(new T.CylinderGeometry(.024,.024,1.3,10).rotateZ(Math.PI/2),lam(0xa9c0dd));rail.position.set(0,1,-.62);lift.add(rail);{const h=new T.Mesh(new T.TorusGeometry(.037,.005,6,14).rotateX(Math.PI/2),frm);h.position.set(-.29,.925,-.565);lift.add(h);const b=new T.Mesh(new T.CylinderGeometry(.036,.036,.006,12),frm);b.position.set(-.29,.878,-.565);lift.add(b,box(.008,.12,.008,frm,-.29,.94,-.603))}for(const s of[-1,1])lift.add(box(.03,.03,.12,frm,s*.5,1,-.68));
// console
const con=new T.Group();con.position.set(0,.765,-.47);con.rotation.x=-.86;lift.add(con);
{const sp=new T.Shape();sp.moveTo(-.205,-.3);sp.lineTo(.205,-.3);sp.lineTo(.255,.12);sp.lineTo(.2,.235);sp.lineTo(-.2,.235);sp.lineTo(-.255,.12);sp.closePath();const g=new T.ExtrudeGeometry(sp,{depth:.13,bevelEnabled:true,bevelSize:.012,bevelThickness:.014,bevelSegments:2});g.translate(0,0,-.13);con.add(new T.Mesh(g,redm));for(const s of[-1,1]){const w=box(.03,.42,.012,wht,s*.212,-.06,.014);w.rotation.z=-s*.118;con.add(w)}con.add(box(.36,.13,.02,dk,0,.15,.012),box(.33,.34,.012,dk,0,-.105,.012));con.add(box(.12,.7,.1,dk,0,-.3,-.18))}
const dsC=document.createElement('canvas');dsC.width=660;dsC.height=220;const dsT=new T.CanvasTexture(dsC);dsT.colorSpace=T.SRGBColorSpace;const btC=document.createElement('canvas');btC.width=640;btC.height=660;const btT=new T.CanvasTexture(btC);btT.colorSpace=T.SRGBColorSpace;btT.anisotropy=dsT.anisotropy=8;
const flat=(t,w,h,x,y,z)=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:t,toneMapped:false}));m.position.set(x,y,z);m.userData.ns=1;con.add(m);return m};flat(dsT,.33,.11,0,.15,.024);flat(btT,.31,.32,0,-.105,.02);
const SEG=['abcdef','bc','abged','abgcd','fgbc','afgcd','afgedc','abc','abcdefg','abcfgd'];
const seg=(g,d,x,y,w,h,c)=>{const t=w*.19,q=h/2;const D={a:[x+t*.6,y,w-t*1.2,t],g:[x+t*.6,y+q-t/2,w-t*1.2,t],d:[x+t*.6,y+h-t,w-t*1.2,t],f:[x,y+t*.6,t,q-t*.9],b:[x+w-t,y+t*.6,t,q-t*.9],e:[x,y+q+t*.3,t,q-t*.9],c:[x+w-t,y+q+t*.3,t,q-t*.9]};g.fillStyle=c;for(const k of SEG[d])g.fillRect(...D[k])};
let last='';const LIT=[...Array(40).keys()].sort((a,b)=>Math.sin(a*91.7)-Math.sin(b*91.7));
const panel=t=>{const f=Math.floor(floorAt(t)+.001),dead=t>=SNAP&&(Math.sin(t*61)*Math.sin(t*23)>.5),all=t>=20.5,lit=t<1.05?0:!all?1:1+Math.floor(cl((t-20.5)/2.3)*39),up=t<STOP?1:t<SNAP?0:-1,al=t>23.9&&t<33?Math.floor(t*4)%2:0,k=[f,dead,lit,up,al].join();if(k==last)return;last=k;
 const g=dsC.getContext('2d');g.fillStyle='#05070d';g.fillRect(0,0,660,220);const c=dead?'#2a1410':f>40?'#ff5a38':'#f4f8ff';const s=String(f),w=88;[...s].forEach((d,i)=>seg(g,+d,610-(s.length-i)*(w+24)+24,34,w,152,c));if(up){g.fillStyle=dead?'#2a1410':'#ffcf5a';g.beginPath();const y=110,q=up*34;g.moveTo(64,y-q);g.lineTo(104,y+q);g.lineTo(24,y+q);g.fill()}dsT.needsUpdate=true;
 const b=btC.getContext('2d');b.fillStyle='#10172a';b.fillRect(0,0,640,660);b.textAlign='center';b.textBaseline='middle';b.font='600 32px Mont';for(let i=0;i<40;i++){const n=40-i,x=64+(4-i%5)*0+(i%5)*128,y=44+(i/5|0)*72,on=!dead&&(n==40?lit>0&&t<ROOF||all:all&&LIT.indexOf(i)<lit);b.beginPath();b.arc(x,y,29,0,7);b.fillStyle=on?'#ffcf5a':'#7d90b2';b.fill();b.beginPath();b.arc(x,y,24,0,7);b.fillStyle=on?'#fff1c4':'#d6deea';b.fill();b.fillStyle='#1a2236';b.fillText(n,x,y+2)}
 b.fillStyle=al?'#ff5a38':'#a8291d';b.fillRect(40,604,250,46);b.fillStyle='#fff';b.font='600 28px Mont';b.fillText('ALARM',165,628);b.fillStyle='#2c3a59';b.fillRect(350,604,250,46);b.fillStyle='#d6deea';b.fillText('OPEN',475,628);btT.needsUpdate=true};
const btn=n=>{const i=40-n;return[((64+(i%5)*128)/640-.5)*.31,(.5-(44+(i/5|0)*72)/660)*.32-.105]},ALARM=[((165)/640-.5)*.31,(.5-628/660)*.32-.105];
// glass effects
const glass=(f,o)=>{const m=new T.Mesh(new T.PlaneGeometry(1.2,2.4),new T.MeshBasicMaterial({map:canv(1024,2048,f),transparent:true,opacity:o,depthWrite:false}));m.position.set(0,1.2,-.75);m.userData.ns=1;lift.add(m);return m};
const crack=glass((g,w,h)=>{g.strokeStyle='rgba(235,245,255,.95)';const cx=790,cy=560;for(let i=0;i<15;i++){let a=i/15*6.28+rr(-.15,.15),x=cx,y=cy;g.lineWidth=rr(2,4.5);g.beginPath();g.moveTo(x,y);for(let k=0;k<rr(4,9);k++){a+=rr(-.35,.35);const l=rr(25,75);x+=Math.cos(a)*l;y+=Math.sin(a)*l;g.lineTo(x,y)}g.stroke()}g.lineWidth=2;for(const r of[34,72,125]){g.beginPath();for(let i=0;i<=15;i++){const a=i/15*6.28,q=r*rr(.8,1.15);g[i?'lineTo':'moveTo'](cx+Math.cos(a)*q,cy+Math.sin(a)*q)}g.stroke()}},0);
const ice=(n,lim)=>glass((g,w,h)=>{for(let i=0;i<n;i++){const e=R()*3|0,d=Math.pow(R(),1.6)*lim,x=e<2?(e?d:w-d):R()*w,y=e<2?R()*1250:1180-d*.6,s=rr(18,85)*(1.25-d/lim);g.fillStyle=`rgba(${215+R()*40|0},${232+R()*20|0},255,${rr(.14,.4)})`;g.beginPath();for(let k=0;k<5;k++){const a=k/5*6.28+R(),q=s*rr(.5,1.2);g.lineTo(x+Math.cos(a)*q,y+Math.sin(a)*q)}g.fill()}},0);const ice1=ice(420,190),ice2=ice(700,360);
// hands
const hand=s=>{const g=new T.Group(),p=new T.Group();p.add(box(.085,.032,.09,skin));const fs=[];for(let i=0;i<4;i++){const f=new T.Group();f.position.set((i-1.5)*.0215,.004,-.045);f.add(box(.019,.022,.045,skin,0,0,-.02));const e=new T.Group();e.position.z=-.042;e.add(box(.018,.02,.04,skin,0,0,-.017));f.add(e);f.userData.e=e;p.add(f);fs.push(f)}const th=box(.02,.022,.06,skin,-s*.05,-.004,-.02);th.rotation.y=s*.55;p.add(th);const arm=new T.Group();arm.add(box(.062,.052,.14,skin,0,0,.1),box(.092,.085,.5,slv,0,-.004,.38),box(.098,.09,.03,wht,0,-.004,.14));g.add(arm,p);g.userData={fs,p,arm,s};sh(g);N.add(g);return g},HL=hand(-1),HR=hand(1);
const curl=(h,c,point)=>h.userData.fs.forEach((f,i)=>{const k=point&&i==(h.userData.s>0?0:3)?0:c;f.rotation.x=-k*1.25;f.userData.e.rotation.x=-k*1.35});
const place=(h,p,el,c,point,pit)=>{h.position.copy(p);h.up.set(0,1,0);h.lookAt(p.clone().multiplyScalar(2).sub(el).sub(p).negate().add(p));h.rotateY(0);curl(h,c,point);h.userData.p.rotation.x=pit};
// legs, coffee
const legs=[-1,1].map(s=>{const g=new T.Group();g.add(box(.11,.1,.27,wht,0,.06,-.05),box(.114,.03,.28,lam(0xc9d2de),0,.012,-.05),box(.13,.55,.14,lam(0x34517e),0,.38,.03));g.userData.s=s;sh(g);N.add(g);return g});
const cup=new T.Group();cup.add(new T.Mesh(new T.CylinderGeometry(.034,.026,.095,12),wht),new T.Mesh(new T.CylinderGeometry(.0335,.0305,.04,12),lam(0x2f7a45)));{const l=new T.Mesh(new T.CylinderGeometry(.033,.036,.014,12),dk);l.position.y=.053;cup.add(l)}sh(cup);N.add(cup);const drops=[];for(let i=0;i<9;i++){const d=new T.Mesh(new T.IcosahedronGeometry(rr(.007,.017),1),lam(0x5a3218));d.userData={a:rr(0,6.28),r:rr(.04,.16),y:rr(-.03,.13)};N.add(d);drops.push(d)}
const cW=(x,y,z=.03)=>con.localToWorld(V(x,y,z));sh(lift);
/* ---------- motion ---------- */
const pitch=keys([[0,-19],[.4,-24],[1.6,-22],[3.4,-14],[6,-17],[9,-20],[12,-12],[14.6,-3],[15.9,3],[16.8,-13],[18.4,-19],[19.6,-27],[20.6,-20],[23.4,-20],[24.4,-20.5],[27.2,-19],[28.0,-27],[28.8,-19],[31.6,-19],[32.4,-26],[33.6,-15],[36.4,-17],[37.6,-22],[38.6,-19],[41,-18],[43.5,-14],[47,-14],[50,-17],[52.4,-19],[54,-12],[55.6,-24],[56.4,-37],[57.8,-34],[59,-20],[62.4,-17]]);
const yaw=keys([[0,0],[4,0],[6.5,7],[9.5,-7],[12,0],[17,0],[19,-6],[20.5,0],[27,0],[29,9],[31.5,-8],[34,0],[37.6,-5],[41,8],[43,0],[46,-6],[49,5],[51,0],[63,0]]);
const shk=t=>{let a=.12+sm(16,30,t)*.12;if(t>ROOF-.05)a+=3.2*Math.exp(-(t-ROOF)*2.6);if(t>STOP)a=t<SNAP?.02+1.1*Math.exp(-(t-STOP)*6):.5+sm(SNAP,CRASH,t)*1.5;return a};
const tilt=t=>t<SNAP?0:-(sm(SNAP+.1,57,t)*.35+sm(57.5,60.5,t)*.42),roll=t=>t<SNAP?0:Math.sin((t-SNAP)*1.1)*.2*sm(SNAP,56,t);
const local=t=>{const s=shk(t),bump=t>SNAP?-.09*Math.exp(-(t-SNAP)*3)*Math.sin((t-SNAP)*9):0,fl=sm(SNAP,56,t)*.13;return{p:V(EY.x+wob(t*.6,1)*.008+jit(t,1)*.004*s,EY.y+wob(t*.7,2)*.006+jit(t,2)*.005*s+bump+fl,EY.z+wob(t*.5,3)*.006),r:new T.Euler((pitch(t)+wob(t*.8,4)*.8+jit(t,5)*.55*s)*Math.PI/180,(yaw(t)+wob(t*.6,6)*.9)*Math.PI/180,(wob(t*.5,8)*.6+jit(t,9)*.5*s)*Math.PI/180,'YXZ')}};
const cA=(a,b,u)=>C(a).lerp(C(b),u);
const outside=t=>{const f=floorAt(t),y=visY(f),L=local(t);cam.position.set(L.p.x,y+L.p.y+.1,L.p.z);cam.quaternion.setFromEuler(new T.Euler(tilt(t),0,roll(t),'YXZ')).multiply(new T.Quaternion().setFromEuler(L.r));
 const hi=sm(1900,3600,y),sp=sm(5200,8600,y),above=y>DECK;city.visible=!above;deck.visible=above;deck.position.y=DECK;
 skyU.top.value.copy(cA('#3f74ad','#3f69b4',hi)).lerp(C('#02040d'),sp);skyU.hor.value.copy(cA('#8fb4d6','#f7ae8a',hi)).lerp(C('#6fb2f2'),sp);skyU.low.value.copy(skyU.hor.value);skyU.star.value=sp;skyU.glow.value=hi*(1-sp);const dip=above?Math.sqrt(2*Math.max(0,y-DECK)/RE):0;skyU.dip.value=dip;sky.position.copy(cam.position);
 S.fog.color.copy(skyU.hor.value);S.fog.density=above?mix(.00009,.000022,sp):mix(.00042,.00022,sm(0,900,y));sun.intensity=mix(3.1,2.5,hi);sun.color.copy(cA('#fff0d8','#ffc49a',hi*(1-sp)));hemi.intensity=mix(1.9,1.35,hi);
 dm.emissive.copy(cA('#6f86b5','#7a6aa8',hi*(1-sp)));setCars(t);own.visible=t<ROOF+1.6||t>61;
 // the hazard beam is gone once you have been through it
 bms.userData.haz.visible=t<ROOF;bms.children[bms.children.length-1].visible=t<ROOF;bms.children[bms.children.indexOf(bms.userData.haz)-1].visible=t<ROOF;
 const q=t-ROOF;deb.forEach(m=>{const u=m.userData;m.visible=q>0&&q<2.6;m.position.set(u.x+u.vx*q,TOP+1.5+u.vy*q-4.9*q*q*1.6+visY(floorAt(ROOF))-TOP,u.z+u.vz*q);m.rotation.set(u.r*q,u.r*.7*q,q*3)});
 sun2.intensity=sun.intensity;hemi2.intensity=hemi.intensity;const pt=(t-37.9)/3.4;plane.visible=pt>0&&pt<1;plane.position.set(mix(-105,135,pt),cam.position.y+mix(-4,-40,sm(0,1,pt)),-118);plane.rotation.set(-.12,.1,0);
 birds.forEach((b,i)=>{const u=(t-26.4)/3.2;b.visible=u>0&&u<1;const k=Math.abs(i-3);b.position.set(mix(34,-34,u)+k*2.2,cam.position.y+mix(7,-16,u)+(i%2)*.4,-24-(i-3)*2.1);b.rotation.y=Math.PI/2;const w=Math.sin(t*15+i)*.6;b.children[0].rotation.z=-w;b.children[1].rotation.z=w})};
const hemi2=hemi.clone(),sun2=new T.DirectionalLight(0xfff0d8,3.1);sun2.position.copy(sun.position);S2.add(hemi2,sun2);
const inside=t=>{const L=local(t),y=visY(floorAt(t)),sp=sm(5200,8600,y),hi=sm(1900,3600,y),wt=t>SNAP?sm(SNAP+.2,55.6,t):0;nc.position.copy(L.p);nc.quaternion.setFromEuler(L.r);const dead=t>=SNAP&&(Math.sin(t*61)*Math.sin(t*23)>.5);
 nh.intensity=mix(1.5,.55,sp);nh.color.copy(cA('#a9c8f2','#8fa6e0',hi));ns.intensity=mix(2.6,1.2,sp);ns.color.copy(cA('#fff0d8','#ffc9a4',hi*(1-sp)));nl.intensity=dead?.1:mix(.7,2.2,sp);panel(t);
 crack.material.opacity=t>ROOF?.85:0;ice1.material.opacity=sm(41.8,44.5,t)*(1-sm(56.5,59,t))*.95;ice2.material.opacity=sm(44,49.5,t)*(1-sm(56,58.5,t))*.9;
 // left hand holds on, right hand presses things
 const fl=V(0,wt*.0,0),gl=V(-.37,1.03,-.60),gr=V(.37,1.03,-.60),eL=V(-.5,.86,.2),eR=V(.5,.86,.2);
 const lose=t>SNAP?sm(55.4,56.1,t)*(1-sm(58.3,58.9,t)):0;const fL=V(-.3+wob(t,1)*.03,1.28+wob(t*1.3,2)*.04,-.36),fR=V(.31+wob(t,5)*.03,1.24+wob(t*1.2,7)*.04,-.33);
 const reach0=(1-sm(1.35,2.1,t))*sm(-.4,.7,t+.35),press0=Math.exp(-(((t-.95)/.12)**2));let tgt=cW(...btn(40)),k=reach0,pr=press0;
 if(t>19.8&&t<23.5){k=sm(19.9,20.4,t)*(1-sm(22.95,23.45,t));const u=(t-20.4)/.19,i=Math.floor(u),a=btn(1+((Math.abs(i)*17)%40)),b=btn(1+((Math.abs(i+1)*17)%40)),m=sm(.45,1,u-i);tgt=cW(mix(a[0],b[0],m),mix(a[1],b[1],m));pr=Math.max(0,Math.cos((u-i)*Math.PI*2-.8))}
 if(t>23.4&&t<27.6){k=sm(23.45,23.95,t)*(1-sm(26.8,27.4,t));tgt=cW(...ALARM);pr=Math.max(0,Math.sin((t-23.9)*9))}
 const tip=tgt.clone().add(V(0,.06*(1-pr)+.012,.045*(1-pr)));const el=V(.42,1.02,.34),dir=tip.clone().sub(el).normalize(),pp=tip.clone().addScaledVector(dir,-.135);
 const pr3=gr.clone().lerp(pp,k).lerp(fR,lose),er=eR.clone().lerp(el,k).lerp(V(.5,1.05,.3),lose);place(HR,pr3,er,mix(1,.95,k)*(1-lose*.75),k>.5,-.12*k);place(HL,gl.lerp(fL,lose),eL.lerp(V(-.5,1.05,.3),lose),1-lose*.75,false,0);
 legs.forEach(g=>{const s=g.userData.s;g.position.set(s*.145+wt*wob(t,s)*.03,wt*(.46+.05*wob(t*1.1,s*3)),-.04-wt*.1);g.rotation.set(wt*(.5+.12*wob(t,s*5)),0,s*wt*.12);g.visible=t>SNAP});
 const c0=V(-.33,.0,-.4);const cu=t>SNAP?t-SNAP:0;cup.position.copy(V(-.29,.932,-.565)).add(V(sm(0,1.5,cu)*.1+cu*.012,wt*.47+Math.sin(cu*1.3)*.02*wt,wt*.12));cup.rotation.set(cu*.9*wt,0,cu*.7*wt);drops.forEach(d=>{const u=d.userData;d.visible=wt>.3;d.position.copy(cup.position).add(V(Math.cos(u.a+cu*.6)*u.r*wt,u.y*wt+.03,Math.sin(u.a+cu*.6)*u.r*wt))})};
/* ---------- frame ---------- */
setCars(0);ren.shadowMap.autoUpdate=true;
// Motion blur: near the tower only the shaft is moving fast, so only the shaft is averaged; in the fall the whole view is, at half size.
const FPS=30,acc=document.createElement('canvas');acc.width=W;acc.height=H;const ax=acc.getContext('2d');let first=true;
const size=k=>{if(ren.getPixelRatio()!=k)ren.setPixelRatio(k)};
const pass=(sc,a,g)=>{ren.render(sc,cam);g.globalAlpha=a;g.drawImage(ren.domElement,0,0,W,H);g.globalAlpha=1};
const draw=t=>{const big=t>58.2?8:t>SNAP+1?4:0,n=big||(t>32&&t<36.5||t>37.8&&t<41.4?2:1),at=(i,n)=>outside(Math.min(t+i/n*.5/FPS,DUR));sun.shadow.autoUpdate=false;if(first){sun.shadow.needsUpdate=true;first=false}ren.setClearColor(0,1);
 if(big)size(.5);for(let i=0;i<n;i++){at(i,n);pass(S,1/(i+1),ctx)}size(1);
 if(own.visible){const k=10;ren.setClearColor(0,0);size(.5);ax.globalCompositeOperation='source-over';ax.clearRect(0,0,W,H);ax.globalCompositeOperation='lighter';for(let i=0;i<k;i++){at(i,k);pass(S2,1/k,ax)}size(1);ctx.drawImage(acc,0,0)}
 const y=visY(floorAt(t)),d=y-DECK,fo=cl(1-(d<0?sm(20,330,-d):sm(30,420,d)));if(fo>0){ctx.fillStyle=`rgba(${d>0?'236,226,230':'214,226,240'},${fo})`;ctx.fillRect(0,0,W,H)}
 if(t>SNAP){ctx.save();ctx.lineCap='round';const a=sm(55,58,t)*.28;for(let i=0;i<26;i++){const g=(i*2.399)%6.283,ph=((t*3.1+i*.37)%1),r0=250+ph*900,l=90+ph*260;ctx.strokeStyle=`rgba(225,238,255,${a*ph})`;ctx.lineWidth=2+ph*3;ctx.beginPath();ctx.moveTo(540+Math.cos(g)*r0,900+Math.sin(g)*r0);ctx.lineTo(540+Math.cos(g)*(r0+l),900+Math.sin(g)*(r0+l));ctx.stroke()}ctx.restore()}
 inside(t);ren.setClearColor(0,0);ren.render(N,nc);ctx.drawImage(ren.domElement,0,0);
 // same soft blue-black grade as the references
 ctx.save();ctx.globalCompositeOperation='multiply';const v=ctx.createRadialGradient(540,900,500,540,960,1300);v.addColorStop(0,'#fff');v.addColorStop(1,'#a4b0c8');ctx.fillStyle=v;ctx.fillRect(0,0,W,H);ctx.restore();ctx.fillStyle='rgba(38,66,110,.07)';ctx.fillRect(0,0,W,H);
 const f=Math.floor(floorAt(t)+.001);let sub=SUBS[0][1];for(const[a,s]of SUBS)if(f>=a)sub=s;if(t>=SNAP)sub=f>9000*.985?'CABLE SNAPPED':'NO CABLE';else if(t>=STOP-.1)sub='NOBODY LIVES HERE';
 hud({title:TITLE,titleA:t<3.6?1:cl((3.95-t)/.35),label:'FLOOR',value:f.toLocaleString('en-US'),sub,danger:f>40||t>=SNAP,...capAt(CAPS,t)});
 if(t>=CRASH){ctx.fillStyle='#000';ctx.fillRect(0,0,W,H)}};
window.frame=(n,q=.9)=>{draw(n/FPS);return out.toDataURL('image/jpeg',q)};window.shotStarts=[];window.caps=[];
window.ready=true;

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

const BGC=c=>{EMPTY();HAT();MIRS(0,0);sc.background=new T.Color(c);hemi.intensity=1.8;sun.intensity=2.0;light([0,1,0],[1.8,4.4,4.6])};
const UP=(s,y=.7)=>({b:[s*.36,y,.2],pole:[s,-.2,0],dir:[s*.2,1,.1]});
const PIC=(c,f)=>f(c);
const SH=[
()=>{BGC('#f0b429');YOU(0,.55,0,{...KEEN,lid:0,m:{w:.14,h:.07,c:.8,t:1},hL:UP(1),hR:UP(-1)});NN(-1.02,-.1,.3,{...MAD(.3,28),lid:.2,hL:HIP.hL,hR:HIP.hR});IN(1.02,-.1,-.3,{...STERN});shot([0,1.5,4.6],[0,1.12,0],42)},
()=>{BGC('#28a69d');YOU(0,0,0,{...KEEN,lid:0,eye:1.25,brow:[.6,.9],m:{w:.15,h:.07,c:.9,t:1},hL:UP(1,.62),hR:UP(-1,.62)});shot([0,1.6,2.6],[0,1.38,0],42)},
()=>{BGC('#e0559b');NN(0,0,-.15,{...MAD(.3,28),flush:.6,eye:1.3,lid:.05,hL:UP(1,.5),hR:UP(-1,.5)});shot([0,1.55,2.6],[0,1.3,0],42)},
()=>{BGC('#2f6fd0');IN(0,0,.15,{...OHNO(.5,1),sweat:0});shot([0,1.6,2.6],[0,1.33,0],42)},
()=>{BGC('#8a5bd6');YOU(0,0,0,{...OHNO(.5,1),sweat:0,m:GAPE,...HEADH});shot([0,1.6,2.5],[0,1.38,0],42)}];
SH.forEach((f,i)=>at(i*2,(t,l)=>f()));at(10,(t,l)=>SH[0]());
S.push([TOTAL,null]);
let snapped=1;const SNF={},takeSnaps=()=>{};

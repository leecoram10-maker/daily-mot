// Cut-out puppets on a 2D canvas. Character space: 540 is the middle, feet at 1450.
export const K='#14151b',PI=Math.PI,clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,u)=>a+(b-a)*u,ss=(a,b,x)=>{const u=clamp((x-a)/(b-a));return u*u*(3-2*u)};
export const back=(a,b,x)=>{const u=clamp((x-a)/(b-a)),c=1.9;return 1+(c+1)*(u-1)**3+c*(u-1)**2},bounce=(a,d,x)=>{const u=x-a;return u<0?0:Math.exp(-u*7)*Math.sin(u*22)*d};
let c;export const use=x=>c=x;
export const spr=(n)=>{const b=SP[n];c.drawImage(IM[n],b[0],b[1],b[2],b[3])};
const sv=(f)=>{c.save();f();c.restore()};export {sv};
/* stretch a part so its two pivots land on A and B */
const place=(n,pa,pb,A,B,w=1)=>sv(()=>{const s=Math.atan2(pb[1]-pa[1],pb[0]-pa[0]),t=Math.atan2(B[1]-A[1],B[0]-A[0]),k=Math.hypot(B[0]-A[0],B[1]-A[1])/Math.hypot(pb[0]-pa[0],pb[1]-pa[1]);c.translate(...A);c.rotate(t);c.scale(k,w);c.rotate(-s);c.translate(-pa[0],-pa[1]);spr(n)});
const spin=(n,p,A,r,w=1)=>sv(()=>{c.translate(...A);c.rotate(r);c.scale(w,w);c.translate(-p[0],-p[1]);spr(n)});
const M=(p,k)=>[540+k*(p[0]-540),p[1]];
const ik=(a,t,l1,l2,bend)=>{let dx=t[0]-a[0],dy=t[1]-a[1],L=Math.hypot(dx,dy)||1;let st=1;if(L>(l1+l2)*.995)st=L/((l1+l2)*.995);l1*=st;l2*=st;L=Math.max(L,Math.abs(l1-l2)+2);const x=(l1*l1-l2*l2+L*L)/(2*L),h=Math.sqrt(Math.max(0,l1*l1-x*x)),ux=dx/Math.hypot(dx,dy),uy=dy/Math.hypot(dx,dy);return[a[0]+ux*x-uy*h*bend,a[1]+uy*x+ux*h*bend]};
const ang=(a,b)=>Math.atan2(b[1]-a[1],b[0]-a[0]);
const line=(d,w,s=K)=>{c.lineWidth=w;c.strokeStyle=s;c.lineCap=c.lineJoin='round';c.stroke(d)};
/* mouth. o: open 0-1, f: frown (+) or smile (-) */
export const mouth=(x,y,w,{o=0,f=1,lw=10,teeth=.3,lip,skew=0,hgt=.95}={})=>{const top=u=>y+f*w*.24*u*u-o*w*.25*(1-u*u)+skew*u,low=u=>top(u)+o*w*hgt*Math.sqrt(Math.max(0,1-u*u*u*u));const N=18,P=new Path2D();
 if(o<.07){for(let i=0;i<=N;i++){const u=-1+2*i/N;P.lineTo(x+u*w,top(u))}if(lip)line(P,lw+9,lip);line(P,lw);const Q=new Path2D();for(const s of[-1,1]){Q.moveTo(x+s*w-s*7,top(s)+9);Q.lineTo(x+s*w+s*5,top(s)-8)}line(Q,lw*.8);return}
 for(let i=0;i<=N;i++){const u=-1+2*i/N;P.lineTo(x+u*w*.92,top(u))}for(let i=N;i>=0;i--){const u=-1+2*i/N;P.lineTo(x+u*w*.92,low(u))}P.closePath();c.fillStyle='#4a1016';c.fill(P);
 sv(()=>{c.clip(P);c.fillStyle='#d4616b';c.beginPath();c.ellipse(x,y+o*w*hgt*1.02,w*.6,o*w*.42,0,0,7);c.fill();c.fillStyle='#fbfaf4';const T=new Path2D();for(let i=0;i<=N;i++){const u=-1+2*i/N;T.lineTo(x+u*w,top(u)-4)}for(let i=N;i>=0;i--){const u=-1+2*i/N;T.lineTo(x+u*w,top(u)+Math.min(o*w*.5,w*teeth))}c.fill(T)});if(lip)line(P,lw+7,lip);line(P,lw)};
const eyeS=(x,y,sc,{lid=.4,look=[0,0],ir='#8a4d1c',lidC='#5f626f',shut=0,r=17,white='#fbfaf4'})=>sv(()=>{c.translate(x,y+4);c.scale(sc,sc);c.translate(-x,-y);const e=new Path2D(`M${x-37},${y+3}C${x-26},${y-25} ${x+26},${y-25} ${x+37},${y+3}C${x+24},${y+25} ${x-24},${y+25} ${x-37},${y+3}Z`);c.fillStyle=white;c.fill(e);sv(()=>{c.clip(e);const X=x+look[0]*13,Y=y+1+look[1]*8;const dot=(R,f,dx=0,dy=0)=>{c.fillStyle=f;c.beginPath();c.arc(X+dx,Y+dy,R,0,7);c.fill()};dot(r,ir);dot(r*.56,K);dot(4,'#fff',-6,-2);const L=lerp(lid,1.45,shut);c.fillStyle=lidC;c.fillRect(x-45,y-40,90,22+L*34);line(new Path2D(`M${x-45},${y-18+L*34}H${x+45}`),8)});line(e,8)});
const sweatDrop=(x,y,s,r=0)=>sv(()=>{c.translate(x,y);c.rotate(r);c.scale(s,s);const d=new Path2D('M0,-22C8,-8 14,0 14,9C14,18 8,23 0,23C-8,23 -14,18 -14,9C-14,0 -8,-8 0,-22Z');c.fillStyle='#8fd3f7';c.fill(d);line(d,5)});
export {sweatDrop,line};
// ------------------------------------------------------------------ STEVE
const HK=.51,HY=70;
export const steve=(o={})=>{
 const p={drop:0,dx:0,lean:0,head:[0,0,0],sway:0,lid:[.5,.26],look:[.2,0],brow:[0,-14],browR:[0,0],shut:0,m:{},hands:{},legs:'stand',hot:0,sweat:0,t:0,breath:1,...o};
 const br=Math.sin(p.t*2.4)*2.2*p.breath;const tor=q=>{const r=p.lean,x=q[0]-540,y=q[1]-1000;return[540+p.dx+x*Math.cos(r)-y*Math.sin(r),1000+p.drop+x*Math.sin(r)+y*Math.cos(r)]};
 const inT=f=>sv(()=>{c.translate(540+p.dx,1000+p.drop);c.rotate(p.lean);c.translate(-540,-1000);f()});
 const inH=f=>inT(()=>{c.translate(540+p.head[0],430+p.head[1]+br);c.rotate(p.head[2]);c.translate(-540,-430);c.translate(540,HY);c.scale(HK,HK);c.translate(-540,0);f()});
 const sway=f=>sv(()=>{c.transform(1,0,p.sway,1,-p.sway*262,0);f()});
 const face=()=>inH(()=>{const L=p.lid;[-1,1].forEach((s,i)=>eyeS(540+s*70,408,1.24,{lid:L[i],look:p.look,shut:p.shut,white:p.glow?'#ffffff':'#fbfaf4'}))});
 if(p.only==='eyes')return face();
 inH(()=>sway(()=>spr('sBackLocks')));
 const leg=(k)=>{const q=k>0?'R':'L',g=p.legs;let kn,an,hip=[540+p.dx+k*110,1050+p.drop];
  if(g==='sit'){hip=[540+p.dx+k*92,975+p.drop];kn=[540+p.dx*.4+k*(192+(p.knee||0)*k),1095+p.drop*.72+(p.kneeY||0)];an=[540+k*178,1365]}
  else{an=(g.an&&g.an[q])||[540+k*150,1365];const u=clamp(p.drop/170);kn=(g.kn&&g.kn[q])||[lerp(540+k*148,540+k*252,u)+p.dx*.5,lerp(1215,1218,u)+p.drop*.06]}
  const th=()=>{place('sTh'+q,M([650,1050],k),M([688,1215],k),hip,kn,g==='sit'?1.06:1);if(p.hot){c.globalAlpha=p.hot;place('hTh'+q,M([650,1050],k),M([688,1215],k),hip,kn,1);c.globalAlpha=1}};
  return{th,hot:a=>{c.globalAlpha=a;c.filter='brightness(1.5)';place('hTh'+q,M([650,1050],k),M([688,1215],k),hip,kn,1);c.globalAlpha=1;c.filter='none'},ca:()=>{sv(()=>{c.translate(an[0],an[1]);c.rotate((g.ft&&g.ft[q])||0);c.translate(-(540+k*150),-1365);spr('sFt'+q)});place('sCa'+q,M([688,1205],k),M([690,1365],k),[kn[0],kn[1]-10],an)},hip,kn}};
 const LR=[leg(1),leg(-1)];
 const shorts=()=>{const u=p.legs==='sit'?.55:0;LR.forEach((l,i)=>{const k=i?-1:1,r=(Math.atan2(l.kn[1]-l.hip[1],l.kn[0]-l.hip[0])-Math.atan2(165,k*38))*.62;spin('sSh'+(k>0?'R':'L'),[540+k*100,1030],[540+p.dx+k*100,1030+p.drop],r)});inT(()=>spr('sShTop'))};
 if(p.legs!=='sit')LR.forEach(l=>{l.ca();l.th()});
 inT(()=>{sv(()=>{c.translate(540,980);c.scale(1+br*.0016,1+br*.0008);c.translate(-540,-980);spr('sTorso')})});shorts();if(p.hot)LR.forEach(l=>l.hot(p.hot*.92));inT(()=>{spr('sVest')});
 if(p.legs==='sit')LR.forEach(l=>{l.ca();l.th()});
 inT(()=>{sv(()=>{c.transform(1,0,-p.sway*.4,1,p.sway*.4*430,0);spr('sChain')})});
 const arm=k=>{const q=k>0?'R':'L',H=p.hands[q]||{},sh=tor([540+k*320,520+br-(H.up||0)]),t=H.w||tor(H.b||[540+k*425,1022]),el=H.el||ik(sh,t,287,226,(H.bend||1)*-k);const d=M([925,800],k);
  const a0=ang(M([860,520],k),d),a1=ang(sh,el);const wrap=a=>Math.atan2(Math.sin(a),Math.cos(a));
  const hr=H.r!=null?H.r:wrap(ang(el,t)-ang(M([925,800],k),M([965,1022],k)));
  return{f:()=>{place('sUp'+q,M([860,520],k),d,sh,el);place('sFo'+q,d,M([965,1022],k),el,t);if(H.item)H.item(t,hr);spin('sHa'+q,M([965,1022],k),t,hr);if(H.over)H.over(t,hr);spin('sDe'+q,M([850,520],k),sh,wrap(a1-a0)*.55)}}};
 const AR=arm(1),AL=arm(-1);if(!p.armsOver){AR.f();AL.f()}
 inH(()=>{spr('sHead')});face();
 inH(()=>{const m={o:0,f:1,...p.m};mouth(540,594-(m.o>.07?6:0),86,{...m,lw:15,skew:-4});
  [['sBrowL',0,-1],['sBrowR',1,1]].forEach(([n,i,k])=>sv(()=>{c.translate(540+k*88,360+p.brow[i]);c.rotate(k*p.browR[i]);c.translate(-(540+k*88),-360);spr(n)}));sway(()=>spr('sLocks'));spr('sTam')});
 if(p.armsOver){AR.f();AL.f()}
 if(p.sweat)inH(()=>{for(let i=0;i<8;i++){if(i/8>p.sweat)continue;const k=i%2?1:-1,u=(p.t*1.15+i*.29)%1;c.globalAlpha=1-u*u;sweatDrop(540+k*(250+130*u+(i%3)*20),170+(i%4)*60-120*u+190*u*u,1.5,k*.5);c.globalAlpha=1}});
};
// ------------------------------------------------------------------ CHAD
export const chad=(o={})=>{const p={drop:0,dx:0,lean:0,head:[0,0,0],lid:[.5,.2],look:[0,0],brow:[0,0],browR:[0,0],shut:0,m:{},hands:{},legs:'stand',t:0,...o};
 const tor=q=>{const r=p.lean,x=q[0]-540,y=q[1]-1040;return[540+p.dx+x*Math.cos(r)-y*Math.sin(r),1040+p.drop+x*Math.sin(r)+y*Math.cos(r)]},inT=f=>sv(()=>{c.translate(540+p.dx,1040+p.drop);c.rotate(p.lean);c.translate(-540,-1040);f()});
 const leg=k=>{const q=k>0?'R':'L',sit=p.legs==='sit',hip=[540+p.dx+k*(sit?55:52),1085+p.drop],an=[540+k*(sit?105:80),1390],u=clamp(p.drop/170),kn=sit?[540+k*(132+(p.knee||0)*k),1090+p.drop*.95]:[540+p.dx*.5+k*lerp(56,175,u),lerp(1230,1250,u)];
  sv(()=>{c.translate(an[0]-(540+k*60),0);spr('cSh'+q)});place('cCa'+q,M([594,1230],k),M([600,1390],k),kn,an);place('cTh'+q,M([592,1085],k),M([594,1230],k),hip,kn)};
 const arm=k=>{const q=k>0?'R':'L',H=p.hands[q]||{},sh=tor([540+k*176,780]),t=H.w||tor(H.b||[540+k*298,1086]),el=ik(sh,t,160,187,(H.bend||1)*-k),d=M([812,905],k),w=M([838,1086],k);place('cUp'+q,M([716,780],k),d,sh,el);place('cFo'+q,d,w,el,t);const r=H.r!=null?H.r:ang(el,t)-ang(d,w);spin('cHa'+q,w,t,r);spin('cDe'+q,M([700,790],k),tor([540+k*160,790]),0)};
 if(p.legs!=='sit'){leg(1);leg(-1)}arm(1);arm(-1);inT(()=>spr('cBody'));if(p.legs==='sit'){leg(1);leg(-1);arm(1);arm(-1)}
 inT(()=>{c.translate(540+p.head[0],700+p.head[1]);c.rotate(p.head[2]);c.translate(-540,-700);spr('cHead');
  [-1,1].forEach((s,i)=>eyeS(540+s*45,549,.78,{lid:p.lid[i],look:p.look,shut:p.shut,ir:'#3f7a3a',lidC:'#bd8560'}));const m={o:0,f:-1,...p.m};
  if(m.grin){const g=new Path2D('M470,634C510,646 578,644 620,616C626,654 594,686 546,686C504,686 474,668 470,634Z');c.fillStyle='#fbfaf4';c.fill(g);sv(()=>{c.clip(g);line(new Path2D('M466,664Q546,676 626,646M500,636L504,690M530,638L532,690M560,636L562,690M590,626L596,684'),4.5)});line(g,8)}else mouth(540,646,62,{...m,lw:9});
  [-1,1].forEach((s,i)=>sv(()=>{c.translate(540+s*48,518+p.brow[i]);c.rotate(s*p.browR[i]);line(new Path2D('M-27,6C-14,-8 14,-8 27,6'),15)}));
  if(p.tears)for(let i=0;i<6;i++){const k=i%2?1:-1,u=(p.t*.9+i*.17)%1;c.globalAlpha=1-u**4;sweatDrop(540+k*(58+30*u),566+150*u,.75);c.globalAlpha=1}})};
// ------------------------------------------------------------------ PEARL
export const pearl=(o={})=>{const p={head:[0,0,0],lid:[.55,.3],look:[0,0],brow:[0,0],shut:0,m:{},reach:null,lean:0,t:0,...o},br=Math.sin(p.t*2.2)*2;
 const inT=f=>sv(()=>{c.translate(540,1400);c.rotate(p.lean);c.translate(-540,-1400);f()});
 spr('pLegs');spr('pArmL');if(!p.reach)spr('pArmR');spr('pBody');spr('pHandL');if(!p.reach)spr('pHandR');
 if(p.reach){const sh=[724,706],t=p.reach,el=ik(sh,t,195,186,p.bend||-1);place('pUpR',[724,706],[846,858],sh,el);place('pFoR',[846,846],[724,980],el,t);spin('pFistR',[728,975],t,ang(el,t)-PI/2);spin('pDeR',[724,720],[724,722],0)}
 sv(()=>{c.translate(540+p.head[0],610+p.head[1]+br);c.rotate(p.head[2]);c.translate(-540,-610);spr('pHead');
  [-1,1].forEach((s,i)=>{const x=540+s*45,y=466;eyeS(x,y,.84,{lid:p.lid[i],look:p.look,shut:p.shut,lidC:'#c8276f'});const q=x+s*30;line(new Path2D(`M${q-s*2},${y}L${q+s*15},${y-11}M${q-s*8},${y-8}L${q+s*6},${y-21}`),6.5);line(new Path2D(`M${x-27},${434+p.brow[i]+(s<0?0:-8)}C${x-12},${418+p.brow[i]+(s<0?0:-10)} ${x+12},${418+p.brow[i]+(s<0?0:-10)} ${x+27},${432+p.brow[i]+(s<0?0:-8)}`),10)});
  mouth(544,563,40,{f:-.8,lw:6,lip:'#94566c',skew:-5,...p.m})})};

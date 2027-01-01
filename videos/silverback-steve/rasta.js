// Rasta Steve: knitted tam, silver-tipped dreadlocks and a beard on top of the parts in steve.js.  node rasta.js
const S=require('./steve.js'),{C}=S,X=540,fs=require('fs'),path=require('path'),{chromium}=require('playwright');
const RED='#d8322f',GOLD='#f9c22b',GRN='#1f9a4b';let id=0;
const P=(d,f,w=10,o='')=>`<path d="${d}" fill="${f}" stroke="${w?C.ink:'none'}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round" ${o}/>`;
const L=(d,w,c=C.ink,o='')=>`<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" ${o}/>`;
const bz=(p,t)=>{const u=1-t,f=i=>u*u*u*p[0][i]+3*u*u*t*p[1][i]+3*u*t*t*p[2][i]+t*t*t*p[3][i];return[f(0),f(1)]};
/* one dreadlock along a curve: lumpy edges, wrap lines, silver tip, optional gold cuff */
const dread=(p,w,{tip=.72,cuff=0,seed=0}={})=>{const n=46,A=[],B=[],at=t=>{const a=bz(p,Math.max(0,t-.01)),b=bz(p,Math.min(1,t+.01)),q=bz(p,t),l=Math.hypot(b[0]-a[0],b[1]-a[1])||1;return[q,[-(b[1]-a[1])/l,(b[0]-a[0])/l],[(b[0]-a[0])/l,(b[1]-a[1])/l]]};
 const wd=t=>w/2*(1-.22*t)*(1+.09*Math.sin(t*34+seed*2.1))*(t>.94?Math.sqrt(Math.max(0,1-((t-.94)/.06)**2))*.75+.25:1);
 for(let i=0;i<=n;i++){const t=i/n,[q,m]=at(t),h=wd(t);A.push([q[0]+m[0]*h,q[1]+m[1]*h]);B.unshift([q[0]-m[0]*h,q[1]-m[1]*h])}
 const d='M'+[...A,...B].map(q=>q.map(v=>v.toFixed(1)).join(',')).join('L')+'Z',c='d'+id++;
 const band=(a,b,f)=>{const s=[],e=[];for(let i=0;i<=8;i++){const[q,m]=at(a+(b-a)*i/8);s.push([q[0]+m[0]*w,q[1]+m[1]*w]);e.unshift([q[0]-m[0]*w,q[1]-m[1]*w])}return`<path d="M${[...s,...e].map(q=>q.join(',')).join('L')}Z" fill="${f}"/>`};
 let g=P(d,C.fur,0)+`<clipPath id="${c}"><path d="${d}"/></clipPath><g clip-path="url(#${c})">`+band(tip,1.02,C.sil);
 const side=(k,o,col,sw)=>{let s='';for(let i=0;i<=n;i++){const[q,m]=at(i/n);s+=(i?'L':'M')+(q[0]+m[0]*w*k)+','+(q[1]+m[1]*w*k)}return L(s,sw,col,`opacity="${o}"`)};
 g+=side(-.38,.75,C.furD,w*.3)+side(.2,.5,C.furL,w*.16);
 const len=Math.hypot(p[3][0]-p[0][0],p[3][1]-p[0][1]),k=Math.round(len/27);for(let i=1;i<k;i++){const t=(i+.3*Math.sin(i*5+seed))/k,[q,m,f]=at(t),h=w*.5,s=i%2?1:-1,col=t>tip?C.silD:C.furD;g+=L(`M${q[0]+s*m[0]*h-f[0]*5},${q[1]+s*m[1]*h-f[1]*5}Q${q[0]+f[0]*7},${q[1]+f[1]*7} ${q[0]-s*m[0]*h*.35+f[0]*5},${q[1]-s*m[1]*h*.35+f[1]*5}`,5,col)}
 g+='</g>'+P(d,'none',9);
 if(cuff){const[a]=at(cuff),[b]=at(cuff+34/len),t=L(`M${a}L${b}`,w*1.14+16,C.ink,'style="stroke-linecap:butt"')+L(`M${at(cuff+6/len)[0]}L${at(cuff+28/len)[0]}`,w*1.14,C.gold,'style="stroke-linecap:butt"');const[q,m]=at(cuff+17/len);g+=t+L(`M${q[0]+m[0]*w*.3},${q[1]+m[1]*w*.3-5}l0,10`,6,C.goldL)}
 return g};
const mir=p=>p.map(([x,y])=>[2*X-x,y]);
const set=(list)=>list.map(([p,w,o],i)=>dread(p,w,{seed:i,...o})).join('');
const back=()=>{const r=[[[[700,250],[850,300],[880,480],[905,640]],50,{}],[[[690,260],[800,330],[835,540],[850,720]],52,{}],[[[680,300],[770,420],[775,580],[795,700]],50,{}]];return set(r.map(([p,w,o])=>[mir(p),w,o]))+set(r)};
const front=()=>set([
 [[[330,262],[235,330],[205,520],[190,770]],50,{cuff:.55}],[[[350,262],[262,360],[262,560],[262,850]],54,{}],[[[366,270],[300,380],[322,560],[330,760]],46,{cuff:.72,tip:.84}],
 [[[750,262],[845,330],[872,500],[896,740]],50,{}],[[[730,262],[818,360],[816,560],[826,830]],54,{cuff:.62}],[[[714,270],[780,380],[758,560],[752,770]],46,{}]]);
/* slouchy knitted tam: bands follow the brim, stitches are short Vs */
const tam=()=>{const d='M312,262C270,214 262,120 316,48C366,-18 456,-52 556,-50C668,-48 764,2 800,88C828,160 806,224 768,262C700,222 380,222 312,262Z',c='t'+id++,arc=(y,k)=>`M200,${y+k}Q540,${y-k*1.15} 880,${y+k}`;let g=P(d,RED,0)+`<clipPath id="${c}"><path d="${d}"/></clipPath><g clip-path="url(#${c})">`;
 const band=(y,h,k,f)=>L(arc(y,k),h,f,'style="stroke-linecap:butt"');
 g+=band(196,74,38,GRN)+band(122,76,46,GOLD)+band(46,78,54,RED)+band(-32,80,60,C.furD);
 for(let r=0;r<12;r++){const y=226-r*24,k=35+r*2.6;for(let i=0;i<34;i++){const u=(i+(r%2)*.5)/33,x=200+680*u,yy=(1-u)**2*(y+k)+2*u*(1-u)*(y-k*1.15)+u*u*(y+k);g+=L(`M${x-8},${yy-7}L${x},${yy+3}L${x+8},${yy-7}`,4,'#000','opacity=".17"')}}
 for(const[y,k]of[[159,42],[84,50],[7,57]])g+=L(arc(y,k),7);
 g+=`<path d="M700,-60C790,40 800,160 740,300L900,300L900,-60Z" fill="#000" opacity=".26" filter="url(#b18)"/><path d="M330,190C310,110 360,30 450,0C400,50 370,110 372,190Z" fill="#fff" opacity=".3" filter="url(#b9)"/></g>`+P(d,'none',12);
 const b='M298,284C296,256 302,238 318,230C400,192 680,192 762,230C778,238 784,256 782,284C780,300 768,306 754,300C680,268 400,268 326,300C312,306 300,300 298,284Z',e='t'+id++;g+=P(b,C.furD,0)+`<clipPath id="${e}"><path d="${b}"/></clipPath><g clip-path="url(#${e})">`;for(let i=0;i<25;i++){const x=306+i*19.5;g+=L(`M${x},190Q${x+(x-540)*.015},250 ${x+(x-540)*.03},320`,6,'#14151b','opacity=".75"')+L(`M${x+8},190Q${x+8},250 ${x+8},320`,4,C.furL,'opacity=".6"')}
 return g+'</g>'+P(b,'none',11)};
const beard=()=>{const d='M372,560C384,610 400,640 430,662L436,706L466,688L482,742L510,708L540,772L570,708L598,742L614,688L644,706L650,662C680,640 696,610 708,560C700,650 640,668 540,668C440,668 380,650 372,560Z';return P(d,C.sil,10)+L('M470,684L480,712M540,694V738M610,684L600,712M506,680L512,698M574,680L568,698',5,C.silD)};
const bust=o=>back()+S.torso()+S.chain()+S.head(o)+beard()+front()+tam();
module.exports={...S,bust,tam,front,back,beard,dread};
if(require.main===module)(async()=>{const out=process.argv[2]||path.join(__dirname,'steve-rasta-pfp.png'),b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1080}});
 const R=500,k=.845;await p.setContent(`<body style="margin:0"><svg width="1080" height="1080" viewBox="0 0 1080 1080">${S.defs}<defs><clipPath id="round"><circle cx="540" cy="540" r="${R}"/></clipPath><radialGradient id="bg"><stop offset="0" stop-color="#4b98f0"/><stop offset="1" stop-color="#2878dc"/></radialGradient></defs><rect width="1080" height="1080" fill="#fff"/><g clip-path="url(#round)"><rect width="1080" height="1080" fill="url(#bg)"/><g transform="translate(540 130) scale(${k}) translate(-540 0)">${bust()}</g></g></svg>`);await p.screenshot({path:out});await b.close()})();

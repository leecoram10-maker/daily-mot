// Steve's full body, front view: every muscle is its own outlined shape. Parts are separate so they can be posed later.  node body.js out.png
const R=require('./rasta.js'),{C,defs}=R,X=540,path=require('path'),{chromium}=require('playwright');
const K=C.ink,W=12,w=6.5;let id=0;
const P=(d,f,s=W,o='')=>`<path d="${d}" fill="${f}" stroke="${s?K:'none'}" stroke-width="${s}" stroke-linejoin="round" stroke-linecap="round" ${o}/>`;
const L=(d,s=w,c=K,o='')=>`<path d="${d}" fill="none" stroke="${c}" stroke-width="${s}" stroke-linecap="round" stroke-linejoin="round" ${o}/>`;
const sh=(d,c=C.furD,o=.9,b=9)=>`<path d="${d}" fill="${c}" opacity="${o}"${b?` filter="url(#b${b})"`:''}/>`;
const clip=(d,inner)=>{const c='y'+id++;return`<clipPath id="${c}"><path d="${d}"/></clipPath><g clip-path="url(#${c})">${inner}</g>`};
const part=(d,f,inner='',s=W)=>P(d,f,0)+clip(d,inner)+P(d,'none',s);
const mirror=s=>`<g transform="translate(${2*X} 0) scale(-1 1)">${s}</g>`;
/* tapered pen stroke: fat in the middle, pointed at the ends */
const pen=(a,c,b,t=7,f=K)=>{const n=[-(b[1]-a[1]),b[0]-a[0]],l=Math.hypot(...n),u=n.map(v=>v/l*t);return`<path d="M${a}Q${c[0]+u[0]},${c[1]+u[1]} ${b}Q${c[0]-u[0]},${c[1]-u[1]} ${a}Z" fill="${f}" stroke="${f}" stroke-width="2.5" stroke-linejoin="round"/>`};

const arm=(lit,o)=>{const q={};
 const hi=lit?.95:.5,dk=lit?.75:1;
 const up='M806,600C796,690 826,770 866,822L980,812C1010,748 1004,664 962,600Z';
 let g=part(up,C.fur,sh('M900,620C960,700 960,780 930,830L1020,830L1020,600Z',C.furD,dk)+sh('M800,620H980V700C920,720 850,716 800,690Z',K,.5,18)
  +P('M838,668C812,720 826,786 872,812C906,806 922,760 914,706C900,668 862,650 838,668Z',C.fur,w)+sh('M846,690C836,726 842,762 864,782C880,750 882,712 872,688Z',C.furL,hi)+sh('M896,690C908,740 900,780 880,806C912,800 926,750 914,706Z',C.furD,.9,4)+pen([940,690],[976,740],[960,800],5));
 q.up=g;g='';const fo='M862,800C840,866 868,960 914,1034L1014,1028L1032,1004L1022,972L1054,980L1040,934L1070,934L1050,884C1046,842 1026,806 988,780C944,752 884,758 862,800Z';
 g+=part(fo,C.fur,sh('M960,770C1010,850 1000,960 960,1040L1090,1040L1090,770Z',C.furD,dk)+sh('M876,820C866,870 880,920 906,960C916,900 914,850 904,806Z',C.furL,hi)+pen([918,786],[956,850],[934,942],6)+pen([968,800],[1006,866],[984,956],5)+pen([900,962],[912,1000],[930,1018],4)+L('M1012,886L1026,912M1002,930L1012,952',5,C.furD)
  +sh('M850,752H1010V796C960,776 900,780 856,812Z',K,.45,9));
 q.fo=g;g='';// hand
 const bk='M916,1020C892,1052 892,1096 910,1124L1016,1126C1034,1092 1034,1050 1012,1016C980,1004 944,1006 916,1020Z';
 [[922,0],[948,7],[974,6],[999,-2]].reverse().forEach(([x,y])=>{const f=`M${x-15},1100C${x-18},1130 ${x-16},${1166+y} ${x-6},${1177+y}C${x+6},${1183+y} ${x+17},${1170+y} ${x+17},1146L${x+16},1100Z`;g+=part(f,C.skinD,sh(`M${x-12},1112V${1140+y}H${x-3}V1112Z`,C.skinL,lit?.8:.4,4),9)+L(`M${x-9},${1150+y}Q${x},${1156+y} ${x+10},${1149+y}`,4.5)});
 g+=part(bk,C.skinD,sh('M980,1010C1010,1060 1000,1110 990,1130L1050,1130L1050,1010Z','#4c4f5b',.9)+sh('M920,1036C910,1064 914,1090 922,1104C944,1080 950,1050 944,1030Z',C.skinL,lit?.7:.35)+pen([952,1092],[950,1070],[956,1050],4)+pen([980,1094],[980,1072],[982,1054],4)+`<path d="M900,1000H1030V1030C990,1020 940,1022 900,1038Z" fill="${K}" opacity=".45" filter="url(#b4)"/>`,10);
 g+=part('M914,1040C884,1050 868,1086 872,1120C876,1142 898,1146 908,1128C914,1112 924,1098 930,1080C934,1060 930,1040 914,1040Z',C.skinD,sh('M890,1074C882,1092 880,1110 884,1124L896,1116C896,1100 902,1086 908,1076Z',C.skinL,lit?.8:.4,4),9);
 q.ha=g;g='';// boulder shoulder with the silver mantle
 const de='M736,440C790,394 912,392 956,462C996,536 990,628 938,690C900,716 842,708 812,668C776,622 728,520 736,440Z';
 g+=part(de,C.fur,sh('M910,420C960,520 930,640 870,720L1020,720L1020,420Z',C.furD,dk)+sh('M800,560C806,610 830,650 860,668C870,630 850,590 830,560Z',C.furL,hi)
  +P('M700,380H1060V640L984,584L940,566L930,632L898,574L874,628L852,566L818,604L806,556L774,612L752,548L700,570Z',C.sil,9)+sh('M930,400C980,470 984,540 960,600L1020,600L1020,400Z',C.silD,lit?.45:.85)+sh('M776,436C820,410 890,410 920,440C880,446 820,456 790,486Z',C.silL,lit?1:.75)+L('M846,486L850,522M890,490L896,528M932,500L938,532M806,490L806,514',5,C.silD)
  );
 q.de=g;return o?q:q.up+q.fo+q.ha+q.de};

const leg=(lit,o)=>{const q={};const hi=lit?.9:.45,dk=lit?.75:1;
 const ca='M612,1196C586,1256 606,1318 640,1372L738,1372C768,1326 786,1258 764,1196Z';
 let g='';
 // foot: thumb-like big toe on the inside, three knuckly toes
 const ft='M642,1352C622,1380 612,1402 618,1428C650,1446 760,1448 792,1426C796,1396 764,1374 740,1350Z';
 [[772,1438,22],[738,1448,24],[700,1452,25]].forEach(([x,y,r])=>{g+=part(`M${x-r},${y-26}C${x-r-5},${y+6} ${x-r+6},${y+20} ${x},${y+20}C${x+r-4},${y+20} ${x+r+6},${y+4} ${x+r},${y-26}Z`,C.skinD,sh(`M${x-r},${y-26}H${x+2}V${y}H${x-r}Z`,C.skinL,lit?.6:.3,9),9)+L(`M${x-9},${y+9}Q${x},${y+2} ${x+10},${y+9}`,4.5)});
 g+=part(ft,C.skinD,sh('M720,1350C770,1380 780,1420 770,1450H820V1350Z','#4c4f5b',.9)+sh('M650,1380C640,1400 640,1410 644,1420C670,1400 690,1390 700,1372Z',C.skinL,lit?.7:.35)+pen([702,1426],[700,1410],[704,1394],4)+pen([742,1422],[738,1408],[738,1392],4)+`<path d="M600,1340H800V1378C740,1368 680,1370 620,1388Z" fill="${K}" opacity=".45" filter="url(#b4)"/>`,10);
 g+=part('M640,1384C604,1392 580,1418 578,1446C584,1468 616,1470 634,1452C656,1440 672,1424 668,1402C664,1386 652,1382 640,1384Z',C.skinD,sh('M606,1412C594,1424 590,1436 592,1446L620,1434L640,1404Z',C.skinL,lit?.7:.35,4),9)+L('M588,1446Q598,1438 608,1444',4.5);
 q.ft=g;g='';g+=part(ca,C.fur,sh('M700,1190C750,1260 730,1330 700,1380H800V1190Z',C.furD,dk)+sh('M628,1236C620,1280 634,1316 654,1340C664,1300 662,1260 654,1232Z',C.furL,hi)+pen([688,1262],[708,1306],[694,1362],6)+pen([750,1232],[752,1286],[726,1330],5)+sh('M590,1180H780V1236C720,1250 650,1250 590,1230Z',K,.5,9));
 q.ca=g;g='';const th='M572,1060C562,1120 580,1196 606,1226C640,1250 736,1252 766,1222C790,1180 796,1130 780,1090L740,1050Z';
 g+=part(th,C.fur,sh('M720,1040C760,1120 750,1200 720,1250H820V1040Z',C.furD,dk)+sh('M600,1146C600,1180 612,1200 628,1206C640,1180 640,1160 634,1140Z',C.furL,hi)+sh('M560,1040H800V1146H560Z',K,.55,9)
  +L('M602,1150C610,1196 640,1214 668,1196C680,1180 684,1160 684,1146')+L('M684,1146C690,1182 716,1210 744,1196C762,1180 770,1160 772,1140')+L('M640,1222C666,1206 706,1206 736,1220'),W);
 q.th=g;return o?q:q.ft+q.ca+q.th};

const abs=(ink,hi,sw=w)=>{const r=(x,y,a,b,t=0)=>{const q=18;return`M${x+q},${y+t}H${x+a-q}Q${x+a},${y} ${x+a},${y+q}V${y+b-q}Q${x+a-2},${y+b} ${x+a-q},${y+b}H${x+q}Q${x},${y+b} ${x},${y+b-q}V${y+q}Q${x},${y+t} ${x+q},${y+t}Z`};let g='';
 for(const s of[0,1]){let h='';[[700,78,66],[768,76,64],[834,72,66]].forEach(([y,a,b])=>{h+=L(r(543,y,a,b),sw,ink)+(hi?sh(`M${s?560:554},${y+12}h${a-36}v${16}h-${a-36}Z`,hi,s?.95:.5,4):'')});
  h+=L('M634,716C660,700 690,694 712,700C704,722 676,738 640,740M636,764C664,744 694,738 716,740C706,768 676,786 640,790M632,812C660,796 684,786 706,784',sw,ink)+L('M628,842C632,880 620,910 604,930',sw,ink);g+=s?mirror(h):h}return g};

const torso=()=>{const H='M540,330C610,334 650,372 720,408C790,430 840,520 832,640C828,730 760,800 712,862C698,900 700,930 716,980L364,980C380,930 382,900 368,862C320,800 252,730 248,640C240,520 290,430 360,408C430,372 470,334 540,330Z';
 const both=s=>s+mirror(s);
 let g=part(H,C.fur,both(sh('M780,620C800,720 740,820 700,900L860,900L860,620Z',C.furD,.95,18)+pen([806,690],[770,770],[728,826],6)+pen([790,660],[766,716],[736,752],5))
  // skin down the front
  +P('M540,640L720,640C742,720 724,810 700,870C694,910 700,950 706,990H374C380,950 386,910 380,870C356,810 338,720 360,640Z',C.skin,w)+both(sh('M650,660C740,720 700,860 690,990H760V640Z',C.skinD,.9,18))+abs(K,C.skinL)+sh('M350,640H730V716C640,706 440,706 350,716Z',K,.5,9)
  // silver traps
  +both(P('M540,320H740V450L712,436L704,470L668,442L648,478L616,446L590,476L570,446L540,470Z',C.sil,8)+L('M672,412L690,426M630,400L642,420',5,C.silD)));
 const pec='M542,478C600,444 704,440 782,474C824,520 826,604 784,652C726,700 598,700 542,656Z',p=(lit)=>part(pec,C.skin,sh('M560,640C650,660 760,640 820,540L840,720H540Z',C.skinD,.95,9)+sh('M760,460C800,540 790,620 740,680L850,690V460Z',C.skinD,lit?.5:1,18)+sh('M590,506C650,476 720,484 750,520C690,520 620,530 580,566Z',C.skinL,lit?1:.65,9)+pen([800,560],[768,580],[744,612],4),9);
 g+=p(0)+mirror(p(1))+pen([540,474],[540,570],[540,668],6);
 return g};

const vest=()=>{const d='M628,412C650,520 640,660 622,742C606,800 574,822 540,822C506,822 474,800 458,742C440,660 430,520 452,412L412,400C400,520 408,640 392,752C380,830 376,880 360,958C470,972 610,972 720,958C704,880 700,830 688,752C672,640 680,520 668,400Z';
 return `<g opacity=".4" filter="url(#b4)" transform="translate(6 12)">${clip('M248,400H832V960H248Z',P(d,K,0))}</g>`+part(d,C.vest,sh('M640,400C670,560 700,700 690,980H780V400Z',C.vestD,.75,9)+sh('M404,770C394,840 388,900 386,950L424,954C418,880 420,800 430,730Z',C.vestL,.95,9)+sh('M424,410C420,500 412,600 400,680L414,680C430,600 436,500 440,410Z',C.vestL,.9,4)+abs(C.vestD,null,6)+sh('M334,930H746V970H334Z',C.vestD,.8,9)+L('M644,420C664,530 654,668 636,748C618,812 578,838 540,838C502,838 462,812 444,748C426,668 416,530 436,420',4.5,C.vestD))};

const shorts=()=>{const d='M362,936H718C758,980 800,1060 806,1126C760,1148 640,1154 580,1140C572,1108 560,1086 540,1078C520,1086 508,1108 500,1140C440,1154 320,1148 274,1126C280,1060 322,980 362,936Z',f='#23252e';
 const s=x=>['#1f9a4b','#f9c22b','#d8322f'].map((c,i)=>L(`M${690+i*15},930C${738+i*15},1000 ${752+i*15},1060 ${754+i*17},1160`,15,c,'style="stroke-linecap:butt"')).join('');const both=q=>q+mirror(q);
 return part(d,f,both(s()+L('M683,930C730,1000 744,1060 746,1160',5)+L('M729,930C776,1000 792,1060 798,1160',5))+sh('M660,960C700,1020 690,1100 680,1160H840V930H700Z',K,.3,18)+sh('M380,990C350,1040 330,1080 326,1120C370,1110 400,1040 410,990Z','#4b4e5c',.9,9)+both(pen([560,980],[596,1010],[660,1014],4)+pen([552,1078],[580,1050],[596,1016],4)),W)
  +part('M366,918C450,930 630,930 714,918L724,956C630,972 450,972 356,956Z','#30333f',[...Array(28)].map((_,i)=>L(`M${346+i*14.4},910V976`,4,K,'opacity=".6"')).join(''),9)+L('M530,960C520,990 516,1004 518,1020M550,960C560,984 566,996 562,1014',7,C.vest)+L('M530,960C520,990 516,1004 518,1020',0)};

const thick=s=>s.replace(/stroke-width="([\d.]+)"/g,(m,v)=>{v=+v;return`stroke-width="${v>=9&&v<=12?v*1.5:v>=5&&v<9?v*1.15:v}"`});
const HK=.51,HY=70;
const head=o=>`<g transform="translate(540 ${HY}) scale(${HK}) translate(-540 0)">`;
const steve=o=>head()+thick(R.back())+'</g>'+leg(0)+mirror(leg(1))+torso()+shorts()+vest()+arm(0)+mirror(arm(1))
 +`<g transform="translate(540 -128) scale(.84) translate(-540 0)">${R.chain()}</g>`
 +`<ellipse cx="540" cy="436" rx="130" ry="34" fill="${K}" opacity=".4" filter="url(#b9)"/>`+head()+thick(R.head(o)+R.beard()+R.front()+R.tam())+'</g>';
module.exports={HK,HY,steve,arm,leg,torso,vest,shorts,P,L,sh,clip,part,mirror,pen,thick,get room(){return room}};

const room=()=>`<defs><filter id="bb" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="11"/></filter><linearGradient id="fl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b9c4d2"/><stop offset="1" stop-color="#d3d9e2"/></linearGradient></defs><rect x="-200" y="-200" width="1480" height="1900" fill="#dfe8f2"/><g filter="url(#bb)"><rect x="-200" y="700" width="1480" height="330" fill="#a9c0dc"/><rect x="-160" y="120" width="420" height="470" fill="#fafcfe"/><rect x="330" y="120" width="420" height="470" fill="#fafcfe"/><rect x="820" y="120" width="500" height="470" fill="#fafcfe"/><path d="M20,120H110L-20,590H-110ZM520,120H600L470,590H390ZM1060,120H1150L1020,590H930Z" fill="#e6eef6"/>
 <g stroke="#c9c8c6" stroke-width="26" fill="none"><path d="M-60,1080V330H190V1080M-60,620H190"/></g><circle cx="-50" cy="620" r="74" fill="#dd8f8a"/><circle cx="200" cy="620" r="74" fill="#86a8d8"/><g fill="#c9ced6"><rect x="880" y="760" width="380" height="18"/><rect x="880" y="860" width="380" height="18"/><rect x="880" y="960" width="380" height="18"/></g><g fill="#7d8796">${[0,1,2].map(r=>[0,1,2,3,4].map(i=>`<circle cx="${920+i*78}" cy="${738+r*100}" r="23"/>`).join('')).join('')}</g></g>
 <rect x="-200" y="1030" width="1480" height="700" fill="url(#fl)"/><g stroke="#e8edf3" stroke-width="3" opacity=".8"><path d="M-200,1110H1280M-200,1220H1280M-200,1370H1280M-200,1560H1280M540,1030V1700M380,1030L180,1700M700,1030L900,1700M220,1030L-200,1640M860,1030L1280,1640"/></g>`;
if(require.main===module)(async()=>{const out=process.argv[2]||path.join(__dirname,'steve-body.png'),b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1440},deviceScaleFactor:+process.argv[3]||1});
 await p.setContent(`<body style="margin:0"><svg width="1080" height="1440" viewBox="-60 20 1200 1600">${defs}${room()}<ellipse cx="560" cy="1446" rx="360" ry="52" fill="#3c4350" opacity=".5" filter="url(#b18)"/><ellipse cx="540" cy="1452" rx="250" ry="24" fill="#22262f" opacity=".55" filter="url(#b9)"/>${steve()}</svg>`);await p.screenshot({path:out});await b.close()})();

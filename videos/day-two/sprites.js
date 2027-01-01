// Draws every cut-out part once as a PNG + sprites.json (name -> where it sits in character space)
const D='../silverback-steve/',S=require(D+'steve.js'),R=require(D+'rasta.js'),B=require(D+'body.js'),Ca=require(D+'cast.js');
const {P,L,sh,part,mirror,pen,clip,thick,HK,HY}=B,{C,defs}=R,{limb,shift,F,E}=Ca,K=C.ink,fs=require('fs'),{chromium}=require('playwright');
const out={};const add=(n,svg,box,k=1.5)=>{out[n]={svg,box,k}};
const two=(n,f,box,k)=>{add(n+'R',f(0),box,k);add(n+'L',mirror(f(1)),[1080-box[0]-box[2],box[1],box[2],box[3]],k)};
// ---------------- Steve (head parts in head space, body parts in body space)
add('sBackLocks',thick(R.back()),[130,200,820,620],1.3);
add('sHead',thick(S.head({bare:1})+R.beard()),[230,60,620,740],1.3);
add('sLocks',thick(R.front()),[130,230,820,660],1.3);
add('sTam',thick(R.tam()),[230,-90,620,420],1.3);
{const br=thick(S.head({bare:'brow'}));add('sBrowR',br,[520,310,220,120],1.5);add('sBrowL',`<g transform="translate(1080 0) scale(-1 1)">${br}</g>`,[340,310,220,120],1.5)}
const A=[B.arm(0,1),B.arm(1,1)],G=[B.leg(0,1),B.leg(1,1)];
two('sUp',l=>A[l].up,[790,580,240,260]);two('sFo',l=>A[l].fo,[830,740,260,310]);two('sHa',l=>A[l].ha,[850,990,200,220]);two('sDe',l=>A[l].de,[720,380,290,340]);
two('sTh',l=>G[l].th,[550,1030,260,230]);two('sCa',l=>G[l].ca,[580,1170,210,220]);two('sFt',l=>G[l].ft,[560,1330,260,160]);
const hot=s=>s.split(C.furD).join('#9c1512').split(C.furL).join('#ff8d6e').split(C.fur).join('#e0382c');
two('hTh',l=>hot(G[l].th),[550,1030,260,230]);
add('sTorso',B.torso(),[220,310,640,690]);add('sVest',B.vest(),[300,380,480,600]);add('sShorts',B.shorts(),[250,900,580,270]);
{const s=B.shorts();add('sShR',clip('M541,1000H860V1200H541Z',s),[530,990,310,180]);add('sShL',clip('M539,1000H220V1200H539Z',s),[240,990,310,180]);add('sShTop',clip('M220,880H860V1046H220Z',s),[300,890,480,170])}
add('sChain',`<g transform="translate(540 -128) scale(.84) translate(-540 0)">${R.chain()}</g>`,[390,410,300,190]);
// ---------------- Chad
{const c=Ca.chad(1),a=[c.arm(0),c.arm(1)];['cUp','cFo','cDe'].forEach((n,i)=>two(n,l=>a[l][i],[[640,710,210,240],[750,840,140,280],[630,710,160,170]][i]));
 two('cHa',c.hand,[770,1050,140,160]);add('cBody',c.body,[330,670,420,510]);add('cHead',c.head,[630-360,350,540,370],2);
 const leg=(a,b)=>l=>{const t=a;return part(limb(t),'#23252e',sh(shift(t,.6,0,.5),'#111319',.9)+sh(shift(t,-.4,0,.18),'#565a69',l?.95:.5,4),11)};
 two('cTh',leg([[590,1080,44],[596,1170,36],[594,1236,29]]),[530,1030,130,240]);two('cCa',leg([[594,1222,28],[602,1300,30],[600,1390,19]]),[550,1190,110,225]);
 two('cSh',()=>part('M566,1372C562,1404 560,1424 562,1448H690C704,1448 708,1420 690,1408C664,1396 644,1390 636,1368Z','#f4f6f8',sh('M640,1380C690,1400 700,1430 690,1450H720V1370Z','#b9c2cc')+L('M640,1398L618,1410M656,1406L636,1420',6,F.o)+`<path d="M550,1432H720V1460H550Z" fill="${F.v}"/>`+L('M556,1432H706',6),11),[545,1355,170,110])}
// ---------------- Pearl
{const p=Ca.pearl(1),q=Ca.pearl(2);add('pLegs',p.legs,[360,380,360,1090]);add('pBody',p.body,[330,570,420,550]);add('pHead',p.head,[360,210,360,600],2);
 two('pArm',l=>p.arm(l),[640,640,270,370]);two('pHand',()=>p.hand(),[620,940,150,130]);const a=[q.arm(0),q.arm(1)];['pUp','pFo','pDe'].forEach((n,i)=>two(n,l=>a[l][i],[[660,650,240,270],[680,790,220,220],[645,645,160,160]][i]));
 const fist=part('M700,970C690,1000 690,1040 706,1056L752,1058C768,1040 768,1000 756,968Z',C.skinD,sh('M735,960H780V1070H745Z','#4c4f5b')+pen([716,1054],[714,1034],[716,1016],3)+pen([732,1056],[732,1036],[732,1016],3)+pen([746,1054],[748,1034],[746,1016],3),9)+L('M700,974H756',24)+L('M700,974H756',12,C.gold);two('pFist',()=>fist,[675,945,110,125])}
// ---------------- props
const W='#14151b',pl=(r,c,d)=>`<ellipse cx="0" cy="0" rx="26" ry="${r}" fill="${c}" stroke="${W}" stroke-width="10"/><path d="M8,${-r*.7}Q16,0 8,${r*.7}" stroke="${d}" stroke-width="7" fill="none" stroke-linecap="round"/>`;
const at=(x,y,s)=>`<g transform="translate(${x} ${y})">${s}</g>`;
{const big=[0,30,60].map(d=>at(-620-d,0,pl(185,'#d8322f','#ff8f86'))+at(620+d,0,pl(185,'#d8322f','#ff8f86'))).reverse().join('')+at(-716,0,pl(130,'#2b62c9','#86b0ff'))+at(716,0,pl(130,'#2b62c9','#86b0ff'));
 add('bar',L('M-800,0H800',30)+L('M-800,-1H800',15,'#dfe4ea')+big,[-830,-200,1660,400],1.2);
 add('bar2',L('M-420,0H420',28)+L('M-420,-1H420',14,'#dfe4ea')+[-1,1].map(s=>at(s*340,0,pl(120,'#2b62c9','#86b0ff'))+at(s*370,0,pl(85,'#f9c22b','#fff0a8'))).join(''),[-450,-140,900,280],1.2)}
const roll=at(0,0,L('M-10,-70V-10',26)+L('M-10,-70V-10',12,'#aab4c0')+part('M-64,-46H64C84,-46 84,46 64,46H-64C-84,46 -84,-46 -64,-46Z','#fbfcfe',sh('M-84,14H84V60H-84Z','#b9c4d2'),11)+P('M64,-46C84,-46 84,46 64,46C46,46 46,-46 64,-46Z','#e4eaf1',8)+P(E(64,0,7,14),'#b98d5e',6)+part('M-64,30V128L-46,120L-28,130L-10,120L8,130L26,120L44,128V40Z','#fbfcfe',sh('M-64,40H50V60H-64Z','#b9c4d2'),9));
add('roll',roll,[-110,-100,220,250],2);
add('plate',part('M-44,-44H44V44H-44Z','#cdd6e0',sh('M10,-44H44V44H10Z','#97a3b2'),10)+`<circle cx="-26" cy="-26" r="6" fill="${W}"/><circle cx="26" cy="26" r="6" fill="${W}"/>`,[-60,-60,120,120],2);
add('hole',`<path d="M-40,-30L-10,-44L20,-34L46,-40L40,0L50,34L14,30L-12,46L-44,30L-34,0Z" fill="#5b6574" stroke="${W}" stroke-width="8" stroke-linejoin="round"/>`+L('M46,-40L74,-66M-44,30L-76,48M50,34L72,62M-40,-30L-62,-58',6),[-90,-80,180,160],2);
// toilet, front on: cistern behind, bowl between the legs
add('cistern',part('M370,820H710C722,820 728,828 726,842L716,1060H364L354,842C352,828 358,820 370,820Z','#f4f7fa',sh('M640,820H740V1070H650Z','#b7c2cf')+sh('M376,840H400L404,1050H384Z','#fff'),12)+part('M346,786H734V826H346Z','#fbfdff',sh('M640,780H740V830H640Z','#b7c2cf'),12)+P(E(540,792,26,10),'#c9d2dc',7),[330,760,420,320]);
add('bowl',part('M372,1130C372,1230 420,1300 470,1330L462,1448H618L610,1330C660,1300 708,1230 708,1130Z','#f4f7fa',sh('M600,1130C640,1230 590,1320 590,1450H720V1130Z','#b7c2cf')+sh('M396,1150C404,1220 430,1270 462,1300L476,1290C446,1250 430,1200 424,1150Z','#fff'),12)+part('M346,1096C346,1070 734,1070 734,1096C742,1130 720,1146 540,1146C360,1146 338,1130 346,1096Z','#fbfdff',sh('M620,1080H740V1150H640Z','#b7c2cf'),12),[330,1060,420,410]);
// piano with Steve's hat on
add('piano',part('M-230,-150H170C240,-150 250,-60 200,-40C180,-30 200,10 230,20V60H-230Z','#2b2431',sh('M100,-160H260V70H130Z','#151019')+sh('M-210,-136H60V-116H-210Z','#6c5b78'),13)+part('M-250,20H170V74H-250Z','#fbfaf4',[...Array(13)].map((_,i)=>L(`M${-250+i*32},20V74`,4)+(i%7===2||i%7===6?'':`<path d="M${-262+i*32+12},20h20v32h-20z" fill="${W}"/>`)).join(''),12)+[[-200,74],[140,74]].map(([x,y])=>part(`M${x-20},${y}H${x+20}L${x+12},${y+110}H${x-12}Z`,'#2b2431','',11)).join('')
 +part('M-250,-160L-230,-280C-120,-330 80,-320 200,-150Z','#3a3142',sh('M0,-320C100,-290 160,-220 200,-150H40Z','#1b1520')+sh('M-216,-270C-140,-300 -40,-300 20,-280L-210,-240Z','#7c6a89'),12)+`<g transform="translate(-60 -318) rotate(-8) scale(.42) translate(-540 -250)">${thick(R.tam())}</g>`,[-290,-480,560,690],1.5);
add('plane',part('M-320,-10C-320,-60 -250,-76 -180,-76H190C280,-70 330,-34 336,0C330,30 260,44 180,44H-220C-290,40 -320,20 -320,-10Z','#fbfdff',sh('M-320,10H340V60H-320Z','#aebccc')+`<path d="M-330,-2H340V14H-330Z" fill="#d8322f"/>`+[...Array(7)].map((_,i)=>P(E(-150+i*44,-34,12,14),'#6fb7ea',6)).join('')+P('M224,-56C270,-50 300,-34 308,-20H230Z','#6fb7ea',7),13)+part('M-310,-50L-360,-190H-300L-220,-72Z','#f9c22b',sh('M-300,-190H-280L-210,-70H-250Z','#c98510'),12)+part('M-40,20L-170,170H-90L90,26Z','#c9d4e0',sh('M0,20L-110,170H-80L90,30Z','#93a1b2'),12),[-380,-210,740,400],1.5);
// ---------------- full backgrounds (1300x2120, screen sized with a margin of 110,100)
const tile=(c,l)=>`<rect width="1300" height="2120" fill="${c}"/><g stroke="${l}" stroke-width="5">${[...Array(12)].map((_,i)=>`<path d="M0,${i*130+20}H1300"/>`).join('')}${[...Array(11)].map((_,i)=>[...Array(12)].map((_,j)=>`<path d="M${i*130+(j%2)*65},${j*130+20}v130"/>`).join('')).join('')}</g>`;
const floor=y=>`<rect y="${y}" width="1300" height="${2120-y}" fill="#c3ccd8"/><path d="M0,${y}H1300" stroke="${W}" stroke-width="10"/><g stroke="#dde4ec" stroke-width="5">${[70,170,310].map(d=>`<path d="M0,${y+d}H1300"/>`).join('')}${[-3,-2,-1,0,1,2,3].map(i=>`<path d="M${650+i*190},${y+5}L${650+i*420},2120"/>`).join('')}</g>`;
const wall=(x,f)=>part(f?`M${x},0H1300V2400H1180L${x},1660Z`:`M0,0H${x}V1660L120,2400H0Z`,'#5d86b8',f?sh(`M${x},0H${x+50}V2120H${x}Z`,'#38598a',.9)+sh('M1230,0H1250V2120H1230Z','#a8c6e8',.7):sh(`M${x-60},0H${x}V2120H${x-60}Z`,'#38598a',.9)+sh('M50,0H70V2120H50Z','#a8c6e8',.7),13);
add('bgCub',tile('#e6edf4','#cfdae6')+floor(1640)+wall(120,0)+wall(1180,1)+sh('M120,0H1180V160H120Z','#9fb0c6',.5,18),[0,0,1300,2120],1);
add('bgCubPlain',tile('#e6edf4','#cfdae6')+floor(1640)+sh('M0,0H1300V160H0Z','#9fb0c6',.5,18),[0,0,1300,2120],1);
add('wallMid',part('M-34,0H34V2120H-34Z','#5d86b8',sh('M6,0H34V2120H6Z','#38598a',.9)+sh('M-22,0H-10V2120H-22Z','#a8c6e8',.7),13),[-50,0,100,2120],1);
add('door',part('M-390,0H390V1000H-390Z','#e2703a',sh('M250,0H390V1000H290Z','#b34d1d')+sh('M-360,30H-320V970H-360Z','#ffab7c')+L('M-330,60H330V940H-330Z',6,'#b34d1d'),14)+part(E(300,520,34,34),'#dfe6ee',sh('M300,480H340V560H310Z','#9aa7b6'),11)+P('M284,512H316V528H284Z','#d8322f',6)+part('M-120,180H120V290H-120Z','#14151b','',0)+Ca.text('IN USE',0,258,58,'#f9c22b'),[-410,-15,820,1030],1.4);
add('frame',part('M-480,-60H480V0H-480Z','#5d86b8',sh('M-480,-24H480V0H-480Z','#38598a'),13)+[-1,1].map(s=>part(`M${s*435-45},0h90v1200h-90Z`,'#5d86b8',sh(`M${s*435+10},0h40v1200h-40Z`,'#38598a'),13)).join(''),[-500,-80,1000,1300],1.2);
add('mensDoor',part('M-420,0H420V1500H-420Z','#2f9c8f',sh('M290,0H420V1500H320Z','#1b6f65')+sh('M-390,30H-350V1470H-390Z','#8fe0d6')+L('M-350,80H350V1420H-350Z',6,'#1b6f65'),14)+part('M-170,260H170V420H-170Z','#fbfaf4','',11)+Ca.text('MEN',0,384,128,'#14151b')+part('M290,760H350V900H290Z','#dfe6ee','',10),[-440,-15,880,1530],1.1);
add('gym',B.room(),[0,0,1060,1690],1.3);
add('washroom',tile('#e9f0f6','#d3dde8')+floor(1640)+[0,1].map(i=>at(i?1180:120,300,part('M-240,0H240V1180H-240Z','#e2703a',sh('M140,0H240V1180H160Z','#b34d1d')+sh('M-216,20H-186V1160H-216Z','#ffab7c'),13)+`<path d="M-240,1180H240V1340H-240Z" fill="#6b7686" opacity=".55"/>`)).join(''),[0,0,1300,2120],1);
add('sky',`<defs><linearGradient id="sk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5fb2f2"/><stop offset="1" stop-color="#d9f0ff"/></linearGradient></defs><rect width="1300" height="2120" fill="url(#sk)"/>`+[[240,760],[1000,980],[420,1240]].map(([x,y])=>at(x,y,`<g fill="#fff" opacity=".9"><circle r="70"/><circle cx="80" cy="14" r="56"/><circle cx="-80" cy="18" r="50"/><rect x="-130" y="10" width="270" height="60" rx="30"/></g>`)).join('')
 +part('M0,520H330V2120H0Z','#d9a26d',sh('M250,520H330V2120H270Z','#a8703f')+[700,1100,1400].map(y=>P(`M60,${y}H200V${y+190}H60Z`,'#8fd0f5',9)).join(''),13)+part('M300,560H560V600H300Z','#8d96a3','',12)+L('M320,560V450M380,560V450M440,560V450M500,560V450M550,560V450M310,450H560',14)+`<rect y="1760" width="1300" height="360" fill="#8b95a3"/><path d="M0,1760H1300" stroke="${W}" stroke-width="12"/>`,[0,0,1300,2120],1);
(async()=>{fs.mkdirSync('sprites',{recursive:true});const b=await chromium.launch(),only=process.argv[2]&&new RegExp(process.argv[2]),N=Object.keys(out),names=N.filter(n=>!only||only.test(n));
 await Promise.all([0,1,2,3].map(async w=>{for(const k of[...new Set(names.map(n=>out[n].k))]){const p=await b.newPage({deviceScaleFactor:k});for(const n of names.filter((n,i)=>i%4===w&&out[n].k===k)){const{svg,box:[x,y,W2,H]}=out[n];await p.setViewportSize({width:W2,height:H});await p.setContent(`<style>body{margin:0}</style><svg style="display:block" width="${W2}" height="${H}" viewBox="${x} ${y} ${W2} ${H}">${defs}${svg}</svg>`);await p.screenshot({path:`sprites/${n}.png`,omitBackground:true})}await p.close()}}));
 fs.writeFileSync('sprites.json',JSON.stringify(Object.fromEntries(N.map(n=>[n,out[n].box]))));await b.close();console.log(names.length,'sprites')})();

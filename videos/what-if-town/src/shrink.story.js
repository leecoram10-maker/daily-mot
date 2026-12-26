import{curve}from'./mathx.js';
export const DUR=62.6,CRASH=61.4;const lh=curve([[0,180],[1.2,180],[4,160],[8,112],[13,66],[18,42],[22,28],[27,14],[33,5.6],[38,3],[45,1.1],[50,.56],[55,.34],[61.4,.2],[63,.2]].map(([t,h])=>[t,Math.log(h)]));
export const HT=t=>Math.exp(lh(Math.max(0,Math.min(62,t))));export const SC=t=>HT(t)/180;
/* walk: apparent speed is even inside a leg, so real speed falls as you shrink */
const WP=[[0,0,1.3],[4,0,1.3],[8,.12,.35],[13,.72,-.42],[18,.95,-1.35],[20.6,1,-1.95],[24.4,1.0,-1.96],[33,1.44,-3.0],[35,1.6,-3.1],[41.6,1.626,-3.15],[45.4,1.5,-3.125],[50.2,1.4568,-3.1105],[53,1.4475,-3.1101],[64,1.4445,-3.11]];
export const BIS=[1.445,0,-3.11];const Q=120,I=[0],DS=[0];for(let i=1;i<64*Q;i++)I.push(I[i-1]+SC(i/Q)/Q);const at=(A,t)=>{const f=Math.max(0,Math.min(A.length-1.01,t*Q)),i=f|0;return A[i]+(A[i+1]-A[i])*(f-i)};
export const pos=t=>{let i=0;while(i<WP.length-2&&t>WP[i+1][0])i++;const[a,x,z]=WP[i],[b,X,Z]=WP[i+1],u=(at(I,t)-at(I,a))/(at(I,b)-at(I,a));return[x+(X-x)*u,z+(Z-z)*u]};
for(let i=1;i<63*Q;i++){const a=pos((i-1)/Q),b=pos(i/Q);DS.push(DS[i-1]+Math.min(6.5,Math.hypot(a[0]-b[0],a[1]-b[1])/SC(i/Q)*Q)/Q)}export const dist=t=>at(DS,t);export const spd=t=>(dist(t+.12)-dist(Math.max(0,t-.12)))/.24;
export const SLAM=[29.9,31.5],SWIPE=[36.4,37.9,39.3,40.5];
export const TITLE=['What if you never','stopped {r:shrinking}?'];
export const CAPS=[[4.2,6.4,'Sleeves are a bit {y:long}.'],[8.4,10.6,"Can't reach {y:the kettle}."],[14.9,17.2,"That's where {y:the gum} went."],[18.9,20.8,'The cat looks {y:different}.'],[21.6,23.8,'So do {r:you}.'],[25.2,27.2,"He's just {y:playing}."],[30.3,32.3,"He's {r:not playing}."],[34.8,36.6,'Under the fridge. {y:Safe}.'],[38.2,40.2,'He can {r:wait}.'],[41.7,43.8,'At least you found {y:2p}.'],[46.4,48.6,'Overtaken by {y:an ant}.'],[50.4,52.7,'Climb something. {y:Get seen}.'],[53.7,55.7,'Smells of {y:chicken}.'],[57.2,59.4,'He {r:noticed}.']];

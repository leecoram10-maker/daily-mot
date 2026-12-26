import{curve,keys}from'./mathx.js';
export const DUR=62.5,END=52.4,CRASH=61.3,SMASH=50.7,MIR=39.4;
export const TITLE=['What if your brakes failed and',"your car {r:wouldn't stop} speeding up?"];
export const CAPS=[[4.2,7,'You press {y:the brake}.'],[8.4,11,'Nothing {r:happens}.'],[12.8,15.4,'You try the {y:handbrake}.'],[17.2,19.8,'It {r:comes off}.'],[21.6,24.2,'You switch the {y:engine off}.'],[25.6,28.2,'It {r:gets faster}.'],[30.2,33,'Even the police {y:give up}.'],[35,37.6,'The sat nav says {y:slow down}.'],[39.6,42.4,'The mirrors {r:let go}.'],[44,46.6,'You stop {y:reading the signs}.'],[48,50.5,'Road {r:closed}.'],[53.4,55.8,"It's gone {y:very quiet}."],[57,60.2,'The brakes {y:work now}.']];
export const mph=curve([[0,31],[4,35],[8,42],[13,55],[17,66],[22,84],[26,101],[30,123],[35,153],[39,182],[44,215],[48,240],[52.4,262],[56,259],[63,250]]);
const N=6300,D=[0];for(let i=1;i<=N;i++)D[i]=D[i-1]+mph(i/100)*.00447;export const dist=t=>{const q=Math.min(N-1,Math.max(0,t*100)),i=q|0;return D[i]+(D[i+1]-D[i])*(q-i)};
export const lane=keys([[0,0],[6,0],[8,3.7],[13,3.7],[14.8,0],[20,0],[21.6,-3.7],[26,-3.7],[27.6,0],[34,0],[35.2,3.7],[38.3,3.7],[39.7,-3.7],[42.4,-3.7],[43.6,0],[46,0],[47,1.85],[48.3,1.85],[49.8,0],[63,0]]);
// traffic: the moment each car is overtaken, its lane and its own speed (m/s)
let sd=5;const R=()=>((sd=(sd*1664525+1013904223)>>>0)/4294967296);export const CARS=[];
for(let T=.8;T<46.4;T+=.95-T*.009+R()*.35){const v=mph(T)*.447*(.62-T*.006);const ok=[-3.7,0,3.7].filter(l=>{for(let q=T-1.4;q<=T+1;q+=.1){const gap=dist(q)-dist(T)-v*(q-T);if(Math.abs(gap)<7&&Math.abs(l-lane(q))<2.7)return false}return!(l<0&&T>28.4&&T<34.4)});if(!ok.length)continue;const l=ok[R()*ok.length|0];const big=R()<.16;if(CARS.some(c=>c.l==l&&Math.abs(c.T-T)<1.5))continue;CARS.push({T,l,v,c:R()*7|0,big})}
CARS.push({T:47.65,l:-.75,v:30,c:3,big:true},{T:47.75,l:4.45,v:30,c:1,big:true});
export const police=t=>t<28.4||t>34.6?null:t<30.6?14-26*(1-((30.6-t)/2.2)**2):-12+30*((t-30.6)/4)**2;

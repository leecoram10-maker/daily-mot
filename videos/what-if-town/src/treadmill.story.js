import{curve,keys}from'./mathx.js';
export const DUR=62.6,RIP=31.2,STOP=51,CRASH=61.6,CAMF=43.3,GZ=600;
export const TITLE=['What if your treadmill','never stopped {r:speeding up}?'];
export const CAPS=[[4.4,6.8,'Just {y:warming up}.'],[8.2,10.4,'You press {y:stop}.'],[11.6,13.9,'It {r:comes off}.'],[15.2,17.5,'You pull the {y:safety cord}.'],[18.9,21.2,'It {r:speeds up}.'],[22.8,25.2,'People are {y:filming}.'],[27.2,29.6,'Cheetahs are {r:slower}.'],[33.4,35.7,'That was {r:the window}.'],[37.6,40,"You're in {y:the fast lane}."],[43.6,45.8,'That was {y:a speed camera}.'],[47.6,49.9,'Technically still {y:cardio}.'],[51.6,53.5,'It {y:stops}.'],[54.4,56.4,"You {r:don't}."],[57.8,60.4,'Good news: {y:a gym}.']];
export const mph=curve([[0,3],[4,5],[8,8],[12,12],[16,18],[20,26],[23,34],[26.5,65],[31,78],[36,105],[42,148],[47,188],[51,214],[56,186],[63,150]]);
const sm=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};
const dt=.01,N=6400,D=[0],Pz=[0];for(let i=1;i<=N;i++){const t=i*dt,m=mph(t);D[i]=D[i-1]+m*.447*sm(RIP,RIP+2,t)*dt;Pz[i]=Pz[i-1]+Math.min(2.35,1.15+m*.055)*dt}
const lk=A=>t=>{const q=Math.min(N-1,Math.max(0,t/dt)),i=q|0;return A[i]+(A[i+1]-A[i])*(q-i)};export const dist=lk(D),phase=lk(Pz);
export let WIN=RIP;while(dist(WIN)<5.4)WIN+=.01;
export const TR=[];{let s=9;const R=()=>((s=(s*1664525+1013904223)>>>0)/4294967296);for(let T=WIN+1.5,i=0;T<STOP-.3;T+=.62-.012*(T-WIN)+R()*.3,i++){const o=R()<.42;TR.push({T,o,v:o?-13:14+R()*3,c:R()*7|0,big:R()<.16})}}

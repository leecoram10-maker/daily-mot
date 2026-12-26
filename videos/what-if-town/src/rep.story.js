import{curve}from'./mathx.js';
export const DUR=62.6,CRASH=61.4,FALL=46;const d=[2.2,2.2,2.3,2.6,2.8,3,3.2,3.3,3.3,3.3,3.3,3.3,3.3,3.4,99];export const RP=[];{let t=1;d.forEach((k,n)=>{RP.push({n,t,d:k});t+=k})}
export const at=t=>{let i=0;while(i<14&&t>=RP[i+1].t)i++;return i};export const KG=n=>20*2**n;
export const LEV=[0,-9,-18,-27];const fy=curve([[FALL,0],[46.6,-.9],[48,-9],[49.9,-18],[51.7,-27],[53.3,-38],[56,-66],[58.6,-104],[61.4,-151]]);export const fall=t=>t<FALL?0:fy(t);
export const HIT=LEV.map(y=>{let t=FALL;while(fall(t)>y-.01&&t<60)t+=.01;return y?t-.12:FALL+.02});
export const TITLE=['What if every rep','{r:doubled} the weight?'];
export const CAPS=[[4,6.3,'Light {y:weight}.'],[8.2,10.2,'New {y:personal best}.'],[10.8,13,'Those are {y:gorillas}.'],[13.7,16,'World record. {r:Nobody saw}.'],[16.9,19.2,'Good {y:form}.'],[20.2,22.5,'Your mate {r:leaves}.'],[23.6,25.8,'The floor {r:cracks}.'],[30,32.3,"That's {y:the bus home}."],[36.4,38.8,'Still {r:no spotter}.'],[43,45.4,'One {y:more}.'],[46.6,48.4,'The floor {r:gives up}.'],[49.2,51.3,'Yoga was {y:downstairs}.'],[53.4,55.7,"You still haven't {r:let go}."],[57.4,60,'At least it was {y:deep}.']];

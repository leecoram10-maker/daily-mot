export const DUR=63,CRASH=62.1;export const ST=[];{let t=.9;[1.1,1.1,1.1,1.5,1.7,2,2.2,2.4,2.5,2.7,2.8,3,2.4,2.3,2.2,2.2,2.1,2,2,1.9,1.8,1.7,1.7,20].forEach((d,n)=>{if(n==7)t+=2.8;ST.push({n,t,d,L:.9144*2**n,s:.9144*(2**n-1)});t+=d})}
export const LAST=ST[23].t,FT=n=>3*2**n;
export const at=t=>{let i=0;while(i<23&&t>=ST[i+1].t)i++;return i};
export const TITLE=['What if every step you took','was {r:twice as big} as the last?'];
export const CAPS=[[4.3,5.9,'Over {y:a car}.'],[7.5,9.7,'Over {r:a house}.'],[11.7,13.2,'You {y:stand still}.'],[13.5,15.9,"Your foot {r:doesn't}."],[17.3,19.7,'That was {y:your street}.'],[21.7,24,"That was {r:your town}."],[25.6,28,'You only needed {y:milk}.'],[30.2,32.4,'The beach was {y:nice}.'],[34.4,36.8,'So was {y:Egypt}.'],[38.6,41,"Don't look {r:down}."],[42.8,45,'Countries take {r:two seconds}.'],[47,49.6,'The next one is {r:too big}.'],[53.7,55.8,'You {r:missed}.'],[56.4,58.7,'That was {y:the planet}.'],[59.4,61.6,'One {y:small step}.']];
export const miles=t=>{const q=Math.min(1,Math.max(0,(t-LAST-2.6)/(CRASH-LAST-2.6)));return 4766*(238900/4766)**(q*q*(1.6-.6*q))};

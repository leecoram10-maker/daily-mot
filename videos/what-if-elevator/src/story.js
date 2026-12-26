// What happens and when. FLOORS is [seconds, floor]; everything on screen and in the sound follows it.
export const DUR=63,CRASH=62.35,ROOF=15.95,STOP=50.4,SNAP=54.0;
export const TITLE=["What if your elevator","{r:didn't stop} at the top floor?"];
export const CAPS=[
[4.2,7.0,'You press the {y:top floor}.'],
[8.6,11.2,'Your ears {y:pop}.'],
[13.7,15.75,'Floor 40. {y:Your stop}.'],
[16.7,19.3,"It {r:doesn't stop}."],
[20.6,23.2,'You press {y:every button}.'],
[24.4,27.2,'The alarm rings. {r:Nobody answers}.'],
[28.7,31.7,'Higher than {y:every building on Earth}.'],
[33.5,36.3,'The ground {r:disappears}.'],
[38.2,41.1,'A plane goes by. {r:Below you}.'],
[42.7,45.5,'The glass starts to {y:freeze}.'],
[46.8,49.5,'The sky goes {r:black}.'],
[50.9,52.7,'It finally {y:stops}.'],
[53.15,54.9,'Going {r:down}.'],
[56.0,58.2,'Your feet {r:leave the floor}.',800],
[59.6,62.0,'The ground is {r:back}.']];
export const SUBS=[[0,'BUILDING HAS 40 FLOORS'],[41,'THERE IS NO FLOOR 41'],[75,'STILL GOING UP'],[227,'TALLER THAN THE TALLEST TOWER'],[480,'INSIDE THE CLOUDS'],[1000,'NO BUTTON FOR THIS'],[2700,'WHERE PLANES FLY'],[5200,'NOT ENOUGH AIR TO BREATHE'],[7600,'ALMOST SPACE']];
const FL=[[0,1],[1.6,1.25],[4,5.5],[15,39.5],[16,41.3],[20,62],[24.3,110],[28.4,232],[33.2,490],[36.3,1000],[39.3,2950],[43,4600],[47,7300],[50.4,9000],[54,9000],[55.4,8300],[57,5200],[58.4,1700],[59.6,560],[60.8,270],[62.35,1],[63,1]];
const m=[],n=FL.length,lg=FL.map(([t,f])=>[t,t<=50.4?Math.log(f):f]);
const pch=(P)=>{const d=[],k=[];for(let i=0;i<P.length-1;i++)d[i]=(P[i+1][1]-P[i][1])/(P[i+1][0]-P[i][0]);for(let i=0;i<P.length;i++)k[i]=i==0?d[0]:i==P.length-1?d[i-1]:d[i-1]*d[i]<=0?0:2*d[i-1]*d[i]/(d[i-1]+d[i]);return t=>{let i=0;while(i<P.length-2&&t>P[i+1][0])i++;const h=P[i+1][0]-P[i][0],u=Math.min(1,Math.max(0,(t-P[i][0])/h)),a=P[i],b=P[i+1];return(2*u**3-3*u*u+1)*a[1]+(u**3-2*u*u+u)*h*k[i]+(-2*u**3+3*u*u)*b[1]+(u**3-u*u)*h*k[i+1]}};
const up=pch([...FL.filter(p=>p[0]<=50.4).map(([t,f])=>[t,Math.log(f)]),[54,Math.log(9000)]]),dn=pch(FL.filter(p=>p[0]>=54));
export const floorAt=t=>t<54?Math.exp(up(t)):dn(t);
export const FT=3.66;
// real metres until just above the clouds, squashed after that so the climb to space still reads
export const visY=f=>{const h=(f-1)*FT;return h<2200?h:2200+2600*Math.log(h/2200)};

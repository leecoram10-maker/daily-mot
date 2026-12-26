// Shared look for the whole "What if" series: title, metric and caption, sized and placed to the reference format.
export const W=1080,H=1920,RED='#ff5a38',YEL='#ffe19a',WHITE='#fff';
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
// "plain {r:red words} {y:yellow words}"
const parse=s=>s.split(/(\{[ry]:[^}]*\})/).filter(Boolean).map(p=>{const m=p.match(/^\{([ry]):(.*)\}$/);return m?[m[2],m[1]=='r'?RED:YEL]:[p,WHITE]});
export function makeHud(ctx){
  const shade=(x,y,rx,ry,a)=>{if(a<=0)return;ctx.save();ctx.translate(x,y);ctx.scale(rx,ry);const g=ctx.createRadialGradient(0,0,0,0,0,1);g.addColorStop(0,`rgba(12,20,34,${a})`);g.addColorStop(.55,`rgba(12,20,34,${a*.55})`);g.addColorStop(1,'rgba(12,20,34,0)');ctx.fillStyle=g;ctx.fillRect(-1,-1,2,2);ctx.restore()};
  const rich=(s,x,y,font,center)=>{ctx.font=font;const ps=parse(s);let w=0;for(const p of ps)w+=ctx.measureText(p[0]).width;let X=center?x-w/2:x;for(const[p,c]of ps){ctx.fillStyle=c;ctx.fillText(p,X,y);X+=ctx.measureText(p).width}};
  const sh=(b,a)=>{ctx.shadowColor=`rgba(0,0,0,${a})`;ctx.shadowBlur=b;ctx.shadowOffsetY=2};
  return({title,titleA,label,value,sub,danger,cap,capA,capY=1172})=>{
    ctx.save();ctx.textBaseline='alphabetic';ctx.letterSpacing='0px';
    shade(230,570,520,230,.34);
    if(titleA>0){shade(540,340,760,190,.5*titleA);ctx.globalAlpha=titleA;sh(9,.6);title.forEach((l,i)=>rich(l,540,319+85*i,'78px InstS',true));ctx.globalAlpha=1}
    const c=danger?RED:WHITE;sh(7,.6);
    ctx.fillStyle=WHITE;ctx.font='600 24px Mont';ctx.letterSpacing='4.8px';ctx.fillText(label,71,505);
    ctx.letterSpacing='0px';ctx.fillStyle=c;ctx.font='104px InstS';ctx.fillText(value,69,611);
    ctx.globalAlpha=.88;ctx.fillStyle=c;ctx.font='600 20px Mont';ctx.letterSpacing='2.8px';ctx.fillText(sub,72,641);ctx.letterSpacing='0px';ctx.globalAlpha=1;
    if(cap&&capA>0){shade(540,capY-16,720,115,.38*capA);ctx.globalAlpha=capA;sh(8,.65);rich(cap,540,capY,'60px InstI',true)}
    ctx.restore()}}
export const capAt=(caps,t,f=.22)=>{for(const[a,b,s,y]of caps)if(t>=a&&t<b)return{cap:s,capA:clamp(Math.min((t-a)/f,(b-t)/f)),capY:y||1172};return{cap:null,capA:0}};

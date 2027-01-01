const {chromium}=require('playwright'),fs=require('fs');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:540,height:960}});
// flat backdrop colour of each render
await p.goto('file://'+__dirname+'/c.html');const px=async f=>p.evaluate(async d=>{const i=new Image;i.src=d;await i.decode();const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const x=c.getContext('2d');x.drawImage(i,0,0);const q=x.getImageData(20,20,1,1).data;return `rgb(${q[0]},${q[1]},${q[2]})`},'data:image/jpeg;base64,'+fs.readFileSync(f).toString('base64'));
const F=['0075','0135','0195','0255'].map(x=>`st/${x}.jpg`),B=[];for(const f of F)B.push(await px(f));console.log(B);
const im=(f,w,y,h='100%')=>`<img src="${f}" style="width:${w};height:${h};object-fit:cover;object-position:50% ${y}">`;
let g=fs.readFileSync('g.html','utf8').replace('IMG1',im(F[0],'180px','20%')).replace('IMG2',im(F[1],'180px','20%')).replace('IMG3',im(F[2],'180px','20%'));B.forEach((c,i)=>g=g.replaceAll('BG'+i,c));fs.writeFileSync('g2.html',g);
await p.goto('file://'+__dirname+'/g2.html');await p.evaluate(()=>document.fonts.ready);
console.log(await p.evaluate(()=>[...document.querySelectorAll('.c')].map(c=>{const l=c.lastElementChild.getBoundingClientRect(),P=c.parentElement.getBoundingClientRect();return Math.round(P.bottom-l.bottom)})));
await p.pdf({path:'guide.pdf',preferCSSPageSize:true,printBackground:true});
const T=fs.readFileSync('c.html','utf8');const shot=async(w,h,body,o)=>{await p.setViewportSize({width:w,height:h});fs.writeFileSync('c2.html',T.replace('BODY',body));await p.goto('file://'+__dirname+'/c2.html');await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:o})};
await shot(1280,720,`<div style="display:flex;height:720px"><div style="width:620px;padding:0 50px;display:flex;flex-direction:column;justify-content:center;box-sizing:border-box"><h1 style="font-size:78px;line-height:1.03">Make animations like mine</h1><div style="margin-top:34px;font-size:32px;color:#f0b429">No drawing. Made with AI.</div></div>${im(F[0],'220px','22%','720px')}${im(F[1],'220px','30%','720px')}${im(F[2],'220px','25%','720px')}</div>`,'cover.png');
await shot(600,600,`<div style="position:relative;width:600px;height:600px;overflow:hidden">${im(F[0],'600px','14%','600px')}<div style="position:absolute;left:0;right:0;bottom:0;background:#16202c;padding:22px 30px;font-size:50px;line-height:1.05">Make animations like mine</div></div>`,'thumb.png');
await b.close()})()

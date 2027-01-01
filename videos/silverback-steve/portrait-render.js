// node portrait-render.js out.png '<json: {cam,at,fov,pose}>' [scale]
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const[,,out,js='{}',k='1']=process.argv,b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await b.newPage({viewport:{width:1080,height:1350}});p.on('pageerror',e=>{console.log('ERR',e.stack);process.exit(1)});
await p.setContent('<body style="margin:0">');await p.evaluate(k=>{window.DPR=k},+k);await p.addScriptTag({content:fs.readFileSync(path.join(__dirname,'portrait.bundle.js'),'utf8')});await p.waitForFunction('window.ready');
const L=JSON.parse(js),A=Array.isArray(L)?L:[L];for(let i=0;i<A.length;i++)fs.writeFileSync(A.length>1?out.replace('.png',`-${i}.png`):out,Buffer.from((await p.evaluate(o=>shoot(o),A[i])).split(',')[1],'base64'));await b.close()})()

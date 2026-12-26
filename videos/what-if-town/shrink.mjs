import{dist,HT}from'./src/shrink.story.js';import fs from'fs';const o=[];for(let i=0;i<61.4*60;i++)o.push([dist(i/60),HT(i/60)]);fs.writeFileSync('shrink.json',JSON.stringify(o));

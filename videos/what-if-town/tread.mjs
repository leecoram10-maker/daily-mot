import{TR,mph,phase,WIN}from'./src/treadmill.story.js';import fs from'fs';
fs.writeFileSync('tread.json',JSON.stringify({TR,WIN,mph:Array.from({length:1261},(_,i)=>mph(i*.05)),ph:Array.from({length:6300},(_,i)=>phase(i*.01))}));

import{CARS,mph}from'./src/brakes.story.js';import fs from'fs';
fs.writeFileSync('cars.json',JSON.stringify({cars:CARS,mph:Array.from({length:1251},(_,i)=>mph(i*.05))}));

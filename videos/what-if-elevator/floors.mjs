import{floorAt}from'./src/story.js';import fs from'fs';fs.writeFileSync('floors.json',JSON.stringify([...Array(6301).keys()].map(i=>+floorAt(i/100).toFixed(3))));

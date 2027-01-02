const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const qs=JSON.parse(process.argv[2]);
await Promise.all(Object.entries(qs).map(async([t,q])=>{const p=await b.newPage({viewport:{width:1400,height:1600}});try{
await p.goto('https://www.pinterest.com/search/pins/?q='+encodeURIComponent(q),{waitUntil:'domcontentloaded',timeout:40000});await p.waitForTimeout(6000);
const S=new Set();for(let i=0;i<4;i++){(await p.$$eval('img[src*="pinimg.com"]',a=>a.map(x=>x.src))).forEach(x=>S.add(x));await p.mouse.wheel(0,1500);await p.waitForTimeout(1500)}
fs.writeFileSync(t+'.json',JSON.stringify([...S].filter(x=>/\/(236x|474x|736x|564x)\//.test(x))));console.log(t,S.size,await p.title())}catch(e){console.log(t,'ERR',e.message.slice(0,200))}}));await b.close()})()

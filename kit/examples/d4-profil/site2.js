// настоящая запись: тест Ахмеда на телефоне, от первого вопроса до результата
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:390,height:700},deviceScaleFactor:3,colorScheme:'dark'});
await p.goto('file:///home/user/moy-blog/sites/lichnobrendovyy/2026-12-31-lichnobrendovyy-pismo-v1.5.html?quiz=1',{waitUntil:'domcontentloaded'});await p.waitForTimeout(2000);
const A=[2,1,2,1,2,2,1,2,1,2];for(let i=0;i<14;i++){await p.screenshot({path:`site/s${String(i).padStart(2,'0')}.png`});
 const h=await p.evaluate(k=>{const v=[...document.querySelectorAll('button')].filter(x=>x.offsetParent&&/^\s*[1-5]\s*\n?/.test(x.innerText));if(v.length>=2){v[Math.min(k,v.length-1)].click();return v.length+':'+v[0].innerText.slice(0,30)}return null},A[i%10]-1);console.log(i,h);if(!h){await p.waitForTimeout(2500);await p.screenshot({path:'site/res.png'});await p.screenshot({path:'site/full.png',fullPage:true});break}await p.waitForTimeout(900);if(i==9){await p.waitForTimeout(1500);await p.setViewportSize({width:390,height:1000});await p.waitForTimeout(1200);await p.screenshot({path:'site/long.png'});break}}
await b.close()})()

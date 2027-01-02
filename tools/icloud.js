// Скачать оригинал видео по ссылке iCloud (ждёт, пока телефон догрузит). usage: node icloud.js "https://share.icloud.com/photos/…" папка  → папка/orig.mov
const {chromium}=require('playwright');const fs=require('fs');const OUT=process.argv[3]||'.';const {execFileSync}=require('child_process');
(async()=>{const T=Date.now();while(Date.now()-T<100*60e3){const b=await chromium.launch();try{const p=await b.newPage({viewport:{width:1300,height:900}});let txt=[];
p.on('response',async r=>{if(/ckdatabasews/.test(r.url())){try{txt.push(await r.text())}catch(e){}}});
await p.goto(process.argv[2],{waitUntil:'domcontentloaded',timeout:45000});await p.waitForTimeout(12000);
let body='';for(const f of p.frames()){try{body+=await f.evaluate(()=>document.body.innerText)}catch(e){}}
let L=[];const walk=(o,k)=>{if(o&&typeof o==='object'){if(o.downloadURL&&o.size)L.push({k,size:+o.size,url:o.downloadURL});for(const q in o)walk(o[q],q==='value'?k:q)}};for(const t of txt){try{walk(JSON.parse(t),'')}catch(e){}}
L.sort((a,c)=>c.size-a.size);console.log(new Date().toISOString().slice(11,19),/check back soon/i.test(body)?'ещё грузится':'готово?',L.slice(0,5).map(x=>x.k+':'+x.size).join(' '));
if(L[0]&&L[0].size>26e6){const u=L[0].url.replace('${f}','orig.mov');execFileSync('curl',['-sS','-L','-m','1200','-o',OUT+'/orig.mov',u]);console.log('скачано',fs.statSync(OUT+'/orig.mov').size,'из',L[0].size);await p.screenshot({path:OUT+'/p2.png'});await b.close();return}
await p.screenshot({path:OUT+'/p2.png'})}catch(e){console.log(e.message.slice(0,150))}await b.close();await new Promise(r=>setTimeout(r,45000))}console.log('ВРЕМЯ ВЫШЛО')})()

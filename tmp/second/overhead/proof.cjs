const {chromium}=require('/Users/pigbaby/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright')
const {pathToFileURL}=require('node:url'),{resolve}=require("node:path");
(async()=>{
 const b=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--disable-background-networking','--disable-component-update','--disable-sync','--disable-default-apps','--no-first-run','--disable-gpu']});
 try {
 const p=await b.newPage({viewport:{width:800,height:640},deviceScaleFactor:1.5});
 await p.route(/^https?:/,r=>r.abort())
 p.on('console',m=>{ if (m.type()==='error')console.error(m.text())})
 for(let name of ['俯视','仰视']){
 await p.goto(pathToFileURL(resolve('03_图纸/可编辑图稿/'+name+'.svg')).href)
 console.log(name,await p.evaluate(()=>[...document.querySelectorAll("g[id]")].map(g=>[g.id,...['x','y','width','height'].map(k=>Number(g.getBBox()[k].toFixed(1)))])))
 await p.screenshot({path:'tmp/second/overhead/'+name+'.png',omitBackground:true})
 }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})

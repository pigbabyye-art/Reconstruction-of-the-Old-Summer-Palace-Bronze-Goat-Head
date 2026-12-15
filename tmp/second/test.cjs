const {chromium}=require('/Users/pigbaby/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright')
const path=require('path'),url=require('url'),assert=require("assert");
(async()=>{
 const b=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--disable-background-networking','--disable-component-update','--disable-sync','--disable-default-apps','--no-first-run','--disable-gpu']});
 try{
 for(let w of [1240,390]){
  let p=await b.newPage({viewport:{width:w,height:w===390?870:969},deviceScaleFactor:w===390?1:.65});
  await p.route(/^https?:/,r=>r.abort());p.on("pageerror",msg=>console.log(msg.toString()));
  await p.goto(url.pathToFileURL(path.resolve("第二次审核.html")).href);
  await p.evaluate(()=>document.fonts.ready);
  const inspect=async()=>await p.evaluate(async()=>{await Promise.all([...document.images].map(el=>el.decode()));return [document.documentElement.scrollWidth,document.querySelector('#design').getAttribute('src'),document.querySelector('#di').getAttribute('src')]});
  let report=await inspect(); console.log(w,report)
  await p.screenshot({path:'tmp/second/page'+w+'.png'});
  for(let i=0;i<7;i++){
    await p.locator('#tabs button').nth(i).click({timeout:2200})
    for(let j=0;j<2;j++){
      await p.locator('#ab button').nth(j).click({timeout:2200})
      let r=await inspect();assert(r[0]<=w && r[1].includes(j?'备选铜身':'可编辑图稿'));
    }
  }
  for(let k=0;k<6;k++){
   await p.locator('#dt button').nth(k).click({timeout:2200});let r=await inspect();assert(r[0]<=w && r[2].endsWith((k+1)+'.svg'))
  }
  await p.locator('#original').click();assert(await p.locator('#over').evaluate(e=>e.style.opacity==='0'));await p.locator('#original').click();assert(await p.locator('#over').evaluate(e=>e.style.opacity==='0.85'));
  await p.locator('#compare').screenshot({path:'tmp/second/compare'+w+'.png'});
  console.log(w,'all checks passed');await p.close()
 }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})

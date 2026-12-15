const {chromium}=require('/Users/pigbaby/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright')
const path=require('path'),url=require('url'),assert=require('node:assert'),fs=require('fs')
;(async()=>{
 const b=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--disable-background-networking','--disable-component-update','--disable-sync','--disable-default-apps','--no-first-run','--disable-gpu']})
 try{
 const p=await b.newPage({viewport:{width:1120,height:850}})
 await p.route(/^https?:/,r=>r.abort())
 await p.goto(url.pathToFileURL(path.resolve('02_形制/五项判断的独立证据复核.html')).href)
 await p.evaluate(()=>document.fonts.ready)
 const links=await p.evaluate(()=>[...document.links].map(e=>e.href).filter(s=>s.startsWith('file:')))
 for (const s of links)assert(fs.existsSync(url.fileURLToPath(s)))
 assert.deepStrictEqual(await p.evaluate(()=>[...document.images].map(i=>i.naturalWidth)),[8000,3000,3000,1197])
 await p.screenshot({path:'tmp/pdfs/evidence.png',fullPage:true})
 await p.locator('.pics').screenshot({path:'02_形制/铜版画与类比玉雕_对读.png'})
 await p.setViewportSize({width:390,height:844})
 assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),390)
 console.log("OK",links.length,"links, 4 originals, desktop + mobile")
 }finally{await b.close()}
})()

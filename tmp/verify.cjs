const {chromium}=require('/Users/pigbaby/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright')
const path=require('path'),url=require('url'),assert=require("assert")
;(async()=>{
const b=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--disable-background-networking','--disable-component-update','--disable-sync','--disable-default-apps','--no-first-run','--disable-gpu']})
try {
const p=await b.newPage({viewport:{width:1260,height:980}})
await p.route(/^https?:/,r=>r.abort())
let errors=[];p.on('pageerror', err=>errors.push(String(err)))
await p.goto(url.pathToFileURL(path.resolve("第一次审核.html")).href)
await p.evaluate(()=>document.fonts.ready)
assert.deepStrictEqual(await p.evaluate(()=>[...document.images].map(i=>i.naturalWidth)),[940,8000])
await p.screenshot({path:"tmp/pdfs/overview.png"})
for(let k of [100,0,51]){await p.locator('[data-cut="'+k+'"]').click();assert.equal(await p.locator('#split').inputValue(),String(k))}
let rect=await p.locator('#viewer').boundingBox()
await p.mouse.move(rect.x+10,rect.y+40);await p.mouse.down();await p.mouse.move(rect.x+rect.width*.35,rect.y+40);await p.mouse.up();assert(Math.abs(35-Number(await p.locator('#split').inputValue()))<2)
for(let i=0;i<6;i++){await p.locator('[data-idx]').nth(i).click();assert(await p.locator('.focus').nth(i).isVisible())}
await p.locator('#search').fill('J-00413')
assert.equal(await p.locator('details:visible').count(),1)
await p.locator('details:visible summary').click()
await p.locator('#search').fill('')
assert.equal(await p.locator('details:visible').count(),45)
await p.setViewportSize({width:390,height:844})
assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),390)
assert.deepStrictEqual(errors,[])
console.log('Passed local review checks')
}finally{await b.close()}
})()

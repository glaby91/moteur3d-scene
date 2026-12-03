import {chromium} from 'playwright';
import fs from 'node:fs/promises';
import http from 'node:http';
import path from 'node:path';
const root=process.cwd(),out=path.join(root,'hydra-studio-output');
await fs.mkdir(out,{recursive:true});
const server=http.createServer(async(req,res)=>{
 try{const u=new URL(req.url,'http://localhost');const p=path.resolve(root,'.'+u.pathname);if(!p.startsWith(root+path.sep))throw Error('path');const b=await fs.readFile(p);res.setHeader('Content-Type',p.endsWith('.html')?'text/html':p.endsWith('.js')||p.endsWith('.mjs')?'text/javascript':'application/octet-stream');res.end(b)}catch(e){res.statusCode=404;res.end(String(e))}
});await new Promise(r=>server.listen(8080,'127.0.0.1',r));
const browser=await chromium.launch({headless:true,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader']});
try{
const page=await browser.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:1});
page.on('pageerror',e=>console.error(e));await page.goto('http://127.0.0.1:8080/hydra/studio/view.html');await page.waitForFunction(()=>window.hydraReady===true,{timeout:120000});
for(const [name,eye,target] of [['01_arrival',[0,-2.3,18.3],[0,-8,0]],['02_gallery',[12.4,-7.3,0],[0,-12,0]],['03_salon',[29,-2.3,8],[35,-2.3,8]],['04_control',[29,-7.3,8],[35,-7.3,8]],['05_core',[10,-12.3,3],[0,-12,0]],['06_promenade',[22,-2.3,-17],[22,-2.3,10]]]){
 await page.evaluate(([e,t])=>window.hydraView(e,t),[eye,target]);await page.screenshot({path:path.join(out,name+'.png')});
}
const [bytes,stats]=await page.evaluate(async()=>[Array.from(new Uint8Array(await window.hydraExport())),window.hydraStats()]);await fs.writeFile(path.join(out,'CSE-HYDRA-00-ALPHA.glb'),Buffer.from(bytes));await fs.writeFile(path.join(out,'stats.json'),JSON.stringify(stats,null,2));console.log(stats);
}finally{await browser.close();server.close()}

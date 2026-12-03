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
page.setDefaultTimeout(180000);page.on('pageerror',e=>console.error(e));page.on('console',m=>console.log('Browser:',m.text()));await page.goto('http://127.0.0.1:8080/hydra/studio/view.html');await page.waitForFunction(()=>window.hydraReady===true,{timeout:120000});
const stats=await page.evaluate(()=>window.hydraStats());
console.log('Scene built:',stats);
const glb=await page.evaluate(async()=>{const b=new Blob([await window.hydraExport()]);return await new Promise((resolve,reject)=>{const reader=new FileReader();reader.onload=()=>resolve(reader.result.split(',')[1]);reader.onerror=reject;reader.readAsDataURL(b)})});
const buf=Buffer.from(glb,'base64');if(buf.readUInt32LE(0)!==0x46546c67||buf.readUInt32LE(8)!==buf.length)throw Error('Invalid GLB header');
await fs.writeFile(path.join(out,'CSE-HYDRA-00-ALPHA.glb'),buf);await fs.writeFile(path.join(out,'stats.json'),JSON.stringify(stats,null,2));console.log('GLB exported',buf.length);
for(const [name,eye,target] of [['01_arrival',[0,-2.3,18.3],[0,-8,0]],['02_gallery',[12.4,-7.3,0],[0,-12,0]],['03_salon',[29,-2.3,8],[35,-2.3,8]],['04_control',[29,-7.3,8],[35,-7.3,8]],['05_core',[10,-12.3,3],[0,-12,0]],['06_promenade',[22,-2.3,-17],[22,-2.3,10]]]){
 console.log('Rendering',name);
 try{
 const png=await page.evaluate(([e,t])=>{window.hydraView(e,t);const canvas=document.querySelector('canvas');return canvas.toDataURL('image/png').split(',')[1]},[eye,target]);
 const bytes=Buffer.from(png,'base64');if(bytes.readUInt32BE(0)!==0x89504e47||bytes.readUInt32BE(16)!==1920||bytes.readUInt32BE(20)!==1080)throw Error('Invalid PNG dimensions');
 await fs.writeFile(path.join(out,name+'.png'),bytes);console.log('Saved',name,bytes.length);
 }catch(e){console.error('View failed:',name,e);process.exitCode=1;break;}
}

}finally{await browser.close();server.close()}

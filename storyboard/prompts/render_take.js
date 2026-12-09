// Render a Shot Finder camera move frame by frame at 1920x1080.
// node render_take.js <outdir> take <take.json>   |   node render_take.js <outdir> sug <index>
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [out,mode,arg]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});const SF='/home/user/misc/shotfinder/';
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage({viewport:{width:1340,height:1100}});
const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.route('http://sf.test/index.html',r=>r.fulfill({path:SF+'index.html',contentType:'text/html'}));
for(const n of['head','body'])await p.route(new RegExp(n+'\\.js'),r=>r.fulfill({path:SF+n+'.js',contentType:'text/javascript'}));
await p.goto('http://sf.test/index.html');await p.waitForFunction(()=>window.renderTake&&window.renderSug,null,{timeout:90000});await p.waitForTimeout(6000);
await p.evaluate(()=>{const W=1920,H=1080;window.__fix=()=>{renderer.setPixelRatio(1);renderer.setSize(W,H,false);cam.aspect=W/H;cam.updateProjectionMatrix()};__fix()});
let dur,fps=24,take=null;
if(mode==='take'){take=JSON.parse(fs.readFileSync(arg,'utf8'));if(typeof take.frames==='string')take.frames=JSON.parse(take.frames);fps=take.fps||24;dur=take.dur}
else dur=await p.evaluate(i=>SUG[i].dur,+arg);
const n=Math.round(dur*24)+1;
for(let k=0;k<n;k++){const t=Math.min(dur,k/24);
 const d=await p.evaluate(([m,a,tk,t])=>{__fix();if(m==='take')renderTake(tk,t);else renderSug(a,t);return renderer.domElement.toDataURL('image/png')},[mode,+arg,take,t]);
 fs.writeFileSync(`${out}/f${String(k).padStart(4,'0')}.png`,Buffer.from(d.split(',')[1],'base64'))}
console.log(errs.filter(e=>!/mp4/.test(e)).join('\n')||'ok',n,'frames');await b.close()})();

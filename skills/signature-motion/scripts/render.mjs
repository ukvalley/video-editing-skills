// signature-motion renderer. Run inside a project's edit/ folder (needs config.json + reel.js).
//   node render.mjs stills  out.jpg --at 0.5,2,4.1 [--w 960] [--cols 3] [--sub 12]     look at exact beats
//   node render.mjs strip   out.jpg --from 4 --to 6 [--n 12] [--w 640]                 look at the motion inside a range
//   node render.mjs preview out.mp4 [--from 0 --to 32]                                 half size, 30 fps, quick
//   node render.mjs sheet   out.jpg --in film.mp4 [--n 24] [--cols 6]                contact sheet of an export
//   node render.mjs final   out.mp4 [--w <px>] [--sub 20] [--jobs 3] [--audio a.wav]   resumable chunks, verified
// final keeps finished chunks in ../work/chunks_<hash>; if the PC sleeps or it is stopped, run the same command again.
import http from'http';import fs from'fs';import path from'path';import crypto from'crypto';import{spawn,spawnSync}from'child_process';import{fileURLToPath}from'url';import{createRequire}from'module';import os from'os';
const eng=path.join(path.dirname(fileURLToPath(import.meta.url)),'../engine'),proj=process.cwd();
const[mode,out,...rest]=process.argv.slice(2);const o={};for(let i=0;i<rest.length;i+=2)o[rest[i].slice(2)]=rest[i+1];
if(mode=='sheet'){const d=+spawnSync('ffprobe',['-v','error','-show_entries','format=duration','-of','csv=p=0',o.in]).stdout,n=+(o.n||24),k=+(o.cols||6);const r=spawnSync('ffmpeg',['-y','-v','error','-i',o.in,'-vf',`fps=${n/d},scale=320:-1,tile=${k}x${Math.ceil(n/k)}:padding=6`,'-frames:v','1','-q:v','3',out],{stdio:'inherit'});console.log('->',out);process.exit(r.status)}
const CFG=JSON.parse(fs.readFileSync(path.join(proj,'config.json'),'utf8'));
let chromium;for(const d of[proj,path.join(os.homedir(),'video-editing'),path.join(os.homedir(),'Documents/video editing'),eng]){try{chromium=createRequire(path.join(d,'x.js'))('playwright').chromium;break}catch{}}
if(!chromium){console.error('playwright not found: run "npm i -D playwright" in the studio folder');process.exit(1)}
const B=60/CFG.bpm,tall=CFG.h>CFG.w,full=+(o.w||(mode=='final'?CFG.w:mode=='preview'?CFG.w/2:tall?540:960)),w=Math.round(full/2)*2,VW=CFG.w>=CFG.h?Math.round(1080*CFG.w/CFG.h):1080,VH=CFG.w>=CFG.h?1080:Math.round(1080*CFG.h/CFG.w),h=Math.round(w*VH/VW/2)*2;
const fps=mode=='preview'?30:CFG.fps||60,sub=+(o.sub||(mode=='final'?20:mode=='preview'?6:12)),alpha=!!CFG.alpha;
const find=p=>{for(const d of[proj,path.join(proj,'../../..')]){const q=path.resolve(d,p);if(fs.existsSync(q))return q}throw Error('missing file from config.json: '+p)};
const files={};for(const k of['fonts','images'])for(const[n,p]of Object.entries(CFG[k]||{}))files['/'+k.slice(0,-1)+'/'+n]=find(p);

const srv=http.createServer((q,r)=>{const u=new URL(q.url,'http://x'),p=u.pathname;if(q.method=='POST'){const k=[];q.on('data',d=>k.push(d));q.on('end',()=>sinks[u.searchParams.get('s')](Buffer.concat(k),()=>r.end('ok')));return}
 if(p=='/config.js'){r.setHeader('content-type','text/javascript');return r.end('const CFG='+JSON.stringify(CFG))}if(p=='/favicon.ico')return r.end();
 const f=files[decodeURIComponent(p)]||(p=='/'?path.join(eng,'index.html'):p.startsWith('/engine/')?path.join(eng,path.basename(p)):path.join(proj,path.basename(p)));
 fs.readFile(f,(e,d)=>{if(e){r.statusCode=404;return r.end()}r.setHeader('content-type',f.endsWith('.js')?'text/javascript':f.endsWith('.html')?'text/html':'application/octet-stream');if(f.endsWith('.svg'))r.setHeader('content-type','image/svg+xml');r.end(d)})});
await new Promise(r=>srv.listen(0,'127.0.0.1',r));const sinks={};let sid=0;
// Windows: hold the machine awake while rendering (idle sleep once cut a render in half)
let awake;if(process.platform=='win32'&&mode=='final'){awake=spawn('powershell',['-NoProfile','-Command',`$t=Add-Type -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint e);' -Name P -Namespace W -PassThru; while(Get-Process -Id ${process.pid} -ErrorAction SilentlyContinue){[void]$t::SetThreadExecutionState(2147483649);Start-Sleep 20}`],{stdio:'ignore'})}
else if(process.platform=='darwin'&&mode=='final'){awake=spawn('caffeinate',['-i','-w',''+process.pid],{stdio:'ignore'});awake.on('error',()=>{})}
const br=await chromium.launch({channel:'chrome',args:['--use-angle='+(process.platform=='win32'?'d3d11':'default'),'--enable-gpu','--ignore-gpu-blocklist','--force-color-profile=srgb']});
const VF=alpha?'vflip':'vflip,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p';
const enc=crf=>alpha?['-c:v','prores_ks','-profile:v','4444','-pix_fmt','yuva444p10le']:['-c:v','libx264','-preset','medium','-crf',crf,'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709'];
async function run(list,args){ // render list of [i,t] into one ffmpeg; rejects on page error or 60 s without a frame
 const s=++sid,ff=spawn('ffmpeg',['-y','-v','error','-f','rawvideo','-pix_fmt','rgba','-s',`${w}x${h}`,'-r',''+fps,'-i','-',...args],{stdio:['pipe','inherit','inherit']});let last=Date.now(),n=0;
 ff.stdin.on('error',()=>{});sinks[s]=(b,done)=>{last=Date.now();n++;ff.stdin.write(b)?done():ff.stdin.once('drain',done)};
 const pg=await br.newPage();pg.setDefaultTimeout(0);let err;pg.on('pageerror',e=>{err=e;console.error('PAGE ERROR',e.stack||e)});pg.on('console',m=>{if(m.type()=='error')console.error('page:',m.text())});
 let wd;try{await pg.goto(`http://127.0.0.1:${srv.address().port}/?w=${w}&fps=${fps}&sub=${sub}&s=${s}`);if(err)throw err;
  await Promise.race([pg.evaluate(l=>go(l),list),new Promise((_,x)=>{wd=setInterval(()=>Date.now()-last>60000&&x(Error('stalled')),2000)})]);if(n!=list.length)throw Error(`got ${n}/${list.length} frames`)}
 finally{clearInterval(wd);await pg.close().catch(()=>{});ff.stdin.end();await new Promise(r=>ff.on('close',r))}}
const t00=Date.now(),sec=()=>((Date.now()-t00)/1000).toFixed(0)+'s';let code=0;
try{
 if(mode=='stills'||mode=='strip'){let at=mode=='stills'?o.at.split(',').map(Number):Array.from({length:+(o.n||12)},(_,i)=>+o.from+(o.to-o.from)*i/(+(o.n||12)));
  const cols=+(o.cols||(tall?6:4)),W2=Math.min(cols,at.length);await run(at.map((b,i)=>[i,b*B]),['-vf',`vflip,tile=${W2}x${Math.ceil(at.length/W2)}:padding=6`,'-frames:v','1','-q:v','3',out]);console.log('beats',at.map(x=>+x.toFixed(3)).join(' '),'->',out,sec())}
 else if(mode=='preview'){const a=Math.round((o.from||0)*B*fps),z=Math.round((o.to||CFG.beats)*B*fps);await run(Array.from({length:z-a},(_,i)=>[i,(a+i)/fps]),['-vf',VF,...enc('20'),out]);console.log('->',out,sec())}
 else if(mode=='final'){const N=Math.round(CFG.beats*B*fps),K=60;
  const src=[...fs.readdirSync(eng).map(f=>path.join(eng,f)),...fs.readdirSync(proj).filter(f=>/\.js$|config\.json$/.test(f)).map(f=>path.join(proj,f)),...Object.values(files)].map(f=>fs.readFileSync(f));
  const hs=crypto.createHash('md5');src.forEach(x=>hs.update(x));hs.update(`${w} ${fps} ${sub}`);const dir=path.join(proj,'../work/chunks_'+hs.digest('hex').slice(0,8));fs.mkdirSync(dir,{recursive:true});
  const ext=alpha?'mov':'mp4',todo=[],all=[];for(let a=0;a<N;a+=K){const f=path.join(dir,String(a).padStart(5,'0')+'.'+ext);all.push(f);if(!fs.existsSync(f))todo.push([a,Math.min(N,a+K),f])}
  console.log(`${N} frames ${w}x${h}@${fps}, ${todo.length}/${all.length} chunks to render`);let left=todo.length;
  const worker=async()=>{for(let j;j=todo.shift();){const[a,z,f]=j,tmp=f.replace('.'+ext,'.part.'+ext);for(let k=1;;k++){try{await run(Array.from({length:z-a},(_,i)=>[i,(a+i)/fps]),['-vf',VF,...enc('11'),tmp]);fs.renameSync(tmp,f);console.log(`chunk ${a}-${z} ok, ${--left} left, ${sec()}`);break}catch(e){console.error(`chunk ${a}: ${e.message} (try ${k})`);if(k==3)throw e}}}};
  await Promise.all(Array.from({length:+(o.jobs||3)},worker));
  const lst=path.join(dir,'list.txt');fs.writeFileSync(lst,all.map(f=>`file '${path.basename(f)}'`).join('\n'));
  const r=spawnSync('ffmpeg',['-y','-v','error','-f','concat','-i',lst,...(o.audio?['-i',o.audio]:[]),'-map','0:v',...(o.audio?['-map','1:a','-c:a','aac','-b:a','320k']:[]),'-r',''+fps,...(alpha?['-c:v','copy']:[...enc('14'),'-pix_fmt','yuv420p','-movflags','+faststart']),out],{stdio:'inherit'});if(r.status)throw Error('assemble failed');
  const n=+spawnSync('ffprobe',['-v','error','-select_streams','v','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',out]).stdout.toString().replace(/\D/g,'');
  console.log(n==N?'QC frames OK':'QC FAIL frames',n+'/'+N);if(n!=N)code=1;
  if(o.audio){const l=spawnSync('ffmpeg',['-hide_banner','-nostats','-i',out,'-vn','-af','ebur128=peak=true:framelog=quiet','-f','null','-']).stderr.toString().match(/I:.*|Peak:.*/g);console.log('QC audio',l.join('  '))}
  console.log('->',out,sec())}
 else throw Error('mode: stills | strip | preview | sheet | final');
}catch(e){console.error('FAILED:',e.message);code=1}
await br.close().catch(()=>{});awake?.kill();srv.close();process.exit(code);

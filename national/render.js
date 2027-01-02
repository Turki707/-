// node render.js <film> [--still t1,t2,...]   رندر الفريمات على كل الأنوية ثم دمج الصوت
const fs=require('fs'),path=require('path'),{spawn,execFileSync}=require('child_process'),{chromium}=require('playwright');
const D=__dirname,key=process.argv[2],FPS=30,N=+process.env.WORKERS||Math.min(4,require('os').cpus().length);
const tl=JSON.parse(fs.readFileSync(`${D}/build/${key}.json`)),b64=f=>fs.readFileSync(`${D}/assets/${f}`).toString('base64');
const html=`<style>@font-face{font-family:kufi;src:url(data:font/woff2;base64,${b64('kufi.woff2')})}@font-face{font-family:plex;src:url(data:font/woff2;base64,${b64('plex.woff2')})}</style><canvas id=c width=1080 height=1920></canvas><script>${fs.readFileSync(D+'/scenes.js')}</script>`;
async function page(){const b=await chromium.launch(),p=await b.newPage();p.on('pageerror',e=>{console.error(e);process.exit(1)});await p.setContent(html);await p.evaluate(([g,s])=>init(g,s),[JSON.parse(fs.readFileSync(D+'/assets/regions.json')),b64('flag.svg')]);await p.evaluate(t=>{window.TL=t},tl);return[b,p]}
(async()=>{
 const s=process.argv.indexOf('--still');
 if(s>0){const[b,p]=await page();const ts=process.argv[s+1]?process.argv[s+1].split(',').map(Number):tl.scenes.map(s=>s.start+(s.end-s.start)*.75);for(const[i,t]of ts.entries())fs.writeFileSync(`${D}/build/still_${key}_${String(i).padStart(2,'0')}.jpg`,Buffer.from(await p.evaluate(t=>shot(t,TL),t),'base64'));return b.close()}
 const F=Math.floor(tl.total*FPS),seg=[];
 await Promise.all([...Array(N)].map(async(_,w)=>{const[b,p]=await page(),a=Math.floor(F*w/N),z=Math.floor(F*(w+1)/N),out=`${D}/build/${key}_${w}.mp4`;seg[w]=out;
  const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-c:v','mjpeg','-framerate',FPS,'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','19','-threads','1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],{stdio:['pipe','inherit','inherit']});
  for(let i=a;i<z;i++)if(!ff.stdin.write(Buffer.from(await p.evaluate(t=>shot(t,TL),i/FPS),'base64')))await new Promise(r=>ff.stdin.once('drain',r));
  ff.stdin.end();await new Promise((r,j)=>ff.on('close',c=>c?j(c):r()));await b.close()}));
 const l=`${D}/build/${key}.txt`;fs.writeFileSync(l,seg.map(f=>`file '${f}'`).join('\n'));fs.mkdirSync(D+'/out',{recursive:true});
 execFileSync('ffmpeg',['-y','-v','error','-f','concat','-safe','0','-i',l,'-i',`${D}/build/${key}.wav`,'-c:v','copy','-af','loudnorm=I=-15:TP=-1.5','-ar','48000','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',`${D}/out/${key}.mp4`]);console.log('ok',key,F)
})();

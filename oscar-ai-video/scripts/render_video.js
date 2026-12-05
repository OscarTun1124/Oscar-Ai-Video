#!/usr/bin/env node
// Render a timeline-driven HTML page (window.render(t), window.READY, window.TL) to a 1080x1920 MP4.
// Usage: node render_video.js <projectDir> [page=video.html] [audio=voice.wav] [out=video.mp4]
//        node render_video.js <projectDir> --preview 1.5,8,20   -> preview_<t>.png stills
const {chromium}=require('playwright');const {spawn}=require('child_process');const path=require('path');
const serve=require('./serve');
(async()=>{
  const [dir,...rest]=process.argv.slice(2);
  if(!dir){console.error('usage: render_video.js <projectDir> [page] [audio] [out] | --preview t1,t2');process.exit(1);}
  const prev=rest[0]==='--preview'?rest[1].split(',').map(Number):null;
  const [page='video.html',audio='voice.wav',out='video.mp4']=prev?[]:rest;
  const s=await serve(dir);
  const b=await chromium.launch(process.env.CHROME_PATH?{executablePath:process.env.CHROME_PATH}:{});
  const p=await b.newPage({viewport:{width:540,height:960},deviceScaleFactor:2});
  p.on('pageerror',e=>console.error('page error:',e.message));
  await p.goto(`${s.url}/${page}`); await p.waitForFunction('window.READY',null,{timeout:120000});
  if(prev){ for(const t of prev){ await p.evaluate(t=>render(t),t); const f=path.join(dir,`preview_${t}.png`); await p.screenshot({path:f}); console.log(f);} }
  else{
    const N=await p.evaluate('TL.frames'), fps=await p.evaluate('TL.fps||30');
    const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate',String(fps),'-i','-','-i',path.join(dir,audio),
      '-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',path.join(dir,out)],{stdio:['pipe','inherit','inherit']});
    for(let i=0;i<N;i++){ await p.evaluate(t=>render(t),i/fps); const buf=await p.screenshot({type:'png'});
      if(!ff.stdin.write(buf)) await new Promise(r=>ff.stdin.once('drain',r)); if(i%150===0) console.log(`frame ${i}/${N}`); }
    ff.stdin.end(); await new Promise(r=>ff.on('close',r)); console.log('wrote',path.join(dir,out));
  }
  await b.close(); s.close();
})();

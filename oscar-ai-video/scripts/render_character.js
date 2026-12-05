#!/usr/bin/env node
// Re-render the voxel character poses after editing assets/character_builder.html (colors, hair, poses).
// Usage: node render_character.js <outDir>   then: python3 sticker.py <outDir> <finalDir>
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');const serve=require('./serve');
(async()=>{
  const out=process.argv[2]||'character_raw'; fs.mkdirSync(out,{recursive:true});
  const s=await serve('.');
  const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const p=await b.newPage({viewport:{width:900,height:1000}});
  await p.goto(`${s.url}/character_builder.html`); await p.waitForFunction('window.READY');
  for(const n of await p.evaluate('Object.keys(POSES)')) for(const m of [null,'open']){
    const url=await p.evaluate(([n,m])=>renderPose(n,m),[n,m]);
    fs.writeFileSync(path.join(out,`${n}${m?'_talk':''}.png`),Buffer.from(url.split(',')[1],'base64'));
  }
  await b.close(); s.close(); console.log('rendered poses to',out);
})();

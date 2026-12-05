// Tiny static server: serves the project dir first, then the skill's assets/ and node_modules.
const http=require('http'),fs=require('fs'),path=require('path');
const TYPES={'.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png','.woff2':'font/woff2','.woff':'font/woff','.json':'application/json','.wav':'audio/wav'};
module.exports=function serve(projectDir){
  const skill=path.resolve(__dirname,'..');
  const roots=[path.resolve(projectDir),path.join(skill,'assets'),skill];
  const srv=http.createServer((req,res)=>{
    const u=decodeURIComponent(req.url.split('?')[0]);
    for(const r of roots){ const f=path.join(r,u); if(f.startsWith(r)&&fs.existsSync(f)&&fs.statSync(f).isFile()){
      res.writeHead(200,{'Content-Type':TYPES[path.extname(f)]||'application/octet-stream'}); return fs.createReadStream(f).pipe(res);} }
    res.writeHead(404); res.end();
  });
  return new Promise(ok=>srv.listen(0,'127.0.0.1',()=>ok({url:`http://127.0.0.1:${srv.address().port}`,close:()=>srv.close()})));
};

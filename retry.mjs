import {build} from 'esbuild';
import puppeteer from 'puppeteer-core';
import fs from 'node:fs';
import path from 'node:path';
const {SCENE,MODE,TIMES,RUNNER_TEMP}=process.env;
const kit=path.resolve(process.env.KIT_ROOT||'kit');
const scene=SCENE==='all'?'world/studio/none.ts':'scenes/'+SCENE+'/scene.ts';
const {outputFiles}=await build({stdin:{contents:`
import film from 'source/${scene}';
import {Stage} from 'source/world/stage';
import {castSize,drawCast} from 'source/world/studio/cast';
const fps=film.fps||30;
globalThis.shots=Object.entries(film.shots);
let stage;
function board(w,h,bg='#17132b'){
 const c=document.createElement('canvas');c.width=w;c.height=h;
 const g=c.getContext('2d');g.fillStyle=bg;g.fillRect(0,0,w,h);
 g.fillStyle='white';g.font='19px Arial';g.imageSmoothingQuality='high';return g;
}
let sheet,detail;
globalThis.capture=({kind,t,row,col,label,index})=>{
 if(kind==='cast'){
  const g=board(...castSize(film.cast),'#8fce6a');drawCast(g,film.cast);return g.canvas.toDataURL();
 }
 stage??=new Stage(film,960,540);
 if(kind==='detail'){
  const p=globalThis.points[index];
  stage.render(t,{samples:1,crop:{x:p.x,y:p.y,zoom:Math.max(1,540*(p.name==='face'?.62:.95)/p.head)}});
  const cols=points.length>6?5:3,side=cols===5?384:600;
  const x=index%cols*side,y=Math.floor(index/cols)*(side+30);
  detail.drawImage(stage.canvas,210,0,540,540,x,y,side-4,side-4);
  detail.fillText(p.name+' / '+Math.round(p.head)+' px',x+8,y+side+18);
  return index===points.length-1?detail.canvas.toDataURL():null;
 }
 stage.render(t,{samples:kind==='video'?1:2});
 if(stage.canvas.getContext('webgl2').isContextLost()) throw Error('Lost WebGL context');
 if(kind==='sheet'){
  sheet??=board(1920,304*shots.length);
  sheet.drawImage(stage.canvas,480*col,304*row,476,270);
  sheet.fillText(label,480*col+7,304*row+294);
  return row===shots.length-1&&col===3?sheet.canvas.toDataURL():null;
 }
 if(kind==='picture'){
  const a=stage.spots(),ord=['face','hand','foot'];
  globalThis.points=a.sort((a,b)=>b.head-a.head||a.actor-b.actor||ord.indexOf(a.name)-ord.indexOf(b.name)).slice(0,15);
  detail=board(1920,1260);
  return [stage.canvas.toDataURL(),points.length];
 }
 return stage.canvas.toDataURL('image/jpeg',.96);
};`,resolveDir:process.cwd()},alias:{source:kit,'what-if-kit':kit},nodePaths:[path.resolve('node_modules')],bundle:true,write:false,platform:'browser'});
if(process.argv.includes('--check')){console.log('Bundle OK',SCENE);process.exit(0)}
const out=path.join(RUNNER_TEMP,'output'), frames=path.join(RUNNER_TEMP,'frames');
fs.mkdirSync(frames,{recursive:true});
function save(file,data){
 if(!data?.startsWith('data:image/'))throw Error('Missing image '+file);
 const bytes=Buffer.from(data.split(',')[1],'base64');
 if(bytes.length<100)throw Error('Invalid image');
 fs.writeFileSync(file+'.tmp',bytes);fs.renameSync(file+'.tmp',file);
}
for(let trial=1;trial<=3;trial++){
 let browser;
 try{
  browser=await puppeteer.launch({executablePath:process.env.CHROME,headless:true,protocolTimeout:900000,args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--enable-webgl','--disable-dev-shm-usage','--disable-gpu-watchdog','--no-sandbox']});
  const page=await browser.newPage();
  page.on('pageerror',e=>console.error(e));
  await page.addScriptTag({content:outputFiles[0].text});
  const shots=await page.evaluate(()=>window.shots);
  const take=(kind,t=0,params={})=>page.evaluate(arg=>window.capture(arg),{kind,t,...params});
  if(MODE==='cast') save(out+'/cast.png',await take('cast'));
  else if(MODE==='video'){
   if(Math.round(shots.reduce((a,b)=>a+b[1],0)*30)!==1080)throw Error('Unexpected film length');
   for(let i=0;i<1080;i++){
    const file=frames+'/'+String(i).padStart(5,'0')+'.jpg';
    if(!fs.existsSync(file)) save(file,await take('video',i/30));
    if(i%30===0)console.log(i,'/1080');
   }
  }else if(MODE==='sheet'){
   let start=0;
   for(const [row,[name,len]] of shots.entries()){
    for(let col=0;col<4;col++){
     const t=start+Math.min(len-1/30,len*col/3);
     const data=await take('sheet',t,{row,col,label:(col?'':name+'  ')+t.toFixed(2)+' s'});
     if(data)save(out+'/sheet.png',data);
    }
    start+=len;console.log(name);
   }
  }else{
   for(const t of TIMES.split(' ').map(Number)){
    const file=out+'/picture '+t;
    if(fs.existsSync(file+' close-ups.png'))continue;
    const [png,count]=await take('picture',t);save(file+'.png',png);
    if(!count){await page.evaluate(()=>{window.points=[{x:.5,y:.5,head:171,name:'Scene detail'}]});const detail=await take('detail',t,{index:0});save(file+' close-ups.png',detail);}
    for(let index=0;index<count;index++){
     const data=await take('detail',t,{index});
     if(data)save(file+' close-ups.png',data);
    }
    console.log(t,count);
   }
  }
  break;
 }catch(e){console.error('Attempt',trial,e);if(trial===3)throw e}
 finally{browser?.process()?.kill('SIGKILL')}
}

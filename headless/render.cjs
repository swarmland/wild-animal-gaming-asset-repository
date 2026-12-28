const {chromium}=require(process.env.HOME+'/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright')
const fs=require('fs'), path=require('path')
const [mode,num]=process.argv.slice(2), count=Number(num)
if(!['catsteady','thighcoat','ventral','innerarm','eargrain','throatflow','dogsoil','elesoil','wristflow','wingfit','catleather','shinwrinkle','doggrain','catdepth','understory','folds','planum','joints','reverse','steps','latitude','dogshoulder','ribcage','mantle','nailbed','plates','hidefit','seat','pelt','pelage','stripefit','solecast','footlight','catpads','pawpress','pawshade','ankles','legcoat','endfur','scapfur','catbib','browmask','brow','cheekhide','jowl','canine','catrim','catpin','earlight','earcoat','doglid','doggloss','dogiris','plains','dogfocus','catfocus','forestblink','foresteye','irisfilm','nosecoat','nasal','tigerpad','crest','forehead','orbital','skydome','amber','lidjoin','suntest','ambertest','jawcoat','brushswing','catstrand','strandtest','catwhisk','vibrissae','dognape','neckline','jawtrim','chincoat','dust','soledust','lens','legsky','dapple','clearing','glint','dogsoles','soles','padload','lobes','pendulum','reach','sweep','earfur','soil','axilla','abdomen','legdepth','catneck','rearcoat','knuckle','archfit','hipflow','haunch','hocks','toes','wear','luster','ivory','bars','cuffs','dogleather','sniff','swat','ruff','bib','chest','hind','grip','plume','gaze','temple','stripes','load','chin','focus','pinna','saddle','dogridge','backcoat','shaftskin','backhide','hiphide','armhide','earshade','rimroll','temples','eargap','earfold','fan','scapula','stalkfeet','walkfeet','trotfeet','pads','bridge','muzzle','coat','hockshape','dogsteady','flaglight','dogtip','tailtip','shinfur','ringfur','tail','dogears','tigears','nape','trunk','dogcoat','light','scan','listen','faces','show','eye','elephant','tiger','wild-dog'].includes(mode)||!Number.isInteger(count)||count<1||count>(['reverse','steps'].includes(mode)?1080:720))throw Error('Invalid capture arguments')
const checkFloor=process.argv[4]==='--check-floor'
const stream=process.argv[4]==='--video'
;(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--mute-audio','--disable-background-networking','--enable-unsafe-swiftshader']})
 let encoder,done,packServer
 try {
 if(stream){
  const fps=['joints','show','tiger','elephant','wild-dog'].includes(mode)?24:30
  encoder=require('child_process').spawn('ffmpeg',['-v','error','-y','-framerate',String(fps),'-f','image2pipe','-c:v','mjpeg','-i','pipe:0','-an','-c:v','libx264','-threads','4','-pix_fmt','yuv420p','-crf',process.env.FILM_CRF||'15','-movflags','+faststart','/private/tmp/film-'+mode+'.mp4'],{stdio:['pipe','ignore','inherit']})
  done=new Promise(resolve=>encoder.once('close',resolve))
  encoder.stdin.on('error',err=>console.error(err.message))
 }
 const page=await browser.newPage({viewport:{width:1440,height:900}})
 let renderError
 page.on('console',m=>{
  const line=m.text().slice(0,300)
  console.log(line)
  if(/^(?:SHADER ERROR:|SCRIPT ERROR:|ERROR:)/m.test(line))renderError??=new Error(line)
 })
 page.on('pageerror',e=>{renderError??=e})
 const ensureRendered=()=>{if(renderError)throw renderError}
 // Stream the local package directly to Chromium. Large base64-encoded
 // responses exceed the debugging protocol's single-message limit.
 const pack='/private/tmp/fauna-web/index.pck'
 const token=require('crypto').randomBytes(16).toString('hex')
 packServer=require('http').createServer((req,res)=>{
  if(req.method!=='GET'||req.url!=='/index.pck'||req.headers['x-capture']!==token){
   res.writeHead(404).end();return
  }
  res.writeHead(200,{'Content-Type':'application/octet-stream','Content-Length':fs.statSync(pack).size})
  fs.createReadStream(pack).on('error',e=>res.destroy(e)).pipe(res)
 })
 await new Promise((resolve,reject)=>packServer.once('error',reject).listen(0,'127.0.0.1',resolve))
 const origin='http://127.0.0.1:'+packServer.address().port
 await page.route('**/*',r=>{
  let url=new URL(r.request().url()),p='/private/tmp/fauna-web/'+path.basename(url.pathname)
  if(url.origin!==origin||!fs.existsSync(p))return r.abort()
  if(url.pathname==='/index.pck')return r.continue({headers:{...r.request().headers(),'x-capture':token}})
  if(p.endsWith('index.html'))return r.fulfill({contentType:'text/html',body:fs.readFileSync(p,'utf8').replace('"args":[]','"args":["--audio-driver","Dummy"]')})
  return r.fulfill({path:p})
 })
 const dir='/private/tmp/cap-'+mode
 fs.mkdirSync(dir,{recursive:true})
 let received=0
 await page.exposeFunction('storeImage',(i,jpg)=>{
 if(i!==received)throw Error('unexpected frame '+i+' at '+received)
 const frame=Buffer.from(jpg.split(',')[1],'base64')
 if(stream)encoder.stdin.write(frame)
 else fs.writeFileSync(dir+'/'+String(i).padStart(4,'0')+(['forestblink','latitude','suntest','ambertest','catstrand','strandtest'].includes(mode)?'.png':'.jpg'),frame)
 received++
 if(received===1||received%60===0)console.log(received,new Date().toISOString())
 })
 await page.addInitScript(({mode,count,checkFloor})=>{
 window.checkFloor=checkFloor
 window.mode=mode;window.count=count;window.snap=i=>window.storeImage(i,document.querySelector('canvas').toDataURL(['forestblink','latitude','suntest','ambertest','catstrand','strandtest'].includes(mode)?'image/png':'image/jpeg',.97))
 },{mode,count,checkFloor})
 await page.goto(origin+'/index.html')
 let t=Date.now(),last=0
 while(received<count){
 await page.waitForTimeout(300)
 ensureRendered()
 if(last!==received){last=received;t=Date.now()}
 if(Date.now()-t>(received===0?150000:60000))throw Error('no new frame at '+last)
 }
 if(checkFloor||mode==="faces"||mode==="light"){await page.waitForFunction(()=>Number.isInteger(window.failures));if(await page.evaluate(()=>window.failures))throw Error("Shadow or iris mask regression")}
 ensureRendered()
 if(stream){
  encoder.stdin.end()
  if(await done!==0)throw Error('encoding failed')
  const frames=require('child_process').execFileSync('ffprobe',['-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','json','/private/tmp/film-'+mode+'.mp4'])
  if(Number(JSON.parse(frames).streams[0].nb_frames)!==count)throw Error('frame count mismatch')
  console.log('verified',mode,count)
 }
 }finally{if(encoder&&!encoder.stdin.writableEnded)encoder.stdin.destroy();await browser.close();packServer?.close()}
})().catch(e=>{console.error(e);process.exitCode=1})

// Run with node 3d/test_forms.cjs. Use the actual Three.js and loaders bundled in the game.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),vm=require('node:vm');
const read=file=>fs.readFileSync(path.join(__dirname,file),'utf8');
const specs=[...read('../index.html').matchAll(/(\w+):\s*\{ n: '([^']+)', evo: '([^']+)'([^\n]*)/g)];
const key=name=>name.toLowerCase().replace(/ä/g,'ae').replace(/ü/g,'ue').replace(/ö/g,'oe');
async function run(page,world){
 const src=read(page+'.html'),scripts=[...src.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m=>m[1]);
 for(const s of scripts)new vm.Script(s);
 const env={console:{warn(){},log(){},error:console.error}};
 vm.runInNewContext(scripts.find(s=>s.includes('THREE={')),env);
 const T=env.THREE;
 const loader=src.slice(src.indexOf('function makeResearcher('),src.indexOf('const animateResearcher=makeResearcher'));
 const forms=world===1?'':src.slice(src.indexOf('function formFile('),src.indexOf(world===2?'// ENDE STUFE 3':'function refresh(){',src.indexOf('function formFile(')));
 if(world===2){
  const defs=src.match(/const TEAM_NAMES = .*?;/)[0];
  const names=new Function(defs+'return TEAM_NAMES')();
  for(const [,id,name,evo,tail] of specs)if(tail.includes('c2: 1'))assert.deepEqual(names[id],[name,evo]);
  assert.ok(src.includes('syncMonForms(Trenn.team())'));
 }
 if(world===3){
  assert.ok(src.includes('syncMonForms(B.S().team)'));
  const core=read('../index.html');
  for(const marker of ["store: 'stoffmon-v1'",'if (!busy() || PL.moving) update(dt);','if (!UI.screen) draw(now);','requestAnimationFrame(loop);\n})();','<canvas id="world"'])assert.ok(core.includes(marker),marker);
  const bridge=vm.runInNewContext(src.match(/^const BRIDGE=(.*);$/m)[1]);
  new vm.Script(bridge);
  assert.ok(bridge.includes('evo: SPECIES[sp].evo'));
 }
 const figs=[];let calls=0,fail=false;
 async function fetch(url){
  calls++;
  if(fail)return {ok:false,status:404};
  const data=fs.readFileSync(path.join(__dirname,url));
  return {ok:true,arrayBuffer:async()=>Uint8Array.from(data).buffer};
 }
 const api=new Function('T','figs','fetch','console','let modelBytes,outfit;\n'+loader+'\n'+forms+'\nreturn {makeResearcher'+(world===1?'':',syncMonForms')+'}')(T,figs,fetch,env.console);
 let count=0;
 for(const [,id,name,evo,tail] of specs){
  const n=Number(tail.match(/\bc(\d+): 1/)?.[1]||1);
  if((world===3?n<3||n>11:n!==world))continue;
  count++;
  const g=new T.Group(),base=new T.Group();g.add(base);
  if(world===1){
   const play=api.makeResearcher(await (await fetch('models/'+key(evo)+'.glb')).arrayBuffer(),g);
   for(const action of [0,1,2])play(.016,action,1);
   continue;
  }
  const a={id,name,g,s:.82,top:1.05,label:name,tag:{lastChild:{nodeType:3}}};
  const f={a,mon:true,evo,play:()=>{}};figs.splice(0,figs.length,f);
  const sync=lvl=>api.syncMonForms(lvl?[{sp:id,lvl}]:[]);
  const start=calls;
  sync(0);sync(2);assert.equal(calls,start);
  if(count===1){
   fail=true;sync(3);await f.loading;fail=false;
   assert.equal(g.children[0],base);assert.equal(a.name,name);f.retryAt=0;
   sync(3);sync(0);await f.loading;assert.equal(g.children[0],base);
  }
  const before=calls;
  sync(3);sync(4);await f.loading;
  assert.equal(a.name,evo);assert.equal(a.tag.lastChild.nodeValue,' '+evo);
  assert.equal(g.children.length,1);assert.notEqual(g.children[0],base);
  assert.ok(Number.isFinite(a.top)&&a.top>=1.05,evo);
  for(const action of [0,1,2])for(let i=0;i<20;i++)f.play(.05,action,i*.05);
  g.updateMatrixWorld();g.traverse(o=>assert.ok(o.matrixWorld.elements.every(Number.isFinite)));
  sync(5);sync(2);assert.equal(g.children[0],base);assert.equal(a.name,name);
  sync(4);assert.equal(a.name,evo);assert.equal(calls,before+(count===1?0:1));
 }
 assert.equal(count,world===1?11:world===2?4:74);console.log(page,count,'OK');
}
(async()=>{await run('kolbenhausen',1);await run('salzhafen',2);await run('welt',3)})().catch(e=>{console.error(e);process.exitCode=1});

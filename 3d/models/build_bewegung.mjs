// Node.js 18+: node 3d/models/build_bewegung.mjs [models directory]
// Reruns skip existing Walk/Sit clips. Only resident GLBs are updated.
import fs from 'node:fs'
import path from 'node:path'
import {fileURLToPath} from 'node:url'
function read(raw){let view=new DataView(raw.buffer,raw.byteOffset),n=view.getUint32(12,true),s='';for(let i=20;i<20+n;i++)s+=String.fromCharCode(raw[i]);return [JSON.parse(decodeURIComponent(escape(s))),raw.slice(n+28)]}
// Append two in-place clips without re-exporting any meshes. glTF: Y up, +Z forward.
const pi=Math.PI, {sin,cos,atan2,acos,hypot}=Math
const add=(a,b)=>a.map((v,i)=>v+b[i]), times=(a,s)=>a.map(v=>v*s)
const sub=(a,b)=>add(a,times(b,-1)), len=a=>hypot(...a), unit=a=>times(a,1/len(a))
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0)
const cross=([x,y,z],[a,b,c])=>[y*c-z*b,z*a-x*c,x*b-y*a]
const conj=([x,y,z,w])=>[-x,-y,-z,w]
function mul(a,b){
  const u=a.slice(0,3),v=b.slice(0,3)
  return [...add(cross(u,v),add(times(u,b[3]),times(v,a[3]))),a[3]*b[3]-dot(u,v)]
}
const rotate=(q,v)=>mul(mul(q,[...v,0]),conj(q)).slice(0,3)
const aim=(a,b)=>unit([...cross(unit(a),unit(b)),1+dot(unit(a),unit(b))])
const rx=t=>[sin(t/2),0,0,cos(t/2)]
const ry=t=>[0,sin(t/2),0,cos(t/2)]
const limit=x=>Math.min(1,Math.max(-1,x))
function pose(bind,sit,t){
  const f={},h=bind.Hips[1],phase=2*pi*t,breath=sin(phase),stride=cos(phase)
  const lean=sit?.157+.015*breath:.044+.013*cos(2*phase)
  f.Torso=mul(ry(sit?.022*breath:-.078*stride),rx(lean))
  const nod=t>.55&&t<.8?.136*sin((t-.55)*4*pi)**2:0
  f.Head=mul(ry(sit?.083*sin(phase):.074*stride),rx(-lean+(sit?nod:.021*sin(2*phase))))
  f.Hips=sit?[0,.45,-.15]:[0,h*(.963-.024*cos(2*phase)),0]
  for(const side of ['R','L']){
    const sign=side==='L'?1:-1
    const u=bind['Shin'+side],v=bind['Boot'+side]
    const A=hypot(u[1],u[2]),B=hypot(v[1],v[2]),L=A+B
    const rest1=atan2(u[2],-u[1]),rest2=atan2(v[2],-v[1])
    let thigh,shin
    if(sit){
      thigh=rest1-pi/2
      shin=rest2
      // Keep the sole above the floor on long-legged characters.
      const rise=Math.max(0,B+bind.sole[side]-.45)
      if(rise>0) f['Boot'+side+':position']=add(v,rotate(rx(-shin),[0,rise,0]))
    }else{
      // Constant stance speed. Cubic return matches velocity on contact and lift-off.
      const p=(t+(sign===1?.5:0))%1,x=p*2-1
      const z=.278*L*(x<=0?-1-2*x:-1-2*x+12*x*x-8*x*x*x)
      const lift=x<=0?0:.139*L*sin(pi*x)**2
      const down=f.Hips[1]-bind.sole[side]-lift
      const d=hypot(down,z),phi=atan2(z,down)
      thigh=rest1-phi-acos(limit((A*A+d*d-B*B)/(2*A*d)))
      shin=rest2-phi+acos(limit((B*B+d*d-A*A)/(2*B*d)))
    }
    f['Thigh'+side]=rx(thigh)
    f['Shin'+side]=rx(shin-thigh)
    f['Boot'+side]=rx(-shin)
    if(!sit){
      // Smaller arc on the side carrying tools.
      const carrying=side==='L'
      if(carrying&&bind.staff){
        f.ArmL=rx(-.48+.094*stride)
        f.CuffL=rx(-1.28+.058*stride)
        f.HandL=rx(.81)
        continue
      }
      f['Arm'+side]=rx(-sign*stride*(carrying?.165:.31)-(carrying?.16:0))
      f['Cuff'+side]=rx(carrying?-1.27+.055*stride:-.237-.09*stride)
      f['Hand'+side]=rx(-.04)
      continue
    }
    // Solve the two arm links towards a wrist target just above each knee.
    const knee=add(bind['Thigh'+side],rotate(f['Thigh'+side],u))
    const elbow=bind['Cuff'+side],wrist=bind['Hand'+side]
    const shoulder=add(bind.Torso,rotate(f.Torso,bind['Arm'+side]))
    const scale=h/.85
    const staff=side==='L'&&bind.staff
    const target=add(knee,[staff?.061*scale:-sign*.008*scale,(staff?.078:.147)*scale,(staff?-.035:-.108)*scale])
    const dir=unit(sub(target,shoulder)),a=len(elbow),b=len(wrist)
    const dist=Math.min(a+b-.0005,len(sub(target,shoulder)))
    const along=(a*a+dist*dist-b*b)/(2*dist)
    const pole=[sign*.62,-1,-.72]
    const bend=unit(sub(pole,times(dir,dot(pole,dir))))
    const upper=add(times(dir,along),times(bend,Math.sqrt(Math.max(0,a*a-along*along))))
    const lower=sub(times(dir,dist),upper)
    const qa=aim(elbow,upper),qb=aim(wrist,lower)
    f['Arm'+side]=mul(conj(f.Torso),qa)
    f['Cuff'+side]=mul(conj(qa),qb)
    f['Hand'+side]=mul(conj(qb),staff?mul(ry(-.76),rx(-2.61)):mul(ry(sign*(side==='L'?.17:-.16)),rx(-1.19)))
  }
  return f
}
function bindPose(doc){
  const bind=Object.fromEntries(doc.nodes.map(n=>[n.name,n.translation]))
  bind.sole={}
  const left=doc.nodes.find(n=>n.name==='HandL')
  bind.staff=doc.meshes[left.mesh].primitives.some(p=>doc.accessors[p.attributes.POSITION].min[2]<-.39)
  for(const s of ['L','R']){
    const n=doc.nodes.find(x=>x.name==='Boot'+s)
    bind.sole[s]=-Math.min(...doc.meshes[n.mesh].primitives.map(p=>doc.accessors[p.attributes.POSITION].min[1]))
  }
  return bind
}
function append(raw){
  const [doc,bin]=read(raw)
  if(!['Idle','Greet','Explain'].every(name=>doc.animations?.some(a=>a.name===name)))return null
  if(doc.animations.some(a=>['Walk','Sit'].includes(a.name)))return null
  const bind=bindPose(doc),parts=[bin]
  let size=bin.length
  function accessor(rows,type,end){
    const values=Float32Array.from(rows.flat())
    const index=doc.bufferViews.push({buffer:0,byteOffset:size,byteLength:values.byteLength})-1
    parts.push(new Uint8Array(values.buffer))
    size+=values.byteLength
    const a={bufferView:index,componentType:5126,count:rows.length,type}
    if(end){a.min=[0];a.max=[end]}
    return doc.accessors.push(a)-1
  }
  for(const name of ['Walk','Sit']){
    const sit=name==='Sit',duration=sit?4:1,count=32
    const frames=Array.from({length:count+1},(_,i)=>pose(bind,sit,(i%count)/count))
    const input=accessor(frames.map((_,i)=>duration*i/count),'SCALAR',duration)
    const clip={name,channels:[],samplers:[]}
    for(const key of Object.keys(frames[0])){
      const node=doc.nodes.findIndex(n=>n.name===key.split(':')[0])
      const translation=frames[0][key].length===3
      if(node<1)throw Error('Invalid target '+key)
      const rows=frames.map(f=>f[key])
      if(!translation)for(let i=1;i<rows.length;i++)if(dot(rows[i-1],rows[i])<0)rows[i]=rows[i].map(x=>-x)
      const output=accessor(rows,translation?'VEC3':'VEC4')
      const sampler=clip.samplers.push({input,output,interpolation:'LINEAR'})-1
      clip.channels.push({sampler,target:{node,path:translation?'translation':'rotation'}})
    }
    doc.animations.push(clip)
  }
  doc.buffers[0].byteLength=size
  let json=unescape(encodeURIComponent(JSON.stringify(doc)))
  while(json.length%4)json+=' '
  const out=new Uint8Array(28+json.length+size)
  if(out.length>raw.length*1.15)throw Error('Growth exceeds 15%')
  const view=new DataView(out.buffer)
  function put(i,v){view.setUint32(i,v,true)}
  put(0,0x46546c67);put(4,2);put(8,out.length);put(12,json.length);put(16,0x4e4f534a)
  for(let i=0;i<json.length;i++)out[20+i]=json.charCodeAt(i)
  put(20+json.length,size);put(24+json.length,0x004e4942)
  let offset=28+json.length
  for(const part of parts){out.set(part,offset);offset+=part.length}
  return out
}
function validate(raw,out){
 const [original,before]=read(raw),[doc,buf]=read(out)
 const assert=(ok,label)=>{if(!ok)throw Error(label)}
 for(const k of ['nodes','animations','meshes','accessors','bufferViews'])assert(JSON.stringify(original[k])===JSON.stringify(doc[k].slice(0,original[k].length)),k)
 assert(before.every((x,i)=>buf[i]===x),'mesh data')
 assert(doc.animations.length===5&&out.length===new DataView(out.buffer).getUint32(8,true),'length')
 const bind=bindPose(doc)
 const metrics={growth:100*(out.length/raw.length-1),slip:0,ground:0,hand:0,seat:0,tilt:0}
 for(const clip of doc.animations.slice(-2)){
   const sit=clip.name==='Sit'
   const frames=Array.from({length:33},()=>({}))
   for(const {sampler,target} of clip.channels){
     const key=doc.nodes[target.node].name
     assert(key!=='Root','root')
     const s=clip.samplers[sampler]
     function vals(id){const a=doc.accessors[id],v=doc.bufferViews[a.bufferView];return new Float32Array(buf.buffer,v.byteOffset,v.byteLength/4)}
     const times=vals(s.input),values=vals(s.output),n=values.length/times.length
     assert(times.length===33&&times[0]===0&&times[32]===(sit?4:1),'duration')
     frames.forEach((f,i)=>{
       const row=Array.from(values.slice(i*n,(i+1)*n))
       assert(row.every(Number.isFinite)&&(n===3||Math.abs(len(row)-1)<1e-5),'values')
       if(i===32)assert(row.every((x,j)=>x===values[j]),'loop')
       f[key+(n===3&&key!=='Hips'?':position':'')]=row
     })
   }
   frames.forEach((f,i)=>{
    for(const side of ['R','L']){
     const qa=f['Thigh'+side],qb=mul(qa,f['Shin'+side])
     const leg=rotate(qa,bind['Shin'+side])
     const shin=rotate(qb,f['Boot'+side+':position']||bind['Boot'+side])
     const knee=add(bind['Thigh'+side],leg)
     const boot=add(f.Hips,add(knee,shin))
     if(sit){
       assert(len(sub(f.Hips,[0,.45,-.15]))<1e-6,'hips')
       metrics.tilt=Math.max(metrics.tilt,Math.abs(leg[1]),Math.abs(shin[2]))
       const arm=mul(f.Torso,f['Arm'+side]),cuff=mul(arm,f['Cuff'+side])
       const wrist=add(bind.Torso,add(rotate(f.Torso,bind['Arm'+side]),add(rotate(arm,bind['Cuff'+side]),rotate(cuff,bind['Hand'+side]))))
       const palm=add(wrist,rotate(mul(cuff,f['Hand'+side]),[0,-.093*bind.Hips[1]/.85,.017]))
       metrics.hand=Math.max(metrics.hand,len(sub(palm,add(knee,[0,.095*bind.Hips[1]/.85,0]))))
       metrics.seat=Math.max(metrics.seat,bind.sole[side]-boot[1])
     }else{
       metrics.ground=Math.max(metrics.ground,bind.sole[side]-boot[1])
       if((i+(side==='L'?16:0))%32<=16)metrics.slip=Math.max(metrics.slip,Math.abs(boot[1]-bind.sole[side]))
     }
    }
   })
 }
 return metrics
}
const directory=process.argv[2]||path.dirname(fileURLToPath(import.meta.url))
let count=0
for(const name of fs.readdirSync(directory).filter(n=>n.endsWith('.glb'))){
  const filename=path.join(directory,name)
  const raw=new Uint8Array(fs.readFileSync(filename))
  const out=append(raw)
  if(!out)continue
  const metrics=validate(raw,out)
  console.log(name,metrics)
  fs.writeFileSync(filename,out)
  count++
}
console.log('Updated',count)

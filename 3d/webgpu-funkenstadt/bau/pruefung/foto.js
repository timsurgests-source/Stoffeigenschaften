// In manchen Umgebungen kommt eine WebGPU-Zeichenflaeche nicht auf der Seite an (Bildschirmfoto schwarz), obwohl richtig gerechnet wird.
// Darum zeichnet das Spiel im Test in ein eigenes Bild; foto() liest es zurueck und legt es als gewoehnliche Zeichenflaeche darueber.
//   const foto=require('./foto');  await page.addInitScript(foto.vorher);  ...  await foto(page,'name.png');
function vorher(){
 // Auf einem Rechner ohne Grafikkarte stauen sich sonst hunderte Bilder: jedes neue Bild wartet, bis das vorige fertig gerechnet ist; waehrend des Fotos ruht alles
 const raf=window.requestAnimationFrame.bind(window),l=[];window.requestAnimationFrame=f=>raf(async()=>{for(const x of window.FOTO_||[])await x.o_?.device.queue.onSubmittedWorkDone();window.HALT_?l.push(f):f(performance.now())});window.halt_=an=>{window.HALT_=an;if(!an)l.splice(0).forEach(f=>raf(f))};
 if(!window.GPUCanvasContext)return;const P=GPUCanvasContext.prototype,conf=P.configure,L=window.FOTO_=new Set();
 P.configure=function(o){this.o_=o;this.t_=null;L.add(this);return conf.call(this,o)};
 P.getCurrentTexture=function(){const c=this.canvas;if(!this.t_||this.t_.width!==c.width||this.t_.height!==c.height){this.t_?.destroy();this.t_=this.o_.device.createTexture({size:[c.width,c.height],format:this.o_.format,usage:23})}return this.t_};
 window.foto=async()=>{for(const x of L){const c=x.canvas,t=x.t_;if(!t||!c.isConnected)continue;const d=x.o_.device,w=t.width,h=t.height,z=Math.ceil(w*4/256)*256,b=d.createBuffer({size:z*h,usage:9}),e=d.createCommandEncoder();
  e.copyTextureToBuffer({texture:t},{buffer:b,bytesPerRow:z},[w,h]);d.queue.submit([e.finish()]);await b.mapAsync(1);const q=new Uint8Array(b.getMappedRange()),a=new Uint8ClampedArray(w*h*4),tausch=t.format.startsWith('bgra');
  for(let y=0;y<h;y++)a.set(q.subarray(y*z,y*z+w*4),y*w*4);for(let i=0;i<a.length;i+=4){if(tausch){const r=a[i];a[i]=a[i+2];a[i+2]=r}a[i+3]=255}b.destroy();
  let k=c.foto_;if(!k){k=c.foto_=document.createElement('canvas');c.after(k)}k.width=w;k.height=h;const s=getComputedStyle(c);k.style.cssText=`position:absolute;left:${c.offsetLeft}px;top:${c.offsetTop}px;width:${s.width};height:${s.height};pointer-events:none;z-index:${s.zIndex}`;k.getContext('2d').putImageData(new ImageData(a,w,h),0,0)}};
}
const foto=async(p,pfad)=>{await p.evaluate(async()=>{window.halt_?.(true);window.foto&&await window.foto()});const b=await p.screenshot({path:pfad});await p.evaluate(()=>window.halt_?.(false));return b};foto.vorher=vorher;module.exports=foto;

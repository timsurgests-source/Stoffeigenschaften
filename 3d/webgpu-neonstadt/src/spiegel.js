// Spiegelbild der ganzen Stadt im nassen Boden: Der Boden ist ueberall genau eben (y = 3), deshalb reicht ein zweiter Blick von unten durch die Erde. Dafuer gibt es eine eigene, vereinfachte Szene (sparsame Netze, Mittelfarben, Leuchtendes)
import * as T from 'three/webgpu';
import {Fn,If,Loop,vec2,vec3,vec4,float,int,uniform,uniformArray,texture,attribute,varying,uv,mix,max,min,dot,abs,floor,fract,pow,length,log2,smoothstep,step,clamp,select,normalize,cameraPosition,cameraProjectionMatrix,cameraViewMatrix,modelWorldMatrix,positionLocal,positionWorld,normalWorldGeometry,interleavedGradientNoise,screenCoordinate,sin} from 'three/tsl';
import {W,U} from './welt.js';
import {MITTEL} from './schichten.js';
import {stadtLicht,leuchtet,STAERKE} from './licht.js';
import {himmelFarbe,himmelGrob,nebelKnoten} from './himmel.js';
import {fensterAn,zimmerFarbe,fassadeMaske} from './raeume.js';
import {schild} from './stadt.js';
export const H=3;
export const spiegel={szene:new T.Scene(),teil:.5,takt:1,an:uniform(1),vp:uniform(new T.Matrix4()),zoom:uniform(2),seite:uniform(1.7),hoch:uniform(400),n:uniform(7),paare:[],naechst:0};
const rt=new T.RenderTarget(8,8,{type:T.HalfFloatType,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter,magFilter:T.LinearFilter,depthBuffer:true});rt.texture.name='Spiegelbild';
const kam=new T.PerspectiveCamera(),bildT=texture(rt.texture),dreh=new T.Matrix4().makeScale(1,-1,1),um=new T.Matrix4().set(1,0,0,0,0,-1,0,2*H,0,0,1,0,0,0,0,1),gr=new T.Vector2();kam.matrixAutoUpdate=false;kam.matrixWorldAutoUpdate=false;
export function spiegeln(m,wie){m.matrixAutoUpdate=false;m.updateMatrix();spiegel.szene.add(m);if(wie)spiegel.paare.push([m,wie]);return m}   // wie = Vorbild in der echten Szene: beide sind immer gleichzeitig sichtbar
const sichtbar=o=>{for(;o;o=o.parent)if(!o.visible)return false;return true};
// Punkte unter dem Boden auf Bodenhoehe schieben: Fundamente und Becken stehen dem Blick von unten sonst im Weg
export const ueberBoden=()=>{const p=modelWorldMatrix.mul(vec4(positionLocal,1)).toVar();p.y.assign(max(p.y,H-.012));return p};
function stadtMaterial(){
 const m=new T.MeshBasicNodeMaterial(),vT=varying(attribute('ton','vec4'),'vTon'),vI=varying(attribute('info','vec4'),'vInfo'),vL=stadtLicht(),vP=varying(vec3(0),'vOrt'),mi=uniformArray(MITTEL.map(c=>new T.Vector3(...c)),'vec3'),vA=varying(leuchtet(attribute('info','vec4').z.mul(255),attribute('info','vec4').w),'vAn');
 m.vertexNode=Fn(()=>{const p=ueberBoden();vP.assign(p.xyz);return cameraProjectionMatrix.mul(cameraViewMatrix.mul(p))})();
 m.colorNode=Fn(()=>{
  const i=vI.x.mul(255).add(.5).floor().toInt().toVar(),art=vI.y.mul(255).add(.5).floor().toInt().toVar(),t=vT.rgb.mul(2).toVar(),q=uv().toVar(),hell=U.fensterHell.toVar(),umg=himmelGrob(normalize(normalWorldGeometry.add(vec3(0,.6,0)))).mul(.9).add(U.sonneFarbe.mul(max(dot(normalWorldGeometry,U.sonne),0)).mul(.32)),licht=vL.mul(U.lampen.mul(STAERKE)).toVar();
  const w=mi.element(min(i,int(23))).mul(t).toVar(),c=w.mul(licht.add(umg.mul(vT.a))).toVar();
  If(art.greaterThan(0),()=>{
   If(art.equal(1),()=>{c.assign(mix(vec3(.010,.012,.018).add(umg.mul(.15)),zimmerFarbe(vT.gb).mul(vec3(.62,.52,.44)).mul(hell.mul(2.3)),fensterAn(vT.r,vI.w)))});
   If(art.equal(2).or(art.equal(5)).or(art.equal(11)).or(art.equal(13)).or(art.equal(3)).or(art.equal(10)),()=>{c.assign(t.mul(vA.mul(hell).mul(art.equal(11).select(float(4.0),float(2.9)))))});
   If(art.equal(4),()=>{c.assign(vec3(.02,.30,.34).mul(hell.mul(vA)))});
   If(art.equal(8),()=>{c.assign(vec3(.70,.62,.63).mul(licht.add(umg.mul(vT.a))))});
   If(art.equal(12),()=>{c.assign(vec3(1,.74,.48).mul(hell.mul(vT.b).mul(3.0)).mul(mix(.55,1.1,smoothstep(.3,2.6,q.y))))});
   If(art.equal(14),()=>{const f=fassadeMaske(q,vT.r.mul(2.4).add(1.6),vT.g,vT.b,vI.w);c.assign(mix(mi.element(min(i,int(23))).mul(licht.add(umg.mul(vT.a))),mix(vec3(.010,.012,.018).add(umg.mul(.12)),zimmerFarbe(vec2(fract(f.h.mul(91)),fract(f.h.mul(37)))).mul(vec3(.62,.52,.44)).mul(hell.mul(2.0)),f.an),f.in_))});
   If(art.equal(15).or(art.equal(16)),()=>{const u=q.div(64),leu=art.equal(16),z=schild.zeichen.sample(u).level(2),p=schild.plakate.sample(u).level(3).rgb,b=select(i.equal(0),t.mul(z.g.mul(.8)).add(z.r.mul(.9)),p).toVar();c.assign(select(leu,b.mul(t.mul(select(i.equal(0),float(0),float(1))).add(select(i.equal(0),float(1),float(0)))).mul(hell.mul(2.5).mul(vA)).add(b.mul(licht).mul(.4)),b.mul(licht.add(umg))))});
  });
  return vec4(min(c,vec3(12)),1)})();
 return m;
}
// Netz ohne eigenen Speicher: dieselben Punkte, aber immer die sparsame Fassung
export function sparNetz(g){const n=new T.BufferGeometry(),k=g.userData;for(const a in g.attributes)n.setAttribute(a,g.attributes[a]);n.setIndex(g.index);n.boundingBox=g.boundingBox;n.boundingSphere=g.boundingSphere;if(k.f)n.setDrawRange(k.i,k.f);n.userData=k;return n}
let mat;export const stadtSpiegeln=(x)=>{mat??=stadtMaterial();const m=new T.Mesh(sparNetz(x.geometry),mat);m.name='Spiegel '+x.name;m.position.copy(x.position);m.scale.copy(x.scale);return spiegeln(m,x)};
export function spiegelBau(){
 const s=spiegel.szene;s.fogNode=nebelKnoten();
 const m=new T.MeshBasicNodeMaterial({side:T.BackSide,depthWrite:false,fog:false});m.colorNode=Fn(()=>vec4(himmelFarbe(normalize(positionLocal)),1))();const k=new T.Mesh(new T.SphereGeometry(2400,32,20),m);k.frustumCulled=false;k.renderOrder=-5;k.name='Spiegelhimmel';s.add(k);W.takt.push(()=>k.position.set(W.kamera.position.x,H,W.kamera.position.z));
}
let nr=0;
export function spiegelBild(){                    // vor jedem Bild: Kamera spiegeln und die Spiegelszene zeichnen
 if(!spiegel.an.value||W.raum||nr++%spiegel.takt)return;const R=W.R,k=W.kamera;k.updateMatrixWorld();if(k.position.y<H+.05)return;
 R.getDrawingBufferSize(gr);const b=Math.max(8,Math.round(gr.x*spiegel.teil)),h=Math.max(8,Math.round(gr.y*spiegel.teil));if(rt.width!==b||rt.height!==h)rt.setSize(b,h);
 kam.fov=k.fov;kam.aspect=k.aspect;kam.near=k.near;kam.far=k.far;kam.coordinateSystem=k.coordinateSystem;kam._reversedDepth=W.R.reversedDepthBuffer;kam.updateProjectionMatrix();
 kam.matrixWorld.multiplyMatrices(um,k.matrixWorld).multiply(dreh);kam.matrixWorldInverse.copy(kam.matrixWorld).invert();kam.matrixWorld.decompose(kam.position,kam.quaternion,kam.scale);
 spiegel.vp.value.multiplyMatrices(kam.projectionMatrix,kam.matrixWorldInverse);spiegel.zoom.value=1/Math.tan(k.fov*Math.PI/360);spiegel.seite.value=k.aspect;spiegel.hoch.value=h;
 for(const [m,o] of spiegel.paare)m.visible=sichtbar(o);
 const alt=R.getRenderTarget(),mr=R.getMRT();R.setMRT(null);R.setRenderTarget(rt);R.render(spiegel.szene,kam);R.setRenderTarget(alt);R.setMRT(mr);
}
// Was spiegelt sich am Punkt P? n = Neigung der Wasserhaut (x, z), rauh = Streuung (0 = Pfuetze, .06 = feuchter Asphalt), V = Blick. Rauer Boden zieht die Lichter in die Laenge, wie auf jeder nassen Strasse
export const spiegelung=Fn(([P,n,rauh,V])=>{
 const c=spiegel.vp.mul(vec4(P,1)).toVar(),u0=c.xy.div(c.w).mul(vec2(.5,-.5)).add(.5).toVar(),f=V.xz.div(length(V.xz).max(.05)).toVar(),steil=clamp(V.y.negate(),.03,1).toVar(),z=spiegel.zoom.toVar();
 u0.addAssign(vec2(dot(n,vec2(f.y.negate(),f.x)).mul(steil).div(spiegel.seite),dot(n,f)).mul(z));
 const s=vec3(0).toVar(),N=float(spiegel.n).toVar(),r1=interleavedGradientNoise(screenCoordinate.add(fract(U.zeit.mul(7.77)).mul(171))).toVar(),r2=fract(r1.mul(37.7).add(.31)).toVar(),st=log2(max(rauh.mul(z).mul(spiegel.hoch).mul(1.6).div(N),1)).mul(.72).toVar();
 If(rauh.lessThan(.006),()=>{s.assign(bildT.sample(u0.add(vec2(r1.sub(.5).div(spiegel.seite),r2.sub(.5)).mul(1.5).div(spiegel.hoch))).level(0).rgb)}).Else(()=>{
  Loop(int(spiegel.n),({i})=>{const p=float(i).add(r1).div(N).mul(2).sub(1).toVar(),g=p.div(float(1.12).sub(p.mul(p))).mul(.86).toVar(),q=fract(r2.add(float(i).mul(.618))).mul(2).sub(1);   // Gauss-aehnlich verteilte Neigungen
   s.addAssign(min(bildT.sample(u0.add(vec2(q.mul(steil).mul(1.1).div(spiegel.seite),g).mul(rauh.mul(z)))).level(st).rgb,vec3(5)))});s.divAssign(N)});
 return s});

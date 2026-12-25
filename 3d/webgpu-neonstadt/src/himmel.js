// Himmel: grobes HDR-Bild x feine Zeichnung, ziehende Wolken, Umgebungslicht (PMREM), Hoehennebel
import * as T from 'three/webgpu';
import {Fn,vec2,vec3,vec4,float,texture,uniform,atan,asin,exp2,exp,fract,mix,max,dot,pow,smoothstep,clamp,positionWorld,cameraPosition,normalize,fog,abs,select,positionLocal,length,sin,cos} from 'three/tsl';
import {W,U,lade,klemm} from './welt.js';
import {ZEITEN} from './licht.js';
import {S} from './schichten.js';
const GRAD=Math.PI/180,bilder={};let meta;
const leer=new T.DataTexture(new Uint16Array(4),1,1,T.RGBAFormat,T.HalfFloatType);leer.needsUpdate=true;
const grob=texture(leer),fein=texture(leer),spanne=uniform(1),stufen=uniform(2.5),hub=uniform(0);
async function bild(n){
 if(bilder[n])return bilder[n];
 const m=meta[n],[a,b]=await Promise.all([lade(`himmel/${n}.f16`),lade(`himmel/${n}.webp`,'blob',2)]);
 const g=new T.DataTexture(new Uint16Array(a),m.b,m.h,T.RGBAFormat,T.HalfFloatType);g.wrapS=T.RepeatWrapping;g.magFilter=g.minFilter=T.LinearFilter;g.needsUpdate=true;
 const bm=await createImageBitmap(b,{colorSpaceConversion:'none',premultiplyAlpha:'none'});
 const f=new T.Texture(bm);f.flipY=false;f.wrapS=T.RepeatWrapping;f.magFilter=f.minFilter=T.LinearFilter;f.generateMipmaps=false;f.colorSpace=T.NoColorSpace;f.needsUpdate=true;
 return bilder[n]={g,f,m};
}
const huv=d=>{const phi=atan(d.z,d.x).sub(U.drehung);return vec2(phi.div(Math.PI*2).add(.5),float(Math.PI/2).sub(asin(clamp(d.y,-1,1))).div(spanne))};
// Abendrot: dunkle Himmelsseite aufhellen, grelle Stelle um die Sonne daempfen
const heben=c=>c.mul(pow(max(dot(c,vec3(.2126,.7152,.0722)),.004).div(.5),hub.negate()));
// nur das grobe Bild: fuer Nebel, matte Spiegelungen
// Lichterglocke der Stadt: am Horizont rosa bis violett, darueber von unten angestrahlte Wolkenfetzen
const glocke=d=>mix(vec3(.052,.030,.062),vec3(.105,.045,.052),smoothstep(.22,.0,d.y)).mul(exp(d.y.max(0).mul(-4.6))).mul(U.lampen);
const wolken=d=>{const p=d.xz.div(d.y.max(0).add(.16)),t=U.zeit.mul(.0016),a=S.r.sample(p.mul(.055).add(vec2(t,t.mul(.4)))).level(0),b=S.r.sample(p.mul(.17).add(vec2(t.mul(2.1),t))).level(0);return smoothstep(.44,.80,a.r.mul(.62).add(b.g.mul(.27)).add(b.a.mul(.11))).mul(smoothstep(.0,.16,d.y))};
export const himmelGrob=Fn(([d])=>heben(grob.sample(huv(d)).level(0).rgb.toVar()).mul(U.himmel).add(glocke(d)));
export const himmelFarbe=Fn(([d])=>{
 const uv=huv(d).toVar(),hoch=smoothstep(.03,.6,d.y);
 const lauf=U.zeit.mul(.0115),p0=fract(lauf),p1=fract(lauf.add(.5)),weg=vec2(.020,.0012).mul(hoch.mul(.8).add(.2));
 const a=fein.sample(uv.sub(weg.mul(p0.sub(.5)))).level(0).rgb,b=fein.sample(uv.sub(weg.mul(p1.sub(.5)))).level(0).rgb;
 const z=mix(a,b,abs(p0.mul(2).sub(1))).sub(.5).mul(2).mul(stufen);
 const c=heben(grob.sample(uv).level(0).rgb.toVar()).mul(exp2(z)).mul(U.himmel).add(glocke(d)).toVar(),w=wolken(d).mul(smoothstep(.02,.2,U.lampen)).toVar();
 return mix(c,c.mul(.35).add(mix(vec3(.020,.013,.026),vec3(.050,.022,.030),smoothstep(.55,.05,d.y)).mul(U.lampen.mul(2))),w.mul(.85));
});
// Hoehennebel mit Sonnenschein: Farbe = Himmel am Horizont in Blickrichtung
export const nebelFarbe=Fn(([d])=>{
 const h=normalize(vec3(d.x,max(d.y,.035),d.z)),g=himmelGrob(h),s=max(dot(d,U.sonne),0);
 return mix(g,U.nebelFarbe,.42).add(U.nebelSonne.mul(pow(s,9).mul(.55).add(pow(s,60).mul(.45))));
});
export const nebelMenge=Fn(([p,c])=>{
 const v=p.sub(c),l=length(v),H=U.nebelHoehe,dy=v.y,a=exp(c.y.max(0).negate().div(H)),k=dy.div(H);
 const m=select(abs(k).greaterThan(.001),float(1).sub(exp(k.negate())).div(k),float(1));
 return float(1).sub(exp(l.mul(U.nebelDichte).mul(a).mul(m).negate()));
});
export function nebelKnoten(){const d=normalize(positionWorld.sub(cameraPosition));return fog(nebelFarbe(d),nebelMenge(positionWorld,cameraPosition))}

let kuppel,pm,umScene,umRT;const bodenFarbe=uniform(new T.Color());
export async function himmelBau(szene,R){
 meta=await lade('himmel/himmel.json','json');W.himmelMeta=meta;
 const m=new T.MeshBasicNodeMaterial({side:T.BackSide,depthWrite:false,depthTest:true,fog:false});
 m.colorNode=Fn(()=>{const d=normalize(positionLocal),c=himmelFarbe(d).toVar(),w=dot(d,U.sonne);
  c.addAssign(vec3(U.sonneFarbe).mul(smoothstep(.99990,.99996,w).mul(70).add(pow(max(w,0),2500).mul(3)).add(pow(max(w,0),180).mul(.35))).mul(U.scheibe));
  c.assign(mix(c,nebelFarbe(d),smoothstep(.045,-.002,d.y)));return vec4(c,1)})();
 kuppel=new T.Mesh(new T.SphereGeometry(2600,48,32),m);kuppel.frustumCulled=false;kuppel.renderOrder=5;kuppel.name='Himmel';kuppel.castShadow=false;szene.add(kuppel);
 W.takt.push(()=>kuppel.position.copy(W.kamera.position));
 // Umgebungslicht: Himmel + angestrahlter Boden
 pm=new T.PMREMGenerator(R);umScene=new T.Scene();const um=new T.MeshBasicNodeMaterial({side:T.BackSide,fog:false,depthWrite:false});
 um.colorNode=Fn(()=>{const d=normalize(positionLocal),o=himmelGrob(normalize(vec3(d.x,max(d.y,.02),d.z)));return vec4(mix(bodenFarbe,o,smoothstep(-.12,.03,d.y)),1)})();
 umScene.add(new T.Mesh(new T.SphereGeometry(10,48,32),um));
}
export async function zeitSetzen(n,szene){
 const z=ZEITEN[n],{g,f,m}=await bild(n);W.zeit=n;W.z=z;
 grob.value=g;fein.value=f;spanne.value=(90-m.unten)*GRAD;hub.value=z.hub||0;stufen.value=m.stufen;
 const az=z.az*GRAD,ho=z.hoehe*GRAD;U.sonne.value.set(Math.cos(az)*Math.cos(ho),Math.sin(ho),Math.sin(az)*Math.cos(ho));
 U.drehung.value=az-(m.sonne_u-.5)*Math.PI*2;U.himmel.value.setRGB(...(z.himmelTon||[1,1,1]).map(v=>v*z.himmel));U.sonneFarbe.value.setRGB(...z.sonne);
 const b=z.nebel;U.nebelDichte.value=b.dichte;U.nebelHoehe.value=b.hoehe;U.nebelFarbe.value.setRGB(...b.farbe);U.nebelSonne.value.setRGB(...b.sonne);
 U.nass.value=z.nass;U.lampen.value=z.lampen;U.fenster.value=z.fenster;U.fensterHell.value=Math.min(1,.52/z.belichtung);U.scheibe.value=z.scheibe;U.umgebung.value=z.umgebung/z.himmel;
 if(W.sonne){W.sonne.color.setRGB(1,1,1);const s=Math.max(...z.sonne);W.sonne.color.setRGB(z.sonne[0]/s,z.sonne[1]/s,z.sonne[2]/s);W.sonne.intensity=s;W.sonne.position.copy(U.sonne.value).multiplyScalar(100)}
 const sh=Math.sin(ho);bodenFarbe.value.setRGB(...[.17,.145,.11].map((a,i)=>a/Math.PI*(z.sonne[i]*sh*.8+m.E[i]*z.himmel)));
 const alt=umRT;umRT=pm.fromScene(umScene,.02,.1,50);szene.environment=umRT.texture;szene.environmentIntensity=z.umgebung/z.himmel;if(alt)alt.dispose();
 W.zeitGesetzt&&W.zeitGesetzt(z);
}

// Himmel: grobes HDR-Bild x feine Zeichnung, ziehende Wolken, Umgebungslicht (PMREM), Hoehennebel
import * as T from 'three/webgpu';
import {Fn,vec2,vec3,vec4,ivec2,float,texture,textureSize,screenCoordinate,min,uniform,atan,asin,exp2,exp,fract,mix,max,dot,pow,smoothstep,clamp,positionWorld,cameraPosition,normalize,fog,abs,select,positionLocal,length,sin} from 'three/tsl';
import {W,U,lade} from './welt.js';
import {ZEITEN} from './licht.js';
const GRAD=Math.PI/180,bilder={};let meta;
const leer=new T.DataTexture(new Uint16Array(4),1,1,T.RGBAFormat,T.HalfFloatType);leer.needsUpdate=true;
const punkt=()=>{const t=new T.DataTexture(new Uint8Array([128,128,128,255]),1,1);t.needsUpdate=true;return t},mitte=punkt(),grob=texture(leer),hell=texture(mitte),bunt=texture(mitte),spanne=uniform(1),stufen=uniform(2.5),hub=uniform(0);
async function bild(n){
 if(bilder[n])return bilder[n];
 const m=meta[n],[a,b]=await Promise.all([lade(`himmel/${n}.f16`),lade(`himmel/${n}.webp`,'blob',2)]);
 const g=new T.DataTexture(new Uint16Array(a),m.b,m.h,T.RGBAFormat,T.HalfFloatType);g.wrapS=T.RepeatWrapping;g.magFilter=g.minFilter=T.LinearFilter;g.needsUpdate=true;
 const bm=await createImageBitmap(b,{colorSpaceConversion:'none',premultiplyAlpha:'none'});
 const f=new T.Texture(bm);f.flipY=false;f.magFilter=f.minFilter=T.NearestFilter;f.generateMipmaps=false;f.colorSpace=T.NoColorSpace;f.needsUpdate=true;
 return bilder[n]={g,f,m};
}
// Als ein Bild braucht die Zeichnung 37 MB im Grafikspeicher. Wie beim JPEG liegt darum die Helligkeit in voller, die Farbe in halber Aufloesung: 15 MB. Die Grafikkarte rechnet selbst um
const zeichnung=uv=>{const y=hell.sample(uv).level(0).r,c=bunt.sample(uv).level(0).rg.sub(.5);return vec3(y.add(c.y.mul(1.402)),y.sub(c.x.mul(.344)).sub(c.y.mul(.714)),y.add(c.x.mul(1.772)))};
let teiler;
function zerlegen(q){
 if(!teiler){const quelle=texture(q.f),grau=c=>dot(c,vec3(.299,.587,.114)),p=ivec2(screenCoordinate.xy),a=new T.NodeMaterial(),b=new T.NodeMaterial();
  a.fragmentNode=Fn(()=>vec4(grau(quelle.load(p).rgb),0,0,1))();
  b.fragmentNode=Fn(()=>{const e=ivec2(textureSize(quelle,0)).sub(1),s=vec3(0).toVar();for(const v of [[0,0],[1,0],[0,1],[1,1]])s.addAssign(quelle.load(min(p.mul(2).add(ivec2(...v)),e)).rgb.mul(.25));const y=grau(s);return vec4(s.b.sub(y).mul(.564).add(.5),s.r.sub(y).mul(.713).add(.5),0,1)})();
  teiler={quelle,a:new T.QuadMesh(a),b:new T.QuadMesh(b)}}
 const {width:w,height:h}=q.f.image,R=W.R,alt=R.getRenderTarget(),ziel=(w,h,format)=>new T.RenderTarget(w,h,{format,type:T.UnsignedByteType,depthBuffer:false,wrapS:T.RepeatWrapping,magFilter:T.LinearFilter,minFilter:T.LinearFilter});
 q.hell=ziel(w,h,T.RedFormat);q.bunt=ziel(w>>1,h+1>>1,T.RGFormat);teiler.quelle.value=q.f;
 R.setRenderTarget(q.hell);teiler.a.render(R);R.setRenderTarget(q.bunt);teiler.b.render(R);R.setRenderTarget(alt);q.f.dispose();q.f.needsUpdate=true;
}
const huv=d=>{const phi=atan(d.z,d.x).sub(U.drehung);return vec2(phi.div(Math.PI*2).add(.5),float(Math.PI/2).sub(asin(clamp(d.y,-1,1))).div(spanne))};
// Abendrot: dunkle Himmelsseite aufhellen, grelle Stelle um die Sonne daempfen
const heben=c=>c.mul(pow(max(dot(c,vec3(.2126,.7152,.0722)),.004).div(.5),hub.negate()));
// nur das grobe Bild: fuer Nebel, matte Spiegelungen
export const himmelGrob=Fn(([d])=>heben(grob.sample(huv(d)).level(0).rgb.toVar()).mul(U.himmel));
export const himmelFarbe=Fn(([d])=>{
 const uv=huv(d).toVar(),hoch=smoothstep(.03,.6,d.y);
 const lauf=U.zeit.mul(.0115),p0=fract(lauf),p1=fract(lauf.add(.5)),weg=vec2(.020,.0012).mul(hoch.mul(.8).add(.2));
 const a=zeichnung(uv.sub(weg.mul(p0.sub(.5)))),b=zeichnung(uv.sub(weg.mul(p1.sub(.5))));
 const z=mix(a,b,abs(p0.mul(2).sub(1))).sub(.5).mul(2).mul(stufen);
 return heben(grob.sample(uv).level(0).rgb.toVar()).mul(exp2(z)).mul(U.himmel);
});
// Hoehennebel mit Sonnenschein: Farbe = Himmel am Horizont in Blickrichtung
export const nebelFarbe=Fn(([d])=>{
 const h=normalize(vec3(d.x,max(d.y,.035),d.z)),g=himmelGrob(h),s=max(dot(d,U.sonne),0);
 return mix(g,U.nebelFarbe,.42).add(U.nebelSonne.mul(pow(s,9).mul(.55).add(pow(s,60).mul(.45))));
});
// Duenner Dunst ueberall, dazu ueber See und Meer eine flache Schicht, die langsam zieht (U.dunst: wie viel davon)
const schicht=(l,dy,cy,D,H)=>{const k=dy.div(H).toVar();return l.mul(D).mul(exp(cy.max(0).negate().div(H))).mul(select(abs(k).greaterThan(.001),float(1).sub(exp(k.negate())).div(k),float(1)))};
export const nebelMenge=Fn(([p,c])=>{
 const v=p.sub(c).toVar(),l=length(v).toVar(),t=U.zeit,s=sin(p.x.mul(.031).add(t.mul(.055)).add(sin(p.z.mul(.021)).mul(1.7))).mul(sin(p.z.mul(.037).sub(t.mul(.021)).add(p.x.mul(.009)))).mul(.6).add(.9),am=max(smoothstep(-50,-64,p.x).mul(smoothstep(42,20,abs(p.z.sub(8)))),smoothstep(190,300,p.z));
 return float(1).sub(exp(schicht(l,v.y,c.y,U.nebelDichte,U.nebelHoehe).add(schicht(l,v.y,c.y.sub(mix(6.9,-14,smoothstep(150,260,p.z))),U.dunstDichte.mul(am).mul(U.dunst),U.dunstHoehe).mul(s)).negate()));
});
export function nebelKnoten(){const d=normalize(positionWorld.sub(cameraPosition));return fog(nebelFarbe(d),nebelMenge(positionWorld,cameraPosition))}

let kuppel,pm,umScene,umRT;const bodenFarbe=uniform(new T.Color());
export async function himmelBau(szene,R){
 meta=await lade('himmel/himmel.json','json');W.himmelMeta=meta;
 const m=new T.MeshBasicNodeMaterial({side:T.BackSide,depthWrite:false,depthTest:true,fog:false});
 m.colorNode=Fn(()=>{const d=normalize(positionLocal),c=himmelFarbe(d).toVar(),w=dot(d,U.sonne);
  c.addAssign(vec3(U.sonneFarbe).mul(smoothstep(.99990,.99996,w).mul(70).add(pow(max(w,0),2500).mul(3)).add(pow(max(w,0),180).mul(.35))).mul(U.scheibe));
  c.assign(mix(c,nebelFarbe(d),smoothstep(.045,-.002,d.y)));return vec4(c,1)})();
 kuppel=new T.Mesh(new T.SphereGeometry(2600,48,32),m);kuppel.frustumCulled=false;kuppel.renderOrder=5;kuppel.name='Himmel';kuppel.castShadow=false;szene.add(kuppel);W.kuppel=kuppel;
 W.takt.push(()=>kuppel.position.copy(W.kamera.position));
 // Umgebungslicht: Himmel + angestrahlter Boden
 pm=new T.PMREMGenerator(R);umScene=new T.Scene();const um=new T.MeshBasicNodeMaterial({side:T.BackSide,fog:false,depthWrite:false});
 um.colorNode=Fn(()=>{const d=normalize(positionLocal),o=himmelGrob(normalize(vec3(d.x,max(d.y,.02),d.z)));return vec4(mix(bodenFarbe,o,smoothstep(-.12,.03,d.y)),1)})();
 umScene.add(new T.Mesh(new T.SphereGeometry(10,48,32),um));
}
// Im Labor sieht niemand den Himmel: Das grosse Bild verlaesst den Grafikspeicher, Spiegelungen auf Figuren nehmen solange das grobe
export function himmelRuht(ja){const q=bilder[W.zeit];if(!q||ja===!q.hell)return;if(ja){hell.value=bunt.value=mitte;q.hell.dispose();q.bunt.dispose();q.hell=null}else himmelAn(q)}
function himmelAn(q){if(!q.hell)zerlegen(q);hell.value=q.hell.texture;bunt.value=q.bunt.texture}
// Grubenlampen: brennen Tag und Nacht gleich hell; ganz hell erst, wenn Brocki geholfen hat (U.grubeVoll)
export const grubeSetzen=()=>{if(W.z)U.grube.value=.78/W.z.belichtung*(W.grubeVoll?1:.55)};
export async function zeitSetzen(n){
 const z=ZEITEN[n],q=await bild(n),{g,m}=q,az=z.az*GRAD;W.zeit=n;W.z=z;
 grob.value=g;himmelAn(q);spanne.value=(90-m.unten)*GRAD;hub.value=z.hub||0;stufen.value=m.stufen;
 const ho=z.hoehe*GRAD,f=z.sonne,mx=Math.max(...f);U.sonne.value.set(Math.cos(az)*Math.cos(ho),Math.sin(ho),Math.sin(az)*Math.cos(ho));U.sonneTan.value=Math.tan(ho);U.sonneFarbe.value.setRGB(...f);U.lampen.value=z.lampen;U.fenster.value=z.fenster;
 U.drehung.value=az-(m.sonne_u-.5)*Math.PI*2;U.fernSonne.value.set(...(n==='morgen'?[1,0,0]:n==='abend'?[0,0,1]:[0,1,0]));U.himmel.value.setRGB(...(z.himmelTon||[1,1,1]).map(v=>v*z.himmel));
 const b=z.nebel;U.nebelDichte.value=b.dichte;U.dunstDichte.value=b.dunst||0;U.dunstHoehe.value=b.dunstHoehe||2.5;U.nebelHoehe.value=b.hoehe;U.nebelFarbe.value.setRGB(...b.farbe);U.nebelSonne.value.setRGB(...b.sonne);
 U.nass.value=z.nass;U.lavaHell.value=.42/z.belichtung*(z.lava||1);grubeSetzen();U.fensterHell.value=Math.min(1,.52/z.belichtung);U.see.value.setRGB(...z.see);U.scheibe.value=z.scheibe;U.umgebung.value=z.umgebung/z.himmel;
 if(W.sonne){W.sonne.color.setRGB(f[0]/mx,f[1]/mx,f[2]/mx);W.sonne.intensity=mx;W.sonne.position.copy(U.sonne.value).multiplyScalar(100)}
 const sy=U.sonne.value.y;bodenFarbe.value.setRGB(...[.20,.185,.145].map((a,i)=>a/Math.PI*(f[i]*sy*.75+m.E[i]*z.himmel)));
 const alt=umRT;umRT=pm.fromScene(umScene,.02,.1,50);W.szene.environment=umRT.texture;W.szene.environmentIntensity=z.umgebung/z.himmel;if(alt)alt.dispose();
 for(const k in bilder)if(k!==n){const q=bilder[k];q.g.dispose();q.hell?.dispose();q.bunt?.dispose();q.f.image.close?.();delete bilder[k]}   // nur den Himmel dieser Tageszeit behalten
 W.zeitGesetzt&&W.zeitGesetzt(z);
}

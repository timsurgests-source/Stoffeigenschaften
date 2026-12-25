// Brennlabor: Bausteine fuer die Versuche (Stativ, Brenner, Tiegelzange, Kerze, Digitalanzeige, Eisenwolle …). Zusammengesetzt werden sie in versuche.js
// Koordinaten: x nach rechts, y hoch (0 = Tischplatte), z zum Betrachter; Meter
import * as T from 'three/webgpu';
import {Fn,vec2,vec3,vec4,uniform,positionWorld,positionLocal,mix,exp,max,atan,varying,smoothstep} from 'three/tsl';
import {W,klemm,zufall} from './welt.js';
import {S} from './schichten.js';
import {raum,raumFarben as L} from './laborraum.js';
import {V,dreh,Bau,Glasbau,Gefaess,flamme,fluessig} from './stoffe.js';
import {Flamme,Schein,Brenngut,mitZeit,objekt,flacker} from './feuer.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
const PI=Math.PI;
export const lin=(a,b,p)=>klemm((p-a)/(b-a),0,1),weich=t=>t*t*(3-2*t),auf=(a,b,p)=>weich(lin(a,b,p)),bogen=(a,b,p)=>Math.sin(lin(a,b,p)*PI),misch=(a,b,t)=>a+(b-a)*t;
export const STAHL=[.56,.57,.59],LACK=[.045,.05,.055],MESSING=[.66,.45,.17],GUMMI=[.30,.055,.035],KORK=[.42,.26,.13],WEISS=[.62,.61,.58],HOLZ=[.34,.19,.085],ROT=[.40,.022,.016];
export class Aufbau{
 constructor(dauer,rahmen,blick){Object.assign(this,{dauer,rahmen,blick,gruppe:new T.Group(),b:new Bau(),gl:new Glasbau(),teile:[],ende:[],klang:[],knall:[],hell:1})}
 dazu(...o){this.gruppe.add(...o.map(x=>x.m||x.g||x));return this}
 gef(art,x,y=0,z=0,o){const q=new Gefaess(art,{ohneFuss:y>.003,...o});q.g.position.set(x,y,z);this.gruppe.add(q.g);return q}
 fertig(takt){if(this.b.g.length)this.gruppe.add(this.b.netz());if(this.gl.g.length)this.gruppe.add(this.gl.netz());let vor=0;this.takt=p=>{for(const [t,f] of this.knall)if(vor<t&&p>=t&&p-vor<.2)f();vor=p;takt(p)};return this}
 // Licht der Flamme im Raum
 licht(x,y,z,f,st){const l=raum.brenner;l.position.copy(this.gruppe.localToWorld(V(x,y,z)));l.color.setRGB(...f);l.intensity=st}
 weg(){this.gruppe.removeFromParent();this.gruppe.traverse(o=>{if(o.isInstancedMesh)o.dispose();else if(o.geometry&&!o.geometry.boundingBox?.isEmpty?.()&&!o.geometry.geteilt)o.geometry.dispose()});raum.brenner.intensity=0}
}
// ---------- Stativ, Klemme, Brenner ----------
export function stativ(b,x,z,h){b.add(new T.CylinderGeometry(.062,.066,.010,40),LACK,.35,.3,new T.Matrix4().makeTranslation(x,.005,z));b.stab(V(x,.01,z),V(x,h,z),.0048,STAHL,.20,1);b.stab(V(x,h,z),V(x,h+.004,z),.0048,STAHL,.2,1,.002)}
// Arm von der Stange (Muffe bei a) bis zum Punkt z, vorn eine Klemme mit zwei Backen im Abstand 2*weite
export function klemme(b,a,z,weite=.012){const d=z.clone().sub(a),l=d.length();d.divideScalar(l);b.kiste(.020,.026,.020,a,LACK,.38,.5);b.stab(a.clone().addScaledVector(d,-.032),a.clone().addScaledVector(d,-.018),.0042,MESSING,.3,1);b.stab(a,a.clone().addScaledVector(d,l-.040),.0036,STAHL,.22,1);
 const q=V(-d.z,0,d.x).normalize();b.kiste(.016,.016,.016,a.clone().addScaledVector(d,l-.038),LACK,.4,.5);for(const s of [-1,1])b.rohr([a.clone().addScaledVector(d,l-.036),a.clone().addScaledVector(d,l-.026).addScaledVector(q,s*(weite+.006)),a.clone().addScaledVector(d,l-.008).addScaledVector(q,s*(weite+.004)),a.clone().addScaledVector(d,l+.006).addScaledVector(q,s*(weite+.0015))],.0030,STAHL,.25,1,14)}
// Gasbrenner mit rotem Schlauch zum Gashahn (Haehne hinten auf dem Tisch bei x = ±.544 und ±.656). setze(st) stellt die Flamme
export function brenner(A,x,hahn=x<0?-.544:.544,z=0){const b=A.b,s=Math.sign(hahn-x)||1;b.dreh([[0,0],[.044,0],[.045,.005],[.034,.010],[.014,.017],[.0110,.026],[.0110,.034],[0,.034]],V(x,0,z),LACK,.32,.6);b.dreh([[.0115,.034],[.0122,.036],[.0122,.052],[.0115,.054],[.0080,.0545]],V(x,0,z),MESSING,.25,1);b.dreh([[.0080,.05],[.0080,.121],[.0092,.122],[.0092,.126],[.0066,.126],[.0066,.112]],V(x,0,z),STAHL,.24,1);b.stab(V(x,.026,z),V(x+s*.030,.026,z-.022),.0042,MESSING,.3,1);
 b.rohr([V(x+s*.028,.026,z-.020),V(x+s*.070,.022,z-.055),V(misch(x,hahn,.42),.0065,-.15),V(misch(x,hahn,.80),.0065,-.24),V(hahn+s*.022,.020,-.322),V(hahn,.056,-.372),V(hahn,.063,-.392)],.0060,GUMMI,.55,0,48);
 const f=flamme();f.position.set(x,.125,z);A.dazu(f);return st=>{f.userData.staerke=st;f.visible=st>.01}}
// ---------- Tiegelzange: Spitze im Ursprung, Griffe nach rechts oben. Bewegt sich, als fuehrte sie jemand ----------
export function zange(farbe=[.42,.43,.45]){const b=new Bau();for(const s of [-1,1]){b.rohr([V(.001,.0,s*.0012),V(.012,.0035,s*.0065),V(.034,.007,s*.0085),V(.062,.012,s*.004),V(.082,.016,-s*.0006),V(.115,.024,-s*.010),V(.170,.037,-s*.017),V(.212,.047,-s*.019)],.0026,farbe,.34,1,36);b.add(new T.TorusGeometry(.0125,.0027,9,26),farbe,.34,1,new T.Matrix4().compose(V(.2255,.0500,-s*.0215),new T.Quaternion().setFromEuler(new T.Euler(PI/2,.23,0)),V(1.15,1,1)))}
 b.add(new T.CylinderGeometry(.0042,.0042,.012,16),MESSING,.3,1,new T.Matrix4().compose(V(.082,.016,0),new T.Quaternion().setFromEuler(new T.Euler(0,0,.22)),V(1,1,1)));const g=new T.Group();g.add(b.netz());return g}
// ---------- Kerze: warm durchscheinendes Wachs, oben eine kleine Mulde mit Docht ----------
let waM=null;function wachs(){if(waM)return waM;const m=waM=new T.MeshStandardNodeMaterial({roughness:.42,metalness:0}),w=objekt(new T.Vector4(),'wachs');m.color.setRGB(.74,.66,.50);const t=max(w.x.sub(positionWorld.y),0);m.emissiveNode=vec3(1,.42,.11).mul(exp(t.mul(-55)).mul(.95).add(exp(t.mul(-17)).mul(.22))).mul(w.y);return m}
export class Kerze{ // r, h = Radius und Hoehe des Wachses; Fuss bei (x,y,z)
 constructor(A,x,y,z,r=.019,h=.075){Object.assign(this,{A,x,y,z,r,h});const g=this.g=new T.Group();g.position.set(x,y,z);A.gruppe.add(g);const m=new T.Mesh(dreh([[0,0],[r,0],[r,.004],[r,h-.004],[r*.95,h-.0005],[r*.86,h],[r*.72,h-.0012],[r*.40,h-.0030],[0,h-.0034]],36),wachs());m.geometry.deleteAttribute('dick');m.castShadow=m.receiveShadow=true;m.userData={wachs:new T.Vector4()};g.add(m);this.wachs=m;
  const b=new Bau();b.rohr([V(0,h-.006,0),V(.0003,h+.004,0),V(.0016,h+.0095,.0004)],.0011,[.020,.016,.014],.9,0,10);g.add(b.netz());this.fl=new Flamme('kerze');this.sch=new Schein();A.dazu(this.fl,this.sch);this.glut=new Schein();A.dazu(this.glut);this.saat=x*9}
 get docht(){return[this.x+.0010,this.y+this.h+.006,this.z]}
 // st = Staerke der Flamme 0…1, zug = seitlicher Luftzug
 setze(st,zug=0){const [x,y,z]=this.docht,f=flacker(this.saat),h=.037*(.16+.84*Math.pow(st,.8))*(1+(f-1)*.7);this.wachs.userData.wachs.set(this.wachs.localToWorld(V(0,this.h,0)).y,st*.62*f,0,0);this.fl.setze(x,y-.001,z,Math.min(1,st*2.2)*f,st>0?h:0,.0058*(.45+.55*Math.sqrt(st)),(Math.sin(W.t*1.3+this.saat)*.0016+Math.sin(W.t*2.9)*.0007+zug)*(.4+st),Math.sin(W.t*1.7+2)*.0013);this.sch.setze(x,y+h*.5,z,.085,[1,.50,.16],.20*st*f);return f}
 // nach dem Erloeschen glimmt der Docht noch kurz
 glimmen(g){const [x,y,z]=this.docht;this.glut.setze(x+.0006,y+.0030,z,.005,[1,.22,.03],3*g)}
}
// ---------- Digitalanzeige: Ziffern auf einem kleinen Bild. text() zeichnet nur neu, wenn sich etwas aendert ----------
export function anzeige(b,h,{farbe='#9dff9a',grund='#07140c',px=256}={}){const c=document.createElement('canvas');c.width=px;c.height=Math.round(px*h/b);const x=c.getContext('2d'),t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;const mat=new T.MeshBasicMaterial({map:t,fog:false}),m=new T.Mesh(new T.PlaneGeometry(b,h),mat);let alt=null;
 return{m,text(s){if(s===alt)return;alt=s;x.fillStyle=grund;x.fillRect(0,0,c.width,c.height);x.fillStyle=farbe;x.font=`700 ${Math.round(c.height*.68)}px ui-monospace,Menlo,Consolas,monospace`;x.textAlign='center';x.textBaseline='middle';x.shadowColor=farbe;x.shadowBlur=c.height*.10;x.fillText(s,c.width/2,c.height*.54,c.width*.92);t.needsUpdate=true}}}
// ---------- Eisenwolle: viele feine Faeden in einem lockeren Knaeuel; zt = Abstand vom Zuendpunkt ----------
export function wolle(R=.026,n=230,zuend=V(-1,-.5,.2),saat=5){
 const r=zufall(saat),P=[],N=[],Z=[],I=[],G=16,z0=zuend.clone().normalize().multiplyScalar(R),t=V(0,0,0),u=V(0,0,0),w=V(0,0,0);
 for(let i=0;i<n;i++){const q=V(r()-.5,r()-.5,r()-.5).multiplyScalar(1.5*R),d=V(r()-.5,r()-.5,r()-.5).normalize(),k=V(r()-.5,r()-.5,r()-.5).normalize(),dr=.10+r()*.34,di=.00020+r()*.00016,l=R*(.10+r()*.10),o=P.length/3;
  for(let s=0;s<=G;s++){const a=q.length()/R;if(a>.72)d.addScaledVector(q,-(a-.72)*.9/R).normalize();d.applyAxisAngle(k,dr);k.x+=(r()-.5)*.5;k.y+=(r()-.5)*.5;k.normalize();t.copy(d);u.crossVectors(t,k).normalize();w.crossVectors(t,u);const zt=klemm(q.distanceTo(z0)/(2*R),0,1)*.86+r()*.03;
   for(let e=0;e<3;e++){const c=Math.cos(e*2.0944),y=Math.sin(e*2.0944);P.push(q.x+(u.x*c+w.x*y)*di,(q.y+(u.y*c+w.y*y)*di)*.78,q.z+(u.z*c+w.z*y)*di);N.push(u.x*c+w.x*y,u.y*c+w.y*y,u.z*c+w.z*y);Z.push(zt)}
   if(s<G)for(let e=0;e<3;e++){const a_=o+s*3+e,b_=o+s*3+(e+1)%3;I.push(a_,b_,a_+3,b_,b_+3,a_+3)}q.addScaledVector(d,l)}}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('normal',new T.Float32BufferAttribute(N,3));g.setAttribute('zt',new T.Float32BufferAttribute(Z,1));g.setIndex(I);
 return new Brenngut(g,{c0:[.27,.28,.30],c1:[.026,.029,.052],rm:[.36,.95,.55,.55],glut:[1,.40,.075],nach:1.25,koern:26,band:.16})}
// Metallkoernchen: kleine blanke Perlen. f(i,r) liefert [x,y,z,Groesse] oder null
const _m=new T.Matrix4(),_q=new T.Quaternion(),_e=new T.Euler(),_p=V(0,0,0),_s=V(1,1,1);
export class Perlen{
 constructor(n,farbe,{rau=.30,met=1,saat=7}={}){const m=new T.MeshStandardNodeMaterial({roughness:rau,metalness:met});m.color.setRGB(...farbe);this.n=n;this.m=new T.InstancedMesh(new T.IcosahedronGeometry(1,1),m,n);this.m.frustumCulled=false;this.m.castShadow=true;const r=zufall(saat);this.r=[...Array(n)].map(()=>[r(),r(),r(),r()])}
 setze(f){let n=0;for(let i=0;i<this.n;i++){const r=this.r[i],q=f(i,r);if(!q||q[3]<2e-5)continue;_m.compose(_p.set(q[0],q[1],q[2]),_q.setFromEuler(_e.set(r[0]*6,r[1]*6,r[2]*6)),_s.set(q[3],q[3]*.78,q[3]*1.15));this.m.setMatrixAt(n++,_m)}this.m.count=n;this.m.visible=n>0;this.m.instanceMatrix.needsUpdate=true}
}
// Etwas glueht und kuehlt ab: Farbe von fast weiss ueber gelb und rot bis dunkel, gesteuert mit einem Regler h (1 = frisch, 0 = kalt)
export const glut=(hell=1)=>{const h=uniform(1),m=new T.MeshBasicNodeMaterial({fog:false});m.colorNode=mix(mix(vec3(.02,.006,.004),vec3(1.7,.20,.02),smoothstep(0,.35,h)),vec3(6,3.4,1.25).mul(hell),smoothstep(.30,1,h));return{h,m}};
// Unregelmaessiger Brocken (Holzkohle, Asche): Kugel mit Beulen und Kanten
export function brocken(r,saat,flach=.8,teil=4){const g=new T.IcosahedronGeometry(1,teil),p=g.attributes.position,v=V(0,0,0),z=zufall(saat),e=[...Array(9)].map(()=>[V(z()-.5,z()-.5,z()-.5).normalize(),.62+z()*.30]);for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i).normalize();let l=1;for(const [n,d] of e){const c=v.dot(n);if(c>.05)l=Math.min(l,d/c)}l*=1+.035*Math.sin(v.x*17+saat)*Math.sin(v.y*15)+.03*Math.sin(v.z*23+v.y*9);p.setXYZ(i,v.x*r*l,v.y*r*l*flach,v.z*r*l)}g.computeVertexNormals();return g}
// Punkte einer Leitung mit runden Ecken (Radius r): fuer Glasrohre und Schlaeuche
export function knick(l,r=.012){const q=[l[0]];for(let i=1;i<l.length-1;i++){const a=l[i-1].clone().sub(l[i]),b=l[i+1].clone().sub(l[i]),k=Math.min(r,a.length()*.45,b.length()*.45);a.setLength(k);b.setLength(k);const u=l[i].clone().add(a),w=l[i].clone().add(b);q.push(u);for(const t of [.25,.5,.75])q.push(u.clone().multiplyScalar((1-t)**2).addScaledVector(l[i],2*t*(1-t)).addScaledVector(w,t*t));q.push(w)}q.push(l.at(-1));return q}
// Ort eines Punktes aus einer bewegten Gruppe in den Koordinaten des Aufbaus
export const punkt=(g,x,y,z)=>{g.updateMatrix();return V(x,y,z).applyMatrix4(g.matrix)};
export const kasten=(b,x,y,z,r,p,f,rau,met,w)=>{const g=new RoundedBoxGeometry(x,y,z,2,r);return b.add(g,f,rau,met,new T.Matrix4().compose(p,new T.Quaternion().setFromEuler(new T.Euler(...(w||[0,0,0]))),V(1,1,1)))};
// Ring am Stativ mit Drahtnetz
export function ringNetz(b,a,z,R=.036){const d=z.clone().sub(a),l=d.length();d.divideScalar(l);b.kiste(.020,.026,.020,a,LACK,.38,.5);b.stab(a.clone().addScaledVector(d,-.032),a.clone().addScaledVector(d,-.018),.0042,MESSING,.3,1);b.stab(a,a.clone().addScaledVector(d,l-R),.0036,STAHL,.22,1);b.ring(R,.0030,z,STAHL,.25,1);for(let i=-7;i<=7;i++){const o=i*.0056,h=Math.sqrt(Math.max(0,(R+.004)**2-o*o));b.stab(V(z.x+o,z.y+.0034,z.z-h),V(z.x+o,z.y+.0034,z.z+h),.00045,[.20,.19,.18],.5,.9,.00045,4);b.stab(V(z.x-h,z.y+.0040,z.z+o),V(z.x+h,z.y+.0040,z.z+o),.00045,[.20,.19,.18],.5,.9,.00045,4)}}
// ---------- Stabfeuerzeug: Flamme im Ursprung, Griff nach rechts ----------
export function feuerzeug(){const b=new Bau();b.rohr([V(.001,-.002,0),V(.060,-.004,0),V(.110,-.008,0)],.0036,STAHL,.25,1,12);b.stab(V(-.001,-.002,0),V(.004,-.002,0),.0044,STAHL,.25,1);kasten(b,.105,.024,.017,.007,V(.158,-.015,0),ROT,.35,0,[0,0,-.10]);kasten(b,.024,.010,.008,.003,V(.135,-.028,0),LACK,.5,0,[0,0,-.1]);const g=new T.Group();g.add(b.netz());return g}
// ---------- Wassersaeule in einem senkrechten Rohr (Fuss bei x,y,z). pegel(h) = Fuellhoehe ueber dem Fuss ----------
export const WASSER=()=>({peg:new T.Vector4(99,99,0,0),a1:new T.Vector4(5.5,1.9,.9,2.4),a2:new T.Vector4(5.5,1.9,.9,2.4),tr:new T.Vector4(.34,.62,.80,99),ex:new T.Vector4()});
export function saeule(A,x,y,z,profil){const m=new T.Mesh(dreh(profil,28),fluessig());m.position.set(x,y,z);m.renderOrder=24;m.frustumCulled=false;m.userData=WASSER();A.dazu(m);return{m,pegel(h){m.userData.peg.x=A.gruppe.localToWorld(V(x,y+h,z)).y}}}
// waagerechtes, ganz gefuelltes Rohr
export function wasserRohr(A,l,r){const g=new T.TubeGeometry(new T.CatmullRomCurve3(l),24,r,12,false);g.deleteAttribute('uv');const m=new T.Mesh(g,fluessig());m.renderOrder=24;m.userData=WASSER();m.userData.peg.w=r;A.dazu(m);return m}
// ---------- Beschlag: matte, fein getroepfelte Schicht innen am kalten Glas. st = Staerke ----------
let beM=null;export function beschlag(profil){if(!beM){const m=beM=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,fog:false,premultipliedAlpha:true}),b=objekt(new T.Vector4(),'beschlag'),lok=varying(positionLocal,'vBeLok');   // Staerke, Hoehe von/bis (lokal)
  m.outputNode=Fn(()=>{const q=vec2(atan(lok.x,lok.z).mul(.05),lok.y),n=S.r.sample(q.mul(5.3)).toVar(),f=S.r.sample(vec2(q.x.mul(.83).add(q.y.mul(.55)),q.y.mul(.83).sub(q.x.mul(.55))).mul(21)).mul(.6).add(S.r.sample(vec2(q.x.mul(.40).sub(q.y.mul(.92)),q.y.mul(.40).add(q.x.mul(.92))).mul(34.7)).mul(.4)).toVar(),h=smoothstep(b.y,b.z,lok.y),a=smoothstep(n.g.mul(.55),n.g.mul(.55).add(.45),b.x.mul(h)).mul(mix(.55,1,smoothstep(.35,.68,f.r))).mul(.42).toVar();return vec4(L.streu.mul(.62).mul(a),a)})()}
 const m=new T.Mesh(dreh(profil,40),beM);m.renderOrder=25;m.userData={beschlag:new T.Vector4()};return{m,setze(st,a=0,b=.12){m.visible=st>.01;m.userData.beschlag.set(st,a,b,0)}}}
// ---------- Digitalwaage: Teller liegt bei y = .046. Gibt die Anzeige zurueck ----------
export function waage(A,x,z=0){const b=A.b;kasten(b,.170,.030,.152,.007,V(x,.021,z-.004),[.50,.51,.52],.46,0);for(const [i,k] of [[-1,-1],[1,-1],[-1,1],[1,1]])b.stab(V(x+i*.070,0,z+k*.072),V(x+i*.070,.007,z+k*.072),.008,LACK,.7,0);
 kasten(b,.170,.020,.066,.005,V(x,.0225,z+.0935),[.50,.51,.52],.46,0,[.72,0,0]);b.dreh([[0,.036],[.030,.036],[.030,.041],[.066,.041],[.068,.0425],[.068,.0448],[.066,.0460],[0,.0460]],V(x,0,z),STAHL,.24,1,undefined,48);
 const w=.72,o=(u,h)=>V(x+u,.0225+Math.cos(w)*h,z+.0935+Math.sin(w)*h),d=anzeige(.116,.0400);d.m.position.copy(o(-.016,.0146));d.m.rotation.x=w-PI/2;A.dazu(d);kasten(b,.126,.0480,.004,.0015,o(-.016,.0108),LACK,.3,0,[w-PI/2,0,0]);for(const i of [-1,1]){const q=o(.064,.009),e=o(.064,.0132),k=V(0,-Math.sin(w)*.012*i,Math.cos(w)*.012*i);b.stab(q.add(k),e.add(k),.0065,i<0?[.08,.26,.13]:ROT,.4,0)}return d}
// ---------- Netzgeraet mit Drehknopf und zwei Buchsen (blau = Minuspol, rot = Pluspol) ----------
export function netzgeraet(A,x,z=0){const b=A.b;kasten(b,.150,.098,.118,.006,V(x,.055,z),[.055,.10,.17],.45,.2);kasten(b,.140,.088,.004,.0015,V(x,.055,z+.0585),[.56,.57,.55],.5,0);b.rohr([V(x-.045,.102,z),V(x-.045,.122,z),V(x+.045,.122,z),V(x+.045,.102,z)],.0042,LACK,.45,0,30);for(const [i,k] of [[-1,-1],[1,-1],[-1,1],[1,1]])b.stab(V(x+i*.062,0,z+k*.045),V(x+i*.062,.007,z+k*.045),.007,LACK,.7,0);
 const d=anzeige(.066,.022,{farbe:'#ffb45e',grund:'#160a04'});d.m.position.set(x-.024,.078,z+.0624);A.dazu(d);b.stab(V(x+.046,.078,z+.058),V(x+.046,.078,z+.070),.0115,LACK,.4,0,.0105,28);b.stab(V(x+.046,.0855,z+.0700),V(x+.046,.0875,z+.0700),.0012,WEISS,.4,0);
 const bu=[[x-.030,.034,z+.060,[.02,.07,.32]],[x+.030,.034,z+.060,ROT]];for(const [u,v,w,f] of bu){b.stab(V(u,v,w-.002),V(u,v,w+.006),.0078,f,.4,0,.0078,24);b.stab(V(u,v,w+.005),V(u,v,w+.022),.0052,f,.4,0,.0040,18)}return{d,minus:V(x-.030,.034,z+.082),plus:V(x+.030,.034,z+.082)}}
// Holzlocke (Hobelspan): duenner gerollter Streifen
export function locke(r,b,wind,lang=26){const P=[],I=[],h=.00035;for(let i=0;i<=lang;i++){const a=i/lang*wind*PI*2,q=r*(.55+.45*i/lang);for(const s of [-.5,.5])P.push(Math.cos(a)*q,Math.sin(a)*q,s*b*(1-.25*Math.sin(i*.9)*.3)+a*b*.10);if(i<lang){const k=i*2;I.push(k,k+1,k+2,k+1,k+3,k+2)}}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setIndex(I);g.computeVertexNormals();return g}
export const zusammen=l=>mergeGeometries(l);
export {mitZeit,Brenngut};
// Kamera so stellen, dass der Rahmen [x0,x1,y0,y1] genau in den freien Bildteil passt. frei = [links,rechts,oben,unten] als Anteil des Bildes (0…1)
export function einrahmen([x0,x1,y0,y1],[gier,nick],fov,aspekt,frei=[0,1,0,1]){
 const z=V((x0+x1)/2,(y0+y1)/2,0),t=Math.tan(fov*PI/360),fb=(frei[1]-frei[0]),fh=(frei[3]-frei[2]),d=Math.max((x1-x0)/2/(t*aspekt*fb),(y1-y0)/2/(t*fh)*1.02)+.10;
 // Mitte des freien Bildteils: Blick seitlich und in der Hoehe verdrehen
 const mx=(frei[0]+frei[1])-1,my=1-(frei[2]+frei[3]);return{z,d,dreh:[Math.atan(mx*t*aspekt),-Math.atan(my*t)]};
}

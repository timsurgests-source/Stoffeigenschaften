// Huettenlabor: Bausteine fuer die Versuche (Stativ, Brenner, Klemme, Eisenwolle, Gasperlen …). Zusammengesetzt werden sie in versuche.js
// Koordinaten: x nach rechts, y hoch (0 = Tischplatte), z zum Betrachter; Meter
import * as T from 'three/webgpu';
import {vec3,uniform,mix,max,atan,smoothstep} from 'three/tsl';
import {klemm,zufall} from './welt.js';
import {raum} from './laborraum.js';
import {V,dreh,Bau,Glasbau,Gefaess,flamme} from './stoffe.js';
import {Brenngut,mitZeit} from './feuer.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
const PI=Math.PI;
export const lin=(a,b,p)=>klemm((p-a)/(b-a),0,1),weich=t=>t*t*(3-2*t),auf=(a,b,p)=>weich(lin(a,b,p)),bogen=(a,b,p)=>Math.sin(lin(a,b,p)*PI),misch=(a,b,t)=>a+(b-a)*t;
export const STAHL=[.56,.57,.59],LACK=[.045,.05,.055],MESSING=[.66,.45,.17],GUMMI=[.30,.055,.035],HOLZ=[.34,.19,.085],ROT=[.40,.022,.016];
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
// Punkte einer Leitung mit runden Ecken (Radius r): fuer Glasrohre und Schlaeuche
export function knick(l,r=.012){const q=[l[0]];for(let i=1;i<l.length-1;i++){const a=l[i-1].clone().sub(l[i]),b=l[i+1].clone().sub(l[i]),k=Math.min(r,a.length()*.45,b.length()*.45);a.setLength(k);b.setLength(k);const u=l[i].clone().add(a),w=l[i].clone().add(b);q.push(u);for(const t of [.25,.5,.75])q.push(u.clone().multiplyScalar((1-t)**2).addScaledVector(l[i],2*t*(1-t)).addScaledVector(w,t*t));q.push(w)}q.push(l.at(-1));return q}
// Ort eines Punktes aus einer bewegten Gruppe in den Koordinaten des Aufbaus
export const punkt=(g,x,y,z)=>{g.updateMatrix();return V(x,y,z).applyMatrix4(g.matrix)};
export const kasten=(b,x,y,z,r,p,f,rau,met,w)=>{const g=new RoundedBoxGeometry(x,y,z,2,r);return b.add(g,f,rau,met,new T.Matrix4().compose(p,new T.Quaternion().setFromEuler(new T.Euler(...(w||[0,0,0]))),V(1,1,1)))};
export const zusammen=l=>mergeGeometries(l);
export {mitZeit,Brenngut};
// Kamera so stellen, dass der Rahmen [x0,x1,y0,y1] genau in den freien Bildteil passt. frei = [links,rechts,oben,unten] als Anteil des Bildes (0…1)
export function einrahmen([x0,x1,y0,y1],[gier,nick],fov,aspekt,frei=[0,1,0,1]){
 const z=V((x0+x1)/2,(y0+y1)/2,0),t=Math.tan(fov*PI/360),fb=(frei[1]-frei[0]),fh=(frei[3]-frei[2]),d=Math.max((x1-x0)/2/(t*aspekt*fb),(y1-y0)/2/(t*fh)*1.02)+.10;
 // Mitte des freien Bildteils: Blick seitlich und in der Hoehe verdrehen
 const mx=(frei[0]+frei[1])-1,my=1-(frei[2]+frei[3]);return{z,d,dreh:[Math.atan(mx*t*aspekt),-Math.atan(my*t)]};
}

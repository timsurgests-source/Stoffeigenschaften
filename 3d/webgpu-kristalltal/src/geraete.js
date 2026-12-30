// Salzlabor: Bausteine fuer die Versuche (Stativ, Brenner, Lampe, Waage, Abzug, Tiegel …). Zusammengesetzt werden sie in versuche.js
// Koordinaten: x nach rechts, y hoch (0 = Tischplatte), z zum Betrachter; Meter
import * as T from 'three/webgpu';
import {vec3,uniform,mix,positionLocal,smoothstep} from 'three/tsl';
import {klemm} from './welt.js';
import {raum} from './laborraum.js';
import {V,dreh,Bau,Glasbau,Gefaess,Gas,fluessig,flamme} from './stoffe.js';
import {Schein} from './feuer.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
const PI=Math.PI;
export const lin=(a,b,p)=>klemm((p-a)/(b-a),0,1),weich=t=>t*t*(3-2*t),auf=(a,b,p)=>weich(lin(a,b,p)),bogen=(a,b,p)=>Math.sin(lin(a,b,p)*PI),misch=(a,b,t)=>a+(b-a)*t;
export const STAHL=[.56,.57,.59],LACK=[.045,.05,.055],MESSING=[.66,.45,.17],GUMMI=[.30,.055,.035],HOLZ=[.34,.19,.085],ROT=[.40,.022,.016],BLAU=[.02,.07,.32],WEISS=[.66,.67,.66],KOHLE=[.030,.030,.034],PORZELLAN=[.74,.74,.72],ALU=[.60,.62,.65];
export class Aufbau{
 constructor(dauer,rahmen,blick){Object.assign(this,{dauer,rahmen,blick,gruppe:new T.Group(),b:new Bau(),gl:new Glasbau(),teile:[],ende:[],klang:[],knall:[],hell:1})}
 dazu(...o){this.gruppe.add(...o.map(x=>x.m||x.g||x));return this}
 gef(art,x,y=0,z=0,o){const q=new Gefaess(art,{ohneFuss:y>.003,...o});q.g.position.set(x,y,z);this.gruppe.add(q.g);return q}
 fertig(takt){if(this.b.g.length)this.gruppe.add(this.b.netz());if(this.gl.g.length)this.gruppe.add(this.gl.netz());let vor=0;this.takt=p=>{for(const [t,f] of this.knall)if(vor<t&&p>=t&&p-vor<.2)f();vor=p;takt(p)};return this}
 // Licht der Flamme im Raum
 licht(x,y,z,f,st){const l=raum.brenner;l.position.copy(this.gruppe.localToWorld(V(x,y,z)));l.color.setRGB(...f);l.intensity=st}
 weg(){this.gruppe.removeFromParent();this.gruppe.traverse(o=>{if(o.isInstancedMesh)o.dispose();else if(o.geometry&&!o.geometry.geteilt)o.geometry.dispose();if(o.material?.map?.isCanvasTexture){o.material.map.dispose();o.material.dispose()}});raum.brenner.intensity=0}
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
// Punkte einer Leitung mit runden Ecken (Radius r): fuer Glasrohre und Schlaeuche
export function knick(l,r=.012){const q=[l[0]];for(let i=1;i<l.length-1;i++){const a=l[i-1].clone().sub(l[i]),b=l[i+1].clone().sub(l[i]),k=Math.min(r,a.length()*.45,b.length()*.45);a.setLength(k);b.setLength(k);const u=l[i].clone().add(a),w=l[i].clone().add(b);q.push(u);for(const t of [.25,.5,.75])q.push(u.clone().multiplyScalar((1-t)**2).addScaledVector(l[i],2*t*(1-t)).addScaledVector(w,t*t));q.push(w)}q.push(l.at(-1));return q}
// Ort eines Punktes aus einer bewegten Gruppe in den Koordinaten des Aufbaus
export const punkt=(g,x,y,z)=>{g.updateMatrix();return V(x,y,z).applyMatrix4(g.matrix)};
export const kasten=(b,x,y,z,r,p,f,rau,met,w)=>{const g=new RoundedBoxGeometry(x,y,z,2,r);return b.add(g,f,rau,met,new T.Matrix4().compose(p,new T.Quaternion().setFromEuler(new T.Euler(...(w||[0,0,0]))),V(1,1,1)))};
// ---------- Schrift auf einem kleinen Bild: Digitalanzeige und Kaertchen. text() zeichnet nur neu, wenn sich etwas aendert ----------
export function anzeige(b,h,{farbe='#9dff9a',grund='#07140c',px=256,schrift='ui-monospace,Menlo,Consolas,monospace',leucht=true}={}){const c=document.createElement('canvas');c.width=px;c.height=Math.round(px*h/b);const x=c.getContext('2d'),t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;const mat=leucht?new T.MeshBasicMaterial({map:t,fog:false}):new T.MeshStandardNodeMaterial({map:t,roughness:.8}),m=new T.Mesh(new T.PlaneGeometry(b,h),mat);let alt=null;
 return{m,text(...l){const s=l.join('\n');if(s===alt)return;alt=s;x.fillStyle=grund;x.fillRect(0,0,c.width,c.height);x.fillStyle=farbe;let g=Math.round(c.height*.68/(l.length>1?l.length*.74:1));x.font=`700 ${g}px ${schrift}`;g=Math.floor(g*Math.min(1,c.width*.92/Math.max(...l.map(z=>x.measureText(z).width))));x.font=`700 ${g}px ${schrift}`;x.textAlign='center';x.textBaseline='middle';if(leucht){x.shadowColor=farbe;x.shadowBlur=c.height*.10}l.forEach((z,i)=>x.fillText(z,c.width/2,c.height*(.54+(i-(l.length-1)/2)*.90/l.length)));t.needsUpdate=true}}}
// Kaertchen aus Papier, steht schraeg auf dem Tisch
export function karte(A,x,y,z,text,b=.080,h=.024,neig=-.42){const k=anzeige(b,h,{farbe:'#1d2a36',grund:'#f3efe4',px:384,schrift:'system-ui,-apple-system,"Segoe UI",Roboto,sans-serif',leucht:false});k.text(...[text].flat());k.m.position.set(x,y+h/2*Math.cos(neig)+.0012,z);k.m.rotation.x=neig;A.dazu(k);kasten(A.b,b+.004,h+.004,.0020,.0008,V(x,y+h/2*Math.cos(neig),z-.0014),[.66,.63,.55],.8,0,[neig,0,0]);return k}
// ---------- Digitalwaage: Teller liegt bei y = .046. Gibt die Anzeige zurueck ----------
export function waage(A,x,z=0){const b=A.b;kasten(b,.170,.030,.152,.007,V(x,.021,z-.004),[.50,.51,.52],.46,0);for(const [i,k] of [[-1,-1],[1,-1],[-1,1],[1,1]])b.stab(V(x+i*.070,0,z+k*.072),V(x+i*.070,.007,z+k*.072),.008,LACK,.7,0);
 kasten(b,.170,.020,.066,.005,V(x,.0225,z+.0935),[.50,.51,.52],.46,0,[.72,0,0]);b.dreh([[0,.036],[.030,.036],[.030,.041],[.066,.041],[.068,.0425],[.068,.0448],[.066,.0460],[0,.0460]],V(x,0,z),STAHL,.24,1,undefined,48);
 const w=.72,o=(u,h)=>V(x+u,.0225+Math.cos(w)*h,z+.0935+Math.sin(w)*h),d=anzeige(.116,.0400);d.m.position.copy(o(-.016,.0146));d.m.rotation.x=w-PI/2;A.dazu(d);kasten(b,.126,.0480,.004,.0015,o(-.016,.0108),LACK,.3,0,[w-PI/2,0,0]);for(const i of [-1,1]){const q=o(.064,.009),e=o(.064,.0132),k=V(0,-Math.sin(w)*.012*i,Math.cos(w)*.012*i);b.stab(q.add(k),e.add(k),.0065,i<0?[.08,.26,.13]:ROT,.4,0)}return d}
// ---------- Netzgeraet mit Drehknopf und zwei Buchsen (blau = Minuspol, rot = Pluspol) ----------
export function netzgeraet(A,x,z=0){const b=A.b;kasten(b,.150,.098,.118,.006,V(x,.055,z),[.055,.10,.17],.45,.2);kasten(b,.140,.088,.004,.0015,V(x,.055,z+.0585),[.56,.57,.55],.5,0);b.rohr([V(x-.045,.102,z),V(x-.045,.122,z),V(x+.045,.122,z),V(x+.045,.102,z)],.0042,LACK,.45,0,30);for(const [i,k] of [[-1,-1],[1,-1],[-1,1],[1,1]])b.stab(V(x+i*.062,0,z+k*.045),V(x+i*.062,.007,z+k*.045),.007,LACK,.7,0);
 const d=anzeige(.066,.022,{farbe:'#ffb45e',grund:'#160a04'});d.m.position.set(x-.024,.078,z+.0624);A.dazu(d);b.stab(V(x+.046,.078,z+.058),V(x+.046,.078,z+.070),.0115,LACK,.4,0,.0105,28);b.stab(V(x+.046,.0855,z+.0700),V(x+.046,.0875,z+.0700),.0012,WEISS,.4,0);
 for(const [u,v,w,f] of [[x-.030,.034,z+.060,BLAU],[x+.030,.034,z+.060,ROT]]){b.stab(V(u,v,w-.002),V(u,v,w+.006),.0078,f,.4,0,.0078,24);b.stab(V(u,v,w+.005),V(u,v,w+.022),.0052,f,.4,0,.0040,18)}return{d,minus:V(x-.030,.034,z+.082),plus:V(x+.030,.034,z+.082)}}
// ---------- Gluehlampe mit Fassung, Fuss bei (x,y,z) der Gruppe g. Liefert h => Helligkeit 0…1 ----------
export function gluehlampe(A,g,x,y,z){
 const q=new T.Group(),b=new Bau(),l=new Glasbau(),h=uniform(0),m=new T.MeshBasicNodeMaterial({fog:false}),s=[new Schein(),new Schein()];m.colorNode=mix(vec3(.030,.026,.024),vec3(9,5.4,2.1),h);
 b.dreh([[0,0],[.0135,0],[.0142,.0015],[.0142,.0100],[.0100,.0125],[0,.0125]],V(0,0,0),LACK,.4,0);b.dreh([[.0078,.012],[.0086,.0130],[.0078,.0145],[.0086,.0160],[.0078,.0175],[.0086,.0190],[.0080,.0205],[0,.0210]],V(0,0,0),MESSING,.28,1);b.stab(V(0,.021,0),V(0,.032,0),.0016,[.75,.76,.74],.2,0,.0010);for(const i of [-1,1])b.stab(V(i*.0009,.028,0),V(i*.0062,.0455,0),.00032,STAHL,.3,1,.00032,6);
 l.dreh([[.0076,.0205],[.0090,.0260],[.0142,.0350],[.0166,.0450],[.0150,.0550],[.0096,.0625],[0,.0652]],V(0,0,0),undefined,36);q.add(b.netz(),l.netz());
 const w=[];for(let i=0;i<=60;i++){const t=i/60;w.push(V(-.0062+.0124*t,.0455+.0030*Math.sin(t*PI)+.0007*Math.sin(t*PI*18),.0007*Math.cos(t*PI*18)))}q.add(new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(w),90,.00030,5,false),m));q.add(...s.map(e=>e.m));q.position.set(x,y,z);g.add(q);
 return a=>{h.value=a*a;s[0].setze(0,.046,0,.150,[1,.66,.28],.30*a*a);s[1].setze(0,.047,0,.034,[1,.82,.50],1.9*a*a)}}
// ---------- Tischabzug: Glaskasten mit heller Rueckwand, die Frontscheibe ist hochgeschoben. B x H = Oeffnung ----------
export function abzug(A,B,H,z0=-.19,z1=.10,scheibe=.13){
 const {b,gl}=A,t=z1-z0,zm=(z0+z1)/2;kasten(b,B+.05,.008,t+.05,.002,V(0,.004,zm),[.50,.53,.55],.35,0);for(const x of [-B/2,B/2])for(const z of [z0,z1])b.kiste(.012,H,.012,V(x,.008+H/2,z),ALU,.35,1);
 kasten(b,B+.05,.030,t+.05,.004,V(0,H+.023,zm),[.20,.30,.36],.4,.1);b.kiste(B+.012,H+.02,.010,V(0,.008+H/2,z0-.011),WEISS,.55,0);b.kiste(B-.01,.010,.010,V(0,H*(1-scheibe),z1),ALU,.3,1);
 const r=.040,pr=[];for(let i=0;i<=26;i++)pr.push([r+(i%2?.0035:0),i*.014]);b.dreh(pr,V(0,H+.038,zm-.02),ALU,.45,.6,undefined,28);
 for(const x of [-B/2,B/2])gl.add(new T.BoxGeometry(.003,H-.01,t-.014),0,new T.Matrix4().makeTranslation(x,.010+H/2,zm));gl.add(new T.BoxGeometry(B-.014,H*scheibe,.003),0,new T.Matrix4().makeTranslation(0,H*(1-scheibe/2),z1))}
// Dreifuss mit Tondreieck, Oberkante bei Y
export function dreifuss(b,x,Y,z,dreieck=true,R=.054){b.ring(R,.0036,V(x,Y,z),LACK,.5,.6);for(let i=0;i<3;i++){const a=i*2.0944+.55,c=Math.cos(a),s=Math.sin(a);b.stab(V(x+c*R,Y,z+s*R),V(x+c*(R+.028),0,z+s*(R+.028)),.0036,LACK,.5,.6)}
 if(dreieck)for(let i=0;i<3;i++){const a=i*2.0944,c=Math.cos(a),s=Math.sin(a),k=.0225,l=.036;b.stab(V(x+c*k-s*l,Y+.004,z+s*k+c*l),V(x+c*k+s*l,Y+.004,z+s*k-c*l),.0044,[.50,.30,.19],.9,0);b.stab(V(x+c*k-s*.060,Y+.004,z+s*k+c*.060),V(x+c*k+s*.060,Y+.004,z+s*k-c*.060),.0010,STAHL,.4,1)}}
// Tiegel (Umriss = aussen, dann innen), der in der Hitze aufglueht: setze(h, Farbe) mit h = 0 kalt … 1 orange
export function gluehtiegel(pr,farbe=PORZELLAN){const g=dreh(pr,56),h=uniform(0),f=uniform(new T.Color(2.5,.60,.075)),y0=pr[0][1],y1=Math.max(...pr.map(q=>q[1]));g.deleteAttribute('dick');const m=new T.MeshStandardNodeMaterial({roughness:.42});m.color.setRGB(...farbe);m.emissiveNode=mix(vec3(.60,.030,.004),f,smoothstep(.35,1,h)).mul(h.mul(h)).mul(mix(1,.40,smoothstep(y0,y1,positionLocal.y)));const x=new T.Mesh(g,m);x.castShadow=x.receiveShadow=true;return{m:x,setze(a,c){h.value=a;if(c)f.value.setRGB(...c)}}}
// Fluessigkeit mit eigenem Umriss (Fuss bei x,y,z). pegel(h) = Fuellhoehe ueber dem Fuss
export function saeule(A,x,y,z,profil){const m=new T.Mesh(dreh(profil,36),fluessig());m.position.set(x,y,z);m.renderOrder=24;m.frustumCulled=false;m.userData={peg:new T.Vector4(99,99,0,0),a1:new T.Vector4(5.5,1.9,.9,2.4),a2:new T.Vector4(5.5,1.9,.9,2.4),tr:new T.Vector4(.34,.62,.80,99),ex:new T.Vector4(0,0,0,0)};A.dazu(m);return{m,pegel(h){m.userData.peg.x=A.gruppe.localToWorld(V(x,y+h,z)).y}}}
// Standzylinder mit Gas
export function gasglas(A,x,y,z,gr=1){const q=A.gef('zylinder',x,y,z),g=new Gas(.0335,.0075,.198);q.g.scale.setScalar(gr);q.g.add(g.m);q.gas=g;return q}
// ---------- Stabfeuerzeug: Flamme im Ursprung, Griff nach rechts ----------
export function feuerzeug(){const b=new Bau();b.rohr([V(.001,-.002,0),V(.060,-.004,0),V(.110,-.008,0)],.0036,STAHL,.25,1,12);b.stab(V(-.001,-.002,0),V(.004,-.002,0),.0044,STAHL,.25,1);kasten(b,.105,.024,.017,.007,V(.158,-.015,0),ROT,.35,0,[0,0,-.10]);kasten(b,.024,.010,.008,.003,V(.135,-.028,0),LACK,.5,0,[0,0,-.1]);const g=new T.Group();g.add(b.netz());return g}
// Tiegelzange: Backen im Ursprung, Griffe nach rechts
export function zange(){const b=new Bau();for(const s of [-1,1]){b.rohr([V(.001,-.004,s*.0035),V(.010,.004,s*.0052),V(.030,.004,s*.0085),V(.070,.002,s*.0048),V(.095,.001,0),V(.150,.004,-s*.014),V(.205,.010,-s*.022)],.0024,STAHL,.28,1,40);b.ring(.0115,.0022,V(.216,.0115,-s*.0245),STAHL,.28,1,[PI/2,0,0])}b.stab(V(.095,-.003,0),V(.095,.006,0),.0045,STAHL,.3,1);const g=new T.Group();g.add(b.netz());return g}
// Kamera so stellen, dass der Rahmen [x0,x1,y0,y1] genau in den freien Bildteil passt. frei = [links,rechts,oben,unten] als Anteil des Bildes (0…1)
export function einrahmen([x0,x1,y0,y1],[gier,nick],fov,aspekt,frei=[0,1,0,1]){
 const z=V((x0+x1)/2,(y0+y1)/2,0),t=Math.tan(fov*PI/360),fb=(frei[1]-frei[0]),fh=(frei[3]-frei[2]),d=Math.max((x1-x0)/2/(t*aspekt*fb),(y1-y0)/2/(t*fh)*1.02)+.10;
 // Mitte des freien Bildteils: Blick seitlich und in der Hoehe verdrehen
 const mx=(frei[0]+frei[1])-1,my=1-(frei[2]+frei[3]);return{z,d,dreh:[Math.atan(mx*t*aspekt),-Math.atan(my*t)]};
}

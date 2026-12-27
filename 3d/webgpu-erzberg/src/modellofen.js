// Ottos Schnittmodell vom Hochofen neben der Giesshalle. Was fest ist, baut bau/modellofen.py; hier bewegt sich alles: Schuettung, Glut, Schmelze, Kuebel, Gas und Funken.
// Waehrend Ottos Aufgabe (Fenster "ofen5" des 2D-Spiels) steht die Kamera davor, und an den fuenf Anschluessen haengt, was man dort gewaehlt hat. Ist die Aufgabe geloest, arbeitet das Modell fuer immer und traegt Emailschilder.
// Masse des Modells: u = nach rechts, h = Hoehe ueber dem Sockel, w = nach vorn (Westen), alles in Metern ab der Mitte des Ofens
import * as T from 'three/webgpu';
import {Fn,Discard,vec2,vec3,float,attribute,varying,uniform,mix,abs,mod,sin,cos,smoothstep,clamp,step,normalize,positionLocal,positionPrevious,normalLocal,positionWorld,texture} from 'three/tsl';
import {W,U,zufall,klemm,misch,sanft} from './welt.js';
import {S} from './schichten.js';
import {stadt,ofenGlut} from './stadt.js';
import {Schein,Glutfunken,flacker} from './feuer.js';
import {puff} from './effekte.js';
import {schau} from './spiel.js';
import {A} from './ablauf.js';
import {O} from './oberflaeche.js';
import {feld} from './fang.js';
const V=(x,y,z)=>new T.Vector3(x,y,z),OBEN=1.86,UNTEN=.48,HUB=OBEN-UNTEN,BAND=HUB/12,TEMPO=.020;      // Schuettung zwischen UNTEN und OBEN, 12 Lagen (Erz, Koks, Erz, …), Tempo in m/s
const weite=h=>.36+.14*klemm((h-.60)/.26,0,1)-.18*klemm((h-.96)/.90,0,1),weiteT=h=>float(.36).add(clamp(h.sub(.60).div(.26),0,1).mul(.14)).sub(clamp(h.sub(.96).div(.90),0,1).mul(.18));   // Innenradius wie HOHL in bau/modellofen.py
const X={lauf:uniform(0),vorher:uniform(0),stand:uniform(0),strom:uniform(0)};                          // Weg der Schuettung (jetzt, ein Bild frueher), Fuellstand im Gestell, wie weit die Schmelze durch die Rinnen gelaufen ist
let M=null;const ort=(u,h,w)=>V(M.c.x-w,M.c.y+h,M.c.z+u);
// Erz, Koks und Kalk: unregelmaessige Brocken in Lagen. Sie sinken; das Erz wird dunkler (es verliert Sauerstoff) und schmilzt in der Rast, der Koks verbrennt erst vor den Duesen
function schuettung(szene){
 const r=zufall(7),g0=new T.IcosahedronGeometry(1,0),p=g0.attributes.position,ver={},P=[];for(let i=0;i<p.count;i++){const k=[p.getX(i),p.getY(i),p.getZ(i)].map(v=>v.toFixed(2)).join(),f=ver[k]??=.72+.46*r();P.push(p.getX(i)*f*1.1,p.getY(i)*f*.85,p.getZ(i)*f)}
 const q=new T.BufferGeometry();q.setAttribute('position',new T.Float32BufferAttribute(P,3));q.computeVertexNormals();const g=new T.InstancedBufferGeometry();g.setAttribute('position',q.attributes.position);g.setAttribute('normal',q.attributes.normal);
 const a=[],b=[],SP=23,ZE=26;for(let j=0;j<ZE;j++)for(let i=0;i<SP;i++){const h=(j+.5+(r()-.5)*.6)/ZE*HUB,w=((i+(j%2?.75:.25)+(r()-.5)*.5)/SP-.5)*2.72,l=h+.016*Math.sin(w*3+1)+.012*(r()-.5),art=Math.floor(l/BAND+12)%2?1:r()<.17?2:0;a.push(w,h,art===1?.034+.007*r():.028+.007*r(),.018+.016*r());b.push(art,r()*6.283,r()*6.283,r())}
 const n=a.length/4;g.setAttribute('a',new T.InstancedBufferAttribute(new Float32Array(a),4));g.setAttribute('b',new T.InstancedBufferAttribute(new Float32Array(b),4));g.instanceCount=n;g.boundingSphere=new T.Sphere(ort(0,1.15,0),.95);
 const m=new T.MeshStandardNodeMaterial({roughness:.93,metalness:0}),A_=attribute('a','vec4'),B_=attribute('b','vec4'),vF=varying(vec3(0),'vModF'),vE=varying(vec3(0),'vModE'),c=vec3(M.c.x,M.c.y,M.c.z);
 const lage=(weg,merk)=>{
  const h=mod(A_.y.sub(weg),HUB).add(UNTEN).toVar(),koks=step(.5,B_.x).mul(step(B_.x,1.5)),kalk=step(1.5,B_.x),r_=weiteT(h).sub(A_.w).toVar(),w=A_.x;
  const gr=A_.z.mul(smoothstep(OBEN,OBEN-.05,h)).mul(mix(mix(smoothstep(.74,1.0,h),smoothstep(UNTEN,UNTEN+.07,h),koks),smoothstep(.98,1.22,h),kalk)),d=B_.y.add(h.mul(3)),e=B_.z.add(h.mul(2)),dr=v=>{const x=v.x.mul(cos(d)).sub(v.z.mul(sin(d))),z=v.x.mul(sin(d)).add(v.z.mul(cos(d)));return vec3(x,v.y.mul(cos(e)).sub(z.mul(sin(e))),v.y.mul(sin(e)).add(z.mul(cos(e))))};
  if(merk){const se=abs(sin(w)),erz=mix(vec3(.255,.082,.040),vec3(.085,.070,.066),smoothstep(1.62,1.08,h));const no=dr(normalLocal).toVar();normalLocal.assign(no);vF.assign(mix(mix(erz,vec3(.040,.041,.046),koks),vec3(.52,.50,.45),kalk).mul(B_.w.mul(.7).add(.65)));vE.assign(ofenGlut(h,se).mul(B_.w.mul(.7).add(.55)).mul(mix(.8,1,koks)).mul(no.y.mul(-.20).add(no.x.mul(-.12)).add(.94)))}
  const o=dr(positionLocal).mul(gr);return c.add(vec3(r_.mul(cos(w)).negate().add(o.x),h.add(o.y),r_.mul(sin(w)).add(o.z)))};
 m.positionNode=Fn(()=>{positionPrevious.assign(lage(X.vorher,false));return lage(X.lauf,true)})();m.colorNode=vF;m.emissiveNode=vE;m.aoNode=float(.62);
 const x=new T.Mesh(g,m);x.name='Schuettung im Modell';x.receiveShadow=true;szene.add(x);return x;
}
// Schmelze: unten schweres Eisen, darauf die leichtere Schlacke. Beide laufen durch ihre Rinne in die Pfanne. fl = (Schlacke?, Weg, Rand -1..1, Rinne?)
function schmelze(szene){
 const P=[],F=[],I=[],C=M.c,pt=(u,h,w,...f)=>{P.push(C.x-w,C.y+h,C.z+u);F.push(...f);return P.length/3-1},R=.356,N=22,E=[.262,.350,.442];
 for(const s of [0,1])for(let i=0;i<=N;i++){const w=(i/N-.5)*2.72,x=Math.sin(w)*R,z=Math.cos(w)*R,a=pt(x,E[s],z,s,w*R,0,0);pt(x,E[s+1],z,s,w*R,s?0:.8,0);if(i)I.push(a-2,a,a-1,a-1,a,a+1)}
 const m0=pt(0,E[2],0,1,.4,0,0);for(let i=0;i<=N;i++){const w=(i/N-.5)*2.72,a=pt(Math.sin(w)*R,E[2],Math.cos(w)*R,1,.4+w*R,0,0);if(i)I.push(m0,a-1,a)}
 const bahn=(s,L,b)=>{let l=0;L.forEach((q,i)=>{if(i)l+=Math.hypot(q[0]-L[i-1][0],q[1]-L[i-1][1]);const a=pt(q[0],q[1],q[2]+b*(q[3]??1),s,l,1,1);pt(q[0],q[1],q[2]-b*(q[3]??1),s,l,-1,1);if(i)I.push(a-2,a,a-1,a-1,a,a+1)});return l};   // Band in der Rinne, am Ende faellt es im Bogen
 const topf=(s,u,h,w,r,l)=>{const m=pt(u,h,w,s,l,0,1);for(let i=0;i<=16;i++){const t=i/16*2*Math.PI,a=pt(u+Math.sin(t)*r,h,w+Math.cos(t)*r,s,l+.12,.9,1);if(i)I.push(m,a-1,a)}};
 let l=bahn(0,[[.40,.306,.092],[.54,.284,.092],[.876,.256,.092],[.915,.240,.092,.8],[.945,.198,.092,.6],[.960,.150,.092,.5]],.026);topf(0,.965,.152,.092,.094,l);
 l=bahn(1,[[.40,.472,-.055],[.54,.454,-.055],[1.236,.396,-.055],[1.280,.378,-.055,.8],[1.312,.330,-.055,.6],[1.326,.262,-.055,.5]],.026);topf(1,1.33,.264,-.055,.101,l);
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('fl',new T.Float32BufferAttribute(F,4));g.setIndex(I);g.computeBoundingSphere();
 const m=new T.MeshBasicNodeMaterial({fog:false,side:T.DoubleSide}),f=varying(attribute('fl','vec4'),'vFl');
 m.positionNode=Fn(()=>{const p=positionLocal.toVar(),y=p.y.sub(C.y+.262);p.y.assign(mix(y.mul(X.stand).add(C.y+.262),p.y,attribute('fl','vec4').w));positionPrevious.assign(p);return p})();
 m.colorNode=Fn(()=>{
  const lauf=f.w,s=f.y,t=U.zeit,p=vec2(s.sub(t.mul(mix(.012,.30,lauf))),positionWorld.y.add(f.z.mul(.05)));Discard(lauf.greaterThan(.5).and(s.greaterThan(X.strom.mul(1.7))));Discard(lauf.lessThan(.5).and(X.stand.lessThan(.02)));
  const n=S.r.sample(p.mul(vec2(.9,1.6))).r.mul(.55).add(S.r.sample(p.mul(vec2(3.1,4.3)).add(vec2(.3,t.mul(.02)))).g.mul(.45)).toVar(),rand=smoothstep(1.05,.45,abs(f.z));
  const eisen=mix(vec3(1.9,.50,.05),vec3(3.2,1.42,.30),smoothstep(.30,.68,n).mul(rand)),kruste=smoothstep(.60,.42,n.add(rand.mul(.06))),schlacke=mix(vec3(2.1,.36,.035),vec3(.34,.040,.006),kruste);
  return mix(eisen,schlacke,f.x).mul(U.fensterHell.mul(1.35).add(.07))})();
 const x=new T.Mesh(g,m);x.name='Schmelze im Modell';szene.add(x);return x;
}
// Emailschilder am fertigen Modell: Text, Mitte (u,h,w), Breite, Neigung nach hinten
const SCHILDER=[['Erz · Koks · Kalk',0,2.235,.312,.43,-.22],['Gichtgas',.66,2.27,.035,.29,0],['Heißwind',-1.17,1.024,.20,.31,0],['Schlacke',1.33,.052,.225,.29,.55],['Roheisen',.93,.052,.335,.29,.55]];
function schilder(szene){
 const c=document.createElement('canvas');c.width=512;c.height=512;const k=c.getContext('2d');k.fillStyle='#27313d';k.fillRect(0,0,512,512);
 const P=[],N_=[],Q=[],I=[],H=.082;SCHILDER.forEach(([t,u,h,w,b,n],i)=>{
  const y=i*96,hb=Math.round(b/H*88);k.fillStyle='#f4f1e8';k.fillRect(0,y+4,hb,88);k.strokeStyle='#1d3f72';k.lineWidth=5;k.strokeRect(7,y+11,hb-14,74);k.fillStyle='#17315c';k.font='700 47px "Iowan Old Style",Palatino,Georgia,serif';k.textAlign='center';k.textBaseline='middle';k.fillText(t,hb/2,y+50,hb-40);
  const ge=new T.BoxGeometry(b,H,.006);if(n>0)ge.translate(0,H/2,0);ge.rotateX(-n);const uv=ge.attributes.uv,p=ge.attributes.position,no=ge.attributes.normal,o=P.length/3;for(let j=0;j<p.count;j++){const v=j>15&&j<20;Q.push(v?uv.getX(j)*hb/512:.98,v?1-(y+4+(1-uv.getY(j))*88)/512:.02);P.push(M.c.x-w-p.getZ(j),M.c.y+h+p.getY(j)-(n>0?H/2:0),M.c.z+u+p.getX(j));N_.push(-no.getZ(j),no.getY(j),no.getX(j))}for(const j of ge.index.array)I.push(o+j)});
 for(const u of [.56,.76]){const ge=new T.BoxGeometry(.006,.12,.006),p=ge.attributes.position,o=P.length/3;for(let j=0;j<p.count;j++){Q.push(.98,.02);P.push(M.c.x-.03-p.getZ(j),M.c.y+2.365+p.getY(j),M.c.z+u+p.getX(j));N_.push(-ge.attributes.normal.getZ(j),0,ge.attributes.normal.getX(j))}for(const j of ge.index.array)I.push(o+j)}   // zwei Draehte halten das Schild am Gasrohr
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('normal',new T.Float32BufferAttribute(N_,3));g.setAttribute('uv',new T.Float32BufferAttribute(Q,2));g.setIndex(I);g.computeBoundingSphere();
 const tx=new T.CanvasTexture(c);tx.colorSpace=T.SRGBColorSpace;tx.anisotropy=8;const m=new T.MeshStandardNodeMaterial({roughness:.32,metalness:0});m.colorNode=texture(tx).rgb.mul(.82);m.emissiveNode=texture(tx).rgb.mul(vec3(.30,.20,.11)).mul(U.lampen).mul(.35);const x=new T.Mesh(g,m);x.name='Schilder am Modell';x.receiveShadow=true;szene.add(x);return x;
}
export function ofenBau(szene){
 const i=stadt.info;if(!i?.modell)return;M={c:V(...i.modell),glut:0,tempo:0,stand:0,strom:0,offen:false,schaut:0,da:false,zeit:0,gas:0};
 const gr=M.gr=new T.Group();gr.position.copy(M.c);gr.rotation.y=-Math.PI/2;szene.add(gr);                        // in dieser Gruppe: x = u, y = h, z = w
 M.schein=[0,1,2,3].map(()=>new Schein());M.funken=new Glutfunken(30,[1,.42,.09]);M.schein.forEach(s=>gr.add(s.m));gr.add(M.funken.m);
 M.kuebel=new T.Group();const k=stadt.mesh('kuebel');k.castShadow=false;M.kuebel.add(k);M.kuebel.scale.setScalar(.10);szene.add(M.kuebel);
 M.teile=[schuettung(szene),schmelze(szene),M.kuebel];M.schilder=schilder(szene);
}
const SCHAU=()=>[.03,.97,.06,innerWidth<innerHeight?.70:.75];                                         // freier Teil des Bildes ueber dem Gespraechskasten
const FERTIG=['So arbeitet der Hochofen: Oben kommen Eisenerz, Koks und Kalk hinein, immer abwechselnd in Lagen. Unten wird heiße Luft eingeblasen.','Vor den Düsen verbrennt der Koks und liefert die Hitze. Vor allem aber nimmt der Kohlenstoff dem Eisenoxid den Sauerstoff ab. Er ist der Sauerstoff-Akzeptor.','Ganz unten sammelt sich flüssiges Roheisen. Die Schlacke hat eine kleinere Dichte und schwimmt darauf. Darum hat sie einen eigenen, höheren Abstich. Oben zieht das Gichtgas ab.'],
 STILL=['Ein Modell vom Hochofen, vorn aufgeschnitten. Noch steht es still, und an den Anschlüssen fehlen die Schilder.','Hochöfner Otto steht gleich nebenan. Mit ihm kannst du das Modell in Gang setzen.'];
export const modell={get an(){return !!M},get mitte(){return M?.c},ort,geloest:()=>!!A.B?.S().c5?.p?.ofen,text:()=>modell.geloest()?FERTIG:STILL,blick:()=>{const q=blick(...GANZ,SCHAU());M.schaut=.01;return[q.p.toArray(),q.z.toArray(),q.fov]}};   // text und blick: wenn man das Modell nur ansieht
// ---------- Kamera und Beschriftung waehrend der Aufgabe ----------
// So weit weg, dass der Kasten K = [u0,u1,h0,h1,w0,w1] in den freien Teil des Bildes passt (neben dem Fenster). gier: von rechts gesehen, nick: von oben gesehen.
// Weiter als 6,2 m geht die Kamera nicht zurueck, dort haengt eine Birke: dann lieber ein groesserer Bildwinkel
function blick(K,gier,nick,frei=feld(),fov=innerWidth<innerHeight?58:38){
 const hoch=innerWidth<innerHeight,[l,r,o,u]=frei,tan=Math.tan(fov*Math.PI/360),asp=innerWidth/innerHeight,w=gier-Math.PI/2,sw=Math.sin(w),cw=Math.cos(w),re=V(cw,0,-sw),zu=V(sw*Math.cos(nick),Math.sin(nick),cw*Math.cos(nick)),ob=V(-sw*Math.sin(nick),Math.cos(nick),-cw*Math.sin(nick)),m=ort((K[0]+K[1])/2,(K[2]+K[3])/2,(K[4]+K[5])/2),P=[];
 for(const a of [K[0],K[1]])for(const b of [K[2],K[3]])for(const c of [K[4],K[5]])P.push(ort(a,b,c).sub(m));
 let d=1,x0,x1,y0,y1;for(;d<12;d+=.05){x0=y0=9;x1=y1=-9;let vorn=9;for(const q of P){const e=d-q.dot(zu),x=q.dot(re)/e,y=q.dot(ob)/e;vorn=Math.min(vorn,e);x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y)}if(vorn>.5&&x1-x0<2*tan*asp*(r-l)&&y1-y0<2*tan*(u-o))break}
 if(d>6.2&&fov<80)return blick(K,gier,nick,frei,fov+4);
 const p=m.clone().addScaledVector(zu,d),a=w+Math.PI-Math.atan((x0+x1)/2)+Math.atan((l+r-1)*tan*asp),b=-nick+Math.atan((y0+y1)/2)-Math.atan((1-o-u)*tan);
 return{p,z:V(p.x+Math.sin(a)*Math.cos(b)*d,p.y+Math.sin(b)*d,p.z+Math.cos(a)*Math.cos(b)*d),fov:hoch?fov/1.25:fov,ohneHeld:1,tief:d};
}
const GANZ=[[-1.74,1.74,-.44,2.92,-.6,.7],.10,.09],FRAGEN=[[[-1.0,1.0,.30,1.30,.1,.5],.0,.10],[[-.72,.72,1.05,2.40,.1,.4],.0,.16],[[-.52,1.56,.0,.80,-.1,.45],.16,.20]];   // Bild zu jeder Frage: Koks vor den Duesen, Erz im Schacht, Schlacke auf dem Eisen
// Anschluesse: Ort am Modell, wohin das Schild davon ausgehend rueckt (in halben Schildgroessen)
const ANSCHLUSS={gicht:[0,2.36,.1,0,-1],gas:[1.24,1.93,.02,0,1],wind:[-1.46,.95,.19,0,-1],schl:[1.33,.33,-.05,.1,-1],eisen:[.965,.10,.21,.2,1]};
const STIL=`#anschluesse{position:fixed;inset:0;z-index:12;pointer-events:none}#anschluesse svg{position:absolute;inset:0;width:100%;height:100%}#anschluesse line{stroke:#ffe9c4;stroke-width:2}#anschluesse circle{fill:#ffe9c4;stroke:#2b1a08;stroke-width:1.5}
#anschluesse button{position:absolute;left:0;top:0;max-width:190px;padding:7px 13px;border-radius:13px;border:1.5px solid rgba(255,232,196,.35);background:rgba(12,18,26,.86);color:#fff3df;font-size:14.5px;font-weight:600;line-height:1.22;text-align:center;pointer-events:auto;cursor:pointer;transition:background .2s,color .2s,border-color .2s}
#anschluesse button.jetzt{border-color:#ffd596;box-shadow:0 0 0 3px rgba(255,213,150,.32)}#anschluesse button.da{background:rgba(255,238,208,.95);color:#2b1a08;border-color:transparent}#anschluesse button small{display:block;font-size:11.5px;font-weight:500;opacity:.72}#anschluesse .weg{visibility:hidden}
@media(max-width:700px),(max-height:520px){#anschluesse button{max-width:118px;padding:4px 8px;border-radius:10px;font-size:11.5px}#anschluesse button small{display:none}}`;
function tafelAuf(){
 const t=M.tafel=document.createElement('div'),H=A.B.hochofen;t.id='anschluesse';t.innerHTML=`<style>${STIL}</style><svg>${H.felder.map(()=>'<g><line/><circle r="4.5"/></g>').join('')}</svg>`;
 M.anschluss=H.felder.map((f,i)=>{const e=document.createElement('button');e.type='button';e.className='weg';e.onclick=()=>A.core.contentDocument.getElementById('of-s-'+f.id)?.click();t.append(e);return{f,e,g:t.querySelectorAll('g')[i],wahl:null,b:0,h:0}});document.body.append(t);
}
const tafelWeg=()=>{M.tafel?.remove();M.tafel=M.anschluss=null};
function auf(){M.offen=true;M.schaut=0;tafelWeg();tafelAuf();const c=A.core;c.classList.add('rand');c.contentDocument.body.classList.add('rand','ofen')}
function zu(){M.offen=false;tafelWeg();const c=A.core;c.classList.remove('rand');c.contentDocument.body.classList.remove('rand','ofen');schau(null)}
function anschluesse(F,[l,r,o,u],fertig){
 const b=innerWidth,h=innerHeight,L=l*b+4,R=r*b-4,Ob=o*h,Un=u*h,da=[];
 for(const s of M.anschluss){
  const w=F.step>1?s.f.a:F.sel[s.f.id]||'';if(s.wahl!==w){s.wahl=w;s.e.innerHTML=w?`<small>${s.f.n}</small>${A.B.hochofen.stoffe[w]}`:s.f.n;s.e.classList.toggle('da',!!w);s.b=0}s.e.classList.toggle('jetzt',F.step===1&&F.cur===s.f.id);if(!s.b){s.b=s.e.offsetWidth;s.h=s.e.offsetHeight}
  const [a,c,e,dx,dy]=ANSCHLUSS[s.f.id],p=ort(a,c,e).project(W.kamera),x=(p.x*.5+.5)*b,y=(.5-p.y*.5)*h,drin=fertig&&x>L&&x<R&&y>Ob&&y<Un;s.e.classList.toggle('weg',!drin);s.g.classList.toggle('weg',!drin);if(!drin)continue;
  let X_=klemm(x+dx*s.b/2-s.b/2,L,R-s.b),Y_=y+dy*(s.h/2+Math.min(24,h*.03))-s.h/2;Y_=klemm(Y_,Ob-h*.045,Un-s.h);
  for(const q of da)if(X_<q[0]+q[2]+5&&q[0]<X_+s.b+5&&Y_<q[1]+q[3]+5&&q[1]<Y_+s.h+5)Y_=Y_+s.h/2<q[1]+q[3]/2?q[1]-s.h-5:q[1]+q[3]+5;da.push([X_,Y_,s.b,s.h]);
  s.e.style.transform=`translate(${X_.toFixed(1)}px,${Y_.toFixed(1)}px)`;const li=s.g.firstChild,ci=s.g.lastChild;li.setAttribute('x1',X_+s.b/2);li.setAttribute('y1',Y_+s.h/2);li.setAttribute('x2',x);li.setAttribute('y2',y);ci.setAttribute('cx',x);ci.setAttribute('cy',y);
 }
}
// ---------- Jedes Bild ----------
export function ofenTakt(dt){
 if(!M)return;const offen=A.B.fenster()==='ofen5',F=offen?A.B.ui().of:null,fertig=modell.geloest(),an=offen?F.step>1:fertig;if(offen!==M.offen)(offen?auf:zu)();
 if(offen){const n=F.step===2?F.qi:-1,k=[n,innerWidth,innerHeight].join();if(M.bild!==k){M.bild=k;M.ruhe=M.ruhe?0:-.5;schau(blick(...(FRAGEN[n]||GANZ)))}M.ruhe+=dt;anschluesse(F,feld(),M.ruhe>.35)}else M.bild=M.ruhe=null;
 if(M.schaut){M.schaut+=dt;if(M.schaut>.8&&!O.rede.classList.contains('an')){M.schaut=0;tafelWeg()}else if(fertig){if(!M.tafel)tafelAuf();anschluesse({step:3},SCHAU(),M.schaut>1)}}   // wer sich das fertige Modell ansieht, bekommt die Beschriftung noch einmal gross
 const nah=offen||W.kamera.position.distanceTo(M.c)<48;for(const t of M.teile)t.visible=nah;M.gr.visible=nah;M.schilder.visible=nah&&fertig&&!offen&&!M.schaut;if(!nah)return;
 const zieht=(n,z,t)=>{M[n]=M.da?M[n]+(z-M[n])*(1-Math.exp(-dt/t)):z};zieht('glut',an?1:offen?.46:0,an?1.1:.5);zieht('tempo',+an,.8);zieht('stand',an&&M.glut>.6?1:0,1.6);M.strom=!an?0:!M.da?1:Math.min(1,M.strom+(M.stand>.7?dt*.30:0));M.da=true;
 const hell=klemm((.60/W.z.belichtung)**.85,.25,1.15);U.ofen.value=M.glut*flacker(2,.35);X.vorher.value=X.lauf.value;X.lauf.value+=TEMPO*M.tempo*dt;if(X.lauf.value>HUB){X.lauf.value-=HUB;X.vorher.value-=HUB}X.stand.value=M.stand;X.strom.value=M.strom;i_(an);
 // Lichtschein vor dem Gestell und ueber den Pfannen, Funken steigen von den Duesen auf
 const g=M.glut*hell*flacker(5),s=M.schein;s[0].setze(0,.50,.38,.62,[1,.40,.10],g*.34);s[1].setze(0,.98,.44,.60,[1,.24,.04],g*.12);const st=M.strom>.9?hell*flacker(8):0;s[2].setze(.965,.20,.10,.24,[1,.52,.16],st*.42);s[3].setze(1.33,.31,-.05,.20,[1,.34,.08],st*.26);
 M.funken.setze((i,r)=>{const t=(W.t*(.22+.2*r[1])+r[0]*7)%1,w=(r[2]-.5)*2.3,h=.54+t*(.40+.5*r[3]),R=weite(h)+.004+.012*r[1];return[Math.sin(w+t*.2)*R,h,Math.cos(w+t*.2)*R,.014+.014*r[3],hell*4.2*M.tempo*sanft(0,.12,t)*(1-t)**1.4]},M.tempo>.05);
 // Kuebel: Koks und Erz fahren nach oben und werden gekippt
 M.zeit=(M.zeit+dt*M.tempo)%15;const t=M.zeit,q=t<1.5?0:t<8?sanft(1.5,8,t):t<10?1:1-sanft(10,14.5,t),a=ort(-1.47,.03,0),b=ort(-.33,2.40,0),k=Math.atan2(b.y-a.y,b.z-a.z),x=-k+1.5*sanft(8,8.8,t)*(1-sanft(9.3,10,t));   // die Vorderraeder bleiben auf der Schiene, beim Kippen dreht er sich um sie
 M.kuebel.position.lerpVectors(a,b,.075+.925*q).add(V(0,Math.cos(k)*.042+.05*Math.sin(x),-Math.sin(k)*.042-.05*Math.cos(x)));M.kuebel.rotation.x=x;
 if(an&&M.tempo>.5&&(M.gas-=dt)<0){M.gas=.28;puff(ort(1.26,1.90,.07),{s:.15,art:1.4,d:2.4})}
}
// fuer den Ton: wie laut es im Modell rauscht
const i_=an=>{stadt.info.modellAn=an?M.tempo:0};

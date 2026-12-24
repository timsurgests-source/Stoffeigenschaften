// Trennlabor: die acht Trennverfahren als Versuchsaufbau auf dem Tisch.
// Jeder Aufbau haengt nur vom Fortschritt p (0…1) ab und zeigt, was mit genau diesem Gefaessinhalt wirklich passiert – auch, wenn das Verfahren nicht passt.
// Koordinaten: x nach rechts, y hoch (0 = Tischplatte), z zum Betrachter; Meter
import * as T from 'three/webgpu';
import {Fn,vec2,vec4,float,uv,fract,abs,smoothstep,max,positionLocal,length,mix,fwidth} from 'three/tsl';
import {W,klemm,sanft,zufall} from './welt.js';
import {raum,raumFarben as L} from './laborraum.js';
import {V,FARBE,FEST,korn,dreh,Bau,Glasbau,glas,Gefaess,Kristalle,Koerner,Strahl,Tropfen,Dampf,flamme,zustand,yBei} from './stoffe.js';
const PI=Math.PI,lin=(a,b,p)=>klemm((p-a)/(b-a),0,1),weich=t=>t*t*(3-2*t);
let papierM=null,ringM=null;const STAHL=[.56,.57,.59],LACK=[.045,.05,.055],MESSING=[.66,.45,.17],GUMMI=[.30,.055,.035],KORK=[.42,.26,.13],WEISS=[.46,.46,.44];
const mal=(z,f)=>{const r={};for(const k in z)r[k]=z[k]*f;return r},nur=(z,l)=>{const r={};for(const k of l)if(z[k])r[k]=z[k];return r};
const FLUESSIG=['wasser','oel','gel'],FESTE=['eisen','schwefel','kies','sand','salz'],menge=(z,l)=>l.reduce((a,k)=>a+(z[k]||0),0);
const fallzeit=h=>Math.sqrt(Math.max(h,0)*2/9.81);
class Aufbau{
 constructor(dauer,rahmen,blick){Object.assign(this,{dauer,rahmen,blick,gruppe:new T.Group(),b:new Bau(),gl:new Glasbau(),orte:{},teile:[],klang:[]})}
 dazu(...o){this.gruppe.add(...o.map(x=>x.m||x));return this}
 gef(art,x,y=0,o){const q=new Gefaess(art,{ohneFuss:y>.003,...o});q.g.position.set(x,y,0);this.gruppe.add(q.g);return q}
 fertig(takt){if(this.b.g.length)this.gruppe.add(this.b.netz());if(this.gl.g.length)this.gruppe.add(this.gl.netz());this.takt=takt;return this}
 welt(x,y,z){return this.gruppe.localToWorld(V(x,y,z))}
 weg(){this.gruppe.removeFromParent();this.gruppe.traverse(o=>{if(o.isInstancedMesh)o.dispose();else if(o.geometry)o.geometry.dispose()});raum.brenner.intensity=0}
}
// ---------- Bausteine ----------
function stativ(b,x,z,h){b.add(new T.CylinderGeometry(.068,.072,.010,40),LACK,.35,.3,new T.Matrix4().makeTranslation(x,.005,z));b.stab(V(x,.01,z),V(x,h,z),.0048,STAHL,.20,1);b.stab(V(x,h,z),V(x,h+.004,z),.0048,STAHL,.2,1,.002)}
// Ring oder Klemme an der Stange: Muffe bei (x,y,z), Ring um (zx,y,0)
function halter(b,x,y,z,zx,R,offen){const d=V(zx-x,0,-z),l=d.length();d.divideScalar(l);b.kiste(.020,.026,.020,V(x,y,z),LACK,.38,.5);b.stab(V(x,y,z).addScaledVector(d,-.020),V(x,y,z).addScaledVector(d,-.032),.0042,MESSING,.3,1);b.stab(V(x,y,z),V(x,y,z).addScaledVector(d,l-R),.0034,STAHL,.22,1);
 if(offen){const w=Math.atan2(d.x,d.z);for(const s of [-1,1]){const g=new T.TorusGeometry(R+.0012,.0032,8,18,PI*.62);g.rotateX(PI/2);g.rotateY(w+(s>0?PI*.5+.1:PI*.88+PI*.0));b.add(g,LACK,.6,.2,new T.Matrix4().makeTranslation(zx,y,0))}}else b.ring(R,.0032,V(zx,y,0),STAHL,.22,1)}
function dreifuss(b,x,y,R,Rf){b.ring(R,.0038,V(x,y,0),LACK,.42,.6);for(let i=0;i<3;i++){const a=i/3*PI*2+PI/6;b.stab(V(x+R*Math.sin(a),y,R*Math.cos(a)),V(x+Rf*Math.sin(a),.002,Rf*Math.cos(a)),.0036,LACK,.42,.6)}}
// Drahtnetz: Maschenweite m, Draht d
const netze={};function drahtnetz(m_,d,farbe,rau=.35){const nr=[m_,d,rau].join();if(netze[nr])return netze[nr];const m=netze[nr]=new T.MeshStandardNodeMaterial({transparent:true,side:T.DoubleSide,depthWrite:false});const q=positionLocal.xz.div(m_),f=fwidth(q),a=abs(fract(q).sub(.5)).mul(2),dr=d/m_,k=smoothstep(float(1-dr).sub(f.mul(2)),float(1-dr).add(f.mul(2)),a);m.opacityNode=mix(max(k.x,k.y),float(dr*2-dr*dr),smoothstep(.4,1.1,max(f.x,f.y)));m.color.setRGB(...farbe);m.roughness=rau;m.metalness=1;return m}
const netzM=()=>{const m=drahtnetz(.0034,.0010,[.060,.058,.056],.78);m.metalness=.35;return m};   // vom Feuer dunkel angelaufen
function drahtplatte(A,x,y=.2024){const n=new T.Mesh(new T.PlaneGeometry(.140,.140).rotateX(-PI/2),netzM());n.position.set(x,y,0);n.renderOrder=23;n.castShadow=true;A.dazu(n);for(const s of [-1,1]){A.b.stab(V(x-.07,y,s*.07),V(x+.07,y,s*.07),.0013,STAHL,.4,1);A.b.stab(V(x+s*.07,y,-.07),V(x+s*.07,y,.07),.0013,STAHL,.4,1)}A.b.dreh([[0,-.0010],[.044,-.0010],[.046,0],[.044,.0012],[0,.0012]],V(x,y,0),WEISS,.9,0)}
function brenner(b,x){b.dreh([[0,0],[.044,0],[.045,.005],[.034,.010],[.014,.017],[.0110,.026],[.0110,.034],[0,.034]],V(x,0,0),LACK,.32,.6);b.dreh([[.0115,.034],[.0122,.036],[.0122,.052],[.0115,.054],[.0080,.0545]],V(x,0,0),MESSING,.25,1);b.dreh([[.0080,.05],[.0080,.121],[.0092,.122],[.0092,.126],[.0066,.126],[.0066,.112]],V(x,0,0),STAHL,.24,1);b.stab(V(x,.026,0),V(x-.032,.026,-.020),.0042,MESSING,.3,1);
 b.rohr([V(x-.030,.026,-.019),V(x-.075,.024,-.05),V(x-.13,.0075,-.12),V(x-.12,.0065,-.22),V(x-.15,.0065,-.38),V(x-.15,-.02,-.468),V(x-.15,-.14,-.478)],.0060,GUMMI,.55,0,40);const f=flamme();f.position.set(x,.125,0);return f}
const zuender=(A,f,x)=>st=>{f.staerke.value=st;f.visible=st>.01;raum.brenner.position.copy(A.welt(x,.17,.03));raum.brenner.color.setRGB(.42,.60,1);raum.brenner.intensity=st*.045*(1+.10*Math.sin(W.t*31)+.08*Math.sin(W.t*19))};
// Staebe, die sich bewegen: unteres Ende a, Richtung nach b
const _d=V(0,0,0),_o=V(0,1,0);function stabMesh(l,r,mat){const g=new T.CylinderGeometry(r,r,l,14,1);g.translate(0,l/2,0);g.setAttribute('dick',new T.BufferAttribute(new Float32Array(g.attributes.position.count).fill(1),1));g.deleteAttribute('uv');const m=new T.Mesh(g,mat);m.renderOrder=26;return m}
const legStab=(m,a,b)=>{m.position.copy(a);_d.subVectors(b,a).normalize();m.quaternion.setFromUnitVectors(_o,_d)};
// ---------- Giessen (nach rechts, mit dem Ausguss auf den Zielpunkt) ----------
const schnabel=(q,w)=>{const r=q.f.innen.at(-1)[0]+.0085,h=q.ymax+.002;return[r*Math.cos(w)+h*Math.sin(w),h*Math.cos(w)-r*Math.sin(w)]};
// z = Inhalt am Anfang, rest = was am Ende noch drin ist, zeit = [anheben, Beginn, Ende, abgestellt], fest = Feststoff bleibt liegen
function giesser(q,z,{steh,ziel,rest={},zeit:[t0,t1,t2,t3],extra}){
 const alle=Object.keys(z),v0=q.menge(z),fl=menge(z,['wasser','oel'])>0,wStart=fl?q.kippWinkel(v0):.55;
 return p=>{const aus=fl?lin(t1,t2,p):0,zj={};for(const k of alle)zj[k]=z[k]+((rest[k]??z[k])-z[k])*aus;const heb=weich(lin(t0,t1-.01,p))*(1-weich(lin(t2+.01,t3,p))),wG=fl?q.kippWinkel(q.menge(zj))+.012:wStart,vor=weich(lin(t0+(t1-t0)*.35,t1,p)),nach=1-weich(lin(t2+.005,t2+(t3-t2)*.7,p)),w=wG*Math.min(vor,nach),[lx,ly]=schnabel(q,w),h=heb,b=Math.sin(PI*h)*.035;
  q.g.position.set(steh[0]+(ziel[0]-lx-steh[0])*h,steh[1]+(ziel[1]-ly-steh[1])*h+b,0);if(h<.001)q.g.position.y=steh[1];q.g.rotation.z=w>.002?-w:0;q.setze({...zj,...(extra?extra(p,aus):{})},w>.002?w:0);
  return{aus,d:fl?Math.min(lin(t1,t1+.02,p),1-lin(t2-.03,t2,p)):0,w}}
}
const fallBahn=(x,y0,vx,y1,z=0)=>{const te=fallzeit(y0-y1);return(t,o)=>{const q=t*te;o.set(x+vx*q,y0-4.905*q*q,z)}};
// ---------- Die Verfahren ----------
export const GERAETE={
 // Rundsieb auf einem Dreifuss, darunter die Auffangschale
 sieben(z){
  const nass=menge(z,['wasser','oel'])>0,A=new Aufbau(7,nass?[-.33,.17,0,.40]:[-.17,.17,0,.25],[.10,.56]),{b}=A,S=new T.Group();dreifuss(b,0,.176,.104,.150);
  const r=new Bau();r.dreh([[.1012,0],[.1012,.031],[.1030,.0345],[.1062,.0345],[.1072,.032],[.1062,.028],[.1062,.002],[.1050,0],[.1012,0]],V(0,0,0),STAHL,.30,.85);r.ring(.1064,.0016,V(0,.015,0),STAHL,.3,1);S.add(r.netz());const n=new T.Mesh(new T.CircleGeometry(.1012,48).rotateX(-PI/2),drahtnetz(.0040,.0009,STAHL));n.position.y=.0012;n.renderOrder=23;S.add(n);S.position.y=.180;A.dazu(S);
  const oben=new Gefaess('sieb',{ohneFuss:true,haufen:.05});S.add(oben.g);const unten=A.gef('schuessel',0),fein=FESTE.filter(k=>k!=='kies'&&z[k]),feinM=menge(z,fein),fl=nur(z,FLUESSIG),farben=[];for(const k of fein)for(let i=0;i<Math.round(z[k]/feinM*12);i++)farben.push(FARBE[k]);
  const kl=new Koerner(420,farben.length?farben:[[0,0,0]]);A.dazu(kl);A.orte={stay:[0,.235,.02],move:[0,.045,.12]};A.teile=[['Sieb',[.108,.21,0]],['Auffangschale',[.13,.06,.02]]];
  if(nass){const q=A.gef('becher',-.25),g=giesser(q,z,{steh:[-.25,0],ziel:[-.045,.262],rest:mal(z,0),zeit:[.04,.16,.62,.80],extra:()=>({sw:.9,wirbel:.6})}),st=new Strahl(.0052).stoff({...z,sw:.8}),tr=[0,1,2,3,4,5,6].map(()=>new Strahl(.0021).stoff({...z,sw:.8}));A.dazu(st,...tr);A.klang=[['giessen',.16,.62],['tropfen',.62,.72]];A.teile.push(['Gemisch',[-.29,.10,0]]);
   return A.fertig(p=>{const e=g(p),un=lin(.18,.66,p);st.setze(fallBahn(-.045,.258,.24,.183),e.d);tr.forEach((s,i)=>s.setze(fallBahn(-.012+Math.sin(i*2.4)*.042,.178,0,.03+un*.035,Math.cos(i*2.4)*.042),Math.min(lin(.18,.20,p),1-lin(.60+i*.012,.66+i*.012,p))*.95));oben.setze({kies:(z.kies||0)*e.aus,nass:1});unten.setze({...mal(nur(z,[...fein,...FLUESSIG]),un),sw:.75*(1-lin(.75,1,p)),wirbel:1-lin(.6,.9,p)})})}
  A.klang=[['schuetteln',.08,.92]];
  return A.fertig(p=>{const akt=Math.min(lin(.06,.10,p),1-lin(.89,.93,p)),f=W.t*2*PI*3.1;S.position.x=Math.sin(f)*.0052*akt;S.position.z=Math.sin(f*2)*.0012*akt;S.rotation.y=Math.sin(f*.5)*.03*akt;const g=lin(.09,.88,p),durch=g*(2-g);oben.setze({kies:z.kies||0,...mal(nur(z,fein),Math.max(0,1-durch*1.015))});unten.setze(mal(nur(z,fein),durch));
   const yb=.016+durch*feinM*.0052,te=fallzeit(.178-yb),Z=.30;kl.setze((i,r)=>{if(akt<.5||g>=.985||r[2]>1.15-g)return null;const t0=W.t/Z+r[0],n=Math.floor(t0),t=(t0-n)*Z;if(t>te)return null;const a=(i*2.4+n*1.7),R=Math.sqrt(r[1])*.090;return[Math.sin(a)*R+S.position.x,.178-4.905*t*t,Math.cos(a)*R,.0019+r[3]*.0009,t>.05]})});
 },
 // Hufeisenmagnet faehrt ueber das Gemisch und legt das Eisen in die zweite Schale
 magnet(z){
  const nass=menge(z,['wasser','oel'])>0,A=new Aufbau(8,[-.21,.31,0,.27],[.14,.46]),links=A.gef('schale',-.11),rechts=A.gef('schale',.20),eisen=z.eisen||0,ohne={...z};delete ohne.eisen;
  const M=new T.Group(),b=new Bau(),f=new T.Shape();f.moveTo(-.043,-.034);f.lineTo(-.043,0);f.absarc(0,0,.043,PI,0,true);f.lineTo(.043,-.034);f.lineTo(.023,-.034);f.lineTo(.023,0);f.absarc(0,0,.023,0,PI,false);f.lineTo(-.023,-.034);f.closePath();
  const u=new T.ExtrudeGeometry(f,{depth:.018,bevelEnabled:true,bevelSize:.0012,bevelThickness:.0012,bevelSegments:2,curveSegments:20});u.translate(0,0,-.009);b.add(u,[.52,.022,.018],.26,.1);for(const s of [-1,1])b.kiste(.0205,.018,.0205,V(s*.033,-.0440,0),STAHL,.20,1);M.add(b.netz());A.dazu(M);
  const bart=[-1,1].map(s=>{const g=new T.IcosahedronGeometry(1,5),q=g.attributes.position,v=V(0,0,0);for(let i=0;i<q.count;i++){v.fromBufferAttribute(q,i);const k=1+.16*Math.sin(v.x*7+s)*Math.sin(v.z*6+2)+.12*Math.sin(v.x*15+v.z*13+s*2);q.setXYZ(i,v.x*k,v.y*(v.y<0?k*1.15:.8),v.z*k)}g.computeVertexNormals();const x=new T.Mesh(g,korn());x.userData={k1:new T.Vector4(...FARBE.eisen,1),k2:new T.Vector4(...FARBE.eisen,1),k3:new T.Vector4(...FARBE.eisen,1),kg:new T.Vector4(.09,0,1,0)};x.castShadow=true;x.position.set(s*.033,-.0535,0);M.add(x);return x});
  const n=420,kl=new Koerner(n,[FARBE.eisen]),rn=zufall(77),k=[...Array(n)].map(()=>({t:.17+.40*rn(),s:rn()<.5?-1:1,a:rn(),b:rn(),c:rn(),x:rn(),z:rn(),l:rn()}));A.dazu(kl);const yH=links.hoehe(links.menge(nass?{...z}:z)/.75*(nass?.75:1)),yG=nass?.013:yH+.013;
  const K=[[0,.235,.165,.0],[.14,-.165,yG,.0],[.26,-.06,yG,.03],[.38,-.16,yG,-.025],[.50,-.06,yG,-.02],[.60,-.11,yG,.0],[.68,.05,.17,0],[.76,.20,.085,0],[.94,.20,.085,0],[1,.235,.165,.0]],ort=p=>{let i=1;while(i<K.length-1&&p>K[i][0])i++;const a=K[i-1],c=K[i],t=weich(lin(a[0],c[0],p));return[1,2,3].map(j=>a[j]+(c[j]-a[j])*t)};
  A.orte={stay:[-.11,-.01,.115],move:[.20,-.01,.115]};A.teile=[['Hufeisenmagnet',[.0,.0,0],M],['Glasschale',[.27,.05,.02]]];A.klang=[['klicken',.18,.58],['rieseln',.79,.92]];
  return A.fertig(p=>{const [mx,my,mz]=ort(p),zit=p>.775&&p<.93?Math.sin(W.t*38)*.0022:0;M.position.set(mx+zit,my+.053,mz);M.rotation.y=.18*Math.sin(p*9);const ab=eisen?sanft(.17,.60,p):0,an=eisen?sanft(.80,.93,p):0,ba=Math.cbrt(ab*(1-sanft(.78,.92,p)));for(const x of bart){x.visible=ba>.03;x.scale.set(.0165*ba,.0150*ba,.0155*ba)}links.setze({...ohne,...(eisen?{eisen:eisen*(1-ab)}:{}),...(nass?{sw:.55*sanft(.10,.25,p)*(1-sanft(.6,1,p)),wirbel:sanft(.1,.2,p)*(1-sanft(.55,.8,p))}:{})});rechts.setze(eisen?{eisen:eisen*an,nass:nass?.7:0}:{});
   const c=Math.cos(M.rotation.y),s=Math.sin(M.rotation.y);kl.setze(i=>{const q=k[i];if(!eisen||p<q.t)return null;const tf=.785+.12*q.l,wi=q.a*PI*2,wr=.010+.012*q.b,ax=q.s*.033+Math.sin(wi)*wr,az=Math.cos(wi)*wr,ay=-.0530-q.c*.024*(1.15-wr*22),pf=Math.min(p,tf),[x,y,zz]=pf===p?[mx+zit,my,mz]:ort(pf),X=x+ax*c+az*s,Y=y+.053+ay,Z=zz-ax*s+az*c,g=.0012+q.l*.0006;
     if(p<q.t+.03){const [sx,,sz]=ort(q.t),t=lin(q.t,q.t+.03,p),e=t*t,px=klemm(sx+(q.x-.5)*.06+q.s*.03,-.18,-.04),pz=sz+(q.z-.5)*.07;return[px+(X-px)*e,(nass?.012:yH)+(Y-(nass?.012:yH))*e,pz+(Z-pz)*e,g,1]}
     if(p<tf)return[X,Y,Z,g,1];const t=(p-tf)*8,y2=Y-4.905*t*t;return y2<.012?null:[X+(q.x-.5)*.02*t,y2,Z,g,1]})});
 },
 // Wasser dazugiessen und mit dem Glasstab umruehren
 loesen(z){
  const schon=menge(z,['wasser','oel'])>0,A=new Aufbau(8,schon?[-.16,.16,0,.24]:[-.27,.16,0,.31],[.12,.40]),x0=schon?0:.055,B=A.gef('becher',x0),q=schon?null:A.gef('becher',-.21),g=q&&giesser(q,{wasser:3.6},{steh:[-.21,0],ziel:[x0-.030,.172],rest:{wasser:0},zeit:[.03,.11,.36,.50]}),st=new Strahl(.0048).stoff({wasser:1}),stab=stabMesh(.215,.0033,glas());A.dazu(st,stab);
  const un=menge(z,['eisen','schwefel','kies','sand']),salz=z.salz||0;A.orte={stay:[x0,.055,.056],move:[x0,.055,.056]};A.teile=[['Glasstab',[x0+.06,.205,0]],['Becherglas',[x0+.056,.05,.02]]];if(q)A.teile.push(['Wasser',[-.25,.05,.03]]);A.klang=[...(q?[['giessen',.11,.36]]:[]),['ruehren',.46,.90]];
  return A.fertig(p=>{const e=g?g(p):null,w=schon?z.wasser||0:3.6*lin(.115,.37,p),r=sanft(.44,.50,p)*(1-sanft(.88,.93,p)),lo=schon?0:sanft(.47,.86,p)*Math.min(1,w),ph=W.t*7.5,I={...z,wasser:w};if(schon&&!z.wasser)delete I.wasser;
   if(salz&&!schon){I.salz=salz*(1-lo);I.gel=(z.gel||0)+salz*lo}I.sw=un?(schon?.35+.5*r:.18*lin(.12,.3,p)*(1-lin(.36,.44,p))+.75*r)*(1-.75*lin(.90,1,p)):0;I.wirbel=Math.max(r,e?e.d*.5:0);I.schlieren=salz&&!schon?Math.max(r,e?e.d*.6:0)*(1-lin(.75,.88,p)):0;B.setze(I);
   if(e){const pe=B.pegel?B.hoehe(B.menge(I)):.01;st.setze(fallBahn(x0-.030,.170,.20,Math.max(.01,pe)),e.d)}else st.setze(null,0);
   const ein=weich(lin(.38,.45,p)),aus=weich(lin(.90,.98,p)),yb=.010+(1-ein)*.24,a=V(x0+Math.cos(ph)*.029*r-.034*aus,yb,Math.sin(ph)*.029*r),c=V(x0+.020+Math.cos(ph+.5)*.014*r+.055*aus,yb+.20-.022*aus,Math.sin(ph+.5)*.012*r);legStab(stab,a,c);stab.visible=p>.375});
 },
 // Absetzen lassen, dann vorsichtig am Glasstab entlang abgiessen
 dekantieren(z){
  const fl=menge(z,['wasser','oel']),fe=menge(z,FESTE),A=new Aufbau(9,[-.26,.22,0,.29],[.10,.36]),a=A.gef('becher',-.15),b=A.gef('becher',.13),rest=fl&&fe?{...z,...mal(nur(z,FLUESSIG),.10)}:mal(z,0),stab=stabMesh(.235,.0033,glas()),oel=z.oel&&z.wasser?1:0;legStab(stab,V(.166,.0085,0),V(.0755,.1475,0));A.dazu(stab);
  const kl=p=>fe?lin(0,.36,p):1,g=giesser(a,z,{steh:[-.15,0],ziel:[.052,.187],rest,zeit:[.39,.49,.86,.97],extra:p=>fl?{sw:fe?1-kl(p):0,klar:fe?kl(p):undefined,em:oel*(1-sanft(0,.3,p))}:{}}),st=new Strahl(.0042).stoff(z.oel&&!z.wasser?{oel:1}:{wasser:1});A.dazu(st);
  A.orte={stay:[-.15,.03,.056],move:[.13,.05,.056]};A.teile=[['Bodensatz',[-.205,.02,.02]],['Glasstab',[.045,.20,0]],['Becherglas',[.187,.08,0]]];A.klang=[['giessen',.49,.86]];
  return A.fertig(p=>{const e=g(p);b.setze({...mal(nur(z,FLUESSIG),lin(.50,.87,p)*(fe?.9:1)),...(fe||!fl?{}:{}),em:oel*.8*(1-lin(.86,1,p)),wirbel:e.d*.4});const y1=Math.max(.012,b.hoehe(b.menge(b.z)));st.setze((t,o)=>{const y=.186+(y1-.186)*t,x=y>.1475?.0535+(.0755-.0535)*(.186-y)/(.186-.1475):.0755+(.166-.0755)*(.1475-y)/(.1475-.0085);o.set(x+.0035,y+.002,0)},e.d*.85)});
 },
 // Trichter mit Filterpapier am Stativ
 filtrieren(z){
  const fl=menge(z,['wasser','oel']),A=new Aufbau(9,[-.25,.21,0,.47],[.10,.56]),{b,gl}=A,x=.07,y=.237;stativ(b,x+.115,-.075,.46);halter(b,x+.115,y+.052,-.075,x,.0415);gl.dreh([[.0045,-.100],[.0050,-.0995],[.0062,-.012],[.0085,-.002],[.0655,.088],[.0675,.0885],[.0670,.0905],[.0635,.0885]],V(x,y,0));
  const pap=new Bau();pap.dreh([[0,.0008],[.0585,.0842],[.0588,.0846],[.0578,.0838],[0,.0012]],V(x,y+.0016,0),[.40,.40,.385],.95,0);const P=pap.netz();P.material=papierM||=Object.assign(P.material.clone(),{side:T.DoubleSide});A.dazu(P);
  const T_=A.gef('trichter',x,y+.0024,{haufen:.02});T_.wand.visible=false;const B=A.gef('becher',x),q=A.gef('becher',-.18),fest=nur(z,FESTE),oel=z.oel&&z.wasser?1:0,g=giesser(q,z,{steh:[-.18,0],ziel:[x-.030,y+.115],rest:fl?mal(z,0):{},zeit:[.03,.14,.72,.86],extra:()=>fl?{sw:.9,wirbel:.5,em:oel}:{}}),st=new Strahl(.0040).stoff({...z,sw:.8,em:oel}),un=new Strahl(.0019).stoff(z.oel&&!z.wasser?{oel:1}:{wasser:1}),tr=new Tropfen(8,.0030);A.dazu(st,un,tr);
  A.orte={stay:[x,y+.075,.03],move:[x,.05,.056]};A.teile=[['Filterpapier',[x-.05,y+.082,.01]],['Trichter',[x+.045,y+.045,.02]],['Filtrat',[x+.056,.05,.01]]];A.klang=[['giessen',.14,.72],['tropfen',.18,.96]];
  return A.fertig(p=>{const e=g(p),ein=e.aus,aus=fl?Math.min(ein,lin(.17,.84,p)):0,drin=Math.max(0,ein-aus);T_.setze({...mal(fest,ein),...mal(nur(z,FLUESSIG),drin),sw:.45*Math.min(1,drin*9)*(1-lin(.72,.9,p)),nass:.85,em:oel,wirbel:.3});B.setze({...mal(nur(z,FLUESSIG),aus),em:oel*(1-lin(.84,1,p)),wirbel:fl&&p>.17&&p<.86?.25:0});
   st.setze(fallBahn(x-.030,y+.113,.12,y+.030+drin*.12+menge(fest,FESTE)*ein*.03),e.d);const y1=Math.max(.012,B.hoehe(B.menge(B.z))),y0=y-.101,L_=fl?Math.min(lin(.17,.20,p),1-lin(.78,.85,p)):0;un.setze(fallBahn(x,y0,0,y1),L_);tr.setze(i=>{if(!fl||p<.84||p>.985)return null;const Z=.62,t=((W.t/Z+i/8*0+i*.5)%1)*Z*(1+i*0);if(i>1)return null;const f=y0-4.905*Math.max(0,t-.28)**2;return f<y1?null:[x,f-.002,0,.0030*Math.min(1,t/.22)]})});
 },
 // Porzellanschale ueber dem Brenner
 eindampfen(z){
  const fl=menge(z,['wasser','oel']),A=new Aufbau(9,[-.17,.17,0,.36],[.12,.50]),{b}=A;dreifuss(b,0,.198,.070,.098);drahtplatte(A,0);const f=brenner(b,0),an=zuender(A,f,0);A.dazu(f);
  const S=A.gef('porzellan',0,.2036,{teiler:1.7}),neu=(z.gel||0),kr=new Kristalle(220,(r,i)=>{const R=Math.sqrt(r())*.052,a=r()*PI*2;return V(Math.sin(a)*R,yBei('porzellan',R)+.0012,Math.cos(a)*R)}),d=new Dampf(30);S.g.add(kr.m);A.dazu(d);A.orte={stay:[0,.24,.05],move:[.0,.35,0]};A.teile=[['Abdampfschale',[.08,.25,0]],['Brenner',[.014,.09,.01]],['Dreifuß',[-.085,.10,.03]]];A.klang=[['zuenden',.02,.05],['flamme',.03,.95],...(z.wasser?[['kochen',.16,.86]]:[])];
  return A.fertig(p=>{const st=sanft(.02,.07,p)*(1-sanft(.93,.96,p));an(st);const w=1-lin(.14,.86,p),ko=z.wasser?sanft(.10,.18,p)*(1-sanft(.80,.88,p)):0;S.setze({...nur(z,FESTE),wasser:(z.wasser||0)*w,oel:z.oel||0,gel:neu,sw:menge(z,['eisen','schwefel','sand'])?.75*ko:0,kocht:ko,wirbel:ko*.6,schlieren:ko*.3});kr.setze(neu?lin(.58,.90,p):0);d.setze(w_=>A.welt((w_[0]-.5)*.07,.235,(w_[3]-.5)*.07),ko*.95+(z.oel?.3*sanft(.8,.95,p):0),.30,1)});
 },
 // Destillationsapparatur mit Liebigkuehler
 destillieren(z){
  const fl=menge(z,['wasser','oel']),fe=menge(z,FESTE),geht=z.wasser&&!z.oel&&!fe,A=new Aufbau(11,[-.34,.33,0,.50],[.06,.24]),{b,gl}=A,x=-.225,Y=.2050,u=V(Math.cos(.36),-Math.sin(.36),0),J=V(x,Y+.236,0),auf=s=>J.clone().addScaledVector(u,s);
  dreifuss(b,x,.198,.070,.098);drahtplatte(A,x);const f=brenner(b,x),an=zuender(A,f,x);A.dazu(f);
  stativ(b,x-.085,-.095,.47);halter(b,x-.085,Y+.158,-.095,x,.0200,1);stativ(b,.075,-.10,.42);const H=auf(.30);halter(b,.075,H.y,-.10,H.x,.0190,1);
  const K=A.gef('kolben',x,Y,{teiler:1.15}),E=A.gef('erlen',.262,0,{teiler:1.05});
  // Aufsatz: Steigrohr mit Thermometer, Seitenarm, Innenrohr, Mantel, Vorstoss
  gl.dreh([[.0148,.158],[.0148,.186],[.0178,.192],[.0178,.262],[.0150,.270],[.0110,.274],[.0110,.290]],V(x,Y,0));gl.rohr([auf(.012),auf(.20),auf(.35),auf(.485)],.0062,.40,30);const v=auf(.468),Q=[v,v.clone().addScaledVector(u,.022),V(.2595,v.y-.024,0),V(.262,v.y-.050,0),V(.262,.128,0)];gl.rohr(Q,.0082,.35,36);
  const Mg=new Glasbau(),q=new T.Quaternion().setFromUnitVectors(V(0,1,0),u.clone().negate()),jm=new T.Matrix4().compose(auf(.425),q,V(1,1,1));Mg.add(dreh([[.0064,0],[.0120,.004],[.0170,.014],[.0170,.316],[.0120,.326],[.0064,.330]],36),undefined,jm);const mantel=Mg.netz(glas(1));mantel.renderOrder=27;A.dazu(mantel);
  // Schlauchanschluesse: Kuehlwasser unten hinein, oben hinaus
  const n1=auf(.408),n2=auf(.112);gl.stab(n1.clone().add(V(0,-.015,0)),n1.clone().add(V(0,-.034,0)),.0036,.4);gl.stab(n2.clone().add(V(0,.015,0)),n2.clone().add(V(0,.034,0)),.0036,.4);const o=(a,x_,y_,z_)=>a.clone().add(V(x_,y_,z_));
  b.rohr([o(n1,0,-.026,0),o(n1,0,-.055,-.004),o(n1,-.012,-.12,-.045),V(n1.x-.02,.045,-.13),V(n1.x-.015,.0070,-.22),V(n1.x-.01,.0070,-.40),V(n1.x-.01,-.03,-.470),V(n1.x-.01,-.16,-.480)],.0056,GUMMI,.55,0,50);b.rohr([o(n2,0,.026,0),o(n2,.004,.056,-.004),o(n2,.035,.050,-.055),V(n2.x+.055,.22,-.13),V(n2.x+.055,.030,-.19),V(n2.x+.05,.0070,-.27),V(n2.x+.05,.0070,-.42),V(n2.x+.05,-.04,-.470),V(n2.x+.05,-.16,-.480)],.0056,GUMMI,.55,0,56);
  b.dreh([[0,.282],[.0104,.282],[.0122,.300],[0,.300]],V(x,Y,0),KORK,.9,0);gl.stab(V(x,Y+.238,0),V(x,Y+.385,0),.0031,.5);b.stab(V(x,Y+.234,0),V(x,Y+.243,0),.0030,[.55,.02,.015],.2,0);const faden=new Bau();faden.stab(V(0,0,0),V(0,1,0),.0011,[.60,.015,.012],.4,0);const fm=faden.netz();fm.position.set(x,Y+.240,0);A.dazu(fm);
  const kr=new Kristalle(150,r=>{const R=Math.sqrt(r())*.036,a=r()*PI*2;return V(Math.sin(a)*R,yBei('kolben',R)+.0012,Math.cos(a)*R)}),d=new Dampf(30),tr=new Tropfen(22,.0034),ft=new Tropfen(4,.0036);K.g.add(kr.m);A.dazu(d,tr,ft);
  A.orte={stay:[x,Y+.055,.06],move:[.262,.04,.055]};A.teile=[['Rundkolben',[x-.055,Y+.065,.02]],['Thermometer',[x,Y+.375,0]],['Kühler',[auf(.25).x,auf(.25).y+.018,0]],['Vorlage',[.315,.05,.02]]];A.klang=[['zuenden',.02,.04],['flamme',.03,.95],...(fl?[['kochen',.12,geht?.90:.42]]:[]),...(geht?[['tropfen',.18,.94]]:[])];
  const bahn=V(0,0,0),bogen=new T.CatmullRomCurve3(Q),weg=s=>s<.468?bahn.copy(auf(s)):bogen.getPointAt(Math.min(1,(s-.468)/.152),bahn);
  return A.fertig(p=>{const st=sanft(.02,.06,p)*(1-(geht||!fl?sanft(.93,.96,p):sanft(.40,.44,p)));an(st);const ko=fl?sanft(.08,.16,p)*(1-(geht?sanft(.86,.92,p):sanft(.42,.52,p))):0,um=geht?lin(.13,.91,p):0,aus=geht?lin(.19,.94,p):0;
   K.setze({...z,wasser:(z.wasser||0)*(1-um),kocht:ko*(geht?1:1.6),wirbel:ko,sw:fe?.25+.6*ko:0,schlieren:ko*.25,em:z.oel&&z.wasser?.3+.6*ko:0});if(geht&&um>=1)K.fl.visible=false;kr.setze(z.gel?lin(.62,.93,p):0);E.setze({wasser:(z.wasser||0)*aus});if(!aus)E.setze({});
   const T0=.028+(geht?ko:ko*.8)*.082;fm.scale.y=Math.max(.012,T0);d.bahn((t,w)=>{const s=t*.62;return s<.18?A.welt(x+(w[2]-.5)*.05*(1-s*4.5),Y+.085+s*.92,(w[3]-.5)*.05*(1-s*4.5)):A.welt(...auf((s-.18)*.42).toArray())},ko*(geht||!fl?.9:.55),.030,.30);
   tr.setze((i)=>{if(!geht||p<.16||p>.955)return null;const t=((W.t*.16+i/22)%1),s=.10+t*.52,q=weg(s),u=klemm((s-.468)/.08,0,1);return[q.x+.0034*u,q.y-.0032*(1-u),(((i*7)%5)-2)*.0009,.0024+((i*13)%7)*.00022]});const y1=Math.max(.012,E.hoehe(E.menge(E.z)));ft.setze(i=>{if(!geht||p<.19||p>.955||i>1)return null;const Z=.55,t=((W.t/Z+i*.5)%1)*Z,y=.127-4.905*t*t;return y<y1?null:[.262,y,0]})});
 },
 // Scheidetrichter: die schwerere Fluessigkeit wird unten abgelassen
 scheiden(z){
  const fl=menge(z,['wasser','oel']),fe=menge(z,FESTE),zwei=z.oel&&z.wasser,A=new Aufbau(9,[-.19,.19,0,.51],[.10,.26]),{b,gl}=A,Y=.245;stativ(b,-.135,-.075,.50);halter(b,-.135,Y+.079,-.075,0,.0455);
  const S=A.gef('scheide',0,Y),B=A.gef('becher',0),g=S.g;gl.dreh([[.0062,-.012],[.0062,-.022],[.0095,-.024],[.0095,-.040],[.0062,-.042],[.0055,-.112],[.0045,-.112],[.0045,-.042]],V(0,Y,0));const h=new Bau();h.stab(V(0,0,-.017),V(0,0,.020),.0058,WEISS,.35,0);h.kiste(.050,.0085,.006,V(0,0,.0235),[.05,.16,.42],.4,0);const hahn=h.netz();hahn.position.set(0,Y-.032,0);A.dazu(hahn);
  const st=new Strahl(.0030).stoff(z.wasser?{wasser:1}:{oel:1}),tr=new Tropfen(4,.0030);A.dazu(st,tr);A.orte={stay:[0,Y+.13,.063],move:[0,.05,.056]};A.teile=[['Scheidetrichter',[.062,Y+.15,0]],['Hahn',[.028,Y-.032,.02]],['Becherglas',[.056,.06,.01]]];A.klang=[['drehen',.42,.50],...(fl&&!(zwei&&fe)?[['giessen',.50,zwei?.90:.94]]:[])];
  const unten=zwei?nur(z,['wasser','gel']):nur(z,[...FLUESSIG,...FESTE]),oben=zwei?{oel:z.oel}:{},zu=(zwei&&fe)||!fl;
  return A.fertig(p=>{hahn.rotation.z=PI/2*(sanft(.42,.49,p)-(zwei&&!fe?sanft(.92,.97,p):0));const aus=zu?0:lin(.49,zwei?.91:.95,p),em=zwei?1-sanft(.02,.36,p):0,sw=fe?.9*(1-.5*sanft(0,.4,p)):0;S.setze({...z,...mal(unten,1-aus),...oben,em,sw,wirbel:em*.8+(aus>0&&aus<1?.15:0)});if(!zwei&&aus>=1){S.fl.visible=S.ko.visible=false;if(S.ki)S.ki.count=0}B.setze({...mal(unten,aus),sw:.7*sw,wirbel:aus>0&&aus<1?.4:0});if(!aus)B.setze({});
   const y1=Math.max(.012,B.hoehe(B.menge(B.z)));st.setze(fallBahn(0,Y-.112,0,y1),zu?0:Math.min(lin(.485,.505,p),1-lin(zwei?.89:.93,zwei?.92:.955,p)));tr.setze(i=>{if(!(zwei&&fe)||p<.48||i>0)return null;const Z=1.3,t=(W.t%Z),y=Y-.112-4.905*Math.max(0,t-.7)**2;return y<y1||p>.9?null:[0,y-.002,0,.003*Math.min(1,t/.6)]})});
 },
};
// Gefaesse nebeneinander auf dem Tisch, solange noch kein Verfahren gewaehlt ist
export function reihe(ves){
 const n=ves.length,ab=n>3?.185:.21,A=new Aufbau(1,[-(n-1)/2*ab-.12,(n-1)/2*ab+.12,-.03,.17],[.10,.44]);A.gef_=ves.map((v,i)=>{const z=zustand(v),fl=(z.wasser||z.oel),q=A.gef(fl?'becher':'schale',(i-(n-1)/2)*ab);q.g.userData.nr=i;return{q,z,fl}});
 if(!ringM){ringM=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending});ringM.colorNode=vec4(L.streu.mul(vec4(1.5,1.05,.35,1).rgb).add(vec4(.55,.36,.08,0).rgb),1)}const ring=new T.Mesh(new T.RingGeometry(.92,1.0,64).rotateX(-PI/2),ringM);ring.position.y=.0018;ring.renderOrder=23;ring.visible=n>1;A.dazu(ring);A.ring=ring;A.wahl=0;let da=false;
 return A.fertig(()=>{for(const {q,z,fl} of A.gef_){const m=menge(z,['eisen','schwefel','sand']),em=z.oel&&z.wasser?.16:0;q.setze({...z,sw:fl&&m?.42:0,em,wirbel:fl&&m?.35:0})}const w=A.gef_[Math.min(A.wahl,n-1)];ring.position.x+=(w.q.g.position.x-ring.position.x)*(da?1-Math.exp(-W.dt*14):1);da=true;const s=(w.fl?.062:.095)*(1+.03*Math.sin(W.t*3.2));ring.scale.setScalar(s)});
}
export const aufbau=(verf,v)=>GERAETE[verf](zustand(v));
// Kamera so stellen, dass der Rahmen [x0,x1,y0,y1] genau in den freien Bildteil passt. frei = [links,rechts,oben,unten] als Anteil des Bildes (0…1)
export function einrahmen([x0,x1,y0,y1],[gier,nick],fov,aspekt,frei=[0,1,0,1]){
 const z=V((x0+x1)/2,(y0+y1)/2,0),t=Math.tan(fov*PI/360),fb=(frei[1]-frei[0]),fh=(frei[3]-frei[2]),d=Math.max((x1-x0)/2/(t*aspekt*fb),(y1-y0)/2/(t*fh)*1.02)+.10,p=V(Math.sin(gier)*Math.cos(nick),Math.sin(nick),Math.cos(gier)*Math.cos(nick)).multiplyScalar(d).add(z);
 // Mitte des freien Bildteils: Blick seitlich und in der Hoehe verdrehen
 const mx=(frei[0]+frei[1])-1,my=1-(frei[2]+frei[3]);return{p,z,d,dreh:[Math.atan(mx*t*aspekt),-Math.atan(my*t)]};
}

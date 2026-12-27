// Stadt: ein Material fuer alle Bauteile (24 Oberflaechen aus dem Texturstapel), Fensterglas mit Zimmern dahinter, Feuer, Brunnenwasser, blankes und gluehendes Metall, glitzerndes Erz, Laternen
import * as T from 'three/webgpu';
import {Fn,If,vec2,vec3,vec4,float,int,attribute,varying,uv,mix,max,min,dot,sign,smoothstep,clamp,normalize,dFdx,dFdy,cameraViewMatrix,cameraPosition,positionWorld,normalWorldGeometry,struct,abs,floor,fract,sin,pow,reflect,exp,step,select,hash,positionLocal,cameraProjectionMatrix,length} from 'three/tsl';
import {W,U,lade,schein} from './welt.js';
import {S,nPack,NAMEN} from './schichten.js';
import {netzLaden,netzSetzen,zerlegen,weitDazu} from './netze.js';
import {himmelFarbe,himmelGrob} from './himmel.js';
import {schattenDazu} from './scan.js';
import {LAMPE,lampLicht,lampenAn,schalenLicht} from './gelaende.js';
const Erg=struct({c:'vec3',r:'float',n:'vec3',e:'vec3',ao:'float'},'Stadt'),L=n=>NAMEN.indexOf(n);
export const stadt={wechsel:{}};   // wechsel[kapitel]={vor:[…],nach:[…]}: Dinge, die sich nach einem Kapitel (k1 bis k5) aendern
export function wechselDazu(n,...l){const t=/^(vor|nach)_(k\d)s?$/.exec(n);if(t)((stadt.wechsel[t[2]]??={vor:[],nach:[]})[t[1]]).push(...l)}
export function wechselSetzen(id,fertig){const w=stadt.wechsel[id];if(w){for(const m of w.vor)m.visible=!fertig;for(const m of w.nach)m.visible=fertig}}
// Zimmer hinter der Scheibe: Strahl gegen eine Kiste, einfache Waende, warmes Licht von oben
const zimmer=Fn(([q,vt,z,an])=>{ // q = Ort auf der Fassade (m), vt = Blick im Fensterraum (x rechts, y hoch, z hinein)
 const g=vec3(2.3,2.45,2.6),p=vec3(fract(q.x.div(g.x)).mul(g.x),fract(q.y.div(g.y)).mul(g.y),0).toVar(),d=vt.toVar();
 const tx=select(d.x.greaterThan(0),g.x.sub(p.x),p.x.negate()).div(d.x),ty=select(d.y.greaterThan(0),g.y.sub(p.y),p.y.negate()).div(d.y),tz=g.z.div(d.z.max(.05)),t=min(abs(tx),min(abs(ty),tz)).toVar(),h=p.add(d.mul(t)).toVar();
 const wand=select(tz.lessThanEqual(t.add(.001)),vec3(.62,.46,.30),select(abs(ty).lessThanEqual(t.add(.001)),select(d.y.greaterThan(0),vec3(.42,.32,.22),vec3(.22,.13,.07)),vec3(.50,.38,.26))).toVar();
 // Regal / Bilder an der Rueckwand
 const r=step(.62,hash(floor(h.xy.mul(vec2(2.6,1.9))).dot(vec2(17,91)).add(z.mul(977)))).mul(step(tz,t.add(.001)));wand.mulAssign(mix(1,.45,r));
 const l=vec3(g.x.mul(.5),g.y.mul(.72),g.z.mul(.55)).sub(h),E=float(1).div(dot(l,l).add(.35));
 return wand.mul(U.himmel.mul(vec3(.17,.27,.52)).mul(exp(h.z.mul(-.55))).add(E.mul(an).add(.012)));   // am Tag faellt Himmelslicht durch das Fenster hinein
});
// Glut im Schnittmodell des Hochofens: h = Hoehe ueber dem Sockel in m, seite = 0 vorn bis 1 an den Raendern der Oeffnung. Am heissesten vor den Duesen, zum Schacht hin wird es dunkel
export const ofenGlut=(h,seite)=>{const q=smoothstep(1.66,1.02,h).mul(.40).add(smoothstep(1.08,.64,h).mul(.46)).add(exp(h.sub(.585).div(.085).pow(2).negate()).mul(seite.pow(3)).mul(.30)).mul(U.ofen).toVar();
 return mix(vec3(.55,.018,.002),mix(vec3(2.3,.50,.045),vec3(4.4,2.3,.80),smoothstep(.62,1.05,q)),smoothstep(.14,.62,q)).mul(smoothstep(.03,.40,q)).mul(U.fensterHell.mul(1.35).add(.08))};
function material(){
 const m=new T.MeshStandardNodeMaterial({metalness:0}),P=positionWorld,ton=attribute('ton','vec4'),inf=attribute('info','vec4');
 const vT=varying(ton,'vTon'),vI=varying(inf,'vInfo');
 const e=Fn(()=>{
  const q=uv().toVar(),i=vI.x.mul(255).add(.5).floor().toInt().toVar(),art=vI.y.mul(255).add(.5).floor().toInt().toVar(),s=float(1).div(S.meter.element(i)).toVar(),dx=dFdx(q).toVar(),dy=dFdy(q).toVar(),px=dFdx(P).toVar(),py=dFdy(P).toVar();
  const u=q.mul(s),gx=dx.mul(s),gy=dy.mul(s),A=S.a.sample(u).depth(i).grad(gx,gy).toVar(),nn=nPack(S.n.sample(u).depth(i).grad(gx,gy),1.25).toVar();
  const N=normalize(normalWorldGeometry).toVar(),det=dx.x.mul(dy.y).sub(dx.y.mul(dy.x)).toVar(),sg=sign(det).toVar();
  const t0=px.mul(dy.y).sub(py.mul(dx.y)).mul(sg).add(vec3(1e-7,0,0)).toVar(),T_=normalize(t0.sub(N.mul(dot(N,t0)))).toVar(),b0=py.mul(dx.x).sub(px.mul(dy.x)).mul(sg).add(vec3(0,1e-7,0)).toVar(),B=normalize(b0.sub(N.mul(dot(N,b0)))).toVar(); // B zeigt im Bild nach unten
  const n=normalize(T_.mul(nn.x).sub(B.mul(nn.y)).add(N.mul(nn.z))).toVar(),c=A.rgb.mul(vT.rgb).mul(2).toVar(),r=A.a.toVar(),em=vec3(0).toVar(),ao=vT.a.toVar(),V=normalize(P.sub(cameraPosition)).toVar();
  // Alterung: grosse Flecken, Schmutz in Ecken, Moos auf Daechern, Algen und Naesse am Wasser
  const qf=vec2(P.x.add(P.z).mul(.71),P.y.add(P.x.sub(P.z).mul(.35))),g=S.r.sample(qf.mul(1/37)).toVar(),f=S.r.sample(qf.mul(1/9)).toVar(),holz=i.greaterThanEqual(L('balken')).and(i.lessThanEqual(L('planken_grau')));
  If(art.greaterThanEqual(15),()=>{ // gestrichener Stahl: glatter Lack in der Farbe des Bauteils, in alten Flecken kommt der Rost der Blechaufnahme durch (16: frisch lackiert, ohne Rost)
   const rau=k=>S.r.sample(q.mul(k)).grad(dx.mul(k),dy.mul(k)).toVar(),al=rau(.11),fe=rau(.47),bl=S.a.sample(u).depth(i).grad(gx.mul(.5),gy.mul(.5)),bunt=clamp(bl.r.sub(bl.b).div(bl.r.add(.04)),0,1);   // bunt: wo die Blechaufnahme rostig ist (feinere Bildstufe, sonst sieht man die Bloecke der Bildkompression)
   const ro=smoothstep(.66,.80,al.r.mul(.52).add(fe.r.mul(.16)).add(fe.b.mul(.32)).add(bunt.sub(.5).mul(.42))).mul(step(art.toFloat(),15.5)).toVar();
   c.assign(mix(vT.rgb.mul(.73).mul(mix(.86,1.08,al.g)),mix(vec3(.24,.088,.036),vec3(.095,.042,.026),al.a),ro));r.assign(mix(r.mul(.25).add(.34),.88,ro));n.assign(normalize(mix(N,n,ro.mul(.75).add(.14))))});
  c.assign(mix(c,vec3(.250,.165,.112).mul(mix(.75,1.15,f.r)),i.equal(L('rost')).and(art.equal(0)).and(vT.r.lessThan(vT.b)).select(float(.40),float(0))));   // roetlicher Huettenstaub auf dem Rostblech von Ofen und Winderhitzern (kuehl getoent, r<b): sonst wirkt es scheckig
  c.mulAssign(mix(.80,1.20,g.r.mul(.6).add(f.g.mul(.4))));const ecke=smoothstep(.62,.18,ao.add(f.b.sub(.5).mul(.25)));c.mulAssign(mix(vec3(1),vec3(.60,.52,.42),ecke.mul(.75)));
  const dachS=step(L('schiefer')-.5,i.toFloat()).mul(step(i.toFloat(),L('schindel')+.5)),moos=dachS.mul(smoothstep(.52,.74,g.g.mul(.6).add(f.r.mul(.4)))).mul(smoothstep(.2,.6,N.y));c.assign(mix(c,c.mul(vec3(.62,.80,.36)).add(vec3(.006,.012,.002)),moos.mul(.7)));
  const nassO=U.nass.mul(smoothstep(.55,.95,N.y)).mul(smoothstep(.35,.75,g.b.mul(.5).add(f.a.mul(.5)))).mul(float(1).sub(dachS.mul(.6)));const na=nassO.toVar();c.mulAssign(mix(1,.58,na));r.assign(mix(r,r.mul(.30),na));
  const la=lampenAn(P).toVar();em.addAssign(c.mul(lampLicht(vI.z,c)).mul(LAMPE).mul(la));
  // Unter Daechern, Balkonen und Bruecken: Licht, das der helle Boden zurueckwirft (sonst sind Unterseiten pechschwarz)
  em.addAssign(c.mul(vec3(.36,.29,.23)).mul(U.sonneFarbe.mul(U.sonne.y.max(0)).mul(.32).add(himmelGrob(vec3(0,1,0)).mul(U.umgebung))).mul(smoothstep(.35,-.7,N.y)).mul(smoothstep(.02,.40,ao)).mul(.55));
  schalenLicht(em,c,n,P,ao);   // Schein des fluessigen Eisens beim Abstich
  If(art.greaterThan(0),()=>{
   If(art.equal(1).or(art.equal(9)),()=>{ // Glas: leicht wellig, Spiegelung des Himmels, Zimmer dahinter
    const w=S.r.sample(q.mul(.9)).level(3).rg.sub(.5).mul(smoothstep(.03,.006,max(length(dx),length(dy))).mul(.05)).add(S.r.sample(q.mul(.21).add(vT.gb)).level(4).ba.sub(.5).mul(.035));n.assign(normalize(N.add(T_.mul(w.x)).add(B.mul(w.y))));
    const z=vT.r.toVar(),an=select(art.equal(1),select(z.greaterThan(.975),select(P.x.lessThan(0),U.k2,float(1)).mul(U.fenster.mul(.8).add(.2)),smoothstep(.0,.03,U.fenster.mul(.62).sub(z))),float(0)).toVar(),vt=vec3(dot(V,T_),dot(V,B).negate(),dot(V,N).negate()),R=reflect(V,n).toVar(),F=float(.045).add(pow(float(1).sub(clamp(dot(V,n).negate(),0,1)),5).mul(.955));
    const gard=smoothstep(.0,.25,abs(fract(q.x.mul(5.3).add(sin(q.y.mul(1.7)).mul(.12))).sub(.5))).mul(.35).add(.65),vor=step(.45,vT.g);
    const innen=mix(zimmer(vec2(q.x,q.y.negate()),vt,z,an.mul(6.5).mul(U.fensterHell)),vec3(.78,.60,.40).mul(gard).mul(U.himmel.mul(vec3(.10,.16,.31)).add(an.mul(1.6).mul(U.fensterHell).add(.05))),vor.mul(.55)).mul(vec3(1.35,.86,.44));
    const him=mix(vec3(.10,.085,.07).mul(U.sonneFarbe.g.mul(.22).add(.02)),himmelFarbe(normalize(vec3(R.x,max(R.y,.004),R.z))),smoothstep(-.03,.05,R.y)).mul(mix(.35,1,smoothstep(.12,.55,ao)));
    em.assign(innen.mul(float(1).sub(F)).add(him.mul(F)));em.addAssign(vec3(.92,1,1.22).mul(step(.975,z)).mul(step(10,P.x)).mul(U.laborblitz).mul(gard).mul(7));c.assign(vec3(.01));r.assign(.09);ao.assign(0)});
   If(art.equal(2),()=>{em.assign(vec3(1.0,.60,.26).mul(la.mul(la).mul(11).mul(U.fensterHell.mul(.8).add(.2)).add(.06)));c.assign(vec3(.3,.28,.24));r.assign(.3)});
   If(art.equal(4),()=>{ // Brunnenwasser: flach und klar ueber Stein
    const t=U.zeit,w=S.n.sample(P.xz.mul(.33).add(vec2(t.mul(.018),t.mul(.011)))).depth(int(L('putz_alt'))),k1=S.r.sample(P.xz.mul(.42).add(vec2(t.mul(.022),t.mul(.013)))).rg.sub(.5),k2=S.r.sample(P.xz.mul(1.31).sub(vec2(t.mul(.041),t.mul(-.017)))).ba.sub(.5),wn=k1.mul(.055).add(k2.mul(.028)).toVar();
    n.assign(normalize(vec3(wn.x,1,wn.y)));const R=reflect(V,n).toVar();R.y.assign(max(R.y,.01));const co=clamp(dot(V,n).negate(),.02,1),F=float(.05).add(pow(float(1).sub(co),3.2).mul(.95)).toVar();   // staerker spiegelnd als echtes Wasser: Himmel in flachen Becken
    const gr=P.xz.add(V.xz.div(max(V.y.negate(),.18)).mul(.16)).add(wn.mul(.5)),bo=S.a.sample(gr.mul(1/2.6)).depth(int(L('quader'))).rgb,weg=float(.22).div(float(1).sub(float(1).sub(co.mul(co)).mul(.565)).sqrt()),li=U.sonneFarbe.mul(U.sonne.y.max(0)).mul(.32).add(himmelGrob(vec3(0,1,0)).mul(U.umgebung)).mul(ao);
    const sig=float(1).sub(clamp(vT.rgb.mul(2),0,1)).mul(9),dl=exp(sig.mul(weg).negate()).toVar(),kaust=pow(smoothstep(.35,.8,k1.x.add(k2.x).add(.5)),2).mul(.35).add(.9);
    em.assign(bo.mul(dl).mul(kaust).add(vT.rgb.mul(.35).mul(float(1).sub(dl))).mul(li).mul(float(1).sub(F)).add(himmelFarbe(normalize(R)).mul(F)));c.assign(vec3(0));r.assign(.08);ao.assign(0)});
   If(art.equal(5),()=>{c.assign(vT.rgb.mul(1.3));em.assign(vT.rgb.mul(2).mul(U.fensterHell.mul(U.lampen).mul(1.5).add(.10)).mul(mix(.45,1.1,abs(dot(V,N)))));r.assign(.45)}); // Leuchtfarbe: Schilder, Lampions (zum Rand hin dunkler, dann wirken sie rund)
   If(art.equal(11),()=>{const t=U.zeit,k=S.r.sample(P.xz.mul(.9).add(P.y.mul(.7)).add(t.mul(.03))).r.sub(.5).mul(.5).add(sin(t.mul(5.1).add(P.x.mul(3))).mul(.05)).add(1);c.assign(vT.rgb.mul(.10));em.assign(vT.rgb.mul(vT.rgb).mul(5.2).mul(k).mul(U.fensterHell));r.assign(.6)});   // gluehendes Eisen: leuchtet auch am Tag
   If(art.equal(12),()=>{ // Erz: einzelne Koerner blitzen auf, wenn man sich bewegt
    const z=P.mul(44).toVar(),zc=floor(z).toIVec3().toVar(),h=k=>hash(zc.x.add(zc.y.mul(57)).add(zc.z.mul(1013)).add(k*77777)),h1=h(0).toVar(),korn=smoothstep(.27,.05,length(fract(z).sub(vec3(h(1),h(2),h(3)).mul(.4).add(.3)))),bl=pow(abs(sin(h1.mul(911).add(dot(V,vec3(23,17,29)).mul(1.7)))),8).mul(step(.70,h1)).mul(korn).mul(1.8),nah=smoothstep(16,4,length(P.sub(cameraPosition)));
    em.addAssign(vec3(1,.88,.78).mul(bl).mul(nah).mul(U.sonneFarbe.mul(.05).add(himmelGrob(vec3(0,1,0)).mul(.9)).add(LAMPE.mul(lampLicht(vI.z,vec3(.6))).mul(U.lampen))).mul(ao.mul(.7).add(.3)))});
   If(art.equal(14),()=>{ // Schnittmodell innen: Schuettung und Duesen gluehen, die Schamotte (Schicht quader) wirft den Schein nur zurueck
    const mo=stadt.info.modell||[0,0,0],h=P.y.sub(mo[1]).toVar(),xz=P.xz.sub(vec2(mo[0],mo[2])),stein=i.equal(L('quader'));em.addAssign(ofenGlut(h,abs(xz.y).div(length(xz).add(.01))).mul(c.mul(3).add(.10)).mul(stein.select(float(.16),float(1))).add(c.mul(vec3(1.7,.55,.13)).mul(exp(h.sub(.56).div(.34).pow(2).negate())).mul(U.ofen).mul(U.fensterHell.mul(1.35).add(.08)).mul(stein.select(float(.8),float(0)))))});
   If(art.equal(6).or(art.equal(7)).or(art.equal(13)),()=>{ // Autolack und Glasur (6), blankes Metall (7) und Goldader (13): spiegeln den Himmel
    const me=art.equal(6).select(float(0),float(1)).toVar(),w=S.r.sample(P.xz.add(P.y).mul(.31)).level(3).rg.sub(.5).mul(mix(.05,.10,me));n.assign(normalize(N.add(vec3(w.x,0,w.y))));const R=reflect(V,n).toVar(),co=clamp(dot(V,n).negate(),0,1),F=mix(float(.04).add(pow(float(1).sub(co),5).mul(.80)),float(1),me).toVar(),g0=vT.rgb.mul(2).toVar();
    const bo=vec3(.10,.085,.07).mul(U.sonneFarbe.g.mul(.22).add(.02)),him=mix(bo,himmelFarbe(normalize(vec3(R.x,max(R.y,.004),R.z))).min(6),smoothstep(-.12,.10,R.y)).mul(mix(.22,1,smoothstep(.15,.65,ao))).toVar(),so=pow(max(dot(R,U.sonne),0),mix(260,60,me)).mul(U.sonneFarbe).mul(mix(.35,.16,me)).mul(smoothstep(.3,.8,ao)),fl=mix(.90,1.06,g.r.mul(.5).add(f.g.mul(.5)));
    const staub=smoothstep(.1,.9,N.y).mul(f.b).mul(.22).add(smoothstep(.8,.0,ao).mul(.25)).mul(float(1).sub(me.mul(.6)));c.assign(mix(g0.mul(fl),vec3(.30,.26,.21),staub).mul(mix(1,.10,me)));em.assign(c.mul(lampLicht(vI.z,c)).mul(LAMPE).mul(la).add(him.add(so).mul(F).mul(mix(vec3(1),g0,me)).mul(float(1).sub(staub.mul(.7)))));em.addAssign(g0.mul(me).mul(lampLicht(vI.z,g0)).mul(LAMPE).mul(U.lampen).mul(.35));If(art.equal(13),()=>{em.addAssign(g0.mul(vec3(1.9,1.1,.35)).mul(sin(U.zeit.mul(1.3).add(P.x.add(P.y).mul(1.7))).mul(.22).add(.85)).mul(U.gold).mul(U.fensterHell))});r.assign(mix(.32,.42,me))});   // die Goldader leuchtet nach dem Finale von innen
  });
  return Erg(max(c,0),clamp(r,.05,1),n,em,ao);
 })().toVar();
 m.colorNode=e.get('c');m.roughnessNode=e.get('r');m.normalNode=normalize(cameraViewMatrix.mul(vec4(e.get('n'),0)).xyz);m.emissiveNode=e.get('e');m.aoNode=e.get('ao');return m;
}
export async function stadtBau(szene){
 const [N,inf]=await Promise.all([netzLaden('stadt.netz',3),lade('stadt.json','json')]);stadt.info=inf;zerlegen(N,'klein','laternen');const m=stadt.mat=material();
 const mesh=n=>{const x=netzSetzen(new T.Mesh(N[n],m));x.name='Stadt '+n;x.castShadow=x.receiveShadow=true;return x},LOSE=['seilscheibe','trommel','uhr_gross','uhr_klein','glocke','wetterhahn','lok','wagen','wagen_leer','hammer','muehlrad','kranarm','magnet','last','kuebel','truhe_unten','truhe_deckel','brunnenwasser'],fern=[];stadt.mesh=mesh;
 for(const n in N)if(!LOSE.includes(n)){const x=weitDazu(mesh(n));x.matrixAutoUpdate=false;szene.add(x);wechselDazu(n,x,...schattenDazu(x,n));if(/^klein/.test(n))fern.push(x)}
 // Bewegliche Teile (betrieb.js): im Ursprung gebaut, hier an ihren Platz gesetzt
 stadt.lose=(n,p=[0,0,0])=>{const g=new T.Group(),x=mesh(n);g.add(x);schattenDazu(x,n);g.position.set(...p);szene.add(g);return g};
 // Kleinkram weit weg ist nur ein paar Bildpunkte gross: weglassen
 let nr=0;const mi=new T.Vector3();W.takt.push(()=>{const x=fern[nr++%fern.length],b=x?.geometry.boundingSphere;if(b)x.visible=W.kamera.position.distanceTo(mi.copy(b.center).multiplyScalar(x.scale.x).add(x.position))-b.radius*x.scale.x<U.weit.value});
 const bw=stadt.lose('brunnenwasser',inf.brunnen);bw.position.y+=.88;
 // Lichtschein um die Laternen
 const L_=inf.lampen,p=[],e=[],ix=[];L_.forEach((l,i)=>{for(const [a,b] of [[-1,-1],[1,-1],[1,1],[-1,1]]){p.push(l[0],l[1],l[2]);e.push(a,b,l[3],i)}const o=i*4;ix.push(o,o+1,o+2,o,o+2,o+3)});
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('ecke',new T.Float32BufferAttribute(e,4));g.setIndex(ix);
 const lm=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending}),ec=attribute('ecke','vec4'),vE=varying(ec,'vEcke'),vS=varying(lampenAn(positionLocal),'vAn');
 lm.vertexNode=Fn(()=>{const c=cameraViewMatrix.mul(vec4(positionLocal,1)).toVar(),d=c.z.negate();c.xy.addAssign(ec.xy.mul(ec.z).mul(float(1.15).add(d.mul(.012))));c.z.addAssign(.35);return cameraProjectionMatrix.mul(c)})();
 lm.colorNode=Fn(()=>{const d=length(vE.xy),a=pow(max(float(1).sub(d),0),2.6).mul(.42).add(pow(max(float(1).sub(d.mul(2.6)),0),3).mul(1.1));return schein(vec3(1,.56,.22).mul(a).mul(vS).mul(1.5))})();lm.ohneBewegung=true;
 const lx=new T.Mesh(g,lm);lx.frustumCulled=false;lx.renderOrder=30;lx.name='Laternenschein';szene.add(lx);
}

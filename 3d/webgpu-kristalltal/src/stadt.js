// Stadt: ein Material fuer alle Bauteile (26 Oberflaechen aus dem Texturstapel), Fensterglas mit Zimmern dahinter, Schnee und Eis, leuchtendes Steinsalz, Sole, Reisig, blankes Metall, Laternen. Im Salzberg gibt es keinen Himmel: dort leuchten nur die Grubenlampen
import * as T from 'three/webgpu';
import {Fn,If,vec2,vec3,vec4,float,int,attribute,varying,uv,mix,max,min,dot,sign,smoothstep,clamp,normalize,dFdx,dFdy,cameraViewMatrix,cameraPosition,positionWorld,normalWorldGeometry,struct,abs,floor,fract,sin,pow,reflect,exp,step,select,hash,positionLocal,cameraProjectionMatrix,length} from 'three/tsl';
import {W,U,sonneAuf,lade,schein} from './welt.js';
import {S,nPack,NAMEN} from './schichten.js';
import {netzLaden,netzSetzen,zerlegen,weitDazu} from './netze.js';
import {himmelFarbe,himmelGrob} from './himmel.js';
import {schattenDazu} from './scan.js';
import {LAMPE,lampLicht,lampenAn,schalenLicht,glitzern} from './gelaende.js';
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
 return wand.mul(U.himmel.mul(vec3(.20,.27,.44)).mul(exp(h.z.mul(-.55))).add(E.mul(an).add(.012)));   // am Tag faellt Himmelslicht durch das Fenster hinein
});
const SCHNEE=vec3(.755,.780,.825);
function material(){
 const m=new T.MeshStandardNodeMaterial({metalness:0}),P=positionWorld,ton=attribute('ton','vec4'),inf=attribute('info','vec4');
 const vT=varying(ton,'vTon'),vI=varying(inf,'vInfo');   // vI: Schicht, Art, Wurzel des Lampenlichts, trocken (1 = drinnen oder warm: kein Schnee)
 const e=Fn(()=>{
  const q=uv().toVar(),i=vI.x.mul(255).add(.5).floor().toInt().toVar(),art=vI.y.mul(255).add(.5).floor().toInt().toVar(),s=float(1).div(S.meter.element(i)).toVar(),dx=dFdx(q).toVar(),dy=dFdy(q).toVar(),px=dFdx(P).toVar(),py=dFdy(P).toVar();
  const u=q.mul(s),gx=dx.mul(s),gy=dy.mul(s),A=S.a.sample(u).depth(i).grad(gx,gy).toVar(),nn=nPack(S.n.sample(u).depth(i).grad(gx,gy),1.25).toVar();
  const N=normalize(normalWorldGeometry).toVar(),det=dx.x.mul(dy.y).sub(dx.y.mul(dy.x)).toVar(),sg=sign(det).toVar();
  const t0=px.mul(dy.y).sub(py.mul(dx.y)).mul(sg).add(vec3(1e-7,0,0)).toVar(),T_=normalize(t0.sub(N.mul(dot(N,t0)))).toVar(),b0=py.mul(dx.x).sub(px.mul(dy.x)).mul(sg).add(vec3(0,1e-7,0)).toVar(),B=normalize(b0.sub(N.mul(dot(N,b0)))).toVar(); // B zeigt im Bild nach unten
  const n=normalize(T_.mul(nn.x).sub(B.mul(nn.y)).add(N.mul(nn.z))).toVar(),c=A.rgb.mul(vT.rgb).mul(2).toVar(),r=A.a.toVar(),em=vec3(0).toVar(),ao=vT.a.toVar(),D=P.sub(cameraPosition).toVar(),weit=length(D).toVar(),V=D.div(weit).toVar();
  const innen=P.z.lessThan(-59.3).and(P.x.lessThan(36)).toVar(),drau=select(innen,float(0),float(1)).toVar(),sonne=U.sonneFarbe.mul(sonneAuf(P)).mul(drau).toVar();
  // Alterung: grosse Flecken, Schmutz in Ecken. Schnee bleibt sauber, in den Mulden wird er blau
  const qf=vec2(P.x.add(P.z).mul(.71),P.y.add(P.x.sub(P.z).mul(.35))),g=S.r.sample(qf.mul(1/37)).toVar(),f=S.r.sample(qf.mul(1/9)).toVar(),istS=i.equal(L('schnee')).and(art.equal(0)).select(float(1),float(0)).toVar();
  If(art.greaterThanEqual(15),()=>{ // gestrichener Stahl: glatter Lack in der Farbe des Bauteils, in alten Flecken kommt der Rost der Blechaufnahme durch (16: frisch lackiert, ohne Rost)
   const rau=k=>S.r.sample(q.mul(k)).grad(dx.mul(k),dy.mul(k)).toVar(),al=rau(.11),fe=rau(.47),bl=S.a.sample(u).depth(i).grad(gx.mul(.5),gy.mul(.5)),bunt=clamp(bl.r.sub(bl.b).div(bl.r.add(.04)),0,1);   // bunt: wo die Blechaufnahme rostig ist (feinere Bildstufe, sonst sieht man die Bloecke der Bildkompression)
   const ro=smoothstep(.66,.80,al.r.mul(.52).add(fe.r.mul(.16)).add(fe.b.mul(.32)).add(bunt.sub(.5).mul(.42))).mul(step(art.toFloat(),15.5)).toVar();
   c.assign(mix(vT.rgb.mul(.73).mul(mix(.86,1.08,al.g)),mix(vec3(.24,.088,.036),vec3(.095,.042,.026),al.a),ro));r.assign(mix(r.mul(.25).add(.34),.88,ro));n.assign(normalize(mix(N,n,ro.mul(.75).add(.14))))});
  c.mulAssign(mix(mix(.82,1.18,g.r.mul(.6).add(f.g.mul(.4))),mix(.96,1.04,f.g),istS));const ecke=smoothstep(.62,.18,ao.add(f.b.sub(.5).mul(.25)));c.mulAssign(mix(vec3(1),vec3(.62,.55,.47),ecke.mul(istS.oneMinus()).mul(.70)));
  // Schichten im Salzberg: weisses, rosa und rotes Steinsalz in Baendern
  If(innen.and(i.equal(L('salzfels'))),()=>{const y=P.y.add(P.x.mul(.05)).add(f.r.sub(.5).mul(2.1)).add(g.r.sub(.5).mul(3)).toVar(),b1=S.r.sample(vec2(.37,y.div(7.1))).level(0).toVar(),b2=S.r.sample(vec2(.71,y.div(2.3))).level(0).r;c.assign(mix(vec3(dot(c,vec3(.3,.6,.1))),c,.45).mul(mix(mix(vec3(1.34,1.27,1.25),vec3(1.30,.99,.90),smoothstep(.38,.58,b1.r)),vec3(1.12,.66,.56),smoothstep(.55,.70,b1.g).mul(.8))).mul(b2.sub(.5).mul(.5).add(1)))});
  // Schnee liegt auf allem, was waagerecht unter freiem Himmel steht; Schneeflaechen glitzern
  const weiss=smoothstep(.62,.86,n.y.mul(.30).add(N.y.mul(.70)).add(f.b.sub(.5).mul(.30))).mul(smoothstep(.46,.78,ao.add(f.r.sub(.5).mul(.2)))).mul(vI.w.oneMinus()).mul(drau).mul(select(art.equal(0).or(art.greaterThanEqual(15)),float(.94),float(0))).mul(istS.oneMinus()).toVar();
  c.assign(mix(c,SCHNEE.mul(mix(.92,1.04,f.g)),weiss));r.assign(mix(r,.86,max(weiss,istS)));n.assign(normalize(mix(n,N,weiss.mul(.6))));
  If(max(weiss,istS).mul(drau).greaterThan(.3).and(weit.lessThan(26)),()=>{c.addAssign(vec3(9.,9.3,10.).mul(glitzern(P,V,weit)).mul(max(weiss,istS)).mul(smoothstep(.3,.7,N.y)))});
  const la=max(lampenAn(P),vI.w.mul(drau).mul(.62).mul(U.fensterHell)).toVar(),LA=select(innen,vec3(25,18.4,12),LAMPE).toVar();em.addAssign(c.mul(lampLicht(vI.z,c)).mul(LA).mul(la));   // im Salz ist das Licht heller und weisser
  // Unter Daechern und Balkonen: Licht, das der Schnee am Boden zurueckwirft
  const boden=sonne.mul(U.sonne.y.max(0)).mul(.32).add(himmelGrob(vec3(0,1,0)).mul(U.umgebung)).mul(drau).toVar();em.addAssign(c.mul(vec3(.60,.62,.66)).mul(boden).mul(smoothstep(.45,-.7,N.y)).mul(smoothstep(.02,.40,ao)).mul(.60));
  schalenLicht(em,c,n,P,ao);   // Schein der Esse
  // Was sich in glatten Flaechen spiegelt: draussen der Himmel und unten der Schnee, im Berg das warme Lampenlicht
  const umg=R=>mix(vec3(.60,.30,.19).mul(U.grube.mul(.5).add(.05)).mul(R.y.mul(.35).add(.8)),mix(vec3(.50,.52,.56).mul(boden),himmelFarbe(normalize(vec3(R.x,max(R.y,.004),R.z))).min(6),smoothstep(-.10,.08,R.y)),drau);
  If(art.greaterThan(0),()=>{
   const co=clamp(dot(V,n).negate(),0,1).toVar(),tf=vT.rgb.mul(2).toVar();
   If(art.equal(1).or(art.equal(9)),()=>{ // Glas: leicht wellig, Spiegelung des Himmels, Zimmer dahinter
    const w=S.r.sample(q.mul(.9)).level(3).rg.sub(.5).mul(smoothstep(.03,.006,max(length(dx),length(dy))).mul(.05)).add(S.r.sample(q.mul(.21).add(vT.gb)).level(4).ba.sub(.5).mul(.035));n.assign(normalize(N.add(T_.mul(w.x)).add(B.mul(w.y))));
    const z=vT.r.toVar(),haus=step(.975,z).toVar(),wer=select(P.x.greaterThan(0),select(P.z.lessThan(0),U.k1,U.k3),select(P.z.lessThan(0),U.k2,U.k4)),an=select(art.equal(1),select(haus.greaterThan(.5),wer.mul(U.fenster.mul(.8).add(.2)),smoothstep(.0,.03,U.fenster.mul(.62).sub(z))),float(0)).toVar(),vt=vec3(dot(V,T_),dot(V,B).negate(),dot(V,N).negate()),R=reflect(V,n).toVar(),F=float(.045).add(pow(float(1).sub(clamp(dot(V,n).negate(),0,1)),5).mul(.955));   // haus: Fenster der Werkstaetten am Markt, sie leuchten erst nach ihrem Kapitel
    const gard=smoothstep(.0,.25,abs(fract(q.x.mul(5.3).add(sin(q.y.mul(1.7)).mul(.12))).sub(.5))).mul(.35).add(.65),vor=step(.45,vT.g),farbe=mix(vec3(1.35,.86,.44),vec3(1.20,.70,1.75),haus.mul(step(P.x,0)).mul(step(P.z,0)).mul(U.k2));   // die Ionenschmiede schimmert violett
    const innen_=mix(zimmer(vec2(q.x,q.y.negate()),vt,z,an.mul(6.5).mul(U.fensterHell)),vec3(.78,.60,.40).mul(gard).mul(U.himmel.mul(vec3(.12,.16,.26)).add(an.mul(1.6).mul(U.fensterHell).add(.05))),vor.mul(.55)).mul(farbe);
    em.assign(innen_.mul(float(1).sub(F)).add(umg(R).mul(mix(.35,1,smoothstep(.12,.55,ao))).mul(F)));em.addAssign(vec3(.92,1,1.22).mul(haus).mul(step(10,P.x)).mul(step(P.z,0)).mul(U.laborblitz).mul(gard).mul(7));c.assign(vec3(.01));r.assign(.09);ao.assign(0)});
   If(art.equal(2),()=>{em.assign(vec3(1.0,.60,.26).mul(la.mul(la).mul(11).mul(U.fensterHell.mul(.8).add(.2)).add(.06)));c.assign(vec3(.3,.28,.24));r.assign(.3)});
   If(art.equal(3),()=>{ // Eis: Licht scheint hindurch, in der Mitte klar, zum Rand milchig
    const R=reflect(V,n).toVar(),F=float(.03).add(pow(co.oneMinus(),4).mul(.62)),durch=himmelGrob(vec3(0,1,0)).mul(U.umgebung).mul(drau).mul(.50).add(sonne.mul(pow(max(dot(V,U.sonne),0),6).mul(.55).add(.06))).add(LA.mul(vI.z).mul(vI.z).mul(la).mul(.30));
    em.assign(tf.mul(durch).mul(mix(.55,1,co.oneMinus())).add(umg(R).mul(F)).add(sonne.mul(pow(max(dot(R,U.sonne),0),320)).mul(1.2)));c.assign(tf.mul(.22));r.assign(.14)});
   If(art.equal(4),()=>{ // Sole: flach und klar ueber Stein
    const t=U.zeit,k1=S.r.sample(P.xz.mul(.42).add(vec2(t.mul(.022),t.mul(.013)))).rg.sub(.5),k2=S.r.sample(P.xz.mul(1.31).sub(vec2(t.mul(.041),t.mul(-.017)))).ba.sub(.5),wn=k1.mul(.055).add(k2.mul(.028)).toVar();
    n.assign(normalize(vec3(wn.x,1,wn.y)));const R=reflect(V,n).toVar();R.y.assign(max(R.y,.01));const k_=clamp(dot(V,n).negate(),.02,1),F=float(.05).add(pow(float(1).sub(k_),3.2).mul(.95)).toVar();   // staerker spiegelnd als echtes Wasser: Himmel in flachen Becken
    const gr=P.xz.add(V.xz.div(max(V.y.negate(),.18)).mul(.16)).add(wn.mul(.5)),bo=S.a.sample(gr.mul(1/2.6)).depth(int(L('quader'))).rgb,weg=float(.42).div(float(1).sub(float(1).sub(k_.mul(k_)).mul(.565)).sqrt()),li=boden.mul(ao);
    const sig=float(1).sub(clamp(tf,0,1)).mul(9),dl=exp(sig.mul(weg).negate()).toVar(),kaust=pow(smoothstep(.35,.8,k1.x.add(k2.x).add(.5)),2).mul(.35).add(.9);
    em.assign(bo.mul(dl).mul(kaust).add(vT.rgb.mul(.35).mul(float(1).sub(dl))).mul(li.add(LA.mul(vI.z).mul(vI.z).mul(la).mul(.25))).mul(float(1).sub(F)).add(umg(R).mul(F)));c.assign(vec3(0));r.assign(.08);ao.assign(0)});
   If(art.equal(5),()=>{c.assign(vT.rgb.mul(1.3));em.assign(vT.rgb.mul(2).mul(U.fensterHell.mul(U.lampen).mul(1.5).add(.10)).mul(mix(.45,1.1,abs(dot(V,N)))));r.assign(.45)}); // Leuchtfarbe: Schilder, Lampions (zum Rand hin dunkler, dann wirken sie rund)
   If(art.equal(8),()=>{ // Steinsalz: Licht dringt ein, kommt gefaerbt wieder heraus; glatte Spaltflaechen spiegeln
    const R=reflect(V,normalize(mix(N,n,.35))).toVar(),F=float(.045).add(pow(co.oneMinus(),5).mul(.6)),wolke=mix(.72,1.18,S.r.sample(q.mul(.9)).r),satt=c.mul(c.add(.25)).mul(1.25).toVar();
    em.addAssign(satt.mul(wolke).mul(sonne.mul(pow(max(dot(N,U.sonne).mul(.4).add(.6),0),2).mul(.20)).add(boden.mul(.22).mul(smoothstep(.0,.5,ao))).add(LA.mul(vI.z).mul(vI.z).mul(la).mul(.75)).add(vec3(1,.46,.32).mul(U.grube).mul(drau.oneMinus()).mul(.10))));
    em.addAssign(umg(R).mul(F).mul(mix(.3,1,smoothstep(.1,.6,ao))).add(sonne.mul(pow(max(dot(R,U.sonne),0),180)).mul(.7)));c.mulAssign(wolke.mul(.92));r.assign(.34)});
   If(art.equal(10),()=>{ // Schwarzdorn-Reisig der Gradierwand: erst bereift und trocken, spaeter (U.k4) rieselt die Sole darueber
    const reif=smoothstep(.35,.75,f.r.mul(.45).add(A.g.mul(1.1)).add(N.y.mul(.3))).mul(U.k4.oneMinus()).mul(.62),spalte=q.x.add(q.y.mul(.03)).mul(16),z0=hash(floor(spalte)),lauf=fract(P.y.mul(.62).add(U.zeit.mul(mix(.55,1.1,z0))).add(z0.mul(7))),tropf=smoothstep(.10,.0,abs(fract(spalte).sub(.5).add(sin(P.y.mul(9).add(z0.mul(6))).mul(.16)))).mul(smoothstep(.60,.97,lauf)).mul(step(.35,z0)).mul(U.k4).mul(smoothstep(40,14,weit));
    c.assign(mix(c.mul(mix(1.35,1.05,U.k4)),SCHNEE,reif));em.addAssign(vec3(.75,.86,.95).mul(boden.mul(.9).add(sonne.mul(.10)).add(LA.mul(vI.z).mul(vI.z).mul(la).mul(.12))).mul(tropf).mul(ao.mul(.7).add(.3)));r.assign(mix(r,.42,U.k4))});
   If(art.equal(11),()=>{const t=U.zeit,k=S.r.sample(P.xz.mul(.9).add(P.y.mul(.7)).add(t.mul(.03))).r.sub(.5).mul(.5).add(sin(t.mul(5.1).add(P.x.mul(3))).mul(.05)).add(1);c.assign(vT.rgb.mul(.10));em.assign(vT.rgb.mul(vT.rgb).mul(5.2).mul(k).mul(U.fensterHell));r.assign(.6)});   // Glut: leuchtet auch am Tag
   If(art.equal(14),()=>{ // Ionen-Kugeln aus farbigem Glas: Himmelslicht faellt von oben hinein und sammelt sich unten, am Rand spiegelt sich die Stadt. Bei Dunkelheit leuchten sie von innen
    const R=reflect(V,N).toVar(),F=float(.05).add(pow(co.oneMinus(),4).mul(.7)),kern=pow(co,1.6).mul(.65).add(.35),hinein=himmelGrob(vec3(0,1,0)).mul(U.umgebung).mul(drau).mul(mix(.10,.62,smoothstep(.45,-.95,N.y))).add(sonne.mul(pow(max(dot(N,U.sonne).negate(),0),2.5)).mul(.42));n.assign(N);c.assign(tf.mul(.42));em.addAssign(tf.mul(hinein).mul(co.mul(.55).add(.55)).add(tf.mul(tf.add(.18)).mul(kern).mul(U.lampen.mul(U.fensterHell).mul(1.25).add(.03))).add(umg(R).mul(F).mul(mix(.4,1,smoothstep(.1,.6,ao)))).add(sonne.mul(pow(max(dot(R,U.sonne),0),300)).mul(1.4)));r.assign(.16)});
   If(art.equal(6).or(art.equal(7)),()=>{ // Autolack und Glasur (6), blankes Metall (7): spiegeln den Himmel
    const me=art.equal(6).select(float(0),float(1)).toVar(),w=S.r.sample(P.xz.add(P.y).mul(.31)).level(3).rg.sub(.5).mul(mix(.05,.10,me));n.assign(normalize(N.add(vec3(w.x,0,w.y))));const R=reflect(V,n).toVar(),F=mix(float(.04).add(pow(float(1).sub(clamp(dot(V,n).negate(),0,1)),5).mul(.80)),float(1),me).toVar();
    const him=umg(R).mul(mix(.22,1,smoothstep(.15,.65,ao))).toVar(),so=pow(max(dot(R,U.sonne),0),mix(260,60,me)).mul(sonne).mul(mix(.35,.16,me)).mul(smoothstep(.3,.8,ao)),fl=mix(.90,1.06,g.r.mul(.5).add(f.g.mul(.5))),reif=smoothstep(.55,.95,N.y).mul(smoothstep(.35,.75,f.b)).mul(vI.w.oneMinus()).mul(drau).mul(.55).toVar();
    c.assign(mix(tf.mul(fl),SCHNEE,reif).mul(mix(1,.10,me.mul(reif.oneMinus()))));em.assign(c.mul(lampLicht(vI.z,c)).mul(LA).mul(la).add(him.add(so).mul(F).mul(mix(vec3(1),tf,me)).mul(float(1).sub(reif.mul(.8)))));em.addAssign(tf.mul(me).mul(lampLicht(vI.z,tf)).mul(LA).mul(la).mul(.35));r.assign(mix(.32,.42,me))});
  });
  // Im Salzberg: nur Lampenlicht, sein warmer Widerschein von den Salzwaenden und am Eingang etwas Tageslicht
  If(innen.and(art.notEqual(1)).and(art.notEqual(2)),()=>{const tag=smoothstep(-68,-59.3,P.z);em.addAssign(c.mul(ao).mul(vec3(1.05,.77,.68).mul(U.grube.mul(.60)).add(vec3(.062,.066,.088).mul(U.fensterHell)).add(himmelGrob(vec3(0,1,0)).mul(U.umgebung).mul(tag.mul(tag)).mul(.34))));c.assign(vec3(0));ao.assign(0);r.assign(1)});
  return Erg(max(c,0),clamp(r,.05,1),n,em,ao);
 })().toVar();
 m.colorNode=e.get('c');m.roughnessNode=e.get('r');m.normalNode=normalize(cameraViewMatrix.mul(vec4(e.get('n'),0)).xyz);m.emissiveNode=e.get('e');m.aoNode=e.get('ao');return m;
}
export async function stadtBau(szene){
 const [N,inf]=await Promise.all([netzLaden('stadt.netz',3),lade('stadt.json','json')]);stadt.info=inf;zerlegen(N,'klein','laternen','zapfen');const m=stadt.mat=material();
 const mesh=n=>{const x=netzSetzen(new T.Mesh(N[n],m));x.name='Stadt '+n;x.castShadow=x.receiveShadow=true;return x},fern=[];stadt.mesh=mesh;
 for(const n in N)if(!inf.lose.includes(n)){const x=weitDazu(mesh(n),/_i$/.test(n)?.5:1);x.matrixAutoUpdate=false;szene.add(x);wechselDazu(n,x,...schattenDazu(x,n));if(/^(klein|zapfen)/.test(n))fern.push(x);if(/^(bergwerk|kaverne|rutsche)$/.test(n)){(W.hallen??=[]).push(x);W.takt.push(()=>{x.visible=W.kamera.position.z<-38})}}   // die Hallen sieht man nur vom Eingang aus und von innen
 // Bewegliche Teile (betrieb.js): im Ursprung gebaut, hier an ihren Platz gesetzt
 stadt.lose=(n,p=[0,0,0])=>{const g=new T.Group(),x=mesh(n);g.add(x);schattenDazu(x,n);g.position.set(...p);szene.add(g);return g};
 // Kleinkram weit weg ist nur ein paar Bildpunkte gross: weglassen
 let nr=0;const mi=new T.Vector3();W.takt.push(()=>{const x=fern[nr++%fern.length],b=x?.geometry.boundingSphere;if(b)x.visible=W.kamera.position.distanceTo(mi.copy(b.center).multiplyScalar(x.scale.x).add(x.position))-b.radius*x.scale.x<U.weit.value});
 // Lichtschein um die Laternen
 const L_=inf.lampen,p=[],e=[],ix=[];L_.forEach((l,i)=>{for(const [a,b] of [[-1,-1],[1,-1],[1,1],[-1,1]]){p.push(l[0],l[1],l[2]);e.push(a,b,l[3],i)}const o=i*4;ix.push(o,o+1,o+2,o,o+2,o+3)});
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('ecke',new T.Float32BufferAttribute(e,4));g.setIndex(ix);
 const lm=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending}),ec=attribute('ecke','vec4'),vE=varying(ec,'vEcke'),vS=varying(lampenAn(positionLocal),'vAn');
 lm.vertexNode=Fn(()=>{const c=cameraViewMatrix.mul(vec4(positionLocal,1)).toVar(),d=c.z.negate();c.xy.addAssign(ec.xy.mul(ec.z).mul(float(1.15).add(d.mul(.012))));c.z.addAssign(.35);return cameraProjectionMatrix.mul(c)})();
 lm.colorNode=Fn(()=>{const d=length(vE.xy),a=pow(max(float(1).sub(d),0),2.6).mul(.42).add(pow(max(float(1).sub(d.mul(2.6)),0),3).mul(1.1));return schein(vec3(1,.56,.22).mul(a).mul(vS).mul(1.5))})();lm.ohneBewegung=true;
 const lx=new T.Mesh(g,lm);lx.frustumCulled=false;lx.renderOrder=30;lx.name='Laternenschein';szene.add(lx);
}

// Stadt: ein Material fuer alle Bauteile (24 Oberflaechen aus dem Texturstapel) und alles, was in einer Neonstadt leuchtet: Fenster mit Zimmern, Laeden, Leuchtroehren, Schilder, Bildschirme, Wasserbecken, Salz
import * as T from 'three/webgpu';
import {Fn,If,vec2,vec3,vec4,float,int,attribute,varying,uv,mix,max,min,dot,sign,smoothstep,clamp,normalize,dFdx,dFdy,cameraViewMatrix,cameraPosition,cameraProjectionMatrix,positionWorld,normalWorldGeometry,normalLocal,positionPrevious,struct,abs,floor,fract,sin,pow,exp,reflect,refract,step,select,hash,positionLocal,modelWorldMatrix,length,texture} from 'three/tsl';
import {U,lade,schein} from './welt.js';
import {S,nPack,ktxBild} from './schichten.js';
import {netzLaden,netzSetzen} from './netze.js';
import {himmelGrob} from './himmel.js';
import {schattenDazu,pixel} from './schatten.js';
import {glutLicht} from './gelaende.js';
import {stadtLicht,leuchtet,STAERKE} from './licht.js';
import {zimmer,zimmerFarbe,laden,nachtGlanz,fensterAn,fassadeMaske} from './raeume.js';
import {spiegelung,spiegeln,stadtSpiegeln} from './spiegel.js';
const Erg=struct({c:'vec3',r:'float',n:'vec3',e:'vec3',ao:'float'},'Stadt');
// Arten (wie in bau/netz.py)
const GLAS=1,LAMPE=2,FEUER=3,WASSER=4,LEUCHT=5,LACK=6,BLANK=7,SALZ=8,DUNKEL=9,SCHIRM=10,ROEHRE=11,LADEN=12,GEFAESS=13,FASSADE=14,BILD=15,LBILD=16;
export const BECKEN=[-13,13,-16.5,-9.5,.55],POOL=[-57,-32,50,62,1.9];          // Spiegelbecken und Schwimmbecken: x0, x1, z0, z1, Tiefe
export const stadt={wechsel:{},teile:{}},schild={};                           // wechsel[kapitel]={vor:[…],nach:[…]}: Dinge, die sich nach einem geschafften Kapitel aendern; schild = Bilderbogen (Elementzeichen, Plakate, Lichtscheine)
export function wechselDazu(n,...l){const t=/^(vor|nach)_([kt]\d+)s?$/.exec(n);if(t)((stadt.wechsel[t[2]]??={vor:[],nach:[]})[t[1]]).push(...l.filter(Boolean))}
export function wechselSetzen(id,fertig){const w=stadt.wechsel[id];if(w){for(const m of w.vor)m.visible=!fertig;for(const m of w.nach)m.visible=fertig}}
// Bildschirme: q = 0..1 auf der Scheibe, pr = Programm (0 bunte Balken, 1 Textzeilen, 2 Messkurve, 3 Leuchtschirm mit Blitzen, 4 Zaehler)
const schirm=Fn(([q,pr,f,an])=>{
 const t=U.zeit,z=floor(q.y.mul(13)).toVar(),wort=hash(floor(q.x.mul(34)).add(z.mul(91)).add(floor(t.mul(.4)).mul(7)).add(500)),text=step(q.x,hash(z.add(floor(t.mul(.4)).mul(31)).add(50)).mul(.62).add(.25)).mul(step(.07,q.x)).mul(step(.38,fract(q.y.mul(13)))).mul(step(.28,wort)).mul(step(.06,q.y)).mul(step(q.y,.94));
 const w=sin(q.x.mul(21).add(t.mul(4))).mul(sin(t.mul(.7).add(q.x.mul(3)))).mul(.27),kurve=smoothstep(.045,.0,abs(q.y.sub(.5).sub(w))),netz=smoothstep(.03,.0,abs(fract(q.x.mul(8)).sub(.5))).add(smoothstep(.03,.0,abs(fract(q.y.mul(6)).sub(.5)))).mul(.12);
 const k=vec2(q.sub(.5).mul(11)),c=floor(k),h1=hash(c.x.add(20).mul(71).add(c.y.add(20)).add(floor(t.mul(5).add(hash(c.x.add(c.y.mul(17)).add(400)))).mul(313))),r=length(fract(k).sub(.5)),bl=smoothstep(.34,.02,r).mul(step(.93,h1)).mul(2.6),phos=float(.20).add(S.r.sample(q.mul(.6)).r.mul(.10)).add(exp(length(q.sub(.5)).mul(-7)).mul(.75)).add(bl);
 const balken=vec3(step(.5,fract(q.x.mul(3.5).add(.08))),step(.5,fract(q.x.mul(1.75).add(.04))),step(.5,fract(q.x.mul(.875)))).mul(.85).add(.08);
 return select(pr.lessThan(.5),balken.mul(f),select(pr.lessThan(1.5),f.mul(text.add(.05)),select(pr.lessThan(2.5),f.mul(kurve.mul(1.4).add(netz).add(.03)),select(pr.lessThan(3.5),f.mul(phos),f.mul(step(.5,fract(q.x.mul(6))).mul(step(.22,q.y)).mul(step(q.y,.78)).mul(.9).add(.05)))))).mul(sin(q.y.mul(420)).mul(.08).add(.95)).mul(an)});
// Wasserbecken: unter der Wasserhaut wird eine gefliese Kiste mit Lampen gerechnet, darueber liegt das Spiegelbild der Stadt
const becken=Fn(([P,V,bad,an,licht])=>{
 const t=U.zeit,r=mix(vec4(...BECKEN.slice(0,4)),vec4(...POOL.slice(0,4)),bad).toVar(),tief=mix(BECKEN[4],POOL[4],bad).toVar();
 const w1=S.r.sample(P.xz.mul(.19).add(vec2(t.mul(.011),t.mul(.019)))).rg.sub(.5),w2=S.r.sample(P.xz.mul(.57).sub(vec2(t.mul(.027),t.mul(-.017)))).gb.sub(.5),we=w1.mul(1.1).add(w2.mul(.6)).mul(mix(.022,.13,bad)).mul(U.windStaerke).toVar(),N=normalize(vec3(we.x,1,we.y)).toVar(),D=refract(V,N,1/1.33).toVar();
 const tx=select(D.x.greaterThan(0),r.y,r.x).sub(P.x).div(select(abs(D.x).lessThan(1e-3),float(1e-3),D.x)).toVar(),tz=select(D.z.greaterThan(0),r.w,r.z).sub(P.z).div(select(abs(D.z).lessThan(1e-3),float(1e-3),D.z)).toVar(),ty=tief.div(D.y.negate().max(.05)).toVar(),l=min(ty,min(abs(tx),abs(tz))).toVar(),h=P.add(D.mul(l)).toVar(),bo=step(ty,l.add(.001)).toVar();
 const u=mix(vec2(select(tx.lessThan(tz),h.z,h.x),h.y),h.xz,bo).toVar(),gr=mix(.5,.25,bad),f=abs(fract(u.div(gr)).sub(.5)),fuge=smoothstep(.485,.455,max(f.x,f.y)),z=floor(u.div(gr)),k=hash(z.x.add(900).mul(37).add(z.y.add(700))),bahn=step(abs(abs(fract(h.z.sub(r.z).div(2.4)).sub(.5))),.055).mul(bo).mul(bad);
 const fl=mix(vec3(.16,.19,.23),vec3(.42,.66,.68),bad).mul(k.mul(.28).add(.80)).mul(fuge.mul(.35).add(.65)).toVar();fl.assign(mix(fl,vec3(.02,.05,.16),bahn));
 // Lampen unter Wasser an beiden Laengsseiten, alle 4 m
 const xl=floor(h.x.sub(r.x).div(4)).add(.5).mul(4).add(r.x),la=vec3(xl,float(3).sub(tief.mul(.42)),0),d0=h.sub(vec3(la.x,la.y,r.z)),d1=h.sub(vec3(la.x,la.y,r.w)),E=float(1).div(dot(d0,d0).mul(.30).add(.22)).add(float(1).div(dot(d1,d1).mul(.30).add(.22))).toVar(),birne=smoothstep(.17,.13,length(d0)).add(smoothstep(.17,.13,length(d1)));
 const ka=S.r.sample(h.xz.mul(.35).add(t.mul(.021))).r.sub(S.r.sample(h.zx.mul(.33).sub(t.mul(.017))).g),kau=pow(float(1).sub(abs(ka)),18).mul(.9).add(.55),fa=mix(vec3(.50,.70,1.0),vec3(.42,.98,1.0),bad),hell=U.fensterHell.mul(an).toVar();
 const weg=exp(mix(vec3(.30,.12,.08),vec3(.42,.075,.055),bad).mul(l).negate()),um=himmelGrob(vec3(0,1,0)).mul(.6).add(U.sonneFarbe.mul(U.sonne.y.max(0).mul(.30))).add(licht.mul(.5)),unten=fl.mul(fa.mul(E.mul(kau).mul(mix(.34,1.25,bad))).mul(hell).add(um)).add(fa.mul(birne).mul(hell).mul(5)).mul(weg).add(mix(vec3(.01,.02,.04),vec3(.02,.36,.42),bad).mul(vec3(1).sub(weg)).mul(hell.mul(1.5).add(um)));
 const co=clamp(dot(V,N).negate(),.01,1),F=float(.02).add(pow(float(1).sub(co),5).mul(.98)),s=spiegelung(P,we,float(.0025),V);
 return unten.mul(float(1).sub(F)).add(s.mul(F))});
function material(){
 const m=new T.MeshStandardNodeMaterial({metalness:0}),P=positionWorld,inf=attribute('info','vec4');
 const vT=varying(attribute('ton','vec4'),'vTon'),vI=varying(inf,'vInfo'),vL=stadtLicht(),vA=varying(leuchtet(inf.z.mul(255),inf.w),'vAn');
 // Leuchtroehren sind duenn: aus der Ferne werden sie nie schmaler als gut ein Bildpunkt, sonst flimmern sie
 m.positionNode=Fn(()=>{const p=positionLocal.toVar(),a=length(modelWorldMatrix.mul(vec4(p,1)).xyz.sub(cameraPosition)),k=length(modelWorldMatrix.mul(vec4(1,0,0,0)).xyz);p.addAssign(normalLocal.mul(select(inf.y.mul(255).sub(ROEHRE).abs().lessThan(.5),a.mul(pixel).mul(.45).div(k),float(0))));positionPrevious.assign(p);return p})();
 const e=Fn(()=>{
  const q=uv().toVar(),i=vI.x.mul(255).add(.5).floor().toInt().toVar(),art=vI.y.mul(255).add(.5).floor().toInt().toVar(),s=float(1).div(S.meter.element(min(i,int(23)))).toVar(),dx=dFdx(q).toVar(),dy=dFdy(q).toVar(),px=dFdx(P).toVar(),py=dFdy(P).toVar();
  const u=q.mul(s),gx=dx.mul(s),gy=dy.mul(s),A=S.a.sample(u).depth(min(i,int(23))).grad(gx,gy).toVar(),nn=nPack(S.n.sample(u).depth(min(i,int(23))).grad(gx,gy),1.25).toVar();
  const N=normalize(normalWorldGeometry).toVar(),det=dx.x.mul(dy.y).sub(dx.y.mul(dy.x)).toVar(),sg=sign(det).toVar();
  const t0=px.mul(dy.y).sub(py.mul(dx.y)).mul(sg).add(vec3(1e-7,0,0)).toVar(),T_=normalize(t0.sub(N.mul(dot(N,t0)))).toVar(),b0=py.mul(dx.x).sub(px.mul(dy.x)).mul(sg).add(vec3(0,1e-7,0)).toVar(),B=normalize(b0.sub(N.mul(dot(N,b0)))).toVar(); // B zeigt im Bild nach unten
  const n=normalize(T_.mul(nn.x).sub(B.mul(nn.y)).add(N.mul(nn.z))).toVar(),ist=(...k)=>k.map(x=>art.equal(x)).reduce((a,b)=>a.or(b)),g0=vT.rgb.mul(2).toVar(),r=A.a.toVar(),em=vec3(0).toVar(),ao=vT.a.toVar(),V=normalize(P.sub(cameraPosition)).toVar(),weit=length(P.sub(cameraPosition)).toVar();
  const c=A.rgb.mul(select(ist(FASSADE),vec3(1),g0)).toVar(),hell=U.fensterHell.toVar();
  // Alterung und Naesse nach dem Regen: grosse Flecken, Schmutz in Ecken, Laufspuren an Waenden, nasse Oberseiten
  const quer=P.x.add(P.z).mul(.71),qf=vec2(quer,P.y.add(P.x.sub(P.z).mul(.35))),g=S.r.sample(qf.mul(1/37)).toVar(),f=S.r.sample(qf.mul(1/9)).toVar(),steh=smoothstep(.45,.15,abs(N.y)).toVar(),spur=smoothstep(.50,.80,S.r.sample(vec2(quer.mul(.55),P.y.mul(.030))).g.mul(.7).add(f.r.mul(.3))).mul(steh).toVar();
  c.mulAssign(mix(.80,1.20,g.r.mul(.6).add(f.g.mul(.4))));c.mulAssign(mix(vec3(1),vec3(.60,.52,.44),smoothstep(.62,.18,ao.add(f.b.sub(.5).mul(.25))).mul(.70)));
  const na=max(U.nass.mul(smoothstep(.55,.95,N.y)).mul(smoothstep(.25,.65,g.b.mul(.5).add(f.a.mul(.5))).mul(.6).add(.4)),spur.mul(U.nass).mul(.75)).toVar();c.mulAssign(mix(1,.58,na));r.assign(mix(r,r.mul(.34),na));
  const licht=vL.mul(U.lampen.mul(STAERKE)).add(glutLicht(P,n).mul(ao)).toVar();em.addAssign(c.mul(licht));
  // glatte oder nasse Flaechen zeigen einen Hauch der Lichter gegenueber
  If(art.equal(0).and(r.lessThan(.42)).and(weit.lessThan(70)),()=>{const R=reflect(V,normalize(mix(N,n,.35))),F=pow(float(1).sub(clamp(dot(V,N).negate(),0,1)),4).mul(.55).add(.03);em.addAssign(nachtGlanz(R).mul(F).mul(smoothstep(.42,.12,r)).mul(smoothstep(.1,.6,ao)))});
  If(art.greaterThan(0),()=>{
   const v=vec3(dot(V,T_),dot(V,B),dot(V,N).negate()).toVar();                   // Blick im Raum der Scheibe (x rechts, y hoch, z hinein); bei Glas laeuft uv.y nach oben
   If(ist(GLAS,LADEN,DUNKEL),()=>{                                             // Scheiben sind nur sanft gewellt und jede etwas anders geneigt, sonst zerfaellt das Spiegelbild in Flecken
    const w=S.r.sample(q.mul(.21).add(vT.gb)).level(4).rg.sub(.5).mul(.05).add(vT.gb.sub(.5).mul(.02)),n2=normalize(N.add(T_.mul(w.x)).add(B.mul(w.y))).toVar(),R=reflect(V,n2).toVar(),F=float(.05).add(pow(float(1).sub(clamp(dot(V,n2).negate(),0,1)),4.4).mul(.90)).toVar(),innen=vec3(.004).toVar();n.assign(n2);
    If(art.equal(GLAS),()=>{const an=fensterAn(vT.r,vI.w).mul(hell.mul(2.5)).toVar();If(weit.lessThan(75),()=>{innen.assign(zimmer(q,v,vT.gb,an))}).Else(()=>{innen.assign(zimmerFarbe(vT.gb).mul(vec3(.62,.52,.44)).mul(an).mul(smoothstep(.0,1.8,q.y).mul(.5).add(.5)).add(vec3(.003)))})});
    If(art.equal(LADEN),()=>{const auf=smoothstep(0,.06,U.fenster);innen.assign(laden(q,v,vT.r.mul(32),floor(vT.g.mul(16)),vI.w).mul(vec3(hell.mul(vT.b.mul(4.6)).mul(mix(.42,1,auf))).add(himmelGrob(vec3(0,1,0)).mul(auf.oneMinus().mul(.22)))))});
    em.assign(innen.mul(float(1).sub(F)).add(nachtGlanz(R).mul(F).mul(mix(.4,1,smoothstep(.12,.55,ao)))).add(licht.mul(.004)));c.assign(vec3(.01));r.assign(.09);ao.assign(0)});
   If(art.equal(FASSADE),()=>{                                                  // Nachbarhaus: Mauer aus dem Texturstapel, Fenster aus der Rechnung, 16 cm tief in der Wand
    const y2=v.y.div(v.z.max(.15)).mul(.16),x2=v.x.div(v.z.max(.15)).mul(.16),wb=vT.r.mul(2.4).add(1.6).toVar(),a=fassadeMaske(q,wb,vT.g,vT.b,vI.w),b=fassadeMaske(q.add(vec2(x2,y2)),wb,vT.g,vT.b,vI.w),drin=a.in_.toVar(),tief_=b.in_.mul(drin).toVar();
    const l=b.l.toVar(),R=reflect(V,N),F=float(.05).add(pow(float(1).sub(clamp(v.z,0,1)),4.4).mul(.90)).toVar(),h2=fract(b.h.mul(37)).toVar(),innen=vec3(0).toVar(),an=b.an.mul(hell.mul(2.5)).toVar();
    If(tief_.greaterThan(.5),()=>{If(weit.lessThan(42),()=>{innen.assign(zimmer(vec2(l.x.mul(wb).mul(vT.g).add(1.6),l.y.mul(vT.b).mul(3.2).add(1.55)),v,vec2(fract(b.h.mul(91)),h2),an))}).Else(()=>{innen.assign(zimmerFarbe(vec2(fract(b.h.mul(91)),h2)).mul(vec3(.62,.52,.44)).mul(an).mul(smoothstep(-.6,.5,l.y).mul(.5).add(.5)).mul(mix(1,.55,step(fract(b.h.mul(13)),.4).mul(step(.12,l.x))))) })});
    const glas=innen.mul(float(1).sub(F)).add(nachtGlanz(R).mul(F)),ra=c.mul(.35).mul(licht.add(himmelGrob(N).mul(.25).mul(ao))),sims=smoothstep(.0,.05,abs(fract(q.y.div(3.2)).sub(.03))).mul(.35).add(.65);
    em.assign(select(tief_.greaterThan(.5),mix(glas,vec3(.05,.052,.06).mul(licht.add(himmelGrob(N).mul(.3))),b.rahmen),select(drin.greaterThan(.5),ra,em.mul(sims))));c.mulAssign(float(1).sub(drin).mul(sims));ao.mulAssign(float(1).sub(drin))});
   If(art.equal(ROEHRE),()=>{const co=clamp(dot(V,N).negate(),0,1),mitte=g0.mul(co.mul(.25).add(.78)).add(max(g0.r,max(g0.g,g0.b)).mul(.15).mul(pow(co,5)));em.assign(mitte.mul(vA).mul(hell.mul(4.0)).add(vec3(.30,.30,.32).mul(licht.add(himmelGrob(N).mul(.4))).mul(vA.oneMinus())));c.assign(vec3(.02));r.assign(.25)});
   If(ist(LAMPE,LEUCHT,FEUER),()=>{const st=select(art.equal(LAMPE),float(4.6),select(art.equal(FEUER),float(1.5).mul(S.r.sample(q.mul(1.9).add(vec2(U.zeit.mul(.05),U.zeit.mul(-.09)))).r.mul(1.4).add(.3)),float(3.0)));em.assign(g0.mul(vA).mul(hell.mul(st)).mul(select(art.equal(LEUCHT),clamp(dot(V,N).negate(),0,1).mul(.60).add(.55).mul(select(i.equal(20),pow(A.g,2).mul(1.5).add(.35),float(1))),float(1))).add(g0.mul(.25).add(.05).mul(licht.add(himmelGrob(N).mul(.4)).mul(select(art.equal(FEUER),float(0),float(.6))))));c.assign(g0.mul(.2));r.assign(.35)});
   If(art.equal(WASSER),()=>{em.assign(becken(P,V,step(.5,vI.w),vT.a.mul(vA),licht));c.assign(vec3(0));r.assign(1);ao.assign(0)});
   If(ist(LACK,BLANK),()=>{ // Lack und Glasur, blankes Metall: spiegeln Himmel und Lichter der Stadt
    const me=art.equal(BLANK).select(float(1),float(0)).toVar(),w=S.r.sample(P.xz.add(P.y).mul(.31)).level(3).rg.sub(.5).mul(mix(.05,.10,me));n.assign(normalize(N.add(vec3(w.x,0,w.y))));const R=reflect(V,n).toVar(),co=clamp(dot(V,n).negate(),0,1),F=mix(float(.045).add(pow(float(1).sub(co),4.6).mul(.80)),float(1),me).toVar();
    const him=nachtGlanz(R).min(6).mul(mix(.25,1,smoothstep(.15,.65,ao))),so=pow(max(dot(R,U.sonne),0),mix(260,60,me)).mul(U.sonneFarbe).mul(mix(.35,.16,me)).mul(smoothstep(.3,.8,ao));
    c.assign(g0.mul(mix(.90,1.06,g.r.mul(.5).add(f.g.mul(.5)))).mul(mix(1,.10,me)));em.assign(c.mul(licht).add(him.add(so).mul(F).mul(mix(vec3(1),g0,me))));em.addAssign(g0.mul(me).mul(licht).mul(.35));r.assign(mix(.32,.42,me))});
   If(art.equal(SALZ),()=>{ // Salz: Licht dringt ein Stueck hinein, einzelne Kristallflaechen blitzen auf
    const co=clamp(dot(V,N).negate(),0,1),z=P.mul(13).toVar(),zi=floor(z).toIVec3().toVar(),h=k=>hash(zi.x.mul(73).add(zi.y.mul(3191)).add(zi.z.mul(50021)).add(k)),pk=length(fract(z).sub(vec3(h(1),h(2),h(3)).mul(.4).add(.3))),fk=smoothstep(.30,.10,pk).mul(pow(max(sin(h(4).mul(6.28).add(dot(V,vec3(h(5),h(6),h(7)).sub(.5)).mul(44))),0),18)).mul(step(.45,h(8))).mul(smoothstep(.045,.012,length(px).max(length(py)))),ti=pow(float(1).sub(co),2).mul(.5).add(.62);
    c.assign(mix(A.rgb,vec3(.86,.78,.78),.35).mul(g0));em.assign(c.mul(licht).mul(ti).mul(1.25).add(licht.add(himmelGrob(N)).min(.5).mul(fk).mul(6)));r.assign(mix(r,.30,.5))});
   If(art.equal(SCHIRM),()=>{const R=reflect(V,N),F=float(.04).add(pow(float(1).sub(clamp(v.z,0,1)),5).mul(.8));em.assign(schirm(q,floor(vI.w.mul(8).add(.5)),g0,vA).mul(hell.mul(3.2)).add(nachtGlanz(R).mul(F)));c.assign(vec3(.012));r.assign(.12);ao.assign(0)});
   If(art.equal(GEFAESS),()=>{ // Glasgefaess mit leuchtendem Gas: in der Mitte dicht, am Rand spiegelt das Glas
    const R=reflect(V,N),co=clamp(dot(V,N).negate(),0,1),F=float(.05).add(pow(float(1).sub(co),3.4).mul(.85)),zieh=S.r.sample(vec2(q.x.mul(.25),q.y.mul(.12).sub(U.zeit.mul(.05)))).r.mul(.7).add(.55);
    em.assign(g0.mul(pow(co,1.5).mul(.85).add(.22)).mul(zieh).mul(vA).mul(hell.mul(3.4)).add(nachtGlanz(R).mul(F)).add(licht.add(himmelGrob(N)).mul(.03)));c.assign(vec3(.01));r.assign(.08);ao.assign(0)});
   If(ist(BILD,LBILD),()=>{ // Bilderbogen: Schicht 0 = Elementzeichen, 1 = Plakate
    const k=q.div(64),gx_=dx.div(64),gy_=dy.div(64),z=schild.zeichen.sample(k).grad(gx_,gy_).toVar(),p=schild.plakate.sample(k).grad(gx_,gy_).rgb.toVar(),el=i.equal(0),lb=art.equal(LBILD);
    const an_=select(el,g0.mul(z.g.mul(.70)).add(vec3(1,.96,.90).mul(z.r.mul(.85))),p.mul(g0)),aus=select(el,vec3(.035,.035,.042).add(g0.mul(z.g.mul(.10))).add(z.r.mul(.16)),p.mul(.55)).toVar(),R=reflect(V,N),F=float(.04).add(pow(float(1).sub(clamp(v.z,0,1)),5).mul(.7));
    c.assign(select(lb,aus,p.mul(g0)));r.assign(select(lb,float(.22),float(.62)));em.assign(c.mul(licht));If(lb,()=>{em.addAssign(an_.mul(vA).mul(hell.mul(2.7)).add(nachtGlanz(R).mul(F)))})});
  });
  return Erg(max(c,0),clamp(r,.05,1),n,min(em,vec3(40)),ao);
 })().toVar();
 m.colorNode=e.get('c');m.roughnessNode=e.get('r');m.normalNode=normalize(cameraViewMatrix.mul(vec4(e.get('n'),0)).xyz);m.emissiveNode=e.get('e');m.aoNode=e.get('ao');return m;
}
// Weicher Lichtschein hinter Leuchtschrift und Roehren: Bild aus bau/neon.py scheinbogen, wird aufaddiert
function scheinMaterial(){
 const m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,fog:false}),inf=attribute('info','vec4'),vT=varying(attribute('ton','vec4').rgb.mul(2).mul(leuchtet(inf.z.mul(255),inf.w)),'vScheinT');
 m.colorNode=Fn(()=>{const a=schild.schein.sample(uv().div(64)).r;return schein(vT.mul(a.mul(a)).mul(U.fensterHell.mul(2.5).mul(U.lampen.mul(1.6).add(.12).min(1))))})();m.ohneBewegung=true;return m}
// Lichtflecke um die Lampen: [x, y, z, Staerke, r, g, b, Gruppe, Takt, Groesse]
function lampenschein(L){
 const m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending}),ec=attribute('ecke','vec4'),fa=attribute('farbe','vec4'),vE=varying(ec.xy,'vEcke'),vF=varying(fa.rgb.mul(leuchtet(ec.w,fa.w)),'vScheinF');
 m.vertexNode=Fn(()=>{const c=cameraViewMatrix.mul(vec4(positionLocal,1)).toVar(),d=c.z.negate();c.xy.addAssign(ec.xy.mul(ec.z).mul(float(1).add(d.mul(.008))));c.z.addAssign(.35);return cameraProjectionMatrix.mul(c)})();
 m.colorNode=Fn(()=>{const d=length(vE),a=pow(max(float(1).sub(d),0),2.6).mul(.40).add(pow(max(float(1).sub(d.mul(2.6)),0),3).mul(1.0));return schein(vF.mul(a).mul(U.lampen.mul(1.5)))})();m.ohneBewegung=true;
 const p=[],e=[],f=[],ix=[];L.forEach((l,i)=>{for(const [a,b] of [[-1,-1],[1,-1],[1,1],[-1,1]]){p.push(l[0],l[1],l[2]);e.push(a,b,l[9],l[7]);f.push(l[4],l[5],l[6],l[8])}const o=i*4;ix.push(o,o+1,o+2,o,o+2,o+3)});
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('ecke',new T.Float32BufferAttribute(e,4));g.setAttribute('farbe',new T.Float32BufferAttribute(f,4));g.setIndex(ix);
 const x=new T.Mesh(g,m);x.frustumCulled=false;x.renderOrder=30;x.name='Lampenschein';return x}
export async function stadtBau(szene){
 const bogen=(t,farbe)=>{t.colorSpace=farbe?T.SRGBColorSpace:T.NoColorSpace;t.wrapS=t.wrapT=T.ClampToEdgeWrapping;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.anisotropy=8;t.needsUpdate=true;return texture(t)};
 const [N,inf,z,p,s]=await Promise.all([netzLaden('stadt.netz',4),lade('stadt.json','json',.1),...['zeichen','plakate','schein'].map(n=>ktxBild(`schild/${n}.ktx2`))]);stadt.info=inf;schild.zeichen=bogen(z);schild.plakate=bogen(p,1);schild.schein=bogen(s);
 const m=stadt.mat=material(),zwei=x=>{const y=new T.Mesh(x.geometry,x.material);y.renderOrder=x.renderOrder;y.frustumCulled=x.frustumCulled;y.position.copy(x.position);y.scale.copy(x.scale);y.name='Spiegel '+x.name;return spiegeln(y,x)};
 for(const n in N){
  if(n==='schein'){const x=netzSetzen(new T.Mesh(N[n],scheinMaterial()));x.name='Lichtschein';x.renderOrder=28;x.matrixAutoUpdate=false;szene.add(x);stadt.schein=x;zwei(x);continue}
  const x=stadt.teile[n]=netzSetzen(new T.Mesh(N[n],m));x.name='Stadt '+n;x.castShadow=x.receiveShadow=true;x.matrixAutoUpdate=false;szene.add(x);const y=schattenDazu(x,n);wechselDazu(n,x,y===x?null:y);stadtSpiegeln(x)}
 const L=lampenschein(inf.lampen.filter(l=>l[9]>0));szene.add(L);stadt.lampen=L;zwei(L);
}

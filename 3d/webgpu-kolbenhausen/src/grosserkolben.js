// Der Grosse Kolben auf dem Dorfplatz: Glas, Fluessigkeit mit Blasen, Schaum und der Zulauf durch das Kupferrohr. Sockel, Messstriche und Rohr baut bau/dorf.py
// Fuellstand: je gesammeltem Ding ein Strich (42 = voll). kolben.setzen(n) laesst ihn steigen, kolben.faerben([r,g,b],s) faerbt ihn kurz um (saure Probe rot, alkalische violett)
import * as T from 'three/webgpu';
import {Fn,If,vec2,vec3,vec4,float,int,attribute,varying,uniform,uniformArray,mix,max,min,abs,sin,atan,exp,log,pow,dot,floor,fract,length,normalize,reflect,refract,smoothstep,step,clamp,hash,select,positionLocal,positionPrevious,positionWorld,normalWorldGeometry,cameraPosition,cameraViewMatrix,cameraProjectionMatrix,faceDirection,struct} from 'three/tsl';
import {W,U,klemm,sanft,misch,schein,zufall} from './welt.js';
import {S} from './schichten.js';
import {himmelFarbe,himmelGrob} from './himmel.js';
import {spiegelbild} from './wasser.js';
import {stadt} from './stadt.js';
export const kolben={gruppe:new T.Group(),n:0,ziel:0,fluss:uniform(0),pegel:n=>n<=0?0:.34+5.21*Math.min(1,n/42),klang:null};
const SAFT=new T.Color(.040,.50,.545),DH=.12,TAU=Math.PI*2;let PA,C;
const prof=h=>{const x=h.div(DH).clamp(0,62.99).toVar(),i=x.floor().toInt();return mix(PA.element(i),PA.element(i.add(1)),x.fract())};
const punkt=(P,h)=>{for(let i=1;i<P.length;i++)if(h<=P[i][1]&&P[i][1]>P[i-1][1]){const t=(h-P[i-1][1])/(P[i][1]-P[i-1][1]);return P[i-1][0]+(P[i][0]-P[i-1][0])*t}return P[P.length-1][0]};
const Erg=struct({c:'vec3',n:'vec3'},'Saft');
// Blick durch die Fluessigkeit: was dahinter liegt, steht auf dem Kopf (Brechung beim Eintritt und beim Austritt) und ist je nach Weg eingefaerbt.
// Dazu Licht, das unterwegs streut: vier Stuetzstellen auf dem Blickstrahl, von jeder aus der Weg zur Sonnenseite des Glases
const streuen=(rel,V,r,H)=>{
 const sa=log(U.saft.max(.02)).negate().mul(.24).toVar(),ss=float(.10),sig=sa.add(ss).toVar(),vv=dot(V.xz,V.xz).max(.02),L=dot(rel.xz,V.xz).negate().max(0).mul(2).div(vv).toVar();
 L.assign(min(L,select(V.y.lessThan(0),rel.y,H.sub(rel.y)).max(0).div(abs(V.y).max(.03))).clamp(.05,7));
 const sh=length(U.sonne.xz).max(.05),sd=U.sonne.xz.div(sh),amb=himmelGrob(vec3(0,1,0)).mul(1.35).toVar(),sum=vec3(0).toVar(),gegen=pow(max(dot(V,U.sonne),0),3).mul(1.6).add(.62);
 for(const [s_,w_] of [[.05,.14],[.24,.25],[.55,.36],[.88,.25]]){
  const s=L.mul(s_),q=rel.add(V.mul(s)).toVar(),rq=max(r.sub(q.y.sub(rel.y).mul(.438)),.8).toVar(),b=dot(q.xz,sd),d=b.negate().add(b.mul(b).sub(dot(q.xz,q.xz)).add(rq.mul(rq)).max(0).sqrt()).div(sh),ds=min(d,H.sub(q.y).max(0).div(U.sonne.y.max(.05))),da=rq.sub(length(q.xz)).max(0).mul(.55);
  sum.addAssign(U.sonneFarbe.mul(gegen).mul(exp(sig.mul(ds).negate())).add(amb.mul(exp(sig.mul(da).negate()))).mul(exp(sig.mul(s).negate())).mul(L.mul(w_)))}
 const aus=rel.add(V.mul(L)).toVar(),na=normalize(vec3(normalize(aus.xz.add(1e-4)).x,.40,normalize(aus.xz.add(1e-4)).y)).toVar(),T2=refract(V,na.negate(),float(1.33)).toVar(),D=select(dot(T2,T2).greaterThan(.2),T2,V).toVar();
 const durch=spiegelbild('platz',aus.add(vec3(...C)),normalize(D),float(1.2)).min(vec3(7)).mul(exp(sa.mul(L.add(.35)).negate()));
 return durch.mul(.92).add(sum.mul(ss).mul(mix(vec3(1),U.saft.mul(1.9),.55)).mul(.50))};
// Blasen in drei Tiefen: Zellen auf einem Kegel, die nach oben wandern
const blasen=(rel,V,r,H)=>{
 const sum=float(0).toVar();
 for(const [t_,n,v_,g,k] of [[.10,26,.42,.105,0],[.45,20,.30,.15,1],[1.0,14,.22,.20,2]]){
  const q=rel.add(V.mul(t_)).toVar(),a=atan(q.z,q.x).div(TAU).add(.5).mul(n),h=q.y.div(.62).sub(U.zeit.mul(v_/.62)),id=vec2(floor(a),floor(h)).toVar(),f=vec2(fract(a),fract(h)).toVar(),s=id.x.mul(17.3).add(id.y.mod(97).mul(5.71)).add(k*41),h1=hash(s),h2=hash(s.add(31.7)),h3=hash(s.add(77.1)),br=r.mul(TAU/n),
   m=vec2(h1.mul(.5).add(.25).add(sin(U.zeit.mul(2.1).add(h3.mul(30))).mul(.05)),h2.mul(.6).add(.2)),e=f.sub(m).mul(vec2(br,.62)).toVar(),R=h3.mul(h3).mul(g).add(.018),l=length(e).div(R).toVar(),da=step(.45,h2.add(h1.mul(.4))).mul(smoothstep(0,.35,q.y)).mul(step(q.y,H));
  sum.addAssign(smoothstep(1,.86,l).mul(pow(l.clamp(0,1),5).mul(.9).add(smoothstep(.42,.12,length(e.div(R).sub(vec2(-.35,.42)))).mul(1.5)).add(.05)).mul(da).mul(exp(float(-.55*t_))))}
 return sum};
function saftStoff(){
 const m=new T.MeshStandardNodeMaterial({metalness:0,roughness:.12}),vR=varying(float(1),'vKoR'),vN=varying(vec3(0,1,0),'vKoN'),oben=varying(attribute('oben','float'),'vKoO');
 const ort=H=>{const p=positionLocal,h=p.y.mul(H).toVar(),r=prof(h).mul(.985).sub(.035).toVar();return {h,r,P:vec3(p.x.mul(r),h,p.z.mul(r))}};
 m.positionNode=Fn(()=>{const H=U.fuell,{h,r,P}=ort(H),d=prof(h.add(.06)).sub(prof(h.sub(.06).max(0))).div(.12);vR.assign(r);const a=normalize(positionLocal.xz.add(1e-5));vN.assign(mix(normalize(vec3(a.x,d.negate(),a.y)),vec3(0,1,0),attribute('oben','float')));positionPrevious.assign(P);return P})();
 const e=Fn(()=>{
  const P=positionWorld,rel=P.sub(vec3(...C)).toVar(),N=normalize(vN).toVar(),V=normalize(P.sub(cameraPosition)).toVar(),H=U.fuell,c=vec3(0).toVar(),n=N.toVar();
  If(oben.lessThan(.5),()=>{
   const Vr=normalize(refract(V,normalize(N.add(vec3(0,sin(rel.y.mul(5).sub(U.zeit)).mul(.006),0))),float(1/1.33))).toVar(),r=vR.toVar(),st=S.r.sample(vec2(atan(rel.z,rel.x).mul(1.9/TAU*3),rel.y.mul(.16).sub(U.zeit.mul(.018)))).toVar(),li=streuen(rel,Vr,r,H).mul(st.r.mul(.34).add(st.g.mul(.22)).add(.72)).toVar(),hell=U.sonneFarbe.mul(.10).add(himmelGrob(vec3(0,1,0)).mul(.55));
   li.addAssign(blasen(rel,Vr,r,H).mul(mix(U.saft.mul(1.2).add(.12),vec3(1),.35)).mul(hell.add(U.saft.mul(U.lampen.mul(.9).add(U.k4.mul(.5))))));
   li.addAssign(mix(U.saft,U.saft.mul(U.saft).mul(1.4),.35).mul(U.lampen.mul(.34).add(U.k4.mul(.55))).mul(st.b.mul(.5).add(.75)));                  // abends und nach dem Finale leuchtet sie von innen
   const fo=smoothstep(.34,.02,H.sub(rel.y).sub(st.b.sub(.5).mul(.22))).mul(U.schaum.mul(.9).add(.10));li.assign(mix(li,hell.mul(vec3(.82,.95,.93)).mul(1.1),fo));       // Schaumrand oben
   c.assign(li)}).Else(()=>{
   const w=S.r.sample(P.xz.mul(.35).add(U.zeit.mul(.03))).rg.sub(.5).add(S.r.sample(P.xz.mul(.9).sub(U.zeit.mul(.05))).ba.sub(.5)).mul(.10);n.assign(normalize(vec3(w.x,1,w.y)));const R=reflect(V,n).toVar();R.y.assign(R.y.abs());const F=float(.03).add(pow(float(1).sub(clamp(dot(V,n).negate(),0,1)),5).mul(.97)),li=U.sonneFarbe.mul(U.sonne.y.max(0)).mul(.20).add(himmelGrob(vec3(0,1,0)).mul(.9)),k=S.r.sample(P.xz.mul(1.1)).g,ra=smoothstep(.80,1,length(rel.xz).div(vR.max(.1)).add(k.sub(.5).mul(.25)));
   c.assign(mix(U.saft.mul(li).mul(.8),vec3(.85,.96,.94).mul(li),ra.mul(.55).add(U.schaum.mul(.6)).clamp(0,1)).mul(F.oneMinus()).add(himmelFarbe(R).mul(F)))});
  return Erg(c,n)})().toVar();
 m.emissiveNode=e.get('c');m.normalNode=normalize(cameraViewMatrix.mul(vec4(e.get('n'),0)).xyz);m.colorNode=vec3(0);m.aoNode=float(0);return m;
}
// Glas: fast unsichtbar, nur Spiegelungen, Sonnenglanz und der dunklere, gruenliche Rand. hinten = Innenseite der Rueckwand
export function glasStoff(hinten,dick=1){
 const m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,side:hinten?T.BackSide:T.FrontSide});
 const e=Fn(()=>{
  const P=positionWorld,N=normalize(normalWorldGeometry).mul(hinten?-1:1).toVar(),V=normalize(P.sub(cameraPosition)).toVar(),w=S.r.sample(vec2(P.x.add(P.z),P.y).mul(.13)).level(3).rg.sub(.5).mul(.05),n=normalize(N.add(vec3(w.x,w.y,w.x.negate()))).toVar(),co=clamp(dot(V,n).negate(),.02,1).toVar(),R=reflect(V,n).toVar(),F=float(.05).add(pow(float(1).sub(co),4.2).mul(.90)).mul(hinten?.55:1).toVar();
  const him=spiegelbild('platz',P,R,hinten?2:float(0)).min(vec3(18)).toVar(),so=max(dot(R,U.sonne),0),gl=pow(so,900).mul(26).add(pow(so,120).mul(.55)).mul(hinten?.35:1);
  const li=U.sonneFarbe.mul(.06).add(himmelGrob(vec3(0,1,0)).mul(.6)),rand=pow(float(1).sub(co),3).mul(.34*dick),a=F.add(rand.mul(F.oneMinus())).clamp(0,1).toVar();
  return vec4(him.mul(F).add(U.sonneFarbe.mul(gl)).add(vec3(.16,.36,.32).mul(li).mul(rand)),a)})().toVar();
 m.colorNode=e.rgb;m.opacityNode=e.a;Object.assign(m,{blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor,blendSrcAlpha:T.ZeroFactor,blendDstAlpha:T.OneFactor,ohneBewegung:true,premultipliedAlpha:true});return m;
}
// Strahl im Hals und Fluessigkeit im Glasrohr
function strahlStoff(){const m=new T.MeshStandardNodeMaterial({metalness:0,roughness:.08});const P=positionWorld,s=S.r.sample(vec2(P.x.add(P.z).mul(.9),P.y.add(length(P.xz.sub(vec2(C[0],C[2]))).mul(-1)).mul(.35).add(U.zeit.mul(1.1)))).r;m.colorNode=U.saft.mul(.5);m.emissiveNode=U.saft.mul(s.mul(.9).add(.55)).mul(U.sonneFarbe.mul(.10).add(himmelGrob(vec3(0,1,0)).mul(.8)).add(U.lampen.mul(.4)));return m}
export function kolbenBau(szene){
 const K=stadt.info.kolben,P=K.profil,G=kolben.gruppe;C=[0,K.y,0];PA=uniformArray([...Array(65)].map((_,i)=>punkt(P.slice(0,15),i*DH)),'float');U.saft.value.copy(SAFT);G.name='Grosser Kolben';szene.add(G);
 // Fluessigkeit: Mantel (Hoehe 0 bis 1) und Spiegel
 const p=[],o=[],ix=[],NS=64,NH=34;for(let j=0;j<=NH;j++)for(let i=0;i<=NS;i++){const a=i/NS*TAU,t=j/NH;p.push(Math.cos(a),t,Math.sin(a));o.push(0)}for(let j=0;j<NH;j++)for(let i=0;i<NS;i++){const a=j*(NS+1)+i,b=a+NS+1;ix.push(a,b,a+1,a+1,b,b+1)}
 const k0=p.length/3;for(let j=0;j<=6;j++)for(let i=0;i<=NS;i++){const a=i/NS*TAU,r=Math.max(.001,j/6);p.push(Math.cos(a)*r,1,Math.sin(a)*r);o.push(1)}for(let j=0;j<6;j++)for(let i=0;i<NS;i++){const a=k0+j*(NS+1)+i,b=a+NS+1;ix.push(a,a+1,b,a+1,b+1,b)}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('normal',new T.Float32BufferAttribute(p,3));g.setAttribute('oben',new T.Float32BufferAttribute(o,1));g.setIndex(ix);const s=kolben.saft=new T.Mesh(g,saftStoff());s.position.set(...C);s.name='Saft';s.frustumCulled=false;s.receiveShadow=true;G.add(s);
 // Glas
 const lg=new T.LatheGeometry(P.map(q=>new T.Vector2(q[0],q[1])),72);for(const [h,r] of [[true,21],[false,23]]){const x=new T.Mesh(lg,glasStoff(h));x.position.set(...C);x.renderOrder=r;x.name='Kolbenglas';G.add(x)}
 // Strahl im Hals
 const st=kolben.strahl=new T.Mesh(new T.CylinderGeometry(.075,.055,1,10,6,true).translate(0,.5,0),strahlStoff());st.position.set(C[0],C[1],C[2]);st.visible=false;st.name='Zulauf';G.add(st);
 // Glasrohr im Kupferrohr
 const R=stadt.info.rohr,[i0,i1]=stadt.info.rohrglas,ku=new T.CatmullRomCurve3(R.slice(i0,i1+1).map(q=>new T.Vector3(...q))),gr=new T.TubeGeometry(ku,8,.165,16);for(const [h,r] of [[true,21],[false,23]]){const x=new T.Mesh(gr,glasStoff(h,1.3));x.renderOrder=r;x.name='Glasrohr';G.add(x)}
 const ro=kolben.rohr=new T.Mesh(new T.TubeGeometry(ku,8,.118,12),st.material);ro.visible=false;ro.name='Saft im Rohr';G.add(ro);
 // Schaum am Hals, wenn der Kolben voll ist: Blasen quellen ueber den Rand
 const r=zufall(7),n=150,sm=new T.MeshStandardNodeMaterial({metalness:0,roughness:.25});sm.colorNode=vec3(.80,.95,.92);sm.emissiveNode=U.saft.mul(.5).add(.15).mul(U.lampen.mul(.35).add(himmelGrob(vec3(0,1,0)).mul(.22)).add(.02));
 const sb=kolben.schaum=new T.InstancedMesh(new T.IcosahedronGeometry(1,2),sm,n),SB=[...Array(n)].map((_,i)=>{const t=i/n,a=r()*TAU;if(t<.45){const q=Math.sqrt(r())*.78;return[Math.cos(a)*q,5.55+r()*1.9,Math.sin(a)*q,.10+r()*.16,r()*9]}const w=r()*1.35,q=.98;return[Math.cos(a)*Math.sin(w)*q*1.12,7.46+Math.cos(w)*.62-Math.max(0,w-1)*.9,Math.sin(a)*Math.sin(w)*q*1.12,.11+r()*.17,r()*9]});sb.position.set(...C);sb.frustumCulled=false;sb.visible=false;sb.castShadow=true;sb.name='Schaum';G.add(sb);
 // Lichtschein bei Nacht
 const hm=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending}),vU=varying(vec2(0),'vKoH');hm.vertexNode=Fn(()=>{const c=cameraViewMatrix.mul(vec4(vec3(C[0],C[1],C[2]).add(vec3(0,U.fuell.mul(.45),0)),1)).toVar();c.xy.addAssign(positionLocal.xy.mul(U.fuell.mul(.9).add(3.4)));c.z.addAssign(3);vU.assign(positionLocal.xy);return cameraProjectionMatrix.mul(c)})();
 hm.colorNode=Fn(()=>schein(U.saft.mul(pow(max(float(1).sub(length(vU)),0),2.4)).mul(U.lampen.mul(.10).add(U.k4.mul(U.lampen).mul(.16)))))();hm.ohneBewegung=true;const hs=kolben.schein=new T.Mesh(new T.PlaneGeometry(2,2),hm);hs.frustumCulled=false;hs.renderOrder=29;hs.name='Kolbenschein';G.add(hs);
 const M=new T.Matrix4(),Q=new T.Quaternion(),O=new T.Vector3(),Z=new T.Vector3(),farbe={ziel:new T.Color(),bis:-1,seit:0};
 kolben.setzen=(n,sofort)=>{kolben.n=n;kolben.ziel=kolben.pegel(n);if(sofort)U.fuell.value=kolben.ziel};
 kolben.faerben=(c,s=6)=>{farbe.ziel.setRGB(...c);farbe.bis=W.t+s;farbe.seit=W.t};
 let naechst=0;
 W.takt.push(dt=>{
  const h=U.fuell.value,d=kolben.ziel-h,an=d>.004;kolben.fluss.value+=klemm((an?1:0)-kolben.fluss.value,-dt*1.2,dt*1.6);const f=kolben.fluss.value;
  if(an&&f>.85)U.fuell.value=Math.min(kolben.ziel,h+dt*Math.max(.045,Math.min(.5,d*.22)));else if(d<0)U.fuell.value=kolben.ziel;
  s.visible=hs.visible=U.fuell.value>.02;st.visible=f>.25;ro.visible=f>.05;if(st.visible){const y=U.fuell.value-.05,l=7.0-y;st.position.y=C[1]+y+l*(1-sanft(.25,.8,f));st.scale.set(f,l*sanft(.25,.8,f),f)}
  const u=farbe.bis>W.t?Math.min(1,(W.t-farbe.seit)/1.2,(farbe.bis-W.t)/2.5):0;U.saft.value.copy(SAFT).lerp(farbe.ziel,klemm(u,0,1));
  U.schaum.value+=klemm(U.k4.value-U.schaum.value,-dt*.5,dt*.12);const sc=U.schaum.value;sb.visible=sc>.01;if(sb.visible){SB.forEach((b,i)=>{const t=klemm(sc*1.5-i/n*.5,0,1),w=Math.sin(W.t*1.3+b[4])*.03;sb.setMatrixAt(i,M.compose(O.set(b[0]*(1+w),b[1]+w*.8,b[2]*(1-w)),Q,Z.setScalar(Math.max(1e-4,b[3]*t*(1+Math.sin(W.t*2.1+b[4]*3)*.08)))))});sb.instanceMatrix.needsUpdate=true}
  if((an||sc>.5)&&W.t>naechst){naechst=W.t+2.5;kolben.klang?.('blubbern',O.set(C[0],C[1]+2,C[2]))}});
 kolben.setzen(0,true);
}

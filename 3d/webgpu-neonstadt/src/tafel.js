// Die grosse Tafel: 118 Kacheln, jede mit einem falschen und einem richtigen Platz, dazu ein Regler je Spalte. Bis Kapitel 3 haengt alles schief und dunkel, dann fliegt jede Kachel an ihren Platz
import * as T from 'three/webgpu';
import {Fn,vec3,vec4,float,min,attribute,varying,uv,dot,pow,clamp,reflect,normalize,positionWorld,cameraPosition,normalWorldGeometry,dFdx,dFdy,uniformArray} from 'three/tsl';
import {W,U,zufall,klemm} from './welt.js';
import {stadt,schild} from './stadt.js';
import {spiegel,spiegeln} from './spiegel.js';
import {himmelGrob} from './himmel.js';
import {nachtGlanz} from './raeume.js';
import {beiKapitel} from './geschichte.js';
const N=118,SCHIEF=.066,BOGEN=12;
export const tafel={regler:uniformArray(Array(19).fill(1),'float'),puls:-99,winkel:SCHIEF};   // regler[1..18] = Helligkeit je Spalte, 0 = die beiden Reihen darunter; puls = Zeitpunkt der letzten grossen Lichtwelle
// Eine Kachel mit Kantenlaenge 1, vorn abgeschraegt; uv zeigt auf ein Feld des Bilderbogens
export function kachelForm(){
 const p=[],n=[],q=[],ix=[],a=.5,b=.465,t=.07,h=.105,f=(e,nn)=>{const o=p.length/3;for(const v of e){p.push(...v);n.push(...nn);q.push(.5+v[0]*.9,.5-v[1]*.9)}ix.push(o,o+1,o+2,o,o+2,o+3)};
 f([[-b,-b,h],[b,-b,h],[b,b,h],[-b,b,h]],[0,0,1]);
 for(const [x,y] of [[1,0],[0,1],[-1,0],[0,-1]]){const c=(s,g,z)=>[(x-y*s)*g,(y+x*s)*g,z];f([c(-1,a,t),c(1,a,t),c(1,b,h),c(-1,b,h)],[x*.707,y*.707,.707]);f([c(-1,a,0),c(1,a,0),c(1,a,t),c(-1,a,t)],[x,y,0])}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('normal',new T.Float32BufferAttribute(n,3));g.setAttribute('uv',new T.Float32BufferAttribute(q,2));g.setIndex(ix);return g;
}
// kachel = Feld im Bogen (x, y), Regler; farbe = Familie; wert = an (0..1), Blitz. bild = einfache Fassung fuer das Spiegelbild im nassen Boden
export function kachelStoff(bild){
 const m=bild?new T.MeshBasicNodeMaterial():new T.MeshStandardNodeMaterial({metalness:0}),k=attribute('kachel','vec3'),w=attribute('wert','vec2'),fa=varying(attribute('farbe','vec3'),'vKaF'),feld=varying(k.xy,'vKaK'),an=varying(w.x.mul(tafel.regler.element(k.z.toInt())).add(w.y),'vKaA');
 const zeichen=()=>{const q=uv().add(feld).div(BOGEN).toVar();return schild.zeichen.sample(q).grad(dFdx(q),dFdy(q)).toVar()},matt=s=>vec3(.035,.035,.042).add(fa.mul(s.g.mul(.10))).add(s.r.mul(.16)),leucht=s=>fa.mul(s.g.mul(.70)).add(vec3(1,.96,.90).mul(s.r.mul(.85))).mul(an).mul(U.fensterHell.mul(2.7)),rest=vec3(.75,.68,.95).mul(U.lampen);
 if(bild){m.colorNode=Fn(()=>{const s=zeichen();return vec4(min(leucht(s).add(matt(s).mul(himmelGrob(normalize(normalWorldGeometry)).mul(.6).add(rest))),vec3(12)),1)})();return m}
 m.colorNode=Fn(()=>matt(zeichen()))();m.roughness=.22;
 m.emissiveNode=Fn(()=>{const s=zeichen(),V=normalize(positionWorld.sub(cameraPosition)),n=normalize(normalWorldGeometry),F=float(.04).add(pow(float(1).sub(clamp(dot(V,n).negate(),0,1)),5).mul(.7));return leucht(s).add(matt(s).mul(rest)).add(nachtGlanz(reflect(V,n)).mul(F))})();return m;
}
export const kachelFeld=Z=>[(Z-1)%BOGEN,Math.floor((Z-1)/BOGEN)];
const M=new T.Matrix4(),E=new T.Euler(),Q=new T.Quaternion(),O=new T.Vector3(),G=new T.Vector3(),weich=t=>t*t*(3-2*t);
export function tafelBau(szene){
 const I=stadt.info.tafel,r=zufall(11),g=kachelForm(),kn=[],fn=[];for(let z=1;z<=N;z++){kn.push(...kachelFeld(z),I.spalte[z-1]);fn.push(...I.farbe[z-1])}
 const wert=new T.InstancedBufferAttribute(new Float32Array(N*2),2);g.setAttribute('kachel',new T.InstancedBufferAttribute(new Float32Array(kn),3));g.setAttribute('farbe',new T.InstancedBufferAttribute(new Float32Array(fn),3));g.setAttribute('wert',wert);
 const netz=new T.InstancedMesh(g,kachelStoff(),N),bild=new T.InstancedMesh(g,kachelStoff(1),N);bild.instanceMatrix=netz.instanceMatrix;netz.instanceMatrix.setUsage(T.DynamicDrawUsage);for(const m of [netz,bild]){m.frustumCulled=false;m.matrixAutoUpdate=false}
 netz.name='Kacheln';bild.name='Spiegel Kacheln';netz.castShadow=true;netz.receiveShadow=true;szene.add(netz);spiegeln(bild,netz);tafel.netz=netz;
 // Anordnung nach 0, 1, 2 und 3 Kapiteln: erst alles durcheinander, dann sitzen die Alkalimetalle, dann Halogene und Edelgase, zuletzt alle
 const sorten=[[],[],[],[]],richtig=z=>I.spalte[z]===1&&z>0?1:I.spalte[z]>16?2:3;for(let z=0;z<N;z++)sorten[richtig(z)].push(z);
 const a0=[...Array(N).keys()];for(let i=N-1;i>0;i--){const j=Math.floor(r()*(i+1));[a0[i],a0[j]]=[a0[j],a0[i]]}
 const ordnung=[a0];for(let s=1;s<4;s++){const a=[...ordnung[s-1]];for(const z of sorten[s]){const j=a.indexOf(z);a[j]=a[z];a[z]=z}ordnung.push(a)}
 const schraeg=a0.map(()=>[r()<.34?Math.PI/2*(1+Math.floor(r()*3)):0,(r()-.5)*.22,r()]),stelle=(s,z)=>{const p=ordnung[s][z],ok=p===z&&richtig(z)<=s;return [I.platz[p][0],I.platz[p][1]-I.mitte,0,ok?0:schraeg[z][0]+schraeg[z][1]]};
 // Zustand je Kachel: jetzt = [u, v, w, Drehung], ziel, Start- und Flugzeit, an = Helligkeit
 const K=a0.map((_,z)=>({jetzt:stelle(0,z),von:null,nach:null,t0:0,d:1,an:0,soll:0,blitz:0}));let stufe=-1,uhr=0,kipp=0,laut=null;
 const setze=(z,u,v,w,rx,rz)=>{M.compose(O.set(u,v,w),Q.setFromEuler(E.set(rx,0,rz)),G.setScalar(I.c*.918));netz.setMatrixAt(z,M)};
 const brett=stadt.teile.tafel,B0=brett.matrix.clone(),brett2=spiegel.szene.getObjectByName('Spiegel '+brett.name),mitte=new T.Vector3(I.x,I.y,I.z),hin=new T.Matrix4().makeTranslation(mitte),her=new T.Matrix4().makeTranslation(mitte.clone().negate()),D=new T.Matrix4();
 const kippe=a=>{tafel.winkel=a;D.makeRotationZ(a);netz.matrix.multiplyMatrices(hin,D);bild.matrix.copy(netz.matrix);brett.matrix.copy(netz.matrix).multiply(her).multiply(B0);for(const m of [netz,bild,brett,brett2])m.matrixWorldNeedsUpdate=true;brett2.matrix.copy(brett.matrix)};
 beiKapitel((n,sicht)=>{const s=klemm(n,0,3),flug=sicht&&s>stufe&&stufe>=0;stufe=s;let nr=0;
  for(let z=0;z<N;z++){const k=K[z],ziel=stelle(s,z);k.soll=richtig(z)<=s?1:0;
   if(!flug){k.nach=null;k.jetzt=ziel;k.an=k.soll;setze(z,...ziel.slice(0,3),0,ziel[3])}
   else if(ziel.some((v,i)=>Math.abs(v-k.jetzt[i])>1e-4)){k.von=[...k.jetzt];k.nach=ziel;k.t0=(s===3?2.0:.6)+(s===3?.042:.22)*nr++;k.d=s===3?1.5+.5*schraeg[z][2]:1.7}}
  netz.instanceMatrix.needsUpdate=true;uhr=0;kipp=flug&&s===3?1:0;if(!kipp)kippe(s===3?0:SCHIEF)});
 tafel.glanz=z=>{K[z].blitz=.8};                                                                     // frisch poliert: die Kachel blitzt kurz auf
 W.takt.push(dt=>{uhr+=dt;let bewegt=false,hell=false;
  if(kipp){const t=uhr-.3,a=t<0?SCHIEF:SCHIEF*Math.exp(-1.9*t)*Math.cos(5.2*t);if(t>4){kipp=0;kippe(0)}else kippe(a)}
  for(let z=0;z<N;z++){const k=K[z];
   if(k.nach){const t=klemm((uhr-k.t0)/k.d,0,1);if(t>0){const w=weich(t),q=schraeg[z][2],h=Math.sin(Math.PI*t),a=k.von,b=k.nach;for(let i=0;i<4;i++)k.jetzt[i]=a[i]+(b[i]-a[i])*w;
     setze(z,k.jetzt[0],k.jetzt[1]+h*(q-.4)*2.2,h*(1.6+q*4.2),Math.PI*2*w*(q>.5?1:-1),k.jetzt[3]);bewegt=true;
     if(t>=1){k.jetzt=[...b];k.nach=null;setze(z,...b.slice(0,3),0,b[3]);if(k.soll){k.blitz=1;tafel.klick?.(z)}}}}
   if(!k.nach&&k.an!==k.soll){k.an=Math.abs(k.soll-k.an)<dt*3?k.soll:k.an+Math.sign(k.soll-k.an)*dt*3;hell=true}
   if(k.blitz>0){k.blitz=Math.max(0,k.blitz-dt*2.2);hell=true}
   if(hell||laut!==stufe){wert.array[z*2]=k.an;wert.array[z*2+1]=k.blitz*k.blitz*1.3}}
  if(hell||laut!==stufe){laut=stufe;wert.needsUpdate=true}if(bewegt)netz.instanceMatrix.needsUpdate=true;
  const R=tafel.regler.array,pu=W.t-tafel.puls;for(let s=0;s<19;s++){const welle=((W.t*3.4)%46)-s,ab=Math.abs((s||9.5)-9.5),fr=pu*7-ab;R[s]=.92+.26*Math.exp(-welle*welle/5)+(pu<9?1.6*Math.exp(-fr*fr/3)+.55*Math.exp(-Math.pow((pu*7-26)-ab,2)/4):0)}});
}

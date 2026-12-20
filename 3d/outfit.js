// Visual equipment from the 2D GEAR catalogue. No changes to progression.
function installOutfit(T, root, fabric, face){
 const items=[
  ["k_kappe","kopf","Forscher-Kappe","#2d6cdf"],
  ["k_bommel","kopf","Bommelmütze","#e8412c"],
  ["k_zyl","kopf","Zylinder","#1d2340"],
  ["k_hafen","kopf","Hafenmeister-Mütze","#ffffff"],
  ["k_helm","kopf","Bunsenbrenner-Helm","#ffd23f"],
  ["k_krone","kopf","Champion-Krone","#ffd23f"],
  ["b_schutz","brille","Schutzbrille",null],
  ["b_mono","brille","Lupen-Monokel",null],
  ["b_sonne","brille","Sonnenbrille",null],
  ["b_kompass","brille","Kompass-Brille",null],
  ["c_blau","kittel","Himmelblauer Kittel","#6fa8e8"],
  ["c_meer","kittel","Meeres-Kittel","#35c2c9"],
  ["c_tarn","kittel","Tarn-Kittel","#6b8e23"],
  ["c_funken","kittel","Funken-Kittel","#ff9800"],
  ["c_gold","kittel","Champion-Kittel","#ffd23f"],
  ["h_gummi","hand","Gummihandschuhe","#ffd23f"],
  ["h_glueck","hand","Glücks-Handschuhe","#1f9d55"],
  ["h_funken","hand","Funken-Handschuhe","#e8412c"],
  ["s_watt","schuhe","Watt-Stiefel","#ffd23f"],
  ["s_flitzer","schuhe","Flitzer-Turnschuhe","#e8412c"],
  ["s_gras","schuhe","Gras-Stiefel","#1f9d55"],
  ["s_rakete","schuhe","Raketen-Sneaker","#8e5bd9"],
  ["r_tasche","pack","Probentasche","#8d5a2b"],
  ["r_gross","pack","Großer Rucksack","#2d6cdf"],
  ["r_umhang","pack","Wandelmon-Umhang","#8e5bd9"],
  ["w_leucht","tool","Leuchtstab",null],
  ["w_magnet","tool","Hufeisenmagnet",null],
  ["w_pokal","tool","Duell-Pokal",null],
  ["w_kolben","tool","Goldener Erlenmeyerkolben",null],
  ["b_schweiss","brille","Schweißerbrille",null],
  ["h_hitze","hand","Hitzeschutz-Handschuhe","#c0c6d0"],
  ["w_loescher","tool","Mini-Feuerlöscher",null],
  ["k_feuerhelm","kopf","Feuerwehrhelm","#e8412c"],
  ["w_hammer","tool","Geologenhammer",null],
  ["c_leder","kittel","Lederschürze","#8d5a2b"],
  ["s_sicher","schuhe","Sicherheitsschuhe","#2b2b33"],
  ["r_lampe","pack","Grubenlampe","#ffd23f"],
  ["b_spektro","brille","Spektral-Brille",null],
  ["h_nitril","hand","Nitrilhandschuhe","#6a3ae0"],
  ["r_pse","pack","Periodensystem-Rucksack","#8e5bd9"],
  ["w_neon","tool","Neon-Leuchtstab",null],
  ["b_lupe","brille","Kristall-Lupenbrille",null],
  ["c_salz","kittel","Salzsieder-Kittel","#f6c9d8"],
  ["s_spikes","schuhe","Spike-Stiefel","#7fc3ef"],
  ["h_kristall","hand","Kristall-Handschuhe","#d88aa8"],
  ["h_isolier","hand","Isolier-Handschuhe","#e0a800"],
  ["s_gummi","schuhe","Gummistiefel","#1f9d55"],
  ["r_akku","pack","Akku-Rucksack","#1f9d55"],
  ["r_volta","pack","Volta-Umhang","#e0a800"],
  ["k_wolke","kopf","Wolkenmütze","#e6eef6"],
  ["b_3d","brille","3D-Brille",null],
  ["w_ballon","tool","Ballon-Modell",null],
  ["c_aqua","kittel","Quellwasser-Kittel","#7fc3ef"],
  ["k_bade","kopf","Badekappe","#2d8fe0"],
  ["b_tauch","brille","Taucherbrille",null],
  ["w_pipette","tool","Pipette",null],
  ["c_indi","kittel","Indikator-Kittel","#7cc242"],
  ["k_bau","kopf","Bauhelm","#ffd23f"],
  ["b_klima","brille","Klimabrille",null],
  ["w_baukasten","tool","Molekülbaukasten",null],
  ["c_recy","kittel","Recycling-Kittel","#1f9d55"]
 ];
 const node=name=>root.getObjectByName(name), head=node('Head'),bag=node('Bag');
 const key='stoffmon.outfit.v1', worn={}, added=[], original=new Map();
 const slots={kopf:'Kopf',brille:'Brille',kittel:'Kittel',hand:'Hände',schuhe:'Schuhe',pack:'Rücken',tool:'Werkzeug'};
 const navy='#182846',gold='#ffbc35',ice='#91f4ff',white='#fff4dc',red='#ed422f';
 const rgb=c=>[1,3,5].map(i=>parseInt(c.slice(i,i+2),16)/255);
 // Use the same pigment and finish attributes as the animated model in both renderers.
 function add(parent,geo,c,x,y,z,k=0){
  const n=geo.attributes.position.count,colors=new Float32Array(3*n),v=rgb(c);
  for(let i=0;i<n;i++)colors.set(v,3*i);
  geo.setAttribute('pigment',new T.BufferAttribute(colors,3));
  geo.setAttribute('finish',new T.BufferAttribute(new Float32Array(n).fill(k),1));
  const o=new T.Mesh(geo,fabric);
  parent.add(o);o.position.set(x,y,z);added.push(o);return o;
 }
 const oval=(p,c,x,y,z,a,b=a,d=a,k=0)=>add(p,new T.SphereGeometry(1,24,16).scale(a,b,d),c,x,y,z,k);
 const block=(p,c,x,y,z,a,b,d,k=0)=>add(p,new T.BoxGeometry(a,b,d),c,x,y,z,k);
 const drum=(p,c,x,y,z,r,h,top=r,k=0)=>add(p,new T.CylinderGeometry(top,r,h,32),c,x,y,z,k);
 const hoop=(p,c,x,y,z,r,w)=>add(p,new T.TorusGeometry(r,w,8,32),c,x,y,z,4);
 const sides=[-1,1];
 // The stock goggles are part of Head, with leather/metal/glass finishes above the eyes.
 const full=head.geometry.index,attr=head.geometry.attributes,plain=[];
 for(let i=0;i<full.count;i+=3){
  const a=full.getX(i);
  if(attr.finish.getX(a)<3||attr.position.getY(a)<.138)plain.push(a,full.getX(i+1),full.getX(i+2));
 }
 const bare=new T.BufferAttribute(new Uint16Array(plain),1);
 function dye(name,c,test){
  const {pigment,finish,position}=node(name).geometry.attributes;
  if(!original.has(pigment))original.set(pigment,pigment.array.slice());
  const v=rgb(c);
  for(let i=0;i<pigment.count;i++){
   const r=pigment.getX(i),g=pigment.getY(i),b=pigment.getZ(i);
   if(test(finish.getX(i),r,g,b,position.getY(i))){
    const light=.56+.47*Math.max(r,g,b);
    pigment.setXYZ(i,...v.map(x=>x*light));
   }
  }
  pigment.needsUpdate=true;
 }
 function hat(id,c){
  const p=head;
  if(id==='k_krone'){
   drum(p,c,0,.323,-.012,.202,.065,.209,4);
   for(let j=0;j<10;j++){
    const a=j*Math.PI/5,x=Math.sin(a),z=Math.cos(a);
    drum(p,c,x*.194,.399,z*.194-.012,.062,.123,.003,4);
    oval(p,j%2?ice:red,x*.211,.326,z*.211-.012,.021,.027,.021,5);
    oval(p,gold,x*.194,.46,z*.194-.012,.014);
   }
   return;
  }
  if(id==='k_zyl'){
   drum(p,c,0,.34,-.012,.177,.205,.191);
   drum(p,navy,0,.248,-.012,.247,.022);
   drum(p,red,0,.286,-.012,.185,.049);
   block(p,gold,0,.289,.174,.059,.042,.01,4);return;
  }
  oval(p,c,0,.25,-.016,.215,.176,.223);
  if(['k_bommel','k_wolke'].includes(id)){
   drum(p,white,0,.262,-.016,.222,.056,.222);
   oval(p,white,0,.445,-.016,.054);
   if(id==='k_wolke')for(const s of sides)oval(p,white,s*.05,.428,-.016,.041);
  }else if(id!=='k_bade'){
   const cap=['k_hafen','k_kappe'].includes(id);
   if(cap)oval(p,id==='k_hafen'?navy:c,0,.236,.171,.171,.018,.137);
   else drum(p,c,0,.241,-.012,.244,.022,.225);
   if(id==='k_bau')block(p,c,0,.391,0,.046,.09,.241);
   if(id==='k_helm'){oval(p,navy,0,.31,.198,.06);oval(p,ice,0,.31,.225,.041,.041,.04,6)}
   else{
    oval(p,navy,0,.313,.191,.047,.05,.014);
    hoop(p,gold,0,.313,.207,.029,.006);
    oval(p,id==='k_feuerhelm'?red:ice,0,.313,.207,.014);
   }
  }
 }
 function glasses(id){
  const single=['b_mono','b_lupe'].includes(id), frame=single||id==='b_kompass'?gold:id==='b_3d'?white:id==='b_tauch'?ice:navy;
  if(!single)block(head,frame,0,.131,.163,.061,.014,.015);
  for(const s of single?[1]:sides){
   const x=s*.065;
   hoop(head,frame,x,.124,.163,.052,id==='b_tauch'||id==='b_schweiss'?.013:.008);
   block(head,frame,s*.125,.129,.125,.014,.016,.113).rotation.y=-s*.53;
   const lens={b_sonne:navy,b_schweiss:'#10463e',b_spektro:s<0?'#ab44dd':'#ff9222',b_3d:s<0?red:'#225df0',b_klima:'#14798a'}[id];
   if(lens)oval(head,lens,x,.124,.163,.051,.05,.012,5);
   oval(head,white,x-.018,.149,.177,.014,.004,.004,6).rotation.z=.62;
   if(id==='b_lupe')block(head,gold,.12,.068,.158,.014,.068,.015).rotation.z=.64;
   if(id==='b_kompass')drum(head,red,x,.17,.176,.011,.029,0);
   if(id==='b_mono')for(let i=0;i<7;i++)oval(head,gold,.114,.104-i*.014,.157,.005);
  }
 }
 function pack(id,c){
  if(id==='r_umhang'||id==='r_volta'){
   bag.visible=false;
   for(let i=-5;i<=5;i++){
    const band=block(node('Torso'),Math.abs(i)===5?gold:c,i*.042,.03,-.256+.005*Math.abs(i),.064,.777-.004*i*i,.027);
    band.rotation.x=.313;band.rotation.z=i*.026;
   }
   block(node('Torso'),white,0,.04,-.291,.133,.133,.016,4).rotation.z=.785;
   return;
  }
  dye('Bag',c,k=>k===0||k===3);
  if(id==='r_gross')bag.scale.setScalar(1.13);
  if(id==='r_tasche')bag.scale.setScalar(.81);
  if(id==='r_lampe'){hoop(bag,navy,0,-.17,-.278,.092,.019);oval(bag,white,0,-.17,-.28,.083,.083,.04,6)}
  if(id==='r_pse')for(let i=0;i<12;i++)block(bag,[red,ice,gold][i%3],(i%4-1.5)*.05,-.12-Math.floor(i/4)*.05,-.274,.042,.042,.016);
  if(id==='r_akku'){
   block(bag,navy,0,-.18,-.27,.152,.227,.03);
   for(let i=0;i<4;i++)block(bag,ice,0,-.25+i*.048,-.29,.125,.033,.014,6);
  }
 }
 function tool(id){
  const p=node('HandR'),x=-.054,z=.034,y=-.103;
  const shaft=(c,r,h)=>drum(p,c,x,y,z,r,h);
  switch(id){
   case 'w_magnet':
    add(p,new T.TorusGeometry(.081,.026,10,26,Math.PI),red,x,y+.086,z).rotation.z=Math.PI;
    for(const s of sides){drum(p,red,x+s*.081,y+.134,z,.026,.1);drum(p,white,x+s*.081,y+.203,z,.026,.04)}break;
   case 'w_pokal':
    shaft(gold,.02,.22);drum(p,navy,x,y-.107,z,.076,.033);
    drum(p,gold,x,y+.151,z,.029,.132,.096,4);
    for(const s of sides)hoop(p,gold,x+s*.082,y+.163,z,.044,.009);break;
   case 'w_kolben':
    shaft(gold,.032,.205);drum(p,gold,x,y-.132,z,.096,.155,.029,4);drum(p,white,x,y+.108,z,.044,.024);break;
   case 'w_loescher':
    shaft(red,.074,.29);shaft(white,.075,.088);oval(p,red,x,y+.136,z,.074,.055,.074);
    block(p,navy,x,y+.204,z,.042,.039,.159);break;
   case 'w_hammer':
    shaft('#925331',.022,.377);block(p,navy,x,y+.185,z,.076,.075,.244);
    block(p,white,x,y+.185,z+.119,.081,.082,.033,4);break;
   case 'w_ballon':
    shaft(white,.005,.453);oval(p,red,x,y+.328,z,.112,.148,.112,5);break;
   case 'w_pipette':
    shaft(ice,.017,.333);oval(p,red,x,y+.17,z,.042,.068,.042);
    drum(p,ice,x,y-.19,z,.005,.055,.017);break;
   case 'w_baukasten':
    shaft(navy,.013,.27);block(p,white,x,y+.136,z,.212,.018,.018);
    oval(p,red,x,y+.136,z,.059);
    for(const s of sides)oval(p,s<0?ice:white,x+.106*s,y+.136,z,.044);break;
   default:
    shaft(navy,.025,.225);drum(p,id==='w_neon'?'#43ffb6':'#dc83ff',x,y+.202,z,.023,.24,.023,6);
    drum(p,gold,x,y+.094,z,.034,.029);
  }
 }
 function apply(){
  for(const o of added){o.removeFromParent();o.geometry.dispose()}
  added.length=0;
  for(const [a,base] of original){a.array.set(base);a.needsUpdate=true}
  head.geometry.setIndex(worn.kopf||worn.brille?bare:full);
  bag.visible=true;bag.scale.setScalar(1);
  for(const [id,slot,,c] of items){
   if(worn[slot]!==id)continue;
   if(slot==='kopf')hat(id,c);
   if(slot==='brille')glasses(id);
   if(slot==='pack')pack(id,c);
   if(slot==='tool')tool(id);
   if(slot==='kittel')for(const name of ['Torso','ArmR','ArmL'])dye(name,c,(k,r,g,b)=>k===0&&r>g&&b>.34);
   for(const s of ['L','R']){
    if(slot==='hand')dye('Hand'+s,c,k=>k===1||k===3);
    if(slot==='schuhe'){
     const boot=node('Boot'+s);
     dye(boot.name,c,(k,r,g,b,h)=>k===3||k===0&&h>-.06);
     if(id==='s_spikes')for(let i=0;i<3;i++)drum(boot,white,0,-.108,i*.086-.04,.006,.029,.021,4);
     if(id==='s_gummi')drum(boot,c,0,.113,-.012,.084,.085,.089);
     if(id==='s_rakete'){oval(boot,navy,0,.031,-.098,.057);oval(boot,ice,0,.031,-.13,.038,.038,.03,6)}
    }
   }
  }
 }
 const panel=document.createElement('div');
 panel.id='outfit';
 panel.innerHTML=`<style>
 #outfit{position:absolute;left:16px;top:76px;width:224px;pointer-events:auto;background:#10293ff0;border:1px solid #ffffff50;border-radius:20px;padding:12px;box-shadow:0 6px 20px #12294235}
 #outfit b{color:#ffd47d;font-size:15px}
 #outfit select{display:block;width:100%;margin-top:8px;cursor:pointer;background:#22435a;color:white;font:600 14px system-ui;border:1px solid #ffffff50;padding:8px;border-radius:10px;touch-action:manipulation}
 #outfit select:last-child{background:#ffda87;color:#142d42}
 @media(max-width:850px) and (orientation:portrait){
 #outfit{top:auto;bottom:calc(79px + env(safe-area-inset-bottom));left:50%;transform:translateX(-50%);width:min(420px,96vw);padding:8px;display:grid;grid-template-columns:35% minmax(0,1fr);gap:5px}
 #outfit b{grid-column:span 2;text-align:center;font-size:12px}
 #outfit select{margin:0;padding:7px 3px;font-size:13px}
 }
 @media(orientation:landscape) and (max-width:850px){#outfit{width:29vw;left:8px;top:60px;padding:8px}#outfit select{font-size:12px;padding:6px 2px}}
 #studio #outfit[hidden]{display:none}
 </style><b>Ausrüstung</b><select aria-label="Ausrüstungsplatz"></select><select aria-label="Gegenstand"></select>`;
 document.getElementById('studio').append(panel);
 const [slot,pick]=panel.querySelectorAll('select');
 for(const [id,title] of Object.entries(slots))slot.add(new Option(title,id));
 const inventoryKey='stoffmon.funde.v1';
 const inventory=new Set(), catalogue=new Map(items.map(row=>[row[0],row]));
 const counter=panel.querySelector('b');
 function refresh(){
  counter.textContent='Ausrüstung · '+inventory.size+'/'+items.length;
  pick.replaceChildren(new Option('Standard',''));
  for(const [id,s,name] of items)if(s===slot.value&&inventory.has(id))pick.add(new Option(name,id));
  if(pick.options.length===1){
   const hint=new Option('Noch kein Fund','none');hint.disabled=true;pick.add(hint);
  }
  pick.value=worn[slot.value]||'';
 }
 function read(key){
  try{return JSON.parse(localStorage.getItem(key))}catch{return null}
 }
 function write(key,data){
  try{localStorage.setItem(key,JSON.stringify(data))}catch{}
 }
 function load(){
  const saved=read(key),found=read(inventoryKey);
  inventory.clear();
  if(Array.isArray(found))for(const id of found)if(catalogue.has(id))inventory.add(id);
  // Keep the last outfit worn before discovery was introduced.
  for(const s in slots){
   const id=saved?.[s];
   worn[s]=catalogue.get(id)?.[1]===s?id:'';
   if(worn[s])inventory.add(id);
  }
  if(!Array.isArray(found)&&inventory.size)write(inventoryKey,[...inventory]);
  apply();refresh();
 }
 panel.hasItem=id=>inventory.has(id);
 panel.itemCount=()=>inventory.size;
 panel.findItems=ids=>{
  const fresh=ids.filter(id=>catalogue.has(id)&&!inventory.has(id));
  if(!fresh.length)return '';
  for(const id of fresh)inventory.add(id);
  write(inventoryKey,[...inventory]);refresh();
  return '<article><b>Neue Ausrüstung</b><br>'+fresh.map(id=>catalogue.get(id)[2]).join('<br>')+'</article>';
 };
 panel.wearItems=ids=>{
  for(const id of ids)if(inventory.has(id))worn[catalogue.get(id)[1]]=id;
  apply();refresh();write(key,worn);
 };
 slot.onchange=()=>{refresh();face(slot.value)};
 pick.onchange=()=>{
  if(pick.value&&!inventory.has(pick.value))return;
  worn[slot.value]=pick.value;apply();face(slot.value);
  write(key,worn);
 };
 panel.onkeydown=e=>e.stopPropagation();
 window.addEventListener('storage',e=>{if(!e.key||e.key===key||e.key===inventoryKey)load()});
 load();
 return panel;
}

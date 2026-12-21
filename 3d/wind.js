// Wind: Bäume, Büsche und Gras wiegen sich sanft. Wird in welt.html, kolbenhausen.html und salzhafen.html eingesetzt
// (direkt nach dem Bau des Malmaterials "painted"). Je höher ein Blatt über dem Boden, desto stärker schwingt es.
painted.uniforms.wind={value:0};
painted.vertexShader=painted.vertexShader.replace('attribute vec3 dye;','attribute vec3 dye;attribute float sway;uniform float wind;')
 .replace('vec4 eye=modelViewMatrix*vec4(position,1.);','vec3 q=position;if(sway>0.){float s=sin(wind*1.5+position.x*.31+position.z*.23)+.35*sin(wind*3.9+position.x*1.3+position.y);q.x+=sway*.075*s;q.z+=sway*.055*cos(wind*1.2+position.z*.37+position.x*.13);}vec4 eye=modelViewMatrix*vec4(q,1.);');
// Schwinggewicht je Ecke für alle Teile der Art "leaf" (große Hügel ausgenommen)
function windSway(g,p){
 let sw=null;
 for(const [kind,a,b] of g.spans){
  if(kind!=='leaf')continue;
  let lo=1e9,hi=-1e9;for(let v=a;v<b;v++){const y=p[v*3+1];if(y<lo)lo=y;if(y>hi)hi=y}
  if(hi-lo>9)continue;
  for(let v=a;v<b;v++){let gy=lo;try{gy=Math.min(H(p[v*3],p[v*3+2]),lo)}catch(e){}
   const h=p[v*3+1]-gy;if(h<.2)continue;(sw||(sw=new Float32Array(p.length/3)))[v]=Math.min(1.5,Math.pow(h/3,1.4))}}
 return sw}
function windTakt(t){painted.uniforms.wind.value=t}

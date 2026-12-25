"""Setzt 3d/welt12_leben.js in Kolbenhausen (Welt 1) und Salzhafen (Welt 2) ein.

Beide Seiten werden von Hand gepflegt (kein Bauplan wie bei welt.html). Alles, was dieses Skript einsetzt,
steht zwischen den Marken /*L12*/ und /*/L12*/. Vor dem Einsetzen wird alles Alte zwischen diesen Marken
entfernt; das Skript kann also nach jeder Änderung an welt12_leben.js erneut laufen:

    python3 3d/einbau_welt12.py
"""
import os, re

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEIL = open(os.path.join(R, '3d', 'welt12_leben.js'), encoding='utf8').read().split('//---TEIL ')
WIND = open(os.path.join(R, '3d', 'wind.js'), encoding='utf8').read()
TEIL = {t[0]: t.split('\n', 1)[1] for t in TEIL if t and t[0] in '123'}
M = lambda s: '/*L12*/' + s + '/*/L12*/'


def einbau(datei, w):
    p = os.path.join(R, '3d', datei)
    h = open(p, encoding='utf8').read()
    h = re.sub(r'/\*L12\*/.*?/\*/L12\*/', '', h, flags=re.S)

    def vor(anker, text):
        nonlocal h
        assert h.count(anker) == 1, (datei, anker, h.count(anker))
        h = h.replace(anker, M(text) + anker)

    def nach(anker, text):
        nonlocal h
        assert h.count(anker) == 1, (datei, anker, h.count(anker))
        h = h.replace(anker, anker + M(text))

    # Teil 1: Dateien laden (im async-Teil vor dem Aufbau der Szene)
    vor('const fogCode=', 'const W12=%d;\n' % w + TEIL['1'])
    # Teil 2: Boden und Bäume, bevor die Landschaft gebaut wird
    vor('function landColor(x,z,y){', TEIL['2'])
    nach('function landColor(x,z,y){', "if(BODEN12&&!landColor.roh){landColor.roh=1;const c0=landColor(x,z,y);landColor.roh=0;return boden12Farbe(x,z,y,c0)}")
    nach("o.userData.skyPaint=key==='sky';S.add(o);", "if(key!=='sky')boden12Split(o,g);")
    nach('function tree2(x,z,h,palette=foliage,arms=5,clumps=4,leaves=8){', "if((palette===foliage||palette===spring)&&baum12(x,z,h,palette===spring))return [];")
    nach('function pine(x,z,h,snowy=true){', "if(nadel12(x,z,h,snowy))return;")
    nach('function lamp(x,z){', "if(umg12('laterne',x,z,{rot:0})){obstacles.push([x,z,.18]);return}")
    # Steuerkreis und Aktionsknopf auf Touch-Geräten (iPad) größer (CSS-Kommentar-Marken sind gültig)
    nach('#use{bottom:24px;right:24px}', '@media(pointer:coarse) and (min-width:681px) and (min-height:521px){#pad{width:150px;height:150px;left:20px;bottom:20px}#stick{width:62px;height:62px}#use{width:116px;height:116px;font-size:17px}}')
    # Wind: Bäume und Büsche wiegen sich (gleiche Datei wie in welt.html)
    vor('painted.color=new T.Color(0xffffff);', WIND)
    nach("geo.setAttribute('position',new T.BufferAttribute(p,3));geo.setAttribute('dye',new T.BufferAttribute(col,3));", "{const sw=windSway(g,p);if(sw)geo.setAttribute('sway',new T.BufferAttribute(sw,1))}")
    nach('function animateWorld(t){', 'windTakt(t);')
    # Namen erst in der Nähe zeigen: Leute 10 m, Schilder und Türen 7 m
    nach('let v=tagPoint.set(a.x,a.y+a.top+(a.lift||0),a.z).project(camera),hide=', "d>(a.see>=100?a.see:Math.min(a.see,a.kind==='sign'||a.kind==='door'?7:10))||")
    # Teil 3: Tiere, Wolken, Effekte (Forscher, Leute und Hindernisse stehen schon)
    vor('function valid(x,z){', TEIL['3'])
    nach('function animateWorld(t){', 'if(leben12Fn)leben12Fn(t);')
    # Grafik-Stufen, Leuchten, Farbstimmung, Gras (gleiche Datei wie in welt.html); Aufrufe erst, wenn grafik.js gelaufen ist
    vor('function valid(x,z){', open(os.path.join(R, '3d', 'grafik.js'), encoding='utf8').read())
    nach('R.setRenderTarget(compositor.buffer);R.render(S,camera);', 'if(window.GFX_BEREIT)gfxBloom();')
    nach('function paint(){', 'if(window.GFX_BEREIT)gfxMessen(performance.now());')
    nach('compositor.buffer.setSize(v.x,v.y);', 'if(window.GFX_BEREIT)gfxFit();')
    nach('function animateWorld(t){', 'if(window.GFX_BEREIT)gfxGrasTakt();')
    # Leute gehen umher und setzen sich auf Bänke (gleiche Datei wie in welt.html)
    vor('function valid(x,z){', open(os.path.join(R, '3d', 'leute.js'), encoding='utf8').read())
    vor('near=null;let best=', 'leuteSchritt(dt);')
    nach("else if(a.kind==='npc'){let w=(", 'a.blick!=null?a.blick:')
    if w == 1:
        nach('\n if(d<5&&', '!a.pose&&')
        nach('if(d<27)v.animate(dt,', 'a.pose?a.pose:')
    else:
        nach('if(f.npc){const within=', '!f.a.pose&&')
        nach('f.near=within;f.play(dt,', 'f.a.pose?f.a.pose:')
    # Effekte aus dem Spiel melden
    nach("sfx('catch');", "try{window.FX12&&window.FX12('fang')}catch(e){}")
    nach('function toast(t) {', "try{window.FX12&&window.FX12('toast',t)}catch(e){}")
    if w == 1:
        nach("a.done=a.gone=true;a.g.visible=false;a.tag.hidden=true;Labor.sfx('item');", "fx12('glitzer',a.x,H(a.x,a.z)+.8,a.z);")
        nach("let [n,look]=STOFFE[a.id];Labor.sfx('item');", "fx12('glitzer',a.x,H(a.x,a.z)+.8,a.z);")
    open(p, 'w', encoding='utf8').write(h)
    print(datei, 'eingesetzt')


einbau('kolbenhausen.html', 1)
einbau('salzhafen.html', 2)

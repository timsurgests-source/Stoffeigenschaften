"""Rebuild level 3 forms with Blender 4.3 from the sibling Stoffmon builders.
blender -b -t 3 --python-exit-code 1 -P build_entwicklungen.py -- ./out
Optional arguments after output directory select individual evolved names.
"""
import sys, hashlib, tempfile
from pathlib import Path
from math import sin, cos, pi, tau
from mathutils import Vector as V

HERE=Path(__file__).resolve().parent
BASE=dict(zip('flammdor tropfaron magnetron brockaton voltarion frostaria zitronix laugolia flaumara kristallon atomaxis'.split(),
              'flammi tropfi magnetix brocki voltaro frosti zitrolli laugo flaumi kristallo atomion'.split()))
HASHES={
    'belohnungen':'0c786bbe0af896a911cba4c7dd806c3b8088be28f62f398b9293e720652eec2c',
    'brocki':'10a1fede249a7d936b943463557c3741cbd0c4055d523b0171bebe7b14b37095',
    'flammi':'38439ad6b8a578e6a43b4edab67275839136b7d77f8d3a9d7aca2a9988b37a93',
    'flaumi':'8d771561d2e4d7871e47e908b79130ee6bea7cadb47242a760fb10b3f2b2330e',
    'magnetix':'b50d2f0d846334f18764b212287207c6adddd2bf4579bae997e672d39d81b9bc',
    'quartet':'8d7a1d1d00d493cf34835799878c23c908c02f88e7ada727307147dfa83eebbd',
    'seltenheit':'9f4a518c62ac631e9c4d56f983fe3b9617c1faa66d2bbfad1a5f8fd4aef9fc07',
    'tropfi':'4de999b13dbb9597e3c476f8f02fa5d7ecc669df1e465a14a34ec709baa43be9',
}

def source(key):
    path=HERE/('build_'+key+'.py')
    code=path.read_text(encoding='utf8')
    if hashlib.sha256(code.encode()).hexdigest()!=HASHES[key]:
        raise ValueError('Check updated mesh interface in '+str(path))
    return code

def evolve(name,e):
    part,tube,oval,rot,box,mix,rgb=[e[k] for k in ('part','tube','oval','rot','softbox','mix','rgb')]
    Z=V((0,0,1))
    def brush(lo,hi,pts,depth=.68,k=3,n=12):
        tube(lo,pts,2,k,n,4,Z,depth,paint=lambda c,p,a,t,j:mix(lo,hi,t))
    def jewel(c,p,r,angle=0,k=5):
        oval(c,p,r,k,6,4,rot(0,0,angle))
    def ring(c,x,y,z,w,h,r,k=4):
        tube(c,[(x+w*cos(tau*j/48),y+h*sin(tau*j/48),z) for j in range(48)],r,k,8,1,Z,1,True)
    # Widen the existing gesture silhouettes around the original joint pivots.
    for joint,g in e['bone'].items():
        if joint.startswith('Nut'):
            j=int(joint[3:])
            delta=V(((1 if j%2 else -1)*(78-16*j),274+17*j,0))
            g['pivot']+=delta
            for p in g['v']:p+=delta
        if joint.startswith(('Arm','Flipper','Fist','Wing','Leaf','Curl','Ear')):
            for p in g['v']:
                d=p-g['pivot']
                p.x+=d.x*(.18 if joint.startswith('Curl') else .09)
                p.y+=d.y*.12
                if joint.startswith('Curl'):p.z+=d.z*.18
    for s in (-1,1):
        side=str(s)
        part('Float')
        if name=='flammdor':
            # Paired fire plumes with a second hot filament, attached to the wrists.
            part('Arm'+side)
            for j in range(2):
                x=704-111*j
                brush('ffad09','de1432',[(s*429,-99,32,49),(s*560,-9,-18,99),
                      (s*x,142+94*j,-58,78),(s*(x-39),282+104*j,-42,41),
                      (s*(x+3),370+98*j,-21,2)],.82,6)
                brush('ffed56','ff7413',[(s*471,-94,89,13),(s*564,-9,73,47),
                      (s*x,142+94*j,12,30),(s*(x-25),236+94*j,4,2)],.45,6)
            part('Blaze')
            brush('ed2a16','ffb305',[(s*217,37,-160,124),(s*405,280,-151,112),
                  (s*444,482,-134,71),(s*359,678,-113,2)],.83,6)
            brush('c12519','f84711',[(s*44,-257,314,3),(s*134,-233,301,17),(s*238,-173,277,2)],.52,6)
        elif name=='tropfaron':
            part('Flipper'+side)
            for j in range(3):
                x=769-64*j
                y=218-158*j
                brush('005bbf','72fcff',[(s*381,-60,-5,37),(s*518,y*.26-66,0,66),
                      (s*(x-115),y-70,16,56),(s*x,y,26,2)],.55,5)
                brush('37d3ff','e2ffff',[(s*450,-57,41,6),(s*(x-115),y-70,49,11),(s*(x-36),y-25,46,2)],.48,6)
            part('Water')
            brush('0970e3','59edff',[(s*241,109,-92,71),(s*342,296,-118,100),
                  (s*309,467,-105,68),(s*386,558,-72,39),(s*444,524,-22,4)],.82,5)
            oval('7cffff',(s*453,475,-9),29,5)
        elif name=='magnetron':
            c='ee243f' if s<0 else '1467eb'
            # Side yokes with paired induction coils.
            tube(c,[(372*s,0,0),(516*s,-88,-36),(633*s,-60,-19),(652*s,92,0)],68,3,14,4)
            for j in range(4):
                box('ffa935',(s*652,62+j*24,0),(82,10,82),6,4,power=.86)
            box('bce6ff',(s*652,201,0),(81,61,83),18,4)
            box('57ffa2',(s*652,269,0),(72,9,71),6,6)
            brush('115751','8bffbd',[(s*324,572,-59,6),(s*237,669,-58,11),(s*175,619,-58,7),(s*88,700,-58,1)],.84,6)
        elif name=='brockaton':
            part('Fist'+side)
            box('975034',(s*551,144,-2),(171,100,154),48,0,rot(0,0,-s*.23),.47,12)
            for j in range(3):
                jewel('38d9ff',(s*(463+j*88),246-29*j,18),(64,161-23*j,77),-s*(.22+.29*j))
            part('Float')
            for j in range(2):
                jewel('24bada',(s*(281+118*j),386-94*j,-99),(115,299-54*j,118),-s*(.49+j*.36))
            box('774333',(s*335,163,-92),(160,129,160),54,0,rot(0,0,-s*.4),.52,10)
        elif name=='voltarion':
            part('Wing'+side)
            for j in range(3):
                x=858-j*78
                y=552-j*158
                brush('182b59','344688',[(s*251,-13,-132,59),(s*490,y*.44,-190,102),
                      (s*(x-107),y-143,-219,70),(s*x,y,-203,1)],1.05,0)
                brush('fc7018','ffef30',[(s*431,y*.41,-77,14),(s*(x-166),y-182,-128,44),
                      (s*(x-177),y-128,-127,26),(s*(x-39),y-55,-149,2)],.48,6)
            part('Head')
            brush('fe8212','fff737',[(s*115,266,-48,66),(s*244,425,-93,64),(s*342,626,-203,3)],.78)
        elif name=='frostaria':
            part('Tail')
            for j in range(2):
                x=716 if j==0 else 367
                y=414 if j==0 else 740
                tube('c2faff',[(0,-147,-340,71),(s*238,-48,-546,133),(s*x*.83,y*.34,-605,143),
                     (s*x,y*.77,-568,104),(s*(x-50),y,-471,2)],2,0,14,5,V((0,1,0)),.93,
                     paint=lambda c,p,a,t,j:mix('2352cb','a4f6ff',1.45*t) if t<.69+.06*sin(5*a) else rgb('f3fbff'))
            part('Head')
            for j in range(3):
                brush('659ce4','f3ffff',[(s*230,-64,267,47),(s*347,-97+j*67,235,66),
                      (s*(465+23*j),-64+81*j,166,2)],1.04,0)
            jewel('91f5ff',(s*149,291,353),(32,76,37),-s*.52)
        elif name=='zitronix':
            part('Leaf'+side)
            for j in range(2):
                x,y=607-j*76,358+j*176
                brush('075d4a','b9f533',[(s*58,276,-55,31),(s*269,y-110,-123,91),
                      (s*(x-135),y-67,-93,96),(s*x,y,-61,2)],.56,0)
                brush('58c236','eaff93',[(s*111,291,-11,5),(s*(x-136),y-67,-36,10),(s*(x-33),y-13,-40,1)],.74,6)
            part('Arm'+side)
            for j in range(3):
                oval('fff9da',(s*(468+38*cos(j*2.094)),-58+38*sin(j*2.094),202),(34,31,20))
            jewel('279bef',(s*468,-58,224),(25,31,15),0,6)
        elif name=='laugolia':
            # Bell frills and long curled sensory tentacles.
            for j in range(3):
                brush('6526ba','faabff',[(s*196,87,-100,84),(s*341,221-j*96,-104,87),
                      (s*(494-j*17),371-j*132,-87,2)],.66,5)
            path=[(s*228,-114,-37,74),(s*456,-146,-47,64),(s*664,-42,-6,51),
                  (s*650,134,30,39),(s*552,137,43,22),(s*553,85,55,8)]
            brush('4532c6','85ffff',path,.85,5)
            for j in range(3):
                oval('a1ffef',(s*(663-8*j),4+47*j,43+9*j),13-j*2,6)
            part('Foam')
            oval('84faff',(s*238,508,0),45,5)
        elif name=='flaumara':
            part('Wing'+side)
            for j in range(3):
                x=790-j*102
                y=628-80*j
                brush('686ada','fffcfa',[(s*268,0,-201,64),(s*418,y*.45,-237,99),
                      (s*(x-142),y-138,-214,80),(s*x,y,-173,2)],.84,1)
                brush('2378f6','80ffff',[(s*403,193,-136,12),(s*(x-146),y-138,-142,20),(s*(x-51),y-52,-142,2)],.55,6)
            part('Head')
            brush('c25b31','ffe385',[(s*233,217,80,74),(s*349,394,19,64),
                  (s*278,532,3,42),(s*201,548,30,23),(s*164,509,44,3)],.83,4)
        elif name=='kristallon':
            for j in range(3):
                e['gem']((s*(327+j*71),247-j*169,-175),114-j*11,611-56*j,
                         ('331e89','21cbeb','c5ffff'),-s*(.34+j*.49))
            part('Shard'+side+'_0')
            e['gem']((s*579,-78,33),49,154,('3524af','da83ff','fffaff'),-s*.35)
        elif name=='atomaxis':
            part('Crown')
            e['gem']((s*146,521,-42),59,273,('d86909','ffbd0a','fffbb1'),-s*.43)
            part('Float')
            for j in range(6):
                a=.28+j*.46
                e['gem']((s*524*sin(a),524*cos(a),-419),42,196 if j%2==0 else 126,
                         ('dd6907','ffb617','ffffad'),-s*a,5)
    part('Float')
    if name=='atomaxis':
        ring('ffcd3f',0,0,-423,519,519,12)
        ring('fff3ab',0,0,-423,542,542,4,6)
        part('Crown')
        e['gem']((0,604,23),72,236,('19348a','03bfef','afffff'))
    if name=='kristallon':
        e['gem']((0,473,-143),108,446,('273cac','78efff','ffffff'))
        ring('ce80ff',0,64,-256,514,514,7,6)

def build(name,dest):
    base=BASE[name]
    key=('belohnungen' if base in ('atomion','kristallo') else
         'quartet' if base in ('voltaro','frosti','zitrolli','laugo') else base)
    setup,body=source(key).split("part('Float')",1)
    body,export=body.split('# Assemble Blender meshes, smooth shared edges and bake short-range occlusion.')
    export=export.split('if not quick:bpy.ops.wm.save_as_mainfile')[0]
    with tempfile.TemporaryDirectory() as work:
        args=sys.argv
        try:
            sys.argv=[key,'--',work,base]
            env={'__name__':'__main__','__file__':str(HERE/('build_'+key+'.py'))}
            exec(setup+"part('Float')",env)
            oval,tube=env['oval'],env['tube']
            def compact(c,p,r,k=0,n=12,m=7,R=None,paint=None):
                size=max(r) if isinstance(r,(list,tuple)) else r
                limit=30 if size>=280 else 16 if size>=95 else 12 if size>=42 else 8
                if r in ((113,96,152),(70,58,77)):limit=32
                return oval(c,p,r,k,min(n,limit),min(m,limit//2+1),R,paint)
            def stroke(c,path,r=3,k=0,n=7,sub=2,*args,**kw):
                return tube(c,path,r,k,min(n,12),min(sub,3),*args,**kw)
            env.update(oval=compact,tube=stroke)
            if base=='flammi':
                body=body.replace('spline(rows,5)','spline(rows,3)').replace('],96,flame)','],44,flame)')
            if base=='tropfi':
                body=body.replace('spline(stations,4)','spline(stations,3)').replace('range(80)','range(40)').replace('tau/80','tau/40').replace("len(cur['v'])-80","len(cur['v'])-40")
            exec(body,env)
            rarity={'__name__':'rarity','__file__':str(HERE/'build_seltenheit.py')}
            exec(source('seltenheit'),rarity)
            if base in rarity['NAMES']:rarity['decorate'](base,env)
            meshes=env['bone']
            floor=min(p.y for joint,g in meshes.items() if not joint.startswith(('Lights','Spark','Pearls')) for p in g['v'])
            evolve(name,env)
            # Scale around the old support plane. Preserve pivot-relative offsets
            # for the original animation tracks, including orbiting parts.
            scale=1.12 if base not in ('kristallo','atomion') else 1.15
            for joint,g in meshes.items():
                for p in g['v']:p*=scale
                g['pivot']*=scale
            meshes['Root']['pivot'].y=0
            lift=V((0,floor*(1-scale),0))
            for joint,g in meshes.items():
                if joint!='Root':
                    g['pivot']+=lift
                    for p in g['v']:p+=lift
            exec(export,env)
            (dest/(name+'.glb')).write_bytes((Path(work)/(base+'.glb')).read_bytes())
        finally:
            sys.argv=args

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    dest=Path(args[0]).resolve()
    dest.mkdir(parents=True,exist_ok=True)
    for name in args[1:] or BASE:build(name,dest)

"""Generate optional rarity variants with the original Kolbenhausen rigs.
Blender 4.3: blender -b -t 3 --python-exit-code 1 -P build_seltenheit.py -- ./out
Optional final argument: a single species name. Install one GLB per species,
using the variant instead of its base at load time. No HTML changes here.
"""
import sys, hashlib, tempfile
from pathlib import Path
from math import sin, cos, pi, tau

HERE = Path(__file__).resolve().parent
RARE = ('zitrolli','laugo','flaumi')
NAMES = ('magnetix','frosti','voltaro') + RARE
# The original builders expose their meshes as module globals before baking.
# Pin that interface to the reviewed sources from 74591c3, including on Windows.
HASHES = {
 'magnetix':'b50d2f0d846334f18764b212287207c6adddd2bf4579bae997e672d39d81b9bc',
 'quartet':'8d7a1d1d00d493cf34835799878c23c908c02f88e7ada727307147dfa83eebbd',
 'flaumi':'8d771561d2e4d7871e47e908b79130ee6bea7cadb47242a760fb10b3f2b2330e'
}

def decorate(name, env):
    part,oval,tube,rot,box = [env[k] for k in ('part','oval','tube','rot','softbox')]
    green,leaf,mint='126949','2e9e4f','99ffbf'
    deep,blue,ice='163b92','2d6cdf','76ecff'
    def line(c,points,w=5,k=0):
        tube(c,points,w,k,8,3)
    def bead(c,p,r,k=6):
        oval(c,p,r,k,10,6)
    def gem(x,y,z,r,rare=False,angle=0):
        # Faceted inlay with a darker bezel and a small specular highlight.
        edge,body,glow=(deep,blue,ice) if rare else (green,leaf,mint)
        for i,(c,k,t) in enumerate(((edge,4,1),(body,3,.83),(glow,6,.47))):
            oval(c,(x,y,z+i*r*.14),(r*.82*t,r*t,r*.26*t),k,4,4,rot(0,angle,0))
        bead('faffef',(x-r*.09,y+r*.16,z+r*.405),r*.082)

    # Accents are baked directly into the rigged surfaces, including their backs.
    for joint,mesh in env['bone'].items():
        for i,p in enumerate(mesh['v']):
            x,y,z=p
            c=mesh['color'][i]
            if name=='voltaro' and joint.startswith('Wing') and c.y>200 and c.z>200:
                mesh['color'][i]=env['mix']('16a65d','baff75',.52+.47*cos(y*.068))
            if name=='magnetix' and joint.startswith('Hub') and c.y>190 and c.z>200:
                mesh['color'][i]=env['rgb']('64ffa0')
            if name=='flaumi' and joint.startswith('Wing') and abs(x)>483:
                amount=min(1,(abs(x)-483)/153)
                mesh['color'][i]=env['mix'](c,'70caff',amount*.78)
            if name=='laugo' and joint.startswith('Curl') and mesh['kind'][i]==3:
                hue='58faff' if cos((x*x+z*z)**.5*.057)>.52 else '3250da'
                mesh['color'][i]=env['mix'](c,hue,.26)
            if name=='zitrolli' and joint.startswith('Leaf'):
                mesh['color'][i]=env['mix'](c,'138ca5',.48*(.5+.5*cos(.040*y-.049*abs(x))))

    if name=='magnetix':
        part('Float')
        for s in (-1,1):
            # Two enamel wraps on the magnetic poles; preserve N and S.
            for y,h,c in [(473,21,green),(476,14,leaf),(508,5,mint)]:
                box(c,(s*324,y,-67),(109,h,109),4,3 if c!=mint else 6,power=.72,n=20)
            line(leaf,[(s*52,193,351),(s*111,185,346),(s*172,154,342)],16,3)
            bead(mint,(s*172,154,352),14)
        gem(0,188,362,57)
    elif name=='frosti':
        part('Float')
        # A folded alpine neckerchief with a spring-green ice clasp.
        for s in (-1,1):
            line(green,[(s*198,-65,188),(s*166,-108,320),(s*94,-152,374),(0,-169,399)],39)
            line(leaf,[(s*196,-54,198),(s*164,-98,323),(s*91,-141,382),(0,-159,406)],33)
            line(mint,[(s*177,-100,351),(s*113,-142,405),(0,-167,439)],5,6)
        gem(0,-171,446,55)
        part('Head')
        for s in (-1,1):
            gem(77*s,290,450,21,False,s*.2)
    elif name=='voltaro':
        for s in (-1,1):
            part('Wing'+str(s))
            # Twin lightning bars follow the leading feathers in flight.
            for j in range(2):
                x=465-36*j
                y=103-119*j
                path=[(s*(x-39),y+23,28),(s*x,y+4,30),(s*(x+18),y+33,18),(s*(x+61),y+15,6)]
                line(green,path,22,3)
                line(mint,[(a,b,c+19) for a,b,c in path],7,6)
        part('Head')
        for s in (-1,1):
            line(green,[(0,308,281),(s*68,327,246),(s*133,326,215)],23)
        gem(0,312,291,59)
    elif name=='zitrolli':
        # Dew, iridescent veins and a sapphire citrus blossom.
        for s in (-1,1):
            part('Leaf'+str(s))
            h=710 if s<0 else 597
            line(blue,[(s*76,339,110),(s*126,411,122),(s*205,h-131,112)],14,3)
            line(ice,[(s*76,339,124),(s*126,411,136),(s*205,h-131,124)],6,6)
            part('Float')
            for j in range(4):
                x=160+34*j
                y=-132+10*j
                z=346*max(.01,1-(x/409)**2-(y/349)**2)**.5
                bead(blue,(s*x,y,z),15-j*1.7,3)
                bead(ice,(s*x,y,z+10),8-j)
        for j in range(7):
            a=tau*j/7
            oval(blue,(112+61*sin(a),300+61*cos(a),206),(29,54,15),3,14,8,rot(0,0,-a))
            oval(ice,(112+55*sin(a),300+55*cos(a),222),(14,34,8),6,10,6,rot(0,0,-a))
        gem(112,300,232,44,True)
    elif name=='laugo':
        part('Float')
        # Pearl circlet follows the dome; luminous suckers follow each curl.
        for s in (-1,1):
            path=[(0,312,276),(s*87,335,249),(s*173,317,220),(s*258,279,167),(s*308,245,112)]
            line(deep,path,17,3)
            line(ice,[(x,y,z+14) for x,y,z in path],7,6)
            for x,y,z in path[1:]:
                bead(blue,(x,y,z+16),21,3)
                bead('d9fffe',(x,y+5,z+34),8)
        gem(0,308,296,62,True)
        for i in range(8):
            part('Curl'+str(i))
            a=tau*(i+.5)/8
            for j,(r,y) in enumerate(((268,-113),(349,-190),(436,-198))):
                p=(r*sin(a),y,r*cos(a))
                bead(blue,p,29-3*j,3)
                bead(ice,(p[0],y+17,p[2]),17-3*j)
            for j in range(3):
                r=357+j*44
                bead(ice,(r*sin(a),-227+(j*4),r*cos(a)),11-j)
    elif name=='flaumi':
        for s in (-1,1):
            part('Wing'+str(s))
            for j in range(3):
                x,y=743-56*j,375-144*j
                path=[(s*439,(y-187)*.4,-61),(s*(x-96),y-109,-86),(s*(x-39),y-49,-106)]
                line(blue,path,17,3)
                line(ice,[(a,b,c+13) for a,b,c in path],7,6)
            part('Head')
            line(deep,[(0,283,409),(s*80,316,348),(s*167,287,278)],14,3)
            for j in range(3):
                bead(ice,(s*(55+j*31),312-j*6,385-j*28),12-j*2)
        gem(0,280,416,58,True)
        part('Float')
        for s in (-1,1):
            line(blue,[(s*173,-119,224),(s*124,-160,297),(s*52,-181,319)],21,3)
            bead(ice,(s*64,-181,339),13)

def build(name,dest):
    key=name if name in ('magnetix','flaumi') else 'quartet'
    path=HERE/('build_'+key+'.py')
    source=path.read_text(encoding='utf8')
    if hashlib.sha256(source.encode()).hexdigest()!=HASHES[key]:
        raise ValueError('Review updated builder before using '+str(path))
    setup,body=source.split("part('Float')",1)
    body,export=body.split('# Assemble Blender meshes, smooth shared edges and bake short-range occlusion.')
    export=export.split('if not quick:bpy.ops.wm.save_as_mainfile')[0]
    with tempfile.TemporaryDirectory() as work:
        args=sys.argv
        try:
            sys.argv=[str(path),'--',work,name]
            env={'__file__':str(path),'__name__':'__main__'}
            exec(setup+"part('Float')",env)
            # Reduce samples on smooth primitives, retaining original animation,
            # vertex attributes, node hierarchy and local pivot coordinates.
            oval,tube=env['oval'],env['tube']
            def compact(c,p,r,k=0,n=12,m=7,R=None,paint=None):
                size=max(r) if isinstance(r,(list,tuple)) else r
                limit=32 if r in ((113,96,152),(70,58,77)) else 32 if size>=280 else 20 if size>=95 else 16 if size>=45 else 12
                return oval(c,p,r,k,min(n,limit),min(m,limit//2+2),R,paint)
            def stroke(c,path,r=3,k=0,n=7,sub=2,*args,**kw):
                return tube(c,path,r,k,min(n,14),min(sub,4),*args,**kw)
            env.update(oval=compact,tube=stroke)
            exec(body,env)
            decorate(name,env)
            exec(export,env)
            suffix='_selten' if name in RARE else '_ungewoehnlich'
            (dest/(name+suffix+'.glb')).write_bytes((Path(work)/(name+'.glb')).read_bytes())
        finally:
            sys.argv=args

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    dest=Path(args[0]).resolve()
    dest.mkdir(parents=True,exist_ok=True)
    for name in args[1:] or NAMES:
        if name not in NAMES:raise ValueError(name)
        build(name,dest)

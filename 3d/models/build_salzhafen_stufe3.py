"""Salzhafen Stufe 3. Blender 4.3:
blender -b -t 3 --python-exit-code 1 -P build_salzhafen_stufe3.py -- ./out salzkristor
Repeat with duenkrab, ferrodon and destillaris. Same pivot, animation and material conventions as build_quartet.py.
"""
import bpy, sys, os, struct, json, random
from math import *
from mathutils import Vector as V, Matrix, Euler
from mathutils.bvhtree import BVHTree
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else '.')
out.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
rng=random.Random(67)
def rgb(c):
    if type(c)==str: c=int(c,16)
    if type(c)==int: return V((c>>16,(c>>8)&255,c&255))
    return V(c)
def tint(c,m):return rgb(c)*m
def mix(a,b,t):return rgb(a).lerp(rgb(b),min(1,max(0,t)))
def unit(x):return V(x).normalized()
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
bone={}
def part(name,parent='Root',pivot=(0,0,0)):
    global cur
    if name not in bone:bone[name]=dict(parent=parent,pivot=V(pivot),v=[],faces=[],color=[],kind=[])
    cur=bone[name]
part('Root',None)
def grid(rows,c,k=0,reverse=False,closed=False,paint=None):
    v=cur['v'];start=len(v);n=len(rows[0]);m=len(rows)
    for j,row in enumerate(rows):
        for i,p in enumerate(row):
            a=start+j*n+i
            v.append(V(p))
            if paint: col=paint(rgb(c),V(p),i*tau/n,j/max(1,m-1),j)
            else: col=rgb(c)
            cur['kind'].append(k);cur['color'].append(col)
            if closed or j<m-1:
                b=start+j*n+(i+1)%n;d=start+((j+1)%m)*n+i;e=start+((j+1)%m)*n+(i+1)%n
                cur['faces'].append((a,d,e,b) if reverse else (a,b,e,d))
def powS(x,p):return copysign(abs(x)**p,x)
def rot(rx=0,ry=0,rz=0):return Euler((rx,ry,rz),'XYZ').to_matrix()
def loft(c,lines,n=20,k=0,power=1,fn=None,paint=None,cap=True):
    # station = height, half-width, depth, centre x, centre z
    rows=[]
    for j,s in enumerate(lines):
        y,w,d,x,z=(list(s)+[0,0])[:5]
        row=[]
        for i in range(n):
            a=tau*i/n
            p=V((x+w*powS(sin(a),power),y,z+d*powS(cos(a),power)))
            row.append(fn(p,a,j) if fn else p)
        rows.append(row)
    grid(rows,c,k,lines[0][0]>lines[-1][0],paint=paint)
    if cap:
        b=len(cur['v'])-len(rows)*n;e=len(cur['v'])-n
        bot=tuple(range(b+n-1,b-1,-1));top=tuple(range(e,e+n))
        # increasing theta around Y gives upward facing normal
        cur['faces'].extend((bot,top) if lines[-1][0]>lines[0][0] else (bot[::-1],top[::-1]))
def oval(c,p,r,k=0,n=12,m=7,R=None,paint=None):
    if isinstance(r,(int,float)):r=(r,r,r)
    w,h,d=r
    loft(c,[(sin(a)*h,cos(a)*w,cos(a)*d) for a in ((i/m-.5)*3.11 for i in range(m+1))],n,k,fn=lambda q,a,j:(R@q if R else q)+V(p),paint=paint)
def softbox(c,p,r,b=5,k=0,R=None,power=.3,n=16):
    x,y,z=r;b=min(b,x*.96,y*.94,z*.96)
    rings=[(-y,x-b,z-b),(-y+b*.36,x-b*.22,z-b*.22),(-y+b,x,z),(y-b,x,z),(y-b*.36,x-b*.22,z-b*.22),(y,x-b,z-b)]
    loft(c,rings,n,k,power,lambda q,a,j:(R@q if R else q)+V(p),lambda col,p,a,t,j:col*(1.09 if j==4 else .92 if j==1 else 1))
def spline(path,sub=3):
    if sub==1:return [V(p) for p in path]
    pts=[V(path[0])]+list(map(V,path))+[V(path[-1])]
    def at(a,b,c,d,t):return b+(.5*t)*((c-a)+t*((2*a-5*b+4*c-d)+t*(3*(b-c)+d-a)))
    return [at(*pts[j:j+4],i/sub) for j in range(len(path)-1) for i in range(sub)]+[pts[-1]]
def tube(c,path,r=3,k=0,n=7,sub=2,side=None,thin=1,loop=False,paint=None):
    # Optional fourth coordinate controls width along the spline.
    v=spline(path,sub);rows=[];u=V(side) if side else None
    for i,p in enumerate(v):
        t=(v[(i+1)%len(v) if loop else min(len(v)-1,i+1)].xyz-v[i-1 if loop or i else 0].xyz).normalized()
        if u is None or abs(t.dot(u))>.999:u=X if abs(t.x)<.8 else Y
        u=(u-t.dot(u)*t).normalized();b=u.cross(t)
        thick=p[3] if len(p)>3 else r
        rows.append([p.xyz+thick*(u*sin(a*tau/n)+b*(thin*cos(a*tau/n))) for a in range(n)])
    grid(rows,c,k,closed=loop,paint=paint)
    if not loop and r>1:
        end=len(cur['v']);start=end-len(rows)*n
        cur['faces'].extend([tuple(range(start+n-1,start-1,-1)),tuple(range(end-n,end))])
species=sys.argv[sys.argv.index('--')+2]
part('Float')
white='f1fdff'; ink='111537'
def ball(c,p,r,k=0,A=None,shade=None):
    oval(c,p,r,k,32,20,A,shade)
def grad(low,high):
    return lambda c,p,a,t,j:mix(low,high,t)
def sweep(c,pts,k=0,thin=1,shade=None,side=Z):
    tube(c,pts,1,k,10,4,side,thin,paint=shade)
def eyes(parent,x,y,z,angle,iris,size=1):
    for s in [-1,1]:
        O=V((s*x,y,z));A=rot(0,s*angle,-s*.075)
        part('Eye'+str(s),parent,O)
        def lens(c,x,y,z,w,h,d,k=7):
            oval(c,O+A@V((x,y,z))*size,(w*size,h*size,d*size),k,18,12,A)
        lens('131334',0,4,0,74,95,31)
        lens('f4fcff',0,-2,6,69,89,29)
        lens('162148',-7*s,1,16,61,85,27)
        lens(iris,-7*s,-10,23,56,71,24)
        lens('091331',-8*s,15,32,48,62,21)
        lens('ffffff',-8*s-19,44,52,19,22,6,6)
        lens('c4ffff',-8*s+22,-28,46,9,10,5,6)
    part(parent)
def smile(y,z,w=70):
    sweep('401a3c',[(-w,y+20,z-6,3),(-w*.54,y-4,z,8),(0,y-11,z,9),(w*.54,y-4,z,8),(w,y+20,z-6,3)],7)
def pearl(c,p,r,k=0,M=None):
    oval(c,p,r,k,14,9,M)
def band(c,p,u,v,r,k=0,n=36):
    tube(c,[V(p)+u*cos(tau*i/n)+v*sin(tau*i/n) for i in range(n)],r,k,8,1,None,1,True)
def bead(c,p,r,k=6):oval(c,p,r,k,8,5)
def cheeks(x,y,z,a,c='ff93a1'):
    for s in (-1,1):
        pearl(c,(x*s,y,z),(46,21,13),7,rot(0,a*s))
        for j in (-1,1):
            bead('fff5eb',(s*(x+j*12),y+5,z+13-j*12*sin(a)),5)
def glint(p,r):
    for a in [0,pi/2]:
        oval('ffffff',p,(r*.18,r,r*.18),6,6,6,rot(0,0,a))
def limb(s,c,x,y,z,r,tag='Arm'):
    part(tag+str(s),'Float',(s*x,y,z))
    tube(c,[(s*x,y,z,r*.72),(s*(x+47),y-44,z+28,r),(s*(x+71),y-86,z+54,r*.8)],1,0,12,3,Z)
    pearl(c,(s*(x+71),y-86,z+54),(r*.85,r*.9,r*.83))
    part('Float')
def foot(s,c,x,y,z,w=82):
    part('Foot'+str(s),'Float',(s*x,y,z))
    oval(c,(s*x,-351,z),(w,60,w*1.35),3,18,10,rot(0,s*.17))
    part('Float')

def salzkristor():
    # A softly bevelled cubic crystal, viewed along its front edge.
    M=rot(.156)@rot(0,pi/4)
    softbox('d5ebff',(0,-24,0),(292,289,292),42,5,M,.15,36)
    for i,p in enumerate(cur['v']):
        n=M.transposed()@(p-V((0,-24,0)))
        c=mix('7eb3e6','faffff',(n.y+275)/492)
        if n.y>247:c=mix(c,'ffffff',.72)
        if n.x < -245:c=mix(c,'99caef',.25)
        cur['color'][i]=c
    for s in (-1,1):
        limb(s,'d4ecff',341,-86,2,66)
        foot(s,'85b9eb',143,-265,43)
        for j in range(3):
            x=233+j*36
            softbox('f3ffff',(s*x,103-32*j,424-x),(12,12,9),3,6,rot(0,s*.72,.16*j),n=8)
    for i,(x,y,z,r) in enumerate([(-134,306,-43,80),(93,300,-30,65),(4,360,-67,57)]):
        part('Cube'+str(i),'Float',(x,y,z))
        softbox(['bceaff','d7f0ff','faffff'][i],(x,y,z),(r,r,r),9,5,rot(.27,.53+i*.51,.32-i*.27),.22,16)
    part('Float')
    eyes('Float',139,-6,282,.73,'228bc9',.94)
    cheeks(210,-87,199,.72,'74c6ff')
    for s in (-1,1):
        tube('392750',[(0,-153,397),(s*22,-149,390),(s*51,-140,361),(s*72,-118,343)],9,7,9)
    glint((-209,139,235),28)

def duenkrab():
    # Paired carapace plates, articulated stalks and independently closing claws.
    oval('eba648',(0,-143,0),(431,234,316),0,32,20,paint=grad('c2712e','ffe197'))
    oval('fff0bd',(0,-198,67),(384,154,262),0,28,16,paint=grad('ec9f4b','fff3ce'))
    oval('e79a3d',(0,-58,-58),(390,180,285),3,28,16,paint=grad('bf652c','ffdb79'))
    for s in (-1,1):
        for j in range(4):
            bead('ffedaa',(s*(185+36*j),18-19*j,173-j*13),13-j,0)
        for j in range(4):
            z=-210+134*j;x=263+40*sin(j*pi/3)
            part('Leg'+str(s)+'_'+str(j),'Float',(s*x,-195,z))
            tube('a14321',[(s*x,-187,z,39),(s*(x+89),-211,z,44),(s*(x+167),-250,z,42),(s*(x+206),-326,z+12,32),(s*(x+224),-411,z+31,5)],1,0,10,3,Z,1,paint=grad('ffb047','9d3021'))
            pearl('ff9237',(s*(x+164),-252,z),(45,42,44))
        part('Stalk'+str(s),'Float',(s*141,9,92))
        tube('9a492c',[(s*134,-20,92,42),(s*148,134,116,29),(s*174,259,117,25)],1,0,11,4,Z)
        oval('ffac43',(s*175,261,116),(122,124,99),3,22,14)
        oval('fffdf4',(s*175,273,139),(108,111,95),0,20,12)
        part('Claw'+str(s),'Float',(s*348,-120,4))
        tube('ab4723',[(s*334,-117,4,50),(s*511,-84,24,55),(s*568,128,78,45)],1,0,12,4,Z)
        pearl('fc9534',(s*508,-73,29),64)
        oval('fa5424',(s*566,155,98),(144,139,124),3,22,14,paint=grad('c33221','ff9038'))
        tube('fb7333',[(s*641,160,103,71),(s*679,254,105,66),(s*667,346,104,43),(s*606,412,97,5)],1,3,14,4,Z)
        pearl('ffb456',(s*618,201,213),(20,38,10),6,rot(0,0,-s*.36))
        part('Pincer'+str(s),'Claw'+str(s),(s*523,181,96))
        tube('ff8735',[(s*527,175,97,77),(s*489,244,99,65),(s*501,332,106,38),(s*534,367,110,4)],1,3,14,4,Z)
        pearl('fff2cd',(s*541,288,104),(29,21,36))
    eyes('Float',175,269,208,.1, '287c89',.84)
    # Blinks stay local to the stalks.
    for s in (-1,1):
        bone['Eye'+str(s)]['parent']='Stalk'+str(s)
    cheeks(216,-164,292,.47)
    smile(-202,334,92)

def ferrodon():
    # Iron filings form three offset rows around the back of a dark steel hedgehog.
    oval('697885',(0,-12,-12),(380,360,358),4,36,22,paint=grad('303850','afc5d4'))
    for i,(count,depth,r,l) in enumerate([(16,81,325,511),(14,-106,312,481),(12,-245,230,379)]):
        part('Spines'+str(i),'Float',(0,0,0))
        for j in range(count):
            a=-1.87+3.74*(j+.16*(i%2))/(count-1)
            u,v=sin(a),cos(a)
            def q(d,w,z):return (u*d,v*d-8,depth+z,w)
            c=['242d45','415574','304259'][j%3]
            tip=l+17*cos(j*2.7)
            tube(c,[q(r-76,62,0),q(r,68,0),q(tip-54,29,-43-i*37),q(tip,3,-76-i*53)],1,4,7,2,Z,.93,paint=grad(c,'7a94b4'))
            if i==0:
                tube('c7e5ef',[q(r+28,7,53),q(tip-47,5,-12),q(tip-17,1,-50)],1,4,6,2,Z)
    part('Float')
    oval('e2e7ed',(0,-130,240),(243,167,155),0,26,16,paint=grad('a0b1c8','eff6ff'))
    pearl('111933',(0,-82,395),(48,35,28),3)
    bead('b8dcff',(-13,-69,420),8)
    for s in (-1,1):
        tube('33253e',[(0,-105,398),(s*23,-135,396),(s*56,-125,393)],6,7,7)
        limb(s,'424e68',302,-128,95,58)
        foot(s,'30394c',151,-252,54,93)
        for j in (-1,0,1):pearl('8699ae',(s*151+j*36,-365,160),(17,19,29),4)
        tube('2a3749',[(s*65,167,312,5),(s*117,187,276,12),(s*177,191,229,4)],1,0,8,3,Z)
    eyes('Float',128,70,315,.36,'f1922d',.94)
    cheeks(228,-37,283,.65)

def destillaris():
    # Opaque pearl shading and raised reflections work in the vertex-colour loader.
    oval('d0f0ff',(0,-58,0),(355,355,355),5,36,24,paint=grad('3782d4','eefcff'))
    loft('a6e2fc',[(238,169,169),(286,111,111),(344,96,96),(534,96,96),(546,110,110)],26,5,paint=grad('5fa2dd','e2ffff'))
    band('76bcea',(0,539,0),X*107,Z*107,23,5)
    band('e8ffff',(0,551,0),X*108,Z*108,9,6)
    oval('327ac4',(0,547,0),(90,6,90),3,22,6)
    tube('ffffff',[(-56,331,81),(-56,411,81),(-56,498,81)],7,6,7)
    part('Water','Float',(0,-58,0))
    rows=[]
    for i in range(13):
        a=-1.541+i*1.26/12
        rows.append((-58+358*sin(a),358*cos(a),358*cos(a)))
    loft('269bfb',rows,40,5,paint=grad('144ab2','57e3ff'))
    band('67ecff',(0,-157,0),X*343,Z*343,8,6,48)
    for i in range(8):
        a=tau*i/8
        bead('97ecff',(272*sin(a),-247+26*sin(5*a),272*cos(a)),11+6*sin(3*a))
    part('Float')
    for s in (-1,1):
        limb(s,'479ee8',295,-91,3,57)
        foot(s,'228ad8',158,-285,72,84)
    eyes('Float',123,13,323,.34,'2378ce',.96)
    cheeks(216,-64,286,.62,'6ca9fa')
    smile(-93,362,61)
    oval('ffffff',(-180,156,225),(29,64,14),6,14,9,rot(-.22,-.62,-.69))
    glint((204,138,219),24)
    part('Drop','Float',(0,705,0))
    loft('409efe',[(626,9,9),(642,46,46),(680,70,70),(717,64,64),(759,41,41),(846,3,3)],20,5,paint=grad('1678dd','8afaff'))
    pearl('d8ffff',(-29,724,51),(11,24,7),6,rot(0,0,-.46))

{'salzkristor':salzkristor,'duenkrab':duenkrab,'ferrodon':ferrodon,'destillaris':destillaris}[species]()
def cut_stone(p,r,c,M):
    """Nested cubic contours preserve the salt motif at a distance."""
    softbox(c,p,(r,r,r),.13*r,5,M,.18,12)
    for axis in (Y,Z):
        centre=V(p)+M@axis*r
        face=M if axis==Z else M@rot(-pi/2)
        softbox('cbffff',centre,(.69*r,.69*r,4),2,6,face,.18,12)
        softbox('48bde6',centre+face@Z*5,(.49*r,.49*r,4),2,5,face,.18,12)

def royal_salt():
    part('Float')
    band('2565aa',(0,250,0),X*236,Z*231,33,3)
    band('ffe096',(0,271,0),X*250,Z*247,11,4)
    for i in range(3):
        part('Cube'+str(i))
        p=cur['pivot'];r=(80,65,57)[i]
        glint(p+V((0,1.51*r,0)),r*.39)
    for s in (-1,1):
        part('Float')
        cut_stone((s*191,332,-50),79,'7dd9ff',rot(.2,-s*.34,-s*.52))
        # Hinged staircases of halite intergrown at the shoulders.
        part('Fan'+str(s),'Float',(s*238,40,-90))
        for j,(x,y,z,r) in enumerate([(324,103,-145,118),(465,205,-166,90),(496,44,-158,67),(551,299,-158,56)]):
            cut_stone((s*x,y,z),r,['3398da','5bcbed','4c93d1','70e4ff'][j],rot(.11,-s*.27,-s*.24))
        part('Arm'+str(s))
        band('3177c1',(s*397,-145,39),X*66+Y*38*s,Z*69,17,3)
        band('ffe296',(s*404,-158,47),X*58+Y*33*s,Z*62,10,4)
    part('Float')
    softbox('eaaa3b',(0,242,257),(67,67,26),10,4,rot(-.14,0,pi/4),.15)
    softbox('1d659f',(0,242,284),(46,46,16),7,3,rot(-.14,0,pi/4),.15)
    glint((0,242,301),32)

def dune_keep():
    # A sandcastle on the carapace. Battlements are part of the shell.
    part('Float')
    for s in (-1,0,1):
        x=s*272;z=-138;top=228 if s else 453;r=105 if s else 121
        loft('eea347',[(0,1.2*r,r,x,z),(top-64,.82*r,.82*r,x,z),(top-50,r,r,x,z),(top,r,r,x,z)],16,0,paint=grad('ae4a26','ffe5a0'))
        band('fff0bd',(x,top-46,z),X*r,Z*r,9)
        for j in range(7):
            a=tau*j/7
            softbox('ffd375',(x+sin(a)*.8*r,top+18,z+cos(a)*.8*r),(24,30,22),6,0,rot(0,a))
        oval('973d26',(x,top-108,z+.88*r),(20,37,8),0)
    tube('763723',[(0,451,-140),(0,671,-140)],9,4)
    pearl('fff2a1',(0,678,-140),17,4)
    part('Pennant','Float',(0,655,-140))
    for j,c in enumerate(['ef3b49','ff6d43','ffb435']):
        tube(c,[(0,615+j*19,-140,17),(72,598+j*15,-110,16),(143,605+j*9,-150,11),(229,630,-130,2)],1,0,8,3,Y,.25)
    for s in (-1,1):
        part('Claw'+str(s))
        band('087477',(s*544,31,63),X*63-Y*(s*12),Z*63,26,3)
        band('ffde8a',(s*552,54,67),X*71-Y*(s*12),Z*69,9,4)
        for j in range(3):
            x=s*(694+21*sin(j));y=130+j*71
            sweep('ffce72',[(x-s*50,y,79,41),(x+s*29,y+27,67,24),(x+s*75,y+65,62,2)],3,.86)
        for j in range(3):
            pearl('ffeca1',(s*(547+18*j),148-j*20,223-j*3),12-j*2)
    part('Float')
    for j in range(3):
        band('e8752d',(0,23+26*j,0),X*(168-41*j),Z*(202-27*j),13,3)

def iron_guard():
    # Forge hammerhead and two rows of bronze-tipped ferromagnetic blades.
    for s in (-1,1):
        part('Spines0')
        for j in range(3):
            a=s*(.25+.39*j);u=sin(a);v=cos(a)
            def p(d,z,r):return (u*d,v*d-8,z,r)
            sweep('475373',[p(281,36,64),p(436,67,85),p(529,65,62),p(637-24*j,17,2)],4,.75,grad('22314a','728fad'))
            sweep('ffa448',[p(505,68,72),p(560,56,50),p(644-24*j,13,3)],4,.75,grad('c8622c','ffdf74'))
        part('Arm'+str(s))
        softbox('253954',(s*376,-181,145),(115,95,113),39,4,rot(0,s*.13,s*.16),.56)
        softbox('6983a1',(s*382,-172,168),(108,73,109),35,4,rot(0,s*.13,s*.16),.55)
        for j in (-1,0,1):
            bead('ffd482',(s*(378+j*48),-174,279-9*j),16,4)
        part('Float')
        sweep('fff0c1',[(s*96,-226,347,31),(s*109,-185,396,28),(s*108,-143,412,16),(s*99,-119,413,2)],4)
        tube('f6ae45',[(s*49,168,325,8),(s*109,192,300,18),(s*175,208,246,15),(s*219,231,166,2)],1,4,8,3,Z)
    part('Float')
    softbox('253554',(0,258,210),(96,96,44),20,4,rot(-.45,0,pi/4))
    softbox('fd943d',(0,275,251),(64,64,17),10,4,rot(-.45,0,pi/4))
    glint((0,289,273),37)

def condenser():
    # Balanced copper cooling coils with animated condensate pearls.
    part('Float')
    for y,r in ((336,108),(402,106),(470,109)):
        band('c57137',(0,y,0),X*r,Z*r,17,4)
        band('ffcf83',(0,y+11,0),X*(r+8),Z*(r+8),7,4)
    for s in (-1,1):
        tube('b36032',[(s*90,402,-35),(s*205,402,-64),(s*358,519,-91),(s*484,444,-95),(s*484,305,-95)],21,4,12,5)
        part('Coil'+str(s),'Float',(s*484,305,-95))
        path=[]
        for i in range(61):
            a=tau*i/20
            path.append((s*(401+83*cos(a)),305-i*4,-95+89*sin(a)))
        tube('50cae9',path,25,5,10,1,paint=grad('b9ffff','287fdd'))
        tube('f69a47',[(s*484,65,-95),(s*480,38,-95),(s*452,22,-45),(s*452,-14,-21)],21,4,10,4)
        band('ffc06d',(s*452,-16,-21),X*29,Z*29,10,4)
        part('Dew'+str(s),'Coil'+str(s),(s*452,-87,-21))
        pearl('3ad8fa',(s*452,-87,-21),(31,39,31),5)
        bead(white,(s*452-9,-71,5),9)
    part('Drop')
    band('ffdc92',(0,677,0),X*117+Y*24,Z*116,8,4)
    glint((118,701,0),19)

{'salzkristor':royal_salt,'duenkrab':dune_keep,'ferrodon':iron_guard,'destillaris':condenser}[species]()

# Assemble Blender meshes, smooth shared edges and bake short-range occlusion.
def B(p):return V((p.x,-p.z,p.y))*.001
def G(p):return V((p.x,p.z,-p.y))
def lin(x):return (x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4)
def linear(c):return tuple(lin(max(0,min(1,x/255))) for x in c)
def meshobject(name,vs,fs):
    me=bpy.data.meshes.new(name)
    me.from_pydata(vs,[],fs)
    me.update()
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    me.calc_loop_triangles()
    return me
points=[];faces=[]
for n,g in bone.items():
    i=len(points); points.extend(g['v']);faces.extend([tuple(i+j for j in face) for face in g['faces']])
print(len(points),'vertices',len(faces),'polygons')
tree=BVHTree.FromPolygons(points,faces)
rays=[]
quick=os.getenv('FAST')
for i in range(0 if quick else 22):
    t=(i+.45)/22;a=2.399963*i
    rays.append(V((sqrt(1-t)*cos(a),sqrt(1-t)*sin(a),sqrt(t))))
mat=bpy.data.materials.new('Kristallbucht')
mat.use_nodes=True
node=mat.node_tree.nodes.new('ShaderNodeVertexColor');node.layer_name='Pigment'
mat.node_tree.links.new(node.outputs['Color'],mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
for name,g in bone.items():
    pivot=g['pivot']
    if g['v']:
        me=meshobject(name,[B(p-pivot) for p in g['v']],g['faces'])
        me.materials.append(mat)
        att=me.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT')
        normals=[G(v.normal) for v in me.vertices]
        cols=[]
        for i,(p,c,n,k) in enumerate(zip(g['v'],g['color'],normals,g['kind'])):
            if n.length<.2:n=Y;normals[i]=n
            shade=0
            if rays and k not in (6,7):
                q=Z.rotation_difference(n)
                origin=p+n*1.1
                for d in rays:
                    hit=tree.ray_cast(origin,q@d,105)[3]
                    if hit!=None:shade+=(1-hit/105)**1.35
                shade/=len(rays)
            col=c.lerp(V((c.x*.51,c.y*.41,c.z*.58)),min(.94,shade*1.34))
            if k==1:col=c.lerp(col,.55)
            cols.append(linear(col));att.data[i].color=(*cols[-1],1)
        g.update(normals=normals,cols=cols,tri=[a for f in me.loop_triangles for a in f.vertices])
    else: me=None
    obj=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(obj)
    obj.parent=bone[g['parent']]['obj'] if g['parent'] else None
    g['offset']=pivot-bone[g['parent']]['pivot'] if obj.parent else pivot
    obj.location=B(g['offset']);g['obj']=obj
# Portable glTF 2.0. Each part pivots locally, with no external textures.
doc={'asset':{'version':'2.0','generator':'Stoffmon / Blender '+bpy.app.version_string},'scene':0,'scenes':[{'nodes':[0]}],
     'nodes':[],'meshes':[],'bufferViews':[],'accessors':[],'materials':[{'name':'Kristallbucht','pbrMetallicRoughness':{'metallicFactor':0,'roughnessFactor':.71}}]}
data=bytearray()
def accessor(values,ty='VEC3',fmt='f',normalized=False,limits=False):
    while len(data)%4:data.append(0)
    pos=len(data);idx=len(doc['accessors'])
    for row in values:data.extend(struct.pack('<'+fmt*len(row),*row))
    doc['bufferViews'].append(dict(buffer=0,byteOffset=pos,byteLength=len(data)-pos))
    info=dict(bufferView=idx,count=len(values),componentType={'f':5126,'H':5123,'B':5121}[fmt],type=ty)
    if normalized:info['normalized']=True
    if limits:info.update(min=list(map(min,zip(*values))),max=list(map(max,zip(*values))))
    doc['accessors'].append(info);return idx
nodes=list(bone)
for name,g in bone.items():
    item={'name':name,'translation':list(g['offset']*.001)}
    children=[nodes.index(n) for n,v in bone.items() if v['parent']==name]
    if children:item['children']=children
    if g['v']:
        attrs=dict(POSITION=accessor([(p-g['pivot'])*.001 for p in g['v']],limits=True),
            NORMAL=accessor(g['normals']),
            COLOR_0=accessor([(*tuple(round(f*65535) for f in c),65535) for c in g['cols']],'VEC4','H',True),
            _FINISH=accessor([(k,0,0,0) for k in g['kind']],'VEC4','B'))
        ix=accessor([(i,) for i in g['tri']],'SCALAR','H')
        item['mesh']=len(doc['meshes'])
        doc['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=ix,material=0)]))
    doc['nodes'].append(item)

modes={'salzkristor':['Idle','Sparkle','Hop'],'duenkrab':['Idle','Snap','Sidestep'],'ferrodon':['Idle','Sniff','Bristle'],'destillaris':['Idle','Swirl','Condense']}[species]
doc['animations']=[]
for modeIndex, mode in enumerate(modes):
    clip=dict(name=mode,samplers=[],channels=[])
    frames=24
    duration=[3.6,2.1,1.8][modeIndex]
    frameTimes=accessor([(duration*i/frames,) for i in range(frames+1)],'SCALAR',limits=True)
    def track(name,path,fn):
        values=[]
        for i in range(frames+1):
            t=tau*(i%frames)/frames
            pose=fn(t,sin(t/2)**2)
            if path=='rotation':
                q=pose if hasattr(pose,'w') else Euler(pose,'XYZ').to_quaternion()
                values.append((q.x,q.y,q.z,q.w))
            else:
                values.append((V(pose)+bone[name]['offset'])*.001)
        clip['channels'].append(dict(sampler=len(clip['samplers']),target=dict(node=nodes.index(name),path=path)))
        clip['samplers'].append(dict(input=frameTimes,output=accessor(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
    a=modeIndex==1
    h=modeIndex==2
    hop=h and species=='salzkristor'
    side=h and species=='duenkrab'
    sniff=a and species=='ferrodon'
    spin=a and species=='destillaris'
    track('Float','translation',lambda t,b:(side*177*sin(t),6*b+hop*215*b*b+side*14*sin(4*t)**2,sniff*47*b))
    track('Float','rotation',lambda t,b:(sniff*b*(.12+.09*sin(4*t))-hop*.14*sin(t),.042*sin(t)+spin*.38*sin(t),(.02+spin*.1)*sin(2*t)))
    for s in (-1,1):
        if species=='duenkrab':
            track('Stalk'+str(s),'rotation',lambda t,b:(0,0,s*(.064*sin(t)-a*.17*b)))
            track('Claw'+str(s),'rotation',lambda t,b:(a*.27*b,0,s*(.06*sin(t)-a*.18*b)))
            track('Pincer'+str(s),'rotation',lambda t,b:(0,0,-s*(.064*b+a*.32*sin(3*t/2)**4)))
            for j in range(4):
                track('Leg'+str(s)+'_'+str(j),'rotation',lambda t,b:(0,side*.11*sin(4*t+j*pi),side*s*.32*max(0,s*sin(4*t+j*pi))))
        else:
            track('Arm'+str(s),'rotation',lambda t,b:(-.1*b,s*.12*sin(t),s*(.09*b+a*(.85+.22*sin(3*t))*b+h*.72*b)))
            track('Foot'+str(s),'rotation',lambda t,b:(hop*.38*b,0,s*hop*.21*b))
    if species=='salzkristor':
        for j in range(3):
            track('Cube'+str(j),'translation',lambda t,b:(0,b*(13+a*(99+31*sin(2*t+j))+hop*52),0))
            track('Cube'+str(j),'rotation',lambda t,b:(0,a*1.6*b,.12*sin(t+j)*b))
    if species=='ferrodon':
        for j in range(3):
            track('Spines'+str(j),'rotation',lambda t,b:((.03-h*.22)*b,0,(-1)**j*(.025*sin(t)+h*.11*sin(3*t)*b)))
    if species=='destillaris':
        track('Water','rotation',lambda t,b:(.02*sin(t),spin*.8*sin(t),(.04+spin*.09)*sin(2*t)))
        track('Drop','translation',lambda t,b:(spin*81*sin(t),31*b+h*b*(114+64*cos(2*t)),0))
        track('Drop','rotation',lambda t,b:(0,0,(.12+spin*.38)*sin(t)))
    if species=='duenkrab':
        track('Pennant','rotation',lambda t,b:(0,.23*sin(2*t),.1*sin(3*t)))
    for s in (-1,1):
        if species=='salzkristor':
            track('Fan'+str(s),'rotation',lambda t,b:(0,s*.11*sin(t),s*(.055+.28*a+.16*hop)*b))
        if species=='destillaris':
            track('Coil'+str(s),'rotation',lambda t,b:(.09*sin(t),0,s*(.04+spin*.1)*b))
            track('Dew'+str(s),'translation',lambda t,b:(0,-(18+62*h)*sin(t+s*.81)**2,0))
    doc['animations'].append(clip)
doc['buffers']=[dict(byteLength=len(data))]
while len(data)%4:data.append(0)
desc=json.dumps(doc,separators=(',',':')).encode()
desc+=b' '*(-len(desc)%4)
(out/(species+'.glb')).write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(desc)+len(data)+28,len(desc),b'JSON')+desc+struct.pack('<I4s',len(data),b'BIN\0')+data)
if not quick:bpy.ops.wm.save_as_mainfile(filepath=str((out/(species+'.blend')).resolve()),compress=True)


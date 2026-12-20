"""Blender 4.3: blender -b -t 2 -P build_wolkenfels_stufe3.py -- ./out lewissimo
IDs: lewissimo dipolaris brueckenor tetraedon ammonix methanor kalottron aquarius. Die GLBs enthalten die Animationen."""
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

gold='ffb41b';cyan='68ecff';pink='ff8e93';rust='aa4926'
def face(x,y,z,angle,iris,mouth,blush,size=.97):
    eyes('Float',x,y,z,angle,iris,size)
    if mouth:smile(*mouth)
    if blush:cheeks(*blush)
def arms(c,x,y,z=4,r=57):
    for s in (-1,1):limb(s,c,x,y,z,r)
def boots(c,x,z=45,w=80):
    for s in (-1,1):foot(s,c,x,-272,z,w)
def flame(y,r):
    part('Flame','Float',(0,y,0))
    for j in [0,1]:
        pts=[(x*r*(1-.45*j),y+h*r*(1-.35*j),j*r*.63,w*r*(1-.56*j)) for x,h,w in [(0,-.31,.45),(-.12,.42,1),(.12,1.1,.69),(.19,1.62,.39),(-.27,2.52,.012)]]
        sweep(gold,pts,6,.86,grad('ff7822','ee1a21') if not j else grad('fff7ad','ffb009'))
    part('Float')
def streak(x,y,z,r):
    oval(white,(x,y,z),(r*.44,r,r*.18),6,14,9,rot(-.39,-.56,-.63))
blue='2d6cdf'
def line(c,a,b,r=12,k=3):
    tube(c,[a,b],r,k,12,1)
    for p in (a,b):pearl(c,p,r,k)
def hydrogen(i,p,r,rod=True):
    if rod:tube('acc6dc',[(0,0,0),p],29,3,14,1)
    part('Hydrogen'+str(i),'Float',p)
    ball(white,p,r,3,shade=grad('b8d3ec','ffffff'))
    part('Float')
def lewissimo():
    ball(gold,(0,0,0),299,3,shade=grad('eaa91b','fffbd7'))
    face(103,14,282,.3,'a34d1d',(-94,291,67),(180,-77,230,.58,'ff9671'),.91)
    for s in [-1,1]:
        line('273554',(s*276,-9,0),(s*447,-9,0),25)
        part('Pair'+str(s),'Float',(s*144,353,0))
        line('d6343b',(s*194,310,0),(s*94,396,0),24)
        part('Float')
    boots('de8415',118)
def dipolaris():
    # Separate red/blue hemispheres and raised delta signs.
    ball(blue,(0,0,0),323,3,shade=lambda c,p,a,t,j:mix('d5333e','ffc1a2',t) if p.x<0 else mix('1e58cd','b8e4ff',t))
    face(113,28,305,.33,'56278e',(-98,313,65),None,.92)
    for s in [-1,1]:
        p=V((s*211,340,0));c='ba203a' if s<0 else '164db9'
        part('Pole'+str(s),'Float',p)
        softbox(white,p,(128,81,24),23,6,power=.59)
        band(c,p-X*44-Y*16+Z*28,X*32,Y*30,9,7)
        sweep(c,[(x+p.x,y+p.y,28,9) for x,y in [(-37,13),(-68,40),(-52,55),(-19,45)]],7)
        softbox(c,p+X*51+Z*29,(37,9,5),4,7)
        if s>0:softbox(c,p+X*51+Z*29,(9,37,5),4,7)
def water(compact):
    r=330 if compact else 270
    ball('ff6554',(0,0,0),r,4,shade=grad('b51928','ffad91'))
    face(.345*r,.068*r,.94*r,.32,'8a2938',(-.3*r,.963*r,.2*r),(.582*r,-.227*r,.79*r,.53,'ffb6a4'),r/342)
    a=radians(104.5/2)
    for s in [-1,1]:
        p=V((s*sin(a),(-1 if compact else 1)*cos(a),0))*(336 if compact else 478)
        hydrogen(s,p,211 if compact else 138,not compact)
    if compact:
        streak(-129,186,238,58)
    else:
        for s in [-1,1]:
            part('Gleam'+str(s),'Float',(s*377,329,134))
            glint((s*377,329,134),31)
def brueckenor():water(False)
def kalottron():water(True)
def tetraedon():
    # Regular tetrahedron with a face towards the viewer.
    pts=[V((sin(t)*sqrt(8)/3,cos(t)*sqrt(8)/3,1/3))*457 for t in (0,tau/3,-tau/3)]+[-Z*457]
    for i in range(4):
        tri=[p for j,p in enumerate(pts) if i!=j]
        if (tri[1]-tri[0]).cross(tri[2]-tri[0]).dot(pts[i])>0:tri.reverse()
        k=len(cur['v']);cur['v'].extend(tri);cur['faces'].append((k,k+1,k+2))
        cur['color'].extend([mix('a676ff','f0dfff',(p.y+220)/660) for p in tri])
        cur['kind'].extend([6]*3)
    for i,p in enumerate(pts):
        for q in pts[:i]:line('e1cbff',p,q,9,6)
    face(92,5,158,0,'7138bf',(-98,163,57),(162,-75,156,0,'ffabd7'),.83)
    for i,p in enumerate(pts):
        part('Corner'+str(i),'Float',p)
        pearl('9961fa',p,39,4);glint(p+Z*39,27)
def pyramid(angle,length,radius,tilt):
    y=-sqrt((1+2*cos(radians(angle)))/3)
    for i in range(3):
        t=tau*i/3
        p=rot(tilt)@V((sqrt(1-y*y)*sin(t),y,sqrt(1-y*y)*cos(t)))
        hydrogen(i,p*length,radius)
def ammonix():
    ball(blue,(0,0,0),265,3,shade=grad('2055c5','a5dfff'))
    face(92,39,246,.33,'45329c',(-57,267,59),None,.84)
    pyramid(107,454,119,.21)
    part('LonePair','Float',(0,337,-62))
    for s in [-1,1]:pearl('ff624b',(s*42,337,-62),31,6)
def methanor():
    ball('414551',(0,0,0),265,3,shade=grad('252338','8b98a5'))
    face(93,39,247,.31,'4be9df',None,None,.85)
    sweep(white,[(-57,-37,258,4),(0,-69,263,9),(57,-37,258,4)],6)
    pyramid(degrees(acos(-1/3)),498,123,.32)
    hydrogen(3,rot(.32)@Y*498,123)
def aquarius():
    loft('87deff',[(-365,28,24),(-335,197,173),(-263,300,267),(-145,349,316),(-50,346,322),(52,316,291),(196,231,202),(332,121,112),(497,2,2)],36,4,paint=grad('1755c2','c7ffff'))
    face(110,-34,305,.32,'185293',(-138,322,62),None,.89)
    streak(-123,172,198,66)
    for s in [-1,1]:
        softbox('172e61',(s*112,65,278),(65,13,10),8,7,rot(0,s*.32,s*.29))
        part('Fin'+str(s),'Float',(s*269,-122,-65))
        for j in range(3):
            sweep(cyan,[(s*220,-191,-68,51),(s*(376+j*20),-28-j*77,-61+j*42,95-j*11),(s*(476+j*25),123-j*142,-56+j*38,58-j*5),(s*(457+j*71),371-j*208,-24+j*39,2)],3,.64,grad('1657b2',['85eaff','e1ffff','6e9eff'][j]))
        glint((s*433,55,64),34)
    part('Wave','Float',(0,-223,250))
    sweep(white,[(-188,-225,214,3),(-91,-201,280,12),(30,-243,280,12),(125,-214,264,10),(188,-228,214,3)],6)
builders=(lewissimo,dipolaris,brueckenor,tetraedon,ammonix,methanor,kalottron,aquarius)
{f.__name__:f for f in builders}[species]()
# The evolution ornaments leave the molecular centres and angles unchanged.
part('Float')
if species=='lewissimo':
    # Velvet conductor's cape, clasp and a pair of articulated epaulettes.
    loft('622559',[(-311,380,126,0,-184),(-243,358,125,0,-178),(-70,301,117,0,-151),(82,187,86,0,-104)],32,3,paint=grad('441b51','bc2346'))
    band(gold,(0,-308,-184),X*379,Z*126,12,4)
    softbox(gold,(0,-211,229),(46,46,22),11,4,rot(0,0,pi/4))
    pearl('b21e56',(0,-210,249),30,4)
    # Floating conductor's baton
    part('Baton','Float',(387,-153,119))
    line('72302f',(398,-179,127),(441,-92,127),19)
    sweep(white,[(438,-98,127,13),(545,121,127,4)],6)
    glint((545,121,127),38)
elif species=='dipolaris':
    # Poles with matching field ribbons, colour split through the centre.
    tube('ffe599',[(0,324*cos(i*.09),324*sin(i*.09)) for i in range(-49,11)],9,4,9,1)
    # Restrict the meridian to the back and brow, clearing the smile.
    pearl('fff3c6',(0,220,239),35,4)
elif species=='brueckenor':
    # Arched waterfall and floating pearl spray.
    band('8cecff',(0,-316,0),X*300,Z*247,21,4)
    band('2273de',(0,-359,0),X*255,Z*199,13,4)
    for i in range(-5,6):
        a=i*pi/17
        pearl('9feeff',(sin(a)*386,294+210*cos(a),-27),17 if i else 34,4)
    glint((0,507,8),29)
elif species=='tetraedon':
    # Armour at the vertices points along the actual symmetry axes.
    for i in range(4):
        part('Corner'+str(i))
        p=cur['pivot'];u=p.normalized()
        v=u.cross(X).normalized();w=u.cross(v)
        band(gold,p-u*47,v*88,w*88,13,4)
        sweep('7251cd',[(*q,r) for q,r in [(p-u*105,86),(p-u*27,71),(p+u*110,2)]],4,.96,grad('451392','f28aff'))
        pearl('ffefaf',p+Z*70,26,6)
    part('Float')
    softbox('5b2ab8',(0,213,167),(48,48,13),10,4,rot(0,0,pi/4))
    softbox(gold,(0,213,182),(31,31,9),7,4,rot(0,0,pi/4))
elif species=='ammonix':
    part('LonePair')
    band('ffde67',(0,337,-64),X*122,Y*77,10,4)
    part('Float')
    band('1a2e8e',(0,186,0),X*192,Z*192,26,4)
    band('7bfffb',(0,196,0),X*190,Z*190,8,6)
elif species=='methanor':
    # Mechanical carbon core. Four equal sleeves align with the C-H bonds.
    for i in range(4):
        u=bone['Hydrogen'+str(i)]['pivot'].normalized()
        v=u.cross(X).normalized();w=u.cross(v)
        tube('213047',[u*239,u*348],50,4,12,1)
        for t in (269,326):
            band('26f8dc',u*t,v*51,w*51,9,6,18)
        part('Hydrogen'+str(i))
        band('293855',cur['pivot'],v*122,w*122,11,4,24)
        part('Float')
elif species=='kalottron':
    # Brass bathyscaphe rim and breathing vents surrounding the oxygen.
    band('13436c',(0,0,-16),X*348,Y*348,43,4,56)
    band('f5b844',(0,0,1),X*364,Y*364,24,4,56)
    for j in range(-4,5):
        a=j*pi/8
        pearl('ffefcb',(sin(a)*362,cos(a)*362,24),17,4)
    softbox('13436c',(0,393,-31),(116,42,84),16,4)
    softbox('35f3f5',(0,394,54),(82,14,9),8,6)
elif species=='aquarius':
    # Ocean diadem, star pendant and spinning wake.
    band(gold,(0,214,0),X*224,Z*203,24,4)
    for i in range(7):
        a=tau*i/7;v=X*sin(a)+Z*cos(a)
        loft(gold,[(212,75,47),(295,56,39),(428+48*(i==0),1,1)],6,4,fn=lambda p,a,j:p+v*(201+31*j),paint=grad('ce7115','fffba7'))
        pearl('25dfef',Y*(428+48*(i==0))+v*263,23,4)
    softbox('1b4aaa',(0,260,259),(55,55,17),9,4,rot(0,0,pi/4))
    glint((0,260,281),48)
    part('Wake','Float',(0,-371,0))
    for j in range(3):
        sweep(cyan,[(sin(a)*r,-376+65*t,cos(a)*r,5+29*sin(pi*t)) for t in [i/8 for i in range(9)] for a,r in [(tau*(j+t)/3,228+t*203)]],4,.82,grad('147ada','ccffff'))
for s in (-1,1):
    tag=str(s)
    part('Mantle'+tag,'Float',(s*220,0,-52))
    def fin(points,low,high,k=4):
        sweep(high,[(s*x,y,z,r) for x,y,z,r in points],k,.66,grad(low,high))
    if species=='lewissimo':
        fin([(153,-111,82,47),(289,-96,79,63),(387,-157,114,42)],'391443','a71839')
        pearl(white,(s*387,-157,114),47,3)
        for j in range(3):
            fin([(209,47,-50,33),(320,82+j*23,-46,47),(432-j*35,117+j*65,-41,2)],'db7512','fff0a7')
        part('Float')
        fin([(0,-210,219,23),(120,-173,217,24),(233,-128,148,5)],'b86d13','ffde54')
    elif species=='dipolaris':
        low,high=('a81b43','ffb982') if s<0 else ('242aaf','5bfcff')
        for j in range(3):
            fin([(208,-121-37*j,-103,57),(395,43-109*j,-46,78-j*8),(465+j*23,186-j*151,-32,45),(466+55*j,414-j*191,14,2)],low,high)
        fin([(136,-211,54,24),(348,-303,17,31),(507,-190,15,12),(541,-94,16,2)],low,high,6)
    elif species=='brueckenor':
        fin([(133,-132,-22,60),(325,-151,-15,85),(461,-56,6,71),(433,46,8,47),(368,18,16,3)],'224ed0','cbffff')
        for j in range(3):
            pearl('77deff',(s*(503+26*j),39+61*j,-32),36-7*j,4)
        fin([(0,-218,137,15),(156,-239,116,32),(331,-181,87,2)],'5fb4ff','eeffff')
    elif species=='tetraedon':
        for j in range(3):
            x=143+j*67;y=195-j*114
            loft('863dca',[(y-131,22,17,s*x,-55),(y-50,81,62,s*(x+98),-35),(y+136-j*22,2,2,s*(x+201),-9)],5,4,paint=grad('421582','edaaff'))
        fin([(68,113,179,11),(148,91,178,15),(196,61,173,2)],'623c9f','361671')
    elif species=='ammonix':
        for j in range(3):
            fin([(134,112-j*45,-29,67),(281,203-j*56,-9,78-j*11),(362+j*47,307-j*96,-9,45),(320+j*96,436-j*137,7,2)],'283dc3','91ffff')
        fin([(152,-11,-72,45),(353,-29,-23,41),(493,20,1,25),(595,-58,15,2)],'151270','50fbea')
        part('Float')
        for j in range(3):
            pearl('88ffff',(s*(154+25*j),-39+j*12,208-23*j),9,6)
    elif species=='methanor':
        for j in range(2):
            fin([(157,69-91*j,-23,67),(304,118-118*j,-34,79),(454+j*42,281-j*188,-12,2)],'132138','42e5ce')
        part('Float')
        fin([(12,188,192,11),(129,156,182,16),(228,94,121,7)],'13dcd7','9bfff2',6)
        fin([(224,-24,133,18),(273,84,66,34),(193,231,32,1)],'13233b','607991')
    elif species=='kalottron':
        softbox('0f4267',(s*401,54,0),(68,119,97),27,4)
        for j in range(3):
            softbox('37e3ec',(s*407,8+46*j,96),(41,9,6),4,6)
        fin([(392,122,-11,28),(446,211,-8,44),(414,303,-4,23),(493,371,9,2)],'266694','9fffff')
        part('Hydrogen'+tag)
        band('1b527e',cur['pivot'],X*211,Z*211,17,4)
    elif species=='aquarius':
        part('Fin'+tag)
        for j in range(2):
            fin([(171,23,-195,51),(299,235-j*57,-155,91),(388+j*80,420-j*74,-114,59),(331+j*162,557-j*29,-64,2)],'24569f','eeffff')
        fin([(271,-142,31,11),(392,-27,62,18),(471,171,17,2)],'e69423','ffef85')
part('Float')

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

modes=['Idle']+dict(zip([f.__name__ for f in builders],['Tilt Pair','Sway Align','Drift Sparkle','Rock Turn','Bob Nod','Roll Spin','Float Tumble','Glide Wave']))[species].split()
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
    track('Float','translation',lambda t,b:(a*26*sin(t),b*(19+45*h),a*23*b))
    spin=species in ('tetraedon','methanor')
    track('Float','rotation',lambda t,b:((.05+.14*a+.15*h)*sin(t),.09*sin(t)+a*.24*sin(t)+h*(t if spin else .24*sin(t)),(.025+.15*a+.32*h*(not spin))*sin(t)))
    def turn(n,f):track(n,'rotation',f)
    def shift(n,f):track(n,'translation',f)
    for s in [-1,1]:
        tag=str(s)
        if species=='lewissimo':
            turn('Pair'+tag,lambda t,b:(0,0,s*(.09+.35*a+.55*h)*sin(t)))
            turn('Foot'+tag,lambda t,b:(.22*h*b+.16*a*s*sin(t),0,s*.1*h*b))
        if species=='dipolaris':shift('Pole'+tag,lambda t,b:(s*31*h*b,(12+21*a+29*h)*b,0))
        if species=='brueckenor':turn('Gleam'+tag,lambda t,b:(0,0,s*(.15*sin(t)+h*t)))
        if species=='aquarius':turn('Fin'+tag,lambda t,b:(.12*sin(t),s*.17*sin(t),s*(.12+.27*a+.29*h)*sin(2*t)))
    if species=='tetraedon':
        for i in range(4):turn('Corner'+str(i),lambda t,b:(0,0,.26*sin(t)+a*t))
    if species=='ammonix':shift('LonePair',lambda t,b:(0,(13+a*19+h*43)*b,0))
    if species=='aquarius':turn('Wave',lambda t,b:(0,0,.1*sin(t)))
    for s in (-1,1):
        turn('Mantle'+str(s),lambda t,b:(.046*sin(t),s*(.06+.14*a+.21*h)*sin(t),s*(.035+.08*a+.10*h)*sin(2*t)))
    if species=='lewissimo':turn('Baton',lambda t,b:(.05*sin(t),0,(.09+.22*a+.48*h)*sin(2*t)))
    if species=='aquarius':turn('Wake',lambda t,b:(0,(.4+.3*a+1.5*h)*sin(t),0))
    doc['animations'].append(clip)
doc['buffers']=[dict(byteLength=len(data))]
while len(data)%4:data.append(0)
desc=json.dumps(doc,separators=(',',':')).encode()
desc+=b' '*(-len(desc)%4)
(out/(species+'.glb')).write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(desc)+len(data)+28,len(desc),b'JSON')+desc+struct.pack('<I4s',len(data),b'BIN\0')+data)
if not quick:bpy.ops.wm.save_as_mainfile(filepath=str((out/(species+'.blend')).resolve()),compress=True)



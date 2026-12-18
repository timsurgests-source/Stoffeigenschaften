"""Blender 4.3: blender -b -t 3 --python-exit-code 1 -P build_weltlabore.py -- ./out reaktionslabor
Use one map building ID per run (see palette below). Static GLBs, metres, scale 1.
Replace the visible house at its original transform, preserving door actors and
collision circles. The 9.9 x 6 wall footprint faces +Z. Door trigger at +3.70.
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
def hoop(c,p,u,v,w=2,k=0,n=24,m=6):
    tube(c,[V(p)+V(u)*cos(t*tau/n)+V(v)*sin(t*tau/n) for t in range(n)],w,k,m,1,loop=True)
def band(c,x,z,y,w,d,h,k=0,power=.9,n=16,slant=0):
    e=min(2.4,h*.18)
    loft(c,[(y-h/2,w-e,d-e,x,z),(y-h/2+e,w,d,x,z),(y+h/2-e,w,d,x,z),(y+h/2,w-e,d-e,x,z)],n,k,power,lambda p,a,j:p+Y*(slant*sin(a)))
blue='143650';teal='13717b';sea='2a9fa0';copper='d96a2b';gold='f9b743'
ivory='ffeac1';white='fffae5';glass='41bad9';brick='964129';slate='567887'
def box(c,x,y,z,w,h,d,k=0,a=None):
    # Flat faces keep the wall edges and enamel frames crisp.
    v=cur['v'];M=a if a else rot()
    for u,b,n in [(X,Y,Z),(Y,Z,X),(Z,X,Y)]:
        for s in (-1,1):
            start=len(v)
            for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]:
                q=u*i+b*j+n*s
                v.append(V((x,y,z))+M@V((w*q.x,h*q.y,d*q.z))*.5)
                cur['color'].append(rgb(c));cur['kind'].append(k)
            cur['faces'].append(tuple(range(start,start+4))[::s])
def bar(c,p,q,w,d=None,k=0):
    v=V(q)-V(p)
    box(c,*((V(p)+V(q))*.5),w,v.length+w*.28,d or w,k,Y.rotation_difference(v).to_matrix())
def disc(c,x,y,z,r,h,k=0):
    tube(c,[(x,y,z-h/2),(x,y,z+h/2)],r,k,28,1,X)
def arch(c,x,y,z,r,w):
    tube(c,[(x+r*cos(a*pi/24),y+r*sin(a*pi/24),z) for a in range(25)],w,3,8,1,Z)
role=sys.argv[sys.argv.index('--')+2]
oak='85482c';wood='c47a40';sand='efbd7e';red='ca4438';ink='182d42';azure='2361a0'
def face(c,pts,k=0):
    i=len(cur['v'])
    for p in pts:
        cur['v'].append(V(p));cur['color'].append(rgb(c));cur['kind'].append(k)
    cur['faces'].append(tuple(range(i,i+len(pts))))
def line(c,p,q,r,k=0,n=8):
    tube(c,[p,q],r,k,n,1)
def post(c,x,y,z,r,h,k=0,n=12):
    line(c,(x,y-h/2,z),(x,y+h/2,z),r,k,n)
def ring(c,p,r,w):
    hoop(c,p,X*r,Y*r,w,3,28,8)
def window(x,y,z,w,h,trim=teal):
    s=1 if z>0 else -1
    for dz,c,a,b in [(40,blue,w,h),(77,white,w-115,h-115),(106,glass,w-205,h-205)]:
        box(c,x,y,z+s*dz,a,b,56,5 if c==glass else 0)
    box(white,x,y,z+s*141,44,h-145,41)
    box(white,x,y+81,z+s*142,w-155,49,44)
    box(trim,x,y-h/2,z+s*105,w+115,102,248)
    for t in [-1,1]:
        bar('92ecfc',(x+t*w*.19-65,y-h*.28,z+s*138),(x+t*w*.19+65,y-36,z+s*138),34,11,6)
def lamp(x,y,z):
    box(ink,x,y+170,z+126,60,62,259)
    post('ffcd54',x,y,z+197,111,284,6,6)
    for t in (-1,1):
        post(ink,x,y+t*146,z+197,141,52,3,8)
        post(blue,x+t*86,y,z+261,13,276)
def hipped(w,d,y,rise,top,c,trim):
    for s in (-1,1):
        vs=[(-w,y,s*d),(w,y,s*d),(top,y+rise,0),(-top,y+rise,0)]
        face(c,vs[::s],3)
        face(tint(c,.87),[(s*w,y,d),(s*w,y,-d),(s*top,y+rise,0)][::s],3)
        box(trim,0,y,s*d,w*2+78,161,139)
        box(trim,s*w,y,0,138,161,d*2)
        for t in (-1,1):bar(trim,(s*w,y,t*d),(s*top,y+rise,0),115)
        for j in range(-6,7):
            a=j/7
            bar(tint(c,1.19),(w*a,y+44,s*d),(top*a,y+rise+44,0),43)
    line(trim,(-top-45,y+rise,0),(top+45,y+rise,0),87)
# Roof pigment from the source maps, then wall, framework, light and glazing.
palette={
 'reaktionslabor':('d9822b','ffe9b9','194956','ffcf49','39d5d0'),
 'brennlabor':('e8412c','93473c','392d44','ffb324','ff8c35'),
 'huettenlabor':('c9a24a','788495','303949','ffb548','ff7936'),
 'elementlabor':('8e5bd9','d7dbff','33205a','4bffec','4461c9'),
 'salzlabor':('d4567a','fff0ef','6d3961','ffce97','84e8fc'),
 'redoxlabor':('e0a800','ffeaba','184457','65fff7','19a3bd'),
 'molekuellabor':('7fc3ef','eff9ff','285489','fff9e8','239cd4'),
 'saeurelabor':('d4567a','ffe9cc','1d5957','b9f85e','48dba4'),
 'kettenlabor':('3d3d45','c1cbd2','262a41','ffab38','40bde9')}
roof,wall,trim,light,glass=palette[role]
def slab(c,x,y,z,w,h,d):
    box(c,x,y,z,w,h,d,3)
def stack(x,z,r,rows,n=16):
    for y,h,f,c in rows:post(c,x,y,z,r*f,h,5 if c==glass else 3,n)
def dome(x,y,z,r,h,c,ribs=8):
    loft(c,[(y+h*sin(a),r*cos(a),r*cos(a),x,z) for a in [j*1.55/9 for j in range(10)]],24,5)
    for i in range(ribs):
        a=i*tau/ribs
        tube(trim,[(x+r*cos(t)*cos(a),y+h*sin(t),z+r*cos(t)*sin(a)) for t in [j*pi/18 for j in range(10)]],42,4,6,1)
    hoop(light,(x,y,z),X*r,Z*r,55,4,24)
def pipe(c,points,w=66):
    tube(c,points,w,4,9,3)
def orb(c,x,y,z,r,k=5):oval(c,(x,y,z),r,k,16,10)
def outline(c,points,w=33):
    for a,b in zip(points,points[1:]):bar(c,a,b,w,w,6)
def home(h,modern=False):
    part('Hall','Root')
    box(trim,0,85,0,10020,294,6110)
    box(wall,0,(h+200)/2,0,9900,h-200,6000)
    for y,k,c in [(374,301,trim),(549,56,light),(h-120,154,trim)]:
        box(c,0,y,0,9990,k,6090)
    for s in [-1,1]:
        for t in [-1,1]:
            box(trim,s*4844,h/2,t*2895,290,h,294)
            box(roof,s*4844,721,t*2895,323,224,324)
        for z in [-1390,1390]:
            box(trim,s*4960,1580,z,120,1580,1590)
            box(glass,s*5030,1580,z,58,1360,1350,5)
            for k in (-1,1):box(white,s*5075,1580,z+k*231,42,1370,52)
            box(light,s*5060,2254,z,87,74,1488)
        for x in [s*1380,s*3580]:window(x,1610,-3000,1640,1560,trim)
    part('Entry','Root')
    box(trim,0,1400,3070,2250,2540,248)
    for s in [-1,1]:
        box(roof,s*467,1270,3232,904,2040,96)
        box(glass,s*467,1525,3292,699,1170,62,5)
        box(trim,s*467,1841,3342,720,55,43)
        box(light,s*467,787,3296,726,49,46,6)
        box(white,s*925,1270,3277,83,2055,89)
        box(gold,s*127,1171,3390,53,396,76,4)
        if not modern:lamp(s*1361,1862,3000)
        else:box(light,s*1080,1520,3220,64,2002,63,6)
    for j in range(3):
        box(slate,0,36+80*j,3330-j*65,2550-j*150,85,686-130*j)
        box(white,0,82+80*j,3330-j*65,2593-j*150,25,706-130*j)
    box(trim,0,2415,3250,2692,163,578)
    box(light,0,2501,3250,2668,52,566,6)
    part('Roof','Root')
def badge(strokes):
    part('Sign','Root')
    box(trim,0,2960,3150,1100,860,690)
    disc(trim,0,3120,3380,770,400)
    disc(ink,0,3120,3600,661,77)
    ring(light,(0,3120,3660),686,49)
    for path in strokes:outline(white,[(x,3120+y,3680) for x,y in path],84)
    part('Roof')
def panes(w=2110):
    for s in (-1,1):
        window(s*3120,1570,3000,w,1540,trim)
        box(roof,s*3120,2420,3180,w+244,128,547,3,rot(.22))
def flat(h):
    for y,c,w,b in [(h,trim,10200,207),(h+129,light,10120,66),(h+261,roof,10160,210)]:
        box(c,0,y,0,w,b,w-3900)
def flask(x,y,z,r,liquid):
    orb(glass,x,y,z,r)
    post(glass,x,y+r,z,r*.38,r*1.4,5,16)
    post(light,x,y+r*1.65,z,r*.54,r*.19,4,18)
    loft(liquid,[(y+r*sin(a),r*1.02*cos(a),r*1.02*cos(a),x,z) for a in [-1.53,-1.23,-.93,-.63,-.33,-.03]],24,5)
    hoop(white,(x,y-r*.03,z),X*r,Z*r,32,6)
    oval('ceffff',(x-r*.52,y+r*.42,z+r*.741),(r*.11,r*.25,r*.06),6,10,7,rot(0,-.52,-.65))
def react():
    home(2970);panes()
    hipped(5140,3220,3020,1820,2540,roof,trim)
    for s in [-1,1]:
        x=s*3430
        stack(x,0,572,[(4660,2280,1,trim),(5140,1190,.92,glass),(5750,202,1.15,copper),(5960,182,.8,light)])
        pipe(gold,[(x,5940,0),(x,6410,0),(s*3140,6710,0),(s*1980,6710,0),(s*1630,6260,0),(s*900,5590,0)],109)
        for y in [4870,5240,5610]:post(gold,x,y,0,617,65,4)
    stack(0,0,1550,[(4630,924,1,trim),(5040,191,1.06,gold)])
    flask(0,6020,0,1440,'ff782a')
    badge([[(-422,0),(422,0)],[(127,260),(422,0),(127,-260)]])
def fire():
    home(3300)
    for s in [-1,1]:
        for j in range(3):
            x=s*(2120+j*970)
            disc(trim,x,1830,3110,460,208)
            box(trim,x,1333,3090,920,1057,251)
            disc(glass,x,1810,3220,337,75,6)
            box(glass,x,1340,3233,676,955,53,6)
            for i in [-1,0,1]:box(trim,x+i*181,1488,3281,47,1227,76)
        x=s*3810
        loft(brick,[(3320,926,926,x),(7070,599,599,x)],12)
        for i in range(6):post(roof if i%2 else trim,x,3930+i*572,0,930-i*50,187,3)
        post(trim,x,7060,0,792,262);post(light,x,7230,0,609,94,6)
    flat(3160)
    # Barrel vault, its front arch and illuminated fire emblem.
    for j in range(20):
        a=j*pi/20;b=(j+1)*pi/20
        def p(t,z):return (2640*cos(t),3360+2320*sin(t),z)
        face(roof if j%2 else 'cf3521',[p(a,-3040),p(b,-3040),p(b,3040),p(a,3040)],3)
        for s in [-1,1]:
            face(trim,[(0,3360,s*3040),p(a,s*3040),p(b,s*3040)][::s])
            bar(copper,p(a,s*3080),p(b,s*3080),139)
    for z in range(-2400,2401,1200):
        tube(brick,[(2660*cos(j*pi/20),3360+2340*sin(j*pi/20),z) for j in range(21)],59,3,7,1,Z)
    for i in range(3):
        x=(i-1)*556
        tube('ff6319',[(x,3730,3160,230),(x,4150,3160,355),(x+206,4630,3160,156),(x-58,4820+503*(i==1),3160,5)],1,6,10,4,Z,.88)
    badge([[(-363,-125),(0,281),(363,-125)]])
def iron():
    home(3250);panes();flat(3230)
    for s in [-1,1]:
        for x in [1840,4420]:
            box(trim,s*x,1660,3124,223,2970,312)
            for y in range(618,3150,495):orb(gold,s*x,y,3285,54)
        x=s*3280
        loft(trim,[(3410,924,924,x),(4280,1280,1280,x),(5080,1255,1255,x),(6730,700,700,x),(7140,670,670,x)],10,4)
        for y,r,c in [(4100,1290,roof),(4900,1325,copper),(5340,1190,roof),(6760,816,roof),(7170,859,trim)]:
            post(c,x,y,0,r,185,4,10)
        for j in range(5):box(light,x+345*(j-2),4490,1120-87*(j-2)**2,192,453,121,6)
        pipe(copper,[(x,6600,0),(x,7540,0),(s*2300,7750,0),(s*1634,6900,0),(s*1510,4490,0)],184)
    for z in [-900,900]:
        for j in range(6):
            x=j*740-2220
            bar(roof,(x,5740,z),(x+740,5740,z),122)
            bar(roof,(x,5740+(j%2)*731,z),(x+740,5740+((j+1)%2)*731,z),117)
        box(roof,0,6471,z,4400,151,154)
    box(roof,0,3820,0,3330,684,6010)
    disc(trim,0,4110,3060,941,305)
    for j in range(12):
        t=tau*j/12
        box(roof,900*sin(t),4110+900*cos(t),3250,306,321,133,4,rot(0,0,-t))
    ring(roof,(0,4110,3260),726,181)
    disc(ink,0,4110,3300,422,101)
    badge([[(-305,-234),(301,223)],[(0,384),(399,36)]])
def elements():
    home(2920,True);flat(2880)
    for s in (-1,1):
        for j in range(3):
            for i in range(3):
                x=s*(1904+i*962);y=968+j*735
                box(trim,x,y,3082,893,674,152)
                box(['47f5ef','8e5bd9','ed71dc','4679ed'][(j+i+s)%4],x,y,3183,753,535,64,5)
                for k in range(i+1):box(white,x-215+115*k,y+128,3228,64,43,25,6)
        for i in range(3):
            x=s*(4310-895*i);h=1190+790*i
            stack(x,0,536,[(3180+h/2,h,1,trim),(3010+h,140,1.06,light),(3270+h,373,1,roof)])
    dome(0,3270,0,2310,2490,roof)
    orb(light,0,6390,0,512,6)
    for s in [-1,1]:
        v=V((s*.44,.65,.62)).normalized()
        u=V((1,-s*.677,0)).normalized()
        hoop('fc99ff' if s==1 else light,(0,6370,0),u*2170,v*777,64,6,48)
        orb(white,*(V((0,6370,0))+u*2170*s),201,6)
    badge([[(-250,305),(-250,-305)],[(250,305),(250,-305)],[(-250,0),(250,0)]])
def crystals():
    home(3000);panes();flat(2980)
    for s in [-1,1]:
        for i in range(3):
            x=s*(4200-i*1120);h=4120+870*i
            box(roof,x,(h+3100)/2,0,1110,h-3100,4120,3)
            box(trim,x,h,0,1196,134,4260)
            box(light,x,h+107,0,1182,79,4250)
            for j in range(3):
                softbox(['91e7ff','ffc8ec','eaedff'][(j+i)%3],(x+s*(j-1)*261,h+366+(j%2)*270,-1350+j*1276),(516,516,516),33,5,rot(.54,.62+j*.47,.35*s),.16,12)
        for j in range(3):
            softbox(white,(s*(1850+1000*j),731,3160),(172,172,172),14,5,rot(.36,.6,.34),.2,8)
    box(roof,0,4610,0,1530,3060,5310)
    softbox('edffff',(0,6620,0),(941,941,941),56,5,rot(.63,.75,.19),.14,16)
    for i in (-1,0,1):softbox('ffccf6',(i*432,4500+360*(i==0),2760),(261,261,261),17,5,rot(.33,.51,.41),.18,12)
    badge([[(-422,0),(-48,0)],[(-228,-192),(-228,192)],[(103,0),(445,0)]])
def redox():
    home(3170,True);flat(3090)
    for s,c in [(-1,'a2c2d1'),(1,'d87637')]:
        x=s*3190
        stack(x,2100,1370,[(1512,2440,1,trim),(1570,1800,1.02,glass),(578,220,1.07,c),(2580,295,1.06,roof)])
        for i in range(-2,3):
            a=.57*i
            post(c,x+1390*sin(a),1570,2100+1390*cos(a),54,1788)
        stack(x,0,1080,[(4570,2540,1,c),(3590,303,1.08,trim),(5550,341,1.08,trim),(6000,550,.68,c),(6360,273,.44,ink)])
        for j in range(5):post(roof,x,3990+j*300,0,1192,98,4)
        disc(trim,x,4575,1160,581,243)
        box(white,x,4575,1300,771,152,82,6)
        if s==1:box(white,x,4575,1300,152,771,82,6)
        pipe(trim,[(x,6430,0),(x,6810,0),(s*2850,7160,0),(s*1570,7160,0),(s*807,6450,0),(0,6450,0)],121)
    for i in range(7):
        x=(i-3)*963
        orb(light,x,6540+621*min(1,max(0,(abs(x)-855)/844)),0,156,6)
    points=[(-112,6710),(-976,4930),(-63,4930),(-339,3830),(1104,5350),(149,5350),(659,6710)]
    for s in [-1,1]:
        for ids in ((0,1,2),(2,3,4),(2,4,5),(2,5,0),(0,5,6)):
            face(roof,[(*points[i],160*s) for i in ids][::s],6)
    for i,(x,y) in enumerate(points):
        u,v=points[i-1]
        face(copper,[(u,v,-160),(x,y,-160),(x,y,160),(u,v,160)])
    badge([[(-388,127),(359,127),(149,317)],[(388,-127),(-359,-127),(-149,-317)]])
def molecules():
    home(2810,True);flat(2750)
    for s in [-1,1]:
        x=s*3080
        stack(x,1660,1640,[(1550,2500,1,glass),(2860,292,1.09,trim),(523,371,1.04,white)])
        for j in range(-3,4):
            a=j*.45
            post(white,x+1640*sin(a),1630,1660+1640*cos(a),58,2180)
        dome(x,3020,1660,1740,1420,roof)
    dome(0,3040,-471,3010,2223,roof,12)
    # Bent water molecule, 104.5 degrees in the plane of the sign.
    orb('f25647',0,5620,0,946)
    for s in [-1,1]:
        a=52.25*pi/180
        p=(s*sin(a)*2660,5620+cos(a)*2660,0)
        line(trim,(0,5620,0),p,177,4)
        orb(white,*p,693)
    badge([[(-413,140),(0,-198),(413,140)]])
    for s in (-1,1):orb('d1faff',s*414,3265,3704,117,6)
    orb('ff6957',0,2927,3704,154,6)
def acids():
    home(3070);panes();flat(2990)
    for i,col in enumerate(['ed2842','ff6522','ffd42c','78dd3c','32cbd8','345edf','8b4ace']):
        x=(i-3)*1300;h=3990+264*(3-abs(i-3))
        stack(x,0,548,[(h,1900,1,trim),(h+87,1490,1.025,col),(h+972,220,1.14,roof)])
        dome(x,h+1090,0,543,542,col,4)
        for y in range(3):box(white,x-117,h+449-y*279,560,271,43,38,6)
    for s in [-1,1]:
        for j in range(4):
            box(['e82d54','ff9231','f9e242','73d451','0cd5c7','148ede','5343ca','9d42e2'][j+(4 if s==1 else 0)],s*(2117+j*646),2595,3180,611,239,330,6)
    box(trim,0,4290,2450,2340,2610,1190)
    dome(0,5580,2260,1110,630,roof)
    # Framed pH lettering
    disc(trim,0,4670,3062,1072,221)
    ring(light,(0,4670,3210),936,71)
    for path in [[(-560,-501),(-560,242),(-212,242),(-98,131),(-98,-79),(-212,-203),(-560,-203)],[(155,-301),(155,461)],[(598,-301),(598,461)],[(155,69),(598,69)]]:
        outline(white,[(x,4670+y,3260) for x,y in path],113)
    badge([[(-273,-105),(0,396),(273,-105),(0,-351),(-273,-105)]])
def chains():
    home(3230,True)
    # Three sawtooth skylights with clerestories.
    for j in [-1,0,1]:
        x=3290*j
        for s in [-1,1]:
            face(roof,[(x-1645,3180,s*3010),(x+1645,3180,s*3010),(x+1645,4800,s*3010)][::s])
            bar(light,(x-1645,3220,s*3065),(x+1645,4840,s*3065),91)
            for i in range(3):
                box(glass,x+1020-i*523,3611-i*111,s*3040,321,403-i*108,44,5)
        box(roof,x,4010,0,3730,172,6240,3,rot(0,0,.457))
        box(blue,x+1614,4000,0,118,1710,6000)
        for i in range(6):box(glass,x+1682,3930,i*981-2480,84,1080,793,5)
    for s in [-1,1]:
        for i in range(4):
            x=s*(1960+i*766)
            box(ink,x,1550,3070,729,1748,124)
            box(glass,x,1550,3149,552,1570,86,5)
            for j in range(2):box(white,x,1248+j*718,3190,591,44,62)
        box(light,s*3120,2509,3140,3240,127,245,6)
        post(trim,s*3560,4880,-406,131,2330)
    prev=None
    for i in range(8):
        p=V(((i-3.5)*1020,6060+365*(-1)**i,-406))
        if prev is not None:line(light,prev,p,121,4)
        orb('242439',*p,429)
        for j in [-1,1]:
            end=p+V((0,(-1)**i*519,j*664))
            line(slate,p,end,70);orb(white,*end,173)
        prev=p
    badge([[(-498,-120),(-150,174),(162,-120),(498,174)]])
dict(zip(palette,[react,fire,iron,elements,crystals,redox,molecules,acids,chains]))[role]()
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

doc['buffers']=[dict(byteLength=len(data))]
while len(data)%4:data.append(0)
desc=json.dumps(doc,separators=(',',':')).encode()
desc+=b' '*(-len(desc)%4)
(out/(role+'.glb')).write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(desc)+len(data)+28,len(desc),b'JSON')+desc+struct.pack('<I4s',len(data),b'BIN\0')+data)

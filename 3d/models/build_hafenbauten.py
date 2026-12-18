"""Blender 4.3: blender -b -t 3 --python-exit-code 1 -P build_hafenbauten.py -- ./out hafenamt
Run once per name: hafenamt, fischerhaus, salzsiederei, fischerboot.
Static GLBs in metres, scale 1. Place buildings at AMT, FISCH, SIED on their
pads, doors facing +Z. Retain the separate flagpole, drying net and boiling pan.
Replace only the contents of ship with fischerboot (+X bow), retaining the
existing rocking transform, not the two little beach boats.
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
def lifebuoy(x,y,z,r):
    ring(red,(x,y,z),r,r*.24)
    for i in range(4):
        tube(white,[(x+r*cos(a),y+r*sin(a),z) for a in [i*pi/2+j*.125 for j in range(-2,3)]],r*.25,0,8,1,Z)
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
def entrance(z,trim,door):
    box(blue,0,1270,z+58,1460,2070,156)
    for j in range(7):
        box(door if j%2 else tint(door,.93),(j-3)*177,1220,z+147,170,1940,57)
    for s in (-1,1):box(trim,682*s,1250,z+142,120,2040,122)
    box(trim,0,2245,z+143,1520,135,156)
    for y in [419,1191]:box(trim,0,y,z+193,1220,85,54)
    disc(blue,0,1694,z+204,384,76)
    disc(gold,0,1694,z+253,324,49,4)
    disc(glass,0,1694,z+292,270,39,5)
    box(white,0,1694,z+316,493,38,28)
    box(white,0,1694,z+316,38,520,28)
    oval(gold,(466,1031,z+227),58,4)
    for i in range(3):
        box(slate,0,38+i*81,z+408-96*i,1820-96*i,86,791-172*i)
        box('e2d4b5',0,80+i*81,z+408-96*i,1846-96*i,23,810-172*i)
def walls(w,d,h,c,trim):
    part('Facade','Root')
    box(slate,0,88,0,2*w+148,325,2*d+144)
    box(c,0,h/2+106,0,2*w,h-212,2*d)
    for y,b,col in [(303,154,trim),(435,68,sand),(h-74,146,trim)]:
        box(col,0,y,0,2*w+88,b,2*d+88)
    for s in (-1,1):
        for t in (-1,1):
            box(trim,s*(w-38),h/2,t*(d-38),201,h,201)
            box(sand,s*(w-38),512,t*(d-38),218,84,218)
        for x in (-w*.59,w*.59):window(x,1500,-d,1160,1180,trim)
        for z in (-951,951):
            for dx,r,col in [(15,544,trim),(93,435,sand),(128,364,glass)]:
                line(col,(s*(w+dx),1512,z),(s*(w+dx+77),1512,z),r,5 if col==glass else 0,24)
            box(white,s*(w+210),1512,z,39,722,48)
            box(white,s*(w+210),1512,z,39,51,722)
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
def harbour():
    walls(3200,2200,2880,'fff6e1',azure)
    entrance(2200,azure,teal)
    for s in [-1,1]:
        window(s*2058,1520,2200,1510,1400,azure)
        lamp(s*1078,1840,2200)
        box(azure,s*2058,2301,2418,1663,104,550,3,rot(.27))
    part('Roof','Root')
    hipped(3450,2480,2860,1540,1520,'357bc2',blue)
    disc(blue,0,2820,2528,474,180)
    ring(gold,(0,2820,2630),409,31)
    ring(gold,(0,3025,2651),75,19)
    bar(gold,(0,2972,2651),(0,2560,2651),54)
    box(gold,0,2897,2651,367,43,47)
    tube(gold,[(-244,2745,2655),(-182,2646,2655),(0,2560,2655),(182,2646,2655),(244,2745,2655)],28,4,8,4)
    part('Lookout','Root')
    x=-1350
    for y,r,h,c in [(4020,1030,1870,white),(4630,1080,180,azure),(4865,1370,198,blue),(4990,1380,66,gold),(5490,944,1000,glass),(6001,1100,147,blue)]:
        post(c,x,y,0,r,h,5 if c==glass else 0,12)
    for i in range(12):
        a=i*pi/6
        for r,y,h,w,col in [(947,5490,962,89,white),(1321,5227,473,38,blue)]:
            post(col,x+r*cos(a),y,r*sin(a),w,h)
    for y,c in [(5210,white),(5466,gold)]:hoop(c,(x,y,0),X*1320,Z*1320,34,4,12,7)
    loft(azure,[(6040,1310,1310,x),(6160,1220,1220,x),(7060,94,94,x)],12,3)
    for j in range(12):
        a=j*pi/6
        bar(blue,(x+1240*sin(a),6150,1240*cos(a)),(x,7160,0),46)
    post(gold,x,7290,0,41,651,4)
    oval(gold,(x,7098,0),123,4)
    face(red,[(x,7330,0),(x+803,7400,0),(x,7600,0)])
    face(red,[(x,7600,-3),(x+803,7400,-3),(x,7330,-3)])
def fisher():
    walls(2600,2100,2630,ivory,oak)
    entrance(2100,oak,sea)
    for s in (-1,1):
        window(s*1670,1540,2100,1100,1164,teal)
        for t in (-1,1):
            box(teal,s*1670+t*668,1550,2207,213,1172,78)
            for y in [1174,1870]:box(sea,s*1670+t*668,y,2255,225,65,41)
        for j in range(7):
            box(wood if j%2 else sand,s*1747,201,2163+j*118,1840,81,112)
        for x in [943,2558]:
            post(oak,x*s,499,2820,70,1110)
            post(sand,x*s,1068,2820,83,98)
        for y in [560,988]:bar(wood,(s*943,y,2820),(s*2558,y,2820),84)
        for j in range(7):bar(oak,(s*(1040+j*228),278,2820),(s*(1040+j*228),944,2820),43)
        lamp(s*898,2169,2100)
    part('Gable','Root')
    for s in (-1,1):
        face('ffd9a1',[(-2600,2620,s*2100),(2600,2620,s*2100),(0,4820,s*2100)][::s])
        box(oak,0,2647,s*2160,5240,154,108)
        for t in (-1,1):
            bar(oak,(t*2590,2622,s*2150),(0,4800,s*2150),148)
            bar(oak,(t*2050,2645,s*2140),(t*861,3660,s*2140),90)
        box(brick,s*1450,3642,0,3880,144,4950,3,rot(0,0,-s*.688))
        for j in range(10):
            x=151+j*290
            box(red if j%2 else 'd54a31',s*x,4950-x*.82,0,419,121,4900,3,rot(0,0,-s*.625))
        bar('fff2da',(s*2930,2487,2478),(0,4900,2478),160)
        box(blue,s*2910,2470,0,133,159,5050)
        disc(teal,0,3620,2174*s,602,188)
        disc(glass,0,3620,2284*s,466,72,5)
        ring(sand,(0,3620,2332*s),485,39)
        for a in [0,pi/2]:box(white,0,3620,s*2340,52,936,52,0,rot(0,0,a))
    line(brick,(0,4940,-2533),(0,4940,2533),118,3,14)
    box(brick,-1471,4310,-1012,569,1630,611)
    box(oak,-1471,5163,-1012,685,162,730)
    lifebuoy(-1760,729,2924,316)
    part('Net','Root')
    def knot(u,v):return (990+1460*u,1030-603*v-104*sin(pi*u),2894+109*sin(pi*u)*sin(pi*v))
    for j in range(11):
        u=j/10
        for t in [-1,1]:
            pts=[knot(u+t*v*.29,v) for v in [k/10 for k in range(11)] if 0<=u+t*v*.29<=1]
            if len(pts)>1:tube(teal,pts,11,0,5,1)
        if j%2==0:oval(red if j%4 else white,knot(u,0),62)
    tube(sand,[knot(j/12,0) for j in range(13)],20,0,7,1)
def salt():
    walls(2600,2100,2600,'e7c48e',oak)
    entrance(2100,oak,brick)
    for s in (-1,1):
        window(s*1680,1641,2100,1326,985,oak)
        box(brick,s*1680,2234,2340,1456,97,568,3,rot(.29))
        for j in range(3):box(wood,s*1680,664+j*124,2180,1510,112,83)
        # Shallow exterior brine troughs with encrusted rims.
        x=s*1750
        box(slate,x,336,2441,1500,481,680)
        box('60d4ed',x,593,2441,1420,39,651,5)
        for t in [-1,1]:
            box(wood,x,612,2441+t*335,1530,94,58)
            box(wood,x+t*725,612,2441,64,94,683)
        for j in range(18):
            r=rng.uniform(29,109)
            softbox('ebffff' if j%2 else 'b2eafa',(x+rng.uniform(-604,605),631,2440+rng.uniform(-205,205)),(r,r*.83,r*.9),8,5,rot(rng.random(),rng.random(),rng.random()),.18,8)
    part('Kiln','Root')
    hipped(2800,2290,2580,1320,1510,'935439','5e3633')
    for s in (-1,1):
        box(oak,0,3990,s*413,2780,756,110)
        for j in range(4):box(sand,0,3835+j*132,s*480,2625,62,107,0,rot(s*.33))
        for x in [-1320,0,1320]:box(oak,x,4032,s*494,90,660,132)
        box(brick,0,4512,s*352,3130,135,882,3,rot(.42*s))
        box(oak,s*1370,3975,0,147,820,841)
    box(wood,0,4714,0,3280,128,142)
    for x,z,h in [(-1730,-850,5680),(1844,-810,4940)]:
        loft('aa5033',[(2680,423,423,x,z),(h,304,304,x,z)],12)
        for j in range(6):post(oak if j%2 else 'd57742',x,h-j*293,z,361+j*11,91)
        post(ink,x,h+43,z,238,25)
        hoop(sand,(x,h+67,z),X*307,Z*307,65,0,12)
    box(oak,0,2678,2345,1390,687,132)
    for i in [-1,0,1]:
        softbox('c3f6ff',(i*310,2627+132*(i==0),2468),(151,157,126),14,5,rot(.32,.43,.34*i),.15,12)
    lamp(-894,2151,2100)
    # Copper circulation pipes on the two side walls.
    for s in [-1,1]:
        tube(copper,[(s*2570,2337,-1620),(s*2781,2360,-1611),(s*2810,2240,-1473),(s*2810,2203,-13),(s*2810,2040,0),(s*2810,491,0),(s*2570,441,0)],69,4,10,3)
        for y in [702,1756]:post(gold,s*2810,y,0,94,106,4)
def cutter():
    part('Hull','Root')
    # Keel, planking, sheer line and inset deck use the same hull stations.
    stations=[(-2670,532,637),(-2360,772,567),(-1500,890,483),(-304,948,442),(859,889,514),(1720,678,621),(2380,297,781),(2700,9,934)]
    for s in (-1,1):
        curves=[]
        for x,w,y in stations:
            curves.append([(x*.89,-283,0),(x*.95,-115,w*.59*s),(x*.974,53,w*.78*s),(x*.978,140,w*.841*s),(x*.986,187,w*.875*s),(x,y-130,w*s),(x,y-74,w*s),(x,y,w*s)])
        for a,b in zip(curves,curves[1:]):
            for j,col in enumerate([blue,brick,red,ivory,'194f88',white,wood]):
                face(col,[a[j],b[j],b[j+1],a[j+1]][::s])
            face(wood,[a[-1],b[-1],(b[-1][0],b[-1][1],0),(a[-1][0],a[-1][1],0)][::s])
        tube(sand,[a[-1] for a in curves],45,3,8,2)
        for j in range(1,6):tube(oak,[(x,y+7,w*s*j/6) for x,w,y in stations],8,3,5,1)
        for x,z in [(-1850,849),(-614,949),(537,942)]:
            disc(gold,x,311,s*z,112,71,4)
            disc(ink,x,311,s*(z+42),79,33)
        for x in [-2160,1331]:
            tube(ivory,[(x,704,s*760),(x,513,s*919),(x,318,s*961)],13)
            oval(white,(x,309,s*958),(82,177,73))
            oval(red,(x,347,s*958),(87,58,77))
    for j in range(7):
        a,b=curves[0][j:j+2]
        face(azure,[a,b,(b[0],b[1],-b[2])]+([(a[0],a[1],-a[2])] if j else []))
        a,b=curves[-1][j:j+2]
        face(blue,[a,(a[0],a[1],-a[2]),(b[0],b[1],-b[2]),b] if j else [a,(b[0],b[1],-b[2]),b])
    part('Cabin','Root')
    box(white,-835,940,0,1740,1020,1240)
    for s in [-1,1]:
        for i in range(3):
            x=-1356+i*526
            box(blue,x,1087,s*632,483,483,61)
            box(glass,x,1087,s*675,405,406,38,5)
            bar('8be7ff',(x-169,946,s*698),(x-34,1248,s*698),25,9,6)
        for t in [-1,1]:
            box(blue,-835+875*s,1090,t*273,57,478,481)
            box(glass,-835+915*s,1090,t*273,41,390,415,5)
        box(teal,-835,724,s*652,1733,84,55)
        lifebuoy(-850,726,s*730,190)
    softbox(ink,(-835,1458,0),(992,83,779),59,3,n=20)
    box(red,-835,1540,0,1824,41,1423)
    post(blue,-1320,1788,0,181,483)
    post(red,-1320,1813,0,185,118)
    post(ink,-1320,2037,0,222,70)
    for j in range(2):
        post(wood,-2181,816,j*793-388,223,563)
        for y in [610,914,1077]:post(blue,-2181,y,j*793-388,231,55)
    part('Rig','Root')
    post(oak,540,2220,0,58,3520)
    line(wood,(483,1044,0),(2289,1286,0),48)
    for s in (-1,1):
        line(ivory,(540,3610,0),(64,463,s*920),13)
        line(ivory,(540,3500,0),(-2187,589,s*642),12)
    line(ivory,(540,3922,0),(2650,898,0),14)
    # Curved two-sided canvas with sewn panels.
    def sail(u,v):
        return (659+1510*u*(1-v),1140+205*u*(1-v)+2390*v,23+302*sin(pi*u)*(1-v)*(.78+.3*sin(pi*v)))
    for i in range(8):
        for j in range(8):
            row=[sail((i+a)/8,(j+b)/8) for a,b in [(0,0),(1,0),(1,1),(0,1)]]
            if j==7:row.pop()
            c=red if j in (1,5) else white
            face(c,row);face(c,row[::-1])
    for u in [0,.5,1]:tube(sand,[sail(u,j/9) for j in range(10)],12,0,6,1)
    for y in [1140,3490]:line(sand,(541,y,0),(664,y,22),22)
    for i in range(5):
        def flag(t,b):return (542+859*t,3948-109*sin(t*2.7)-b*301*(1-t),78*sin(t*6))
        row=[flag(i/5,1),flag((i+1)/5,1),flag((i+1)/5,0),flag(i/5,0)]
        if i==4:row.pop(1)
        face(gold,row);face(gold,row[::-1])
    oval(gold,(540,4006,0),74,4)
{'hafenamt':harbour,'fischerhaus':fisher,'salzsiederei':salt,'fischerboot':cutter}[role]()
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

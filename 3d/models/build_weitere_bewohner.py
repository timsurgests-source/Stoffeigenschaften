"""Blender 4.3.2: blender -b -t 2 -P build_weitere_bewohner.py -- out berta
Additional residents for worlds 3–11, based on build_weltbewohner.py.
Use mia_glutheim to avoid overwriting the harbour resident Mia.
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
    n=max(5,round(n*.72))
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
    if n!=18 or m!=8:
        limit=12 if max(r)>75 else 8 if max(r)>26 else 6
        n=min(n,limit);m=min(m,limit//2+1)
    loft(c,[(sin(a)*h,cos(a)*w,cos(a)*d) for a in ((i/m-.5)*3.11 for i in range(m+1))],n,k,fn=lambda q,a,j:(R@q if R else q)+V(p),paint=paint)
def softbox(c,p,r,b=5,k=0,R=None,power=.3,n=16):
    x,y,z=r;b=min(b,x*.96,y*.94,z*.96)
    rings=[(-y,x-b,z-b),(-y+b*.36,x-b*.22,z-b*.22),(-y+b,x,z),(y-b,x,z),(y-b*.36,x-b*.22,z-b*.22),(y,x-b,z-b)]
    loft(c,rings,n,k,power,lambda q,a,j:(R@q if R else q)+V(p),lambda col,p,a,t,j:col*(1.09 if j==4 else .92 if j==1 else 1))
def spline(path,sub=3):
    sub=min(2,sub)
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
def hem(c,lines,n=20,power=.9,wr=2,shade=1):
    def fold(p,a,j):
        f=wr*(.57*sin(5*a+j*.38)+.57*sin(a*3-j*.17)+.29*sin(7*a+j*.82))
        return p+V((sin(a)*f,wr*sin(2*a-j*.53),cos(a)*f))
    def dye(col,p,a,t,j):return col*(.99+.055*sin(a*6+t*3)+.032*sin(a*11-t*2)-.08*(j%3==0))*shade
    loft(c,lines,n,0,power,fold,dye)
# Material classes: 0 canvas, 1 skin, 2 hair, 3 leather, 4 metal,
# 5 polished glass, 6 self-lit glass or enamel, 7 eye.
navy='233659';indigo='344e7d';ink='161c32';steel='8aaec8';cream='ffedce';cloth='f3e2cc'
gold='f4ae54';honey='ba6229';leather='874225';dark='462633';edge='d18143'
skin='ffb17a';blush='e07953';light='ffcd94';aqua='52efff';snow='fff5df'
def buckle(p,w,h,r=2.7,c=gold,R=None):
    pts=[(-w+4,-h),(w-4,-h),(w,-h+4),(w,h-4),(w-4,h),(-w+4,h),(-w,h-4),(-w,-h+4)]
    tube(c,[V(p)+(R@V((x,y,0)) if R else V((x,y,0))) for x,y in pts],r,4,6,1,loop=True)
def atom(p,scale,axes=(X,Y,-Z),c=aqua):
    U,VV,W=axes
    for i in range(3):
        a=pi*i/3+.21;u=scale*(cos(a)*U+sin(a)*VV);v=scale*.36*(-sin(a)*U+cos(a)*VV)
        hoop(c,p,u,v,scale*.039,6,n=32,m=5)
        oval(snow,V(p)+u,scale*.066,6,8,4)
    oval('ffb31e',V(p)+W*2,scale*.149,6,12,7)
    oval('fff7ca',V(p)+W*scale*.115+VV*scale*.04,scale*.066,6,8,4)
person=sys.argv[sys.argv.index('--')+2]
# Name, world, costume template, hair, coat, trim, trousers, skin, hat, glasses, child.
residents={'berta': ['Bäckerin Berta', 3, 'buerg', 'eeeeee', 'ffffff', 'f5d0e6', '6b4a3a', 'f7d2b3', 'ffffff', False, False],
 'kommissar': ['Inspektor Krümel', 3, 'konsul', '3b2a1a', '6b5a3a', 'ffffff', '3a3a3a', 'e8b48c', '6b5a3a', True, False],
 'ferda': ['Schmiedemeisterin Ferda', 3, 'hugo', 'c8453a', '5b5b66', 'ff8a3d', '2b2b2b', 'd9a066', 'ffd23f', False, False],
 'volta': ['Batteriemeisterin Volta', 3, 'elektra', 'ffd23f', '2d9d8f', 'ffffff', '2e3a5c', 'f1c29a', '35c2c9', False, False],
 'flora': ['Feuerwerkerin Flora', 3, 'oskar', '8e5bd9', '8e5bd9', 'ffe14d', '2e3a5c', 'f7c9a1', 'ffd23f', False, False],
 'rita': ['Ratsfrau Rita', 3, 'edda', '4a3a2a', '1d2340', 'e1f5e9', '1d2340', 'e8b48c', '', False, False],
 'eddi': ['Eisverkäufer Eddi', 3, 'salvatore', '6b3e26', 'f08fb0', 'ffffff', '4a4f57', 'f1c29a', 'ffffff', False, False],
 'paula': ['Paula', 3, 'clara', '403026', '3863cd', 'ffcb67', '354372', 'f2cfa0', '', False, True],
 'jo': ['Jo', 3, 'edda', '39262c', 'ee6741', 'ffcb67', '354372', 'b57759', '', False, True],
 'lu': ['Wetterforscherin Lu', 4, 'hella', 'f2c14e', '35c2c9', 'ffffff', '2e3a5c', 'f7c9a1', 'ffffff', False, False],
 'elementa': ['Apothekerin Elementa', 4, 'agnes', '5a3a8a', 'ffffff', '1f9d55', '3a4a5c', 'c68b59', '', False, False],
 'gustav': ['Gasprüfer Gustav', 4, 'egon', '8a8a8a', '8e5bd9', 'ffffff', '2b2b2b', 'f1c29a', '5a3a8a', True, False],
 'dalia': ['Atomforscherin Dalia', 4, 'mona', 'c8453a', 'ffffff', '2d6cdf', '1d2340', 'e8b48c', '', True, False],
 'wanda': ['Ingenieurin Wanda', 4, 'karla', '1d2340', '3f7fbf', 'ffd23f', '2e3a5c', '9c6b45', 'ffffff', False, False],
 'fred': ['Einsatzleiter Fred', 4, 'feo', '6b3e26', '1d2340', 'e8412c', '1d2340', 'f7c9a1', 'e8412c', False, False],
 'tim': ['Tim', 4, 'clara', '403026', '23a5a2', 'ffcb67', '354372', 'e7ae82', '', False, True],
 'mia_glutheim': ['Mia', 4, 'edda', '39262c', 'ab51b8', 'ffcb67', '354372', 'f2cfa0', '', False, True],
 'sina': ['Probiererin Sina', 5, 'lena', 'c0502a', 'ffffff', '8e5bd9', '3a4a5c', 'f7c9a1', '', False, False],
 'jasper': ['Goldschmied Jasper', 5, 'hugo', '2b2b2b', '1d2340', 'ffd23f', '1d2340', 'c48a5a', '', False, False],
 'ada': ['Modellbauerin Ada', 5, 'mona', 'f2c14e', '2d6cdf', 'ffffff', '2e3a5c', 'f7c9a1', '', True, False],
 'otto': ['Hochöfner Otto', 5, 'hugo', '5d4037', '5d4037', 'ff8a1f', '2b2b2b', 'd9a066', 'c0c6d0', False, False],
 'hedda': ['Museumsleiterin Hedda', 5, 'edda', 'eeeeee', '1f9d55', 'f5ead0', '4a3a2a', 'f1c29a', '', False, False],
 'frida': ['Werkfeuerwehrfrau Frida', 5, 'feo', '2b2b2b', 'c0392b', 'c0c6d0', '1d2340', 'e0a878', 'c0c6d0', False, False],
 'rudi': ['Wertstoff-Chef Rudi', 5, 'inert', '7a4a2a', 'ff9800', '2b2b33', '2e3a5c', 'f1c29a', 'ff9800', True, False],
 'ben': ['Ben', 5, 'edda', '39262c', '519857', 'ffcb67', '354372', 'e7ae82', '', False, True],
 'lea': ['Lea', 5, 'clara', 'f4b545', '23a5a2', 'ffcb67', '354372', 'f2cfa0', '', True, True],
 'ordo': ['Archivar Ordo', 6, 'konsul', '8a8a8a', '5d4037', 'f5ead0', '3a2a22', 'f7d2b3', '', True, False],
 'lumi': ['Lichtmeisterin Lumi', 6, 'kaya', 'ff5a2a', '2b2b33', 'ff5a2a', '1d2340', 'f7c9a1', '', False, False],
 'ruth': ['Physikerin Ruth', 6, 'dima', 'c49a3a', 'ffffff', '2d6cdf', '2e3a5c', 'f1c29a', '', True, False],
 'niels': ['Atomschmied Niels', 6, 'kris', '7a4a2a', 'c0392b', 'ffd23f', '2b2b2b', 'e0a878', '', False, False],
 'greta': ['Rohstoffrätin Greta', 6, 'edda', 'f2c14e', '1f9d55', 'ffffff', '2e3a5c', 'f7c9a1', '', False, False],
 'nils': ['Nils', 6, 'clara', '403026', 'ab51b8', 'ffcb67', '354372', 'f2cfa0', '', False, True],
 'emma': ['Emma', 6, 'edda', '39262c', '3863cd', 'ffcb67', '354372', 'b57759', '', False, True],
 'ina': ['Ionenschmiedin Ina', 7, 'kaya', 'c0392b', '5d4037', 'ffb4a0', '2b2b2b', 'f7c9a1', '', False, False],
 'gitta': ['Gitterbauerin Gitta', 7, 'kaya', 'f2c14e', '2d6cdf', 'bfe6a8', '2e3a5c', 'e0a878', '', False, False],
 'konrad': ['Wiegemeister Konrad', 7, 'konsul', '5d4037', '8d5a2b', 'ffffff', '3a2a22', 'f1c29a', '', True, False],
 'sola': ['Siedemeisterin Sola', 7, 'oskar', '2b2b2b', 'dfe6ee', '3f8fd6', '2e3a5c', 'd9a066', '', False, False],
 'mina': ['Ärztin Dr. Mina', 7, 'agnes', '6b3e26', 'ffffff', '1f9d55', '2e3a5c', 'f7d2b3', '', True, False],
 'bernd': ['Landwirt Bernd', 7, 'salvatore', 'c49a3a', '6b8e23', 'e8a33d', '3a4a5c', 'e0a878', '8d5a2b', False, False],
 'lotta': ['Lotta', 7, 'clara', '403026', '519857', 'ffcb67', '354372', 'e7ae82', '', False, True],
 'jonas': ['Jonas', 7, 'edda', '39262c', '23a5a2', 'ffcb67', '354372', 'f2cfa0', '', False, True],
 'tessa': ['Gleichungsprofi Tessa', 8, 'dima', 'c0392b', '8e5bd9', 'ffffff', '2e3a5c', 'f7c9a1', '', False, False],
 'reiner': ['Prüfmeister Reiner', 8, 'egon', '5d4037', '5d4037', 'f5ead0', '2b2b2b', 'e0a878', '', True, False],
 'gala': ['Elementbauerin Gala', 8, 'mona', 'f2c14e', 'c8743a', '9aa3ad', '2e3a5c', 'f1c29a', '', False, False],
 'lysander': ['Galvanikmeister Lysander', 8, 'egon', '2b2b2b', '6b7a8f', '7fc3ef', '1d2340', 'd9a066', '', False, False],
 'aki': ['Akku-Technikerin Aki', 8, 'elektra', '1d2340', '1f9d55', 'ffe14d', '2b2b33', 'f7d2b3', '', False, False],
 'wendel': ['Recyclinghof-Chef Wendel', 8, 'inert', 'c49a3a', '2d6cdf', 'ff9800', '3a4a5c', 'e0a878', 'ff9800', False, False],
 'nora': ['Nora', 8, 'clara', '403026', '3863cd', 'ffcb67', '354372', 'b57759', '', False, True],
 'fiete': ['Fiete', 8, 'edda', '39262c', 'ee6741', 'ffcb67', '354372', 'e7ae82', '', False, True],
 'lewin': ['Bindungsmeister Lewin', 9, 'kris', '8a8a8a', 'c0392b', 'ffffff', '2b2b2b', 'f7d2b3', '', False, False],
 'raimund': ['Modellbauer Raimund', 9, 'kris', '5d4037', '8e5bd9', 'ffd23f', '2e3a5c', 'e0a878', '', False, False],
 'undine': ['Brunnenmeisterin Undine', 9, 'clara', '2d6cdf', '9fd6ff', 'ffffff', '1d2340', 'f7c9a1', '', False, False],
 'svea': ['Sanitäterin Svea', 9, 'agnes', 'f2c14e', 'e8412c', 'ffffff', '2e3a5c', 'f1c29a', '', False, False],
 'friedo': ['Ingenieur Friedo', 9, 'aurelius', '6b3e26', '6b7a8f', 'ff9800', '2b2b33', 'd9a066', 'ffd23f', False, False],
 'wiebke': ['Energieberaterin Wiebke', 9, 'oskar', 'c0392b', '1f9d55', 'ffffff', '3a4a5c', 'f7d2b3', '', False, False],
 'leo': ['Leo', 9, 'clara', '403026', '23a5a2', 'ffcb67', '354372', 'f2cfa0', '', True, True],
 'ida': ['Ida', 9, 'edda', '39262c', 'ab51b8', 'ffcb67', '354372', 'b57759', '', False, True],
 'iris': ['Gärtnerin Iris', 10, 'clara', 'c0392b', '8e3fa0', '9be3b0', '3a5a2c', 'f7c9a1', 'f2c14e', False, False],
 'juna': ['Höhlenführerin Juna', 10, 'mira', '2b2b2b', '8a7c6b', 'ffd23f', '2e3a5c', 'c48a5a', 'ffd23f', False, False],
 'nele': ['Bademeisterin Nele', 10, 'clara', 'f2c14e', '2d8fe0', 'ffffff', '1d2340', 'e0a878', '', False, False],
 'tina': ['Laborantin Tina', 10, 'lena', '5d4037', 'ffffff', '9a6aff', '2e3a5c', 'f1c29a', '', True, False],
 'helga': ['Hausmeisterin Helga', 10, 'inert', '8a8a8a', 'c8743a', '3fa7c9', '444a55', 'f7d2b3', '', True, False],
 'vera': ['Verbraucherschützerin Vera', 10, 'edda', '2b2b2b', '1f9d55', 'ffffff', '3a4a5c', 'd9a066', '', True, False],
 'lia': ['Lia', 10, 'clara', '403026', 'ee6741', 'ffcb67', '354372', 'e7ae82', '', True, True],
 'jan': ['Jan', 10, 'edda', '39262c', '519857', 'ffcb67', '354372', 'f2cfa0', '', False, True],
 'paulo': ['Raffinerie-Ingenieur Paulo', 11, 'egon', '5d4037', 'f2c14e', '6b7a8f', '2b2b33', 'd9a066', 'ffd23f', False, False],
 'ilka': ['Destillateurin Ilka', 11, 'lena', 'f2c14e', 'b5651d', 'ffffff', '3a2a22', 'f7c9a1', '', False, False],
 'ylva': ['Klimaforscherin Ylva', 11, 'hella', 'eeeeee', '2d8fe0', 'ffffff', '1d2340', 'f1c29a', '', False, False],
 'rieke': ['Landwirtin Rieke', 11, 'clara', '8a5a2b', '4cb050', 'ffd23f', '3a5a2c', 'e0a878', 'c8743a', False, False],
 'svenja': ['Kunststofftechnikerin Svenja', 11, 'karla', '8e5bd9', 'f2c14e', '2d6cdf', '2e3a5c', 'f7d2b3', '', False, False],
 'jonte': ['Moderator Jonte', 11, 'konsul', '2b2b2b', '8e5bd9', 'ffffff', '2e3a5c', 'a8714a', '', True, False],
 'thea': ['Thea', 11, 'clara', '403026', 'ab51b8', 'ffcb67', '354372', 'b57759', '', False, True],
 'kosta': ['Kosta', 11, 'edda', '39262c', '3863cd', 'ffcb67', '354372', 'e7ae82', '', False, True]}
title,world,role,hair,coat,trim,pants,skin,hat,glasses,child=residents[person]
iRole=(world-3)*3+list(residents).index(person)%3
rng.seed(17+list(residents).index(person))
leader=role in ('edda','clara','buerg','feo','mira','hella')
lab=role in ('lena','oskar','hugo','kaya','kris','egon','mona','agnes','karla')
rival=not leader and not lab
accent=['ff9d26','ee5431','ffbc44','9863ff','ff66a9','ffcc16','5bcfff','90e445','ff6737'][world-3]
iris=['247293','628137','7b402f','5b42a2','198577'][iRole%5]
build=[.99,.96,1.04,1.06,1.13,1.03,1,1.18,1.07,1.05,.94,1.03,1.05,.96,1.13,1.03,1.11,1.12,.98,.93,1.15,1.03,1,1.04,1.03,.96,1.14][iRole]
legs=[1,.94,1.02,.92,1,.91,.98,.89,1,.94,1.04,.88,.88,.99,.96,1,.88,1.05,.99,.93,.97,.94,.86,.92,1.01,.97,1.03][iRole]
blush=mix(skin,'c3362c',.55)
shoeColor,shoeEdge=('25314d',accent) if lab else ('392435',gold)
def dot(c,p,r,k=4):oval(c,p,r,k,9,6)
def stroke(c,path,r=5,k=0):tube(c,path,r,k,7,2)
def gem(c,p,r):oval(c,p,(r,r*1.25,r*.65),5,5,4,rot(.2,0,.1))
part('Hips','Root',(0,855,0))
hem(navy,[(797,105,71),(818,158,92),(865,177,106),(935,160,91),(960,146,86)],28)
for sign,tag in [(-1,'R'),(1,'L')]:
    s=sign
    part('Thigh'+tag,'Hips',(s*88,855,0))
    def leg(rows):return [(y,w,d,s*x,z) for y,w,d,x,z in rows]
    hem(pants,leg([(445,49,59,105,17),(463,70,72,105,16),(493,75,79,105,13),(516,69,76,105,7),(525,78,79,104,4),(552,76,80,103,0),(652,85,91,99,0),(760,88,103,93,0),(834,90,100,86,0),(877,83,90,86,0),(899,60,61,83,0)]),20,.91,4)
    tube('495e7d',[(s*181,775,-17),(s*187,675,-11),(s*174,554,-7),(s*169,504,1)],2,n=5)
    part('Shin'+tag,'Thigh'+tag,(s*105,482,14))
    hem(pants,leg([(136,53,53,114,0),(222,62,69,112,-4),(248,70,73,112,-7),(262,61,65,112,-8),(277,72,78,112,-7),(306,68,73,110,-6),(377,66,73,108,0),(430,63,69,106,7),(451,66,75,105,14),(479,66,69,105,17),(512,50,53,104,15)]),18,.97,4)
    part('Boot'+tag,'Shin'+tag,(s*114,105,0))
    x=114*s
    def shoe(p,a,j):return V((p.x+p.z*s*.11,p.y+max(p.z-133,0)*.16,p.z))
    loft(ink,[(2,77,136,x,42),(8,86,144,x,42),(24,87,144,x,42),(34,85,142,x,42)],16,0,.68,shoe)
    loft(shoeEdge,[(26,86,143,x,42),(35,87,143,x,42),(40,84,143,x,42)],16,3,.68,shoe)
    loft(shoeColor,[(36,84,143,x,42),(59,82,141,x,42),(80,81,138,x,42),(100,77,119,x,27),(119,72,87,x,4),(154,70,76,x,0),(205,78,84,x,-5),(226,76,79,x,-5)],16,3,.8,shoe)
    band(dark,x,-5,206,87,94,37,3,.78)
    band(shoeEdge,x,-5,225,89,95,13,3,.78)
    for j in range(3):
        y=105+j*31;z=[126,89,76][j]
        tube('f4bb72',[(x-41,y+1,z-13),(x,y+3,z+4),(x+41,y-1,z-13)],4,0,6)
        for t in [-1,1]:oval(gold,(x+41*t,y,z-15),7,4,7,4)

part('Torso','Hips',(0,935,0))
loft(skin,[(1282,57,51,0,6),(1370,57,52,0,13),(1440,69,60,0,15)],22,1)
hem(coat,[(780,174,128),(798,198,144),(850,194,139),(953,170,130),(1110,174,128),(1240,185,118),(1290,167,102),(1337,84,76)],28)
band(trim,0,0,811,201,147,21)
band(trim,0,6,1335,101,95,58,n=22)
for s in [-1,1]:
    tube(trim,[(s*86,1315,75),(s*109,1289,96),(s*15,1209,135)],14,0,8)
if lab or role in ('dima','elektra','halina'):
    for s in (-1,1):
        hem(coat,[(572,103,145,s*114,0),(614,106,146,s*111,0),(808,104,144,s*100,0),(856,91,126,s*98,0)],16,.45)
        stroke(trim,[(s*96,1314,73),(s*111,1235,103),(0,1094,138)],13)
        stroke('bad0dc',[(s*101,1306,84),(s*149,1200,92),(s*108,1192,124),(s*127,1155,112),(0,1064,139)],8)
        softbox('deeaf5',(s*116,792,128),(65,66,14),9)
        softbox(trim,(s*116,854,143),(66,10,6),4)
    for y in range(844,1078,66):dot(steel,(0,y,143),10)
    softbox(navy,(103,1110,119),(49,38,10),7)
    softbox(accent,(103,1119,130),(41,19,6),3)
    if role=='hugo':
        softbox('60322b',(0,879,157),(170,257,17),19,3)
        for s in [-1,1]:
            stroke(leather,[(s*130,1294,31),(s*120,1198,99),(s*103,1099,173)],22,3)
            dot(gold,(s*103,1099,187),14)
    if role=='halina':
        band(trim,0,0,977,184,147,98)
        for i in [-1,0,1]:softbox(aqua,(i*39,977,150),(19,19,17),4,5,rot(.4,.6,.7))
elif role in ('feo','mira','hella'):
    band(ink,0,0,904,195,146,69,3)
    softbox(gold,(0,904,145),(45,32,12),6,4)
    for s in [-1,1]:
        softbox(tint(coat,.75),(s*101,1099,112),(65,69,19),9)
        softbox(trim,(s*101,1165,128),(66,15,7),4)
        softbox(leather,(s*151,855,103),(59,66,35),9,3)
    if role=='feo':
        for y in (811,987,1213):band('ffee65',0,0,y,205 if y<850 else 183,148,34)
    if role=='hella':
        band(snow,0,0,1342,129,117,76)
        stroke(snow,[(-78,1329,69),(-131,1201,119),(-152,981,117)],29)
elif rival:
    hem(hat or trim,[(442,296,80,0,-227),(555,282,84,0,-216),(934,222,70,0,-164),(1251,212,81,0,-96),(1304,169,64,0,-77)],22,.74)
    for s in [-1,1]:
        stroke(gold,[(s*216,1278,12),(s*109,1168,111),(0,1106,145)],10,4)
        softbox(trim,(s*168,1291,4),(73,22,80),12,4)
        for y in (888,974,1056):dot(gold,(s*64,y,127),13)
    gem(accent,(0,1102,147),39)
    band(ink,0,0,848,199,147,60,3)
    softbox(gold,(0,848,149),(44,32,12),7,4)
else:
    hem(coat,[(546,245,173),(601,241,172),(844,187,136)],24,.81)
    band(gold,0,0,912,193,142,36,4)
    for s in [-1,1]:
        stroke(trim,[(s*118,1304,63),(s*83,1190,117),(0,1117,141)],18)
    if role in ('buerg','edda'):
        tube(trim,[(s,1314-i*49,93+47*sin(pi*i/9),41) for i,s in enumerate(range(-142,159,33))],1,0,10,2,Z,.31)
        gem('50dbfd',(95,971,157),33)
    else:
        for i in range(6):dot('fe8b93',(34*cos(i*pi/3),1185+34*sin(i*pi/3),145),23)
        dot(gold,(0,1185,158),18)
for s,tag in [(-1,'R'),(1,'L')]:
    part('Arm'+tag,'Torso',(s*190,1264,0))
    def arm(rows):return [(y,w,d,s*x,z) for y,w,d,x,z in rows]
    hem(coat,arm([(958,63,70,249,-15),(989,86,87,242,-19),(1006,90,92,243,-23),(1020,77,79,240,-24),(1044,91,93,232,-20),(1064,87,84,229,-18),(1078,79,80,230,-17),(1148,81,87,220,-13),(1221,82,89,206,0),(1261,80,84,195,0),(1292,62,69,178,-3),(1310,39,47,168,-3)]),22,.95,6)
    part('Cuff'+tag,'Arm'+tag,(s*246,970,-17))

    hem(coat,arm([(784,63,61,277,25),(802,69,66,274,24),(847,68,72,269,15),(910,73,71,258,-10),(927,66,67,255,-12),(943,78,79,252,-15),(960,80,81,248,-16),(978,72,75,246,-20),(993,70,73,245,-22)]),20,.94,3)
    band(trim,s*279,25,773,58,60,51)
    band(coat,s*275,19,822,77,78,63)
    band(gold,s*275,22,796,78,79,6,4)
    oval(gold,(s*351,819,28),12,4)
    part('Hand'+tag,'Cuff'+tag,(s*278,781,25))
    loft(skin,arm([(670,29,44,297,48),(681,44,56,296,49),(716,45,62,292,40),(748,38,53,286,31),(771,37,41,282,27)]),16,1,.86)
    for j in range(4):
        z=7+27*j;dy=[12,1,0,9][j]
        tube(skin,[(s*306,691,z,13),(s*303,656+dy,z+5,13),(s*282,636+dy,z+9,12),(s*264,642+dy,z+11,8)],1,1,8,2,Z,.91)
    tube(skin,[(s*272,737,65,21),(s*260,713,89,19),(s*250,684,99,15),(s*250,675,96,7)],1,1,10,2)
    if role in ('feo','mira','hugo'):
        band(trim,s*260,-3,914,81,86,33)
        part('Boot'+tag)
        band(shoeColor,s*114,-2,269,87,86,112,3)
        band(accent,s*114,-2,326,89,90,16,4)
part('HandL')
# Local Z points up when the elbow bends.
def handle(c,a,b,r=16):tube(c,[(278,688,a),(278,688,b)],r,3,9)
def rod(p,q,r=10,c=steel):tube(c,[p,q],r,4,8)
if child:
    handle(leather,-65,127,12)
    hoop(gold,(278,688,201),X*88,Z*88,11,4)
    oval('7de2ed',(278,688,201),(80,8,80),5)
elif person in ('berta','eddi'):
    handle(leather,-38,130,16)
    if person=='berta':
        oval('c67b3a',(278,688,175),(108,73,137),3)
        for z in [111,172,233]:oval(cream,(278,622,z),(65,13,16))
    else:
        handle('d9944d',90,199,50)
        for x,z,c in [(245,232,'e883a0'),(314,232,'f8df99'),(278,300,'acdb84')]:dot(c,(x,688,z),54,0)
elif person in ('rudi','wendel','helga','friedo'):
    handle(steel,-138,185,19)
    hoop(steel,(278,688,253),X*77,Z*77,19,4)
elif person in ('iris','rieke','bernd'):
    handle('37794c',-70,316,10)
    for x in [-1,1]:oval('79c44d',(278+46*x,688,181),(61,22,32))
    for j in range(6):dot('ffd151',(278+58*cos(j*pi/3),688,334+58*sin(j*pi/3)),36,0)
    dot('b45530',(278,658,334),35,0)
elif role in ('buerg','edda','clara','konsul'):
    softbox(leather if role!='konsul' else ink,(278,688,125),(123,24,164),11,3)
    softbox(cream,(278,662,133),(108,5,139),4)
    for j in range(5):softbox(navy,(278,653,220-31*j),(73-6*j,4,4),2)
    dot(accent,(325,651,68),26)
    if role=='konsul':
        for j in range(7):softbox(ink,(205+19*j,648,160),(4+j%3,6,56),2)
elif role in ('lena','oskar','phlogo','basilius','agnes'):
    handle(ink,-59,116,22)
    oval(accent if role not in ('phlogo','basilius') else 'a3ef34',(278,688,167),(91,91,97),5,14,9)
    handle('bcf9ff',224,348,38);handle(gold,336,366,51)
    dot(snow,(241,607,197),12,6)
    if role=='agnes':
        for a in [0,pi/2]:softbox(snow,(278,597,170),(46,5,11),3,6,rot(0,a,0))
    if role=='oskar':
        handle(steel,355,498,8)
        dot('e44229',(278,688,493),17)
elif role in ('feo','mira','hugo'):
    handle(leather,-278,466,22)
    if role=='mira':tube(steel,[(30,688,354,2),(142,688,421,31),(278,688,441,40),(420,688,421,31),(529,688,354,2)],1,4,10,3)
    elif role=='feo':
        softbox(steel,(331,688,414),(108,28,66),17,4)
        softbox('dd3933',(409,688,406),(53,30,96),13,3,rot(0,.15,0))
    else:softbox(steel,(278,688,431),(154,69,80),16,4)
    softbox(ink,(278,688,433),(49,71,82),8,4)
    softbox(gold,(278,688,433),(24,75,84),7,4)
elif role in ('inert','aurelius','wirrwarr','kurzschluss','nimbus','salvatore'):
    handle(ink,-725,467,18)
    for z in [-721,93,412]:handle(gold,z,z+37,28)
    if role=='inert':
        hoop(steel,(278,688,576),X*124,Z*124,14,4)
        dot('415162',(278,688,576),69)
        rod((187,686,486),(369,686,666),14,gold)
    if role=='aurelius':
        handle(gold,443,602,18)
        for i in range(8):
            a=tau*i/8
            rod((278,688,601),(278+147*cos(a),688,601+147*sin(a)),13,gold)
        dot(gold,(278,688,601),91)
    if role=='wirrwarr':
        for i in range(3):softbox([accent,trim,hat][i],(278+37*(-1)**i,688,456+i*84),(65,65,65),8,5,rot(.25,.5,i*.74))
    if role=='kurzschluss':stroke(gold,[(278,688,440),(372,688,605),(203,688,581),(307,688,777)],23,6)
    if role=='nimbus':
        for i in range(5):dot(snow,(278+57*(i-2),688,504+52*sin(i)),73)
    if role=='salvatore':
        softbox(coat,(278,688,564),(174,32,114),8)
        for i in [-1,0,1]:gem(gold,(278+i*90,648,564),36)
elif role in ('kaya','kris','halina'):
    handle(steel,-110,161)
    softbox(ink,(278,688,167),(123,88,16),7)
    for j in [-1,0,1]:
        softbox([aqua,accent,snow][j+1],(278+j*64,688,230+42*(j==0)),(48,48,48),7,5,rot(.45,.49,j*.5))
elif role in ('dima','mona','karla'):
    handle(ink,-80,233)
    if role=='dima':
        for j in [-1,1]:hoop(gold,(278,688,284),V((110,0,j*80)),V((-j*32,42,44)),8,4)
        dot(trim,(278,688,284),55)
    if role=='mona':
        for s in [-1,1]:
            p=(278+115*s,688,345)
            rod((278,688,256),p,15)
            dot(snow,p,43)
        dot('e93537',(278,688,256),77)
    if role=='karla':
        for j in range(4):
            p=(278+49*(-1)**j,688,193+j*78)
            if j:rod(prev,p,14,gold)
            dot(ink,p,42);prev=p
elif role in ('egon','elektra'):
    handle(ink,-62,142)
    softbox(navy,(278,688,213),(108,52,128),16,3)
    softbox(aqua,(278,629,259),(87,8,55),6,6)
    for j in [-1,1]:
        dot('fa452f' if j==1 else gold,(278+52*j,626,147),25)
        rod((278+65*j,688,326),(278+65*j,688,433),14)
else:
    assert role=='hella'
    handle(steel,-113,429)
    for i in range(3):
        a=tau*i/3
        p=(278+130*cos(a),688+130*sin(a),410)
        rod((278,688,410),p);dot(trim,p,49)
    dot(gold,(278,688,410),32)
# Head sculpt with a short jaw, full cheeks and an inset eye line.
part('Head','Torso',(0,1390,11))
faceRings=[(1387,24,42,0,65),(1394,51,69,0,49),(1408,78,87,0,40),(1428,99,102,0,32),(1455,119,117,0,25),(1478,129,126,0,19),(1501,135,131,0,14),(1526,137,135,0,11),(1552,139,138,0,10),(1586,142,142,0,9),(1626,134,140,0,6),(1666,111,118,0,2),(1697,77,88,0,-3),(1711,23,36,0,-6)]
def sculpt(p,a,j):
    x,y,z=p
    if cos(a)>.0:
        q=abs(x)
        p.z+=exp(-((y-1470)/29)**2-((q-74)/35)**2)*7-3*exp(-((y-1520)/26)**2-((q-55)/35)**2)
    return p
def skinDye(c,p,a,t,j):
    x,y,z=p;q=abs(x)
    w=exp(-((q-79)/31)**2-((y-1470)/25)**2)*.68 if z>65 else 0
    return mix(mix(tint(skin,.88),skin,min(1,(y-1376)/78)),blush,w)
loft(skin,faceRings,32,1,.87,sculpt,skinDye)
for s in [-1,1]:
    oval(skin,(s*135,1484,12),(29,43,25),1,16,10,rot(.21,0,-s*.2))
    oval(blush,(s*149,1486,27),(14,27,13),1,12,8)
    tube(skin,[(s*141,1462,38,3),(s*150,1484,40,6),(s*145,1496,39,4),(s*137,1499,37,1)],1,1,7)
    for x,y,z,r in [(71,1471,132,2.4),(84,1465,124,1.9),(92,1473,119,2.3)]:
        oval('c46948',(x*s,y,z),r,1,7,4)
    # Brows
    tube(hair,[(s*19,1562,146,4),(s*43,1574,144,14),(s*69,1575,134,13),(s*106,1565,114,2)],1,2,8,3)
    part('Eye'+str(s),'Head',(s*58,1514,135))
    A=rot(0,s*.37,s*.055);o=V((s*58,1514,132))
    def eye(c,p,r,k=7,n=14,m=8):
        oval(c,o+A@V((p[0]*s,p[1],p[2])),r,k,n,m,A)
    eye('5f2d2c',(0,2,-1),(33,33,10))
    eye('fff5e4',(0,-1,1),(32,30,11))
    eye('23182a',(-4,-1,9),(23,29,8))
    eye(iris,(-4,-4,12),(20,24,7))
    eye(mix(iris,cream,.35),(-4,-13,15),(16,14,4))
    eye('14182a',(-4,3,16),(15,21,5))
    eye('fffeee',(-5-6*s,12,21),(7,8,2.8),6,10,6)
    eye('edffff',(-3+10*s,-11,20),(3,3,2),6,8,5)
    tube('311b26',[(*tuple(o+A@V((s*x,y,z))),r) for x,y,z,r in [(-32,2,2,1),(-22,24,5,3),(0,32,5,4),(25,23,4,4.7),(34,6,0,3),(39,10,-1,1)]],1,2,6)
    part('Head')
loft('ffa777',[(1463,5,6,0,147),(1468,12,9,0,148),(1474,10,12,0,149),(1495,4,4,0,142)],14,1,paint=lambda c,p,a,t,j:mix(blush,skin,j*.6))

part('Head')
oval('843b33',(0,1427,133),(36,14,7),1,18,8)
for i,p in enumerate(cur['v'][-162:]): p.y+=10*(p.x/36)**2
oval('fe916a',(0,1421,139),(23,7,3),1)
def cap(p,a,j):
    p.y+=(max(0,cos(a))*159+36*sin(a)**2)*[1,.9,.68,.39,.2,.08,0,0][j]
    return p
loft(hair,[(1405,75,92,0,-23),(1434,119,124,0,-22),(1487,148,146,0,-20),(1558,158,158,0,-16),(1631,160,159,0,-11),(1695,131,135,0,-10),(1726,90,90,0,-8),(1740,41,40,0,-5)],32,2,fn=cap)
def lock(path,c,norm,thin=.52,sub=3,glint=.85):
    normal=unit(norm);v=(V(path[1][:3])-V(path[0][:3])).normalized()
    side=v.cross(normal).normalized()
    def copperPaint(col,p,a,t,j):
        lit=1.04+.115*cos(a)-.05*sin(a*2)
        h=exp(-((t-.44+.06*sin(a))/.19)**2)*max(0,cos(a-.59))**6
        return mix(col*lit,'fffefa',glint*(.35*h+.05*max(0,cos(a*3))**5))
    tube(c,path,1,2,9,sub,side,thin,paint=copperPaint)
def point(a,r,y,w):return (sin(a)*r,y,cos(a)*r-11,w)
# Hairline and sideburns follow the cheek curve.
for s in [-1,1]:
    lock([(s*103,1657,57,38),(s*134,1588,66,34),(s*136,1517,54,24),(s*129,1481,50,3)],hair,(s,0,.4))
    if role in ('inert','aurelius','phlogo','salvatore','kurzschluss','basilius','konsul','hugo'):
        tube(hair,[(s*2,1456,153,6),(s*25,1458,161,19),(s*60,1445,145,17),(s*84,1451,135,9),(s*94,1462,121,1)],1,2,12,3,Y,.76)
if glasses:
    for s in (-1,1):
        p=(s*60,1517,164)
        frame=ink if world%2 else '4a3156'
        if role in ('egon','kaya','phlogo','elektra','hugo'):
            tube(frame,[(s*60+x,1517+y,164) for x,y in [(-50,22),(-41,38),(42,38),(50,22),(45,-31),(-38,-38),(-50,-22),(-50,22)]],6,4,6,1)
        else:hoop(frame,p,X*48,Y*(46 if role!='agnes' else 39),6,4,20)
        stroke(frame,[(s*106,1520,163),(s*135,1520,100),(s*152,1512,25)],5,4)
        dot(accent,(s*107,1524,167),7)
    stroke(ink,[(-13,1517,165),(0,1524,165),(13,1517,165)],5)
if role in ('inert','aurelius','hugo','phlogo','basilius','nimbus','egon'):
    for j in range(-4,5):
        x=j*29
        y={'inert':1294,'aurelius':1160,'basilius':1250,'nimbus':1211,'hugo':1324}.get(role,1368)+abs(j)*17
        lock([(x,1416+abs(j)*10,115-3*j*j,26),(x*.95,y+47,164-4*j*j,34),(x*.68,y,161-3*j*j,3)],hair,Z,.85)
if not hat:
    if role in ('oskar','phlogo','hugo','egon','elektra','karla'):
        for j in range(-3,4):
            x=j*41
            lock([(x*.8,1650,65,41),(x,1712,101,47),(x+34,1770-abs(j)*19,67,26),(x+69,1810-abs(j)*21,-14,2)],hair,Z,.79)
    else:
        for j in range(6):
            x=-115+j*42
            lock([(x-35,1705,65,21),(x-28,1658,121,37),(x+18,1606,142-.003*x*x,32),(x+41,1589+7*cos(j),141-.004*x*x,2)],hair,Z,.58)
if role in ('buerg','lena','feo','mira','dima','kaya','halina','kris','elektra','hella','mona','clara','agnes','edda','karla'):
    for s in [-1,1]:
        dot(gold,(s*151,1448,41),11)
        if role not in ('elektra','karla','edda'):
            lock([(s*98,1660,43,41),(s*154,1541,27,37),(s*172,1430,21,29),(s*138,1374,22,4)],hair,(s,0,.4))
    if role in ('mira','lena','hella','elektra'):
        lock([(0,1575,-112,81),(63,1554,-199,84),(143,1422,-235,89),(156,1221,-190,36),(222,1208,-168,2)],hair,Z,.91)
        dot(trim,(96,1507,-242),44)
    elif role in ('mona','kris','halina'):
        for s in [-1,1]:
            for j in range(6 if role!='mona' else 2):
                oval(hair,(s*(134+18*sin(j*3)),1510-j*59,-100+j*21),(61-j*4,63-j*4,69-j*5),2)
            dot(accent,(s*145,1207 if role!='mona' else 1426,-9 if role!='mona' else -72),35)
    elif role in ('agnes','kaya','dima','karla','clara','buerg'):
        oval(hair,(0,1607,-155),(122,110,110),2)
        if role in ('kaya','clara','dima'):
            oval(hair,(0,1745,-79),(108,101,103),2)
            band(accent,0,-77,1730,114,106,21)
    if role=='clara':
        for i in range(6):dot('fe90ad',(125+26*cos(i*pi/3),1610+26*sin(i*pi/3),132),19)
        dot(gold,(125,1610,142),16)
    if role=='edda':
        band(gold,0,0,1631,166,167,21,4)
        gem(aqua,(0,1631,166),26)
    if role=='hella':
        for s in [-1,1]:dot(snow,(s*155,1490,8),52)
        hoop(trim,(0,1519,2),X*167,Y*225,13,0,24)
if person=='berta':
    band(snow,0,0,1680,197,192,115)
    for x in [-1,0,1]:oval(snow,(x*106,1771-abs(x)*33,0),(122,110,191))
elif hat:
    if role in ('mira','feo') or person in ('ferda','flora','otto','rudi','wendel','paulo','wanda','friendo','friedo'):
        oval(hat,(0,1661,0),(204,153,196),3,22,13)
        oval(hat,(0,1614,12),(224,20,236),3,24,8)
        for x in [-65,0,65]:oval('ffc633',(x,1669,1),(23,159-abs(x)*.25,202-abs(x)*.2),3)
        if role=='mira' or person in ('ferda','otto','rudi','wendel','paulo','wanda','friedo'):
            dot(ink,(0,1688,206),68);dot('fff6b8',(0,1688,239),52,6)
        else:
            gem(coat,(0,1680,211),54);gem(gold,(0,1681,242),29)
            oval(coat,(0,1734,-18),(28,112,215),3)
    elif role in ('aurelius','basilius','nimbus'):
        oval(hat,(0,1625,0),(251,28,234),0,24,8)
        loft(hat,[(1611,185,176),(1733,167,165),(1840,117,127,23,-12),(1935,63,64,69,-25),(1925,6,8,168,-23)],22)
        band(trim,0,0,1672,188,183,43)
        gem(accent,(0,1678,181),35)
        if role=='nimbus':
            for j in range(10):dot(snow,(187*sin(j*tau/10),1641,187*cos(j*tau/10)),53)
        else:dot(gold,(165,1915,-25),29)
    elif role=='buerg':
        oval(hat,(0,1647,0),(214,30,202),0,22,9,rot(0,0,-.08))
        oval(hat,(0,1708,0),(175,93,170),0)
        band(gold,0,0,1668,175,177,22)
        gem(aqua,(-109,1676,148),30)
    else:
        oval(hat,(0,1623,0),(227,20,213),3,24,8)
        h={'konsul':154,'inert':200,'wirrwarr':233,'salvatore':113,'kurzschluss':270}.get(role,103)
        loft(hat,[(1615,169,169),(1674,157,157),(1622+h,171,174),(1640+h,168,173)],22)
        band(trim,0,0,1666,171,173,43)
        if role=='kurzschluss':stroke(gold,[(25,1881,183),(-46,1791,183),(36,1791,183),(-31,1706,183)],13,6)
        elif role=='wirrwarr':
            for i in range(3):gem([trim,coat,gold][i],((i-1)*74,1763,166),30)
        else:gem(gold,(0,1665,176),26)
if role in ('wirrwarr','phlogo','kurzschluss','salvatore'):
    for s in [-1,1]:
        lock([(s*99,1612,7,48),(s*181,1575,-14,54),(s*239,1607,-34,3)],hair,Z,.96)
# Adjust skeleton pivots and geometry together so elbow and eye motion stay aligned.
for name,g in bone.items():
    for p in [g['pivot']]+g['v']:
        head=name.startswith(('Head','Eye'))
        width=(1.07 if role in ('hugo','oskar','salvatore','nimbus','konsul') else 1.015) if head else build
        p.x*=width
        p.z*=width
        p.y+=min(p.y,800)*(legs-1)
        if child:p*=.81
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

def pose(i,mode):
    t=i*tau/16
    wave=mode=='Greet'
    explain=mode=='Explain'
    a=sin(t/2)**2
    f={'Torso':(-.03+.018*sin(t),.047*cos(t),.014*sin(t)), 'Head':(.02+.044*cos(t),.105*sin(t),.034*sin(t)),
       'ArmL':(-.20,0,.17),'CuffL':(-1.40-.26*a*explain,.08,-.14),'HandL':(-.05,0,0),
       'ArmR':(-.04-.52*a*wave,0,-.11-a*(.95 if wave else .25 if explain else .035)),
       'CuffR':(-.19-a*(1.9 if wave else .88 if explain else .03),0,-.45*a*sin(t*3)*wave),
       'HandR':(-.08,0,.37*a*sin(t*3)*wave)}
    staff=role in ('inert','aurelius','wirrwarr','kurzschluss','nimbus','salvatore')
    angle=.89 if role in ('buerg','edda','clara','konsul') else 1.48 if staff else 1.32
    f['ArmL']=(-.045,0,.23+.035*(world%3))
    f['CuffL']=(-angle-(.09 if staff else .28)*a*explain,.04,-.16)
    f['HandL']=(.035*sin(t),0,.07*a*explain)
    f['Head']=(.02+.037*cos(t)+.12*a*explain,-.09*sin(t)-.26*a*explain,.035*sin(t)+(.15 if leader else .05)*a*wave)
    return f,(0,.006*sin(t),0)
doc['animations']=[]
for mode in ['Idle','Greet','Explain']:
    clip=dict(name=mode,samplers=[],channels=[])
    def track(n,path,times,values,kind):
        clip['channels'].append(dict(sampler=len(clip['samplers']),target=dict(node=nodes.index(n),path=path)))
        clip['samplers'].append(dict(input=times,output=accessor(values,kind),interpolation='LINEAR'))
    duration={'Idle':4.3,'Greet':2.3,'Explain':3.3}[mode]
    frameTimes=accessor([(duration*i/16,) for i in range(17)],'SCALAR',limits=True)
    poses=[pose(i%16,mode) for i in range(17)]
    for n in poses[0][0]:
        quats=[]
        for f,shift in poses:
            q=Euler(f[n],'XYZ').to_quaternion()
            quats.append((q.x,q.y,q.z,q.w))
        track(n,'rotation',frameTimes,quats,'VEC4')
    track('Hips','translation',frameTimes,[V(shift)+bone['Hips']['offset']*.001 for f,shift in poses],'VEC3')
    doc['animations'].append(clip)
doc['buffers']=[dict(byteLength=len(data))]
while len(data)%4:data.append(0)
desc=json.dumps(doc,separators=(',',':')).encode()
desc+=b' '*(-len(desc)%4)
(out/(person+'.glb')).write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(desc)+len(data)+28,len(desc),b'JSON')+desc+struct.pack('<I4s',len(data),b'BIN\0')+data)


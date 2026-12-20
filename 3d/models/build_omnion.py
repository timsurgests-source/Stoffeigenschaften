"""Generate Omnion from the existing Omniversum asset. No external dependencies."""
from pathlib import Path
import struct,json
root=Path(__file__).parent
b=(root/'omniversum.glb').read_bytes()
length=struct.unpack_from('<I',b,12)[0]
g=json.loads(b[20:20+length])
buf=bytearray(b[length+28:])
def transform(i,fn,kind='3f'):
    a=g['accessors'][i]
    start=g['bufferViews'][a['bufferView']]['byteOffset']
    fmt=struct.Struct('<'+kind)
    points=[]
    for j in range(a['count']):
        off=start+j*fmt.size
        v=fn(*fmt.unpack_from(buf,off))
        fmt.pack_into(buf,off,*v)
        points.append(v)
    if 'min' in a:
        a['min']=list(map(min,zip(*points)))
        a['max']=list(map(max,zip(*points)))
def shift(x,y,z):return .65*x,.68*y,.72*z
for node in g['nodes']:
    node['translation']=shift(*node['translation'])
    prim=g['meshes'][node['mesh']]['primitives'][0]['attributes']
    name=node['name']
    scale=.40 if name=='Crown' else .48 if name.startswith('Tail') else .52 if name.startswith('Wing') else .77
    transform(prim['POSITION'],lambda x,y,z:(x*scale,y*scale,z*scale))
    def soften(r,g,b,a):
        if b>r and b>g:
            return (int(.82*r+.09*b),int(.76*g+.19*b),b,a)
        return r,g,b,a
    transform(prim['COLOR_0'],soften,'4H')
seen=set()
for clip in g['animations']:
    for chan in clip['channels']:
        if chan['target']['path']=='translation':
            i=clip['samplers'][chan['sampler']]['output']
            if i not in seen:transform(i,shift)
            seen.add(i)
g['asset']['generator']='Stoffmon / Omnion'
desc=json.dumps(g,separators=(',',':')).encode()
desc+=b' '*(-len(desc)%4)
(root/'omnion.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(desc)+len(buf)+28,len(desc),b'JSON')+desc+struct.pack('<I4s',len(buf),b'BIN\0')+buf)

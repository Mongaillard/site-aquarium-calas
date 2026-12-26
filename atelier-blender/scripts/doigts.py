import json,base64,numpy as np
S=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))); d=json.load(open(f'{S}/../jeu/assets/modeles/champion.json'))
buf=[base64.b64decode(b['uri'].split(',',1)[1]) for b in d['buffers']]
def acc(i):
    a=d['accessors'][i]; bv=d['bufferViews'][a['bufferView']]; n={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']]; T={5126:np.float32,5123:np.uint16,5121:np.uint8}[a['componentType']]; o=bv.get('byteOffset',0)+a.get('byteOffset',0)
    return np.frombuffer(buf[bv['buffer']][o:o+a['count']*n*np.dtype(T).itemsize],T).reshape(-1,n)
nom=lambda i:d['nodes'][i]['name']
F=('pouce','index','majeur','annulaire','auriculaire')
for an in d['animations']:
    r={}
    for c in an['channels']:
        n=nom(c['target']['node'])
        if c['target']['path']=='rotation' and (n.startswith(F) or n in('RightHand','LeftHand')):
            q=acc(an['samplers'][c['sampler']]['output']).astype(float); rest=np.array(d['nodes'][c['target']['node']].get('rotation',[0,0,0,1])); dot=np.abs((q*rest).sum(1)).clip(0,1); r[n]=np.degrees(2*np.arccos(dot)).round(0)
    print(an['name'],'durée',round(float(max(acc(s['input']).max() for s in an['samplers'])),2),{k:(int(v.min()),int(v.max())) for k,v in r.items()})
j=[x for x in d['nodes'] if 'skin' in x][0]; sk=d['skins'][j['skin']]; p=d['meshes'][j['mesh']]['primitives'][0]; J=acc(p['attributes']['JOINTS_0']); W=acc(p['attributes']['WEIGHTS_0']).astype(float); W/=W.sum(1,keepdims=True)
tot={}
for k in range(4):
    for a,b in zip(J[:,k],W[:,k]): 
        if b>.3: n=nom(sk['joints'][a]); tot[n]=tot.get(n,0)+1
print('sommets par os',{k:v for k,v in tot.items() if k.startswith(F) or 'Hand' in k})

import sexpdata, functools
from sexpdata import Symbol as S
LIBDIR='/usr/share/kicad/symbols/'
def sym(x): return isinstance(x,S) and x or None
def name(x): return x.value() if isinstance(x,S) else x
@functools.lru_cache(None)
def loadlib(lib):
    import os
    local = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib', lib + '.kicad_sym')
    return sexpdata.loads(open(local if os.path.exists(local) else LIBDIR+lib+'.kicad_sym').read())
def find(lib,n):
    for e in loadlib(lib)[1:]:
        if isinstance(e,list) and name(e[0])=='symbol' and e[1]==n: return e
def resolve_(lib,n):
    e=find(lib,n)
    for c in e:
        if isinstance(c,list) and name(c[0])=='extends':
            return resolve(lib,c[1]),e
    return e,e
def pins(lib,n):
    base,_=resolve(lib,n)
    out=[]
    def walk(x,unit=None):
        for c in x:
            if isinstance(c,list) and c and name(c[0])=='symbol':
                walk(c,c[1])
            elif isinstance(c,list) and c and name(c[0])=='pin':
                d={'etype':name(c[1])}
                for f in c:
                    if isinstance(f,list):
                        k=name(f[0])
                        if k=='at': d['x'],d['y'],d['rot']=f[1],f[2],f[3] if len(f)>3 else 0
                        if k=='length': d['len']=f[1]
                        if k=='name': d['name']=f[1]
                        if k=='number': d['num']=f[1]
                d['unit']=unit
                out.append(d)
    walk(base)
    return out
if __name__=='__main__':
    import sys
    for a in sys.argv[1:]:
        lib,n=a.split(':')
        print('==',a)
        for p in pins(lib,n): print('  ',p['num'],p['name'],p['etype'],p['x'],p['y'],p['rot'],p.get('unit'))
def resolve(lib,n):
    e=find(lib,n)
    for c in e:
        if isinstance(c,list) and name(c[0])=='extends':
            b,_=resolve(lib,c[1]); return b,e
    return e,e

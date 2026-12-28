import os, copy
from sexp import parse, find, find1, Sym
LIB='/usr/share/kicad/symbols'
_cache={}
def load_lib(lib):
    if lib not in _cache:
        own='/w/%s.kicad_sym'%lib      # project library kicad/MarVin2.kicad_sym
        _cache[lib]=parse(open(own if os.path.exists(own) else os.path.join(LIB,lib+'.kicad_sym')).read())[0]
    return _cache[lib]
def get_symbol(libid):
    lib,name=libid.split(':')
    L=load_lib(lib)
    for s in find(L,'symbol'):
        if s[1]==name:
            s=copy.deepcopy(s)
            ext=find1(s,'extends')
            if ext:
                base=get_symbol(lib+':'+ext[1])
                # merge: take base graphics/pins, override properties
                props={p[1]:p for p in find(s,'property')}
                nb=[Sym('symbol'),name]
                for e in base[2:]:
                    if isinstance(e,list) and e[0]=='property' and e[1] in props:
                        nb.append(props.pop(e[1]))
                    elif isinstance(e,list) and e[0]=='symbol':
                        e=copy.deepcopy(e); e[1]=e[1].replace(ext[1],name,1); nb.append(e)
                    else: nb.append(e)
                for p in props.values(): nb.append(p)
                s=nb
            return s
    raise KeyError(libid)
def pins(sym):
    """return list of dict(num,name,x,y,rot,len,unit,type)"""
    out=[]
    for sub in find(sym,'symbol'):
        parts=sub[1].rsplit('_',2); unit=int(parts[1])
        for p in find(sub,'pin'):
            at=find1(p,'at'); ln=find1(p,'length')
            out.append(dict(type=str(p[1]),num=find1(p,'number')[1],name=find1(p,'name')[1],x=float(at[1]),y=float(at[2]),rot=float(at[3]) if len(at)>3 else 0,len=float(ln[1]),unit=unit))
    return out

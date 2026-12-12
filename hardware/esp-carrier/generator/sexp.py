import re
TOK=re.compile(r'\s*(\(|\)|"(?:[^"\\]|\\.)*"|[^\s()"]+)')
class Sym(str): pass
def parse(s):
    pos=0; stack=[[]]
    for m in TOK.finditer(s):
        t=m.group(1)
        if t=='(':
            stack.append([])
        elif t==')':
            x=stack.pop(); stack[-1].append(x)
        elif t.startswith('"'):
            stack[-1].append(t[1:-1].replace('\\"','"').replace('\\\\','\\'))
        else:
            stack[-1].append(Sym(t))
    return stack[0]
def dump(x, ind=0):
    if isinstance(x,list):
        if not x: return '()'
        simple=all(not isinstance(e,list) for e in x)
        if simple: return '('+' '.join(dump(e) for e in x)+')'
        out='('+' '.join(dump(e) for e in x if not isinstance(e,list))
        for e in x:
            if isinstance(e,list): out+='\n'+'  '*(ind+1)+dump(e,ind+1)
        return out+')'
    if isinstance(x,Sym): return str(x)
    if isinstance(x,(int,float)): 
        return ('%.4f'%x).rstrip('0').rstrip('.') if isinstance(x,float) else str(x)
    return '"'+str(x).replace('\\','\\\\').replace('"','\\"')+'"'
def find(x,name):
    return [e for e in x if isinstance(e,list) and e and e[0]==name]
def find1(x,name):
    r=find(x,name); return r[0] if r else None

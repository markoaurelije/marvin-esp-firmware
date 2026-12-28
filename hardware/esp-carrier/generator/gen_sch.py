import sys, uuid, math
sys.path.insert(0,'/g')
from sexp import parse, dump, find, find1, Sym
from symlib import get_symbol, pins as sympins
import design as D
S=Sym
def U(): return str(uuid.uuid4())
ROOT=U()
out_items=[]
libsyms={}
def r2(v): return round(v*100)/100
def xf(px,py,rot):
    a=math.radians(rot); c=round(math.cos(a)); s=round(math.sin(a))
    x=px*c-py*s; y=px*s+py*c
    return x,-y
def eff(size=1.27,just=None,hide=False):
    e=[S('effects'),[S('font'),[S('size'),size,size]]]
    if just: e.append([S('justify')]+[S(j) for j in just])
    if hide: e.append([S('hide'),S('yes')])
    return e
pwr_n=[0]
def power_sym(net,x,y,direction):
    # direction: outward dir of stub in sch coords ('up','down','left','right')
    lib={'GND':'power:GND','+5V':'power:+5V','+3V3':'power:+3V3','VBUS':'power:VBUS'}[net]
    add_lib(lib)
    if net=='GND': rot={'down':0,'up':180,'left':270,'right':90}[direction]
    else: rot={'up':0,'down':180,'left':90,'right':270}[direction]
    pwr_n[0]+=1; ref='#PWR%02d'%pwr_n[0]
    vx,vy=xf(0, -3.81 if net=='GND' else 3.81, rot)
    out_items.append([S('symbol'),[S('lib_id'),lib],[S('at'),r2(x),r2(y),rot],[S('unit'),1],[S('exclude_from_sim'),S('no')],[S('in_bom'),S('yes')],[S('on_board'),S('yes')],[S('dnp'),S('no')],[S('uuid'),U()],
        [S('property'),'Reference',ref,[S('at'),r2(x),r2(y),0],eff(hide=True)],
        [S('property'),'Value',net,[S('at'),r2(x+vx),r2(y+vy),0],eff()],
        [S('property'),'Footprint','',[S('at'),x,y,0],eff(hide=True)],
        [S('property'),'Datasheet','',[S('at'),x,y,0],eff(hide=True)],
        [S('pin'),'1',[S('uuid'),U()]],
        [S('instances'),[S('project'),D.PROJECT,[S('path'),'/'+ROOT,[S('reference'),ref],[S('unit'),1]]]]])
def add_lib(libid):
    if libid in libsyms: return
    s=get_symbol(libid); s[1]=libid
    libsyms[libid]=s
def wire(x1,y1,x2,y2):
    out_items.append([S('wire'),[S('pts'),[S('xy'),r2(x1),r2(y1)],[S('xy'),r2(x2),r2(y2)]],[S('stroke'),[S('width'),0],[S('type'),S('default')]],[S('uuid'),U()]])
def label(net,x,y,direction):
    ang,j={'right':(0,['left','bottom']),'left':(180,['right','bottom']),'up':(90,['left','bottom']),'down':(270,['right','bottom'])}[direction]
    out_items.append([S('label'),net,[S('at'),r2(x),r2(y),ang],[S('fields_autoplaced'),S('yes')],eff(just=j),[S('uuid'),U()]])
def noconn(x,y):
    out_items.append([S('no_connect'),[S('at'),r2(x),r2(y)],[S('uuid'),U()]])
def text(t,x,y,size=2.0,bold=False):
    e=eff(size,just=['left','bottom'])
    if bold: e[1].append([S('bold'),S('yes')])
    out_items.append([S('text'),t,[S('exclude_from_sim'),S('no')],[S('at'),x,y,0],e,[S('uuid'),U()]])
pwrflags=[]
REFU={}
def place(p):
    add_lib(p['lib'])
    sym=libsyms[p['lib']]
    allpins=sympins(sym)
    placements=p['sch'] if isinstance(p['sch'],list) else [tuple(p['sch'])+(1,)]
    for (sx,sy,rot,unit) in placements:
        upins=[q for q in allpins if q['unit'] in (0,unit)]
        # properties
        props=[]
        lp={q[1]:q for q in find(sym,'property')}
        val=p['val']
        # ref/value placement: right of symbol bbox
        pts=[xf(q['x'],q['y'],rot) for q in upins] or [(0,0)]
        dirs=set()
        for q in upins:
            od=int((q['rot']+180+rot)%360); dirs.add(od)
        xs=[a for a,b in pts]; ys=[b for a,b in pts]
        minx,maxx,top,bot=min(xs),max(xs),min(ys),max(ys)
        if len(upins)>8:
            rx,ry,vx,vy,just=sx+minx+2.54,sy+top-1.5,sx+minx+2.54,sy+bot+3.5,['left']
            if 90 in dirs: rx,ry=sx+minx+2.54,sy+top-1.5
            if maxx-minx<25: vx=sx+minx
            if p['ref']=='U1': vy+=5   # long value, below the GND symbol
            if p['ref']=='U6': ry=vy=sy-9.1; vx=rx+5   # both above the box
        elif 0 not in dirs:
            rx,ry,vx,vy,just=sx+max(maxx,1.5)+1.5,sy-1.27,sx+max(maxx,1.5)+1.5,sy+1.27,['left']
        elif 90 not in dirs:
            rx,ry,vx,vy,just=sx+minx,sy+min(top,-2.54)-3.8,sx+minx,sy+min(top,-2.54)-1.4,['left']
            if minx==maxx: rx=vx=sx-2
        elif 270 not in dirs:
            rx,ry,vx,vy,just=sx+minx,sy+max(bot,2.54)+2.5,sx+minx,sy+max(bot,2.54)+4.9,['left']
        else:
            rx,ry,vx,vy,just=sx+minx-1,sy+top-1.5,sx+minx-1,sy+bot+3,['right']
        if p['lib']=='Device:R_Shunt': rx,ry,vx,vy,just=sx-2.5,sy-1.27,sx-2.5,sy+1.27,['right']
        if 'tpos' in p: rx,ry,vx,vy=(sx+p['tpos'][0],sy+p['tpos'][1],sx+p['tpos'][2],sy+p['tpos'][3])      # places for name and value, relative to the symbol
        pa=(360-rot)%360 if rot in (90,270) else 0
        f=lambda k,v,x,y,h,j=None:[S('property'),k,v,[S('at'),r2(x),r2(y),pa if not h else 0],eff(just=j,hide=h)]
        props.append(f('Reference',p['ref'],rx,ry,False,just))
        if p['lib'].startswith('Connector_Generic:Conn_02x'): vy=sy+max(bot,2.54)+3.2
        hidev=isinstance(p['sch'],list) and unit!=placements[-1][3]
        props.append(f('Value',val,vx,vy,hidev,just))
        props.append(f('Footprint',p['fp'],sx,sy,True))
        ds=find1(sym,'property')
        dsv=[q for q in find(sym,'property') if q[1]=='Datasheet']
        props.append(f('Datasheet',dsv[0][2] if dsv else '',sx,sy,True))
        props.append(f('LCSC',p['lcsc'],sx,sy,True))
        if p['note']: props.append(f('Note',p['note'],sx,sy,True))
        pinentries=[[S('pin'),q['num'],[S('uuid'),U()]] for q in upins]
        item=[S('symbol'),[S('lib_id'),p['lib']],[S('at'),sx,sy,rot]]
        item+=[[S('unit'),unit],[S('exclude_from_sim'),S('no')],[S('in_bom'),S('no' if p['lib'].startswith(('Mechanical:','Connector:TestPoint')) else 'yes')],[S('on_board'),S('yes')],[S('dnp'),S('no')],[S('uuid'),U()]]
        item+=props+pinentries
        item.append([S('instances'),[S('project'),D.PROJECT,[S('path'),'/'+ROOT,[S('reference'),p['ref']],[S('unit'),unit]]]])
        out_items.append(item)
        REFU.setdefault(p['ref'],item[[i for i,e in enumerate(item) if isinstance(e,list) and e[0]=='uuid'][0]][1])
        done=set()
        for q in upins:
            if q['num'] not in p['pins']:
                if q['type'] in ('no_connect',): continue
                raise SystemExit('unmapped pin %s.%s'%(p['ref'],q['num']))
            net=p['pins'][q['num']]
            px,py=xf(q['x'],q['y'],rot); ax,ay=sx+px,sy+py
            key=(r2(ax),r2(ay))
            if key in done: continue
            done.add(key)
            od=(q['rot']+180+rot)%360
            dvec={0:(1,0,'right'),90:(0,-1,'up'),180:(-1,0,'left'),270:(0,1,'down')}[int(od)]
            if net is None:
                if q['type']!='no_connect': noconn(ax,ay)
                continue
            L=2.54
            ex,ey=ax+dvec[0]*L,ay+dvec[1]*L
            wire(ax,ay,ex,ey)
            if net in D.POWER_NETS and dvec[1]==0 and any(p['pins'].get(q2['num'])==net and abs(sx+xf(q2['x'],q2['y'],rot)[0]-ax)<.01 and abs(sy+xf(q2['x'],q2['y'],rot)[1]-ay-2.54)<.01 for q2 in upins):
                wire(ex,ey,ex,ey+2.54); continue   # same power net on the next pin down: one symbol for both
            if net in D.POWER_NETS:
                if p['lib'].startswith('Connector_Generic') and dvec[2] in ('left','right'):
                    allys=[sy+xf(qq['x'],qq['y'],rot)[1] for qq in upins]
                    if ay<=min(allys)+0.01: vd='up'
                    elif ay>=max(allys)-0.01: vd='down'
                    else: vd=None
                    if vd is None:
                        power_sym(net,ex,ey,dvec[2]); continue
                    ny=ey+(2.54 if vd=='down' else -2.54)
                    wire(ex,ey,ex,ny); power_sym(net,ex,ny,vd)
                else: power_sym(net,ex,ey,dvec[2])
            else: label(net,ex,ey,dvec[2])
for p in D.parts: place(p)
# PWR_FLAGs
add_lib('power:PWR_FLAG')
for i,(net,x,y) in enumerate(getattr(D,'FLAGS',[('+5V',20.32,180.34),('GND',35.56,180.34),('EXT_5V',50.8,180.34),('VBUS_F',66.04,180.34)])):
    ref='#FLG%02d'%(i+1)
    out_items.append([S('symbol'),[S('lib_id'),'power:PWR_FLAG'],[S('at'),x,y,0],[S('unit'),1],[S('exclude_from_sim'),S('no')],[S('in_bom'),S('yes')],[S('on_board'),S('yes')],[S('dnp'),S('no')],[S('uuid'),U()],
      [S('property'),'Reference',ref,[S('at'),x,y-5,0],eff(hide=True)],[S('property'),'Value','PWR_FLAG',[S('at'),x,y-5.08,0],eff()],
      [S('property'),'Footprint','',[S('at'),x,y,0],eff(hide=True)],[S('property'),'Datasheet','',[S('at'),x,y,0],eff(hide=True)],
      [S('pin'),'1',[S('uuid'),U()]],[S('instances'),[S('project'),D.PROJECT,[S('path'),'/'+ROOT,[S('reference'),ref],[S('unit'),1]]]]])
    wire(x,y,x,y+2.54)
    if net in D.POWER_NETS: power_sym(net,x,y+2.54,'down')
    else: label(net,x,y+2.54,'down')
for t in getattr(D,'SCH_TEXT',[]): text(*t)
doc=[S('kicad_sch'),[S('version'),20250114],[S('generator'),'eeschema'],[S('generator_version'),'9.0'],[S('uuid'),ROOT],[S('paper'),getattr(D,'PAPER','A3')],
  [S('title_block'),[S('title'),getattr(D,'TITLE','MarVin2 ESP Carrier')],[S('date'),D.DATE],[S('rev'),D.REV],[S('company'),'MarVin2'],
   ]+[[S('comment'),i+1,t] for i,t in enumerate(getattr(D,'COMMENTS',['ESP8266 or ESP32-C3 carrier for the MarVin2 LED tile rev 2.2, joined by four wires','Fab: JLCPCB 2-layer 1.6 mm']))],
  [S('lib_symbols')]+list(libsyms.values())]+out_items+[[S('sheet_instances'),[S('path'),'/',[S('page'),'1']]],[S('embedded_fonts'),S('no')]]
open(sys.argv[1],'w').write(dump(doc)+'\n')
import json; json.dump({'root':ROOT,'refs':REFU},open('/t/refuuid.json','w'))
print('symbols',len(D.parts),'items',len(out_items))

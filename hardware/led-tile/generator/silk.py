import pcbnew
from pcbnew import VECTOR2I_MM as V, FromMM as MM, ToMM
def text(b,s,x,y,size=1.0,th=0.15,layer=None,just='c',bold=False,angle=0,w=None):
    t=pcbnew.PCB_TEXT(b); t.SetText(s); t.SetLayer(layer if layer is not None else pcbnew.F_SilkS)
    t.SetTextSize(V(w or size,size)); t.SetTextThickness(MM(th)); t.SetPosition(V(x,y))
    if angle: t.SetTextAngleDegrees(angle)
    t.SetHorizJustify({'l':pcbnew.GR_TEXT_H_ALIGN_LEFT,'c':pcbnew.GR_TEXT_H_ALIGN_CENTER,'r':pcbnew.GR_TEXT_H_ALIGN_RIGHT}[just])
    if t.GetLayer()==pcbnew.B_SilkS: t.SetMirrored(True)
    b.Add(t); return t
def text_w(b,s,size=1.0,th=0.15,w=None):
    """Width in mm of a text, measured on an object that is never added to the board."""
    t=pcbnew.PCB_TEXT(b); t.SetText(s); t.SetTextSize(V(w or size,size)); t.SetTextThickness(MM(th))
    bb=t.GetBoundingBox(); return pcbnew.ToMM(bb.GetWidth())
def line(b,x1,y1,x2,y2,w=0.15,layer=pcbnew.F_SilkS):
    s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(layer); s.SetWidth(MM(w)); s.SetStart(V(x1,y1)); s.SetEnd(V(x2,y2)); b.Add(s)
def rect(b,x1,y1,x2,y2,w=0.15,layer=pcbnew.F_SilkS):
    for a in [(x1,y1,x2,y1),(x2,y1,x2,y2),(x2,y2,x1,y2),(x1,y2,x1,y1)]: line(b,*a,w=w,layer=layer)
def poly(b,pts,layer=pcbnew.F_SilkS):
    s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_POLY); s.SetLayer(layer); s.SetWidth(MM(0.1)); s.SetFilled(True)
    s.SetPolyPoints([V(x,y) for x,y in pts]); b.Add(s)

def place_refs(b, outline_box, extra_obst, fixed={}):
    """Move each footprint's reference to a free spot around its courtyard; else push to F.Fab."""
    obst=list(extra_obst)
    fps=list(b.GetFootprints())
    for fp in fps:
        if fp.IsFlipped() and fp.GetReference() not in ('J1','J2'): continue   # pads on the back only
        for pad in fp.Pads():
            bb=pad.GetBoundingBox(); obst.append((ToMM(bb.GetX())-0.2,ToMM(bb.GetY())-0.2,ToMM(bb.GetRight())+0.2,ToMM(bb.GetBottom())+0.2))
    def free(r,me=None):
        x1,y1,x2,y2=r
        for k,o in crt.items():
            if k!=me and not(x2<o[0] or x1>o[2] or y2<o[1] or y1>o[3]): return False
        bx1,by1,bx2,by2=outline_box
        if x1<bx1 or y1<by1 or x2>bx2 or y2>by2: return False
        for o in obst:
            if not(x2<o[0] or x1>o[2] or y2<o[1] or y1>o[3]): return False
        return True
    crt={}
    for fp in fps:
        bb=fp.GetCourtyard(pcbnew.F_CrtYd).BBox(); crt[fp.GetReference()]=(ToMM(bb.GetX()),ToMM(bb.GetY()),ToMM(bb.GetRight()),ToMM(bb.GetBottom()))
    for fp in sorted(fps,key=lambda f:f.GetReference()):
        me=fp.GetReference()
        if fp.IsFlipped() or me[0] in 'HD': continue   # holes need no label, 192 LEDs have no room for one (see README)
        rt=fp.Reference(); s=fp.GetReference(); size=0.8; rt.SetVisible(True); rt.SetLayer(pcbnew.F_SilkS); rt.SetTextSize(V(size,size)); rt.SetTextThickness(MM(0.15))
        w=len(s)*size*0.85+0.15; h=size+0.15
        if s in fixed: rt.SetTextAngleDegrees(0); rt.SetPosition(V(*fixed[s])); continue
        cy=fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
        l,t,r,bm=ToMM(cy.GetX()),ToMM(cy.GetY()),ToMM(cy.GetRight()),ToMM(cy.GetBottom())
        cx,cyy=(l+r)/2,(t+bm)/2
        cands=[(cx,t-h/2-0.1),(cx,bm+h/2+0.1),(l-w/2-0.1,cyy),(r+w/2+0.1,cyy),(l-w/2-0.1,t),(r+w/2+0.1,t),(l-w/2-0.1,bm),(r+w/2+0.1,bm),(cx,t-h/2-0.9),(cx,bm+h/2+0.9),(l-w/2,cyy),(r+w/2,cyy)]
        ok=False
        for (x,y) in cands:
            rr=(x-w/2,y-h/2,x+w/2,y+h/2)
            if free(rr,me):
                rt.SetTextAngleDegrees(0); rt.SetPosition(V(x,y)); rt.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
                rt.SetKeepUpright(True)
                obst.append(rr); ok=True; break
        if not ok:
            # fallback: small label between the pads (under the part body, readable before assembly)
            sz=0.8; w2=len(s)*sz*0.85+0.15; h2=sz+0.15
            rr=(cx-w2/2,cyy-h2/2,cx+w2/2,cyy+h2/2)
            if all((x2<o[0] or x1>o[2] or y2<o[1] or y1>o[3]) for o in obst for (x1,y1,x2,y2) in [rr]):
                rt.SetTextAngleDegrees(0); rt.SetPosition(V(cx,cyy)); rt.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
                rt.SetTextSize(V(sz,sz)); rt.SetTextThickness(pcbnew.FromMM(0.15)); obst.append(rr); ok=True; print('ref inside:',s)
                # not fp.Remove(): that breaks the other pcbnew objects, and the script then fails before saving
                for g_ in fp.GraphicalItems():
                    if g_.GetLayer()==pcbnew.F_SilkS and g_.GetClass()=='PCB_SHAPE': g_.SetLayer(pcbnew.F_Fab)
        if not ok:
            rt.SetLayer(pcbnew.F_Fab); print('ref to fab:',s)

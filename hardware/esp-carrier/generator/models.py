# 3D bodies that KiCad's library doesn't have, written as STEP files into kicad/MarVin2.3dshapes/. Run "python3 models.py <folder>" after a change.
# Every body is a stack of prisms: (colour, corners seen from above, z from, z to), in mm.
import sys,math
METAL=(.78,.78,.76); BLACK=(.08,.08,.08); BRASS=(.85,.68,.30); TIN=(.72,.72,.72); GREEN=(.10,.28,.18)
box=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
octagon=lambda a,b:[(a,-b),(a,b),(b,a),(-b,a),(-a,b),(-a,-b),(-b,-a),(b,-a)]
circle=lambda r,n=48:[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n)) for i in range(n)]
quarter=[(2.55,0),(2.55,1.25),(1.975,1.25),(1.975,1.575),(1.575,1.975),(1.25,1.975),(1.25,2.55)]
cover=[p for k in range(4) for p in [((x,y),(-y,x),(-x,-y),(y,-x))[k] for x,y in quarter]]
leg=[(1.7,2.1),(2.2,1.6),(3.25,1.6),(3.25,2.1)]
BODIES={
 # XKB datasheet TS-1187A: 5.1 x 5.1 mm, legs 6.5 mm, cover 0.9 and 1.2 mm, button 2.0 mm wide; height code A = 1.5 mm, last letter B = brass button
 'SW_XKB_TS-1187A-B-A-B':[(BLACK,octagon(2.4,1.4),0,.5),(METAL,cover,.5,.9),(METAL,octagon(1.85,.85),.9,1.2),(BRASS,circle(1),1.2,1.5)]
    +[(TIN,[(x*sx,y*sy) for x,y in leg],0,.2) for sx in (1,-1) for sy in (1,-1)],
 # Ruilon datasheet SMD1812P200TF/16: 4.37-4.73 x 3.07-3.41 mm, 0.5-1.1 mm high (drawn with the largest height), ends at least 0.3 mm
 'Fuse_Ruilon_SMD1812P200TF':[(GREEN,box(-1.775,-1.62,1.775,1.62),0,1.1),(TIN,box(-2.275,-1.62,-1.775,1.62),0,1.1),(TIN,box(1.775,-1.62,2.275,1.62),0,1.1)],
}
def step(name,solids):
    L=[]
    def e(s): L.append(s); return '#%d'%len(L)
    f=lambda v:'%.6f'%(v+0.0); tup=lambda v:'('+','.join(f(c) for c in v)+')'
    pt=lambda p:e("CARTESIAN_POINT('',%s)"%tup(p)); dr=lambda d:e("DIRECTION('',%s)"%tup(d))
    ax=lambda p,z,x:e("AXIS2_PLACEMENT_3D('',%s,%s,%s)"%(pt(p),dr(z),dr(x)))
    def solid(poly,z0,z1):
        if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(poly,poly[1:]+poly[:1]))<0: poly=poly[::-1]
        n=len(poly); P=[(x,y,z) for z in (z0,z1) for x,y in poly]; V=[e("VERTEX_POINT('',%s)"%pt(p)) for p in P]; E={}
        def edge(i,j):
            if (j,i) in E: return e("ORIENTED_EDGE('',*,*,%s,.F.)"%E[j,i])
            if (i,j) not in E:
                d=[b-a for a,b in zip(P[i],P[j])]; l=math.sqrt(sum(c*c for c in d))
                E[i,j]=e("EDGE_CURVE('',%s,%s,%s,.T.)"%(V[i],V[j],e("LINE('',%s,%s)"%(pt(P[i]),e("VECTOR('',%s,1.)"%dr([c/l for c in d]))))))
            return e("ORIENTED_EDGE('',*,*,%s,.T.)"%E[i,j])
        def face(idx,normal):
            d=[b-a for a,b in zip(P[idx[0]],P[idx[1]])]; l=math.sqrt(sum(c*c for c in d))
            loop=e("EDGE_LOOP('',(%s))"%','.join(edge(i,j) for i,j in zip(idx,idx[1:]+idx[:1])))
            return e("ADVANCED_FACE('',(%s),%s,.T.)"%(e("FACE_OUTER_BOUND('',%s,.T.)"%loop),e("PLANE('',%s)"%ax(P[idx[0]],normal,[c/l for c in d]))))
        F=[face(list(range(n))[::-1],(0,0,-1)),face(list(range(n,2*n)),(0,0,1))]
        for i in range(n):
            j=(i+1)%n; dx,dy=poly[j][0]-poly[i][0],poly[j][1]-poly[i][1]; l=math.hypot(dx,dy); F.append(face([i,j,j+n,i+n],(dy/l,-dx/l,0)))
        return e("MANIFOLD_SOLID_BREP('',%s)"%e("CLOSED_SHELL('',(%s))"%','.join(F)))
    app=e("APPLICATION_CONTEXT('automotive design')"); e("APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,%s)"%app)
    pr=e("PRODUCT('%s','%s','',(%s))"%(name,name,e("PRODUCT_CONTEXT('',%s,'mechanical')"%app))); e("PRODUCT_RELATED_PRODUCT_CATEGORY('part',$,(%s))"%pr)
    sh=e("PRODUCT_DEFINITION_SHAPE('','',%s)"%e("PRODUCT_DEFINITION('design','',%s,%s)"%(e("PRODUCT_DEFINITION_FORMATION('','',%s)"%pr),e("PRODUCT_DEFINITION_CONTEXT('part definition',%s,'design')"%app))))
    mm=e("(LENGTH_UNIT()NAMED_UNIT(*)SI_UNIT(.MILLI.,.METRE.))"); ra=e("(NAMED_UNIT(*)PLANE_ANGLE_UNIT()SI_UNIT($,.RADIAN.))"); sr=e("(NAMED_UNIT(*)SI_UNIT($,.STERADIAN.)SOLID_ANGLE_UNIT())")
    un=e("UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-05),%s,'distance_accuracy_value','')"%mm)
    ctx=e("(GEOMETRIC_REPRESENTATION_CONTEXT(3)GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT((%s))GLOBAL_UNIT_ASSIGNED_CONTEXT((%s,%s,%s))REPRESENTATION_CONTEXT('',''))"%(un,mm,ra,sr))
    S=[]; Y=[]
    for col,poly,z0,z1 in solids:
        s=solid(poly,z0,z1); S.append(s); c=e("COLOUR_RGB('',%s)"%','.join(f(v) for v in col))
        a=e("SURFACE_STYLE_FILL_AREA(%s)"%e("FILL_AREA_STYLE('',(%s))"%e("FILL_AREA_STYLE_COLOUR('',%s)"%c)))
        Y.append(e("STYLED_ITEM('',(%s),%s)"%(e("PRESENTATION_STYLE_ASSIGNMENT((%s))"%e("SURFACE_STYLE_USAGE(.BOTH.,%s)"%e("SURFACE_SIDE_STYLE('',(%s))"%a))),s)))
    r=e("ADVANCED_BREP_SHAPE_REPRESENTATION('',(%s),%s)"%(','.join([ax((0,0,0),(0,0,1),(1,0,0))]+S),ctx)); e("SHAPE_DEFINITION_REPRESENTATION(%s,%s)"%(sh,r))
    e("MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION('',(%s),%s)"%(','.join(Y),ctx))
    return ("ISO-10303-21;\nHEADER;\nFILE_DESCRIPTION((''),'2;1');\nFILE_NAME('%s','2026-12-24T00:00:00',(''),(''),'','','');\nFILE_SCHEMA(('AUTOMOTIVE_DESIGN { 1 0 10303 214 1 1 1 1 }'));\nENDSEC;\nDATA;\n"%name
        +''.join('#%d=%s;\n'%(i+1,s) for i,s in enumerate(L))+"ENDSEC;\nEND-ISO-10303-21;\n")
if __name__=='__main__':
    for n,s in BODIES.items(): open(sys.argv[1]+'/'+n+'.step','w').write(step(n,s))

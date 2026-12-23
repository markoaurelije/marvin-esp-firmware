# Custom footprints -> kicad/MarVin2.pretty
import sys; OUT=sys.argv[1]
def eff(s=1): return '(effects (font (size %g %g) (thickness 0.15)))'%(s,s)
def head(n,descr,attr,rl='F.SilkS',rat=(0,-3),vat=(0,3),fab='F.Fab'):
    m=' (justify mirror)' if rl.startswith('B') else ''
    e='(effects (font (size 0.8 0.8) (thickness 0.15))%s)'%m
    return ['(footprint "%s" (version 20241229) (generator "mkfp") (layer "F.Cu") (descr "%s") (attr %s)'%(n,descr,attr),
     '(property "Reference" "REF**" (at %g %g 0) (layer "%s") %s)'%(rat+(rl,e)),'(property "Value" "%s" (at %g %g 0) (layer "%s") %s)'%((n,)+vat+(fab,e))]
def line(x1,y1,x2,y2,l,w): return '(fp_line (start %g %g) (end %g %g) (stroke (width %g) (type solid)) (layer "%s"))'%(x1,y1,x2,y2,w,l)
def rect(x1,y1,x2,y2,l,w): return '(fp_rect (start %g %g) (end %g %g) (stroke (width %g) (type solid)) (fill no) (layer "%s"))'%(x1,y1,x2,y2,w,l)
def poly(pts,l): return '(fp_poly (pts %s) (stroke (width 0) (type solid)) (fill yes) (layer "%s"))'%(' '.join('(xy %g %g)'%p for p in pts),l)
def pad(n,x,y,w,h,layers='"F.Cu" "F.Mask" "F.Paste"',shape='rect',extra=''): return '(pad "%s" smd %s (at %g %g) (size %g %g) (layers %s) %s)'%(n,shape,x,y,w,h,layers,extra)
def model(p,off=(0,0,0),rot=(0,0,0)): return '(model "${KICAD9_3DMODEL_DIR}/%s" (offset (xyz %g %g %g)) (scale (xyz 1 1 1)) (rotate (xyz %g %g %g)))'%((p,)+off+rot)
def save(n,b): open('%s/%s.kicad_mod'%(OUT,n),'w').write('\n'.join(b)+'\n)\n')
# LED: lands of the old tile (1.2 x 1.4 mm at +-1.5 mm). Pad 1 = cathode. The silkscreen arrow between the pads points to the cathode.
n='LED_1206_Tile'; b=head(n,'1206 LED, lands of the old MarVin2 tile, pad 1 = cathode','smd','F.Fab',(0,0),(0,1.6))
b+=[pad('1',-1.5,0,1.2,1.4),pad('2',1.5,0,1.2,1.4),rect(-1.6,-.8,1.6,.8,'F.Fab',.1),line(-1.3,-.8,-1.3,.8,'F.Fab',.2),rect(-2.2,-.95,2.2,.95,'F.CrtYd',.05),
    poly([(.45,-.5),(.45,.5),(-.3,0)],'F.SilkS'),line(-.42,-.5,-.42,.5,'F.SilkS',.15),model('LED_SMD.3dshapes/LED_1206_3216Metric.step')]
save(n,b)
# Driver: QFN-48 land pattern of the Lumissil datasheet (IS31FL3733 Rev. G, page 30): 5.1 mm between the lands, 0.20 x 0.75 mm lands, 0.40 mm pitch, 4.6 mm thermal land
# The thermal land is open in four windows. The mask between them covers the nine vias, so they can't draw solder away or lift the chip.
n='QFN-48_6x6mm_P0.4mm_EP4.6mm_Lumissil'; b=head(n,'Lumissil QFN-48, land pattern of the IS31FL3733 datasheet Rev. G, thermal land with mask windows','smd',rat=(0,-4.4),vat=(0,4.4))
r=5.1/2+.75/2
for i in range(12):
    a=-2.2+.4*i
    b+=[pad(i+1,-r,a,.75,.2),pad(i+13,a,r,.2,.75),pad(i+25,r,-a,.75,.2),pad(i+37,-a,-r,.2,.75)]
b.append(pad(49,0,0,4.6,4.6,'"F.Cu"',extra='(property pad_prop_heatsink) (zone_connect 2)'))
for x in(-1.2,1.2):
    for y in(-1.2,1.2): b+=[pad('',x,y,1.8,1.8,'"F.Mask"'),pad('',x,y,1.5,1.5,'"F.Paste"')]      # paste on 70 % of the open copper
for sx in(-1,1):
    for sy in(-1,1): b+=[line(sx*3.2,sy*3.2,sx*2.65,sy*3.2,'F.SilkS',.15),line(sx*3.2,sy*3.2,sx*3.2,sy*2.65,'F.SilkS',.15)]
b+=[poly([(-4.1,-2.6),(-3.5,-2.6),(-3.8,-3.1)],'F.SilkS'),rect(-3,-3,3,3,'F.Fab',.1),'(fp_poly (pts %s) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))'%' '.join('(xy %g %g)'%(sx*x,sy*y) for sx,sy,q in [(-1,-1,0),(1,-1,1),(1,1,0),(-1,1,1)] for x,y in ([(3.55,2.55),(3.15,2.55),(3.15,3.15),(2.55,3.15),(2.55,3.55)][::-1 if q else 1])),
    '(fp_circle (center -2.3 -2.3) (end -2.0 -2.3) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab"))',model('Package_DFN_QFN.3dshapes/UQFN-48-1EP_6x6mm_P0.4mm_EP4.45x4.45mm.step')]
save(n,b)
# Socket on the back. Drawn as a front footprint and flipped: then pin 2 is left of pin 1 seen from the front, as on the old tile.
n='Tile_Socket_2x03_Back'; b=head(n,'2x3 female socket 2.54 mm for the carrier, fit on the back','through_hole','F.Fab',(1.27,-2.6),(1.27,7.7))
for i in range(6):
    b.append('(pad "%d" thru_hole %s (at %g %g) (size 1.7 1.7) (drill 1) (layers "*.Cu" "*.Mask"))'%(i+1,'rect' if i==0 else 'circle',2.54*(i%2),2.54*(i//2)))
b+=[rect(-1.33,-1.33,3.87,6.41,'F.SilkS',.15),rect(-1.27,-1.27,3.81,6.35,'F.Fab',.1),rect(-1.8,-1.8,4.34,6.88,'F.CrtYd',.05),
    model('Connector_PinSocket_2.54mm.3dshapes/PinSocket_2x03_P2.54mm_Vertical.step',(2.54,0,0))]
save(n,b)
n='Wire_Pads_1x04_P2.54mm'; b=head(n,'4 bare pads for wires, no part','smd exclude_from_pos_files exclude_from_bom allow_missing_courtyard','F.Fab',(-3.81,-2.4),(-3.81,2.4))
for i in range(4): b.append(pad(i+1,-2.54*i,0,1.7,1.5,'"F.Cu" "F.Mask"','rect'))
save(n,b)

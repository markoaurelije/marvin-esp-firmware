# USB-C to serial module with the PL2303HXD: parts, nets, schematic positions. Board positions are in placement.py.
# It replaces the bought CH9102F module on J3 of the ESP carrier: same seven pads, same order, own auto-reset, always 3.3 V.
# The circuit follows figure 8-1 of Prolific's datasheet (PL-2303HX Rev D, version 1.4.4).
# Part numbers go on where the carrier's stop, because both boards are made as one panel.
PROJECT='marvin2_usb_module'
TITLE='MarVin2 USB-C module'
COMMENTS=['USB-C to serial (PL2303HXD), 3.3 V, with auto-reset, for J3 of the ESP carrier','Fab: JLCPCB 2-layer 1.6 mm, one stencil with the ESP carrier']
PAPER='A4'
REV='1.0'
DATE='2026-12-28'
FP_R='Resistor_SMD:R_1206_3216Metric'
FP_C='Capacitor_SMD:C_1206_3216Metric'
parts=[]
def P(ref,lib,val,fp,lcsc,sch,pins,note=''):
    parts.append(dict(ref=ref,lib=lib,val=val,fp=fp,lcsc=lcsc,sch=sch,pins=pins,note=note))
# ---------- USB-C socket ----------
P('J11','Connector:USB_C_Receptacle_USB2.0_16P','TYPE-C-31-M-12','Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12','C165948',(43.18,71.12,0),
  {'A1':'GND','A12':'GND','B1':'GND','B12':'GND','S1':'GND','A4':'VBUS','A9':'VBUS','B4':'VBUS','B9':'VBUS','A5':'CC1','B5':'CC2',
   'A7':'USB_DM','B7':'USB_DM','A6':'USB_DP','B6':'USB_DP','A8':None,'B8':None})
# 4.7k instead of 5.1k: inside the +/-20 % the USB-C specification allows, and the carrier uses it already
P('R31','Device:R','4.7k',FP_R,'C17936',(30.48,121.92,0),{'1':'CC1','2':'GND'},note='Tells the USB-C charger to switch on its 5 V')
P('R32','Device:R','4.7k',FP_R,'C17936',(45.72,121.92,0),{'1':'CC2','2':'GND'},note='The same for the other way round')
P('U12','Power_Protection:USBLC6-2SC6','USBLC6-2SC6','Package_TO_SOT_SMD:SOT-23-6','C2687116',(93.98,71.12,0),
  {'1':'USB_DM','6':'USB_DM','3':'USB_DP','4':'USB_DP','5':'VBUS','2':'GND'},note='Protects against static discharge. The module also works without it')
P('C31','Device:C','22uF',FP_C,'C12891',(60.96,121.92,0),{'1':'VBUS','2':'GND'},note='Close to the USB-C socket')
# ---------- USB to serial ----------
P('U11','MarVin2:PL2303HXD','PL2303HXD','Package_SO:SSOP-28_5.3x10.2mm_P0.65mm','C50734',(160.02,76.2,0),
  {'20':'VBUS','19':'+3V3','17':'+3V3','4':'+3V3','15':'DP','16':'DM','26':'GND','7':'GND','18':'GND','25':'GND','28':None,
   '1':'TXD','5':'RXD','2':'DTR','3':'RTS','9':'MODEM','10':'MODEM','11':'MODEM','6':'MODEM','12':None,'22':None,'23':None,'14':None,'13':None},
  note='Own stock. The second line on the chip must end in 1D (HXD); older versions need a crystal')
P('R33','Device:R','27',FP_R,'C17946',(119.38,68.58,90),{'1':'USB_DM','2':'DM'},note='Close to pin 16')
P('R34','Device:R','27',FP_R,'C17946',(119.38,78.74,90),{'1':'USB_DP','2':'DP'},note='Close to pin 15')
P('R35','Device:R','1.5k',FP_R,'C26030',(121.92,121.92,0),{'1':'+3V3','2':'USB_DP'},note='Tells the computer that a device is there. On the socket side of R34')
P('R36','Device:R','4.7k',FP_R,'C17936',(137.16,121.92,0),{'1':'+3V3','2':'MODEM'},note='Keeps the unused inputs at a fixed level')
P('C32','Device:C','100nF',FP_C,'C24497',(76.2,121.92,0),{'1':'VBUS','2':'GND'},note='Close to pin 20')
P('C33','Device:C','100nF',FP_C,'C24497',(91.44,121.92,0),{'1':'+3V3','2':'GND'},note='Close to pin 17')
P('C34','Device:C','100nF',FP_C,'C24497',(106.68,121.92,0),{'1':'+3V3','2':'GND'},note='Close to pin 4')
# ---------- auto-reset: EN low when only RTS is active, IO0 low when only DTR is active ----------
P('Q31','Transistor_BJT:UMH3N','UMH3N','Package_TO_SOT_SMD:SOT-363_SC-70-6','C62892',[(223.52,55.88,0,1),(223.52,86.36,0,2)],
  {'2':'DTR','1':'RTS','6':'EN','5':'RTS','4':'DTR','3':'IO0'},note='Two transistors with base resistors')
# ---------- pads for the wires to J3 of the carrier ----------
P('J12','Connector_Generic:Conn_01x07','TO CARRIER J3','Connector_PinHeader_2.54mm:PinHeader_1x07_P2.54mm_Vertical','',(259.08,121.92,0),
  {'1':'GND','2':'IO0','3':'EN','4':'TXD','5':'RXD','6':'+3V3','7':'VBUS'},note='Six short wires to J3 of the carrier, same order. 3V3 stays open')
# ---------- test points: bare pads on the bottom side, the signals of U11 before Q31 ----------
P('TP31','Connector:TestPoint','DTR','TestPoint:TestPoint_Pad_D1.5mm','',(218.44,121.92,0),{'1':'DTR'})
P('TP32','Connector:TestPoint','RTS','TestPoint:TestPoint_Pad_D1.5mm','',(228.6,121.92,0),{'1':'RTS'})
# ---------- mounting holes ----------
for i in (0,1): P('H%d'%(31+i),'Mechanical:MountingHole','M3','MountingHole:MountingHole_3.2mm_M3','',(218.44+12.7*i,147.32,0),{})
POWER_NETS={'GND','+3V3','VBUS'}
FLAGS=[('VBUS',185.42,121.92),('GND',198.12,121.92)]
for p in parts:      # name and value beside the symbol, where they cover nothing
    if p['ref']=='U11': p['tpos']=(-12.7,-25.4,-5.08,-25.4)
    if p['ref']=='J11': p['tpos']=(-10.16,-20.32,-2.54,-20.32)
    if p['ref']=='U12': p['tpos']=(-3.81,-10.16,-3.81,-7.62)
SCH_TEXT=[
 ('USB-C socket',20.32,38.1,2.0,True),('Static protection',83.82,53.34,2.0,True),('USB to serial, 3.3 V',142.24,38.1,2.0,True),
 ('Auto-reset for esptool',205.74,38.1,2.0,True),('Wires to the carrier',241.3,106.68,2.0,True),
 ('Test points',213.36,106.68,2.0,True),('Mounting holes, M3',213.36,139.7,2.0,True),('Capacitors and resistors',20.32,109.22,2.0,True),('Supply markers for ERC',180.34,111.76,1.5,True),
 ('1. TXD goes out of the module and to RX of the ESP. RXD comes from TX of the ESP. The names are the same as on J3 of the carrier.',20.32,142.24,1.5,False),
 ('2. The serial pins are 3.3 V and not 5 V tolerant (only RESET is).',20.32,147.32,1.5,False),
 ('3. 3V3 on J12 is the small regulator inside U11. Never feed the ESP from it: the carrier has its own regulator.',20.32,152.4,1.5,False),
 ('4. The fuse is on the carrier (F1).',20.32,157.48,1.5,False),
]

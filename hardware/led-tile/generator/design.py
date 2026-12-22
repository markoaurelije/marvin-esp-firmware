# Single source of truth: parts, nets, positions of the schematic symbols. Board positions are in placement.py.
# Board coordinates: KiCad mm, seen from the front (LED side). X = 100 + eagle_x, Y = 200 - eagle_y of the old tile.
PROJECT='marvin2_led_tile'
REV='2.0'
DATE='2026-12-22'
FP_R='Resistor_SMD:R_0805_2012Metric'
FP_C='Capacitor_SMD:C_0805_2012Metric'
FP_JP='Jumper:SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm'
COLS,ROWS=24,8

def led_map(c,r):
    """Display column c (0 = left), row r (0 = top), seen from the front -> (SW, CS) of the IS31FL3733B."""
    return (c+1,r+9) if c<12 else (24-c,(r+4)%8+1)
def led_ref(c,r): return 'D%d'%(r*COLS+c+1)

parts=[]
def P(ref,lib,val,fp,lcsc,sch,pins,note='',bom=True):
    parts.append(dict(ref=ref,lib=lib,val=val,fp=fp,lcsc=lcsc,sch=sch,pins=pins,note=note,bom=bom))

# ---------- LED driver ----------
u1={'20':'+5V','29':'+5V','37':'+5V','38':'+5V','39':'+3V3','46':'SDB','47':'GND','45':None,'40':None,'35':'ISET','43':'ADDR1','44':'GND',
    '41':'SDA','42':'SCL','34':'GND','48':'GND','49':'GND','5':'GND','12':'GND'}
u1.update({str(p):'CS%d'%(i+1) for i,p in enumerate([16,17,18,19,21,22,23,24,25,26,27,28,30,31,32,33])})
u1.update({str(p):'SW%d'%(i+1) for i,p in enumerate([2,3,4,6,7,8,9,10,11,13,14,15])})
P('U1','Driver_LED:IS31FL3733-TQ','IS31FL3733B-TQLS4-TR','MarVin2:eTQFP-48_7x7mm_P0.5mm_EP4.11mm_Lumissil','C17348851',(208.28,223.52,0),u1,
  note='eTQFP-48. The 3733B, not the 3733: some registers differ')
P('R1','Device:R','47k 1%',FP_R,'C17713',(170.18,213.36,0),{'1':'ISET','2':'GND'},note='LED current: 840 / 47k = 17.9 mA peak per LED')
P('R2','Device:R','100k',FP_R,'C149504',(157.48,195.58,0),{'1':'+3V3','2':'SDB'},note='Enables the chip')
P('R3','Device:R','100k',FP_R,'C149504',(157.48,223.52,0),{'1':'ADDR1','2':'GND'},note='ADDR1 = GND (address 0x50) while JP1-JP3 are open')
# ---------- supply ----------
P('C1','Device:C','22uF 25V','Capacitor_SMD:C_1206_3216Metric','C12891',(27.94,228.6,0),{'1':'+5V','2':'GND'})
for i,(v,l) in enumerate([('470nF','C13967'),('100nF','C28233'),('470nF','C13967'),('100nF','C28233'),('470nF','C13967'),('100nF','C28233')]):
    P('C%d'%(i+2),'Device:C',v,FP_C,l,(45.72+12.7*i,228.6,0),{'1':'+5V','2':'GND'})
P('U2','Regulator_Linear:XC6206PxxxMR','XC6206P332MR-G','Package_TO_SOT_SMD:SOT-23','C5446',(66.04,195.58,0),{'1':'GND','2':'+3V3','3':'+5V'},note='3.3 V for VIO and SDB only')
P('C8','Device:C','1uF',FP_C,'C28323',(38.1,198.12,0),{'1':'+5V','2':'GND'})
P('C9','Device:C','1uF',FP_C,'C28323',(86.36,198.12,0),{'1':'+3V3','2':'GND'})
P('C10','Device:C','470nF',FP_C,'C13967',(99.06,198.12,0),{'1':'+3V3','2':'GND'},note='At VIO')
# ---------- sockets for the carrier (back side) ----------
S='MarVin2:Tile_Socket_2x03_Back'
P('J1','Connector_Generic:Conn_02x03_Odd_Even','IN',S,'',(261.62,195.58,0),{'1':'+5V','2':None,'3':None,'4':None,'5':None,'6':'GND'},
  note='2x3 female socket, 2.54 mm, 8.5 mm high, back side, by hand. Pins 2, 3, 5 carry 5 V signals of the carrier: not used')
P('J2','Connector_Generic:Conn_02x03_Odd_Even','OUT',S,'',(261.62,223.52,0),{'1':'+5V','2':None,'3':'SCL','4':'SDA','5':None,'6':'GND'},
  note='2x3 female socket, 2.54 mm, 8.5 mm high, back side, by hand')
# ---------- wire pads to the neighbour panels (back side, bare copper) ----------
W='MarVin2:Wire_Pads_1x04_P2.54mm'
P('J3','Connector_Generic:Conn_01x04','PREV PANEL',W,'',(314.96,195.58,0),{'1':'GND','2':'+5V','3':'SDA','4':'SCL'},bom=False)
P('J4','Connector_Generic:Conn_01x04','NEXT PANEL',W,'',(314.96,223.52,0),{'1':'GND','2':'+5V','3':'SDA','4':'SCL'},bom=False)
# ---------- address jumpers (back side, bare copper) ----------
for i,(n,a) in enumerate([('SCL','0x51'),('SDA','0x52'),('+3V3','0x53')]):
    P('JP%d'%(i+1),'Jumper:SolderJumper_2_Open',a,FP_JP,'',(134.62,213.36+10.16*i,0),{'1':n,'2':'ADDR1'},bom=False,note='Close one only')
for i in range(4):
    P('H%d'%(i+1),'Mechanical:MountingHole','M3','MountingHole:MountingHole_3.2mm_M3','',(355.6,193.04+10.16*i,0),{},bom=False)
# ---------- 192 LEDs ----------
LED=dict(lib='Device:LED',val='white 1206',fp='MarVin2:LED_1206_Tile',lcsc='C965828')

POWER_NETS={'GND','+5V','+3V3'}
MATRIX_AT=(45.72,38.1)      # first LED in the schematic
SCH_TEXT=[
 ('LED matrix, drawn as seen from the front: 24 columns, 8 rows. CS lines feed the anodes, SW lines sink the cathodes.',25.4,22.86,2.0,True),
 ('Columns c and 23-c share one SW line',25.4,27.94,1.5,False),
 ('3.3 V for VIO and SDB (LEDs stay on 5 V)',33.02,180.34,2.0,True),
 ('5 V decoupling at U1',25.4,215.9,2.0,True),
 ('I2C address',127,203.2,2.0,True),
 ('Sockets for the carrier (back)',248.92,180.34,2.0,True),
 ('Wire pads (back)',304.8,180.34,2.0,True),
 ('Holes',350.52,180.34,2.0,True),
 ('PWR_FLAG for ERC',27.94,243.84,1.5,True),
 ('1. I2C address: all jumpers open 0x50, JP1 0x51, JP2 0x52, JP3 0x53. Close one jumper only.',27.94,267.97,1.5,False),
 ('2. IN pins 2, 3 and 5 (LOAD, DIN, CLK of the carrier, 5 V signals) and OUT pins 2 and 5 are not connected.',27.94,273.05,1.5,False),
 ('3. The I2C pull-ups (4.7k to 3.3 V) are on the carrier.',27.94,278.13,1.5,False),
 ('4. R1 47k: 17.9 mA peak, 1.4 mA average per LED at full brightness, about 270 mA with all LEDs on (calculated).',27.94,283.21,1.5,False),
]

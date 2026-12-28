# Single source of truth: parts, nets, schematic + PCB placement.
# Board positions are in placement.py.
# PCB coords: KiCad mm, seen from the PARTS side, which faces the back of the clock. The bare side faces the LED tile.
#   Against the tile's board file (seen from the front): x_carrier = 293.1 - x_tile, y the same.
#   The four mounting holes have the same coordinates on both boards (left and right swap).
PROJECT='marvin2_esp_carrier'
REV='2.1'
DATE='2026-12-24'

FP_R='Resistor_SMD:R_1206_3216Metric'
FP_C='Capacitor_SMD:C_1206_3216Metric'
FP_C8='Capacitor_SMD:C_1206_3216Metric'
FP_SW='Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A'

parts=[]
def P(ref,lib,val,fp,lcsc,sch,pins,note=''):
    parts.append(dict(ref=ref,lib=lib,val=val,fp=fp,lcsc=lcsc,sch=sch,pins=pins,note=note))

# ---------- USB input ----------
P('F1','Device:Polyfuse','2A hold','Fuse:Fuse_1812_4532Metric','C20812',(132.08,45.72,90),{'1':'EXT_5V','2':'VBUS_F'})
P('D1','Device:D_Schottky','SS34','Diode_SMD:D_SMA','C8678',(162.56,45.72,180),{'2':'VBUS_F','1':'+5V'})
# ---------- 5V / 3V3 ----------
P('C1','Device:C','22uF',FP_C8,'C12891',(180.34,50.8,0),{'1':'+5V','2':'GND'})
P('C2','Device:C','22uF',FP_C8,'C12891',(190.5,50.8,0),{'1':'+5V','2':'GND'})
# LDL1117 instead of AMS1117: same pins, 0.6 V dropout at most instead of 1.3 V, made for ceramic output capacitors. KiCad has no symbol for it.
P('U2','Regulator_Linear:AMS1117-3.3','LDL1117S33R','Package_TO_SOT_SMD:SOT-223-3_TabPin2','C435835',
  (210.82,45.72,0),{'3':'+5V','1':'GND','2':'+3V3'})
P('C3','Device:C','22uF',FP_C8,'C12891',(223.52,50.8,0),{'1':'+3V3','2':'GND'})
P('C4','Device:C','100nF',FP_C,'C24497',(233.68,50.8,0),{'1':'+3V3','2':'GND'})
P('R3','Device:R','1k',FP_R,'C4410',(254.0,43.18,0),{'1':'+5V','2':'LED_PWR'})
P('D2','Device:LED','green',  'LED_SMD:LED_0805_2012Metric_Pad1.15x1.40mm_HandSolder','C2297',(254.0,78.74,90),{'2':'LED_PWR','1':'GND'},note='0805 LED, cathode at K')
# ---------- ESP ----------
P('U1','RF_Module:ESP-12F','ESP-12F or ESPC3-12','RF_Module:ESP-12E','C82891',(205.74,142.24,0),
  {'1':'ESP_RST','3':'ESP_EN','2':'ADC','9':None,'10':None,'11':None,'12':None,'13':None,'14':None,
   '8':'+3V3','15':'GND','18':'ESP_IO0','22':'ESP_TXD','17':'ESP_IO2','21':'ESP_RXD','19':'SDA','20':'SCL',
   '6':'IO12','7':'DIN_3V3','5':'CLK_3V3','16':'ESP_IO15','4':'LOAD_3V3'})
P('C6','Device:C','22uF',FP_C8,'C12891',(170.18,106.68,0),{'1':'+3V3','2':'GND'})
P('C7','Device:C','100nF',FP_C,'C24497',(180.34,106.68,0),{'1':'+3V3','2':'GND'})
P('R6','Device:R','10k',FP_R,'C17902',(160.02,114.3,0),{'1':'+3V3','2':'ESP_RST'})
P('R7','Device:R','10k',FP_R,'C17902',(149.86,114.3,0),{'1':'+3V3','2':'ESP_EN'})
P('R8','Device:R','10k',FP_R,'C17902',(243.84,111.76,0),{'1':'+3V3','2':'ESP_IO0'})
P('R9','Device:R','4.7k',FP_R,'C17936',(254.0,111.76,0),{'1':'+3V3','2':'ESP_IO2'},note='GPIO2 boot pull-up and 1-Wire pull-up for U3')
P('R10','Device:R','10k',FP_R,'C17902',(254.0,175.26,0),{'1':'ESP_IO15','2':'GND'},note='ESP8266 only (then leave out R21)')
# U1 takes either module; both have the same 22 pads. Fit R10 for the ESP8266 or R21 for the ESP32-C3, never both:
# pad 16 must be low at boot on the ESP8266 (GPIO15) and high on the ESP32-C3 (GPIO8), or serial flashing fails.
P('R21','Device:R','10k',FP_R,'C17902',(264.16,111.76,0),{'1':'+3V3','2':'ESP_IO15'},note='ESP32-C3 only (then leave out R10)')
P('R22','Device:R','10k',FP_R,'C17902',(274.32,111.76,0),{'1':'+3V3','2':'LOAD_3V3'},note='Always fit: on the ESP32-C3 this is the boot strap GPIO2, which must be high at boot')
P('C8','Device:C','1uF',FP_C,'C1848',(139.7,114.3,0),{'1':'ESP_EN','2':'GND'},note='1 uF, not 100 nF: keeps EN low long enough for the auto-reset of esptool')
P('SW1','Switch:SW_Push','RST',FP_SW,'C318884',(152.4,177.8,90),{'1':'ESP_EN','2':'GND'},note='Resets through EN, because the ESP32-C3 module has no RST pad')
P('SW2','Switch:SW_Push','FLASH',FP_SW,'C318884',(271.78,139.7,90),{'1':'ESP_IO0','2':'GND'})
# ---------- clock chip: keeps the time without power, from a 1 F capacitor in the foot of the case ----------
# The chip switches over and charges the capacitor itself (register 32h, set by the firmware). R23 limits the charging current to 3.3 mA.
P('U6','MarVin2:RX8111CE','RX8111CE','MarVin2:Epson_RX8111CE_3.2x2.5mm','C2929261',(312.42,33.02,0),
  {'1':'+3V3','8':'+3V3','2':'RTC_VOUT','3':'RTC_VBAT','5':'SCL','7':'SDA','6':'GND','10':None,'4':None,'9':'GND'},note='Clock chip with built-in crystal, I2C address 0x32')
P('C12','Device:C','100nF',FP_C,'C24497',(264.16,33.02,0),{'1':'+3V3','2':'GND'})
P('C13','Device:C','1uF',FP_C,'C1848',(276.86,33.02,0),{'1':'RTC_VOUT','2':'GND'},note='Needed by U6 at VOUT')
P('R23','Device:R','1k',FP_R,'C4410',(340.36,33.02,0),{'1':'RTC_VBAT','2':'RTC_CAP'},note='Limits the charging current of the capacitor')
# One pad on each side of the capacitor: it lies right behind the lower edge of the board
P('J8','Connector_Generic:Conn_01x01','1F CAP +','MarVin2:Wire_Pads_1x01','',(360.68,17.78,0),{'1':'RTC_CAP'},note='Wire to plus of the 1 F, 5.5 V capacitor in the foot of the case')
P('J9','Connector_Generic:Conn_01x01','1F CAP -','MarVin2:Wire_Pads_1x01','',(360.68,27.94,0),{'1':'GND'},note='Wire to minus of the 1 F capacitor')
# ---------- external USB/serial board: six wires, or a 1x7 socket ----------
P('J3','Connector_Generic:Conn_01x07','USB-C MODULE','Connector_PinSocket_2.54mm:PinSocket_1x07_P2.54mm_Vertical','',(40.64,73.66,0),
  {'1':'GND','2':'ESP_IO0','3':'ESP_EN','4':'ESP_RXD','5':'ESP_TXD','6':None,'7':'EXT_5V'},note='CH9102F USB-C module (GND GO EN TXD RXD 3V3 5V), on wires or in a 1x7 female socket')
# ---------- old tile only: level shifter 3V3 -> 5V (LM339 open-collector comparators) ----------
P('U4','Comparator:LM339','LM339N','Package_DIP:DIP-14_W7.62mm','',
  [(302.26,78.74,0,1),(302.26,104.14,0,2),(302.26,154.94,0,3),(302.26,129.54,0,4),(309.88,198.12,0,5)],
  {'5':'LOAD_3V3','4':'VREF','2':'TILE_LOAD','7':'DIN_3V3','6':'VREF','1':'TILE_DIN','9':'CLK_3V3','8':'VREF','14':'TILE_CLK',
   '11':'GND','10':'VREF','13':None,'3':'+5V','12':'GND'},note='Old tile only. DIP-14, user-supplied')
P('R11','Device:R','1k',FP_R,'C4410',(325.12,71.12,90),{'1':'+5V','2':'TILE_LOAD'})
P('R12','Device:R','1k',FP_R,'C4410',(325.12,96.52,90),{'1':'+5V','2':'TILE_DIN'})
P('R13','Device:R','1k',FP_R,'C4410',(325.12,121.92,90),{'1':'+5V','2':'TILE_CLK'})
P('R16','Device:R','10k',FP_R,'C17902',(266.7,175.26,0),{'1':'+3V3','2':'VREF'})
P('R17','Device:R','10k',FP_R,'C17902',(276.86,175.26,0),{'1':'VREF','2':'GND'})
P('C9','Device:C','100nF',FP_C,'C24497',(325.12,198.12,0),{'1':'+5V','2':'GND'})
# ---------- temperature sensor (1-Wire on GPIO2, user-supplied DS18B20Z) ----------
P('U3','Sensor_Temperature:DS18B20Z','DS18B20Z','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm','',(93.98,124.46,0),
  {'3':'+3V3','4':'ESP_IO2','5':'GND'},note='DS18B20Z+ (SO-8), user-supplied, optional')
P('C10','Device:C','100nF',FP_C,'C24497',(71.12,124.46,0),{'1':'+3V3','2':'GND'})
# ---------- tile current sensing: +5V -> R20 (0.1 ohm, Kelvin) -> TILE_5V -> J7 or J1 and J2 ----------
# Only the tile may be downstream of R20.
# The four pads of R20 are two solder lands; the sense pads (2, 3) are net-tied to the inner edges of the lands.
P('R20','Device:R_Shunt','0.1R 1%','MarVin2:R_1206_Shunt_Kelvin','C188071',(76.2,160.02,0),
  {'1':'+5V','2':'ISENSE_P','3':'ISENSE_N','4':'TILE_5V'},note='Tile supply shunt, 1206, 1 %, 0.5 W')
P('U5','Sensor_Energy:INA226','INA226','Package_SO:VSSOP-10_3x3mm_P0.5mm','C49851',(116.84,167.64,0),
  {'10':'ISENSE_P','9':'ISENSE_N','8':'ISENSE_N','6':'+3V3','7':'GND','1':'GND','2':'GND','4':'SDA','5':'SCL','3':None},
  note='I2C address 0x40 (A0 = A1 = GND). The INA228 (VSSOP-10) has the same pinout')
P('C11','Device:C','100nF',FP_C,'C24497',(138.43,167.64,0),{'1':'+3V3','2':'GND'})
# ---------- old tile only: headers IN and OUT, the same places and pins as on rev 1.8 ----------
# The old tile joins J1.1 and J2.1 internally, so both must be on TILE_5V.
P('J1','Connector_Generic:Conn_02x03_Odd_Even','TILE IN','MarVin2:Tile_Header_2x03_Mirrored','C65114',(386.08,99.06,0),
  {'1':'TILE_5V','2':'TILE_LOAD','3':'TILE_DIN','4':None,'5':'TILE_CLK','6':'GND'},note='Old tile only. 2x3 male 2.54 mm, on the side facing the tile')
P('J2','Connector_Generic:Conn_02x03_Odd_Even','TILE OUT','MarVin2:Tile_Header_2x03_Mirrored','C65114',(386.08,142.24,0),
  {'1':'TILE_5V','2':None,'3':'SCL','4':'SDA','5':None,'6':'GND'},note='Old tile only. 2x3 male 2.54 mm, on the side facing the tile')
# ---------- new tile: wire pads (PREV PANEL pads of the tile, same order) ----------
P('J7','Connector_Generic:Conn_01x04','NEW TILE','MarVin2:Wire_Pads_1x04','',(386.08,48.26,0),
  {'1':'SCL','2':'SDA','3':'TILE_5V','4':'GND'},note='New tile: 4 short wires to its PREV PANEL pads, through the cut-out in the board edge')
P('R14','Device:R','4.7k',FP_R,'C17936',(355.6,231.14,0),{'1':'+3V3','2':'SCL'})
P('R15','Device:R','4.7k',FP_R,'C17936',(365.76,231.14,0),{'1':'+3V3','2':'SDA'})
# ---------- light sensor and spare pins ----------
P('J5','Connector_Generic:Conn_01x02','LDR','MarVin2:Wire_Pads_1x02','',(386.08,190.5,0),{'1':'+3V3','2':'LDR'},note='Light sensor (LDR), lies in the cut-out of the top edge')
P('J6','Connector_Generic:Conn_01x03','SPARE','MarVin2:Wire_Pads_1x03','',(396.24,231.14,0),{'1':'+3V3','2':'IO12','3':'GND'},note='Free pin, not used by the clock')
# ---------- light sensor divider: 3V3 - LDR - R18 27k - A0 - R19 10k - GND  (A0 max 1 V) ----------
P('R18','Device:R','27k',FP_R,'C17943',(355.6,190.5,0),{'1':'LDR','2':'ADC'})
P('R19','Device:R','10k',FP_R,'C17902',(365.76,190.5,0),{'1':'ADC','2':'GND'})

# ---------- mounting holes ----------
for i,(x,y) in enumerate([(76.2,78.74),(88.9,78.74),(101.6,78.74),(114.3,78.74)]):
    P('H%d'%(i+1),'Mechanical:MountingHole','M3','MountingHole:MountingHole_3.2mm_M3','',(x,y,0),{})

# only needed with the old tile (MAX7221). Leave them empty with the new one
OLD_TILE=['U4','R11','R12','R13','R16','R17','C9','J1','J2']

POWER_NETS={'GND','+5V','+3V3','VBUS'}

SCH_TEXT=[
 ('CH9102F USB-C module on wires or in a socket (it has its own auto-reset), fuse, diode',20.32,33.02,2.0,True),
 ('5 V bus and 3.3 V regulator (power LED fed from 5 V)',165.1,33.02,2.0,True),
 ('ESP-12F (ESP8266) or ESPC3-12 (ESP32-C3, for Bluetooth), same footprint',165.1,93.98,2.0,True),
 ('Mounting holes, the same four as on the tile, 67.5 x 39.3 mm',71.12,68.58,2.0,True),
 ('New tile: wire pads',365.76,33.02,2.0,True),
 ('Old tile only: headers IN and OUT',345.44,86.36,2.0,True),
 ('Old tile only: level shifter 3.3 V -> 5 V (LM339)',280.0,55.88,2.0,True),
 ('Spare pin',383.54,215.9,2.0,True),
 ('I2C pull-ups',340.36,215.9,2.0,True),
 ('Light sensor (LDR on J5)',340.36,177.8,2.0,True),
 ('Temperature sensor (1-Wire on GPIO2)',55.88,106.68,2.0,True),
 ('Tile current sensing (INA226, I2C address 0x40)',71.12,144.78,2.0,True),
 ('Notes',20.32,203.2,2.0,True),
 ('1. New tile (rev 2.2 or later, I2C address 0x50): four wires from J7 to its PREV PANEL pads. Leave U4, R11-R13, R16, R17, C9, J1 and J2 empty: the tile is only 1.5 mm away.',20.32,210.82,1.5,False),
 ('2. Old tile (MAX7221): fit U4, R11-R13, R16, R17, C9, and J1 and J2 on the side facing the tile. Tile OUT carries SCL and SDA of the RTC (old tile: only with its J_RTC bridged to SDA).',20.32,215.9,1.5,False),
 ('3. Pins: LOAD=GPIO16, DIN=GPIO13, CLK=GPIO14, SDA=GPIO4, SCL=GPIO5, 1-Wire=GPIO2, LDR=A0. ESP32-C3: LOAD=GPIO2, DIN=GPIO5, CLK=GPIO3, SDA=GPIO18, SCL=GPIO19, 1-Wire=GPIO10, LDR=GPIO1, J6.2=GPIO4.',20.32,220.98,1.5,False),
 ('4. Power: 5 V from the USB-C module (J3 pin 7) through the 2 A polyfuse and SS34. New tile: about 270 mA with all LEDs on at full brightness (calculated).',20.32,226.06,1.5,False),
 ('5. J3 = CH9102F USB-C module: 1 GND, 2 GO (GPIO0), 3 EN, 4 TXD (module out -> ESP RX), 5 RXD (module in <- ESP TX), 6 3.3V (n.c., the carrier has its own regulator), 7 5V.',20.32,231.14,1.5,False),
 ('Clock chip (I2C address 0x32), keeps time without power',264.16,15.24,2.0,True),
 ('PWR_FLAG markers for ERC',20.32,172.72,1.5,True),
 ('6. LDR: A0 = 3.3 V * 10k / (R_LDR + 37k): ~0.9 V bright, ~0 V dark.',20.32,236.22,1.5,False),
 ('7. All SMD parts are on one side (hot plate). That side faces the back of the clock, the bare side faces the LED tile.',20.32,241.3,1.5,False),
 ('8. U3 DS18B20Z on GPIO2 (1-Wire, R9 4.7k pull-up also holds the GPIO2 boot strap high). It reads warmer than the room inside the case. The ESP-12F blue LED (GPIO2) blinks during reads.',20.32,246.38,1.5,False),
 ('9. R20 carries the tile current only: ESP, regulator, LM339, R11-R13 and the power LED stay on +5V. Never tie TILE_5V to +5V.',20.32,251.46,1.5,False),
 ('10. INA226: 25 uA per bit across 0.1 ohm, +/-819 mA full scale.',20.32,256.54,1.5,False),
 ('11. ESP8266: fit R10, leave out R21. ESP32-C3: fit R21, leave out R10. Never fit both.',20.32,261.62,1.5,False),
 ('12. U6 keeps the time from the 1 F capacitor on J8 and J9 when the power is off. It only charges the capacitor after the firmware has set CHGEN and INIEN (register 32h = 0xC0).',20.32,266.7,1.5,False),
]

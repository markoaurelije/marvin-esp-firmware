# Single source of truth: parts, nets, schematic + PCB placement.
# NOTE: the pcb=(x,y,rot) tuples below are historical; placement.py is what gen_pcb.py uses.
# PCB coords: KiCad mm, viewed from carrier TOP (= the side facing the tile's back),
#   which is the same viewing direction as the tile's front view (no mirror).
#   X = 100 + eagle_x, Y = 100 + (100 - eagle_y)  (tile bottom edge eagle_y=50 -> Y=150)
PROJECT='marvin2_esp_carrier'
REV='1.8'
DATE='2026-12-22'

FP_R='Resistor_SMD:R_1206_3216Metric'
FP_C='Capacitor_SMD:C_1206_3216Metric'
FP_C8='Capacitor_SMD:C_1206_3216Metric'
FP_SW='Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A'

parts=[]
def P(ref,lib,val,fp,lcsc,sch,pcb,pins,units=None,note=''):
    parts.append(dict(ref=ref,lib=lib,val=val,fp=fp,lcsc=lcsc,sch=sch,pcb=pcb,pins=pins,units=units,note=note))

# ---------- USB input ----------
P('F1','Device:Polyfuse','2A hold','Fuse:Fuse_1812_4532Metric','C20812',(132.08,45.72,90),(170.5,121.0,0),{'1':'EXT_5V','2':'VBUS_F'})
P('D1','Device:D_Schottky','SS34','Diode_SMD:D_SMA','C8678',(162.56,45.72,180),(170.5,126.5,180),{'2':'VBUS_F','1':'+5V'})
P('J4','Connector_Generic:Conn_01x02','5V IN','Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical','',
  (132.08,66.04,0),(181.0,119.5,0),{'1':'+5V','2':'GND'},note='Optional external 5 V / >=2 A input, hand solder')
# ---------- 5V / 3V3 ----------
P('C1','Device:C','22uF',FP_C8,'C12891',(180.34,50.8,0),(176.5,126.5,90),{'1':'+5V','2':'GND'})
P('C2','Device:C','22uF',FP_C8,'C12891',(190.5,50.8,0),(176.5,130.0,90),{'1':'+5V','2':'GND'})
# LDL1117 instead of AMS1117: same pins, 0.6 V dropout at most instead of 1.3 V, made for ceramic output capacitors. KiCad has no symbol for it.
P('U2','Regulator_Linear:AMS1117-3.3','LDL1117S33R','Package_TO_SOT_SMD:SOT-223-3_TabPin2','C435835',
  (210.82,45.72,0),(176.0,137.0,90),{'3':'+5V','1':'GND','2':'+3V3'})
P('C3','Device:C','22uF',FP_C8,'C12891',(223.52,50.8,0),(181.5,130.0,90),{'1':'+3V3','2':'GND'})
P('C4','Device:C','100nF',FP_C,'C24497',(233.68,50.8,0),(181.5,126.5,90),{'1':'+3V3','2':'GND'})
P('R3','Device:R','1k',FP_R,'C4410',(254.0,43.18,0),(169.0,131.5,0),{'1':'+5V','2':'LED_PWR'})
P('D2','Device:LED','green',  'LED_SMD:LED_0805_2012Metric_Pad1.15x1.40mm_HandSolder','C2297',(254.0,78.74,90),(169.0,134.0,0),{'2':'LED_PWR','1':'GND'},note='0805 LED, back side: hot air, before the through-hole parts')
# ---------- USB-UART ----------
# ---------- ESP ----------
P('U1','RF_Module:ESP-12F','ESP-12F or ESPC3-12','RF_Module:ESP-12E','C82891',(205.74,142.24,0),(137.0,137.6,180),
  {'1':'ESP_RST','3':'ESP_EN','2':'ADC','9':None,'10':None,'11':None,'12':None,'13':None,'14':None,
   '8':'+3V3','15':'GND','18':'ESP_IO0','22':'ESP_TXD','17':'ESP_IO2','21':'ESP_RXD','19':'SDA','20':'SCL',
   '6':'IO12','7':'DIN_3V3','5':'CLK_3V3','16':'ESP_IO15','4':'LOAD_3V3'})
P('C6','Device:C','22uF',FP_C8,'C12891',(170.18,106.68,0),(127.0,121.0,90),{'1':'+3V3','2':'GND'})
P('C7','Device:C','100nF',FP_C,'C24497',(180.34,106.68,0),(124.0,121.0,90),{'1':'+3V3','2':'GND'})
P('R6','Device:R','10k',FP_R,'C17902',(160.02,114.3,0),(126.0,131.0,90),{'1':'+3V3','2':'ESP_RST'})
P('R7','Device:R','10k',FP_R,'C17902',(149.86,114.3,0),(126.0,134.0,90),{'1':'+3V3','2':'ESP_EN'})
P('R8','Device:R','10k',FP_R,'C17902',(243.84,111.76,0),(148.0,135.0,90),{'1':'+3V3','2':'ESP_IO0'})
P('R9','Device:R','4.7k',FP_R,'C17936',(254.0,111.76,0),(148.0,138.5,90),{'1':'+3V3','2':'ESP_IO2'},note='GPIO2 boot pull-up and 1-Wire pull-up for U3')
P('R10','Device:R','10k',FP_R,'C17902',(254.0,175.26,0),(148.0,142.0,90),{'1':'ESP_IO15','2':'GND'},note='ESP8266 only (then leave out R21)')
# U1 takes either module; both have the same 22 pads. Fit R10 for the ESP8266 or R21 for the ESP32-C3, never both:
# pad 16 must be low at boot on the ESP8266 (GPIO15) and high on the ESP32-C3 (GPIO8), or serial flashing fails.
P('R21','Device:R','10k',FP_R,'C17902',(264.16,111.76,0),(150.0,139.6,180),{'1':'+3V3','2':'ESP_IO15'},note='ESP32-C3 only (then leave out R10)')
P('R22','Device:R','10k',FP_R,'C17902',(274.32,111.76,0),(142.5,144.2,0),{'1':'+3V3','2':'LOAD_3V3'},note='Holds LOAD high at boot; on the ESP32-C3 this is GPIO2, which should be pulled up')
P('C8','Device:C','100nF',FP_C,'C24497',(139.7,114.3,0),(126.0,137.0,90),{'1':'ESP_EN','2':'GND'})
P('SW1','Switch:SW_Push','RST',FP_SW,'C318884',(152.4,177.8,90),(115.5,145.5,0),{'1':'ESP_EN','2':'GND'},note='Resets through EN, because the ESP32-C3 module has no RST pad. Back side: hot air, before the through-hole parts')
P('SW2','Switch:SW_Push','FLASH',FP_SW,'C318884',(271.78,139.7,90),(124.5,145.5,0),{'1':'ESP_IO0','2':'GND'},note='Back side: hot air, before the through-hole parts')
# ---------- external USB/serial board header ----------
P('J3','Connector_Generic:Conn_01x07','USB-C MODULE','Connector_PinSocket_2.54mm:PinSocket_1x07_P2.54mm_Vertical','',(40.64,73.66,0),(146.0,147.0,90),
  {'1':'GND','2':'ESP_IO0','3':'ESP_EN','4':'ESP_RXD','5':'ESP_TXD','6':None,'7':'EXT_5V'},note='1x7 female socket for the CH9102F USB-C module (GND GO EN TXD RXD 3V3 5V), back side, hand solder')
# ---------- level shifter 3V3 -> 5V (LM339 open-collector comparators) ----------
P('U4','Comparator:LM339','LM339N','Package_DIP:DIP-14_W7.62mm','',
  [(302.26,78.74,0,1),(302.26,104.14,0,2),(302.26,154.94,0,3),(302.26,129.54,0,4),(309.88,198.12,0,5)],(112.69,125.0,0),
  {'5':'LOAD_3V3','4':'VREF','2':'TILE_LOAD','7':'DIN_3V3','6':'VREF','1':'TILE_DIN','9':'CLK_3V3','8':'VREF','14':'TILE_CLK',
   '11':'GND','10':'VREF','13':None,'3':'+5V','12':'GND'},note='DIP-14, user-supplied, hand solder directly: NO socket (a socket would hit the tile MAX7221)')
P('R11','Device:R','1k',FP_R,'C4410',(325.12,71.12,90),(109.0,129.0,90),{'1':'+5V','2':'TILE_LOAD'})
P('R12','Device:R','1k',FP_R,'C4410',(325.12,96.52,90),(109.0,132.5,90),{'1':'+5V','2':'TILE_DIN'})
P('R13','Device:R','1k',FP_R,'C4410',(325.12,121.92,90),(109.0,136.0,90),{'1':'+5V','2':'TILE_CLK'})
P('R16','Device:R','10k',FP_R,'C17902',(266.7,175.26,0),(124.0,137.0,90),{'1':'+3V3','2':'VREF'})
P('R17','Device:R','10k',FP_R,'C17902',(276.86,175.26,0),(124.0,140.5,90),{'1':'VREF','2':'GND'})

P('C9','Device:C','100nF',FP_C,'C24497',(325.12,198.12,0),(114.0,121.0,90),{'1':'+5V','2':'GND'})
# ---------- temperature sensor (1-Wire on GPIO2, user-supplied DS18B20Z, top side) ----------
P('U3','Sensor_Temperature:DS18B20Z','DS18B20Z','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm','',(93.98,124.46,0),(160.0,119.5,0),
  {'3':'+3V3','4':'ESP_IO2','5':'GND'},note='DS18B20Z+ (SO-8), user-supplied, top side, reflow with the other SMD parts')
P('C10','Device:C','100nF',FP_C,'C24497',(71.12,124.46,0),(160.0,120.0,0),{'1':'+3V3','2':'GND'})
# ---------- tile current sensing: +5V -> R20 (0.1 ohm, Kelvin) -> TILE_5V -> J1.1 and J2.1 ----------
# Only the tile may be downstream of R20. The tile joins J1.1 and J2.1 internally, so BOTH must be on TILE_5V.
# The four pads of R20 are two solder lands; the sense pads (2, 3) are net-tied to the inner edges of the lands.
P('R20','Device:R_Shunt','0.1R 1%','MarVin2:R_1206_Shunt_Kelvin','C188071',(76.2,160.02,0),(170.6,137.2,270),
  {'1':'+5V','2':'ISENSE_P','3':'ISENSE_N','4':'TILE_5V'},note='Tile supply shunt, 1206, 1 %, 0.5 W')
P('U5','Sensor_Energy:INA226','INA226','Package_SO:VSSOP-10_3x3mm_P0.5mm','C49851',(116.84,167.64,0),(167.4,134.4,270),
  {'10':'ISENSE_P','9':'ISENSE_N','8':'ISENSE_N','6':'+3V3','7':'GND','1':'GND','2':'GND','4':'SDA','5':'SCL','3':None},
  note='I2C address 0x40 (A0 = A1 = GND). The INA228 (VSSOP-10) has the same pinout')
P('C11','Device:C','100nF',FP_C,'C24497',(138.43,167.64,0),(167.1,139.0,0),{'1':'+3V3','2':'GND'})
# ---------- tile headers ----------
P('J1','Connector_Generic:Conn_02x03_Odd_Even','TILE IN','MarVin2:Tile_Header_2x03_Mirrored','',(386.08,99.06,0),(107.246,142.5,0),
  {'1':'TILE_5V','2':'TILE_LOAD','3':'TILE_DIN','4':None,'5':'TILE_CLK','6':'GND'},note='2x3 male 2.54 mm, hand solder')
P('J2','Connector_Generic:Conn_02x03_Odd_Even','TILE OUT','MarVin2:Tile_Header_2x03_Mirrored','',(386.08,142.24,0),(170.246,142.5,0),
  {'1':'TILE_5V','2':None,'3':'SCL','4':'SDA','5':None,'6':'GND'},note='2x3 male 2.54 mm, hand solder')
P('R14','Device:R','4.7k',FP_R,'C17936',(355.6,231.14,0),(174.5,141.0,0),{'1':'+3V3','2':'SCL'})
P('R15','Device:R','4.7k',FP_R,'C17936',(365.76,231.14,0),(174.5,143.5,0),{'1':'+3V3','2':'SDA'})
# ---------- expansion ----------
P('J5','Connector_Generic:Conn_01x04','EXP','Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical','',(386.08,190.5,0),(108.0,119.5,90),
  {'1':'+3V3','2':'LDR','3':'IO12','4':'GND'},note='Light sensor (LDR between pins 1 and 2) + spare GPIO12, hand solder')
# ---------- light sensor divider: 3V3 - LDR - R18 27k - A0 - R19 10k - GND  (A0 max 1 V) ----------
P('R18','Device:R','27k',FP_R,'C17943',(355.6,190.5,0),(114.0,116.0,0),{'1':'LDR','2':'ADC'})
P('R19','Device:R','10k',FP_R,'C17902',(365.76,190.5,0),(114.0,118.5,0),{'1':'ADC','2':'GND'})

# ---------- mounting holes ----------
for i,(x,y) in enumerate([(76.2,58.42),(88.9,58.42),(101.6,58.42),(114.3,58.42)]):
    P('H%d'%(i+1),'Mechanical:MountingHole','M3','MountingHole:MountingHole_3.2mm_M3','',(x,y,0),(0,0,0),{})

POWER_NETS={'GND','+5V','+3V3','VBUS'}

SCH_TEXT=[
 ('CH9102F USB-C module socket (module has its own auto-reset), fuse, diode',20.32,33.02,2.0,True),
 ('5 V bus and 3.3 V regulator (power LED fed from 5 V)',165.1,33.02,2.0,True),
 
 ('ESP-12F (ESP8266) or ESPC3-12 (ESP32-C3, for Bluetooth), same footprint',165.1,93.98,2.0,True),
 ('Mounting holes, 67.5 x 27 mm',71.12,48.26,2.0,True),
 ('Level shifter 3.3 V -> 5 V (LM339, Vref 1.65 V, 1k pull-ups)',280.0,55.88,2.0,True),
 ('Tile headers',375.92,86.36,2.0,True),
 ('I2C pull-ups (tile has none)',340.36,215.9,2.0,True),
 ('Light sensor (LDR on J5 pins 1-2)',340.36,177.8,2.0,True),
 ('Temperature sensor (1-Wire on GPIO2)',55.88,106.68,2.0,True),
 ('Tile current sensing (INA226, I2C address 0x40)',71.12,144.78,2.0,True),
 ('Notes',20.32,203.2,2.0,True),
 ('1. Tile IN: 1 TILE_5V, 2 LOAD, 3 DIN, 4 n.c., 5 CLK, 6 GND.  Tile OUT: 1 TILE_5V, 2 LOAD (not used here), 3 SCL, 4 SDA (old tile: only with its J_RTC bridged to SDA), 5 CLK (not used), 6 GND.',20.32,210.82,1.5,False),
 ('2. Firmware pins (include/config.h): LOAD=GPIO16, DIN=GPIO13 (HSPI MOSI), CLK=GPIO14 (HSPI SCK), SDA=GPIO4, SCL=GPIO5. ESP32-C3: LOAD=GPIO2, DIN=GPIO5, CLK=GPIO3, SDA=GPIO18, SCL=GPIO19, 1-Wire=GPIO10, LDR=GPIO1, J5.3=GPIO4.',20.32,215.9,1.5,False),
 ('3. Power: 5 V from the external board (J3 pin 7) via 2 A polyfuse + SS34, or J4 5V IN (>= 2 A for full brightness). Tile: ~190 mA all on if its R1-R3 are 74k (calculated), ~1 A if they are ~10k or less.',20.32,220.98,1.5,False),
 ('4. J1/J2 are 2x3 male headers on the carrier top side; they plug into the tile\'s 2x3 female sockets (back side of the tile).',20.32,226.06,1.5,False),
 ('5. LM339 (DIP-14) is open-collector: output high = 1k pull-up to 5 V. Unused comparator: IN+ to GND, IN- to Vref, output open. ~1 us edges: fine for the 100 kHz SPI clock.',20.32,231.14,1.5,False),
 ('PWR_FLAG markers for ERC',20.32,172.72,1.5,True),
 ('6. J3 = CH9102F USB-C module: 1 GND, 2 GO (GPIO0), 3 EN, 4 TXD (module out -> ESP RX), 5 RXD (module in <- ESP TX), 6 3.3V (n.c., carrier has its own regulator), 7 5V. Fit J3/J4/J5 on the back side.',20.32,236.22,1.5,False),
 ('7. J5: 1 3V3, 2 LDR, 3 GPIO12, 4 GND. Plug the LDR into pins 1-2. A0 = 3.3 V * 10k / (R_LDR + 37k): ~0.9 V bright, ~0 V dark. All R/C are 1206 for easy hand soldering.',20.32,241.3,1.5,False),
 ('8. SMD parts are on the top side (hot plate), except SW1, SW2 and D2 on the back (hot air). Through-hole, by hand afterwards: J1, J2, U4 on the top; J3, J4, J5 on the back. U4 LM339N without a socket (height clearance to the tile).',20.32,246.38,1.5,False),
 ('9. U3 DS18B20Z on GPIO2 (1-Wire, R9 4.7k pull-up also holds the GPIO2 boot strap high). On the top side, between the boards, so it reads warmer than the room: correct the offset in firmware. The ESP-12F blue LED (GPIO2) blinks during reads.',20.32,251.46,1.5,False),
 ('10. R20 carries the tile current only: ESP, regulator, LM339, R11-R13 and the power LED stay on +5V. Never tie TILE_5V to +5V: the tile joins J1.1 and J2.1, so either one would bypass R20.',20.32,256.54,1.5,False),
 ('12. ESP8266: fit R10, leave out R21. ESP32-C3: fit R21, leave out R10. Never fit both.',20.32,266.7,1.5,False),
 ('11. INA226: 25 uA per bit across 0.1 ohm, +/-819 mA full scale. One LED at intensity 15 is about 0.9 mA average, so measure on minus off (see README).',20.32,261.62,1.5,False),
]

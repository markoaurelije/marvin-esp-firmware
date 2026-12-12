# Single source of truth: parts, nets, schematic + PCB placement.
# PCB coords: KiCad mm, viewed from carrier TOP (= the side facing the tile's back),
#   which is the same viewing direction as the tile's front view (no mirror).
#   X = 100 + eagle_x, Y = 100 + (100 - eagle_y)  (tile bottom edge eagle_y=50 -> Y=150)
PROJECT='marvin2_esp_carrier'
REV='1.0'
DATE='2026-12-12'

FP_R='Resistor_SMD:R_0603_1608Metric'
FP_C='Capacitor_SMD:C_0603_1608Metric'
FP_C8='Capacitor_SMD:C_0805_2012Metric'

parts=[]
def P(ref,lib,val,fp,lcsc,sch,pcb,pins,units=None,note=''):
    parts.append(dict(ref=ref,lib=lib,val=val,fp=fp,lcsc=lcsc,sch=sch,pcb=pcb,pins=pins,units=units,note=note))

# ---------- USB input ----------
P('J3','Connector:USB_C_Receptacle_USB2.0_16P','USB-C','Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12','C165948',
  (40.64,63.5,0),(157.5,146.3,0),
  {'A4':'VBUS','A9':'VBUS','B4':'VBUS','B9':'VBUS','A1':'GND','A12':'GND','B1':'GND','B12':'GND','S1':'GND',
   'A5':'CC1','B5':'CC2','A6':'USB_DP','B6':'USB_DP','A7':'USB_DM','B7':'USB_DM','A8':None,'B8':None})
P('R1','Device:R','5.1k',FP_R,'C23186',(66.04,93.98,0),(152.0,140.6,90),{'1':'CC1','2':'GND'})
P('R2','Device:R','5.1k',FP_R,'C23186',(76.2,93.98,0),(163.0,140.6,90),{'1':'CC2','2':'GND'})
P('U5','Power_Protection:USBLC6-2SC6','USBLC6-2SC6','Package_TO_SOT_SMD:SOT-23-6','C7519',
  (91.44,58.42,0),(157.5,137.6,0),{'1':'USB_DP','6':'USB_DP','3':'USB_DM','4':'USB_DM','5':'VBUS','2':'GND'})
P('F1','Device:Polyfuse','2A hold','Fuse:Fuse_1812_4532Metric','C20812',(132.08,45.72,90),(170.5,121.0,0),{'1':'VBUS','2':'VBUS_F'})
P('D1','Device:D_Schottky','SS34','Diode_SMD:D_SMA','C8678',(162.56,45.72,180),(170.5,126.5,180),{'2':'VBUS_F','1':'+5V'})
P('J4','Connector_Generic:Conn_01x02','5V IN','Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical','',
  (132.08,66.04,0),(181.0,119.5,0),{'1':'+5V','2':'GND'},note='Optional external 5 V / >=2 A input, hand solder')
# ---------- 5V / 3V3 ----------
P('C1','Device:C','22uF',FP_C8,'C45783',(180.34,50.8,0),(176.5,126.5,90),{'1':'+5V','2':'GND'})
P('C2','Device:C','22uF',FP_C8,'C45783',(190.5,50.8,0),(176.5,130.0,90),{'1':'+5V','2':'GND'})
P('U2','Regulator_Linear:AMS1117-3.3','AMS1117-3.3','Package_TO_SOT_SMD:SOT-223-3_TabPin2','C6186',
  (210.82,45.72,0),(176.0,137.0,90),{'3':'+5V','1':'GND','2':'+3V3'})
P('C3','Device:C','22uF',FP_C8,'C45783',(223.52,50.8,0),(181.5,130.0,90),{'1':'+3V3','2':'GND'})
P('C4','Device:C','100nF',FP_C,'C14663',(233.68,50.8,0),(181.5,126.5,90),{'1':'+3V3','2':'GND'})
P('R3','Device:R','1k',FP_R,'C21190',(254.0,43.18,0),(169.0,131.5,0),{'1':'+3V3','2':'LED_PWR'})
P('D2','Device:LED','green',  'LED_SMD:LED_0603_1608Metric','C72043',(254.0,63.5,90),(169.0,134.0,0),{'2':'LED_PWR','1':'GND'})
# ---------- USB-UART ----------
P('U3','Interface_USB:CH340C','CH340C','Package_SO:SOIC-16_3.9x9.9mm_P1.27mm','C84681',
  (60.96,139.7,0),(157.5,126.0,90),
  {'16':'+3V3','4':'+3V3','1':'GND','5':'USB_DP','6':'USB_DM','15':'GND','7':None,'8':None,
   '2':'ESP_RXD','3':'ESP_TXD','9':None,'10':None,'11':None,'12':None,'13':'DTR','14':'RTS'})
P('C5','Device:C','100nF',FP_C,'C14663',(30.48,132.08,0),(151.5,121.0,90),{'1':'+3V3','2':'GND'})
P('R4','Device:R','10k',FP_R,'C25804',(86.36,129.54,90),(149.0,128.5,0),{'1':'DTR','2':'Q1_B'})
P('R5','Device:R','10k',FP_R,'C25804',(86.36,157.48,90),(149.0,131.0,0),{'1':'RTS','2':'Q2_B'})
P('Q1','Transistor_BJT:MMBT3904','MMBT3904','Package_TO_SOT_SMD:SOT-23','C20526',(116.84,129.54,0),(149.0,120.5,0),{'1':'Q1_B','2':'RTS','3':'ESP_RST'})
P('Q2','Transistor_BJT:MMBT3904','MMBT3904','Package_TO_SOT_SMD:SOT-23','C20526',(116.84,157.48,0),(149.0,124.5,0),{'1':'Q2_B','2':'DTR','3':'ESP_IO0'})
# ---------- ESP ----------
P('U1','RF_Module:ESP-12F','ESP-12F','RF_Module:ESP-12E','C82891',(205.74,142.24,0),(137.0,137.6,180),
  {'1':'ESP_RST','3':'ESP_EN','2':'ADC','9':None,'10':None,'11':None,'12':None,'13':None,'14':None,
   '8':'+3V3','15':'GND','18':'ESP_IO0','22':'ESP_TXD','17':'ESP_IO2','21':'ESP_RXD','19':'SDA','20':'SCL',
   '6':'IO12','7':'DIN_3V3','5':'CLK_3V3','16':'ESP_IO15','4':'LOAD_3V3'})
P('C6','Device:C','22uF',FP_C8,'C45783',(170.18,106.68,0),(127.0,121.0,90),{'1':'+3V3','2':'GND'})
P('C7','Device:C','100nF',FP_C,'C14663',(180.34,106.68,0),(124.0,121.0,90),{'1':'+3V3','2':'GND'})
P('R6','Device:R','10k',FP_R,'C25804',(160.02,114.3,0),(126.0,131.0,90),{'1':'+3V3','2':'ESP_RST'})
P('R7','Device:R','10k',FP_R,'C25804',(149.86,114.3,0),(126.0,134.0,90),{'1':'+3V3','2':'ESP_EN'})
P('R8','Device:R','10k',FP_R,'C25804',(243.84,111.76,0),(148.0,135.0,90),{'1':'+3V3','2':'ESP_IO0'})
P('R9','Device:R','10k',FP_R,'C25804',(254.0,111.76,0),(148.0,138.5,90),{'1':'+3V3','2':'ESP_IO2'})
P('R10','Device:R','10k',FP_R,'C25804',(259.08,175.26,0),(148.0,142.0,90),{'1':'ESP_IO15','2':'GND'})
P('C8','Device:C','100nF',FP_C,'C14663',(139.7,114.3,0),(126.0,137.0,90),{'1':'ESP_EN','2':'GND'})
P('SW1','Switch:SW_Push','RST','Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A','C318884',(152.4,177.8,90),(115.5,145.5,0),{'1':'ESP_RST','2':'GND'})
P('SW2','Switch:SW_Push','FLASH','Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A','C318884',(271.78,139.7,90),(124.5,145.5,0),{'1':'ESP_IO0','2':'GND'})
# ---------- level shifter 3V3 -> 5V ----------
P('U4','74xx:74AHCT125','74AHCT125','Package_SO:SOIC-14_3.9x8.7mm_P1.27mm','C155176',
  [(302.26,78.74,0,1),(302.26,104.14,0,2),(302.26,129.54,0,3),(302.26,154.94,0,4),(309.88,198.12,0,5)],(114.0,128.0,0),
  {'1':'GND','2':'LOAD_3V3','3':'LOAD','4':'GND','5':'DIN_3V3','6':'DIN','10':'GND','9':'CLK_3V3','8':'CLK',
   '13':'+5V','12':'GND','11':None,'14':'+5V','7':'GND'})
P('C9','Device:C','100nF',FP_C,'C14663',(325.12,198.12,0),(114.0,121.0,90),{'1':'+5V','2':'GND'})
P('R11','Device:R','33R',FP_R,'C23140',(345.44,76.2,90),(108.5,134.5,90),{'1':'LOAD','2':'TILE_LOAD'})
P('R12','Device:R','33R',FP_R,'C23140',(345.44,101.6,90),(110.5,138.5,90),{'1':'DIN','2':'TILE_DIN'})
P('R13','Device:R','33R',FP_R,'C23140',(345.44,127.0,90),(112.5,141.5,90),{'1':'CLK','2':'TILE_CLK'})
# ---------- tile headers ----------
P('J1','Connector_Generic:Conn_02x03_Odd_Even','TILE IN','MarVin2:Tile_Header_2x03_Mirrored','',(386.08,99.06,0),(107.246,142.5,0),
  {'1':'+5V','2':'TILE_LOAD','3':'TILE_DIN','4':None,'5':'TILE_CLK','6':'GND'},note='2x3 male 2.54 mm, hand solder')
P('J2','Connector_Generic:Conn_02x03_Odd_Even','TILE OUT','MarVin2:Tile_Header_2x03_Mirrored','',(386.08,142.24,0),(170.246,142.5,0),
  {'1':'+5V','2':None,'3':'SCL','4':'SDA','5':None,'6':'GND'},note='2x3 male 2.54 mm, hand solder')
P('R14','Device:R','4.7k',FP_R,'C23162',(355.6,231.14,0),(174.5,141.0,0),{'1':'+3V3','2':'SCL'})
P('R15','Device:R','4.7k',FP_R,'C23162',(365.76,231.14,0),(174.5,143.5,0),{'1':'+3V3','2':'SDA'})
# ---------- expansion ----------
P('J5','Connector_Generic:Conn_01x04','EXP','Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical','',(386.08,190.5,0),(108.0,119.5,90),
  {'1':'+3V3','2':'IO12','3':'ADC','4':'GND'},note='Optional expansion, hand solder')

POWER_NETS={'GND','+5V','+3V3','VBUS'}

SCH_TEXT=[
 ('USB-C input, ESD, fuse, reverse-blocking diode',20.32,33.02,2.0,True),
 ('5 V bus and 3.3 V regulator',165.1,33.02,2.0,True),
 ('USB-UART (CH340C at 3.3 V) + auto-program (DTR/RTS)',20.32,109.22,2.0,True),
 ('ESP-12F with boot straps',165.1,93.98,2.0,True),
 ('Level shifter 3.3 V -> 5 V (MAX7221 needs VIH >= 3.5 V)',292.1,60.96,2.0,True),
 ('Tile headers',375.92,86.36,2.0,True),
 ('RTC I2C pull-ups (tile has none)',340.36,215.9,2.0,True),
 ('Notes',20.32,203.2,2.0,True),
 ('1. Tile IN: 1 +5V, 2 LOAD, 3 DIN, 4 n.c., 5 CLK, 6 GND.  Tile OUT: 1 +5V, 2 LOAD (not used here), 3 RTC SCL, 4 RTC SDA (J_RTC bridged to SDA), 5 CLK (not used), 6 GND.',20.32,210.82,1.5,False),
 ('2. Firmware pins (include/config.h): LOAD=GPIO16, DIN=GPIO13 (HSPI MOSI), CLK=GPIO14 (HSPI SCK), SDA=GPIO4, SCL=GPIO5.',20.32,215.9,1.5,False),
 ('3. Power: USB-C (5.1k Rd, default/1.5/3 A source) via 2 A polyfuse + SS34, or J4 5V IN (>= 2 A supply for full brightness). Tile draws up to ~1 A.',20.32,220.98,1.5,False),
 ('4. J1/J2 are 2x3 male headers on the carrier top side; they plug into the tile\'s 2x3 female sockets (back side of the tile).',20.32,226.06,1.5,False),
 ('5. Unused 4th buffer: input tied to GND, OE tied high (output Hi-Z).   CH340C V3 tied to VCC for 3.3 V operation (expected ERC power-output warning).',20.32,231.14,1.5,False),
 ('PWR_FLAG markers for ERC',20.32,172.72,1.5,True),
]

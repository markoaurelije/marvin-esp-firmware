# Board positions: ref -> (x, y, rotation), seen from the parts side (the back of the clock).
X0,X1,YT,YB=109.6,189.6,93.9,139.5             # board edges
XTAB=190.7                                     # the edge beside J7 is a little wider, so that J7 sits exactly opposite the tile's pads
XE,YE=150.2,104.6                              # ESP module: 1.4 mm above the top edge, its antenna in front of the recess of the tile
XT,YT5=185.28,118.2                            # tile supply shunt, near the 5 V pad of J7
NOTCH=(140.7,159.7,99.6)                       # free space around the antenna: x from, x to, down to y
LDR_CUT=(120.0,127.0,98.4)                     # the light sensor lies here
# cut-out for the wires to the tile, open at the right
OUTLINE=[(X0,YT),(LDR_CUT[0],YT),(LDR_CUT[0],LDR_CUT[2]),(LDR_CUT[1],LDR_CUT[2]),(LDR_CUT[1],YT),(NOTCH[0],YT),(NOTCH[0],NOTCH[2]),(NOTCH[1],NOTCH[2]),(NOTCH[1],YT),
 (X1,YT),(X1,122.0),(XTAB,122.0),(XTAB,127.4),(180.4,127.4),(180.4,131.15),(X1,131.15),(X1,YB),(X0,YB)]
PCB={'U1':(XE,YE,0),
 # around the ESP
 'R7':(XE-10.7,YE-2.5,90),'R6':(XE-10.7,YE+2.5,90),'R18':(XE-10.7,YE+7.5,90),'R19':(XE-10.7,YE+12.5,90),'C8':(XE-15.3,YE+7.5,90),
 'R8':(XE+13,YE+3,0),'R9':(XE+13,YE+5.7,0),'R10':(XE+13,YE+8.4,0),'R21':(XE+13,YE+11.1,180),
 'C6':(XE-5,YE+15.7,0),'C7':(XE,YE+15.7,0),'R22':(XE+5.5,YE+15.7,0),
 # buttons and light sensor
 'SW1':(125.4,109.0,0),'SW2':(125.4,117.0,0),'J5':(123.5,100.9,0),
 # USB module, fuse, diode, 5 V, 3.3 V
 'J3':(142.58,136.9,90),'F1':(163.9,136.2,0),'D1':(171.6,136.2,180),'C1':(168.4,131.6,180),'C2':(168.4,128.9,180),
 'U2':(168.5,121.5,180),'C3':(161.9,121.9,90),'C4':(159.3,121.9,90),
 # tile supply, current sensor, wires to the tile
 'R20':(XT,YT5,270),'U5':(XT-3.2,YT5-2.8,270),'C11':(XT-3.5,YT5+1.8,0),'J7':(293.1-107.41,125.1,0),'R14':(176.6,127.6,0),'R15':(176.6,130.2,0),
 # power LED, temperature sensor, spare pins
 'R3':(186.0,108.6,0),'D2':(186.0,105.6,0),'U3':(170.0,98.9,0),'C10':(164.6,98.9,90),'J6':(139.0,123.4,180),
 # clock chip, its capacitors, R23 (bridges SCL and SDA), one wire pad on each side of the 1 F capacitor in the foot
 'U6':(131.5,124.5,0),'C12':(127.6,124.5,90),'C13':(128.2,128.4,180),'R23':(133.4,128.2,0),'J8':(134.6,136.9,0),'J9':(118.1,136.9,0),
 # old tile only: level shifter, headers IN and OUT on the side facing the tile, at the places of rev 1.8 (there y = 142.5)
 'U4':(111.8,104.4,0),'R11':(113.1,123.4,0),'R12':(113.1,126.1,0),'R13':(113.1,128.8,0),'R16':(118.3,123.4,0),'R17':(118.3,126.1,0),'C9':(118.3,128.8,0),
 'J1':(293.1-107.246,132.5,0),'J2':(293.1-170.246,132.5,0),
 'H1':(112.8,96.9,0),'H2':(180.3,96.9,0),'H3':(112.8,136.2,0),'H4':(180.3,136.2,0)}
BOTTOM={'J1','J2'}                             # this side faces the tile. The new tile is only 1.5 mm away: J1 and J2 stay empty then
# M3 mounting holes, the same four as on the tile. No tracks or vias within HOLE_KEEP mm of a centre (screw head, spacer)
HOLES=['H1','H2','H3','H4']; HOLE_KEEP=3.2
# no copper pour: around the antenna, and around U3 (keeps the heat of the board away from it)
NO_POUR=[(NOTCH[0]-5,YT-2,NOTCH[1]+5.8,NOTCH[2]+2.1),(165.4,YT-2,174.6,103.2)]
# no front tracks between the pads of the fuse and the diode
NO_TRACK=[(161.2,134.2,166.6,138.2),(168.9,134.4,174.3,138.0)]

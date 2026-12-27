# Board positions: ref -> (x, y, rotation). LEDs are computed from the grid of the old tile.
PITCH=3.5
def led_xy(c,r): return 102.625+PITCH*c, 102.562+PITCH*r
LED_ROT=135              # cathode (pad 1) at the lower right, anode at the upper left: R315 on the old tile
YB=139.5                 # bottom edge
YT=93.9                  # top edge
XC,YC=143.16,134.3        # driver chip
NOTCH=(120.9,164.9,100.0)  # recess in the top edge for the antenna of the ESP carrier rev 2.0: x from, x to, lower edge
PCB={'U1':(XC,YC,180),
 'J3':(103.6,130.05,0),'J4':(176.6,131.75,0),      # the carrier's four wires go to J3
 'H1':(112.8,96.9,0),'H2':(180.3,96.9,0),'H3':(112.8,136.2,0),'H4':(180.3,136.2,0),       # the same four holes as the carrier
 # 5 V side, left of the chip
 'C2':(136.1,131.15,270),'C3':(136.6,133.9,180),'C4':(134.1,131.15,270),'C1':(131.9,132.4,270),'C5':(129.7,131.9,270),
 'R1':(136.6,136.45,180),'C7':(138.15,138.4,180),'C6':(134.4,138.4,180),
 # 3.3 V and logic, right of the chip
 'C10':(148.1,138.35,0),'R2':(153.2,137.0,90),'C9':(155.2,137.0,90),'U2':(158.2,136.9,0),'C8':(161.2,137.0,90),'R3':(163.2,137.0,270),
 'JP1':(155.3,135.2,270),'JP3':(158.3,135.2,270),'JP2':(161.3,135.2,270)}
BOTTOM={'J3','J4','JP1','JP2','JP3'}        # bare copper only: nothing on the back is a part
HOLES=['H1','H2','H3','H4']; HOLE_KEEP=3.7      # M3 heads and spacers up to 6.4 mm, plus play and a margin: only GND inside
def outline():
    """Zig-zag sides exactly as on the old tile (panels repeat every 84 mm). New: top strip with the recess, straight lower sides."""
    left=[(101.687,YT),(101.687,100),(100,101.687)]
    for i in range(7): left+=[(101.75,103.437+3.5*i),(100,105.187+3.5*i)]
    left+=[(102.246,128.433),(102.246,YB)]
    right=[(183.9,YT),(183.9,101.587),(185.75,103.437)]
    for i in range(6): right+=[(184,105.187+3.5*i),(185.75,106.937+3.5*i)]
    right+=[(184,126.187),(185.746,127.933),(185.746,YB)]
    a,b,y=NOTCH
    return left+right[::-1]+[(b,YT),(b,y),(a,y),(a,YT)]

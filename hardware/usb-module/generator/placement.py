# Board positions: ref -> (x, y, rotation), parts side up, USB-C at the bottom. The coordinates are those of the panel (panel.py): the module hangs 2 mm below the carrier.
X0,X1,YT,YB=115.0,137.0,141.5,168.0            # 22 x 26.5 mm
CX=126.0; CY=150.5                             # middle of the board, middle of U11
YC=YB-2.65                                     # USB-C socket: its front sticks out 1.0 mm
OUTLINE=[(X0,YT),(X1,YT),(X1,YB),(X0,YB)]
L,R=118.4,133.6                                # columns beside U11. 1.1 mm at both side edges stays free for the rails of the case
PCB={'J11':(CX,YC,0),'U12':(CX,157.92,90),'U11':(CX,CY,0),'J12':(CX-7.62,YT+1.8,90),
 'Q31':(117.9,147.6,270),'C34':(L,151.1,180),'R36':(L,153.9,0),
 'C31':(R,148.35,0),'C32':(R,150.9,0),'C33':(R,153.2,0),'R34':(131.85,157.2,90),'R33':(134.15,157.2,90),'R35':(R,160.75,180),
 'R31':(L,157.2,180),'R32':(L,160.5,180),
 'H31':(X0+2.9,YB-3,0),'H32':(X1-2.9,YB-3,0),      # M3, beside the socket, where the plug pulls. The wire pads fill the rear corners
 'TP31':(117.6,150.9,0),'TP32':(120.3,150.9,0)}     # on the bottom side
BOTTOM={'TP31','TP32'}; HOLES=['H31','H32']; HOLE_KEEP=2.9      # no parts, tracks or vias under the screw heads (cap head M3: 5.5 mm across)
NO_POUR=[]; NO_TRACK=[]
NOTCH=(0,10,0); XE,YE=0,0                      # the carrier's antenna and ESP module: far away, only because route.py asks for them

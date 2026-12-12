import pcbnew,sys
from pcbnew import VECTOR2I_MM as V
b=pcbnew.LoadBoard(sys.argv[1])
mv={'EXP':(119.8,119.0),'MarVin2 ESP Carrier':(165.3,127.6),'rev 1.0  2026-12':(165.3,130.2),'ESP-12F / CH340C / AHCT125':(165.3,132.0),'USB-C: 5V + UART 115200':(157.5,136.0)}
for d in b.GetDrawings():
    if d.GetClass()=='PCB_TEXT' and d.GetText() in mv and d.GetLayer()==pcbnew.B_SilkS:
        d.SetPosition(V(*mv[d.GetText()]))
b.Save(sys.argv[1])

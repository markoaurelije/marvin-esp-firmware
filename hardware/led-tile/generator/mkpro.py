# Project file: design rules and net classes (inside JLCPCB's standard 2-layer limits)
import json,sys
path=sys.argv[1]
try: pro=json.load(open(path))
except Exception: pro={}
nc=lambda name,cl,tw,vd,vdr,prio:{"name":name,"clearance":cl,"track_width":tw,"via_diameter":vd,"via_drill":vdr,"diff_pair_width":0.2,"diff_pair_gap":0.25,"diff_pair_via_gap":0.25,"microvia_diameter":0.3,"microvia_drill":0.1,"wire_width":6,"bus_width":12,"line_style":0,"pcb_color":"rgba(0, 0, 0, 0.000)","schematic_color":"rgba(0, 0, 0, 0.000)","priority":prio}
ds=pro.setdefault('board',{}).setdefault('design_settings',{})
ds.setdefault('rules',{}).update({"min_clearance":0.14,"min_track_width":0.2,"min_via_diameter":0.55,"min_via_annular_width":0.12,"min_through_hole_diameter":0.3,"min_copper_edge_clearance":0.3,"min_hole_clearance":0.25,"min_hole_to_hole":0.45,"min_silk_clearance":0.0,"min_text_height":0.8,"min_text_thickness":0.12,"min_resolved_spokes":1})
ds.setdefault('rule_severities',{}).update({"lib_footprint_mismatch":"warning","lib_footprint_issues":"warning"})
ds['track_widths']=[0.0,0.2,0.25,0.4,0.8]
ds['via_dimensions']=[{"diameter":0.0,"drill":0.0},{"diameter":0.6,"drill":0.3},{"diameter":0.8,"drill":0.4}]
ns=pro.setdefault('net_settings',{})
ns['classes']=[nc("Default",0.145,0.25,0.6,0.3,2147483647),nc("Power5V",0.145,0.8,0.8,0.4,0),nc("SW",0.145,0.4,0.6,0.3,1),nc("GND",0.145,0.4,0.6,0.3,0)]
ns['meta']={"version":4}
ns['netclass_patterns']=[{"netclass":"Power5V","pattern":"+5V"},{"netclass":"GND","pattern":"GND"},{"netclass":"SW","pattern":"/SW*"}]
pro['meta']={"filename":"marvin2_led_tile.kicad_pro","version":3}
json.dump(pro,open(path,'w'),indent=2)

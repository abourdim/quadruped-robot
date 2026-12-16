import json, os, sys
def cls(name, clr, tw, vd, vdr, prio):
    return {"name": name, "clearance": clr, "track_width": tw, "via_diameter": vd, "via_drill": vdr,
            "microvia_diameter": 0.3, "microvia_drill": 0.1, "diff_pair_gap": 0.25, "diff_pair_width": 0.2,
            "diff_pair_via_gap": 0.25, "wire_width": 6, "bus_width": 12, "line_style": 0,
            "schematic_color": "rgba(0, 0, 0, 0.000)", "pcb_color": "rgba(0, 0, 0, 0.000)", "priority": prio}
pro = {
 "meta": {"filename": os.path.basename(sys.argv[1]), "version": 3},
 "board": {"design_settings": {"defaults": {"board_outline_line_width": 0.1, "copper_line_width": 0.2,
     "silk_line_width": 0.12, "silk_text_size_h": 0.8, "silk_text_size_v": 0.8, "silk_text_thickness": 0.12},
   "rules": {"min_clearance": 0.15, "min_track_width": 0.15, "min_via_diameter": 0.45, "min_through_hole_diameter": 0.25,
             "min_via_annular_width": 0.1, "min_copper_edge_clearance": 0.3, "min_hole_to_hole": 0.25,
             "min_silk_clearance": 0.0, "min_text_height": 0.6, "min_text_thickness": 0.08},
   "track_widths": [0.0, 0.25, 0.5, 0.7, 1.0, 1.5, 2.0], "via_dimensions": [{"diameter": 0.0, "drill": 0.0}, {"diameter": 0.6, "drill": 0.3}, {"diameter": 0.8, "drill": 0.4}]}},
 "net_settings": {
   "classes": [cls("Default", 0.2, 0.25, 0.6, 0.3, 2147483647),
               cls("HighCurrent", 0.2, 0.7, 0.8, 0.4, 0),
               cls("Power", 0.2, 0.5, 0.6, 0.3, 1)],
   "meta": {"version": 4},
   "net_colors": None, "netclass_assignments": None,
   "netclass_patterns": [{"netclass": "HighCurrent", "pattern": p} for p in ["VBAT", "VBAT_IN", "VSERVO_A", "VSERVO_B", "SW_A", "SW_B"]] +
                        [{"netclass": "Power", "pattern": p} for p in ["GND", "+3V3", "VSYS", "VBUS", "SW_3V3"]]},
 "pcbnew": {"page_layout_descr_file": ""},
 "schematic": {"drawing": {"default_line_thickness": 6.0}, "legacy_lib_dir": "", "legacy_lib_list": []},
 "sheets": [], "text_variables": {}
}
json.dump(pro, open(sys.argv[1], 'w'), indent=2)

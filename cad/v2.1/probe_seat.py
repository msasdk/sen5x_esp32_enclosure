#!/usr/bin/env python3
"""Dry-run clearance of each sensor-seat feature against the SEN5x STEP bodies (v2 placement).
Boxes are written in the v1 frame and mapped with the generator's sensor transform."""
import json, sys, io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import gen_enclosure as g
zs, zh = g.z_seat, g.z_seat + g.pk_h
F = {
 "Q conn wall lo":   (g.xs0n-1.6, g.xs0n-0.1, g.tb, g.ey(7.75), zs, zh),
 "Q conn wall hi":   (g.xs0n-1.6, g.xs0n-0.1, g.ey(9.75), g.wall_top, zs, zh),
 "Q conn notch bot": (g.xs0n-1.6, g.xs0n-0.7, g.ey(7.75), g.ey(9.75), zs, zh),
 "Q far wall lo":    (g.xs1n+0.1, g.xr, g.tb, g.ey(-0.75), zs, zh),
 "Q far wall hi":    (g.xs1n+0.1, g.xr, g.ey(1.25), g.ly0, zs, zh),
 "Q far notch bot":  (g.xs1n+0.7, g.xr, g.ey(-0.75), g.ey(1.25), zs, zh),
 "Q floor":          (g.xs0n-1.6, g.xr, 0.0, g.tb, g.z_seat, g.z_root),
 "Q side rib lo":    (g.xs0n-1.6, g.xs0n-0.1, g.tb, g.nub2[0], zh, g.sz1-18.0),
 "Q side rib hi":    (g.xs0n-1.6, g.xs0n-0.1, g.nub2[1], g.wall_top, zh, g.sz1-18.0),
 "Q side rib notch": (g.xs0n-1.6, g.xs0n-0.7, g.nub2[0], g.nub2[1], zh, g.sz1-18.0),
 "Q ledge conn":     (g.xs0n-0.1, g.xs0n-0.1+1.3, g.top_conn+g.led_clr, g.wall_top, zs, zh),
 "Q corner hold-down": (g.xr-4.5, g.xs1n+0.1, g.ly0, g.ly0+0.5, g.z_seat, g.tf+4.5),   # inside the round's footprint
 "Q clip hook":      (g.xc-g.clip_w/2+1, g.xc+g.clip_w/2-1, g.tb, g.tb+3.0, g.z_hook, g.z_hook+0.6),
}
st = []
for n, b in F.items():
    x0, x1, y0, y1, z0, z1 = g.tbox("S", *b)
    st.append({"command": "solid.box", "params": {"length": round(x1-x0, 4), "width": round(y1-y0, 4), "height": round(z1-z0, 4),
               "corner": [round(x0, 4), round(y0, 4), round(z0, 4)], "operation": "new", "body_name": n, "name": n}})
st.append({"command": "solid.move", "params": {"bodies": list(F), "matrix": [g.ROT[0]+[0], g.ROT[1]+[0], g.ROT[2]+[0]]}})
st.append({"command": "inspect.clearance", "params": {"bodies": list(F), "against": ["Importiert4", "151499-1-solid1"], "nearest": 1}})
json.dump({"commands": st}, sys.stdout)

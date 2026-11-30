#!/usr/bin/env python3
"""Dry-run clearance of each sensor-seat feature against the SEN5x STEP bodies.
(The exact Shell-vs-sensor boolean can fail on the vendor STEP's spline curves, so the seat walls and
ribs are measured one by one as simple boxes; end walls are split around their nub notches.)"""
import json, sys
import gen_enclosure as g
zs, zh = g.z_seat, g.z_seat + g.pk_h
F = {
 "Q conn wall lo":   (g.xs0n-1.6, g.xs0n-0.1, g.tb, g.ey(7.75), zs, zh),
 "Q conn wall hi":   (g.xs0n-1.6, g.xs0n-0.1, g.ey(9.75), g.sy1+1.7, zs, zh),
 "Q conn notch bot": (g.xs0n-1.6, g.xs0n-0.7, g.ey(7.75), g.ey(9.75), zs, zh),
 "Q far wall lo":    (g.xs1n+0.1, g.xr, g.tb, g.ey(-0.75), zs, zh),
 "Q far wall hi":    (g.xs1n+0.1, g.xr, g.ey(1.25), g.sy1+1.7, zs, zh),
 "Q far notch bot":  (g.xs1n+0.7, g.xr, g.ey(-0.75), g.ey(1.25), zs, zh),
 "Q floor":          (g.xs0n-1.6, g.xr, 0.0, g.tb, g.z_seat, g.z_root),
 "Q side rib lo":    (g.xs0n-1.6, g.xs0n-0.1, g.tb, 12.8, zh, g.sz1-18.0),
 "Q side rib hi":    (g.xs0n-1.6, g.xs0n-0.1, 15.3, g.sy1+1.7, zh, g.sz1-18.0),
 "Q side rib notch": (g.xs0n-1.6, g.xs0n-0.7, 12.8, 15.3, zh, g.sz1-18.0),
 "Q ledge conn":     (g.xs0n-0.1, g.xs0n-0.1+1.3, g.top_conn+g.led_clr, g.top_conn+g.led_clr+g.led_t, zs, zh),
 "Q ledge far":      (g.xs1n+0.1-1.3, g.xs1n+0.1, g.top_far+g.led_clr, g.top_far+g.led_clr+g.led_t, zs, zh),
 "Q clip hook":      (g.xc-g.clip_w/2+1, g.xc+g.clip_w/2-1, g.tb, g.tb+3.0, g.z_hook, g.z_hook+0.6),
}
st=[{"command":"solid.box","params":{"length":round(x1-x0,4),"width":round(y1-y0,4),"height":round(z1-z0,4),
     "corner":[round(x0,4),round(y0,4),round(z0+g.Z0,4)],"operation":"new","body_name":n,"name":n}} for n,(x0,x1,y0,y1,z0,z1) in F.items()]
st.append({"command":"solid.move","params":{"bodies":list(F),"matrix":[g.ROT[0]+[0],g.ROT[1]+[0],g.ROT[2]+[0]]}})
st.append({"command":"inspect.clearance","params":{"bodies":list(F),"against":["Importiert4","151499-1-solid1"],"nearest":1}})
json.dump({"commands":st},sys.stdout)

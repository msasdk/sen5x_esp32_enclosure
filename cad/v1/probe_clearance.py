#!/usr/bin/env python3
"""Dry-run interference check of Shell/Lid against the reference models plus envelopes for
things the models don't include (sensor cable plug, jumper connectors, USB plug), and a sweep of
the lid's dovetail profile from its seat to 60 mm above the top against the Shell."""
import json, sys
import gen_enclosure as g

probes = {
 "P sensor cable plug": (g.sx0 - 7.8, g.sx0, g.sy0 + 1.3, g.sy0 + 7.4, g.sz1 - 13.6, g.sz1 - 2.3),
 "P jumpers R": (g.xe + 11.43, g.xe + 13.97, g.hdr_front, g.lid_in - 0.4, g.zb, g.zt),
 "P jumpers L": (g.xe - 13.97, g.xe - 11.43, g.hdr_front, g.lid_in - 0.4, g.zb, g.zt),
 "P usb plug metal": (g.xe - 3.7, g.xe + 3.7, g.usb_cy - 1.25, g.usb_cy + 1.25, 1.2, g.zb - 0.7),   # shell up to the socket mouth
 "P usb overmold":  (g.xe - 5.5, g.xe + 5.5, g.usb_cy - 4.0, g.usb_cy + 4.0, -15.0, 1.2),
}
ESP, SEN = "ESP32-DevKitC (GrabCAD STEP):1", "SEN5x (Sensirion STEP):1"
steps = []
for n, (x0,x1,y0,y1,z0,z1) in probes.items():
    steps.append({"command":"solid.box","params":{"length":round(x1-x0,4),"width":round(y1-y0,4),"height":round(z1-z0,4),
                  "corner":[round(x0,4),round(y0,4),round(z0 + g.Z0,4)],"operation":"new","body_name":n,"name":n}})
# lid sweep: the lid's own cross-section, from 60 mm behind the back face to its stop at the front wall
steps.append({"command": "sketch.create", "params": {"plane": "XY", "offset": -60.0 + g.Z0, "name": "P lid path sketch"}})
steps.append({"command": "sketch.line", "params": {"points": [[round(x, 4), round(y, 4)] for x, y in g.lid_profile()], "closed": True}})
steps.append({"command": "sketch.finish", "params": {}})
steps.append({"command": "solid.extrude", "params": {"distance": round(g.zi - 0.2 + 60.0, 4), "operation": "new",
              "name": "P lid path", "body_name": "P lid path"}})
names = list(probes)
steps.append({"command": "solid.move", "params": {"bodies": names + ["P lid path"],
              "matrix": [g.ROT[0] + [0], g.ROT[1] + [0], g.ROT[2] + [0]]}})   # same lay-flat turn
# everything against everything, except pairs inside one model, model against model, and the
# stand-ins against the models they stand in for (and each other); the lid sweep is checked separately
excl = [[ESP, ESP], [SEN, SEN], [ESP, SEN]] + [[p, m] for p in names for m in (ESP, SEN)] + \
       [[a, b] for a in names for b in names if a < b] + [["P lid path", x] for x in names + ["Lid", ESP, SEN]]
steps.append({"command":"inspect.interference","params":{"exclude_pairs": excl}})
steps.append({"command":"inspect.interference","params":{"bodies": ["Shell", "P lid path"]}})
json.dump({"commands":steps}, sys.stdout)

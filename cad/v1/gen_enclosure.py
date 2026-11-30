#!/usr/bin/env python3
"""SEN5x + ESP32-DevKitC desk enclosure, v2 (side-by-side, low profile).

Frame: X width (centred), Y depth (y=0 back face, +Y toward the sliding front lid),
Z up (z=0 underside of the floor; the feet go down to z=-feet).
Print the Shell lying on its back (back face on the bed); print the Lid flat.

Layout (seen from the front): ESP32 compartment (left) | ventilated double wall | SEN5x (right).
The SEN5x connector faces the ESP32; the ESP32 USB plug enters straight up through the floor.
Reference models: Sensirion SEN5x STEP (official) and an ESP32-DevKitC STEP (GrabCAD
"esp32-devkitc-v4-1": board, headers, WROOM-32D module, micro-USB, buttons, chips).
"""
import json, math, os, sys

MODELS = os.environ.get("MODELS_DIR", "/tmp/solidcraft-mcp-87131-153fc383")
steps = []

def box(name, x0, x1, y0, y1, z0, z1, op="join", target="Shell", body_name=None):
    p = {"length": round(x1-x0, 4), "width": round(y1-y0, 4), "height": round(z1-z0, 4),
         "corner": [round(x0, 4), round(y0, 4), round(z0 + Z0, 4)], "operation": op, "name": name}
    if op not in ("new",): p["targets"] = [target]
    if body_name: p["body_name"] = body_name
    steps.append({"command": "solid.box", "params": p})

def part(name, x0, x1, y0, y1, z0, z1):          # reference (non-printed) body
    box(name, x0, x1, y0, y1, z0, z1, op="new", body_name=name)

def sym(name, xc, a, b, *rest, **kw):            # pair mirrored about x = xc (a..b = offsets)
    box(name + " R", xc + a, xc + b, *rest, **kw)
    box(name + " L", xc - b, xc - a, *rest, **kw)

# ---------------- key dimensions ----------------
t, tb, tf, ttop = 4.0, 2.5, 2.5, 2.0   # side walls 4.0: 1.5 mm of wall behind the dovetail
ew = 27.94                        # ESP32 DevKitC V4 board width
cable_gap = 8.0                   # channel between the ESP32 and the divider for the sensor cable/jumpers
plug_gap = 9.0                    # sensor connector side: plug + cable bend
W = 2*t + (ew + 0.5) + cable_gap + 6.2 + plug_gap + 52.95 + 0.41   # 112.0
feet = 0.0                        # no extra base any more: the floor itself carries the ports (USB cable
                                  # leaves straight out of the back, so no bend chamber is needed)
zf = -feet + 2.5                  # top of the real floor (the old floor at z 0..tf is now the sensor shelf)
Z0 = feet                         # build frame: flat underside at z = 0 (rotated at the end, see ROT)
# In use the box lies flat on its (old) back face, lid up; the old underside with the duct openings
# becomes the back. ROT turns the finished build a quarter turn about X: (x, y, z) -> (x, -z, y).
ROT = [[1, 0, 0], [0, 0, -1], [0, 1, 0]]
def rot_matrix(m):                # compose ROT with a row-major 3x4 placement matrix
    A = [m[0:3], m[4:7], m[8:11]]; t = [m[3], m[7], m[11]]
    RA = [[sum(ROT[i][k]*A[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    Rt = [sum(ROT[i][k]*t[k] for k in range(3)) for i in range(3)]
    return [RA[0][0], RA[0][1], RA[0][2], round(Rt[0], 4), RA[1][0], RA[1][1], RA[1][2], round(Rt[1], 4),
            RA[2][0], RA[2][1], RA[2][2], round(Rt[2], 4)]
r_back = r_front = r_top = 2.5            # equal rounds
xl, xr = -W/2 + t, W/2 - t        # inner side faces
# sliding lid: 45-degree dovetail grooves in the side walls (support-free when the shell prints
# on its back: the groove ceiling is a 45-degree slope). The lid's back face is the wide one, so
# the dovetail keeps it from falling forward; it slides down from the top and rests on the floor.
ESP_STEP = "ESP32-DEVKITC--3DModel-STEP-740395.STEP"
# ESP32 model (its frame: X across, Y up from the header side, Z along; USB end at +Z):
# PCB Y 2.54..3.44 (0.9 thick), header housings Y 0..2.54, pins to Y -6.0 and stubs to Y 5.6,
# components up to Y 6.69 (module), USB Y 2.84..6.14 at Z 18.1..24.8, board Z -24.1..24.1,
# antenna end Z -30.3.
pcb_back = 2.5 + 3.25 + 0.35      # component face: module (3.25 tall) clears the floor by 0.35
pcb_front = pcb_back + 0.9
hdr_front = pcb_back + 3.44       # top of the header housings (pins face the lid)
pin_tip = pcb_back + 9.44
lid_in = round(hdr_front + 14.0 + 5.0, 2)   # Dupont housings (14) + wire bend (5) under the lid
dg = 2.5                          # dovetail depth = lid thickness (2.5: stiffer lid, deeper engagement)
y_g0 = lid_in - 0.15              # groove back face
D = y_g0 + dg + 0.15              # 36.2: lid front face is flush with the shell front
lid_t = D - lid_in
g_clr = 0.35                      # horizontal clearance on the 45-degree faces (0.25 normal, FDM sliding fit)
def lid_profile(grow=0.0):        # lid cross-section (XY), optionally grown for a sweep check
    a = xr + dg - g_clr - (lid_in - y_g0) + grow
    b = xr + dg - g_clr - (D - y_g0) + grow
    return [[-a, lid_in], [a, lid_in], [b, D], [-b, D]]

xe = xl + ew/2 + 0.25             # left compartment wall guides one board edge, a rib the other
zb = tf + 0.2                                     # USB edge 0.2 from the back wall's inner face: the
                                                  # micro-USB socket (0.7 proud of the PCB) sits in the wall
zt = zb + 48.2                                    # board length in the model
ant_len = 6.2                                     # antenna overhang in the model
esp_x1 = xe + ew/2 + 0.25                         # right board edge guide face
# double divider wall with a vertical air channel open to the floor and the top
dw1 = (esp_x1 + cable_gap, esp_x1 + cable_gap + 1.6); dgap = (dw1[1], dw1[1] + 3.0); dw2 = (dgap[1], dgap[1] + 1.6)
# SEN5x (official STEP) placement: flat back face toward the back plate, inlets/outlet down,
# connector toward the ESP32. Model bbox after rotation: x[-32.85,20.1] y[-7.0,15.3] z[-34.66,8.9]
sx0 = dw2[1] + plug_gap
sy0 = tb + 0.02                                   # flat back face resting on the floor
sy1 = sy0 + 22.3
sz0 = 4.0                                         # lowest point of the sensor (inlet plastic)
s_t = (sx0 + 32.85, sy1 - 15.3, sz0 + 34.66)
sx1, sz1 = s_t[0] + 20.1, s_t[2] + 8.9
fan_c = (s_t[0] - 16.7, s_t[1] + 4.3)             # fan (outlet) axis, from the model
inlet = (s_t[0] + 6.0, s_t[0] + 18.6, sy0 + 1.6, sy0 + 15.2)   # inlet opening (x0,x1,y0,y1)
# snap clip after Sensirion's example: a tongue cut into the floor (the plate under the sensor's flat face)
# with a hook over the sensor's top edge; it prints flat. Root 18 mm above the seat, as in the example.
clip_w, clip_slot = 20.0, 3.0
z_hook = sz1 - 0.25                               # hook underside 0.05 above the casing top edge (measured)
z_tip = z_hook + 3.6                              # tongue free end
# overall length (build z): whichever ends higher, the ESP32 antenna or the clip slot
extra_len = 12.8                                  # breathing room beyond the ESP32 antenna (length kept)
H = round(max(zt + ant_len + 1.2, z_tip + clip_slot + 1.0) + ttop + extra_len, 2)
zi = H - ttop

# ---------------- reference models ----------------
steps.append({"command": "file.insert_step", "params": {
    "path": f"{MODELS}/Sensirion_STEP_SEN5x.step", "name": "SEN5x (Sensirion STEP)",
    "flatten": True, "link": False,
    "matrix": rot_matrix([0, 0, 1, s_t[0], 0, -1, 0, s_t[1], 1, 0, 0, s_t[2] + Z0])}})
# model -> build: X stays, Y flips (components toward the floor), Z flips (USB end at the low end)
steps.append({"command": "file.insert_step", "params": {
    "path": f"{MODELS}/{ESP_STEP}", "name": "ESP32-DevKitC (GrabCAD STEP)",
    "flatten": True, "link": False,
    "matrix": rot_matrix([1, 0, 0, xe, 0, -1, 0, pcb_back + 3.44, 0, 0, -1, zb + 24.1 + Z0])}})

# ---------------- Shell ----------------
box("Shell outer", -W/2, W/2, 0, D, -feet, H, op="new", body_name="Shell")
# edges: 1.5 mm 45-degree chamfers on the desk face (it is the print bed face: rounds there would
# droop), 2.5 mm rounds on the vertical corners and on the top rim
steps.append({"command": "solid.chamfer", "params": {"name": "Desk face chamfer", "distance": 1.5, "tangent_chain": False,
              "edges": [[0, 0, 0 + Z0], [0, 0, H + Z0], [-W/2, 0, 30 + Z0], [W/2, 0, 30 + Z0]], "body": "Shell"}})
steps.append({"command": "solid.fillet", "params": {"name": "Vertical corners", "radius": r_back,
              "edges": [[-W/2, D/2, 0 + Z0], [W/2, D/2, 0 + Z0], [-W/2, D/2, H + Z0], [W/2, D/2, H + Z0]], "body": "Shell"}})
steps.append({"command": "solid.fillet", "params": {"name": "Top rim", "radius": r_top,
              "edges": [[-W/2, D, 30 + Z0], [W/2, D, 30 + Z0], [0, D, H + Z0]], "body": "Shell"}})
box("Cavity", xl, xr, tb, D + 1, tf, zi, op="cut")
# enclosed base (flat bottom, no feet): below the sensor shelf it stays solid except for the ducts
if feet > 0:
    box("ESP cable chamber", xl, dw1[0], tb, y_g0, zf, tf + 0.01, op="cut")   # USB plug + cable bend
# micro-USB port: hole just larger than the socket (model: x +-4.1, y pcb_back-2.7 .. pcb_back+0.6), plus a
# 1.2 deep recess outside so the plug's overmold can sink in (~4.7 mm of insertion into the socket)
usb_cy = pcb_back - 1.05
box("USB port", xe - 4.6, xe + 4.6, usb_cy - 2.15, usb_cy + 2.15, -1.0, tf + 0.01, op="cut")
box("USB overmold recess", xe - 6.0, xe + 6.0, usb_cy - 4.15, usb_cy + 4.15, -1.0, 1.2, op="cut")
if feet > 0:
    box("Lid path through base", xl, xr, y_g0, D + 1, zf, tf + 0.01, op="cut")
# dovetail grooves (45 deg), cut from the floor top up through the top wall
steps.append({"command": "sketch.create", "params": {"plane": "XY", "offset": -1.0 + Z0, "name": "Dovetail grooves"}})
for s in (1, -1):
    pts = [[xr - 0.5, y_g0], [xr + dg, y_g0], [xr - 0.3, y_g0 + dg + 0.3], [xr - 0.5, y_g0 + dg + 0.3]]
    steps.append({"command": "sketch.line", "params": {"points": [[round(s*x, 4), round(y, 4)] for x, y in pts], "closed": True}})
steps.append({"command": "sketch.finish", "params": {}})
steps.append({"command": "solid.extrude", "params": {"distance": round(zi + 1.0, 4), "operation": "cut",
              "targets": ["Shell"], "name": "Dovetail groove cut"}})
box("Lid slot in back wall", xl, xr, y_g0, D + 1, -1.0, tf + 0.01, op="cut")   # the lid slides in/out at the back
# double divider wall + its open air channel (thermal break)
box("Divider wall ESP", *dw1, tb, y_g0 - 0.1, tf, zi)
box("Divider wall sensor", *dw2, tb, y_g0 - 0.1, tf, zi)
steps.append({"command": "sketch.create", "params": {"plane": "YZ", "offset": round(dw1[0], 4), "name": "Lid detent bump"}})
steps.append({"command": "sketch.line", "params": {"closed": True, "points": [[round(y_g0 - 0.11, 4), round(zi - 4.6 + Z0, 4)],
              [round(lid_in + 0.4, 4), round(zi - 3.1 + Z0, 4)], [round(lid_in + 0.4, 4), round(zi - 2.3 + Z0, 4)],
              [round(y_g0 - 0.11, 4), round(zi - 0.8 + Z0, 4)]]}})
steps.append({"command": "sketch.finish", "params": {}})
steps.append({"command": "solid.extrude", "params": {"distance": 1.6, "operation": "join", "targets": ["Shell"],
              "name": "Lid detent bump"}})
# right-hand board edge guide (the left edge runs along the side wall)
box("ESP guide rib", esp_x1, esp_x1 + 1.6, tb, hdr_front + 1.0, tf - 0.01, zt + 2.25)
box("Sensor cable hole", dw1[0] - 0.1, dw2[1] + 0.1, max(sy0 - 0.4, tb + 0.01), sy0 + 9.6, sz1 - 16.0, sz1 - 1.0, op="cut")
# sensor seat after Sensirion's "Mechanical Design-In Example SEN5x": a 10 mm deep pocket with 0.1 mm
# clearance, a flat floor under the metal bottom, a 0.55 recess for the inlet plastic around a 7 x 13.1
# inlet port, a round fan port, and two internal walls that close the inlet off from the fan side.
# Example coordinates (x_ex across the sensor, z_ex from its flat face) map to ours via the fan axis.
xc = fan_c[0] + 10.4                              # sensor centre (example: fan axis at x_ex = +10.4)
def ey(z_ex): return z_ex + fan_c[1] - 0.15       # example depth -> our y (fan axis at z_ex = 0.15)
xs0n, xs1n = xc - 26.15, xc + 26.15               # nominal 52.3 body
gasket_gap = 0.6                                  # room for a 1 mm foam gasket on the seat (compresses to ~0.65)
z_seat = sz0 + 0.45 - gasket_gap                  # flat seat, behind the sensor face by 0.71 (metal) / 0.65 (plastic)
pk_h = 10.0                                       # pocket depth, as in the example
# the sensor's flat face lies on the floor, so the floor is the pocket's back wall; the front wall
# (as in the example) fits now that the sensor no longer reaches the lid
box("Sensor seat", xs0n - 1.6, xr, tb - 0.01, sy1 + 1.7, tf - 0.01, z_seat)
box("Pocket end wall connector", xs0n - 1.6, xs0n - 0.1, tb - 0.01, sy1 + 1.7, z_seat - 0.01, z_seat + pk_h)
box("Pocket end wall far", xs1n + 0.1, xr + 0.01, tb - 0.01, sy1 + 1.7, z_seat - 0.01, z_seat + pk_h)
# retaining ledges (instead of the example's front wall, which would be an unprintable ceiling here):
# 1.2 mm over the sensor's top face at each end, 0.3 above it (top measured on the STEP: 24.82 at the
# connector end, 15.72 at the far end); flat 1.3 mm overhangs, fine to print
top_conn, top_far, led_clr, led_t = 24.82, 15.72, 0.3, 1.2
box("Ledge connector end", xs0n - 0.11, xs0n - 0.1 + 1.3, top_conn + led_clr, sy1 + 1.7, z_seat - 0.01, z_seat + pk_h)   # flush with the wall top
# far end: the pocket wall there is only a 0.6 mm sliver against the side wall, so a flat shelf would
# hang off the side wall; give it a 45-degree gusset on top that runs into the side wall instead
lx0, ly0 = xs1n + 0.1 - 1.3, top_far + led_clr
steps.append({"command": "sketch.create", "params": {"plane": "XY", "offset": round(z_seat - 0.01 + Z0, 4), "name": "Ledge far end"}})
steps.append({"command": "sketch.line", "params": {"closed": True, "points": [[round(lx0, 4), round(ly0, 4)],
              [round(xr + 0.01, 4), round(ly0, 4)], [round(xr + 0.01, 4), round(ly0 + 0.6 + (xr - lx0), 4)],
              [round(lx0, 4), round(ly0 + 0.6, 4)]]}})
steps.append({"command": "sketch.finish", "params": {}})
steps.append({"command": "solid.extrude", "params": {"distance": round(pk_h + 0.01, 4), "operation": "join", "targets": ["Shell"],
              "name": "Ledge far end"}})
box("Inlet recess", xc + 10.65, xc + 20.65, ey(-10.5), ey(5.7), z_seat - 0.5, z_seat + 0.01, op="cut")
# floor reliefs from the example (0.5 deep): end strips and three small pockets for the sensor's
# underside pegs (confirmed on the sensor STEP: points down to z 4.00-4.11 at exactly these places)
box("Floor relief connector end", xc - 26.25, xc - 23.75, sy0 - 0.1, sy1, z_seat - 0.5, z_seat + 0.01, op="cut")
box("Floor relief far end", xc + 23.75, xc + 26.25, sy0 - 0.1, sy1, z_seat - 0.5, z_seat + 0.01, op="cut")
for i, (x_ex0, x_ex1, z_ex0, z_ex1) in enumerate(((0.95, 2.85, 7.67, 9.57), (17.95, 19.85, 7.67, 9.57),
                                                  (-6.75, -4.85, -1.02, 0.87))):
    box(f"Peg pocket {i+1}", xc - x_ex1, xc - x_ex0, ey(z_ex0), ey(z_ex1), z_seat - 0.5, z_seat + 0.01, op="cut")
# notches for the sensor's side nubs (as in the example: 2 wide, 0.5 deep, full pocket height)
box("Nub notch connector end", xs0n - 0.7, xs0n - 0.09, ey(7.75), ey(9.75), z_seat, z_seat + pk_h + 0.1, op="cut")
box("Nub notch far end", xs1n + 0.09, xs1n + 0.7, ey(-0.75), ey(1.25), z_seat, z_seat + pk_h + 0.1, op="cut")
box("Inlet port", max(xc + 12.15, inlet[0]), xc + 19.15, ey(-8.95), ey(4.15), tf - 0.5, z_seat, op="cut")
# fan outlet: one round duct (the example's 19.5) from the seat straight out of the back face
steps.append({"command": "solid.cylinder", "params": {"diameter": 19.5, "height": round(z_seat + 0.5 + feet + 1.0, 4),
              "base": [round(fan_c[0], 4), round(fan_c[1], 4), round(-feet - 1.0 + Z0, 4)], "axis": "Z",
              "operation": "cut", "targets": ["Shell"], "name": "Fan port"}})
# straight ducts through the enclosed base to the (old) underside = the back face in use: flush outside,
# sealed from each other and from the device volume by the solid base around them
ip_x0, ip_x1, ip_y0, ip_y1 = max(xc + 12.15, inlet[0]), xc + 19.15, ey(-8.95), ey(4.15)
box("Inlet duct", ip_x0, ip_x1, ip_y0, ip_y1, -feet - 1, tf, op="cut")
# grille bars flush with the back face (example: slits are fine while each opening keeps > 45 mm2 open)
box("Inlet grille", (ip_x0 + ip_x1)/2 - 0.6, (ip_x0 + ip_x1)/2 + 0.6, ip_y0, ip_y1, -feet, -feet + 2.0)   # ~74 mm2 open
# fan outlet grille: a 2 mm skin with hexagonal holes (as in Sensirion's housing examples). Vertices point
# along +y, which is "up" when the shell prints, so every hole has a 60-degree roof (no supports).
hex_R, hex_web, skin = 1.55, 0.8, 2.0                     # hole circumradius, web, skin thickness
pitch_x = math.sqrt(3) * (hex_R + hex_web / math.sqrt(3))   # centre spacing in a row
pitch_y = 1.5 * (hex_R + hex_web / math.sqrt(3))            # row spacing
hexes = []
for j in range(-6, 7):
    for i in range(-6, 7):
        cx, cy = i * pitch_x + (pitch_x / 2 if j % 2 else 0.0), j * pitch_y
        if math.hypot(cx, cy) + hex_R <= 9.75 - 0.45:
            hexes.append((fan_c[0] + cx, fan_c[1] + cy))
box("Fan grille skin", fan_c[0] - 10.0, fan_c[0] + 10.0, fan_c[1] - 10.0, fan_c[1] + 10.0, -feet, -feet + skin)
steps.append({"command": "sketch.create", "params": {"plane": "XY", "offset": -feet - 1.0 + Z0, "name": "Fan grille hexes"}})
for cx, cy in hexes:
    pts = [[round(cx + hex_R * math.sin(math.radians(60 * k)), 4), round(cy + hex_R * math.cos(math.radians(60 * k)), 4)]
           for k in range(6)]
    steps.append({"command": "sketch.line", "params": {"points": pts, "closed": True}})
steps.append({"command": "sketch.finish", "params": {}})
steps.append({"command": "solid.extrude", "params": {"distance": skin + 1.01, "operation": "cut", "targets": ["Shell"],
              "name": "Fan grille holes"}})
# snap clip: U-slot through the floor leaves a flexible tongue; a hook on its end catches the sensor's
# top edge. Its 45-degree lead-in lets the sensor push the tongue out (through the floor) on the way in.
z_root = z_seat + 18.0
box("Clip slot L", xc - clip_w/2 - clip_slot, xc - clip_w/2, -1, tb + 0.01, z_root, z_tip + clip_slot, op="cut")
box("Clip slot R", xc + clip_w/2, xc + clip_w/2 + clip_slot, -1, tb + 0.01, z_root, z_tip + clip_slot, op="cut")
box("Clip slot end", xc - clip_w/2 - clip_slot, xc + clip_w/2 + clip_slot, -1, tb + 0.01, z_tip, z_tip + clip_slot, op="cut")
steps.append({"command": "sketch.create", "params": {"plane": "YZ", "offset": round(xc - clip_w/2 + 1.0, 4), "name": "Clip hook"}})
steps.append({"command": "sketch.line", "params": {"closed": True, "points": [[tb - 0.01, round(z_hook + Z0, 4)],
              [tb + 3.0, round(z_hook + Z0, 4)], [tb + 3.0, round(z_hook + 0.6 + Z0, 4)], [tb - 0.01, round(z_tip + Z0, 4)]]}})
steps.append({"command": "sketch.finish", "params": {}})
steps.append({"command": "solid.extrude", "params": {"distance": clip_w - 2.0, "operation": "join", "targets": ["Shell"],
              "name": "Clip hook"}})
box("Sensor side rib", xs0n - 1.6, xs0n - 0.1, tb - 0.01, sy1 + 1.7, z_seat + pk_h - 0.01, sz1 - 18.0)   # continues the pocket end wall (keeps its nub notch); stops below the connector
box("Side rib nub notch", xs0n - 0.7, xs0n - 0.09, 12.8, 15.3, z_seat + pk_h - 0.1, sz1 - 17.9, op="cut")   # second side nub (measured on the STEP)
# ESP32 cradle (walls guide the edges): end stops, hooks at the USB end, snap arms at the top
# USB end: the back wall is the end stop; two lips grow out of its inner face over the PCB's front face
sym("ESP hook lip", xe, 6.3, 9.3, pcb_front + 0.15, pcb_front + 1.35, tf - 0.01, zb + 1.0)   # 1.0 over the PCB: ~8 deg tilt-in
# antenna end: rigid corner stops (behind the PCB plane, outside the header rows) and two snap arms
# (2.0 wide, 1.2 thick, flexing toward the end wall) whose lips have a 45-degree lead-in on top, so
# pressing the board down pushes them aside; they click over the PCB top edge (0.8 overlap).
# Arms stay inside x = 11.3 (header housings start at 11.43) and outside the antenna (x = 9).
sym("ESP stop high", xe, 11.5, ew/2 + 0.25, tb, pcb_front, zt + 0.25, zt + 2.25)
sym("ESP snap arm", xe, 9.3, 11.3, tb, pcb_front + 1.35, zt + 0.25, zt + 1.45)
for s_, nm in ((1, "R"), (-1, "L")):
    steps.append({"command": "sketch.create", "params": {"plane": "YZ", "offset": round(xe + s_*(9.3 if s_ > 0 else 11.3), 4),
                  "name": f"ESP snap lip {nm}"}})
    steps.append({"command": "sketch.line", "params": {"closed": True, "points": [
        [round(pcb_front + 0.15, 4), round(zt - 0.8 + Z0, 4)], [round(pcb_front + 0.15, 4), round(zt + 0.26 + Z0, 4)],
        [round(pcb_front + 1.95, 4), round(zt + 0.26 + Z0, 4)], [round(pcb_front + 1.95, 4), round(zt + 0.25 + Z0, 4)],
        [round(pcb_front + 0.95, 4), round(zt - 0.8 + Z0, 4)]]}})
    steps.append({"command": "sketch.finish", "params": {}})
    steps.append({"command": "solid.extrude", "params": {"distance": 2.0, "operation": "join", "targets": ["Shell"],
                  "name": f"ESP snap lip {nm}"}})
box("ESP module pad", xe - 6.0, xe + 6.0, tb - 0.01, pcb_back - 3.3, zt - 16.0, zt - 4.0)
box("ESP USB pad", xe - 3.5, xe + 3.5, tb - 0.01, pcb_back - 2.8, zb + 1.0, zb + 4.7)
# vents: one even row of slots across the whole front face (the old top wall); no side or lid vents
vent_w, vent_pitch, vent_len = 2.0, 5.0, 18.0   # slots centred on the full front height (lid included)
n_vents = int((xr - xl - 4.0) // vent_pitch) + 1
x_v0 = -(n_vents - 1) * vent_pitch / 2
for i in range(n_vents):
    x = x_v0 + i * vent_pitch
    box(f"Front vent {i+1}", x - vent_w/2, x + vent_w/2, (D - vent_len)/2, (D + vent_len)/2, zi - 0.01, H + 1, op="cut")

# ---------------- Lid (slides in from the back, stops against the front wall) ----------------
steps.append({"command": "sketch.create", "params": {"plane": "XY", "offset": 0.0 + Z0, "name": "Lid profile"}})
steps.append({"command": "sketch.line", "params": {"points": [[round(x, 4), round(y, 4)] for x, y in lid_profile()], "closed": True}})
steps.append({"command": "sketch.finish", "params": {}})
steps.append({"command": "solid.extrude", "params": {"distance": round(zi - 0.2, 4), "operation": "new",
              "name": "Lid plate", "body_name": "Lid"}})
# round the lid's back edge so it continues the rounded rails at the back corners
steps.append({"command": "solid.fillet", "params": {"name": "Lid back edge", "radius": 2.2,
              "edges": [[0, round(D, 4), 0.0 + Z0]], "body": "Lid"}})
# finger ridge on the lid's top face near the back, to slide the lid out backwards
box("Lid grip ridge", -15.0, 15.0, D - 0.01, D + 1.2, 4.0, 7.0, target="Lid")
# detent: dimple in the lid's underside (the lid prints underside down, so nothing may stick out there);
# its partner is a ramped bump on top of the divider wall near the front wall
box("Lid detent dimple", dw1[0] - 0.3, dw1[1] + 0.3, lid_in - 0.01, lid_in + 0.55, zi - 4.2, zi - 1.2, op="cut", target="Lid")   # covers the whole raised part of the bump

# ---------------- lay it flat (as used): rotate the native bodies ----------------
native = ["Shell", "Lid"]
steps.append({"command": "solid.move", "params": {"bodies": native, "name": "Lay flat",
              "matrix": [ROT[0] + [0], ROT[1] + [0], ROT[2] + [0]]}})

# ---------------- colours (reference models dark/metal, printed parts light) ----------------
for sel, col in ((({"components": ["SEN5x (Sensirion STEP)"]}), "#3a3f46"),
                 (({"bodies": ["Shell"]}), "#e8e4da"),
                 (({"bodies": ["Lid"]}), "#7fb3a3")):
    steps.append({"command": "appearance.assign", "params": dict(sel, color=col)})

if __name__ == "__main__":
    json.dump({"commands": steps}, sys.stdout, indent=1)
    print(f"W{W} D{D} H{H}+feet{feet}; xe {xe:.2f}; divider {dw1} {dgap} {dw2}; sensor x {sx0:.2f}..{sx1:.2f} "
          f"y {sy0:.2f}..{sy1:.2f} z {sz0}..{sz1:.2f}; fan {fan_c}; inlet {inlet}; s_t {s_t}", file=sys.stderr)

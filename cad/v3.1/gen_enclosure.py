#!/usr/bin/env python3
"""SEN5x + ESP32 DevKit V1 desk enclosure, v3.1.

v3.1: as v3, plus the same halftone hexagon vent field on both short (side) walls.

v3 changes from v2.1: the ESP32 board is the DOIT ESP32 DevKit V1 (28.2 x 51.8 mm, 1.45 mm PCB,
2.4 mm header housings, no antenna overhang) placed from its own STEP model; the back (USB) face
gets a halftone hexagon vent field. Outer size unchanged.

v2.1 refinements: 12 mm G2 outer corners with matching inner corner rounds (9 mm at the front,
4.5 mm at the back), dovetail grooves and lid rails that end in 45-degree tapers into the inner
rounds, lid front corners concentric with the opening, ESP32 3.2 mm off the side wall (room for
the back corner round) with its own edge guide, 1 mm more wall beside the sensor's far end.

Changes from v1 (../gen_enclosure.py):
  * sensor turned 180 deg about the vertical: inlet + fan grille now on the FRONT face
  * sensor and ESP32 swapped: sensor left, ESP32 right, so the SEN5x connector faces the ESP32
  * single 2 mm divider wall instead of the double wall with an air gap; smaller gaps either side
  * lower: 2.0 mm floor and 3 mm (was 5) of jumper-wire room under the lid
  * no vent slots on the front
  * all edges rounded: G2 (curvature-continuous) 8 mm vertical corners, 2.5 mm rims top and bottom;
    the lid is trimmed to the same outer form so its rails are flush where they meet the corners

Build frame (before the final lay-flat turn): x width (centred), y height in use (y=0 desk face,
lid at +y), z length (z=0 back face with the USB port, z=H front face with the sensor ports).

The geometry is written in v1's frame (ESP32 left, sensor right, sensor ports at the back) and
mapped on output:
  group "G" (global) and "E" (ESP32 features): x -> -x
  group "S" (sensor seat, ducts, clip):           x -> -x, z -> H - z  (a 180-degree turn about y)
The ESP32 model is only moved (x -> -x of its centre), not mirrored; its cradle is symmetric.
"""
import json, math, os, sys

MODELS = os.environ.get("MODELS_DIR", "/tmp/solidcraft-mcp")
steps = []
GROUP = "G"

def tbox(grp, x0, x1, y0, y1, z0, z1):           # v1-frame box -> v2 world box
    x0, x1 = -x1, -x0
    if grp == "S":
        z0, z1 = H - z1, H - z0
    return x0, x1, y0, y1, z0, z1

def box(name, x0, x1, y0, y1, z0, z1, op="join", target="Shell", body_name=None):
    x0, x1, y0, y1, z0, z1 = tbox(GROUP, x0, x1, y0, y1, z0, z1)
    p = {"length": round(x1-x0, 4), "width": round(y1-y0, 4), "height": round(z1-z0, 4),
         "corner": [round(x0, 4), round(y0, 4), round(z0 + Z0, 4)], "operation": op, "name": name}
    if op not in ("new",): p["targets"] = [target]
    if body_name: p["body_name"] = body_name
    steps.append({"command": "solid.box", "params": p})

def sym(name, xc, a, b, *rest, **kw):            # pair mirrored about x = xc (a..b = offsets)
    box(name + " R", xc + a, xc + b, *rest, **kw)
    box(name + " L", xc - b, xc - a, *rest, **kw)

def sketch_extrude(name, plane, offset, polys, distance, op="join", target="Shell", body_name=None):
    """plane XY: points (x, y), offset z, extrudes +z.  plane YZ: points (y, z), offset x, extrudes +x.
    Coordinates in the v1 frame; mapped by the current GROUP."""
    S = GROUP == "S"
    if plane == "XY":
        polys = [[[-x, y] for x, y in pl] for pl in polys]
        if S: offset = H - offset - distance
    else:
        polys = [[[y, (H - z) if S else z] for y, z in pl] for pl in polys]
        offset = -offset - distance
    steps.append({"command": "sketch.create", "params": {"plane": plane, "offset": round(offset + Z0, 4), "name": name}})
    for pl in polys:
        steps.append({"command": "sketch.line", "params": {"closed": True,
                      "points": [[round(a, 4), round(b, 4)] for a, b in pl]}})
    steps.append({"command": "sketch.finish", "params": {}})
    p = {"distance": round(distance, 4), "operation": op, "name": name}
    if op == "new": p["body_name"] = body_name
    else: p["targets"] = [target]
    steps.append({"command": "solid.extrude", "params": p})

# ---------------- key dimensions ----------------
t, tb, tf, ttop = 4.0, 2.0, 2.5, 2.5   # side walls (dovetail), floor, back wall, front wall (now carries the ports)
ew = 28.2                         # ESP32 DevKit V1 board width
cable_gap = 5.0                   # ESP32 edge -> divider (was 8): guide rib 1.6 + 3.4 mm cable channel
wall_t = 2.0                      # single divider wall (was 1.6 + 3.0 air + 1.6)
plug_gap = 8.5                    # divider -> sensor end: JST-GH plug sticks out 7.8 mm (was 9.0)
esp_side = 3.2                    # ESP32 board edge 3.45 off the side wall: room for the back corner round
far_gap = 1.41                    # sensor far end -> side wall (was 0.41): thicker wall at the G2 corner
W = round(2*t + (ew + 0.5 + esp_side) + cable_gap + wall_t + plug_gap + 52.95 + far_gap, 2)
feet = 0.0
Z0 = 0.0
# In use the box lies flat, lid up. ROT turns the finished build a quarter turn about X: (x, y, z) -> (x, -z, y).
ROT = [[1, 0, 0], [0, 0, -1], [0, 1, 0]]
def rot_matrix(m):                # compose ROT with a row-major 3x4 placement matrix
    A = [m[0:3], m[4:7], m[8:11]]; tt = [m[3], m[7], m[11]]
    RA = [[sum(ROT[i][k]*A[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    Rt = [sum(ROT[i][k]*tt[k] for k in range(3)) for i in range(3)]
    return [RA[0][0], RA[0][1], RA[0][2], round(Rt[0], 4), RA[1][0], RA[1][1], RA[1][2], round(Rt[1], 4),
            RA[2][0], RA[2][1], RA[2][2], round(Rt[2], 4)]
r_back = r_top = 2.5
xl, xr = -W/2 + t, W/2 - t        # inner side faces (symmetric, so the same in both frames)
ESP_STEP = "ESP32-DEVKIT-V1--3DModel-STEP-269445.STEP"
# DevKit V1 model (its frame: x across, y along with the USB end at +y, z up; PCB z 2.4..3.85,
# components up to z 7.05 (module), header housings z 0..2.4, pins z -6..5.4, USB y 20.98..26.55)
pcb_t = 1.45
pcb_back = tb + 3.2 + 0.35        # component face: module (3.2 tall) clears the floor by 0.35
pcb_front = pcb_back + pcb_t
hdr_front = pcb_front + 2.4       # top of the header housings (pins face the lid)
lid_in = 26.04                    # as v2.1 (same outer size): leaves 2.6 mm over the 14 mm Dupont housings
dg = 2.5                          # dovetail depth = lid thickness
y_g0 = lid_in - 0.15
D = round(y_g0 + dg + 0.15, 2)
g_clr = 0.35
def lid_profile(grow=0.0):        # lid cross-section (XY), symmetric
    a = xr + dg - g_clr - (lid_in - y_g0) + grow
    b = xr + dg - g_clr - (D - y_g0) + grow
    return [[-a, lid_in], [a, lid_in], [b, D], [-b, D]]

xe = xl + ew/2 + 0.25 + esp_side  # (v1 frame) ESP32 centre; world centre is -xe
zb = tf + 0.2
zt = zb + 51.8                    # board length
ant_len = 0.0                     # the V1 antenna stays on the board
esp_x1 = xe + ew/2 + 0.25
dw = (esp_x1 + cable_gap, esp_x1 + cable_gap + wall_t)
sx0 = dw[1] + plug_gap
sy0 = tb + 0.02
sy1 = sy0 + 22.3                  # sensor top (connector end)
sz0 = 4.0
s_t = (sx0 + 32.85, sy1 - 15.3, sz0 + 34.66)
sx1, sz1 = s_t[0] + 20.1, s_t[2] + 8.9
fan_c = (s_t[0] - 16.7, s_t[1] + 4.3)
inlet = (s_t[0] + 6.0, s_t[0] + 18.6, sy0 + 1.6, sy0 + 15.2)
clip_w, clip_slot = 20.0, 3.0
z_hook = sz1 - 0.25
z_tip = z_hook + 3.6
H = 73.1                          # same length as v2.1
assert H >= max(zt + ant_len + 1.2, z_tip + clip_slot + 1.0) + ttop
zi = H - ttop
wall_top = min(sy1 + 1.7, lid_in - 0.4)   # seat walls stop 0.4 under the lid

# ---------------- reference models ----------------
def yup_file_matrix(m):
    """SolidCraft turns this Y-up STEP to Z-up (C = ROT) after applying the insert matrix, so the
    placement W wanted in the Z-up frame the model shows in is passed as C^-1 W C."""
    W = [m[0:4], m[4:8], m[8:12], [0, 0, 0, 1]]
    C = [r + [0] for r in ROT] + [[0, 0, 0, 1]]
    Ci = [[C[j][i] for j in range(4)] for i in range(4)]     # rotation: inverse = transpose
    mul = lambda A, B: [[sum(A[i][k]*B[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
    M = mul(mul(Ci, W), C)
    return [round(v, 4) for r in M[:3] for v in r]
# sensor: v1 placement turned 180 deg about y (x -> -x, z -> H - z)
steps.append({"command": "file.insert_step", "params": {
    "path": f"{MODELS}/Sensirion_STEP_SEN5x.step", "name": "SEN5x (Sensirion STEP)",
    "flatten": True, "link": False,
    "matrix": rot_matrix([0, 0, -1, -s_t[0], 0, -1, 0, s_t[1], -1, 0, 0, H - s_t[2] + Z0])}})
# ESP32: same orientation as v1 (USB at the back), centre moved to -xe
steps.append({"command": "file.insert_step", "params": {
    "path": f"{MODELS}/{ESP_STEP}", "name": "ESP32 DevKit V1 (STEP)",
    "flatten": True, "link": False,
    "matrix": yup_file_matrix(rot_matrix([-1, 0, 0, -xe, 0, 0, -1, pcb_back + 3.85, 0, -1, 0, zb + 25.9 + Z0]))}})   # components down, USB at the back

# ---------------- Shell ----------------
GROUP = "G"
# outer form: curvature-continuous (G2) vertical corners, then constant rounds along the bottom and
# top rims, which run on around the G2 corners. Built twice: the Shell, and an "Envelope" the lid is
# trimmed with, so where the dovetail rails come out through the rounded corners the lid is flush.
r_corner, r_rim = 12.0, 2.5
ri_f, ri_b = 9.0, 4.5             # inner corner rounds: front, back
def outer_form(body, label):
    box(f"{label} outer", -W/2, W/2, 0, D, 0, H, op="new", body_name=body)
    steps.append({"command": "solid.fillet", "params": {"name": f"{label} corners (G2)", "type": "curvature", "radius": r_corner,
                  "edges": [[-W/2, D/2, 0], [W/2, D/2, 0], [-W/2, D/2, H], [W/2, D/2, H]], "body": body}})
    steps.append({"command": "solid.fillet", "params": {"name": f"{label} bottom rim", "radius": r_rim,
                  "edges": [[0, 0, 0]], "body": body}})
    steps.append({"command": "solid.fillet", "params": {"name": f"{label} top rim", "radius": r_rim,
                  "edges": [[0, D, H]], "body": body}})
outer_form("Shell", "Shell")
outer_form("Fill envelope", "Fill envelope")     # used to trim anything joined near the rounded corners
def trimmed_box(name, *b):
    box(name, *b, op="new", body_name=name)
    steps.append({"command": "solid.combine", "params": {"name": f"{name} to outer form", "target": name,
                  "tools": ["Fill envelope"], "operation": "intersect", "keep_tools": True}})
    steps.append({"command": "solid.combine", "params": {"name": f"Join {name}", "target": "Shell",
                  "tools": [name], "operation": "join", "keep_tools": False}})
box("Cavity", xl, xr, tb, D + 1, tf, zi, op="cut")
GROUP = "E"
usb_cy = pcb_back + 3.85 - (3.58 + 6.55) / 2   # USB socket centre (model z 3.58..6.55)
box("USB port", xe - 4.6, xe + 4.6, usb_cy - 2.15, usb_cy + 2.15, -1.0, tf + 0.01, op="cut")
box("USB overmold recess", xe - 6.0, xe + 6.0, max(usb_cy - 4.15, 0.3), usb_cy + 4.15, -1.0, 1.2, op="cut")
GROUP = "G"
# grooves end in a 45-degree taper (seen from above) that runs into the 9 mm inner front corner round,
# so the end is a clean sloped face instead of a pocket; the lid rails get the matching taper
c_z = zi - ri_f                   # where the front corner rounds start
def rot_box(name, s, ax, az, lx, lz, y0, y1, op="new", target=None):
    """box with local x in lx, z in lz, turned about y so local z is (s,0,1)/sqrt2, origin at (ax, *, az)"""
    c, sn = math.sqrt(0.5), s*math.sqrt(0.5)
    steps.append({"command": "solid.box", "params": {"length": round(lx[1]-lx[0], 4), "width": round(y1-y0, 4),
                  "height": round(lz[1]-lz[0], 4), "corner": [round(lx[0], 4), round(y0, 4), round(lz[0], 4)],
                  "operation": "new", "body_name": name, "name": name}})
    steps.append({"command": "solid.move", "params": {"bodies": [name], "name": f"{name} place",
                  "matrix": [[c, 0, sn, round(ax, 4)], [0, 1, 0, 0], [-sn, 0, c, round(az, 4)]]}})
def raw_extrude(name, offset, poly, distance, body):
    steps.append({"command": "sketch.create", "params": {"plane": "XY", "offset": round(offset, 4), "name": name}})
    steps.append({"command": "sketch.line", "params": {"closed": True, "points": [[round(a, 4), round(b, 4)] for a, b in poly]}})
    steps.append({"command": "sketch.finish", "params": {}})
    steps.append({"command": "solid.extrude", "params": {"distance": round(distance, 4), "operation": "new",
                  "name": name, "body_name": body}})
for s_, nm in ((1, "R"), (-1, "L")):
    pts = [[xr - 0.5, y_g0], [xr + dg, y_g0], [xr - 0.3, y_g0 + dg + 0.3], [xr - 0.5, y_g0 + dg + 0.3]]
    raw_extrude(f"Dovetail groove {nm}", -1.0, [[s_*x, y] for x, y in pts], zi + 1.0, f"Groove {nm}")
    rot_box(f"Groove end {nm}", s_, s_*(xr - 0.5 + 0.1414), c_z + 0.3 + 0.1414, (-40, 40), (0, 40), y_g0 - 2, D + 3)
    steps.append({"command": "solid.combine", "params": {"name": f"Groove {nm} taper", "target": f"Groove {nm}",
                  "tools": [f"Groove end {nm}"], "operation": "cut", "keep_tools": False}})
    steps.append({"command": "solid.combine", "params": {"name": f"Dovetail groove {nm} cut", "target": "Shell",
                  "tools": [f"Groove {nm}"], "operation": "cut", "keep_tools": False}})
g_end = c_z - 2.45                # where the lid's full rail profile ends (for the sweep check)
box("Lid slot in back wall", xl, xr, y_g0, D + 1, -1.0, tf + 0.01, op="cut")
# single divider wall; the lid detent bump sits on its top near the front wall
box("Divider wall", *dw, tb, y_g0 - 0.1, tf, zi)
sketch_extrude("Lid detent bump", "YZ", dw[0] + (wall_t - 1.6) / 2,
               [[[y_g0 - 0.11, zi - 4.6], [lid_in + 0.4, zi - 3.1], [lid_in + 0.4, zi - 2.3], [y_g0 - 0.11, zi - 0.8]]], 1.6)
GROUP = "E"
box("ESP guide rib", esp_x1, esp_x1 + 1.6, tb, hdr_front + 1.0, tf - 0.01, zt + 2.25)
esp_x0 = xe - ew/2 - 0.25
box("ESP outer guide", xl - 0.01, esp_x0, tb, hdr_front + 1.0, tf + ri_b + 0.5, zt + 2.25)   # clear of the back corner round

# ---------------- sensor seat (turned to the front) ----------------
GROUP = "S"
box("Sensor cable hole", dw[0] - 0.1, dw[1] + 0.1, max(sy0 - 0.4, tb + 0.01), sy0 + 9.6, sz1 - 16.0, sz1 - 1.0, op="cut")
xc = fan_c[0] + 10.4
def ey(z_ex): return z_ex + fan_c[1] - 0.15
xs0n, xs1n = xc - 26.15, xc + 26.15
gasket_gap = 0.6
z_seat = sz0 + 0.45 - gasket_gap
pk_h = 10.0
top_conn, top_far, led_clr, led_t = sy1, sy0 + 13.2, 0.3, 1.2   # sensor top heights measured on the STEP
trimmed_box("Sensor seat", xs0n - 1.6, xr, tb - 0.01, wall_top, tf - 0.01, z_seat)
box("Pocket end wall connector", xs0n - 1.6, xs0n - 0.1, tb - 0.01, wall_top, z_seat - 0.01, z_seat + pk_h)
trimmed_box("Pocket end wall far", xs1n + 0.1, xr + 0.01, tb - 0.01, top_far + 0.3, z_seat - 0.01, z_seat + pk_h)
box("Ledge connector end", xs0n - 0.11, xs0n - 0.1 + 1.3, top_conn + led_clr, wall_top, z_seat - 0.01, z_seat + pk_h)
ly0 = top_far + led_clr          # far-end hold-down height: the 9 mm corner round's underside
box("Inlet recess", xc + 10.65, xc + 20.65, ey(-10.5), ey(5.7), z_seat - 0.5, z_seat + 0.01, op="cut")
box("Floor relief connector end", xc - 26.25, xc - 23.75, sy0 - 0.1, sy1, z_seat - 0.5, z_seat + 0.01, op="cut")
box("Floor relief far end", xc + 23.75, xc + 26.25, sy0 - 0.1, sy1, z_seat - 0.5, z_seat + 0.01, op="cut")
for i, (x_ex0, x_ex1, z_ex0, z_ex1) in enumerate(((0.95, 2.85, 7.67, 9.57), (17.95, 19.85, 7.67, 9.57),
                                                  (-6.75, -4.85, -1.02, 0.87))):
    box(f"Peg pocket {i+1}", xc - x_ex1, xc - x_ex0, ey(z_ex0), ey(z_ex1), z_seat - 0.5, z_seat + 0.01, op="cut")
box("Nub notch connector end", xs0n - 0.7, xs0n - 0.09, ey(7.75), ey(9.75), z_seat, z_seat + pk_h + 0.1, op="cut")
box("Nub notch far end", xs1n + 0.09, xs1n + 0.7, ey(-0.75), ey(1.25), z_seat, z_seat + pk_h + 0.1, op="cut")
ip_x0, ip_x1, ip_y0, ip_y1 = max(xc + 12.15, inlet[0]), xc + 19.15, ey(-8.95), ey(4.15)
box("Inlet port", ip_x0, ip_x1, ip_y0, ip_y1, tf - 0.5, z_seat, op="cut")
fp_h = z_seat + 0.5 + 1.0
steps.append({"command": "solid.cylinder", "params": {"diameter": 19.5, "height": round(fp_h, 4),
              "base": [round(-fan_c[0], 4), round(fan_c[1], 4), round(H - (-1.0 + fp_h) + Z0, 4)], "axis": "Z",
              "operation": "cut", "targets": ["Shell"], "name": "Fan port"}})
box("Inlet duct", ip_x0, ip_x1, ip_y0, ip_y1, -1, tf, op="cut")
box("Inlet grille", (ip_x0 + ip_x1)/2 - 0.6, (ip_x0 + ip_x1)/2 + 0.6, ip_y0, ip_y1, 0, 2.0)
hex_R, hex_web, skin = 1.55, 0.8, 2.0
pitch_x = math.sqrt(3) * (hex_R + hex_web / math.sqrt(3))
pitch_y = 1.5 * (hex_R + hex_web / math.sqrt(3))
hexes = []
for j in range(-6, 7):
    for i in range(-6, 7):
        cx, cy = i * pitch_x + (pitch_x / 2 if j % 2 else 0.0), j * pitch_y
        if math.hypot(cx, cy) + hex_R <= 9.75 - 0.45:
            hexes.append((fan_c[0] + cx, fan_c[1] + cy))
box("Fan grille skin", fan_c[0] - 10.0, fan_c[0] + 10.0, fan_c[1] - 10.0, fan_c[1] + 10.0, 0, skin)
sketch_extrude("Fan grille hexes", "XY", -1.0,
               [[[cx + hex_R * math.sin(math.radians(60 * k)), cy + hex_R * math.cos(math.radians(60 * k))] for k in range(6)]
                for cx, cy in hexes], skin + 1.01, op="cut")
z_root = z_seat + 18.0
box("Clip slot L", xc - clip_w/2 - clip_slot, xc - clip_w/2, -1, tb + 0.01, z_root, z_tip + clip_slot, op="cut")
box("Clip slot R", xc + clip_w/2, xc + clip_w/2 + clip_slot, -1, tb + 0.01, z_root, z_tip + clip_slot, op="cut")
box("Clip slot end", xc - clip_w/2 - clip_slot, xc + clip_w/2 + clip_slot, -1, tb + 0.01, z_tip, z_tip + clip_slot, op="cut")
sketch_extrude("Clip hook", "YZ", xc - clip_w/2 + 1.0,
               [[[tb - 0.01, z_hook], [tb + 3.0, z_hook], [tb + 3.0, z_hook + 0.6], [tb - 0.01, z_tip]]], clip_w - 2.0)
nub2 = (sy0 + 10.28, sy0 + 12.78)                 # second side nub (measured on the STEP)
box("Sensor side rib", xs0n - 1.6, xs0n - 0.1, tb - 0.01, wall_top, z_seat + pk_h - 0.01, sz1 - 18.0)
box("Side rib nub notch", xs0n - 0.7, xs0n - 0.09, nub2[0], nub2[1], z_seat + pk_h - 0.1, sz1 - 17.9, op="cut")

# ---------------- ESP32 cradle (unchanged, moved to the right) ----------------
GROUP = "E"
sym("ESP hook lip", xe, 6.3, 9.3, pcb_front + 0.15, pcb_front + 1.35, tf - 0.01, zb + 1.0)
sym("ESP stop high", xe, 11.5, ew/2 + 0.25, tb, pcb_front, zt + 0.25, zt + 2.25)
sym("ESP snap arm", xe, 9.3, 11.3, tb, pcb_front + 1.35, zt + 0.25, zt + 1.45)
for s_, nm in ((1, "R"), (-1, "L")):
    sketch_extrude(f"ESP snap lip {nm}", "YZ", xe + s_*(9.3 if s_ > 0 else 11.3),
                   [[[pcb_front + 0.15, zt - 0.8], [pcb_front + 0.15, zt + 0.26], [pcb_front + 1.95, zt + 0.26],
                     [pcb_front + 1.95, zt + 0.25], [pcb_front + 0.95, zt - 0.8]]], 2.0)
box("ESP module pad", xe - 6.0, xe + 6.0, tb - 0.01, pcb_back - 3.3, zt - 16.0, zt - 4.0)
box("ESP USB pad", xe - 3.5, xe + 3.5, tb - 0.01, pcb_back - 2.8, zb + 1.0, zb + 4.7)

# ---------------- inner corner rounds ----------------
# the cavity's vertical corners follow the 12 mm G2 outer corners (constant-ish wall): a concave round
# (corner block minus a cylinder, trimmed to the outer form) wherever the parts leave room:
#   front, ESP side: 9 mm, full height
#   front, sensor side: 9 mm from 0.3 above the sensor's far end (its flat underside holds the sensor down)
#   back, both sides: 4.5 mm, up to the dovetail groove (the lid slides out through the back above it)
GROUP = "G"
def corner_center(s, front, r):
    return s*(xr - r), (zi - r) if front else (tf + r)
def corner_cyl(name, s, front, r_c, r, y0, y1, target, dz=0.0):
    cx, cz = corner_center(s, front, r_c); cz += dz
    steps.append({"command": "solid.cylinder", "params": {"diameter": round(2*r, 4), "height": round(y1 - y0, 4),
                  "base": [round(cx, 4), round(y0, 4), round(cz, 4)], "axis": "Y",
                  "operation": "cut", "targets": [target], "name": name}})
fills = [("FR", 1, True, ri_f, tb - 0.01, D + 1), ("FL", -1, True, ri_f, ly0, D + 1),
         ("BR", 1, False, ri_b, tb - 0.01, y_g0 - 0.1), ("BL", -1, False, ri_b, tb - 0.01, y_g0 - 0.1)]
for k, (nm, s_, front, r, y0, y1) in enumerate(fills):
    x0, x1 = sorted((s_*(xr - r), s_*(xr + 0.3)))
    z0, z1 = (zi - r, zi + 0.3) if front else (tf - 0.3, tf + r)
    steps.append({"command": "solid.box", "params": {"length": round(x1 - x0, 4), "width": round(y1 - y0, 4),
                  "height": round(z1 - z0, 4), "corner": [round(x0, 4), round(y0, 4), round(z0, 4)],
                  "operation": "new", "body_name": f"Corner fill {nm}", "name": f"Corner fill {nm}"}})
    corner_cyl(f"Corner fill {nm} round", s_, front, r, r, y0 - 1, y1 + 1, f"Corner fill {nm}")
    steps.append({"command": "solid.combine", "params": {"name": f"Corner fill {nm} to outer form", "target": f"Corner fill {nm}",
                  "tools": ["Fill envelope"], "operation": "intersect", "keep_tools": k < len(fills) - 1}})
    steps.append({"command": "solid.combine", "params": {"name": f"Join corner fill {nm}", "target": "Shell",
                  "tools": [f"Corner fill {nm}"], "operation": "join", "keep_tools": False}})

# ---------------- back vents (last shell operation: 91 holes make every later boolean slow) ----------------
GROUP = "G"
# back-face vents: a halftone field of hexagonal holes across the back wall - an oval whose holes shrink
# from the centre outwards (same hex language as the fan grille). Vertices point along +y, which is up
# when the shell prints, so every hole has a 60-degree roof. The field keeps clear of the USB port, the
# floor, the lid slot and the back corner rounds; holes behind the divider wall or a cradle rib simply end
# against it (cut only through the 2.5 mm wall).
vent_c, vent_a, vent_b = (0.0, 13.6), 41.5, 7.6           # oval centre (world x, y) and half-axes
vent_Rmax, vent_web, vent_Rmin = 1.6, 0.8, 0.65
vpx = math.sqrt(3) * (vent_Rmax + vent_web / math.sqrt(3))
vpy = 1.5 * (vent_Rmax + vent_web / math.sqrt(3))
usb_wx = -xe                                              # world x of the USB port
vents = []
for j in range(-4, 5):
    for i in range(-14, 15):
        cx = i * vpx + (vpx / 2 if j % 2 else 0.0)
        cy = vent_c[1] + j * vpy
        d2 = ((cx - vent_c[0]) / vent_a) ** 2 + ((cy - vent_c[1]) / vent_b) ** 2
        if d2 > 1.0: continue
        R = vent_Rmax * (1.0 - 0.6 * d2)
        if R < vent_Rmin: continue
        if abs(cx - usb_wx) < 6.0 + R + 1.2 and cy < usb_cy + 4.15 + R + 1.2: continue   # around the USB recess
        if abs(cx) + R > xr - ri_b - 1.2: continue                                       # back corner rounds
        vents.append((cx, cy, R))
steps.append({"command": "sketch.create", "params": {"plane": "XY", "offset": -1.0, "name": "Back vents"}})
for cx, cy, R in vents:
    steps.append({"command": "sketch.line", "params": {"closed": True, "points":
                  [[round(cx + R * math.sin(math.radians(60 * k)), 4), round(cy + R * math.cos(math.radians(60 * k)), 4)] for k in range(6)]}})
steps.append({"command": "sketch.finish", "params": {}})
steps.append({"command": "solid.extrude", "params": {"distance": round(tf + 1.01, 4), "operation": "cut",
              "targets": ["Shell"], "name": "Back vents"}})

# side vents (v3.1): the same halftone hex field on both short sides, centred on the flat part of the wall
# (between the 12 mm G2 corner rounds) and kept below the dovetail groove. Sketched on the YZ plane
# (points (y, z)), vertices along +y so every hole prints with a 60-degree roof; cut through the 4 mm wall
# only, so holes in line with the ESP32 edge guide end against it.
side_c, side_a, side_b = (13.6, H / 2), (H - 2 * r_corner) / 2 - 3.0, 7.6   # (y, z) centre, half-axes along z and y
side_vents = []
for j in range(-4, 5):
    for i in range(-10, 11):
        cz = H / 2 + i * vpx + (vpx / 2 if j % 2 else 0.0)
        cy = side_c[0] + j * vpy
        d2 = ((cz - side_c[1]) / side_a) ** 2 + ((cy - side_c[0]) / side_b) ** 2
        if d2 > 1.0: continue
        R = vent_Rmax * (1.0 - 0.6 * d2)
        if R < vent_Rmin or cy + R > y_g0 - 2.0: continue
        side_vents.append((cy, cz, R))
for nm, off in (("R", xr - 0.01), ("L", -W / 2 - 1.0)):
    steps.append({"command": "sketch.create", "params": {"plane": "YZ", "offset": round(off, 4), "name": f"Side vents {nm}"}})
    for cy, cz, R in side_vents:
        steps.append({"command": "sketch.line", "params": {"closed": True, "points":
                      [[round(cy + R * math.cos(math.radians(60 * k)), 4), round(cz + R * math.sin(math.radians(60 * k)), 4)] for k in range(6)]}})
    steps.append({"command": "sketch.finish", "params": {}})
    steps.append({"command": "solid.extrude", "params": {"distance": round(W / 2 + 1.0 - (xr - 0.01), 4), "operation": "cut",
                  "targets": ["Shell"], "name": f"Side vents {nm}"}})

# ---------------- Lid (slides out at the back, stops against the front wall) ----------------
GROUP = "G"
# raw plate 1 mm oversize at the top and the back: the envelope alone then makes those faces
_a, _ = lid_profile()[1]; _b = lid_profile()[2][0]
sketch_extrude("Lid plate", "XY", -1.0, [[[-_a, lid_in], [_a, lid_in], [_b - 1.0, D + 1.0], [-_b + 1.0, D + 1.0]]],
               zi - 0.2 + 1.0, op="new", body_name="Lid")
outer_form("Envelope", "Envelope")
steps.append({"command": "solid.combine", "params": {"name": "Lid trimmed to outer form", "target": "Lid",
              "tools": ["Envelope"], "operation": "intersect", "keep_tools": False}})
# rails end in a 45-degree taper that reaches the lid's top edge line (xr - 0.5) where the corner round starts, so
# the lid's front corners are vertical-sided: rounded on the opening's centres with 0.5 less radius
for s_, nm in ((1, "R"), (-1, "L")):
    rot_box(f"Lid rail end {nm}", s_, s_*(xr - 0.5), c_z + 0.3, (0, 40) if s_ > 0 else (-40, 0), (0, 40), lid_in - 2, D + 3)
    steps.append({"command": "solid.combine", "params": {"name": f"Lid rail taper {nm}", "target": "Lid",
                  "tools": [f"Lid rail end {nm}"], "operation": "cut", "keep_tools": False}})
    x0, x1 = sorted((s_*(xr - ri_f), s_*(W/2 + 1)))
    steps.append({"command": "solid.box", "params": {"length": round(x1 - x0, 4), "width": round(D + 3 - (lid_in - 1), 4),
                  "height": round(H + 1 - c_z, 4), "corner": [round(x0, 4), round(lid_in - 1, 4), round(c_z, 4)],
                  "operation": "new", "body_name": f"Lid corner cutter {nm}", "name": f"Lid corner cutter {nm}"}})
    corner_cyl(f"Lid corner cutter {nm} round", s_, True, ri_f, ri_f - 0.5, lid_in - 2, D + 4, f"Lid corner cutter {nm}", dz=0.3)   # meets the lid front (zi - 0.2) tangentially
    steps.append({"command": "solid.combine", "params": {"name": f"Lid front corner {nm}", "target": "Lid",
                  "tools": [f"Lid corner cutter {nm}"], "operation": "cut", "keep_tools": False}})
box("Lid grip ridge", -15.0, 15.0, D - 0.01, D + 1.2, 4.0, 7.0, target="Lid")
bx = dw[0] + (wall_t - 1.6) / 2
box("Lid detent dimple", bx - 0.3, bx + 1.6 + 0.3, lid_in - 0.01, lid_in + 0.55, zi - 4.2, zi - 1.2, op="cut", target="Lid")

# ---------------- lay it flat ----------------
steps.append({"command": "solid.move", "params": {"bodies": ["Shell", "Lid"], "name": "Lay flat",
              "matrix": [ROT[0] + [0], ROT[1] + [0], ROT[2] + [0]]}})
for sel, col in ((({"components": ["SEN5x (Sensirion STEP)"]}), "#3a3f46"),
                 (({"bodies": ["Shell"]}), "#e8e4da"),
                 (({"bodies": ["Lid"]}), "#7fb3a3")):
    steps.append({"command": "appearance.assign", "params": dict(sel, color=col)})

if __name__ == "__main__":
    json.dump({"commands": steps}, sys.stdout, indent=1)
    print(f"W{W} D{D} H{H}; lid_in {lid_in}; ESP centre x {-xe:.2f}; divider x {-dw[1]:.2f}..{-dw[0]:.2f}; "
          f"sensor x {-sx1:.2f}..{-sx0:.2f} y {sy0:.2f}..{sy1:.2f} z {H - sz1:.2f}..{H - sz0:.2f}; "
          f"fan centre x {-fan_c[0]:.2f} y {fan_c[1]:.2f}; wall_top {wall_top}; back vents {len(vents)}, side vents {len(side_vents)} per side", file=sys.stderr)

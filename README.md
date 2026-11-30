# SEN5x + ESP32 desk enclosure

![v2.1 enclosure](res/v2.1.png)

A 3D-printable desk enclosure for a **Sensirion SEN5x** environmental sensor (SEN50/54/55) and an
**ESP32-DevKitC V4**, with a sliding lid and no screws.

## Design

- **Sensor at the front.** The SEN5x lies on its side against the front wall. Its inlet and fan outlet
  are ducted straight through the wall, which carries a slot grille and a hexagonal fan grille. Both
  ducts are sealed from each other and from the inside of the box, as Sensirion's design-in guide
  recommends.
- **Sensor seat.** The seat follows Sensirion's mechanical design-in example:
  - a 10 mm pocket with 0.1 mm clearance and room for a 1 mm foam gasket
  - floor reliefs, peg pockets and nub notches
  - a snap tongue cut into the floor
  - retaining ledges that hold the sensor down
- **Thermal separation.** The ESP32 sits in its own compartment behind a divider wall, so its heat
  stays away from the sensor's airflow. The sensor's cable passes through a hole in the wall, with
  its connector facing the ESP32.
- **ESP32 mounted upside down.** The pin headers face up, so jumper wires can be plugged in with the
  lid off. The micro-USB socket sits right at the back wall behind a small port. The board is held by
  hooks at the USB end and snap arms with 45° lead-ins at the antenna end.
- **Sliding lid.** The lid slides out to the back on 45° dovetail rails and clicks shut on a small
  catch near the front.
- **Shape.** The outside corners are 12 mm curvature-continuous (G2) rounds, the top and bottom edges
  are 2.5 mm rounds, and the inside corners are rounded to match.

v2.1 measures **109.5 × 73.1 × 28.5 mm** (W × D × H, lying flat).

## Printing

| Part | Orientation | Supports |
|---|---|---|
| `enclosure_v2.1_shell.stl` | desk face (bottom) on the bed | none |
| `enclosure_v2.1_lid.stl` | underside on the bed; drop it to the bed in the slicer | none |

- **Material:** PETG or matte PLA.
- **Layers and walls:** 0.16 mm layers, 4 walls, 20 % gyroid infill.
- **Seam:** at the back.
- **Elephant-foot compensation:** about 0.15–0.2 mm, so the lid rails slide freely.
- **Lid fit:** print the lid first and test the slide fit. If it's tight, set XY size compensation
  to −0.05 mm on the lid only.

## Repository layout

```
cad/
  v2.1/    current version: STLs, assembly STEP, SolidCraft design (.sc), generator scripts
  v2/      previous version (sensor ports at the front, single divider wall)
  v1/      first version (sensor ports at the back, double divider wall)
  models/  reference models: Sensirion SEN5x STEP and design-in example, ESP32-DevKitC STEP
res/       images
```

Each version is built by `gen_enclosure.py`, which writes a JSON command batch for the
SolidCraft CAD app. The batch inserts the SEN5x and ESP32 STEP models and
models the shell and lid around them. `probe_clearance.py` and `probe_seat.py` write dry-run
batches that check the shell and lid against the real models and clearance envelopes:

- **`probe_clearance.py`:** the sensor cable plug, the Dupont jumpers, the USB plug, and the lid's
  sliding path.
- **`probe_seat.py`:** each feature of the sensor seat.

```
cd cad/v2.1
MODELS_DIR=/path/to/cad/models python3 gen_enclosure.py > batch.json
```

## Credits

- SEN5x STEP model and mechanical design-in example: Sensirion AG.
- ESP32-DevKitC V4 model: GrabCAD community ("esp32-devkitc-v4-1").

These models are included for reference only and remain under their authors' terms.

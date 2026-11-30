# SEN5x + ESP32 desk enclosure

| Front: sensor inlet, fan grille, side vents | Back: USB port and hex vents | Inside: SEN5x and ESP32 DevKit V1 |
|---|---|---|
| ![v3.1 front](res/v3.1_front.png) | ![v3.1 back](res/v3.1_back.png) | ![v3.1 inside](res/v3.1_inside.png) |

A 3D-printable desk enclosure for a **Sensirion SEN5x** environmental sensor (SEN50/54/55) and an
**ESP32 DevKit V1** (DOIT, 30-pin), with a sliding lid and no screws.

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
- **Vents.** The back (USB) face and both short sides have halftone fields of hexagonal vents. The
  holes shrink from the centre outwards, and every hole has a 60° roof, so it prints without
  supports.
- **Shape.** The outside corners are 12 mm curvature-continuous (G2) rounds, the top and bottom edges
  are 2.5 mm rounds, and the inside corners are rounded to match.

v3.1 measures **109.8 × 73.1 × 28.5 mm** (W × D × H, lying flat).

## Printing

| Part | Orientation | Supports |
|---|---|---|
| `enclosure_v3.1_shell.stl` | desk face (bottom) on the bed | none |
| `enclosure_v3.1_lid.stl` | underside on the bed; drop it to the bed in the slicer | none |

- **Material:** PETG or matte PLA.
- **Layers and walls:** 0.16 mm layers, 4 walls, 20 % gyroid infill.
- **Seam:** at the back.
- **Elephant-foot compensation:** about 0.15–0.2 mm, so the lid rails slide freely.
- **Lid fit:** print the lid first and test the slide fit. If it's tight, set XY size compensation
  to −0.05 mm on the lid only.

## Repository layout

```
cad/
  v3.1/    current version: as v3, plus hex vents on both short sides. STLs, assembly STEP, SolidCraft design (.sc), generator scripts
  v3/      ESP32 DevKit V1, back vents only
  v2.1/    previous version for the ESP32-DevKitC V4
  v2/      previous version (sensor ports at the front, single divider wall)
  v1/      first version (sensor ports at the back, double divider wall)
  models/  reference models: Sensirion SEN5x STEP and design-in example, ESP32 DevKit V1 and DevKitC STEPs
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
cd cad/v3.1
MODELS_DIR=/path/to/cad/models python3 gen_enclosure.py > batch.json
```

## How it was made

The whole design was created with **SolidCraft** driven by an AI assistant (Claude Code) through
SolidCraft's **MCP server**. The assistant:

- wrote and ran the generator scripts in this repo
- placed the vendor STEP models
- checked every change against them for interference and clearance
- exported the STL and STEP files

The user directed the design and reviewed it in the SolidCraft window.

### Starting SolidCraft with the MCP server

1. **Start SolidCraft with its control port open.** The MCP server connects to the running app
   through this port, and you watch the model being built in the app window:

   ```
   solidcraft --control 7878
   ```

2. **Register the MCP server with your MCP client.** The server is the `mcp` subcommand of the
   SolidCraft CLI, pointed at that port:

   ```
   solidcraft-cli mcp --connect 127.0.0.1:7878
   ```

   For Claude Code:

   ```
   claude mcp add solidcraft -- solidcraft-cli mcp --connect 127.0.0.1:7878
   ```

   With the Linux AppImage, call the AppImage itself and set these environment variables, so the
   AppImage doesn't depend on a FUSE mount that changes path on every start:

   ```json
   "solidcraft": {
     "type": "stdio",
     "command": "/path/to/SolidCraft.AppImage",
     "args": ["mcp", "--connect", "127.0.0.1:7878"],
     "env": { "APPIMAGE_EXTRACT_AND_RUN": "1", "SOLIDCRAFT_APPIMAGE_CLI": "1" }
   }
   ```

3. **Reconnect the MCP server** in your client (in Claude Code, `/mcp` → *Reconnect*).

The MCP server can only read and write files in its own temporary folder, SolidCraft's recovery
folder, and the folders of designs opened or saved in the session. Add a project folder with
`--allow-path DIR`, or copy the reference models and generated batches into the temporary folder,
which is what was done here.

### Running a generator

```
cd cad/v3.1
MODELS_DIR=/folder/the/mcp/server/may/read python3 gen_enclosure.py > batch.json
```

Then ask the assistant to run `batch.json` with the SolidCraft `batch` tool. Run the probe scripts
the same way to repeat the clearance checks.

## Credits

- SEN5x STEP model and mechanical design-in example: Sensirion AG.
- ESP32 DevKit V1 and ESP32-DevKitC V4 models: GrabCAD community.

These models are included for reference only and remain under their authors' terms.

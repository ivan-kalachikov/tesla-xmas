# Slicer presets

User presets for **ElegooSlicer** (also loads in OrcaSlicer 2.3+) and the **Elegoo Centauri Carbon, 0.4 nozzle**.
Each one only overrides its parent system preset, so it picks up the printer's own speeds, cooling and limits.
They are written by `make_presets.py` and were not tested in a slicer here: after importing, check that each
one shows its parent and that the values below are there.

Import: *File → Import → Import Configs…*, select all the `.json` files in `process/` and `filament/`.
They show up under *User presets* as "… - tesla-xmas".

## Filament

Dry PETG before printing (65 °C, 4–6 h): wet PETG strings, bubbles and turns cloudy.

| Preset | Parent | Nozzle (1st layer) | Bed | Fan | Max flow |
|---|---|---|---|---|---|
| PETG White - tesla-xmas | Elegoo PETG @ECC | 250 °C (245) | 75 °C | 15–40 %, overhangs 80 % | 11 mm³/s |
| PETG Clear - tesla-xmas | Elegoo PETG Translucent @ECC | 255 °C (250) | 75 °C | 0–20 %, overhangs 60 % | 6 mm³/s |

- White is a bit hotter and has less fan than the stock preset: the antler stands on its plug, so its layers
  run across the plug and layer bonding is what holds it in the wind.
- Clear is hotter and slower with almost no fan, so the lines fuse with fewer air gaps. An 8 mm solid PETG part
  still comes out frosted, not glass-clear; the VHB under it is clear, so it reads as "glass-coloured" on the car.
- Flow ratio and pressure advance are the parent's. Run the slicer's flow and pressure-advance calibration for
  your spool. For the clear base, +3–5 % flow over the calibrated value makes it clearer.
- Textured PEI: as is. Smooth PEI: glue stick as a release layer, PETG can tear the surface off.

## Process

| Part | Preset | Parent | Layer | Walls | Infill | Speed (outer / inner) | Supports | Brim |
|---|---|---|---|---|---|---|---|---|
| `antler_R/L` | Antler | 0.20mm Standard | 0.20 | 8 | 25 % gyroid | 80 / 120, max 11 mm³/s | tree, also on the part, 40°, gap 0.25 | 10 mm |
| `base_R/L` | Base (clear) | 0.20mm Standard | 0.20 | 3 | 100 % monotonic | 40 / 50 | normal snug, build plate only, 30°, 3 dense interface layers | — |
| `letters_*` | Letters | 0.16mm Optimal | 0.16 | 3 | 100 % | 80 / stock | none | — (ironing on top) |
| `pin` | Pin | 0.12mm Fine | 0.12 | 4 | 100 % | 60 / 80 | none | 3 mm |
| `nose` | Nose | 0.16mm Optimal | 0.16 | 3 | 15 % gyroid | stock | none | — |
| `template_*` | Templates | 0.20mm Standard | 0.20 | 2 | 100 % | stock | none | — |

Parents are the "… @Elegoo CC 0.4 nozzle" system presets. All presets: Arachne walls, seam at the back,
prime tower off. Letters and pin have elephant-foot compensation (0.15 / 0.1 mm) so edges and the pin fit stay true.

Notes:

- **Antler.** The STL already stands in its print pose: on the end of the bayonet plug, leaning 7°,
  249 × 249 × 249 mm. This needs the least support of ~6000 poses tried (about 190 cm³ against 340 cm³ for the
  old diagonal pose) and keeps the plug almost upright. 1.5 mm is cut off the low side of the plug end so it
  stands on a flat foot of ~220 mm²; the cut stays >1 mm clear of the lugs and the pin hole. Keep the brim,
  and do not let the slicer re-orient or "lay flat" the part.
  8 walls instead of 100 % infill: every branch thinner than ~7 mm comes out solid anyway, and the Ø20 plug keeps
  about 85 % of the bending strength of a solid one (still 2–3× the worst gust estimate); about 30 g less per antler.
  The support gap is 0.25 mm because PETG welds to PETG supports at 0.2.
- **Base.** The underside is concave (it follows the windscreen, up to 0.8 mm deep, see `../stl/base_underside.png`),
  the rim sits on the bed and the support only fills the shallow middle.
- **Letters.** Flat side down, the ironed top is the visible face. Each letter is a separate body in one file;
  it loads as one object, that is fine.
- **Pin.** Flat side down, three on one plate. After printing, check it slides through the base and plug
  holes; if tight, run a 4.5 mm drill through the holes.

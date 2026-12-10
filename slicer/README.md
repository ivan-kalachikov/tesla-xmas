# Slicer presets

User presets for **OrcaSlicer** (2.3+; ElegooSlicer, an Orca fork, should load them too) and the **Elegoo Centauri Carbon, 0.4 nozzle**.
Each one only overrides its parent system preset, so it picks up the printer's own speeds, cooling and limits.
They are written by `make_presets.py` and were not tested in a slicer here: after importing, check that each
one shows its parent and that the values below are there.

Import: *File → Import → Import Configs…*, select all the `.json` files in `process/` and `filament/`.
They show up under *User presets* as "… - tesla-xmas".
The option names and values were checked against OrcaSlicer's source (`PrintConfig.cpp`). If a preset does not
show up after import, your slicer has no system preset with the parent's name (it skips such presets silently):
select the parent preset by hand and set the values from the tables below.

## Filament

White parts (antlers, letters, optionally the nose) are **Elegoo PLA 1.75**; the clear bases and the locking pins
are **PETG**.

| Preset | Parent | Nozzle (1st layer) | Bed | Fan | Max flow |
|---|---|---|---|---|---|
| PLA White - tesla-xmas | Elegoo PLA @ECC | 220 °C (225) | 60 °C | off on layer 1, then 60–100 %, overhangs and support interface 100 % | stock |
| PETG Clear - tesla-xmas | Elegoo PETG Translucent @ECC | 255 °C (first layer too) | 75 °C | 0–20 %, overhangs 60 %, support interface 100 %, off on layer 1 only | 15 mm³/s |

- **PLA White** is the stock Elegoo profile, about 10 °C hotter for better layer bonding: the antler stands on its
  plug, so its layers run across the plug. If your spool is PLA+ or Rapid PLA+, change the parent to
  "Elegoo PLA+ @ECC" / "Elegoo Rapid PLA+ @ECC" and keep the rest.
- **Print PLA with the top lid off / door ajar.** In a closed Centauri Carbon a long print warms the chamber,
  PLA softens and the extruder can jam (heat creep). PETG prints with it closed.
- **PETG Clear** is hotter with almost no fan, so the lines fuse with fewer air gaps. An 8 mm solid
  part still comes out frosted, not glass-clear; on clear VHB it reads as glass-coloured on the car.
  Dry PETG before printing (65 °C, 4–6 h): wet PETG strings, bubbles and turns cloudy.
- Flow ratio and pressure advance are the parent's. Run the slicer's flow and pressure-advance calibration for
  each spool; for the clear base, +3–5 % flow over the calibrated value makes it clearer.
- Textured PEI: as is. Smooth PEI with PETG: glue stick as a release layer, PETG can tear the surface off.

**PLA and heat.** PLA starts to soften at ~55 °C. In December in Portugal a white antler in the wind stays far
below that; letters on the dark boot lid get warmer in direct sun but still well under it in winter. Take the
decor off before spring: a dark car in summer sun goes past 60 °C.

**First layer.** If the first-layer infill lines lie side by side with gaps (round lines, a grid when you peel
it off) while the walls look fine, the infill is under-extruded: the presets already slow the first layer to
30/40 mm/s. If it still happens, the nozzle is too high: lower the Z offset on the printer by 0.02–0.04 mm
during the first layer until the lines merge into a smooth sheet. Then run the slicer's flow-rate calibration
for the spool.

**PETG first layer: the opposite case.** Clear PETG that comes out white, rough and scraped on the first layer
(tufts, white streaks, the line edges pushed up) has the nozzle too *low*: PETG must not be squashed like PLA,
the nozzle drags through it. Raise the Z offset: on the Centauri Carbon it went from 0.025 to 0.035 mm and the
layer turned clear and smooth. Good PETG on the textured plate looks dark and see-through, the lines just touch.
The offset is a printer setting, not a preset: set it back for PLA.

## Process

| Part | Preset | Parent | Layer | Walls | Infill | Speed (outer / inner) | Supports | Brim |
|---|---|---|---|---|---|---|---|---|
| `antler_R/L` (PLA) | Antler | 0.20mm Standard | 0.20 | 8 | 25 % gyroid | 100 / 150 | tree, also on the part, 40°, gap 0.2 | 10 mm |
| `base_R/L` (PETG) | Base (clear) | 0.20mm Standard | 0.20 | 4 | 25 % gyroid sandwich, stump solid (threshold 1500 mm²) | 50 / 150, core 150 (max 15 mm³/s) | normal snug, build plate only, 30°, 3 interface layers (spacing 0.5, fan 100 %) | — |
| `letters_*` (PLA) | Letters | 0.16mm Optimal | 0.16 | 3 | 100 % | 80 / stock | none | — (ironing on top) |
| `pin` (PETG) | Pin | 0.12mm Fine | 0.12 | 4 | 100 % | 60 / 80 | none | 3 mm |
| `nose` | Nose | 0.12mm Fine | 0.12 (adaptive, see below) | 3 | 10 % lightning (almost hollow), top ≥ 1 mm, concentric top | 60 / stock | normal snug, build plate only, 2 interface layers (spacing 0.5, fan 100 %) | — |
| `template_*` | Templates | 0.20mm Standard | 0.20 | 2 | 100 % | stock | none | — |

Parents are the "… @Elegoo CC 0.4 nozzle" system presets. All presets: first layer at 30 mm/s (infill 40 mm/s), Arachne walls, seam at the back,
prime tower off. Letters and pin have elephant-foot compensation (0.15 / 0.1 mm) so edges and the pin fit stay true.

Notes:

- **Antler.** The STL already stands in its print pose: on the end of the bayonet plug, leaning 7°,
  249 × 249 × 249 mm. This needs the least support of ~6000 poses tried (about 190 cm³ against 340 cm³ for the
  old diagonal pose) and keeps the plug almost upright. 1.5 mm is cut off the low side of the plug end so it
  stands on a flat foot of ~220 mm²; the cut stays >1 mm clear of the lugs and the pin hole. Keep the brim,
  and do not let the slicer re-orient or "lay flat" the part.
  The bayonet end is shaped to print without support: lug undersides at 50°, the seat under the burr is a 50°
  cone, the pin hole is a teardrop pointing up. Supports are needed only for the antler itself and the bit of
  the plug end next to the foot.
  8 walls instead of 100 % infill: every branch thinner than ~7 mm comes out solid anyway, and the Ø20 plug keeps
  about 85 % of the bending strength of a solid one; PLA layers bond better than PETG, so the margin against the
  worst gust estimate is at least the 2–3× worked out for PETG.
- **Base.** The underside is concave (it follows the windscreen, up to 0.8 mm deep, see `../stl/base_underside.png`),
  the rim sits on the bed and the support only fills the shallow middle. The support is only 1–3 layers thin; it comes
  off because of the 0.2 mm gap above it, interface lines 0.5 mm apart (half the contact) and the fan at 100 % on
  the interface, so the part lands on already cold plastic. Let the plate cool fully, peel the base off: the thin support
  sheet either stays on the plate or peels off the base from one end with a thin spatula. Sand the crumbs with 240. Only the visible faces are slow.
  The drop is a sandwich: 4 walls (1.8 mm) and 6 layers (1.2 mm) top and bottom around a 25 % gyroid core
  (two bases ~5 h). The
  stump (pedestal) with the bayonet prints solid: *Minimum sparse infill threshold* = 1500 mm² turns every infill
  region smaller than that into solid infill, and above the drop the stump's region is under ~1300 mm², the
  drop's at least 6000 mm². Check in the preview: from ~9 mm up the stump has no gyroid. For an even stiffer root
  add a modifier: right-click the base, *Add modifier → Cylinder*, Ø56 × 12 mm, centred on the stump, sitting on
  the bed, with *Sparse infill density* 100 %. Inside the pedestal nothing needs support: the groove ceilings are
  45° cones and the pin hole is a teardrop.
- **Letters.** Flat side down, the ironed top is the visible face. Each letter is a separate body in one file;
  it loads as one object, that is fine.
- **Nose.** The underside is a shallow dish (0.58 mm at the left/right edge) that follows the bumper. Base down it
  rests on its left and right edge; the slicer puts a thin support sheet under the middle. To take it off: let the
  plate cool, peel the nose off, lift the sheet from one end with a thin spatula, sand crumbs with 240. Print it in
  PLA if you can: PLA support peels off PLA much more easily than PETG off PETG. On the car the two spots that
  touched the bed go left and right.
  A dome steps most near its top, where the surface is almost flat. For a smooth top use variable
  layer height on the object: select the nose, *Variable layer height* (toolbar or right-click), *Adaptive*
  with quality ~0.7–0.8, then *Smooth*. The sides print thicker, the top goes down to ~0.08 mm. It is stored in
  the project, not in the preset. If the nose is painted: sand 240 → 400, filler primer, then colour and clear
  coat, and the steps disappear completely.
- **Pin.** Clear PETG, not PLA: the split snap end has to flex, PLA can crack there. Flat side down, three on one plate.
  Squeeze the two barbs together and push the pin in from the rear; they spring open in front of the pedestal. After printing, check it slides through the base and plug
  holes; if tight, run a 4.5 mm drill through the holes.

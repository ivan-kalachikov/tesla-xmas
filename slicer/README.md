# Slicer presets

User presets for **ElegooSlicer** (also loads in OrcaSlicer 2.3+) and the **Elegoo Centauri Carbon, 0.4 nozzle**.
Each one only overrides its parent system preset, so it picks up the printer's own speeds, cooling and limits.
They are written by `make_presets.py` and were not tested in a slicer here: after importing, check that each
one shows its parent and that the values below are there.

Import: *File → Import → Import Configs…*, select all the `.json` files in `process/` and `filament/`.
They show up under *User presets* as "… - tesla-xmas".

## Filament

Dry PETG before printing (65 °C, 4–6 h): wet PETG strings and turns cloudy.

| Preset | Parent | Nozzle | Bed | Fan | Max flow | Flow ratio |
|---|---|---|---|---|---|---|
| PETG White - tesla-xmas | Elegoo PETG @ECC | 245 °C | 75 °C | 20–50 %, overhangs 90 % | 11 mm³/s | 0.96 |
| PETG Clear - tesla-xmas | Elegoo PETG Translucent @ECC | 250 °C | 75 °C | 10–30 %, overhangs 60 % | 6 mm³/s | 1.00 |

The clear preset is hotter and slower with less fan, so the lines fuse with fewer air gaps and the part stays
see-through. First layer fan off for 3 layers on both. Smooth PEI or textured PEI both work; on smooth PEI use
glue stick as a release layer, PETG can bond too well to it.

## Process

| Part | Preset | Parent | Layer | Walls | Infill | Supports | Brim |
|---|---|---|---|---|---|---|---|
| `antler_R/L` | Antler | 0.20mm Standard @Elegoo CC 0.4 nozzle | 0.20 | 8 | 25 % gyroid | tree, everywhere, 40° | 10 mm |
| `base_R/L` | Base (clear) | 0.20mm Standard @Elegoo CC 0.4 nozzle | 0.20 | 3 | 100 % monotonic | normal snug, build plate only, 30°, 3 dense interface layers | — |
| `letters_*` | Letters | 0.16mm Optimal @Elegoo CC 0.4 nozzle | 0.16 | 3 | 100 % | none | — (ironing on top) |
| `pin` | Pin | 0.12mm Fine @Elegoo CC 0.4 nozzle | 0.12 | 4 | 100 % | none | 3 mm |
| `nose` | Nose | 0.20mm Standard @Elegoo CC 0.4 nozzle | 0.20 | 3 | 15 % gyroid | none | — |
| `template_*` | Templates | 0.20mm Standard @Elegoo CC 0.4 nozzle | 0.20 | 2 | 100 % | none | — |

All presets: Arachne walls, seam at the back, prime tower off.

Notes:

- **Antler.** The STL already stands in its print pose: on the end of the bayonet plug, leaning 7°, 249 × 249 × 250 mm.
  This needs the least support of ~6000 poses tried (about 190 cm³ against 340 cm³ for the old diagonal pose)
  and keeps the plug almost upright. The plug end touches the bed only on one edge, so the brim and the support
  under the rest of the end face hold it: do not turn the brim off. Do not let the slicer re-orient the part.
  8 walls instead of 100 % infill: every branch thinner than ~7 mm comes out solid anyway, and the Ø20 plug keeps
  about 85 % of the bending strength of a solid one (still 2–3× the worst gust estimate); about 30 g less per antler.
- **Base.** The underside is concave (it follows the windscreen, up to 0.8 mm deep), the rim sits on the bed and
  the support only fills the shallow middle. Snug supports with a dense interface leave a smooth underside.
- **Letters.** Flat side down. Each letter is a separate body in one file; it loads as one object, that is fine.
- **Pin.** Flat side down, three of them on one plate.

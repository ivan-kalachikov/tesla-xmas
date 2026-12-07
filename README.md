# Rudolph antlers for a Tesla Model 3

Christmas decor for a Model 3 (2023, pre-Highland). Everything is printed: white parts in PLA, clear parts and the locking pin in PETG:

- **Antlers**: red deer antlers on clear "drop" bases in the top corners of the windscreen.
  Each antler goes into its pedestal like a bayonet, turns 30° and is locked with a printed pin.
- **Red nose**: Ø90 mm ball (64 % of it, 58 mm out) on the front bumper, just below its upper crease.
- **Feliz NA[T]AL** on the boot lid: the T badge becomes the T in NATAL. Two templates help place the letters.

Page with renders, assembly and wind estimate: `viz/index.html`.

| Folder | Contents |
|---|---|
| `stl/` | ready-to-print STLs and print settings (`stl/README.md`) |
| `slicer/` | ElegooSlicer / OrcaSlicer process and filament presets for the Centauri Carbon (`slicer/README.md`) |
| `stlgen/` | generator for all STLs: `python3 stlgen/deer_set.py` (needs numpy, trimesh, manifold3d, shapely, fonttools) |
| `viz/` | page, renders and render script: `node viz/render_shots.js <folder with three.min.js, GLTFLoader.js, model.glb> <out> backc hero2 …` |
| `fonts/` | lettering fonts (SIL OFL) |

The only non-printed item is tape: 3M VHB 4910 (clear, 1 mm) under the antler bases, VHB 5952 under the nose and letters.

Credits: antlers are "Antlers" by Gjuroo, CC BY 4.0
(https://sketchfab.com/3d-models/antlers-1c0583cade2a4ccdaf45a17f80503bac), rotated and cut, with a burr,
bayonet plug and pin hole added. The car in the renders is "Tesla 2018 Model 3" by Ameer Studio, CC BY 4.0
(not included). Fonts Berkshire Swash and Mountains of Christmas: SIL Open Font License.

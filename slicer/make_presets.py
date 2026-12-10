"""Write OrcaSlicer user presets for the tesla-xmas parts.

python3 make_presets.py  ->  process/*.json, filament/*.json
Each preset only overrides its parent system preset (for the Elegoo Centauri Carbon, 0.4 nozzle).
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
PRINTER = "Elegoo Centauri Carbon 0.4 nozzle"
VERSION = "1.0.0.0"   # user presets must carry a parseable version
TAG = " - tesla-xmas"

# First layer slow: at stock speed the first-layer infill lines came out round and unfused (under-extrusion).
common = {"enable_prime_tower": "0", "wall_generator": "arachne", "seam_position": "back",
          "initial_layer_speed": "30", "initial_layer_infill_speed": "40"}

PROCESS = {
    # Antler (white PLA): stands on a flat foot cut on the end of its plug, 250 mm tall. The layers run across
    # the plug, so layer bonding is what holds it on the car: moderate wall speed, filament a bit hotter.
    # 8 walls (3.6 mm): every branch thinner than ~7 mm is solid anyway, the dia 20 plug keeps ~85 % of the
    # bending strength of a solid one; only ~27 % of the volume is left for the gyroid core.
    "Antler": ("0.20mm Standard @Elegoo CC 0.4 nozzle", {
        "layer_height": "0.2", "wall_loops": "8", "top_shell_layers": "6", "bottom_shell_layers": "6",
        "sparse_infill_density": "25%", "sparse_infill_pattern": "gyroid",
        "enable_support": "1", "support_type": "tree(auto)", "support_style": "default",
        "support_on_build_plate_only": "0", "support_threshold_angle": "40",
        "support_top_z_distance": "0.2", "support_bottom_z_distance": "0.2", "support_object_xy_distance": "0.4",
        "support_interface_top_layers": "2", "support_interface_bottom_layers": "0",
        "brim_type": "outer_only", "brim_width": "10", "brim_object_gap": "0",
        "outer_wall_speed": "100", "inner_wall_speed": "150",
    }),
    # Base: sandwich. 4 walls (1.8 mm) and 6 top/bottom layers (1.2 mm) around a 25 % gyroid core in the drop.
    # Pedestal ("stump") solid: the minimum sparse infill threshold turns every infill region under 1500 mm2 into
    # solid infill. Above the drop (z > 9 mm) the pedestal's infill region is < ~1300 mm2, the drop's >= 6000 mm2,
    # so the whole stump and the bayonet around it print solid, the drop as a sandwich.
    # Visible faces (outer wall, top) slow for looks, the core at normal speed.
    # Supports only under the concave underside (<= 0.8 mm high): interface lines 0.5 mm apart, cooled at 100 % (PETG
    # preset), so the thin support sheet peels off; the face is under the tape, a slightly rough finish does not matter.
    "Base (clear)": ("0.20mm Standard @Elegoo CC 0.4 nozzle", {
        "layer_height": "0.2", "wall_loops": "4", "top_shell_layers": "6", "bottom_shell_layers": "6",
        "sparse_infill_density": "25%", "sparse_infill_pattern": "gyroid", "minimum_sparse_infill_area": "1500",
        "internal_solid_infill_pattern": "monotonic",
        "top_surface_pattern": "monotonic", "bottom_surface_pattern": "monotonic",
        "enable_support": "1", "support_type": "normal(auto)", "support_style": "snug",
        "support_on_build_plate_only": "1", "support_threshold_angle": "30",
        "support_top_z_distance": "0.2", "support_interface_top_layers": "3", "support_interface_spacing": "0.5",
        "brim_type": "no_brim",
        "outer_wall_speed": "50", "inner_wall_speed": "150", "internal_solid_infill_speed": "150",
        "sparse_infill_speed": "150", "top_surface_speed": "50",
    }),
    "Letters": ("0.16mm Optimal @Elegoo CC 0.4 nozzle", {
        "layer_height": "0.16", "wall_loops": "3", "top_shell_layers": "5", "bottom_shell_layers": "4",
        "sparse_infill_density": "100%", "internal_solid_infill_pattern": "monotonic", "top_surface_pattern": "monotonicline",
        "enable_support": "0", "brim_type": "no_brim", "ironing_type": "top",
        "elefant_foot_compensation": "0.15", "outer_wall_speed": "80",
    }),
    # Pin: lies on its flat, so the layers run along it and the snap arms bend without splitting.
    "Pin": ("0.12mm Fine @Elegoo CC 0.4 nozzle", {
        "layer_height": "0.12", "wall_loops": "4", "sparse_infill_density": "100%", "internal_solid_infill_pattern": "monotonic",
        "enable_support": "0", "brim_type": "outer_only", "brim_width": "3", "brim_object_gap": "0.1",
        "elefant_foot_compensation": "0.1", "outer_wall_speed": "60", "inner_wall_speed": "80",
    }),
    # Nose: thin layers and concentric top skins so the terraces near the top of the dome stay small and round.
    # For the smoothest top also use the slicer's variable layer height (adaptive) on the object, see README.
    "Nose": ("0.12mm Fine @Elegoo CC 0.4 nozzle", {
        # Decorative, almost hollow: 3 walls, lightning infill (grows only where the dome's top needs holding up),
        # the top at least 1 mm even where adaptive layers get thin, a 0.7 mm floor for the tape.
        "layer_height": "0.12", "wall_loops": "3", "top_shell_layers": "8", "top_shell_thickness": "1.0",
        "bottom_shell_layers": "6", "sparse_infill_density": "10%",
        "sparse_infill_pattern": "lightning", "top_surface_pattern": "concentric",
        # The underside is a 0.58 mm dish (it follows the bumper): support from the build plate only, a thin sheet.
        # It peels off because of the 0.2 mm gap, interface lines 0.5 mm apart and the interface fan at 100 %
        # (filament presets); the face goes under the tape, rough is fine.
        "enable_support": "1", "support_type": "normal(auto)", "support_style": "snug",
        "support_on_build_plate_only": "1", "support_threshold_angle": "30",
        "support_top_z_distance": "0.2", "support_interface_top_layers": "2", "support_interface_spacing": "0.5",
        "brim_type": "no_brim", "outer_wall_speed": "60",
    }),
    "Templates": ("0.20mm Standard @Elegoo CC 0.4 nozzle", {
        "layer_height": "0.2", "wall_loops": "2", "sparse_infill_density": "100%", "internal_solid_infill_pattern": "monotonic",
        "enable_support": "0", "brim_type": "no_brim",
    }),
}

# Flow ratio and pressure advance are left to the parent presets: calibrate them for your spool.
FILAMENT = {
    # Elegoo PLA 1.75 (white): stock Elegoo profile, a little hotter for layer bonding (the antler's layers
    # run across its plug). Print PLA with the lid open / door ajar on the Centauri Carbon: a closed chamber
    # over a long print softens PLA and causes heat creep.
    "PLA White": ("Elegoo PLA @ECC", {
        "nozzle_temperature": ["220"], "nozzle_temperature_initial_layer": ["225"],
        "hot_plate_temp": ["60"], "hot_plate_temp_initial_layer": ["60"],
        "textured_plate_temp": ["60"], "textured_plate_temp_initial_layer": ["60"],
        # off on layer 1, then 60 % on long layers up to 100 % on short ones and overhangs: thin tines need it,
        # 60 % on the big layers keeps the plug's layer bond. Support interface (the nose's dish) at 100 %:
        # it bonds weakly to the part and peels off; the interface fan is ignored while the fan is held off.
        "close_fan_the_first_x_layers": ["1"], "support_material_interface_fan_speed": ["100"],
        "fan_min_speed": ["60"], "fan_max_speed": ["100"],
        "overhang_fan_speed": ["100"],
    }),
    # clear: hotter, little fan -> lines fuse with fewer air gaps, more see-through
    "PETG Clear": ("Elegoo PETG Translucent @ECC", {
        "nozzle_temperature": ["255"], "nozzle_temperature_initial_layer": ["255"],
        "hot_plate_temp": ["75"], "hot_plate_temp_initial_layer": ["75"],
        "textured_plate_temp": ["75"], "textured_plate_temp_initial_layer": ["75"],
        "fan_min_speed": ["0"], "fan_max_speed": ["20"], "overhang_fan_speed": ["60"],
        # Fan off only on layer 1: the base's supports sit in layers 1-4, and the interface fan below is ignored
        # while the fan is held off. Blowing 100 % on the support interface makes it bond weakly to the part.
        "close_fan_the_first_x_layers": ["1"], "support_material_interface_fan_speed": ["100"],
        "slow_down_layer_time": ["6"],
        "filament_max_volumetric_speed": ["15"],
    }),
}


def write(kind, name, parent, over):
    full = name + TAG
    d = {"type": kind, "name": full, "inherits": parent, "from": "User", "instantiation": "true",
         "version": VERSION, "compatible_printers": [PRINTER]}
    if kind == "process":
        d["print_settings_id"] = full
        d.update(common)
    else:
        d["filament_settings_id"] = [full]
    d.update(over)
    os.makedirs(os.path.join(HERE, kind), exist_ok=True)
    path = os.path.join(HERE, kind, full + ".json")
    with open(path, "w") as f:
        json.dump(d, f, indent=4)
        f.write("\n")
    print(path)


for n, (p, o) in PROCESS.items():
    write("process", n, p, o)
for n, (p, o) in FILAMENT.items():
    write("filament", n, p, o)

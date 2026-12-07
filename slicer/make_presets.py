"""Write ElegooSlicer / OrcaSlicer user presets for the tesla-xmas parts.

python3 make_presets.py  ->  process/*.json, filament/*.json
Each preset only overrides its parent system preset (for the Elegoo Centauri Carbon, 0.4 nozzle).
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
PRINTER = "Elegoo Centauri Carbon 0.4 nozzle"
VERSION = "2.3.0.0"
TAG = " - tesla-xmas"

common = {"enable_prime_tower": "0", "wall_generator": "arachne", "seam_position": "back"}

PROCESS = {
    # antler: stands on the end of its plug; organic tree supports, also on the part (under the burr)
    "Antler": ("0.20mm Standard @Elegoo CC 0.4 nozzle", {
        # 8 walls (3.6 mm): every branch thinner than ~7 mm is solid anyway, the plug (dia 20) keeps ~85 % of the
        # bending strength of a solid one; only ~27 % of the volume is left for the 25 % gyroid core
        "layer_height": "0.2", "wall_loops": "8", "top_shell_layers": "6", "bottom_shell_layers": "6",
        "sparse_infill_density": "25%", "sparse_infill_pattern": "gyroid",
        "enable_support": "1", "support_type": "tree(auto)", "support_style": "default",
        "support_on_build_plate_only": "0", "support_threshold_angle": "40",
        "support_top_z_distance": "0.2", "support_bottom_z_distance": "0.2", "support_object_xy_distance": "0.4",
        "support_interface_top_layers": "2", "support_interface_bottom_layers": "0",
        "brim_type": "outer_only", "brim_width": "10", "brim_object_gap": "0",
        "outer_wall_speed": "120", "inner_wall_speed": "150", "sparse_infill_speed": "180",
    }),
    # base: solid clear PETG; supports only under the concave underside, dense interface so it stays smooth
    "Base (clear)": ("0.20mm Standard @Elegoo CC 0.4 nozzle", {
        "layer_height": "0.2", "wall_loops": "3", "top_shell_layers": "5", "bottom_shell_layers": "5",
        "sparse_infill_density": "100%", "sparse_infill_pattern": "zig-zag",
        "top_surface_pattern": "monotonic", "bottom_surface_pattern": "monotonic", "internal_solid_infill_pattern": "monotonic",
        "enable_support": "1", "support_type": "normal(auto)", "support_style": "snug",
        "support_on_build_plate_only": "1", "support_threshold_angle": "30",
        "support_top_z_distance": "0.2", "support_interface_top_layers": "3", "support_interface_spacing": "0",
        "brim_type": "no_brim",
        "outer_wall_speed": "60", "inner_wall_speed": "80", "internal_solid_infill_speed": "80", "top_surface_speed": "60",
    }),
    "Letters": ("0.16mm Optimal @Elegoo CC 0.4 nozzle", {
        "layer_height": "0.16", "wall_loops": "3", "top_shell_layers": "5", "bottom_shell_layers": "4",
        "sparse_infill_density": "100%", "sparse_infill_pattern": "zig-zag", "top_surface_pattern": "monotonicline",
        "enable_support": "0", "brim_type": "no_brim", "ironing_type": "top",
        "outer_wall_speed": "80",
    }),
    "Pin": ("0.12mm Fine @Elegoo CC 0.4 nozzle", {
        "layer_height": "0.12", "wall_loops": "4", "sparse_infill_density": "100%", "sparse_infill_pattern": "zig-zag",
        "enable_support": "0", "brim_type": "outer_only", "brim_width": "3", "brim_object_gap": "0.1",
        "outer_wall_speed": "60", "inner_wall_speed": "80",
    }),
    "Nose": ("0.20mm Standard @Elegoo CC 0.4 nozzle", {
        "layer_height": "0.2", "wall_loops": "3", "top_shell_layers": "6", "sparse_infill_density": "15%",
        "sparse_infill_pattern": "gyroid", "enable_support": "0", "brim_type": "no_brim",
    }),
    "Templates": ("0.20mm Standard @Elegoo CC 0.4 nozzle", {
        "layer_height": "0.2", "wall_loops": "2", "sparse_infill_density": "100%", "sparse_infill_pattern": "zig-zag",
        "enable_support": "0", "brim_type": "no_brim",
    }),
}

FILAMENT = {
    "PETG White": ("Elegoo PETG @ECC", {
        "nozzle_temperature": ["245"], "nozzle_temperature_initial_layer": ["245"],
        "hot_plate_temp": ["75"], "hot_plate_temp_initial_layer": ["75"],
        "textured_plate_temp": ["75"], "textured_plate_temp_initial_layer": ["75"],
        "fan_min_speed": ["20"], "fan_max_speed": ["50"], "overhang_fan_speed": ["90"],
        "close_fan_the_first_x_layers": ["3"], "slow_down_layer_time": ["8"],
        "filament_flow_ratio": ["0.96"], "filament_max_volumetric_speed": ["11"],
    }),
    # clear: hotter, slower, little fan, slightly more flow -> fewer air gaps, more see-through
    "PETG Clear": ("Elegoo PETG Translucent @ECC", {
        "nozzle_temperature": ["250"], "nozzle_temperature_initial_layer": ["250"],
        "hot_plate_temp": ["75"], "hot_plate_temp_initial_layer": ["75"],
        "textured_plate_temp": ["75"], "textured_plate_temp_initial_layer": ["75"],
        "fan_min_speed": ["10"], "fan_max_speed": ["30"], "overhang_fan_speed": ["60"],
        "close_fan_the_first_x_layers": ["3"], "slow_down_layer_time": ["6"],
        "filament_flow_ratio": ["1.0"], "filament_max_volumetric_speed": ["6"],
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

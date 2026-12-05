// Мини-рожки на зеркала (пара) + ушки. Высота ~45 мм — мило, но не «парусят».
// Две детали на каждую сторону: рог (плашмя) + площадка с пазом. Склеить.
// Печать: рога — серый или белый; ушко — белый. Площадка — любой.
// Крепление: VHB на верх корпуса зеркала. Проверьте, что зеркало складывается!
include <common.scad>
$fn = 40;

part     = "all";  // "antler" | "pad" | "ear" | "set" (всё для печати) | "all" (сборка)
thick    = 4.5;
slot_gap = 0.25;
k        = 1.0;    // масштаб рога

module antler2d() {
    // главная ветвь, изогнута назад
    poly_seg([[0, 0], [1, 12], [-2, 24], [-7, 34], [-13, 41]], [3.4, 2.9, 2.4, 2.0, 1.6]);
    // отростки вперёд
    poly_seg([[0.6, 9], [7, 15], [10, 22]], [2.4, 2.0, 1.6]);
    poly_seg([[-1.5, 23], [5, 30], [7, 37]], [2.1, 1.7, 1.4]);
    seg([-6.5, 33], [-3.5, 42], 1.7, 1.3);
    // шип внизу
    translate([-4, -2.6]) square([8, 2.61]);
}

module ear2d() {
    // листовидное ушко
    hull() { circle(r = 3.2); translate([0, 11]) circle(r = 1.2); }
}

module antler() scale([k, k, 1]) linear_extrude(thick) antler2d();
module ear() difference() {
    union() {
        linear_extrude(2.4) ear2d();
        translate([-4, -2.6, 0]) cube([8, 2.61, 2.4]);   // шип
    }
    translate([0, 3, 1.6]) linear_extrude(1) scale(0.55) ear2d();  // «внутренняя часть» ушка
}

module pad() {
    L = 36; W = 18; H = 2.6;   // крупная площадка = запас по скотчу
    difference() {
        hull() {
            for (x = [-L/2 + W/2, L/2 - W/2]) {
                translate([x, 0, 0]) cylinder(d = W, h = H - 0.8);
                translate([x, 0, 0]) cylinder(d = W - 1.6, h = H);
            }
        }
        // паз под рог (по центру) и под ушко (сзади)
        translate([2, 0, 0]) cube([8 + 2*slot_gap, thick + 2*slot_gap, 10], center = true);
        translate([-9, 0, 0]) cube([8 + 2*slot_gap, 2.4 + 2*slot_gap, 10], center = true);
    }
}

if (part == "antler") antler();
else if (part == "ear") ear();
else if (part == "pad") pad();
else if (part == "set") {
    // комплект на ПАРУ зеркал: правый и левый рог (зеркальные), 2 ушка, 2 площадки
    antler();
    translate([28, 0, 0]) mirror([1, 0, 0]) antler();
    translate([54, 6, 0]) ear();
    translate([64, 6, 0]) ear();
    translate([10, -18, 0]) pad();
    translate([52, -18, 0]) pad();
} else {
    pad();
    translate([2, thick/2, 2.6]) rotate([90, 0, 0]) antler();
    translate([-9, 1.2, 2.6]) rotate([90, 0, 0]) ear();
}

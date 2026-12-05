// Ажурные плитки-азулежу. Белый ажур на синем кузове = бело-синий азулежу,
// роль синей глазури играет краска машины. Плитки 2×2 складываются в узор:
// угловые четвертинки соседних плиток собираются в целые круги.
// Где: блок 2×2 или ряд вокруг/под значком «T». Печать плашмя, белый.
include <common.scad>
$fn = 48;

design = 0;     // 0 — снежная роза, 1 — рождественская звезда
size   = 30;    // сторона плитки, мм
thick  = 2.0;
w      = 1.8;   // ширина линий
count  = 1;     // 1 — одна плитка, 4 — набор 2×2 (раздельные, на печать)

module ring(r) difference() { circle(r + w/2); circle(r - w/2); }

module tile2d(d) {
    a = size / 2;
    intersection() {
        square(size, center = true);
        union() {
            // рамка
            difference() { square(size, center = true); square(size - 2*w, center = true); }
            // угловые четвертинки кругов (собираются в круги на стыке плиток)
            for (x = [-a, a], y = [-a, a]) translate([x, y]) { ring(a * 0.42); ring(a * 0.22); }
            // середины сторон — полукруглые «капельки»
            for (r = [0 : 90 : 270]) rotate(r) translate([a, 0]) ring(a * 0.16);
            if (d == 0) {
                // снежная роза: кольцо + 8 лепестков + лучи к углам
                ring(a * 0.3);
                for (r = [0 : 45 : 315]) rotate(r) {
                    hull() { translate([a * 0.3, 0]) circle(w/2); translate([a * 0.52, 0]) circle(w * 0.9); }
                }
                for (r = [45 : 90 : 315]) rotate(r) seg([a * 0.3, 0], [a * 0.98, 0], w/2, w/2);
                for (r = [0 : 90 : 270]) rotate(r) seg([a * 0.62, 0], [a * 0.84, 0], w/2, w/2);
                circle(a * 0.12);
                for (r = [22.5 : 90 : 337.5]) rotate(r) seg([0, 0], [a * 0.3, 0], w/2 * 0.8, w/2 * 0.8);  // связь центра с кольцом
            } else {
                // 8-конечная звезда
                for (r = [0, 45]) rotate(r) difference() {
                    square(a * 0.95, center = true);
                    square(a * 0.95 - 2*w, center = true);
                }
                circle(a * 0.14);
                for (r = [0 : 45 : 315]) rotate(r) seg([a * 0.14, 0], [a * 0.5, 0], w/2 * 0.9, w/2 * 0.9);
                for (r = [45 : 90 : 315]) rotate(r) seg([a * 0.67, 0], [a * 0.98, 0], w/2, w/2);
            }
        }
    }
}

module tile(d) soft_extrude(thick, 0.4) tile2d(d);

if (count == 1) tile(design);
else for (i = [0 : 3]) translate([(i % 2) * (size + 4), floor(i / 2) * (size + 4), 0]) rotate(90 * i) tile(design);

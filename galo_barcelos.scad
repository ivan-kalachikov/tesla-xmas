// Galo de Barcelos в колпаке Пай Натал — плоская эмблема (не парусит на трассе).
// Петух: белый, с прорезями-сердечками (сквозь них виден синий кузов).
// Колпак: серый, отдельная деталь, клеится сверху на голову по контуру.
// Печать плашмя, без поддержек. Крепление: VHB по всей площади.
include <common.scad>
$fn = 48;

part  = "all";   // "galo" | "hat" | "all"
k     = 1.0;     // 1.0 = ~62×64 мм
thick = 2.4;
hat_t = 1.2;

module heart(sz) {
    r = sz / 4;
    rotate(45) union() { square(2*r, center = true); translate([0, r]) circle(r); translate([r, 0]) circle(r); }
}

// перо: дуга от крупа вверх и назад, сужается к концу
module tail_feather(R, sweep, w0) {
    c = [22 - R, 29];
    n = 12;
    pts = [for (i = [0 : n]) c + R * [cos(sweep * i / n), sin(sweep * i / n) * 1.25]];
    rs  = [for (i = [0 : n]) w0 / 2 * (1 - 0.45 * i / n)];
    poly_seg(pts, rs);
}

module galo2d() difference() {
    union() {
        // тело
        hull() { translate([30, 22]) circle(12.5); translate([40, 28]) circle(8.5); translate([24, 26]) circle(9); }
        // шея и голова
        seg([41, 30], [46, 43], 7.5, 5);
        translate([47.5, 46]) circle(5.2);
        // гребешок (будет под колпаком, но пусть торчит спереди)
        translate([50.5, 51]) circle(2.4);
        // клюв
        polygon([[51, 48], [58, 46], [51.5, 44]]);
        // бородка
        hull() { translate([50.5, 41.5]) circle(2.3); translate([50, 39]) circle(1.6); }
        // хвост — «фонтан» из изогнутых перьев
        for (f = [[9, 150, 4.4], [13.5, 160, 4.2], [18, 168, 4.0]]) tail_feather(f[0], f[1], f[2]);
        // ноги и лапки
        seg([29, 11], [27, 3.5], 1.9, 1.6);
        seg([35, 12], [36, 3.5], 1.9, 1.6);
        seg([22, 2], [31, 2], 1.6, 1.6);
        seg([32, 2], [41, 2], 1.6, 1.6);
    }
    // сердечки и точки — прорези
    translate([30, 20.5]) heart(9);
    translate([40.5, 28.5]) heart(5);
    translate([22, 23]) heart(4.5);
    for (p = [[25, 15.5], [35.5, 15], [43.5, 22], [19, 30.5]]) translate(p) circle(1.2);
    // крыло — изогнутый прорез
    for (t = [0 : 8 : 64]) hull() { translate([28 + 13 * cos(200 + t * 2), 30 + 9 * sin(200 + t * 2) + 0]) circle(0.6);
                                    translate([28 + 13 * cos(208 + t * 2), 30 + 9 * sin(208 + t * 2) + 0]) circle(0.6); }
    translate([48.8, 47.5]) circle(1.1);    // глаз
}

module hat2d() {
    // колпак ложится на макушку, кончик свисает назад с помпоном
    hull() { translate([41.5, 49.5]) circle(1.6); translate([52, 51.5]) circle(1.6); translate([44, 60]) circle(1.2); }
    seg([44, 60], [37, 61], 1.2, 1.2);
    translate([36, 60]) circle(2.6);                         // помпон
    seg([40.5, 49], [53.5, 51], 2.0, 2.0);                   // опушка
}

if (part == "galo") scale([k, k, 1]) linear_extrude(thick) galo2d();
else if (part == "hat") scale([k, k, 1]) linear_extrude(hat_t) hat2d();
else {
    color("white") scale([k, k, 1]) linear_extrude(thick) galo2d();
    color("dimgray") translate([0, 0, thick]) scale([k, k, 1]) linear_extrude(hat_t) hat2d();
}

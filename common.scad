// Общие помощники для всех моделей
// Капсула между двумя точками с разными радиусами (2D)
module seg(p1, p2, r1, r2) {
    hull() {
        translate(p1) circle(r = r1);
        translate(p2) circle(r = r2 == undef ? r1 : r2);
    }
}

// Ломаная из капсул: pts = [[x,y],...], rs = [r0, r1, ...]
module poly_seg(pts, rs) {
    for (i = [0 : len(pts) - 2])
        seg(pts[i], pts[i + 1], rs[i], rs[i + 1]);
}

// Скруглённая экструзия: верхняя кромка со скосом (выглядит аккуратнее, низ плоский под скотч)
module soft_extrude(h, chamfer = 0.6) {
    linear_extrude(h - chamfer) children();
    translate([0, 0, h - chamfer])
        linear_extrude(chamfer, scale = 1) offset(delta = -chamfer) children();
}

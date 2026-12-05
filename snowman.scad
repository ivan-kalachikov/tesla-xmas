// Мини-снеговик (~42 мм) на крышку багажника/рядом со значком.
// Тело — белый, шляпа — серый (отдельно, вклеить на шпильку). Нос — прозрачный или серый.
// Глаза и пуговицы — углубления: залить чёрным маркером/краской или оставить так.
// Печать тела: стоя, без поддержек (низ плоский). Шляпа: полями вниз.
$fn = 64;

part = "all";   // "body" | "hat" | "nose" | "set" | "all"

r1 = 10.5; r2 = 8; r3 = 6.2;
z1 = r1 - 3.2;            // срез низа -> плоская площадка Ø ~ 15 мм под скотч
z2 = z1 + r1 + r2 - 3.5;
z3 = z2 + r2 + r3 - 3;
top = z3 + r3;

// сугроб-основание Ø30: в 6+ раз крепче на опрокидывание, чем «пятка» Ø15
module snow_mound() {
    hull() { cylinder(d = 30, h = 0.8); cylinder(d = 16, h = 3.5); }
    for (a = [20 : 72 : 380]) rotate(a) translate([10, 0, 0]) scale([1, 1, 0.45]) sphere(4.5);
}

module body() difference() {
    union() {
        translate([0, 0, z1]) sphere(r1);
        translate([0, 0, z2]) sphere(r2);
        translate([0, 0, z3]) sphere(r3);
        snow_mound();
    }
    translate([0, 0, -50]) cube(100, center = true);                 // плоский низ
    // глаза
    for (s = [-1, 1]) translate([s * 2.3, -r3 + 0.4, z3 + 1.4]) rotate([90, 0, 0]) cylinder(d = 1.6, h = 3, center = true);
    // пуговицы
    for (zz = [z2 + 3, z2 - 1, z1 + 4]) translate([0, -(zz > z2 - 2 ? r2 : r1) * 0.97, zz]) rotate([90, 0, 0]) cylinder(d = 2, h = 3, center = true);
    // отверстие под нос
    translate([0, -r3 + 1, z3 - 0.5]) rotate([90, 0, 0]) cylinder(d = 2.2, h = 6, center = true);
}

// Шляпа: снизу сферическая выемка точно по голове — садится и клеится. Печать полями вниз.
hat_sink = r3 - sqrt(r3*r3 - 4.5*4.5);       // глубина выемки (~1.9 мм)
module hat() difference() {
    union() {
        cylinder(d = 13, h = 1.2);                          // поля
        cylinder(d = 9, h = 8);                             // тулья
        translate([0, 0, 1.2]) cylinder(d = 9.6, h = 1.6);  // лента
    }
    translate([0, 0, hat_sink - r3]) sphere(r3);            // выемка под голову
}
module hat_print() hat();

module nose() {
    cylinder(d = 2.0, h = 3);                    // хвостик в отверстие
    translate([0, 0, 3]) cylinder(d1 = 2.8, d2 = 0.6, h = 6);
}

if (part == "body") body();
else if (part == "hat") hat_print();
else if (part == "nose") nose();
else if (part == "set") { body(); translate([22, 0, 0]) hat_print(); translate([22, 14, 0]) nose(); }
else {
    color("white") body();
    color("dimgray") translate([0, 0, top - hat_sink]) hat();
    color("lightblue") translate([0, -r3 + 1, z3 - 0.5]) rotate([90, 0, 0]) nose();
}

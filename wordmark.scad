// Буквы «как шильдик» — широкий геометрический шрифт с «разрезами»
// (собственный рисунок, отсылка к стилю: E из трёх полосок, A без перекладины).
// NATAL — 5 букв, как в оригинальном шильдике. Есть и другие надписи.
//
// part = "letters"  — буквы (печать плашмя, белый или серый)
// part = "template" — монтажный трафарет: кладётся на багажник (малярным скотчем),
//                     буквы с VHB вставляются в окна, прижимаются, трафарет снимается вверх.
// part = "all"      — предпросмотр
include <common.scad>
$fn = 40;

text_str = "NATAL";  // NATAL, FELIZ NATAL, BOM NATAL, BOAS FESTAS, ANO NOVO, 2027, HO HO HO
part     = "letters";
H        = 12;       // высота букв, мм
wide     = 1.45;     // ширина буквы относительно высоты
s        = max(2.2, H * 0.215);  // толщина штриха (не тоньше 2.2 — иначе мало площади под скотч)
g        = max(1.0, H * 0.13);   // ширина «разрезов»
thick    = 2.4;      // высота букв над кузовом
track    = 0.55;     // межбуквенный интервал (доля H)
fit      = 0.35;     // зазор окон трафарета
tpl_t    = 1.2;      // толщина трафарета

W = H * wide;

// ---------- примитивы ----------
module rect(x, y, w, h) translate([x, y]) square([w, h]);
// диагональный штрих с горизонтальными торцами
module diag(x0, y0, x1, y1) {
    th = atan2(abs(y1 - y0), abs(x1 - x0));
    sw = s / sin(th);
    polygon([[x0, y0], [x0 + sw, y0], [x1 + sw, y1], [x1, y1]]);
}
// «D»: скруглён справа, открыт слева
module dring(x0, x1, y0, y1) {
    rc = (y1 - y0) / 2;
    difference() {
        hull() { rect(x0, y0, 0.01, y1 - y0); translate([x1 - rc, y0 + rc]) circle(rc); }
        hull() { rect(x0 - 1, y0 + s, 0.01, y1 - y0 - 2*s); translate([x1 - rc, y0 + rc]) circle(rc - s); }
    }
}
// «C»: скруглён слева, открыт справа
module cring(x0, x1, y0, y1) translate([x0 + x1, 0]) mirror([1, 0]) dring(x0, x1, y0, y1);
// «стадион» O
module oring(w) {
    rc = H / 2;
    difference() {
        hull() { translate([rc, rc]) circle(rc); translate([w - rc, rc]) circle(rc); }
        hull() { translate([rc, rc]) circle(rc - s); translate([w - rc, rc]) circle(rc - s); }
    }
}
module chevron(w) {   // Λ
    sw = s / sin(atan2(H, w/2));
    yi = H * (w/2 - sw) / (w/2 - sw/2);
    polygon([[0, 0], [sw, 0], [w/2, yi], [w - sw, 0], [w, 0], [w/2 + sw/2, H], [w/2 - sw/2, H]]);
}

function is_digit(c) = search(c, "0123456789") != [];
function adv(c) = c == " " ? W * 0.55 : c == "I" ? s : is_digit(c) ? W * 0.82 : W;
function xoff(i) = i == 0 ? 0 : xoff(i - 1) + adv(text_str[i - 1]) + H * track;
total = xoff(len(text_str) - 1) + adv(text_str[len(text_str) - 1]);

module glyph(c) {
    w = adv(c);
    offset(r = 0.3) offset(delta = -0.3)   // чуть скруглить углы
    if (c == "A") chevron(w);
    else if (c == "V") translate([0, H]) mirror([0, 1]) chevron(w);
    else if (c == "N") { rect(0, 0, s, H); rect(w - s, 0, s, H); diag(w - 0.3*s - s / sin(atan2(H, w - 1.3*s)), 0, 0.3*s, H); }
    else if (c == "M") { rect(0, 0, s, H); rect(w - s, 0, s, H);
                         diag(w/2 - s/2 * 1.4, H * 0.2, s, H); translate([w, 0]) mirror([1, 0]) diag(w/2 - s/2 * 1.4, H * 0.2, s, H); }
    else if (c == "T") { rect(0, H - s, w, s); rect(w/2 - s/2, 0, s, H - s - g); }
    else if (c == "L") { rect(0, 0, s, H); rect(s + g, 0, w - s - g, s); }
    else if (c == "E") { rect(0, 0, w, s); rect(0, H/2 - s/2, w, s); rect(0, H - s, w, s); }
    else if (c == "F") { rect(0, 0, s, H - s - g); rect(0, H - s, w, s); rect(s + g, H/2 - s/2, w * 0.8 - s - g, s); }
    else if (c == "H") { rect(0, 0, s, H); rect(w - s, 0, s, H); rect(s + g, H/2 - s/2, w - 2*s - 2*g, s); }
    else if (c == "I") rect(0, 0, s, H);
    else if (c == "Z") { rect(0, H - s, w, s); rect(0, 0, w, s);
                         sw = s / sin(atan2(H - 2*s, w - s)); polygon([[w - sw, H - s], [w, H - s], [sw, s], [0, s]]); }
    else if (c == "O") oring(w);
    else if (c == "0") oring(w);
    else if (c == "B") { rect(0, 0, s, H); dring(s + g, w * 0.93, H/2 - s/2, H); dring(s + g, w, 0, H/2 + s/2); }
    else if (c == "S") { cring(0, w, H/2 - s/2, H); dring(0, w, 0, H/2 + s/2); }
    else if (c == "2") { dring(0, w, H/2 - s/2, H); cring(0, w, 0, H/2 + s/2); }
    else if (c == "7") { rect(0, H - s, w, s); sw = s / sin(atan2(H - s, w * 0.6)); polygon([[w - sw, H - s], [w, H - s], [w * 0.4 + sw, 0], [w * 0.4, 0]]); }
    else if (c == " ") {}
    else echo(str("Нет буквы: ", c));
}

module word2d() for (i = [0 : len(text_str) - 1]) translate([xoff(i), 0]) glyph(text_str[i]);

module letters() {
    linear_extrude(thick - 0.6) word2d();
    translate([0, 0, thick - 0.6]) linear_extrude(0.3) offset(delta = -0.2) word2d();
    translate([0, 0, thick - 0.3]) linear_extrude(0.3) offset(delta = -0.4) word2d();
}

module template() {
    m = 8;
    difference() {
        translate([-m, -m]) linear_extrude(tpl_t) offset(r = 3) offset(delta = -3) square([total + 2*m, H + 2*m]);
        translate([0, 0, -1]) linear_extrude(tpl_t + 2) offset(delta = fit) word2d();
        // метки центра (совместить с центром значка «T» / серединой багажника)
        for (y = [-m - 1, H + m - 2]) translate([total/2 - 0.6, y, -1]) cube([1.2, 3, tpl_t + 2]);
        // стрелка «верх»
        translate([total/2, H + m - 3.5, -1]) linear_extrude(tpl_t + 2) polygon([[-3, -3], [3, -3], [0, 0]]);
    }
}

echo(str("Длина надписи «", text_str, "»: ", total, " мм, высота ", H, " мм"));

if (part == "letters") letters();
else if (part == "template") template();
else { color("white") letters(); color("gray", 0.5) translate([0, -H - 30, 0]) template(); }

"""Interferencias entre la carcasa y lo que va adentro (FreeCAD, sin interfaz). Medidas de las piezas internas:
de la placa (KiCad) y de hojas de datos o valores típicos, marcadas como supuestas donde corresponde.
Uso: flatpak run --filesystem=home --command=FreeCADCmd org.freecad.FreeCAD verificar_carcasa.py"""
import os
import FreeCAD as App
import Part
V = App.Vector
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'salida')
tapa = Part.read(os.path.join(D, 'tapa_frontal.step'))
cuerpo = Part.read(os.path.join(D, 'cuerpo_trasero.step'))
teclas = [Part.read(os.path.join(D, f'tecla_{n}.step')) for n in ('MEDIR', 'CAL', 'MENU', 'ENC')]
ky = lambda y: 146 - y


def caja(x0, y0, z0, x1, y1, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cil(r, z0, z1, x, y):
    return Part.makeCylinder(r, z1 - z0, V(x, y, z0))


PIEZAS = {
    'placa': caja(0, 0, 0, 72, 146, 1.6),
    'pantalla: placa del módulo': caja(11, ky(95), 4.14, 61, ky(9), 5.74),
    'pantalla: vidrio y marco (supuesto 3,8 mm)': caja(12, ky(91), 5.74, 60, ky(12), 9.54),
    'USB-C (receptáculo)': caja(63.1, ky(130.3), 1.6, 72.5, ky(119.7), 4.86),
    'microSD con la tarjeta': caja(-5.0, ky(125.9), 1.6, 17.6, ky(110.2), 3.3),
    'LED a 3,5 mm de la placa': cil(2.5, 5.1, 13.8, 36, ky(110)),
    'J4 + ficha (vástago)': caja(28.5, ky(7.7), -12, 43.5, ky(2.2), 0),
    'J2 + ficha (celda, supuesto)': caja(63.1, ky(85.5), -16, 69.9, ky(77), 0),
    'J3 + ficha (NTC)': caja(63.8, ky(93), -12, 69.3, ky(86), 0),
    'portapila 18650 (supuesto 77 × 20,5 × 20,3)': caja(31 - 10.25, ky(48) - 38.5, -23, 31 + 10.25, ky(48) + 38.5, -2.7),
    'pines pasantes bajo la placa (2 mm)': caja(17.7, ky(94.8), -2, 54.3, ky(91.2), 0).fuse(caja(7, ky(105), -2, 65, ky(97), 0)),
    'conector GX12: tuerca y cuerpo interior (supuesto Ø16 × 14)': Part.makeCylinder(8, 14, V(54, 154 - 14, -11.5), V(0, 1, 0)),
    'tuerca de trípode 1/4" (Ø inscrito 11,1 × 5,6)': cil(5.5, -23.5, -17.9, 36, 25),
}
for x in (12, 28, 44, 60):
    PIEZAS[f'pulsador x={x}'] = caja(x - 3, 42, 1.6, x + 3, 48, 5.1).fuse(cil(1.75, 5.1, 11.1, x, ky(101)))
for i, t in enumerate(teclas):
    PIEZAS[f'tecla {i + 1}'] = t
mal = 0
for n, p in PIEZAS.items():
    for cn, c in (('tapa', tapa), ('cuerpo', cuerpo)):
        if n.startswith('tecla') and cn == 'tapa':
            v = p.common(tapa).Volume                        # la tecla pasa por su agujero: solo se mira el choque
        else:
            v = p.common(c).Volume
        d = p.distToShape(c)[0]
        if v > 0.05:
            mal += 1
        if v > 0.01 or d < 0.5:
            print(f'{"CHOCA" if v > 0.05 else "justo"}  {n:45s} con {cn:6s}: {v:7.2f} mm³, luz {d:4.2f} mm')
ints = [k for k in PIEZAS if not k.startswith(('tecla', 'conector', 'tuerca'))]
for i, a in enumerate(ints):                                 # entre piezas internas
    for b in ints[i + 1:]:
        v = PIEZAS[a].common(PIEZAS[b]).Volume
        if v > 0.01 and 'placa' not in (a, b):
            mal += 1
            print(f'CHOCA  {a} con {b}: {v:.2f} mm³')
for i, t in enumerate(teclas):                               # tecla sobre su pulsador
    x = (12, 28, 44, 60)[i]
    print(f'tecla {i + 1}: apoya a {t.BoundBox.ZMin - 11.1:+.2f} mm del pulsador; sobresale {t.BoundBox.ZMax - 14:.1f} mm de la tapa')
print('interferencias:', mal)

"""Carcasa del decibelímetro, borrador 0.1 (FreeCAD 1.0, sin interfaz).

Uso:  flatpak run --filesystem=home --command=FreeCADCmd org.freecad.FreeCAD generar_carcasa.py
      (con la variable SALIDA apuntando a la carpeta de salida; por defecto ./salida junto al script)

Coordenadas: X a la derecha y Y hacia arriba vistas de frente; Z hacia el frente. La placa ocupa X 0..72, Y 0..146
(el borde de la antena es Y = 0) y Z 0..1,6. Las posiciones salen de decibelimetro.kicad_pcb (y de KiCad = 146 − Y).
"""
import os
import FreeCAD as App
import Part
import math

SAL = os.environ.get('SALIDA', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'salida'))
os.makedirs(SAL, exist_ok=True)
V = App.Vector

# ── parámetros (mm) ──
PARED, HOLGURA = 2.0, 2.0                    # pared y luz entre placa y pared
ARRIBA = 8.0                                 # espacio libre sobre el borde superior de la placa (cable del vástago)
X0, X1 = -HOLGURA, 72 + HOLGURA              # interior
Y0, Y1 = -HOLGURA, 146 + ARRIBA
Z_TAPA_INT, Z_TAPA = 12.0, 14.0              # cara interna y externa de la tapa (botones de 9,5 mm sobre la placa)
Z_FONDO_INT, Z_FONDO = -23.0, -25.0          # portapila 18650 de ≈ 20,5 mm, con 2,5 mm libres bajo la placa
R_EXT = 6.0
ky = lambda y: 146 - y                       # y de KiCad → Y

AGUJEROS = [(4, ky(4)), (68, ky(4)), (4, ky(133)), (68, ky(139))]           # H1..H4, M3
VENTANA = (36, ky(47.1), 45.2, 59.6)                                          # área activa 43,2 × 57,6 + 1 mm
BOTONES = {'MEDIR': (12, ky(101)), 'CAL': (28, ky(101)), 'MENU': (44, ky(101)), 'ENC': (60, ky(101))}
SERVICIO = (5, ky(86))
LED = (36, ky(110))
USB = (ky(125), 1.6 + 1.6)                   # Y del centro, Z del centro del receptáculo
MICROSD = ky(118)
GX12 = (54, -11.5)                           # X, Z del conector del vástago (pared superior)
TRIPODE = (36, 25)
PORTAPILA = (31, ky(48), 79.0, 22.5)         # centro X, centro Y, largo, ancho del alojamiento


def caja_r(x0, y0, x1, y1, z0, z1, r):
    """Prisma de esquinas redondeadas."""
    h = z1 - z0
    s = Part.makeBox(x1 - x0 - 2 * r, y1 - y0, h, V(x0 + r, y0, z0))
    s = s.fuse(Part.makeBox(x1 - x0, y1 - y0 - 2 * r, h, V(x0, y0 + r, z0)))
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        s = s.fuse(Part.makeCylinder(r, h, V(cx, cy, z0)))
    return s.removeSplitter()


def cil(r, z0, z1, x, y):
    return Part.makeCylinder(r, z1 - z0, V(x, y, z0))


def ext(z0, z1):
    return caja_r(X0 - PARED, Y0 - PARED, X1 + PARED, Y1 + PARED, z0, z1, R_EXT)


def inte(z0, z1, ins=0.0):
    return caja_r(X0 + ins, Y0 + ins, X1 - ins, Y1 - ins, z0, z1, R_EXT - PARED - ins)


print('ok parámetros')
# ───────────── tapa frontal ─────────────
tapa = ext(0, Z_TAPA).cut(inte(0, Z_TAPA_INT))
for x, y in AGUJEROS:                                                         # columnas con inserto M3 termofijado
    tapa = tapa.fuse(cil(3.5, 1.6, Z_TAPA_INT, x, y)).cut(cil(2.0, 1.6, 1.6 + 6, x, y))
cx, cy, w, h = VENTANA
tapa = tapa.cut(Part.makeBox(w, h, 10, V(cx - w / 2, cy - h / 2, Z_TAPA_INT - 1)))
for x, y in BOTONES.values():
    tapa = tapa.cut(cil(3.1, Z_TAPA_INT - 1, Z_TAPA + 1, x, y))
tapa = tapa.cut(cil(1.25, Z_TAPA_INT - 1, Z_TAPA + 1, *SERVICIO))             # clip para el botón de servicio
tapa = tapa.cut(cil(2.65, Z_TAPA_INT - 1, Z_TAPA + 1, *LED))

print('ok tapa')
# ───────────── cuerpo trasero ─────────────
cuerpo = ext(Z_FONDO, 0).cut(inte(Z_FONDO_INT, 0))
cuerpo = cuerpo.fuse(inte(0, 1.4, 0.25).cut(inte(0, 1.4, 1.25)))               # labio de centrado dentro de la tapa
for x, y in AGUJEROS:                                                         # columnas: la placa apoya en Z = 0
    cuerpo = cuerpo.fuse(cil(3.5, Z_FONDO_INT, 0, x, y))
    cuerpo = cuerpo.cut(cil(1.7, Z_FONDO - 1, 1, x, y)).cut(cil(3.25, Z_FONDO - 1, Z_FONDO + 3, x, y))
x, y = TRIPODE                                                                # tuerca 1/4"-20 (11,1 mm entre caras)
cuerpo = cuerpo.fuse(cil(9, Z_FONDO_INT, Z_FONDO_INT + 8, x, y)).cut(cil(3.3, Z_FONDO - 1, Z_FONDO_INT + 9, x, y))
hexa = None                                                                   # prisma hexagonal: tres bandas cruzadas
for ang in (0, 60, 120):
    banda = Part.makeBox(20, 11.3, 6.4, V(-10, -5.65, Z_FONDO_INT - 0.6))
    banda.rotate(V(0, 0, 0), V(0, 0, 1), ang)
    hexa = banda if hexa is None else hexa.common(banda)
hexa.translate(V(x, y, 0))
cuerpo = cuerpo.cut(hexa)                                                     # tuerca de 5,6 mm; quedan 1,4 mm de piso
px, py, L, A = PORTAPILA                                                      # marco para el portapila
marco = Part.makeBox(A + 3.2, L + 3.2, 6, V(px - A / 2 - 1.6, py - L / 2 - 1.6, Z_FONDO_INT))
marco = marco.cut(Part.makeBox(A, L, 7, V(px - A / 2, py - L / 2, Z_FONDO_INT)))
marco = marco.cut(Part.makeBox(A + 4, 20, 7, V(px - A / 2 - 2, py - 10, Z_FONDO_INT)))   # abertura lateral para la cinta
cuerpo = cuerpo.fuse(marco)
gx, gz = GX12                                                                 # conector GX12 de 6 polos, pared superior
cuerpo = cuerpo.cut(Part.makeCylinder(6.1, 10, V(gx, Y1 - 2, gz), V(0, 1, 0)))

print('ok cuerpo')
# ───────────── cortes en el plano de unión (USB-C y microSD) ─────────────
yu, zu = USB


def unión(s):
    s = s.cut(Part.makeBox(8, 13.0, 7.0, V(X1 - 1, yu - 6.5, zu - 3.5)))       # ficha USB-C (≈ 12,4 × 6,5 mm)
    s = s.cut(Part.makeBox(8, 16.0, 4.7, V(X0 - PARED - 3, MICROSD - 8, 0.3)))  # ranura y muesca de la microSD
    return s


tapa, cuerpo = unión(tapa), unión(cuerpo)

# ───────────── teclas, vástago y cabeza del micrófono ─────────────
teclas = []
for i, (x, y) in enumerate(BOTONES.values()):
    t = cil(4.5, 11.2, 12.0, 0, 0).fuse(cil(2.9, 12.0, Z_TAPA + 1.5, 0, 0))
    t.translate(V(x, y, 0))
    teclas.append(t)
vastago = Part.makeCylinder(6, 100).cut(Part.makeCylinder(4.25, 100))
cabeza = Part.makeCylinder(12, 18).cut(Part.makeCylinder(6.1, 8)).cut(Part.makeCylinder(3, 18))
cabeza = cabeza.cut(Part.makeBox(18, 14, 5, V(-9, -7, 13)))                   # alojamiento del módulo (≈ 17 × 13 mm)
disco = Part.makeCylinder(12, 1.6).cut(Part.makeCylinder(1.5, 1.6))           # tapa con el orificio acústico de 3 mm

piezas = {'tapa_frontal': tapa, 'cuerpo_trasero': cuerpo, 'vastago': vastago, 'cabeza_microfono': cabeza,
          'tapa_cabeza': disco, **{f'tecla_{n}': t for n, t in zip(BOTONES, teclas)}}
import MeshPart
for n, s in piezas.items():
    assert s.isValid() and s.Volume > 0, n
    MeshPart.meshFromShape(Shape=s, LinearDeflection=0.05, AngularDeflection=0.3).write(os.path.join(SAL, n + '.stl'))
    s.exportStep(os.path.join(SAL, n + '.step'))
    bb = s.BoundBox
    print(f'{n:22s} {bb.XLength:6.1f} x {bb.YLength:6.1f} x {bb.ZLength:5.1f} mm  volumen {s.Volume / 1000:6.1f} cm3')

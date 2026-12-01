#!/usr/bin/env python3
"""Diagramas UML del Capítulo 2 (Ingeniería de Software), en SVG sin dependencias externas.

Uso (desde anteproyecto/):  python3 -I scripts/diagrama_cap2.py figuras
Genera cap2_casos_uso, cap2_dominio, cap2_componentes, cap2_despliegue, cap2_estados y cap2_secuencia (.svg); luego:
  for f in figuras/cap2_*.svg; do convert -density 110 $f ${f%.svg}.png; done
"""
import math
import os
import sys

OUTDIR = sys.argv[1]


class SVG:
    def __init__(self, w, h):
        self.w, self.h, self.o = w, h, []
        self.add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
                 'font-family="Arial, Helvetica, sans-serif">')
        self.add(f'<rect width="{w}" height="{h}" fill="#fff"/>')

    def add(self, s):
        self.o.append(s)

    def text(self, x, y, s, size=16, weight='normal', anchor='middle', color='#111', italic=False):
        st = ' font-style="italic"' if italic else ''
        s = s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        self.add(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" '
                 f'fill="{color}"{st}>{s}</text>')

    def line(self, x1, y1, x2, y2, dash=False, color='#333', w=2):
        d = ' stroke-dasharray="8,6"' if dash else ''
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{w}"{d}/>')

    def poly(self, pts, dash=False, color='#333'):
        d = ' stroke-dasharray="8,6"' if dash else ''
        p = ' '.join(f'{x},{y}' for x, y in pts)
        self.add(f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="2"{d}/>')

    def head(self, x1, y1, x2, y2, kind='open', color='#333'):
        """Punta en (x2, y2): open (dependencia), hollow (generalización), diamond (composición)."""
        d = math.hypot(x2 - x1, y2 - y1)
        ux, uy = (x2 - x1) / d, (y2 - y1) / d
        if kind == 'diamond':
            L, Wd = 26, 9
            m = (x2 - ux * L / 2, y2 - uy * L / 2)
            pts = [(x2, y2), (m[0] - uy * Wd, m[1] + ux * Wd), (x2 - ux * L, y2 - uy * L), (m[0] + uy * Wd, m[1] - ux * Wd)]
            p = ' '.join(f'{a:.1f},{b:.1f}' for a, b in pts)
            self.add(f'<polygon points="{p}" fill="#333" stroke="#333" stroke-width="1.5"/>')
            return
        L, Wd = (20, 12) if kind == 'hollow' else (15, 7)
        bx, by = x2 - ux * L, y2 - uy * L
        a = f'{bx - uy * Wd:.1f},{by + ux * Wd:.1f}'
        b = f'{bx + uy * Wd:.1f},{by - ux * Wd:.1f}'
        if kind == 'hollow':
            self.add(f'<polygon points="{x2},{y2} {a} {b}" fill="#fff" stroke="{color}" stroke-width="2"/>')
        else:
            self.add(f'<polyline points="{a} {x2},{y2} {b}" fill="none" stroke="{color}" stroke-width="2"/>')

    def rect(self, x, y, w, h, fill='#fff', stroke='#333', sw=2, rx=0, dash=False):
        d = ' stroke-dasharray="8,6"' if dash else ''
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" '
                 f'stroke-width="{sw}"{d}/>')

    def save(self, name):
        self.add('</svg>')
        with open(os.path.join(OUTDIR, name), 'w') as f:
            f.write('\n'.join(self.o))




def rrect(s, cx, cy, w, h, label, fill='#fffbe6', stroke='#b07a00', size=16, sub=None):
    s.rect(cx - w / 2, cy - h / 2, w, h, fill=fill, stroke=stroke, sw=2.2, rx=16)
    s.text(cx, cy + (0 if sub else 6), label, size, 'bold')
    if sub:
        s.text(cx, cy + 20, sub, 12, color='#555', italic=True)


def arrow(s, pts, label='', lx=None, ly=None, dash=False, anchor='middle', size=13):
    s.poly(pts, dash=dash)
    s.head(*pts[-2], *pts[-1])
    if label:
        for i, ln in enumerate(label.split('\n')):
            s.text(lx, ly + 15 * i, ln, size, anchor=anchor, color='#333')


# ════════════════ 1. Casos de uso ════════════════
s = SVG(1460, 1180)


def actor(x, y, name, sub=None):
    c = '#222'
    s.add(f'<circle cx="{x}" cy="{y}" r="17" fill="#fff" stroke="{c}" stroke-width="2.5"/>')
    s.line(x, y + 17, x, y + 65, color=c, w=2.5)
    s.line(x - 30, y + 35, x + 30, y + 35, color=c, w=2.5)
    s.line(x, y + 65, x - 25, y + 100, color=c, w=2.5)
    s.line(x, y + 65, x + 25, y + 100, color=c, w=2.5)
    s.text(x, y + 125, name, 17, 'bold')
    if sub:
        s.text(x, y + 146, sub, 14, color='#555')


def uc(cx, cy, uid, name, nuevo=False, ext=None, rx=150, ry=40):
    fill, st = ('#e8f4ea', '#2e7d32') if nuevo else ('#fffbe6', '#b07a00')
    s.add(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{st}" stroke-width="2.2"/>')
    s.text(cx, cy - 4, uid, 14, 'bold', color='#7a5200' if not nuevo else '#1b5e20')
    s.text(cx, cy + 17, name, 16)
    if ext:
        s.text(cx, cy + ry + 17, f'punto de extensión: {ext}', 12, italic=True, color='#555')


s.rect(330, 20, 820, 1140, fill='#fafcff', stroke='#1e5e9f', sw=2.5, rx=6)
s.text(740, 50, 'Analizador de ruido ambiente ISO 8253-1 (equipo y panel web)', 19, 'bold', color='#1e5e9f')

L, R = 545, 945
casos = {
    'CU-01': (L, 120, 'Calibrar instrumento', None),
    'CU-02': (L, 225, 'Medir cabina', 'resultado'),
    'CU-06': (L, 600, 'Consultar historial', 'detalle'),
    'CU-09': (L, 720, 'Exportar registros', None),
    'CU-07': (L, 850, 'Configurar instrumento', None),
    'CU-10': (L, 955, 'Medir piso de ruido propio', None),
    'CU-08': (L, 1060, 'Actualizar firmware (OTA)', None),
    'CU-03': (R, 225, 'Evaluar conformidad ISO', None),
    'CU-04': (R, 340, 'Ver medición en tiempo real', None),
    'CU-05': (R, 480, 'Generar informe de sesión', None),
    'CU-12': (R, 610, 'Sincronizar sesiones', None),
    'CU-11': (R, 740, 'Verificar informe', None),
}
nuevos = ('CU-11', 'CU-12')

FX, FY = 130, 420
TX, TY = 130, 900
actor(FX, FY, 'Fonoaudiólogo/a')
actor(TX, TY, 'Técnico/a')
actor(1340, 60, 'Calibrador', 'acústico 94 dB')
actor(1340, 420, 'Servidor de', None)
s.text(1340, 566, 'gestión (opcional)', 17, 'bold')
actor(1340, 760, 'Auditor/a')

for k in ('CU-01', 'CU-02', 'CU-06', 'CU-09'):
    cx, cy = casos[k][:2]
    s.line(FX + 35, FY + 40, cx - 150, cy)
for k in ('CU-04', 'CU-05'):
    cx, cy = casos[k][:2]
    s.line(FX + 35, FY + 40, cx - 150, cy)
for k in ('CU-07', 'CU-10', 'CU-08'):
    cx, cy = casos[k][:2]
    s.line(TX + 35, TY + 40, cx - 150, cy)
s.line(1310, 95, L + 150, 120)              # calibrador – CU-01
for k in ('CU-05', 'CU-12', 'CU-11'):       # servidor
    cx, cy = casos[k][:2]
    s.line(1308, 465, cx + 150, cy)
s.line(1308, 800, R + 150, 745)             # auditor – CU-11
s.line(TX, TY - 20, TX, FY + 175)
s.head(TX, TY - 20, TX, FY + 160, 'hollow')
# «include» CU-02 → CU-03
s.line(L + 150, 225, R - 150, 225, dash=True)
s.head(L + 150, 225, R - 150, 225)
s.text((L + R) / 2, 213, '«include»', 15, italic=True, color='#444')
# «extend» CU-05 → CU-02 y CU-05 → CU-06
s.line(R - 100, 447, L + 60, 262, dash=True)
s.head(R - 100, 447, L + 60, 262)
s.text(700, 330, '«extend»', 15, italic=True, color='#444')
s.line(R - 120, 508, L + 120, 573, dash=True)
s.head(R - 120, 508, L + 120, 573)
s.text(735, 560, '«extend»', 15, italic=True, color='#444')

for k, (cx, cy, name, ext) in casos.items():
    uc(cx, cy, k, name, nuevo=(k in nuevos), ext=ext)
s.text(1140, 1150, 'Verde: casos nuevos respecto del anexo v0.5', 13, anchor='end', color='#1b5e20', italic=True)
s.save('cap2_casos_uso.svg')


# ════════════════ 2. Modelo de dominio ════════════════
s = SVG(1460, 830)


def clase(x, y, w, nombre, attrs, color='#eef4fb', est=None):
    top = 34 if not est else 50
    h = top + 21 * len(attrs) + 10
    s.rect(x, y, w, h, fill='#fff', stroke='#1e5e9f', sw=2)
    s.rect(x, y, w, top, fill=color, stroke='#1e5e9f', sw=2)
    if est:
        s.text(x + w / 2, y + 18, est, 13, italic=True, color='#444')
    s.text(x + w / 2, y + top - 11, nombre, 17, 'bold')
    for i, a in enumerate(attrs):
        s.text(x + 10, y + top + 22 + 21 * i, a, 14, anchor='start', color='#222')
    return (x, y, w, h)


def lab(x, y, t, it=False, anchor='middle'):
    s.text(x, y, t, 14, italic=it, color='#555' if it else '#222', anchor=anchor)


eq = clase(40, 40, 300, 'Equipo', ['nro_serie', 'version_firmware'])                       # 40–138
cal = clase(40, 230, 300, 'Calibracion', ['fecha', 'nivel_referencia = 94,0 dB', 'correccion_dB',
                                          'vence = fecha + 12 meses'])                     # 230–358
piso = clase(40, 430, 300, 'PisoRuido', ['fecha', 'L_piso[7] (dB SPL)'])                  # 430–516
cfg = clase(40, 600, 300, 'Configuracion', ['t_integracion (10–120 s)', 'C_b[7] (corrección mic.)'])  # 600–686
ses = clase(520, 40, 380, 'Sesion', ['id, inicio, fin', 'operador [0..1]', 'estado: completa | interrumpida',
                                     'marcas: indicativa, con pérdidas, USB,', '   hora no confirmada',
                                     'veredicto [0..1]: APTA | NO APTA', '/codigo_verificacion'],
            color='#fff3d6')                                                               # 40–231
cond = clase(520, 330, 380, 'CondicionesAplicadas', ['nro_serie, version_firmware', 'correccion_dB, fecha_calibracion',
                                                     'limite_dB[7], tabla (nombre)', 'L_piso[7], C_b[7]',
                                                     't_integracion'], color='#fff3d6', est='«inmutable»')  # 330–495
cab = clase(1080, 40, 330, 'Cabina', ['id', 'ubicacion / servicio'])                       # 40–126
rb = clase(1080, 190, 330, 'ResultadoBanda', ['fc (125 … 8000 Hz)', 'Leq_dB, margen_dB',
                                              'marca: normal | corregida |', '   < L_det | saturada'])  # 190–318
inf = clase(1080, 400, 330, 'Informe', ['formato: HTML | PDF', 'emitido_en', '/codigo_verificacion',
                                        'resumen_pdf (servidor)'], color='#e8f4ea')         # 400–528
tab = clase(1080, 610, 330, 'TablaLimites', ['nombre (ISO 8253-1, condición)', 'limite_dB[7]'])  # 610–696

# Equipo – Sesion
s.line(340, 90, 520, 90); lab(352, 82, '1'); lab(508, 82, '*'); lab(430, 82, 'mide', True)
# Sesion – Cabina
s.line(900, 80, 1080, 80); lab(912, 72, '*'); lab(1066, 72, '1'); lab(990, 72, 'en', True)
# Sesion ◆ ResultadoBanda
s.line(900, 170, 1080, 250); s.head(1080, 250, 900, 170, 'diamond'); lab(1064, 236, '7'); lab(990, 196, 'contiene', True)
# Sesion – Informe
s.line(900, 215, 1080, 450); lab(916, 238, '1'); lab(1050, 446, '0..*'); lab(1030, 420, 'se documenta en', True, 'end')
# Sesion ◆ CondicionesAplicadas
s.line(710, 330, 710, 231); s.head(710, 330, 710, 231, 'diamond'); lab(722, 322, '1', anchor='start'); lab(722, 290, 'aplicó', True, 'start')
# Dependencias «copia de»
for (x2, y2) in ((340, 300), (340, 470)):
    s.line(520, 420, x2, y2, dash=True); s.head(520, 420, x2, y2)
s.line(900, 440, 1100, 610, dash=True); s.head(900, 440, 1100, 610)
lab(430, 345, '«copia de»', True); lab(430, 470, '«copia de»', True); lab(960, 540, '«copia de»', True, 'end')
# Equipo – Calibracion
s.line(190, 126, 190, 230); lab(200, 146, '1', anchor='start'); lab(200, 222, '1..*', anchor='start'); lab(240, 190, 'historial', True)
# Equipo – PisoRuido y Configuracion por la izquierda
s.poly([(40, 110), (24, 110), (24, 473), (40, 473)]); lab(32, 104, '1'); lab(46, 424, '1..*', anchor='start')
s.poly([(40, 125), (12, 125), (12, 643), (40, 643)]); lab(46, 594, '1', anchor='start')
# Configuracion – TablaLimites
s.line(340, 660, 1080, 660); lab(352, 652, '*'); lab(1066, 652, '1'); lab(700, 652, 'tabla activa', True)
s.text(1440, 815, 'Amarillo: la sesión y su instantánea inmutable (D2.4) · Verde: lo que verifica el auditor (CU-11) · '
       '/atributo: derivado', 13, anchor='end', italic=True, color='#555')
s.save('cap2_dominio.svg')


# ════════════════ 3. Componentes ════════════════
s = SVG(1460, 760)


def comp(x, y, w, h, nombre, sub=''):
    s.rect(x, y, w, h, fill='#fff', stroke='#333', sw=1.6, rx=3)
    s.rect(x + w - 26, y + 7, 16, 20, fill='#fff', stroke='#333', sw=1.2)
    s.rect(x + w - 30, y + 11, 8, 4, fill='#fff', stroke='#333', sw=1.2)
    s.rect(x + w - 30, y + 19, 8, 4, fill='#fff', stroke='#333', sw=1.2)
    s.text(x + (w - 30) / 2, y + 26, nombre, 16, 'bold')
    for i, ln in enumerate(sub.split('\n') if sub else []):
        s.text(x + (w - 30) / 2, y + 48 + 18 * i, ln, 14, color='#444')


capas = [
    (30, 'Aplicación', '#fff3d6', [('Máquina de estados', 'T_APP · CU-01 a CU-10'), ('Interfaz local', 'T_UI · pantalla,\nbotones, LED'),
                                   ('Evaluador ISO 8253-1', 'CU-03 · regla de piso\n(función de T_APP)')]),
    (230, 'Servicios', '#eef4fb', [('Banco de octavas', 'T_DSP · multitasa N = 4\nL_eq por banda'),
                                   ('Registro de sesiones', 'T_STOR · CRC-32 y\ncódigo de verificación'),
                                   ('Comunicaciones', 'T_NET, T_XFER · HTTP/WS\n/api/v1 · OTA firmada')]),
    (430, 'HAL y controladores (ESP-IDF 5.4)', '#f2f2f2', [('i2s_std', 'micrófono ICS-43434'), ('SPI · SDMMC', 'pantalla · microSD'),
                                                          ('I2C · NVS · GPIO', 'RTC · cal · config')]),
]
for y, nombre, fill, comps in capas:
    s.rect(30, y, 1080, 180, fill=fill, stroke='#999', sw=1.2, dash=True)
    s.text(44, y + 24, nombre, 16, 'bold', anchor='start', color='#555')
    for i, (n, sub) in enumerate(comps):
        comp(60 + i * 350, y + 42, 320, 120, n, sub)
s.rect(30, 630, 1080, 80, fill='#e9e9e9', stroke='#999', sw=1.2, dash=True)
s.text(570, 662, 'FreeRTOS (SMP) · T_MON: perro guardián, uso de CPU, pilas', 16, 'bold', color='#444')
s.text(570, 688, 'Núcleo 1: T_DSP  ·  Núcleo 0: T_APP, T_UI, T_STOR, T_NET, T_XFER, T_MON (Capítulo 4)', 14, color='#555')
for y in (210, 410, 610):
    s.line(1160, y - 40, 1160, y + 40, dash=True)
    s.head(1160, y - 40, 1160, y + 40)
    s.text(1176, y + 6, 'usa', 15, italic=True, anchor='start', color='#444')
s.rect(1150, 40, 290, 150, fill='#fffde7', stroke='#b0a000', sw=1.4)
for i, ln in enumerate(['Nota: las dependencias van', 'solo hacia abajo. Los eventos',
                        'que suben (fin de sesión, comandos)', 'usan la cola q_evt, una interfaz',
                        'que define la capa de aplicación', '(D4.5).']):
    s.text(1162, 66 + 20 * i, ln, 14, anchor='start', color='#333')
s.save('cap2_componentes.svg')


# ════════════════ 4. Despliegue ════════════════
s = SVG(1460, 560)


def nodo(x, y, w, h, titulo, est='«device»'):
    d = 14
    s.add(f'<polygon points="{x},{y} {x + d},{y - d} {x + w + d},{y - d} {x + w + d},{y + h - d} {x + w},{y + h}" '
          'fill="#e6edf5" stroke="#1e5e9f" stroke-width="2"/>')
    s.rect(x, y, w, h, fill='#f7faff', stroke='#1e5e9f', sw=2)
    s.text(x + w / 2, y + 22, est, 14, italic=True, color='#1e5e9f')
    s.text(x + w / 2, y + 42, titulo, 17, 'bold', color='#1e5e9f')


def entorno(x, y, w, h, titulo, artefactos):
    s.rect(x, y, w, h, fill='#fff', stroke='#1e5e9f', sw=1.5)
    s.text(x + w / 2, y + 20, '«execution environment»', 13, italic=True, color='#1e5e9f')
    s.text(x + w / 2, y + 38, titulo, 15, 'bold')
    for i, a in enumerate(artefactos):
        ay = y + 52 + 44 * i
        s.rect(x + 16, ay, w - 32, 36, fill='#f4f4f4', stroke='#555', sw=1.2)
        s.text(x + 26, ay + 23, '«artifact» ' + a, 14, anchor='start')


nodo(30, 60, 430, 300, 'Analizador ISO 8253-1')
entorno(50, 120, 390, 220, 'FreeRTOS / ESP-IDF 5.4 (ESP32-S3)',
        ['firmware.bin (firmado)', 'panel web (embebido)', 'sesiones en microSD'])
nodo(560, 60, 360, 250, 'Celular o PC del usuario')
entorno(580, 120, 320, 170, 'Navegador web', ['panel web (descargado)', 'cámara: lector de QR'])
nodo(1010, 60, 420, 300, 'PC del servicio (opcional)')
entorno(1030, 120, 380, 220, 'Python 3', ['servidor de gestión', 'base SQLite (copia de sesiones)', 'informes PDF y sus resúmenes'])
s.line(460, 200, 560, 200, w=2.5)
s.text(510, 186, 'Wi-Fi', 14, 'bold')
s.text(510, 225, 'HTTP/WS', 13, color='#444')
s.poly([(245, 360), (245, 440), (1220, 440), (1220, 360)])
s.text(732, 432, 'Wi-Fi WPA2/WPA3 · HTTP /api/v1 · consulta incremental con cursor (CU-12)', 15, 'bold')
s.text(732, 470, 'Ningún nodo necesita internet; el equipo es el punto de acceso y el servidor HTTP.', 14,
       italic=True, color='#555')
s.save('cap2_despliegue.svg')


# ════════════════ 5. Máquina de estados ════════════════
s = SVG(1460, 960)
st = {'INICIO': (150, 420), 'ERROR': (150, 150), 'REPOSO': (560, 420), 'CALIBRANDO': (400, 150),
      'MIDIENDO_PISO': (760, 150), 'ESPERA': (950, 420), 'MIDIENDO': (1290, 420), 'RESULTADO': (1290, 700),
      'ACTUALIZANDO': (560, 700), 'APAGADO': (150, 700)}
SW, SH = 210, 64
s.add('<circle cx="40" cy="420" r="11" fill="#222"/>')
arrow(s, [(51, 420), (150 - SW / 2, 420)])
# APAGADO como estado final
s.add('<circle cx="150" cy="830" r="13" fill="#fff" stroke="#222" stroke-width="2"/><circle cx="150" cy="830" r="7" fill="#222"/>')
arrow(s, [(150, 700 + SH / 2), (150, 817)])
for k, (x, y) in st.items():
    sub = {'REPOSO': 'entrada / escribir cal o piso pendiente', 'MIDIENDO': 'desborde / marcar pérdidas'}.get(k)
    rrect(s, x, y, SW + (40 if k == 'REPOSO' else 0), SH + (10 if sub else 0), k, sub=sub,
          fill='#eef4fb' if k in ('ERROR', 'APAGADO') else '#fffbe6',
          stroke='#1e5e9f' if k in ('ERROR', 'APAGADO') else '#b07a00')
# transiciones
arrow(s, [(255, 410), (430, 410)], 'autodiagnóstico OK', 342, 398)
s.text(342, 438, '/ confirmar imagen pendiente', 12, color='#555')
arrow(s, [(130, 388), (130, 182)], 'falla de\nmicrófono o DSP', 122, 280, anchor='end')
arrow(s, [(170, 182), (170, 388)], 'reintentar', 180, 290, anchor='start')
arrow(s, [(500, 383), (420, 182)], 'calibrar', 445, 300, anchor='end')
arrow(s, [(440, 182), (540, 383)], 'confirmar | cancelar\n| inestable', 500, 280, anchor='start')
arrow(s, [(620, 383), (720, 182)], 'medir piso\n(técnico)', 655, 215, anchor='end')
arrow(s, [(780, 182), (660, 383)], 'fin de 60 s y confirmar\n| cancelar', 790, 230, anchor='start')
arrow(s, [(690, 405), (845, 405)], 'medir', 768, 395)
arrow(s, [(845, 435), (690, 435)], 'detener', 768, 455)
arrow(s, [(1055, 420), (1185, 420)], '3 s', 1120, 410)
arrow(s, [(1290, 452), (1290, 668)], 'fin de integración /\nevaluar ISO; T_STOR\ncierra la sesión y\ncalcula el código', 1302, 520, anchor='start')
arrow(s, [(1250, 388), (1250, 330), (610, 330), (610, 383)], 'detener / sesión interrumpida', 1000, 322)
arrow(s, [(1185, 700), (800, 700), (800, 450), (686, 450)], 'aceptar | 60 s', 990, 692)
arrow(s, [(520, 452), (520, 668)], 'OTA\n(técnico)', 508, 550, anchor='end')
arrow(s, [(600, 668), (600, 452)], 'imagen inválida\n| 30 s sin datos', 612, 550, anchor='start')
arrow(s, [(455, 715), (255, 450)], 'imagen válida /\nreiniciar', 300, 610, anchor='end')
arrow(s, [(450, 457), (255, 690)], 'pulsación larga', 262, 650, anchor='end')
# autotransición INICIO
s.poly([(110, 452), (110, 500), (190, 500), (190, 452)])
s.head(190, 500, 190, 452)
s.text(150, 522, 'imagen pendiente y autodiagnóstico', 12, color='#333')
s.text(150, 537, 'fallido / revertir y reiniciar', 12, color='#333')
s.rect(820, 790, 620, 150, fill='#fffde7', stroke='#b0a000', sw=1.4)
for i, ln in enumerate(['Desde cualquier estado: batería crítica → APAGADO (cerrar sesión y archivos);',
                        'falla fatal o perro guardián → INICIO (volcado de memoria).',
                        'Pulsación larga → APAGADO también desde RESULTADO y ERROR.',
                        'Batería baja y USB: avisos sin cambio de estado.',
                        'Escrituras en flash: solo en REPOSO y ACTUALIZANDO (D4.3);',
                        'en los demás estados se rechazan y se informa.']):
    s.text(834, 816 + 21 * i, ln, 14, anchor='start', color='#333')
s.save('cap2_estados.svg')


# ════════════════ 6. Secuencia de CU-11 ════════════════
s = SVG(1460, 900)
vidas = [('Auditor/a', 110), ('Celular\n(navegador)', 400), ('Equipo\n(servidor HTTP)', 700), ('T_STOR\n(microSD)', 980),
         ('Servidor de\ngestión', 1290)]
for n, x in vidas:
    s.rect(x - 95, 20, 190, 56, fill='#eef4fb', stroke='#1e5e9f', sw=2)
    for i, ln in enumerate(n.split('\n')):
        s.text(x, 44 + 19 * i - (9 if '\n' in n else 0) + (0 if '\n' in n else 6), ln, 15, 'bold')
    s.line(x, 76, x, 880, dash=True, color='#888', w=1.5)


def msg(x1, x2, y, t, ret=False):
    s.line(x1, y, x2, y, dash=ret)
    s.head(x1, y, x2, y)
    s.text((x1 + x2) / 2, y - 8, t, 14)


s.text(30, 112, 'Verificación en el equipo (informe en papel)', 15, 'bold', anchor='start', color='#1e5e9f')
msg(110, 400, 150, 'escanea el QR del informe')
msg(400, 700, 200, 'GET /api/v1/sesiones/{id}/verificacion?c=…')
msg(700, 980, 250, 'leer registro (id)')
msg(980, 700, 300, 'bytes del registro', ret=True)
s.rect(706, 320, 270, 50, fill='#fff', stroke='#333', sw=1.2)
s.text(841, 341, 'código\' = SHA-256(bytes)[0..63]', 13)
s.text(841, 360, 'comparar con el código', 13)
msg(700, 400, 410, '«Coincide» + datos registrados', ret=True)
msg(400, 110, 455, 'muestra datos, calibración y marcas', ret=True)
s.rect(20, 475, 180, 52, fill='#fff', stroke='#333', sw=1.2)
s.text(110, 496, 'compara con el', 13)
s.text(110, 514, 'informe impreso', 13)
# alt
s.rect(20, 560, 1420, 310, fill='none', stroke='#555', sw=1.5)
s.rect(20, 560, 70, 26, fill='#eee', stroke='#555', sw=1.2)
s.text(55, 578, 'alt', 14, 'bold')
s.text(100, 580, '[PDF digital: verificación en el servidor, vía recomendada]', 14, italic=True, anchor='start')
msg(110, 1290, 630, 'sube el PDF del informe')
s.rect(1150, 650, 280, 70, fill='#fff', stroke='#333', sw=1.2)
s.text(1290, 672, 'SHA-256(PDF) frente al', 13)
s.text(1290, 690, 'resumen guardado al emitirlo;', 13)
s.text(1290, 708, 'registro según copia sincronizada', 13)
msg(1290, 110, 760, '«Coincide» o «No coincide» + datos registrados', ret=True)
s.line(20, 790, 1440, 790, dash=True, color='#555')
s.text(100, 812, '[código o identificador inexistente]', 14, italic=True, anchor='start')
msg(700, 400, 850, '«No coincide» / «No registrada aquí» + nro. de serie', ret=True)
s.save('cap2_secuencia.svg')
print('OK')

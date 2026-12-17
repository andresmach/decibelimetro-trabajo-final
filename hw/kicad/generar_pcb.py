#!/usr/bin/env python3
"""Primera versión del PCB de la placa principal: contorno, componentes ubicados y planos (KiCad 8, pcbnew).

Uso: python3 -I generar_pcb.py <netlist.net> <salida.kicad_pcb>
ATENCIÓN: sobrescribe la salida. Después de editar a mano en KiCad, la fuente es el .kicad_pcb.
Coordenadas en mm desde la esquina superior izquierda de la placa, vista de frente.
"""
import json
import math
import re
import sys
import pcbnew as pn

ANCHO, ALTO, OX, OY = 72.0, 146.0, 60.0, 30.0
Y_ANT = 139.8            # desde aquí hacia abajo no hay cobre (antena)
LIB = '/usr/share/kicad/footprints/'
mm = pn.FromMM


def V(x, y):
    return pn.VECTOR2I(mm(OX + x), mm(OY + y))


# ref: (x, y, rotación) del origen de la huella
POS = {
    'U8': (32, 133.2, 180), 'J1': (68.35, 125, 90), 'J5': (8.8, 118, 270), 'J6': (19.49, 93, 90),
    # pulsadores (origen = pin 1, centro en +3,25 / +2,25) y LED
    'S3': (8.75, 98.75, 0), 'S4': (24.75, 98.75, 0), 'S5': (40.75, 98.75, 0), 'S1': (56.75, 98.75, 0),
    'S2': (2.75, 89.25, 90), 'D12': (33.46, 110, 0), 'R43': (37, 115, 180), 'R44': (32.5, 115, 180),
    'D13': (12, 106.8, 0), 'D14': (28, 106.8, 0), 'D15': (41.9, 106.2, 0),
    # USB y cargador
    'U1': (58.5, 125, 180), 'D3': (61.2, 121, 180), 'R2': (61.5, 119.2, 180), 'D2': (61.3, 129, 180),
    'R1': (61.3, 131, 180), 'D1': (55, 120.6, 180), 'C3': (53.45, 117.7, 180), 'U4': (57, 113.5, 180),
    'C5': (62, 113.5, 0), 'C4': (52.5, 113.5, 180), 'R10': (52.3, 115.9, 180), 'R12': (57, 117.6, 270),
    'R11': (58.7, 117.6, 270),
    # detección de fuente de 1,5 A
    'U2': (54.5, 130.5, 0), 'C1': (54.5, 133.2, 0), 'R3': (58, 133.2, 0), 'R4': (57.3, 135, 0),
    'U3': (61.6, 135, 180), 'R5': (49.3, 132.2, 0), 'C2': (49.3, 130.6, 180), 'R6': (49.3, 129, 180),
    'Q1': (46.3, 120.2, 0), 'Q2': (47.9, 126.4, 0), 'R7': (50.2, 119.5, 0), 'R8': (50.2, 121.1, 0),
    'R9': (51.8, 125.6, 0), 'R13': (51.8, 127.2, 0), 'R14': (48.5, 133.9, 0),
    # celda y polaridad (bajo la pantalla)
    'Q3': (60.5, 82, 0), 'D4': (64.2, 73.5, 90), 'Q4': (60.5, 77.8, 0), 'R15': (55, 82.3, 0), 'R16': (56, 79, 0),
    # encendido y LDO digital
    'Q5': (49.5, 109.5, 180), 'C7': (54, 109, 0), 'R19': (54, 110.6, 0), 'R20': (49.6, 106.9, 0),
    'D5': (54.2, 106.7, 0), 'D6': (59, 106.7, 0), 'D7': (63.3, 106.7, 0), 'R22': (59, 109, 0),
    'Q6': (45.3, 109.5, 0), 'R21': (45.3, 106.9, 0), 'R45': (50.8, 104.2, 0), 'C23': (41.8, 109.4, 90),
    'JP1': (53.2, 102.0, 0), 'C24': (36.0, 22.0, 0), 'U5': (46.5, 114.5, 180), 'C8': (49.6, 114.5, 270),
    'C9': (43.4, 114.5, 90),
    # riel y conector del micrófono (J4 en la cara trasera)
    'R23': (53, 14.3, 180), 'C10': (53, 11, 270), 'U6': (49.4, 11, 180), 'C11': (46, 11, 270),
    'FB1': (43, 13.5, 180), 'C12': (38.5, 13.5, 180),
    'D11': (27, 9, 180), 'D9': (27, 11.5, 180), 'D8': (31.5, 11.5, 180), 'D10': (39.5, 10, 180), 'R31': (44, 8.2, 0),
    # ESP32
    'C17': (44, 137.9, 0), 'C16': (48.2, 137.8, 0), 'C15': (53.4, 137.8, 0), 'R27': (44, 136.2, 180),
    'C18': (44, 134.6, 0), 'R29': (44.3, 129.6, 180), 'R30': (44.3, 128, 180), 'R28': (20.3, 124.9, 0),
    'C6': (19.3, 138.4, 180), 'R18': (19.3, 136.8, 180), 'R17': (15.5, 137.6, 0),
    # microSD
    'R38': (20.3, 108.9, 180), 'R35': (20.3, 112.1, 180), 'R34': (20.3, 113.7, 180), 'C20': (20.3, 115.3, 180),
    'C19': (20.3, 117.2, 180), 'R33': (20.3, 119.1, 180), 'R37': (20.3, 120.7, 180), 'R36': (20.3, 122.3, 180),
    'R32': (20.3, 128.3, 180),
    # RTC
    'U7': (29, 111, 0), 'C14': (28.6, 114, 0), 'R25': (25, 109.3, 0), 'R26': (25, 111, 0), 'C13': (25, 112.7, 180),
    'R24': (25, 114.4, 0),
    # pantalla
    'R39': (34.7, 89, 90), 'R40': (27.1, 88, 270), 'C21': (29, 88, 270), 'Q7': (41, 87, 270), 'Q8': (46, 87, 0),
    'R41': (41, 83.6, 0), 'R42': (46, 83.6, 0), 'C22': (21, 88, 270),
    # puntos de prueba y fijaciones
    'TP1': (43, 118, 0), 'TP2': (57.7, 137.8, 0), 'TP3': (46, 16.5, 0), 'TP4': (62, 110.6, 0), 'TP5': (66, 110.6, 0),
    'TP6': (33, 16.5, 0), 'TP7': (29, 16.5, 0), 'TP8': (41, 16.5, 0), 'TP9': (18, 133.6, 0), 'TP10': (14.5, 133.6, 0),
    'TP11': (45.5, 132.3, 0),
    'H1': (4, 4, 0), 'H2': (68, 4, 0), 'H3': (4, 133, 0), 'H4': (68, 139, 0),
    # fijación del módulo TFT MSP2807 (plano del fabricante: 44 x 76,08 mm)
    'H5': (14, 12, 0), 'H6': (58, 12, 0), 'H7': (14, 88.08, 0), 'H8': (58, 88.08, 0),
}
# cara trasera: ref -> (pin 1, pin final)
ATRAS = {'J4': ((31, 5.5), (41, 5.5)), 'J2': ((66, 80), (66, 82.5)), 'J3': ((66, 88.5), (66, 90.5))}
ETIQUETAS = [('MEDIR', 12, 95.9), ('CAL', 28, 95.9), ('MENU', 44, 95.9), ('ENC.', 60, 95.9), ('SERVICIO', 5.2, 79.5)]

ETIQUETAS_TP = {'TP1': 'VSYS', 'TP2': '3V3', 'TP3': '3V3M', 'TP4': 'VBAT', 'TP5': 'GND', 'TP6': 'BCLK', 'TP7': 'WS',
                'TP8': 'SD', 'TP9': 'TX', 'TP10': 'RX', 'TP11': ''}
SERIGRAFIA = {'J6': (16.5, 93), 'U8': (32, 133.2), 'J5': (8.8, 118), 'J1': (68, 125), 'U7': (29, 108.4), 'D12': (36, 106), 'Q8': (49, 87), 'Q4': (60.5, 75.4), 'Q3': (63.9, 80.2), 'Q6': (45.2, 105.3), 'U4': (60.3, 111.8), 'U5': (46.5, 112.3)}
# pistas de potencia trazadas a mano en la cara frontal: (red, ancho, puntos)
PISTAS = [
    ('VBAT', 1.2, [(66, 80), (69.8, 80), (69.8, 108), (69, 108.8), (63.6, 108.8), (62, 110.4), (61.05, 111.6), (61.05, 113.5)]),
    ('VBAT', .7, [(61.05, 113.5), (59.7, 113.5)]), ('VBAT', .5, [(59.7, 113.5), (58.5, 113.5)]),
    ('VBAT', 1.2, [(66, 80), (64.2, 78.2), (64.2, 75.5)]),
    ('CELDA_N', 1.2, [(66, 82.5), (65.5, 82), (61.6, 82)]),
    ('VOUT', .5, [(55.5, 113.5), (54.3, 113.5)]), ('VOUT', .8, [(54.3, 113.5), (53.45, 113.5), (53.2, 112.2), (53.2, 109), (52.75, 108.55), (50.5, 108.55)]),
    ('VSYS', .8, [(48.5, 109.5), (48.5, 111.2), (49.6, 112.3), (49.6, 113.5)]), ('VSYS', .4, [(49.6, 113.55), (47.64, 113.55)]),
    ('3V3_D', .6, [(45.36, 115.45), (43.4, 115.45)]),
    ('VBUS', .6, [(64.3, 122.55), (59.6, 122.55), (57.65, 120.6), (56.4, 120.6), (54.7, 118.9), (54.35, 117.7), (55.3, 116.2)]),
    ('VBUS', .3, [(55.3, 116.2), (56.25, 115.25), (56.25, 115)]),
]
# par USB y alimentación del protector ESD
PISTAS += [
    ('USB_DP', .2, [(57.36, 124.05), (56.3, 124.05), (55.25, 123), (43, 123), (41.95, 121.95), (40.75, 121.95)]),
    ('USB_DN', .2, [(57.36, 125.95), (56.2, 125.95), (53.7, 123.45), (42.3, 123.45), (42.05, 123.2), (40.75, 123.2)]),
    ('USB_CON_P', .2, [(64.3, 125.25), (65.4, 125.25), (65.4, 124.25), (64.3, 124.25), (62.9, 124.25), (62.7, 124.05), (59.64, 124.05)]),
    ('USB_CON_N', .2, [(64.3, 124.75), (63.2, 124.75), (63.2, 125.75), (64.3, 125.75)]),
    ('USB_CON_N', .2, [(63.2, 125.75), (63, 125.95), (59.64, 125.95)]),
    ('VBUS', .6, [(64.3, 127.45), (62.2, 127.45)]), ('VBUS', .4, [(57.36, 125), (58.5, 125)]), ('GND', .4, [(59.64, 125), (60.9, 125)]),
    ('GND', .6, [(59.56, 82.95), (58.2, 82.85), (57.4, 82.85)]), ('GND', .6, [(58.2, 82.4), (58.2, 83.3)]),
]
PISTAS_ATRAS = [('VBUS', .8, [(62.2, 127.45), (62.2, 122.55)]), ('VBUS', .4, [(62.2, 122.55), (59.5, 122.55), (58.5, 123.55), (58.5, 125)])]
VIAS = [('VBUS', 62.2, 127.45), ('VBUS', 62.2, 122.55), ('VBUS', 58.5, 125), ('GND', 60.9, 125), ('GND', 58.2, 82.4), ('GND', 58.2, 83.3), ('GND', 57.4, 82.85)]   # las tres últimas: retorno de la celda
POTENCIA = ['VBUS', 'VBAT', 'VOUT', 'VSYS', 'CELDA_N']
MEDIA = ['VMIC_IN', 'VMIC_LDO', '3V3_MIC', 'TFT_LED', 'VBUS_F']


def leer(ruta):
    t = open(ruta, encoding='utf-8').read()
    comps = {}
    for b in t[:t.index('(libparts')].split('(comp (ref')[1:]:
        g = lambda p: re.search(p, b)
        ref = re.search(r'"([^"]+)"', b)[1]
        f = g(r'\(footprint "([^"]+)"')
        hoja = g(r'\(sheetpath \(names "([^"]*)"\) \(tstamps "([^"]*)"\)')
        uid = re.findall(r'\(tstamps "([^"]+)"', b)[-1]
        comps[ref] = dict(val=g(r'\(value "([^"]*)"')[1], fp=f[1], ruta=hoja[2] + uid,
                          hoja=hoja[1], arch=(g(r'"Sheetfile"\) \(value "([^"]*)"') or [0, ''])[1])
    redes = {}
    for b in t[t.index('(nets'):].split('(net (code')[1:]:
        redes[re.search(r'\(name "([^"]*)"', b)[1]] = re.findall(r'\(ref "([^"]+)"\) \(pin "([^"]+)"', b)
    return comps, redes


def poligono(b, capa, red, pts, prio=0, sep=0.2, solido=False, prohibida=False):
    z = pn.ZONE(b)
    z.SetLayer(capa) if not prohibida else z.SetLayerSet(pn.LSET.AllCuMask())
    ol = z.Outline()
    ol.NewOutline()
    for x, y in pts:
        ol.Append(V(x, y))
    if prohibida:
        z.SetIsRuleArea(True)
        z.SetDoNotAllowCopperPour(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True)
        z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    else:
        z.SetNet(red)
        z.SetAssignedPriority(prio)
        z.SetLocalClearance(mm(sep))
        z.SetMinThickness(mm(0.2))
        z.SetThermalReliefGap(mm(0.25)); z.SetThermalReliefSpokeWidth(mm(0.3))
        z.SetPadConnection(pn.ZONE_CONNECTION_FULL if solido else pn.ZONE_CONNECTION_THERMAL)
        z.SetIslandRemovalMode(pn.ISLAND_REMOVAL_MODE_ALWAYS)
    b.Add(z)
    return z


def bajadas(b, N, fps):
    """Une cada pad SMD de GND y 3V3_D a su plano interno con una pista corta y una vía propia."""
    def pista(p, q, w, red):
        t = pn.PCB_TRACK(b); t.SetStart(p); t.SetEnd(q); t.SetWidth(w); t.SetLayer(pn.F_Cu); t.SetNet(red); t.SetLocked(True); b.Add(t)
    for ref, pad in (('U4', '4'), ('U4', '8')):       # directo al pad térmico
        q = next(x for x in fps[ref].Pads() if x.GetNumber() == pad).GetPosition()
        c = fps[ref].GetPosition()
        dx, dy = c.x - q.x, c.y - q.y
        largo = mm(.9)
        fin = pn.VECTOR2I(q.x + (largo if dx > 0 else -largo), q.y) if abs(dx) > abs(dy) else pn.VECTOR2I(q.x, q.y + (largo if dy > 0 else -largo))
        pista(q, fin, mm(.2), N('GND')); pista(fin, c, mm(.2), N('GND'))
    sep, hecho, malos = mm(.16), {('U1', '2'), ('Q3', '2'), ('U4', '4'), ('U4', '8'), ('U4', '17'), ('U5', '5'), ('C9', '1'), ('C15', '1')}, []
    nuevas = 0
    pads = [p for f in b.GetFootprints() for p in f.Pads()]
    for red in ('GND', '3V3_D'):
        for p in [q for q in pads if q.GetNetname() == red and q.GetAttribute() == pn.PAD_ATTRIB_SMD]:
            clave = (p.GetParentFootprint().GetReference(), p.GetNumber())
            if clave in hecho or clave == ('U8', '41'):
                continue
            o, caja = p.GetPosition(), p.GetBoundingBox()
            w = min(mm(.4), caja.GetWidth(), caja.GetHeight())
            radio = mm(.3)
            mejor = None
            for k in range(0, 60):
                d = mm(.6) + k * mm(.05)
                for a in range(0, 360, 15):
                    v = pn.VECTOR2I(int(o.x + d * math.cos(math.radians(a))), int(o.y + d * math.sin(math.radians(a))))
                    x, y = pn.ToMM(v.x) - OX, pn.ToMM(v.y) - OY
                    if not (.7 < x < ANCHO - .7 and .7 < y < Y_ANT - .4):
                        continue
                    if (caja.GetLeft() - radio - mm(.05) < v.x < caja.GetRight() + radio + mm(.05)
                            and caja.GetTop() - radio - mm(.05) < v.y < caja.GetBottom() + radio + mm(.05)):
                        continue      # vía fuera del pad, para que no absorba la soldadura
                    fv = pn.SHAPE_CIRCLE(v, radio); ft = pn.SHAPE_SEGMENT(o, v, w)
                    ok = True
                    for q in pads:
                        if abs(q.GetPosition().x - o.x) > mm(9) or abs(q.GetPosition().y - o.y) > mm(9) or q.m_Uuid == p.m_Uuid:
                            continue
                        forma = q.GetEffectiveShape(pn.F_Cu)
                        if forma.Collide(fv, sep) or (q.GetNetname() != red and forma.Collide(ft, sep)) or \
                                (q.GetDrillSize().x and (q.GetPosition() - v).EuclideanNorm() < q.GetDrillSize().x / 2 + mm(.15 + .5)):
                            ok = False; break
                    if ok:
                        for t in b.GetTracks():
                            if t.GetClass() == 'PCB_VIA' and (t.GetPosition() - v).EuclideanNorm() < mm(.85):
                                ok = False; break      # 0,5 mm entre agujeros
                            if t.GetNetname() == red and t.GetClass() != 'PCB_VIA':
                                continue
                            forma = t.GetEffectiveShape()
                            if forma.Collide(fv, sep) or (t.GetNetname() != red and forma.Collide(ft, sep)):
                                ok = False; break
                    if ok:
                        mejor = v; break
                if mejor:
                    break
            if not mejor:
                malos.append(clave); continue
            pista(o, mejor, w, N(red))
            v = pn.PCB_VIA(b); v.SetPosition(mejor); v.SetWidth(mm(.6)); v.SetDrill(mm(.3)); v.SetNet(N(red)); v.SetLocked(True); b.Add(v)
            nuevas += 1        # por pad y no por número: la microSD repite el 11
    print('bajadas a plano:', nuevas, 'sin lugar:', malos)


def main(net, salida):
    comps, redes = leer(net)
    falta = set(comps) ^ (set(POS) | set(ATRAS))
    assert not falta, falta
    b = pn.NewBoard(salida)
    b.SetCopperLayerCount(4)
    b.SetLayerType(pn.In1_Cu, pn.LT_POWER); b.SetLayerType(pn.In2_Cu, pn.LT_POWER)
    ds = b.GetDesignSettings()
    ds.SetBoardThickness(mm(1.6))
    ds.m_TrackMinWidth = mm(0.15); ds.m_ViasMinSize = mm(0.5); ds.m_MinThroughDrill = mm(0.2)
    ds.m_MinClearance = mm(0.15); ds.m_CopperEdgeClearance = mm(0.3); ds.m_HoleToHoleMin = mm(0.25)
    ds.m_MinResolvedSpokes = 1
    ns = ds.m_NetSettings
    d = ns.m_DefaultNetClass
    d.SetClearance(mm(0.15)); d.SetTrackWidth(mm(0.2)); d.SetViaDiameter(mm(0.6)); d.SetViaDrill(mm(0.3))

    info = {}
    for nombre, nodos in redes.items():
        n = pn.NETINFO_ITEM(b, nombre); b.Add(n)
        for nodo in nodos:
            info[nodo] = n
    fps = {}
    for ref, c in comps.items():
        lib, nom = c['fp'].split(':')
        f = pn.FootprintLoad(LIB + lib + '.pretty', nom)
        f.SetFPID(pn.LIB_ID(lib, nom))
        f.SetReference(ref); f.SetValue(c['val'])
        f.SetPath(pn.KIID_PATH(c['ruta'])); f.SetSheetname(c['hoja']); f.SetSheetfile(c['arch'])
        if ref == 'U8':        # sin las 12 vías de 0,2 mm del pad de masa (queda unido por las de alrededor)
            for p in [p for p in f.Pads() if p.GetNumber() == '41' and p.GetDrillSize().x]:
                f.Remove(p)
        b.Add(f)
        for p in f.Pads():
            n = info.get((ref, p.GetNumber()))
            if n:
                p.SetNet(n)
        if ref in ATRAS:
            (x1, y1), (x2, y2) = ATRAS[ref]
            f.SetPosition(V(x1, y1)); f.Flip(V(x1, y1), False)
            ult = max(f.Pads(), key=lambda p: int(p.GetNumber()))
            for a in (0, 90, 180, 270):
                f.SetOrientationDegrees(a); f.SetPosition(V(x1, y1))
                q = ult.GetPosition() - V(x2, y2)
                if abs(q.x) < 1000 and abs(q.y) < 1000:
                    break
            else:
                raise SystemExit('orientación ' + ref)
        else:
            x, y, a = POS[ref]
            f.SetPosition(V(x, y)); f.SetOrientationDegrees(a)
        f.Reference().SetTextSize(pn.VECTOR2I(mm(0.8), mm(0.8))); f.Reference().SetTextThickness(mm(0.12))
        f.Value().SetVisible(False)
        if re.match(r'(R|C|FB|D|H|TP|S)\d', ref) and ref != 'D12':   # se ven en F.Fab y en el plano de armado
            f.Reference().SetVisible(False)
        if ref in SERIGRAFIA:
            f.Reference().SetPosition(V(*SERIGRAFIA[ref])); f.Reference().SetTextAngleDegrees(0)
        fps[ref] = f

    for (x1, y1), (x2, y2) in (((0, 0), (ANCHO, 0)), ((ANCHO, 0), (ANCHO, ALTO)), ((ANCHO, ALTO), (0, ALTO)), ((0, ALTO), (0, 0))):
        s = pn.PCB_SHAPE(b, pn.SHAPE_T_SEGMENT)
        s.SetStart(V(x1, y1)); s.SetEnd(V(x2, y2)); s.SetLayer(pn.Edge_Cuts); s.SetWidth(mm(0.1)); b.Add(s)
    # silueta del módulo TFT MSP2807 (50 x 86)
    r = pn.PCB_SHAPE(b, pn.SHAPE_T_RECT)
    r.SetStart(V(11, 9)); r.SetEnd(V(61, 95)); r.SetLayer(pn.Dwgs_User); r.SetWidth(mm(0.15)); b.Add(r)
    for t, x, y in ETIQUETAS + [('J2 +', 70, 78.2), ('Decibelimetro - placa principal v0.1', 36, 70)]:
        q = pn.PCB_TEXT(b); q.SetText(t); q.SetPosition(V(x, y)); q.SetLayer(pn.F_SilkS)
        q.SetTextSize(pn.VECTOR2I(mm(1), mm(1))); q.SetTextThickness(mm(0.15)); b.Add(q)

    for t, x, y in (('+', 70.6, 80), ('-', 70.6, 82.5), ('CELDA', 66, 75.3), ('NTC', 66, 94.3), ('MIC', 36, 10.2)):
        q = pn.PCB_TEXT(b); q.SetText(t); q.SetPosition(V(x, y)); q.SetLayer(pn.B_SilkS); q.SetMirrored(True)
        q.SetTextSize(pn.VECTOR2I(mm(1.2), mm(1.2))); q.SetTextThickness(mm(.18)); b.Add(q)
    for ref, t in ETIQUETAS_TP.items():
        x, y, _ = POS[ref]
        q = pn.PCB_TEXT(b); q.SetText(t); q.SetPosition(V(x, y + (-1.7 if ref == 'TP4' else 1.7))); q.SetLayer(pn.F_SilkS)
        q.SetTextSize(pn.VECTOR2I(mm(.8), mm(.8))); q.SetTextThickness(mm(.12)); b.Add(q)
    m = 0.4
    todo = [(m, m), (ANCHO - m, m), (ANCHO - m, Y_ANT), (m, Y_ANT)]
    poligono(b, None, None, [(0, Y_ANT), (ANCHO, Y_ANT), (ANCHO, ALTO), (0, ALTO)], prohibida=True)
    N = b.FindNet
    for capa, red in ((pn.F_Cu, 'GND'), (pn.In1_Cu, 'GND'), (pn.In2_Cu, '3V3_D'), (pn.B_Cu, 'GND')):
        poligono(b, capa, N(red), todo)
    # vías térmicas del cargador y del LDO
    for ref, des in (('U4', [(-.5, -.5), (.5, -.5), (-.5, .5), (.5, .5)]),):
        c = fps[ref].GetPosition()
        for dx, dy in des:
            v = pn.PCB_VIA(b); v.SetPosition(pn.VECTOR2I(c.x + mm(dx), c.y + mm(dy)))
            v.SetWidth(mm(0.5)); v.SetDrill(mm(0.3)); v.SetNet(N('GND')); b.Add(v)
    # 3V3_D baja al plano interno con varias vías (no con la única que pondría el ruteador)
    for ref, pad, pts in (('C9', '1', [(42, 115.45), (42, 116.35), (42, 117.25)]),
                          ('C15', '1', [(51.1, 139.2), (52, 139.2), (52.9, 139.2)])):
        p = next(q for q in fps[ref].Pads() if q.GetNumber() == pad).GetPosition()
        for x, y in pts:
            v = pn.PCB_VIA(b); v.SetPosition(V(x, y)); v.SetWidth(mm(.6)); v.SetDrill(mm(.3)); v.SetNet(N('3V3_D')); b.Add(v)
            t = pn.PCB_TRACK(b); t.SetStart(p); t.SetEnd(V(x, y)); t.SetWidth(mm(.6)); t.SetLayer(pn.F_Cu); t.SetNet(N('3V3_D')); b.Add(t)
    for red, x, y in VIAS:
        v = pn.PCB_VIA(b); v.SetPosition(V(x, y)); v.SetWidth(mm(.6)); v.SetDrill(mm(.3)); v.SetNet(N(red)); v.SetLocked(True); b.Add(v)
    for capa, red, w, pts in [(pn.F_Cu, *p) for p in PISTAS] + [(pn.B_Cu, *p) for p in PISTAS_ATRAS]:
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            t = pn.PCB_TRACK(b); t.SetStart(V(x1, y1)); t.SetEnd(V(x2, y2)); t.SetWidth(mm(w)); t.SetLayer(capa)
            t.SetNet(N(red)); t.SetLocked(True); b.Add(t)
    bajadas(b, N, fps)
    pn.SaveBoard(salida, b)
    pro = salida.replace('.kicad_pcb', '.kicad_pro')
    j = json.load(open(pro))
    base = {'bus_width': 12, 'clearance': .15, 'diff_pair_gap': .25, 'diff_pair_via_gap': .25, 'diff_pair_width': .2,
            'line_style': 0, 'microvia_diameter': .3, 'microvia_drill': .1, 'pcb_color': 'rgba(0, 0, 0, 0.000)',
            'schematic_color': 'rgba(0, 0, 0, 0.000)', 'track_width': .2, 'via_diameter': .6, 'via_drill': .3, 'wire_width': 6}
    j['net_settings'] = {'classes': [dict(base, name='Default'), dict(base, name='Potencia', track_width=.8),
                                     dict(base, name='Media', track_width=.4)],
                         'meta': {'version': 3}, 'net_colors': None, 'netclass_assignments': None,
                         'netclass_patterns': [{'netclass': c, 'pattern': n} for c, l in (('Potencia', POTENCIA), ('Media', MEDIA)) for n in l]}
    json.dump(j, open(pro, 'w'), indent=2)
    print('OK', salida, len(fps), 'huellas')


if __name__ == '__main__':
    main(*sys.argv[1:3])

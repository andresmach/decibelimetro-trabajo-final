#!/usr/bin/env python3
"""Rutea las señales que faltan en un .kicad_pcb y rellena los planos. Uso: rutear.py <entrada> <salida> <binario> <tmp>"""
import math
import subprocess
import sys
import pcbnew as pn

OX, OY, ANCHO, ALTO, Y_ANT = 60.0, 30.0, 72.0, 146.0, 139.8
MEDIA = {'VMIC_IN', 'VMIC_LDO', '3V3_MIC', 'TFT_LED', 'VSYS', 'VBAT', 'VBUS', 'CELDA_N', 'VOUT'}
PLANOS = {'GND', '3V3_D'}
mm = pn.FromMM
ent, sal, binario, tmp = sys.argv[1:5]
b = pn.LoadBoard(ent)
CAPAS = (pn.F_Cu, pn.B_Cu)
ids = {}
lin = []


def pol(it, capa, infl):
    if it.GetClass() != 'PAD':       # pista o vía: cápsula (el binding de Python no expone TransformShapeToPolygon)
        a, z, r = it.GetStart(), it.GetEnd(), it.GetWidth() / 2 + infl
        f = math.atan2(z.y - a.y, z.x - a.x)
        q = [(c.x + r * math.cos(f + g + k * math.pi / 16), c.y + r * math.sin(f + g + k * math.pi / 16))
             for c, g in ((a, math.pi / 2), (z, -math.pi / 2)) for k in range(17)]
        return f'{len(q)} ' + ' '.join(f'{x / 1e6 - OX:.4f} {y / 1e6 - OY:.4f}' for x, y in q)
    s = pn.SHAPE_POLY_SET()
    it.TransformShapeToPolygon(s, capa, int(infl), mm(.005))
    o = s.Outline(0)
    pts = [o.CPoint(i) for i in range(o.PointCount())]
    return f'{len(pts)} ' + ' '.join(f'{pn.ToMM(q.x) - OX:.4f} {pn.ToMM(q.y) - OY:.4f}' for q in pts)


def rid(n):
    return ids.setdefault(n, len(ids) + 1)


pads = [p for f in b.GetFootprints() for p in f.Pads()]
items = pads + list(b.GetTracks())
for k, it in enumerate(items):
    r = rid(it.GetNetname() or f'_libre{k}')
    es_via = it.GetClass() == 'PCB_VIA'
    npth = it.GetClass() == 'PAD' and it.GetAttribute() == pn.PAD_ATTRIB_NPTH
    sep = .25 if npth else .165
    for c, capa in enumerate(CAPAS):
        if not it.IsOnLayer(capa):
            continue
        for m, radio in ((c, .1), (2 + c, .2), (4, .3)):
            lin.append(f'O {m} {r} ' + pol(it, capa, mm(sep + radio)))
        if es_via or (it.GetClass() == 'PAD' and it.GetDrillSize().x):   # otra vía nunca encima de un agujero
            lin.append(f'O 4 {rid("_agujeros")} ' + pol(it, capa, mm(.55)))   # 0,5 mm entre agujeros
    if it.GetClass() == 'PAD' and not it.GetDrillSize().x and it.IsOnLayer(pn.F_Cu):
        lin.append(f'O 4 {rid("_pads")} ' + pol(it, pn.F_Cu, mm(.33)))      # sin vías en los pads
pr = rid('_borde')
for f in b.GetFootprints():                       # zonas prohibidas propias de las huellas (zócalo microSD, antena)
    for z in f.Zones():
        if z.GetIsRuleArea() and (z.GetDoNotAllowTracks() or z.GetDoNotAllowVias()):
            for c, capa in enumerate(CAPAS):
                if z.IsOnLayer(capa):
                    for m, radio in ((c, .1), (2 + c, .2), (4, .3)):
                        s = pn.SHAPE_POLY_SET(z.Outline()); s.Inflate(mm(radio + .02), pn.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(.005))
                        o = s.Outline(0); q = [o.CPoint(i) for i in range(o.PointCount())]
                        lin.append(f'O {m} {pr} {len(q)} ' + ' '.join(f'{pn.ToMM(k.x) - OX:.4f} {pn.ToMM(k.y) - OY:.4f}' for k in q))
for m, r in ((0, .1), (1, .1), (2, .2), (3, .2), (4, .3)):
    e = .35 + r
    for x1, y1, x2, y2 in ((-1, -1, e, ALTO + 1), (ANCHO - e, -1, ANCHO + 1, ALTO + 1), (-1, -1, ANCHO + 1, e), (-1, Y_ANT - r - .05, ANCHO + 1, ALTO + 1)):
        lin.append(f'O {m} {pr} 4 {x1} {y1} {x2} {y1} {x2} {y2} {x1} {y2}')
# terminales agrupados por lo que ya está conectado
redes = {}
for it in items:
    if it.GetNetname() and it.GetNetname() not in PLANOS and not it.GetNetname().startswith('unconnected'):
        redes.setdefault(it.GetNetname(), []).append(it)
for n, L in redes.items():
    padre = list(range(len(L)))

    def raiz(i):
        while padre[i] != i:
            i = padre[i]
        return i
    for i in range(len(L)):
        for j in range(i):
            comunes = [c for c in CAPAS if L[i].IsOnLayer(c) and L[j].IsOnLayer(c)]
            if any(L[i].GetEffectiveShape(c).Collide(L[j].GetEffectiveShape(c), 0) for c in comunes):
                padre[raiz(i)] = raiz(j)
    g = {}
    lin.append(f'N {rid(n)} {1 if n in MEDIA else 0}')
    for i, it in enumerate(L):
        k = g.setdefault(raiz(i), len(g))
        if it.GetClass() == 'PCB_VIA':
            continue
        for c, capa in enumerate(CAPAS):
            if it.IsOnLayer(capa):
                lin.append(f'T {rid(n)} {k} {c} ' + pol(it, capa, 0))
W, H = int(ANCHO * 10) + 1, int(ALTO * 10) + 1
open(tmp + '/r.in', 'w').write(f'{W} {H} {len(ids)}\n' + '\n'.join(lin) + '\n')
subprocess.run([binario, tmp + '/r.in', tmp + '/r.out'], check=True)
nombre = {v: k for k, v in ids.items()}
pos = lambda x, y: pn.VECTOR2I(mm(OX + x / 10), mm(OY + y / 10))
largo = vias = 0
for l in open(tmp + '/r.out'):
    a = list(map(int, l.split()))
    n, red = nombre[a[0]], b.FindNet(nombre[a[0]])
    c = [tuple(a[2 + 3 * i:5 + 3 * i]) for i in range(a[1])]
    i = 0
    while i < len(c) - 1:
        if c[i][0] != c[i + 1][0]:
            v = pn.PCB_VIA(b); v.SetPosition(pos(*c[i][1:])); v.SetWidth(mm(.6)); v.SetDrill(mm(.3)); v.SetNet(red); b.Add(v)
            vias += 1; i += 1; continue
        d = (c[i + 1][1] - c[i][1], c[i + 1][2] - c[i][2]); j = i + 1
        while j < len(c) - 1 and c[j + 1][0] == c[i][0] and (c[j + 1][1] - c[j][1], c[j + 1][2] - c[j][2]) == d:
            j += 1
        t = pn.PCB_TRACK(b); t.SetStart(pos(*c[i][1:])); t.SetEnd(pos(*c[j][1:])); t.SetLayer(CAPAS[c[i][0]])
        t.SetWidth(mm(.4 if n in MEDIA else .2)); t.SetNet(red); b.Add(t); largo += t.GetLength(); i = j
print(f'ruteado: {pn.ToMM(int(largo)):.0f} mm, {vias} vías')
# vías de costura entre los planos de masa, cada ≈ 7 mm donde haya lugar
gnd, todos, cos = b.FindNet('GND'), pads + list(b.GetTracks()), 0
for ix in range(0, 15):
    for iy in range(0, 29):
        hecho = False
        for ex, ey in ((0, 0), (.8, 0), (0, .8), (-.8, 0), (0, -.8), (.8, .8), (-.8, -.8)):
            x, y = 1.5 + 5 * ix + ex, 1.5 + 5 * iy + ey
            if hecho or not (1 < x < ANCHO - 1 and 1 < y < Y_ANT - .6) or ((ix + iy) % 2):
                continue
            v = pn.VECTOR2I(mm(OX + x), mm(OY + y)); c = pn.SHAPE_CIRCLE(v, mm(.3))
            if any(it.GetEffectiveShape(k).Collide(c, mm(.3)) for it in todos for k in CAPAS
                   if abs(it.GetPosition().x - v.x) < mm(150) and it.IsOnLayer(k)) or \
                    any(p.GetDrillSize().x and (p.GetPosition() - v).EuclideanNorm() < p.GetDrillSize().x / 2 + mm(.7) for p in pads):
                continue
            if any(z.GetIsRuleArea() and z.Outline().Collide(v, mm(.35)) for f in b.GetFootprints() for z in f.Zones()):
                continue
            q = pn.PCB_VIA(b); q.SetPosition(v); q.SetWidth(mm(.6)); q.SetDrill(mm(.3)); q.SetNet(gnd); b.Add(q)
            todos.append(q); cos += 1; hecho = True
print('vías de costura:', cos)
b.BuildConnectivity()
pn.ZONE_FILLER(b).Fill(b.Zones()); pn.SaveBoard(sal, b)

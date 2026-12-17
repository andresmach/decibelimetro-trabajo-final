#!/usr/bin/env python3
"""Paquete de fabricación para JLCPCB a partir del esquemático y la placa (KiCad 8).

Uso (desde hw/kicad):  python3 -I generar_fabricacion.py
Genera en placa_principal/: esquematico_v0.1.pdf, lista_materiales_v0.1.csv, armado_v0.1.pdf, y en
placa_principal/fabricacion_v0.1/: gerber/, gerber_decibelimetro_v0.1.zip, bom_jlcpcb.csv, posiciones_jlcpcb.csv.
La lista de JLCPCB sale de los valores del esquemático con la tabla LCSC de abajo: un valor sin número aborta.
"""
import csv
import os
import re
import subprocess
import tempfile
import zipfile

AQUI = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(AQUI, 'placa_principal')
F = os.path.join(P, 'fabricacion_v0.1')
G = os.path.join(F, 'gerber')
SCH, PCB = os.path.join(P, 'decibelimetro.kicad_sch'), os.path.join(P, 'decibelimetro.kicad_pcb')

# valor del esquemático → número LCSC (stock consultado el 17/12/2026; "b" = básica en JLCPCB)
LCSC = {
    '1u 16V': 'C15849', '1u': 'C15849', '100n': 'C14663', '4.7u 25V': 'C1779', '10u 25V': 'C15850', '47u 10V': 'C96123',
    'SMF5.0A': 'C1977665', 'SD05C': 'C53238084', 'S1A': 'C519094', 'BAT54H': 'C426769', '600R@100MHz': 'C1002',
    'USB-C 16P': 'C165948', 'microSD DM3AT': 'C114218', '2N7002': 'C8545', 'AO3400A': 'C20917', 'AO3401A': 'C15127',
    '5.1k 1%': 'C23186', '100': 'C22775', '4.7k': 'C23162', '28.0k 1%': 'C2960810', '10.0k 1%': 'C25804', '10k': 'C25804',
    '100k': 'C25803', '1.18k 1%': 'C22763', '1.10k 1%': 'C22764', '56k 1%': 'C23206', '1k': 'C21190', '1M': 'C22935',
    '1M 1%': 'C22935', '10': 'C22859', '33': 'C23140', '330': 'C23138',
    'USBLC6-2SC6': 'C7519', 'TLV7042DGKR': 'C2760466', 'LM4040D25FTA': 'C107244', 'BQ24074RGTR': 'C54313',
    'TLV75733PDBVR': 'C485517', 'LP5907MFX-3.3/NOPB': 'C80670', 'RV-3028-C7': 'C3019759',
    'ESP32-S3-WROOM-1-N16R8': 'C2913202',
}
SOLO_PLACA = re.compile(r'^(TP|JP|H)\d')       # puntos de prueba, puente de banco y agujeros: sin pieza


def cli(*a):
    subprocess.run(['kicad-cli', *a], check=True, stdout=subprocess.DEVNULL)


def clave(r):
    m = re.match(r'([A-Z]+)(\d+)', r)
    return m[1], int(m[2])


def main():
    os.makedirs(G, exist_ok=True)
    for x in os.listdir(G):
        os.remove(os.path.join(G, x))
    cli('sch', 'export', 'pdf', '-o', os.path.join(P, 'esquematico_v0.1.pdf'), SCH)
    cli('sch', 'export', 'bom', '--fields', 'Reference,Value,Footprint,${QUANTITY}', '--labels',
        'Referencia,Valor,Huella,Cantidad', '--group-by', 'Value,Footprint', '-o', os.path.join(P, 'lista_materiales_v0.1.csv'), SCH)
    cli('pcb', 'export', 'pdf', '--layers', 'F.Fab,F.Courtyard,Edge.Cuts,F.Mask', '-o', os.path.join(P, 'armado_v0.1.pdf'), PCB)
    cli('pcb', 'export', 'gerbers', '-o', G + '/', '-l', 'F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts',
        '--subtract-soldermask', PCB)
    cli('pcb', 'export', 'drill', '-o', G + '/', '--format', 'excellon', '--excellon-units', 'mm', '--excellon-separate-th', PCB)
    with tempfile.TemporaryDirectory() as t:
        cli('pcb', 'export', 'pos', '-o', t + '/pos.csv', '--format', 'csv', '--units', 'mm', '--side', 'front', '--smd-only', PCB)
        pos = [p for p in csv.DictReader(open(t + '/pos.csv')) if not SOLO_PLACA.match(p['Ref'])]
    faltan = sorted({p['Val'] for p in pos if p['Val'] not in LCSC})
    if faltan:
        raise SystemExit(f'sin número LCSC: {faltan}')
    grupos = {}
    for p in pos:
        grupos.setdefault((LCSC[p['Val']], p['Package']), [p['Val'], []])[1].append(p['Ref'])
    with open(os.path.join(F, 'bom_jlcpcb.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['Comment', 'Designator', 'Footprint', 'LCSC Part #'])
        for (num, pk), (v, rs) in sorted(grupos.items(), key=lambda x: clave(min(x[1][1], key=clave))):
            w.writerow([v, ','.join(sorted(rs, key=clave)), pk, num])
    with open(os.path.join(F, 'posiciones_jlcpcb.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
        for p in sorted(pos, key=lambda p: clave(p['Ref'])):
            w.writerow([p['Ref'], p['PosX'] + 'mm', p['PosY'] + 'mm', 'Top', p['Rot']])
    z = os.path.join(F, 'gerber_decibelimetro_v0.1.zip')
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zz:
        for x in sorted(os.listdir(G)):
            zz.write(os.path.join(G, x), x)
    print(f'{len(grupos)} líneas, {len(pos)} piezas en la cara superior; {len(os.listdir(G))} archivos de placa')


if __name__ == '__main__':
    main()

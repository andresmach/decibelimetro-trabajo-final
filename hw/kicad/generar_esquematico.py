#!/usr/bin/env python3
"""Genera el esquemático inicial de la placa principal (KiCad 8 o posterior).

Uso:  python3 -I generar_esquematico.py <carpeta_salida>

ATENCIÓN: sobrescribe los .kicad_sch. Sirve para crear la primera versión; una vez que
el esquemático se edite a mano en KiCad, el archivo de KiCad pasa a ser la fuente.
Los símbolos se copian de las bibliotecas oficiales de KiCad.
"""
import json
import os
import re
import sys
import uuid

SYM = '/usr/share/kicad/symbols'
OUT = os.path.abspath(sys.argv[1])
PROY = 'decibelimetro'
NS = uuid.UUID('6d0b1a52-5f0e-4a53-9c0e-1b7f6c1d5a10')


def uid(*a):
    return str(uuid.uuid5(NS, '/'.join(map(str, a))))


# ───────────── huellas ─────────────
R0 = 'Resistor_SMD:R_0603_1608Metric'
C3 = 'Capacitor_SMD:C_0603_1608Metric'
C5 = 'Capacitor_SMD:C_0805_2012Metric'
C6 = 'Capacitor_SMD:C_1206_3216Metric'
FB = 'Inductor_SMD:L_0603_1608Metric'
S23 = 'Package_TO_SOT_SMD:SOT-23'
D3 = 'Diode_SMD:D_SOD-323'
TP = 'TestPoint:TestPoint_Pad_D1.5mm'
BTN = 'Button_Switch_THT:SW_PUSH_6mm_H9.5mm'


def R(ref, val, a, b):
    return dict(ref=ref, lib='Device:R', val=val, fp=R0, pins={'1': a, '2': b}, tipo='v')


def C(ref, val, a, b='GND', fp=C3):
    return dict(ref=ref, lib='Device:C', val=val, fp=fp, pins={'1': a, '2': b}, tipo='v')


def TVS(ref, net):
    return dict(ref=ref, lib='Device:D_TVS', val='SD05C', fp=D3, pins={'1': net, '2': 'GND'}, tipo='h')


def SW(ref, val, net):
    return dict(ref=ref, lib='Switch:SW_Push', val=val, fp=BTN, pins={'1': net, '2': 'GND'}, tipo='h')


def TPT(ref, net):
    return dict(ref=ref, lib='Connector:TestPoint', val=net, fp=TP, pins={'1': net}, tipo='v')


def FLAG(n, net):
    return dict(ref=f'#FLG{n:02d}', lib='power:PWR_FLAG', val='PWR_FLAG', fp='', pins={'1': net}, tipo='v')


def Q(ref, lib, val, g, s, d):
    return dict(ref=ref, lib=lib, val=val, fp=S23, pins={'1': g, '2': s, '3': d}, tipo='q')


def U(ref, lib, val, fp, pins, x, y, unit=1):
    return dict(ref=ref, lib=lib, val=val, fp=fp, pins=pins, tipo='u', x=x, y=y, unit=unit)


NFET, PFET = 'Transistor_FET:AO3400A', 'Transistor_FET:AO3401A'

# ───────────── hojas: lista de bloques (título, nota, x, y, ancho, alto, integrados, sueltos) ─────────────
HOJAS = [
    ('alimentacion', 'Alimentación y carga', [
        ('USB-C y protección ESD', 'Rd de 5,1k en cada CC. Datos protegidos por U1; VBUS por D1.',
         12, 14, 190, 112,
         [U('J1', 'Connector:USB_C_Receptacle_USB2.0_16P', 'USB-C 16P',
            'Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12',
            {'A1': 'GND', 'A12': 'GND', 'B1': 'GND', 'B12': 'GND', 'S1': 'GND', 'A4': 'VBUS', 'A9': 'VBUS',
             'B4': 'VBUS', 'B9': 'VBUS', 'A5': 'CC1', 'B5': 'CC2', 'A6': 'USB_CON_P', 'B6': 'USB_CON_P',
             'A7': 'USB_CON_N', 'B7': 'USB_CON_N', 'A8': 'NC', 'B8': 'NC'}, 22, 38),
          U('U1', 'Power_Protection:USBLC6-2SC6', 'USBLC6-2SC6', 'Package_TO_SOT_SMD:SOT-23-6',
            {'1': 'USB_CON_N', '6': 'USB_DN', '3': 'USB_CON_P', '4': 'USB_DP', '2': 'GND', '5': 'VBUS'}, 110, 30)],
         [R('R1', '5.1k 1%', 'CC1', 'GND'), R('R2', '5.1k 1%', 'CC2', 'GND'), TVS('D2', 'CC1'), TVS('D3', 'CC2'),
          dict(ref='D1', lib='Device:D_Zener', val='SMF5.0A', fp='Diode_SMD:D_SMF',
               pins={'1': 'VBUS', '2': 'GND'}, tipo='h')], (72, 50)),
        ('Detección de fuente USB-C ≥ 1,5 A',
         'Alimentado desde VBUS: funciona con el equipo apagado y no gasta batería.\n'
         'CC > 0,66 V: SRC_N = 0, EN2 = 1, EN1 = 0 (límite por ILIM). Si no: EN1 = 1, EN2 = 0 (500 mA).',
         206, 14, 202, 130,
         [U('U2', 'Comparator:LMV393', 'TLV7042DGKR', 'Package_SO:MSOP-8_3x3mm_P0.65mm',
            {'2': 'CC1', '3': 'VREF_CC', '1': 'SRC_N'}, 30, 30, 1),
          U('U2', 'Comparator:LMV393', 'TLV7042DGKR', 'Package_SO:MSOP-8_3x3mm_P0.65mm',
            {'6': 'CC2', '5': 'VREF_CC', '7': 'SRC_N'}, 95, 30, 2),
          U('U2', 'Comparator:LMV393', 'TLV7042DGKR', 'Package_SO:MSOP-8_3x3mm_P0.65mm',
            {'8': 'VBUS_F', '4': 'GND'}, 145, 30, 3),
          U('U3', 'Reference_Voltage:LM4040DBZ-2.5', 'LM4040D25FTA', 'Package_TO_SOT_SMD:SOT-23',
            {'1': 'VREF_2V5', '2': 'GND', '3': 'NC'}, 172, 30)],
         [R('R3', '100', 'VBUS', 'VBUS_F'), C('C1', '1u 16V', 'VBUS_F'), R('R4', '4.7k', 'VBUS_F', 'VREF_2V5'),
          R('R5', '28.0k 1%', 'VREF_2V5', 'VREF_CC'), R('R6', '10.0k 1%', 'VREF_CC', 'GND'),
          C('C2', '100n', 'VREF_CC'), R('R7', '100k', 'VBUS_F', 'SRC_N'),
          R('R8', '100k', 'VBUS_F', 'CHG_EN2'), Q('Q1', NFET, '2N7002', 'SRC_N', 'GND', 'CHG_EN2'),
          Q('Q2', NFET, '2N7002', 'CHG_EN2', 'GND', 'USB_1A5_N'), R('R9', '100k', '3V3_D', 'USB_1A5_N')], (4, 62)),
        ('Cargador con camino de potencia',
         'ISET: 890/1,1k = 0,81 A. ILIM: 1610/1,18k = 1,36 A (máx. 1,46 A).\n'
         'TMR: 10·48·56k = 7,5 h. NTC B = 3950: corta la carga a ≈ 3 y 47 °C.',
         12, 130, 190, 112,
         [U('U4', 'Battery_Management:BQ24074RGT', 'BQ24074RGTR',
            'Package_DFN_QFN:VQFN-16-1EP_3x3mm_P0.5mm_EP1.6x1.6mm',
            {'1': 'NTC', '2': 'VBAT', '3': 'VBAT', '4': 'GND', '5': 'CHG_EN2', '6': 'SRC_N', '7': 'PGOOD_N',
             '8': 'GND', '17': 'GND', '9': 'CHG_N', '10': 'VOUT', '11': 'VOUT', '12': 'ILIM', '13': 'VBUS',
             '14': 'TMR', '15': 'NC', '16': 'ISET'}, 42, 42)],
         [R('R10', '1.18k 1%', 'ILIM', 'GND'), R('R11', '1.10k 1%', 'ISET', 'GND'),
          R('R12', '56k 1%', 'TMR', 'GND'), C('C3', '4.7u 25V', 'VBUS', fp=C5),
          C('C4', '10u 25V', 'VOUT', fp=C5), C('C5', '10u 25V', 'VBAT', fp=C5),
          R('R13', '100k', '3V3_D', 'PGOOD_N'), R('R14', '100k', '3V3_D', 'CHG_N')], (86, 18)),
        ('Celda 18650, polaridad invertida y medición',
         'Q3 en el retorno de la celda. Con la celda invertida, Q4 mantiene Q3 cortado\n'
         'aunque haya USB conectado (un solo P-MOSFET no protege en ese caso).',
         206, 148, 202, 94,
         [U('J2', 'Connector_Generic:Conn_01x02', 'CELDA 18650', 'Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical',
            {'1': 'VBAT', '2': 'CELDA_N'}, 30, 26),
          U('J3', 'Connector_Generic:Conn_01x02', 'NTC 10k B3950', 'Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical',
            {'1': 'NTC', '2': 'GND'}, 30, 42)],
         [Q('Q3', NFET, 'AO3400A', 'GATE_POL', 'GND', 'CELDA_N'), Q('Q4', NFET, '2N7002', 'DET_INV', 'GND', 'GATE_POL'),
          R('R15', '1k', 'VBAT', 'GATE_POL'), R('R16', '100k', 'CELDA_N', 'DET_INV'),
          dict(ref='D4', lib='Device:D', val='S1A', fp='Diode_SMD:D_SMA',
               pins={'1': 'VBAT', '2': 'GND'}, tipo='h'),
          R('R17', '1M 1%', 'VBAT', 'VBAT_SENSE'), R('R18', '1M 1%', 'VBAT_SENSE', 'GND'),
          C('C6', '100n', 'VBAT_SENSE')], (48, 20)),
    ]),
    ('encendido', 'Encendido, reguladores y reloj', [
        ('Encendido con enclavamiento',
         'S1 baja la compuerta de Q5 por D5; el firmware la sostiene con POWER_HOLD.\n'
         'R21-C23 (4,7 s) sostienen el encendido ≥ 1,3 s durante un reinicio. JP1 cerrado: siempre encendido (banco).\n'
         'D6 aísla el ESP32 del nodo del pulsador, que puede estar a la tensión de la celda.',
         12, 14, 396, 88,
         [], [Q('Q5', PFET, 'AO3401A', 'GATE_PWR', 'VOUT', 'VSYS'), Q('Q6', NFET, '2N7002', 'HOLD_G', 'GND', 'PWR_ON_N'),
              R('R19', '100k', 'VOUT', 'GATE_PWR'), C('C7', '100n', 'VOUT', 'GATE_PWR'),
              R('R20', '1k', 'GATE_PWR', 'PWR_ON_N'), R('R21', '1M', 'HOLD_G', 'GND'), R('R45', '1k', 'POWER_HOLD', 'HOLD_G'),
              C('C23', '4.7u 25V', 'HOLD_G', fp=C5),
              dict(ref='JP1', lib='Jumper:SolderJumper_2_Open', val='BANCO', fp='Jumper:SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm',
                   pins={'1': 'PWR_ON_N', '2': 'GND'}, tipo='h'),
              R('R22', '100k', '3V3_D', 'BTN_PWR_N'),
              dict(ref='D5', lib='Device:D_Schottky', val='BAT54H', fp='Diode_SMD:D_SOD-123F',
                   pins={'1': 'PULSADOR', '2': 'PWR_ON_N'}, tipo='h'),
              dict(ref='D6', lib='Device:D_Schottky', val='BAT54H', fp='Diode_SMD:D_SOD-123F',
                   pins={'1': 'PULSADOR', '2': 'BTN_PWR_N'}, tipo='h'),
              SW('S1', 'ENCENDIDO', 'PULSADOR'), TVS('D7', 'PULSADOR')], (4, 20)),
        ('Regulador digital 3,3 V', 'Caída ≈ 0,2 V a 450 mA (escalada de 0,475 V máx. a 1 A).', 12, 106, 130, 100,
         [U('U5', 'Regulator_Linear:TLV75733PDBV', 'TLV75733PDBVR', 'Package_TO_SOT_SMD:SOT-23-5',
            {'1': 'VSYS', '3': 'VSYS', '5': '3V3_D', '2': 'GND', '4': 'NC'}, 60, 28)],
         [C('C8', '10u 25V', 'VSYS', fp=C5), C('C9', '10u 25V', '3V3_D', fp=C5)], (20, 52)),
        ('Riel propio del micrófono', 'Filtro RC, LDO de bajo ruido y ferrita (D5.5).', 146, 106, 130, 100,
         [U('U6', 'Regulator_Linear:LP5907MFX-3.3', 'LP5907MFX-3.3/NOPB', 'Package_TO_SOT_SMD:SOT-23-5',
            {'1': 'VMIC_IN', '3': 'VMIC_IN', '2': 'GND', '4': 'NC', '5': 'VMIC_LDO'}, 60, 28)],
         [R('R23', '10', 'VSYS', 'VMIC_IN'), C('C10', '10u 25V', 'VMIC_IN', fp=C5), C('C11', '1u', 'VMIC_LDO'),
          dict(ref='FB1', lib='Device:FerriteBead', val='600R@100MHz', fp=FB,
               pins={'1': 'VMIC_LDO', '2': '3V3_MIC'}, tipo='v'), C('C12', '100n', '3V3_MIC')], (2, 52)),
        ('Reloj de tiempo real', 'El firmware DEBE activar el respaldo por nivel (BSM = 11):\nviene desactivado de fábrica.',
         280, 106, 128, 100,
         [U('U7', 'Timer_RTC:RV-3028-C7', 'RV-3028-C7', 'Package_SON:MicroCrystal_C7_SON-8_1.5x3.2mm_P0.9mm',
            {'7': '3V3_D', '6': 'VBAT_RTC', '5': 'GND', '3': 'I2C_SCL', '4': 'I2C_SDA', '8': 'GND', '1': 'NC',
             '2': 'NC'}, 62, 34)],
         [R('R24', '1k', 'VBAT', 'VBAT_RTC'), C('C13', '100n', 'VBAT_RTC'), C('C14', '100n', '3V3_D'),
          R('R25', '4.7k', '3V3_D', 'I2C_SCL'), R('R26', '4.7k', '3V3_D', 'I2C_SDA')], (2, 58)),
        ('Puntos de prueba, fijación y declaración de alimentaciones', '', 12, 210, 396, 48, [],
         [TPT('TP1', 'VSYS'), TPT('TP2', '3V3_D'), TPT('TP3', '3V3_MIC'), TPT('TP4', 'VBAT'), TPT('TP5', 'GND'),
          FLAG(1, 'VBUS'), FLAG(2, 'GND'), FLAG(3, 'VSYS'), FLAG(4, 'VBUS_F'), FLAG(5, 'VMIC_IN'), FLAG(6, 'VBAT_RTC')]
         + [dict(ref=f'H{i}', lib='Mechanical:MountingHole', val='M3', fp='MountingHole:MountingHole_3.2mm_M3',
                 pins={}, tipo='v') for i in range(1, 9)], (2, 10)),
    ]),
    ('control', 'ESP32-S3 y periféricos', [
        ('Módulo ESP32-S3 (Tabla 5.7)', '', 12, 14, 130, 172,
         [U('U8', 'RF_Module:ESP32-S3-WROOM-1', 'ESP32-S3-WROOM-1-N16R8', 'RF_Module:ESP32-S3-WROOM-1',
            {'1': 'GND', '40': 'GND', '41': 'GND', '2': '3V3_D', '3': 'EN', '27': 'BOOT_N', '39': 'VBAT_SENSE',
             '38': 'POWER_HOLD', '4': 'BTN_PWR_N', '5': 'CHG_N', '6': 'PGOOD_N', '7': 'USB_1A5_N',
             '12': 'BTN_MEDIR', '17': 'TFT_DC', '18': 'TFT_CS', '19': 'TFT_MOSI', '20': 'TFT_SCLK_R',
             '21': 'I2C_SDA', '22': 'TFT_BL', '8': 'I2S_BCLK_R', '9': 'I2S_WS_R', '10': 'I2S_SD',
             '11': 'BTN_CAL', '13': 'USB_DN', '14': 'USB_DP', '23': 'I2C_SCL', '31': 'SD_CMD', '32': 'SD_CLK_R',
             '33': 'SD_D0', '34': 'SD_DET', '35': 'LED_ROJO', '24': 'BTN_MENU', '25': 'LED_VERDE',
             '36': 'UART_RX', '37': 'UART_TX', '15': 'NC', '16': 'NC', '26': 'NC', '28': 'NC', '29': 'NC',
             '30': 'NC'}, 64, 50)],
         [C('C15', '47u 10V', '3V3_D', fp=C6), C('C16', '10u 25V', '3V3_D', fp=C5), C('C17', '100n', '3V3_D'),
          R('R27', '10k', '3V3_D', 'EN'), C('C18', '1u', 'EN'),
          R('R28', '10k', '3V3_D', 'BOOT_N'), SW('S2', 'SERVICIO', 'BOOT_N')], (2, 98)),
        ('Micrófono (vástago)', 'Conector al módulo ICS-43434; GND entre BCLK y SD.\nResistencias serie junto al ESP32.',
         146, 14, 130, 108,
         [U('J4', 'Connector_Generic:Conn_01x06', 'VASTAGO', 'Connector_JST:JST_PH_B6B-PH-K_1x06_P2.00mm_Vertical',
            {'1': '3V3_MIC', '2': 'I2S_WS', '3': 'I2S_BCLK', '4': 'GND', '5': 'I2S_SD', '6': 'GND'}, 34, 30)],
         [R('R29', '33', 'I2S_BCLK_R', 'I2S_BCLK'), R('R30', '33', 'I2S_WS_R', 'I2S_WS'),
          R('R31', '100k', 'I2S_SD', 'GND'), TVS('D8', 'I2S_BCLK'), TVS('D9', 'I2S_WS'), TVS('D10', 'I2S_SD'),
          TVS('D11', '3V3_MIC')], (48, 14)),
        ('microSD (SDMMC, 1 bit)', '', 280, 14, 128, 108,
         [U('J5', 'Connector:Micro_SD_Card_Det2', 'microSD DM3AT', 'Connector_Card:microSD_HC_Hirose_DM3AT-SF-PEJM5',
            {'1': 'SD_D2', '2': 'SD_D3', '3': 'SD_CMD', '4': '3V3_D', '5': 'SD_CLK', '6': 'GND', '7': 'SD_D0',
             '8': 'SD_D1', '9': 'GND', '10': 'SD_DET', '11': 'GND'}, 54, 32)],
         [R('R32', '33', 'SD_CLK_R', 'SD_CLK'), R('R33', '10k', '3V3_D', 'SD_CMD'), R('R34', '10k', '3V3_D', 'SD_D0'),
          R('R35', '10k', '3V3_D', 'SD_D1'), R('R36', '10k', '3V3_D', 'SD_D2'), R('R37', '10k', '3V3_D', 'SD_D3'),
          R('R38', '100k', '3V3_D', 'SD_DET'), C('C19', '10u 25V', '3V3_D', fp=C5), C('C20', '100n', '3V3_D')],
         (2, 52)),
        ('Pantalla TFT 2,8" (módulo de 14 pines)',
         'Módulo MSP2807 soldado directo, con su puente J1 cerrado (VCC = 3,3 V).',
         146, 126, 130, 120,
         [U('J6', 'Connector_Generic:Conn_01x14', 'TFT 2.8 SPI', 'Connector_PinHeader_2.54mm:PinHeader_1x14_P2.54mm_Vertical',
            {'1': '3V3_D', '2': 'GND', '3': 'TFT_CS', '4': 'TFT_RST', '5': 'TFT_DC', '6': 'TFT_MOSI', '7': 'TFT_SCLK',
             '8': 'TFT_LED', **{str(i): 'NC' for i in range(9, 15)}}, 34, 38)],
         [R('R39', '33', 'TFT_SCLK_R', 'TFT_SCLK'), R('R40', '10k', '3V3_D', 'TFT_RST'), C('C21', '100n', 'TFT_RST'),
          Q('Q7', PFET, 'AO3401A', 'BL_G', '3V3_D', 'TFT_LED'), Q('Q8', NFET, '2N7002', 'TFT_BL', 'GND', 'BL_G'),
          R('R41', '10k', '3V3_D', 'BL_G'), R('R42', '100k', 'TFT_BL', 'GND'), C('C22', '10u 25V', '3V3_D', fp=C5)],
         (48, 14)),
        ('Pulsadores y LED bicolor', '', 280, 126, 128, 120,
         [U('D12', 'Device:LED_Dual_AKA', 'LED R/V cátodo común', 'LED_THT:LED_D5.0mm-3',
            {'1': 'LED_A_R', '2': 'GND', '3': 'LED_A_V'}, 92, 98)],
         [SW('S3', 'MEDIR', 'BTN_MEDIR'), TVS('D13', 'BTN_MEDIR'), SW('S4', 'CAL', 'BTN_CAL'), TVS('D14', 'BTN_CAL'),
          SW('S5', 'MENU', 'BTN_MENU'), TVS('D15', 'BTN_MENU'), R('R43', '330', 'LED_ROJO', 'LED_A_R'),
          R('R44', '330', 'LED_VERDE', 'LED_A_V')], (2, 10)),
        ('Puntos de prueba de señales', '', 12, 190, 130, 56, [],
         [TPT('TP6', 'I2S_BCLK'), TPT('TP7', 'I2S_WS'), TPT('TP8', 'I2S_SD'), TPT('TP9', 'UART_TX'),
          TPT('TP10', 'UART_RX'), TPT('TP11', 'EN'), C('C24', '100n', '3V3_D')], (2, 10)),
    ]),
]

# ───────────── lectura de símbolos ─────────────
_txt, USADOS = {}, {}


def bloque(s, i):
    """Expresión entre paréntesis que empieza en i (respeta las comillas)."""
    n, q, j = 0, False, i
    while True:
        c = s[j]
        if q:
            if c == '\\':
                j += 1
            elif c == '"':
                q = False
        elif c == '"':
            q = True
        elif c == '(':
            n += 1
        elif c == ')':
            n -= 1
            if not n:
                return s[i:j + 1]
        j += 1


def simbolo(libid):
    if libid in USADOS:
        return USADOS[libid]
    lib, name = libid.split(':')
    s = _txt.setdefault(lib, open(f'{SYM}/{lib}.kicad_sym', encoding='utf-8').read())
    b = bloque(s, s.index(f'\t(symbol "{name}"\n') + 1)
    e = re.search(r'\(extends "([^"]+)"\)', b)
    if e:
        padre = bloque(s, s.index(f'\t(symbol "{e.group(1)}"\n') + 1)
        hijo = b
        b = padre.replace(f'(symbol "{e.group(1)}', f'(symbol "{name}')
        for m in re.finditer(r'\(property "([^"]+)"', hijo):  # el derivado redefine sus propiedades
            nuevo, k = bloque(hijo, m.start()), b.find(f'(property "{m.group(1)}"')
            if k >= 0:
                b = b.replace(bloque(b, k), nuevo, 1)
            else:
                k = b.index('(symbol "', 10)
                b = b[:k] + nuevo + '\n\t\t' + b[k:]
    cuerpo = b.replace(f'(symbol "{name}"', f'(symbol "{libid}"', 1)
    pines = []
    for m in re.finditer(r'\(symbol "' + re.escape(name) + r'_(\d+)_(\d+)"', b):
        sub = bloque(b, m.start())
        for p in re.finditer(r'\(pin ', sub):
            pb = bloque(sub, p.start())
            x, y, a = map(float, re.search(r'\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)', pb).groups())
            pines.append(dict(nc=pb.startswith('(pin no_connect'), u=int(m.group(1)), x=x, y=y, a=int(a), n=re.search(r'\(number "([^"]+)"', pb).group(1)))
    USADOS[libid] = (cuerpo, pines)
    return USADOS[libid]


# ───────────── escritura ─────────────
def q(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n') + '"'


def g(v):
    return round(round(v / 1.27) * 1.27, 4)


def f(v):
    return f'{v:.4f}'.rstrip('0').rstrip('.')


class Hoja:
    def __init__(s, nombre, ruta):
        s.n, s.ruta, s.o, s.libs, s.k = nombre, ruta, [], {}, 0

    def id(s, *a):
        s.k += 1
        return uid(s.n, s.k, *a)

    def texto(s, t, x, y, tam=1.5, negrita=False):
        s.o.append(f'(text {q(t)} (exclude_from_sim no) (at {f(x)} {f(y)} 0) (effects (font (size {tam} {tam})'
                   f'{" (bold yes)" if negrita else ""}) (justify left top)) (uuid "{s.id("t")}"))')

    def simb(s, d, x, y, rot=0):
        cuerpo, pines = simbolo(d['lib'])
        s.libs[d['lib']] = cuerpo
        un = d.get('unit', 1)
        mios = [p for p in pines if p['u'] in (0, un)]
        uu = uid('comp', d['ref'], un, s.n)
        if d['tipo'] == 'u' and mios:
            rx, ry = x + min(p['x'] for p in mios), y - max(p['y'] for p in mios) - 6.5
            if any(p['a'] == 270 for p in mios):
                rx, ry = x + 2.5 if len(mios) < 4 else x + 8, y - max(p['y'] for p in mios) - 1.5
            vx, vy = rx, ry + 2.2
        elif d['tipo'] == 'h':
            rx, ry, vx, vy = x - 3, y - 5.6, x - 3, y - 3.4
        else:
            o = 6 if d['tipo'] == 'q' else 2.2
            rx, ry, vx, vy = x + o, y - 1.1, x + o, y + 1.3
        oculto = ' (hide yes)'
        pw = d['lib'].startswith('power:')
        s.o.append(
            f'(symbol (lib_id {q(d["lib"])}) (at {f(x)} {f(y)} {rot}) (unit {un}) (exclude_from_sim no) '
            f'(in_bom {"no" if pw or d["ref"][0] in "H" or d["ref"].startswith(("TP", "JP")) else "yes"}) (on_board yes) (dnp no) (uuid "{uu}") '
            f'(property "Reference" {q(d["ref"])} (at {f(rx)} {f(ry)} 0) (effects (font (size 1.27 1.27)) (justify left){oculto if pw else ""})) '
            f'(property "Value" {q(d["val"])} (at {f(vx)} {f(vy)} 0) (effects (font (size 1.1 1.1)) (justify left){oculto if pw or d["ref"].startswith("TP") else ""})) '
            f'(property "Footprint" {q(d["fp"])} (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)){oculto})) '
            f'(property "Datasheet" "" (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)){oculto})) '
            + ' '.join(f'(pin {q(p["n"])} (uuid "{uid(uu, p["n"])}"))' for p in mios)
            + f' (instances (project "{PROY}" (path "{s.ruta}" (reference {q(d["ref"])}) (unit {un})))))')
        return mios

    def red(s, net, x, y, ux, uy, vertical_corto):
        """Tramo de 2,54 mm desde el pin y, al final, la red."""
        L = 2.54
        X, Y = x + ux * L, y + uy * L
        s.o.append(f'(wire (pts (xy {f(x)} {f(y)}) (xy {f(X)} {f(Y)})) (stroke (width 0) (type default)) (uuid "{s.id("w")}"))')
        if net == 'GND':
            rot = {(0, 1): 0, (1, 0): 90, (0, -1): 180, (-1, 0): 270}[(ux, uy)]
            s.gnd = getattr(s, 'gnd', 0) + 1
            s.simb(dict(ref=f'#PWR{s.n[0].upper()}{s.gnd:02d}', lib='power:GND', val='GND', fp='', tipo='v'), X, Y, rot)
            return
        ang = {(1, 0): 0, (-1, 0): 180, (0, -1): 90, (0, 1): 270}[(ux, uy)]
        if vertical_corto and uy:
            ang = 0
        s.o.append(f'(global_label {q(net)} (shape passive) (at {f(X)} {f(Y)} {ang}) (effects (font (size 1.1 1.1)) '
                   f'(justify {"left" if ang in (0, 90) else "right"})) (uuid "{s.id("g")}"))')

    def comp(s, d, x, y):
        x, y = g(x), g(y)
        vistos = {}
        mios = s.simb(d, x, y)
        for p in mios:
            net = d['pins'].get(p['n'])
            if net is None:
                sys.exit(f'{d["ref"]}: pin {p["n"]} sin red')
            X, Y = round(x + p['x'], 4), round(y - p['y'], 4)
            if (X, Y) in vistos:
                if vistos[(X, Y)] != net:
                    sys.exit(f'{d["ref"]}: pines superpuestos con redes distintas en {p["n"]}')
                continue
            vistos[(X, Y)] = net
            if net == 'NC' and p['nc']:
                continue
            if net == 'NC':
                s.o.append(f'(no_connect (at {f(X)} {f(Y)}) (uuid "{s.id("nc")}"))')
                continue
            ux, uy = {0: (-1, 0), 180: (1, 0), 90: (0, 1), 270: (0, -1)}[p['a']]
            s.red(net, X, Y, ux, uy, d['tipo'] != 'u')
        sobran = set(d['pins']) - {p['n'] for p in mios}
        if sobran:
            sys.exit(f'{d["ref"]}: pines inexistentes {sobran}')

    def guardar(s, titulo, num, raiz=''):
        libs = ' '.join(s.libs.values())
        txt = (f'(kicad_sch (version 20231120) (generator "eeschema") (generator_version "8.0") (uuid "{uid("hoja", s.n)}") '
               f'(paper "A3") (title_block (title {q(titulo)}) (date "2026-12-16") (rev "0.1") '
               f'(company "FI-UNER · Especialización en Sistemas Embebidos") (comment 1 "Autor: Andrés Machtey")) '
               f'(lib_symbols {libs})\n' + '\n'.join(s.o) + raiz + '\n)\n')
        open(os.path.join(OUT, (PROY if s.n == 'raiz' else s.n) + '.kicad_sch'), 'w', encoding='utf-8').write(txt)


ANCHO = {'v': 21, 'q': 36, 'h': 40}

os.makedirs(OUT, exist_ok=True)
raiz = Hoja('raiz', '')
idr = uid('hoja', 'raiz')
raiz.texto('Analizador autónomo de ruido por bandas de octava: placa principal', 30, 24, 4, True)
raiz.texto('Borrador 0.1 para revisión. No fabricar sin revisar antes el esquemático y medir el consumo real.', 30, 34, 2)
for i, (arch, titulo, bloques) in enumerate(HOJAS):
    ids = uid('sheet', arch)
    h = Hoja(arch, f'/{idr}/{ids}')
    for (t, nota, bx, by, bw, bh, integrados, sueltos, (sx, sy)) in bloques:
        h.o.append(f'(rectangle (start {bx} {by}) (end {bx + bw} {by + bh}) (stroke (width 0.2) (type dash)) (fill (type none)) (uuid "{h.id("r")}"))')
        h.texto(t, bx + 2, by + 2, 2, True)
        if nota:
            h.texto(nota, bx + 2, by + bh - 3 - 2.2 * (nota.count('\n') + 1), 1.3)
        for d in integrados:
            h.comp(d, bx + d['x'], by + d['y'])
        x, y = bx + sx, by + sy
        for d in sueltos:
            w = ANCHO[d['tipo']]
            if x + w > bx + bw:
                x, y = bx + sx, y + 23
            h.comp(d, x + {'v': 4, 'q': 19, 'h': 20}[d['tipo']], y + 9)
            x += w
    h.guardar(titulo, i + 2)
    X, Y = 30 + i * 110, 60
    raiz.o.append(
        f'(sheet (at {X} {Y}) (size 90 40) (stroke (width 0.2) (type solid)) (fill (color 0 0 0 0)) (uuid "{ids}") '
        f'(property "Sheetname" {q(titulo)} (at {X} {Y - 1} 0) (effects (font (size 2 2)) (justify left bottom))) '
        f'(property "Sheetfile" "{arch}.kicad_sch" (at {X} {Y + 41} 0) (effects (font (size 1.27 1.27)) (justify left top))) '
        f'(instances (project "{PROY}" (path "/{idr}" (page "{i + 2}")))))')
raiz.guardar('Placa principal: índice', 1, f' (sheet_instances (path "/" (page "1")))')
pro = os.path.join(OUT, PROY + '.kicad_pro')
if not os.path.exists(pro):
    json.dump({'meta': {'filename': PROY + '.kicad_pro', 'version': 1}}, open(pro, 'w'))
print('OK', OUT)

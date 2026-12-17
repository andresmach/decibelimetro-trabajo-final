# PCB de la placa principal, borrador 0.1 (16/12/2026)

Placa de 72 × 146 mm y 4 capas: señales y masa / masa / 3,3 V / señales y masa. 128 elementos; los SMD van todos en
la cara frontal. J2 (celda), J3 (NTC) y J4 (micrófono) son pasantes y van en la trasera.
Archivos: `placa_principal/decibelimetro.kicad_pcb`, `placa_v0.1.png`, `vista_placa_v0.1.html` (vista 3D, se abre en el navegador) y `armado_v0.1.pdf`.

**NO PEDIR TODAVÍA:** falta comprobar la pantalla comprada y hacer la revisión independiente.

## Verificado

DRC de KiCad 8: 0 errores, 0 conexiones faltantes y coincidencia con el esquemático. Quedan 5 avisos: 4 de serigrafía
en el borde (USB-C y antena) y 1 de diferencia de la huella del ESP32 con la biblioteca.
El DRC controla geometría y conexiones. No valida el circuito, la temperatura ni la radio.

## Reglas usadas

Pista y separación mínimas 0,2 / 0,15 mm; vías 0,6 / 0,3 mm (0,5 / 0,3 mm bajo el cargador y el LDO). La huella del ESP32
trae vías de 0,2 mm. Celda, 1,2 mm; entrada USB, 0,6 mm; salida del cargador, 0,5 a 0,8 mm.

## Ubicación

- Micrófono y su regulador arriba; antena abajo, con 6 mm de borde sin cobre en todo el ancho y en las 4 capas.
- USB-C a la derecha y microSD a la izquierda (en el Capítulo 5 estaban del mismo lado).
- La celda va detrás de la mitad superior, lejos del cargador.

## A revisar o confirmar

1. **Pantalla: MSP2807 soldado directo (decidido el 16/12/2026).** Según el plano del fabricante coinciden el conector
   (pin 1 a la izquierda visto de frente) y los cuatro agujeros H5 a H8. Se fija con tornillos M3 y separadores de
   2,5 mm. Comprobarlo con el módulo en la mano antes de pedir la placa.
   **Orden de armado:** cerrar el puente J1 del módulo (queda tapado), probar la placa sin pantalla y recién después
   soldarla. Los puntos de prueba del micrófono (TP3, TP6, TP7 y TP8) quedan tapados; luego se mide en J4, por atrás.
   Cortar los pines que sobresalen atrás, cerca de la celda. Quedan 2,54 mm entre placas: nada alto debajo (D4 se movió).
2. **Espesor:** ≈ 37 mm estimados, contra los ≈ 35 mm de las especificaciones. Se resuelve o se acepta con la carcasa.
3. **Disipación del cargador:** 4 vías térmicas al plano de masa; medir la temperatura (PU-HW-06).
4. **Pista del I2S:** ≈ 125 mm dentro de la placa, más el cable del vástago. Verificar la señal (PU-HW-07).
5. **USB D+/D−:** 18 mm, trazados en paralelo sin cálculo de impedancia (USB de 12 Mbit/s).
6. **Vías bajo el pad del cargador:** preguntar al fabricante si las tapa.
8. **Revisión EGM aplicada (17/12/2026, `revision_egm/registro_placa_v0.1.md`):** retención del encendido en el reinicio
   (R45, C23, R21 = 1 MΩ) y puente de banco JP1; LP5907 de TI; sin las 12 vías de 0,2 mm del pad del ESP32 (el
   pad queda a masa por las vías de alrededor); ≥ 0,55 mm entre agujeros (ruteador y bajadas); C24 (100 nF
   3V3–GND) junto al conector del micrófono por el retorno del I2S; BCLK y WS van ahora casi todo por arriba.
   **Pendiente de la revisión:** medir el dorso del MSP2807 (zócalo SD, XPT2046 y 4 pines SD) contra U6, FB1,
   C10–C12 y D8–D11 con 2,54 mm de separación; desoldar los 4 pines SD si vienen puestos.
7. **LDO U5 en SOT-23-5 (17/12/2026):** la versión WSON (TLV75733PDRVR) tenía 2 unidades en JLCPCB. Con 254 mW en el
   peor caso la juntura llega a ≈ 99 °C (231 °C/W JEDEC, 40 °C en el gabinete). Medir en PU-HW-06.

## Regenerar

`generar_pcb.py` ubica y `rutear.py` (con `rutear.cpp`) rutea. Ambos **sobrescriben** su salida: no usarlos después de
editar a mano. La netlist sale de `kicad-cli sch export netlist`. `generar_esquematico.py` reinicia el `.kicad_pro`:
después hay que correr `generar_pcb.py`, que repone las clases de pista.
El paquete para JLCPCB (PDF, listas, gerbers, posiciones y zip) sale de `generar_fabricacion.py`, que toma los
números LCSC de su tabla según el valor del esquemático y aborta si falta alguno.

## Prueba en dos capas (16/12/2026)

Con la misma ubicación y los 3,3 V como pista de 0,4 mm, se rutearon todas las señales. Quedaron por cerrar 2 uniones
de masa. En la zona del ESP32 y la alimentación, la mejor cara de masa cubre el 75 % (en 4 capas, el plano interno cubre
el 94 % y es de una sola pieza). No se adoptó: D5.7 sigue en 4 capas.

## Térmica: ¿disipador o ventilación? (17/12/2026)

Peor caso de PU-HW-06: sala a 35 °C, cargando y midiendo, ≈ 2,1 W dentro del gabinete → ≈ 43 °C adentro.

| Pieza | Disipa | Resistencia térmica | T_J estimada | Límite |
|---|---|---|---|---|
| Cargador U4 (BQ24074), celda a 3,0 V | 1,71 W | 44,5 °C/W (QFN con pad y 4 vías) | ≈ 119 °C | 125 °C: ahí baja solo la corriente de carga |
| Cargador U4, celda a 3,5 V | 1,31 W | 44,5 °C/W | ≈ 101 °C | 125 °C |
| Regulador U5 (TLV75733P), USB conectado | 0,25 W | 231 °C/W (JEDEC) | ≈ 102 °C | 125 °C |
| Regulador U6 (LP5907, micrófono) | < 1 mW | — | ≈ ambiente | — |

Conclusión: **sin disipador y sin ventilador.** Los planos de cobre internos hacen de disipador. Un ventilador
metería ruido en la cabina, justo lo que el equipo mide. El cargador se protege solo: a 125 °C reduce la
corriente y la carga tarda más. El límite real es la **celda** (≈ 45 °C para cargar), y lo cuida el NTC. Ranuras de
ventilación: opcionales, sobre el cargador, a definir con la carcasa. Todo se confirma midiendo en PU-HW-06.

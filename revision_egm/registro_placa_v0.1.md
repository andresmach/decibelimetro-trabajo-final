# Registro de revisión EGM — Placa principal v0.1 (esquemático, PCB y paquete para JLCPCB)

17/12/2026. Revisores sin contexto previo: **T** = técnico de hardware (esquemático, con hojas de datos) ·
**F** = PCB y fabricación (placa, gerbers, BOM y posiciones) · **R** = trazabilidad y evaluador académico.
Material entregado: `revision_egm/placa_v0.1/`. Ningún revisor encontró pines cruzados ni errores de conexión.
DRC y ERC sin errores; BOM y posiciones coinciden 1:1 (99 piezas).

Estado (17/12/2026): el autor aprobó los puntos 1 a 9 y **están aplicados** en el esquemático, la placa y el paquete
de fabricación (ERC 0; DRC 0 errores en KiCad 8 y 10; ≥ 0,55 mm entre agujeros). Quedan abiertos: **3** (confirmar el
stock del RTC al cotizar) y **4** (medir la pantalla en la mano). Los puntos 10 a 19 van al Cap. 5 v0.3. El
micrófono (19) queda para más adelante: el autor posterga la compra del módulo Adafruit.

| # | Cómo se aplicó |
|---|---|
| 1 | R45 = 1 kΩ (IO2 → compuerta de Q6), C23 = 4,7 µF y R21 = 1 MΩ: retención de 1,3–5,6 s; JP1 (abierto) fuerza el encendido |
| 2 | U6 = LP5907MFX-3.3/NOPB de TI (C80670) |
| 3 | Aviso en la guía de pedido (paso 10) |
| 4 | Pendiente en NOTAS_PCB.md (punto 8) y en la guía |
| 5 | Relleno y tapado de vías obligatorio en la guía |
| 6 | La huella del ESP32 se carga sin las 12 vías de 0,2 mm del pad 41 |
| 7 | Ruteador (vía-vía 0,85 mm entre centros), bajadas y vías de costura con ≥ 0,5 mm entre agujeros |
| 8 | C24 = 100 nF 3V3–GND junto al conector del micrófono; BCLK y WS quedaron casi todo arriba |
| 9 | Valores del esquemático = lo que se monta; la lista de JLCPCB sale del esquemático (`generar_fabricacion.py`) |

## Antes de pagar (propuesto aceptar)

| # | Origen | Hallazgo | Cambio propuesto |
|---|---|---|---|
| 1 | T, R | Cualquier reinicio del ESP32 (pánico, watchdog, OTA, esptool) suelta POWER_HOLD y apaga el equipo en ≈ 10 ms; grabar exige tener S1 apretado | Puente de soldadura PWR_ON_N–GND para banco; RC en la compuerta de Q6 que sostenga ≈ 1 s; probar `gpio_hold_en(GPIO2)`; nueva prueba de reinicios; corregir Cap. 4 (pánico) y Cap. 6 (OTA) |
| 2 | T, R | U6 (C5370990) es el TPLP5907 de Tech Public: 51 µVrms contra 6,5 µVrms del LP5907 de TI; D5.5 y RD-03 se apoyan en el de TI | Pedir el LP5907MFX-3.3/NOPB de TI (mismos pines); si no hay, soldarlo a mano |
| 3 | T | RTC U7 (C3019759) con stock 0 en LCSC al revisar | Confirmar en la pantalla de piezas de JLCPCB; si falta, encargarlo aparte |
| 4 | F, R | Pantalla MSP2807: trae zócalo SD, XPT2046 y 4 pines SD en su dorso; con 2,54 mm pueden chocar con U6, FB1, C10–C12, D8–D11 | Medir el módulo en la mano; desoldar los 4 pines SD o agregar agujeros; si el zócalo cae sobre esa zona, mover piezas o subir la separación |
| 5 | F | Pasta del pad central de U4 sobre 4 vías abiertas: la soldadura se va por las vías (peor disipación) | *Epoxy filled & capped* obligatorio en la guía, o correr las ventanas de pasta |
| 6 | F | 12 agujeros de 0,2 mm en el pad del ESP32; la guía dice 0,3 mm | Quitar esas vías de la huella (el pad sigue unido a masa) o declarar 0,2 mm al cotizar |
| 7 | F | 3 pares de vías de distinta red a 0,46–0,49 mm (JLCPCB pediría 0,5 mm, a confirmar) | Separarlas 0,05 mm |
| 8 | F | I2S de 73–82 mm por la cara inferior sobre el plano de 3,3 V, sin capacitor a masa cerca | Pasar los tramos largos a la cara superior (sobre masa) o agregar 100 nF 3V3–GND junto a las vías |
| 9 | T, F, R | Esquemático desactualizado respecto de lo que se monta (SD05C, 25 V, 10 V, TPLP5907) | Actualizar valores en el esquemático; regenerar PDF y BOM |

## Para el Cap. 5 v0.3 y otros documentos (propuesto aceptar)

| # | Origen | Hallazgo | Cambio propuesto |
|---|---|---|---|
| 10 | R | El corte de batería se define sobre VSYS, pero el ADC mide VBAT | Redefinir el corte sobre VBAT (rehacer ec. 1 y resumen_hw §3; Cap. 4) |
| 11 | R | PU-HW-04 (≤ 30 mV) no se alcanza con divisor al 1 % sin calibrar | Calibración de dos puntos por equipo o resistencias al 0,1 % |
| 12 | R | Numeración de conectores y cable del vástago distintos entre Cap. 5, Fig. 5.1 y esquemático | Adoptar la del esquemático (J2 celda, J3 NTC, J4 vástago); fijar pines de J4; L/R se fija en la placa del micrófono |
| 13 | R | Fuga con el equipo apagado a 50 °C por D5/D6 Schottky hacia la compuerta de Q5 | Calcular con fugas máximas; evaluar diodos de silicio de baja fuga; caso en PU-HW-03 y EN-12 |
| 14 | R | Faltan puntos de prueba (VOUT, VBUS, EN1/EN2, TS, POWER_HOLD, más masas); los del micrófono quedan bajo la pantalla | Agregar TP en la placa; medir el micrófono en J4 |
| 15 | R | Faltan pruebas para lo nuevo: retroiluminación vs PWM, RTC de respaldo, reinicios, SD05C en I2S, T_J del LDO, microSD en caliente | Agregar a la Tabla 5.12 |
| 16 | T | Celda descargada conectada con USB presente: posible competencia Q3/Q4 | Caso en PU-HW-08 |
| 17 | R | Espesor (39 mm con la carcasa), masa, Fig. 5.4 (USB-C y microSD en lados opuestos), costos y fabricación en JLCPCB desactualizados | Cap. 5 v0.3: secciones de esquemático, PCB, fabricación, carcasa y lista de verificación de E4; Tablas 5.3, 5.7, 5.8, 5.10, 5.12; anteproyecto (costos) |
| 18 | R | Cifras térmicas distintas (99 / 102 °C) y la regulación térmica del cargador puede alargar la carga sobre 4 h | Unificar en 43 °C dentro del gabinete; RD-08 de carga verificado a 25 °C o incluido en EN-07 |
| 19 | R, T | Micrófono: ICS-43434 discontinuado; el módulo comercial no trae los filtros de D5.5 | Decisión del autor (ver resumen); declarar qué cubre el prototipo |

## Menores (propuesto aceptar)

Serigrafía a 1,0 mm / 0,15 mm (F) · guía: orden de capas, cobre 1/0,5 oz, tipo de armado (F) · ILIM 1,5 → 1,36 A en
el script (R) · autonomía 9,0 → 8,7 h en Cap. 4 (R) · documentar microSD solo en 1 bit y pull-ups internos de
pulsadores (T) · piezas_jlcpcb_borrador.csv: U5 hecho, R10/R11 confirmadas (R) · vías de U4 en la guía (R).

## No incorporados o diferidos

| Origen | Hallazgo | Motivo |
|---|---|---|
| F | Choque de J4 y de las tuercas de la pantalla con la celda | Resuelto con la carcasa v0.1: portapila en X 20–42, Y 9–87 de la placa; `verificar_carcasa.py` da 0 interferencias |
| F | Bordes de transporte de JLCPCB por piezas al borde | Lo decide JLCPCB en la cotización; revisar que no caigan bajo la antena |
| F | Giros en JLCPCB | Sin fuente confiable; se revisan en la vista previa con *Confirm Parts Placement* |
| F | R5, R10, R11 por valores básicos (ahorro ≈ USD 9) | Fijan ILIM, ISET y la referencia de CC; no se cambian por USD 9 |
| T | Margen del umbral de CC de 7 mV | Cumple; solo informado |
| T, F | Fuga del SMF5.0A con VBUS alto | Despreciable; queda para la revisión de Víctor |
| R | MSP2806 (sin táctil) en lugar del MSP2807 | Se decide al comprar; el pinout de los 8 primeros pines es el mismo |

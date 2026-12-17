# PCB de la placa principal, borrador 0.1 (16/12/2026)

Placa de 72 × 146 mm y 4 capas: señales y masa / masa / 3,3 V / señales y masa. 124 componentes; los SMD van todos en
la cara frontal. J2 (celda), J3 (NTC) y J4 (micrófono) son pasantes y van en la trasera.
Archivos: `placa_principal/decibelimetro.kicad_pcb`, `placa_v0.1.png` (vistas) y `armado_v0.1.pdf`.

**NO PEDIR TODAVÍA:** falta confirmar la pantalla y hacer la revisión independiente.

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

1. **Pantalla:** orden de los 14 pines, sentido (pin 1 a la izquierda, visto de frente), medidas y perforaciones. Si el
   conector del módulo queda espejado, se invierte la alimentación. El contorno de 50 × 86 mm es un supuesto.
2. **Espesor:** con un zócalo de bajo perfil (5 mm) el equipo ronda los 36 a 38 mm, contra los ≈ 35 mm de las
   especificaciones. Un zócalo común de 8,5 mm suma más. Opciones: soldar el módulo o aceptar el espesor.
3. **Disipación del cargador:** 4 vías térmicas al plano de masa; medir la temperatura (PU-HW-06).
4. **Pista del I2S:** ≈ 125 mm dentro de la placa, más el cable del vástago. Verificar la señal (PU-HW-07).
5. **USB D+/D−:** 18 mm, trazados en paralelo sin cálculo de impedancia (USB de 12 Mbit/s).
6. **Vías bajo el pad del cargador y del LDO:** preguntar al fabricante si las tapa.

## Regenerar

`generar_pcb.py` ubica y `rutear.py` (con `rutear.cpp`) rutea. Ambos **sobrescriben** su salida: no usarlos después de
editar a mano. La netlist sale de `kicad-cli sch export netlist`. `generar_esquematico.py` reinicia el `.kicad_pro`:
después hay que correr `generar_pcb.py`, que repone las clases de pista.

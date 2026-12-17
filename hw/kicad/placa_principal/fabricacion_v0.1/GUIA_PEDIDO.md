# Pedido de la placa principal, v0.1 (borrador, 17/12/2026)

**No pagar todavía.** Antes: revisión de Víctor (protección inversa de la celda, cargador, antena y el cambio
PESD5V0S1BA → SD05C) y verificación con EGM. Los archivos salen de `decibelimetro.kicad_pcb` (DRC sin errores en
KiCad 8 y 10, sin diferencias con el esquemático).

## Archivos

| Archivo | Para qué |
|---|---|
| `gerber_decibelimetro_v0.1.zip` | Placa: 4 capas de cobre, máscaras, serigrafía, pasta, contorno y perforaciones |
| `bom_jlcpcb.csv` | Lista de piezas que suelda JLCPCB: 37 líneas, 99 piezas, todas en la cara superior |
| `posiciones_jlcpcb.csv` | Posición y giro de cada pieza (coordenadas de KiCad, en mm) |
| `armado_v0.1.pdf` | Plano de armado: contorno de cada pieza con su referencia |
| `soldar_a_mano.md` | Lo que no suelda JLCPCB y lo que se compra aparte |
| `gerber/` | Los mismos archivos de la placa, sueltos, para revisarlos |

## Opciones en jlcpcb.com (PCB + PCB Assembly)

1. Subir `gerber_decibelimetro_v0.1.zip`. Debe detectar **72 × 146 mm y 4 capas**.
2. **Base Material:** FR-4. **Layers:** 4. **Dimensions:** las detecta. **PCB Qty:** 5 (o 10).
3. **PCB Thickness:** 1,6 mm. **Impedance control:** no (el USB es de 12 Mbit/s). **Layer stackup:** el estándar
   que ofrece (JLC04161H-7628 o el que proponga por defecto).
4. **Via covering:** *Epoxy filled & capped* si el costo es razonable (vías bajo el pad del cargador U4);
   si no, *Tented*.
5. **Surface finish:** HASL sin plomo alcanza; ENIG es mejor para el QFN del cargador y el conector USB-C.
6. **Mark on PCB:** *Remove mark* (o *Specify location*: no hay lugar libre marcado; elegir quitarlo).
7. **Min via hole / track:** la placa usa vías de 0,3 mm y pistas de 0,2 mm o más: no hay recargo.
8. **PCB Assembly:** activar. **Assembly side:** Top side. **PCBA Qty:** 5 (o las que se quieran armar).
   **Tooling holes:** *Added by JLCPCB*. **Confirm Parts Placement:** **Yes** (un ingeniero revisa los giros).
9. Subir `bom_jlcpcb.csv` y `posiciones_jlcpcb.csv`. Si pregunta columnas: Comment, Designator, Footprint,
   LCSC Part # / Designator, Mid X, Mid Y, Layer, Rotation.
10. En la pantalla de piezas, comprobar que las 37 líneas quedan con pieza y sin faltantes de stock.
11. **En la vista previa (paso clave):** revisar que cada pieza quede sobre su huella y con el pin 1 en su lugar.
    Mirar sobre todo: **U4** (BQ24074, QFN), **U5** (regulador, SOT-23-5), **U2** (comparador, MSOP-8),
    **U7** (RTC), **U8** (ESP32, antena hacia el borde inferior), **J1** (USB-C, hacia el borde derecho),
    **J5** (microSD), los SOT-23 (Q1 a Q8, U3) y los diodos (marca del cátodo). Si alguno está girado, corregirlo en
    la misma pantalla (90° o 180°) y anotarlo acá.
12. Envío: elegir el que incluya los impuestos si lo ofrece. Guardar el presupuesto (PDF) para el informe.

## Datos de la placa

- 72 × 146 mm, 4 capas: señales y masa / masa / 3,3 V / señales y masa.
- Pista mínima 0,2 mm, separación mínima 0,15 mm, vías de 0,5/0,3 mm y 0,6/0,3 mm.
- Antena del ESP32 en el borde inferior, sin cobre debajo.

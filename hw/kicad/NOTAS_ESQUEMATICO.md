# Esquemático de la placa principal, borrador 0.1 (16/12/2026). Canales del protector USB intercambiados para el ruteo

Archivos: `placa_principal/decibelimetro.kicad_pro` (KiCad 8 o posterior), `esquematico_v0.1.pdf` y
`lista_materiales_v0.1.csv`. ERC sin errores ni advertencias. Los pines coinciden con las huellas asignadas.
`generar_esquematico.py` **sobrescribe** los `.kicad_sch`: no volver a correrlo después de editar a mano.

## Cambios respecto del Capítulo 5 v0.2.1 (aprobados el 16/12/2026 y propagados al Cap. 5 v0.2.2)

| Tema | Capítulo 5 | Esquemático | Motivo |
|---|---|---|---|
| Polaridad de la celda (D5.4) | Un P-MOSFET en serie | Q3 y Q4 (N-MOSFET) en el retorno | Con USB conectado, la tensión del cargador encendería el P-MOSFET y lo uniría a la celda invertida |
| Comparador de CC (D5.3) | Uno, alimentado desde OUT | Doble (CC1 y CC2), desde VBUS | La línea activa depende de la orientación del cable; desde VBUS no gasta batería |
| Umbral de 0,66 V | Sin definir | Referencia LM4040 de 2,5 V y divisor | Un divisor directo de VBUS variaría ±10 % |
| ILIM (D5.3) | 1,5 A | 1,36 A típico, 1,46 A máximo (1,18 kΩ) | La tolerancia de K_ILIM superaría 1,5 A; la resistencia mínima es 1,1 kΩ |
| Temporizador de carga | No figura | 56 kΩ: 7,5 h típico | El valor por defecto (5 h) puede cortar la carga de 5,4 h a 500 mA |
| NTC | 10 kΩ, sin curva | 10 kΩ con B = 3950 | Corta a ≈ 47 °C; con B ≈ 3435 cortaría a ≈ 50 °C |
| Respaldo del RTC | Conmuta solo | Igual, pero el firmware debe configurar BSM = 11 | Viene desactivado de fábrica; el modo directo no sirve porque la celda supera 3,3 V |

Con ILIM = 1,36 A la carga a 0,8 A se mantiene mientras el sistema consuma menos de ≈ 0,55 A.

## Por confirmar antes del PCB

- Encendido (EGM 17/12/2026): en un reinicio del ESP32 (pánico, perro guardián, OTA, esptool) IO2 queda en alta
  impedancia. C23 (4,7 µF) con R21 (1 MΩ) mantiene la compuerta de Q6 sobre su umbral (1–2,5 V) entre 1,3 y 5,6 s;
  el ESP32 vuelve a levantar POWER_HOLD en ≈ 0,3–0,5 s. R45 (1 kΩ) limita la corriente del GPIO al cargar C23 y lo
  descarga en ≈ 5 ms para apagar. Verificar en el banco que IO2 no tenga pull-down interno durante el reinicio y
  probar además `gpio_hold_en(GPIO2)`. JP1 (abierto) fuerza el encendido para grabar el módulo virgen.
- U6 es el LP5907 de TI (C80670): el TPLP5907 de LCSC tiene 51 µVrms contra 6,5 µVrms.
- Módulo TFT: elegido el MSP2807, soldado directo (ver `NOTAS_PCB.md`).
- Módulo ICS-43434 elegido y conector desmontable del vástago (J4 es el conector interno).
- Temperatura máxima de carga de la celda comprada (muchas admiten 45 °C y el corte típico es ≈ 47 °C).
- Altura de los pulsadores según la carcasa; S2 (servicio) puede ser más bajo.
- Stock y alternativas de cada componente en el fabricante.
- Protección de celda invertida: ensayar con fuente limitada (PU-HW-08) antes de usar una celda real.

## Fuentes

Hojas de datos leídas: TI BQ2407x (SLUS810N), TLV757P y TLV703x/704x (SLVSE13J); Diodes AP7361C (descartado);
Micro Crystal RV-3028-C7 (manual de aplicación). Los demás valores son de práctica habitual y no se contrastaron.

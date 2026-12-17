# Carcasa, borrador 0.1 (17/12/2026)

Generada por `generar_carcasa.py` (FreeCAD 1.0, sin interfaz). Las piezas salen en `salida/` en STL (para imprimir)
y STEP (para editar). `verificar_carcasa.py` modela lo que va adentro y comprueba que nada choque: hoy **0
interferencias**. Vistas: `vista_carcasa_v0.1.png`.

```bash
flatpak run --filesystem=home --command=FreeCADCmd org.freecad.FreeCAD generar_carcasa.py
flatpak run --filesystem=home --command=FreeCADCmd org.freecad.FreeCAD verificar_carcasa.py
```

## Medidas

- Cuerpo: **80 × 160 × 39 mm** (tapa de 14 mm + fondo de 25 mm). El Cap. 5 estimaba ≈ 35 mm. Los 4 mm de más
  salen de los pulsadores de 9,5 mm (por delante) y del portapila de ≈ 20,5 mm con luz sobre los pines (por detrás).
- Vástago de 100 mm (Ø 12 mm) y cabeza de Ø 24 mm para el módulo del micrófono.
- Volumen impreso ≈ 97 cm³ → **≈ 100 g en PETG** con 3 perímetros y 25 % de relleno (el Cap. 5 presupuesta 105 g).

## Piezas impresas

| Archivo | Cantidad | Orientación de impresión |
|---|---|---|
| `tapa_frontal` | 1 | Cara de la pantalla sobre la cama |
| `cuerpo_trasero` | 1 | Fondo sobre la cama |
| `tecla_*` | 4 | Pestaña sobre la cama |
| `vastago` | 1 | Vertical |
| `cabeza_microfono` y `tapa_cabeza` | 1 + 1 | Base sobre la cama |

PETG, capa de 0,2 mm, 3 perímetros, 25 % de relleno, sin soportes salvo en los cortes laterales (USB-C y microSD).

## Compras

| Pieza | Cantidad | Nota |
|---|---|---|
| Inserto termofijado M3 (Ø 4 mm × 5–6 mm) | 4 | En las columnas de la tapa |
| Tornillo M3 × 35 cabeza cilíndrica | 4 | Desde atrás: fondo → placa → tapa |
| Portapila 18650 simple con cables | 1 | ≤ 77 × 20,5 × 20,3 mm; se fija con cinta de doble faz o precinto |
| Conector GX12 de 6 polos (macho y hembra de panel) | 1 par | Une el vástago; agujero de 12,2 mm en la pared superior |
| Tuerca 1/4"-20 | 1 | Trípode, a presión en su alojamiento hexagonal |
| Cable apantallado de 6 hilos (o 5 + malla) | 0,3 m | Del GX12 al micrófono, por dentro del vástago |
| Pantalla antiviento de espuma (≈ Ø 25–30 mm) | 1 | Sobre la cabeza |
| Tornillos M3 y separadores de 2,5 mm para la pantalla | 4 | Ya en NOTAS_PCB.md |

## Armado

1. Probar la placa sin pantalla; después soldar la pantalla (ver NOTAS_PCB.md).
2. Soldar el LED **a 3,5 mm de la placa** (un separador o un tubito) para que asome en su agujero.
3. Insertos M3 en la tapa con el soldador.
4. Portapila en su marco del fondo; ficha de la celda a J2 y NTC a J3; cable del GX12 a J4.
5. Teclas en sus agujeros de la tapa, placa sobre las columnas, cerrar con los 4 tornillos desde atrás.

## A revisar

1. **El micrófono define la cabeza:** el alojamiento es de 18 × 14 × 5 mm, pensado para un módulo de ≈ 17 × 13 mm.
   Ajustar con el módulo en la mano.
2. **GX12 corrido a X = 54 mm** (no centrado) para no chocar con la ficha de J4. Centrarlo exige mover J4 en la placa.
3. **Leyendas** de los botones (MEDIR, CAL, MENÚ, ENC.): sin grabar; etiqueta o grabado en una versión siguiente.
4. **Ventilación:** sin ranuras. El análisis térmico (NOTAS_PCB.md) no las exige; se agregan si PU-HW-06 lo pide.
5. **Espesor de 39 mm** frente a los ≈ 35 mm del Cap. 5: aceptarlo o bajar a pulsadores de 7 mm y un portapila
   más bajo.
6. Las medidas del vidrio de la pantalla, el portapila, el GX12 y las fichas son supuestas: confirmarlas con las
   piezas compradas antes de imprimir la versión final. Imprimir primero solo la tapa para probar.

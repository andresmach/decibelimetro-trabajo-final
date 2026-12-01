# Registro de revisión EGM — Capítulo 2 (Ingeniería de Software), v0.1 → v0.2

Revisores sin contexto previo:
- T = técnico. Verificó contra los Cap. 4 y 6, el repositorio del prototipo y ESP-IDF 5.4.
- R = trazabilidad. Verificó contra los generadores y el PDF del trabajo práctico.
- A = evaluador académico, docente de IS. Nota tentativa de la v0.1: «muy bueno».

Borrador revisado: `cap2_v0.1.pdf` / `cap2_v0.1.txt`.

## Aceptados e incorporados

| # | Origen | Hallazgo | Cambio |
|---|---|---|---|
| 1 | T, R | CU-11 recalculaba el código sobre el registro guardado, así que un informe impreso alterado con el código intacto daba «Coincide». HU-17, EN-14 y la frase «detecta cualquier cambio» eran falsos. | Se explicita que el auditor compara los datos en papel. El servidor guarda el resumen de cada PDF emitido y detecta automáticamente un PDF alterado. HU-17 y EN-14 se reescribieron con criterios automáticos (a)–(d). |
| 2 | T, R | «No repudio» sin clave; amenaza subestimada: quien es auditado es quien tiene el equipo. | Se quita «no repudio». El servidor pasa a ser la vía normativa: guarda los bytes originales y emite una alarma si una sesión sincronizada cambia. La firma con el periférico DS queda explícita como Won't. |
| 3 | T | Canonicalizar JSON con floats es frágil. | El hash se calcula sobre los bytes que escribe T_STOR, sin reserializar. Niveles en décimas de dB como enteros, textos en UTF-8 y versión del formato. |
| 4 | T | Al registro le faltaban C_b, t_integración, la marca de hora no confirmada y el número de serie. Marcar «informada» modificaba la sesión. | Se agregan los campos y el flujo 6b de CU-02. La emisión del informe va a un índice aparte, así el registro es inmutable. Se agrega CU-11 3a (hora no confirmada). |
| 5 | T | Tamaño de q_stor y quién calcula el código. | Lo calcula T_STOR sobre los bytes escritos y lo devuelve por q_evt. El tamaño de q_stor queda como cambio pendiente en el Cap. 4. |
| 6 | T | El auditor con la clave Wi-Fi obtiene rol de operador. | La Tabla 2.7 vincula cada actor con su rol del Cap. 6. La vía recomendada para el auditor es el servidor. |
| 7 | T, A | CU-02: el punto de extensión estaba antes de guardar, y las precondiciones contradecían los flujos 1a y 1b. | Ahora se guarda (paso 6) antes de mostrar (paso 7). La única precondición es REPOSO. |
| 8 | T, A | Actores marcados como «secundario» de forma fija; límite del sistema ambiguo; faltaba un caso para la sincronización. | El tipo de actor no fija principal o secundario. Se define el límite (equipo + panel). Se agrega CU-12 «Sincronizar sesiones». Los puntos de extensión se muestran en el diagrama. |
| 9 | T, A | El modelo de dominio asociaba la sesión a entidades que cambian, en contra de D2.4. Tenía atributos de diseño y multiplicidades mal ubicadas. | Nueva clase «inmutable» CondicionesAplicadas, compuesta en la sesión, con dependencias «copia de». Veredicto [0..1]. Código como atributo derivado. Se quitan crc32, PIN y FSM. |
| 10 | T, R | Máquina de estados: escrituras en flash en transiciones. Faltaban RESULTADO y ERROR en el rechazo de escrituras, el apagado desde ERROR y la confirmación de la imagen. | La escritura pasa a ser acción de entrada de REPOSO. Se completan esas transiciones y se restituyen las filas del anexo (28). Se agrega el diagrama de estados (Figura 2.6). |
| 11 | T, A | Figura 2.3: dependencias 1 a 1 artificiales; nodo del servidor; rótulos. | Se separa en componentes (Figura 2.4, dependencias entre capas con nota sobre q_evt) y despliegue (Figura 2.5, «device» que contiene un «execution environment» y artefactos). |
| 12 | T | CI: comparar octave_coeffs.h byte a byte; cppcheck MISRA; versión de la imagen; dobles de prueba. | Comparación numérica con tolerancia y %.17g sin fecha. MISRA declarado como cobertura parcial con lista de desviaciones. Imágenes fijadas por digest. -Werror solo en lo propio. Interfaces con dobles de prueba. |
| 13 | T | Vínculo entre el binario firmado y lo validado por la CI. | CONFIG_APP_REPRODUCIBLE_BUILD (verificado en ESP-IDF 5.4, desactiva APP_COMPILE_TIME_DATE). Se comprueba el SHA-256 antes de firmar con espsecure.py y se registra en la línea base. |
| 14 | T, A | MoSCoW contradictorio: RD-11 es Must en la práctica y la OTA era Could; HU-11 no estaba dividida; HU-12 Could iba antes que las Should. | D2.10: OTA pasa a Should y se divide en HU-11a (5) y HU-11b (3). Plan reordenado en 12 sprints; HU-12 va al final. |
| 15 | R | Dependencias del plan frente al Gantt (HU-01 con registro, HU-06 con el PCB, HU-08 y HU-17 con el servidor); «coinciden con los entregables». | El registro pasa a HU-09 (I-3). Las dependencias de HU-06 y HU-17 se declaran en la DoR. Se dice «se sincronizan con» y se explican diciembre, enero y julio. |
| 16 | T | SemVer antes de 1.0. | 0.y.z hasta E6 y 1.0.0 en E7. Un MAYOR nuevo implica /api/v2. |
| 17 | R | Matriz, especificaciones, Tabla 2.8 y columna CU de las historias no coincidían (RD-04, RD-08, Interfaz, Seguridad, Ambiente, HU-02/HU-04 en CU-02). | Fuente única de datos en el generador. La Tabla 2.8 se genera desde las especificaciones. `verificar_consistencia()` corta la generación si hay diferencias; se probó con una mutación. |
| 18 | R | Contradicción en la trazabilidad hacia atrás de HU-13 y HU-05. | HU-13 es técnica pero verifica RD-02. HU-05 proviene del estado ESPERA (Cap. 4). |
| 19 | R | H2.7 acusaba un error que no lo era: los biquad en cascada siguen en el diseño. | H2.7 se limita a la falta del esquema multitasa (D3.3) y de la red. |
| 20 | R | El actor Audiólogo del TP es el «responsable del servicio». | La Tabla 2.2 lo vincula al fonoaudiólogo/a (CU-06) y al interesado «responsable del servicio». |
| 21 | R | Faltaba la asociación fonoaudiólogo–CU-05 en la Figura 2.1. | Agregada. |
| 22 | R | Cambios no declarados respecto del anexo; se habían perdido 5a de CU-02, «Reinicio o», «el PIN no viaja» y filas de la FSM. | Se restituyen. Nueva Tabla 2.23 «Cambios respecto del anexo v0.5». |
| 23 | R | Cambios propuestos incompletos. | Se agregan: Cap. 6 (activo «informe emitido», campos, acceso del auditor), Cap. 3–6 (remitir al Cap. 2), PU-RT-01 → Tabla 2.13, perfil de usuario y horas (+12 h). |
| 24 | R | H2.10 incompleto. | Incluye además «Límites y tolerancias» y «Características físicas» → RD-15 a RD-19. |
| 25 | A | Se citaba ISO/IEC 25010:2023 con la taxonomía de 2011. | Terminología de 2023: capacidad de interacción, ausencia de fallas, coexistencia, etc. Se agrega la fila «Ambiente» y la columna «Fuente». |
| 26 | A | Criterios de IEEE 29148 mezclados entre 2011 y 2018. | Criterios de 2018. H2.10 pasa al criterio «conforme». |
| 27 | A | Faltaban diagramas de comportamiento propios; «Comportamiento» figuraba como sexta vista. | Secuencia de CU-11 (Figura 2.2) y estados (Figura 2.6). Tabla 2.12 con 4+1 vistas. |
| 28 | A | Detalle de diseño dentro de los casos de uso (1013, DMA, VSYS, NVS…). | Se reemplaza por términos del dominio; el detalle queda en «Trazabilidad». |
| 29 | A | Scrum: términos de la Guía 2020, revisión por sprint, Scrumban, modelo en V. | Objetivo del producto y Desarrolladores. Revisión por sprint (grabada) y por incremento con el director. Se nombra Scrumban [16]. El modelo en V se presenta como mapa de niveles de prueba. |
| 30 | A | Faltaban riesgos, estimación, métricas y atributos de los requisitos. | Tabla 2.18 de riesgos, estimación por analogía, métricas y atributos (fuente y estabilidad). |
| 31 | A | El tono hacia el TP lo presentaba como lista de errores. | La sección 2.2 abre con lo que aporta el TP; la Tabla 2.3 pasa a llamarse «Evolución del modelo». |
| 32 | A | Tabla 2.1 con referencias erróneas y «entrevistas» no realizadas. | Corregida; el relevamiento figura como pendiente (tarea 1.1). |
| 33 | A | Bibliografía: [13] y [2] sin citar; faltaban normas IEC; *use-case slice*. | Citas agregadas; nuevas [14] IEC 61260-1, [15] IEC 60942 y [16] Scrumban; *use-case slice* [5]. |
| 34 | A | Extensión: 8 páginas de especificaciones. | El cuerpo conserva CU-02 y CU-11; el resto va al Apéndice 2.A. |
| 35 | A | HU-15 y HU-16 son restricciones. | Se justifican como historias de restricción y también como criterios de la DoD. |
| 36 | A | Portada con jerga interna; corte de palabra en la Tabla 2.5. | Portada «0.2»; columnas reajustadas. |
| 37 | T | Repositorio: 3866 de 3886 archivos generados. | Dato agregado a H2.12. H2.13 se resuelve sin submódulos (D2.7). |
| 38 | T, R | Trazabilidad de «Seguridad» distinta entre la Tabla 2.5 y la matriz; RD-04 → HU-01 débil. | Unificado: I + PU-COM-07. RD-04 queda sin historia, con la justificación. |

## No incorporados o diferidos

| Origen | Hallazgo | Motivo |
|---|---|---|
| A | Capturas de Enterprise Architect | No hay EA en este entorno. Queda pendiente para E1 y el texto lo justifica (figuras reproducibles por script). |
| A | Bocetos (wireframes) de la interfaz | Dependen del relevamiento con fonoaudiólogos/as (tarea 1.1). Pendiente, base de EN-11. |
| T | QR con el registro canónico completo | Con el hash sobre bytes y el resumen del PDF en el servidor alcanza. Un QR de unos 300 B no evita la comparación visual del papel. |
| A | Mover el detalle criptográfico al Cap. 6 | Se resumió, pero se mantiene lo mínimo para justificar CU-11. El protocolo va al Cap. 6 como cambio pendiente. |
| T | Subestado para la confirmación del técnico en CU-01 4b | Se declara que ocurre dentro de CALIBRANDO; no amerita un estado propio. |

## Cambios necesarios en OTROS documentos (pendientes de aprobación del autor)

1. **Anteproyecto**:
   - Auditor/a en «Perfil del usuario previsto» y en los alcances.
   - RD-14 y EN-14.
   - Separar RD-06 y RD-08; numerar RD-15 a RD-19.
   - CU-08 como Should.
   - «Otros requisitos» debe remitir al Cap. 2.
   - Aproximadamente +12 h (tareas 3.6, 5.1 y 2.4).
2. **Capítulo 4**:
   - T_STOR escribe el registro inmutable, calcula el código y lo devuelve por q_evt.
   - Tamaño de q_stor.
   - PU-RT-01 debe remitir a la Tabla 2.13.
   - La convención debe remitir al Cap. 2.
3. **Capítulo 6**:
   - GET /api/v1/sesiones/{id}/verificacion.
   - La sincronización entrega los bytes originales y emite una alarma de integridad (D6.8).
   - Campos de D2.4.
   - Activo «informe emitido» en el modelo de amenazas.
   - Acceso del auditor.
   - PU-COM-13.
   - La convención debe remitir al Cap. 2.
4. **Capítulos 3 y 5**: la convención debe remitir al Cap. 2.
5. **Anexo IS**: se retira (D2.9); los PlantUML se actualizan con CU-11, CU-12 y el auditor.

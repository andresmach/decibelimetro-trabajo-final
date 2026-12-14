#!/usr/bin/env python3
"""Capítulo 2 — Ingeniería de Software: requisitos, casos de uso, historias de usuario, modelado UML,
trazabilidad, gestión ágil y gestión de configuración (v0.2).

Uso (desde anteproyecto/):
  python3 -I scripts/generar_cap2_is.py plantilla/ModeloAnteproyecto.docx figuras capitulos/Cap2_Ingenieria_Software.docx

Figuras: scripts/diagrama_cap2.py. El script verifica la consistencia entre la matriz de trazabilidad, el campo
«Trazabilidad» de cada caso de uso, la Tabla 2.8 y la columna CU de las historias antes de generar el documento.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from docx_xml import P, B, H2, T  # noqa: E402
from cap_common import H1, PB, CAP, KT, Figuras, ensamblar  # noqa: E402

TPL, FIG, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
FIGURA = Figuras(FIG, 'C2')
VERSION = '0.2.1'
W_FIG = 15.5

body = []
add = body.extend

# ═════════════════════ Datos del modelo (fuente única) ═════════════════════
# Campo traz: requisitos · historias · decisiones · pruebas unitarias · ensayos (separados por « · »).
CU = {}


def cu(uid, nombre, actor, prio, **d):
    CU[uid] = dict(nombre=nombre, actor=actor, prio=prio, **d)


cu('CU-01', 'Calibrar instrumento', 'Fonoaudiólogo/a', 'Must',
   act='Fonoaudiólogo/a (o Técnico/a); Calibrador acústico',
   desc='Ajusta el factor de sensibilidad del sistema para que la banda de 1 kHz indique el nivel nominal del calibrador [15].',
   pre='Equipo encendido hace ≥ 5 min (estabilización térmica). Batería > 20 %. Estado REPOSO.',
   trig='El usuario elige «Calibrar» en la pantalla o en el panel web.',
   main='1. El sistema solicita colocar el calibrador y confirma el nivel nominal (94,0 dB por defecto).\n'
        '2. El usuario acopla el calibrador, lo enciende y confirma.\n'
        '3. El sistema reinicia los filtros, descarta 0,5 s y mide durante 5 s la banda de 1 kHz.\n'
        '4. El sistema verifica la estabilidad de la lectura (desvío ≤ 0,2 dB) y calcula el nuevo factor.\n'
        '5. El sistema muestra la corrección aplicada y pide confirmación.\n'
        '6. El usuario confirma; el sistema guarda el factor con fecha y hora en memoria no volátil.',
   alt='4a. Lectura inestable o señal ausente: el sistema informa «Calibrador no detectado» y no modifica el factor.\n'
       '4b. Corrección mayor de ±6 dB: el sistema advierte una posible falla del micrófono y exige la confirmación del Técnico/a.\n'
       '5a. El usuario cancela: se descarta el nuevo factor.',
   post='Factor de calibración vigente y persistente; evento registrado en la microSD.',
   traz='RD-05, RD-10, Interfaz · HU-03, HU-04 · D3.5, D4.3, D6.6 · PU-DSP-03, PU-RT-08, PU-COM-10 · EN-03, EN-11')
cu('CU-02', 'Medir cabina', 'Fonoaudiólogo/a', 'Must',
   act='Fonoaudiólogo/a',
   desc='Mide el L_eq por banda de octava durante el tiempo de integración configurado, guarda la sesión y '
        'muestra el veredicto de la cabina.',
   pre='Estado REPOSO.',
   trig='El usuario presiona «Medir» (botón físico o panel web).',
   main='1. El sistema solicita (opcional) el identificador de la cabina y del operador.\n'
        '2. El usuario coloca el equipo en el punto de medición, cierra la cabina y confirma.\n'
        '3. El sistema espera 3 s para que se disipe el ruido de manipulación y comienza a integrar.\n'
        '4. Cada ≤ 250 ms el sistema actualiza en la pantalla y en el panel los niveles parciales por banda.\n'
        '5. Al cumplirse el tiempo de integración, el sistema ejecuta CU-03 «Evaluar conformidad».\n'
        '6. El sistema guarda la sesión con las condiciones aplicadas (D2.4) y su código de verificación.\n'
        '7. El sistema muestra el veredicto y las bandas que no cumplen, y enciende el LED verde o rojo. '
        '[Punto de extensión «resultado»: CU-05]',
   alt='1a. Calibración vencida: el sistema avisa y permite medir solo en modo «indicativo», que queda marcado en el informe.\n'
       '1b. Piso de ruido no medido: se usa el piso típico de la hoja de datos y la sesión queda marcada.\n'
       '2a. USB conectado: se permite medir; la sesión queda marcada «medida con USB conectado».\n'
       '4a. El usuario detiene la medición: la sesión se guarda como «interrumpida», sin veredicto.\n'
       '4b. Banda saturada: se marca «saturada»; como supera cualquier límite de la norma, no cumple.\n'
       '4c. Batería crítica: el sistema cierra y guarda la sesión y se apaga de forma controlada.\n'
       '4d. Se pierden muestras de audio: la medición continúa y la sesión se marca «con pérdidas», con la cantidad perdida.\n'
       '4e. Se pide guardar calibración, configuración o firmware: se rechaza hasta terminar la medición.\n'
       '5a. Banda cercana al piso de ruido propio: se aplica la regla de piso (CU-03, paso 1a).\n'
       '6a. microSD ausente o con error: la sesión queda en memoria, se avisa al usuario y se reintenta la escritura.\n'
       '6b. Hora no confirmada (reloj sin sincronizar): la sesión queda marcada y no sirve para certificar.',
   post='Sesión inmutable registrada: fecha, cabina, operador, L_eq por banda, veredicto, condiciones aplicadas, '
        'marcas y código de verificación. Queda disponible para el servidor de gestión (CU-12).',
   traz='RD-01, RD-03, RD-04, RD-06a, RD-06b, RD-07, RD-08, RD-09, Interfaz, Ambiente · HU-01, HU-04, HU-05, HU-06 · '
        'D2.4, D3.5, D3.8, D4.2, D4.3, D6.7 · PU-RT-03, PU-RT-06 · EN-04, EN-05, EN-06, EN-07, EN-09, EN-11')
cu('CU-03', 'Evaluar conformidad ISO 8253-1', '(incluido)', 'Must',
   act='— (caso incluido por CU-02)',
   desc='Compara el L_eq de cada banda con la tabla de límites activa [13].',
   pre='Existen 7 valores de L_eq, una tabla de límites seleccionada y el piso de ruido propio por banda (L_piso).',
   trig='Fin del tiempo de integración en CU-02.',
   main='1. Para cada banda, el sistema calcula Δ = L_eq − L_piso; si Δ ≥ 10 dB usa el L_eq sin corrección.\n'
        '2. Para cada banda, el sistema calcula el margen = límite − L_eq.\n'
        '3. Si todos los márgenes son ≥ 0, el veredicto es APTA; si no, NO APTA.\n'
        '4. El sistema identifica la banda de menor margen y la informa.',
   alt='1a. 3 dB ≤ Δ < 10 dB: el sistema resta la energía del piso, evalúa el valor corregido y marca la banda «corregida».\n'
       '1b. Δ < 3 dB: la banda se informa «< L_det» y cumple, porque RD-03 garantiza L_piso ≤ límite − 5 dB.\n'
       '1c. Banda saturada: no cumple.',
   post='Veredicto y márgenes por banda asociados a la sesión.',
   traz='RD-01, RD-02, RD-03 · HU-02 · D3.8 · PU-DSP-01, PU-DSP-02 · EN-01, EN-02, EN-05')
cu('CU-04', 'Ver medición en tiempo real', 'Fonoaudiólogo/a', 'Should',
   act='Fonoaudiólogo/a',
   desc='Permite seguir la medición desde fuera de la cabina con un celular o una PC conectados al Wi-Fi del equipo.',
   pre='Cliente conectado al punto de acceso del instrumento.',
   trig='El usuario abre la dirección del panel en el navegador o escanea el código QR de la etiqueta.',
   main='1. El sistema sirve el panel web.\n'
        '2. El sistema envía el estado y los niveles por banda en cada actualización.\n'
        '3. El panel muestra barras por banda frente al límite y el veredicto.',
   alt='2a. Pérdida de conexión: el panel se reconecta, pide el estado actual y la medición no se ve afectada.\n'
       '2b. Ya hay 4 clientes conectados: el sistema rechaza el quinto indicando «intente más tarde».',
   post='Sin cambios de estado en el instrumento.',
   traz='RD-06c, Interfaz · HU-07 · D6.1, D6.3 · PU-COM-02, PU-COM-03, PU-COM-05, PU-COM-06 · EN-06, EN-11')
cu('CU-05', 'Generar informe de sesión', 'Fonoaudiólogo/a', 'Should',
   act='Fonoaudiólogo/a; Servidor de gestión',
   desc='Produce un informe imprimible de una sesión para adjuntarlo al protocolo audiológico.',
   pre='Existe una sesión finalizada y guardada.',
   trig='El usuario elige «Informe» en el punto «resultado» de CU-02 o en el punto «detalle» de CU-06.',
   main='1. El sistema arma el informe con la cabina, la fecha, el operador, la tabla por banda, los límites, el '
        'veredicto, la calibración aplicada y su vigencia, y las marcas de cada banda y de la sesión.\n'
        '2. El sistema agrega el número de serie, la versión de firmware, el identificador de la sesión y el '
        'código de verificación, en texto y como código QR.\n'
        '3. Si el servidor de gestión está disponible, este genera el PDF y guarda su resumen; si no, el '
        'instrumento sirve una versión HTML imprimible.\n'
        '4. El usuario descarga o imprime el informe.',
   alt='1a. Sesión indicativa o con hora no confirmada: el informe lleva la leyenda «No válido para certificar».\n'
       '1b. Sesión interrumpida: el sistema no emite informe de conformidad, solo un resumen sin veredicto.',
   post='Informe disponible. La emisión se anota en un índice aparte; la sesión no cambia.',
   traz='RD-09, RD-14, Interfaz · HU-08 · D2.2, D2.3 · PU-COM-12 · EN-08, EN-11, EN-14')
cu('CU-06', 'Consultar historial', 'Fonoaudiólogo/a', 'Should',
   act='Fonoaudiólogo/a',
   desc='Lista las sesiones anteriores filtradas por cabina y por fechas.',
   pre='Existen sesiones guardadas.',
   trig='El usuario abre «Historial» en el panel web o en el menú local.',
   main='1. El sistema lista las sesiones (fecha, cabina, veredicto), en páginas.\n'
        '2. El usuario filtra o selecciona una sesión.\n'
        '3. El sistema muestra el detalle por banda. [Punto de extensión «detalle»: CU-05]',
   alt='1a. microSD ausente o con error: el sistema informa el problema y muestra solo la última sesión en memoria.',
   post='Sin cambios.',
   traz='RD-09 · HU-09 · D6.3 · PU-COM-12 · EN-08')
cu('CU-07', 'Configurar instrumento', 'Técnico/a', 'Must',
   act='Técnico/a',
   desc='Ajusta la tabla de límites, el tiempo de integración, la red Wi-Fi (contraseña, canal, potencia), el PIN, '
        'la fecha y hora, el vencimiento de la calibración y las correcciones del micrófono por banda (C_b); '
        'descarga el diagnóstico de fallas.',
   pre='PIN de técnico de 6 dígitos (el PIN no viaja por la red). Estado REPOSO.',
   trig='El técnico entra a «Configuración».',
   main='1. El sistema solicita el PIN y lo valida.\n'
        '2. El técnico modifica los parámetros.\n'
        '3. El sistema valida los rangos (por ejemplo, integración de 10 a 120 s) y pide confirmación.\n'
        '4. El sistema guarda la configuración y registra el cambio.',
   alt='1a. PIN incorrecto 3 veces: bloqueo de 5 min, global y persistente.\n'
       '2a. Cambio de contraseña o canal del Wi-Fi: se aplica al confirmar y los clientes deben reconectarse.\n'
       '3a. Valor fuera de rango: se rechaza indicando el rango válido.',
   post='Configuración nueva vigente y registrada. Las sesiones anteriores no cambian (D2.4).',
   traz='RD-06a, Seguridad · HU-10 · D3.7, D4.8, D6.5 · PU-RT-09, PU-COM-07 · EN-11')
cu('CU-08', 'Actualizar firmware (OTA)', 'Técnico/a', 'Should',
   act='Técnico/a',
   desc='Carga una nueva imagen de firmware por Wi-Fi.',
   pre='Batería > 50 % o USB conectado. Estado REPOSO. PIN de técnico.',
   trig='El técnico sube la imagen desde el panel web.',
   main='1. El sistema recibe la imagen y la escribe en la partición inactiva.\n'
        '2. El sistema verifica la integridad y la firma, y marca la partición como de arranque.\n'
        '3. El sistema reinicia y ejecuta un autodiagnóstico (micrófono, microSD, DSP).\n'
        '4. Si el autodiagnóstico es correcto, confirma la imagen nueva.',
   alt='1a. 30 s sin recibir datos: se abandona la actualización y se vuelve a REPOSO.\n'
       '2a. Imagen corrupta o sin firma válida: se descarta y se mantiene la versión actual.\n'
       '3a. Reinicio o corte durante el autodiagnóstico: el cargador de arranque revierte a la imagen anterior.\n'
       '4a. Falla el autodiagnóstico o no se confirma en 60 s: reversión automática.',
   post='Firmware actualizado o, ante falla, versión anterior intacta. Calibración conservada.',
   traz='RD-11, Seguridad · HU-11a, HU-11b · D4.3, D6.6 · PU-RT-01, PU-RT-05, PU-COM-08 · EN-10')
cu('CU-09', 'Exportar registros', 'Fonoaudiólogo/a', 'Could',
   act='Fonoaudiólogo/a',
   desc='Descarga las sesiones en formato CSV para archivo o análisis.',
   pre='Existen sesiones guardadas.',
   trig='El usuario elige «Exportar» en el panel web.',
   main='1. El usuario selecciona un rango de fechas.\n2. El sistema genera y descarga el CSV.',
   alt='1a. Rango sin datos: el sistema lo informa.',
   post='Archivo CSV descargado; sin cambios en el equipo.',
   traz='RD-09 · HU-12 · D6.3 · PU-COM-12 · EN-08')
cu('CU-10', 'Medir piso de ruido propio', 'Técnico/a', 'Must',
   act='Técnico/a',
   desc='Mide el ruido propio del instrumento en cada banda y lo guarda como límite de detección para la regla de piso de CU-03.',
   pre='PIN de técnico. Micrófono en un recinto aislado o acoplador sellado. Estado REPOSO. Calibración vigente.',
   trig='El técnico elige «Medir piso de ruido» en el menú de servicio.',
   main='1. El sistema pide confirmar que el micrófono está aislado y que el Wi-Fi está en su estado de uso normal.\n'
        '2. El sistema reinicia los filtros, descarta 0,5 s y mide el L_eq de cada banda durante 60 s.\n'
        '3. El sistema compara cada valor con el límite ISO correspondiente y muestra el margen.\n'
        '4. El técnico confirma; el sistema guarda L_piso por banda con fecha.',
   alt='3a. Margen menor que 5 dB en alguna banda: el sistema advierte el incumplimiento de RD-03 y, si el '
       'técnico confirma, guarda el valor y marca el equipo «fuera de especificación».\n'
       '3b. Lectura alta en varias bandas: el sistema sugiere revisar el aislamiento y repetir.',
   post='Piso de ruido por banda vigente y persistente; evento registrado en la microSD.',
   traz='RD-03, Ambiente · HU-14 · D3.2, D3.8 · PU-HW-01 · EN-02, EN-09')
cu('CU-11', 'Verificar informe', 'Auditor/a', 'Should',
   act='Auditor/a; Servidor de gestión',
   desc='Comprueba que un informe emitido corresponde a una sesión registrada, muestra los datos registrados '
        'para compararlos con el informe e indica si la calibración estaba vigente.',
   pre='El auditor tiene el informe (papel o PDF) con número de serie, identificador de sesión y código de '
       'verificación. Accede al servidor de gestión que sincronizó la sesión (vía recomendada) o al equipo, '
       'acompañado por el servicio.',
   trig='El auditor sube el PDF al servidor o escanea el código QR del informe impreso.',
   main='1. El sistema busca la sesión por su identificador.\n'
        '2. El sistema recalcula el código sobre los bytes del registro guardado y lo compara con el del informe.\n'
        '3. El sistema muestra «Coincide» y los datos registrados: fecha, cabina, L_eq y margen por banda, '
        'veredicto, marcas, versión de firmware y fecha y vencimiento de la calibración aplicada.\n'
        '4. El auditor compara los datos mostrados con los del informe impreso.',
   alt='1a. Se subió un PDF al servidor: el servidor compara además el resumen del archivo con el guardado al '
       'emitirlo; cualquier modificación del PDF da «No coincide».\n'
       '1b. Sesión inexistente (otro equipo, microSD reemplazada o sesión no sincronizada): «No registrada aquí», '
       'con el número de serie del equipo o del servidor consultado.\n'
       '2a. El código no coincide: «No coincide», con los datos registrados para identificar la diferencia.\n'
       '3a. Sesión indicativa, con pérdidas, con hora no confirmada o con calibración vencida a la fecha de la '
       'medición: el sistema la destaca como «no válida para certificar».\n'
       '3b. El servidor detectó que el registro cambió en el equipo después de sincronizarse: muestra la alarma.',
   post='Sin cambios en los datos; la consulta se registra.',
   traz='RD-14 · HU-17 · D2.3, D2.4 · PU-COM-13 · EN-14')
cu('CU-12', 'Sincronizar sesiones', 'Servidor de gestión', 'Should',
   act='Servidor de gestión',
   desc='Copia al servidor las sesiones nuevas del equipo para mantener el historial central y permitir la '
        'verificación sin acceso al equipo.',
   pre='El servidor está conectado al punto de acceso del equipo.',
   trig='El servidor se conecta o se cumple su período de consulta.',
   main='1. El servidor pide las sesiones posteriores a su último cursor.\n'
        '2. El sistema entrega las sesiones en páginas, con sus bytes originales y su CRC-32.\n'
        '3. El servidor verifica el CRC-32, guarda los bytes sin modificarlos y avanza el cursor.',
   alt='2a. Corte de la conexión: el servidor reintenta desde su último cursor, sin pérdidas ni duplicados.\n'
       '3a. Una sesión ya sincronizada llega con otro contenido: el servidor conserva la copia original y '
       'registra una alarma de integridad.',
   post='Historial central actualizado; las sesiones del equipo no cambian.',
   traz='RD-09, RD-14 · — · D6.8 · PU-COM-11 · EN-08, EN-14')

HU = [
    ('HU-01', 'Como **fonoaudiólogo/a** quiero **medir la cabina con un solo botón** para verificarla antes de cada sesión sin conocimientos de acústica.',
     'Dado el equipo calibrado y en reposo\nCuando presiono «Medir»\nEntonces la medición termina sola al cumplirse el tiempo configurado y muestra el veredicto.', 'Must', 5, 'CU-02'),
    ('HU-02', 'Como **fonoaudiólogo/a** quiero **ver qué bandas no cumplen y por cuánto** para identificar la fuente de ruido.',
     'Dada una medición NO APTA\nCuando veo el resultado\nEntonces cada banda fuera de límite aparece en rojo con su exceso en dB.', 'Must', 3, 'CU-03'),
    ('HU-03', 'Como **fonoaudiólogo/a** quiero **verificar la calibración con el calibrador al inicio de la jornada** para confiar en la medición.',
     'Dado el calibrador de 94 dB acoplado\nCuando ejecuto «Calibrar»\nEntonces el equipo indica 94,0 ± 0,5 dB y guarda la fecha.', 'Must', 5, 'CU-01'),
    ('HU-04', 'Como **técnico/a** quiero **que el equipo avise si la calibración anual venció** para no emitir informes no válidos.',
     'Dada una calibración de más de 12 meses\nCuando inicio una medición\nEntonces aparece un aviso y el informe queda marcado como «indicativo».', 'Should', 2, 'CU-01, CU-02'),
    ('HU-05', 'Como **fonoaudiólogo/a** quiero **que mi manipulación al cerrar la cabina no afecte la medición** para obtener un valor representativo.',
     'Dado que presioné «Medir»\nCuando cierro la puerta\nEntonces los primeros 3 s no se integran.', 'Should', 1, 'CU-02'),
    ('HU-06', 'Como **fonoaudiólogo/a** quiero **usar el equipo una jornada completa sin cargarlo** para no depender de un enchufe.',
     'Dada la batería al 100 %\nCuando uso el equipo con Wi-Fi activo\nEntonces funciona ≥ 8 h y avisa al llegar al 15 %.', 'Must', 3, 'CU-02'),
    ('HU-07', 'Como **fonoaudiólogo/a** quiero **seguir la medición desde mi celular fuera de la cabina** para no ingresar y alterar el ruido.',
     'Dado mi celular conectado al Wi-Fi del equipo\nCuando abro el panel\nEntonces veo los niveles actualizados cada ≤ 250 ms.', 'Should', 5, 'CU-04'),
    ('HU-08', 'Como **fonoaudiólogo/a** quiero **obtener un informe imprimible** para adjuntarlo al protocolo audiológico.',
     'Dada una sesión finalizada\nCuando elijo «Informe»\nEntonces obtengo un documento con número de serie, fecha, cabina, tabla por banda, límites, veredicto, calibración y código de verificación.', 'Should', 5, 'CU-05'),
    ('HU-09', 'Como **fonoaudiólogo/a** quiero **consultar las mediciones anteriores de una cabina** para ver si empeoró.',
     'Dadas sesiones guardadas\nCuando filtro por cabina\nEntonces veo la lista ordenada por fecha con su veredicto y el L_eq por banda de cada una.', 'Should', 3, 'CU-06'),
    ('HU-10', 'Como **técnico/a** quiero **seleccionar la tabla de límites y el tiempo de integración** para adaptar el equipo a cada condición de la norma.',
     'Dado el PIN de técnico\nCuando cambio la tabla o el tiempo (10–120 s)\nEntonces el cambio queda guardado y registrado, y las sesiones anteriores no cambian.', 'Must', 3, 'CU-07'),
    ('HU-11a', 'Como **técnico/a** quiero **cargar una imagen de firmware por el panel** para corregir errores sin abrir el equipo.',
     'Dada una imagen firmada\nCuando la cargo\nEntonces el equipo la verifica, se actualiza y conserva la calibración; una imagen sin firma válida se rechaza.', 'Should', 5, 'CU-08'),
    ('HU-11b', 'Como **técnico/a** quiero **que el equipo vuelva solo a la versión anterior si la nueva falla** para no dejarlo inutilizado en campo.',
     'Dada una imagen que no supera el autodiagnóstico o un corte durante el arranque\nCuando el equipo reinicia\nEntonces vuelve a la versión anterior con la calibración intacta.', 'Should', 3, 'CU-08'),
    ('HU-12', 'Como **fonoaudiólogo/a** quiero **exportar las sesiones a CSV** para archivarlas.',
     'Dado un rango de fechas con datos\nCuando elijo «Exportar»\nEntonces descargo un CSV con una fila por sesión y una columna por banda.', 'Could', 2, 'CU-09'),
    ('HU-13', 'Como **desarrollador** quiero **pruebas automáticas del banco de filtros** para detectar regresiones en el DSP.',
     'Dado un cambio en el código DSP o en la máscara\nCuando corre la integración continua (PU-DSP-01)\nEntonces cada filtro se verifica contra IEC 61260-1 y el pipeline falla si el margen es negativo.', 'Must', 5, '— (técnica)'),
    ('HU-14', 'Como **técnico/a** quiero **medir y guardar el ruido propio del equipo por banda** para que las bandas cercanas al piso se informen correctamente.',
     'Dado el micrófono en un recinto aislado\nCuando ejecuto «Medir piso de ruido»\nEntonces el equipo guarda el piso de cada banda y avisa si alguna queda a menos de 5 dB del límite.', 'Must', 3, 'CU-10'),
    ('HU-15', 'Como **fonoaudiólogo/a** quiero **guardar el equipo varios meses sin perder la calibración ni los registros** para usarlo de forma esporádica.',
     'Dado el equipo apagado 3 meses a temperatura ambiente\nCuando lo enciendo\nEntonces conserva calibración, configuración y sesiones, y la batería tiene ≥ 50 %.', 'Should', 3, '— (RD-12)'),
    ('HU-16', 'Como **fonoaudiólogo/a** quiero **trasladar el equipo entre servicios sin que se dañe ni se descalibre** para verificar varias cabinas.',
     'Dado el equipo en su estuche\nCuando sufre una caída de 1 m\nEntonces sigue funcionando y la verificación con el calibrador da 94,0 ± 0,5 dB.', 'Should', 2, '— (RD-13)'),
    ('HU-17', 'Como **auditor/a** quiero **comprobar que un informe corresponde a una medición registrada con calibración vigente** para validar el cumplimiento del servicio.',
     'Dado un informe emitido\nCuando subo su PDF al servidor o escaneo su QR\nEntonces veo los datos registrados y la vigencia de la calibración; si el PDF, el identificador o el código fueron alterados, veo «No coincide».', 'Should', 3, 'CU-11'),
]
HU_CU = {h[0]: h[5] for h in HU}
PTS = {p: sum(h[4] for h in HU if h[3] == p) for p in ('Must', 'Should', 'Could')}
TOTAL = sum(PTS.values())

TRZ = [
    ('RD-01', 'CU-02, CU-03', 'HU-01, HU-02', 'PU-DSP-02', 'EN-05'),
    ('RD-02', 'CU-03', 'HU-02, HU-13', 'PU-DSP-01', 'EN-01'),
    ('RD-03', 'CU-02, CU-03, CU-10', 'HU-14', 'PU-HW-01', 'EN-02'),
    ('RD-04', 'CU-02', '—', 'PU-DSP-04', 'EN-04'),
    ('RD-05', 'CU-01', 'HU-03', 'PU-DSP-03, PU-RT-08', 'EN-03'),
    ('RD-06a', 'CU-02, CU-07', 'HU-01, HU-10', 'PU-RT-08', 'EN-06'),
    ('RD-06b', 'CU-02', 'HU-01', '—', 'EN-06'),
    ('RD-06c', 'CU-04', 'HU-07', 'PU-COM-02, PU-COM-03', 'EN-06'),
    ('RD-07', 'CU-02', 'HU-01', 'PU-DSP-02, PU-RT-02 a 04, PU-COM-04', 'EN-06'),
    ('RD-08', 'CU-02', 'HU-06', 'PU-RT-07, PU-HW-02, PU-HW-05', 'EN-07'),
    ('RD-09', 'CU-02, CU-05, CU-06, CU-09, CU-12', 'HU-08, HU-09, HU-12', 'PU-RT-06, PU-COM-11, PU-COM-12', 'EN-08'),
    ('RD-10', 'CU-01', 'HU-03, HU-04', 'PU-COM-10', 'EN-03'),
    ('RD-11', 'CU-08', 'HU-11a, HU-11b', 'PU-RT-01, PU-RT-05, PU-COM-08', 'EN-10'),
    ('RD-12', '— (no funcional)', 'HU-15', 'PU-HW-03, PU-HW-04', 'EN-12'),
    ('RD-13', '— (no funcional)', 'HU-16', '—', 'EN-13'),
    ('RD-14 (prop.)', 'CU-05, CU-11, CU-12', 'HU-08, HU-17', 'PU-COM-13 (prop.)', 'EN-14 (prop.)'),
    ('Interfaz', 'CU-01, CU-02, CU-04, CU-05', 'HU-01, HU-03, HU-07, HU-08', 'PU-COM-05, PU-COM-06', 'EN-11'),
    ('Seguridad', 'CU-07, CU-08', 'HU-10, HU-11a', 'PU-COM-07', '— (inspección)'),
    ('Ambiente', 'CU-02, CU-10', '—', '—', 'EN-09'),
]


def _ids(text, prefix):
    return set(re.findall(prefix + r'-\d+[ab]?', text))


def _seg(uid, i):
    return CU[uid]['traz'].split(' · ')[i]


def _reqs(uid):
    return [t.strip() for t in _seg(uid, 0).split(',')]


def verificar_consistencia():
    errores = []
    filas = {r[0].split(' ')[0]: r for r in TRZ}
    for req, cus, hus, _, _ in TRZ:
        clave = req.split(' ')[0]
        for c in _ids(cus, 'CU'):
            if clave not in _reqs(c):
                errores.append(f'{req}: la matriz cita {c}, pero {c} no cita {clave}')
        for h in _ids(hus, 'HU'):
            hc = HU_CU[h]
            if not hc.startswith('—') and not (_ids(hc, 'CU') & _ids(cus, 'CU')):
                errores.append(f'{req}: {h} (CU {hc}) no corresponde a ningún CU de la fila')
    for uid in CU:
        for r in _reqs(uid):
            if r not in filas or uid not in _ids(filas[r][1], 'CU'):
                errores.append(f'{uid} cita {r}, pero la matriz no vincula {r} con {uid}')
        for h in _ids(_seg(uid, 1), 'HU'):
            if uid not in _ids(HU_CU[h], 'CU'):
                errores.append(f'{uid} cita {h}, pero {h} declara {HU_CU[h]}')
    for h, hc in HU_CU.items():
        for c in _ids(hc, 'CU'):
            if h not in _ids(_seg(c, 1), 'HU'):
                errores.append(f'{h} declara {c}, pero {c} no la cita')
    if errores:
        sys.exit('Inconsistencias de trazabilidad:\n  ' + '\n  '.join(errores))


verificar_consistencia()


def spec(uid):
    d = CU[uid]
    rows = [['##Actores', d['act']], ['##Descripción', d['desc']], ['##Precondiciones', d['pre']],
            ['##Disparador', d['trig']], ['##Flujo principal', d['main']],
            ['##Flujos alternativos y excepciones', d['alt']], ['##Postcondiciones', d['post']],
            ['##Trazabilidad', d['traz']]]
    return [H2(f'{uid} — {d["nombre"]}'), T(None, rows, [2200, 6638], size=17)]


# ═════════════════════ Portada ═════════════════════
add([P('', after=600),
     P('Capítulo 2', size=40, bold=True, align='center', color='1E5E9F', after=120),
     P('Ingeniería de Software', size=36, bold=True, align='center', color='1E5E9F', after=200),
     P('Requisitos, casos de uso, historias de usuario, modelado UML, trazabilidad, gestión ágil y '
       'gestión de configuración', size=28, bold=True, align='center', after=400),
     P('Analizador autónomo de ruido ambiente por bandas de octava para la verificación de cabinas '
       'audiométricas según ISO 8253-1', size=24, align='center', after=1200),
     P('**Autor:** Andrés Machtey', size=24, align='left', after=100),
     P('**Director propuesto:** Esp. Víctor Valotto (FIUNER)', size=24, align='left', after=100),
     P(f'**Versión:** {VERSION} · Diciembre de 2026', size=24, align='left', after=100),
     P('**Material reproducible:** scripts/generar_cap2_is.py (incluye la verificación automática de la '
       'trazabilidad) y scripts/diagrama_cap2.py', size=20, align='left', after=100),
     PB()])

# ═════════════════════ Siglas ═════════════════════
add([H1('Siglas y convenciones'),
     KT(['Sigla', 'Significado', 'Sigla', 'Significado'],
        [['UML', 'Lenguaje unificado de modelado (OMG, v2.5.1)', 'EA', 'Enterprise Architect (Sparx Systems)'],
         ['ERS', 'Especificación de requisitos de software', 'MoSCoW', 'Prioridad: Must / Should / Could / Won\'t'],
         ['INVEST', 'Independiente, negociable, valiosa, estimable, pequeña, verificable', 'DoR / DoD',
          'Definición de «listo para empezar» / de «terminado»'],
         ['SCM', 'Gestión de la configuración del software', 'CI', 'Integración continua'],
         ['SemVer', 'Versionado semántico MAYOR.MENOR.PARCHE', 'PR', 'Pedido de integración (pull request)'],
         ['IADE', 'Verificación por inspección, análisis, demostración o ensayo', 'SUS',
          'Escala de usabilidad del sistema'],
         ['WIP', 'Trabajo en curso (límite del tablero)', 'SHA-256', 'Función de resumen criptográfico de 256 bits']],
        [1300, 3119, 1300, 3118], size=17),
     P('**Identificadores.** RD = requisito cuantificado del anteproyecto (desempeño y demás atributos de '
       'calidad); CU = caso de uso; HU = historia de usuario; EN = ensayo; PU = prueba unitaria (PU-DSP, PU-RT, '
       'PU-HW y PU-COM de los Capítulos 3 a 6); D3.x a D6.x = decisiones de los Capítulos 3 a 6. Este capítulo '
       'agrega los hallazgos **H2.x**, las decisiones **D2.x**, los casos de uso **CU-11** y **CU-12** y las '
       'historias **HU-11a**, **HU-11b** y **HU-17**, y propone el requisito **RD-14**, el ensayo **EN-14**, la '
       'prueba **PU-COM-13** y la numeración **RD-15 a RD-19** (H2.10). «Anexo» remite al Anexo de Ingeniería de '
       'Software v0.5, que este capítulo reemplaza.', size=20)])

# ═════════════════════ 2.1 ═════════════════════
add([H1('2.1 Enfoque del capítulo'),
     P('Este capítulo analiza el proyecto con las herramientas de la **Ingeniería de Software**: la '
       'identificación de interesados y la especificación de requisitos, el modelo de casos de uso, las '
       'historias de usuario, el modelado UML de la estructura y del comportamiento, la trazabilidad hacia la '
       'verificación, la gestión ágil del trabajo y la gestión de la configuración [1]–[4]. Va antes de los '
       'capítulos técnicos porque define **qué** debe hacer el instrumento —verificar que el ruido de una cabina '
       'no supera los límites de ISO 8253-1 [13]— y **cómo se comprueba**; los Capítulos 3 a 6 deciden **cómo** '
       'se hace.'),
     P('El capítulo parte de dos insumos:'),
     B('el **trabajo práctico de la materia**, que modeló «un decibelímetro ISO 8253» con tres actores (técnico, '
       'audiólogo y auditor), seis casos de uso, seis historias de usuario y una arquitectura en capas, como '
       'modelo inicial para replicar en Enterprise Architect;'),
     B('el **Anexo de Ingeniería de Software v0.5**, escrito junto con el anteproyecto y actualizado con las '
       'decisiones de los Capítulos 3 a 6 (10 casos de uso, 16 historias, máquina de estados y matriz de '
       'trazabilidad).'),
     P('Los dos describen el mismo producto en momentos distintos del diseño. La sección 2.2 muestra cómo el '
       'modelo inicial evolucionó; las siguientes presentan un modelo único que reemplaza al anexo (D2.9).'),
     H2('Proceso y productos'),
     KT(['Actividad', 'Técnica', 'Producto en este capítulo', 'Entregable'],
        [['Elicitación', 'Interesados; análisis del trabajo práctico y del prototipo; relevamiento con '
          'fonoaudiólogos/as (tarea 1.1, pendiente)', 'Tablas 2.2 a 2.4', 'E1'],
         ['Especificación', 'Requisitos de calidad cuantificados (RD) y casos de uso; ISO/IEC 25010', 'Tablas 2.5, '
          '2.7 y 2.8; sección 2.4 y Apéndice 2.A', 'E1'],
         ['Validación de requisitos', 'Criterios de ISO/IEC/IEEE 29148:2018', 'Tabla 2.6', 'E1'],
         ['Modelado', 'UML 2.5.1: casos de uso, secuencia, clases, componentes, despliegue, estados', 'Figuras '
          '2.1 a 2.6, Tabla 2.13', 'E1'],
         ['Planificación ágil', 'Historias, puntos, MoSCoW, sprints de dos semanas, riesgos', 'Sección 2.8', 'E1 (plan), E2–E6'],
         ['Trazabilidad y verificación', 'Matriz bidireccional; niveles de prueba; métodos IADE', 'Sección 2.7', 'E1, E6'],
         ['Gestión de configuración', 'Git, SemVer, CI, líneas base y control de cambios', 'Sección 2.9', 'E1–E7']],
        [1900, 3200, 2300, 1437], size=17),
     CAP('Tabla 2.1. Actividades de Ingeniería de Software aplicadas y su lugar en el plan de trabajo.')])

# ═════════════════════ 2.2 ═════════════════════
add([H1('2.2 Del trabajo práctico al modelo del proyecto'),
     P('El trabajo práctico fijó lo esencial del producto: su objetivo, las siete bandas de 125 Hz a 8 kHz, la '
       'comparación con la norma como parte obligatoria de la medición, el historial por cabina y la necesidad '
       'de que un **tercero pueda confiar en el informe**. Este último punto no estaba en el anexo y es la '
       'principal incorporación de este capítulo. La Tabla 2.2 muestra adónde fue a parar cada elemento del '
       'trabajo práctico y la Tabla 2.3 registra cómo evolucionó el modelo al detallarlo.'),
     KT(['Trabajo práctico', 'Modelo del proyecto', 'Observación'],
        [['Actor Técnico (calibra, mide, emite el informe)', 'Fonoaudiólogo/a (mide, calibra en campo, informe) y '
          'Técnico/a (configura, piso de ruido, OTA)', 'Se separan los roles (H2.1)'],
         ['Actor Audiólogo («responsable del servicio»; consulta el historial)', 'Fonoaudiólogo/a para CU-06 en el '
          'equipo; el responsable del servicio es un interesado (Tabla 2.4) que consulta el historial central',
          'El historial lo consulta quien mide; el responsable usa el servidor'],
         ['Actor Auditor / ente', 'Auditor/a', 'Se incorpora (D2.1)'],
         ['Calibrar equipo (fuente de referencia)', 'CU-01 Calibrar instrumento', 'Se agrega el calibrador como actor (H2.5)'],
         ['Medir cabina (bandas de octava)', 'CU-02 Medir cabina', 'Equivalente'],
         ['Comparar contra límites ISO 8253 «include»', 'CU-03 Evaluar conformidad, «include» de CU-02',
          'Equivalente; se agrega la regla de piso de ruido (D3.8)'],
         ['Generar y guardar informe PDF', 'Guardar: paso 6 de CU-02. Informe: CU-05, «extend» de CU-02 y CU-06; '
          'el PDF y su resumen se guardan en el servidor', 'Se separan los dos objetivos (H2.2)'],
         ['Consultar historial de la cabina', 'CU-06 Consultar historial', 'Equivalente'],
         ['Verificar informe de certificación «extend»', 'CU-11 Verificar informe, independiente', 'H2.3'],
         ['—', 'CU-04, CU-07 a CU-10 y CU-12', 'Funciones decididas después (H2.4)'],
         ['HU1 a HU6', 'HU-03, HU-01, HU-02, HU-08, HU-09, HU-17', 'Criterios cuantificados (Tabla 2.9)']],
        [2700, 3500, 2637], size=17),
     CAP('Tabla 2.2. Correspondencia entre el trabajo práctico de la materia y el modelo del proyecto.'),
     KT(['ID', 'Del modelo inicial…', 'Por qué cambia', 'Cómo queda'],
        [['H2.1', 'El técnico calibra, mide y emite el informe', 'El anteproyecto define como usuario primario al '
          'fonoaudiólogo/a, sin formación en acústica, y EN-11 lo evalúa', 'Dos actores con generalización (D2.1)'],
         ['H2.2', '«Generar y guardar informe» relacionado con «Medir» por «include» («el informe incluye la '
          'medición»)', 'Con «include», emitir un informe implicaría volver a medir, y guardar la sesión '
          'parecería opcional', 'Guardar es un paso de CU-02; el informe es un «extend» de CU-02 y CU-06 (D2.2)'],
         ['H2.3', '«Verificar informe» como «extend» de «Generar informe»', 'Lo ejecuta otro actor, en otro '
          'momento y con otro objetivo; no hay punto de extensión en el caso base', 'Caso de uso independiente CU-11 (D2.3)'],
         ['H2.4', 'Seis casos de uso', 'El tiempo real en el celular, la configuración, la OTA, la exportación, el '
          'piso de ruido y la sincronización se decidieron en los Capítulos 3, 4 y 6', 'CU-04, CU-07 a CU-10 y CU-12'],
         ['H2.5', 'Solo actores humanos', 'Las interfaces externas (calibrador, servidor) quedan implícitas',
          'Actores no humanos explícitos'],
         ['H2.6', 'Criterios como «tolerancia definida», «sin pérdida de muestras», «el PDF se genera»', 'No se '
          'pueden convertir en ensayos', 'Dado / Cuando / Entonces con valores (Tabla 2.10)'],
         ['H2.7', 'Arquitectura con «filtros biquad por banda» e interfaces I2S, SPI e I2C', 'Falta el esquema '
          'multitasa (D3.3) y la red del Capítulo 6 (Wi-Fi, HTTP, WebSocket); los biquad en cascada sí se '
          'conservan (D3.1)', 'Figuras 2.4 y 2.5'],
         ['H2.8', 'Historias sin prioridad ni estimación', 'No se pueden planificar iteraciones', 'MoSCoW y '
          'puntos (sección 2.8)']],
        [650, 2700, 3300, 2187], size=16),
     CAP('Tabla 2.3. Evolución del modelo inicial al modelo del proyecto.')])

# ═════════════════════ 2.3 ═════════════════════
add([H1('2.3 Interesados y requisitos'),
     H2('Interesados'),
     KT(['Interesado', 'Interés principal', 'Cómo participa'],
        [['Fonoaudiólogo/a', 'Saber, antes de cada audiometría, si la cabina cumple; equipo simple y portátil',
          'Actor; relevamiento (tarea 1.1); prueba de usabilidad EN-11'],
         ['Técnico/a o ingeniería clínica', 'Calibrar, configurar y mantener; diagnosticar fallas', 'Actor; '
          'revisión de CU-07, CU-08 y CU-10'],
         ['Auditor/a (calidad del servicio o ente acreditador)', 'Confiar en que el informe corresponde a una '
          'medición real con calibración vigente', 'Actor de CU-11; valida el formato del informe'],
         ['Responsable del servicio de audiometría', 'Historial de cabinas; costo; evidencia para auditorías',
          'Usuario del servidor de gestión'],
         ['Director del trabajo final', 'Calidad técnica y cumplimiento del plan', 'Revisión de cada incremento'],
         ['Desarrollador (autor)', 'Código mantenible, verificable y reproducible', 'Dueño del producto y desarrollador']],
        [2400, 3400, 3037], size=17),
     CAP('Tabla 2.4. Interesados del proyecto.'),
     H2('Requisitos funcionales y de calidad'),
     P('El proyecto separa dos clases de requisitos. Los **funcionales** —qué hace el sistema para cada actor— '
       'se especifican como casos de uso (sección 2.4), al estilo de Use-Case 2.0 [5]. Los **de calidad** '
       '—cuán bien lo hace— son los RD-xx del anteproyecto, cuantificados y verificables. La Tabla 2.5 los '
       'clasifica según el modelo de calidad de ISO/IEC 25010:2023 [6], registra su fuente y les asigna un '
       'método de verificación. En Enterprise Architect cada requisito lleva además los atributos de prioridad '
       'y estabilidad: los que provienen de normas (RD-01 a RD-05) son estables; los que provienen del uso '
       '(RD-06, RD-08, RD-09) se revisarán con el relevamiento de la tarea 1.1.'),
     KT(['Requisito', 'Enunciado resumido', 'Característica (ISO/IEC 25010:2023)', 'Fuente', 'Verif.', 'Ensayo'],
        [['RD-01', 'L_eq simultáneo en 7 bandas (125 Hz – 8 kHz)', 'Adecuación funcional (corrección)', 'ISO 8253-1', 'E', 'EN-05'],
         ['RD-02', 'Filtros dentro de IEC 61260-1 clase 2', 'Adecuación funcional (corrección)', 'IEC 61260-1 [14]', 'A + E', 'EN-01'],
         ['RD-03', 'Ruido propio ≥ 5 dB bajo el límite ISO', 'Adecuación funcional (corrección)', 'ISO 8253-1; D3.2', 'E', 'EN-02'],
         ['RD-04', 'Hasta ≥ 100 dB SPL; linealidad ±1,0 dB', 'Adecuación funcional (corrección)', 'IEC 61672-1', 'E', 'EN-04'],
         ['RD-05', 'Exactitud a 1 kHz ±0,5 dB tras calibrar', 'Adecuación funcional (corrección)', 'IEC 60942 [15]', 'E', 'EN-03'],
         ['RD-06a', 'Integración configurable de 10 a 120 s', 'Adecuación funcional (completitud)', 'Usuario', 'D + E', 'EN-06'],
         ['RD-06b', 'Pantalla actualizada cada ≤ 250 ms', 'Eficiencia de desempeño (comportamiento temporal)', 'Usuario', 'A + E', 'EN-06'],
         ['RD-06c', 'Panel web cada ≤ 250 ms; latencia ≤ 300 ms (99 %)', 'Eficiencia de desempeño (comportamiento temporal)', 'Usuario', 'A + E', 'EN-06'],
         ['RD-07', '0 desbordes en 8 h; CPU DSP ≤ 70 %', 'Eficiencia de desempeño (utilización de recursos)', 'Diseño (Cap. 4)', 'A + E', 'EN-06'],
         ['RD-08', 'Autonomía ≥ 8 h; carga ≤ 4 h', 'Eficiencia de desempeño (utilización de recursos)', 'Usuario', 'A + E', 'EN-07'],
         ['RD-09', '≥ 1000 sesiones, sin corrupción ante cortes', 'Fiabilidad (tolerancia a fallas)', 'Usuario', 'E', 'EN-08'],
         ['RD-10', 'Calibración persistente con fecha y vencimiento', 'Adecuación funcional (completitud)', 'Metrología', 'D + E', 'EN-03'],
         ['RD-11', 'OTA con reversión automática', 'Mantenibilidad (modificabilidad); fiabilidad (recuperabilidad)', 'Mantenimiento', 'E', 'EN-10'],
         ['RD-12', 'Guardado −10 a 50 °C; consumo apagado ≤ 100 µA', 'Fiabilidad (ausencia de fallas)', 'Usuario', 'A + E', 'EN-12'],
         ['RD-13', 'Caída de 1 m en el estuche', 'Fiabilidad (ausencia de fallas)', 'Usuario', 'E', 'EN-13'],
         ['RD-14 (prop.)', 'Informe verificable (CU-11)', 'Seguridad (integridad)', 'Auditor/a (trabajo práctico)', 'D + E', 'EN-14 (prop.)'],
         ['Interfaz', 'Punto de acceso propio; panel, historial, informe', 'Capacidad de interacción; compatibilidad', 'Usuario', 'D + E', 'EN-11'],
         ['Ambiente', 'El Wi-Fi y el USB no degradan la medición', 'Compatibilidad (coexistencia)', 'Diseño (Cap. 5 y 6)', 'E', 'EN-09'],
         ['Seguridad', 'WPA2/WPA3, PIN de técnico, OTA firmada', 'Seguridad (confidencialidad, autenticidad)', 'Diseño (Cap. 6)', 'I', '— (+ PU-COM-07)']],
        [1150, 2350, 2350, 1500, 650, 837], size=15, center_cols=(4,)),
     CAP('Tabla 2.5. Requisitos de calidad: característica de ISO/IEC 25010:2023, fuente y método de verificación '
         '(I inspección, A análisis, D demostración, E ensayo).'),
     H2('Validación de los requisitos'),
     P('Cada requisito se revisó con los criterios de ISO/IEC/IEEE 29148:2018 [1] para un requisito individual '
       '(necesario, apropiado, no ambiguo, completo, singular, factible, verificable, correcto y conforme) y para '
       'el conjunto (completo, consistente, factible, comprensible y validable). Los RD-01 a RD-13 son '
       'verificables y tienen un ensayo asociado. Se encontraron tres problemas:'),
     KT(['ID', 'Hallazgo', 'Criterio', 'Tratamiento'],
        [['H2.9', 'RD-06 y RD-08 enuncian dos requisitos cada uno (integración y actualización; autonomía y carga)',
          'Singular', 'RD-06 ya separado en RD-06a (integración), RD-06b (pantalla) y RD-06c (panel web); RD-08a/b en la ERS (D2.5)'],
         ['H2.10', 'Cinco grupos de exigencias del anteproyecto no tienen identificador: «Interfaz», «Ambiente», '
          '«Seguridad», «Límites y tolerancias» y «Características físicas»', 'Conforme (identificación única, '
          'necesaria para la trazabilidad)', 'Numerarlos como RD-15 a RD-19 en la ERS (D2.5); hasta su '
          'aprobación, las tablas usan sus nombres'],
         ['H2.11', 'Ningún requisito pide que un tercero pueda comprobar el informe; el trabajo práctico sí',
          'Completo (conjunto)', 'RD-14 propuesto y CU-11 (D2.3)']],
        [700, 3900, 2000, 2237], size=16),
     CAP('Tabla 2.6. Hallazgos de la validación de los requisitos.'),
     P('**Requisito propuesto RD-14** [FW+SW]: cada informe identifica el equipo (número de serie y versión de '
       'firmware), la sesión y las condiciones aplicadas, y lleva un código de verificación que vincula el '
       'informe con el registro guardado. El servidor de gestión detecta cualquier modificación del PDF emitido '
       'y cualquier cambio de una sesión ya sincronizada. **Ensayo propuesto EN-14:** (a) 20 informes válidos '
       'dan «Coincide» con datos idénticos al informe; (b) 20 informes con identificador o código alterado dan '
       '«No coincide»; (c) 10 PDF con un valor modificado dan «No coincide» en el servidor; (d) una sesión '
       'alterada en la microSD después de sincronizarse genera la alarma de integridad. Criterio: 100 % en cada '
       'caso.')])

# ═════════════════════ 2.4 ═════════════════════
add([PB(), H1('2.4 Modelo de casos de uso'),
     H2('Actores y límite del sistema'),
     P('El **sistema** es el instrumento con su panel web: el firmware y la interfaz que el equipo sirve al '
       'navegador. El servidor de gestión es un sistema externo y opcional que interactúa con él. Que un actor '
       'sea principal o secundario depende de cada caso de uso (Tabla 2.8), no del actor [4].'),
     KT(['Actor', 'Tipo', 'Descripción', 'Rol en el equipo (Capítulo 6)'],
        [['Fonoaudiólogo/a', 'Humano', 'Realiza audiometrías. Verifica la cabina antes de la sesión, calibra en '
          'campo, consulta resultados y obtiene el informe. No necesita formación en acústica.', 'Todos; comandos '
          'de operador (medir, calibrar)'],
         ['Técnico/a', 'Humano', 'Personal técnico o de ingeniería clínica. Hereda los casos del fonoaudiólogo/a y '
          'además configura, mide el piso de ruido y actualiza el firmware.', 'Técnico (PIN de 6 dígitos)'],
         ['Auditor/a', 'Humano', 'Responsable de calidad del servicio o evaluador de un ente acreditador. '
          'Comprueba que un informe corresponde a una sesión registrada.', 'Todos, si tiene la clave Wi-Fi; por '
          'eso la vía recomendada es el servidor'],
         ['Calibrador acústico', 'Dispositivo', 'Fuente de 94 dB SPL a 1 kHz (IEC 60942 [15]).', '—'],
         ['Servidor de gestión', 'Sistema externo', 'Aplicación Python (FastAPI) que sincroniza las sesiones, '
          'mantiene el historial central, genera el PDF y verifica informes.', 'Todos (solo consultas)']],
        [1700, 1300, 3900, 1937], size=16),
     CAP('Tabla 2.7. Actores del sistema y su correspondencia con los roles del protocolo del Capítulo 6.'),
     *FIGURA('cap2_casos_uso.png', W_FIG, 'Figura 2.1. Diagrama de casos de uso (UML 2.5.1).'),
     KT(['ID', 'Caso de uso', 'Actor principal', 'Prioridad', 'Requisitos'],
        [[u, CU[u]['nombre'], CU[u]['actor'], CU[u]['prio'], _seg(u, 0)] for u in CU],
        [900, 2700, 1800, 1000, 2437], size=16, center_cols=(0, 3)),
     CAP('Tabla 2.8. Casos de uso, actor principal, prioridad MoSCoW y requisitos (generada desde las '
         'especificaciones).'),
     H2('Relaciones entre casos de uso'),
     P('Las relaciones siguen la semántica de UML 2.5.1 [3]. **«include»** se usa cuando el caso base **siempre** '
       'ejecuta al incluido: toda medición termina con la evaluación de conformidad (CU-02 → CU-03). '
       '**«extend»** se usa para un comportamiento **opcional** que se inserta en un punto de extensión '
       'declarado del caso base: después de guardar y mostrar el resultado (punto «resultado» de CU-02) o al '
       'ver una sesión (punto «detalle» de CU-06), el usuario puede pedir el informe (CU-05). La verificación '
       '(CU-11) la inicia otro actor, en otro momento y con otro objetivo; por eso es un caso independiente. '
       'Las funciones internas sin actor (filtrar, integrar, calcular el código) no se modelan como casos de '
       'uso: pertenecen al diseño. Los casos usan términos del dominio; el detalle técnico queda en las '
       'decisiones citadas en su campo «Trazabilidad».'),
     H2('Especificación'),
     P('Cada caso se especifica con la estructura de escenarios de Enterprise Architect: precondiciones '
       '(condiciones garantizadas, que el caso no vuelve a comprobar), disparador, flujo principal numerado, '
       'flujos alternativos referidos al paso donde se desvían y postcondiciones [4]. Aquí se presentan el '
       'caso central (CU-02) y el nuevo (CU-11); el resto está en el Apéndice 2.A.')])
add(spec('CU-02'))
add(spec('CU-11'))
add([H2('Verificación del informe (D2.3)'),
     P('La Figura 2.2 muestra las dos vías de verificación. El **código de verificación** son los primeros 64 '
       'bits del resumen SHA-256 de los **bytes del registro tal como T_STOR los escribe**, mostrados como 16 '
       'caracteres hexadecimales en cuatro grupos (por ejemplo, 3F9A-0C27-B4E1-5D8D). Nunca se vuelve a '
       'serializar el registro para calcularlo: el equipo y el servidor resumen los mismos bytes, de modo que '
       'el resultado no depende del formato de los números ni de la biblioteca JSON. El registro guarda los '
       'niveles como enteros en décimas de dB y los textos en UTF-8, e incluye la versión de su formato. El '
       'CRC-32 de D6.3 se mantiene para detectar errores de almacenamiento.'),
     P('El código vincula el informe con su registro y detecta errores al transcribirlo, pero **no prueba por sí '
       'solo que el papel no se alteró**: si alguien cambia un nivel impreso y deja el código, el sistema '
       'responde «Coincide» y muestra los datos registrados, y es la comparación del auditor (paso 4) la que '
       'revela la diferencia. Para un informe digital la verificación es automática: el servidor guarda el '
       'resumen de cada PDF que emite y lo compara con el archivo que sube el auditor.'),
     P('**Modelo de amenazas.** El resumen no usa una clave: quien tenga el equipo puede extraer la microSD y '
       'reescribir un registro con su CRC y su código. Como el servicio auditado es justamente quien tiene el '
       'equipo, la verificación en el equipo no da garantías frente a él. Por eso la **vía normativa es el '
       'servidor**: guarda los bytes originales al sincronizar (CU-12) y, si una sesión ya sincronizada '
       'reaparece con otro contenido, conserva la copia original y emite una alarma. El esquema no ofrece no '
       'repudio. Firmar cada registro con una clave del equipo (por ejemplo, con el periférico de firma digital '
       'del ESP32-S3, verificable con la clave pública) daría esa garantía; queda como **Won\'t** en esta versión '
       'porque exige gestionar una clave por equipo.'),
     *FIGURA('cap2_secuencia.png', W_FIG, 'Figura 2.2. Diagrama de secuencia de CU-11 «Verificar informe».'),
     H2('Registro de sesión inmutable (D2.4)'),
     P('Para que la verificación tenga sentido, una sesión no puede depender de datos que cambian después: si el '
       'técnico cambia la tabla de límites o recalibra el equipo, el informe de una sesión anterior debe seguir '
       'mostrando lo que se aplicó. Por eso cada registro incluye las **condiciones aplicadas**: número de serie '
       'y versión de firmware, corrección y fecha de la calibración, tabla de límites, piso de ruido y '
       'correcciones del micrófono por banda (C_b), tiempo de integración y la marca de hora no confirmada '
       '(Capítulo 6, sección 6.9). Son unos 200 bytes por sesión, despreciables frente a la capacidad de la '
       'microSD (RD-09). Una vez cerrado, el registro no se modifica: la emisión del informe se anota en un '
       'índice aparte, que no entra en el resumen. Esta decisión exige revisar el tamaño de los elementos de '
       'q_stor del Capítulo 4 (3 × 256 B): T_STOR recibe el registro, lo escribe, calcula el código sobre los '
       'bytes escritos y lo devuelve a T_APP por q_evt.')])

# ═════════════════════ 2.5 ═════════════════════
add([PB(), H1('2.5 Historias de usuario'),
     P('Las historias usan el formato «Como ‹rol› quiero ‹objetivo› para ‹beneficio›» [7] y sus criterios de '
       'aceptación se escriben como escenarios Dado / Cuando / Entonces, de modo que cada criterio se pueda '
       'convertir en una prueba. Un caso de uso describe **todos** los escenarios de un objetivo; una historia '
       'es una **porción planificable** de ese objetivo, lo que Use-Case 2.0 llama *use-case slice* [5]. Por eso '
       'un caso puede tener varias historias (CU-02: HU-01, HU-04, HU-05 y HU-06) y hay historias sin caso de '
       'uso: las que expresan restricciones de calidad visibles para el usuario (HU-15 y HU-16, que también '
       'figuran como criterios de la DoD de los incrementos de hardware) y las habilitadoras del desarrollo '
       '(HU-13).'),
     H2('Historias del trabajo práctico'),
     KT(['Trabajo práctico', 'Criterio original', 'Historia', 'Cambio'],
        [['HU1 Calibrar', '«dentro de la tolerancia definida»', 'HU-03', '±0,5 dB (RD-05); el actor pasa a ser el '
          'fonoaudiólogo/a'],
         ['HU2 Medir', '«sin pérdida de muestras»', 'HU-01', 'Medición de un botón; la ausencia de pérdidas se '
          'verifica en RD-07 (0 desbordes en 8 h)'],
         ['HU3 Comparar', '«cumple / no cumple con su margen»', 'HU-02', 'Equivalente; regla de piso de ruido'],
         ['HU4 Informe', '«fecha, lugar, equipo y resultados»; «queda almacenado»', 'HU-08', 'Contenido mínimo con '
          'número de serie y cabina; el PDF y su resumen se guardan en el servidor; el equipo da HTML'],
         ['HU5 Historial', '«se listan las mediciones previas»', 'HU-09', 'Equivalente; filtro por cabina'],
         ['HU6 Verificar', '«muestra identificación, calibración y resultado»', 'HU-17', 'Verificación contra el '
          'registro; detección automática de PDF alterados']],
        [1500, 2400, 1000, 3937], size=16),
     CAP('Tabla 2.9. Historias del trabajo práctico y su versión en el proyecto.'),
     H2('Pila de historias'),
     KT(['ID', 'Historia', 'Criterios de aceptación', 'Prior.', 'Pts', 'CU'],
        [[a, b, c, d, str(e), f] for a, b, c, d, e, f in HU],
        [800, 2900, 3188, 700, 500, 750], size=15, center_cols=(0, 3, 4, 5)),
     CAP(f'Tabla 2.10. Historias de usuario. Puntos de historia en la serie de Fibonacci; total {TOTAL} '
         f'(Must {PTS["Must"]}, Should {PTS["Should"]}, Could {PTS["Could"]}).'),
     P('**Estimación.** Con un solo desarrollador no hay *planning poker*; se estima por analogía con tres '
       'historias de referencia —HU-05 (1 punto: un temporizador), HU-02 (3: lógica y presentación) y HU-01 (5: '
       'integra varios módulos)— y se revisa la estimación al cierre de cada incremento. La prioridad sigue '
       'a los requisitos: HU-11a y HU-11b son **Should** porque RD-11 es un requisito del anteproyecto, y solo '
       'HU-12 (exportar a CSV) es **Could**.'),
     H2('Calidad de las historias (INVEST)'),
     KT(['Criterio', 'Evaluación del conjunto', 'Acción'],
        [['Independiente', 'HU-08 y HU-17 necesitan el registro inmutable, que se construye con HU-09 (registro en '
          'microSD)', 'HU-09 se planifica antes (Tabla 2.17)'],
         ['Negociable', 'Los criterios fijan resultados, no soluciones', '—'],
         ['Valiosa', 'HU-13 no aporta valor directo a un usuario: es habilitadora; HU-15 y HU-16 son restricciones',
          'Se mantienen marcadas como técnica y como restricciones'],
         ['Estimable', 'HU-07 (radio) y HU-11a (OTA) tienen la mayor incertidumbre', 'Re-estimar al cerrar I-2'],
         ['Pequeña', 'La HU-11 original (8 puntos) no entraba en medio sprint', 'Dividida en HU-11a (5) y HU-11b (3)'],
         ['Verificable', 'Todos los criterios tienen un valor o un resultado observable', '—']],
        [1500, 4500, 2837], size=16),
     CAP('Tabla 2.11. Evaluación de las historias con el criterio INVEST [8].'),
     H2('Definición de «listo» y de «terminado»'),
     B('**Lista para empezar (DoR):** tiene criterios con valores, estimación, caso de uso o requisito de origen, '
       'y sus dependencias están disponibles: placa de desarrollo o prototipo (HU-06 necesita el PCB de la '
       'tarea 4.5), calibrador, y servidor de gestión para la parte de HU-17 que lo usa (tarea 5.1).', size=20),
     B('**Terminada (DoD):** integrada en la rama principal mediante un PR; compila sin advertencias en los '
       'componentes propios; pasan las pruebas en el host y la CI; cada criterio tiene prueba automática o un '
       'procedimiento manual documentado si requiere instrumental; la matriz de trazabilidad y el registro de '
       'cambios están actualizados; si toca la medición, se repitió el ensayo afectado (sección 2.9).', size=20)])

# ═════════════════════ 2.6 ═════════════════════
FSM = [['INICIO', 'Autodiagnóstico correcto', 'Cargar configuración y calibración; confirmar la imagen si es nueva', 'REPOSO'],
       ['INICIO', 'Falla de micrófono o DSP', 'Mostrar código de error', 'ERROR'],
       ['REPOSO', 'Calibrar', 'Reiniciar filtros, descartar 0,5 s', 'CALIBRANDO'],
       ['CALIBRANDO', 'Lectura estable (5 s) y confirmación', 'Dejar el factor nuevo pendiente de escritura', 'REPOSO'],
       ['CALIBRANDO', 'Lectura inestable / cancelar', 'Descartar', 'REPOSO'],
       ['REPOSO (entrada)', 'Factor o piso pendiente de escritura', 'Escribir en la partición cal', '(sin cambio)'],
       ['REPOSO', 'Medir', 'Candado de energía; habilitar canal; crear sesión', 'ESPERA'],
       ['ESPERA', 'Fin de 3 s', 'Acumular sin reiniciar filtros', 'MIDIENDO'],
       ['ESPERA', 'Detener', 'Deshabilitar canal', 'REPOSO'],
       ['MIDIENDO', 'Desborde del anillo DMA', 'Contar muestras perdidas; marcar «con pérdidas»', 'MIDIENDO'],
       ['ESPERA, MIDIENDO, CALIBRANDO, MIDIENDO_PISO, RESULTADO, ERROR', 'Pedido de escritura en flash u OTA',
        'Rechazar e informar', '(sin cambio)'],
       ['MIDIENDO', 'Fin del tiempo de integración', 'Evaluar ISO; T_STOR escribe el registro y calcula el código', 'RESULTADO'],
       ['MIDIENDO', 'Detener', 'Guardar sesión interrumpida', 'REPOSO'],
       ['RESULTADO', 'Aceptar / 60 s', 'Deshabilitar canal; liberar candado de energía', 'REPOSO'],
       ['Cualquiera', 'Batería crítica (VSYS ≤ 3,50 V con carga, promedio de 1 s)', 'Cerrar sesión y archivos; liberar POWER_HOLD', 'APAGADO'],
       ['REPOSO, RESULTADO, ERROR', 'Pulsación larga del botón de encendido', 'Cerrar archivos; liberar POWER_HOLD', 'APAGADO'],
       ['Cualquiera', 'Batería baja (≈ 15 %)', 'Aviso en pantalla y en el panel', '(sin cambio)'],
       ['Cualquiera', 'USB conectado / desconectado', 'Informar modo de carga y tiempo estimado', '(sin cambio)'],
       ['REPOSO', 'Medir piso de ruido (técnico)', 'Reiniciar filtros, descartar 0,5 s', 'MIDIENDO_PISO'],
       ['MIDIENDO_PISO', 'Fin de 60 s y confirmación', 'Dejar L_piso pendiente de escritura', 'REPOSO'],
       ['MIDIENDO_PISO', 'Cancelar', 'Descartar', 'REPOSO'],
       ['REPOSO', 'OTA iniciada (técnico)', 'Escribir partición inactiva', 'ACTUALIZANDO'],
       ['ACTUALIZANDO', 'Imagen válida', 'Reiniciar', 'INICIO'],
       ['ACTUALIZANDO', 'Imagen corrupta o firma inválida', 'Descartar; conservar la versión actual', 'REPOSO'],
       ['ACTUALIZANDO', '30 s sin datos', 'Abortar la escritura', 'REPOSO'],
       ['INICIO', 'Imagen pendiente y autodiagnóstico fallido (o sin confirmar en 60 s)', 'Revertir a la imagen anterior; reiniciar', 'INICIO'],
       ['Cualquiera', 'Falla fatal o perro guardián', 'Guardar volcado de memoria; reiniciar', 'INICIO'],
       ['ERROR', 'Reintentar', 'Reiniciar subsistemas', 'INICIO']]

add([PB(), H1('2.6 Modelado UML'),
     P('El modelo se organiza con las vistas «4+1» de Kruchten [9]: los escenarios (casos de uso, la vista «+1») '
       'guían y validan las otras cuatro. La Tabla 2.12 ubica cada diagrama. Las figuras de este capítulo se '
       'generan con scripts para que sean reproducibles; el modelo completo se carga en Enterprise Architect con '
       'el entregable E1 (sección 2.7).'),
     KT(['Vista', 'Pregunta que responde', 'Diagramas UML', 'Dónde'],
        [['Escenarios (+1)', '¿Qué hace el sistema y para quién?', 'Casos de uso; secuencia por escenario',
          'Figuras 2.1 y 2.2'],
         ['Lógica', '¿Qué información maneja y cómo se comporta?', 'Clases (dominio); máquina de estados',
          'Figuras 2.3 y 2.6'],
         ['Desarrollo', '¿Cómo se organiza el código?', 'Componentes y capas', 'Figura 2.4'],
         ['Procesos', '¿Qué corre en paralelo y cómo se comunica?', 'Tareas y secuencia de FreeRTOS', 'Capítulo 4 y '
          'Capítulo 6 (secuencia de la red)'],
         ['Física', '¿Dónde corre cada parte?', 'Despliegue', 'Figura 2.5']],
        [1700, 2900, 2500, 1737], size=17),
     CAP('Tabla 2.12. Vistas del modelo y diagramas que las representan.'),
     H2('Modelo de dominio'),
     P('La Figura 2.3 muestra las entidades que el sistema registra, sin decidir cómo se almacenan. La **Sesión** '
       'es la entidad central: se compone de exactamente siete resultados por banda y de una instancia de '
       '**CondicionesAplicadas**, inmutable, que copia la calibración, el piso de ruido, la tabla de límites y la '
       'configuración vigentes al medir (D2.4). Las dependencias «copia de» indican de dónde salen esos valores; '
       'la sesión no queda asociada a las entidades vivas, que pueden cambiar. El veredicto es opcional porque '
       'una sesión interrumpida no lo tiene. El código de verificación es un atributo derivado (/) de los bytes '
       'del registro, por eso el informe lo repite sin almacenarlo.'),
     *FIGURA('cap2_dominio.png', W_FIG, 'Figura 2.3. Modelo de dominio (diagrama de clases conceptual).'),
     H2('Componentes'),
     P('La Figura 2.4 agrupa los componentes del firmware en capas con dependencias solo hacia abajo. Los eventos '
       'que suben (fin de sesión, comandos del panel) no rompen esa regla porque usan la cola q_evt, una '
       'interfaz que define la capa de aplicación (D4.5). Cada componente se asocia a una tarea de FreeRTOS del '
       'Capítulo 4, lo que conecta la vista de desarrollo con la de procesos. Esta vista actualiza la '
       'arquitectura del trabajo práctico (H2.7).'),
     *FIGURA('cap2_componentes.png', W_FIG, 'Figura 2.4. Componentes del firmware por capas.'),
     H2('Despliegue'),
     P('La Figura 2.5 muestra los tres nodos físicos y los artefactos que ejecuta cada uno. El panel web viaja '
       'embebido en la imagen del firmware y el navegador lo descarga del equipo; el servidor de gestión es '
       'opcional y guarda la copia de las sesiones y los resúmenes de los PDF emitidos.'),
     *FIGURA('cap2_despliegue.png', W_FIG, 'Figura 2.5. Diagrama de despliegue.'),
     H2('Máquina de estados de la aplicación'),
     P('La lógica de aplicación (T_APP) es una máquina de estados finitos (Figura 2.6 y Tabla 2.13). Evoluciona la '
       'del prototipo (IDLE / CALIBRATING / MEASURING) con los estados de error y resultado explícitos, la ESPERA '
       'previa a la medición, el estado de servicio MIDIENDO_PISO y la actualización OTA. Las escrituras en '
       'flash solo ocurren en REPOSO y ACTUALIZANDO (D4.3): la calibración y el piso confirmados quedan '
       'pendientes y se escriben como acción de entrada de REPOSO. La confirmación del técnico que pide CU-01 '
       '(paso 4b) ocurre dentro de CALIBRANDO. La verificación de informes (CU-11) es una consulta y no cambia '
       'el estado.'),
     *FIGURA('cap2_estados.png', W_FIG, 'Figura 2.6. Diagrama de máquina de estados de la aplicación.'),
     KT(['Estado origen', 'Evento / condición', 'Acción', 'Estado destino'], FSM,
        [2400, 2500, 2438, 1500], size=16),
     CAP('Tabla 2.13. Transiciones de la máquina de estados de la aplicación (referencia de la prueba PU-RT-01).')])

# ═════════════════════ 2.7 ═════════════════════
add([PB(), H1('2.7 Trazabilidad y verificación'),
     P('El ciclo de vida es iterativo (sección 2.8); el **modelo en V** se usa como mapa de los niveles de '
       'prueba, no como ciclo de vida [2]: a cada nivel de especificación le corresponde un nivel de prueba, y '
       'en cada incremento se recorren los niveles que ese incremento toca.'),
     KT(['Especificación', 'Prueba que la verifica', 'Entorno', 'Responsable'],
        [['Necesidades de los interesados', 'Aceptación: criterios de las historias, EN-11 (usabilidad, SUS ≥ 70) '
          'y ensayo en cabina real (EN-05)', 'Servicio de audiometría', 'Fonoaudiólogos/as con el autor'],
         ['Requisitos y casos de uso', 'Sistema: EN-01 a EN-13 (y EN-14 propuesto)', 'Laboratorio con '
          'calibrador y sonómetro', 'Autor'],
         ['Arquitectura (Figuras 2.4 y 2.5)', 'Integración: modo de prueba con señales sintéticas; fallas inyectadas',
          'Placa de desarrollo y prototipo', 'Autor'],
         ['Diseño de módulos', 'Unitarias: PU-DSP, PU-RT, PU-HW, PU-COM', 'Host (CI) y microcontrolador', 'CI y autor']],
        [2400, 3400, 1700, 1337], size=17),
     CAP('Tabla 2.14. Niveles de prueba (modelo en V).'),
     KT(['Requisito', 'Casos de uso', 'Historias', 'Pruebas unitarias', 'Ensayo'], [list(r) for r in TRZ],
        [1300, 2350, 2050, 2050, 1087], size=16, center_cols=(0, 4)),
     CAP('Tabla 2.15. Matriz de trazabilidad. El generador comprueba que coincida con el campo «Trazabilidad» de '
         'cada caso de uso, con la Tabla 2.8 y con la columna CU de las historias.'),
     P('La matriz se recorre en ambos sentidos. **Hacia adelante**, todo requisito tiene al menos un caso de uso '
       'o una historia y un ensayo, salvo «Seguridad», que se verifica por inspección del diseño y con '
       'PU-COM-07, y RD-04, que no tiene historia propia porque el usuario no percibe la linealidad por '
       'separado. **Hacia atrás**, todos los casos de uso remiten a un requisito. HU-13 es técnica pero verifica '
       'RD-02; HU-05 proviene del diseño (estado ESPERA del Capítulo 4) y no de un RD. Las pruebas que verifican '
       'decisiones de diseño sin un RD asociado (PU-RT-09, PU-HW-06 a 09, PU-COM-01 y 09) se listan en sus '
       'capítulos.', size=20),
     P('**Enterprise Architect.** El modelo se organiza en un paquete por vista («Requisitos», «Casos de uso», '
       '«Dominio», «Componentes», «Despliegue», «Comportamiento», «Verificación»). Los RD se cargan como elementos '
       'Requirement con sus atributos (fuente, prioridad, estabilidad) y los EN como elementos Test. Las '
       'relaciones son «trace» de requisito a caso de uso, «realize» de componente a caso de uso y «verify» de '
       'ensayo a requisito. La Tabla 2.15 se obtiene con la «Relationship Matrix» y se exporta en cada línea '
       'base. Las capturas del modelo y de la matriz se incorporarán al cerrar E1 (pendiente).', size=20)])

# ═════════════════════ 2.8 ═════════════════════
SPR = [('I-1', 'S1–S2', '01/02 – 28/02', 'HU-13', 'E2 (26/02)'),
       ('I-2', 'S3–S4', '01/03 – 28/03', 'HU-01, HU-02, HU-05', 'E3 (31/03)'),
       ('I-3', 'S5–S6', '29/03 – 25/04', 'HU-03, HU-09, HU-10, HU-14', 'E4 (30/04)'),
       ('I-4', 'S7–S8', '26/04 – 23/05', 'HU-04, HU-07, HU-08', '—'),
       ('I-5', 'S9–S10', '24/05 – 20/06', 'HU-06, HU-11a, HU-17', 'E5 (11/06)'),
       ('I-6', 'S11–S12', '21/06 – 18/07', 'HU-11b, HU-12, HU-15, HU-16', 'E6 (09/07)')]
PTS_HU = {h[0]: h[4] for h in HU}
_plan = [h.strip() for s_ in SPR for h in s_[3].split(',')]
assert sorted(_plan) == sorted(PTS_HU), 'el plan no contiene cada historia exactamente una vez'
SPR_ROWS = [[a, b, c, d, str(sum(PTS_HU[h.strip()] for h in d.split(','))), e] for a, b, c, d, e in SPR]

add([PB(), H1('2.8 Gestión ágil del proyecto'),
     P('El anteproyecto prevé iteraciones de dos semanas y el anexo planificaba iteraciones mensuales '
       '(**H2.16**). El proyecto adopta un **Scrum adaptado a un desarrollador** [10] con sprints de dos semanas, '
       'agrupados en seis incrementos que se sincronizan con los entregables. Como se combina con un tablero de '
       'flujo con límite de trabajo en curso, la práctica es en rigor un **Scrumban** [16]. La Tabla 2.16 resume '
       'las adaptaciones.'),
     KT(['Elemento de Scrum (Guía 2020)', 'Adaptación en este proyecto'],
        [['Objetivo del producto', 'Un instrumento verificado con el que un fonoaudiólogo/a certifica su cabina sin '
          'asistencia y cuyo informe un auditor puede comprobar'],
         ['Dueño del producto', 'El autor, con validación de las prioridades por fonoaudiólogos/as (tarea 1.1) y '
          'por el director'],
         ['Desarrolladores', 'El autor'],
         ['Scrum Master', 'Sin equivalente; el director actúa como revisor externo del proceso'],
         ['Pila del producto', 'Historias de la Tabla 2.10 más las tareas técnicas del plan (PCB, gabinete, ensayos, '
          'documentación), como incidencias de GitHub etiquetadas con HU, CU y RD'],
         ['Planificación del sprint', 'Lunes de inicio: objetivo del sprint e historias según la velocidad medida'],
         ['Reunión diaria', 'Registro escrito de avance e impedimentos en la incidencia en curso'],
         ['Revisión del sprint', 'Demostración grabada al final de cada sprint; revisión con el director al final '
          'de cada incremento (adaptación: el director no participa de todas)'],
         ['Retrospectiva', 'Al final de cada sprint: qué funcionó, qué no, qué se cambia'],
         ['Tablero', 'GitHub Projects: Pila → Lista (DoR) → En curso (WIP ≤ 2) → En revisión (PR) → Terminada (DoD)']],
        [2500, 6337], size=17),
     CAP('Tabla 2.16. Scrum adaptado a un único desarrollador.'),
     H2('Plan de incrementos'),
     KT(['Incr.', 'Sprints', 'Fechas (2027)', 'Historias', 'Pts', 'Entregable próximo'], SPR_ROWS,
        [700, 1000, 1500, 3300, 600, 1737], size=16, center_cols=(0, 1, 4)),
     CAP(f'Tabla 2.17. Plan de incrementos: {TOTAL} puntos en 12 sprints.'),
     P(f'La pila suma **{TOTAL} puntos** (Must {PTS["Must"]}, Should {PTS["Should"]}, Could {PTS["Could"]}). El '
       'orden combina prioridad y dependencias: las Must van primero salvo HU-06 (autonomía), que necesita el '
       'prototipo con su PCB (tarea 4.5, mayo); la única Could (HU-12) va al final y es lo primero que se recorta. '
       'Los primeros incrementos tienen pocos puntos porque comparten el tiempo con tareas que no son historias: '
       'el diseño del banco de filtros (E2) y el del hardware (E4). Diciembre y enero se dedican a los requisitos '
       'y al modelo (E1) y la segunda mitad de julio a la documentación (E7). La velocidad se mide desde S3 y el '
       'plan se ajusta al cierre de cada incremento.'),
     H2('Métricas'),
     B('**Velocidad** (puntos terminados por sprint) y **gráfico de trabajo restante** por incremento.', size=20),
     B('**Cobertura** de las pruebas en el host: meta ≥ 80 % de líneas en los módulos de DSP, L_eq, regla de '
       'piso, código de verificación y máquina de estados.', size=20),
     B('**Defectos escapados**: fallas detectadas en ensayos o en la revisión que no detectaron las pruebas '
       'automáticas; cada uno agrega una prueba.', size=20),
     B('**Avance de la verificación**: porcentaje de requisitos con su ensayo aprobado.', size=20),
     H2('Riesgos'),
     KT(['Riesgo', 'Prob.', 'Impacto', 'Mitigación'],
        [['El calibrador o el sonómetro de referencia no se consiguen a tiempo', 'Media', 'Alto (EN-01 a EN-05)',
          'Gestionar el préstamo en E1; ensayos eléctricos con generador como alternativa parcial'],
         ['Falla el montaje del micrófono LGA', 'Media', 'Alto', 'Módulo comercial con ICS-43434 como alternativa (Capítulo 5)'],
         ['Velocidad menor que la planificada', 'Media', 'Medio', 'Recortar lo Could; medir desde S3'],
         ['Los límites de la norma usados como valores de trabajo difieren del texto oficial', 'Baja', 'Alto',
          'Verificarlos contra la norma en E1; la tabla es configurable (CU-07)'],
         ['El auditor no acepta el formato del informe', 'Media', 'Medio', 'Validar el formato con un auditor/a antes de I-5'],
         ['El Wi-Fi propio degrada la medición', 'Baja', 'Alto', 'EN-09 temprano en la placa de desarrollo; potencia configurable']],
        [3400, 800, 1500, 3137], size=16),
     CAP('Tabla 2.18. Registro de riesgos del proyecto.')])

# ═════════════════════ 2.9 ═════════════════════
add([H1('2.9 Gestión de configuración'),
     H2('Estado en el prototipo'),
     KT(['ID', 'Hallazgo en los repositorios del prototipo', 'Consecuencia'],
        [['H2.12', 'De 3886 archivos versionados en decibilimetro-iso8253, 1367 son de build/ y 2499 de .venv/: el '
          'código propio son unos 20 archivos', 'Repositorio pesado; compilaciones no reproducibles'],
         ['H2.13', 'Contiene un gitlink (server/decibel-iso/decibel-iso) sin archivo .gitmodules', 'Un clon nuevo '
          'no puede obtener ese contenido'],
         ['H2.14', 'Sin etiquetas de versión ni registro de cambios; 3 commits en total', 'No se puede saber qué '
          'versión produjo una medición'],
         ['H2.15', 'Sin integración continua; coeficientes escritos a mano', 'El error de los filtros del prototipo '
          'no pudo detectarse automáticamente (Capítulo 3, D3.6)']],
        [750, 4600, 3487], size=16),
     CAP('Tabla 2.19. Hallazgos de gestión de configuración en el prototipo.'),
     H2('Repositorios y elementos de configuración'),
     P('Se separa la **documentación del trabajo final** (repositorio privado decibelimetro-trabajo-final, ya en '
       'uso) del **producto**, en un repositorio nuevo con licencia MIT (D2.7). La PWA del curso queda en su '
       'propio repositorio y se cita, sin submódulos (corrige H2.13). El repositorio del producto reúne todo lo '
       'necesario para reconstruir una versión del instrumento:'),
     KT(['Carpeta', 'Elemento de configuración', 'Observación'],
        [['firmware/', 'Código C del ESP-IDF 5.4, sdkconfig.defaults, tabla de particiones', 'build/ fuera del control de versiones'],
         ['dsp/', 'Scripts de GNU Octave y máscaras de IEC 61260-1', 'Generan firmware/main/octave_coeffs.h'],
         ['firmware/main/octave_coeffs.h', 'Coeficientes del banco de filtros (generado)', 'Se versiona, impreso con '
          '17 cifras significativas y sin fecha; la CI lo regenera y lo compara numéricamente con tolerancia'],
         ['web/', 'Panel HTML/JS embebido en la imagen', 'Su versión viaja en /api/v1/estado'],
         ['server/', 'Servidor de gestión (Python)', 'Dependencias fijadas; .venv/ ignorado'],
         ['hw/, mecanica/', 'Proyecto KiCad, lista de materiales, CAD del gabinete', 'Revisión de placa por letra (A, B…)'],
         ['tests/', 'Pruebas unitarias (Unity) y vectores de referencia', 'Vectores generados en Octave'],
         ['docs/', 'Manuales, modelo de EA y PlantUML', 'El modelo de EA se exporta en cada línea base']],
        [2300, 3400, 3137], size=16),
     CAP('Tabla 2.20. Elementos de configuración del repositorio del producto.'),
     H2('Ramas, versiones y mensajes'),
     B('**Ramas:** desarrollo sobre la rama principal (trunk-based) con ramas cortas por historia que se integran '
       'por PR con la lista de la DoD. La rama principal siempre compila y pasa la CI.', size=20),
     B('**Versiones (SemVer 2.0.0 [11]):** el firmware se numera 0.y.z hasta el prototipo validado (E6) y 1.0.0 '
       'en E7. Desde entonces, MAYOR cambia si se rompe la compatibilidad del protocolo (lo que implica '
       '/api/v2) o del formato del registro; MENOR, con funciones nuevas o con un **cambio metrológico**; '
       'PARCHE, con correcciones. El protocolo, el esquema de configuración y el formato del registro tienen '
       'su propio número, que se informa junto a la versión del firmware.', size=20),
     B('**Mensajes de commit:** Conventional Commits [12] con referencia a la historia, por ejemplo '
       '«feat(dsp): etapa de diezmado por 2 para las bandas graves (HU-13)»; el registro de cambios se arma a '
       'partir de ellos.', size=20),
     H2('Integración continua'),
     P('Cada PR ejecuta en GitHub Actions los trabajos de la Tabla 2.21, con imágenes fijadas por versión y '
       'resumen (*digest*) para que el resultado no cambie sin un cambio del repositorio.'),
     KT(['Trabajo', 'Qué hace', 'Falla si…'],
        [['dsp', 'Corre el diseño en una imagen fija de GNU Octave con el paquete signal, regenera octave_coeffs.h y '
          'ejecuta PU-DSP-01', 'Margen negativo frente a la máscara o diferencia con el encabezado versionado '
          'mayor que la tolerancia'],
         ['unit', 'Pruebas Unity en el host de DSP, L_eq, regla de piso, código de verificación y máquina de '
          'estados; esp-dsp y las APIs de ESP-IDF quedan detrás de interfaces con dobles de prueba', 'Alguna '
          'prueba falla o la cobertura baja de la meta'],
         ['build', 'idf.py build en espressif/idf:v5.4.x con compilación reproducible (CONFIG_APP_REPRODUCIBLE_BUILD, '
          'que excluye la fecha); -Werror en los componentes propios', 'Error, advertencia propia o imagen mayor '
          'que la partición ota_x (D6.6)'],
         ['lint', 'clang-format y cppcheck con su complemento MISRA sobre firmware/main (cobertura parcial de '
          'MISRA C:2012; el texto de las reglas no es libre y se usa la guía BARR-C)', 'Formato incorrecto o '
          'hallazgo nuevo fuera de la lista versionada de desviaciones'],
         ['server', 'pytest del servidor de gestión, incluidas la sincronización (CU-12) y la verificación (CU-11)',
          'Alguna prueba falla']],
        [1000, 4900, 2937], size=16),
     CAP('Tabla 2.21. Trabajos de integración continua.'),
     P('La imagen que produce la CI **no está firmada**: la clave privada se guarda fuera de línea (D6.6) y '
       'ninguna clave reside en el servicio de CI. Al publicar una versión se comprueba que el resumen SHA-256 '
       'del binario descargado de la CI coincide con el registrado, se firma con espsecure.py y ese resumen '
       'queda en la línea base; como la compilación es reproducible, cualquiera puede recompilar la etiqueta y '
       'obtener el mismo binario sin firma.'),
     H2('Líneas base y control de cambios'),
     P('Cada entregable cierra una **línea base** etiquetada (LB-E1 a LB-E7) que congela el código, los '
       'documentos y el modelo de EA. Desde LB-E3, un cambio que afecte la medición —coeficientes de los filtros, '
       'tabla de límites, algoritmo de calibración, regla de piso o cálculo del L_eq— se etiqueta «cambio '
       'metrológico» y, además de la DoD, exige repetir los ensayos afectados (como mínimo EN-01, EN-03 y EN-05) '
       'antes de publicar la versión, que incrementa al menos el número MENOR. Así cada informe se vincula, por '
       'la versión de firmware que lleva, con los ensayos que validaron esa versión.')])

# ═════════════════════ 2.10 ═════════════════════
add([PB(), H1('2.10 Conclusiones y decisiones'),
     P('El trabajo práctico y el anexo describían el mismo producto con distinto grado de detalle. Alinearlos '
       'dejó un modelo único con tres actores humanos, doce casos de uso y dieciocho historias, trazado de punta '
       'a punta hacia los ensayos y comprobado automáticamente por el generador del capítulo. El aporte más '
       'importante del trabajo práctico es el **auditor**: obliga a que el informe sea verificable, a que cada '
       'sesión se guarde con todo lo que se aplicó al medirla y a que la verificación normativa ocurra fuera '
       'del equipo. El análisis también mostró que el proceso del prototipo —sin versiones, sin CI y con '
       'archivos generados en el repositorio— no habría permitido saber qué versión produjo una medición, algo '
       'indispensable en un instrumento.'),
     KT(['ID', 'Decisión', 'Origen'],
        [['D2.1', 'Tres actores humanos (fonoaudiólogo/a, técnico/a que hereda de él, auditor/a) y dos no humanos '
          '(calibrador, servidor); principal o secundario según cada caso', 'H2.1, H2.5'],
         ['D2.2', 'Guardar la sesión es un paso de CU-02; el informe es un «extend» de CU-02 y CU-06', 'H2.2'],
         ['D2.3', 'CU-11 independiente; código = 64 bits de SHA-256 de los bytes guardados; verificación normativa '
          'en el servidor con resumen del PDF y alarma de integridad; firma por equipo como Won\'t', 'H2.3, H2.11'],
         ['D2.4', 'Registro de sesión inmutable con las condiciones aplicadas; emisión del informe en un índice aparte',
          'Condición para CU-11'],
         ['D2.5', 'Requisitos funcionales como casos de uso; de calidad como RD con característica ISO/IEC 25010, '
          'fuente y método IADE; separar RD-06 y RD-08 y numerar RD-15 a RD-19', 'H2.9, H2.10'],
         ['D2.6', 'Scrum adaptado (Scrumban): sprints de dos semanas en seis incrementos; WIP ≤ 2', 'H2.8, H2.16'],
         ['D2.7', 'Repositorio del producto separado de la documentación, sin artefactos generados salvo '
          'octave_coeffs.h verificado por la CI; sin submódulos', 'H2.12, H2.13, H2.15'],
         ['D2.8', 'SemVer (0.y.z hasta E7), versión propia del protocolo y del registro, Conventional Commits, '
          'compilación reproducible, líneas base por entregable y control de cambios metrológicos', 'H2.14'],
         ['D2.9', 'Este capítulo reemplaza al Anexo de Ingeniería de Software v0.5', 'Una sola fuente de verdad'],
         ['D2.10', 'OTA (CU-08, HU-11a y HU-11b) sube a Should y se divide en dos historias', 'RD-11; INVEST']],
        [700, 6000, 2137], size=16),
     CAP('Tabla 2.22. Decisiones del capítulo.'),
     H2('Cambios respecto del anexo v0.5'),
     KT(['Elemento', 'Cambio'],
        [['Actores', 'Nuevo actor Auditor/a; tipo de actor sin «primario/secundario»; correspondencia con los roles del Capítulo 6'],
         ['Casos de uso', 'Nuevos CU-11 y CU-12; CU-08 pasa de Could a Should; CU-02: precondiciones reducidas a '
          'REPOSO, guardar antes de mostrar, flujo 6b (hora no confirmada); CU-05: flujo 1b, contenido con código y '
          'número de serie, la sesión ya no se modifica; detalles de implementación (código 1013, anillo DMA, '
          'VSYS, NVS, enclavamiento) reemplazados por términos del dominio y remitidos a las decisiones citadas'],
         ['Historias', 'HU-11 dividida en HU-11a y HU-11b (Should); nueva HU-17; criterios de HU-08, HU-09 y HU-10 '
          'ampliados'],
         ['Máquina de estados', 'Escritura de calibración y piso como acción de entrada de REPOSO; RESULTADO y ERROR '
          'rechazan escrituras; apagado por pulsación larga también desde ERROR; confirmación de la imagen nueva en '
          'INICIO; T_STOR calcula el código al cerrar la sesión (28 transiciones)'],
         ['Trazabilidad', 'Fila RD-14; CU-12 en RD-09; RD-04 sin historia; «Interfaz» incluye CU-01; matriz '
          'verificada automáticamente'],
         ['Plan', 'Sprints de dos semanas en lugar de iteraciones mensuales; nuevo orden de las historias']],
        [1800, 7037], size=16),
     CAP('Tabla 2.23. Cambios del modelo respecto del Anexo de Ingeniería de Software v0.5.'),
     H2('Cambios propuestos a otros documentos (pendientes de aprobación)'),
     B('**Anteproyecto:** auditor/a en «Perfil del usuario previsto» y en los alcances; RD-14 y EN-14; '
       'separar RD-06 y RD-08 y numerar RD-15 a RD-19; CU-08 como Should; en «Otros requisitos», remitir al '
       'Capítulo 2; horas para CU-11, CU-12, HU-17 y la configuración de la CI (≈ +12 h en las tareas 3.6, 5.1 y 2.4).', size=20),
     B('**Capítulo 4:** T_STOR escribe el registro inmutable, calcula el código sobre los bytes escritos y lo '
       'devuelve por q_evt; revisar el tamaño de q_stor (3 × 256 B) o pasar el registro por referencia a un '
       'búfer propio; PU-RT-01 debe remitir a la Tabla 2.13.', size=20),
     B('**Capítulo 6:** recurso GET /api/v1/sesiones/{id}/verificacion; la sincronización entrega los bytes '
       'originales y el servidor emite la alarma de integridad (D6.8); campos de D2.4 en el registro; activo '
       '«informe emitido» en el modelo de amenazas; acceso del auditor (vía servidor); prueba PU-COM-13.', size=20),
     B('**Capítulos 3 a 6:** sus párrafos de convenciones remiten al «anexo de Ingeniería de Software»; deben '
       'remitir al Capítulo 2.', size=20),
     B('**Anexo de Ingeniería de Software:** se retira; sus modelos PlantUML se actualizan con CU-11, CU-12 y el '
       'auditor.', size=20),
     H2('Pendientes'),
     B('Cargar el modelo en Enterprise Architect e incorporar capturas del diagrama de casos de uso y de la '
       'Relationship Matrix (E1).', size=20),
     B('Bocetos de la pantalla y del panel web, validados con fonoaudiólogos/as en el relevamiento (tarea 1.1), '
       'como base de EN-11.', size=20),
     B('Validar el formato del informe y la verificación con un auditor/a o el área de calidad de un servicio.', size=20),
     B('Medir la velocidad en S3 y S4 y recalibrar el plan de incrementos.', size=20),
     H2('Historial de revisión'),
     KT(['Versión', 'Fecha', 'Cambios'],
        [['0.1', '01/12/2026', 'Primera versión: alineación del trabajo práctico con el anexo v0.5.'],
         ['0.2', '01/12/2026', 'Revisión Elephant–Goldfish (técnica, trazabilidad y evaluación académica): '
          'verificación del informe rediseñada (bytes guardados, servidor como vía normativa, sin no repudio); '
          'registro inmutable completo; CU-12; actores por caso; precondiciones de CU-02; terminología de ISO/IEC '
          '25010:2023 e IEEE 29148:2018; modelo de dominio con condiciones aplicadas; diagramas de secuencia, '
          'componentes, despliegue y estados; plan por MoSCoW con HU-11 dividida; riesgos, métricas y estimación; '
          'Scrumban; CI reproducible; trazabilidad comprobada por el generador; especificaciones en el Apéndice '
          '2.A. Registro: revision_egm/registro_cap2_v0.2.md.'],
         ['0.2.1', '14/12/2026', 'RD-06 separado en RD-06a (integración, Must), RD-06b (pantalla, Must) y RD-06c '
          '(panel web, Should), a partir del criterio de cumplimiento del anteproyecto; trazas de CU-02, CU-04 y CU-07 '
          'actualizadas.']],
        [1000, 1400, 6437], size=17),
     H1('Referencias del capítulo'),
     P('[1] ISO/IEC/IEEE 29148:2018, Systems and software engineering — Life cycle processes — Requirements engineering.', size=18),
     P('[2] I. Sommerville, Ingeniería de software, 9.ª ed. México: Pearson, 2011.', size=18),
     P('[3] Object Management Group, OMG Unified Modeling Language (UML), versión 2.5.1, 2017.', size=18),
     P('[4] A. Cockburn, Writing Effective Use Cases. Boston: Addison-Wesley, 2001.', size=18),
     P('[5] I. Jacobson, I. Spence y K. Bittner, Use-Case 2.0: The Guide to Succeeding with Use Cases. Ivar Jacobson International, 2011.', size=18),
     P('[6] ISO/IEC 25010:2023, Systems and software engineering — SQuaRE — Product quality model.', size=18),
     P('[7] M. Cohn, User Stories Applied: For Agile Software Development. Boston: Addison-Wesley, 2004.', size=18),
     P('[8] B. Wake, «INVEST in Good Stories, and SMART Tasks», xp123.com, 2003.', size=18),
     P('[9] P. Kruchten, «The 4+1 View Model of Architecture», IEEE Software, vol. 12, n.º 6, pp. 42–50, 1995.', size=18),
     P('[10] K. Schwaber y J. Sutherland, La Guía de Scrum, 2020.', size=18),
     P('[11] T. Preston-Werner, Semantic Versioning 2.0.0, semver.org.', size=18),
     P('[12] Conventional Commits 1.0.0, conventionalcommits.org.', size=18),
     P('[13] ISO 8253-1:2010, Acoustics — Audiometric test methods — Part 1: Pure-tone air and bone conduction audiometry.', size=18),
     P('[14] IEC 61260-1:2014, Electroacoustics — Octave-band and fractional-octave-band filters — Part 1: Specifications.', size=18),
     P('[15] IEC 60942:2017, Electroacoustics — Sound calibrators.', size=18),
     P('[16] C. Ladas, Scrumban: Essays on Kanban Systems for Lean Software Development. Seattle: Modus Cooperandi, 2009.', size=18),
     ])

# ═════════════════════ Apéndice ═════════════════════
add([PB(), H1('Apéndice 2.A — Especificación de los casos de uso')])
for u in CU:
    if u not in ('CU-02', 'CU-11'):
        add(spec(u))

ensamblar(TPL, body, FIGURA, OUT)
print('OK', OUT)

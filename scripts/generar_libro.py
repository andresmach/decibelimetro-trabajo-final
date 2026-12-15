#!/usr/bin/env python3
"""Arma el libro de avance: portada, estado general, índice y, por cada documento,
una apertura tipo diapositiva (hecho / falta) seguida del documento completo con
los pendientes resaltados en amarillo.

Uso (desde anteproyecto/):  python3 -I scripts/generar_libro.py libro/Libro_avance.pdf

Requiere LibreOffice (soffice) y XeLaTeX con pdfpages, tikz, tcolorbox y la fuente Inter.
El contenido de las aperturas vive en DOCS y GLOBAL; las marcas del texto salen de MARCA.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

OUT = os.path.abspath(sys.argv[1])
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
FECHA = '15 de diciembre de 2026'

# Párrafos que el propio texto declara pendientes (además de las secciones «Pendientes»).
MARCA = re.compile(r'se confirmará|debe confirmarse|obliga a confirmar|valores? de trabajo|'
                   r'pendientes? de (?:verificar|contrastar)|se revisarán|según disponibilidad|'
                   r'[Aa] gestionar|\(prop\.\)|\(pendiente\)|tarea 1\.1, pendiente', re.I)

# Etiquetas: t = declarado en el texto (resaltado), r = revisión crítica, g = trabajo final
DOCS = [
    dict(id='ante', arch='Anteproyecto_Decibelimetro_Octavas_Machtey.docx', eyebrow='Anteproyecto',
         titulo='Anteproyecto', version='alineado con los Cap. 2 a 6 · 558 h',
         resumen='Propuesta formal sobre la plantilla de la carrera: objetivos, requisitos, ensayos, plan y '
                 'criterio de cumplimiento.',
         hecho=['Objetivos, alcance y limitaciones coherentes con el diseño de los Cap. 2 a 6',
                'Requisitos RD-01 a RD-14 con prioridad MoSCoW; RD-06 separado en RD-06a, b y c',
                'Ensayos EN-01 a EN-14, cada uno con su criterio de aceptación',
                'Entregables E1 a E7 con criterio de cumplimiento y criterio global del proyecto',
                'Plan de 558 h y diagrama de Gantt de diciembre de 2026 a julio de 2027'],
         falta=[('t', 'Límites de ISO 8253-1 sin contrastar con el texto de la norma'),
                ('t', 'Calibrador, sonómetro de referencia y acceso a una cabina real: a gestionar'),
                ('t', 'EN-09 y EN-12 dependen de conseguir una cámara climática'),
                ('r', 'RD-08 sin separar (autonomía y carga); RD-15 a RD-19 sin numerar (va en E1)'),
                ('r', 'Falta fijar la incertidumbre máxima admitida de cada ensayo (va en E1)'),
                ('r', 'La portada dice «noviembre de 2026»: actualizar la fecha al presentarlo')]),
    dict(id='cap2', arch='capitulos/Cap2_Ingenieria_Software.docx', eyebrow='Capítulo 2',
         titulo='Ingeniería de Software', version='v0.2.1',
         resumen='Requisitos, casos de uso, historias de usuario, modelos UML, trazabilidad, gestión ágil y '
                 'gestión de configuración.',
         hecho=['12 casos de uso con tres actores: fonoaudiólogo/a, técnico/a y auditor/a',
                'Historias de usuario con criterio Dado / Cuando / Entonces y prioridad MoSCoW',
                'Matriz RD → CU → HU → pruebas → ensayos, comprobada por el generador',
                'Diagramas de casos de uso, secuencia, dominio, componentes, despliegue y estados',
                'Plan Scrumban, riesgos, métricas y gestión de configuración con CI'],
         falta=[('t', 'Cargar el modelo en Enterprise Architect e incorporar sus capturas (E1)'),
                ('t', 'Bocetos de pantalla y panel web validados con fonoaudiólogos/as (tarea 1.1)'),
                ('t', 'Validar el informe y su verificación con un auditor/a o un área de calidad'),
                ('r', 'La sección «Cambios propuestos (pendientes de aprobación)» quedó vieja: esos cambios '
                      'se integraron el 01/12/2026'),
                ('r', 'RD-14, PU-COM-13 y EN-14 siguen marcados «(prop.)», aunque ya están en el anteproyecto'),
                ('r', 'RD-06b no tiene una prueba unitaria propia; solo lo cubre EN-06')]),
    dict(id='cap3', arch='capitulos/Cap3_DSP_Banco_Octavas.docx', eyebrow='Capítulo 3',
         titulo='Procesamiento digital de señales', version='v0.2',
         resumen='Diagnóstico del prototipo previo y diseño del banco de filtros de octava, del Leq y de la '
                 'regla de veredicto.',
         hecho=['Diagnóstico de los biquads del prototipo: mal calculados e inestables en float32',
                'Banco Butterworth de orden 8, multirrate a 48 kHz, verificado en Octave contra la máscara clase 2',
                'Incertidumbre estadística del Leq y elección del tiempo de integración',
                'Regla de tratamiento del ruido propio y del veredicto por banda',
                'Elección del ICS-43434: margen estimado de 7,5 dB a 500 Hz'],
         falta=[('t', 'Máscara de IEC 61260-1 y límites de ISO 8253-1: valores de trabajo hasta tener las normas'),
                ('t', 'Confirmar si la norma exige clase 1; en ese caso RD-02 pasa a clase 1'),
                ('t', 'Confirmar con EN-02 el piso de ruido real del micrófono, incluido el componente 1/f'),
                ('t', 'Revisar la redacción de RD-03 por la tensión con RD-05'),
                ('r', 'Todo está verificado en simulación; falta verificarlo en el ESP32-S3 (E3)')]),
    dict(id='cap4', arch='capitulos/Cap4_RTOS_Firmware.docx', eyebrow='Capítulo 4',
         titulo='Sistemas operativos de tiempo real', version='v0.2.3',
         resumen='Arquitectura de firmware sobre FreeRTOS, captura sin pérdidas y análisis de tiempo de respuesta.',
         hecho=['Arquitectura de tareas con afinidad por núcleo y colas entre capas',
                'Captura I2S/DMA (i2s_std) con el anillo dimensionado sobre el driver de ESP-IDF v5.4',
                'Análisis de tiempo de respuesta: R ≤ 6,3 ms frente a un plazo de 21,3 ms',
                'Máquina de estados que impide escribir la flash u OTA durante una medición',
                'Pruebas PU-RT-01 a PU-RT-09'],
         falta=[('t', 'Medir en la placa el tiempo de T_DSP, los bloqueos, las interrupciones y las ráfagas de Wi-Fi'),
                ('t', 'Elegir la biblioteca gráfica y verificar el plazo de T_UI'),
                ('t', 'Evaluar la suspensión automática de la flash con el chip del módulo'),
                ('r', 'Todos los tiempos son estimados: el análisis queda firme cuando se midan (E3)')]),
    dict(id='cap5', arch='capitulos/Cap5_Hardware.docx', eyebrow='Capítulo 5',
         titulo='Diseño de hardware', version='v0.2.1',
         resumen='Arquitectura del hardware: alimentación por batería, regulación de bajo ruido, interfaz y costos.',
         hecho=['Celda 18650 de 3000 mAh, cargador BQ24074 con NTC, LDO de 3,3 V y LP5907 para el micrófono',
                'Encendido por retención y corte por batería baja en 3,50 V',
                'Cálculos de potencia, autonomía, carga, rizado, temperatura y masa (Python)',
                'Lista de materiales: ≈ USD 86 por prototipo',
                'Reloj de tiempo real en I2C, adoptado desde el Capítulo 6'],
         falta=[('t', 'Medir el consumo real en modo punto de acceso: principal riesgo para RD-08'),
                ('t', 'Confirmar hojas de datos (PSR del micrófono, LDO, resistencias del BQ24074); elegir el comparador'),
                ('t', 'Esquemático y PCB en KiCad (E4); placa satélite propia o módulo comercial'),
                ('r', 'Sin esquemático, el capítulo describe la arquitectura y no el diseño de detalle')]),
    dict(id='cap6', arch='capitulos/Cap6_Comunicaciones.docx', eyebrow='Capítulo 6',
         titulo='Comunicaciones', version='v0.2.2',
         resumen='Punto de acceso propio, protocolo, seguridad, actualización OTA y análisis de desempeño de la red.',
         hecho=['Punto de acceso propio con servidor HTTP y WebSocket; tarea T_XFER para transferencias largas',
                'Protocolo JSON v1 y API de sesiones',
                'WPA2/WPA3 con PMF, PIN por desafío y respuesta, imágenes OTA firmadas',
                'Particiones factory, ota_0, ota_1 y una partición de calibración separada',
                'Análisis de latencia, ocupación del canal, memoria y enlace'],
         falta=[('t', 'Medir la atenuación de cabinas reales (PU-COM-01): principal riesgo del capítulo'),
                ('t', 'Decidir el táctil I2C y confirmar el consumo del RTC en respaldo'),
                ('t', 'Medir memoria, pilas, serialización e intervalo de escucha (PU-COM-02 y 09)'),
                ('r', 'La latencia ≤ 300 ms de RD-06c está analizada pero no medida')]),
]

GLOBAL = [
    'Capítulo 1: introducción, marco normativo (ISO 8253-1, IEC 61260-1, IEC 61672-1) y estado del arte',
    'Implementación y resultados: firmware en la placa, prototipo y ensayos EN-01 a EN-14 (E3 a E6)',
    'Presupuesto de incertidumbre de la medición en cabina',
    'Conclusiones generales y trabajo futuro',
    'Formato único de libro: numeración, bibliografía y siglas unificadas',
    'Manuales de usuario y técnico (E7)',
    'Confirmar con el plan de estudios si falta un capítulo de alguna materia',
]

PRIORIDADES = [
    ('Conseguir ISO 8253-1 e IEC 61260-1',
     'Destraba los límites, la máscara y la clase del instrumento (Cap. 3 y anteproyecto).'),
    ('Gestionar el instrumental de referencia y la cabina',
     'Calibrador, sonómetro clase 1 y acceso a una cabina real: sin ellos, E6 queda no concluyente.'),
    ('Medir los cuatro supuestos de mayor riesgo',
     'Piso de ruido (EN-02), consumo en punto de acceso, tiempo de T_DSP y atenuación de la cabina.'),
    ('Cerrar E1',
     'ERS con RD-08 separado y RD-15 a RD-19, incertidumbre máxima por ensayo y relevamiento con usuarios.'),
    ('Poner al día el Capítulo 2',
     'Quitar la sección de cambios ya integrados y las marcas «(prop.)».'),
]


def texto(p):
    return ''.join(re.findall(r'<w:t(?: [^>]*)?>([^<]*)</w:t>', p))


def resaltar_run(m):
    r = m.group(0)
    if '<w:rPr>' in r:
        return r.replace('<w:rPr>', '<w:rPr><w:highlight w:val="yellow"/>', 1)
    if '<w:rPr/>' in r:
        return r.replace('<w:rPr/>', '<w:rPr><w:highlight w:val="yellow"/></w:rPr>', 1)
    return re.sub(r'^(<w:r(?: [^>]*)?>)', r'\1<w:rPr><w:highlight w:val="yellow"/></w:rPr>', r)


def resaltar(entrada, salida):
    """Copia el .docx resaltando los párrafos pendientes; devuelve cuántos marcó."""
    with zipfile.ZipFile(entrada) as z:
        partes = {n: z.read(n) for n in z.namelist()}
    xml = partes['word/document.xml'].decode('utf-8')
    estado = {'pend': False, 'n': 0}

    def par(m):
        p = m.group(0)
        t = texto(p).strip()
        if t == 'Pendientes':
            estado['pend'] = True
        elif t.startswith('Historial de revisión'):
            estado['pend'] = False
        if (estado['pend'] or MARCA.search(t)) and 'pendientes de aprobación' not in t:
            estado['n'] += 1
            return re.sub(r'<w:r(?: [^>]*)?>.*?</w:r>', resaltar_run, p, flags=re.S)
        return p

    xml = re.sub(r'<w:p(?: [^>]*)?>.*?</w:p>', par, xml, flags=re.S)
    partes['word/document.xml'] = xml.encode('utf-8')
    with zipfile.ZipFile(salida, 'w', zipfile.ZIP_DEFLATED) as z:
        for n, b in partes.items():
            z.writestr(n, b)
    return estado['n']


def tex(s):
    for a, b in (('\\', r'\textbackslash{}'), ('&', r'\&'), ('%', r'\%'), ('#', r'\#'), ('_', r'\_'),
                 ('$', r'\$'), ('{', r'\{'), ('}', r'\}'), ('~', r'\textasciitilde{}')):
        s = s.replace(a, b)
    return s


ETIQ = {'t': (r'\etiq{marca}{texto}'), 'r': (r'\etiq{acento}{revisión}'), 'g': (r'\etiq{azul}{trabajo final}')}

PREAMBULO = r'''\documentclass[11pt]{article}
\usepackage[letterpaper,margin=0pt]{geometry}
\usepackage{fontspec}
\setmainfont{Inter}
\newfontfamily\disp{Inter Display}
\usepackage[spanish]{babel}
\usepackage{xcolor,tikz,pdfpages,eso-pic,enumitem}
\usepackage[most]{tcolorbox}
\usepackage[hidelinks,pdftitle={Libro de avance del trabajo final},pdfauthor={Andrés Machtey}]{hyperref}
\definecolor{oscuro}{HTML}{14213D}\definecolor{claro}{HTML}{F6F4EF}\definecolor{claro2}{HTML}{E8EDF3}
\definecolor{tinta}{HTML}{1B2433}\definecolor{suave}{HTML}{46505F}\definecolor{acento}{HTML}{A84F0D}
\definecolor{acentod}{HTML}{F2A65A}\definecolor{azul}{HTML}{1E5E9F}\definecolor{papel}{HTML}{FDFCF9}
\definecolor{marca}{HTML}{E0B400}
\pagestyle{empty}\setlength{\parindent}{0pt}
\newif\ifnumerar
\AddToShipoutPictureFG{\ifnumerar\AtPageLowerLeft{\put(\LenToUnit{\paperwidth-1.6cm},\LenToUnit{0.7cm}){%
  \makebox[0pt][r]{\fontsize{8}{8}\selectfont\color{suave}Libro de avance · \thepage}}}\fi}
\newcommand{\etiq}[2]{\tcbox[on line,colback=#1,colframe=#1,boxrule=0pt,arc=2pt,left=3pt,right=3pt,top=1pt,
  bottom=1pt]{\fontsize{7.5}{8}\selectfont\bfseries\color{white}#2}}
\newcommand{\pagina}[4]{\begin{tikzpicture}[remember picture,overlay]\node[anchor=north west,inner sep=0pt]
  at ([xshift=#1,yshift=-#2]current page.north west) {\begin{minipage}{#3}#4\end{minipage}};\end{tikzpicture}}
\newcommand{\fondo}[1]{\begin{tikzpicture}[remember picture,overlay]\fill[#1](current page.south west)
  rectangle (current page.north east);\end{tikzpicture}}
\newtcolorbox{tarjeta}[2]{colback=papel,colframe=#1,boxrule=0pt,toprule=4pt,arc=6pt,left=12pt,right=12pt,
  top=10pt,bottom=10pt,width=#2,before upper={\setlist[itemize]{leftmargin=12pt,itemsep=5pt,topsep=4pt,
  label={\color{#1}\textbullet}}}}
\begin{document}
'''


def apertura(d, paginas, marcas):
    hecho = '\n'.join(r'\item ' + tex(h) for h in d['hecho'])
    falta = '\n'.join(r'\item ' + ETIQ[k] + ' ' + tex(f) for k, f in d['falta'])
    return rf'''\clearpage\numerartrue\fondo{{claro}}\phantomsection\label{{{d['id']}}}
\pdfbookmark[1]{{{tex(d['eyebrow'] + ': ' + d['titulo'])}}}{{bm{d['id']}}}
\pagina{{1.8cm}}{{1.6cm}}{{\dimexpr\paperwidth-3.6cm}}{{
{{\fontsize{{10}}{{12}}\selectfont\bfseries\color{{acento}}\addfontfeatures{{LetterSpace=12}}\MakeUppercase{{{tex(d['eyebrow'])}}}}}\par\vspace{{6pt}}
{{\disp\fontsize{{34}}{{39}}\selectfont\bfseries\color{{oscuro}}{tex(d['titulo'])}}}\par\vspace{{10pt}}
{{\fontsize{{14}}{{19}}\selectfont\color{{suave}}{tex(d['resumen'])}}}\par\vspace{{14pt}}
{{\fontsize{{9.5}}{{12}}\selectfont\color{{suave}}\textbf{{Versión}} {tex(d['version'])} \quad·\quad \textbf{{{paginas}}} páginas \quad·\quad \textbf{{{marcas}}} pasajes resaltados como pendientes}}\par\vspace{{18pt}}
\begin{{tarjeta}}{{azul}}{{\linewidth}}{{\disp\fontsize{{15}}{{18}}\selectfont\bfseries\color{{azul}}Hecho}}\par
{{\fontsize{{12}}{{16}}\selectfont\color{{tinta}}\begin{{itemize}}
{hecho}
\end{{itemize}}}}\end{{tarjeta}}\vspace{{12pt}}
\begin{{tarjeta}}{{acento}}{{\linewidth}}{{\disp\fontsize{{15}}{{18}}\selectfont\bfseries\color{{acento}}Falta}}\par
{{\fontsize{{12}}{{16}}\selectfont\color{{tinta}}\begin{{itemize}}
{falta}
\end{{itemize}}}}\end{{tarjeta}}
\par\vspace{{16pt}}
{{\fontsize{{9}}{{13}}\selectfont\color{{suave}}\etiq{{marca}}{{texto}} pendiente que el propio documento declara; está resaltado en amarillo en sus páginas.\\[3pt]\etiq{{acento}}{{revisión}} observación de la revisión crítica, no escrita en el documento.}}
}}
'''


def main():
    tmp = tempfile.mkdtemp(prefix='libro_')
    info = []
    for d in DOCS:
        dst = os.path.join(tmp, d['id'] + '.docx')
        n = resaltar(os.path.join(RAIZ, d['arch']), dst)
        subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', tmp, dst],
                       check=True, capture_output=True)
        pdf = os.path.join(tmp, d['id'] + '.pdf')
        pags = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', pdf], capture_output=True,
                                                                text=True).stdout).group(1))
        info.append((d, pdf, pags, n))
        print(f'{d["id"]}: {pags} páginas, {n} pasajes resaltados')

    total_p = sum(i[2] for i in info)
    total_m = sum(i[3] for i in info)
    filas = '\n'.join(
        rf'{tex(d["eyebrow"])} & {tex(d["titulo"])} & {tex(d["version"])} & {p} & {n} & '
        rf'{sum(1 for k, _ in d["falta"] if k == "r")} & \pageref{{{d["id"]}}} \\[3pt]'
        for d, _, p, n in info)
    glob = '\n'.join(r'\item ' + tex(g) for g in GLOBAL)
    prio = '\n'.join(rf'\item \textbf{{{tex(a)}.}} {tex(b)}' for a, b in PRIORIDADES)

    doc = PREAMBULO + rf'''
\fondo{{oscuro}}\pdfbookmark[1]{{Portada}}{{portada}}
\pagina{{2cm}}{{5.2cm}}{{\dimexpr\paperwidth-4cm}}{{
{{\fontsize{{10}}{{12}}\selectfont\bfseries\color{{acentod}}\addfontfeatures{{LetterSpace=12}}TRABAJO FINAL · ESPECIALIZACIÓN EN SISTEMAS EMBEBIDOS · FI-UNER}}\par\vspace{{18pt}}
{{\disp\fontsize{{34}}{{45}}\selectfont\bfseries\color{{claro}}Analizador autónomo de ruido ambiente por bandas de octava para cabinas audiométricas}}\par\vspace{{18pt}}
\tikz\fill[acentod](0,0)rectangle(3cm,0.16cm);\par\vspace{{18pt}}
{{\fontsize{{16}}{{21}}\selectfont\color{{claro2}}Libro de avance: lo hecho en cada capítulo y lo que falta}}\par\vspace{{40pt}}
{{\fontsize{{11.5}}{{16}}\selectfont\color{{claro2}}Andrés Machtey\\Director: Esp. Víctor Valotto (FIUNER)\\Estado al {FECHA}}}
}}

\clearpage\numerartrue\fondo{{claro}}\pdfbookmark[1]{{Estado general}}{{estado}}
\pagina{{1.8cm}}{{1.6cm}}{{\dimexpr\paperwidth-3.6cm}}{{
{{\fontsize{{10}}{{12}}\selectfont\bfseries\color{{acento}}\addfontfeatures{{LetterSpace=12}}ESTADO GENERAL}}\par\vspace{{6pt}}
{{\disp\fontsize{{26}}{{31}}\selectfont\bfseries\color{{oscuro}}Seis documentos, {total_p} páginas: el diseño está completo, falta medirlo}}\par\vspace{{10pt}}
{{\fontsize{{12}}{{16}}\selectfont\color{{suave}}El diseño está cerrado en los cinco capítulos; lo que falta es, sobre todo, medir en la placa, conseguir las normas y el instrumental, y escribir los capítulos de introducción, resultados y conclusiones. Hay {total_m} pasajes resaltados como pendientes en el texto.}}\par\vspace{{16pt}}
\begin{{tcolorbox}}[colback=papel,colframe=papel,arc=6pt,left=10pt,right=10pt]
{{\fontsize{{9.5}}{{12}}\selectfont\color{{tinta}}
\begin{{tabular}}{{@{{}}p{{2.3cm}}p{{5.2cm}}p{{3.5cm}}rrrr@{{}}}}
\textbf{{Documento}} & \textbf{{Tema}} & \textbf{{Versión}} & \textbf{{Pág.}} & \textbf{{Marcas}} & \textbf{{Obs.}} & \textbf{{Ir a}} \\[4pt]\hline\noalign{{\vspace{{4pt}}}}
{filas}
\end{{tabular}}\par\vspace{{4pt}}
{{\fontsize{{8}}{{10}}\selectfont\color{{suave}}Marcas: pasajes resaltados en el texto. Obs.: observaciones de la revisión crítica.}}}}
\end{{tcolorbox}}\vspace{{12pt}}
\begin{{tarjeta}}{{azul}}{{\linewidth}}{{\disp\fontsize{{15}}{{18}}\selectfont\bfseries\color{{azul}}Lo que falta del trabajo final}}\par
{{\fontsize{{10.5}}{{14}}\selectfont\color{{tinta}}\begin{{itemize}}
{glob}
\end{{itemize}}}}\end{{tarjeta}}
}}

\clearpage\fondo{{claro2}}\pdfbookmark[1]{{Prioridades}}{{prio}}
\pagina{{1.8cm}}{{1.6cm}}{{\dimexpr\paperwidth-3.6cm}}{{
{{\fontsize{{10}}{{12}}\selectfont\bfseries\color{{acento}}\addfontfeatures{{LetterSpace=12}}PRÓXIMOS PASOS}}\par\vspace{{6pt}}
{{\disp\fontsize{{26}}{{31}}\selectfont\bfseries\color{{oscuro}}Cinco prioridades, en orden}}\par\vspace{{10pt}}
{{\fontsize{{12}}{{16}}\selectfont\color{{suave}}Las dos primeras dependen de terceros y conviene iniciarlas ya; la tercera convierte las estimaciones de los capítulos en datos.}}\par\vspace{{16pt}}
\begin{{tarjeta}}{{acento}}{{\linewidth}}
{{\fontsize{{11}}{{15}}\selectfont\color{{tinta}}\begin{{enumerate}}[leftmargin=18pt,itemsep=9pt,label={{\color{{acento}}\bfseries\arabic*}}]
{prio}
\end{{enumerate}}}}\end{{tarjeta}}\vspace{{20pt}}
{{\disp\fontsize{{15}}{{18}}\selectfont\bfseries\color{{oscuro}}Índice}}\par\vspace{{8pt}}
{{\fontsize{{11}}{{18}}\selectfont\color{{tinta}}
''' + '\n'.join(rf'\hyperref[{d["id"]}]{{{tex(d["eyebrow"])}: {tex(d["titulo"])}\dotfill\pageref{{{d["id"]}}}}}\\'
                for d, *_ in info) + r'''
}
}
'''
    for d, pdf, p, n in info:
        doc += apertura(d, p, n)
        doc += rf'\includepdf[pages=-,pagecommand={{}}]{{{pdf}}}' + '\n'
    doc += r'\end{document}' + '\n'

    texf = os.path.join(tmp, 'libro.tex')
    open(texf, 'w', encoding='utf-8').write(doc)
    for _ in range(2):
        r = subprocess.run(['xelatex', '-interaction=nonstopmode', '-halt-on-error', 'libro.tex'], cwd=tmp,
                           capture_output=True, text=True)
        if r.returncode:
            sys.exit(r.stdout[-3000:])
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    shutil.copy(os.path.join(tmp, 'libro.pdf'), OUT)
    shutil.rmtree(tmp)
    print('OK', OUT)


main()

from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Memoria_PlanGym_Proyecto.docx"
BLUE, PALE, DARK, GRAY = "1F4E79", "DCEAF5", "203040", "5B6570"
doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.27), Inches(11.69)
sec.top_margin, sec.bottom_margin = Inches(.78), Inches(.72)
sec.left_margin, sec.right_margin = Inches(.82), Inches(.82)
sec.header_distance, sec.footer_distance = Inches(.32), Inches(.35)
sec.different_first_page_header_footer = True

for name, size in [("Normal", 10), ("Title", 26), ("Heading 1", 17), ("Heading 2", 12)]:
    s = doc.styles[name]
    s.font.name, s.font.size = "Arial", Pt(size)
    s.font.color.rgb = RGBColor.from_string(BLUE if name != "Normal" else DARK)
    if name != "Normal":
        s.font.bold = True
        s.paragraph_format.keep_with_next = True
    s.paragraph_format.space_after = Pt(6)
doc.styles["Normal"].paragraph_format.line_spacing = 1.12

hp = sec.header.paragraphs[0]
hp.paragraph_format.tab_stops.add_tab_stop(Inches(6.35), WD_TAB_ALIGNMENT.RIGHT)
r = hp.add_run("PlanGym  |  Yago López Carracedo\tODAW2B · 2026–2027")
r.bold, r.font.size, r.font.color.rgb = True, Pt(8), RGBColor.from_string(BLUE)
fp = sec.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
r = fp.add_run("Memoria de proyecto · "); r.font.size = Pt(8); r.font.color.rgb = RGBColor.from_string(GRAY)
fld = OxmlElement("w:fldSimple"); fld.set(qn("w:instr"), "PAGE"); fp._p.append(fld)
sec.first_page_header.paragraphs[0].text = ""
sec.first_page_footer.paragraphs[0].text = ""

def shade(cell, color):
    shd = OxmlElement("w:shd"); shd.set(qn("w:fill"), color); cell._tc.get_or_add_tcPr().append(shd)

def table(headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
    for i, val in enumerate(headers):
        c=t.rows[0].cells[i]; c.text=str(val); shade(c, PALE); c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
        for r in c.paragraphs[0].runs: r.bold=True; r.font.size=Pt(8.5); r.font.color.rgb=RGBColor.from_string(BLUE)
    rep=OxmlElement("w:tblHeader"); rep.set(qn("w:val"),"true"); t.rows[0]._tr.get_or_add_trPr().append(rep)
    for row in rows:
        cells=t.add_row().cells
        for i,val in enumerate(row):
            cells[i].text=str(val); cells[i].vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for p in cells[i].paragraphs:
                p.paragraph_format.space_after=Pt(1); p.paragraph_format.space_before=Pt(1)
                for r in p.runs: r.font.size=Pt(8.2)
        if len(t.rows)%2==0:
            for c in cells: shade(c,"F6F9FB")
    if widths:
        for row in t.rows:
            for i,w in enumerate(widths): row.cells[i].width=Inches(w)
    doc.add_paragraph().paragraph_format.space_after=Pt(1)
    return t

def p(text="", style=None): return doc.add_paragraph(text, style=style)
def h(text, level=1): return doc.add_heading(text, level=level)
def bullets(items):
    for item in items: doc.add_paragraph(item, style="List Bullet")
def nums(items):
    for item in items: doc.add_paragraph(item, style="List Number")
def figure(path, caption, width=6.35):
    x=doc.add_paragraph(); x.alignment=WD_ALIGN_PARAGRAPH.CENTER; x.add_run().add_picture(str(path), width=Inches(width))
    x=doc.add_paragraph(caption); x.alignment=WD_ALIGN_PARAGRAPH.CENTER
    for r in x.runs: r.italic=True; r.font.size=Pt(8); r.font.color.rgb=RGBColor.from_string(GRAY)
def link(paragraph, label, url):
    rel=paragraph.part.relate_to(url,"http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",is_external=True)
    el=OxmlElement("w:hyperlink"); el.set(qn("r:id"),rel); run=OxmlElement("w:r"); props=OxmlElement("w:rPr")
    color=OxmlElement("w:color"); color.set(qn("w:val"),BLUE); props.append(color); run.append(props)
    text=OxmlElement("w:t"); text.text=label; run.append(text); el.append(run); paragraph._p.append(el)

# Cover
x=p(); x.alignment=WD_ALIGN_PARAGRAPH.CENTER; x.paragraph_format.space_before=Pt(54)
r=x.add_run("PLAN GYM"); r.bold=True; r.font.size=Pt(15); r.font.color.rgb=RGBColor.from_string(BLUE)
x=doc.add_paragraph("PlanGym", style="Title"); x.alignment=WD_ALIGN_PARAGRAPH.CENTER; x.paragraph_format.space_before=Pt(24)
x=p("Aplicación web para planificar rutinas y registrar entrenamientos"); x.alignment=WD_ALIGN_PARAGRAPH.CENTER
for r in x.runs: r.font.size=Pt(14); r.font.color.rgb=RGBColor.from_string(GRAY)
x=p("MEMORIA DEL PROYECTO"); x.alignment=WD_ALIGN_PARAGRAPH.CENTER
for r in x.runs: r.bold=True; r.font.size=Pt(12); r.font.color.rgb=RGBColor.from_string(BLUE)
table(["Dato","Información"],[
    ("Centro educativo","I.E.S. Fernando Wirtz Suárez · A Coruña"),
    ("Ciclo","Desarrollo de Aplicaciones Web · Grado Superior"),
    ("Módulo","Proyecto de Desarrollo de Aplicaciones Web · ODAW2B"),
    ("Alumno","Yago López Carracedo"),
    ("Periodo","Desde mediados de septiembre de 2026 · entrega prevista en diciembre"),
    ("Versión","2.0 · revisión de 24 de noviembre de 2026"),
],[1.7,4.8])
x=p("La planificación temporal es aproximada; no se registraron horas de dedicación."); x.alignment=WD_ALIGN_PARAGRAPH.CENTER
for r in x.runs: r.italic=True; r.font.size=Pt(9); r.font.color.rgb=RGBColor.from_string(GRAY)

# Abstract and contents
doc.add_page_break(); h("Abstract",1)
abstract=("PlanGym is a web application for planning gym routines and recording training activity. The project addresses a practical need: people who train independently often keep exercises, schedules and workout records in separate places, which makes it harder to follow a consistent plan. Its goal is to provide one browser-based workspace where a user can register, create and activate routines, assign exercises to weekdays, consult an exercise catalogue, mark completed or skipped days, and record sets, repetitions and weight. The application is implemented with Python and Flask. Its routes, services, repositories and SQLAlchemy models separate request handling, business rules and data access. SQLite stores account, routine and training records; the choice is justified by the project’s academic, single-instance scope and local Docker deployment. The exercise catalogue is retrieved from the public wger API through a dedicated client with timeout, short-lived cache and local fallback data. Responsive HTML, CSS and JavaScript provide the interface, while browser storage preserves an in-progress routine draft. Unit tests cover date validation, profile and routine rules, wger response handling and legacy database migration. The current build passes 20 automated tests. Public hosting and advanced progress analytics remain outside the present scope; the December delivery will include a demonstration and documented limitations.")
p(abstract)
x=p(); x.add_run("Keywords: ").bold=True; x.add_run("workout planning, training log, Flask, SQLite, fitness application")
doc.add_page_break(); h("Índice",1)
for item in ["1. Objetivo","2. Contexto del sector y necesidad","3. Alcance y requisitos","4. Planificación","5. Recursos y presupuesto","6. Arquitectura y diseño","7. Base de datos","8. Implementación por módulos","9. Calidad y pruebas","10. Ejecución y demostración","11. Resultados y conclusiones","12. Preparación de la exposición","Referencias y documentación de apoyo"]:
    x=p(item); x.paragraph_format.space_after=Pt(7); x.runs[0].font.color.rgb=RGBColor.from_string(BLUE)

# 1
doc.add_page_break(); h("1. Objetivo",1); h("1.1 Objetivo general",2)
p("Desarrollar una aplicación web que permita a una persona organizar rutinas de gimnasio y conservar un registro sencillo de sus entrenamientos en un mismo espacio. PlanGym se plantea como un proyecto académico de uso individual y ejecución local, no como un servicio comercial listo para producción.")
h("1.2 Objetivos específicos",2)
bullets(["Permitir el registro, inicio y cierre de sesión, con contraseñas almacenadas mediante hash.","Crear, consultar, editar, activar y eliminar rutinas, y asignar ejercicios por día de la semana.","Consultar un catálogo de ejercicios mediante wger y mostrar datos de respaldo si el servicio externo no responde.","Marcar días completados o descartados y guardar series, repeticiones y peso para ejercicios de una rutina propia.","Mantener un perfil básico y mostrar estadísticas sencillas de actividad.","Documentar arquitectura, datos, ejecución, pruebas y demostración del producto."])
h("1.3 Criterios de éxito",2)
table(["Criterio","Evidencia"],[("Gestión de cuenta","Rutas de registro/login/logout y sesiones Flask."),("Rutinas","Operaciones CRUD y ejercicios asociados a días."),("Seguimiento","Calendario, racha y registros de entrenamiento."),("Catálogo externo","Cliente wger con timeout, caché y fallback local."),("Calidad básica","20 pruebas automatizadas superadas en esta revisión."),("Entrega técnica","README, Docker Compose, Postman, EER, esquema y guía de estilos.")],[2,4.5])

# 2
doc.add_page_break(); h("2. Contexto del sector y necesidad",1); h("2.1 Sector productivo",2)
p("PlanGym se sitúa entre el desarrollo de aplicaciones web y los servicios digitales de actividad física. Centros deportivos y plataformas de entrenamiento utilizan herramientas digitales para ayudar a consultar ejercicios y registrar actividad. La necesidad concreta que aborda PlanGym es preparar una rutina semanal y revisar después qué se ha realizado.")
h("2.2 Empresa de referencia",2)
p("Como empresa de referencia del sector fitness se toma Basic-Fit N.V., operador europeo de clubes deportivos que también ofrece una aplicación móvil a sus miembros. Su informe anual de 2025 describe una organización con Management Board, Supervisory Board y Leadership Team; este último reúne funciones ejecutivas de operaciones, finanzas y área comercial, con departamentos centrales como IT, marketing, recursos humanos, legal y ESG. Se utiliza para contextualizar una empresa del sector; PlanGym no es un producto de Basic-Fit ni se integra con sus sistemas.")
p("Basic-Fit comunicó en su informe anual de 2025 más de 2.150 clubes y 5,8 millones de membresías al considerar también Clever Fit. La aplicación de Basic-Fit forma parte de su propuesta de membresía. Estas cifras ilustran la escala de un operador, pero no bastan para estimar el mercado de aplicaciones independientes.")
h("2.3 Necesidad y oportunidad",2)
p("La propuesta reúne planificación de rutinas, catálogo de ejercicios y seguimiento de sesiones. El público previsto son personas que entrenan por cuenta propia y desean registrar sus ejercicios sin depender de notas dispersas. Como inferencia a partir del alcance, una evolución posible sería ofrecer análisis de progreso y exportación de datos; antes habría que validar la demanda con usuarios reales y comparar privacidad, funciones y modelos de negocio.")
table(["Área de una empresa tipo","Responsabilidad relacionada"],[("Producto","Priorizar necesidades, alcance y objetivos."),("Desarrollo web","Implementar interfaz, API, reglas e integraciones."),("Datos y calidad","Diseñar modelo, pruebas e integridad."),("Operaciones","Entornos, almacenamiento, copias y despliegue."),("Atención y marketing","Comunicar el servicio y recoger comentarios.")],[2,4.5])
p("La tabla describe una organización funcional tipo; no se atribuye a Basic-Fit como su organigrama exacto.")

# 3
doc.add_page_break(); h("3. Alcance y requisitos",1); h("3.1 Incluido",2)
bullets(["Autenticación mediante formulario y sesión de servidor.","CRUD de rutinas y ejercicios asociados a días de entrenamiento.","Consulta de ejercicios por categoría y página, con datos de wger y respaldo local.","Calendario con días completados, descartados y cálculo de racha.","Registro diario de series, repeticiones y peso.","Perfil con cambio de nombre y contraseña.","Ejecución local y mediante Docker Compose."])
h("3.2 Fuera del alcance actual",2)
bullets(["Registro de alimentación y recomendaciones automáticas.","Estadísticas avanzadas y gráficas de evolución.","Alojamiento público con dominio y operación a escala.","Administración de gimnasios, entrenadores, pagos o suscripciones."])
h("3.3 Estado por áreas de módulo",2)
table(["Área","Estado","Evidencia / acción"],[("Bases de datos","Implementado con SQLite justificado","EER de 6 entidades, schema.sql, Normalizacion y semilla. Ejecutar migración en base existente."),("Servidor","Implementado en alcance académico","Flask por capas, CRUD, validación, sesiones, propiedad y wger; ampliar integración."),("Cliente","Implementado en alcance académico","Fetch/async, clase para localStorage, búsqueda/filtro/orden/páginas y error en rutinas."),("Interfaces","Implementado","Guía responsive, CSS, foco e iconos SVG Lucide; añadir capturas al cierre."),("Despliegue","Parcial","Docker Compose y ejecución documentados. Ramas producción/desarrollo quedan pendientes."),("Inglés profesional","Incluido","Abstract de un párrafo y palabras clave."),("Documentación","Implementada en repositorio","README, Postman, guía, EER, normalización y esquema.")],[1.25,1.6,3.65])
p("El documento técnico permite justificar SQLite si se explica el motivo técnico. Se conserva por el alcance académico, el almacenamiento en archivo y la ejecución local; no se afirma que sustituya a MySQL en escenarios con alta concurrencia.")

# 4
doc.add_page_break(); h("4. Planificación",1)
p("El trabajo comenzó aproximadamente a mediados de septiembre de 2026. Esta revisión es del 24 de noviembre y la entrega se prevé para diciembre. No se registraron horas ni un calendario diario, por lo que las ventanas de la tabla son orientativas, no tiempos reales.")
table(["Fase","Ventana orientativa","Resultado"],[("Análisis y diseño","Desde mediados de septiembre","Anteproyecto, alcance, estructura de datos y stack."),("Implementación","Septiembre–octubre","Autenticación, rutinas, calendario, perfil y wger."),("Ampliación y correcciones","Octubre–noviembre","Registro de entrenamientos, validaciones y ajustes de seguridad."),("Cierre","Noviembre–diciembre","Migración, pruebas integrales, memoria, evidencias y defensa.")],[1.5,1.55,3.5])
h("4.1 Secuencia de trabajo",2)
nums(["Revisar requisitos, concretar usuarios y separar alcance inicial de mejoras.","Diseñar entidades y relaciones antes de persistir rutinas y actividad.","Implementar rutas, servicios, repositorios y modelos; integrar wger mediante un cliente separado.","Revisar validaciones, errores, autenticación y ejecución con Docker.","Ejecutar pruebas, actualizar documentación y preparar una demostración de los casos principales."])
h("4.2 Riesgos",2)
table(["Riesgo","Respuesta"],[("wger no disponible","Timeout, caché breve y datos locales de respaldo."),("Cambio de esquema","Migración explícita con copia .bak y conservación de registros."),("Sesiones al reiniciar","Definir PLANGYM_SECRET_KEY estable en entorno."),("Crecimiento del alcance","Mantener fuera alimentación, IA, hosting público y analítica avanzada."),("Ramas pendientes","Revisar el requisito Git antes de cerrar la entrega.")],[2.0,4.5])

# 5 budget
doc.add_page_break(); h("5. Recursos y presupuesto",1); h("5.1 Medios",2)
table(["Recurso","Uso","Coste directo"],[("Ordenador personal","Desarrollo local y pruebas","0 € incremental; ya disponible."),("Internet","Documentación y API wger","0 € incremental; conexión existente."),("Python, Flask, SQLAlchemy, SQLite","Desarrollo y persistencia","0 €; software libre/gratuito."),("Docker Compose","Ejecución reproducible","0 € en uso académico."),("wger","Catálogo de ejercicios","0 € en uso público descrito."),("Lucide SVG","Iconos","0 €; licencia ISC incluida.")],[1.7,2.7,2.1])
h("5.2 Estimación económica",2)
p("El gasto directo del alumno es 0 €. No se registraron horas, por lo que no se atribuye coste real de mano de obra. Como escenario profesional equivalente se estiman 100–160 horas, hipótesis académica que debe sustituirse por horas reales si se registran. La referencia es 30.904,37 € brutos anuales para el nivel A1 del Área 3 en las tablas salariales 2026 del convenio estatal TIC, dividido entre 1.800 horas máximas anuales: unos 17,17 €/h. No incluye cotizaciones empresariales, IVA, amortización de equipo ni gastos indirectos.")
table(["Concepto","Base","Coste"],[("Trabajo equivalente","100–160 h × 17,17 €/h","1.717–2.747 €"),("Software / API / servicios","Herramientas libres o gratuitas","0 €"),("Equipo y conexión","Recursos existentes; coste incremental no medido","0 €"),("Desembolso real","Gastos directos pagados por el alumno","0 €"),("Valor profesional orientativo","Trabajo equivalente más gastos incrementales","1.717–2.747 €")],[1.9,2.8,1.8])
p("La valoración de trabajo no es factura, nómina ni registro de horas realizadas. El salario usado es una referencia publicada; las horas son una hipótesis.")

# 6 architecture
doc.add_page_break(); h("6. Arquitectura y diseño",1)
p("PlanGym es una aplicación web servida por Flask. La interfaz utiliza plantillas Jinja y JavaScript asíncrono. Las rutas reciben solicitudes; los servicios validan y aplican reglas; los repositorios consultan SQLite mediante SQLAlchemy. La integración externa está separada en el cliente wger.")
figure(ROOT/"PlanGym_arquitectura.png","Figura 1. Capas de la aplicación e integración con wger.")
table(["Capa","Tecnologías","Responsabilidad"],[("Cliente","HTML/Jinja, CSS, JavaScript, Fetch, localStorage","Interfaz, eventos, borrador y solicitudes."),("Servidor","Python 3.12, Flask, Flask-Session","Rutas, sesiones y registro de peticiones."),("Aplicación","Servicios, repositorios, SQLAlchemy","Reglas, validación y persistencia."),("Datos","SQLite","Archivo local para cuentas, rutinas y actividad."),("Servicio externo","wger","Catálogo consultado mediante cliente separado."),("Ejecución","Docker, Compose","Contenedor y volumen de datos.")],[1.25,2.25,3.0])
h("6.1 Interfaz",2)
p("La página de acceso y el dashboard se adaptan a móvil y escritorio. La guía de estilos define dos familias tipográficas, colores semánticos, tokens CSS, botones, tarjetas, foco visible, iconos Lucide SVG y breakpoints. Las rutinas admiten búsqueda por nombre o ejercicio, filtro por estado, orden y paginación de cinco resultados.")
p("localStorage solo conserva el borrador temporal de ejercicios seleccionados al preparar una rutina. Cuenta, rutinas y actividad se guardan en el servidor y en la base de datos.")

# 7 db
doc.add_page_break(); h("7. Base de datos",1); h("7.1 Elección de SQLite",2)
p("SQLite se conserva porque la aplicación es una entrega académica de una instancia local, sin objetivo actual de concurrencia elevada ni de administración de un servidor separado. SQLAlchemy mantiene encapsulado el acceso a los datos. Si el proyecto se publica o crece, se debería evaluar MySQL y planificar la migración.")
h("7.2 Entidades y relaciones",2)
p("El esquema tiene seis entidades: usuarios, rutinas, rutina_ejercicios, registros_ejercicios, dias_completados y dias_descartados. Relaciones: Usuario–Rutina (1:N), Rutina–RutinaEjercicio (1:N), RutinaEjercicio–RegistroEjercicio (1:N), Usuario–marca diaria (1:N). La propiedad de un registro se obtiene siguiendo ejercicio → rutina → usuario.")
figure(ROOT/"PlanGym_entidad.png","Figura 2. Modelo EER con claves y cardinalidades mínimas/máximas.")
h("7.3 Normalización y esquema",2)
p("Los campos contienen valores atómicos y cada tabla tiene clave primaria simple. Los datos de usuario, rutina, ejercicio y actividad se separan. Se eliminó id_usuario redundante de registros_ejercicios: la propiedad se deriva desde ejercicio de rutina, pasando por rutina hasta usuario. Normalizacion detalla dependencias funcionales y el análisis hasta 3FN.")
p("app/database/schema.sql documenta tablas, claves y restricciones. La aplicación activa las claves foráneas SQLite. Antes de iniciar una base existente de la versión anterior, ejecutar app/database/migrate_normalize_registros.py: crea data/plangym.db.bak y conserva los campos de cada registro. app/database/seed_demo.py genera cuenta y rutina de ejemplo usando PLANGYM_DEMO_PASSWORD; no hay contraseña fija en el código.")

# 8 modules
doc.add_page_break(); h("8. Implementación por módulos",1); h("8.1 Servidor",2)
bullets(["Blueprints para autenticación, rutinas, calendario, perfil y ejercicios.","Servicios validan fechas, nombre de rutina, límites de entrenamiento y correo.","CRUD de rutinas y comprobación de que el usuario actúa sobre sus propios datos.","Sesiones de servidor; contraseñas almacenadas con generate_password_hash/check_password_hash.","Respuestas JSON con códigos 400, 401 y 404 en las rutas de datos.","wger: timeout de 10 s, caché de 60 s, adaptación de respuesta y fallback local."])
h("8.2 Cliente",2)
p("JavaScript gestiona eventos, navegación, formularios y Fetch/async. LocalStorageRepository encapsula lectura y escritura del borrador. Rutinas incluye búsqueda, filtro, orden, paginación y estados de carga, éxito y error. Los valores insertados en la vista se escapan para reducir el riesgo de inyección HTML.")
h("8.3 Interfaces",2)
p("Las plantillas usan HTML/Jinja. Los estilos CSS incluyen breakpoints, foco visible, transiciones y variables. La iconografía usa un conjunto Lucide SVG local con licencia ISC junto a los activos.")
h("8.4 Despliegue y documentación",2)
p("Dockerfile instala dependencias fijadas, copia la aplicación y expone 8080. Compose monta ./data en /data. PLANGYM_SECRET_KEY permite una clave persistente; debug está desactivado. No hay hosting público. Las ramas Git desarrollo/producción siguen pendientes para una revisión posterior.")
p("postman/PlanGym_postman.json contiene 20 solicitudes agrupadas por autenticación, rutinas, calendario, ejercicios y perfil. Las rutas protegidas necesitan la cookie de sesión.")

# 9 quality
doc.add_page_break(); h("9. Calidad y pruebas",1)
p("La suite actual contiene 20 pruebas automatizadas con unittest. python -m unittest discover -s app/tests -v finalizó con 20 correctas. La prueba de migración utiliza un archivo de prueba y no modifica data/plangym.db.")
table(["Grupo","N.º","Cobertura"],[("Calendario",4,"Mes, año y fechas válidas/imposibles."),("Correo",2,"Correo válido y formato incompleto."),("Rutinas y registros",6,"Normalización, días y límites de registros."),("Perfil",4,"Nombre y contraseña inválidos."),("Cliente wger",3,"Descripción, filtro local y detalle de respaldo."),("Migración",1,"Elimina campo redundante y conserva datos y copia .bak.")],[1.6,.55,4.3])
h("9.1 Seguimiento de calidad",2)
table(["Indicador","Comprobación"],[("Integridad","Claves foráneas y validación de series, repeticiones y peso."),("Servicio externo","Timeout, caché y fallback."),("Seguridad","Hash, sesiones, clave externa al código y debug desactivado."),("Interfaz","Probar móvil/escritorio, errores, teclado y consistencia visual."),("Cambios","Actualizar README, pruebas y memoria con cada cambio funcional.")],[1.55,4.9])
p("Las pruebas cubren reglas de servicio y migración, pero no sustituyen las pruebas integrales desde navegador ni pruebas automatizadas de todos los endpoints. Antes de entregar se debe recorrer la aplicación con cuenta de demostración y guardar capturas o vídeo.")

# 10 run/demo
doc.add_page_break(); h("10. Ejecución y demostración",1); h("10.1 Ejecución local",2)
nums(["Instalar Python 3.12 y ejecutar pip install -r app/requirements.txt.","Definir PLANGYM_SECRET_KEY para conservar sesiones entre reinicios.","En una base antigua, ejecutar python app/database/migrate_normalize_registros.py antes de arrancar.","Iniciar python app/main.py y abrir http://localhost:8080.","Para una cuenta demo vacía, definir PLANGYM_DEMO_PASSWORD y ejecutar python app/database/seed_demo.py."])
h("10.2 Docker",2)
p("Definir PLANGYM_SECRET_KEY, ejecutar docker compose build y docker compose up. Abrir http://127.0.0.1:8080. El volumen conserva la base en data. Migrar una base existente antes del arranque.")
h("10.3 Recorrido de demostración",2)
nums(["Registrar cuenta o iniciar sesión.","Consultar catálogo, filtrar categoría y abrir detalle de ejercicio.","Crear rutina, asignar ejercicios a días y activarla.","Buscar, filtrar, ordenar y recorrer páginas de rutinas.","Marcar día, revisar calendario y registrar series, repeticiones y peso.","Cambiar datos del perfil y cerrar sesión.","Mostrar validación fallida o explicar respuesta controlada y fallback de wger."])

# 11 conclusions
doc.add_page_break(); h("11. Resultados y conclusiones",1); h("11.1 Resultado actual",2)
p("PlanGym reúne gestión de usuarios, rutinas, ejercicios, calendario y actividad en una aplicación web local. Integra un catálogo externo con alternativa de respaldo, utiliza ORM y separa rutas, reglas y persistencia. El modelo evita duplicar la referencia del usuario en los registros y cuenta con migración de datos protegida por copia de seguridad. La revisión técnica actual tiene 20 pruebas superadas.")
h("11.2 Conclusiones",2)
p("El proyecto integra programación web, persistencia, diseño, validación, APIs, pruebas y despliegue en contenedor. Mantiene un alcance consciente: seguimiento básico para una persona y ejecución local. La arquitectura permite explicar dónde se valida cada dato, cómo se conserva la actividad y qué hace la aplicación si falla el catálogo externo.")
h("11.3 Limitaciones y siguientes pasos",2)
bullets(["Ejecutar la migración en la base local antes de usar la nueva versión.","Validar recorridos en navegador y guardar evidencias de funcionamiento y errores.","Crear ramas de desarrollo y producción antes de cerrar la entrega.","Valorar pruebas de integración, estadísticas y búsqueda avanzada como evolución.","Para publicación pública, evaluar MySQL, HTTPS, gestión estable de secretos y copias."])

# 12 oral defense
doc.add_page_break(); h("12. Preparación de la exposición",1)
p("La exposición debe explicar problema, objetivos, fases, arquitectura, persistencia y funcionamiento. La demostración seguirá una secuencia preparada con cuenta y datos de ejemplo, relacionando cada requisito con una acción visible.")
table(["Bloque","Contenido","Evidencia"],[("Introducción","Necesidad, público y alcance","Contexto y objetivos."),("Diseño","Arquitectura y EER","Diagramas de capas y datos."),("Funcionamiento","Cuenta, rutina, ejercicio y calendario","Recorrido de navegador y Postman."),("Calidad","Validación, fallback y pruebas","20 tests y ejemplo de error controlado."),("Cierre","Resultados, límites y evolución","Conclusiones y siguientes pasos.")],[1.25,2.5,2.75])
p("El nombre del tutor no se incluye porque no se facilitó. La duración de la exposición se ajustará a las indicaciones del equipo docente.")

# References
doc.add_page_break(); h("Referencias y documentación de apoyo",1); h("Documentos del módulo",2)
bullets(["Curriculum_proxecto_DAW.pdf · currículo y resultados de aprendizaje.","Requisitos técnicos proxecto ODAW2B (1).pdf · requisitos por módulos.","AVALIACIÓN DO MÓDULO DE PROXECTO (DAW).pdf · criterios de evaluación."])
h("Fuentes externas",2)
x=p("Basic-Fit N.V., Annual Report 2025. "); link(x,"Informe anual","https://annualreport.basic-fit.com/2025/"); link(x," · Gobierno corporativo","https://annualreport.basic-fit.com/2025/mbr/corporate-governance/")
x=p("BOE, actualización 2026 de tablas salariales del convenio estatal TIC. "); link(x,"BOE-A-2026-9024","https://boe.es/buscar/doc.php?id=BOE-A-2026-9024")
x=p("BOE, XIX Convenio colectivo estatal; jornada anual máxima de 1.800 horas. "); link(x,"BOE-A-2025-7766","https://boe.es/diario_boe/txt.php?id=BOE-A-2025-7766")
h("Material técnico del proyecto",2)
bullets(["Readme.md · instalación, ejecución, migración, demo y pruebas.","Normalizacion · dependencias y análisis 1FN–3FN.","app/database/schema.sql · esquema SQLite.","app/database/migrate_normalize_registros.py · migración con copia de seguridad.","app/database/seed_demo.py · datos demo con contraseña definida en entorno.","PlanGym_entidad.png y PlanGym_arquitectura.png · modelo y arquitectura.","Guia_Estilos_PlanGym.md · sistema visual.","postman/PlanGym_postman.json · colección de solicitudes HTTP."])

doc.core_properties.title="PlanGym: aplicación web para planificar rutinas y registrar entrenamientos"
doc.core_properties.subject="Memoria del proyecto de Desarrollo de Aplicaciones Web"
doc.core_properties.author="Yago López Carracedo"
doc.core_properties.keywords="PlanGym, DAW, Flask, SQLite, entrenamiento"
doc.save(OUT)
print(OUT)

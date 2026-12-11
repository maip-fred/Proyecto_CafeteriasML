# Recetas del proyecto (PLAN.md §5.6). Corre `just` sin argumentos para ver la lista.

set dotenv-load := true
set windows-shell := ["powershell.exe", "-NoLogo", "-Command"]

# Muestra las recetas disponibles
default:
    @just --list

# Instala el entorno (uv sync) y registra el kernel `cafes` para Jupyter
setup:
    uv sync
    uv run python -m ipykernel install --user --name cafes --display-name "Python (cafes)"

# Descarga las fuentes que faltan (unos 470 MB) y comprueba que sean las mismas del manifest (ej.: just datos --solo denue_2020_11)
datos *args:
    uv run python -m cafes.descarga {{args}}

# Baja el INPC con la API del INEGI (necesita INEGI_TOKEN en .env) a data/manual/inpc_mensual.csv
inpc:
    uv run python -m cafes.inpc

# Arma los dos Excel de la auditoría (uno por revisión) en data/processed/, desde la hoja del notebook 02
auditoria-excel:
    uv run python -m cafes.hoja_auditoria excel

# Pasa las respuestas de los Excel llenados a data/manual/auditoria_respuestas.csv (sin borrar las capturadas)
auditoria-importar *archivos:
    uv run python -m cafes.hoja_auditoria importar {{archivos}}

# Revisa que cada archivo de data/raw coincida con su SHA-256 del manifest
verificar:
    uv run python -m cafes.descarga --verificar

# Baja a models/ los dos modelos congelados (release `modelo-congelado` de GitHub) y comprueba su SHA-256
modelos:
    uv run python -m cafes.descarga --modelos

# Armoniza las ediciones del DENUE a data/interim/denue_<edicion>.parquet
interim:
    uv run python -m cafes.denue

# Corre todas las pruebas (ej.: just test -k fecha)
test *args:
    uv run pytest {{args}}

# Corre solo las pruebas que no necesitan data/raw (las que corre cualquiera recién clonado)
test-rapido:
    uv run pytest -m "not datos"

# Revisa el estilo sin cambiar nada
lint:
    uv run ruff check .
    uv run ruff format --check .

# Corrige el formato y lo que ruff pueda arreglar solo
formato:
    uv run ruff format .
    uv run ruff check --fix .

# Ejecuta un notebook en su lugar (ej.: just nb 00_datos), sin guardar marcas de hora, para que dos corridas den el mismo archivo
nb nombre:
    uv run jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.record_timing=False notebooks/{{nombre}}.ipynb

# Ejecuta todos los notebooks en el orden en que dependen unos de otros (README, "Los notebooks, en orden")
notebooks:
    just nb 02_enlace_etiqueta
    just nb 01_negocio
    just nb 00_datos
    just sellar
    just nb 04_variables
    just nb 04b_cohorte_b
    just sellar-variables
    just nb 03_eda_calidad
    just nb 05_modelado
    just nb 05b_modelo_b
    just nb 06_evaluacion
    just nb 07_zonas
    just nb 08_despliegue
    just nb 09_monitoreo
    just nb 10_dml_cadenas
    just comparar

# Compara las tablas recién generadas con las publicadas y dice si dan lo mismo (el último decimal no cuenta)
comparar:
    uv run python -m cafes.comparar

# Sella el test (PLAN.md §9.1, D22): bloques, 12 de test y banda. Si data/manual/bloques.csv existe, usa esos bloques
sellar:
    uv run python -m cafes.particion

# Escribe la X del test con el mismo código que la del entrenamiento, sin mostrarla (PLAN.md §10.5); imprime solo filas, columnas y SHA-256
sellar-variables:
    uv run python -m cafes.particion --variables

# La ficha de una ubicación: just ficha 19.35 -99.1622 (también --inversion, --utilidad, --web, --estrato, …); necesita los notebooks 04 a 07
ficha lat lon *args:
    uv run python -m cafes.ficha --lat {{lat}} --lon {{lon}} {{args}}

# Congela en preregistro.md la etiqueta (just congelar etiqueta y_enlace_rs), la lista de variables (just congelar variables) o el modelo (just congelar modelo)
congelar *args:
    uv run python -m cafes.preregistro {{args}}

# Abre el test UNA vez (PLAN.md §12.1): exige el modelo congelado, lo anota en reports/tablas/registro_test.csv y corre el notebook 06. Con --forzar lo abre otra vez (queda registrado)
evaluar-test *args:
    uv run python -m cafes.particion --abrir-test {{args}}
    just nb 06_evaluacion

# Ensayo de punta a punta de las Fases 3 (§14) a 6 con etiquetas AL AZAR y un test falso, en una copia aislada del repositorio (no toca este). Con --completo usa los ajustes del plan (horas)
ensayo *args:
    uv run python -m cafes.ensayo {{args}}

# Reproduce todo desde un clon limpio: entorno, datos y modelos verificados, pruebas y notebooks
reproducir:
    just setup
    just datos
    just verificar
    just modelos
    just interim
    just test
    just notebooks

# Genera el reporte, el guion y la explicación en PDF, con las cifras de las tablas (--final: falla si falta alguna; --solo reporte: uno solo)
pdf *args:
    uv run python -m cafes.reporte {{args}}

# Abre el mapa en http://localhost:8000 (como archivo, OpenStreetMap no manda el fondo de calles)
mapa:
    uv run python -m http.server 8000 --bind 127.0.0.1 --directory docs

# Genera la presentación, docs/presentacion.html (interactiva) y reports/diapositivas.pdf, con las cifras de las tablas (--final: falla si falta algo)
diapositivas *args:
    uv run python -m cafes.diapositivas {{args}}

# Baja la afluencia del Metro (STC 2014 y 2019, portal de la CDMX 2024-2025) y escribe data/manual/afluencia_metro_anual.csv [Nv2]
afluencia:
    uv run python -m cafes.afluencia

# Regenera el PDF de la propuesta con sus citas
propuesta:
    uv run python propuesta/generar_pdf.py

# Regenera la lista de referencias de FUENTES.md desde referencias.bib
referencias:
    uv run python estilos/listar_referencias.py

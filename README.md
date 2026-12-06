# Salud Animal México

Observatorio nacional de registros públicos de vacunación antirrábica y esterilización de perros y gatos. El nombre previsto del repositorio en GitHub es `salud-animal-mexico`.

## Aplicación nacional en Windows

Para una instalación nueva, ejecuta estos comandos desde la raíz del repositorio en PowerShell. El modelo y el mapa se generan dentro de `work/`.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
New-Item -ItemType Directory -Force work | Out-Null
.\.venv\Scripts\python.exe scripts/modelo_nacional.py
.\.venv\Scripts\python.exe -c "from urllib.request import urlretrieve; urlretrieve('https://gaia.inegi.org.mx/wscatgeo/v2/geo/mgee', 'work/inegi-entidades-original.geojson')"
.\.venv\Scripts\python.exe scripts/mapa_nacional.py
```

Abre dos terminales desde la raíz, una para cada comando.

```powershell
.\.venv\Scripts\python.exe -m uvicorn api_nacional:app --host 127.0.0.1 --port 8000
```

```powershell
.\.venv\Scripts\python.exe -m streamlit run panel_nacional.py --server.address 127.0.0.1 --server.port 8501
```

El panel está en http://127.0.0.1:8501 y la documentación interactiva de la API en http://127.0.0.1:8000/docs. SQLite es el motor local por defecto. El conector PostgreSQL usa `DATABASE_URL` y el esquema nacional tiene su propia tabla de entidades.

El mapa utiliza una copia simplificada para visualización. El original de INEGI se conserva para cualquier análisis espacial posterior.

El almacén municipal se organiza por clave de entidad en `outputs/almacen-municipal/`. En la clave 21, `fuentes-originales/` conserva los registros, el catálogo y la documentación de respaldo de Puebla. Las descargas locales correspondientes están en `work/fuentes-locales/21/`.

La API integra `outputs/investigacion-final-conteos.csv` con los archivos `registros.csv` del almacén municipal. El dashboard muestra la disponibilidad de registros por entidad, año, servicio y especie, con una tabla descargable que conserva la unidad, el periodo y la fuente. Los acumulados que abarcan varios años y los registros sin año inequívoco se incluyen en **Todos los años**. Los puntajes históricos mantienen su propia tabla por tratarse de otra unidad de medida. El simulador sigue disponible por API para la evidencia técnica de la rúbrica.

El modelo K-means se ajusta con dos puntajes publicados en 2018. Selecciona entre 2, 3 y 4 grupos mediante 24 particiones de 2018. Emplea Silueta y ARI de estabilidad, y usa 2 grupos como referencia. Evalúa la asignación en 2019, para las mismas entidades en otro año. Esto mide separación y estabilidad histórica en el catálogo nacional. Los grupos describen puntajes del programa. Los conteos de actividad y la simulación se consultan por separado. La evaluación se guarda en `outputs/evaluacion-perfiles-nacionales.json`.

## Verificación local

Con la API y el panel iniciados, en una tercera terminal ejecuta:

```powershell
Invoke-RestMethod 'http://127.0.0.1:8000/salud'
(Invoke-RestMethod 'http://127.0.0.1:8000/mapa').features.Count
(Invoke-RestMethod 'http://127.0.0.1:8000/indicadores/21?servicio=esterilizacion').observaciones.Count
Invoke-RestMethod 'http://127.0.0.1:8501/_stcore/health'
```

La API debe indicar estado operativo, el mapa debe devolver 32 entidades y la consulta de Puebla debe devolver registros. Streamlit debe responder `ok`. En el navegador, selecciona un año y una especie, cambia la entidad y descarga el CSV desde la tabla de registros.

El [manual de despliegue](deploy/README.md) documenta el almacén S3, PostgreSQL, los servicios persistentes y las pruebas de la demo en EC2.

# Planeación municipal de campañas caninas en Puebla

Prototipo local para Explorar Puebla, Comparar municipios y Planear una campaña. El inventario y el diagnóstico de fuentes están en `outputs/diagnostico-fase-1.md`.

## Reproducir el análisis local

Con Python 3.10 o superior desde la raíz, crea un entorno virtual, instala `requirements.txt` y descarga los originales de INEGI. En PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
New-Item -ItemType Directory -Force work,outputs | Out-Null
.\.venv\Scripts\python.exe -c "from urllib.request import urlretrieve; urlretrieve('https://gaia.inegi.org.mx/wscatgeo/v2/mgem/21', 'work/inegi-municipios.json'); urlretrieve('https://gaia.inegi.org.mx/wscatgeo/v2/geo/mgem/21', 'work/inegi-geometria.json')"
.\.venv\Scripts\python.exe scripts/extraccion_inegi.py
.\.venv\Scripts\python.exe scripts/contexto_territorial.py
.\.venv\Scripts\python.exe scripts/modelo_territorial.py
```

## Bitácora técnica

- Entendimiento del problema. Se distinguen conteos observados, perfiles, indicadores indirectos y supuestos del usuario.
- Entendimiento de datos. Se cruzaron 217 municipios entre catálogo y geometrías. Tras revisar los catálogos estatales, la serie comparable por especie, servicio, municipio y periodo sigue sin verificarse. Las jornadas aisladas se conservan con su unidad y procedencia.
- Preparación. Área aproximada en UTM 14N y densidad humana con población de 2020. Existe colindancia cuando dos geometrías comparten más de un metro de frontera. El análisis considera solo municipios poblanos y no mide conectividad vial.
- Modelado. K-means minimiza la suma de distancias euclidianas cuadradas de cada municipio a su centro asignado. Aplica log(1+x) y estandarización a población, densidad humana y número de vecinos. El ajuste de cada transformación se realiza dentro de cada partición de entrenamiento.
- Evaluación. Se comparan 2 a 6 grupos en cuatro repeticiones de cinco particiones. La configuración de dos grupos sirve de referencia. Se registran Silueta, Davies-Bouldin y estabilidad ARI entre particiones. Se selecciona la mayor Silueta entre configuraciones con todos los grupos presentes y al menos dos municipios por grupo de validación. La evaluación aleatoria mide separación y estabilidad dentro del marco de Puebla. Una evaluación espacial por regiones queda pendiente.
- Despliegue pendiente. Faltan carga relacional, S3, FastAPI, Streamlit, servicio remoto y comprobación pública.

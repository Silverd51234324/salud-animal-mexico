# Fase 1 · Viabilidad de datos municipales en Puebla

Consulta del 1 de diciembre de 2026. Diagnóstico provisional con evidencia descargada. La base final sigue pendiente de la revisión de series oficiales.

## Ampliación del 2 de diciembre de 2026

La revisión manual de fuentes oficiales añadió 14 filas a la muestra. La cobertura observada acumulada es de 3 de 217 municipios para vacunación y 4 de 217 para esterilización, contando especies conjuntas o sin desglose. Solo Ixtepec y Puebla capital tienen observaciones municipales de esterilización exclusivamente canina en esta muestra ampliada. Los datos históricos, avances y jornadas se conservan con sus propios alcances.

| Institución y referencia | Evidencia incorporada | Límite de comparabilidad |
|---|---|---|
| [Gobierno de Puebla e IBA, Ixtepec](https://puebla.gob.mx/index.php/noticias/item/19517-puebla-impulsa-proteccion-y-bienestar-animal-en-ixtepec) | Una jornada publicada el 4 de julio de 2025. 30 perros y 10 gatos esterilizados. | Dos filas por especie, una jornada. |
| [Comité Municipal de Salud de San Andrés Cholula, p. 3 y 13 del PDF](https://transparencia.sach.gob.mx/wp-content/uploads/2023/09/SegundaSesionOrdinaria26Agosto2023.pdf#page=3) | 250 y 606 esterilizaciones en los primeros dos trimestres de 2023. Tabla de dosis aplicadas de 2019 a 2023. | Perros y gatos juntos. El avance de 2023 es parcial y la cifra de 2021 tiene un asterisco en la fuente. La campaña de 6,037 dosis no se suma al avance de 6,736 porque los alcances pueden superponerse. |
| [Ayuntamiento de Tehuacán, p. 11 del informe](https://transparencia.tehuacan.gob.mx/media/files/Transparencia/14.Informes/Primer%20Informe%20de%20Gobierno.pdf#page=11) | 2,321 esterilizaciones y 7,579 dosis en el primer informe presentado en febrero de 2015. | Cifras de un informe de gestión con especies sin desglose. |
| [Ayuntamiento de Puebla](https://pueblacapital.gob.mx/noticias/capital-imparable/avanza-gobierno-de-la-ciudad-en-materia-de-bienestar-animal) | Enero a noviembre de 2025. 4,422 esterilizaciones caninas, 7,615 felinas y 73,378 dosis sin desglose por especie. | Evitar sumar con boletines de jornadas del mismo intervalo. |

Se citan conteos agregados; licencia de redistribución del documento original por verificar. La pestaña de observaciones filtra por año de publicación; el campo de alcance documenta el periodo del dato. El CSV de cobertura conserva las ausencias como estados explícitos. El CSV de escenarios contiene 1,302 ejemplos de capacidad, con tres supuestos de jornadas por municipio y servicio. Estas cifras son hipotéticas y no se usan como evidencia, necesidad, pronóstico ni etiqueta de entrenamiento.

### Revisión de etiquetas para entrenamiento

| Servicio | Filas observadas | Etiquetas caninas con clave municipal | Decisión |
|---|---:|---:|---|
| Vacunación | 9 | 0 | Las ocho filas con clave son mixtas o sin desglose. La fila exclusivamente canina agrupa dos sedes sin clave municipal. La serie de San Andrés Cholula describe actividad conjunta y contiene un periodo parcial. |
| Esterilización | 8 | 2 | Los conteos caninos son de Ixtepec y Puebla capital, con alcances de una jornada y enero a noviembre de 2025, respectivamente. No hay suficientes periodos comparables para entrenar y evaluar un pronóstico. |

La versión actual conserva el modelo exploratorio de perfiles territoriales, entrenado con indicadores oficiales de INEGI. Las 17 observaciones de servicios se usan para consulta, cobertura y trazabilidad. El mapa permite elegir cobertura observada, capacidad hipotética o contexto territorial.

Se revisaron los XLSX oficiales del [portal estatal de datos abiertos](https://sei.puebla.gob.mx/fichas/datos-abiertos). El catálogo tiene 141 indicadores y 342 variables. La búsqueda sin acentos por antirrábica, esterilización, canino, zoonosis y bienestar animal no encontró coincidencias. También se descargaron los catálogos de municipios, microrregiones y macrorregiones. Esos archivos enumeran las entidades de cada nivel, pero el catálogo de municipios no trae su región. Falta verificar una fuente oficial que permita asignar cada municipio a una región.

| Fuente | Periodo y granularidad | Uso y límites | Condiciones de uso |
|---|---|---|---|
| [INEGI, catálogo municipal](https://gaia.inegi.org.mx/wscatgeo/v2/mgem/21) | Censo 2020, 217 municipios, habitantes y viviendas | Claves de unión y contexto territorial para ambos servicios. La población es humana. | [Términos de INEGI](https://www.inegi.org.mx/inegi/terminos.html) |
| [INEGI, Marco Geoestadístico](https://gaia.inegi.org.mx/wscatgeo/v2/geo/mgem/21) | Diciembre 2025, 217 geometrías municipales | Unión cartográfica. Permite evaluar contigüidad y dispersión territorial. | [Términos de INEGI](https://www.inegi.org.mx/inegi/terminos.html) |
| [Secretaría de Salud, SINBA/SIS](https://sinba.salud.gob.mx/cuboSIS/SISprogramasSustantivos) | Cubo preliminar 2000–2024, corte diciembre 2025. Granularidad de filas aún sin verificar. | Fuente candidata para ambos servicios. Interfaz de tabla dinámica heredada. Descarga de datos todavía sin comprobar. | Permisos de reutilización por confirmar antes de redistribuir. |
| [Secretaría de Salud, manual CAMEXC, p. 188 del PDF](https://epidemiologia.salud.gob.mx/gobmx/salud/documentos/manuales/04_Manual_CAMEXC.pdf#page=188) | Manual, no serie de datos | Identifica códigos RAV de vacunación y RAM21–RAM44 de esterilización por especie, sexo y edad. Solicitar catálogo por año para evitar duplicar subtotales. | Consulta documental, licencia específica por verificar. |
| [Gobierno de Puebla e IBA, jornada de Puebla capital](https://www.puebla.gob.mx/index.php/noticias/item/19568-iba-impulsa-proteccion-y-bienestar-animal-en-puebla) | Nota publicada el 8 de julio de 2025, una jornada. 36 dosis y 87 esterilizaciones de perros y gatos en conjunto. | Actividad observada de una jornada. Sin atribución canina ni extrapolación mensual o anual. | Cifras agregadas citadas. Licencia de republicación del original por verificar. |
| [Salud y SEDIF, caninos bajo resguardo](https://www.puebla.gob.mx/index.php/noticias/item/25478-salud-y-sedif-aplican-vacunas-antirrabicas-a-caninos-bajo-resguardo) | Nota publicada el 14 de octubre de 2026, dos sedes, 98 dosis | Conteo canino de una jornada. La nota publica un total de dos sedes sin claves municipales. Se conserva sin asignación municipal para evitar geocodificar por el encabezado. | Cifras agregadas citadas. Licencia de republicación del original por verificar. |
| [Ayuntamiento de Puebla, catálogo de jornadas](https://datos.pueblacapital.gob.mx/dataset/jornadas-de-esterilizaci%C3%B3n-y-vacunaci%C3%B3n-antirr%C3%A1bica/resource/e963b39c-7832-4f98-8946) | Recurso de abril 2024, municipio de Puebla | Portal localizado. Formato descargable, columnas y diferencia entre agenda y ejecución pendientes de verificar. | Consultar licencia del recurso al obtenerlo. |
| [Puebla, Primer Informe de Gobierno](https://poramorapuebla.org/primer_informe_de_gobierno_2025.pdf#page=60) | Informe 2025. El índice muestra resultados agregados; desglose municipal sin verificar. | El original devolvió HTTP 403 al descargar. Se excluyó de la muestra cuantitativa. | Pendiente de verificación. |
| [Puebla, API de información municipal y regional](https://sei.puebla.gob.mx/fichas/datos-abiertos/api/docs) | Catálogo/API candidata. Periodo y región pendientes de verificación. | La documentación y especificación OpenAPI devolvieron HTTP 502 en la consulta web. | Pendiente de verificación. |

## Diagnóstico inicial · Vacunación antirrábica canina

La muestra incluye 98 dosis caninas reportadas por dos sedes y una jornada distinta con 36 dosis de perros y gatos sin desglose. No hay una serie canina municipal comparable verificada. Si SINBA o Salud Puebla entregan una serie con comparabilidad y cobertura, el objetivo supervisado candidato será **dosis caninas registradas en el siguiente periodo por municipio de prestación**. Se fijará un horizonte después de revisar periodicidad y retrasos. Las dosis pueden incluir refuerzos. Para estimar cobertura o necesidad insatisfecha se requiere una población objetivo compatible y una medida de perros únicos con vacunación vigente.

## Diagnóstico inicial · Esterilización canina

La muestra verificada incluye 87 procedimientos en una jornada con especies agregadas. No hay una serie de procedimientos exclusivamente caninos por municipio y periodo verificada. Si se recuperan datos comparables, evaluar el pronóstico de **procedimientos caninos registrados en el siguiente periodo por municipio de prestación**. Para estimar demanda insatisfecha también se requiere información como solicitudes únicas elegibles no atendidas o una población objetivo y meta justificadas.

## Opción territorial si la serie no cumple

INEGI proporciona 217 pares de claves y geometrías y variables de población humana y vivienda. Se evaluarán perfiles territoriales no supervisados con variables de escala y accesibilidad, incluyendo densidad derivada de área municipal y, si se obtiene, dispersión de localidades. Los perfiles describirán condiciones de planeación compartidas. El simulador de vacunación usará supuestos de dosis y jornadas. El de esterilización usará capacidad de cirugías y jornadas. No se asignarán necesidades caninas a partir de población humana. La utilidad de los perfiles y su estabilidad deben comprobarse en la fase de modelado.

## Cobertura inicial y siguiente comprobación

El catálogo y la geometría se cruzaron para 217 de 217 municipios. La muestra de jornadas aporta observaciones con clave municipal para Puebla capital en 2025, de especies agregadas, y un registro canino de 2026 sin clave municipal asignada. Las ausencias en esta muestra se deben tratar como datos faltantes. La cobertura de los servicios a nivel estatal sigue sin estimarse.

El prototipo espacial identificó 554 fronteras compartidas dentro del estado. La matriz de colindancia permite buscar municipios vecinos para coordinar jornadas. Una frontera compartida solo indica continuidad territorial. Para estimar tiempos de traslado harían falta rutas y sedes.

El ajuste exploratorio de K-means seleccionó dos grupos de 108 y 109 municipios. Sus densidades humanas medianas son 52.4 y 237.5 habitantes por km². La Silueta de 0.260 indica separación limitada. El índice Rand ajustado medio de 0.775 indica acuerdo entre particiones. Los perfiles sirven como contexto territorial para ambos servicios y se mostrarán junto a las observaciones disponibles. Queda pendiente evaluar estabilidad por bloques espaciales.

Solicitar a Salud Puebla y al Instituto de Bienestar Animal archivos agregados por municipio de prestación, mes, institución, especie, servicio, unidad, acciones realizadas, metas, indicador de reporte y fecha de corte. Solicitar definiciones, cambios de código y reglas para combinar fuentes sin duplicar campañas. Incluir denominadores disponibles y su metodología. El inventario y la muestra no equivalen a una solicitud ya enviada.

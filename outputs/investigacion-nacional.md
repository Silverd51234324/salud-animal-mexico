# Investigación nacional de datos · 2 de diciembre de 2026

## Cierre de búsqueda por entidad

La matriz final incluye las 32 entidades y ambos servicios (64 combinaciones). El inventario cuantitativo reúne 84 filas de actividad publicada, dos de alcance nacional. Se ubicó al menos un conteo estatal, municipal o de jornada en cada entidad. Se verificaron conteos de esterilización en 32 entidades y de vacunación en 29. Para vacunación en Coahuila, Colima y Durango se conserva el indicador federal de 2019 como evidencia histórica. Se excluyeron del archivo cuantitativo los prospectos y las metas. Se comprobó que los conteos fueran positivos, que cada fila tuviera una fuente y que no hubiera filas idénticas.

Los conteos estatales, municipales y de jornada tienen cobertura institucional y temporal distinta. La futura ficha debe mostrar el alcance y el periodo junto a cada dato. Las filas con estado efectuado_umbral_superado expresan «más de» la cantidad anotada. Los valores redondeados conservan esa precisión. Animales vacunados y dosis se presentan como unidades distintas. El archivo de conteos puede contener cortes superpuestos y valores caninos y felinos desglosados. Evitar sumas o clasificaciones automáticas entre alcances, unidades o periodos distintos.

En Guerrero, el reporte del primer trimestre de 2026 distingue 410 perros y 257 gatos esterilizados. En Zacatecas, el cierre de 2024 distingue 8,471 cirugías caninas y 4,410 felinas. En Colima, la cifra de 1,299 esterilizaciones es una línea base municipal de 2022 publicada en el Periódico Oficial. Para Tepatitlán, el total de vacunación publicado difiere de la suma por especie. Se conservaron solo las dos cifras explícitas por especie para evitar sumar datos inconsistentes.

**Decisión de modelado.** La cobertura de evidencia en las 32 entidades permite construir el explorador nacional. Los registros de actividad todavía tienen demasiada heterogeneidad para validar un pronóstico estatal comparable. Para una primera implementación, mostrar el indicador histórico y los conteos en vistas consultables con fuente, periodo, especie y alcance. Conservar las simulaciones etiquetadas y fuera de cualquier entrenamiento.

| Institución y fuente | Periodo, formato y alcance | Unidad, especie y uso |
|---|---|---|
| [DGE, Caminando a la Excelencia, cierre 2016](https://epidemiologia.salud.gob.mx/gobmx/salud/documentos/bol_camexc/2016/ce_2016_cierre.pdf#page=149) | PDF histórico por entidad. Localizado, pendiente de transcripción. | Indicadores de desempeño. Comprobar metodología de la edición antes de unir años. |
| [DGE, cierres 2018](https://epidemiologia.salud.gob.mx/gobmx/salud/documentos/bol_camexc/2018/ce_2018_cierre.pdf#page=133) y [2019](https://epidemiologia.salud.gob.mx/gobmx/salud/documentos/bol_camexc/2019/BOLETIN%20CIERRE2019.pdf#page=130) | PDF. 32 entidades por cierre. El CSV incluye 64 filas y páginas de origen. | Puntajes de evaluación para los componentes de vacunación y esterilización. Usar para comparación histórica de desempeño. |
| [DGE, boletín de tercer trimestre de 2019](https://epidemiologia.salud.gob.mx/gobmx/salud/documentos/bol_camexc/2019/ce_2019_3ertrim.pdf#page=131) | PDF por entidad, corte parcial. | Indicadores de desempeño. Mantener separado de los cierres anuales. |
| [DGIS, SIS Servicios Otorgados y Programas Sustantivos](https://sinba.salud.gob.mx/cuboSIS/SISprogramasSustantivos) | Cubo preliminar 2000–2024, corte diciembre 2025. | El manual identifica códigos RAV de vacunación y RAM de esterilización. Sigue pendiente una exportación pública verificable que incluya entidad, periodo, unidad y especie. |
| [Secretaría de Salud, ficha del programa de zoonosis](https://www.gob.mx/cms/uploads/attachment/file/738300/PAE_Zoonosis.pdf#page=57) | PDF 2020–2024. Define seguimiento por entidad y jurisdicción. | El indicador de vacunación usa una meta programática como denominador. Útil para interpretar alcance y solicitar numeradores y metas. |
| [Secretaría de Salud, informe de labores](https://sil.gobernacion.gob.mx/Archivos/Documentos/2025/09/asun_4932705_20250924_1758734616.pdf#page=90) | PDF, septiembre 2024 a junio 2025. Total nacional. | Reporta 11.5 millones de dosis en el programa canino y felino. La jornada de reforzamiento de octubre de 2024 reporta 2.9 millones y cae dentro de ese intervalo. Conservar ambos alcances sin sumarlos ni asignarlos a estados. |
| [INEGI, ENBIARE 2021 THOGAR](https://www.inegi.org.mx/rnm/index.php/catalog/730/data-dictionary/F17) | Encuesta con microdatos de hogares. Diccionario verificado. | Separa cantidad de perros y gatos en casa. Indicador indirecto para planeación, condicionado a ponderadores y precisión por entidad. Excluye animales sin hogar y carece de estado individual de vacunación o esterilización. |
| [INEGI, Marco Geoestadístico y catálogo](https://www.inegi.org.mx/servicios/catalogounico/) | API tabular y geográfica. | Claves de entidad y límites para el mapa. Registrar fecha de corte al descargar. |

Condiciones de uso: para Salud y DGE se documentan referencias y valores tabulares con atribución. Licencia específica de redistribución de los documentos originales pendiente de verificar. Para INEGI aplican sus [términos de uso](https://www.inegi.org.mx/inegi/terminos.html). Publicar resultados agregados de encuestas si se incorporan al proyecto.

## Hallazgo metodológico

El [manual de Caminando a la Excelencia](https://epidemiologia.salud.gob.mx/gobmx/salud/documentos/manuales/04_Manual_CAMEXC.pdf#page=188) asigna al componente de vacunación puntos por porcentaje de animales vacunados y por cantidad, oportunidad y calidad del biológico. El componente de esterilización puntúa el logro respecto a una meta y la participación en campañas. Etiquetar los valores históricos como **puntajes de desempeño publicados**. El 100 del boletín no autoriza inferir cien dosis, cien cirugías ni 100% de perros protegidos. Los dos faltantes de la extracción anterior eran Guanajuato y Nuevo León, empatados en el primer lugar de 2018 con Tlaxcala.

## Viabilidad por servicio

### Registros recientes incorporados

Se consolidaron 24 filas de servicios efectuados desde 2020, separadas de los puntajes históricos. Se transcribieron tablas o etiquetas de gráficas y se conservaron las fuentes en cada fila.

- [Ciudad de México, Quinto Informe, tablas 20 y 21](https://data.salud.cdmx.gob.mx/ssdf/portalut/archivo/Actualizaciones/4toTrimestre23/Sub_Serv_MedInsu/SubDir/Quinto%20Informe%20de%20Gobierno%20-%20OLA.pdf#page=56). Totales publicados de 2020 a 2022 y cifras preliminares hasta julio de 2023. Los conteos corresponden a la Secretaría de Salud de la Ciudad de México. El anexo registra un cambio de fuente operativa a partir de 2022.
- [Nuevo León, diagnóstico del programa estatal, pp. 38–39](https://saludnl.gob.mx/drupal/sites/default/files/u266/DX%20PP%20CUIDAR%20TU%20SALUD%20PREVENCION%20Y%20CONTROL%20DE%20ENF%202025%20FINAL.pdf#page=38). Series anuales de 2020 a 2024 para ambos servicios según gráficas con fuente DGIS.
- [Yucatán, SSY](https://www.yucatan.gob.mx/saladeprensa/ver_nota.php?id=10211). Cifras anuales según comunicado de diciembre de 2025. Conservar como cierre reportado por la institución.
- [San Luis Potosí, Servicios de Salud](https://salud.slp.gob.mx/noticias/2026/5/4/estado-ampl%C3%ADa-acciones-de-salud-animal/). Avance publicado el 4 de mayo de 2026. Comparar con otros avances de corte equivalente.
- [Informe federal, p. 90](https://sil.gobernacion.gob.mx/Archivos/Documentos/2025/09/asun_4932705_20250924_1758734616.pdf#page=90). Dos conteos nacionales redondeados con periodos superpuestos. La jornada de octubre cae dentro del intervalo septiembre 2024 a junio 2025.

Las filas agrupan perros y gatos. La cobertura geográfica se refiere al ámbito del informe, y la cobertura institucional puede variar. Los anuncios de metas, los programas bovinos y los registros municipales sin cobertura estatal quedan fuera de esta tabla. La muestra estatal abarca cuatro entidades. Sigue pendiente verificar una serie común para las 32 entidades.

**Vacunación.** Los puntajes sirven para explorar desempeño histórico. El informe reciente aporta actividad nacional agregada, pero se necesita una serie estatal comparable para pronosticar dosis aplicadas. Frecuencia y horizonte se fijarán tras revisar continuidad y cambios de definición.

**Esterilización.** Los puntajes históricos combinan especies. Se requieren conteos efectuados por entidad, periodo y especie para evaluar un pronóstico de procedimientos caninos. Las metas conservan un campo propio.

## Solicitud de datos preparada

Para DGIS o CENAPRECE: solicito en CSV o XLSX los registros agregados disponibles de 2018 al último corte, por entidad federativa de prestación, año, mes, fuente institucional, especie y servicio, para vacunación antirrábica animal y esterilización. Incluir dosis o procedimientos efectuados, metas por separado, indicador de ausencia de reporte, catálogo de códigos y cambios de definición. Si se cuenta con población objetivo, incluir su método, cobertura y periodo. Si existen acumulados y cortes parciales, indicar sus fechas e identificar duplicidades entre instituciones. Se solicita información estadística agregada sin datos personales. Borrador pendiente de envío.

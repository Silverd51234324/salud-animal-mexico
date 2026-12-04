"""Explorador de datos oficiales de vacunación y esterilización animal."""
import os
from html import escape

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import streamlit as st

API = os.getenv("API_URL", "http://127.0.0.1:8000")
SERVICES = {"Vacunación antirrábica": "vacunacion_antirrabica", "Esterilización": "esterilizacion"}
SPECIES = {
    "canina_y_felina": "Perros y gatos",
    "canina": "Perros",
    "felina": "Gatos",
    "sin_desglose": "Sin desglose",
}
STATUS = {
    "efectuado": "Reportado",
    "cero_reportado": "Cero reportado",
    "efectuado_redondeado": "Redondeado",
    "efectuado_umbral_superado": "Más de",
}
UNITS = {"perros_vacunados": "Perros vacunados", "gatos_vacunados": "Gatos vacunados",
         "mascotas_vacunadas": "Mascotas vacunadas", "dosis": "Dosis", "procedimientos": "Procedimientos"}


@st.cache_data(ttl=120, show_spinner="Consultando fuentes…")
def fetch(path, params):
    """Consulta FastAPI. La caché reutiliza respuestas idénticas por 120 segundos."""
    response = requests.get(API + path, params=params, timeout=20)
    response.raise_for_status()
    return response.json()


def api(path, **params):
    """Muestra un error entendible si la consulta a FastAPI falla."""
    try:
        return fetch(path, params)
    except (requests.RequestException, ValueError):
        st.error("La API nacional no respondió. Comprueba que esté en ejecución.")
        st.stop()


def table(rows, key):
    """Muestra las filas filtradas y genera un CSV con las mismas columnas."""
    if not rows:
        st.info("No hay registros de actividad en la muestra para este filtro.")
        return
    frame = pd.DataFrame(rows)
    # Los nombres se adaptan al lector y cada fila conserva la fuente y su unidad.
    visible = frame.reindex(columns=[
        "territorio", "municipio", "periodo", "especie", "valor", "unidad", "estado", "alcance", "fuente", "nota"
    ]).copy()
    visible["especie"] = visible.especie.map(lambda item: SPECIES.get(item, item))
    visible["unidad"] = visible.unidad.map(lambda item: UNITS.get(item, item))
    visible["estado"] = visible.estado.map(lambda item: STATUS.get(item, item))
    visible["alcance"] = visible.alcance.str.replace("_", " ", regex=False)
    visible.columns = ["Entidad", "Municipio", "Periodo publicado", "Especie", "Cantidad", "Unidad", "Precisión", "Alcance", "Fuente", "Nota"]
    st.dataframe(visible, hide_index=True, column_config={
        "Fuente": st.column_config.LinkColumn("Fuente", display_text="Abrir fuente"),
        "Cantidad": st.column_config.NumberColumn(format="localized"),
    })
    st.download_button("Descargar registros CSV", visible.to_csv(index=False).encode("utf-8-sig"),
                       "registros-filtrados.csv", "text/csv", key=key)


def graph(fig, height):
    """Ajusta la altura y los márgenes de las gráficas de comparación."""
    fig.update_layout(
        height=height, margin=dict(l=10, r=15, t=15, b=18),
        showlegend=False,
    )
    st.plotly_chart(fig, theme="streamlit", config={"displayModeBar": False})


st.set_page_config(page_title="Salud Animal México", layout="wide")
# El CSS define la apariencia. El cálculo de los indicadores se hace en Python.
st.markdown("""
<style>
.stApp, [data-testid="stHeader"] {background:#111e30;color:#f8f2e7;}
[data-testid="stSidebar"] {background:#192a40;border-right:1px solid #34465c;}
[data-testid="stAppViewContainer"] .block-container {max-width:1560px;padding-top:2.8rem;}
[data-testid="stWidgetLabel"] p, [data-testid="stRadio"] label p,
[data-testid="stCaptionContainer"] p, .stApp h2 {color:#e4edf7;}
[data-testid="stVerticalBlockBorderWrapper"], [data-testid="stLayoutWrapper"] {min-width:0;}
[class*="st-key-report_"] {
    background:#faf6ee;color:#132237;border:1px solid #e5d8c5;border-radius:16px;padding:1rem;
}
.report-card h3 {font-family:Georgia,serif;color:#132237;font-size:1.36rem;margin:0;padding:0;}
.report-card p {color:#43536a;margin:.2rem 0 0;font-size:.87rem;}
.hero {background:linear-gradient(110deg,#203650,#17263a);padding:1.25rem 1.6rem;
    border:1px solid #3b4d63;border-radius:18px;}
.hero h1 {font-family:Georgia,serif;color:#fff6e6;font-size:clamp(1.8rem,3.4vw,3rem);padding:0;}
.hero p {color:#d2dfed;margin:.6rem 0 0;}
.stat {background:#faf6ee;color:#17283e;border-top:4px solid #af8650;border-radius:14px;
    padding:.85rem 1rem;min-height:110px;}
.stat span {display:block;font-weight:600;font-size:.89rem;}
.stat strong {font:700 2rem Georgia,serif;display:block;margin-top:.2rem;}
.sidebar-brand {font:700 1.55rem Georgia,serif;color:#f2d9ac;margin-bottom:1.2rem;}
</style>
""", unsafe_allow_html=True)
st.sidebar.markdown('<div class="sidebar-brand">Salud Animal México</div>', unsafe_allow_html=True)
view = st.sidebar.radio("Vista", ["Dashboard", "Comparar entidades", "Metodología y fuentes"])
st.markdown("""
<div class="hero"><h1>Esterilización y vacunación en México</h1>
<p>Registros públicos sobre campañas de perros y gatos</p></div>
""", unsafe_allow_html=True)

if view == "Metodología y fuentes":
    # Esta vista reúne las métricas históricas y las fuentes de alcance nacional.
    st.header(view)
    st.markdown(
        "El año corresponde al periodo de referencia de la fuente. Los acumulados multianuales "
        "y los registros sin año inequívoco aparecen en **Todos los años**. Cada fila conserva "
        "su unidad, alcance y fuente. La disponibilidad del tablero cuenta filas publicadas. "
        "Para estimar cobertura sanitaria se necesitaría un denominador compatible."
    )
    st.markdown("Los perfiles K-means describen el desempeño histórico del programa federal en 2018 y 2019.")
    metrics = api("/perfiles")
    if metrics["silueta_2019"] is not None:
        st.metric("Silueta · evaluación 2019", f'{metrics["silueta_2019"]:.3f}')
    st.dataframe(pd.DataFrame(metrics["variantes"]), hide_index=True)
    st.markdown("[Marco Geoestadístico de INEGI](https://www.inegi.org.mx/servicios/catalogounico/) · [Boletín federal de 2019](https://epidemiologia.salud.gob.mx/gobmx/salud/documentos/bol_camexc/2019/BOLETIN%20CIERRE2019.pdf#page=130)")
    st.subheader("Registros de alcance nacional")
    table(api("/registros-nacionales"), "nacional")
    st.stop()

BLUE, GOLD = "#315f90", "#a4773b"


def title(label, subtitle):
    """Dibuja el encabezado de una tarjeta del dashboard."""
    st.markdown(f'<div class="report-card"><h3>{label}</h3><p>{subtitle}</p></div>',
                unsafe_allow_html=True)


def overview_chart(fig, height=300):
    """Aplica la paleta clara de las tarjetas a Plotly."""
    fig.update_layout(
        template="plotly_white", height=height, paper_bgcolor="#faf6ee", plot_bgcolor="#faf6ee",
        font_color="#203750", margin=dict(l=10, r=10, t=12, b=12),
    )
    st.plotly_chart(fig, theme=None, config={"displayModeBar": False})


# La API entrega un conjunto por servicio. Streamlit usa ambos para las tarjetas.
data = {label: api("/observaciones", servicio=code) for label, code in SERVICES.items()}
catalog = api("/entidades", servicio=next(iter(SERVICES.values())))
names = {item["cve_ent"]: item["entidad"] for item in catalog}
all_rows = [row for records in data.values() for row in records]
years = sorted({row["anio_referencia"] for row in all_rows if row["anio_referencia"]}, reverse=True)
filters = st.columns(3)
year = filters[0].selectbox("Año de referencia", ["Todos los años", *years])
species = filters[1].selectbox("Especie reportada", ["Todas", *SPECIES], format_func=lambda value: SPECIES.get(value, value))
service = filters[2].selectbox("Servicio para el mapa y el detalle", list(SERVICES))


def species_matches(row):
    # Un registro mixto queda en su propia categoría, sin repartirlo entre especies.
    return species == "Todas" or row["especie"] == species


# Las tarjetas y gráficas comparten el mismo filtro de año y especie.
filtered = {
    label: [row for row in records if species_matches(row)
            and (year == "Todos los años" or row["anio_referencia"] == year)]
    for label, records in data.items()
}
rows = filtered[service]
# Se parte del catálogo completo para incluir entidades con cero registros del filtro.
frame = pd.DataFrame([{
    "clave": key, "Entidad": label,
    "Registros": sum(row["cve_ent"] == key for row in rows),
} for key, label in names.items()])
# Estos totales cuentan filas publicadas y claves únicas, con independencia de la unidad de cada fila.
stats = [
    ("Registros de esterilización", len(filtered["Esterilización"])),
    ("Registros de vacunación", len(filtered["Vacunación antirrábica"])),
    ("Entidades con registros del servicio", int(frame.Registros.gt(0).sum())),
    ("Municipios con registros del servicio", len({row["cvegeo"] for row in rows if row.get("cvegeo")})),
]
for column, (label, value) in zip(st.columns(4), stats):
    column.markdown(f'<div class="stat"><span>{label}</span><strong>{value:,}</strong></div>',
                    unsafe_allow_html=True)
st.caption("Los conteos representan registros publicados. La especie se filtra tal como aparece en la fuente, incluidos los registros mixtos.")

if view == "Comparar entidades":
    keys = st.multiselect("Entidades", list(names), default=["21", "19"], format_func=names.get, max_selections=12)
    if keys:
        subset = frame.loc[frame.clave.isin(keys)].sort_values("Registros")
        graph(px.bar(subset, x="Registros", y="Entidad", orientation="h", text="Registros",
                     color_discrete_sequence=[BLUE]).update_xaxes(dtick=1), max(250, len(keys) * 42))
        table([row for row in rows if row["cve_ent"] in keys], "comparacion")
    else:
        st.info("Selecciona entidades para comparar.")
    st.stop()

key = st.selectbox("Entidad para destacar y consultar", list(names), index=list(names).index("21"), format_func=names.get)
selected = [row for row in rows if row["cve_ent"] == key]
map_column, trend_column, species_column = st.columns([1.3, 1.15, .9])
with map_column.container(key="report_map"):
    # Cada capa del mapa representa ausencia de registros, cantidad registrada o selección.
    # La clave de INEGI relaciona cada polígono con su fila en el catálogo.
    title("Registros por entidad", "Gris · sin registro. Dorado · entidad seleccionada.")
    geography = api("/mapa")
    fig = go.Figure()
    for subset, scale, limits, border in [
        (frame[frame.Registros.eq(0) & frame.clave.ne(key)], [[0, "#d1d7dd"], [1, "#d1d7dd"]], (0, 1), "#faf6ee"),
        (frame[frame.Registros.gt(0) & frame.clave.ne(key)], [[0, "#a7c8e5"], [1, "#234e7d"]], (0, max(1, frame.Registros.max())), "#faf6ee"),
        (frame[frame.clave.eq(key)], [[0, "#e4c48e"], [1, "#e4c48e"]], (0, max(1, frame.Registros.max())), "#795223"),
    ]:
        fig.add_trace(go.Choropleth(
            geojson=geography, featureidkey="properties.cvegeo", locations=subset.clave,
            text=subset.Entidad, z=subset.Registros, colorscale=scale, zmin=limits[0], zmax=limits[1],
            showscale=False, marker_line_color=border, marker_line_width=1.2,
            hovertemplate="%{text}<br>%{z} registros<extra></extra>",
        ))
    fig.update_geos(fitbounds="locations", visible=False, bgcolor="rgba(0,0,0,0)", projection_type="mercator")
    overview_chart(fig)

with trend_column.container(key="report_trend"):
    # Agrupa filas por año de referencia y servicio para mostrar disponibilidad histórica.
    title("Registros por año", "Ambos servicios · años con registros en el filtro")
    trend = pd.DataFrame([
        {"Año": str(row["anio_referencia"]), "Servicio": label}
        for label, records in filtered.items() for row in records if row["anio_referencia"]
    ], columns=["Año", "Servicio"])
    if trend.empty:
        st.info("No hay registros con año identificable en este filtro.")
    else:
        counts = trend.groupby(["Año", "Servicio"], as_index=False).size()
        fig = px.bar(counts, x="Año", y="size", color="Servicio", barmode="group",
                     labels={"size": "Registros"}, color_discrete_map=dict(zip(SERVICES, [BLUE, GOLD])))
        fig.update_layout(legend=dict(orientation="h", title_text="", y=1.15))
        overview_chart(fig)

with species_column.container(key="report_species"):
    # La dona usa la cantidad de registros como base de cada proporción.
    title("Especie reportada", "Distribución de registros del servicio seleccionado")
    species_counts = pd.Series([SPECIES.get(row["especie"], row["especie"]) for row in rows],
                               dtype=str).value_counts().rename_axis("Especie").reset_index(name="Registros")
    if species_counts.empty:
        st.info("No hay registros en este filtro.")
    else:
        fig = px.pie(species_counts, names="Especie", values="Registros", hole=.65,
                     color_discrete_sequence=[BLUE, GOLD, "#85aaca", "#69798f"])
        fig.update_layout(legend=dict(orientation="h"))
        fig.add_annotation(text=str(len(rows)), x=.5, y=.5, showarrow=False, font_size=21)
        overview_chart(fig)

ranking_column, summary_column = st.columns([1, 1])
with ranking_column.container(key="report_ranking"):
    title("Entidades con más registros", "Servicio y periodo seleccionados")
    ranking = frame.loc[frame.Registros.gt(0), ["Entidad", "Registros"]].sort_values(
        ["Registros", "Entidad"], ascending=[False, True]).head(8)
    if ranking.empty:
        st.info("No se localizaron registros para este filtro.")
    else:
        st.dataframe(ranking, hide_index=True)
with summary_column.container(key="report_summary"):
    title(escape(names[key]), "Resumen de la entidad seleccionada")
    municipal = {row["cvegeo"] for row in selected if row.get("cvegeo")}
    periods = sorted({row["anio_referencia"] for row in selected if row["anio_referencia"]})
    st.markdown(
        f"<p style='color:#203750;margin:0'><b>{len(selected)}</b> registros · "
        f"<b>{len(municipal)}</b> municipios identificados<br>"
        f"Años visibles: {', '.join(map(str, periods)) or 'sin año identificado en el filtro'}</p>",
        unsafe_allow_html=True,
    )

st.subheader("Registros y fuentes")
# El filtro municipal delimita la tabla y su descarga dentro de la entidad elegida.
localities = sorted({row["municipio"] for row in selected if row.get("municipio")})
if localities:
    municipality = st.selectbox("Municipio en los registros del filtro", ["Todos", *localities])
    if municipality != "Todos":
        selected = [row for row in selected if row.get("municipio") == municipality]
table(selected, "entidad")


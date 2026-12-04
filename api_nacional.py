"""FastAPI para datos oficiales y escenarios a escala estatal."""
import json
import os
import re
from contextlib import asynccontextmanager
from pathlib import Path as FilePath
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException, Path, Query, Request
from pydantic import BaseModel, Field
from sqlalchemy import JSON, String, create_engine, select, text
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from scripts.modelo_nacional import FEATURES

ROOT = FilePath(__file__).resolve().parent
Service = Literal["vacunacion_antirrabica", "esterilizacion"]


class Escenario(BaseModel):
    # Pydantic valida los supuestos antes de calcular la capacidad de campaña.
    servicio: Service
    jornadas: int = Field(ge=0, le=365)
    capacidad_por_jornada: int = Field(ge=0, le=100000)
    insumos_disponibles: int = Field(ge=0, le=10000000)
    meta: int = Field(ge=0, le=10000000)


class BaseNacional(DeclarativeBase):
    pass


class Entidad(BaseNacional):
    # La clave INEGI de dos caracteres une el mapa, el catálogo y los registros.
    # SQLAlchemy conserva los indicadores y observaciones como JSON por entidad.
    __tablename__ = "entidades_nacionales"
    clave: Mapped[str] = mapped_column(String(2), primary_key=True)
    datos: Mapped[dict] = mapped_column(JSON)


def anio_del_registro(periodo: str) -> int | None:
    """Extrae un año inequívoco de la descripción original del periodo."""
    years = set(re.findall(r"\b20[0-9]{2}\b", periodo))
    if len(years) == 1 and not periodo.startswith("acumulado desde"):
        return int(next(iter(years)))
    return None


def filtrar_registros(rows, servicio: Service, anio: int | None):
    """Aplica el mismo criterio de servicio y año en catálogo y detalle."""
    return [
        row for row in rows
        if row["servicio"] == servicio and (anio is None or row["anio_referencia"] == anio)
    ]


def cargar_observaciones(output):
    """Combina el inventario general con los registros del almacén municipal."""
    # Leemos las claves como texto para conservar sus ceros iniciales.
    base = pd.read_csv(
        output / "investigacion-final-conteos.csv", dtype={"cve_ent": str}, keep_default_na=False
    ).to_dict("records")

    def identity(row):
        return (row["cve_ent"], row["servicio"], row["fuente"].rstrip("/"), int(row["valor"]))

    municipal = []
    for path in sorted((output / "almacen-municipal").glob("*/registros.csv")):
        rows = pd.read_csv(path, dtype={"cve_ent": str, "cvegeo": str}, keep_default_na=False)
        if not rows.cve_ent.eq(path.parent.name).all() or not rows.cvegeo.str.fullmatch(
            path.parent.name + r"[0-9]{3}"
        ).all():
            raise ValueError(f"Claves municipales incompatibles con {path.parent.name}")
        municipal.extend(rows.to_dict("records"))
    municipal_sources = {identity(row) for row in municipal}
    # Si ambos archivos identifican la misma observación, prevalece la fila municipal.
    all_rows = [row for row in base if identity(row) not in municipal_sources] + municipal
    return [{
        **row, "anio_referencia": anio_del_registro(row["periodo"]),
    } for row in all_rows]


@asynccontextmanager
async def lifespan(app):
    """Prepara el catálogo, el mapa y la conexión al iniciar FastAPI."""
    output = ROOT / "outputs"
    historical = pd.read_csv(output / "piloto-indicadores-nacionales.csv", dtype={"cve_ent": str})
    observations = cargar_observaciones(output)
    model = joblib.load(ROOT / "work/perfiles-nacionales.joblib")
    # El modelo ya entrenado asigna perfiles a los indicadores históricos.
    historical["perfil"] = model.predict(historical[FEATURES]) + 1
    app.state.geometry = json.loads((ROOT / "work/inegi-entidades.geojson").read_bytes())
    app.state.metrics = json.loads((output / "evaluacion-perfiles-nacionales.json").read_bytes())
    app.state.national = [row for row in observations if not row["cve_ent"]]
    app.state.years = {
        service: sorted({
            row["anio_referencia"] for row in observations
            if row["cve_ent"] and row["servicio"] == service and row["anio_referencia"] is not None
        }, reverse=True)
        for service in ("vacunacion_antirrabica", "esterilizacion")
    }
    keys = {feature["properties"]["cvegeo"] for feature in app.state.geometry["features"]}
    # Una clave ausente rompería el vínculo entre el mapa y los datos de la entidad.
    if keys != set(historical.cve_ent) or len(keys) != 32:
        raise ValueError("Las claves del Marco Geoestadístico no coinciden con los datos")
    engine = create_engine(
        # DATABASE_URL selecciona PostgreSQL en EC2. El valor local usa SQLite.
        os.environ.get("DATABASE_URL", "sqlite:///" + (ROOT / "work/panel-nacional.db").as_posix()),
        pool_pre_ping=True,
    )
    try:
        BaseNacional.metadata.create_all(engine)
        with Session(engine) as session, session.begin():
            # Se actualiza una entidad por clave en una sola transacción.
            for key, group in historical.groupby("cve_ent"):
                history = group.sort_values("anio").to_dict("records")
                session.merge(Entidad(clave=key, datos={
                    "cve_ent": key,
                    "entidad": history[-1]["entidad"],
                    "indicadores": history,
                    "observaciones": [
                        {"territorio": history[-1]["entidad"], **row}
                        for row in observations if row["cve_ent"] == key
                    ],
                }))
        app.state.engine = engine
        yield
    finally:
        engine.dispose()


app = FastAPI(title="Salud Animal México", lifespan=lifespan)


@app.get("/salud")
def salud(request: Request):
    """Comprueba la disponibilidad de la API y su conexión a la base."""
    with Session(request.app.state.engine) as session:
        session.execute(text("SELECT 1"))
    return {"estado": "operativo", "motor": request.app.state.engine.dialect.name}


@app.get("/entidades")
def entidades(request: Request, servicio: Service, anio: int | None = Query(None, ge=2000, le=2100)):
    """Devuelve el catálogo y la cantidad de registros en cada entidad."""
    with Session(request.app.state.engine) as session:
        return [
            {
                "cve_ent": row.clave, "entidad": row.datos["entidad"],
                "indicadores": row.datos["indicadores"],
                "registros": len(filtrar_registros(row.datos["observaciones"], servicio, anio)),
            }
            for row in session.scalars(select(Entidad).order_by(Entidad.clave))
        ]


@app.get("/indicadores/{clave}")
def detalle(
    request: Request, servicio: Service, clave: str = Path(pattern=r"^[0-9]{2}$"),
    anio: int | None = Query(None, ge=2000, le=2100),
):
    """Consulta una entidad válida y filtra sus observaciones publicadas."""
    with Session(request.app.state.engine) as session:
        row = session.get(Entidad, clave)
        if row is None:
            raise HTTPException(404, "Entidad fuera del catálogo")
        return {**row.datos, "observaciones": filtrar_registros(row.datos["observaciones"], servicio, anio)}


@app.get("/anios")
def anios(request: Request, servicio: Service):
    """Lista los años identificados en los registros de un servicio."""
    return request.app.state.years[servicio]


@app.get("/observaciones")
def observaciones(request: Request, servicio: Service):
    """Devuelve registros estatales y municipales para construir el tablero."""
    with Session(request.app.state.engine) as session:
        return [
            observation
            for row in session.scalars(select(Entidad).order_by(Entidad.clave))
            for observation in filtrar_registros(row.datos["observaciones"], servicio, None)
        ]


@app.get("/mapa")
def mapa(request: Request):
    """Entrega los límites estatales simplificados en formato GeoJSON."""
    return request.app.state.geometry


@app.get("/perfiles")
def perfiles(request: Request):
    """Expone las métricas del entrenamiento y de la evaluación histórica."""
    return request.app.state.metrics


@app.get("/registros-nacionales")
def registros_nacionales(request: Request):
    """Devuelve registros sin clave de entidad para su consulta por separado."""
    return request.app.state.national


@app.post("/escenarios")
def calcular(inputs: Escenario):
    """Estima capacidad bajo los supuestos proporcionados por el usuario."""
    # Los servicios posibles quedan limitados por las jornadas y los insumos.
    capacidad = inputs.jornadas * inputs.capacidad_por_jornada
    posible = min(capacidad, inputs.insumos_disponibles)
    return {
        "tipo": "escenario calculado",
        "supuestos": inputs.model_dump(),
        "capacidad": capacidad,
        "servicios_posibles": posible,
        "faltante_respecto_a_meta": max(inputs.meta - posible, 0),
    }

"""Reduce la geometría para el navegador y conserva el original de INEGI."""
import json
from pathlib import Path

from shapely.geometry import mapping, shape

WORK = Path(__file__).resolve().parents[1] / "work"


def main():
    raw = json.loads((WORK / "inegi-entidades-original.geojson").read_bytes())
    features = []
    for source in raw["features"]:
        # Se reducen los vértices para que el navegador descargue un mapa más ligero.
        # La simplificación preserva la topología de cada geometría.
        geometry = shape(source["geometry"]).simplify(0.008, preserve_topology=True)
        if geometry.is_empty:
            raise ValueError("Geometría vacía tras simplificar")
        features.append({
            "type": "Feature",
            "properties": {"cvegeo": source["properties"]["cvegeo"]},
            "geometry": mapping(geometry),
        })
    if len({feature["properties"]["cvegeo"] for feature in features}) != 32:
        raise ValueError("Se esperaban las 32 entidades oficiales")
    (WORK / "inegi-entidades.geojson").write_text(
        json.dumps({"type": "FeatureCollection", "features": features}, separators=(",", ":")),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()

"""Build municipal context and compute spatial adjacency from official geometries."""
import json
from pathlib import Path

import pandas as pd
from pyproj import Transformer
from shapely import make_valid
from shapely.geometry import shape
from shapely.ops import transform

ROOT = Path(__file__).resolve().parents[1]


def main():
    raw = json.loads((ROOT / "work/inegi-geometria.json").read_bytes())
    catalog = pd.read_csv(ROOT / "outputs/municipios-puebla.csv", dtype={"cvegeo": str})
    projection = Transformer.from_crs(4326, 32614, always_xy=True)
    geometry = {
        feature["properties"]["cvegeo"]: make_valid(
            transform(projection.transform, shape(feature["geometry"]))
        )
        for feature in raw["features"]
    }
    if len(geometry) != len(raw["features"]) or set(catalog.cvegeo) != geometry.keys():
        raise ValueError("Municipal keys and geometries do not match")
    areas = {key: value.area / 1e6 for key, value in geometry.items()}
    if any(area <= 0 for area in areas.values()):
        raise ValueError("Municipal area must be positive")

    neighbors = {key: [] for key in geometry}
    items = sorted(geometry.items())
    for index, (key, polygon) in enumerate(items):
        for other_key, other in items[index + 1:]:
            if polygon.boundary.intersection(other.boundary).length > 1:
                neighbors[key].append(other_key)
                neighbors[other_key].append(key)

    catalog["area_km2_aprox"] = catalog.cvegeo.map(areas)
    catalog["habitantes_por_km2"] = (
        catalog.habitantes_censo_2020 / catalog.area_km2_aprox
    )
    catalog["vecinos_en_puebla"] = catalog.cvegeo.map(lambda key: len(neighbors[key]))
    catalog.to_csv(ROOT / "outputs/contexto-territorial.csv", index=False, encoding="utf-8-sig")
    links = [
        (key, other) for key, keys in neighbors.items() for other in keys if key < other
    ]
    pd.DataFrame(links, columns=["cvegeo", "cvegeo_vecino"]).to_csv(
        ROOT / "outputs/colindancias.csv", index=False, encoding="utf-8-sig"
    )
    print(f"{len(catalog)} municipalities, {len(links)} shared borders")
    print(catalog[["area_km2_aprox", "habitantes_por_km2", "vecinos_en_puebla"]].describe())


if __name__ == "__main__":
    main()

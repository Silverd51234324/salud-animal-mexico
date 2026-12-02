import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work"
OUTPUTS = ROOT / "outputs"


def write_csv(name, columns, rows):
    with (OUTPUTS / name).open("w", encoding="utf-8-sig", newline="") as target:
        writer = csv.writer(target)
        writer.writerow(columns)
        writer.writerows(rows)


def main():
    catalog = json.loads((WORK / "inegi-municipios.json").read_bytes())
    geo = json.loads((WORK / "inegi-geometria.json").read_bytes())
    municipalities = {row["cvegeo"]: row for row in catalog["datos"]}
    shapes = {row["properties"]["cvegeo"] for row in geo["features"]}
    expected = {f"21{number:03}" for number in range(1, 218)}
    if len(catalog["datos"]) != 217 or len(geo["features"]) != 217:
        raise ValueError("Unexpected municipality or geometry count")
    if municipalities.keys() != shapes or shapes != expected:
        raise ValueError("Municipality keys differ from the expected Puebla catalog")
    write_csv(
        "municipios-puebla.csv",
        ("cvegeo", "municipio", "habitantes_censo_2020", "viviendas_habitadas_censo_2020"),
        (
            (key, row["nomgeo"], int(row["pob_total"]), int(row["total_viviendas_habitadas"]))
            for key, row in sorted(municipalities.items())
        ),
    )
    print("217 claves oficiales verificadas contra 217 geometrias")


if __name__ == "__main__":
    main()

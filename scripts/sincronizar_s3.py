"""Publica o recupera los archivos de una versión del almacén nacional."""
import argparse
import re
from pathlib import Path

import boto3

ROOT = Path(__file__).resolve().parents[1]


def archivos():
    """Relaciona archivos del proyecto con sus ubicaciones dentro de una versión S3."""
    for folder in sorted((ROOT / "outputs/almacen-municipal").glob("[0-9][0-9]")):
        for filename in ("registros.csv", "cobertura.csv", "cifras-agrupadas.csv", "revision.md"):
            path = folder / filename
            if path.is_file():
                yield path, f"procesados/municipal/{folder.name}/{filename}"
    for local, key in (
        ("outputs/investigacion-final-conteos.csv", "procesados/investigacion-final-conteos.csv"),
        ("outputs/piloto-indicadores-nacionales.csv", "procesados/piloto-indicadores-nacionales.csv"),
        ("outputs/evaluacion-perfiles-nacionales.json", "artefactos/evaluacion-perfiles-nacionales.json"),
        ("work/perfiles-nacionales.joblib", "artefactos/perfiles-nacionales.joblib"),
        ("work/inegi-entidades.geojson", "procesados/inegi-entidades.geojson"),
        ("work/inegi-entidades-original.geojson", "crudos/inegi-entidades-original.geojson"),
    ):
        yield ROOT / local, key


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("accion", choices=("subir", "descargar"))
    parser.add_argument("bucket")
    parser.add_argument("version", help="SHA completo del commit que identifica el conjunto")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-f0-9]{40}", args.version):
        parser.error("La versión debe ser un SHA de Git de 40 caracteres.")

    files = list(archivos())
    if args.accion == "subir":
        # Valida los archivos requeridos antes de iniciar la publicación.
        missing = [str(path.relative_to(ROOT)) for path, _ in files if not path.is_file()]
        if missing:
            parser.error("Archivos pendientes: " + ", ".join(missing))

    # Boto3 obtiene credenciales del entorno local o del rol IAM de EC2.
    s3 = boto3.client("s3")
    for path, key in files:
        object_key = f"versiones/{args.version}/{key}"
        if args.accion == "subir":
            s3.upload_file(str(path), args.bucket, object_key)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            # Solo sustituye el archivo local cuando termina la descarga del objeto.
            tmp = path.with_name(path.name + ".s3-tmp")
            try:
                s3.download_file(args.bucket, object_key, str(tmp))
                tmp.replace(path)
            finally:
                tmp.unlink(missing_ok=True)
        print(object_key)


if __name__ == "__main__":
    main()

"""Entrena perfiles exploratorios de desempeño estatal con los cierres oficiales."""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, davies_bouldin_score, silhouette_score
from sklearn.model_selection import ShuffleSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parents[1]
FEATURES = ["indicador_vacunacion_reportado", "indicador_esterilizacion_reportado"]


def pipeline(k):
    # La estandarización da a los dos indicadores una escala comparable.
    # K-means agrupa las entidades según la distancia a los centros aprendidos.
    return make_pipeline(StandardScaler(), KMeans(n_clusters=k, n_init=20, random_state=42))


def main():
    data = pd.read_csv(ROOT / "outputs/piloto-indicadores-nacionales.csv", dtype={"cve_ent": str})
    years = {
        year: data.loc[data.anio.eq(year)].set_index("cve_ent").sort_index()
        for year in (2018, 2019)
    }
    train, test = (years[year][FEATURES] for year in (2018, 2019))
    # Se reservan los datos de 2019 para evaluar la estabilidad en otro cierre.
    if not train.index.is_unique or len(train) != 32 or not train.index.equals(test.index):
        raise ValueError("Se requieren las mismas 32 claves únicas en los dos cierres")
    if not np.isfinite(train).all().all() or not np.isfinite(test).all().all():
        raise ValueError("Los puntajes deben ser valores finitos")
    candidates = []
    with threadpool_limits(limits=1):
        for k in (2, 3, 4):
            scores = []
            partitions = []
            for fit_idx, eval_idx in ShuffleSplit(n_splits=24, test_size=0.40, random_state=42).split(train):
                # Cada variante ajusta la escala y los centros con su subconjunto de 2018.
                # La Silueta mide separación entre grupos en las entidades reservadas.
                variant = pipeline(k).fit(train.iloc[fit_idx])
                labels = variant.predict(train.iloc[eval_idx])
                if len(set(labels)) == k:
                    scores.append(silhouette_score(variant[:-1].transform(train.iloc[eval_idx]), labels))
                    partitions.append(variant.predict(train))
            stability = [
                # ARI compara agrupaciones aunque cambie el número asignado a cada grupo.
                adjusted_rand_score(left, right)
                for i, left in enumerate(partitions)
                for right in partitions[i + 1:]
            ]
            candidates.append({
                "grupos": k, "particiones_validas": len(scores),
                "silueta_media_2018": float(np.mean(scores)) if scores else None,
                "ari_estabilidad_2018": float(np.mean(stability)) if stability else None,
            })
        eligible = [row for row in candidates if row["particiones_validas"] >= 12]
        # Se elige por Silueta media y se vuelve a ajustar con todo el cierre de 2018.
        chosen = max(eligible, key=lambda row: row["silueta_media_2018"])
        model = pipeline(chosen["grupos"]).fit(train)
        labels_2019 = model.predict(test)
        projected = model[:-1].transform(test)
    separated = 1 < len(set(labels_2019)) < len(test)
    # Silueta y Davies-Bouldin requieren al menos dos grupos representados.
    # Las métricas evalúan perfiles históricos de desempeño del programa.
    metrics = {
        "entrenamiento": 2018, "evaluacion_temporal": 2019,
        "variables": FEATURES, "referencia_grupos": 2,
        "variantes": candidates, "seleccion": chosen,
        "silueta_2019": float(silhouette_score(projected, labels_2019)) if separated else None,
        "davies_bouldin_2019": float(davies_bouldin_score(projected, labels_2019)) if separated else None,
        "ari_perfiles_2018_2019": float(adjusted_rand_score(model.predict(train), labels_2019)),
    }
    (ROOT / "work").mkdir(exist_ok=True)
    joblib.dump(model, ROOT / "work/perfiles-nacionales.joblib")
    # La API usa el modelo serializado. El JSON conserva las métricas para la defensa.
    (ROOT / "outputs/evaluacion-perfiles-nacionales.json").write_text(
        json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(metrics, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

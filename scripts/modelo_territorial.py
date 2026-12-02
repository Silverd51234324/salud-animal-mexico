"""Evaluate territorial profiles on held-out municipalities and fit the final model."""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, davies_bouldin_score, silhouette_score
from sklearn.model_selection import RepeatedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parents[1]
FEATURES = ["habitantes_censo_2020", "habitantes_por_km2", "vecinos_en_puebla"]


def pipeline(k):
    return make_pipeline(
        FunctionTransformer(np.log1p, feature_names_out="one-to-one"),
        StandardScaler(),
        KMeans(n_clusters=k, n_init=20, random_state=42),
    )


def main():
    output = ROOT / "outputs"
    data = pd.read_csv(output / "contexto-territorial.csv", dtype={"cvegeo": str})
    values = data[FEATURES]
    splits = list(RepeatedKFold(n_splits=5, n_repeats=4, random_state=42).split(values))
    results = []
    with threadpool_limits(limits=1):
        for k in range(2, 7):
            scores, dispersions, partitions, fold_minima = [], [], [], []
            for train, test in splits:
                model = pipeline(k).fit(values.iloc[train])
                holdout = values.iloc[test]
                labels = model.predict(holdout)
                if np.unique(labels).size < k:
                    continue
                projected = model[:-1].transform(holdout)
                scores.append(silhouette_score(projected, labels))
                dispersions.append(davies_bouldin_score(projected, labels))
                partitions.append(model.predict(values))
                fold_minima.append(int(np.bincount(labels, minlength=k).min()))
            stability = [
                adjusted_rand_score(left, right)
                for index, left in enumerate(partitions)
                for right in partitions[index + 1:]
            ]
            results.append({
                "k": k,
                "folds_validos": len(scores),
                "silueta_media": float(np.mean(scores)) if scores else None,
                "davies_bouldin_medio": float(np.mean(dispersions)) if scores else None,
                "ari_medio": float(np.mean(stability)) if stability else None,
                "grupo_minimo_en_validacion": min(fold_minima, default=0),
            })
        eligible = [
            row for row in results if row["folds_validos"] == len(splits)
            and row["grupo_minimo_en_validacion"] >= 2
        ]
        chosen = max(eligible, key=lambda row: (row["silueta_media"], row["ari_medio"]))
        model = pipeline(chosen["k"]).fit(values)
    data["perfil_territorial"] = model.predict(values) + 1
    data[["cvegeo", "municipio", "perfil_territorial"]].to_csv(
        output / "perfiles-territoriales.csv", index=False, encoding="utf-8-sig"
    )
    summary = data.groupby("perfil_territorial")[FEATURES].median()
    summary.insert(0, "municipios", data.groupby("perfil_territorial").size())
    summary.to_csv(output / "resumen-perfiles.csv", encoding="utf-8-sig")
    (output / "evaluacion-perfiles.json").write_text(
        json.dumps({"variables": FEATURES, "referencia": 2, "seleccion": chosen, "variantes": results}, indent=2),
        encoding="utf-8",
    )
    joblib.dump(model, ROOT / "work/perfiles.joblib")
    print(json.dumps(chosen))
    print(summary.to_string())


if __name__ == "__main__":
    main()

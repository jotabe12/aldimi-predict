"""Demo corta: inferencia con los modelos ONNX publicados, la misma ruta que usa el backend Rust.

Toma casos del conjunto de test (uno por clase), los pasa por ``aldimi_models.predict``
(onnxruntime sobre ``codigo/ia_models/artifacts/*.onnx``) y muestra la predicción junto
a la etiqueta real. Usa los modelos de esta rama, es decir, la versión del 8/7/2026.

Uso (desde la raíz del repo, después de ``git lfs pull``):
    python evidencia/demo_onnx.py
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "codigo" / "ia_models"))

from aldimi_models.models import MODEL_SPECS  # noqa: E402
from aldimi_models.predict import predict  # noqa: E402
from aldimi_models.train import split_features  # noqa: E402

MODELOS = ["prioridad_atencion", "stock_critico_7d"]


def _limpiar(valor: object) -> object:
    if isinstance(valor, float) and math.isnan(valor):
        return None
    return valor.item() if hasattr(valor, "item") else valor


def casos_de_test(nombre: str) -> tuple[list[dict], list[str]]:
    spec = MODEL_SPECS[nombre]
    fs = spec.build_features()
    _, X_test, _, y_test, *_ = split_features(spec, fs)
    etiquetas = fs.class_labels
    filas = [y_test[y_test == clase].index[0] for clase in sorted(y_test.unique())]
    registros = [{k: _limpiar(v) for k, v in X_test.loc[i].items()} for i in filas]
    reales = [etiquetas[int(y_test.loc[i])] for i in filas]
    return registros, reales


def main() -> None:
    for nombre in MODELOS:
        registros, reales = casos_de_test(nombre)
        predicciones = predict(nombre, registros)
        print(f"\n== {nombre} (ONNX) ==")
        for real, pred in zip(reales, predicciones):
            probabilidad = pred["probabilidades"][pred["prediccion"]]
            print(f"real={real:<8} predicho={pred['prediccion']:<8} probabilidad={probabilidad:.3f}")


if __name__ == "__main__":
    main()

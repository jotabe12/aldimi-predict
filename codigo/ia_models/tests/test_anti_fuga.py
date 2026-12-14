"""Pruebas anti-fuga de información (agregadas el 14/12/2026).

Corren sobre el código de esta rama y también sobre la versión del informe final
(tag ``informe-final-2026-07-06``): ``evidencia/reproducir_informe_final.py --anti-fuga``
las copia a esa versión y define ``ALDIMI_VERSION_INFORME=1``.

Qué verifican:
1. El corte temporal deja todo el train antes que el test.
2. Las features de una fecha no cambian si se alteran los datos de fechas posteriores
   (no usan el futuro).
3. Las features de demanda no usan el consumo del mismo día (el target).
4. Cada paciente aparece una sola vez, así que la división estratificada no lo repite
   entre train y test.
5. Con el target barajado, el modelo cae al nivel del azar.
6. El target de stock crítico no es una regla del mismo día. En la versión del informe
   final sí lo es (``dias_cobertura < h``, que se reconstruye con stock_inicio, ingreso_stock
   y consumo_real); ahí la prueba queda como ``xfail`` documentado.
"""

from __future__ import annotations

import os

import numpy as np
import pandas as pd
import pytest
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import cohen_kappa_score, f1_score
from sklearn.pipeline import Pipeline

from aldimi_models.data_loading import load_consumo, load_donaciones, load_pacientes
from aldimi_models.features import (
    demanda_features,
    donaciones_features,
    prioridad_features,
    stock_critico_features,
)
from aldimi_models.preprocessing import build_preprocessor, stratified_split, temporal_split

VERSION_INFORME = os.environ.get("ALDIMI_VERSION_INFORME") == "1"

FRENTES_CONSUMO = {
    "stock_critico_7d": lambda df: stock_critico_features(df, horizon_days=7),
    "stock_critico_14d": lambda df: stock_critico_features(df, horizon_days=14),
    "demanda_consumo": demanda_features,
}
COLUMNAS_A_ALTERAR = ["ocupacion_familias", "stock_inicio", "ingreso_stock", "consumo_real"]


@pytest.fixture(scope="module")
def consumo() -> pd.DataFrame:
    return load_consumo()


def _por_item_y_fecha(fs) -> pd.DataFrame:
    """X con la fecha como columna, ordenado por ítem y fecha (independiente del índice)."""
    X = fs.X.copy()
    X["_fecha"] = fs.dates.to_numpy()
    return X.sort_values(["item_id", "_fecha"]).reset_index(drop=True)


@pytest.mark.parametrize("frente", [*FRENTES_CONSUMO, "proyeccion_donaciones"])
def test_corte_temporal_deja_el_train_antes_del_test(consumo, frente: str) -> None:
    if frente == "proyeccion_donaciones":
        fs = donaciones_features(load_donaciones())
    else:
        fs = FRENTES_CONSUMO[frente](consumo)
    X_train, X_test, _, _ = temporal_split(fs.X, fs.y, fs.dates)
    assert fs.dates.loc[X_train.index].max() < fs.dates.loc[X_test.index].min()


@pytest.mark.parametrize("frente", list(FRENTES_CONSUMO))
def test_features_no_usan_datos_futuros(consumo, frente: str) -> None:
    construir = FRENTES_CONSUMO[frente]
    fechas = consumo["fecha"].sort_values().unique()
    corte = fechas[int(len(fechas) * 0.7)]

    alterado = consumo.copy()
    futuro = alterado["fecha"] > corte
    rng = np.random.default_rng(0)
    for col in COLUMNAS_A_ALTERAR:
        factores = rng.uniform(0.2, 3.0, futuro.sum())
        alterado[col] = alterado[col].astype(float)
        alterado.loc[futuro, col] = (alterado.loc[futuro, col] * factores).round()
        alterado[col] = alterado[col].astype(consumo[col].dtype)

    original = _por_item_y_fecha(construir(consumo))
    con_futuro_alterado = _por_item_y_fecha(construir(alterado))
    antes = original["_fecha"] <= corte
    pd.testing.assert_frame_equal(
        original[antes].reset_index(drop=True),
        con_futuro_alterado[con_futuro_alterado["_fecha"] <= corte].reset_index(drop=True),
    )


def test_demanda_no_usa_el_consumo_del_mismo_dia(consumo) -> None:
    fechas = consumo["fecha"].sort_values().unique()
    dia = fechas[len(fechas) // 2]
    alterado = consumo.copy()
    mismo_dia = alterado["fecha"] == dia
    alterado.loc[mismo_dia, "consumo_real"] = alterado.loc[mismo_dia, "consumo_real"] + 1_000

    original = _por_item_y_fecha(demanda_features(consumo))
    alterada = _por_item_y_fecha(demanda_features(alterado))
    pd.testing.assert_frame_equal(
        original[original["_fecha"] == dia].reset_index(drop=True),
        alterada[alterada["_fecha"] == dia].reset_index(drop=True),
    )


def test_cada_paciente_aparece_una_sola_vez() -> None:
    pacientes = load_pacientes()
    assert pacientes["paciente_id"].is_unique


def test_target_barajado_cae_al_nivel_del_azar() -> None:
    fs = prioridad_features(load_pacientes())
    y_barajado = pd.Series(np.random.default_rng(42).permutation(fs.y.to_numpy()), index=fs.y.index)
    X_train, X_test, y_train, y_test = stratified_split(fs.X, y_barajado)
    modelo = Pipeline(
        steps=[
            ("preprocessor", build_preprocessor(fs.numeric_features, fs.categorical_features)),
            ("model", RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)),
        ]
    )
    modelo.fit(X_train, y_train)
    f1 = f1_score(y_test, modelo.predict(X_test), average="macro")
    # Tres clases desbalanceadas: el azar ronda 0.33. Sin fuga no debe acercarse al 0.76 real.
    assert f1 < 0.45, f"F1-macro con target barajado = {f1:.3f}: posible fuga"


@pytest.mark.xfail(
    VERSION_INFORME,
    strict=True,
    reason=(
        "Limitación conocida de la versión del informe final: stock_critico_h equivale a "
        "dias_cobertura < h, calculado con stock_fin del mismo día, y stock_fin = stock_inicio + "
        "ingreso_stock - consumo_real, que sí son features. El modelo aprende esa regla; no anticipa "
        "quiebres futuros. La versión del 8/7/2026 define el target con el stock de los días siguientes."
    ),
)
@pytest.mark.parametrize("horizonte", [7, 14])
def test_target_de_stock_no_es_regla_del_mismo_dia(consumo, horizonte: int) -> None:
    target = f"stock_critico_{horizonte}d"
    filas = consumo.dropna(subset=[target, "dias_cobertura"])
    regla_mismo_dia = (filas["dias_cobertura"] < horizonte).astype(int)
    kappa = cohen_kappa_score(filas[target].astype(int), regla_mismo_dia)
    assert kappa < 0.9, f"{target} coincide con dias_cobertura < {horizonte} (kappa = {kappa:.3f})"

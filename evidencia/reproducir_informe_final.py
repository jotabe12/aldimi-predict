"""Reproduce las métricas publicadas de ALDIMI Predict y las compara con su fuente.

Pasos:
1. Extrae del repo, con ``git archive``, el código y los datos de la versión evaluada
   (tag ``informe-final-2026-07-06``) en una carpeta temporal. Los .onnx no hacen falta:
   se regeneran al entrenar.
2. Recalcula las cifras del EDA directamente desde los CSV de esa versión.
3. Ejecuta ``python -m aldimi_models.train`` y ``python -m aldimi_models.evaluate``.
4. Opcionalmente, corre sobre esa versión las pruebas anti-fuga del código actual.
5. Compara cada valor con ``evidencia/metricas_publicadas.json`` y escribe
   ``evidencia/RESULTADOS.md`` y ``evidencia/resultados_reproduccion.json``.

Termina con código 1 si alguna métrica marcada como crítica no coincide.

Uso (desde la raíz del repo, con las dependencias de evidencia/requirements-lock.txt):
    python evidencia/reproducir_informe_final.py [--ref informe-final-2026-07-06] [--anti-fuga]
"""

from __future__ import annotations

import argparse
import io
import json
import os
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parent.parent
EVIDENCIA = REPO / "evidencia"
PUBLICADAS = EVIDENCIA / "metricas_publicadas.json"
REF_POR_DEFECTO = "informe-final-2026-07-06"
RUTAS_A_EXTRAER = ["codigo/ia_models/aldimi_models", "codigo/ia_models/pyproject.toml", "datos"]
PRUEBA_ANTI_FUGA = REPO / "codigo" / "ia_models" / "tests" / "test_anti_fuga.py"


def extraer_version(ref: str, destino: Path) -> None:
    """Copia el árbol de ``ref`` (solo código Python y datos) en ``destino``."""
    datos = subprocess.run(
        ["git", "-C", str(REPO), "archive", "--format=tar", ref, *RUTAS_A_EXTRAER],
        check=True,
        capture_output=True,
    ).stdout
    with tarfile.open(fileobj=io.BytesIO(datos)) as tar:
        tar.extractall(destino, filter="data")


def correr(modulo: str, cwd: Path) -> None:
    print(f"$ python -m {modulo}", flush=True)
    subprocess.run([sys.executable, "-m", modulo], cwd=cwd, check=True)


def leer_csv(path: Path, **kwargs) -> pd.DataFrame:
    return pd.read_csv(path, encoding="utf-8-sig", **kwargs)


def cifras_eda(datos: Path) -> dict[str, float]:
    """Cifras del EDA (sección 2 de la presentación) calculadas desde los CSV."""
    pacientes = leer_csv(datos / "pacientes_riesgo_sintetico.csv")
    consumo = leer_csv(datos / "consumo_inventario_diario_sintetico.csv")
    proporciones = pacientes["nivel_prioridad_atencion"].value_counts(normalize=True)
    diario = consumo.groupby("fecha").agg(
        ocupacion=("ocupacion_familias", "mean"), consumo=("consumo_real", "sum")
    )
    cifras = {
        "eda:nulos_pacientes": int(pacientes.isna().sum().sum()),
        "eda:corr_edad_peso": float(pacientes["edad"].corr(pacientes["peso_kg"])),
        "eda:corr_ocupacion_consumo": float(diario["ocupacion"].corr(diario["consumo"])),
    }
    for clase, valor in proporciones.items():
        cifras[f"eda:prop_prioridad:{clase}"] = float(valor)
    for target in ("stock_critico_7d", "stock_critico_14d"):
        cifras[f"eda:prevalencia:{target}"] = float(consumo[target].mean())
    return cifras


def obtener(calculo: str, registro: dict, evaluacion: Path, eda: dict) -> object:
    """Resuelve una clave de ``metricas_publicadas.json`` al valor reproducido."""
    tipo, modelo, *resto = calculo.split(":")
    if tipo == "eda":
        return eda[calculo]
    entrada = registro[modelo]
    if tipo == "registro":
        (campo,) = resto
        return entrada[campo] if campo == "selected_algorithm" else entrada["metrics"][campo]
    if tipo == "algoritmo":
        algoritmo, metrica = resto
        fila = next(a for a in entrada["all_algorithms"] if a["algoritmo"] == algoritmo)
        return fila[metrica]
    if tipo == "reporte":
        clase, metrica = resto
        reporte = leer_csv(evaluacion / f"{modelo}_classification_report.csv", index_col=0)
        reporte.index = reporte.index.astype(str)
        return float(reporte.loc[clase, metrica])
    if tipo == "matriz":
        fila, columna = resto
        matriz = leer_csv(evaluacion / f"{modelo}_confusion_matrix.csv", index_col=0)
        return int(matriz.loc[fila, columna])
    if tipo == "importancia":
        (variable,) = resto
        imp = leer_csv(evaluacion / f"{modelo}_feature_importance.csv")
        return float(imp.set_index("variable").loc[variable, "importancia"])
    raise ValueError(f"Tipo de cálculo desconocido: {calculo}")


def comparar(m: dict, reproducido: object) -> tuple[bool, str]:
    esperado = m["valor"]
    if isinstance(esperado, str):
        return reproducido == esperado, "igual" if reproducido == esperado else "distinto"
    diferencia = float(reproducido) - float(esperado)
    if "tolerancia_relativa" in m:
        relativa = abs(diferencia) / abs(float(esperado))
        return relativa <= m["tolerancia_relativa"], f"{diferencia:+.4g} ({relativa:.2%})"
    return abs(diferencia) <= m["tolerancia"] + 1e-12, f"{diferencia:+.4g}"


def formatear(valor: object) -> str:
    if isinstance(valor, float):
        return f"{valor:.4f}" if abs(valor) < 100 else f"{valor:,.2f}"
    return str(valor)


def correr_anti_fuga(version: Path) -> tuple[int, str]:
    """Corre las pruebas anti-fuga del código actual sobre la versión extraída."""
    destino = version / "codigo" / "ia_models" / "tests_anti_fuga"
    destino.mkdir(exist_ok=True)
    shutil.copy(PRUEBA_ANTI_FUGA, destino / PRUEBA_ANTI_FUGA.name)
    entorno = {**os.environ, "ALDIMI_VERSION_INFORME": "1"}
    proceso = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-rxX", "-p", "no:cacheprovider", str(destino)],
        cwd=version / "codigo" / "ia_models",
        env=entorno,
        capture_output=True,
        text=True,
    )
    print(proceso.stdout[-3000:], flush=True)
    resumen = [l for l in proceso.stdout.splitlines() if l.strip()]
    return proceso.returncode, "\n".join(resumen[-8:])


def escribir_resultados(ref: str, filas: list[dict], anti_fuga: tuple[int, str] | None,
                        fuentes: dict[str, str]) -> None:
    commit = subprocess.run(
        ["git", "-C", str(REPO), "rev-parse", "--short", f"{ref}^{{commit}}"],
        check=True, capture_output=True, text=True,
    ).stdout.strip()
    import sklearn
    import xgboost

    criticas = [f for f in filas if f["critica"]]
    ok_criticas = sum(f["coincide"] for f in criticas)
    otras = [f for f in filas if not f["critica"]]
    lineas = [
        "# Resultados de la reproducción",
        "",
        "Archivo generado por `evidencia/reproducir_informe_final.py`; no editar a mano.",
        "",
        f"- Versión evaluada: `{ref}` (commit `{commit}`).",
        f"- Fecha: {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC.",
        f"- Entorno: Python {platform.python_version()}, scikit-learn {sklearn.__version__}, "
        f"xgboost {xgboost.__version__}, pandas {pd.__version__}, {platform.system()}.",
        f"- **Métricas críticas que coinciden: {ok_criticas} de {len(criticas)}.**",
        f"- Métricas secundarias (algoritmos no ganadores) que coinciden: "
        f"{sum(f['coincide'] for f in otras)} de {len(otras)}.",
        "",
        "| Frente | Métrica | Publicada | Reproducida | Diferencia | Coincide | Fuente |",
        "|---|---|---|---|---|---|---|",
    ]
    for f in filas:
        marca = "sí" if f["coincide"] else "**no**"
        if not f["critica"]:
            marca += " (secundaria)"
        lineas.append(
            f"| {f['frente']} | {f['descripcion']} | {f['publicado']} | {formatear(f['reproducido'])} "
            f"| {f['diferencia']} | {marca} | {f['fuente']}, {f['ubicacion']} |"
        )
    lineas += ["", "## Fuentes", ""]
    lineas += [f"- **{clave}**: {texto}" for clave, texto in fuentes.items()]
    if anti_fuga is not None:
        codigo, resumen = anti_fuga
        lineas += [
            "",
            "## Pruebas anti-fuga sobre esta versión",
            "",
            "`codigo/ia_models/tests/test_anti_fuga.py`, con `ALDIMI_VERSION_INFORME=1`. "
            "Los `xfail` son limitaciones conocidas de esta versión, explicadas en el README.",
            "",
            "```text",
            resumen,
            "```",
            "",
            f"Código de salida de pytest: {codigo}.",
        ]
    (EVIDENCIA / "RESULTADOS.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")
    (EVIDENCIA / "resultados_reproduccion.json").write_text(
        json.dumps({"ref": ref, "commit": commit, "metricas": filas}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--ref", default=REF_POR_DEFECTO, help="tag o commit a evaluar")
    parser.add_argument("--anti-fuga", action="store_true", help="correr también las pruebas anti-fuga")
    parser.add_argument("--conservar", action="store_true", help="no borrar la carpeta temporal")
    args = parser.parse_args()

    publicadas = json.loads(PUBLICADAS.read_text(encoding="utf-8"))
    temporal = Path(tempfile.mkdtemp(prefix="aldimi_repro_"))
    try:
        extraer_version(args.ref, temporal)
        ia_models = temporal / "codigo" / "ia_models"
        eda = cifras_eda(temporal / "datos")
        correr("aldimi_models.train", ia_models)
        correr("aldimi_models.evaluate", ia_models)
        registro = {
            e["name"]: e
            for e in json.loads((ia_models / "artifacts" / "model_registry.json").read_text(encoding="utf-8"))
        }
        evaluacion = ia_models / "outputs" / "evaluacion"

        filas = []
        for m in publicadas["metricas"]:
            reproducido = obtener(m["calculo"], registro, evaluacion, eda)
            coincide, diferencia = comparar(m, reproducido)
            filas.append({**{k: m[k] for k in ("id", "frente", "descripcion", "publicado", "fuente", "ubicacion", "critica")},
                          "reproducido": reproducido, "diferencia": diferencia, "coincide": coincide})

        anti_fuga = correr_anti_fuga(temporal) if args.anti_fuga else None
        escribir_resultados(args.ref, filas, anti_fuga, publicadas["fuentes"])
    finally:
        if args.conservar:
            print(f"Carpeta temporal conservada: {temporal}")
        else:
            shutil.rmtree(temporal, ignore_errors=True)

    fallas = [f for f in filas if f["critica"] and not f["coincide"]]
    for f in filas:
        estado = "OK " if f["coincide"] else ("ERR" if f["critica"] else "dif")
        print(f"[{estado}] {f['frente']:<15} {f['descripcion']:<45} publicado={f['publicado']:<16} "
              f"reproducido={formatear(f['reproducido'])}")
    if anti_fuga is not None and anti_fuga[0] != 0:
        print("Las pruebas anti-fuga fallaron sobre la versión evaluada.")
        return 1
    if fallas:
        print(f"{len(fallas)} métricas críticas no coinciden.")
        return 1
    print("Todas las métricas críticas coinciden con la fuente.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

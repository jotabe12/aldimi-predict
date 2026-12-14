# Resultados de la reproducción

Archivo generado por `evidencia/reproducir_informe_final.py`; no editar a mano.

- Versión evaluada: `informe-final-2026-07-06` (commit `c169ba7`).
- Fecha: 2026-12-14 16:50 UTC.
- Entorno: Python 3.12.16, scikit-learn 1.10.0, xgboost 3.4.1, pandas 3.1.2, Windows.
- **Métricas críticas que coinciden: 32 de 32.**
- Métricas secundarias (algoritmos no ganadores) que coinciden: 8 de 10.

| Frente | Métrica | Publicada | Reproducida | Diferencia | Coincide | Fuente |
|---|---|---|---|---|---|---|
| EDA | Valores nulos en pacientes_riesgo_sintetico.csv | 1,410 | 1410 | +0 | sí | presentacion, diap. 6 y 7; TB2 §2.1 |
| EDA | Proporción de prioridad Bajo | 62.32 % | 0.6232 | +0 | sí | presentacion, diap. 7 |
| EDA | Proporción de prioridad Medio | 32.35 % | 0.3235 | +0 | sí | presentacion, diap. 7 |
| EDA | Proporción de prioridad Alto | 5.33 % | 0.0533 | +0 | sí | presentacion, diap. 7 |
| EDA | Correlación edad ↔ peso_kg | 0.90 | 0.8961 | -0.003908 | sí | presentacion, diap. 8 |
| EDA | Días con alerta de stock crítico a 7 días | 71.28 % | 0.7128 | +3.333e-05 | sí | presentacion, diap. 9 |
| EDA | Días con alerta de stock crítico a 14 días | 94.28 % | 0.9428 | +3.333e-05 | sí | presentacion, diap. 9 |
| EDA | Correlación ocupación ↔ consumo total diario | 0.92 | 0.9174 | -0.002635 | sí | presentacion, diap. 10 |
| (a) Prioridad | Algoritmo ganador | XGBoost | xgboost | igual | sí | presentacion, diap. 13 |
| (a) Prioridad | Accuracy (test) | 0.8545 | 0.8545 | +0 | sí | presentacion, diap. 14 y 19 |
| (a) Prioridad | F1-macro (test) | 0.7617 | 0.7617 | +1.666e-05 | sí | presentacion, diap. 14 |
| (a) Prioridad | Recall de la clase Alto (meta ≥ 0.85) | 0.505 | 0.5047 | -0.0003271 | sí | presentacion, diap. 14 |
| (a) Prioridad | Casos reales Alto predichos como Bajo | 0 | 0 | +0 | sí | presentacion, diap. 14 y 19 |
| (a) Prioridad | F1-macro del Decision Tree | 0.698 | 0.6977 | -0.0003393 | sí (secundaria) | presentacion, diap. 13 |
| (a) Prioridad | F1-macro del Random Forest | 0.707 | 0.7074 | +0.0004045 | sí (secundaria) | presentacion, diap. 13 |
| (b) Stock 7d | Algoritmo ganador | XGBoost | xgboost | igual | sí | presentacion, diap. 13 y 15 |
| (b) Stock 7d | Recall de la clase crítica (meta ≥ 0.90) | 97.0 % | 0.9698 | -0.0001683 | sí | presentacion, diap. 15 y 19 |
| (b) Stock 7d | F1-macro (test) | 0.906 / 0.9056 | 0.9056 | +1.406e-05 | sí | presentacion, diap. 13 (0.906); 0.9056 en el resumen del informe |
| (b) Stock 7d | Accuracy (test) | 0.9572 | 0.9572 | +2.222e-05 | sí | resumen_informe, tabla de modelos |
| (b) Stock 7d | F1-macro del Decision Tree | 0.823 | 0.8231 | +0.000127 | sí (secundaria) | presentacion, diap. 13 |
| (b) Stock 7d | F1-macro del Random Forest | 0.900 | 0.8996 | -0.0003876 | sí (secundaria) | presentacion, diap. 13 |
| (c) Stock 14d | Algoritmo ganador | Random Forest | random_forest | igual | sí | presentacion, diap. 13 y 15 |
| (c) Stock 14d | F1-macro (test) | 0.819 / 0.8194 | 0.8194 | +2.549e-05 | sí | presentacion, diap. 13 |
| (c) Stock 14d | Recall de la clase crítica | 99.7 % | 0.9975 | +0.0004811 | sí | presentacion, diap. 15 |
| (c) Stock 14d | Accuracy (test) | 0.9947 | 0.9947 | +2.222e-05 | sí | resumen_informe, tabla de modelos |
| (c) Stock 14d | Importancia de stock_inicio | 41 % | 0.4150 | +0.005 | sí (secundaria) | resumen_informe, tabla de modelos |
| (c) Stock 14d | F1-macro de XGBoost | 0.754 | 0.7543 | +0.0003469 | sí (secundaria) | presentacion, diap. 13 |
| (d) Demanda | Algoritmo ganador | XGBoost | xgboost | igual | sí | presentacion, diap. 13 y 16 |
| (d) Demanda | MAE (unidades) | 4.24 | 4.2373 | -0.002737 | sí | presentacion, diap. 16 y 19 |
| (d) Demanda | RMSE | 8.39 | 8.3864 | -0.003621 | sí | presentacion, diap. 16 |
| (d) Demanda | R² | 0.836 | 0.8364 | +0.0004364 | sí | presentacion, diap. 16 |
| (d) Demanda | Importancia de consumo_media_7 | 61 % | 0.6142 | +0.004153 | sí | presentacion, diap. 16 |
| (d) Demanda | MAE del Decision Tree | 6.63 | 6.2709 | -0.3591 | **no** (secundaria) | presentacion, diap. 13 |
| (d) Demanda | MAE del Random Forest | 4.39 | 4.3826 | -0.007384 | **no** (secundaria) | presentacion, diap. 13 |
| (e) Estadía | Algoritmo ganador | Random Forest | random_forest | igual | sí | presentacion, diap. 13 y 17 |
| (e) Estadía | MAE (días) | 27.29 | 27.2950 | +0.004962 | sí | presentacion, diap. 17 |
| (e) Estadía | R² (límite documentado) | ≈ −0.014 | -0.0141 | -5.66e-05 | sí | presentacion, diap. 17 |
| (e) Estadía | MAE de XGBoost | 27.89 | 27.8917 | +0.00168 | sí (secundaria) | presentacion, diap. 13 |
| (f) Donaciones | Algoritmo ganador | Random Forest | random_forest | igual | sí | presentacion, diap. 13 y 17 |
| (f) Donaciones | MAE (S/), tolerancia relativa 0.5 % | S/ 4,623.75 | 4,621.01 | -2.744 (0.06%) | sí | presentacion, diap. 17 |
| (f) Donaciones | R² | 0.547 | 0.5477 | +0.0007349 | sí | presentacion, diap. 17 |
| (f) Donaciones | MAE de XGBoost | S/ 5,783 | 5,783.27 | +0.2651 | sí (secundaria) | presentacion, diap. 13 |

## Fuentes

- **presentacion**: Presentación final del Grupo 01, Machine Learning (1ACC0057), UPC 2026-1. Documento del curso, no publicado.
- **resumen_informe**: Resumen del informe técnico final, preparado por Juan Diego Sánchez el 2/12/2026 a partir de la entrega del curso. No publicado.
- **tb2**: Informe técnico del Hito 2 (TB2), Grupo 01, 2026-1. Documento del curso, no publicado.

## Pruebas anti-fuga sobre esta versión

`codigo/ia_models/tests/test_anti_fuga.py`, con `ALDIMI_VERSION_INFORME=1`. Los `xfail` son limitaciones conocidas de esta versión, explicadas en el README.

```text
..........xx                                                             [100%]
=========================== short test summary info ===========================
XFAIL tests_anti_fuga/test_anti_fuga.py::test_target_de_stock_no_es_regla_del_mismo_dia[7] - LimitaciÃ³n conocida de la versiÃ³n del informe final: stock_critico_h equivale a dias_cobertura < h, calculado con stock_fin del mismo dÃ­a, y stock_fin = stock_inicio + ingreso_stock - consumo_real, que sÃ­ son features. El modelo aprende esa regla; no anticipa quiebres futuros. La versiÃ³n del 8/7/2026 define el target con el stock de los dÃ­as siguientes.
XFAIL tests_anti_fuga/test_anti_fuga.py::test_target_de_stock_no_es_regla_del_mismo_dia[14] - LimitaciÃ³n conocida de la versiÃ³n del informe final: stock_critico_h equivale a dias_cobertura < h, calculado con stock_fin del mismo dÃ­a, y stock_fin = stock_inicio + ingreso_stock - consumo_real, que sÃ­ son features. El modelo aprende esa regla; no anticipa quiebres futuros. La versiÃ³n del 8/7/2026 define el target con el stock de los dÃ­as siguientes.
10 passed, 2 xfailed in 2.72s
```

Código de salida de pytest: 0.

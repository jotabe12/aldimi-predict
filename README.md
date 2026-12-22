# ALDIMI Predict: Machine Learning para un albergue de niños con cáncer

> Copia con créditos de [JoanixX/ALDIMI_MachineLearning](https://github.com/JoanixX/ALDIMI_MachineLearning).
> Es el proyecto del **Grupo 01** del curso Machine Learning (1ACC0057), UPC, 2026-1. La mantiene
> Juan Diego Sánchez ([jotabe12](https://github.com/jotabe12)), que fue parte del equipo.

ALDIMI Predict es la solución de Machine Learning para el **Albergue Divina Misericordia (ALDIMI)**, una ONG que acoge a
niños y adolescentes con cáncer que llegan de provincias, y a sus familias. Su plan ALDIMI 2.0 lleva el albergue de unas
50 a 100 familias. El proyecto propone reemplazar el triaje empírico y el control en papel por seis modelos:

- prioridad de atención;
- stock crítico a 7 y a 14 días;
- demanda de consumo;
- duración de estadía;
- proyección de donaciones.

Se trabajó con CRISP-DM y **datos sintéticos calibrados**, porque el albergue no tenía históricos digitales.

La arquitectura tiene tres partes:
1. **Pipeline de ML en Python:** entrena los seis modelos y los exporta a ONNX.
2. **API de inferencia en Rust** (Axum + ONNX Runtime).
3. **Panel en React + Vite** para el personal del albergue.

---

## Créditos y mis aportes

### Equipo (Grupo 01, sección 3040)
- Meléndez Marín, Diego Fernando
- Sánchez Sánchez, Juan Diego Adrián
- Alvarado Osorio, Cesar Joaquin
- Gutierrez Aranda, Raul Nikolay
- Bedia Torres, Marcos Aaron

En el repositorio original, los commits son de dos integrantes:

| Integrante | Commits en el original | Qué contienen |
|---|---|---|
| Cesar Joaquin Alvarado Osorio ([JoanixX](https://github.com/JoanixX)) | 15, contando 2 merges de PR | Datos y notebooks del Hito 2, refactor a módulos (`aldimi_models`), backend Rust, Docker, documentación y la versión del 8/7/2026 (`datagen.py`, búsqueda de hiperparámetros, datos reales) |
| Diego Fernando Meléndez Marín | 2 | Frontend React: formularios y nueva interfaz |

Los demás integrantes no tienen commits en el repositorio. Sus aportes están en las entregas del curso.

### Mis aportes en 2026-1 (proyecto original)
Fueron declarados por mí y no aparecen como commits, porque el trabajo se compartía en Colab y en los informes:

- curación y limpieza de los datos de inventario y ocupación (`hospital_inventory_2.csv`, `occupancy_2.csv`):
  - imputación de nulos y de fechas de vencimiento (`expiry_date`);
  - verificación de la continuidad temporal;
- EDA e insights sobre pacientes, stock, consumo, estadías y donaciones, incluida la correlación positiva entre la ocupación de
  familias y el consumo diario (r ≈ 0.92, Figura 5 del informe);
- el diseño de las métricas de negocio:
  - recall como prioridad, con metas de ≥ 85 % en prioridad Alta y ≥ 90 % en quiebre de stock;
  - además, F1-macro, MAE, RMSE y WMAPE en lugar del accuracy, para reducir los falsos negativos en la atención y el
    desabastecimiento;
- la metodología: CRISP-DM, métricas de aceptación y el criterio de excluir variables derivadas del target;
- el informe de evaluación de desempeño (rúbrica ABET 5, criterios c1 a c3) y la guía técnica para sustentar el dashboard y el
  flujo de predicción de extremo a extremo;
- el sustento del buen desempeño de los modelos de alerta de stock y de demanda;
- la explicación honesta de por qué los modelos de estadía y de donaciones rindieron poco;
- pruebas funcionales de la app web junto al responsable del frontend.

Lo que sí se puede verificar es el resultado: las cifras del EDA de la presentación final se recalculan con
[`evidencia/reproducir_informe_final.py`](evidencia/reproducir_informe_final.py). Entre ellas, los 1,410 nulos, la distribución
62.32 / 32.35 / 5.33 %, las alertas del 71.28 % y del 94.28 % y las correlaciones de 0.92 y 0.90.

### Mis aportes de ahora (14/12/2026, en esta copia)
- **Modelos disponibles:** subí a esta copia los objetos Git LFS que faltaban. Antes, los `.onnx` no se podían descargar.
- **Versión evaluada fijada:** el tag [`informe-final-2026-07-06`](https://github.com/jotabe12/aldimi-predict/tree/informe-final-2026-07-06)
  marca el código y los datos que producen las métricas de la presentación final.
- **Reproducibilidad:**
  - [`evidencia/`](evidencia/) reentrena esa versión y compara 42 cifras publicadas con su fuente;
  - **coinciden 32 de 32 métricas críticas** ([RESULTADOS.md](evidencia/RESULTADOS.md));
  - las versiones de las dependencias quedan fijas en `evidencia/requirements-lock.txt`.
- **Pruebas anti-fuga** ([`test_anti_fuga.py`](codigo/ia_models/tests/test_anti_fuga.py)), 12 en total:
  - el corte temporal;
  - que las features no usen datos futuros ni el consumo del mismo día;
  - que no se repitan pacientes;
  - que el modelo caiga al azar con el target barajado;
  - que el target de stock no sea una regla del mismo día.
  - Esta última **detectó una limitación de la versión del informe**, explicada abajo.
- **Demo:** [`evidencia/demo_onnx.py`](evidencia/demo_onnx.py) predice con los `.onnx`, la misma ruta que usa el backend.
- **CI:** GitHub Actions corre pytest, la reproducción, `cargo test` y el build del frontend.
- **Privacidad:** dejé de versionar los CSV de datos reales de pacientes (`datos/reales/`). Se descargan desde su fuente.

---

## Métricas publicadas y su fuente

Fuente: la **presentación final del Grupo 01** (documento del curso, no publicado). Todas se recalculan con
`python evidencia/reproducir_informe_final.py` sobre el tag `informe-final-2026-07-06`; el detalle, con la diapositiva de cada
cifra, está en [evidencia/RESULTADOS.md](evidencia/RESULTADOS.md).

| Frente | Tarea | Ganador (contra DT, RF y XGB) | Métricas en test | ¿Se reproduce? |
|---|---|---|---|---|
| (a) Prioridad de atención | Clasificación en 3 clases | XGBoost | Accuracy 0.8545 · F1-macro **0.7617** · recall Alto 0.505 (meta ≥ 0.85) · 0 casos Alto predichos como Bajo | sí |
| (b) Stock crítico a 7 días | Clasificación binaria | XGBoost | Accuracy 0.9572 · F1-macro 0.906 · recall crítico **97.0 %** (meta ≥ 90 %) | sí |
| (c) Stock crítico a 14 días | Clasificación binaria | Random Forest | Accuracy 0.9947 · F1-macro 0.819 · recall crítico 99.7 % | sí |
| (d) Demanda de consumo | Regresión, serie temporal | XGBoost | MAE 4.24 · RMSE 8.39 · R² **0.836** (`consumo_media_7` = 61 % de la importancia) | sí |
| (e) Duración de estadía | Regresión | Random Forest | MAE 27.29 días · R² −0.014 (límite documentado) | sí |
| (f) Donaciones mensuales | Regresión, serie temporal | Random Forest | MAE S/ 4,623.75 · R² 0.547 (48 meses de train, 15 de test) | sí (MAE S/ 4,621.01, −0.06 %) |

### Cómo leer estas cifras
- **El 97 % de recall en stock crítico necesita contexto:**
  - En el test, el **87.5 % de los días son "crítico"**. Un modelo que siempre diga "crítico" tendría 100 % de recall.
  - Por eso conviene mirarlo junto al F1-macro: 0.906, frente a 0.823 del árbol base.
  - Y junto al recall de la clase normal, que es 86.9 %.
- **Limitación del target de stock en esta versión:**
  - `stock_critico_h` es una **regla del mismo día**: vale 1 si `dias_cobertura < h`, y `dias_cobertura` se calcula con `stock_fin` del día.
  - La regla viene de la definición del curso: el stock actual no cubre la demanda estimada.
  - Las columnas derivadas se excluyeron, pero `stock_fin = stock_inicio + ingreso_stock − consumo_real` (en el 98 % de las filas), y esas tres sí son features.
  - El modelo aprende la regla y no anticipa quiebres futuros. Lo documenta la prueba `test_target_de_stock_no_es_regla_del_mismo_dia`, que en esta versión queda como `xfail`.
  - La versión del 8/7/2026 (ver abajo) corrige el target con el stock de los días siguientes.
- **Estadía y donaciones:**
  - En estadía, un R² de −0.014 indica que, sin datos de protocolo clínico, la duración no se puede predecir. Se reporta como límite, no como logro.
  - Donaciones tiene solo 15 meses de test.
- Todos los datos son **sintéticos**. Los resultados validan el pipeline, no son evidencia clínica.

## Dos versiones del proyecto

| | Versión del informe final (6/7/2026) | Versión del 8/7/2026 (rama `main`) |
|---|---|---|
| Dónde | tag `informe-final-2026-07-06` | `main` / `develop` |
| Datos | 10,000 pacientes; 18,000 registros de consumo | Datos regenerados con `aldimi_models/datagen.py` (12,000 pacientes; 21,900 registros de consumo) |
| Entrenamiento | Hiperparámetros fijos; corte cronológico | `RandomizedSearchCV`, `TimeSeriesSplit` y target de stock con el stock futuro |
| Métricas | Las de la tabla de arriba (presentación final) | F1-macro 0.855 en prioridad; R² de 0.944 en demanda y de 0.948 en estadía (`model_registry.json`) |

Las métricas de las dos versiones **no se pueden comparar**, porque cambian los datos. Por ejemplo, el R² de estadía pasa de
−0.014 a 0.948 porque el generador nuevo hace que la estadía dependa de variables observables, no porque el modelo haya mejorado.
Los modelos `.onnx` de `main` y la demo son los de la versión del 8/7; las métricas publicadas son las del 6/7.

---

## Estructura del repositorio

```
├── codigo/
│   ├── ia_models/              # Pipeline de ML (Python): datos, features, train, evaluate, predict
│   │   ├── aldimi_models/
│   │   ├── artifacts/          # Modelos .onnx (Git LFS) y model_registry.json
│   │   └── tests/              # pytest, incluidas las pruebas anti-fuga
│   ├── backend/                # API de inferencia en Rust (Axum + ONNX Runtime)
│   └── frontend/               # Panel React + Vite
├── datos/                      # Datos sintéticos y diccionario de datos
├── docs/                       # Arquitectura, manual de usuario, migración de notebooks
└── evidencia/                  # Reproducción de las métricas publicadas, resultados y demo
```

## Cómo correr el proyecto

Requisitos: Python 3.12, Git LFS (`git lfs install` antes de clonar), Rust estable y Node 20 o superior.

### Pipeline de ML
```bash
cd codigo/ia_models
python -m venv venv && source venv/bin/activate   # En Windows: venv\Scripts\activate
pip install -r ../../evidencia/requirements-lock.txt
pytest                                  # incluye las pruebas anti-fuga
python -m aldimi_models.train           # compara Decision Tree, Random Forest y XGBoost
python -m aldimi_models.evaluate        # reportes y gráficos en outputs/evaluacion/
```

### Reproducir las métricas publicadas
```bash
# desde la raíz del repo; necesita el historial y los tags (git clone normal)
python evidencia/reproducir_informe_final.py --anti-fuga
python evidencia/demo_onnx.py
```

### Backend en Rust
```bash
cd codigo/backend
cargo run        # http://localhost:8000: GET /health, GET /models, POST /predict/{modelo}
```
La crate `ort` descarga los binarios de ONNX Runtime durante `cargo build`.

### Frontend
```bash
cd codigo/frontend
npm install
npm run dev      # http://localhost:5173 (usa VITE_API_URL o http://localhost:8000)
```

## Despliegue (gratuito)
- **Backend Rust:** en [Render, como Web Service con Docker](./codigo/backend/README.md).
- **Frontend React:** en [Vercel, plan Hobby](./codigo/frontend/README.md).
- **Base de datos:** Supabase, plan Free de Postgres. Guarda la tabla `capturas_ia`, el contrato de datos con el curso hermano de IA.

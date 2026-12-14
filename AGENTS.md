# AGENTS.md: guía para continuar este repo con cualquier IA

## Qué es
Esta es la copia de Juan Diego Sánchez (jotabe12) del proyecto del Grupo 01 de Machine Learning (1ACC0057, UPC 2026-1).
El original es `JoanixX/ALDIMI_MachineLearning`, que en este clon es el remote `upstream`, solo de lectura.

El objetivo de la copia es respaldar con evidencia los aportes de Juan:
- lo original de 2026-1 (datos, EDA y metodología);
- las mejoras de 12/2026, que van fechadas.

La ficha del portafolio es https://jotabe12.github.io/proyectos/aldimi/.

## Reglas
- Responder en español.
- Antes de escribir código: auditar, mostrar un plan por fases y esperar el OK de Juan.
- Gitflow:
  - ramas `feature/`, `fix/` o `hotfix/` desde `develop`;
  - PR con descripción;
  - CI en verde antes de fusionar;
  - después, `develop` va a `main`;
  - borrar la rama al terminar.
- Pedir OK antes de cada push y de cada fusión.
- Commits en español con prefijo (`feat`, `fix`, `test`, `docs`, `chore`…), con la identidad global de git.
  - Sin `Co-Authored-By` ni menciones a asistentes de IA.
  - No tocar la configuración de git ni de `gh`.
- **No atribuir a Juan commits de sus compañeros.** Lo original de 2026-1 es "declarado"; solo lo nuevo es verificable por commits.
- **No inventar métricas:**
  - cada cifra publicada vive en `evidencia/metricas_publicadas.json`, con su fuente;
  - si cambia una cifra, se cambia ahí y se vuelve a correr la reproducción.
- No publicar datos de pacientes reales ni de menores. `datos/reales/*.csv` está en `.gitignore`.
- Los informes del curso, con códigos de alumno, **no se suben**. Juan los guarda en local:
  `OneDrive - UPC\Documents\2026-1\Machine_Learning\ALDIMI_evidencia_privada\`.

## Estado al 14/12/2026
- [x] Objetos LFS restaurados en jotabe12. Antes, los `.onnx` daban 404.
- [x] Tag `informe-final-2026-07-06` en `c169ba7`: la versión que reproduce la presentación final.
- [x] `evidencia/`:
  - `reproducir_informe_final.py`, con 32 de 32 métricas críticas que coinciden;
  - `metricas_publicadas.json`;
  - `requirements-lock.txt`;
  - `RESULTADOS.md`;
  - `demo_onnx.py`.
- [x] `codigo/ia_models/tests/test_anti_fuga.py`, con 12 pruebas:
  - pasan sobre el código del 8/7;
  - sobre el tag, 2 quedan como `xfail` documentado (el target de stock es una regla del mismo día).
- [x] README con "Créditos y mis aportes", métricas con fuente y la sección "Dos versiones".
- [x] CI en `.github/workflows/ci.yml`: pytest, reproducción, demo ONNX, `cargo test` y el build del frontend.
- [x] Sin versionar `datos/reales/*.csv`.
- Rama `feature/evidencia-reproducible` → PR a `develop`.
  - Después de fusionarla, hay que llevar `develop` a `main` con otro PR. Revisar en GitHub si ya se hizo.

## Hallazgos que hay que saber
1. **Dos versiones:**
   - 6/7/2026, en el tag: la de la presentación final y las métricas publicadas.
   - 8/7/2026, en `main`: JoanixX regeneró los datos con `datagen.py` y agregó `RandomizedSearchCV`, `TimeSeriesSplit` y un target de stock futuro.
   - Sus métricas no se comparan, porque cambian los datos.
2. **El 97 % de recall en stock crítico** (6/7) se reproduce, pero hay que darle contexto:
   - el 87.5 % de los días de test son "crítico";
   - el target es `dias_cobertura < 7`, una regla del mismo día que las features permiten reconstruir.
   - Presentarlo junto al F1-macro de 0.906 (frente a 0.823 del árbol base) y con la limitación.
3. Hay dos métricas secundarias que no se reproducen: los MAE de DT (6.27 contra 6.63) y de RF (4.38 contra 4.39) en demanda. No cambian al ganador.
4. Fuentes de las métricas:
   - la presentación final del Grupo 01, en las diapositivas 13 a 17 y 19;
   - el resumen del informe técnico final que preparó Juan el 2/12/2026.
   - El PDF del TB2 es el informe del Hito 2 (baselines), no el final.

## Comandos
```bash
git lfs install && git clone https://github.com/jotabe12/aldimi-predict.git
pip install -r evidencia/requirements-lock.txt          # Python 3.12
(cd codigo/ia_models && python -m pytest -q -rxX)
python evidencia/reproducir_informe_final.py --anti-fuga   # unos 2 min; reescribe evidencia/RESULTADOS.md
python evidencia/demo_onnx.py
```

## Siguientes pasos sugeridos (en orden)
1. **Demo en el navegador:** `onnxruntime-web` en GitHub Pages, sin backend, con los modelos livianos de `main` (< 1 MB cada uno).
   - Con eso, el portafolio puede pasar a `status: live`.
2. **Mejora propia y medible:** reevaluar el stock crítico de la versión del 6/7 con un target futuro, calculado con el
   `stock_fin` de los días t+1 a t+7 del mismo ítem. Reportar la métrica nueva con fecha y como aporte de 12/2026.
3. **Hito 2:** reproducir los baselines del TB2 (F1-macro de 0.7408 en prioridad y de 0.8482 en stock) desde
   `baseline_hito2_aldimi.ipynb`, que está en el historial (commit `367935c`).
4. **Fuera de este repo:**
   - portafolio (`projects.json` → `approach`): hoy menciona TimeSeriesSplit y la búsqueda de hiperparámetros, que solo existen en la versión del 8/7;
   - agregar el contexto del 97 %;
   - corregir en el maestro del CV que main/develop es *posterior* (8/7), no "versión previa".

# MCDI501 · Grupo 7 · Riesgo de incumplimiento en tarjetas de crédito

Análisis exploratorio, inferencial y predictivo del dataset *Default of Credit Card Clients* (Taiwán, 2005; 30.000 clientes; montos en NT$) para el curso MCDI501 Estadística Computacional para la Toma de Decisiones (UNAB).

**Equipo:** Jairo Barraza, Javier Huamani, Jean Paul Salas y Pavel Chávez.
**Docente:** Dr. Jean Paul Maidana González.

## Entregables

| Sumativa | Archivo | Contenido |
| --- | --- | --- |
| S1 (Fase 2) | [`S1/Fase2_Riesgo_Crediticio_UCI_02.ipynb`](S1/Fase2_Riesgo_Crediticio_UCI_02.ipynb) | Notebook consolidado: calidad de datos, EDA univariado y bivariado (ID1.2), intervalos de confianza (ID1.3) y pruebas de hipótesis (ID1.4). |
| S1 | `S1/resultados_consolidado/` | Tablas CSV y figuras PNG que genera el notebook de S1. |
| S1 | [`S1/docs/entregas/sumativa1/mcdi501_s1_grupo7.pdf`](S1/docs/entregas/sumativa1/mcdi501_s1_grupo7.pdf) | Informe técnico de S1 (texto en `informe_sumativa1.md`, generado con `generar_informe.py`). |
| S2 (Fase 3) | [`S2/Fase3_Riesgo_Crediticio_UCI_01.ipynb`](S2/Fase3_Riesgo_Crediticio_UCI_01.ipynb) | Validación computacional de S1: bootstrap percentil y BCa, permutación, estabilidad de correlaciones, Monte Carlo, robustez y resultados para S3. |
| S2 | `S2/resultados/` | Tablas CSV, figuras PNG y distribuciones simuladas (`distribuciones.npz`) que genera el notebook de S2. |
| S2 | [`S2/resultados_validados_S2.csv`](S2/resultados_validados_S2.csv) y [`S2/parametros_validados.json`](S2/parametros_validados.json) | Hallazgos de S1 validados (H01–H14), con método, IC, robustez, observaciones influyentes, limitaciones, recomendaciones para S3 y trazabilidad. |
| S2 | [`S2/docs/mcdi501_s2_grupo7.pdf`](S2/docs/mcdi501_s2_grupo7.pdf) | Informe técnico de S2, de máximo 7 páginas de cuerpo, sin contar portada ni bibliografía (texto en `S2/docs/informe_sumativa2.md`, generado con `S2/docs/generar_informe.py`). |
| Formativa 2 (Fase 3) | [`Formativa2/Fase3_Riesgo_Crediticio_UCI_Formativa2_01.ipynb`](Formativa2/Fase3_Riesgo_Crediticio_UCI_Formativa2_01.ipynb) | Práctica guiada de regresión logística: trazabilidad con S1 y S2, partición estratificada 70/30, estandarización sin fuga, coeficientes y odds ratios, VIF, matriz de confusión, métricas, ROC/AUC y umbral elegido por validación cruzada. Entregable único: no genera archivos. |
| S3 (Fase 4) | [`S3/Fase4_Riesgo_Crediticio_UCI_01.ipynb`](S3/Fase4_Riesgo_Crediticio_UCI_01.ipynb) | Cierre: regla MCAR del curso (10 % en PAY_AMT1, originales guardados) e imputación por regresión múltiple con tres estrategias, VIF de candidatos, tres modelos logísticos (S1–S2, stepwise por AIC, BIC reducido), validación cruzada del procedimiento, clases ponderadas, umbral y calibración, bootstrap de coeficientes (B = 10.000), diagnóstico, impacto de la imputación y decisión a igual capacidad. |
| S3 | `S3/resultados/` | Tablas CSV, figuras PNG (`figuras/`), `cifras_S3.json` (cifras del informe y la presentación) y `manifiesto.csv` (huellas de las tablas). |
| S3 | [`S3/docs/mcdi501_s3_grupo7.pdf`](S3/docs/mcdi501_s3_grupo7.pdf) | Informe técnico de S3, de máximo 10 páginas en total (texto en `S3/docs/informe_sumativa3.md`, generado con `S3/docs/generar_informe.py`). |
| S3 | [`S3/presentacion/`](S3/presentacion/) | Presentación editable (`.pptx`, 12 diapositivas, 10 min, con notas del orador) y guion con preguntas probables. El enlace al video va en la portada del informe (`VIDEO` en `S3/docs/generar_informe.py`). |

## Estructura

```
Proyecto_MCDI501/
├── UCI_Credit_Card.csv                      ← dataset original (ver sección «Datos»)
├── requirements.txt
├── S1/
│   ├── Fase2_Riesgo_Crediticio_UCI_02.ipynb ← entregable S1
│   ├── resultados_consolidado/              ← salidas de S1 (entrada de S2)
│   ├── docs/diccionario_datos.md            ← diccionario de datos del equipo
│   ├── docs/entregas/sumativa1/             ← informe S1 y su generador
│   └── anexos/                              ← versiones de trabajo integradas en el consolidado
├── S2/
│   ├── Fase3_Riesgo_Crediticio_UCI_01.ipynb ← entregable S2
│   ├── resultados/                          ← salidas de S2 (tablas y figuras/)
│   ├── resultados_validados_S2.csv          ← insumo para S3
│   ├── parametros_validados.json            ← insumo para S3 (legible por código)
│   └── docs/                                ← informe S2 y su generador
├── Formativa2/
│   └── Fase3_Riesgo_Crediticio_UCI_Formativa2_01.ipynb ← práctica de regresión logística (lee S1 y S2)
└── S3/
    ├── Fase4_Riesgo_Crediticio_UCI_01.ipynb ← entregable S3 (lee S1, S2 y Formativa 2)
    ├── resultados/                          ← salidas de S3 (tablas, figuras/ y cifras_S3.json)
    ├── docs/                                ← informe S3 y su generador
    └── presentacion/                        ← presentación y guion
```

En `S1/anexos/README.md` se explica el origen de cada notebook de trabajo. Los notebooks ubican la raíz del repositorio buscando `UCI_Credit_Card.csv`, por lo que funcionan abiertos desde la raíz o desde su propia carpeta.

## Datos

Es la única fuente de datos del proyecto: existe una sola copia, en la raíz, y ningún notebook la modifica. `UCI_Credit_Card.csv` contiene 30.000 registros y 25 columnas, sin faltantes explícitos ni ID duplicados. Su SHA-256 es `a0f0ab49d6326671d6cd83be5c88dcf18007025fe9a53ecd699119c871176ca1`, y el notebook lo imprime al cargarlo. La ficha de UCI (Yeh, 2009, https://doi.org/10.24432/C55S3H) se usa como referencia de procedencia; no se incorporan datos externos. El significado de cada variable, sus códigos y el tratamiento de los valores especiales están en [`S1/docs/diccionario_datos.md`](S1/docs/diccionario_datos.md).

## Cómo ejecutar

Requiere Python 3.13.

```bash
python -m venv .venv
# Windows (PowerShell): .\.venv\Scripts\Activate.ps1
# Linux o macOS:        source .venv/bin/activate
python -m pip install -r requirements.txt
```

1. Abrir la carpeta del repositorio en VS Code, con las extensiones Python y Jupyter. El archivo `.vscode/settings.json` deja `.venv` como intérprete del proyecto en Windows (`.venv\Scripts\python.exe`). En Linux y macOS esa ruta no existe: VS Code la ignora y basta elegir `.venv/bin/python` en el paso siguiente.
2. Abrir el notebook (`S1/Fase2_Riesgo_Crediticio_UCI_02.ipynb`, `S2/Fase3_Riesgo_Crediticio_UCI_01.ipynb`, `Formativa2/Fase3_Riesgo_Crediticio_UCI_Formativa2_01.ipynb` o `S3/Fase4_Riesgo_Crediticio_UCI_01.ipynb`) y, en **Select Kernel** (arriba a la derecha), elegir `.venv`. Si VS Code propone otro Python (por ejemplo, uno instalado con `uv`), el notebook falla porque ese intérprete no tiene las librerías.
3. Ejecutar todo (**Run All**). Las salidas se regeneran en `S1/resultados_consolidado/` o en `S2/resultados/`; el notebook de la Formativa 2 no escribe archivos y deja tablas y figuras en sus salidas.

El notebook de S2 lee las tablas de S1 desde `S1/resultados_consolidado/`. Para ejecutar los notebooks desde un kernel nuevo, sin abrir VS Code (S2 tarda alrededor de 1 minuto y usa 0,3 GB de memoria; semillas fijas, mismos resultados en cada ejecución):

```bash
python -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=3600 S1/Fase2_Riesgo_Crediticio_UCI_02.ipynb
python -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=3600 S2/Fase3_Riesgo_Crediticio_UCI_01.ipynb
```

```bash
python -m nbconvert --to notebook --execute --inplace Formativa2/Fase3_Riesgo_Crediticio_UCI_Formativa2_01.ipynb
```

El notebook de la Formativa 2 lee `S1/resultados_consolidado/`, `S2/resultados/`, `S2/resultados_validados_S2.csv` y `S2/parametros_validados.json`, verifica sus huellas y tarda unos 10 segundos.

El notebook de S3 tarda unos 14 minutos (validación cruzada de los tres procedimientos, 10.000 remuestras bootstrap, jackknife exacto y 200 selecciones stepwise) y regenera `S3/resultados/`:

```bash
python -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=3600 S3/Fase4_Riesgo_Crediticio_UCI_01.ipynb
```

La primera celda de S3 compara las versiones del kernel activo con `requirements.txt` y avisa si alguna difiere. La celda 10.4 verifica las 118 cifras citadas en el texto: los conteos deben coincidir exactamente y las cifras continuas deben quedar dentro de su redondeo. Si esa celda falla y la primera mostró versiones distintas, hay que instalar `requirements.txt` en el kernel elegido antes de buscar otra causa.

En Windows con Control inteligente de aplicaciones (Smart App Control) activo, conviene usar `python -m nbconvert` en lugar de `jupyter nbconvert`: Windows puede bloquear los ejecutables `jupyter-*.exe` del entorno (error `WinError 4551`).

Los informes PDF se regeneran desde la raíz con:

```bash
python -m pip install -r S1/docs/entregas/sumativa1/requirements-informe.txt
```

```bash
python S1/docs/entregas/sumativa1/generar_informe.py --final
```

```bash
python S2/docs/generar_informe.py --final
```

```bash
python S3/docs/generar_informe.py --final
```

## Alcance

- **S1:** de las 25 columnas del dataset, el ID se excluye de los análisis; las 24 restantes se clasifican en 14 cuantitativas (`LIMIT_BAL`, `AGE`, `BILL_AMT1`–`BILL_AMT6` y `PAY_AMT1`–`PAY_AMT6`) y 10 categóricas (`SEX`, `EDUCATION`, `MARRIAGE`, los seis estados de pago `PAY_0` y `PAY_2`–`PAY_6`, y la variable objetivo). Cuatro IC de medias y un IC de proporción. Dos contrastes (Welch y chi-cuadrado), con tamaños de efecto, supuestos y sensibilidad.
- **S2:** 10.000 remuestras bootstrap, 10.000 permutaciones y 20.000 iteraciones Monte Carlo. Todo tratamiento alternativo de los datos (winsorización, exclusiones, umbrales) se evalúa como escenario, sin modificar la base.
- **Formativa 2:** regresión logística (statsmodels) con cinco términos elegidos con la evidencia de S1 y S2 (PAY_0 = 1, PAY_0 ≥ 2, PAY_2 ≥ 2, log del límite y log(1 + pago de septiembre)); escalado y umbral estimados solo con entrenamiento. Como S1 y S2 usaron toda la base, la prueba es una evaluación interna, no una validación externa.
- **S3:** la base real no tiene faltantes; según la regla del curso, se borra al azar (MCAR) el 10 % de PAY_AMT1, se guardan los originales y se imputa por regresión, que define el dataset de modelamiento (MAR y otros porcentajes, como sensibilidad). Imputadores, escalado, selección y umbral se ajustan solo con entrenamiento; la clasificación se evalúa con clases ponderadas; el modelo final se elige por validación cruzada con una regla fijada de antemano.
- Las inferencias suponen independencia y representatividad. No implican causalidad ni se generalizan a otros países o períodos. La simulación de S2 mide la capacidad de identificar incumplimientos, no el efecto de un seguimiento.

## Uso de inteligencia artificial

En cumplimiento de las normas de integridad académica de la UNAB, el equipo declara que usó herramientas de IA generativa como apoyo, entre ellas Claude (Anthropic): escritura y depuración de código, revisión de la reproducibilidad, organización del repositorio y redacción. Las herramientas no aportaron datos. El equipo revisó y validó todos los resultados y asume la responsabilidad por el contenido. Las declaraciones completas están en la sección 6.2 del notebook de S1, la sección 9.2 del notebook de S2, la sección 7.1 del notebook de la Formativa 2, la sección 11.2 del notebook de S3 y en cada informe.

## Flujo de trabajo

Cada cambio se hace en una rama propia y entra a `main` mediante un pull request revisado por el equipo. Los pendientes se registran como issues.

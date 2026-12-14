<!--
Informe de la Sumativa 3 (Fase 4). El texto se edita SOLO aquí; el PDF lo arma
S3/docs/generar_informe.py, que reutiliza el generador de S1 a través del de S2.
Sintaxis: la misma de los informes de S1 y S2 (# y ##, > guía, «Tabla: …», ![pie](ruta){fracción},
{{REPO}} y {{COMMIT}}). Las rutas de las figuras son relativas a la raíz del repositorio y
corresponden a las que genera el notebook S3/Fase4_Riesgo_Crediticio_UCI_01.ipynb.
Cada cifra sale de una salida del notebook o de un archivo de S3/resultados/ (cifras_S3.json);
la sección del notebook va indicada como §.
-->

# 1. Objetivo, continuidad y diagnóstico metodológico

> Cierre del proyecto: S1 identificó la evidencia, S2 la validó y S3 modela, evalúa y apoya decisiones. Notebook `S3/Fase4_Riesgo_Crediticio_UCI_01.ipynb`, §0–§2.

La pregunta del proyecto es qué señales de comportamiento de pago y del perfil del cliente anticipan el incumplimiento del mes siguiente y cómo usarlas para priorizar la cobranza preventiva. S1 encontró que el atraso de septiembre multiplica el riesgo (RR = 3,64) y que quienes incumplen tienen un límite menor; S2 validó ambos hallazgos con bootstrap, permutación y Monte Carlo y dejó en `S2/parametros_validados.json` los insumos para esta fase; la Formativa 2 ajustó un primer modelo logístico. Se usa la misma base (`UCI_Credit_Card.csv`, 30.000 clientes, 22,12 % de incumplimiento; Yeh y Lien, 2009), verificada por su huella SHA-256, y el notebook comprueba que las tablas de S1 conservan las huellas registradas por S2 y que diez magnitudes clave se reproducen exactamente (§2.1).

El diagnóstico previo fijó cinco decisiones. (1) La base **no tiene valores faltantes**: el criterio de imputación se aborda con un experimento controlado que no altera la base de modelamiento. (2) PAY_0 entra como **bloque de dos indicadoras** (= 1 y ≥ 2), porque su efecto no es lineal en los códigos y el código 1 es ambiguo (S2 §6.4); los códigos −2, −1 y 0, las facturas negativas y los pagos cero son datos válidos, no faltantes. (3) Los importes se transforman con logaritmo en lugar de winsorizarse, como recomendó S2 por su sensibilidad a extremos. (4) Hay una sola partición 70/30 estratificada (semilla 5012026, la misma de la Formativa 2) y todo lo que aprende de los datos (imputadores, escalado, selección, umbral) se ajusta solo con entrenamiento. (5) Como S1 y S2 exploraron la base completa, la prueba evalúa honestamente el procedimiento, pero **no es una validación externa**. El notebook se ejecutó dos veces desde un kernel nuevo, con 0 errores y tablas idénticas byte a byte (unos 8 min por ejecución; versiones en §11.3), y una celda de control comprueba que las 93 cifras citadas en su texto coinciden con los resultados (§10.4). Las cifras de este informe corresponden al commit `{{COMMIT}}`.

# 2. Valores faltantes e imputación

> Criterio 1 (21 pts). Notebook §3; tablas `calidad_recuperada.csv`, `imputacion_ols_coeficientes.csv`, `imputacion_comparacion_principal.csv` e `imputacion_sensibilidad.csv`.

El análisis de calidad de S1, verificado en la base, confirma 0 faltantes en las 25 columnas, sin ID ni filas duplicadas. Por eso la base real no se imputa y el mecanismo de pérdida no puede identificarse: MCAR, MAR y MNAR se distinguen comparando filas con y sin dato, y aquí no las hay (Rubin, 1976; Little y Rubin, 2019). Para evaluar las estrategias se diseñó un **experimento controlado** sobre PAY_AMT1, la variable de pago presente en todos los modelos y con predictores fuertes: 2 mecanismos × 3 porcentajes (5, 10 y 20 %), con una máscara única por escenario, compartida por todas las estrategias, y los valores verdaderos guardados para medir el error. En MCAR todos tienen la misma probabilidad de perder el dato; en MAR la probabilidad depende solo de predictores observados (atraso de septiembre y límite), nunca de *Y*. MNAR (que la pérdida dependa del propio pago) no es corregible por ninguna de las tres estrategias y solo se aborda con análisis de sensibilidad. LIMIT_BAL se descartó como variable del experimento porque es casi impredecible con las demás (R² = 0,06).

**Imputación por regresión lineal múltiple.** Se modeló log(1 + PAY_AMT1) con cuatro predictores elegidos por las correlaciones de S1, disponibilidad temporal y relevancia financiera: la factura de agosto (la que se paga en septiembre; ρ = 0,64), el pago de agosto (ρ = 0,51), el log del límite y el atraso de septiembre. *Y* no se usa. Con 18.847 casos completos de entrenamiento (MAR 10 %), R² = 0,610 (ajustado 0,610), MAE = 1,33 y RMSE = 2,00 en escala log; todos los coeficientes son significativos también con errores robustos HC3 (MacKinnon y White, 1985) y los VIF son ≤ 1,39. El diagnóstico rechaza la homocedasticidad (Breusch–Pagan, *p* < 0,001) y muestra residuos asimétricos (−0,97) por la masa de 5.249 pagos iguales a cero, que una recta no reproduce; no hay puntos influyentes (Cook máx. = 0,025). La retransformación exp(máx(η, 0)) − 1 garantiza pagos no negativos.

Tabla: Tres estrategias en el escenario principal (MAR 10 %, entrenamiento). MAE y RMSE frente al valor oculto, en escala log(1 + x); KS = distancia de Kolmogorov–Smirnov a la distribución original.

| Estrategia | n | DE log | r con factura ago. | MAE | RMSE | KS |
|---|---:|---:|---:|---:|---:|---:|
| Original (sin faltantes) | 21.000 | 3,255 | 0,687 | — | — | — |
| Eliminación de casos | 18.847 | 3,206 | 0,712 | — | — | 0,018 |
| Mediana (`SimpleImputer`) | 21.000 | 3,053 | 0,677 | 2,553 | 4,050 | 0,069 |
| Regresión múltiple | 21.000 | 3,134 | 0,717 | 1,905 | 2,641 | 0,031 |

La **mediana** se prefirió a la media porque PAY_AMT1 tiene asimetría ≈ 15 (la media es 2,7 veces la mediana), pero asigna el mismo valor a todos: reduce la dispersión, crea un pico artificial y diluye la correlación con la factura. La **regresión** reduce el error un 25 % en MAE y un 35 % en RMSE y preserva mejor la distribución; su costo es que, al imputar sin ruido, exagera la correlación con sus propios predictores (0,717 frente a 0,687). La **eliminación** conserva la forma de los observados, pero pierde 2.153 clientes que, bajo MAR, tienen más atraso (incumplen 34,8 % frente a 20,7 %). El orden regresión < mediana en error se mantiene en los seis escenarios (Figura 1). La base real sin imputar sigue siendo la base de modelamiento; la pertinencia del experimento con faltantes simulados queda sujeta a la confirmación del docente.

![Distribución de log(1 + PAY_AMT1) según la estrategia (MAR 10 %), valor imputado frente al oculto y MAE de imputación en los seis escenarios. Notebook §3.6.](S3/resultados/figuras/imputacion_comparacion.png){0.98}

# 3. Regresión logística: tres estrategias de especificación

> Criterio 2 (30 pts). Notebook §4–§5; tablas `matriz_seleccion_predictores.csv`, `stepwise_pasos.csv`, `bic_top10.csv`, `coeficientes_tres_modelos.csv` y `resumen_tres_modelos.csv`.

El modelo es logit(*p*) = β0 + Σ βj xj, estimado por máxima verosimilitud; e^βj^ es el *odds ratio* (OR), que multiplica las chances *p*/(1 − *p*) y no la probabilidad. Por ejemplo, para un cliente de referencia con *p* = 0,14, un OR de 9,1 lleva la probabilidad a 0,60: un riesgo relativo de 4,3 y +46 puntos porcentuales. Se consideraron 12 bloques candidatos: PAY_0 (dos indicadoras), PAY_2 ≥ 2, PAY_3 ≥ 2, log límite, log pago de septiembre y de agosto, log con signo de la factura, utilización del cupo, edad, sexo, educación (tres indicadoras) y estado civil (dos); las continuas se estandarizaron con la media y la DE de entrenamiento, de modo que su OR es «por DE». El **modelo 1** reproduce la especificación de la Formativa 2, fundada en S1–S2. El **modelo 2** es una selección **stepwise bidireccional** desde el modelo nulo, con contrastes de razón de verosimilitudes por bloque, entrada si *p* < 0,05 y salida si *p* > 0,10. El **modelo 3** evalúa los 2.048 modelos que contienen el bloque PAY_0 y elige el de **menor BIC** = −2ℓ + *k* log *n*; a diferencia del stepwise, no depende del camino ni de valores *p*, y penaliza cada parámetro con log 21.000 ≈ 9,95 frente a 2 en AIC = −2ℓ + 2 *k*.

Tabla: Comparación de los tres modelos (entrenamiento, n = 21.000). Todos convergen (6–7 iteraciones) sin separación; OR con IC 95 % de Wald.

| Indicador | Modelo 1 (S1–S2) | Modelo 2 (stepwise) | Modelo 3 (BIC) |
|---|---:|---:|---:|
| Parámetros / log-verosimilitud | 6 / −9.315,4 | 14 / −9.179,6 | 11 / −9.191,2 |
| AIC / BIC | 18.642,8 / 18.690,5 | **18.387,2** / 18.498,5 | 18.404,4 / **18.491,9** |
| Pseudo R² de McFadden | 0,161 | 0,173 | 0,172 |
| OR PAY_0 ≥ 2 | 9,13 [8,07; 10,33] | 8,74 [7,81; 9,79] | 8,63 [7,72; 9,65] |
| OR PAY_2 ≥ 2 / PAY_3 ≥ 2 | 1,63 / — | — / 2,09 | — / 2,21 |
| OR log límite (por DE) | 0,80 | 0,80 | 0,81 |
| OR log pago sep. (por DE) | 0,86 | 0,82 | 0,80 |
| Bloques adicionales | — | edad, sexo, educación, estado civil, pago ago. | edad, sexo, educación |

Los tres métodos coinciden en el núcleo: atraso de septiembre, **atraso de julio (PAY_3 ≥ 2), que desplaza al de agosto** en ambos métodos automáticos, límite y pago. Condicionado al atraso de septiembre y al de julio, el de agosto no agrega información. Los OR del núcleo son estables entre modelos (PAY_0 ≥ 2 entre 8,6 y 9,1; límite ≈ 0,80), así que la conclusión de S1–S2 no depende de la especificación. Las demográficas entran con efectos pequeños (OR 0,84–1,06), salvo la categoría «otros o no documentado» de educación (468 clientes; OR ≈ 0,28), que probablemente refleja codificación administrativa. La evidencia BIC está repartida: el mejor modelo concentra 33 % del peso y el segundo está a ΔBIC = 0,9 (Raftery, 1995). El stepwise tiene limitaciones conocidas: valores *p* optimistas tras la selección y fronteras inestables (Harrell, 2015). Los OR describen asociaciones condicionales en datos observacionales, no efectos causales.

# 4. Evaluación y elección del modelo final

> Notebook §6; tablas `metricas_tres_modelos.csv`, `validacion_cruzada.csv`, `decision_modelo_final.csv`, `umbral_prueba.csv` y `calibracion_deciles.csv`.

Las probabilidades salen del mismo objeto de statsmodels y las métricas, de scikit-learn. Con umbral 0,50 los modelos son conservadores: en prueba, accuracy ≈ 0,818 (la clase mayoritaria logra 0,779 con recall 0), precisión ≈ 0,68 y recall ≈ 0,34. Para ordenar la cartera, los modelos 2 y 3 superan levemente al 1 (Tabla 3, Figura 2), sin sobreajuste: entrenamiento y prueba difieren en menos de 0,007 de AUC.

Tabla: Desempeño en prueba (n = 9.000, umbral 0,50) y AUC de validación cruzada 5 × 2 en entrenamiento, repitiendo selección y escalado dentro de cada pliegue (media ± EE).

| Modelo | Accuracy | Precisión | Recall | F1 | Especif. | AUC | AP | AUC VC |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 (S1–S2) | 0,818 | 0,679 | 0,336 | 0,450 | 0,955 | 0,755 | 0,514 | 0,752 ± 0,0015 |
| 2 (stepwise) | 0,818 | 0,680 | 0,337 | 0,451 | 0,955 | 0,762 | 0,520 | 0,766 ± 0,0017 |
| 3 (BIC) | 0,818 | 0,677 | 0,340 | 0,452 | 0,954 | 0,760 | 0,518 | 0,764 ± 0,0016 |
| Clase mayoritaria | 0,779 | — | 0,000 | — | 1,000 | 0,500 | 0,221 | — |

**Regla de elección fijada de antemano y aplicada sin mirar la prueba:** mayor AUC de validación cruzada del *procedimiento completo* y, entre los modelos a menos de 1 EE de la mejor, el de menos parámetros (Hastie et al., 2009). El modelo 2 obtiene la mayor AUC (0,766); el umbral de 1 EE es 0,7645 y el modelo 3 queda justo por debajo (0,7637; diferencia pareada −0,0025, EE 0,0006). **El modelo final es el modelo 2 (stepwise)**, prácticamente equivalente al de BIC. Sin edad, sexo, educación ni estado civil la AUC de validación cruzada sería 0,763 (−0,0031): el costo de excluir las demográficas por razones de equidad sería bajo. El umbral que maximiza F1 en probabilidades fuera de pliegue es **0,26**; en prueba eleva el recall a 0,517 con precisión 0,520 (F1 0,519). La calibración es aceptable (Brier 0,139 frente a 0,172 de la línea base), pero Hosmer–Lemeshow la rechaza (Ĉ = 37,0; *p* < 0,001): el modelo sobrestima el decil más bajo (7,9 % frente a 6,8 %) y subestima el sexto (14,9 % frente a 19,6 %).

![Curvas ROC y precisión–recall en prueba, métricas con umbral 0,50 frente a la clase mayoritaria y distribución de probabilidades estimadas. Notebook §6.2.](S3/resultados/figuras/roc_pr_metricas.png){1.0}

# 5. Estabilidad de los coeficientes: bootstrap no paramétrico

> Criterio 3 (30 pts). Notebook §7; tablas `bootstrap_tabla_informe.csv`, `bootstrap_coeficientes.csv`, `bootstrap_error_montecarlo.csv` y `bootstrap_seleccion_stepwise.csv`.

Se remuestrearon los 21.000 clientes de entrenamiento **10.000 veces** con reemplazo y en cada remuestra se reajustó el modelo final con especificación y escala fijas (Efron y Tibshirani, 1993). Las **10.000 remuestras convergieron**: ninguna falló, ni por separación ni por matriz singular. Se calcularon los IC percentil y BCa (Efron, 1987), con la aceleración obtenida de un jackknife exacto de 21.000 reajustes y una implementación validada contra SciPy. El error Monte Carlo de los extremos es menor que 1 % de la amplitud del IC, y las medias y percentiles se estabilizan antes de 2.000 remuestras. Criterios fijados de antemano: **robusto** si el IC BCa excluye 0, menos de 1 % de las remuestras cambian de signo y el EE y el sesgo bootstrap coinciden con los de Wald (±10 %); **inestable** si el IC incluye 0 o hay ≥ 5 % de cambios de signo; **sensible** en otro caso.

Tabla: Modelo final: IC tradicional (Wald) y bootstrap BCa (B = 10.000) de β y del OR. Razón = EE bootstrap / EE Wald.

| Predictor | Coef. | IC trad. | IC boot. | OR | IC boot. OR | Razón | Estabilidad |
|---|---:|---:|---:|---:|---:|---:|---|
| PAY_0 = 1 | 0,645 | [0,534; 0,755] | [0,533; 0,754] | 1,91 | [1,70; 2,13] | 1,01 | Robusto |
| PAY_0 ≥ 2 | 2,168 | [2,055; 2,281] | [2,047; 2,281] | 8,74 | [7,75; 9,79] | 1,03 | Robusto |
| PAY_3 ≥ 2 | 0,736 | [0,628; 0,844] | [0,625; 0,842] | 2,09 | [1,87; 2,32] | 1,01 | Robusto |
| log pago sep. | −0,198 | [−0,239; −0,157] | [−0,241; −0,157] | 0,82 | [0,79; 0,85] | 1,02 | Robusto |
| log límite | −0,219 | [−0,258; −0,180] | [−0,259; −0,180] | 0,80 | [0,77; 0,84] | 1,02 | Robusto |
| log pago ago. | −0,056 | [−0,096; −0,016] | [−0,097; −0,016] | 0,95 | [0,91; 0,98] | 1,00 | Robusto |
| Edad | 0,055 | [0,013; 0,097] | [0,011; 0,097] | 1,06 | [1,01; 1,10] | 1,02 | Robusto |
| Mujer | −0,146 | [−0,221; −0,071] | [−0,223; −0,073] | 0,86 | [0,80; 0,93] | 0,99 | Robusto |
| Soltero/a | −0,170 | [−0,255; −0,085] | [−0,255; −0,084] | 0,84 | [0,78; 0,92] | 1,01 | Robusto |
| Civil: otros | −0,133 | [−0,456; 0,190] | [−0,478; 0,199] | 0,88 | [0,62; 1,22] | 1,05 | Inestable |
| Educ.: universidad | −0,026 | [−0,112; 0,060] | [−0,113; 0,057] | 0,97 | [0,89; 1,06] | 0,99 | Inestable |
| Educ.: secundaria | −0,109 | [−0,226; 0,007] | [−0,225; 0,010] | 0,90 | [0,80; 1,01] | 1,01 | Inestable |
| Educ.: otros | −1,265 | [−1,743; −0,786] | [−1,759; −0,803] | 0,28 | [0,17; 0,45] | 1,02 | Sensible |

La razón entre ambos EE está entre 0,99 y 1,05 en los 14 parámetros: con *n* = 21.000 la aproximación normal de Wald es fiable y los IC BCa casi coinciden con los tradicionales (Figura 3). Los diez parámetros robustos incluyen todo el comportamiento de pago. Las inestables son educación universitaria y secundaria (27 % y 3 % de cambios de signo) y estado civil «otros» (21 %). Este bootstrap mide la estabilidad del **modelo elegido**. La incertidumbre del **procedimiento de selección** se midió aparte: el stepwise repetido en 200 remuestras reproduce exactamente el modelo final solo en 31 % de los casos (29 modelos distintos). PAY_0, PAY_3, límite, pago de septiembre y educación entran siempre; sexo y estado civil, en 96–99 %; pago de agosto y edad, en ≈ 76 %. Los coeficientes del núcleo son estables; la frontera del modelo, no.

![Forest plot de los OR con IC 95 % de Wald y bootstrap BCa (B = 10.000), y amplitud de ambos intervalos en la escala de β. Notebook §7.4.](S3/resultados/figuras/bootstrap_forest.png){0.72}

# 6. Diagnóstico del modelo final

> Notebook §8; tablas `vif_modelo_final.csv`, `linealidad_logit.csv`, `influyentes_modelo_final.csv` y `sensibilidad_particion_agrupada.csv`.

**Multicolinealidad:** VIF ≤ 1,52 (Kutner et al., 2005). **Linealidad en el logit:** log límite y edad son lineales (contraste spline frente a lineal: *p* = 0,998 y 0,50). Los pagos no lo son: para el pago de septiembre, un spline cúbico mejora el ajuste (*p* = 0,002; Box–Tidwell *p* = 0,001), aunque BIC no lo justifica (ΔBIC = +7,8). La causa son los clientes con pago cero, más riesgosos que lo que proyecta la recta; una indicadora de pago cero tiene OR = 0,69, pero empeora el BIC y la AUC cambia menos de 0,001. Se conservó la especificación preespecificada y la no linealidad queda como limitación, porque explica parte de la descalibración. **Influencia:** la distancia de Cook máxima es 0,0041 (umbral 1) y excluir un cliente cambia un coeficiente como máximo 0,24 EE (jackknife exacto). Los casos de mayor influencia son incumplidores con probabilidad estimada ≈ 0,03, «sorpresas» y no errores de registro. Los clientes influyentes del jackknife de S2 pierden relevancia aquí (el mejor ubicado está en el rango 158 de Cook) porque la escala logarítmica neutraliza los extremos. No se eliminó ninguna observación. **Residuos:** los residuos agrupados quedan dentro de ±2 EE salvo en probabilidades intermedias, el mismo patrón de la calibración. **Sobreajuste e independencia:** la AUC es 0,768 en entrenamiento, 0,766 en validación cruzada y 0,762 en prueba; una validación agrupada que impide que un perfil idéntico quede a ambos lados da la misma AUC (0,765) que la no agrupada; cada fila es un cliente distinto.

# 7. Impacto de la imputación en el modelo final

> Criterio 4 (9 pts). Notebook §9; tablas `impacto_imputacion_principal.csv` e `impacto_imputacion_sensibilidad.csv`.

La especificación final se reajustó en los 6 escenarios con cada estrategia, manteniendo fijos la partición, las máscaras y la escala, y se evaluó en la **prueba común** (clientes evaluables por todas las estrategias), en la **cobertura operativa** de cada estrategia y en la **prueba completa original**.

Tabla: Impacto en el modelo final, escenario MAR 10 %. Coeficiente de log pago en escala común (EE ≈ 0,021).

| Indicador | Original | Eliminación | Mediana | Regresión |
|---|---:|---:|---:|---:|
| n entrenamiento / cobertura en prueba | 21.000 / 100 % | 18.847 / 89,7 % | 21.000 / 100 % | 21.000 / 100 % |
| β log pago sep. | −0,198 | −0,225 | −0,207 | −0,218 |
| AUC prueba común | 0,753 | 0,753 | 0,753 | 0,753 |
| AUC prueba completa original | 0,762 | 0,762 | 0,762 | 0,762 |

El tratamiento de los faltantes cambia poco los OR y casi nada la AUC (diferencias < 0,001 en todos los escenarios). Las diferencias relevantes son dos. (i) La **eliminación** deja sin puntaje al 10,3 % de la prueba, justamente a los clientes de mayor riesgo, y bajo MAR 20 % aleja el coeficiente a −0,237 (≈ 2 EE). (ii) La **mediana** atenúa el coeficiente a medida que crecen los faltantes (−0,172 con MCAR 20 %), el sesgo hacia cero típico del error de medición. La **regresión** se mantiene más cerca del original (−0,201 con MCAR 20 %) con cobertura completa. **Recomendación:** en la base actual, no imputar. Con datos futuros incompletos, imputar por regresión ajustada en entrenamiento, preferentemente múltiple (Rubin, 1987); usar la mediana solo con < 5 % de faltantes; evitar la eliminación en producción; y registrar el patrón de pérdida para evaluar MNAR.

# 8. Integración y decisión operativa

> Notebook §10; tablas `priorizacion_capacidad.csv`, `priorizacion_diferencia_bootstrap.csv` y `matriz_integracion.csv`.

Se comparó cuántos incumplimientos identifica cada estrategia si cobranza solo puede revisar *C* clientes, con las capacidades de S2 (3.130 y 6.818 sobre 30.000) escaladas a la prueba: *C* = 939 y *C* = 2.045. La regla escalonada de S2 revisa primero PAY_0 ≥ 2, luego PAY_0 = 1 y luego el resto; el modelo revisa los *C* clientes de mayor probabilidad. No se usan costos inventados.

Tabla: Incumplimientos identificados en prueba (1.991 en total) a igual capacidad; diferencia modelo − regla con IC 95 % bootstrap pareado (2.000 remuestras).

| Capacidad | Aleatoria | Regla por atraso (S2) | Modelo final | Diferencia [IC 95 %] |
|---|---:|---:|---:|---:|
| *C* = 939 | 207,7 (22,1 %) | 642,4 (68,4 %) | 637 (67,8 %) | −5,4 [−17,3; 17,6] |
| *C* = 2.045 | 452,4 (22,1 %) | 1.010,4 (49,4 %) | 1.041 (50,9 %) | +30,6 [13,7; 54,5] |

![Curva de ganancia en prueba: incumplimientos identificados según la fracción de cartera priorizada por el modelo final, la regla escalonada de S2 y el azar. Notebook §10.1.](S3/resultados/figuras/priorizacion_ganancia.png){0.62}

**Decisión.** Con capacidad para revisar solo a los clientes con atraso grave, la regla PAY_0 ≥ 2 es tan efectiva como el modelo y más transparente. Cuando la capacidad supera ese grupo, el modelo debe ordenar al resto: identifica 30,6 incumplimientos más (≈ 3 %) con el mismo esfuerzo, porque combina el historial de julio, los pagos y el límite en vez de elegir al azar dentro de los estratos (Figura 4). La matriz de integración del notebook (§10.2) conecta cada resultado: el atraso de S1 (RR 3,64), validado en S2, es en S3 un OR de 8,74 [7,75; 9,79], robusto, y es el primer filtro de cobranza; el límite (robusto en S2) es un OR de 0,80 por DE, pero lo fija el propio banco, por lo que no debe leerse como causa; los pagos (sensibles en escala original en S2) son estables en escala log, con rendimientos decrecientes; y las demográficas aportan poco y requieren revisión legal y de equidad antes de usarse en decisiones individuales.

# 9. Conclusiones y limitaciones

El ciclo S1 → S2 → S3 se cierra con un resultado consistente: **el atraso reciente y su persistencia son la señal dominante del incumplimiento**, y el límite y el monto pagado la moderan. Un modelo logístico de 14 parámetros, elegido por validación cruzada con una regla preespecificada, ordena la cartera con AUC 0,762 en prueba, coeficientes estables en 10.000 remuestras bootstrap y diagnósticos sin colinealidad, influencia ni sobreajuste. En la práctica, conviene una política escalonada: la regla de atraso cuando la capacidad es pequeña y el modelo cuando es mayor. Con faltantes futuros, la imputación por regresión preserva mejor los coeficientes y la cobertura que la mediana o la eliminación.

**Limitaciones.** (1) Datos de un banco, seis meses de 2005; la prueba no es una validación externa, porque S1–S2 usaron toda la base. (2) Asociaciones observacionales, no causales; el límite es una decisión del banco. (3) Calibración imperfecta y no linealidad del pago cerca de cero: antes de usar las probabilidades para provisiones habría que recalibrar con datos nuevos. (4) La selección es incierta en la periferia del modelo. (5) Sin costos reales, el umbral y la capacidad son decisiones de negocio. (6) El experimento de faltantes es simulado y está pendiente de confirmación por el docente. (7) Sexo y estado civil no deberían usarse para decisiones individuales sin una revisión legal y de equidad; el modelo sin demográficas pierde solo 0,003 de AUC.

# Referencias

- Efron, B. (1987). Better bootstrap confidence intervals. *Journal of the American Statistical Association, 82*(397), 171–185.
- Efron, B., & Tibshirani, R. J. (1993). *An introduction to the bootstrap*. Chapman & Hall.
- Harrell, F. E. (2015). *Regression modeling strategies* (2.ª ed.). Springer.
- Hastie, T., Tibshirani, R., & Friedman, J. (2009). *The elements of statistical learning* (2.ª ed.). Springer.
- Hosmer, D. W., Lemeshow, S., & Sturdivant, R. X. (2013). *Applied logistic regression* (3.ª ed.). Wiley.
- Kutner, M. H., Nachtsheim, C. J., Neter, J., & Li, W. (2005). *Applied linear statistical models* (5.ª ed.). McGraw-Hill.
- Little, R. J. A., & Rubin, D. B. (2019). *Statistical analysis with missing data* (3.ª ed.). Wiley.
- MacKinnon, J. G., & White, H. (1985). Some heteroskedasticity-consistent covariance matrix estimators with improved finite sample properties. *Journal of Econometrics, 29*(3), 305–325.
- Raftery, A. E. (1995). Bayesian model selection in social research. *Sociological Methodology, 25*, 111–163.
- Rubin, D. B. (1976). Inference and missing data. *Biometrika, 63*(3), 581–592.
- Rubin, D. B. (1987). *Multiple imputation for nonresponse in surveys*. Wiley.
- Yeh, I.-C., & Lien, C.-H. (2009). The comparisons of data mining techniques for the predictive accuracy of probability of default of credit card clients. *Expert Systems with Applications, 36*(2), 2473–2480.

**Declaración de uso de IA.** Se usó un asistente de IA (Claude, de Anthropic) para proponer la estructura del notebook, redactar código y borradores y revisar la coherencia entre cifras. El grupo es responsable de verificar y defender cada resultado; todas las cifras provienen de la ejecución del notebook en el repositorio {{REPO}}.

<!--
Informe de la Sumativa 3 (Fase 4). El texto se edita SOLO aquí; el PDF lo arma
S3/docs/generar_informe.py, que reutiliza el generador de S1 a través del de S2.
Sintaxis: la misma de los informes de S1 y S2 (# y ##, > guía, «Tabla: …», ![pie](ruta){fracción},
{{REPO}} y {{COMMIT}}). Las rutas de las figuras son relativas a la raíz del repositorio y
corresponden a las que genera el notebook S3/Fase4_Riesgo_Crediticio_UCI_01.ipynb.
Cada cifra sale de una salida del notebook o de un archivo de S3/resultados/ (cifras_S3.json);
la sección del notebook va indicada como §. El enlace al video se define en generar_informe.py (VIDEO).
Estructura pedida por la pauta: resumen ejecutivo, introducción, metodología integrada,
resultados integrados, discusión y conclusiones.
-->

# Resumen ejecutivo

**Qué se hizo.** Un banco necesita anticipar qué clientes de tarjeta de crédito no pagarán el mes siguiente, para priorizar la cobranza preventiva con una capacidad de revisión limitada. Con 30.000 clientes de Taiwán (2005; 22,12 % de incumplimiento), se convirtieron las señales que S1 identificó y S2 validó (atraso reciente, límite y pagos) en un modelo de regresión logística. Siguiendo la regla del curso, se simuló un 10 % de faltantes en el pago de septiembre y se imputó por regresión. Se compararon tres modelos y se midió la estabilidad del elegido con 10.000 remuestras bootstrap.

**Qué se encontró.**

- **El atraso es la señal dominante:** un atraso grave en septiembre multiplica por 8,6 las chances de incumplir, y uno en julio, por 2,1. Un límite y un pago mayores las reducen. Estos efectos son estables en el bootstrap.
- **El modelo ordena bien la cartera:** el modelo final (stepwise por AIC) tiene AUC 0,762 en prueba, sin sobreajuste. Con clases ponderadas detecta el 56 % de los incumplimientos (34 % sin ponderar), a cambio de más falsas alarmas.
- **La imputación no cambia las conclusiones** en los escenarios evaluados: con MCAR 10 %, los coeficientes principales se mueven menos de 0,1 EE respecto de la base completa.

**Qué decisión tomar.** Una política de cobranza escalonada. Si la capacidad alcanza solo para los clientes con atraso grave, basta la regla PAY_0 ≥ 2: rinde igual que el modelo y es más transparente. Con más capacidad, conviene que el modelo ordene al resto: con 2.045 revisiones identifica 33,6 incumplimientos más (IC 95 % [17,4; 57,8]) con el mismo esfuerzo.

# 1. Introducción

> Notebook `S3/Fase4_Riesgo_Crediticio_UCI_01.ipynb`, §0–§2.

La pregunta del proyecto es qué señales de comportamiento de pago y del perfil del cliente anticipan el incumplimiento del mes siguiente y cómo usarlas para priorizar la cobranza. Esta fase cierra el ciclo S1 → S2 → S3. S1 exploró y contrastó hipótesis (RR = 3,64 del atraso; límite menor en quienes incumplen). S2 validó esos resultados y dejó en `S2/parametros_validados.json` los parámetros, las correlaciones estables y las recomendaciones para esta fase. La Formativa 2 ajustó un primer modelo logístico.

Se usa la misma base de S1 y S2 (`UCI_Credit_Card.csv`; Yeh y Lien, 2009), verificada por su huella SHA-256. El notebook comprueba que las tablas de S1 conservan las huellas registradas por S2 y que diez magnitudes clave se reproducen exactamente (§2.1). Una matriz de trazabilidad conecta cada hallazgo de S1 con su validación en S2 y con la decisión que toma S3 (§2.2).

# 2. Metodología integrada

> Notebook §3–§8. Cada decisión responde a un hallazgo de S1 o a una recomendación de S2.

**Datos y partición.** Partición 70/30 estratificada por incumplimiento (semilla 5012026, la misma de la Formativa 2): 21.000 clientes de entrenamiento y 9.000 de prueba, ambos con 22,12 % de incumplimiento. Todo lo que aprende de los datos (imputador, escalado, selección, umbral) se ajusta solo con entrenamiento. La prueba evalúa el procedimiento, pero no es una validación externa (ver Alcances y limitaciones).

**Faltantes.** La base no tiene faltantes. Siguiendo la regla del curso, se borró al azar (MCAR) el 10 % del pago de septiembre (PAY_AMT1), guardando los valores originales. Se compararon tres estrategias: eliminación, mediana e imputación por regresión lineal con cuatro predictores elegidos por las correlaciones de S1. La estrategia elegida define el dataset de modelamiento. MAR y 5 % / 20 % de faltantes quedan como sensibilidad (Rubin, 1976; Little y Rubin, 2019).

**Variables.**

- PAY_0 entra como bloque de dos indicadoras (= 1 y ≥ 2), porque su efecto no es lineal en los códigos (S2).
- Los importes se transforman con logaritmo en lugar de winsorizarse, como recomendó S2, y las continuas se estandarizan con la media y la DE de entrenamiento: su OR es «por DE».
- Con las seis facturas el VIF llega a 19,3 (BILL_AMT2); con una sola factura, PAY_0 y PAY_2 queda bajo 2 (máximo 1,86). Por eso se usa una sola factura (§4.3).

**Tres modelos logísticos** (máxima verosimilitud; OR = e^β^):

- **Modelo 1:** las variables validadas en S1–S2, la especificación de la Formativa 2.
- **Modelo 2:** stepwise bidireccional por AIC, con bloques completos, desde el modelo nulo.
- **Modelo 3 (reducido):** el de menor BIC entre los 2.048 que contienen el bloque PAY_0.

**Elección y evaluación.**

- **Regla de elección, fijada de antemano:** mayor AUC en validación cruzada 5 × 2 del procedimiento completo y, entre los modelos a menos de 1 EE del mejor, el de menos parámetros (Hastie et al., 2009).
- **Desempeño:** matrices de confusión en entrenamiento y prueba; accuracy, precisión, recall y F1; ROC-AUC y, como análisis adicional, PR-AUC.
- **Clases ponderadas:** cada clase pesa n / (2 × tamaño de la clase), es decir, 2,26 para quienes incumplen y 0,64 para el resto.

**Estabilidad y diagnóstico.** Bootstrap no paramétrico de 10.000 remuestras del modelo final, con IC percentil y BCa (aceleración por jackknife exacto; Efron, 1987) comparados con los de Wald. El diagnóstico incluye VIF, linealidad en el logit (splines y Box–Tidwell), influencia (Cook, DFBETAs, jackknife), residuos, calibración y sobreajuste.

# 3. Resultados integrados

## 3.1 Valores faltantes e imputación

> Criterio 1 (21 pts). Notebook §3; tablas `imputacion_comparacion_principal.csv`, `imputacion_ols_coeficientes.csv` y `faltantes_PAY_AMT1_MCAR10.csv`.

El análisis de calidad de S1, verificado en la base, confirma 0 faltantes en las 25 columnas. Los códigos PAY −2, −1 y 0, las facturas negativas y los pagos cero son datos válidos, no faltantes. Se eligió PAY_AMT1 porque está en todos los modelos y es predecible; LIMIT_BAL se descartó porque es casi impredecible con las demás variables (R² = 0,06).

**Imputación por regresión.** Se modeló log(1 + PAY_AMT1) con cuatro predictores: la factura de agosto (la que se paga en septiembre; ρ = 0,64 en S1), el pago de agosto (ρ = 0,51), el log del límite y el atraso de septiembre. *Y* no se usa. Es una imputación **única** (un valor por faltante), no la imputación múltiple de Rubin, que genera varios datasets para propagar la incertidumbre. Con 18.927 casos completos de entrenamiento, R² = 0,591. Los coeficientes son significativos también con errores robustos HC3 (MacKinnon y White, 1985) y los VIF son ≤ 1,38. Se rechaza la homocedasticidad (Breusch–Pagan, *p* < 0,001) y los residuos son asimétricos (−0,865) por los 5.249 pagos iguales a cero; ningún punto es influyente (Cook máx. = 0,023).

Tabla: Tres estrategias en el escenario principal (MCAR 10 %, entrenamiento). MAE y RMSE frente al valor oculto, en escala log(1 + x); KS = distancia de Kolmogorov–Smirnov a la distribución original.

| Estrategia | n | DE log | r con factura ago. | MAE | RMSE | KS |
|---|---:|---:|---:|---:|---:|---:|
| Original (sin faltantes) | 21.000 | 3,255 | 0,687 | — | — | — |
| Eliminación de casos | 18.927 | 3,243 | 0,689 | — | — | 0,002 |
| Mediana (`SimpleImputer`) | 21.000 | 3,093 | 0,648 | 2,22 | 3,56 | 0,051 |
| Regresión múltiple | 21.000 | 3,173 | 0,702 | 1,40 | 2,14 | 0,017 |

La **mediana** reduce la dispersión, crea un pico artificial y diluye la correlación con la factura. La **regresión** tiene el menor error (MAE 1,40 frente a 2,22) y preserva mejor la distribución, aunque exagera levemente la correlación con sus predictores (0,702 frente a 0,687). La **eliminación** no sesga bajo MCAR, pero pierde 2.073 clientes de entrenamiento y no podría puntuar a 960 de prueba.

**Decisión.** Con la regla fijada (cobertura completa y menor error), el dataset de modelamiento usa la **imputación por regresión**: 3.033 valores imputados, 2.073 en entrenamiento y 960 en prueba (Figura 1).

![Escenario principal MCAR 10 %: distribución de log(1 + PAY_AMT1) según la estrategia, valor imputado frente al oculto y MAE de imputación en los seis escenarios de sensibilidad. Notebook §3.6.](S3/resultados/figuras/imputacion_comparacion.png){0.98}

## 3.2 Tres modelos de regresión logística

> Criterio 2 (30 pts). Notebook §4–§5; tablas `matriz_seleccion_predictores.csv`, `stepwise_pasos.csv`, `bic_top10.csv` y `coeficientes_tres_modelos.csv`.

Se consideraron 12 bloques candidatos: atraso de septiembre, agosto y julio; límite; pagos de septiembre y agosto; factura; utilización del cupo; edad; sexo; educación y estado civil. El OR multiplica las chances *p*/(1 − *p*), no la probabilidad. Para un cliente de referencia con *p* = 0,14, un OR de 9 lleva la probabilidad a ≈ 0,59: un riesgo relativo de 4,2 y +45 puntos porcentuales.

Tabla: Comparación de los tres modelos (entrenamiento, n = 21.000). Todos convergen (6–7 iteraciones) sin separación.

| Indicador | Modelo 1 (S1–S2) | Modelo 2 (stepwise AIC) | Modelo 3 (BIC, reducido) |
|---|---:|---:|---:|
| Parámetros / log-verosimilitud | 6 / −9.316,8 | 15 / −9.182,4 | 11 / −9.195,3 |
| AIC / BIC | 18.645,6 / 18.693,3 | **18.394,9** / 18.514,1 | 18.412,7 / **18.500,2** |
| Pseudo R² de McFadden | 0,160 | 0,173 | 0,171 |
| OR PAY_0 ≥ 2 [IC 95 % Wald] | 9,02 [7,98; 10,21] | 8,61 [7,68; 9,65] | 8,61 [7,70; 9,64] |
| OR PAY_2 ≥ 2 / PAY_3 ≥ 2 | 1,66 / — | — / 2,07 | — / 2,22 |
| OR log límite (por DE) | 0,80 | 0,81 | 0,81 |
| OR log pago sep. (por DE) | 0,86 | 0,82 | 0,81 |
| Bloques adicionales | — | edad, sexo, educación, estado civil, pago ago. y utilización | edad, sexo y educación |

Los tres métodos coinciden en el núcleo: atraso de septiembre, **atraso de julio (PAY_3 ≥ 2), que desplaza al de agosto** en los dos métodos automáticos, límite y pago. Condicionado al atraso de septiembre y al de julio, el de agosto no agrega información. Los OR del núcleo son estables entre modelos (PAY_0 ≥ 2 entre 8,6 y 9,0; límite ≈ 0,81), así que la conclusión de S1–S2 no depende de la especificación. Las demográficas entran con efectos pequeños (OR 0,84–1,06), salvo la categoría «otros o no documentado» de educación (468 clientes; OR ≈ 0,28), que probablemente refleja codificación administrativa.

El stepwise por AIC llegó al mismo modelo que el mínimo AIC global. Su último bloque, la utilización, mejora el AIC en solo 0,5 (*p* = 0,11). BIC penaliza más (log 21.000 ≈ 9,95 por parámetro, frente a 2 en AIC) y deja un modelo reducido de 11 parámetros, aunque con evidencia repartida: el mejor modelo concentra 32 % del peso BIC (Raftery, 1995). Los OR describen asociaciones condicionales en datos observacionales, no efectos causales.

## 3.3 Evaluación y elección del modelo final

> Notebook §6; tablas `metricas_tres_modelos.csv`, `metricas_ponderadas.csv`, `validacion_cruzada.csv`, `decision_modelo_final.csv` y `calibracion_deciles.csv`.

Tabla: Desempeño en prueba (n = 9.000). AUC de validación cruzada 5 × 2 en entrenamiento, repitiendo selección y escalado en cada pliegue (la imputación, que no usa *Y*, se ajustó una vez con todo el entrenamiento). Recall sin ponderar con umbral 0,50; las cuatro últimas columnas, con clases ponderadas (peso 2,26) y umbral 0,50.

| Modelo | ROC-AUC | PR-AUC | AUC VC | Recall | Recall pond. | Precisión pond. | F1 pond. | Accuracy pond. |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 (S1–S2) | 0,755 | 0,514 | 0,752 | 0,334 | 0,538 | 0,503 | 0,520 | 0,780 |
| 2 (stepwise AIC) | 0,762 | 0,518 | 0,766 | 0,337 | 0,560 | 0,476 | 0,514 | 0,766 |
| 3 (BIC) | 0,760 | 0,517 | 0,763 | 0,342 | 0,553 | 0,483 | 0,515 | 0,770 |
| Clase mayoritaria | 0,500 | 0,221 | — | 0,000 | — | — | — | 0,779 |

**Elección.** El modelo 2 tiene la mayor AUC de validación cruzada (0,766) y el umbral de 1 EE es 0,764. El modelo 3 (0,763) queda justo por debajo: su diferencia pareada es −0,0027 (EE 0,0006). **El modelo final es el modelo 2 (stepwise por AIC, 15 parámetros)**, prácticamente equivalente al reducido. La proximidad entre las AUC de entrenamiento (0,767), validación cruzada (0,766) y prueba (0,762) no muestra indicios relevantes de sobreajuste bajo este esquema de evaluación. La imputación no se reajustó dentro de cada pliegue; como no usa *Y* y la AUC en prueba es la misma con la base sin faltantes (0,762; §3.6), su efecto sobre la validación cruzada es despreciable. Sin edad, sexo, educación ni estado civil, la AUC de validación cruzada sería 0,763 (−0,0029): excluir las demográficas por equidad costaría poco.

**Clasificación.** Con umbral 0,50, los modelos sin ponderar casi no superan a la clase mayoritaria en accuracy (≈ 0,818 frente a 0,779) y detectan un tercio de los incumplimientos. **Con clases ponderadas** (Figura 2), el modelo final detecta en prueba 1.114 de los 1.991 incumplimientos (recall 0,560) con precisión 0,476: uno de cada dos alertados incumple. A cambio, los falsos positivos suben de 324 a 1.226.

La ponderación desplaza el intercepto en +1,23 y cambia las pendientes como máximo en 0,059, por lo que la interpretación de los OR no cambia. Su efecto es comparable a bajar el umbral del modelo sin ponderar a 0,24 (máximo F1 en validación interna; recall 0,538). La calibración del modelo sin ponderar es aceptable (Brier 0,139 frente a 0,172 de la línea base). Hosmer–Lemeshow la rechaza (Ĉ = 35,6; *p* < 0,001), porque el modelo subestima el decil 6 (15,0 % frente a 19,1 %).

![Matrices de confusión de los tres modelos con clases ponderadas (peso 2,26) y umbral 0,50, en entrenamiento (arriba) y prueba (abajo). Notebook §6.6.](S3/resultados/figuras/matrices_confusion_ponderadas.png){0.72}

![Curvas ROC y precisión–recall en prueba, métricas con umbral 0,50 frente a la clase mayoritaria y distribución de las probabilidades estimadas. Notebook §6.2.](S3/resultados/figuras/roc_pr_metricas.png){1.0}

## 3.4 Estabilidad de los coeficientes: bootstrap

> Criterio 3 (30 pts). Notebook §7; tablas `bootstrap_tabla_informe.csv`, `bootstrap_coeficientes.csv`, `bootstrap_error_montecarlo.csv` y `bootstrap_seleccion_stepwise.csv`.

Se remuestrearon los 21.000 clientes de entrenamiento **10.000 veces** con reemplazo, y en cada remuestra se reajustó el modelo final con especificación y escala fijas (Efron y Tibshirani, 1993). Las **10.000 remuestras convergieron**: ninguna falló por separación ni por matriz singular. El error Monte Carlo de los extremos es como máximo 1 % de la amplitud del IC.

Los criterios se fijaron de antemano:
- **robusto:** el IC BCa excluye 0, menos de 1 % de las remuestras cambian de signo, y el EE y el sesgo bootstrap coinciden con los de Wald (±10 %);
- **inestable:** el IC incluye 0 o hay ≥ 5 % de cambios de signo;
- **sensible:** cualquier otro caso.

Tabla: Modelo final: IC tradicional (Wald) y bootstrap BCa (B = 10.000) de β y del OR. Razón = EE bootstrap / EE Wald.

| Predictor | Coef. | IC trad. | IC boot. | OR | IC boot. OR | Razón | Estabilidad |
|---|---:|---:|---:|---:|---:|---:|---|
| PAY_0 ≥ 2 | 2,153 | [2,038; 2,267] | [2,031; 2,265] | 8,61 | [7,62; 9,64] | 1,03 | Robusto |
| PAY_3 ≥ 2 | 0,728 | [0,620; 0,837] | [0,616; 0,836] | 2,07 | [1,85; 2,31] | 1,01 | Robusto |
| PAY_0 = 1 | 0,648 | [0,536; 0,759] | [0,536; 0,760] | 1,91 | [1,71; 2,14] | 1,01 | Robusto |
| log límite | −0,206 | [−0,249; −0,164] | [−0,250; −0,163] | 0,81 | [0,78; 0,85] | 1,03 | Robusto |
| log pago sep. | −0,197 | [−0,239; −0,155] | [−0,240; −0,155] | 0,82 | [0,79; 0,86] | 1,02 | Robusto |
| Soltero/a | −0,172 | [−0,257; −0,087] | [−0,257; −0,085] | 0,84 | [0,77; 0,92] | 1,01 | Robusto |
| Mujer | −0,142 | [−0,217; −0,066] | [−0,220; −0,069] | 0,87 | [0,80; 0,93] | 0,99 | Robusto |
| log pago ago. | −0,064 | [−0,106; −0,023] | [−0,106; −0,023] | 0,94 | [0,90; 0,98] | 1,00 | Robusto |
| Edad | 0,055 | [0,013; 0,097] | [0,011; 0,097] | 1,06 | [1,01; 1,10] | 1,02 | Robusto |
| Educ.: otros | −1,279 | [−1,759; −0,800] | [−1,773; −0,817] | 0,28 | [0,17; 0,44] | 1,02 | Sensible |
| Civil: otros | −0,136 | [−0,459; 0,187] | [−0,481; 0,194] | 0,87 | [0,62; 1,21] | 1,05 | Inestable |
| Educ.: secundaria | −0,117 | [−0,234; 0,000] | [−0,233; 0,004] | 0,89 | [0,79; 1,00] | 1,01 | Inestable |
| Utilización | 0,035 | [−0,008; 0,078] | [−0,010; 0,078] | 1,04 | [0,99; 1,08] | 1,01 | Inestable |
| Educ.: universidad | −0,032 | [−0,119; 0,054] | [−0,119; 0,051] | 0,97 | [0,89; 1,05] | 0,99 | Inestable |

La razón entre el EE bootstrap y el de Wald está entre 0,99 y 1,05: con *n* = 21.000 la aproximación normal es fiable y los IC BCa casi coinciden con los tradicionales (Figura 3). Diez de los 15 parámetros son robustos: los nueve predictores marcados en la tabla, que incluyen todo el comportamiento de pago, y el intercepto. Son inestables:
- educación universitaria y secundaria (23 % y 3 % de cambios de signo);
- estado civil «otros» (20 %);
- la utilización (6 %), el último bloque que admitió el AIC.

Este bootstrap mide la estabilidad del **modelo elegido**. La incertidumbre del **procedimiento de selección** se midió aparte: el stepwise repetido en 200 remuestras reproduce el modelo final exacto en 17 % de los casos. PAY_0, PAY_3, límite, pago de septiembre, sexo y educación entran siempre; la utilización, en 64 %. Los coeficientes del núcleo son estables; la frontera del modelo, no.

![Forest plot de los OR con IC 95 % de Wald y bootstrap BCa (B = 10.000), y amplitud de ambos intervalos en la escala de β. Notebook §7.4.](S3/resultados/figuras/bootstrap_forest.png){0.60}

## 3.5 Diagnóstico del modelo final

> Notebook §8; tablas `vif_modelo_final.csv`, `linealidad_logit.csv`, `influyentes_modelo_final.csv` y `sensibilidad_particion_agrupada.csv`.

- **Multicolinealidad:** en el modelo final, VIF ≤ 1,57 (Kutner et al., 2005). Es otro cálculo que el de la Metodología (máximo 1,86): aquel usa las variables originales con una sola factura; este, los predictores transformados del modelo final.
- **Linealidad en el logit:** log límite y edad son lineales (*p* = 0,985 y 0,48). Los pagos no: para el de septiembre, un spline mejora el ajuste (Box–Tidwell *p* = 0,002), aunque BIC no lo justifica (ΔBIC = +5,6). La causa son los clientes con pago cero; queda como limitación y explica parte de la descalibración.
- **Influencia:** la distancia de Cook máxima es 0,0039 y excluir un cliente cambia un coeficiente como máximo en 0,24 EE (jackknife exacto). Los casos más influyentes son incumplidores con probabilidad estimada baja: «sorpresas», no errores de registro. Los influyentes de S2 pierden relevancia (el mejor ubicado está en el rango 96 de Cook) porque la escala logarítmica neutraliza los extremos. No se eliminó ninguna observación.
- **Residuos:** los residuos agrupados quedan dentro de ±2 EE salvo en probabilidades intermedias, el mismo patrón de la calibración.
- **Independencia:** una validación agrupada por perfil da la misma AUC (0,765) que la no agrupada.

## 3.6 Impacto de la imputación en el modelo final

> Criterio 4 (9 pts). Notebook §9; tablas `impacto_imputacion_principal.csv` e `impacto_imputacion_sensibilidad.csv`.

La especificación final se reajustó con los datasets de las tres estrategias y con la base original, manteniendo fijos la partición, las máscaras y la escala. Se evaluó en la prueba común, con los clientes que todas las estrategias pueden puntuar.

Tabla: Impacto en el modelo final, escenario MCAR 10 % (datasets A, B y C). Coeficiente de log pago en escala común (EE ≈ 0,021).

| Indicador | Original | A: eliminación | B: mediana | C: regresión |
|---|---:|---:|---:|---:|
| n entrenamiento / cobertura en prueba | 21.000 / 100,0 % | 18.927 / 89,3 % | 21.000 / 100,0 % | 21.000 / 100,0 % |
| β log pago sep. | −0,199 | −0,205 | −0,183 | −0,197 |
| OR PAY_0 ≥ 2 [IC 95 %] | 8,63 [7,70; 9,67] | 8,69 [7,70; 9,79] | 8,80 [7,85; 9,86] | 8,61 [7,68; 9,65] |
| OR log pago sep. [IC 95 %] | 0,82 [0,79; 0,85] | 0,81 [0,78; 0,85] | 0,83 [0,80; 0,87] | 0,82 [0,79; 0,86] |
| AUC prueba común | 0,759 | 0,759 | 0,758 | 0,759 |
| Accuracy prueba común | 0,819 | 0,819 | 0,820 | 0,819 |
| AUC prueba completa original | 0,762 | 0,762 | 0,762 | 0,762 |

Con MCAR 10 %, la regresión deja el coeficiente del pago a 0,05 EE del original, y la eliminación, a 0,3 EE. La mediana lo atenúa (≈ 0,8 EE), y con MCAR 20 % llega a −0,171, el sesgo hacia cero típico del error de medición. La AUC casi no cambia: las estrategias difieren como máximo en 0,0014 en los seis escenarios. La diferencia práctica es la cobertura: la eliminación deja sin puntaje al 10,7 % de la prueba. Bajo MAR 20 %, además, aleja el coeficiente a −0,240 (≈ 2 EE). **Conclusión:** en los escenarios evaluados, la estrategia no cambia el desempeño predictivo y, con MCAR, tampoco los coeficientes principales; los coeficientes sí son sensibles al mecanismo de pérdida (eliminación bajo MAR 20 %). La regresión es la recomendada.

## 3.7 Decisión operativa a igual capacidad

> Notebook §10; tablas `priorizacion_capacidad.csv`, `priorizacion_diferencia_bootstrap.csv` y `matriz_integracion.csv`.

Se comparó cuántos incumplimientos identifica cada estrategia si cobranza solo puede revisar *C* clientes. Se usaron las capacidades de S2 (3.130 y 6.818 sobre 30.000) escaladas a la prueba: *C* = 939 y *C* = 2.045. La regla escalonada de S2 revisa primero PAY_0 ≥ 2, luego PAY_0 = 1 y luego el resto. No se usan costos inventados.

Tabla: Incumplimientos identificados en prueba (1.991 en total) a igual capacidad; diferencia modelo − regla con IC 95 % bootstrap pareado (2.000 remuestras).

| Capacidad | Aleatoria | Regla por atraso (S2) | Modelo final | Diferencia [IC 95 %] |
|---|---:|---:|---:|---:|
| *C* = 939 | 207,7 (22,1 %) | 642,4 (68,4 %) | 639 (68,1 %) | −3,4 [−16,1; 15,2] |
| *C* = 2.045 | 452,4 (22,1 %) | 1.010,4 (49,4 %) | 1.044 (51,1 %) | +33,6 [17,4; 57,8] |

![Curva de ganancia en prueba: incumplimientos identificados según la fracción de cartera priorizada por el modelo final, la regla escalonada de S2 y el azar. Notebook §10.1.](S3/resultados/figuras/priorizacion_ganancia.png){0.50}

# 4. Discusión

**Cómo cada fase informó la siguiente.**

- **Atraso de septiembre:** S1 lo identificó (RR 3,64) y S2 lo validó como robusto. En S3 tiene un OR de 8,61 (IC BCa [7,62; 9,64]; el de Wald de la Tabla 2 es casi igual), robusto en el bootstrap.
- **Límite:** robusto en S2. En S3 tiene un OR de 0,81 por DE, pero lo fija el propio banco, así que no debe leerse como causa.
- **Pagos:** sensibles a los extremos en S2. Por eso se usaron en escala log, donde son estables.
- **Correlaciones de S1:** guiaron los predictores de la imputación.
- **Recomendaciones de S2:** las capacidades, la regla escalonada y la codificación de PAY_0 por gravedad vienen de ahí.

Ningún resultado de S3 contradice a S1 o S2. Lo que S3 agrega es la combinación de señales y su incertidumbre: el atraso de julio desplaza al de agosto, y la frontera del modelo es inestable aunque el núcleo no lo sea.

**Alcances y limitaciones.**

- Datos de un banco y seis meses de 2005. La prueba no es una validación externa, porque S1 y S2 usaron toda la base.
- Los faltantes son simulados (MCAR, por la regla del curso), así que no prueban qué ocurriría con faltantes reales MAR o MNAR.
- Son asociaciones observacionales, no efectos causales.
- La calibración es imperfecta y el pago no es lineal cerca de cero: antes de usar las probabilidades para provisiones habría que recalibrar con datos nuevos.
- La selección es incierta en la periferia del modelo.
- Sin costos reales, el umbral, la ponderación y la capacidad son decisiones de negocio.
- Sexo y estado civil no deberían usarse para decisiones individuales sin una revisión legal y de equidad; excluirlos cuesta poco (§3.3).

# 5. Conclusiones y recomendaciones

- **El atraso reciente y su persistencia son la señal dominante del incumplimiento**; el límite y el monto pagado la moderan. El resultado de S1, validado en S2, se sostiene en un modelo multivariado con coeficientes estables.
- **Modelo recomendado:** logística de 15 parámetros elegida por validación cruzada (AUC 0,762 en prueba), con clases ponderadas para clasificar (recall 0,560). Si se prefiere un modelo más simple, el reducido por BIC (11 parámetros) rinde prácticamente igual.
- **Política de cobranza escalonada:** con capacidad pequeña, la regla PAY_0 ≥ 2, más transparente e igual de efectiva; con más capacidad, el modelo para ordenar al resto (+33,6 incumplimientos con *C* = 2.045).
- **Datos incompletos:** imputar por regresión ajustada en entrenamiento y, en producción, pasar a imputación múltiple (varios datasets imputados con ruido, combinados con las reglas de Rubin, 1987) para propagar la incertidumbre de los faltantes. Evitar la eliminación en producción y registrar el patrón de pérdida.
- **Próximos pasos:** validar con otra cartera o período, modelar el pago cero con un término propio y recalibrar, incorporar los costos reales de cada error para fijar el umbral y revisar la equidad antes de usar variables demográficas.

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

**Declaración de uso de IA.** Conforme a las normas de integridad académica de la UNAB, el equipo usó IA generativa, entre ellas Claude (Anthropic), para proponer la estructura del notebook, redactar código y borradores y revisar la coherencia entre cifras. Las herramientas no aportaron datos ni resultados: todas las cifras provienen de la ejecución del notebook en el repositorio {{REPO}} (commit `{{COMMIT}}`). El equipo validó los procedimientos y es responsable de cada resultado.

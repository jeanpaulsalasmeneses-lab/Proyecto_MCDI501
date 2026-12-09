<!--
Informe de la Sumativa 2 (Fase 3). El texto se edita SOLO aquí; el PDF lo arma
S2/docs/generar_informe.py, que reutiliza el formato del generador de S1.
Sintaxis: la misma del informe de S1 (# y ##, > guía, «Tabla: …», ![pie](ruta){fracción},
10^−178^ para exponentes, {{REPO}} y {{COMMIT}}). Las rutas de las figuras son relativas a la
raíz del repositorio.
Cada cifra sale de una salida del notebook S2/Fase3_Riesgo_Crediticio_UCI_01.ipynb o de un
archivo de S2/resultados/; la sección del notebook va indicada como §.
-->

# 1. Objetivo, datos y método

> Validación computacional de los resultados inferenciales de la Sumativa 1 (S1) y preparación de insumos para la Sumativa 3 (S3).

La pregunta del proyecto es qué señales financieras y de comportamiento de pago se asocian con el incumplimiento del mes siguiente y cómo pueden orientar un seguimiento preventivo bajo incertidumbre. S1 respondió con intervalos de confianza (IC) clásicos, un contraste de Welch para el límite de crédito, un contraste chi-cuadrado para el atraso de septiembre y correlaciones (Grupo 7, 2026). Esta fase verifica esos resultados con remuestreo, simulación y análisis de robustez, sin modificar la base: se usa solo `UCI_Credit_Card.csv` (30.000 clientes, 25 columnas; Yeh, 2009), con la misma huella SHA-256 que en S1, y cualquier tratamiento alternativo (winsorización, exclusiones, otro umbral) se evalúa como **escenario**, nunca como reemplazo.

El notebook `S2/Fase3_Riesgo_Crediticio_UCI_01.ipynb` lee los resultados de S1 desde `S1/resultados_consolidado/` y comprueba 34 de ellos antes de validarlos (§1). La unidad de remuestreo es el cliente. Se usan 10.000 remuestras bootstrap, 10.000 permutaciones y 20.000 iteraciones Monte Carlo, con semilla base 5012026 y una corriente de números aleatorios por sección. El notebook se ejecutó completo desde un kernel nuevo (`jupyter nbconvert --execute`) en unos 90 s, con 317 MB de memoria máxima; dos ejecuciones en el mismo equipo produjeron tablas idénticas byte a byte, y entre Windows y Linux las tablas difieren solo por redondeo (< 10^−11^): los resultados son numéricamente reproducibles. Las cifras de este informe corresponden al commit `{{COMMIT}}` del repositorio indicado en la portada.

# 2. Validación bootstrap de los intervalos de confianza

> Criterio 1 (18 pts). Notebook §2; tablas `bootstrap_parametros.csv` y `tabla_comparativa_ic.csv`; distribuciones bootstrap en la figura `bootstrap_parametros.png`.

Para cada media y para la tasa de incumplimiento se remuestrearon los 30.000 clientes con reemplazo y se calcularon el IC percentil y el IC BCa (*bias-corrected and accelerated*), que corrige el sesgo mediano (z0) y la asimetría mediante una aceleración estimada por jackknife (Efron, 1987; Efron y Tibshirani, 1993). La implementación coincide con la de SciPy (Virtanen et al., 2020) hasta 1,1 × 10^−14^ del ancho del intervalo cuando ambas usan las mismas remuestras (§2.3). Como los extremos bootstrap son cuantiles simulados, se estimó también su error Monte Carlo, para distinguir diferencias reales de ruido de simulación.

Tabla: IC 95 % de S1 frente a los IC bootstrap (B = 10.000). Razón EE = EE bootstrap / EE S1; Desplaz. = mayor desplazamiento de un límite BCa, en % del ancho clásico.

| Parámetro | Estimación S1 | IC clásico S1 | IC BCa | Razón EE | Desplaz. (%) |
|---|---:|---:|---:|---:|---:|
| Límite medio (NT$) | 167.484 | [166.016; 168.953] | [165.994; 168.940] | 0,999 | 0,76 |
| Edad media (años) | 35,49 | [35,38; 35,59] | [35,38; 35,59] | 0,993 | 0,86 |
| Factura media sep. (NT$) | 51.223 | [50.390; 52.057] | [50.406; 52.046] | 0,993 | 0,97 |
| Pago medio sep. (NT$) | 5.664 | [5.476; 5.851] | [5.485; 5.860] | 0,999 | 2,45 |
| Tasa de incumplimiento | 22,12 % | [21,65 %; 22,59 %] | [21,65 %; 22,58 %] | 0,989 | 0,67 |

El error estándar bootstrap reproduce el clásico (razón 0,989–0,999; Figura 1), el sesgo es despreciable (≤ 0,005 EE) y los IC tienen el mismo ancho (razón BCa/clásico 0,984–1,003). En cuatro parámetros, el desplazamiento de los límites (0,67 %–0,97 % del ancho) es del orden del error Monte Carlo de los extremos (0,65 %–0,75 %): es ruido de simulación. La excepción sistemática es el **pago medio**: su IC BCa se corre hacia la derecha un 2,45 % del ancho (unos 3,4 errores Monte Carlo) y deja de ser simétrico (razón 1,10), porque la variable es muy asimétrica (coeficiente 14,67; aceleración 0,0141, la mayor de las cinco). La diferencia es pequeña en la práctica (unos 9 NT$ por extremo frente a una semiamplitud de 187 NT$), pero indica que para importes conviene reportar el IC BCa o describir con mediana e IQR. **Conclusión:** los IC de S1 son válidos; si se repitiera el muestreo, cerca del 95 % de los intervalos construidos así contendría la media poblacional, siempre que los clientes sean independientes. El bootstrap no corrige un eventual sesgo de selección de la muestra.

![Distribuciones bootstrap (B = 10.000) de los cinco parámetros, con la normal clásica de S1 superpuesta y los IC clásico, percentil y BCa; el último panel compara los tres IC en unidades de EE. Notebook §2.](S2/resultados/figuras/bootstrap_parametros.png){0.76}

# 3. Validación de las pruebas de hipótesis mediante permutación

> Criterio 2 (15 pts). Notebook §3; tablas `permutaciones.csv`, `tamanos_efecto_bootstrap.csv` y `tabla_comparativa_pruebas.csv`; distribuciones nulas en la figura `permutaciones.png`.

Bajo H0 las etiquetas de incumplimiento son intercambiables entre clientes, así que se permutaron 10.000 veces. Para Welch se permutó el estadístico *t* estudentizado, que mantiene la validez asintótica aunque las varianzas difieran (Janssen, 1997; Chung y Romano, 2013); para el atraso, el χ² de la tabla 2 × 2. El valor p se calcula como (b + 1)/(B + 1), donde b es el número de permutaciones con un estadístico al menos tan extremo, y nunca vale cero (Phipson y Smyth, 2010). Los tamaños de efecto se acompañan de IC bootstrap.

Tabla: Contrastes de S1 y su validación por permutación (B = 10.000).

| Contraste | Estadístico S1 | p S1 | p permutación | Efecto (IC 95 % bootstrap) |
|---|---|---|---|---|
| Límite según incumplimiento (Welch) | *t* = −28,95 | 3,4 × 10^−178^ | 1,0 × 10^−4^ (b = 0) | Δ = −47.990 NT$ [−51.273; −44.777]; *d* = −0,374 [−0,400; −0,349] |
| Atraso sep. × incumplimiento (χ²) | χ² = 4.065,3 | ≈ 2,1 × 10^−885^ | 1,0 × 10^−4^ (b = 0) | RR = 3,64 [3,49; 3,78]; V = 0,368 [0,356; 0,380] |

Ninguna permutación alcanzó el estadístico observado: el mayor |*t*| permutado fue 4,07 y el mayor χ² permutado, 16,63. Con 95 % de confianza el valor p verdadero es menor que 3,0 × 10^−4^, de modo que ambas decisiones de S1 se mantienen con α = 0,05 y con Bonferroni (α = 0,025). La resolución depende de B: la permutación confirma que p < 3 × 10^−4^, no los órdenes de magnitud paramétricos (el p del χ² se recalculó en escala logarítmica porque SciPy devuelve 0 por subdesbordamiento). Las distribuciones nulas simuladas coinciden con las teóricas: el *t* tiene varianza 0,994, el χ² tiene media 1,012 y varianza 2,038, y la tasa de rechazo al 5 % es 5,15 % y 5,02 %. Las referencias asintóticas de S1 están bien calibradas para n = 30.000. Con este tamaño muestral la significación no informa relevancia; la dan los efectos: un efecto pequeño a moderado del límite (*d* = −0,374; Cohen, 1988) y un riesgo 3,6 veces mayor con atraso, ambos con IC estrechos y alejados del valor nulo. Ninguno de los dos contrastes controla confusores ni demuestra causalidad.

**¿Qué enfoque es más apropiado?** En este caso ambos concuerdan, y la elección depende del uso. La permutación es exacta bajo intercambiabilidad y no depende de aproximaciones asintóticas, pero su resolución está acotada por B: no puede informar un p menor que 1/(B + 1). El contraste paramétrico entrega la magnitud del p y es válido aquí porque, con n = 30.000, sus distribuciones de referencia están bien calibradas (Figura 2). Por eso se reportan los contrastes paramétricos de S1, respaldados por la permutación. En muestras pequeñas o con supuestos dudosos, en cambio, la permutación sería la referencia principal.

![Distribuciones nulas por permutación (B = 10.000) del *t* de Welch estudentizado y del χ², frente a sus referencias teóricas (izquierda) y frente al estadístico observado, en escala logarítmica (derecha). Notebook §3.](S2/resultados/figuras/permutaciones.png){0.68}

# 4. Estabilidad de las correlaciones

> Criterio 3 (6 pts). Notebook §4; tablas `correlaciones_bootstrap.csv` y `correlaciones_sensibilidad.csv`.

Se remuestrearon pares de observaciones (bootstrap pareado, B = 10.000) para cinco correlaciones de S1. Se distinguen cuatro conceptos: la **estabilidad** (el IC no cruza el cero), la **precisión** (ancho del IC), la **magnitud** (escala de Cohen) y la **relevancia** (r², la varianza compartida).

Tabla: Correlaciones de S1 con IC 95 % bootstrap percentil.

| Par | *r* S1 | IC 95 % bootstrap | Signo | Magnitud | r² | Sensibilidad a extremos |
|---|---:|---:|---|---|---:|---|
| Facturas sep.–ago. | 0,951 | [0,946; 0,957] | Estable (+) | Fuerte | 90,5 % | Baja (≤ 0,29 EE) |
| Atraso–incumpl. (φ) | 0,368 | [0,356; 0,380] | Estable (+) | Moderada | 13,6 % | Mínima (≈ 0,01 EE) |
| Límite–incumpl. | −0,154 | [−0,164; −0,143] | Estable (−) | Pequeña | 2,4 % | Baja (≤ 0,20 EE) |
| Pago–incumpl. | −0,073 | [−0,082; −0,064] | Estable (−) | Despreciable | 0,5 % | Alta (winsor. −0,104; ρ −0,160) |
| Edad–incumpl. (ρ) | 0,005 | [−0,007; 0,017] | No concluyente | Despreciable | < 0,01 % | — |

Todos los IC son estrechos (ancho 0,010–0,025; Figura 3). En las facturas, el IC de Fisher es unas cinco veces más angosto que el bootstrap porque supone normalidad bivariada; con importes de cola larga, el bootstrap es la referencia adecuada. La correlación del pago es la única frágil: la winsorización P1–P99 la mueve 6,8 EE y un solo cliente (ID 28717) la mueve 0,58 EE bootstrap. El vínculo monótono es más fuerte que el lineal (−0,104 con winsorización y −0,160 con Spearman), así que el *r* de Pearson del pago **no debe leerse como medida de la asociación**: solo su signo es estable, y su magnitud depende del tratamiento de la cola. En la edad, el ρ de Spearman no permite afirmar el signo, mientras que el *r* de Pearson (0,014; IC [0,002; 0,026]) sí excluye el cero: la conclusión sobre el signo depende del coeficiente, aunque ambos son despreciables. Que la correlación sea casi nula no descarta una relación no monótona (S1 mostró tasas por tramo de edad). **Implicancia para S3:** las facturas consecutivas son casi redundantes (colinealidad); los pagos requieren transformación, y la edad, tramos o términos no lineales.

![Distribuciones bootstrap pareadas (B = 10.000) de las cinco correlaciones, con el valor de S1 y el IC 95 % (líneas punteadas); el último panel muestra la sensibilidad a la winsorización y al coeficiente alternativo, en EE bootstrap. Notebook §4.](S2/resultados/figuras/correlaciones_bootstrap.png){0.72}

# 5. Simulación Monte Carlo del seguimiento preventivo

> Criterio 4 (24 pts). Notebook §5; tablas `monte_carlo*.csv` y `convergencia.csv`.

**Modelo.** Cada cliente incumple según una Bernoulli con la tasa de su grupo estimada en S1. Hay dos grupos: con atraso en septiembre (PAY_0 ≥ 1; 6.818 clientes; p = 0,503) y sin atraso (23.182; p = 0,138). En cada iteración se genera una cartera sintética de 30.000 clientes, en la que el número de incumplidores de cada grupo sigue una binomial. Sobre la misma cartera, un equipo con capacidad C = 6.818 revisiones aplica dos estrategias: **A**, que elige C clientes al azar sin reemplazo (los incumplidores alcanzados siguen una hipergeométrica), y **B**, que revisa al grupo con atraso. El diseño pareado (números aleatorios comunes) aísla la ganancia G = Y_B − Y_A. Las medias y desviaciones simuladas se validaron contra sus expresiones teóricas, obtenidas por la ley de varianza total (Robert y Casella, 2004).

Tabla: Resultados con 20.000 iteraciones (intervalo de simulación 95 % = percentiles 2,5–97,5).

| Indicador (C = 6.818) | A: aleatoria | B: focalizada | Diferencia B − A |
|---|---:|---:|---:|
| Incumplidores identificados | 1.508 (1.444–1.575) | 3.429 (3.349–3.511) | 1.921 (1.834–2.009) |
| Precisión (revisados que incumplen) | 22,1 % | 50,3 % | ×2,27 |
| Cobertura (incumplidores alcanzados) | 22,7 % | 51,7 % | +28,9 pp |

B identifica un 127 % más que A (intervalo de simulación 118 %–137 %). Superó a A en las 20.000 carteras: la cota inferior de confianza de P(G > 0) es 0,99985. Las medias simuladas difieren de las teóricas en menos de 1,1 errores Monte Carlo (G: 1.920,8 frente a 1.920,9) y las desviaciones estándar en menos de 1 %. En los cortes de 100 a 20.000 iteraciones, la media de G se mantuvo dentro de ±2 errores Monte Carlo del valor teórico, con una sola excepción marginal (z = −2,15), y su error cayó de 5,39 a 0,32 clientes. Más iteraciones no cambiarían ninguna conclusión (Figura 4).

![Arriba: incumplidores identificados por cada estrategia y ganancia pareada en las 20.000 carteras simuladas. Abajo: convergencia de la media de G hacia su valor teórico y caída del error Monte Carlo proporcional a 1/√m, con el número de iteraciones en escala logarítmica. Notebook §5.2–§5.4.](S2/resultados/figuras/monte_carlo.png){0.72}

![Precisión, cobertura y probabilidad de superar a la alternativa según la capacidad del equipo (A: aleatoria; B1: PAY_0 ≥ 1; B2: PAY_0 ≥ 2; B esc.: PAY_0 ≥ 2, luego PAY_0 = 1, luego el resto). Notebook §5.5.](S2/resultados/figuras/monte_carlo_capacidad.png){0.78}

**Capacidad y definición de atraso (§5.5; Figura 5).** Con un modelo de tres grupos de gravedad (PAY_0 ≤ 0, = 1, ≥ 2) se compararon reglas a igual capacidad. Con C = 3.130, priorizar PAY_0 ≥ 2 identifica 2.177 incumplidores (precisión 69,5 %), frente a 1.574 con PAY_0 ≥ 1 (50,3 %) y 692 al azar. Con C = 6.818, en cambio, PAY_0 ≥ 2 completado al azar alcanza solo 2.789, porque desaprovecha el código 1. La regla **escalonada** por gravedad es la mejor o empata con la mejor en todas las capacidades: con C = 5.000 identifica 2.812, frente a 2.515 con PAY_0 ≥ 1. Con equipos muy pequeños el azar pesa más: con C = 25, P(B1 > A) = 0,977. **Incertidumbre de los parámetros (§5.6).** Propagar la incertidumbre de las tasas de S1 mediante bootstrap paramétrico no cambia la ganancia media, pero ensancha su intervalo un 25 % (1.809–2.031). Llevar cada tasa al extremo de su IC cambia G en ±3,3 % como máximo. La señal de agosto (PAY_2 ≥ 2) conserva valor, con un lift de 2,53 frente a 3,14 con septiembre: conviene usar el estado de pago más reciente. **Alcance:** la simulación mide la capacidad de **identificar** a quienes incumplirán, no de **prevenir** el incumplimiento (el dataset no tiene intervenciones). Supone independencia, homogeneidad dentro de cada grupo y tasas estables, y no incorpora costos.

# 6. Análisis de robustez

> Criterio 5 (15 pts). Notebook §6; tablas `valores_extremos.csv`, `winsorizacion_niveles.csv`, `jackknife.csv`, `observaciones_influyentes.csv`, `robustez.csv`, `matriz_robustez.csv` y `umbrales_robustez_sensibilidad.csv`.

**Criterio definido antes de ver los resultados (§6.1).** Un par (hallazgo, escenario) es *robusto* si la conclusión se conserva y la magnitud cambia ≤ 5 % (o ≤ 1 EE si la estimación es cercana a cero). Es *moderadamente sensible* si cambia entre 5 % y 20 % (1–2 EE) o si la estimación sale del IC de S1, y *sensible* si cambia la conclusión o la magnitud varía más de 20 % (> 2 EE). El 5 % supera la mayor semiamplitud relativa de los IC de medias de S1 (±3,3 %); el 20 % separa cambios que alteran la lectura práctica de una magnitud, y 1 y 2 EE equivalen aproximadamente a la variación muestral del 68 % y el 95 %.

**Valores extremos (§6.2).** Las vallas de Tukey y el z robusto (MAD; Iglewicz y Hoaglin, 1993) marcan pocos casos en límite y edad (< 1 %), pero muchos en factura y pago (8 %–9 %), porque estas variables tienen colas largas y verosímiles. Se usan para localizar la cola, no para eliminarla. La media del pago es la más dependiente de la cola: la winsorización P1–P99 la reduce un 11,2 %, la mediana equivale al 37 % de la media y la media recortada al 5 % es 3.417 NT$, mientras que el límite cambia un 0,4 %. Esos estimadores robustos miden otro parámetro (el cliente típico), no corrigen la media. La diferencia de límite entre grupos se sostiene con la escala logarítmica (*t* = −29,46), con la prueba de Yuen sobre medias recortadas (*t* = −30,03; Wilcox, 2017) y con Mann–Whitney (log10 p = −188,9; AUC = 0,618).

**Influencia individual (§6.3).** El jackknife exacto, calculado en tiempo lineal, reproduce el error estándar clásico de las medias. Ningún cliente mueve una media más de 0,30 EE ni una correlación más de 0,56 EE de jackknife (el mayor es el ID 28717 en ambos casos). La exclusión adversa de los 50 más influyentes cambia la media del pago un −7,8 % (−4,6 EE) y la correlación pago–incumplimiento un −34 %; el contraste de Welch se vuelve más extremo. Los ID se documentan y no se eliminan.

**Supuestos y tratamiento de datos (§6.4).** Excluir los 35 perfiles repetidos cambia medias, contrastes y RR en menos de 0,25 %. Excluir las 1.930 cuentas con facturas negativas cambia la población: el límite medio baja un 1,8 % y la factura media sube un 4,7 %, ambos fuera del IC de S1. Redefinir el atraso **refuerza** la asociación: RR = 4,19 con PAY_0 ≥ 2 y 5,03 sin el código 1. Ambos contrastes rechazan en los seis escenarios. La independencia entre clientes no puede verificarse con el CSV.

![Matriz de robustez: clasificación de 65 pares (hallazgo, escenario) según la regla de §6.1. Notebook §6.5.](S2/resultados/figuras/matriz_robustez.png){0.62}

De los 65 pares (Figura 6), 51 son robustos, 10 moderadamente sensibles y 4 sensibles; la conclusión de S1 se conserva en 63. Los dos cambios de conclusión corresponden a la correlación pago–incumplimiento (H11), que pasa de despreciable a pequeña con Spearman o con winsorización. Los otros dos casos sensibles (H07 y H13 con atraso más estricto) son aumentos que **refuerzan** el hallazgo. La edad media, la tasa de incumplimiento, el contraste de Welch y la correlación entre facturas son robustos en todos los escenarios. **Sensibilidad a los umbrales:** al repetir la clasificación con umbrales más estrictos (3 % / 15 %; 0,5 / 1,5 EE) y más laxos (10 % / 30 %; 1,5 / 3 EE), cambian de clase entre 0 y 6 pares y, como máximo, la peor clase de un hallazgo; la edad media, la tasa y el contraste de Welch siguen siendo robustos y H11 sigue siendo sensible en todos los casos (`umbrales_robustez_sensibilidad.csv`). Las conclusiones no dependen de la elección 5 % / 20 %.

# 7. Resultados validados, conclusiones y recomendaciones para S3

> Criterio 6 (9 pts). Notebook §7–§9; archivos `S2/resultados_validados_S2.csv` y `S2/parametros_validados.json`.

`S2/resultados_validados_S2.csv` resume 14 hallazgos (H01–H14). Para cada uno registra la variable o relación, el resultado de S1, el método, el resultado de S2, el IC, la robustez, las observaciones influyentes, las limitaciones, la recomendación para S3 y la trazabilidad a las secciones de ambos notebooks. `parametros_validados.json` agrega semillas, huellas de los archivos de S1 y las tasas por grupo de gravedad, para que S3 los lea sin reprocesar.

**Conclusiones.** (1) Los IC clásicos de S1 son correctos; solo el del pago medio se desplaza levemente con BCa. (2) Las permutaciones confirman ambos contrastes (p < 3 × 10^−4^) y la calibración de sus distribuciones de referencia; la relevancia la expresan *d* = −0,374 y RR = 3,64. (3) Las correlaciones de facturas, atraso y límite son estables; la del pago depende de la cola y el signo de la de la edad no es concluyente. (4) Con la misma capacidad, focalizar en el atraso identifica unos 1.921 incumplidores adicionales (+127 %) con ventaja casi segura, y ordenar por gravedad mejora la precisión cuando la capacidad es menor que el grupo con atraso. (5) Los hallazgos centrales son robustos o se refuerzan; la media y la correlación del pago son las magnitudes más frágiles.

**Recomendaciones para S3.** Dividir entrenamiento y prueba, estratificando por incumplimiento, antes de cualquier transformación, para evitar fuga de información, y no usar el ID como predictor. Codificar PAY por gravedad (≤ 0, 1, ≥ 2) y validar el significado del código 1. Transformar los importes (log(1 + x) o la razón pago/factura previa) y evaluar la colinealidad entre facturas. Revisar los ID influyentes (28717, 12331, 2198) sin eliminarlos. Comparar los modelos con PR-AUC, calibración, precisión y cobertura a capacidad fija, usando la regla escalonada como línea base (precisión 69,5 % con C = 3.130), y reportar la incertidumbre con bootstrap.

**Limitaciones.** Se trata de una sola cohorte (Taiwán, abril–octubre de 2005; Yeh y Lien, 2009) sin diseño muestral documentado. Se supone independencia entre clientes, el significado de los códigos PAY es parcialmente incierto y los análisis bivariados pueden estar confundidos. No hay datos de costos ni de intervenciones, así que ningún resultado es causal.

**Declaración de uso de inteligencia artificial.** Conforme a las normas de integridad académica de la Universidad Andrés Bello, el equipo declara que usó herramientas de IA generativa, entre ellas Claude (Anthropic), como apoyo en la escritura, documentación y depuración del código, la revisión metodológica de BCa, la permutación estudentizada y el diseño Monte Carlo, la reorganización del repositorio y la redacción. Las herramientas no aportaron datos ni resultados: todas las cifras provienen de la ejecución del notebook. El equipo revisó y validó los procedimientos y asume la responsabilidad por el contenido (notebook §9.2).

# 8. Referencias

Chung, E., y Romano, J. P. (2013). Exact and asymptotically robust permutation tests. *The Annals of Statistics, 41*(2), 484–507. https://doi.org/10.1214/13-AOS1090

Cohen, J. (1988). *Statistical power analysis for the behavioral sciences* (2.ª ed.). Lawrence Erlbaum.

Efron, B. (1987). Better bootstrap confidence intervals. *Journal of the American Statistical Association, 82*(397), 171–185. https://doi.org/10.1080/01621459.1987.10478410

Efron, B., y Tibshirani, R. J. (1993). *An introduction to the bootstrap*. Chapman & Hall.

Grupo 7. (2026). *Señales de riesgo de incumplimiento: análisis exploratorio e inferencial (Sumativa 1)* [Notebook]. GitHub. {{REPO}}

Iglewicz, B., y Hoaglin, D. C. (1993). *How to detect and handle outliers*. ASQC Quality Press.

Janssen, A. (1997). Studentized permutation tests for non-i.i.d. hypotheses and the generalized Behrens-Fisher problem. *Statistics & Probability Letters, 36*(1), 9–21. https://doi.org/10.1016/S0167-7152(97)00043-6

Phipson, B., y Smyth, G. K. (2010). Permutation p-values should never be zero: Calculating exact p-values when permutations are randomly drawn. *Statistical Applications in Genetics and Molecular Biology, 9*(1), Artículo 39. https://doi.org/10.2202/1544-6115.1585

Robert, C. P., y Casella, G. (2004). *Monte Carlo statistical methods* (2.ª ed.). Springer.

Virtanen, P., Gommers, R., Oliphant, T. E., Haberland, M., Reddy, T., Cournapeau, D., Burovski, E., Peterson, P., Weckesser, W., Bright, J., van der Walt, S. J., Brett, M., Wilson, J., Millman, K. J., Mayorov, N., Nelson, A. R. J., Jones, E., Kern, R., Larson, E., … SciPy 1.0 Contributors. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. *Nature Methods, 17*(3), 261–272. https://doi.org/10.1038/s41592-019-0686-2

Wilcox, R. R. (2017). *Introduction to robust estimation and hypothesis testing* (4.ª ed.). Academic Press.

Yeh, I.-C. (2009). *Default of credit card clients* [Conjunto de datos]. UCI Machine Learning Repository. https://doi.org/10.24432/C55S3H

Yeh, I.-C., y Lien, C.-H. (2009). The comparisons of data mining techniques for the predictive accuracy of probability of default of credit card clients. *Expert Systems with Applications, 36*(2), 2473–2480. https://doi.org/10.1016/j.eswa.2007.12.020

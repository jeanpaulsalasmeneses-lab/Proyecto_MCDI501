<!--
Borrador del informe de la Sumativa 1. El texto se edita SOLO aquí; el PDF lo arma
generar_informe.py con el formato de la plantilla del curso.

Sintaxis que entiende el generador:
  # / ##                 sección y subsección (entran al índice)
  > texto                instrucción de la plantilla (cursiva gris, como \guia)
  Tabla: texto           título de la tabla que viene debajo
  ![texto](ruta){0.9}    figura con su pie; {0.9} = fracción del ancho útil
  [[PENDIENTE: texto]]   pendiente visible en amarillo; con --final el PDF no se genera
  10^−178^               exponente (superíndice)
  {{REPO}} {{COMMIT}}    se reemplazan al generar
Cada cifra del informe sale de una salida del notebook Fase2_Riesgo_Crediticio_UCI_02.ipynb
o de un archivo de resultados_consolidado/; la sección del notebook va entre paréntesis.
-->

# 1. Preparación y carga de datos

> (15 pts) Carga del dataset seleccionado en Python; verificación de estructura y tipos de variables; identificación y documentación de faltantes, duplicados e inconsistencias; limpieza básica y reporte inicial de calidad de los datos.

El proyecto usa el conjunto *Default of Credit Card Clients* (Yeh, 2009), con 30.000 clientes de un banco de Taiwán y 25 columnas: un identificador, el límite de crédito, cuatro variables demográficas (sexo, educación, estado civil y edad), seis estados de pago (`PAY_0` y `PAY_2` a `PAY_6`), seis montos facturados y seis montos pagados entre abril y septiembre de 2005. La variable objetivo indica si el cliente incumplió el pago del mes siguiente (Yeh y Lien, 2009). Los montos están en nuevos dólares taiwaneses (NT$). El notebook verifica la huella SHA-256 del archivo original, para que todo el equipo trabaje sobre la misma base.

Los tipos de almacenamiento de pandas no coinciden con la escala de medición, así que cada variable se clasificó según su tipo estadístico (sección 1.1 del notebook): 14 cuantitativas (13 montos y la edad, registrada de forma discreta en años cumplidos), sexo y estado civil como nominales, educación como ordinal (posgrado > universidad > secundaria), los seis estados de pago como categóricas de estado y el objetivo como binaria. El diccionario de datos del equipo documenta cada variable y sus códigos (Grupo 7, 2026). El control de calidad no encontró faltantes explícitos, duplicados exactos ni identificadores repetidos, pero sí seis situaciones que exigen una decisión (Tabla 1).

Tabla: Situaciones detectadas en el control de calidad y decisión adoptada.

| Situación | Decisión |
|---|---|
| `EDUCATION` 0, 5 y 6 (345 clientes) y `MARRIAGE` 0 (54), sin definición oficial | Se agrupan como «No documentado», aparte de «Otros», sin asignarles significado. |
| Estados de pago −2 y 0, no definidos por UCI | Se conservan, con la interpretación de INSEAD Analytics (s. f.). El contraste agrupa ≤ 0 (sin atraso positivo) frente a ≥ 1. |
| Código 1 casi solo en septiembre (3.688 clientes, frente a 28, 4, 2, 0 y 0), y estados que no se encadenan: 991 de los 2.667 clientes con `PAY_0` = 2 no tenían atraso en agosto | Los códigos se leen como categorías ordenadas de gravedad, no como meses exactos de atraso (sección 1.3). Se evalúa en 4.3. |
| Facturas negativas (590 a 688 por mes) | Se conservan: son compatibles con saldos a favor (en septiembre, el 46 % sigue a un pago mayor que la factura previa y el 53 % arrastra saldo negativo; sección 1.3). |
| 35 perfiles idénticos si se omite el ID | Se conservan (ID distintos no prueban que sea la misma persona). Se evalúa en 4.3. |
| Valores fuera de 1,5 × IQR (167 en el límite; 2.395 a 2.994 por factura y pago mensual) | Se conservan por ser plausibles; se privilegian mediana e IQR, y el recorte P1–P99 solo se usa al graficar. |

La sección 1.3 contrasta además pagos y facturas: cuando un pago cubre una factura completa, casi siempre es la del mes anterior (4.066 casos en septiembre, frente a 671 con la del mismo mes y 685 con la de dos meses antes), aunque solo el 16 % de quienes pagan coincide exactamente. Por eso, en el modelamiento cada pago se relacionará con la factura del mes anterior (`PAY_AMT1` con `BILL_AMT2`).

# 2. Análisis exploratorio de datos

> (15 pts) Estadística descriptiva de variables numéricas y categóricas con visualizaciones adecuadas; análisis bivariado (correlaciones y relaciones relevantes) con interpretación de cada hallazgo en el contexto del problema.

## 2.1 Estadística descriptiva

La Tabla 2 resume cuatro variables cuantitativas representativas; el notebook reporta las 14 (sección 2.1). Todas tienen asimetría positiva, pero de intensidad muy distinta. La edad y el límite son moderadamente asimétricos (0,73 y 0,99; Figura 1). La factura y el pago de septiembre tienen colas muy largas: la media del pago (5.664 NT$) casi triplica su mediana (2.100 NT$), con asimetría de 14,67 y exceso de curtosis de 415. Por eso, el cliente típico se describe con la mediana y el IQR, y la media se reserva para estimar promedios de cartera. La moda de facturas y pagos es cero (meses sin consumo o sin pago), y el coeficiente de variación no se calcula para la factura porque incluye saldos negativos.

Tabla: Medidas descriptivas de cuatro variables cuantitativas (n = 30.000; *exceso de curtosis).

| Variable | Media | Mediana | Moda | DE | IQR | CV (%) | Asimetría | Curtosis* |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| Límite (NT$) | 167.484 | 140.000 | 50.000 | 129.748 | 190.000 | 77,5 | 0,99 | 0,54 |
| Edad (años) | 35,49 | 34 | 29 | 9,22 | 13 | 26,0 | 0,73 | 0,04 |
| Factura de sep. (NT$) | 51.223 | 22.382 | 0 | 73.636 | 63.532 | — | 2,66 | 9,81 |
| Pago de sep. (NT$) | 5.664 | 2.100 | 0 | 16.563 | 4.006 | 292,5 | 14,67 | 415,25 |

![Distribución de la edad y del límite de crédito, con su media y mediana (sección 2.1.1 del notebook).](resultados_consolidado/edad_limite.png){0.66}

Entre las variables categóricas, el objetivo está desbalanceado: 6.636 clientes (22,12 %) incumplen (Figura 2a). Predecir siempre «no incumple» acertaría el 77,88 % sin detectar ningún caso, así que el modelamiento requerirá métricas sensibles a la clase minoritaria. En educación, que es ordinal, universidad es a la vez la moda (46,77 %) y la mediana (Figura 2b). El 60,37 % de los clientes son mujeres y el 53,21 % son solteros (sección 2.2).

![(a) Distribución de la variable objetivo. (b) Nivel educativo, en orden de nivel (sección 2.2 del notebook).](resultados_consolidado/categoricas_seleccion.png){0.62}

## 2.2 Análisis bivariado

La matriz de Pearson (Figura 3) muestra dos patrones. Las facturas de meses consecutivos están muy correlacionadas (r = 0,95 entre septiembre y agosto; Spearman = 0,91), lo que anticipa redundancia. Con el incumplimiento, las correlaciones lineales son débiles: la más alta es la del atraso en septiembre (r = 0,37), seguida por el límite (r = −0,15); los pagos rondan −0,06, y las facturas y la edad son prácticamente nulas (|r| ≤ 0,02). Con el objetivo binario, r es la correlación punto-biserial (sección 3.1).

Las tasas condicionadas muestran relaciones que la correlación lineal no capta (Figura 4). El incumplimiento baja de forma sostenida con el límite, del 31,79 % en el cuartil más bajo al 13,98 % en el más alto, y sube a medida que baja el nivel educativo: 19,23 % en posgrado, 23,73 % en universidad y 25,16 % en secundaria, un gradiente que solo se ve al tratar la educación como ordinal. Con la edad la relación tiene forma de U, con un mínimo de 20,25 % entre los 30 y 39 años y un máximo de 28,32 % entre los 60 y 79, aunque este último grupo tiene solo 339 clientes. El estado de pago de septiembre es la señal más fuerte: los clientes sin atraso positivo incumplen entre el 12,8 % y el 16,8 %, los de código 1 un 33,95 % y los de código 2 un 69,14 % (secciones 3.2 a 3.4). Son diferencias descriptivas, posiblemente confundidas entre sí (por ejemplo, educación y límite), y no se interpretan como efectos causales.

![Matriz de correlaciones de Pearson entre las variables cuantitativas, el indicador de atraso en septiembre y el incumplimiento (sección 3.1 del notebook).](resultados_consolidado/correlaciones.png){0.52}

![Tasa de incumplimiento por tramos fijos de límite, cuartiles de límite y tramos de edad; la línea punteada es la tasa global (sección 3.3 del notebook).](resultados_consolidado/tasas_limite_edad.png){0.8}

# 3. Estimación de parámetros

> (15 pts) Para al menos 3 variables numéricas relevantes: estimación puntual e intervalos de confianza al 95 %; interpretación de los intervalos, justificación de los métodos utilizados y discusión de limitaciones.

A partir de las cuatro variables de la Tabla 2 y de la variable binaria de incumplimiento, se estimaron cinco parámetros con un 95 % de confianza (Tabla 3): las medias del límite, la edad, la factura y el pago de septiembre, y la proporción de incumplimiento. Para las medias se usó el intervalo t, media ± t(0,975; n − 1) · s/√n, porque la desviación estándar poblacional es desconocida y se estima con la muestral. Los datos individuales no son normales, pero con n = 30.000 el Teorema Central del Límite respalda que la distribución muestral de la media sea aproximadamente normal (Wasserman, 2004). Para la proporción se usó el intervalo de Wald, p̂ ± z(0,975) · √(p̂(1 − p̂)/n), tras verificar que n·p̂ = 6.636 y n(1 − p̂) = 23.364 superan ampliamente 10 (sección 4).

Los intervalos son estrechos por el tamaño de la muestra: el margen del límite medio es de ±1.468 NT$ y el de la proporción, de ±0,47 puntos porcentuales. La lectura es frecuentista: si el muestreo se repitiera muchas veces, cerca del 95 % de los intervalos así construidos contendría el parámetro; no se afirma que este intervalo lo contenga con un 95 % de probabilidad. Para la gestión, la tasa base de incumplimiento se ubica entre el 21,65 % y el 22,59 %, la referencia contra la que se evaluará cualquier modelo posterior.

Tabla: Estimación puntual e intervalos de confianza al 95 %.

| Parámetro | Estimación | Error estándar | IC 95 % | Método |
|---|--:|--:|---|---|
| Límite medio (NT$) | 167.484,32 | 749,10 | [166.016,06; 168.952,59] | t de Student |
| Edad media (años) | 35,49 | 0,05 | [35,38; 35,59] | t de Student |
| Factura media de sep. (NT$) | 51.223,33 | 425,14 | [50.390,04; 52.056,62] | t de Student |
| Pago medio de sep. (NT$) | 5.663,58 | 95,63 | [5.476,15; 5.851,02] | t de Student |
| Proporción de incumplimiento | 0,2212 | 0,0024 | [0,2165; 0,2259] | Wald |

**Limitaciones.** Las medias de la factura y el pago están influidas por la cola larga y no representan al cliente típico, por lo que se acompañan de la mediana. Los intervalos solo cuantifican el error muestral bajo independencia entre clientes, que el CSV no permite verificar, y no corrigen sesgos de selección, porque el diseño muestral del banco no está documentado. Además, los resultados corresponden a una cartera de Taiwán en 2005 y no se extrapolan a otras instituciones ni periodos.

# 4. Pruebas de hipótesis

> (15 pts) Al menos 2 pruebas pertinentes al problema: formulación de H0 y H1, nivel de significancia justificado, verificación de supuestos, ejecución, interpretación de resultados e implicancias prácticas.

Las pruebas se aplicaron a los predictores más discriminantes del análisis bivariado: el límite (cuantitativo) y el atraso en septiembre (categórico), y cada una se eligió por el tipo de variable y el parámetro de interés antes de calcularla. Se fijó α = 0,05, el umbral convencional para el error de tipo I; como son dos contrastes sobre la misma base, se verificó que las decisiones se mantienen con Bonferroni (α = 0,025). Con n = 30.000 casi cualquier diferencia es significativa, así que cada prueba se acompaña de su tamaño del efecto.

## 4.1 Prueba 1: límite de crédito según incumplimiento

**Hipótesis.** H0: μ1 − μ0 = 0 frente a H1: μ1 − μ0 ≠ 0, donde μ1 y μ0 son los límites medios de quienes incumplen y de quienes no.

**Supuestos.** Los grupos son disjuntos, porque cada cliente pertenece a uno solo; la independencia entre clientes se asume, ya que el CSV no permite verificarla. El límite es asimétrico en ambos grupos (1,35 y 0,91), pero con 6.636 y 23.364 clientes el Teorema Central del Límite respalda la normalidad aproximada de cada media muestral. Se fijó de antemano la prueba t de Welch (Welch, 1947), que no supone varianzas iguales y es adecuada para grupos de tamaños muy distintos. La prueba de Levene centrada en la mediana (Brown y Forsythe, 1974) confirma que las varianzas difieren (W = 240,92; p < 0,001), así que la t clásica no habría sido adecuada.

**Resultado.** El límite medio es de 130.110 NT$ en quienes incumplen y de 178.100 NT$ en quienes no; la prueba entrega t = −28,95 con 11.982 grados de libertad y p = 3,36 × 10^−178^, así que se rechaza H0, también con Bonferroni. La prueba es bilateral: el rechazo indica que las medias difieren, y el sentido lo da el IC 95 % de la diferencia, que es completamente negativo, entre −51.239 y −44.741 NT$. El tamaño del efecto es d = −0,37, pequeño a moderado (Cohen, 1988), y las distribuciones de ambos grupos se superponen ampliamente (Figura 5a; sección 5.1).

**Implicancia.** El límite se asocia con el incumplimiento, pero no basta para clasificar clientes, y el diseño observacional no permite concluir que modificar el límite cambie el riesgo.

## 4.2 Prueba 2: atraso en septiembre e incumplimiento

**Hipótesis.** H0: el atraso positivo en septiembre y el incumplimiento del mes siguiente son independientes, frente a H1: están asociados.

**Supuestos.** Se usó la prueba χ² de independencia de Pearson sobre una tabla de 2 × 2, en la que cada cliente aporta una sola observación a una sola celda. La menor frecuencia esperada es 1.508,14, muy por encima del mínimo de 5, así que la aproximación es adecuada y no se aplica la corrección de Yates.

**Resultado.** La tasa de incumplimiento es del 13,83 % (3.207 de 23.182) entre los clientes sin atraso positivo y del 50,29 % (3.429 de 6.818) entre los que tienen atraso (Figura 5b), una diferencia de 36,46 puntos porcentuales. El contraste entrega χ² = 4.065,30 con 1 grado de libertad y p < 10^−300^, así que se rechaza H0, también con Bonferroni. El riesgo relativo es 3,64 y la razón de momios, 6,30 (mayor porque el evento es frecuente; para comunicar el riesgo se usa el RR). La V de Cramér es 0,37, una asociación moderada (Cohen, 1988; Cramér, 1946; sección 5.2).

**Implicancia.** Los clientes con atraso en septiembre son el 22,73 % de la cartera y concentran el 51,67 % de los incumplimientos: un seguimiento preventivo focalizado en ellos revisa menos de un cuarto de la cartera y llega a la mitad de los casos. No sirve, sin embargo, como regla única ni para rechazar clientes: el 48,33 % de quienes incumplen no tenía atraso, y la mitad del grupo con atraso no incumple.

![(a) Límite de crédito por grupo; el triángulo marca la media. (b) Tasa de incumplimiento según el atraso en septiembre (secciones 5.1 y 5.2 del notebook).](resultados_consolidado/hipotesis.png){0.64}

## 4.3 Sensibilidad

Ambas decisiones se mantienen al excluir los 35 perfiles repetidos (n = 29.965; t = −29,02; χ² = 4.072,98; sección 5.3). Una segunda sensibilidad define el atraso como `PAY_0 ≥ 2`, lo que saca del grupo con atraso a los clientes con código 1, de significado dudoso (Tabla 1). El grupo con atraso baja a 3.130 clientes y las tasas pasan a 16,59 % sin atraso y 69,55 % con atraso: la decisión se mantiene y la asociación se refuerza (RR = 4,19; V = 0,39; sección 5.3). La conclusión de 4.2 no depende, por tanto, del código 1.

# 5. Informe de avance del proyecto

> Introducción al problema, descripción de métodos aplicados, resumen de resultados, interpretaciones preliminares y próximos pasos del proyecto.

**Problema.** El proyecto aborda una decisión bajo incertidumbre: con seis meses de comportamiento de pago, anticipar qué clientes incumplirán el mes siguiente, para orientar el seguimiento del riesgo antes de que ocurra.

**Métodos.** Control de calidad y clasificación por tipo estadístico; descriptiva y gráficos según el tipo de variable; correlaciones y tasas condicionadas; intervalos t y de Wald, y pruebas de Welch y χ² con tamaños del efecto y sensibilidad.

**Resultados e interpretación preliminar.** El historial de pago reciente es la señal más fuerte (RR = 3,64; V = 0,37); el límite aporta una señal más débil (d = −0,37) y monótona por cuartiles, y las variables demográficas muestran diferencias pequeñas y posiblemente confundidas, que no deben usarse como criterio de decisión. Para el modelamiento quedan tres advertencias: el desbalance del objetivo (22,12 %), la redundancia entre facturas (r = 0,95) y la codificación no homogénea de los estados de pago.

**Próximos pasos.** En la Sumativa 2 se validarán los intervalos de la sección 3 con bootstrap (percentil y BCa), la prueba 4.1 por permutación y la estabilidad de 3 a 5 correlaciones, y se simulará por Monte Carlo la tasa de incumplimiento de una cartera a partir de p̂ = 0,2212. En la Sumativa 3 se imputará entre un 10 y un 15 % de faltantes generados al azar (MCAR, semilla fija) y se compararán modelos de clasificación con métricas para la clase minoritaria.

# 6. Notebook y repositorio GitHub

> (6 pts, junto al informe) Notebook reproducible, documentado y coherente con el informe; repositorio GitHub enlazado en el informe.

El notebook `Fase2_Riesgo_Crediticio_UCI_02.ipynb` sigue el orden de este informe y genera todas sus tablas y figuras (exportadas a `resultados_consolidado/`). Corre de principio a fin con *Restart & Run All*, fija la semilla 42 y verifica la huella SHA-256 del CSV. Las dependencias tienen versiones fijas en `requirements.txt`: Python 3.13, pandas 3.1 (McKinney, 2010), NumPy 2.5 (Harris et al., 2020), SciPy 1.18 (Virtanen et al., 2020), matplotlib 3.11 (Hunter, 2007) y seaborn 0.13 (Waskom, 2021). El código está en el repositorio público enlazado en la portada; este informe corresponde a la versión `{{COMMIT}}`.

**Declaración de uso de inteligencia artificial.** Conforme a las normas de integridad académica de la Universidad Andrés Bello, el equipo declara que usó herramientas de IA generativa, entre ellas Claude (Anthropic), como apoyo en la escritura y depuración del código, la revisión de la reproducibilidad, la organización del repositorio y la redacción de este informe. Las herramientas no aportaron datos; el equipo revisó, ejecutó y validó el código y los resultados, y asume la responsabilidad por el contenido.

# 7. Bibliografía

> Referencias en formato APA 7.ª edición, citadas explícitamente en el texto.

Brown, M. B., y Forsythe, A. B. (1974). Robust tests for the equality of variances. *Journal of the American Statistical Association, 69*(346), 364–367. https://doi.org/10.1080/01621459.1974.10482955

Cohen, J. (1988). *Statistical power analysis for the behavioral sciences* (2.ª ed.). Lawrence Erlbaum Associates.

Cramér, H. (1946). *Mathematical methods of statistics*. Princeton University Press.

Grupo 7. (2026). *Comprensión del dataset UCI Credit Card* [Diccionario de datos]. GitHub. https://github.com/jeanpaulsalasmeneses-lab/Proyecto_MCDI501/blob/main/docs/diccionario_datos.md

Harris, C. R., Millman, K. J., van der Walt, S. J., Gommers, R., Virtanen, P., Cournapeau, D., Wieser, E., Taylor, J., Berg, S., Smith, N. J., Kern, R., Picus, M., Hoyer, S., van Kerkwijk, M. H., Brett, M., Haldane, A., del Río, J. F., Wiebe, M., Peterson, P., … Oliphant, T. E. (2020). Array programming with NumPy. *Nature, 585*(7825), 357–362. https://doi.org/10.1038/s41586-020-2649-2

Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering, 9*(3), 90–95. https://doi.org/10.1109/MCSE.2007.55

INSEAD Analytics. (s. f.). *Classification process: Credit card default* [Material académico]. Recuperado el 1 de diciembre de 2026, de https://inseaddataanalytics.github.io/INSEADAnalytics/CourseSessions/ClassificationProcessCreditCardDefault.html

McKinney, W. (2010). Data structures for statistical computing in Python. En S. van der Walt y J. Millman (Eds.), *Proceedings of the 9th Python in Science Conference* (pp. 56–61). https://doi.org/10.25080/Majora-92bf1922-00a

Virtanen, P., Gommers, R., Oliphant, T. E., Haberland, M., Reddy, T., Cournapeau, D., Burovski, E., Peterson, P., Weckesser, W., Bright, J., van der Walt, S. J., Brett, M., Wilson, J., Millman, K. J., Mayorov, N., Nelson, A. R. J., Jones, E., Kern, R., Larson, E., … SciPy 1.0 Contributors. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. *Nature Methods, 17*(3), 261–272. https://doi.org/10.1038/s41592-019-0686-2

Wasserman, L. (2004). *All of statistics: A concise course in statistical inference*. Springer.

Waskom, M. L. (2021). seaborn: Statistical data visualization. *Journal of Open Source Software, 6*(60), 3021. https://doi.org/10.21105/joss.03021

Welch, B. L. (1947). The generalization of “Student's” problem when several different population variances are involved. *Biometrika, 34*(1–2), 28–35. https://doi.org/10.1093/biomet/34.1-2.28

Yeh, I.-C. (2009). *Default of credit card clients* [Conjunto de datos]. UCI Machine Learning Repository. https://doi.org/10.24432/C55S3H

Yeh, I.-C., y Lien, C.-H. (2009). The comparisons of data mining techniques for the predictive accuracy of probability of default of credit card clients. *Expert Systems with Applications, 36*(2), 2473–2480. https://doi.org/10.1016/j.eswa.2007.12.020

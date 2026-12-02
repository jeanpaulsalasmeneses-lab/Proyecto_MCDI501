# Comprensión del dataset UCI Credit Card

**Magíster en Ciencia de Datos e Inteligencia Artificial · MCDI501 · Grupo 7**  
Preparado por Jean Paul Salas. Convertido de Word a Markdown para el repositorio; las cifras se verificaron contra `UCI_Credit_Card.csv`.

Diccionario de variables, interpretación financiera y criterios de calidad de datos. Material de apoyo para la evaluación sumativa de la Fase 2.

## 1. Descripción general

Default of Credit Card Clients estudia el riesgo de incumplimiento de clientes de tarjetas de crédito de Taiwán. Cada fila representa un cliente y cada columna un atributo, una observación financiera histórica o el resultado de interés.

| Característica | Descripción |
|---|---|
| Archivo analizado | UCI_Credit_Card.csv |
| Procedencia y año | Taiwán, 2005 |
| Período observado / objetivo | Abril–septiembre / octubre de 2005 |
| Dimensiones | 30.000 clientes × 25 columnas |
| Composición | 23 predictoras, 1 identificador, 1 objetivo |
| Valores faltantes explícitos | 0 |
| Unidad monetaria | Nuevo dólar taiwanés (NT$ o TWD) |
| Tipo de estudio | Observacional, con información histórica |

## 2. Organización de la información

| Bloque | Columnas | Qué responde |
|---|---|---|
| Perfil del cliente | ID, LIMIT_BAL, SEX, EDUCATION, MARRIAGE, AGE | ¿Quién es el cliente y cuál es su cupo? |
| Historial de pago | PAY_0, PAY_2 a PAY_6 | ¿En qué estado de pago se encontraba? |
| Facturación | BILL_AMT1 a BILL_AMT6 | ¿Qué monto figuraba en el estado de cuenta? |
| Pagos | PAY_AMT1 a PAY_AMT6 | ¿Cuánto pagó durante el período? |
| Resultado | default.payment.next.month | ¿Incumplió el mes siguiente? |

Pregunta del proyecto: ¿qué características y comportamientos históricos se asocian con el incumplimiento posterior? Los valores negativos no son necesariamente errores: su significado depende de la variable.

## 3. Identificación y perfil del cliente

| N.º | Columna | Significado y tipo |
|---|---|---|
| 1 | ID | Identificador único; no es predictor. |
| 2 | LIMIT_BAL | Límite de crédito autorizado, incluido crédito suplementario familiar; cuantitativa monetaria. |
| 3 | SEX | Sexo registrado; nominal. |
| 4 | EDUCATION | Nivel educacional; ordinal para niveles definidos, con categorías especiales. |
| 5 | MARRIAGE | Estado civil; nominal. |
| 6 | AGE | Edad en años cumplidos; cuantitativa discreta según registro. |

ID: contiene identificadores del 1 al 30.000. Se excluye de correlaciones y modelos como variable explicativa. LIMIT_BAL no representa dinero disponible en una cuenta ni deuda efectiva: es el cupo autorizado. Ejemplo: con un cupo de 100.000 NT$ y 40.000 utilizados, quedarían 60.000 disponibles, sin otros cargos o restricciones.

| Estadístico | LIMIT_BAL (NT$) | AGE (años) |
|---|---|---|
| Mínimo | 10.000 | 21 |
| Máximo | 1.000.000 | 79 |
| Media | 167.484,32 | 35,49 |
| Mediana | 140.000 | 34 |
| Desv. estándar | 129.747,66 | 9,22 |

### 3.1. Códigos demográficos

| Variable | Código y significado | Clientes |
|---|---|---|
| SEX | 1 Masculino / 2 Femenino | 11.888 / 18.112 |
| EDUCATION | 1 Posgrado / 2 Universidad / 3 Secundaria | 10.585 / 14.030 / 4.917 |
| EDUCATION | 4 Otros / 0, 5, 6 No documentados | 123 / 14, 280, 51 |
| MARRIAGE | 1 Casado/a / 2 Soltero/a / 3 Otros | 13.659 / 15.964 / 323 |
| MARRIAGE | 0 No documentado | 54 |

SEX: 39,63 % masculino y 60,37 % femenino. Los códigos son etiquetas, no magnitudes. EDUCATION 0, 5 y 6 y MARRIAGE 0 no están definidos en el diccionario oficial; no deben interpretarse como niveles de estudios o estados civiles específicos.

![Figura 1](img/figura_1.png)

*Figura 1. Distribución de educación (códigos no documentados agrupados).*

## 4. Historial de pago: variables PAY

El historial de pago describe el estado de cumplimiento del cliente en cada mes. No expresa dinero. La nomenclatura original salta de PAY_0 a PAY_2: no falta una columna PAY_1.

| N.º | Columna | Período |
|---|---|---|
| 7 | PAY_0 | Septiembre de 2005 |
| 8 | PAY_2 | Agosto de 2005 |
| 9 | PAY_3 | Julio de 2005 |
| 10 | PAY_4 | Junio de 2005 |
| 11 | PAY_5 | Mayo de 2005 |
| 12 | PAY_6 | Abril de 2005 |

### 4.1. Interpretación de los códigos negativos y positivos

| Código | Interpretación | Alcance documental |
|---|---|---|
| −2 | Sin consumo / estado sin utilización, según interpretación complementaria. | No definido por UCI. |
| −1 | Pago oportuno. | Definido por UCI. |
| 0 | Uso de crédito rotativo, según interpretación complementaria. | No definido por UCI. |
| 1 a 8 | Atraso de 1 a 8 meses, respectivamente. | Definido por UCI. |
| 9 | Atraso de 9 meses o más. | Definido, no observado en el CSV. |

Los códigos −2 y 0 se interpretan de acuerdo con material académico complementario de INSEAD (referencias al final). Esta lectura no permite verificar el estado contractual exacto de cada cliente. Para el contraste estadístico es más prudente distinguir atraso positivo (> 0) de ausencia de atraso positivo registrado (≤ 0).

Los códigos positivos tampoco se comportan como meses de atraso literales (sección 1.3 del notebook): el código 1 casi solo aparece en septiembre (3.688 clientes, frente a 28 o menos en cada mes anterior), y 991 de los 2.667 clientes con PAY_0 = 2 no registraban atraso en agosto. Por eso PAY se trata como una escala ordenada de gravedad, no como un conteo exacto de meses.

### 4.2. ¿Qué es el crédito rotativo?

Ejemplo ilustrativo: un cliente recibe un estado de cuenta de 100.000 NT$. El pago mínimo exigido es 10.000 NT$ y el cliente paga oportunamente esa cantidad. Puede mantener un saldo pendiente de 90.000 NT$, sujeto a intereses y a las condiciones de su contrato, sin necesariamente encontrarse en mora.

| Monto facturado | Pago mínimo efectuado | Saldo pendiente |
|---|---|---|
| 100.000 NT$ | 10.000 NT$ | 90.000 NT$ |

Tener deuda y estar en mora son conceptos distintos. Los códigos negativos no significan meses negativos de atraso, y el código 0 no significa necesariamente que la deuda sea cero.

## 5. Montos de facturación: BILL_AMT

Representan los importes del estado de cuenta de cada período, expresados en NT$. Pueden incluir saldos anteriores, compras, intereses, cargos, devoluciones y ajustes; no equivalen necesariamente a compras del mes. Se tratan como variables cuantitativas monetarias.

| N.º | Columna | Período |
|---|---|---|
| 13 | BILL_AMT1 | Septiembre de 2005 |
| 14 | BILL_AMT2 | Agosto de 2005 |
| 15 | BILL_AMT3 | Julio de 2005 |
| 16 | BILL_AMT4 | Junio de 2005 |
| 17 | BILL_AMT5 | Mayo de 2005 |
| 18 | BILL_AMT6 | Abril de 2005 |

### 5.1. ¿Qué significan los valores negativos?

Un estado de cuenta negativo puede representar un saldo a favor del cliente, por ejemplo, por un pago en exceso, una devolución de compra, una reversión de cargo o un ajuste contable. El CSV no contiene las transacciones que permitirían demostrar la causa de cada saldo negativo.

| Situación ilustrativa | Monto (NT$) |
|---|---|
| Saldo facturado inicial | 50.000 |
| Pago realizado | 60.000 |
| Saldo resultante, sin nuevos movimientos | −10.000 (a favor del cliente) |

### 5.2. Registros negativos observados

| Variable | Registros negativos | Mínimo (NT$) |
|---|---|---|
| BILL_AMT1 | 590 | -165.580 |
| BILL_AMT2 | 669 | -69.777 |
| BILL_AMT3 | 655 | -157.264 |
| BILL_AMT4 | 675 | -170.000 |
| BILL_AMT5 | 655 | -81.334 |
| BILL_AMT6 | 688 | -339.603 |

![Figura 2](img/figura_2.png)

*Figura 2. Cantidad de registros negativos por mes.*

En total, 1.930 clientes presentan al menos un monto de facturación negativo. Deben conservarse y documentarse; no existe evidencia suficiente para clasificarlos automáticamente como errores.

## 6. Montos pagados: PAY_AMT

Estas variables cuantitativas monetarias registran el importe pagado por el cliente en cada mes. No son códigos de morosidad. En el archivo no se observan montos de pago negativos.

| N.º | Columna | Período | Pagos en cero | Negativos |
|---|---|---|---|---|
| 19 | PAY_AMT1 | Septiembre | 5.249 | 0 |
| 20 | PAY_AMT2 | Agosto | 5.396 | 0 |
| 21 | PAY_AMT3 | Julio | 5.968 | 0 |
| 22 | PAY_AMT4 | Junio | 6.408 | 0 |
| 23 | PAY_AMT5 | Mayo | 6.703 | 0 |
| 24 | PAY_AMT6 | Abril | 7.173 | 0 |

Un PAY_AMT igual a cero indica que no se registró un pago en ese período. Esto puede deberse a ausencia de obligación, falta de consumo, saldo a favor u otras circunstancias, incluido un posible incumplimiento; por sí solo no permite diagnosticar mora.

### 6.1. Diferencias entre las variables financieras

| Variable | Pregunta que responde |
|---|---|
| LIMIT_BAL | ¿Cuánto crédito tiene autorizado el cliente? |
| PAY_0 | ¿Cuál era su estado de pago en septiembre? |
| BILL_AMT1 | ¿Qué importe se registró en la facturación de septiembre? |
| PAY_AMT1 | ¿Cuánto pagó en septiembre? |

No se debe asumir que BILL_AMT1 − PAY_AMT1 representa exactamente el saldo de deuda: se desconocen las fechas de corte, vencimientos, nuevos cargos y aplicación de pagos.

## 7. Variable objetivo

La columna número 25, default.payment.next.month, es una variable categórica nominal dicotómica. Identifica el incumplimiento posterior (octubre de 2005), no un monto ni la cantidad de meses de atraso.

| Código | Interpretación | Clientes | Porcentaje |
|---|---|---|---|
| 0 | No incumple | 23.364 | 77,88 % |
| 1 | Incumple | 6.636 | 22,12 % |
| Total |  | 30.000 | 100 % |

![Figura 3](img/figura_3.png)

*Figura 3. Distribución de la variable objetivo.*

El dataset está desbalanceado. La documentación pública no especifica exhaustivamente la definición contractual de incumplimiento; por tanto, no debe equipararse automáticamente a mora superior a 90 días.

## 8. Ejemplo real: cliente ID = 1

| Atributo | Valor | Interpretación |
|---|---|---|
| ID | 1 | Identificador |
| LIMIT_BAL | 20.000 NT$ | Cupo autorizado |
| SEX | 2 | Femenino |
| EDUCATION | 2 | Universidad |
| MARRIAGE | 1 | Casada |
| AGE | 24 | 24 años |

| Mes | Estado PAY | Facturación (NT$) | Pago (NT$) |
|---|---|---|---|
| Abril | -2 | 0 | 0 |
| Mayo | -2 | 0 | 0 |
| Junio | -1 | 0 | 0 |
| Julio | -1 | 689 | 0 |
| Agosto | 2 | 3.102 | 689 |
| Septiembre | 2 | 3.913 | 0 |

![Figura 4](img/figura_4.png)

*Figura 4. Evolución de la facturación y los pagos del cliente ID 1.*

En agosto y septiembre registra un código 2, que según la ficha UCI corresponde a dos meses de atraso, aunque en julio figuraba con pago oportuno (−1): un ejemplo de que los códigos no se encadenan como meses literales. El pago de agosto (689 NT$) coincide con la factura de julio, coherente con que cada pago cubra el estado de cuenta del mes anterior. La facturación aumenta de julio a septiembre y en septiembre no se registra pago. En octubre la variable objetivo vale 1 (incumple).

Este caso ayuda a interpretar los bloques de variables de manera conjunta. No demuestra por sí mismo causalidad, ni permite extrapolar el comportamiento de una sola persona al resto de la muestra.

### 8.1. Lectura metodológica

Para estudiar el riesgo se comparan grupos de clientes y se consideran medidas de dispersión, estimaciones e incertidumbre. El historial previo es una señal potencial, no una garantía de incumplimiento futuro.

## 9. Historial de pago e incumplimiento

La siguiente tabla presenta la tasa observada de incumplimiento posterior según el código de estado de pago en septiembre. Se calcula como clientes que incumplen / clientes del grupo × 100.

| PAY_0 | Clientes | Incumplen | Tasa (%) |
|---|---|---|---|
| -2 | 2.759 | 365 | 13,23 |
| -1 | 5.686 | 954 | 16,78 |
| 0 | 14.737 | 1.888 | 12,81 |
| 1 | 3.688 | 1.252 | 33,95 |
| 2 | 2.667 | 1.844 | 69,14 |
| 3 | 322 | 244 | 75,78 |
| 4 | 76 | 52 | 68,42 |
| 5 | 26 | 13 | 50,00 |
| 6 | 11 | 6 | 54,55 |
| 7 | 9 | 7 | 77,78 |
| 8 | 19 | 11 | 57,89 |

![Figura 5](img/figura_5.png)

*Figura 5. Tasa de incumplimiento posterior por estado de pago en septiembre.*

En general, los atrasos positivos se asocian con mayores tasas de incumplimiento. En particular, la tasa pasa de 33,95 % para un mes de atraso a 69,14 % para dos meses. Las categorías con más de tres meses tienen pocos registros y, por ello, mayor incertidumbre; no se observa una progresión estrictamente monótona.

### 9.1. Relación con la prueba chi-cuadrado

| Grupo | Clientes | Incumplen | Tasa (%) |
|---|---|---|---|
| Sin atraso positivo | 23.182 | 3.207 | 13,83 |
| Con atraso positivo | 6.818 | 3.429 | 50,29 |

Esta agrupación permite contrastar la independencia entre dos variables categóricas: atraso positivo registrado e incumplimiento posterior. La asociación observada no equivale a causalidad.

## 10. Clasificación estadística

| Tipo | Columnas | Cantidad |
|---|---|---|
| Identificador | ID | 1 |
| Cuantitativa discreta | AGE | 1 |
| Cuantitativas monetarias | LIMIT_BAL, BILL_AMT1 a 6, PAY_AMT1 a 6 | 13 |
| Nominales | SEX, MARRIAGE | 2 |
| Ordinal con estados especiales | EDUCATION | 1 |
| Categóricas con componente ordinal | PAY_0, PAY_2 a PAY_6 | 6 |
| Nominal dicotómica | default.payment.next.month | 1 |
| Total |  | 25 |

Los códigos positivos de PAY tienen orden natural, pero −2, −1 y 0 son estados especiales. No deben analizarse como si toda la escala representara una magnitud homogénea. Para variables monetarias se emplean medias, medianas y dispersión; para categorías, frecuencias y porcentajes.

## 11. Tratamiento recomendado

| Situación | Decisión y fundamento |
|---|---|
| ID | Excluir como predictor: es un identificador. |
| PAY: −2, −1, 0 y positivos | Conservar los códigos originales; agrupar solo con justificación. |
| BILL_AMT negativos | Conservar y documentar posibles saldos a favor. |
| PAY_AMT = 0 | Conservar: ausencia de pago registrado. |
| EDUCATION: 0, 5, 6 | Agrupar como no documentados; mantener categoría 4 (otros). |
| MARRIAGE: 0 | Etiquetar como no documentado. |
| Montos extremos | Investigar su plausibilidad antes de excluirlos. |
| Objetivo | Mantener como binaria; analizar el desbalance. |

No reemplazar automáticamente valores negativos por cero, no aplicar valor absoluto ni eliminar todas las filas con negativos. Estas acciones pueden cambiar el significado financiero, distorsionar distribuciones e introducir sesgo.

## 12. Fundamentación para el notebook

Texto propuesto para incorporar en una celda Markdown del apartado de preparación y calidad de datos:

### Interpretación y tratamiento de valores negativos

Durante la exploración inicial del conjunto de datos se identificó la presencia de valores negativos en las variables correspondientes al historial de pago (PAY_0, PAY_2 a PAY_6) y a los montos de facturación (BILL_AMT1 a BILL_AMT6).

En las variables de historial de pago, los valores negativos corresponden a códigos categóricos asociados al comportamiento financiero del cliente y no a magnitudes monetarias ni a períodos negativos de atraso. La documentación oficial identifica el código −1 como pago oportuno, mientras que fuentes académicas complementarias interpretan el código −2 como ausencia de consumo y el código 0 como utilización de crédito rotativo. Estas dos últimas interpretaciones no están explicitadas en el diccionario oficial.

En las variables de facturación, los valores negativos pueden corresponder a saldos a favor del cliente, originados por pagos en exceso, devoluciones, reversión de cargos o ajustes contables. No obstante, debido a que el conjunto de datos no contiene el detalle de las transacciones, no es posible determinar el origen específico de cada registro negativo.

En consecuencia, se propone conservar estos valores durante el análisis exploratorio e inferencial, dado que su eliminación o modificación podría provocar pérdida de información relevante, distorsionar las distribuciones estadísticas e introducir sesgos en los resultados del estudio.

Asimismo, se distingue entre las variables categóricas que utilizan códigos numéricos y las variables estrictamente cuantitativas, seleccionando los procedimientos estadísticos de acuerdo con la naturaleza y significado de cada variable.

## 13. Referencias y alcance

Yeh, I.-C. (2009). *Default of credit card clients* [Conjunto de datos]. UCI Machine Learning Repository. https://doi.org/10.24432/C55S3H

Yeh, I.-C., y Lien, C.-H. (2009). The comparisons of data mining techniques for the predictive accuracy of probability of default of credit card clients. *Expert Systems with Applications, 36*(2), 2473–2480.

Documentación oficial: https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients

INSEAD Analytics. (s. f.). Classification process: Credit card default. Material académico complementario. https://inseaddataanalytics.github.io/INSEADAnalytics/CourseSessions/ClassificationProcessCreditCardDefault.html

Fuente de las cifras, tablas y gráficos: elaboración propia a partir del archivo UCI_Credit_Card.csv proporcionado por el grupo. Los ejemplos de cupo, saldo a favor y crédito rotativo son ilustrativos. El documento es una guía de comprensión de datos, no el informe sumativo de ocho páginas.

Conclusión: comprender el significado de cada variable es indispensable para seleccionar los procedimientos estadísticos y evitar interpretaciones erróneas. Un mismo número puede ser un código de estado de pago o un importe monetario, dependiendo de la columna.

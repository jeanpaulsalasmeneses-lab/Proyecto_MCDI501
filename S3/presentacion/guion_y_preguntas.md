# Sumativa 3: guion de la presentación y preguntas probables

Archivo de apoyo de `mcdi501_s3_grupo7_presentacion.pptx` (10 diapositivas, 10 minutos). Las notas del orador de cada diapositiva contienen el mismo texto. La distribución entre integrantes es una **propuesta** que el grupo puede ajustar; este documento no registra ninguna grabación ni ensayo. Las cifras provienen de `S3/resultados/` y del notebook `S3/Fase4_Riesgo_Crediticio_UCI_01.ipynb`.

## Tiempos y distribución

| Diap. | Tema | Tiempo | Integrante |
|---:|---|---:|---|
| 1 | Portada | 30 s | Jairo Barraza Salazar |
| 2 | De la evidencia validada al modelo | 60 s | Jairo Barraza Salazar |
| 3 | Faltantes: experimento controlado | 60 s | Jairo Barraza Salazar |
| 4 | Tres especificaciones | 60 s | Javier Huamani Barrera |
| 5 | Evaluación y modelo final | 60 s | Javier Huamani Barrera |
| 6 | Bootstrap (primeros 30 s / últimos 60 s) | 90 s | Javier Huamani Barrera / Jean Paul Salas Meneses |
| 7 | Decisión a igual capacidad | 90 s | Jean Paul Salas Meneses |
| 8 | Diagnóstico e impacto de la imputación | 60 s | Pavel Chávez San Martín |
| 9 | Conclusiones | 60 s | Pavel Chávez San Martín |
| 10 | Limitaciones y preguntas | 30 s | Pavel Chávez San Martín |

Cada integrante habla 2 min 30 s; en total son 10 min.

## Guion

**Jairo (diapositivas 1–3, 2 min 30 s)**

1. *(30 s)* Presentamos el cierre del proyecto: S1 identificó señales de riesgo, S2 las validó y en S3 las convertimos en un modelo que ordena la cartera y apoya una decisión de cobranza.
2. *(60 s)* S1 encontró que el atraso de septiembre multiplica el riesgo por 3,6 y que quienes incumplen tienen menor límite; S2 lo validó con remuestreo. Usamos la misma base de 30.000 clientes, verificada por su huella digital. Una advertencia honesta: como S1 y S2 vieron toda la base, nuestro conjunto de prueba evalúa el procedimiento, pero no es una validación externa.
3. *(60 s)* La base no tiene faltantes, así que no imputamos y no es posible identificar MCAR, MAR o MNAR. Para evaluar estrategias simulamos faltantes en el pago de septiembre, con mecanismos MCAR y MAR al 5, 10 y 20 % y la misma máscara para todas las estrategias. La regresión con cuatro predictores explica el 61 % y reduce el error frente a la mediana; la mediana aplana la distribución y la eliminación pierde clientes con más atraso. El experimento queda sujeto a la confirmación del docente.

> *Transición:* «Con esa base completa, Javier explica cómo construimos y elegimos el modelo».

**Javier (diapositivas 4–5 y apertura de la 6, 2 min 30 s)**

4. *(60 s)* Comparamos tres estrategias: el modelo fundado en S1 y S2, una selección stepwise con contrastes de razón de verosimilitudes y una búsqueda exhaustiva por BIC. Los tres coinciden en el núcleo: atraso reciente, atraso de julio, límite y pago. Un OR de 8,7 significa que las chances se multiplican por 8,7; para un cliente típico, la probabilidad pasa de 14 % a cerca de 60 %.
5. *(60 s)* Fijamos la regla antes de mirar los resultados: gana la mayor AUC de validación cruzada del procedimiento completo y, entre los modelos a menos de un error estándar, el más simple. Ganó el stepwise, con 0,766; el de BIC quedó justo fuera y es prácticamente equivalente. En prueba la AUC es 0,762. Con umbral 0,50 el modelo detecta un tercio de los incumplimientos; con 0,26, elegido por validación interna, detecta la mitad.
6. *(30 s)* Para medir la estabilidad remuestreamos 10.000 veces los 21.000 clientes de entrenamiento y reajustamos el modelo con la especificación fija. Todas las remuestras convergieron.

> *Transición:* «Jean Paul explica qué nos dicen esas 10.000 remuestras».

**Jean Paul (resto de la diapositiva 6 y diapositiva 7, 2 min 30 s)**

6. *(60 s)* Los intervalos BCa casi coinciden con los de Wald: la razón de errores estándar va de 0,99 a 1,05. Diez de los catorce parámetros son robustos, incluido todo el comportamiento de pago; educación universitaria y secundaria y el estado civil «otros» son inestables. Esto mide la estabilidad del modelo elegido. Si repetimos la selección stepwise, solo el 31 % de las remuestras reproduce el mismo modelo: el núcleo es firme y la periferia no.
7. *(90 s)* Si cobranza solo puede revisar *C* clientes, ¿cuántos incumplimientos encuentra cada estrategia? Usamos las capacidades de S2, llevadas a la prueba. Con 939 revisiones, la regla de atraso grave y el modelo encuentran lo mismo, unos 640, el triple que al azar; la diferencia no es significativa. Con 2.045 revisiones, el modelo encuentra 31 incumplimientos más, con un intervalo bootstrap de 14 a 55, porque ordena mejor a quienes no tienen atraso grave. La decisión: regla simple cuando la capacidad es pequeña y modelo cuando es mayor.

> *Transición:* «Pavel revisa si el modelo cumple sus supuestos y cierra».

**Pavel (diapositivas 8–10, 2 min 30 s)**

8. *(60 s)* El modelo no tiene colinealidad (VIF máximo 1,52) ni observaciones influyentes (Cook máximo 0,004), y la validación agrupada descarta que los perfiles repetidos inflen el desempeño. La limitación es la no linealidad del pago cerca de cero. Al aplicar las estrategias de imputación al modelo final, la AUC casi no cambia; la eliminación deja sin puntaje a uno de cada diez clientes, justamente los más riesgosos, y la mediana atenúa el efecto del pago.
9. *(60 s)* Cuatro mensajes: el atraso reciente y su persistencia son la señal dominante; el modelo ordena la cartera con AUC 0,76 y coeficientes estables; la política recomendada es escalonada; y, si en el futuro hay faltantes, la imputación por regresión preserva mejor los coeficientes y la cobertura.
10. *(30 s)* Los límites: un solo banco y período, asociaciones no causales y sin costos reales; además, el uso de variables demográficas exige una revisión de equidad, aunque sin ellas la AUC baja apenas 0,003. Gracias; quedamos atentos a sus preguntas.

## Preguntas técnicas probables

1. **¿Por qué no imputaron la base real?** Porque tiene 0 faltantes. Imputar inventaría valores. El experimento solo cuantifica qué pasaría con faltantes futuros.
2. **¿Cómo saben que su MAR es MAR?** Por construcción: la probabilidad de faltar depende solo del atraso de septiembre y del límite, ambos observados, y nunca de *Y* ni del propio pago. En datos reales el mecanismo no se puede verificar.
3. **¿Por qué la mediana y no la media?** Porque PAY_AMT1 tiene asimetría ≈ 15 y la media es 2,7 veces la mediana: no representa a un cliente típico.
4. **La regresión imputadora viola la homocedasticidad. ¿Invalida la imputación?** No invalida las predicciones puntuales, porque los coeficientes siguen siendo insesgados. Sí invalida los EE clásicos, por eso reportamos EE HC3. La imputación determinista subestima la variabilidad: la mejora sería una imputación estocástica o múltiple.
5. **¿Por qué ganó el stepwise si se critica tanto?** Porque lo decidió una regla fijada antes de ver los resultados y aplicada a la validación cruzada del procedimiento completo (se repitió la selección en cada pliegue). Es prácticamente equivalente al modelo BIC (diferencia de AUC 0,0025), y su inestabilidad se cuantificó: el modelo exacto se repite en el 31 % de las remuestras.
6. **¿Cuál es la diferencia entre OR y RR?** El OR compara chances y el RR, probabilidades. Con tasa base de 22 %, un OR de 8,7 corresponde a un RR cercano a 4 y a +46 puntos porcentuales para un cliente de referencia.
7. **¿Por qué el atraso de julio reemplaza al de agosto?** Condicionado al atraso de septiembre, el de julio aporta más información nueva: indica persistencia. El de agosto queda redundante entre ambos. Es una asociación condicional, no una relación causal.
8. **¿Por qué BCa y no solo percentil?** BCa corrige sesgo y asimetría. Aquí la aceleración es del orden de 10⁻³, por lo que ambos casi coinciden; lo reportamos porque lo calculamos con un jackknife exacto y lo validamos contra SciPy.
9. **¿10.000 remuestras son suficientes?** Sí. El error Monte Carlo de los extremos es menor que 1 % del ancho del IC y las curvas de convergencia se estabilizan antes de 2.000.
10. **¿El modelo está calibrado?** Razonablemente (Brier 0,139), pero Hosmer–Lemeshow rechaza la calibración perfecta: sobrestima el decil más bajo y subestima el sexto. Para ordenar la cartera no es crítico; para provisiones habría que recalibrar.
11. **¿Por qué el umbral 0,26?** Maximiza F1 en probabilidades fuera de pliegue del entrenamiento; la prueba no se usó para elegirlo. La elección definitiva depende de los costos y de la capacidad, que no tenemos.
12. **¿Hay fuga de información?** No en S3: todo se ajusta con entrenamiento y la validación agrupada da la misma AUC. Pero S1 y S2 usaron toda la base para elegir hipótesis, por eso decimos que la prueba no es una validación externa.
13. **¿Es ético usar sexo y estado civil?** Mejoran poco la predicción. Sin variables demográficas, la AUC de validación cruzada baja solo 0,003. Recomendamos no usarlas en decisiones individuales sin una revisión legal y de equidad.
14. **¿Qué pasa con los influyentes de S2?** Al usar log(1 + pago) pierden influencia: el mejor ubicado está en el rango 158 de Cook. No eliminamos ninguna observación.
15. **¿Por qué no usar un modelo más complejo (bosques, boosting)?** El curso pide inferencia interpretable con regresión logística. Un modelo más flexible podría mejorar la AUC, pero perdería OR interpretables e intervalos bootstrap por coeficiente; queda como trabajo futuro.

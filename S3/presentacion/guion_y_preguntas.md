# Sumativa 3: guion de la presentación y preguntas probables

Archivo de apoyo de `mcdi501_s3_grupo7_presentacion.pptx` (12 diapositivas, 10 minutos). Las notas del orador de cada diapositiva contienen el mismo texto. La distribución entre integrantes es una **propuesta** que el grupo puede ajustar; este documento no registra ninguna grabación ni ensayo. Las cifras provienen de `S3/resultados/` y del notebook `S3/Fase4_Riesgo_Crediticio_UCI_01.ipynb`.

**Para la entrega (guía del profesor):**
- el video dura como máximo 10 minutos, tiene resolución mínima de 720p y **participan los cuatro integrantes**;
- se sube a YouTube o Drive con acceso por enlace;
- el enlace se pega en `S3/docs/generar_informe.py` (constante `VIDEO`) y el informe se regenera con `--final`.

## Tiempos y distribución

| Diap. | Tema | Tiempo | Integrante |
|---:|---|---:|---|
| 1 | Portada | 20 s | Jairo Barraza Salazar |
| 2 | S1 · Identificar: dónde está la señal | 60 s | Jairo Barraza Salazar |
| 3 | S2 · Validar: la señal resiste | 70 s | Jairo Barraza Salazar |
| 4 | Faltantes: regla MCAR del curso | 60 s | Javier Huamani Barrera |
| 5 | Tres especificaciones | 50 s | Javier Huamani Barrera |
| 6 | Evaluación, curva ROC y modelo final | 40 s | Javier Huamani Barrera |
| 7 | Clasificación con clases ponderadas: matrices de confusión | 30 s | Jean Paul Salas Meneses |
| 8 | Bootstrap: estabilidad de los coeficientes | 60 s | Jean Paul Salas Meneses |
| 9 | Decisión a igual capacidad | 60 s | Jean Paul Salas Meneses |
| 10 | Diagnóstico e impacto de la imputación | 60 s | Pavel Chávez San Martín |
| 11 | Conclusiones | 60 s | Pavel Chávez San Martín |
| 12 | Limitaciones y preguntas | 30 s | Pavel Chávez San Martín |

Cada integrante habla 2 min 30 s; en total son 10 min. La diapositiva 2 original se dividió en S1 y S2, a propuesta de Javier (PR #46), para mostrar la progresión S1 → S2 → S3 que pide la rúbrica.

## Guion

**Jairo (diapositivas 1–3, 2 min 30 s)**

1. *(20 s)* Presentamos el cierre del proyecto: S1 identificó señales de riesgo, S2 las validó y en S3 las convertimos en un modelo que ordena la cartera y apoya una decisión de cobranza.
2. *(60 s)* S1 · Identificar. Con 30.000 clientes y 22 % de incumplimiento, dos pruebas de hipótesis marcaron las señales. El atraso de septiembre: quienes se atrasan incumplen en un 50 %, frente a 14 % sin atraso, un riesgo relativo de 3,64. El límite: quienes incumplen tienen en promedio 130 mil NT$ de límite, frente a 178 mil, un efecto pequeño a moderado. En la práctica, el 23 % de clientes con atraso concentra la mitad de los incumplimientos. S1 dejó tres advertencias para modelar: el desbalance, las facturas redundantes y los códigos de pago poco homogéneos.
3. *(70 s)* S2 · Validar. S2 puso a prueba esas señales. El bootstrap confirmó los intervalos de S1 y las permutaciones, ambos contrastes. Una simulación Monte Carlo de 20.000 carteras mostró que, con la misma capacidad, revisar a los atrasados identifica 127 % más incumplidores que revisar al azar, y que ordenar por gravedad mejora la precisión. En la robustez, 63 de 65 pares conservan la conclusión de S1. S2 nos dejó lo que S3 aplica: partición estratificada, el atraso codificado por gravedad, con tasas de 13,8, 34,0 y 69,6 %, importes en logaritmo, revisar el VIF de las facturas y la regla escalonada como línea base. Una advertencia honesta: como S1 y S2 usaron toda la base, nuestra prueba evalúa el procedimiento, pero no es una validación externa.

> *Transición:* «Javier explica cómo tratamos los faltantes y construimos el modelo».

**Javier (diapositivas 4–6, 2 min 30 s)**

4. *(60 s)* La base no tiene faltantes, así que aplicamos la regla del curso: borramos al azar el 10 % del pago de septiembre, guardando los valores originales, y comparamos tres estrategias. La regresión con cuatro predictores explica el 59 % y reduce el error de la mediana en más de un tercio; la mediana aplana la distribución, y la eliminación pierde clientes que el modelo no podría puntuar. Elegimos la regresión: 3.033 valores imputados, y con ese dataset se ajustan todos los modelos. MAR y otros porcentajes quedan como sensibilidad.
5. *(50 s)* Comparamos tres modelos, como pidió el profesor: uno con las variables validadas en S1 y S2, un stepwise por AIC y uno reducido, el de menor BIC entre 2.048 modelos. Los tres coinciden en el núcleo: atraso reciente, atraso de julio, límite y pago. Un OR de 8,6 significa que las chances se multiplican por 8,6; para un cliente típico, la probabilidad pasa de 14 % a cerca de 60 %.
6. *(40 s)* Fijamos la regla antes de mirar los resultados: gana la mayor AUC de validación cruzada del procedimiento completo y, entre los modelos a menos de un error estándar, el más simple. Ganó el stepwise por AIC, con 0,766; el reducido quedó justo fuera y es prácticamente equivalente. En prueba la AUC es 0,762: hay un 76 % de probabilidad de que el modelo ordene a un incumplidor por sobre un cumplidor.

> *Transición:* «Jean Paul muestra cómo clasifica el modelo y qué tan estable es».

**Jean Paul (diapositivas 7–9, 2 min 30 s)**

7. *(30 s)* Para clasificar ponderamos las clases: cada incumplidor pesa 2,26. Con umbral 0,50, el modelo detecta 1.114 de los 1.991 incumplimientos de prueba, un 56 %, frente a 34 % sin ponderar, y uno de cada dos alertados incumple. El costo son 1.226 falsos positivos; los 877 falsos negativos son el error más caro en cobranza.
8. *(60 s)* Remuestreamos 10.000 veces los 21.000 clientes de entrenamiento y reajustamos el modelo; todas las remuestras convergieron. Los intervalos BCa casi coinciden con los de Wald. Diez de los quince parámetros son robustos, incluido todo el comportamiento de pago; educación, estado civil «otros» y la utilización son inestables. Esto mide la estabilidad del modelo elegido: si repetimos la selección stepwise, solo el 17 % de las remuestras reproduce el mismo modelo. El núcleo es firme y la periferia no.
9. *(60 s)* Si cobranza solo puede revisar C clientes, ¿cuántos incumplimientos encuentra cada estrategia? Con 939 revisiones, la regla de atraso grave y el modelo encuentran lo mismo, unos 640, el triple que al azar. Con 2.045 revisiones, el modelo encuentra 34 incumplimientos más, con un intervalo bootstrap de 17 a 58. La decisión: regla simple cuando la capacidad es pequeña y modelo cuando es mayor.

> *Transición:* «Pavel revisa si el modelo cumple sus supuestos y cierra».

**Pavel (diapositivas 10–12, 2 min 30 s)**

10. *(60 s)* El modelo no tiene colinealidad: usamos una sola factura, porque con las seis el VIF llegaba a 19. Tampoco tiene observaciones influyentes (Cook máximo 0,004), y la validación agrupada descarta que los perfiles repetidos inflen el desempeño. La limitación es la no linealidad del pago cerca de cero. Al reajustar el modelo final con los tres datasets, los coeficientes y sus intervalos casi no cambian y la AUC tampoco: la eliminación deja sin puntaje a uno de cada diez clientes y la mediana atenúa el efecto del pago. La regresión deja el modelo prácticamente igual al de la base completa.
11. *(60 s)* Cuatro mensajes: el atraso reciente y su persistencia son la señal dominante; el modelo ordena la cartera con AUC 0,76 y coeficientes estables, y con clases ponderadas detecta más de la mitad de los incumplimientos; la política recomendada es escalonada; y, con datos incompletos, la imputación por regresión preserva mejor los coeficientes y la cobertura.
12. *(30 s)* Los límites: un solo banco y período, asociaciones no causales, faltantes simulados y sin costos reales; además, el uso de variables demográficas exige una revisión de equidad, aunque sin ellas la AUC baja apenas 0,003. Gracias; quedamos atentos a sus preguntas.

## Preguntas técnicas probables

1. **¿Por qué imputaron si la base no tiene faltantes?** Porque la regla del curso, que el profesor nos pidió aplicar en la retroalimentación de S2, es generar entre 10 y 15 % de faltantes MCAR con semilla y guardar los originales. Así se puede medir el error de cada estrategia contra el valor verdadero, algo imposible con faltantes reales.
2. **¿Por qué MCAR y no MAR?** MCAR es la regla del curso y define el dataset de modelamiento. MAR se evaluó como sensibilidad: la probabilidad de faltar depende solo del atraso de septiembre y del límite, ambos observados, y nunca de *Y* ni del propio pago. En datos reales el mecanismo no se puede verificar.
3. **¿Por qué la mediana y no la media?** Porque PAY_AMT1 tiene asimetría ≈ 15 y la media es 2,7 veces la mediana: no representa a un cliente típico.
4. **La regresión imputadora viola la homocedasticidad. ¿Invalida la imputación?** No invalida las predicciones puntuales, porque los coeficientes siguen siendo insesgados. Sí invalida los EE clásicos, por eso reportamos EE HC3. La imputación determinista subestima la variabilidad: la mejora sería una imputación estocástica o múltiple.
5. **¿Por qué ganó el stepwise si se critica tanto?** Porque lo decidió una regla fijada antes de ver los resultados y aplicada a la validación cruzada del procedimiento completo (se repitió la selección en cada pliegue). Es prácticamente equivalente al modelo reducido por BIC (diferencia de AUC 0,0027), y su inestabilidad se cuantificó: el modelo exacto se repite en el 17 % de las remuestras.
6. **¿Por qué el stepwise por AIC incluye la utilización, si no es significativa?** AIC admite un bloque si mejora la log-verosimilitud en más que su número de parámetros, un criterio más permisivo que *p* < 0,05. La utilización mejora el AIC en solo 0,5 y el bootstrap la clasifica como inestable: no la usamos para interpretar.
7. **¿Qué cambia al ponderar las clases?** Sobre todo el intercepto (+1,23), lo que equivale a bajar el umbral. Las pendientes cambian como máximo en 0,059 y los OR menos de 6 %, por eso los interpretamos con el modelo sin ponderar, cuyas probabilidades están calibradas. Ponderar sube el recall de 0,34 a 0,56 a costa de más falsos positivos.
8. **¿Cuál es la diferencia entre OR y RR?** El OR compara chances y el RR, probabilidades. Con tasa base de 22 %, un OR de 8,6 corresponde a un RR cercano a 4 y a unos +45 puntos porcentuales para un cliente de referencia.
9. **¿Por qué el atraso de julio reemplaza al de agosto?** Condicionado al atraso de septiembre, el de julio aporta más información nueva: indica persistencia. El de agosto queda redundante entre ambos. Es una asociación condicional, no una relación causal.
10. **¿Por qué BCa y no solo percentil?** BCa corrige sesgo y asimetría. Aquí la aceleración es del orden de 10⁻³ en casi todos los términos, por lo que ambos casi coinciden; lo reportamos porque lo calculamos con un jackknife exacto y lo validamos contra SciPy.
11. **¿10.000 remuestras son suficientes?** Sí. El error Monte Carlo de los extremos es como máximo 1 % del ancho del IC y las curvas de convergencia se estabilizan antes de 2.000.
12. **¿El modelo está calibrado?** Razonablemente (Brier 0,139), pero Hosmer–Lemeshow rechaza la calibración perfecta: sobrestima los deciles más bajos y subestima el sexto. Para ordenar la cartera no es crítico; para provisiones habría que recalibrar.
13. **¿Hay fuga de información?** No en S3: todo, incluido el imputador, se ajusta con entrenamiento, y la validación agrupada da la misma AUC. Un matiz: en la validación cruzada, el escalado y la selección se reajustan en cada pliegue, pero la imputación se ajustó una vez con todo el entrenamiento. Como el imputador no usa *Y* y la AUC en prueba es la misma con la base sin faltantes (0,762), el efecto es despreciable. Pero S1 y S2 usaron toda la base para elegir hipótesis, por eso decimos que la prueba no es una validación externa.
14. **¿Es ético usar sexo y estado civil?** Mejoran poco la predicción. Sin variables demográficas, la AUC de validación cruzada baja solo 0,003. Recomendamos no usarlas en decisiones individuales sin una revisión legal y de equidad.
15. **¿Qué pasa con los influyentes de S2?** Al usar log(1 + pago) pierden influencia: el mejor ubicado está en el rango 96 de Cook. No eliminamos ninguna observación.
16. **¿Por qué no usar un modelo más complejo (bosques, boosting)?** El curso pide inferencia interpretable con regresión logística. Un modelo más flexible podría mejorar la AUC, pero perdería OR interpretables e intervalos bootstrap por coeficiente; queda como trabajo futuro.

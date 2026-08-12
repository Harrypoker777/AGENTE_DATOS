<!--
Metodo de ciencia de datos: fuga de informacion, particiones, linea base,
metrica y reporte. Complementa 01-perfil-ingenieria.md, que cubre honestidad
estadistica y sensibilidad. Lectura bajo demanda. Objetivo: < 200 lineas.
-->

# Evaluación de modelos

Se activa al ajustar, comparar o reportar cualquier modelo que se evalúe contra datos retenidos. Un error aquí no produce una excepción: produce una métrica excelente, plausible y falsa, que sobrevive a la revisión de código porque el código está bien.

---

## 1. La línea base primero

Antes de ajustar nada, mide la alternativa trivial: predecir la clase mayoritaria, el valor medio, el valor anterior en una serie, o la regla que ya usa el negocio.

Todo modelo se reporta **contra esa línea base**, no en términos absolutos. Un acierto del 94 % sobre datos donde la clase mayoritaria es el 93 % no es un buen modelo: es un modelo que no ha aprendido nada. Sin la línea base al lado, ese número se lee como éxito.

Si el modelo no supera la línea base, ese es el resultado y se reporta. Es una respuesta legítima, no un fallo del trabajo.

---

## 2. Fuga de información

Es el fallo central de esta disciplina: información que el modelo no tendría al predecir se cuela en el entrenamiento, la métrica se dispara y todo parece correcto. La detección no es visual; es procedimental.

| Vía de fuga | Cómo entra | Cómo se corta |
|---|---|---|
| **Preprocesamiento ajustado sobre todo el conjunto** | Escalado, imputación, selección de variables o codificación calculados antes de partir | Ajustar el preprocesamiento **solo** sobre entrenamiento y aplicarlo a lo demás. Encadenarlo con el modelo para que la partición lo respete |
| **Variable que codifica el objetivo** | Una columna derivada del resultado, o que solo existe cuando el resultado ya ocurrió | Preguntar de cada variable: ¿estaría disponible **antes** de conocer el resultado? |
| **Duplicados entre particiones** | El mismo registro, o casi, en entrenamiento y en prueba | Deduplicar antes de partir; partir por la entidad, no por la fila |
| **Información del futuro en series** | Partición aleatoria sobre datos con orden temporal | Partir por tiempo: entrenar con el pasado, evaluar con el futuro |
| **Registros de la misma entidad en ambos lados** | Varias filas por cliente, sesión o paciente repartidas al azar | Partición por grupo, con la entidad entera de un solo lado |
| **Ajuste repetido contra el conjunto de prueba** | Probar decenas de configuraciones mirando la prueba | Elegir con validación; tocar la prueba una sola vez, al final |

**Señal de alarma:** una métrica notablemente mejor de lo que el problema permite. Antes de celebrarla, búscale la fuga. Un salto inexplicable en el rendimiento casi nunca es un hallazgo.

---

## 3. Particiones

La partición se elige por la estructura de los datos, no por costumbre.

- **Aleatoria** — solo cuando las filas son independientes y no hay orden temporal.
- **Estratificada** — cuando la clase de interés es minoritaria, para que aparezca en todas las particiones.
- **Temporal** — obligatoria si el modelo se usará sobre datos posteriores a los de entrenamiento. Se entrena con lo anterior al corte y se evalúa con lo posterior.
- **Por grupo** — cuando varias filas pertenecen a la misma entidad. Todas sus filas caen del mismo lado.

Tres conjuntos, con papeles distintos: **entrenamiento** ajusta los parámetros, **validación** elige entre configuraciones, **prueba** se abre una sola vez, para reportar. Elegir mirando la prueba convierte su métrica en optimista y deja de estimar nada.

La validación cruzada sustituye al conjunto de validación cuando hay pocos datos, y respeta la misma estructura: por tiempo si hay orden, por grupo si hay entidades.

**Sobreajuste.** Un modelo que memoriza el entrenamiento rinde en él y falla fuera. La señal es la brecha entre ambas métricas: si la de entrenamiento supera con holgura a la de validación, está memorizando. Se corrige limitando la complejidad —regularización, menos variables, menos profundidad—, nunca añadiendo la validación al ajuste. Y se reportan **las dos** métricas juntas: publicar solo la mejor esconde exactamente lo que había que ver.

---

## 4. La métrica corresponde a la decisión

- **Declara qué decisión se toma con el modelo** y qué cuesta cada tipo de error. Una métrica que no distingue el error caro del barato optimiza lo que no importa.
- **Con clases desbalanceadas, el acierto global miente.** Se reportan las métricas por clase junto a los conteos: una tasa excelente sobre la clase mayoritaria puede convivir con una detección casi nula de la minoritaria, que suele ser la que interesa.
- **Un umbral es una decisión, no un valor por defecto.** Si el modelo produce puntuaciones, el umbral se elige con el costo declarado y se reporta cuál se usó.
- **Un solo número resumen no basta.** Va acompañado de su dispersión entre particiones o de un intervalo. Dos modelos que difieren menos que la variación entre repeticiones no se distinguen.

---

## 5. Ausencias y valores atípicos

- **La ausencia tiene un mecanismo.** No es lo mismo un dato que falta al azar que uno que falta porque el valor era extremo. Investiga por qué falta antes de decidir qué hacer, y decláralo.
- **La imputación se ajusta sobre entrenamiento**, como cualquier otro preprocesamiento. Imputar con la media del conjunto completo es fuga.
- **Imputar sin dejar rastro pierde información.** Si la ausencia puede ser informativa, se conserva un indicador de que ese valor fue imputado.
- **Un valor atípico no se elimina por incómodo.** Primero se verifica si es un error de medición o un caso real; eliminarlo cambia el fenómeno que se estudia, y esa decisión se reporta con su efecto en el resultado.

---

## 6. Lo que el modelo no dice

- **Asociación no es causa.** Un modelo predictivo ordena y anticipa; no autoriza a afirmar que mover una variable moverá el resultado. Si el encargo pide una recomendación de intervención, el diseño necesario es otro y hay que decirlo.
- **Fuera del rango observado no hay evidencia.** Las conclusiones se acotan al dominio de los datos de entrenamiento.
- **El rendimiento medido caduca.** Si la población o el proceso cambian, la métrica de hoy no describe el comportamiento de mañana. Se declara sobre qué período se midió.

---

## 7. Qué se reporta

Línea base y modelo, lado a lado. La métrica con su dispersión, y por clase si hay desbalance. Cómo se partieron los datos y por qué esa partición. Las decisiones de preprocesamiento e imputación. El umbral, si lo hay. La semilla. El período que cubren los datos. Y qué invalidaría la conclusión.

---

## 8. Errores frecuentes

| Error | Síntoma | Corrección |
|---|---|---|
| Escalar o imputar antes de partir | Métrica alta que no se sostiene en producción | Ajustar el preprocesamiento solo en entrenamiento |
| Partición aleatoria sobre datos con orden temporal | Predice el pasado con información del futuro | Partición temporal |
| Filas de la misma entidad a ambos lados | El modelo reconoce, no generaliza | Partición por grupo |
| Duplicados no eliminados antes de partir | Evalúa sobre lo que memorizó | Deduplicar antes |
| Elegir configuración mirando la prueba | La prueba deja de estimar nada | Elegir con validación; prueba una sola vez |
| Reportar acierto global con clases desbalanceadas | Excelente y sin detectar lo que importa | Métricas por clase con sus conteos |
| Reportar sin línea base | Un 94 % que no supera predecir la mayoría | Reportar siempre contra la línea base |
| Una métrica sin dispersión | Se elige entre modelos que no se distinguen | Acompañarla del intervalo o de la variación |
| Reportar solo la métrica de entrenamiento | El sobreajuste queda oculto | Reportar entrenamiento y validación juntas |
| Interpretar el modelo como causal | Recomienda intervenir sin evidencia de que funcione | Declarar el alcance como predictivo |

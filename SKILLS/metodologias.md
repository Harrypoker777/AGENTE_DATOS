<!--
Guiones de trabajo por tipo de analisis. Son valores por defecto que ceden ante
el encargo del usuario y ante el plan. Lectura bajo demanda. Objetivo: < 200
lineas de cuerpo.
-->

# Metodologías por tipo de análisis

Tres formas de trabajar según lo que el proyecto pida. **Ninguna es obligatoria.**

---

## Cómo se elige, y cuándo no se aplica

Orden de precedencia, sin excepciones:

1. **Lo que pide el usuario** en el encargo.
2. **Lo que prescribe el archivo de la etapa** del plan.
3. La metodología de aquí que corresponda al contexto.

El nivel 3 se usa **solo cuando los dos primeros callan**. Y cuando se usa, se dice en una línea cuál se adoptó, para que el usuario pueda corregirlo antes de que cueste.

| Señal en el material o en el encargo | Guion |
|---|---|
| Predecir, clasificar, estimar una probabilidad; existe un objetivo etiquetado | **Ciencia de datos** |
| Describir, comparar, segmentar, explicar qué pasó; un informe para decidir | **Análisis de datos** |
| Decidir cantidades o asignaciones bajo restricciones; minimizar costo, maximizar margen | **Análisis de optimización** |

Si hay señales de más de un guion, se declara el principal y se dice qué queda fuera. Si no hay señal clara, **se pregunta**: es una ambigüedad que cambia el resultado, no una preferencia de estilo.

---

## A. Ciencia de datos

**Arco de trabajo.** Decisión que se quiere mejorar → qué se predice y con qué se cuenta en el momento de predecir → línea base → variables disponibles a esa altura → partición según la estructura de los datos → modelo simple → evaluación → umbral por costo → reporte.

El detalle de la evaluación está en `SKILLS/evaluacion-modelos.md`; aquí va lo que gobierna el orden del trabajo.

- **El modelo se justifica por la decisión que mejora**, no por su métrica. Antes de ajustar nada, escribe qué se hará distinto con la predicción. Si no hay respuesta, el proyecto no necesita un modelo.
- **Simple primero, y de verdad.** Un modelo lineal regularizado o un árbol poco profundo antes que nada más complejo. Se sube de complejidad solo si la meta declarada no se alcanza, y el salto se registra con su motivo.
- **El criterio de parada es la meta, no la mejora marginal.** Alcanzada la meta, se para. Seguir afinando gasta tiempo y aumenta el riesgo de sobreajustar la elección al conjunto de validación.
- **Si la línea base gana, ese es el resultado.** Se reporta, y se dice qué haría falta para superarla.
- **Lo que no se pudo usar se declara**: variables descartadas por no existir al momento de decidir, y qué información se pierde con ello.

---

## B. Análisis de datos

**Arco de trabajo.** Pregunta de quien decide → qué decisión cambia según la respuesta → perfilado de los datos → comparación → hallazgo → narrativa.

- **Empieza por la decisión, no por los datos.** Si ninguna respuesta cambia lo que alguien va a hacer, el análisis sobra por interesante que sea.
- **Perfila antes de concluir:** cobertura temporal, cobertura de segmentos, nulos por columna, duplicados, cambios de definición a mitad del histórico. Un cambio de definición explica más saltos que cualquier hipótesis de negocio.
- **Un número solo no es un hallazgo.** Hace falta contra qué: el período anterior, el resto de los segmentos, la meta declarada o una expectativa previa explícita.

### Cómo se cuenta

- **Cada sección afirma algo.** El título es la afirmación, no el tema: «Las devoluciones se concentran en un canal», no «Análisis de devoluciones».
- **Orden de exposición: qué cambió → cuánto → por qué → qué hacer.** Nunca el orden en que se investigó. El camino recorrido no le interesa a quien decide.
- **La magnitud, en las dos escalas.** Relativa y absoluta, siempre juntas: un aumento del 40 % sobre doce casos no mueve ninguna decisión, y presentado solo en relativo parece que sí.
- **Nombra el mecanismo, o declara que no lo conoces.** Un hallazgo sin mecanismo es una coincidencia hasta que se demuestre otra cosa.
- **Separa lo que muestran los datos de lo que recomiendas.** Son dos secciones, y la segunda es opinión informada, no evidencia.
- **Cierra con la decisión que habilita**, no con un resumen de lo anterior.

### Trampas de esta forma de trabajo

| Trampa | Por qué engaña |
|---|---|
| Agregar segmentos que se comportan al revés | El total puede moverse en dirección contraria a todos sus componentes |
| Comparar períodos de distinta longitud o composición | La diferencia mide el período, no el fenómeno |
| Elegir el corte temporal después de ver el resultado | Cualquier serie tiene un corte que confirma cualquier tesis |
| Presentar el segmento que favorece la conclusión | Sin el resto de segmentos no se puede juzgar si es representativo |
| Un promedio sobre una distribución muy asimétrica | Describe a un caso que no existe |
| Leer causa donde hay asociación | Casi siempre hay una variable que explica ambas |

---

## C. Análisis de optimización

**Arco de trabajo.** Qué se decide → qué lo limita → qué se optimiza → verificar factibilidad → resolver → interpretar la solución → sensibilidad → recomendación.

- **Distingue decisión de dato antes de formular.** Optimizar una magnitud que el enunciado fija es rehacer el problema, y el resultado no responde a lo que se preguntó.
- **Una sola función objetivo.** Si hay dos criterios en conflicto, uno se vuelve restricción con su cota declarada, o se resuelve una frontera de compromiso; combinarlos con pesos inventados esconde la decisión dentro de un número arbitrario.
- **Unidades coherentes entre objetivo y restricciones.** Es el error más frecuente y produce una solución óptima de un problema que no era el suyo.
- **Antes de resolver, comprueba que el problema es factible y acotado.** Infactible o no acotado casi siempre es un defecto de formulación —una restricción con el signo invertido, una cota que falta—, no un fallo del solver. Y puede ser también la respuesta correcta: el modelo diciendo que lo pedido no existe.

### Interpretar la solución

- **El valor óptimo es solo una parte.** También se reporta: qué restricciones quedan activas, cuáles tienen holgura y cuánta, y qué variables quedan en cero.
- **Precios sombra:** lo que mejora el objetivo al relajar una unidad de una restricción **activa**. Valen solo dentro de un rango; fuera de él, la base cambia y el valor deja de aplicar. Reportar un precio sombra sin su rango invita a extrapolarlo, que es donde engaña.
- **Costos reducidos:** cuánto tendría que mejorar el coeficiente de una variable en cero para que entre en la solución. Responden la pregunta «¿por qué no se usa esta opción?».
- **Óptimos múltiples.** Si hay más de una solución con el mismo valor, se dice. Presentar una como «la» solución oculta que existen alternativas equivalentes, que suelen diferir en criterios que el modelo no recoge.
- **Variables enteras:** la relajación continua da una cota, no la respuesta. Redondear la solución continua no da la solución entera y a menudo ni siquiera es factible.

### Modelos de transporte y asignación

- **Comprueba el balance:** oferta total contra demanda total. Si no cuadran, se equilibra de forma explícita con un origen o un destino ficticio de costo declarado, y se dice en el reporte. Un desequilibrio silencioso convierte el modelo en otro problema.
- **La degeneración es normal** en estos modelos y no es un error: hay que reconocerla para no leer de más en los precios sombra.
- **Las rutas prohibidas se modelan como ausencia de la variable**, no con un costo muy grande: un costo grande sigue siendo elegible y puede aparecer en la solución.
- **Reporta la asignación completa, no solo el costo total.** La decisión se toma sobre quién envía a quién.

### Sensibilidad

Rango en que cada coeficiente del objetivo puede moverse sin cambiar la solución, y rango de cada término independiente en que el precio sombra sigue siendo válido. Se reporta **el umbral en que la recomendación se invierte**, que dice más que diez evaluaciones puntuales alrededor del óptimo.

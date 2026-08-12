---
name: evaluacion-modelos
description: Evalúa modelos sin engañarse — fuga de información, elección de la partición, línea base, métrica acorde a la decisión, desbalance, ausencias y qué se puede afirmar. Úsala al ajustar, comparar o reportar cualquier modelo evaluado contra datos retenidos.
---

Lee `SKILLS/evaluacion-modelos.md` y aplícalo.

Lo que más se olvida:

- **Mide la línea base antes de ajustar nada** y reporta el modelo contra ella. Un acierto del 94 % donde la clase mayoritaria es el 93 % no ha aprendido nada.
- **Busca la fuga de información antes de celebrar una métrica.** Preprocesamiento ajustado sobre todo el conjunto, variables que codifican el objetivo, duplicados entre particiones, partición aleatoria sobre datos con orden temporal, filas de una misma entidad a ambos lados, y elegir configuración mirando la prueba.
- **Una métrica notablemente mejor de lo que el problema permite es una alarma, no un hallazgo.**
- **La partición la decide la estructura de los datos:** temporal si hay orden, por grupo si hay entidades, estratificada si la clase de interés es minoritaria.
- **La prueba se abre una sola vez**, al final. Se elige con validación.
- **Con clases desbalanceadas el acierto global miente.** Métricas por clase con sus conteos, y el umbral se declara.
- Una métrica sin dispersión no permite distinguir dos modelos. Repórtala con su intervalo o su variación entre particiones.
- **Asociación no es causa.** Un modelo predictivo no autoriza a recomendar una intervención.
- Si el modelo no supera la línea base, ese es el resultado y se reporta.

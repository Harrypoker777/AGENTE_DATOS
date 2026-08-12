---
name: metodologias
description: Guiones de trabajo según el tipo de análisis — ciencia de datos, análisis descriptivo con narrativa, y optimización con programación lineal o de transporte. Úsala cuando haya que decidir cómo abordar un análisis y ni el encargo ni el plan prescriban un método.
---

Lee `SKILLS/metodologias.md` y aplica el guion que corresponda.

**No son reglas en piedra.** El orden de precedencia manda:

1. Lo que pide el usuario en el encargo.
2. Lo que prescribe el archivo de la etapa del plan.
3. El guion de esta guía.

El nivel 3 se usa solo cuando los dos primeros callan, y cuando se usa **se declara en una línea** cuál se adoptó, para que el usuario pueda corregirlo. Si hay señales de más de un guion, se declara el principal y qué queda fuera. Si no hay señal clara, se pregunta: es una ambigüedad que cambia el resultado.

Lo que más se olvida de cada guion:

- **Ciencia de datos:** escribe qué se hará distinto con la predicción antes de ajustar nada; simple primero; el criterio de parada es la meta, no la mejora marginal.
- **Análisis de datos:** un número sin comparación no es un hallazgo; la magnitud va en relativo **y** en absoluto; cada sección afirma algo en su título; se separa lo que muestran los datos de lo que se recomienda.
- **Optimización:** una sola función objetivo; unidades coherentes entre objetivo y restricciones; infactible o no acotado suele ser un defecto de formulación; los precios sombra valen solo dentro de su rango; en transporte, comprobar el balance entre oferta y demanda antes de resolver.

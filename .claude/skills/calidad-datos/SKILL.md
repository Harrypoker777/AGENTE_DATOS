---
name: calidad-datos
description: Verifica la capa de datos — pruebas sobre los datos, idempotencia de las cargas, incrementales y reproceso, husos horarios, uniones que multiplican filas y evolución del esquema. Úsala al construir o revisar cualquier cargador, transformación o escritura de datos.
---

Lee `SKILLS/calidad-datos.md` y aplícalo.

Lo que más se olvida:

- **Las pruebas van también sobre los datos, no solo sobre el código.** Volumen, unicidad, nulos, rango, totales que cuadran y cardinalidad de cada relación, en cada carga. La aserción de volumen es la que más avisa.
- **Reejecutar no puede cambiar el resultado.** Se reemplaza la partición, nunca se anexa; la escritura es atómica. Prueba operativa: corre la carga dos veces y compara conteos y sumas.
- **Antes de unir, verifica que la clave de la derecha es única**; después de unir, compara el conteo con el de la izquierda. Una unión con clave repetida multiplica filas y el total sube sin error.
- **Todo instante en UTC y con zona explícita.** Agrupar instantes como si fueran días locales desplaza registros; el cambio de horario estacional deja una hora doble y otra vacía.
- **Los tipos se declaran al leer, no se infieren**, y los identificadores se leen como texto o pierden los ceros a la izquierda.
- **Un filtro por comparación descarta los nulos en silencio.** Si deben contar, se tratan aparte.
- Decide y documenta qué pasa con los datos que llegan tarde. Elegir en silencio produce un agregado bajo y creíble.
- Cuando una comprobación falla, el proceso se detiene. Avisar después significa que alguien ya publicó la cifra.

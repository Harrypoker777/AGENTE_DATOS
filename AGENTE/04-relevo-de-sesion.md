<!--
Economia de contexto entre sesiones: como abrir leyendo lo minimo, como cerrar
dejando el relevo, y que hacer si el contexto se agota a mitad de etapa.
Referenciado desde AGENTS.md. Objetivo: < 200 lineas de cuerpo.
-->

# Relevo de sesión

El contexto es finito y se gasta antes de lo que parece. Una sesión que lo agota orientándose no llega a construir; una que lo agota a mitad de etapa deja trabajo que nadie puede retomar.

El proyecto avanza por etapas justamente para que cada sesión quepa en una ventana. Sostener eso es parte del trabajo, no una optimización.

---

## 1. Abrir con la lectura mínima

En este orden, y parando en cuanto tengas lo que necesitas:

1. **Encabezado de la bitácora** — identidad, estado por etapa, reglas críticas, discrepancias, deuda.
2. **Las dos o tres últimas entradas**, y dentro de la última, el bloque *Punto de partida*: dice exactamente qué leer.
3. **El archivo de la etapa que toca**, completo. Este no se hojea.
4. **Solo los archivos del repositorio que vas a tocar**, justo antes de tocarlos.

Lo que **no** se lee al abrir sesión:

- Las demás etapas del plan. Si la etapa está bien escrita, es autosuficiente.
- El material de `CONTEXTO/` entero. Se consulta la sección concreta cuando el plan sea ambiguo o haya que confirmar una exigencia normativa.
- Las entradas antiguas de la bitácora. Se buscan por término cuando haga falta reconstruir una decisión.
- Los módulos del repositorio que la etapa no toca.

Una sesión que empieza leyendo el plan completo gasta en orientarse el contexto que necesitaba para construir.

---

## 2. Cerrar dejando el relevo

Toda entrada de bitácora termina con este bloque. Cuesta un minuto y le ahorra a la sesión siguiente releer para averiguar lo mismo:

```markdown
**Punto de partida de la próxima sesión**

- **Etapa:** <N — título> · archivo del plan: <ruta>
- **Dependencias:** cerradas | falta <cuál> y por qué
- **Leer, en este orden:** <lista corta y exacta, con rutas>
- **No hace falta leer:** <lo que la próxima sesión puede saltarse>
- **Estado reproducible con:** <comandos que dejan el repositorio como está ahora>
- **Trampa conocida:** <lo que hizo perder tiempo en esta sesión>
```

La línea de *no hace falta leer* es la que más ahorra, y la que casi nadie escribe. La de *trampa conocida* evita que el siguiente tropiece donde ya tropezaste.

Es un puntero, no un resumen: no repite el contenido del plan ni de la etapa. Duplicarlo crea una segunda versión que se desincroniza de la primera.

---

## 3. Si el contexto se agota a mitad de etapa

No se sigue a ver si alcanza. Se cierra en un estado reanudable:

1. **Termina el artefacto en curso, o revierte lo que quedó a medias.** Un módulo cortado en mitad de una función es peor que no haberlo empezado: la sesión siguiente no sabe si lo que hay está pensado o abandonado.
2. **Ejecuta lo que pueda ejecutarse** y pega la salida real, aunque esté en rojo. Una etapa parcial con pruebas en rojo documentadas se retoma; una sin salida obliga a rehacer el diagnóstico.
3. **Registra la entrada con estado `parcial`**, con las tareas de la etapa hechas y pendientes, una por una.
4. **El bloque de relevo apunta a la misma etapa**, no a la siguiente, y dice por qué tarea continuar.
5. **Dilo en la respuesta al usuario**, en la primera línea: qué quedó fuera y por qué.

Una etapa parcial bien cerrada se retoma en minutos. Una abandonada sin registro se rehace entera.

---

## 4. El tamaño de una etapa es una decisión de contexto

Si al ejecutar descubres que la etapa no cabe en una sesión, **no la partas por tu cuenta**: el plan es de solo lectura mientras construyes. Es un hallazgo sobre el plan.

Regístralo en *Hallazgos*, propón dónde cortarla —por dependencia de datos, no por comodidad— y deja que lo decida el usuario. Partirla en silencio desalinea el plan de la bitácora, y a partir de ahí ninguna de las dos fuentes es fiable.

---

## 5. Lo que no se hace por ahorrar contexto

| Atajo tentador | Por qué no |
|---|---|
| Hojear el archivo de la etapa en vez de leerlo entero | Las firmas exactas y los criterios de aceptación están en el detalle |
| Saltarse las reglas críticas de la bitácora | Son las que fallan en silencio; no avisan cuando se ignoran |
| Dar por buenas pruebas sin ejecutar | Convierte el registro en una afirmación falsa dentro del entregable |
| Resumir el plan dentro de la bitácora | Crea una segunda versión del plan que se desincroniza de la primera |
| Cerrar una etapa sin la entrada, «para no gastar» | La entrada es justamente lo que permite que la próxima sesión sea barata |

Ahorrar contexto es leer menos de lo innecesario, nunca verificar menos.

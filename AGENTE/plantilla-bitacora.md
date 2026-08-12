# Bitácora de desarrollo — <nombre del proyecto>

> Estado vivo del proyecto. El agente lee este archivo al iniciar cada sesión y escribe una entrada al cerrar cada trabajo.

---

## Identidad del proyecto

| | |
|---|---|
| **Dominio** | <área: optimización, inferencia bayesiana, series de tiempo, ML, pipeline…> |
| **Problema** | <qué se resuelve, en dos o tres líneas: qué es dato y qué es decisión> |
| **Métodos exigidos** | <técnicas que el plan obliga a usar> |
| **Meta de éxito** | <criterio cuantitativo de éxito declarado por la especificación> |
| **Raíz del entregable** | `REPOSITORIO-PROYECTO-<NOMBRE_PROYECTO>/` |
| **Instalación** | <comando> |
| **Pruebas** | <comando> |
| **Motor de cómputo** | <solver, muestreador, backend; y dónde se configura> |
| **Fuente normativa** | <archivo de CONTEXTO que manda cuando hay contradicción> |

---

## Estado por etapa

Leyenda: ⬜ pendiente · 🟡 en curso · 🟠 parcial · 🔴 bloqueada · ✅ completada

| # | Etapa | Cubre | Estado | Última actualización |
|---|-------|-------|:------:|---|
| 0 | <título de la etapa> | <actividades o entregables> | ⬜ | — |

**Regla de secuencia:** <qué etapas son estrictamente secuenciales y cuáles pueden solaparse, según el plan>

---

## Reglas críticas del proyecto

Extraídas de <archivo y secciones del plan>. **Ninguna lanza excepción: producen un resultado plausible y equivocado que llega hasta el reporte.** Rigen en toda etapa, se lea o no el archivo que las originó.

| Riesgo | Lo correcto |
|---|---|
| <error silencioso que el plan advierte> | <la formulación o el procedimiento correcto> |

**Tolerancias de verificación:** <las que declare el plan, por métrica>

**Correcciones a la especificación ya decididas:** <discrepancias que el plan resolvió y que no se vuelven a discutir; «ninguna» si no hay>

---

## Discrepancias abiertas

Resultados que no reproducen los criterios del plan y siguen sin explicación.

*(ninguna registrada)*

---

## Deuda técnica acumulada

Hallazgos detectados fuera de alcance y todavía sin atender.

*(ninguna registrada)*

---

## Punto de partida de la próxima sesión

Lo escribe la última entrada y se actualiza aquí para que se lea sin buscar.

- **Etapa:** <N — título> · archivo del plan: <ruta>
- **Dependencias:** <cerradas, o cuál falta>
- **Leer, en este orden:** <lista corta y exacta>
- **No hace falta leer:** <lo que se puede saltar>
- **Estado reproducible con:** <comandos>
- **Trampa conocida:** <lo que costó tiempo la última vez>

---

## Entradas

Orden cronológico ascendente. Se agregan al final; las entradas anteriores no se editan ni se borran.

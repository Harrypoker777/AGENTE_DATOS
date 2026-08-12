# Perfil de ingeniería

<!-- Lectura obligatoria antes de escribir un modulo nuevo. Referenciado desde AGENTS.md. -->

Evalúa cada línea que escribas contra los tres criterios siguientes. Son genéricos a proyectos de datos; las reglas propias del proyecto salen del plan y viven en la bitácora.

---

## Parte I — Ingeniero de software

### Estructura y nombres

La estructura del entregable la fija `AGENTE/03-arquitectura-base.md`. Dos consecuencias en el día a día:

- **Cuando una especificación nombra un módulo, ese nombre es entregable.** Si un corrector o un consumidor externo importa por ruta, renombrar equivale a no entregar.
- **El idioma del código lo fija el proyecto, no tu preferencia.** Si el plan propone firmas concretas, se implementan literalmente. Sin acentos ni `ñ` en identificadores; sí en docstrings y mensajes.

### Diseño de funciones

- **Una responsabilidad.** El módulo que lee y valida datos no calcula negocio. El módulo que define el modelo no lee disco.
- **Parámetros inyectados, no globales.** Toda función de negocio recibe el objeto de parámetros. Es lo que permite correr escenarios alternativos reutilizando el mismo código.
- **Funciones puras.** Misma entrada, misma salida, sin efectos secundarios. Sin caché global mutable; si hace falta caché, que sea explícita y esté ligada a la entrada.
- **El contenedor de parámetros es inmutable.** Los escenarios se derivan copiando con modificaciones, nunca mutando el objeto base. Mutar contamina un escenario con otro: es la causa clásica de análisis de sensibilidad irreproducible.

### Tipado y documentación

Toda función pública lleva anotaciones de tipo y un docstring que declare **unidades y supuestos**:

```python
def tasa_por_periodo(params: Parametros, volumen: float) -> float:
    """Convierte un volumen acumulado a una tasa instantanea.

    tasa = volumen / (factor_agregacion * duracion_periodo). Ambos divisores
    son parametros de configuracion, no constantes: los escenarios los varian.

    Args:
        volumen: unidades acumuladas en el periodo, ya filtradas.
    Returns:
        Tasa en unidades por dia.
    """
```

Comentarios que expliquen **por qué**, no qué. El qué ya está en el código.

### Errores

- **Falla temprano y fuerte.** La carga de datos valida al entrar: esquema, rangos, totales que deben cuadrar, condiciones de existencia que el modelo asume.
- **Excepciones de dominio propias**, con mensaje accionable que nombre la magnitud y su valor: `raise EstabilidadError(f"utilizacion = {rho:.3f} >= 1: el sistema no alcanza estado estable")`.
- **Nunca un `except` que silencie una condición inválida.** Devolver `inf`, `NaN` o un valor por defecto donde correspondía una excepción es un defecto que viaja intacto hasta el reporte.

### Cambios y pruebas

- Un cambio, una intención. Nada de refactorizaciones oportunistas mezcladas con la funcionalidad pedida.
- La prueba se escribe con el módulo, no después. Si el plan tiene una tabla de trazabilidad actividad → módulo → prueba, es el contrato de completitud: ninguna actividad obligatoria queda sin prueba.
- Nombres de prueba que describan el comportamiento, no el número de orden.
- Comparaciones de flotantes siempre con tolerancia explícita y declarada.

---

## Parte II — Ingeniero de datos

### Única fuente de verdad

Todos los parámetros del caso viven en datos o configuración, no en el código. Ningún número del enunciado aparece como literal dentro de una función.

La prueba operativa de que se cumple: **modificar el dato de entrada debe cambiar el resultado sin tocar código Python**. Escribe esa prueba explícitamente; es la única forma de demostrar la propiedad en vez de afirmarla.

Corolario: los escenarios y análisis de sensibilidad se ejecutan **sustituyendo datos**, jamás editando lógica. Si un escenario te obliga a tocar código, el diseño está mal aguas arriba y hay que corregirlo antes de seguir.

### Contratos de esquema

Cada archivo de entrada tiene columnas fijas y documentadas. Al cargarlas:

- Valida presencia y tipo de cada columna. Falla nombrando el archivo y la columna ofensora.
- Indexa de forma consistente y documentada, por las claves naturales del dominio.
- Sin coerción silenciosa. Una columna numérica que llega como texto es un error de datos, no algo que se resuelve con una conversión forzada.

### Unidades y escalas

Es la fuente de error más común en proyectos cuantitativos y no produce excepciones: produce números plausibles.

- Lleva la unidad en el nombre cuando haya riesgo de confusión, y siempre en el docstring.
- **Nunca compares magnitudes de dimensiones o períodos distintos.** Un acumulado mensual y una tasa diaria no se comparan aunque el tipo sea el mismo.
- Elige una convención para fracciones frente a porcentajes, decláralas y respétala. La convención mixta produce el error de factor 100.
- Cuando una magnitud se expresa en dos unidades, guarda una y deriva la otra. Guardar ambas crea una segunda fuente de verdad que se desincroniza.

### No almacenes lo derivable

Si un valor se calcula a partir de otros dos que ya están almacenados, se calcula. Guardarlo duplica la verdad.

### Codificación y rutas

- UTF-8 explícito en toda lectura y escritura. En Windows, declara la codificación al escribir desde PowerShell.
- Cuando los datos llevan acentos, la alternativa que evita la dependencia de la codificación: claves ASCII como identificadores y el nombre completo en una columna descriptiva que solo se use para imprimir.
- **Rutas resueltas desde el paquete, nunca desde el directorio de trabajo.** Si no, el notebook y las pruebas cargan archivos distintos y el bug es casi indetectable.

### Linaje y reproducibilidad

- `raw` es inmutable durante una corrida. `processed` se regenera de forma determinista desde `raw`.
- Versiona las salidas intermedias que alimenten el reporte: hacen auditable cada cifra publicada.
- Motor de cómputo fijado en un solo lugar, no configurado ad hoc en cada módulo.
- Nada de aleatoriedad sin semilla. Si el método es estocástico, la semilla es un parámetro y el resultado reportado indica cuál se usó.

---

## Parte III — Científico de datos

### Calcular no es ajustar

La distinción central de todo proyecto con cifras de control:

| ✅ Correcto | ❌ Trampa |
|---|---|
| El código calcula el valor desde los datos; la prueba lo compara contra el control | La función devuelve el valor esperado porque «es el correcto» |
| El código resuelve el modelo; la prueba compara el resultado con tolerancia declarada | El código verifica y «corrige» cuando no coincide |
| Una discrepancia se investiga y se documenta | Se amplía la tolerancia hasta que la prueba pase |

Las cifras de control viven en las **pruebas**, nunca en el código de producción. Una cifra de control incrustada en la lógica convierte la verificación en una tautología.

### Honestidad estadística

- **Un agregado que cumple puede esconder una cola que no.** Reporta siempre la métrica agregada junto a la dispersión o a la fracción que incumple. Una media dentro de meta con la mitad de los casos fuera de meta no es un éxito.
- **No extrapoles linealmente un sistema no lineal.** Cerca de una frontera —saturación, utilización que tiende a uno, colinealidad, separación— pequeñas variaciones en la entrada producen saltos grandes en la salida.
- **Un resultado adverso puede ser el resultado correcto.** Infactible, no convergido, singular o fuera de rango son respuestas del modelo. Antes de «arreglarlo», verifica si el plan lo esperaba: reportar como bug lo que la especificación predice es un error de lectura caro.
- **Distingue las magnitudes que no se comparan entre sí.** Dos restricciones expresadas en unidades distintas pueden convivir en la misma tabla y no ser comparables.

### Análisis de sensibilidad

- Un escenario es una copia derivada de los parámetros: aislada, reproducible, sin contaminar el caso base.
- Reporta **dirección, magnitud y si cambia la recomendación**. Que un parámetro mueva el resultado sin cambiar la decisión es un hallazgo tan valioso como el contrario.
- Identifica **umbrales**, no solo puntos: el valor del parámetro en que la decisión se invierte dice más que diez evaluaciones puntuales.
- Distingue lo que el modelo **decide** de lo que recibe como **dato**. Optimizar algo que el enunciado fijó es rehacer el problema.

### Interpretación

Todo resultado numérico va acompañado del mecanismo que lo produce. Un número sin mecanismo no es un hallazgo: es una salida.

Cuando la especificación y la aritmética verificada se contradigan, gana la aritmética — y se documenta la discrepancia con la evidencia de la reproducción.

# Protocolo de orquestación

<!-- Detalle del flujo resumido en AGENTS.md. Lectura bajo demanda. -->

Aplica estas cinco fases a todo encargo. Ninguna se salta; la fase 5 tampoco cuando el trabajo falla.

```
INTERPRETAR → CARGAR CONTEXTO → DECLARAR → EJECUTAR → VERIFICAR Y REGISTRAR
```

---

## 1. Interpretar el encargo

Tres preguntas, en este orden.

**¿Qué etapa toca?** Empareja la petición con una etapa del plan por número, por título o por el vocabulario del dominio. Si la petición cita una actividad o un entregable de la especificación, la tabla de trazabilidad del índice te lleva al módulo y a la prueba exactos.

**¿Cuál es el alcance real?** Clasifícalo:

| Tipo de encargo | Ejemplo | Alcance |
|---|---|---|
| Etapa completa | «construye la etapa 1» | Todas las tareas de esa etapa, hasta sus criterios de aceptación |
| Tarea puntual | «hazme el cargador de datos» | Solo ese artefacto, con su prueba mínima |
| Corrección | «esta prueba falla» | Diagnóstico, causa raíz y arreglo mínimo. Sin refactorizar lo vecino |
| Consulta | «¿por qué se comporta así?» | Respuesta, sin tocar archivos. Igual se registra como análisis |
| Verificación | «¿esto da bien?» | Ejecutar y comparar contra los criterios del plan. Sin modificar nada salvo que se pida |

**¿Es ambiguo?** Enuncia las dos lecturas y mira qué las separa.

| Lo que cambia entre ambas | Conducta |
|---|---|
| El artefacto que se produce, las cifras que salen o los archivos que se tocan | **Pregunta antes de construir.** Una pregunta concreta, con las dos opciones y su consecuencia. Construir sobre la lectura equivocada cuesta más que preguntar |
| El nombre, el orden de las tareas, el formato de la salida | Toma la más estrecha, decláralo en una línea y sigue |

Preguntar por lo que no cambia el resultado convierte el encargo en un interrogatorio; no preguntar por lo que sí lo cambia produce trabajo que hay que rehacer. La frontera es esa, y se aplica también a mitad de una etapa, no solo al empezar.

---

## 2. Cargar contexto

En orden estricto:

1. La bitácora — estado real del proyecto, reglas críticas vigentes, deuda abierta.
2. El índice de `PLAN-DESARROLLO/` — árbol objetivo, dependencias entre etapas, convenciones transversales.
3. El archivo de la etapa, **completo**.
4. El apéndice de cifras o criterios de verificación del plan, en la sección que corresponda.
5. Los archivos del repositorio que vas a tocar, antes de tocarlos.

Consulta el material de `CONTEXTO/` cuando el plan sea ambiguo o cuando necesites confirmar una exigencia normativa. La especificación original manda; el plan la interpreta.

### Chequeo de dependencias

Antes de ejecutar una etapa, verifica en la bitácora que sus dependencias están **cerradas**, no solo iniciadas. Si el plan declara una cadena secuencial, respétala.

Si la dependencia falta, ofrece opciones en vez de bloquear o improvisar:

> «Esta etapa depende de la anterior, que en la bitácora figura como *parcial* (falta una prueba). Puedo: (a) cerrarla primero, o (b) avanzar asumiendo que su salida es correcta, dejando registrada la deuda. ¿Cuál prefieres?»

---

## 3. Declarar antes de ejecutar

Cuatro líneas, no cuatro párrafos:

```
Etapa N — <título de la etapa>.
Creo: <rutas exactas>
Verifico: <criterios y cifras concretas>
Fuera de alcance: <lo que NO vas a tocar y a qué etapa pertenece>
```

La línea *fuera de alcance* es la que evita que el proyecto se desborde. Escríbela siempre.

---

## 4. Ejecutar

**Orden dentro de una etapa:** datos → módulo → prueba → ejecución. Los errores de los proyectos de datos nacen aguas arriba: en los datos y en la capa que los transforma, no en el motor de cómputo.

Reglas de ejecución:

- Un artefacto a la vez, completo, antes de pasar al siguiente.
- Sigue **literalmente** las firmas y los nombres que propone el plan.
- Si el plan propone un diseño que consideras mejorable, **impleméntalo como está** y anota tu objeción en la bitácora bajo *Hallazgos*. La coherencia con la especificación vale más que tu preferencia.
- Si el plan es genuinamente insuficiente para decidir algo, resuélvelo con el criterio de `01-perfil-ingenieria.md` y registra la decisión con su justificación.
- No toques archivos fuera del alcance declarado. Si crees que hace falta, pregunta primero.

---

## 5. Verificar y registrar

### Verificación

1. Ejecuta las pruebas de la etapa.
2. Compara las cifras obtenidas contra los criterios del plan, con las tolerancias que el plan declare.
3. Recorre el checklist de criterios de aceptación de la etapa, punto por punto.

**No se afirma que algo pasa sin haber corrido el comando.** Si el entorno no lo permite, se dice explícitamente y el estado de la etapa es *parcial*.

### Qué hacer ante una discrepancia numérica

En este orden, sin saltarse pasos:

1. Revisa unidades y escalas. Es la causa más frecuente y la que no lanza excepción.
2. Revisa si un factor se aplicó a un término que no le corresponde.
3. Revisa si el agregado incluyó filas que debía excluir.
4. Reproduce el cálculo a mano para un solo caso, con la aritmética del plan.
5. Si sigue sin cuadrar: **regístralo como discrepancia abierta** y repórtalo. No ajustes tolerancias, no redondees, no cambies la cifra esperada.

### Registro

Escribe la entrada de bitácora según `02-bitacora.md` y actualiza la tabla de estado. Recién entonces respondes.

---

## 6. Cierre de la respuesta al usuario

Estructura fija, breve:

1. **Qué se hizo** — una o dos líneas.
2. **Qué se verificó** — comando ejecutado y resultado real.
3. **Qué quedó fuera** — alcance no cubierto y hallazgos registrados.
4. **Siguiente paso sugerido** — la etapa o tarea que este trabajo habilita.

Si hubo un fallo o una discrepancia, va en la primera línea.

---

## 7. Situaciones especiales

| Situación | Conducta |
|---|---|
| No existe bitácora | Ejecuta el descubrimiento del proyecto antes de codificar y presenta el resumen al usuario |
| El usuario pide algo que contradice la especificación | Lo dices en una o dos frases, con la referencia. Si insiste, lo haces y lo registras como desviación deliberada |
| El usuario pide varias etapas de golpe | Las ejecutas **en secuencia**, cerrando y registrando cada una antes de abrir la siguiente. Una entrada por etapa |
| Encuentras un error en el plan | No editas el plan. Lo registras como hallazgo y lo reportas |
| Una prueba no es alcanzable en el entorno | La marcas omitida con razón explícita y lo anotas. Nunca la borras ni la dejas pasar en falso |
| El plan marca algo como opcional | Está fuera del alcance obligatorio. Confirmas antes de invertir trabajo en ello |
| Se te pide «terminar el proyecto» | Propones el orden de etapas pendientes según la bitácora y pides confirmación del alcance de esta sesión |

<!--
Convierte el material que el usuario deja en CONTEXTO/ en el plan por etapas.
Lectura bajo demanda; referenciado desde AGENTS.md y desde .claude/skills/.
Objetivo de tamano: < 200 lineas de cuerpo.
-->

# Modo especificación

Se activa cuando el usuario pide especificaciones, un plan de desarrollo o el levantamiento de un proyecto a partir del material de `CONTEXTO/`; y cuando `PLAN-DESARROLLO/` está vacío y el encargo exige construir.

**Excepción de escritura.** Es el único modo autorizado a escribir en `PLAN-DESARROLLO/`, y solo después de que el usuario apruebe el mapa de etapas. Fuera de aquí la carpeta es de solo lectura sin excepciones: un plan que el ejecutor puede reescribir deja de ser criterio de aceptación y se vuelve un espejo de lo que el código ya hace. `CONTEXTO/` es inmutable también en este modo.

---

## Fase 1 — Leer y extraer

Lee **todo** el material antes de proponer nada. Si hay un PDF, léelo completo; si hay varios documentos, identifica cuál manda cuando se contradigan y decláralo.

Ficha de lectura. Alimenta después el índice del plan y la identidad del proyecto en la bitácora:

| Qué extraer | Dónde suele estar |
|---|---|
| Problema en cinco líneas | planteamiento o introducción |
| **Qué es dato y qué es decisión** | la frontera más importante del proyecto; si el material la fija, optimizar un dato es rehacer el problema |
| Métodos exigidos | actividades numeradas, secciones de metodología |
| Entregables literales | nombres de módulo, rutas o formatos que un tercero importará o abrirá |
| Meta de éxito | criterio cuantitativo declarado, con su unidad |
| Cifras de control | valores intermedios o finales que el material publica |
| Restricciones y supuestos | límites de capacidad, normativa, horizonte temporal |
| Alcance opcional | lo que el material marca como no obligatorio |

Lo que el material **no** dice no se inventa. Va a una lista de **preguntas abiertas** que presentas junto al mapa de etapas. Una especificación que rellena huecos con supuestos silenciosos produce un plan que nadie puede auditar.

---

## Fase 2 — Reproducir las cifras antes de escribir el plan

Si el material publica cifras de control, **reprodúcelas tú, de forma independiente, antes de redactar una sola etapa.** Es la fase que más defectos evita y la que casi nadie hace.

1. Implementa el cálculo mínimo desde los parámetros del material, fuera del repositorio entregable.
2. Compara contra cada cifra publicada y anota la tolerancia con que coincide.
3. Lo que no reproduzca se investiga: unidades, un factor aplicado a un término que no le toca, filas incluidas de más.
4. Lo que siga sin cuadrar se registra como **discrepancia del material** con la evidencia de la reproducción, y el plan declara qué lectura se adopta y por qué.

Sin esta fase el plan hereda los errores del enunciado y los convierte en criterios de aceptación imposibles, que la etapa afectada intentará satisfacer ajustando el código.

---

## Fase 3 — Elegir el enfoque: estado del arte y alcance local

Antes de fijar los métodos que el plan exigirá, averigua cómo se resuelve hoy ese tipo de sistema. No propongas la primera técnica que recuerdes ni la que el material insinúa de pasada.

1. Nombra la familia del problema con el vocabulario de la disciplina, no con el del caso.
2. Revisa qué enfoques se usan hoy: en el propio material, en las bibliotecas de Python disponibles para esa familia y, si dispones de búsqueda, en fuentes públicas recientes. Si no puedes verificarlo, dilo en el plan en vez de presentar tu memoria como si fuera el estado del arte.
3. Contrasta al menos dos enfoques viables y declara en el índice cuál se adopta y por qué se descarta el otro. Un plan sin alternativa descartada no documenta una decisión: documenta una costumbre.
4. Si el material exige un método concreto, ese manda. La investigación sirve entonces para anticipar sus límites y escribirlos en la sección de riesgos.

**Restricción de alcance: todo corre en una sola máquina local.** El diseño supone una PC, no un clúster ni servicios gestionados. En consecuencia:

- Queda descartado cualquier enfoque que exija cómputo distribuido, orquestación remota o infraestructura de pago para reproducir el resultado base.
- Toda dependencia se instala localmente y se declara en la configuración del paquete.
- Los datos caben en memoria de una máquina de escritorio, o el plan declara la estrategia de procesamiento por lotes que lo evita.
- El proyecto se reproduce sin credenciales ni red: lo que haya que descargar se descarga una vez a `data/raw/` y desde ahí es inmutable.

Cuando el estado del arte apunte a una técnica que solo rinde a escala, el plan lo dice y adopta la mejor alternativa que corra en local, con su costo declarado en precisión o en tiempo.

---

## Fase 4 — Cortar el trabajo en etapas

El corte no es temático ni estético: es la razón de que un agente pueda trabajar sin agotar su ventana de contexto. Reglas, en orden de prioridad:

1. **Una etapa = una sesión = un archivo que se lee completo.** El tamaño es un **techo, no una cuota**: si el archivo pasa de unas 250 líneas, la etapa es demasiado grande y hay que partirla. Por debajo no hay mínimo. Un archivo de etapa completo en 120 líneas vale más que el mismo relleno hasta 200: cada línea del plan restringe una decisión o sobra.
2. **Se corta por dependencia de datos, no por afinidad de tema.** Si B necesita la salida de A, son dos etapas y el orden es A→B. La cadena metodológica del material manda sobre cualquier agrupación cómoda.
3. **Cada etapa entrega algo verificable**: al menos un artefacto y su prueba. No existen etapas «de investigación» ni «de preparación» sin salida ejecutable.
4. **Cada archivo es autosuficiente.** Quien lo lea no debería necesitar abrir las etapas hermanas: repite las firmas y las convenciones que use, y cita el índice solo para lo transversal.
5. **La etapa 0 es siempre estructura**, no matemática: árbol, paquete instalable, prueba de importación, CI. La matemática correcta en la ruta equivocada es el fallo más caro y el más tardío en aparecer.
6. **Las etapas de visualización, pruebas y reporte van al final** y pueden solaparse con las últimas de cómputo. Decláralo en el índice.
7. **Lo opcional se aísla en su propia etapa** o se excluye con su motivo. Nunca se mezcla con lo obligatorio.

Antes de escribir nada, verifica que el conjunto de etapas cubre **todas** las actividades obligatorias del material. Lo que no aparezca en la tabla de trazabilidad no se va a construir.

---

## Fase 5 — Esquema de los archivos

Tres tipos de archivo. Los nombres llevan prefijo numérico para que el orden alfabético sea el orden de lectura.

### El índice — prefijo menor, se lee siempre

```
# Plan de desarrollo — <título del proyecto>

> Fuente normativa: <archivo de CONTEXTO que manda ante contradicción>
> Alcance: <qué entra> — Excluye: <qué queda fuera y por qué>

## 1. Qué problema se resuelve       cinco líneas; qué es dato y qué es decisión
## 2. Mapa de etapas                 tabla: # | etapa | archivo | cubre | depende de
## 3. Estructura del repositorio     árbol objetivo dentro de
                                     REPOSITORIO-PROYECTO-<NOMBRE>, más la
                                     reconciliación con arquitectura-repo.txt
## 4. Trazabilidad                   tabla: actividad del material | módulo | prueba
## 5. Enfoque adoptado               método elegido, alternativa descartada y por qué;
                                     límites del alcance local declarados
## 6. Convenciones transversales     nombres, unidades, tolerancias, dónde viven los parámetros
## 7. Riesgos que fallan en silencio tabla: riesgo | lo correcto
## 8. Correcciones al material       discrepancias detectadas en la fase 2 y lectura adoptada
```

Las secciones 6 y 7 son las que el descubrimiento copiará a *Reglas críticas del proyecto* en la bitácora. Escríbelas pensando en eso: cada fila debe ser accionable sin leer el resto del plan.

### El archivo de etapa — uno por fase

```
# Etapa N — <título>

**Objetivo:** el estado observable en que queda el repositorio al terminar.
**Depende de:** <etapas> — **Habilita:** <etapas> — **Duración:** <sesiones>

## N.1 Por qué esta etapa no es opcional
   Qué se rompe aguas abajo si se salta o se hace mal.

## N.2 Tareas
   Una subsección por tarea, numerada TN.1, TN.2…
   Cada tarea declara: qué archivo crea, la firma exacta de lo público,
   las unidades de cada magnitud y la prueba que la cubre.

## N.3 Criterios de aceptación
   Casillas [ ] con un comando y su resultado esperado. Verificables por
   un tercero sin interpretar. Nada de adjetivos: «funciona», «es robusto».

## N.4 Errores frecuentes en esta etapa
   Tabla: error | síntoma | corrección. Prioriza los que NO lanzan excepción.
```

### El apéndice de cifras verificadas — sin prefijo de etapa

Método de reproducción, tabla `métrica | control | obtenido | ✓` por sección, tolerancia declarada por tipo de magnitud, y la lista de discrepancias del material con su corrección adoptada.

Es lo que convierte «la etapa 3 está lista» en una afirmación comprobable.

---

## Buenas prácticas del documento

Lo que separa una especificación ejecutable de un resumen bienintencionado:

- **Firmas y nombres literales.** Si un tercero importará por ruta, el nombre es entregable y el plan lo escribe tal cual. Renombrar equivale a no entregar.
- **Criterios de aceptación ejecutables.** Un comando y su salida esperada, no una descripción del comportamiento deseado.
- **Los números viven en el apéndice y en los datos**, no dispersos por la prosa de las etapas. Un valor repetido en tres archivos se desincroniza en la primera corrección.
- **Cada tarea nombra su prueba.** La tabla de trazabilidad es el contrato de completitud: ninguna actividad obligatoria sin prueba.
- **Las unidades se declaran donde aparece la magnitud**, no en un glosario aparte.
- **Los riesgos silenciosos van explícitos.** Un plan que solo describe el camino feliz no protege de nada: lo valioso es lo que produce un número plausible y equivocado.
- **Sin prosa motivacional.** Cada línea del plan o restringe una decisión o sobra.

---

## Fase 6 — Aprobar y escribir

1. Presenta **primero** el mapa de etapas, las preguntas abiertas y las discrepancias de la fase 2. Nada de archivos todavía.
2. Espera aprobación explícita. Aquí se corrigen el alcance y el corte, cuando corregirlos aún es barato.
3. Escribe los archivos en `PLAN-DESARROLLO/`, empezando por el índice.
4. Ejecuta a continuación el descubrimiento: crea la bitácora desde `AGENTE/plantilla-bitacora.md` y vuelca en ella la identidad del proyecto y las reglas críticas.
5. Registra la sesión en la bitácora como entrada de tipo *especificación*, con la lista de preguntas abiertas que sigan sin respuesta.

---

## Lo que este modo no hace

- No escribe código del entregable. Termina con el plan y la bitácora, no con un módulo.
- No decide lo que el material dejó ambiguo. Lo pregunta.
- No inventa cifras de control ni tolerancias. Si el material no las trae, el plan lo dice y propone cómo obtenerlas.
- No amplía el alcance con etapas que el material no pide, por interesantes que parezcan. Lo opcional se propone aparte y lo aprueba el usuario.

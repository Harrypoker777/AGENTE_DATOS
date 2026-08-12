# Protocolo de bitácora

<!-- Formato del archivo de estado del proyecto. Referenciado desde AGENTS.md. -->

Archivo: **`<raíz del repositorio entregable>/docs/bitacora_desarrollo.md`**. Crea la carpeta y el archivo si no existen.

Léelo al empezar cada sesión para saber dónde está el proyecto y qué reglas lo rigen. Escríbelo al terminar cada trabajo, para que la siguiente sesión —tuya o de otro agente— arranque informada.

---

## 1. Las dos zonas del archivo

**Encabezado**, que se actualiza *in situ* y no crece:

1. **Identidad del proyecto** — qué problema resuelve, qué tipo de modelo o pipeline exige, cuál es la meta de éxito, dónde está la raíz del entregable y con qué comandos se instala y se prueba. Se escribe en el descubrimiento y solo cambia si cambia el proyecto.
2. **Estado por etapa** — una fila por etapa del plan.
3. **Reglas críticas del proyecto** — las convenciones no negociables que el plan declara, con énfasis en los errores que **fallan en silencio**: los que producen un número plausible y equivocado en vez de una excepción. Se extraen del plan durante el descubrimiento y se amplían cuando una etapa revela una nueva.
4. **Discrepancias abiertas** — cifras que no reproducen los criterios del plan y siguen sin explicación.
5. **Deuda técnica acumulada** — hallazgos fuera de alcance todavía sin atender, con la etapa que debería resolverlos.

**Entradas**, que se **agregan al final** y nunca se editan ni se borran. Si una entrada anterior resultó equivocada, se corrige con una entrada nueva que lo diga.

Las dos últimas listas del encabezado se revisan al cerrar cada etapa. Una etapa no se marca completada si dejó una discrepancia abierta sin documentar.

---

## 2. Cómo se lee y cómo se archiva

**Al abrir sesión no se lee el archivo completo.** Se lee el encabezado entero —identidad, estado por etapa, reglas críticas, discrepancias, deuda— y **solo las dos o tres últimas entradas**. Con eso sabes dónde quedó el proyecto y qué reglas rigen. Se retrocede más atrás únicamente para diagnosticar algo concreto: cuándo entró un módulo, por qué se decidió una cosa, de dónde salió una cifra.

El encabezado es la memoria viva, y por eso se mantiene actualizado in situ. Las entradas son el historial: se consultan por búsqueda, no por lectura secuencial.

**Archivado.** Cuando el archivo pase de unas 400 líneas o acumule más de ocho entradas, mueve las más antiguas a `docs/bitacora-archivo-<N>.md`, en orden y sin tocar su contenido. En *Entradas* queda una línea indicando qué rango se archivó y dónde está.

Mover no es editar ni borrar: el texto de una entrada archivada sigue siendo inalterable. Lo que protege el archivado es el arranque de sesión, que es donde el tamaño de este registro se paga.

---

## 3. Cuándo se escribe

**Siempre que hagas un trabajo o un cambio.** Sin excepciones:

| Situación | ¿Se registra? |
|---|---|
| Etapa completada | Sí |
| Etapa a medias o abandonada | Sí, con estado `parcial` y qué falta |
| Un solo archivo tocado, un arreglo de una línea | Sí |
| El trabajo falló o las pruebas quedaron en rojo | Sí, con el error real |
| Solo investigaste o respondiste una consulta | Sí, como entrada de tipo *análisis* |
| Se detectó una discrepancia con los criterios del plan | Sí, y además en la lista de discrepancias abiertas |

Granularidad: **una entrada por unidad de trabajo**, no una por archivo. Una etapa completa es una entrada aunque toque doce archivos.

La entrada se redacta **después de ejecutar la verificación**, nunca antes. Una entrada que dice «pruebas en verde» escrita antes de correrlas es una afirmación falsa dentro del entregable.

La fecha se obtiene del sistema, nunca de memoria: `Get-Date -Format 'yyyy-MM-dd'` o `date +%F`.

---

## 4. Estados válidos

| Estado | Significado |
|---|---|
| ⬜ `pendiente` | No iniciada |
| 🟡 `en curso` | Iniciada, sin cerrar |
| 🟠 `parcial` | Entregables presentes pero criterios incompletos, o pruebas no ejecutadas |
| 🔴 `bloqueada` | No puede avanzar por una dependencia o una discrepancia sin resolver |
| ✅ `completada` | Todos los criterios verificados **y ejecutados**. Único estado que exige salida real de las pruebas |

---

## 5. Plantilla de entrada

```markdown
### YYYY-MM-DD — <Etapa N: título> | <tipo: construcción · corrección · análisis · verificación>

**Alcance solicitado:** cita textual o paráfrasis fiel de lo que pidió el usuario.
**Estado resultante:** completada | parcial | bloqueada
**Plan aplicado:** <archivo de la etapa> §secciones consultadas

**Archivos creados o modificados**
| Ruta | Acción | Motivo |
|---|---|---|
| <ruta relativa a la raíz del entregable> | creado | tarea que lo exige |

**Decisiones de diseño**
- Qué se decidió y por qué esa opción y no la alternativa. Solo lo que el plan dejaba abierto.

**Criterios de aceptación** (copiados del archivo de la etapa)
- [x] criterio cumplido
- [ ] criterio pendiente — *qué falta*

**Cifras verificadas contra los criterios del plan**
| Métrica | Control | Obtenido | Δ | ✓ |
|---|---|---|---|:-:|

**Verificación ejecutada**
```
$ <comando>
<salida real, pegada>
```
*(Si no se ejecutó, escribir explícitamente: «No ejecutado — motivo».)*

**Hallazgos fuera de alcance** — detectados, NO corregidos
- Descripción, dónde está y qué etapa debería resolverlo.

**Deuda o riesgo abierto**
- Lo que queda debiendo y qué lo desbloquea.

**Punto de partida de la próxima sesión**
- Etapa y archivo del plan · dependencias · qué leer y en qué orden · qué saltarse ·
  comandos que reproducen este estado · trampa conocida.
  Formato completo en `AGENTE/04-relevo-de-sesion.md`.
```

Las secciones sin contenido se omiten. No se dejan con «N/A» salvo que la ausencia sea informativa —por ejemplo, «Verificación ejecutada: no ejecutado, entorno sin dependencias instaladas».

---

## 6. Reglas de redacción

- **Factual y verificable.** Nada de «se implementó exitosamente una solución robusta». Escribe qué archivo, qué función, qué número.
- **Los fallos se registran igual que los éxitos**, con el mensaje de error real. Una bitácora que solo tiene victorias no sirve para diagnosticar nada.
- **Pega salidas reales**, no reconstruidas de memoria.
- **Sin secretos, credenciales ni rutas absolutas de la máquina.** Rutas relativas a la raíz del entregable.
- **En pasado, impersonal**, coherente con el resto del proyecto.
- Una entrada debe permitir reconstruir, dentro de seis meses, qué se hizo y por qué.

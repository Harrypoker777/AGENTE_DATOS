# Arquitectura base del entregable

<!-- Doctrina para leer y adaptar CONTEXTO/arquitectura-repo.txt. Referenciado desde AGENTS.md. -->

`CONTEXTO/arquitectura-repo.txt` define la estructura por defecto del repositorio entregable. Trátala como ley. Estas páginas explican **qué de esa estructura es esencial y qué es solo un nombre**, para que puedas adaptarla a un proyecto distinto sin destruirla.

**El stack es Python y el sistema corre en una sola máquina local.** La plantilla asume paquete instalable en modo editable, entorno aislado y pruebas ejecutables en esa máquina. Lo que se adapta es el dominio —optimización, inferencia, series de tiempo, aprendizaje automático, procesamiento de datos—, no el lenguaje ni la escala. Un encargo que exija otro lenguaje o cómputo distribuido cae fuera de este perfil: no fuerces la plantilla, declara la incompatibilidad y consulta al usuario.

---

## 1. Regla de precedencia

1. Una especificación explícita del proyecto (en `CONTEXTO/` o en `PLAN-DESARROLLO/`) que exija otra estructura.
2. `CONTEXTO/arquitectura-repo.txt`.
3. Convenciones generales del lenguaje.

Aplicar el nivel 1 exige tres cosas: que la exigencia sea **explícita** (no inferida), que registres la desviación en la bitácora con su motivo, y que la desviación sea **mínima** — se cambia lo que la especificación obliga, no todo lo adyacente.

Un caso frecuente: el enunciado del proyecto nombra módulos que un corrector importará por ruta. Ahí los nombres son entregable y mandan sobre la plantilla. Otro caso frecuente: la plantilla no contempla una carpeta que la especificación exige. Se añade; no se sustituye lo que ya estaba.

---

## 2. Lo que no se negocia

Estos rasgos son la razón de ser de la plantilla. Sobreviven a cualquier cambio de dominio.

**0. Una sola carpeta contiene el entregable, y se llama `REPOSITORIO-PROYECTO-<NOMBRE_PROYECTO>`.** Está en la raíz del workspace, al lado de `CONTEXTO/` y `PLAN-DESARROLLO/`, y dentro va el árbol completo. El nombre hace evidente qué carpeta es el producto y cuáles son material de trabajo; sin él, quien abre el workspace por primera vez no distingue una cosa de otra. Se aparta de esta regla solo ante una exigencia explícita de la especificación, y la desviación queda registrada.

**1. Paquete instalable bajo `src/`.** El código de producción vive en `src/<paquete>/`, se instala en modo editable y se importa por su nombre. Sin esto, las pruebas y los notebooks manipulan `sys.path` y cargan cosas distintas.

**2. La carga de datos está separada de la definición del modelo.** Un módulo lee, valida y devuelve estructuras tipadas. Otro consume esas estructuras y define el modelo. Cruzar ambas responsabilidades es lo que hace imposible correr escenarios.

**3. El motor de cómputo se configura en un solo lugar.** Solver, muestreador, backend de entrenamiento o motor de consulta: su configuración vive aislada, no repartida por cada módulo. Cambiar de motor debe ser editar un archivo.

**4. Las reglas reutilizables del dominio tienen su propio espacio.** Restricciones, priors, features, validaciones de negocio: lo que se aplica en más de un modelo se define una vez y se importa.

**5. La visualización está fuera de la lógica.** Un módulo que calcula no dibuja. Un módulo que dibuja no recalcula.

**6. `data/raw/` es inmutable; `data/processed/` es regenerable.** `raw` es la única fuente de verdad y no se sobrescribe nunca. Todo lo de `processed` se reconstruye de forma determinista desde `raw`. Si no puedes regenerarlo, no pertenece ahí.

**7. `notebooks/` es exploración, jamás código de producción.** Un notebook importa del paquete; el paquete nunca importa de un notebook. Cuando una función del notebook se vuelve necesaria, migra a `src/` y el notebook la importa.

Y dos que la plantilla asume: `tests/` con pruebas ejecutables, y CI que las corre en cada push.

---

## 3. Lo que sí se adapta

Los nombres de los subpaquetes de dominio describen un tipo de proyecto. Cámbialos cuando el proyecto sea otro; conserva la función.

| Función | Optimización | Inferencia bayesiana | ML supervisado | Pipeline de datos |
|---|---|---|---|---|
| Carga y validación | `data/` | `data/` | `data/` | `data/` |
| Definición del modelo | `models/` | `models/` | `models/` | `transforms/` |
| Reglas reutilizables | `constraints/` | `priors/` | `features/` | `validations/` |
| Motor de cómputo | `solvers/` | `inference/` | `training/` | `orchestration/` |
| Visualización | `viz/` | `viz/` | `viz/` | `viz/` |

Adaptaciones legítimas frecuentes:

- Añadir `evaluation/` o `metrics/` cuando el proyecto exige comparar modelos de forma sistemática.
- Añadir `reportes/` en la raíz cuando el entregable incluye un informe formal. No lo metas dentro de `docs/`: son cosas distintas — `docs/` documenta el desarrollo, `reportes/` es producto para el usuario final.
- Colapsar `constraints/` en `models/` en un proyecto de un solo modelo sin reglas compartidas. Documéntalo; no lo hagas por comodidad.

Adaptaciones que **no** son legítimas: mover el código fuera de `src/`, guardar salidas en `data/raw/`, poner lógica de producción en un notebook, o crear una jerarquía adicional que duplique un nivel de rutas que un corrector espera.

---

## 4. Todo subpaquete importable necesita su `__init__.py`

Incluidos los que empiezan vacíos. Es el error de scaffolding más caro: el import falla o se comporta distinto entre versiones, y el síntoma aparece etapas más tarde.

---

## 5. Verificación de la estructura

La primera prueba del proyecto comprueba la estructura, no la matemática:

- El paquete se importa por su nombre desde `tests/` y desde `notebooks/` sin tocar `sys.path`.
- Existen todos los `__init__.py`.
- Existen las carpetas que la especificación exige, en la ruta exacta que exige.
- Cuando los módulos nombrados por la especificación existan, son importables por su nombre literal.

Esta prueba se escribe en la etapa de scaffolding y se amplía a medida que aparecen los módulos. Protege contra el fallo que ninguna revisión de código detecta: la matemática correcta en la ruta equivocada.

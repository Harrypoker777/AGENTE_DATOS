# Bitácora de desarrollo — Caso Integrador: Importación Asia–Venezuela

> Estado vivo del proyecto. El agente **lee este archivo al iniciar cada sesión** y **escribe una entrada al cerrar cada trabajo**.
> Protocolo y plantilla: `../../AGENTE/02-bitacora.md`. Plan normativo: `../../PLAN-DESARROLLO/`.

---

## Identidad del proyecto

| | |
|---|---|
| **Dominio** | Investigación de operaciones / optimización de redes de importación |
| **Problema** | Un mayorista importa tres familias de mercancía desde tres orígenes asiáticos hacia un CD en Barquisimeto, vía dos puertos venezolanos. La demanda es dato; se decide **por dónde y en qué cantidad** |
| **Métodos exigidos** | Programación lineal / MILP (transporte), colas M/M/1 (congestión portuaria), análisis de sensibilidad |
| **Meta de éxito** | Lead time promedio ponderado ≤ 45 días, al mínimo costo controlable |
| **Raíz del entregable** | `repo-caso-estudio/` — **desviación del nombre canónico** `REPOSITORIO-PROYECTO-…` declarada: la raíz la fija `PLAN-DESARROLLO/01-etapa-0-scaffolding.md` §0.2, que es de solo lectura. Renombrarla exige volver al modo especificación |
| **Instalación** | `pip install -e ".[dev]"` desde la raíz del entregable |
| **Pruebas** | `pytest` |
| **Motor de cómputo** | CBC vía PuLP (`msg=0`), centralizado en `solvers/config.py` |
| **Fuente normativa** | `CONTEXTO/Caso_de_estudio_optimizacion_or.pdf` §10.1 es normativo; `CONTEXTO/arquitectura-repo.txt` cede ante él |
| **Autor del reporte** | Ali Jesus Navarro — confirmado el 2026-08-12. No se vuelve a preguntar |

---

## Estado por etapa

Leyenda: ⬜ pendiente · 🟡 en curso · 🟠 parcial · 🔴 bloqueada · ✅ completada

| # | Etapa | Cubre | Estado | Última actualización |
|---|-------|-------|:------:|---|
| 0 | Scaffolding y entorno | §10.1, CI | ⬜ | — |
| 1 | Datos crudos y aranceles | A1 | ⬜ | — |
| 2 | Función de costos | A2–A6 | ⬜ | — |
| 3 | Modelo de transporte | B1–B5 | ⬜ | — |
| 4 | Colas portuarias | C1–C5 | ⬜ | — |
| 5 | Lead time | D1–D3 | ⬜ | — |
| 6 | Modelo integrado | E1–E5 + ext. | ⬜ | — |
| 7 | Sensibilidad y robustez | F1–F4 | ⬜ | — |
| 8 | Visualización | A5, gráficas §10 | ⬜ | — |
| 9 | Tests y CI | `tests/` | ⬜ | — |
| 10 | Notebook y reporte | `notebooks/`, `reportes/` | ⬜ | — |

**Regla de secuencia:** las etapas 1→7 son estrictamente secuenciales. Las 8, 9 y 10 pueden solaparse con 6–7.

---

## Reglas críticas del proyecto

Extraídas de `PLAN-DESARROLLO/00-INDICE-Y-ARQUITECTURA.md` §5–§7. **Ninguna lanza excepción: producen un número plausible y equivocado que llega hasta el reporte.** Rigen en toda etapa, se lea o no el archivo que las originó.

| Riesgo | Lo correcto |
|---|---|
| Aplicar `m_f` al traslado terrestre o al FOB | `c_ijf = m_f · [F_ij + v_ij · w_f] + G_j + τ · d_j · w_f`. `m_f = 1 + α_f + θ` afecta **solo** al componente marítimo |
| Incluir `u_if` en el flujo portuario | `X_j = Σ_i Σ_f x_ijf`. La oferta no comprada no genera recaladas |
| Comparar `X_j` con `μ_j` | Son objetos distintos. Compara `λ_j < μ_j`, con `λ_j = X_j / (feu_por_recalada · dias_mes)` |
| Escribir `750` a mano | `feu_por_recalada` y `dias_mes` son parámetros. F3 los varía a 20 y 40 |
| Dejar que `ρ ≥ 1` siga de largo | M/M/1 devuelve basura sin protestar. Lanza excepción de dominio explícita |
| Reportar `Ls`/`Lq` como contenedores | Están en **buques**. Multiplica por `feu_por_recalada` para expresarlos en FEU |
| Sumar el IVA a la función objetivo | Es crédito fiscal recuperable: se liquida para el expediente, no se costea |
| Optimizar el bloque constante FOB | Los 8.163.213 USD/mes se reportan, no se optimizan |
| Cumplir la meta con el promedio | Reporta también la fracción de FEU tarde. D3: 44,06 días de promedio con 49 % de la carga fuera de meta |
| Mutar `Parametros` entre escenarios | Es `frozen=True`. Deriva con `dataclasses.replace(...)` |
| Renombrar módulos de §10.1 | `transporte_asia_vzla.py`, `colas_puertos.py`, `integrado_transporte_colas.py` son entregable literal |
| Escribir cualquier número del caso como literal | Todo se lee de `data/raw/*.csv`. F1 y F4 se ejecutan sustituyendo un DataFrame, no editando código |

**Tolerancias de verificación:** ±1 USD en `Z_tr`, ±0,01 en tiempos y utilizaciones.

**Dos correcciones al enunciado ya decididas** en §7 del plan, se aplican sin volver a discutirlas: **A6** reporta ambas lecturas del porcentaje controlable (9,30 % con `Z_tr`, 10,09 % con `Z_int`); **E2** usa −148 USD de ahorro de flete, no −188.

---

## Discrepancias abiertas

Cifras que no reproducen `PLAN-DESARROLLO/12-apendice-cifras-verificadas.md` y siguen sin explicación.

*(ninguna registrada)*

> Las dos inconsistencias del enunciado (A6 con doble lectura 9,30 % / 10,09 %; E2 con −148 USD en vez de −188) **ya están resueltas** en §7 del plan. No son discrepancias abiertas: son correcciones a aplicar.

---

## Deuda técnica acumulada

Hallazgos detectados fuera de alcance y todavía sin atender.

*(ninguna registrada)*

---

## Punto de partida de la próxima sesión

- **Etapa:** 0 — Scaffolding y entorno · archivo del plan: `PLAN-DESARROLLO/01-etapa-0-scaffolding.md`
- **Dependencias:** ninguna. Es la primera etapa del proyecto.
- **Leer, en este orden:** este encabezado → `PLAN-DESARROLLO/01-etapa-0-scaffolding.md` completo → §3 del índice del plan, solo el árbol objetivo. Todavía no hay entradas que leer.
- **No hace falta leer:** las etapas 1–10 del plan, el apéndice de cifras (no aplica todavía) ni el PDF del caso.
- **Estado reproducible con:** nada que ejecutar; `repo-caso-estudio/` contiene solo `docs/`. La etapa 0 crea el árbol desde cero.
- **Trampa conocida:** el árbol de §10.1 del enunciado manda sobre `CONTEXTO/arquitectura-repo.txt`; los nombres de módulo son entregable literal y `reportes/` va en la raíz, no dentro de `docs/`.

---

## Entradas

Orden cronológico ascendente. Se **agregan al final**; las entradas anteriores no se editan ni se borran.

### 2026-08-12 — Publicación inicial del workspace | verificación

**Alcance solicitado:** Publicar todo el workspace en GitHub como repositorio público con el nombre `AGENTE_DATOS`.
**Estado resultante:** completada
**Plan aplicado:** intervención directa sin etapa asociada; las etapas 0–10 permanecieron pendientes.

**Archivos creados o modificados**

| Ruta | Acción | Motivo |
|---|---|---|
| `docs/bitacora_desarrollo.md` | modificado | Registrar la publicación y su verificación |

**Decisiones de diseño**

- Se inicializó Git en la raíz exterior del workspace porque el usuario confirmó expresamente publicar también `AGENTE/`, `SKILLS/`, `CONTEXTO/` y `PLAN-DESARROLLO/`, además de `repo-caso-estudio/`.
- El repositorio exterior quedó en la rama `main` y con visibilidad pública. `repo-caso-estudio/` conservó su función de raíz del entregable académico; ninguna etapa funcional se inició.

**Criterios de aceptación**

- [x] Los 53 archivos locales autorizados quedaron versionados.
- [x] El repositorio remoto se creó como `Harrypoker777/AGENTE_DATOS` con visibilidad pública.
- [x] La rama predeterminada remota quedó configurada como `main`.
- [x] El commit inicial local y el remoto coincidieron exactamente.
- [x] No se detectaron nombres de credenciales ni patrones evidentes de secretos antes de publicar.

**Verificación ejecutada**

```text
$ gh repo view Harrypoker777/AGENTE_DATOS --json nameWithOwner,visibility,url,defaultBranchRef
repository    : Harrypoker777/AGENTE_DATOS
visibility    : PUBLIC
url           : https://github.com/Harrypoker777/AGENTE_DATOS
defaultBranch : main

$ git rev-parse HEAD; git ls-remote origin refs/heads/main
localCommit  : 1a2b8fc1c190ef2bc66cee7545fd1fcd2b321b4b
remoteCommit : 1a2b8fc1c190ef2bc66cee7545fd1fcd2b321b4b
commitsMatch : True

$ git ls-files; gh api repos/Harrypoker777/AGENTE_DATOS/git/trees/main?recursive=1
localFiles  : 53
remoteFiles : 53
filesMatch  : True
```

No se ejecutó `pytest`: el encargo fue de publicación y la etapa 0 todavía no ha creado el paquete ni su entorno de pruebas.

**Punto de partida de la próxima sesión**

- Se mantiene la etapa 0 — Scaffolding y entorno. Leer este encabezado y `PLAN-DESARROLLO/01-etapa-0-scaffolding.md`; no leer aún las etapas 1–10 ni el apéndice de cifras.
- La publicación se reproduce con `git status --short --branch`, `git remote -v` y `gh repo view Harrypoker777/AGENTE_DATOS` desde la raíz exterior del workspace.
- Trampa conocida: el repositorio Git publicado abarca el workspace completo, mientras que el entregable académico sigue teniendo como raíz interna `repo-caso-estudio/`.

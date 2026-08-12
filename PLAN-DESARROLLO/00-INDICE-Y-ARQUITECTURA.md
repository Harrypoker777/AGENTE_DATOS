# Plan de Desarrollo — Caso Integrador: Importación Asia–Venezuela

> **Rol asumido:** ingeniería de optimización / investigación de operaciones.
> **Fuente normativa:** `CONTEXTO/Caso_de_estudio_optimizacion_or.pdf` (31 pp.) + `CONTEXTO/arquitectura-repo.txt`.
> **Alcance:** todas las actividades obligatorias (Partes A–F, §10 Entregables). **Excluye la Parte G**, marcada como opcional en el enunciado.

---

## 1. Qué problema se está resolviendo

Mayorista del Centro C.A. importa tres familias de mercancía desde tres orígenes asiáticos (Shanghái, Ningbo, Busan) hacia un CD en Barquisimeto, entrando por dos puertos venezolanos (La Guaira, Puerto Cabello). El estudio de mercado ya fijó **qué** importar y **cuánto** (demanda `D_f` es dato, no decisión). Falta decidir **por dónde y en qué cantidad**.

La dificultad del caso es una **doble tensión**:

1. **Peso vs. puerto.** La Guaira tiene cargo fijo bajo y tarifa por tonelada alta, pero está a 360 km del CD. Puerto Cabello tiene cargo fijo alto y tarifa por tonelada baja, a 160 km. Existe un **peso de indiferencia** `w*` que separa ambos regímenes.
2. **Arancel como amplificador.** Los tributos se liquidan sobre CIF, y el CIF incluye el flete. Por tanto el arancel multiplica el componente marítimo por `m_f = 1 + α_f + θ` y **desplaza `w*`**. La clasificación arancelaria deja de ser un trámite y pasa a ser un parámetro de diseño de la red.
3. **Congestión endógena.** El flujo asignado a un puerto alimenta su tasa de llegadas, y la espera M/M/1 crece de forma no lineal. Enviar un FEU adicional encarece a **todos** los FEU de ese puerto.

La cadena metodológica es estrictamente secuencial y debe respetarse:

```
x_ijf  →  X_j = Σ_i Σ_f x_ijf  →  λ_j(X_j)  →  Ws_j(X_j)  →  costo total y lead time
```

**Meta de servicio:** lead time promedio ponderado ≤ 45 días.

---

## 2. Mapa de etapas

Las etapas están ordenadas por dependencia. Ninguna etapa debe iniciarse sin que la anterior pase sus criterios de aceptación: **el 80 % de los errores en este caso se originan en la matriz de costos, no en el solver.**

| # | Etapa | Archivo del plan | Cubre | Depende de |
|---|-------|------------------|-------|------------|
| 0 | Scaffolding y entorno | [01-etapa-0-scaffolding.md](01-etapa-0-scaffolding.md) | §10.1 estructura, CI | — |
| 1 | Datos crudos y aranceles | [02-etapa-1-datos-y-aranceles.md](02-etapa-1-datos-y-aranceles.md) | A1 | 0 |
| 2 | Función de costos | [03-etapa-2-costos-parte-A.md](03-etapa-2-costos-parte-A.md) | A2–A6 | 1 |
| 3 | Modelo de transporte | [04-etapa-3-transporte-parte-B.md](04-etapa-3-transporte-parte-B.md) | B1–B5 | 2 |
| 4 | Colas portuarias | [05-etapa-4-colas-parte-C.md](05-etapa-4-colas-parte-C.md) | C1–C5 | 3 |
| 5 | Lead time | [06-etapa-5-leadtime-parte-D.md](06-etapa-5-leadtime-parte-D.md) | D1–D3 | 4 |
| 6 | Modelo integrado | [07-etapa-6-integrado-parte-E.md](07-etapa-6-integrado-parte-E.md) | E1–E5 + extensión | 5 |
| 7 | Sensibilidad y robustez | [08-etapa-7-sensibilidad-parte-F.md](08-etapa-7-sensibilidad-parte-F.md) | F1–F4 | 6 |
| 8 | Visualización | [09-etapa-8-visualizacion.md](09-etapa-8-visualizacion.md) | A5, gráficas §10 | 2, 4, 7 |
| 9 | Tests y CI | [10-etapa-9-tests-y-ci.md](10-etapa-9-tests-y-ci.md) | `tests/` §10 | 1–7 |
| 10 | Notebook y reporte | [11-etapa-10-notebook-y-reporte.md](11-etapa-10-notebook-y-reporte.md) | `notebooks/`, `reportes/` | 1–9 |
| — | Apéndice de cifras verificadas | [12-apendice-cifras-verificadas.md](12-apendice-cifras-verificadas.md) | §11 Cifras de Control | — |

> **Recomendación de ejecución:** las etapas 8, 9 y 10 pueden solaparse parcialmente con 6–7, pero las etapas 1→7 son estrictamente secuenciales.

---

## 3. Estructura del repositorio

El enunciado (§10.1) es **normativo**: los scripts de corrección importan los módulos por ruta. `CONTEXTO/arquitectura-repo.txt` es una plantilla genérica del curso; donde ambos difieren, **manda el PDF**.

### Reconciliación de ambas fuentes

| Elemento | `arquitectura-repo.txt` | PDF §10.1 | Decisión |
|---|---|---|---|
| `models/` | `production_planning.py`, `facility_location.py` | `transporte_asia_vzla.py`, `colas_puertos.py`, `integrado_transporte_colas.py` | **PDF** (nombres exigidos) |
| `data/` (paquete) | solo `loaders.py` | `aranceles.py` + `loaders.py` | **PDF** |
| `reportes/` | ausente | exigido en la raíz | **PDF** |
| `.github/workflows/`, `pyproject.toml`, `.gitignore`, `LICENSE` | presentes | no mencionados | **Conservar** (no hay conflicto; el PDF pide reproducibilidad) |
| `data/processed/` | presente | no mencionado | **Conservar** |

### Árbol objetivo

```
repo-caso-estudio/                      # raíz del repositorio git
├── README.md
├── pyproject.toml
├── .gitignore
├── LICENSE
├── .github/
│   └── workflows/
│       └── ci.yml
├── data/
│   ├── raw/                            # PARÁMETROS — única fuente de verdad
│   │   ├── partidas.csv
│   │   ├── familias.csv
│   │   ├── tarifas_maritimas.csv
│   │   ├── puertos.csv
│   │   ├── oferta.csv
│   │   ├── demanda.csv
│   │   ├── transitos.csv
│   │   └── parametros_globales.csv
│   └── processed/                      # salidas intermedias reproducibles
├── src/
│   └── proyecto_or/
│       ├── __init__.py
│       ├── data/
│       │   ├── __init__.py
│       │   ├── aranceles.py            # catálogo de partidas y α_f ponderado
│       │   └── loaders.py              # tarifas, distancias, oferta, demanda
│       ├── models/
│       │   ├── __init__.py
│       │   ├── costos.py               # costo_total(origen, puerto, familia)
│       │   ├── transporte_asia_vzla.py
│       │   ├── colas_puertos.py
│       │   └── integrado_transporte_colas.py
│       ├── constraints/
│       │   ├── __init__.py
│       │   └── transporte.py
│       ├── solvers/
│       │   ├── __init__.py
│       │   └── config.py
│       └── viz/
│           ├── __init__.py
│           ├── envolvente.py
│           ├── congestion.py
│           └── escenarios.py
├── notebooks/
│   └── caso_integrador.ipynb
├── tests/
│   ├── test_aranceles.py
│   ├── test_costos.py
│   ├── test_transporte.py
│   ├── test_colas.py
│   ├── test_leadtime.py
│   ├── test_integrado.py
│   └── test_sensibilidad.py
├── reportes/
│   ├── reporte_final.docx
│   └── reporte_final.pdf
└── docs/
```

**Tres reglas que el enunciado subraya explícitamente:**

1. Toda carpeta importada como subpaquete necesita su propio `__init__.py` — **incluidas** `constraints/`, `solvers/` y `viz/`.
2. `reportes/` va en la raíz, al mismo nivel que `notebooks/`, `tests/` y `docs/`. `docs/` **no** sustituye al reporte académico.
3. Los tres módulos de `models/` listados en §10.1 son obligatorios. `costos.py` se añade a ellos, no los sustituye.

> `models/costos.py` no está nombrado en §10.1 pero es imprescindible: la Parte A exige una función `costo_total` reutilizable por B, E y F. Ubicarla como cuarto módulo de `models/` cumple la regla «cualquier modelo adicional se suma a ellos».

---

## 4. Trazabilidad: actividad → entregable → prueba

Esta tabla es el contrato de completitud del proyecto. Ninguna actividad obligatoria queda sin código y sin prueba.

| Act. | Exigencia | Módulo | Test |
|------|-----------|--------|------|
| A1 | α_f ponderado desde CSV = 12,0 / 20,0 / 17,0 % | `data/aranceles.py` | `test_aranceles.py::test_alpha_ponderado` |
| A2 | `costo_total(origen, puerto, familia)` sin literales | `models/costos.py` | `test_costos.py::test_sin_literales` |
| A3 | 18 costos unitarios; SHA→PC/F1 = 5.422,95; NGB→LG/F3 = 3.634,80 | `models/costos.py` | `test_costos.py::test_costos_ejemplo` |
| A4 | `w*_i(1)` y `w*_i(m_f)`; el arancel desplaza `w*` hacia arriba | `models/costos.py` | `test_costos.py::test_pesos_indiferencia` |
| A5 | 6 rectas, 3 paneles, envolvente inferior, 8 ≤ w ≤ 32 | `viz/envolvente.py` | inspección + `test_costos.py::test_envolvente` |
| A6 | Bloque constante = 8.163.213 USD/mes; plan idéntico | `models/transporte_asia_vzla.py` | `test_transporte.py::test_invariancia_bloque` |
| B1 | Formulación con índices correctos | `models/transporte_asia_vzla.py` | `test_transporte.py::test_estructura` |
| B2 | Σ u_if = 25, concentrada en Busan | idem | `test_transporte.py::test_balance` |
| B3 | Z_tr = 837.301,40; X_LG = 75, X_PC = 100; LP = MILP | idem | `test_transporte.py::test_optimo_base` |
| B4 | Efecto peso/arancel + efecto cupo (10 FEU desviados) | `notebooks/` + análisis | `test_transporte.py::test_efecto_cupo` |
| B5 | Unicidad del óptimo | idem | `test_transporte.py::test_unicidad` |
| C1 | λ_j, ρ_j < 1, notación de Kendall | `models/colas_puertos.py` | `test_colas.py::test_conversion` |
| C2 | ρ, Lq, Ls, Wq, Ws + Ley de Little | idem | `test_colas.py::test_little` |
| C3 | +5,1 % llegadas → +50 % espera en PC | idem | `test_colas.py::test_no_linealidad` |
| C4 | X_LG^máx = 450, X_PC^máx = 300 | idem | `test_colas.py::test_flujo_maximo` |
| C5 | λ_base,PC = 2,95 → X_PC^máx = 37; K_LG ≥ 138 | idem | `test_colas.py::test_frontera_estabilidad` |
| D1 | LT(i,j) por ruta activa | `models/colas_puertos.py` (+ helper) | `test_leadtime.py::test_lt_por_ruta` |
| D2 | LT promedio ponderado ≈ 41,91 ≤ 45 | idem | `test_leadtime.py::test_lt_promedio` |
| D3 | Ws_PC duplicado → 44,06 días pero 85/175 FEU (49 %) tarde | idem | `test_leadtime.py::test_estres_d3` |
| E1 | Z_int = 916.051,40; espera = 78.750 (8,6 %) | `models/integrado_transporte_colas.py` | `test_integrado.py::test_costo_omitido` |
| E2 | K_PC = 140 → neto +5.227 USD/mes (no conviene) | idem | `test_integrado.py::test_ampliar_pc` |
| E3 | μ_PC = 3,4 → ahorro 33.750 USD/mes > 30.000 | idem | `test_integrado.py::test_mas_servicio` |
| E4 | Enumeración: PC = 85, LG = 90, Z_int ≈ 910.125 | idem | `test_integrado.py::test_optimo_integrado` |
| E5 | Sin K_LG: PC = 70, LG = 105; valor del cupo ≈ 2.631 | idem | `test_integrado.py::test_valor_cupo_lg` |
| E-ext | Meta de 45 días como restricción no lineal | idem | `test_integrado.py::test_meta_servicio` |
| F1 | Pesos ±20 %: −20 % cambia el plan, +20 % no | `models/` + escenarios | `test_sensibilidad.py::test_pesos` |
| F2a | Demanda +20 % con cupos actuales → **Infeasible**, déficit 20 FEU | idem | `test_sensibilidad.py::test_infactible` |
| F2b | PC = 120 vs LG = 120: menor flete ≠ menor costo total | idem | `test_sensibilidad.py::test_ampliacion` |
| F2c | 210 FEU por PC → LT 47,03 días (incumple) | idem | `test_sensibilidad.py::test_extremo` |
| F3 | 20 y 40 FEU/recalada: cambia la magnitud, no la recomendación | idem | `test_sensibilidad.py::test_supuesto_recalada` |
| F4 | α_F2 crítico = 26,2 %; exoneración F1 no cambia el plan | idem | `test_sensibilidad.py::test_politica_arancelaria` |
| §10 | Notebook + reporte DOCX/PDF | `notebooks/`, `reportes/` | revisión manual |

---

## 5. Convenciones de ingeniería

Estas convenciones se aplican en todas las etapas y son la razón por la que el proyecto resiste los escenarios de la Parte F sin reescrituras.

### 5.1 Parámetros fuera del código

El enunciado lo exige dos veces (A2 y «Sobre las tarifas arancelarias del caso»). **Ningún número del caso debe aparecer como literal dentro de una función.** Todo se lee de `data/raw/*.csv`. Consecuencia práctica: F4 (sobretasa arancelaria) y F1 (pesos ±20 %) se ejecutan sustituyendo un DataFrame, no editando código.

### 5.2 Firma canónica de la función de costos

```python
def costo_total(origen: str, puerto: str, familia: str) -> float:
    """m_f * C_mar(origen, puerto, w_f) + C_ter(puerto, w_f), con
    m_f = 1 + alpha_f + theta. Todos los parametros -- F_ij, v_ij, G_j,
    d_j, tau, alpha_f, theta, w_f -- se leen de data/raw/*.csv."""
```

Se implementa sobre un objeto `Parametros` inyectable (dataclass cargada por `loaders.py`), de modo que los escenarios de la Parte F reutilicen la misma función con parámetros distintos.

### 5.3 Unidades: la fuente de error más común del caso

| Magnitud | Unidad | Error típico |
|---|---|---|
| `x_ijf`, `X_j`, `K_j`, `S_if`, `D_f` | FEU/mes | comparar `X_j` con `μ_j` directamente |
| `λ_j`, `μ_j` | buques/día | olvidar el divisor `25 · 30 = 750` |
| `Ws`, `Wq`, LT | días | — |
| `Ls`, `Lq` | **buques** | reportarlos como contenedores sin multiplicar por 25 |
| `c_ijf`, `Z_tr`, `Z_int` | USD | incluir el IVA (crédito fiscal recuperable) |
| `w_f` | toneladas | — |

### 5.4 Qué entra y qué no entra en la función objetivo

- **Entra:** flete marítimo, tributos *sobre el flete*, cargo portuario, traslado terrestre → `c_ijf = m_f[F_ij + v_ij w_f] + G_j + τ d_j w_f`.
- **No entra:** el bloque `FOB_f(1+σ)·m_f` (constante, 8.163.213 USD/mes) — se **reporta** en el costo desembarcado pero no se optimiza (A6).
- **No entra:** el IVA de importación — es crédito fiscal recuperable; se liquida para el expediente, no se costea.

### 5.5 Reproducibilidad

- Solver: CBC vía PuLP con `msg=0` y semilla/opciones fijadas en `solvers/config.py`.
- El modelo base es un MILP; verificar que su relajación lineal coincide (B3) y documentarlo.
- CI ejecuta la batería completa de `tests/` en cada push.

---

## 6. Riesgos identificados y su mitigación

| Riesgo | Por qué ocurre | Mitigación (etapa) |
|---|---|---|
| Matriz de costos incorrecta | se aplica `m_f` al componente terrestre o al FOB | test contra los dos costos de §2.7 (etapa 2) |
| Incluir `u_if` en `X_j` | la oferta no comprada no genera recaladas | `X_j` se calcula solo con `x_ijf` (etapa 4) |
| `ρ ≥ 1` sin detectar | las fórmulas M/M/1 devuelven basura, no un error | guarda explícita que lanza excepción (etapa 4) |
| Óptimo degenerado | impide comparar celda por celda con §11 | B5 verifica unicidad (etapa 3) |
| Enumeración integrada con rango equivocado | `X_LG ≤ 90` limita `X_PC ≥ 85` | rango declarado y testeado (etapa 6) |
| Confundir infactibilidad con bug | F2a **debe** dar `Infeasible` | test que espera ese estado (etapa 7) |
| Promedio que oculta cola | D3: 44,06 días cumple, pero 49 % de FEU llega tarde | doble criterio obligatorio (etapa 5) |

---

## 7. Dos inconsistencias detectadas en el enunciado

Ambas fueron encontradas al reproducir numéricamente las cifras de control (detalle y evidencia en [12-apendice-cifras-verificadas.md](12-apendice-cifras-verificadas.md)). **No bloquean el desarrollo**, pero deben resolverse de forma explícita y documentada en el reporte.

1. **A6 — «costo controlable ≈ 10,1 % del total desembarcado».** Con la definición literal del propio enunciado, `Z_tr / (Z_tr + bloque) = 837.301,40 / 9.000.514,40 = 9,30 %`. El 10,1 % se obtiene únicamente si el numerador es el **costo integrado**: `Z_int / (Z_int + bloque) = 916.051,40 / 9.079.264,40 = 10,09 %`. → **Reportar ambas lecturas**, dejando explícito qué mide cada una.

2. **E2 — «Flete −188 USD».** El ahorro de flete al ampliar `K_PC` a 140 es **−148 USD**. La propia aritmética del enunciado lo confirma: `−148 + 5.375 = +5.227`, que es el neto que el mismo cuadro reporta (con −188 daría +5.187). → **Usar −148** y anotar la corrección.

---

## 8. Definición de «proyecto terminado»

- [ ] Las 30 actividades obligatorias (A1–A6, B1–B5, C1–C5, D1–D3, E1–E5 + extensión, F1–F4) tienen código, resultado y prueba.
- [ ] `pytest` pasa en verde y el CI está activo.
- [ ] Las 30+ cifras de control de §11 se reproducen dentro de tolerancia (±1 USD en `Z_tr`, ±0,01 en tiempos y utilizaciones).
- [ ] Los 9 entregables de §10 existen en la ruta exacta que exige §10.1.
- [ ] El notebook cierra con el resumen ejecutivo de **seis preguntas**: qué plan, cuánto cuesta, qué lead time, dónde ampliar cupo, qué tan sensible es, qué partidas vigilar.
- [ ] El reporte existe en **DOCX y PDF** dentro de `reportes/`.
- [ ] Las dos inconsistencias de §7 están documentadas y resueltas.

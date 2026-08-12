# Etapa 3 — Modelo de transporte (Parte B: B1–B5)

**Objetivo:** convertir la matriz de costos en un plan de rutas óptimo, balanceado y **único**, y explicar por qué el plan reparte la carga entre dos puertos.

**Depende de:** etapa 2.
**Habilita:** etapas 4, 6, 7.
**Módulos:** `models/transporte_asia_vzla.py`, `constraints/transporte.py`, `solvers/config.py`.

---

## 3.1 Formulación (B1)

Conjuntos: `I` = {Shanghái, Ningbo, Busan}, `J` = {LG, PC}, `F` = {F1, F2, F3}.

$$\min\ Z_{tr} = \sum_{i\in I}\sum_{j\in J}\sum_{f\in F} c_{ijf}\, x_{ijf}$$

sujeto a

| Restricción | Expresión | Índice | Cardinalidad |
|---|---|---|---|
| Oferta (balanceada) | `Σ_j x_ijf + u_if = S_if` | ∀ i, f | 9 |
| Demanda | `Σ_i Σ_j x_ijf = D_f` | ∀ f | 3 |
| Cupo portuario | `Σ_i Σ_f x_ijf ≤ K_j` | ∀ j | 2 |
| No negatividad | `x_ijf, u_if ≥ 0` | — | — |

Flujo por puerto: `X_j = Σ_i Σ_f x_ijf`.

### Las dos precisiones que el enunciado exige no confundir

1. **`u_if` no es un envío físico.** Es una variable de balance que registra oferta no comprada; se interpreta como destino ficticio de costo cero. No genera recaladas y **no entra en `X_j`**.
2. **`K_j` limita el flujo comercial de la empresa, no reemplaza la condición de estabilidad del sistema portuario.** `K_j` está en FEU/mes; `μ_j` en buques/día. Nunca se comparan.

### B1 — «verificar por código que cada restricción utiliza los índices correspondientes»

No basta con que el modelo resuelva. Implementar en `constraints/transporte.py` funciones nombradas y testear su estructura:

```python
def agregar_oferta(prob, x, u, params) -> None:      # 9 restricciones, una por (i,f)
def agregar_demanda(prob, x, params) -> None:        # 3 restricciones, una por f
def agregar_capacidad(prob, x, params, cupos=None)   # 2 restricciones, una por j
def agregar_reparto_fijo(prob, x, reparto)           # usado por la enumeracion de la Parte E
```

El test cuenta restricciones por familia y verifica que cada una involucra exactamente las variables esperadas (p. ej. la de oferta de `(Shanghái, F1)` toca solo `x[SHA][*][F1]` y `u[SHA][F1]`). Esto detecta el error clásico de sumar sobre el índice equivocado, que produce un modelo que resuelve y da un número plausible pero falso.

---

## 3.2 Entero o continuo (B3)

El enunciado plantea ambas lecturas: si los FEU son unidades continuas de planificación es un PL; si cada contenedor es indivisible es un MILP. Indica: *«En este caso ambas formulaciones coinciden, lo que conviene verificar y no suponer.»*

**Verificado:** la relajación lineal devuelve `Z = 837.301,40` con **las mismas celdas activas** que el MILP. Coinciden.

Implementación: `resolver(params, entero=True)` con el flag como parámetro, y un test que ejecuta ambas y compara valor objetivo **y** celdas activas.

> Razón estructural: la matriz de restricciones de un problema de transporte puro es totalmente unimodular, y aquí `S_if`, `D_f`, `K_j` son enteros. La restricción de cupo agregada por puerto preserva esa propiedad en este caso. Explicarlo eleva la respuesta por encima de «el solver dio lo mismo».

---

## 3.3 B2 — Balancear

`Σ_i Σ_f S_if = 200` vs `Σ_f D_f = 175` → **25 FEU de oferta no comprada**.

**Verificado:**

| origen | F1 | F2 | F3 | total no comprado |
|---|---:|---:|---:|---:|
| Shanghái | 0 | 0 | 0 | 0 |
| Ningbo | 0 | 0 | 0 | 0 |
| **Busan** | **10** | **10** | **5** | **25** |

### Por qué la oferta no comprada se concentra en un solo origen

Busan es **el origen más caro en las tres familias y por ambos puertos**. Basta comparar la matriz de A3: para F1, Busan cuesta 5.891,90 por PC frente a 5.422,95 desde Shanghái y 5.385,66 desde Ningbo. La razón física es doble: Busan tiene el flete fijo más alto (1.840 / 2.070) y la tarifa por tonelada más alta (106 / 100).

Como el costo de comprar en un origen no depende de cuánto se compre (no hay economías de escala ni cargos por lote en el modelo), un problema de transporte agota primero los orígenes baratos hasta su límite de oferta y descarga el faltante en el más caro. El excedente, por tanto, se acumula donde el costo de oportunidad de no comprar es menor: **Busan**. No se compra allí todo lo disponible; se compra solo lo que la oferta de Shanghái y Ningbo no alcanza a cubrir.

**Test:** `Σ_if u_if = 25` y `u_SHA,f = u_NGB,f = 0` para toda `f`.

---

## 3.4 B3 — Resolver

### Plan óptimo verificado

| origen | familia | → La Guaira | → Puerto Cabello |
|---|---|---:|---:|
| Shanghái | F1 | — | **40** |
| Shanghái | F2 | **10** | **20** |
| Shanghái | F3 | **20** | — |
| Ningbo | F1 | — | **25** |
| Ningbo | F2 | **20** | — |
| Ningbo | F3 | **15** | — |
| Busan | F1 | — | **5** |
| Busan | F2 | — | **10** |
| Busan | F3 | **10** | — |
| | **X_j** | **75** | **100** |

$$Z_{tr} = 837.301{,}40\ \text{USD/mes}$$

Coincide con §11 al céntimo. `X_LG = 75`, `X_PC = 100` (**saturado**: `K_PC = 100`).

### Reporte mínimo del solver

`resolver()` debe devolver un objeto de resultado, no imprimir:

```python
@dataclass(frozen=True)
class ResultadoTransporte:
    estado: str                      # "Optimal" | "Infeasible" | ...
    z_tr: float | None
    x: dict[tuple[str,str,str], float]
    u: dict[tuple[str,str], float]
    X: dict[str, float]              # flujo por puerto
    holgura_cupo: dict[str, float]
    duales: dict[str, float] | None  # solo en la version continua
```

**Comprobar siempre `estado` antes de leer `z_tr`.** La actividad F2a exige distinguir `Infeasible` de un error de código; un `resolver()` que devuelve `None` silenciosamente hace imposible esa actividad.

---

## 3.5 B4 — Las dos razones del reparto

El plan usa ambos puertos, pero **no por un único motivo**. El enunciado exige separar los dos efectos.

### Efecto peso y arancel

| familia | patrón | consistencia con `w*(m_f)` de A4 |
|---|---|---|
| **F1** (24 t) | Puerto Cabello en los **tres** orígenes | 24 > `w*` (14,90 / 16,92 / 11,04) en los tres ✔ |
| **F3** (10 t) | La Guaira en los **tres** orígenes | 10 < `w*` (15,29 / 17,38 / 11,31) en los tres ✔ |
| **F2** (16 t) | **se divide**: LG desde Ningbo; PC desde Shanghái y Busan | Ningbo `w*` = 17,66 > 16 → LG ✔ · Shanghái `w*` = 15,53 < 16 → PC ✔ · Busan `w*` = 11,46 < 16 → PC ✔ |

La familia bisagra es F2, y el margen desde Shanghái es de **14,81 USD/FEU** (4.737,36 − 4.722,55). Es el margen más delgado de la matriz: el arancel de esa partida casi alcanza para invertir la decisión — precisamente lo que F4 explota.

### Efecto cupo

**Verificado:** sin restricción de cupo, el óptimo enviaría `X_PC = 110` y `X_LG = 65`, con `Z_tr = 837.153,30`. Como `K_PC = 100`, **10 FEU deben desviarse a La Guaira**.

¿Cuáles? Los de **menor penalización** `c_i,LG,f − c_i,PC,f` entre las celdas que preferían Puerto Cabello:

| celda enviada a PC | penalización de desviarla a LG |
|---|---:|
| **Shanghái–F2** | **+14,81** ← se desvía |
| Busan–F2 | +141,86 |
| Ningbo–F1 | +218,02 |
| Shanghái–F1 | +280,17 |
| Busan–F1 | +398,82 |

El modelo desvía exactamente los **10 FEU de F2 desde Shanghái** (que pasan de `x_SHA,PC,F2 = 30` a `20`, apareciendo `x_SHA,LG,F2 = 10`). Sobrecosto del cupo:

$$10 \times 14{,}81 = \mathbf{148{,}10\ USD/mes} = 837.301{,}40 - 837.153{,}30 \quad ✔$$

Esta cifra reaparece en E2 como el ahorro de flete al ampliar `K_PC`, y es la clave para detectar el error tipográfico del enunciado (ver [12-apendice-cifras-verificadas.md](12-apendice-cifras-verificadas.md) §E2).

> **Interpretación:** el modelo no desvía «lo que sobra»; desvía lo que menos duele. Es la lógica del costo reducido, y conecta directamente con el método MODI.

---

## 3.6 B5 — Verificar unicidad

Un óptimo degenerado (múltiples soluciones con el mismo `Z*`) impediría comparar celda por celda con las cifras de §11.

### Procedimiento

Para cada una de las 18 variables `x_ijf`, resolver dos LP adicionales:

```
max / min   x_ijf
s.a.        restricciones originales de la Parte B
            Σ c_ijf x_ijf ≤ Z*_tr + ε        (ε = 1e-6)
```

Si `max x_ijf = min x_ijf` para las 18 variables, el óptimo es único.

**Verificado: el óptimo es único.** Las 18 variables tienen rango nulo dentro del conjunto de soluciones óptimas.

Implementar como `verificar_unicidad(params, z_optimo) -> tuple[bool, dict]`, devolviendo el rango por variable para poder reportar cuál sería degenerada si el escenario cambiara. Útil en la Parte F, donde algunos escenarios sí pueden generar empates.

> Detalle de implementación: usar la formulación **continua** para este chequeo. Con variables enteras, `max x_ijf` sujeto a `Z ≤ Z*` sigue siendo válido, pero el chequeo pierde el sentido geométrico de «vértice único del poliedro óptimo» y se vuelve más lento sin ganancia.

---

## 3.7 Configuración del solver — `solvers/config.py`

```python
def solver_por_defecto(msg: int = 0, time_limit: int | None = None,
                       gap_rel: float = 0.0) -> pulp.LpSolver:
    """CBC empaquetado con PuLP. gap_rel=0 para exigir optimalidad exacta."""
```

Requisitos:

- `msg=0` por defecto (la salida de CBC contamina el notebook).
- `gapRel=0`: con un gap por defecto no nulo, `Z_tr` podría diferir de 837.301,40 y el diagnóstico de §11 fallaría por una razón invisible.
- Centralizar aquí el cambio de solver (GLPK, Gurobi) para no tocar los modelos.
- Registrar la versión del solver en el resultado, para reproducibilidad del reporte.

---

## 3.8 Tests — `tests/test_transporte.py`

| Test | Control |
|---|---|
| `test_estructura_restricciones` | 9 de oferta, 3 de demanda, 2 de cupo; índices correctos (B1) |
| `test_balance` | `Σ u_if = 25`, concentrada en Busan (B2) |
| `test_optimo_base` | `Z_tr = 837.301,40 ± 1` (B3) |
| `test_flujos_por_puerto` | `X_LG = 75`, `X_PC = 100` |
| `test_plan_celda_a_celda` | las 10 celdas activas de §3.4 |
| `test_lp_igual_milp` | mismo valor y mismas celdas (B3) |
| `test_cupo_pc_saturado` | holgura de `K_PC` = 0; holgura de `K_LG` = 15 |
| `test_efecto_cupo` | sin cupo `X_PC = 110`; desvío = F2 desde Shanghái; sobrecosto = 148,10 (B4) |
| `test_coherencia_con_w_estrella` | el patrón por familia coincide con A4 (B4) |
| `test_unicidad` | rango nulo en las 18 variables (B5) |
| `test_invariancia_bloque` | con `+FOB(1+σ)m_f`: mismo plan, `ΔZ = 8.163.213` (A6) |
| `test_u_no_entra_en_X` | `X_j` calculado solo con `x_ijf` |

---

## 3.9 Criterios de aceptación

- [ ] `Z_tr = 837.301,40 USD/mes` (±1 USD).
- [ ] `X_LG = 75`, `X_PC = 100`; las 10 celdas coinciden con §3.4.
- [ ] `Σ u_if = 25`, íntegramente en Busan, con justificación escrita.
- [ ] LP y MILP coinciden en valor **y** en celdas activas.
- [ ] Los dos efectos de B4 están separados y cuantificados (14,81 / 148,10 / 110 FEU).
- [ ] La unicidad está verificada por optimización, no por inspección.
- [ ] `resolver()` devuelve el estado del solver y nunca oculta una infactibilidad.

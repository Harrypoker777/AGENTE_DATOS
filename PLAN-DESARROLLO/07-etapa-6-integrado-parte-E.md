# Etapa 6 — Modelo integrado costo + congestión (Parte E: E1–E5 + extensión)

**Objetivo:** monetizar la espera, integrarla en la decisión de rutas y demostrar que el resultado puede **invertir cuál restricción conviene relajar**.

**Depende de:** etapa 5.
**Habilita:** etapa 7.
**Módulo:** `models/integrado_transporte_colas.py`.

---

## 6.0 Por qué el modelo deja de ser lineal

El plan que minimiza `Z_tr` responde a una pregunta limitada: *cuál es el transporte más barato*. No responde cuál es el plan **logístico** más barato cuando la espera tiene valor económico.

$$Z_{int} = \sum_{i,j,f} c_{ijf}x_{ijf} + C_w \sum_{j} X_j \cdot W\!s_j(X_j), \qquad W\!s_j(X_j) = \frac{1}{\mu_j - \lambda_{base,j} - X_j/750}$$

`Ws_j` **depende de `X_j`**, que es la suma de las variables de decisión. El segundo término es de la forma `X/(a−bX)`: **no lineal y convexa** en el rango estable. Enviar un FEU adicional a un puerto aumenta la espera de **todos** los FEU asignados a ese puerto — una externalidad de congestión que el modelo lineal ignoraba por completo.

Esta es la razón matemática por la que **una ruta barata puede dejar de serlo** al considerar congestión.

---

## 6.1 E1 — Medir el costo omitido

**Verificado sobre el plan óptimo de la Parte B:**

| puerto | `X_j` | `Ws_j` | costo espera unitario (`C_w·Ws`) | costo espera total |
|---|---:|---:|---:|---:|
| La Guaira | 75 | 2,00 d | 300 USD/FEU | 22.500 |
| Puerto Cabello | 100 | 3,75 d | **563 USD/FEU** | **56.250** |
| | | | **total** | **78.750** |

$$Z_{int} = 837.301{,}40 + 78.750 = \mathbf{916.051{,}40\ \text{USD/mes}}$$

$$\frac{78.750}{916.051{,}40} = \mathbf{8{,}60\ \%}$$

Coincide con §11 («Espera = 78.750 USD; `Z_int` = 916.051 USD/mes (8,6 % del costo controlable)»).

### Lectura

El costo de espera equivale al **8,6 %** del costo controlable — un orden de magnitud comparable a las diferencias de flete entre puertos, que el modelo de transporte trataba como decisivas. Puerto Cabello cuesta 563 USD/FEU de espera contra 300 en La Guaira: una diferencia de **263 USD/FEU**, mientras que su ventaja de flete para F2 desde Shanghái era de apenas **14,81 USD/FEU**. La comparación por sí sola anticipa el resultado de E4.

---

## 6.2 E2 — Evaluar la ampliación de cupo que «pide» el modelo de transporte

En la Parte B, `K_PC = 100` impedía enviar a Puerto Cabello 10 FEU que el flete prefería. ¿Conviene negociar `K_PC = 140`?

**Verificado:**

| concepto | valor |
|---|---:|
| Reparto resultante | `X_PC = 110`, `X_LG = 65` |
| Δ Flete (`Z_tr`) | **−148 USD/mes** |
| Δ Espera | **+5.375 USD/mes** |
| **Efecto neto** | **+5.227 USD/mes** |
| Veredicto | **NO conviene** |

> **Corrección al enunciado:** §11 reporta «Flete −188 USD». El valor correcto es **−148 USD**, que es exactamente `10 FEU × 14,81 USD/FEU` (la penalización identificada en B4). La propia aritmética del enunciado lo confirma: `−148 + 5.375 = +5.227`, el neto que el mismo cuadro reporta. Ver [12-apendice-cifras-verificadas.md](12-apendice-cifras-verificadas.md).

### Ampliar más allá de 110 no cambia nada

**Verificado:** con `K_PC` = 110, 120, 140 o 175 (sin límite), el resultado es idéntico: `X_PC = 110`. El modelo de transporte **no desea** enviar más de 110 FEU a Puerto Cabello, porque a partir de ahí las celdas restantes prefieren La Guaira por peso (todo F3 y F2 desde Ningbo). El cupo deja de ser vinculante en 110.

### La interpretación exigida: el cupo como protección

El incremento de espera de **+5.375 USD** es la **externalidad** que esos 10 FEU imponen sobre los otros 100 ya asignados a Puerto Cabello. Descomponiéndola:

- Los 10 FEU nuevos pagan su propia espera.
- Los 100 preexistentes ven crecer su `Ws` de 3,75 a 4,17 días y pagan más sin haber cambiado de ruta.

Es el caso de manual de externalidad negativa: el beneficio privado de los 10 FEU (148 USD de flete) es 36 veces menor que el costo social que generan. **En este sentido, el cupo actual está protegiendo a la empresa** de una decisión que su propio modelo de transporte le recomendaría. La restricción comercial, que parecía un obstáculo, está funcionando como un límite de congestión implícito.

---

## 6.3 E3 — Evaluar más capacidad de servicio

Escenario: mejorar la tasa de servicio de Puerto Cabello a `μ = 3,4` buques/día (el enunciado señala que 3,6 no es la alternativa disponible), manteniendo `K_PC = 100`.

**Verificado:**

| indicador | base (`μ = 3,0`) | mejorado (`μ = 3,4`) | variación |
|---|---:|---:|---:|
| `ρ_PC` | 0,9111 | 0,8039 | −11,8 % |
| `Ws_PC` | 3,75 d | **1,50 d** | **−60,0 %** |
| Costo de espera total | 78.750 | 45.000 | **−33.750** |
| `Z_int` | 916.051 | **882.301** | −3,7 % |
| `LT` promedio | 41,91 d | **40,63 d** | −1,29 d |

| | |
|---|---|
| **Ahorro mensual de espera** | **33.750 USD/mes** |
| Costo hipotético de la mejora | 30.000 USD/mes |
| **Beneficio neto** | **+3.750 USD/mes** → **CONVIENE** |

Coincide con §11 (`Ws_PC = 1,50` días; ahorro 33.750 USD/mes, supera los 30.000).

### Contraste con E2 — la lección de la actividad

| medida | costo | efecto | veredicto |
|---|---|---|---|
| **Ampliar el cupo** (E2) | negociación comercial | +5.227 USD/mes | ✗ empeora |
| **Ampliar el servicio** (E3) | 30.000 USD/mes | −33.750 USD/mes | ✓ mejora |

Ambas medidas «dan más capacidad» a Puerto Cabello, pero actúan sobre variables distintas: `K_PC` mueve **`λ` hacia arriba** (agrava la congestión) y `μ_PC` mueve **el denominador hacia arriba** (la alivia). Confundirlas es el error que la actividad busca prevenir. El margen es además estrecho (+3.750 sobre 30.000 = 12,5 %), de modo que la recomendación debe reportarse con esa sensibilidad explícita.

---

## 6.4 E4 — Optimizar de forma integrada

$$\min Z_{int} = \sum_{i,j,f} c_{ijf}x_{ijf} + C_w\sum_{j} X_j\left[\frac{1}{\mu_j - \lambda_{base,j} - X_j/750}\right]$$

sujeto a las restricciones de la Parte B y a `λ_j(X_j) < μ_j`.

### Método: enumeración exacta

Con solo dos puertos y FEU enteros, el óptimo **global** se obtiene por enumeración:

1. Fijar `X_PC` en cada valor entero factible; `X_LG = 175 − X_PC`.
2. Resolver el LP de transporte **con el reparto fijado** (restricción de igualdad por puerto) → `Z_tr(X_PC)`.
3. Sumar el costo de espera analítico.
4. Seleccionar el mínimo.

**Rango admisible con los cupos vigentes: `85 ≤ X_PC ≤ 100`.** El límite inferior no proviene de `K_PC` sino de `K_LG`: `X_LG = 175 − X_PC ≤ 90` ⟹ `X_PC ≥ 85`.

> Esto convierte un problema no convexo en la formulación original en 16 LP independientes con solución exacta garantizada — preferible a un solver no lineal, que solo daría un óptimo local sin certificado.

### Resultados verificados

| `X_PC` | `X_LG` | `Z_tr` | espera | **`Z_int`** | `LT` |
|---:|---:|---:|---:|---:|---:|
| **85** | **90** | 837.524 | 72.602 | **910.125** | **41,72** ← **óptimo** |
| 90 | 85 | 837.450 | 74.413 | 911.862 | 41,78 |
| 95 | 80 | 837.375 | 76.458 | 913.834 | 41,84 |
| 100 | 75 | **837.301** ← mínimo de flete | 78.750 | 916.051 | 41,91 |

Coincide con §11 (PC 85 · LG 90 · `Z_int` ≈ 910.125 · `LT` ≈ 41,72).

### La conclusión central del caso

| | plan de transporte | plan integrado |
|---|---:|---:|
| `X_PC` / `X_LG` | 100 / 75 | **85 / 90** |
| `Z_tr` | **837.301** (mínimo) | 837.524 (+223) |
| Espera | 78.750 | **72.602** (−6.148) |
| **`Z_int`** | 916.051 | **910.125** (**−5.926**) |

El plan integrado **paga 223 USD más de flete para ahorrar 6.148 USD de espera**. Minimizar el flete no minimiza el costo logístico. La dirección del movimiento —sacar carga del puerto barato— es contraintuitiva y solo aparece cuando la congestión entra en la función objetivo.

### Extensión: la meta de servicio como restricción

$$\sum_{i,j,f} x_{ijf}\left[t_{ij}+a_j+r_j+W\!s_j(X_j)\right] \le 45\sum_f D_f$$

No lineal, porque `Ws_j` depende de `X_j`. Dentro del esquema de enumeración se implementa como **filtro de factibilidad**: para cada `X_PC` candidato, evaluar la restricción y descartar los repartos que la violen.

**Verificado:** los 16 repartos del rango `[85, 100]` cumplen la meta (LT de 41,72 a 41,91 días, todos ≤ 45). En el escenario base la meta **no es activa** — pero sí lo es en F2c, donde el mismo filtro descarta la solución.

> Implementar el filtro aunque no muerda en el caso base es correcto: hace que E4 y F2c compartan código y que la meta esté verificada, no supuesta.

---

## 6.5 E5 — Valorar la ampliación de cupo correcta

El óptimo de E4 (`X_PC = 85`) queda **en el extremo inferior del rango**, señal de que la restricción activa dejó de ser `K_PC` y pasó a ser **`K_LG`**. Repetir la enumeración ignorando `K_LG`, con `40 ≤ X_PC ≤ 100`.

**Verificado:**

| `X_PC` | `X_LG` | `Z_int` | `LT` |
|---:|---:|---:|---:|
| 60 | 115 | 907.941 | 41,57 |
| 65 | 110 | 907.620 | 41,59 |
| **70** | **105** | **907.494** ← **óptimo interior** | **41,61** |
| 75 | 100 | 907.950 | 41,64 |
| 85 | 90 | 910.125 (óptimo con cupos) | 41,72 |

| resultado | valor |
|---|---|
| Reparto recomendado | **`X_PC` = 70, `X_LG` = 105** |
| `Z_int` | **907.494,46 USD/mes** |
| `ρ_LG` / `ρ_PC` | 0,8083 / 0,8978 |
| **Valor de ampliar `K_LG` de 90 a 105** | **2.630,83 USD/mes** |
| Valor marginal medio | 175,39 USD por FEU adicional de cupo |

Coincide con §11 (PC 70 · LG 105 · `Z_int` ≈ 907.494 · valor del cupo ≈ 2.631).

### El contraste que cierra la Parte E

| modelo | qué pide | efecto real sobre `Z_int` |
|---|---|---|
| **Transporte** (E2) | **más cupo en Puerto Cabello** (`K_PC` 100 → 140) | **+5.227 USD/mes** (empeora) |
| **Integrado** (E5) | **más cupo en La Guaira** (`K_LG` 90 → 105) | **−2.631 USD/mes** (mejora) |

**Los dos modelos piden ampliar cupos en puertos opuestos.** Un análisis basado solo en flete habría recomendado negociar el cupo equivocado y habría destruido valor. Esta es la conclusión que el enunciado exige demostrar:

> *«La conclusión que debe quedar demostrada no es que la congestión siempre domina al flete. Es más precisa: cuando la espera depende del flujo, ambos componentes deben compararse dentro de la misma decisión, y el resultado puede invertir cuál restricción conviene relajar.»*

**Recomendación gerencial:** negociar hasta 105 FEU en La Guaira vale 2.631 USD/mes, con un valor marginal medio de 175 USD por FEU. Cualquier costo de negociación por debajo de esa cifra es rentable. En cambio, ampliar Puerto Cabello destruye 5.227 USD/mes.

---

## 6.6 Diseño del módulo

```python
def costo_espera(X: dict, params) -> float                        # C_w * sum X_j Ws_j
def z_integrado(z_tr: float, X: dict, params) -> float            # E1
def resolver_reparto_fijo(params, X_PC: int) -> ResultadoTransporte
def enumerar(params, rango_pc: range | None = None,
             ignorar_cupo_lg: bool = False,
             exigir_meta: bool = False) -> pd.DataFrame           # E4, E5
def optimo_integrado(params, **kw) -> tuple[int, float, dict]     # argmin de la enumeracion
def rango_admisible(params, ignorar_cupo_lg=False) -> range       # derivado, no literal
```

**`rango_admisible` debe calcularse, no escribirse.** Con los cupos vigentes debe devolver `range(85, 101)`:

```
X_PC >= sum(D_f) - K_LG = 175 - 90 = 85
X_PC <= min(K_PC, sum(D_f)) = 100
```

Además debe recortarse por estabilidad: `X_PC < (μ_PC − λ_base,PC)·750 = 300`. En el caso base no muerde, pero en C5 (`λ_base,PC = 2,95`) el límite baja a 37 y el rango se vuelve vacío — que es exactamente el diagnóstico correcto.

La enumeración devuelve un **DataFrame completo**, no solo el mínimo: la curva `X_PC → Z_int` es material del reporte y de la etapa 8 (visualización), y muestra que la función es convexa con mínimo interior en E5.

---

## 6.7 Tests — `tests/test_integrado.py`

| Test | Control |
|---|---|
| `test_costo_omitido` | espera = 78.750; `Z_int` = 916.051,40; 8,60 % (E1) |
| `test_espera_por_puerto` | LG 22.500 / PC 56.250 |
| `test_ampliar_pc_no_conviene` | Δflete −148, Δespera +5.375, neto +5.227 (E2) |
| `test_cupo_pc_saturado_en_110` | `K_PC` ≥ 110 no cambia el resultado (E2) |
| `test_mas_servicio` | `μ = 3,4` → `Ws_PC = 1,50`; ahorro 33.750 > 30.000 (E3) |
| `test_rango_admisible` | `range(85, 101)` derivado de `K_LG`, no escrito (E4) |
| `test_optimo_integrado` | `X_PC = 85`, `Z_int ≈ 910.125`, `LT ≈ 41,72` (E4) |
| `test_integrado_mejora_transporte` | `Z_int(85) < Z_int(100)` por 5.926 USD (E4) |
| `test_flete_empeora_espera_mejora` | Δ`Z_tr` = +223 y Δespera = −6.148 (E4) |
| `test_meta_servicio_filtro` | los 16 repartos cumplen; el filtro descarta en F2c (E-ext) |
| `test_valor_cupo_lg` | `X_PC = 70`, `Z_int ≈ 907.494`, valor 2.630,83 (E5) |
| `test_modelos_piden_puertos_opuestos` | E2 pide PC, E5 pide LG — la conclusión del caso |
| `test_convexidad` | `Z_int(X_PC)` es convexa en el rango enumerado |

---

## 6.8 Criterios de aceptación

- [ ] `Z_int` base = **916.051,40 USD/mes**, espera 78.750 (8,60 %).
- [ ] E2 reproduce el neto **+5.227 USD/mes** y concluye que no conviene.
- [ ] Se documenta la corrección de −188 a **−148 USD** con su justificación.
- [ ] E3 reproduce `Ws_PC = 1,50` y ahorro **33.750 > 30.000** → conviene.
- [ ] E4 halla `X_PC = 85`, `X_LG = 90`, `Z_int ≈ 910.125`, `LT ≈ 41,72`.
- [ ] El rango `[85, 100]` se **deriva** de `K_LG`, con justificación escrita.
- [ ] La restricción de meta de servicio está implementada como filtro, aunque no sea activa.
- [ ] E5 halla `X_PC = 70`, `X_LG = 105`, valor del cupo **2.630,83 USD/mes**.
- [ ] El contraste E2 vs E5 (puertos opuestos) está explicado como conclusión central.

# Etapa 7 — Robustez del plan (Parte F: F1–F4)

**Objetivo:** distinguir una recomendación estable de una solución que cambia ante variaciones razonables, e identificar **qué mecanismo** produce cada cambio.

**Depende de:** etapa 6.
**Habilita:** etapas 9, 10.
**Módulo:** `models/escenarios.py` + reutilización de los modelos existentes.

---

## 7.0 Precondición de diseño

Todos los escenarios de esta etapa deben ejecutarse **construyendo un `Parametros` alterno** y llamando a los modelos ya escritos:

```python
params_f1 = replace(params, familias=params.familias.assign(peso_feu_t=lambda d: d.peso_feu_t * 1.2))
resultado = transporte.resolver(params_f1)
```

Si alguna etapa anterior incrustó literales, esta etapa exige reescrituras y la comparación entre escenarios deja de ser confiable. **Es aquí donde se cobra la disciplina de la etapa 1.**

> *«El propósito no es producir tablas adicionales. Es explicar qué mecanismo cambia el resultado: la pendiente del costo, el cruce de un peso de indiferencia, un cambio de tarifa arancelaria, la saturación de un cupo o la cercanía entre λ y μ.»* — §8.

---

## 7.1 F1 — Sensibilidad al peso

Resolver con pesos 20 % mayores y 20 % menores.

**Verificado:**

| escenario | pesos (t) | `Z_tr` | `X_LG` / `X_PC` | cupo activo | plan | `LT` |
|---|---|---:|---:|---|---|---:|
| Base | 24 / 16 / 10 | 837.301 | 75 / 100 | **`K_PC`** | — | 41,91 |
| **+20 %** | 28,8 / 19,2 / 12 | 920.001 | 75 / 100 | **`K_PC`** | **intacto** | 41,91 |
| **−20 %** | 19,2 / 12,8 / 8 | 753.324 | **90 / 85** | **`K_LG`** | **cambia** | 41,72 |

**El resultado es asimétrico**, tal como anticipa el enunciado.

### Qué cambia con −20 % y por qué

| celda | base | −20 % |
|---|---:|---:|
| Shanghái → LG, F2 | 10 | **25** |
| Shanghái → PC, F2 | 20 | **5** |

15 FEU de F2 migran de Puerto Cabello a La Guaira. **Mecanismo:** con `w_F2` = 12,8 t, la familia cruza `w*_SHA(m_F2) = 15,53` **hacia abajo**. Shanghái pasa a preferir La Guaira para F2 (antes, con 16 t, prefería Puerto Cabello por un margen de apenas 14,81 USD/FEU — el más delgado de la matriz). El cruce también ocurre en Ningbo (12,8 < 17,66, que ya prefería LG) y en F3 desde Busan (8 < 11,31, que ya prefería LG).

El plan quisiera mover aún más carga a La Guaira, pero **`K_LG = 90` se satura y lo impide**: la restricción activa se traslada de Puerto Cabello a La Guaira. Consecuencia operativa: en un escenario de carga más ligera, el cupo que hay que renegociar es el de La Guaira, no el de Puerto Cabello.

### Por qué +20 % deja el plan intacto — el matiz que importa

No es que no haya cruces. **Sí lo hay:** F3 desde Busan pasa de 10 a 12 t y cruza `w*_BUS(m_F3) = 11,31` **hacia arriba**, de modo que ahora *preferiría* Puerto Cabello. Pero `K_PC` ya está saturado en 100 FEU, y la celda Busan–F3 es precisamente la de menor penalización entre las candidatas. **El cupo absorbe el cruce y el plan no se mueve.**

Este matiz es más valioso que la observación superficial de «no cambió»: el plan es estable ante encarecimiento de peso **porque la restricción de cupo ya está mordiendo**, no porque la estructura de costos sea insensible. Es estabilidad prestada por una restricción, no por robustez del óptimo.

**Conexión con A5:** el gráfico de la envolvente debe cubrir hasta 28,8 t precisamente para poder leer este escenario. Un gráfico que se detenga en 24 t no permite justificar F1.

---

## 7.2 F2 — Sensibilidad a la demanda y decisión de capacidad

Escenario: demanda +20 % → `D' = (84, 72, 54)` = **210 FEU**, con oferta también +20 % (total 240 FEU) para mantener el escenario abastecible.

### F2a — Diagnosticar la infactibilidad

**Verificado: `Infeasible`.**

| | |
|---|---:|
| Demanda total | 210 FEU |
| Capacidad total de cupo (`K_LG + K_PC`) | 190 FEU |
| **Déficit** | **20 FEU** |

**Restricción violada:** el conjunto de restricciones de cupo. `Σ_f D_f = 210 > K_LG + K_PC = 190`. La demanda es una igualdad (`Σ x = D_f`) y los cupos son cotas superiores; no existe asignación que satisfaga ambas.

**Cómo se detecta correctamente:**

```python
resultado = transporte.resolver(params_alto)
assert resultado.estado == "Infeasible"     # NO es un error de codigo
```

`pulp.LpStatus[prob.status]` devuelve `"Infeasible"`. El error de novato es leer `pulp.value(prob.objective)` sin comprobar el estado: devuelve `None` o un valor sin sentido, y el análisis continúa sobre basura. **La infactibilidad es un resultado del modelo, no un fallo del programa** — y es el resultado que esta actividad busca.

Diagnóstico recomendado a implementar: `diagnosticar_infactibilidad(params)` que compare `Σ D_f` contra `Σ K_j` y contra `Σ S_if`, y reporte cuál de las dos condiciones necesarias falla. Aquí falla la de cupo (240 ≥ 210 en oferta, pero 190 < 210 en cupo).

### F2b — Elegir dónde ampliar

**Verificado:**

| alternativa | `X_LG` / `X_PC` | `Z_tr` | espera | **`Z_int`** | `ρ_LG` / `ρ_PC` | `LT` |
|---|---:|---:|---:|---:|---:|---:|
| **Ampliar PC a 120** (LG en 90) | 90 / 120 | **1.004.762** ← menor flete | 103.125 | 1.107.887 | 0,800 / 0,920 | 42,19 |
| **Ampliar LG a 120** (PC en 100) | 110 / 100 | 1.005.058 | **92.647** | **1.097.705** ← **menor total** | 0,811 / 0,911 | **41,90** |
| Diferencia | | +296 a favor de PC | −10.478 a favor de LG | **−10.182 a favor de LG** | | −0,29 d |

Ambas coinciden con §11.

### La respuesta que la actividad exige

**La alternativa con menor flete NO es la de menor costo total.**

Ampliar Puerto Cabello ahorra **296 USD de flete** pero cuesta **10.478 USD adicionales de espera** — una relación de 1 a 35. El motivo es la no linealidad de `Ws`: llevar Puerto Cabello a 120 FEU sube su `ρ` a 0,920 y su `Ws` a 4,17 días, y ese aumento lo pagan los **120** contenedores, no solo los 20 nuevos. La Guaira, en cambio, opera con `ρ` = 0,80 y tiene holgura para absorber carga a un costo marginal de congestión mucho menor.

**Recomendación: ampliar La Guaira a 120 FEU.** Ahorra 10.182 USD/mes frente a la alternativa y además mejora el lead time (41,90 vs 42,19 días). Es la misma dirección que E5 en el escenario base — un resultado consistente que refuerza la recomendación gerencial.

### F2c — Evaluar el extremo

Forzar los 210 FEU por Puerto Cabello.

**Verificado:**

| indicador | valor | veredicto |
|---|---:|---|
| `λ_PC` | 2,88 buques/día | |
| `ρ_PC` | **0,9600** | estable pero al límite |
| `Ws_PC` | **8,33 días** (vs 3,75 base: **+122 %**) | |
| **`LT` promedio** | **47,03 días** | ❌ **incumple la meta de 45** |
| FEU fuera de meta | **210 de 210 (100 %)** | ❌ |
| `Z_int` | 1.276.890 USD/mes | +16 % sobre F2b |

Coincide con §11.

**Lectura:** concentrar todo en un puerto es estable en el sentido matemático (`ρ < 1`) pero inaceptable operativamente. La utilización de 0,96 pone al sistema en la zona donde `dWs/dλ = 1/(μ−λ)² ≈ 69` días por buque/día: cualquier perturbación menor lo desestabiliza. Además **ninguna** ruta cumple la meta, no una fracción. Es el contraejemplo perfecto de C4: un flujo puede estar por debajo de `X^max` = 300 y ser aun así operativamente inviable.

---

## 7.3 F3 — Sensibilidad al supuesto de conversión

Todo el acoplamiento transporte↔colas descansa en el supuesto de **25 FEU por recalada**. Repetir con 20 y 40.

**Verificado:**

| FEU/recalada | divisor | `Ws_PC` (plan base) | `Z_int` (plan base) | **`X_PC` óptimo integrado** |
|---:|---:|---:|---:|---:|
| **20** | 600 | 4,29 d | 925.271 | **85** |
| **25** (caso) | 750 | 3,75 d | 916.051 | **85** |
| **40** | 1.200 | 3,16 d | 905.600 | **85** |

Las tres cifras de §11 se reproducen (925.271 · 905.600 · `X_PC` = 85 en ambos).

### La pregunta que hay que responder

> *«Si el supuesto altera **la recomendación** o solamente **la magnitud del costo estimado**; son dos tipos de fragilidad muy distintos.»*

**Respuesta: altera la magnitud, no la recomendación.**

- La **magnitud** varía de forma apreciable: `Z_int` oscila entre 905.600 y 925.271 USD/mes — un rango de **19.671 USD (2,2 %)**. La estimación del costo de espera es sensible al supuesto.
- La **recomendación** es invariante: `X_PC* = 85` en los tres casos. La decisión de rutas es **robusta**.

**Por qué:** menos FEU por recalada significa más buques por el mismo volumen, y por tanto mayor `λ` y mayor `Ws`. Pero el efecto es **monótono y afecta a ambos puertos en la misma dirección**, de modo que el orden relativo entre repartos —que es lo que determina el argmin— se conserva. El supuesto reescala el costo de congestión; no reordena las alternativas.

**Conclusión para el reporte:** el plan puede recomendarse con confianza aunque el supuesto de recalada sea aproximado. Lo que **no** debe hacerse es presentar los 78.750 USD de costo de espera como una cifra precisa: es una estimación con ±2 % de incertidumbre estructural solo por este supuesto. Si la cifra se va a usar para negociar un contrato, conviene validar el factor de consolidación real con la naviera.

---

## 7.4 F4 — Sensibilidad a la política arancelaria

### Sobretasa a los electrodomésticos (F2)

Elevar `α_F2` desde 20 % manteniendo todo lo demás.

**Verificado:**

| `α_F2` | `m_F2` | `w*_SHA(m)` | vs `w_F2` = 16 t | `X_LG`/`X_PC` | `Z_tr` | plan |
|---:|---:|---:|---|---:|---:|---|
| 20,0 % | 1,210 | 15,526 | 16 > 15,53 → PC | 75 / 100 | 837.301 | base |
| 25,0 % | 1,260 | 15,909 | 16 > 15,91 → PC | 75 / 100 | 847.043 | sin cambio |
| 26,0 % | 1,270 | 15,985 | 16 > 15,99 → PC | 75 / 100 | 848.992 | sin cambio |
| **26,2 %** | 1,272 | **16,000** | **16 = 16,00** | **90 / 85** | 849.381 | **CAMBIA** |
| 30,0 % | 1,310 | 16,285 | 16 < 16,29 → LG | **90 / 85** | 856.649 | cambiado |
| 35,0 % | 1,360 | 16,654 | 16 < 16,65 → LG | **90 / 85** | 866.212 | cambiado |

**Tarifa crítica: `α_F2` = 26,2 %** (valor exacto 26,197 %).

**Verificación del mecanismo exigida por el enunciado:** ese valor de α es precisamente el que hace `w*_SHA(m) = 16 t`, es decir, el peso de F2. Resolviendo `w*_SHA(1+α+θ) = 16` se obtiene α = 26,197 % ✔. **El cambio de plan no es un accidente del solver: es el cruce del peso de indiferencia.**

**Nuevo plan con α_F2 = 30 %:** Shanghái→LG/F2 sube de 10 a **25** FEU y Shanghái→PC/F2 baja de 20 a **5**. `X_LG` = 90 (saturado), `X_PC` = 85. Idéntico en estructura al escenario F1(−20 %), porque el mecanismo es el mismo: **F2 desde Shanghái cruza su peso de indiferencia**, sea porque el peso baja o porque `w*` sube.

### Exoneración a los insumos de construcción (F1)

Llevar `α_F1` de 12 % a 0 %.

**Verificado:**

| indicador | resultado |
|---|---|
| Ahorro | **34.212 USD/mes** |
| Plan | **NO cambia** (75 / 100, celdas idénticas) |
| `w*_i(m_F1)` | 14,90 → 13,92 (SHA) · 16,92 → 15,77 (NGB) · 11,04 → 10,39 (BUS) |

Coincide con §11.

**Por qué no cambia:** F1 pesa 24 t, muy por encima de sus tres pesos de indiferencia tanto antes (14,90 / 16,92 / 11,04) como después (13,92 / 15,77 / 10,39). La exoneración desplaza `w*` hacia abajo —lo esperable, ya que reduce `m`— pero **F1 estaba lejos de la frontera**, con un margen de 7 a 13 toneladas. El ahorro es puro efecto de costo, sin efecto de decisión.

### La conclusión que debe extraerse

> Un cambio arancelario puede afectar **solo el costo** o también **la decisión**, y la diferencia depende de si la familia estaba o no cerca de su peso de indiferencia.

| familia | distancia a su `w*` más cercano | efecto de un cambio arancelario |
|---|---:|---|
| **F2 desde Shanghái** | **0,47 t** (16 vs 15,53) | **cambia la decisión** con +6,2 pp de arancel |
| F3 desde Busan | 1,31 t (10 vs 11,31) | zona de vigilancia |
| F1 desde Ningbo | 7,08 t (24 vs 16,92) | solo cambia el costo |
| F1 desde Busan | 12,96 t (24 vs 11,04) | solo cambia el costo |

**Partidas a vigilar** (respuesta a la sexta pregunta del resumen ejecutivo de §10): las de la familia **F2**, y de forma prioritaria las de mayor participación y mayor tarifa — 8450.11.00 (lavadoras, 30 %, 20 %), 8516.60.00 (cocinas, 30 %, 20 %) y 8414.51.00 (ventiladores, 20 %, **25 %**). Una sobretasa de salvaguarda sobre cualquiera de ellas puede elevar `α_F2` por encima del 26,2 % crítico y reconfigurar la red. Secundariamente, F3 desde Busan por su margen de 1,31 t.

**Esta es la razón por la que la clasificación arancelaria no es un trámite administrativo posterior al diseño de la red: es un parámetro del diseño.**

---

## 7.5 Diseño del módulo de escenarios

```python
@dataclass(frozen=True)
class Escenario:
    nombre: str
    params: Parametros
    descripcion: str

def escenario_pesos(params, factor: float) -> Escenario           # F1
def escenario_demanda(params, factor: float, ampliar: dict | None) -> Escenario  # F2
def escenario_recalada(params, feu: int) -> Escenario             # F3
def escenario_arancel(params, familia: str, alpha: float) -> Escenario  # F4
def evaluar(esc: Escenario) -> dict                                # corre B+C+D+E y devuelve todo
def tabla_comparativa(escenarios: list[Escenario]) -> pd.DataFrame
def tarifa_critica(params, familia, lo=0.0, hi=1.0, tol=1e-5) -> float  # biseccion sobre F4
```

`evaluar()` devuelve siempre el mismo diccionario de indicadores (`Z_tr`, `X`, `ρ`, `Ws`, `LT`, `Z_int`, cupo activo, celdas). Esto hace que `tabla_comparativa` sea trivial y que ningún escenario se reporte con métricas distintas de los demás — requisito para que la comparación sea legítima.

`tarifa_critica` implementa la búsqueda del α que cambia el plan; comprobar que su resultado (26,197 %) coincide con la solución analítica de `w*_SHA(m) = w_F2`. **Dos métodos independientes convergiendo al mismo valor es la mejor evidencia de que el mecanismo está bien entendido.**

---

## 7.6 Tests — `tests/test_sensibilidad.py`

| Test | Control |
|---|---|
| `test_pesos_mas_20` | plan intacto, `Z_tr = 920.001`, activa `K_PC` (F1) |
| `test_pesos_menos_20` | plan cambia, `Z_tr = 753.324`, `X = (90, 85)`, activa `K_LG` (F1) |
| `test_asimetria_pesos` | los dos escenarios difieren en cupo activo (F1) |
| `test_cruce_w_estrella_f2` | con −20 %, `w_F2 = 12,8 < w*_SHA = 15,53` (F1) |
| `test_infactible_demanda_alta` | estado `Infeasible`, déficit 20 FEU (F2a) |
| `test_diagnostico_deficit` | identifica la restricción de cupo, no la de oferta (F2a) |
| `test_ampliar_pc_120` | `Z_tr = 1.004.762`, `Z_int = 1.107.887`, `LT = 42,19` (F2b) |
| `test_ampliar_lg_120` | `Z_tr = 1.005.058`, `Z_int = 1.097.705`, `LT = 41,90` (F2b) |
| `test_menor_flete_no_es_menor_total` | PC gana en flete y pierde en total (F2b) |
| `test_extremo_pc` | `Ws = 8,33`, `LT = 47,03`, 210/210 fuera de meta (F2c) |
| `test_recalada_20_40` | `Z_int` = 925.271 / 905.600 (F3) |
| `test_recomendacion_invariante` | `X_PC* = 85` con 20, 25 y 40 FEU/recalada (F3) |
| `test_tarifa_critica_f2` | α crítico = 26,2 % por dos métodos independientes (F4) |
| `test_plan_tras_sobretasa` | con 30 %: `X = (90, 85)`, SHA–LG–F2 = 25 (F4) |
| `test_exoneracion_f1` | ahorro 34.212, plan idéntico (F4) |
| `test_distancia_a_frontera` | F2/SHA a 0,47 t; F1 a más de 7 t (F4) |

---

## 7.7 Criterios de aceptación

- [ ] F1 reproduce la asimetría: −20 % cambia el plan y traslada el cupo activo; +20 % no.
- [ ] Se explica que +20 % no cambia el plan **porque el cupo ya está saturado**, no por insensibilidad.
- [ ] F2a devuelve `Infeasible` y el déficit de **20 FEU** está identificado como restricción de cupo.
- [ ] F2b reproduce las cuatro cifras de ambas alternativas y concluye a favor de **La Guaira**.
- [ ] F2c reproduce `Ws = 8,33`, `LT = 47,03` y el incumplimiento total de la meta.
- [ ] F3 concluye explícitamente: **cambia la magnitud, no la recomendación**.
- [ ] F4 halla la tarifa crítica **26,2 %** y la valida contra `w*_SHA(m) = 16`.
- [ ] F4 concluye que la exoneración de F1 ahorra 34.212 USD **sin** cambiar el plan.
- [ ] Se identifican las partidas arancelarias a vigilar (familia F2).
- [ ] Ningún escenario requirió modificar código de los modelos.

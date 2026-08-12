# Etapa 5 — Lead time y meta de servicio (Parte D: D1–D3)

**Objetivo:** convertir la espera portuaria en el tiempo total origen → CD, verificar la meta de 45 días y demostrar que un promedio aceptable puede ocultar incumplimiento masivo.

**Depende de:** etapa 4.
**Habilita:** etapas 6, 7.
**Ubicación:** funciones de lead time junto a `models/colas_puertos.py` (o `models/leadtime.py` si se prefiere separarlas; ambas opciones respetan §10.1).

---

## 5.1 Fórmula

$$LT(i,j) = t_{ij} + W\!s_j + a_j + r_j$$

| componente | símbolo | fuente | LG | PC |
|---|---|---|---|---|
| tránsito marítimo | `t_ij` | `transitos.csv` | 34 / 35 / 33 | 35 / 36 / 34 |
| permanencia portuaria | `Ws_j` | modelo M/M/1 (etapa 4) | 2,00 | 3,75 |
| despacho aduanero | `a_j` | `puertos.csv` | 4 | 3 |
| traslado terrestre | `r_j` | `puertos.csv` | 1,0 | 0,5 |

**`Ws_j` es el único componente endógeno.** Los otros tres son datos. Por eso el lead time es función del plan de rutas: cambiar `x_ijf` cambia `X_j`, que cambia `λ_j`, que cambia `Ws_j`.

> *«`Ws_j` no es el tiempo total de llegada. Representa únicamente la permanencia promedio del buque y su carga en el sistema portuario. El tiempo que interesa para la promesa logística es `LT(i,j)`, medido desde la salida del origen asiático hasta la disponibilidad de la mercancía en el CD de Barquisimeto.»* — §2.9.

---

## 5.2 D1 — Lead time por ruta activa

**Verificado sobre el plan óptimo de la Parte B:**

| ruta | FEU | `t_ij` | `Ws_j` | `a_j` | `r_j` | **`LT`** |
|---|---:|---:|---:|---:|---:|---:|
| Busan → La Guaira | 10 | 33 | 2,00 | 4 | 1,0 | **40,00** ← más rápida |
| Shanghái → La Guaira | 30 | 34 | 2,00 | 4 | 1,0 | **41,00** |
| Busan → Puerto Cabello | 15 | 34 | 3,75 | 3 | 0,5 | **41,25** |
| Ningbo → La Guaira | 35 | 35 | 2,00 | 4 | 1,0 | **42,00** |
| Shanghái → Puerto Cabello | 60 | 35 | 3,75 | 3 | 0,5 | **42,25** |
| Ningbo → Puerto Cabello | 25 | 36 | 3,75 | 3 | 0,5 | **43,25** ← más lenta |

Los seis valores coinciden exactamente con §11.

**Observación de diseño:** las seis rutas están activas en el óptimo. El LT solo depende de `(i, j)`, no de la familia, porque ni el tránsito ni la aduana ni el traslado dependen del producto. Por eso la tabla tiene 6 filas y no 10 (las 10 celdas activas se agrupan en 6 rutas).

---

## 5.3 D2 — Resumen del plan

$$\overline{LT} = \frac{\sum_{i,j,f} x_{ijf}\, LT(i,j)}{\sum_f D_f}$$

**Verificado:**

$$\overline{LT} = \frac{7.335,0}{175} = \mathbf{41{,}91\ \text{días}} \le 45 \quad ✔$$

| indicador | valor |
|---|---|
| Lead time promedio ponderado | **41,91 días** |
| Meta | 45 días |
| Holgura | **3,09 días (6,9 %)** |
| Ruta más rápida | Busan → La Guaira, 40,00 días |
| Ruta más lenta | Ningbo → Puerto Cabello, 43,25 días |
| Dispersión | 3,25 días entre extremos |
| FEU que superan 45 días | **0 de 175** |

**El plan base cumple la meta por ambos criterios.** Ninguna ruta individual la incumple, y la holgura de 3,09 días es el margen que la Parte F pondrá a prueba.

> Ponderar por `Σ_f D_f = 175` y no por el número de rutas es esencial: el promedio debe reflejar la experiencia de los contenedores, no la de las rutas. Un promedio simple sobre las 6 rutas daría 41,63 días — parecido aquí, pero engañoso en escenarios asimétricos.

---

## 5.4 D3 — Evaluar el riesgo con dos criterios

Escenario de estrés: **duplicar `Ws` en el puerto más congestionado** (Puerto Cabello: `Ws` 3,75 → 7,50 días). Es una prueba de resistencia, no un pronóstico: representa una huelga, un temporal o una avería de grúa.

### Resultados verificados

| ruta | FEU | `LT` base | `LT` estresado | ¿> 45 días? |
|---|---:|---:|---:|:---:|
| Busan → LG | 10 | 40,00 | 40,00 | no |
| Shanghái → LG | 30 | 41,00 | 41,00 | no |
| **Busan → PC** | 15 | 41,25 | **45,00** | **no** (justo en el límite) |
| Ningbo → LG | 35 | 42,00 | 42,00 | no |
| **Shanghái → PC** | **60** | 42,25 | **46,00** | **SÍ** |
| **Ningbo → PC** | **25** | 43,25 | **47,00** | **SÍ** |

### Los dos criterios divergen

| criterio | resultado | veredicto |
|---|---|---|
| **Lead time promedio ponderado** | **44,06 días** ≤ 45 | ✅ **CUMPLE** |
| **FEU cuya ruta individual supera 45 días** | **85 de 175 = 48,6 %** | ❌ **INCUMPLE** |

Ambas cifras coinciden con §11 («Promedio 44,06 días (cumple) pero 85 de 175 FEU (49 %) superan 45 días»).

### Cuál usar para prometerle a un cliente — la discusión exigida

**El criterio por ruta.** Razones:

1. **Un cliente no recibe el promedio; recibe su contenedor.** El promedio es una propiedad de la cartera, no de ningún envío individual. Prometer 44 días cuando casi la mitad de la carga llega en 46–47 significa incumplir con uno de cada dos clientes.

2. **El promedio compensa entre clientes distintos.** Los 40 días de la carga de Busan por La Guaira «pagan» los 47 de la carga de Ningbo por Puerto Cabello. Esa compensación es contablemente válida y comercialmente inaceptable: no se le puede decir a un cliente que su retraso está compensado por la puntualidad de otro.

3. **La asimetría empeora con la congestión.** La espera se concentra en un puerto, y ese puerto concentra el 57 % del volumen (100 de 175 FEU). Cuanto más se degrade Puerto Cabello, más carga cae del lado equivocado sin que el promedio lo delate proporcionalmente.

**Recomendación operativa:** comprometer un **nivel de servicio con percentil** (p. ej. «95 % de los FEU en ≤ 45 días») en lugar de un promedio. Con ese criterio el plan base cumple holgadamente (100 % en ≤ 43,25 días) y el escenario de estrés se detecta de inmediato.

**Detalle a señalar:** Busan → Puerto Cabello queda exactamente en 45,00 días bajo estrés — en el borde. Con cualquier deterioro adicional, esos 15 FEU cruzan también y el incumplimiento sube a 100 de 175 (57 %). Un plan que depende de una igualdad exacta no es robusto.

> Lección metodológica del enunciado: *«Una media aceptable puede ocultar que una parte sustancial de la carga llega tarde.»* Reportar solo el promedio no es un resumen; es una omisión.

---

## 5.5 Diseño de las funciones

```python
def lead_time_ruta(origen, puerto, Ws_j, params) -> float
def lead_time_plan(x: dict, X: dict, params) -> pd.DataFrame
    # columnas: origen, puerto, feu, transito, Ws, aduana, terrestre, LT
def lead_time_promedio(x: dict, X: dict, params) -> float
def feu_fuera_de_meta(x, X, params, meta=None) -> tuple[int, float]
    # (numero de FEU, porcentaje) con LT > meta
def resumen_servicio(x, X, params) -> dict
    # {LT_promedio, cumple_promedio, feu_tarde, pct_tarde, cumple_por_ruta,
    #  ruta_mas_rapida, ruta_mas_lenta}
```

`resumen_servicio` devuelve **los dos criterios siempre**. Es una decisión de diseño deliberada: hace imposible reportar el promedio sin ver el conteo por ruta, que es exactamente el error que D3 enseña a evitar. Se reutiliza en E4, F2b, F2c y en el resumen ejecutivo.

La meta (45 días) se lee de `parametros_globales.csv`, no se codifica.

---

## 5.6 Tests — `tests/test_leadtime.py`

| Test | Control |
|---|---|
| `test_lt_por_ruta` | las 6 rutas: 40,00 / 41,00 / 41,25 / 42,00 / 42,25 / 43,25 (D1) |
| `test_lt_promedio` | 41,91 días ± 0,01 (D2) |
| `test_cumple_meta_base` | promedio ≤ 45 **y** 0 FEU fuera de meta (D2) |
| `test_ruta_extrema` | más rápida BUS→LG, más lenta NGB→PC (D2) |
| `test_ponderacion_por_flujo` | el promedio pondera por FEU, no por ruta |
| `test_estres_promedio` | `Ws_PC × 2` → 44,06 días (D3) |
| `test_estres_por_ruta` | 85 FEU = 48,6 % fuera de meta (D3) |
| `test_criterios_divergen` | el promedio cumple y el conteo no — la prueba del punto de D3 |
| `test_lt_solo_depende_de_ruta` | `LT` idéntico para familias distintas en la misma `(i,j)` |
| `test_meta_desde_csv` | cambiar la meta en `params` cambia el veredicto |

---

## 5.7 Criterios de aceptación

- [ ] Las 6 rutas activas reproducen sus lead times de §11.
- [ ] `LT` promedio ponderado = **41,91 días**, con la meta de 45 verificada.
- [ ] Rutas extremas identificadas (40,00 y 43,25 días).
- [ ] D3 reproduce **44,06 días** y **85 FEU (49 %)** fuera de meta.
- [ ] La divergencia entre criterios está discutida por escrito, con recomendación explícita.
- [ ] `resumen_servicio()` devuelve ambos criterios de forma inseparable.
- [ ] La meta de 45 días se lee de `data/raw/`.

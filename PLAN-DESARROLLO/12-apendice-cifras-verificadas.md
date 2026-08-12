# Apéndice — Cifras de control verificadas y discrepancias del enunciado

**Propósito:** este documento registra la **reproducción numérica independiente** de las cifras de control de §11, ejecutada antes de redactar el plan. Sirve como criterio de aceptación objetivo para cada etapa y como evidencia de las dos inconsistencias detectadas en el enunciado.

**Método de verificación:** implementación independiente en Python 3.13 con PuLP + CBC, resolviendo los modelos de las Partes A–F desde los parámetros de §2.1–§2.10.

**Resultado global: 33 de 33 cifras alcanzables reproducidas exactamente**, salvo las dos discrepancias documentadas en §13.

---

## 1. Datos arancelarios (A1)

| métrica | control §11 | obtenido | ✓ |
|---|---|---|:-:|
| `α_F1` | 12,0 % | 12,0 % | ✔ |
| `α_F2` | 20,0 % | 20,0 % | ✔ |
| `α_F3` | 17,0 % | 17,0 % | ✔ |
| `m_F1` / `m_F2` / `m_F3` | 1,13 · 1,21 · 1,18 | idem | ✔ |
| Bloque constante (A6) | 8.163.213 USD/mes | 8.163.213,00 | ✔ |

---

## 2. Matriz de costos unitarios (A3) — USD/FEU

| origen | familia | La Guaira | Puerto Cabello | conviene |
|---|---|---:|---:|:-:|
| Shanghái | F1 | 5.703,12 | **5.422,95** ← control | PC |
| Shanghái | F2 | 4.737,36 | 4.722,55 | PC (+14,81) |
| Shanghái | F3 | 3.705,60 | 3.870,10 | LG |
| Ningbo | F1 | 5.603,68 | 5.385,66 | PC |
| Ningbo | F2 | 4.650,24 | 4.701,98 | LG |
| Ningbo | F3 | **3.634,80** ← control | 3.864,20 | LG |
| Busan | F1 | 6.290,72 | 5.891,90 | PC |
| Busan | F2 | 5.269,76 | 5.127,90 | PC |
| Busan | F3 | 4.154,00 | 4.194,60 | LG |

Los dos costos de control se reproducen **exactamente**. Los dos contra-ejemplos citados en §2.7 (5.703,12 y 3.864,20) también.

---

## 3. Pesos de indiferencia (A4) — toneladas

| origen | `w*(1)` | `w*(m_F1)` | `w*(m_F2)` | `w*(m_F3)` |
|---|---:|---:|---:|---:|
| Shanghái | **13,83** | **14,90** | **15,53** | **15,29** |
| Ningbo | **15,67** | **16,92** | **17,66** | **17,38** |
| Busan | **10,33** | **11,04** | **11,46** | **11,31** |

Los 12 valores coinciden con §11. **F2 desde Shanghái queda a 0,47 t de su frontera** (16 vs 15,53) — la observación que explica B4, F1 y F4.

---

## 4. Solución base del modelo de transporte (B2, B3)

| métrica | control §11 | obtenido | ✓ |
|---|---|---|:-:|
| `Z_tr` | 837.301,40 USD/mes | **837.301,40** | ✔ |
| `X_LG` / `X_PC` | 75 / 100 (saturado) | 75 / 100 | ✔ |
| Oferta no comprada | 25 FEU en Busan (10 F1, 10 F2, 5 F3) | idem | ✔ |
| Relajación LP = MILP | sí | mismo valor y celdas | ✔ |
| Unicidad del óptimo (B5) | único | rango nulo en las 18 variables | ✔ |

### Plan óptimo — 10 celdas activas

| origen | familia | → LG | → PC |
|---|---|---:|---:|
| Shanghái | F1 | — | 40 |
| Shanghái | F2 | 10 | 20 |
| Shanghái | F3 | 20 | — |
| Ningbo | F1 | — | 25 |
| Ningbo | F2 | 20 | — |
| Ningbo | F3 | 15 | — |
| Busan | F1 | — | 5 |
| Busan | F2 | — | 10 |
| Busan | F3 | 10 | — |

### Efecto cupo (B4) — verificación adicional

| resultado | valor |
|---|---|
| `X_PC` sin restricción de cupo | **110 FEU** |
| `Z_tr` sin cupo | 837.153,30 |
| FEU desviados | 10, todos **F2 desde Shanghái** |
| Penalización unitaria | 14,81 USD/FEU |
| Sobrecosto del cupo | **148,10 USD/mes** = 837.301,40 − 837.153,30 |

---

## 5. Congestión portuaria (C1–C5)

| métrica | control §11 | obtenido | ✓ |
|---|---|---|:-:|
| `λ_LG` / `λ_PC` | — | 1,9000 / 2,7333 | ✔ |
| `ρ_LG` / `ρ_PC` | 0,792 / 0,911 | 0,7917 / 0,9111 | ✔ |
| `Ws_LG` / `Ws_PC` | 2,00 / 3,75 días | idem | ✔ |
| `Ls,LG` / `Ls,PC` | 3,80 / 10,25 buques | idem | ✔ |
| No linealidad (C3) | +6 % llegadas → +50 % espera | +5,13 % → **+50,0 %** | ✔ |
| `X_LG^max` / `X_PC^max` | 450 / 300 FEU/mes | idem | ✔ |
| C5: `X_PC^max` con `λ_base` = 2,95 | 37 FEU | 37,5 → 37 | ✔ |
| C5: `ρ_PC` del plan base | > 1, sin estado estable | **1,0278** | ✔ |
| C5: cupo mínimo en La Guaira | `K_LG ≥ 138` | 175 − 37 = 138 | ✔ |

Ley de Little verificada en ambos puertos con tolerancia 1e-9.

---

## 6. Lead time (D1–D3)

| ruta | control §11 | obtenido | ✓ |
|---|---:|---:|:-:|
| Busan → LG | 40,00 | 40,00 | ✔ |
| Shanghái → LG | 41,00 | 41,00 | ✔ |
| Busan → PC | 41,25 | 41,25 | ✔ |
| Ningbo → LG | 42,00 | 42,00 | ✔ |
| Shanghái → PC | 42,25 | 42,25 | ✔ |
| Ningbo → PC | 43,25 | 43,25 | ✔ |
| **Promedio ponderado** | **≈ 41,91** | **41,9143** | ✔ |

### D3 — estrés con `Ws_PC` duplicado

| métrica | control §11 | obtenido | ✓ |
|---|---|---|:-:|
| LT promedio | 44,06 días (cumple) | **44,06** | ✔ |
| FEU fuera de meta | 85 de 175 (49 %) | **85 (48,6 %)** | ✔ |

Detalle: incumplen Shanghái→PC (60 FEU, 46,00 d) y Ningbo→PC (25 FEU, 47,00 d). **Busan→PC queda exactamente en 45,00 días** — en el borde.

---

## 7. Modelo integrado (E1–E5)

| métrica | control §11 | obtenido | ✓ |
|---|---|---|:-:|
| Costo de espera (E1) | 78.750 USD | **78.750,00** | ✔ |
| `Z_int` base (E1) | 916.051 USD/mes | **916.051,40** | ✔ |
| % de espera | 8,6 % | **8,60 %** | ✔ |
| E2: Δespera al ampliar `K_PC` | +5.375 USD | **+5.375** | ✔ |
| E2: efecto neto | +5.227 USD/mes | **+5.227** | ✔ |
| E2: Δflete | −188 USD | **−148** | ⚠ **ver §13** |
| E2: concentrar 175 en PC | `Ws` = 6,0 · LT = 44,70 · `Z_int` ≈ 1.002.825 | 6,00 · 44,70 · **1.002.825** | ✔ |
| E3: `Ws_PC` con `μ` = 3,4 | 1,50 días | **1,50** | ✔ |
| E3: ahorro mensual | 33.750 USD | **33.750** | ✔ |
| E4: óptimo integrado | PC 85 · LG 90 | **85 / 90** | ✔ |
| E4: `Z_int` | ≈ 910.125 | **910.125,29** | ✔ |
| E4: LT | ≈ 41,72 | **41,72** | ✔ |
| E5: óptimo sin `K_LG` | PC 70 · LG 105 | **70 / 105** | ✔ |
| E5: `Z_int` | ≈ 907.494 | **907.494,46** | ✔ |
| E5: valor del cupo | ≈ 2.631 USD/mes | **2.630,83** | ✔ |

**Verificación adicional (E2):** con `K_PC` = 110, 120, 140 o sin límite, el resultado es idéntico (`X_PC` = 110). El enunciado lo afirma y se confirma.

---

## 8. Sensibilidad (F1–F4)

| métrica | control §11 | obtenido | ✓ |
|---|---|---|:-:|
| F1 (+20 %): plan | intacto | intacto, `X` = 75/100, `Z_tr` = 920.001 | ✔ |
| F1 (−20 %): plan | cambia, cupo activo se traslada | `X` = **90/85**, activa `K_LG`, `Z_tr` = 753.324 | ✔ |
| F2a: demanda +20 % | Infactible; déficit 20 FEU | **Infeasible**; 210 − 190 = 20 | ✔ |
| F2b: ampliar PC a 120 | `Z_tr` = 1.004.762 · `Z_int` ≈ 1.107.887 · LT 42,19 | idem exacto | ✔ |
| F2b: ampliar LG a 120 | `Z_tr` = 1.005.058 · `Z_int` ≈ 1.097.705 · LT 41,90 | idem exacto | ✔ |
| F2c: 210 por PC | `Ws` = 8,33 · LT ≈ 47,03 | **8,33 · 47,03** (`ρ` = 0,960) | ✔ |
| F3: 20 FEU/recalada | `Z_int` ≈ 925.271 | **925.271** | ✔ |
| F3: 40 FEU/recalada | `Z_int` ≈ 905.600 | **905.600** | ✔ |
| F3: `X_PC` recomendado | 85 en ambos | **85 en ambos** | ✔ |
| F4: tarifa crítica `α_F2` | 26,2 % | **26,197 %** | ✔ |
| F4: `w*_SHA(m)` = 16 t en ese α | sí | **16,0003** con α = 26,2 % | ✔ |
| F4: plan con α = 30 % | LG 90 · PC 85 | **90 / 85** | ✔ |
| F4: exoneración de F1 | ahorro 34.212; plan no cambia | **34.212**; plan idéntico | ✔ |

---

## 9. Parte G (opcional — fuera del alcance)

Verificada por completitud, **no forma parte del plan de construcción**. Si se decide incorporarla más adelante, estas son las cifras:

| métrica | control §11 | obtenido |
|---|---|---|
| Óptimo del subproblema 2×2 | 234.755,35 USD | **234.755,35** |
| Costo reducido de la celda vacía | +66,55 | **+66,55** |

Solución: SHA→LG 5 · SHA→PC 25 · NGB→LG 20 · NGB→PC 0. Matriz de costos F2: SHA-LG 4.737,36 · SHA-PC 4.722,55 · NGB-LG 4.650,24 · NGB-PC 4.701,98.

---

## 10. Cifras derivadas útiles (no publicadas en §11)

Verificadas y utilizables como controles secundarios:

| métrica | valor |
|---|---:|
| Costo de espera unitario, LG | 300 USD/FEU |
| Costo de espera unitario, PC | 563 USD/FEU |
| Costo de espera por puerto (base) | LG 22.500 · PC 56.250 |
| `Z_tr` sin restricción de cupo | 837.153,30 |
| `Z_tr` con pesos +20 % / −20 % | 920.001 / 753.324 |
| `Z_int` del óptimo E4 desglosado | `Z_tr` 837.524 + espera 72.602 |
| Ahorro del plan integrado sobre el de flete | 5.926 USD/mes |
| Sobrecosto de flete del plan integrado | +223 USD/mes |
| Ahorro de espera del plan integrado | −6.148 USD/mes |
| Valor marginal medio del cupo en LG | 175,39 USD/FEU |
| `ρ` del óptimo E5 | LG 0,8083 · PC 0,8978 |
| F2b: ventaja de ampliar LG sobre ampliar PC | 10.182 USD/mes |
| F2c: `Z_int` | 1.276.890 USD/mes |

---

## 11. Rango de la enumeración integrada (E4)

Verificación de la convexidad de `Z_int(X_PC)` con los cupos vigentes:

| `X_PC` | `X_LG` | `Z_tr` | espera | `Z_int` | LT |
|---:|---:|---:|---:|---:|---:|
| **85** | 90 | 837.524 | 72.602 | **910.125** | 41,72 |
| 88 | 87 | 837.479 | 73.661 | 911.140 | 41,75 |
| 91 | 84 | 837.435 | 74.803 | 912.238 | 41,79 |
| 94 | 81 | 837.390 | 76.030 | 913.420 | 41,83 |
| 97 | 78 | 837.346 | 77.345 | 914.691 | 41,87 |
| 100 | 75 | **837.301** | 78.750 | 916.051 | 41,91 |

`Z_int` es **monótona creciente** en `X_PC` dentro del rango admisible: el óptimo está en el extremo inferior, lo que confirma que la restricción activa pasó a ser `K_LG` (justificación de E5). Sin `K_LG`, la curva alcanza un **mínimo interior en `X_PC` = 70** (`Z_int` = 907.494), confirmando convexidad.

---

## 12. Ambos criterios de la meta de servicio

| escenario | LT promedio | ¿cumple? | FEU fuera de meta | ¿cumple? |
|---|---:|:-:|---:|:-:|
| Plan base (B) | 41,91 | ✔ | 0 / 175 | ✔ |
| Óptimo integrado (E4) | 41,72 | ✔ | 0 / 175 | ✔ |
| Óptimo sin `K_LG` (E5) | 41,61 | ✔ | 0 / 175 | ✔ |
| **Estrés D3** | **44,06** | **✔** | **85 / 175 (49 %)** | **✗** |
| Concentrar 175 en PC (E2) | 44,70 | ✔ | 175 / 175 | ✗ |
| Demanda alta, PC 120 (F2b) | 42,19 | ✔ | 0 / 210 | ✔ |
| Demanda alta, LG 120 (F2b) | 41,90 | ✔ | 0 / 210 | ✔ |
| **210 por PC (F2c)** | **47,03** | **✗** | **210 / 210** | **✗** |

Los dos criterios divergen en **dos escenarios de siete**. Es la evidencia cuantitativa del argumento de D3.

---

## 13. Discrepancias detectadas en el enunciado

Ninguna bloquea el desarrollo. Ambas deben documentarse explícitamente en el reporte.

### 13.1 — A6: «costo controlable ≈ 10,1 % del total desembarcado»

| lectura | cálculo | resultado |
|---|---|---:|
| **Literal** (`Z_tr` sobre el total) | 837.301,40 / 9.000.514,40 | **9,30 %** |
| **Con costo integrado** | 916.051,40 / 9.079.264,40 | **10,09 %** ← coincide con §11 |

El enunciado define el total desembarcado como `Z_tr` más el bloque constante (`Z_cat` = 9.000.514,40, verificado). Con esa definición el porcentaje es **9,30 %**, no 10,1 %. El 10,1 % solo se obtiene si el numerador **y** el denominador usan el costo integrado — es decir, si la espera ya se reconoce como costo, cosa que en la Parte A todavía no ocurre.

**Resolución recomendada:** reportar ambas cifras, indicando qué mide cada una:

- **9,30 %** — fracción del desembolso que decide el **modelo de transporte** (Parte A/B).
- **10,09 %** — fracción que decide el **modelo integrado**, una vez monetizada la congestión (Parte E).

El mensaje gerencial es idéntico en ambas lecturas y es el que el enunciado busca: **cerca del 90 % del desembolso es mercancía y tributo sobre mercancía, invariante al plan.**

### 13.2 — E2: «Flete −188 USD»

**El ahorro de flete correcto es −148 USD/mes.**

Evidencia triple:

1. **Cálculo directo:** `Z_tr(K_PC = 140) − Z_tr(K_PC = 100)` = 837.153,30 − 837.301,40 = **−148,10**.
2. **Vía B4:** son exactamente los 10 FEU de F2 desde Shanghái a 14,81 USD/FEU de penalización → 10 × 14,81 = **148,10**. La misma cifra que el propio enunciado usa en B4 al describir el efecto cupo.
3. **Aritmética interna del enunciado:** §11 reporta espera +5.375 y neto +5.227. Como `−148 + 5.375 = 5.227` ✔ mientras que `−188 + 5.375 = 5.187` ✗, el neto publicado confirma que el valor correcto es −148.

**Resolución:** usar **−148 USD** y anotar la corrección. El veredicto de la actividad (ampliar `K_PC` **no** conviene) es idéntico con cualquiera de los dos valores.

---

## 14. Cómo usar este apéndice

1. **Durante el desarrollo:** cada etapa lista sus cifras en sus criterios de aceptación; este documento es la referencia consolidada.
2. **En los tests:** las tablas de §1–§8 son la fuente de los valores esperados. Los de §10 sirven como controles secundarios que detectan errores que las cifras publicadas no cubren.
3. **En el reporte:** la tabla de verificación del notebook (§19) debe reproducir esta estructura con los valores obtenidos por el propio código.
4. **Ante un fallo:** seguir el orden de diagnóstico de [10-etapa-9-tests-y-ci.md](10-etapa-9-tests-y-ci.md) §9.6 — `α_f` → costos → balance → `Z_tr` → `λ`/`ρ` → Little → LT → `Z_int`.

> **Advertencia metodológica.** Estas cifras son un instrumento de diagnóstico, no un objetivo. Nunca deben incorporarse como constantes dentro de `src/`. Un modelo que devuelve 837.301,40 porque lo tiene escrito no resuelve nada; uno que lo calcula desde los parámetros, sí.

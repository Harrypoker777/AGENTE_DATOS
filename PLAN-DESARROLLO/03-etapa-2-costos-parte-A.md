# Etapa 2 — Función de costos y peso de indiferencia (Parte A: A1–A6)

**Objetivo:** producir una matriz de costos confiable y demostrar analíticamente *dónde* está la frontera entre puertos.

**Depende de:** etapa 1.
**Habilita:** etapas 3, 6, 7, 8.
**Módulo principal:** `src/proyecto_or/models/costos.py`.

---

## 2.0 Advertencia del enunciado

> *«La primera tarea no es optimizar. Es producir una matriz de costos confiable. Un modelo puede resolver correctamente una función mal construida y, aun así, recomendar un plan equivocado.»* — §3.

Esta etapa concentra el riesgo real del proyecto. Si `c_ijf` es incorrecto, todas las cifras posteriores lo serán, y CBC no protestará.

---

## 2.1 Estructura de costos en tres capas

$$c_{ijf} = \underbrace{(1+\alpha_f+\theta)}_{m_f} \cdot \underbrace{[F_{ij} + v_{ij} w_f]}_{\text{flete marítimo}} + \underbrace{G_j + \tau d_j w_f}_{\text{portuario + terrestre}}$$

Reagrupada como recta en el peso — forma que la actividad A4 explota:

$$c_{ijf}(w) = \underbrace{[m_f F_{ij} + G_j]}_{\text{ordenada}} + \underbrace{[m_f v_{ij} + \tau d_j]}_{\text{pendiente}} \cdot w$$

**Tres errores que este desarrollo previene:**

| Error | Consecuencia |
|---|---|
| Aplicar `m_f` al componente terrestre | infla el costo; el terrestre es nacional, no está en el CIF |
| Aplicar `m_f` al FOB dentro de `c_ijf` | mete la constante en la función objetivo (viola A6) |
| Omitir `m_f` sobre el flete | pierde el mecanismo central del caso: el arancel amplifica el flete |

---

## 2.2 A1 — Clasificar y consolidar

Ya resuelto en la etapa 1 (`data/aranceles.py`). Verificar aquí la integración: `costos.py` obtiene `α_f` llamando a `ad_valorem_ponderado(params)`, nunca replicando el cálculo.

**Control:** α = 12,0 / 20,0 / 17,0 % → m = 1,13 / 1,21 / 1,18. ✔ verificado.

---

## 2.3 A2 — Implementar `costo_total`

Firma exigida por el enunciado:

```python
def costo_total(origen: str, puerto: str, familia: str) -> float:
    """m_f * C_mar(origen, puerto, w_f) + C_ter(puerto, w_f), con
    m_f = 1 + alpha_f + theta. Todos los parametros -- F_ij, v_ij, G_j,
    d_j, tau, alpha_f, theta, w_f -- se leen de data/raw/*.csv."""
```

### Diseño recomendado

Implementar el núcleo con parámetros inyectables y exponer la firma exigida como envoltorio sobre los parámetros por defecto:

```python
def costo_maritimo(origen, puerto, peso_t, params) -> float:      # F_ij + v_ij * w
def costo_portuario_terrestre(puerto, peso_t, params) -> float:   # G_j + tau * d_j * w
def costo_unitario(origen, puerto, familia, params) -> float:     # nucleo: m_f*C_mar + C_ter
def costo_total(origen, puerto, familia) -> float:                # firma del enunciado
def matriz_costos(params) -> pd.DataFrame                         # las 18 combinaciones
def costo_desembarcado(origen, puerto, familia, params) -> float  # + FOB(1+sigma)*m_f  (solo reporte)
```

Motivo: la Parte F resuelve el modelo con `params` alterados (pesos ±20 %, α_F2 elevado). Sin inyección de parámetros, cada escenario exigiría reescribir la función o mutar estado global — la fuente más común de resultados no reproducibles.

`costo_desembarcado` existe para A6 y para el reporte; **nunca** entra en la función objetivo de la Parte B.

---

## 2.4 A3 — Verificar los 18 costos unitarios

Matriz completa, calculada y verificada (USD/FEU):

| origen | familia | La Guaira | Puerto Cabello | LG − PC | conviene |
|---|---|---:|---:|---:|:---:|
| Shanghái | F1 (24 t) | 5.703,12 | **5.422,95** | +280,17 | PC |
| Shanghái | F2 (16 t) | 4.737,36 | 4.722,55 | **+14,81** | PC |
| Shanghái | F3 (10 t) | **3.705,60** | 3.870,10 | −164,50 | LG |
| Ningbo | F1 | 5.603,68 | **5.385,66** | +218,02 | PC |
| Ningbo | F2 | **4.650,24** | 4.701,98 | −51,74 | LG |
| Ningbo | F3 | **3.634,80** | 3.864,20 | −229,40 | LG |
| Busan | F1 | 6.290,72 | **5.891,90** | +398,82 | PC |
| Busan | F2 | 5.269,76 | **5.127,90** | +141,86 | PC |
| Busan | F3 | **4.154,00** | 4.194,60 | −40,60 | LG |

### Los dos controles obligatorios

**Shanghái → Puerto Cabello, F1** (`w = 24`, `m = 1,13`):
```
flete      = 1.895 + 90·24 = 4.055,00
tributado  = 1,13 · 4.055  = 4.582,15
port.+terr = 380 + 0,12·160·24 = 840,80
TOTAL      = 5.422,95 USD/FEU        ✔
```

**Ningbo → La Guaira, F3** (`w = 10`, `m = 1,18`):
```
flete      = 1.520 + 94·10 = 2.460,00
tributado  = 1,18 · 2.460  = 2.902,80
port.+terr = 300 + 0,12·360·10 = 732,00
TOTAL      = 3.634,80 USD/FEU        ✔
```

Ambos reproducidos exactamente. Los contra-ejemplos que da §2.7 también se validan: SHA→LG/F1 = 5.703,12 y NGB→PC/F3 = 3.864,20.

### Lectura de la matriz — lo que ya anticipa la Parte B

- **F1 prefiere Puerto Cabello en los tres orígenes** (24 t: manda la tarifa por tonelada baja y los 160 km).
- **F3 prefiere La Guaira en los tres orígenes** (10 t: manda el cargo fijo bajo).
- **F2 se divide**: LG desde Ningbo, PC desde Shanghái y Busan. Es la familia bisagra, y su ventaja desde Shanghái es de apenas **14,81 USD/FEU** — el margen más delgado de la matriz. De ahí salen tanto B4 (efecto cupo) como F4 (sobretasa arancelaria).

---

## 2.5 A4 — Peso de indiferencia

Igualando `c_i,LG(w) = c_i,PC(w)` para un mismo origen:

$$w_i^*(m) = \frac{m\,(F_{i,PC}-F_{i,LG}) + (G_{PC}-G_{LG})}{m\,(v_{i,LG}-v_{i,PC}) + \tau\,(d_{LG}-d_{PC})}$$

### Resultados verificados

| origen | `w*(1)` sin arancel | `w*(m_F1=1,13)` | `w*(m_F2=1,21)` | `w*(m_F3=1,18)` |
|---|---:|---:|---:|---:|
| Shanghái | 13,83 t | 14,90 | 15,53 | 15,29 |
| Ningbo | 15,67 t | 16,92 | 17,66 | 17,38 |
| Busan | 10,33 t | 11,04 | 11,46 | 11,31 |

Coinciden con §11. **El arancel desplaza `w*` hacia arriba en los tres orígenes.**

### La explicación que el enunciado exige

El numerador contiene `m·(F_PC − F_LG)`, que es **positivo** (Puerto Cabello cobra más por contenedor). El denominador contiene `m·(v_LG − v_PC)`, también positivo (La Guaira cobra más por tonelada). Un `m` mayor amplifica ambos, pero el numerador arrastra además el término constante `(G_PC − G_LG) = +80`, que no crece con `m`. El efecto neto es que `w*` sube.

Interpretación económica: **el tributo multiplica el flete, y La Guaira es el puerto de flete barato en el componente fijo.** Cuanto más alta sea la tarifa de una partida, más se amplifica esa ventaja fija y más ancho es el rango de pesos en el que conviene La Guaira.

### Verificación de consistencia con la matriz de A3

Cada familia debe caer del lado correcto de su propio `w*`:

| origen | `w*(m_F1)` vs 24 t | `w*(m_F2)` vs 16 t | `w*(m_F3)` vs 10 t |
|---|---|---|---|
| Shanghái | 14,90 < 24 → **PC** ✔ | 15,53 < 16 → **PC** ✔ (margen 0,47 t) | 15,29 > 10 → **LG** ✔ |
| Ningbo | 16,92 < 24 → **PC** ✔ | 17,66 > 16 → **LG** ✔ | 17,38 > 10 → **LG** ✔ |
| Busan | 11,04 < 24 → **PC** ✔ | 11,46 < 16 → **PC** ✔ | 11,31 > 10 → **LG** ✔ |

**F2 desde Shanghái queda a 0,47 t de la frontera** — menos de media tonelada, como anticipa A5. Esa proximidad es la causa mecánica de que F4 pueda invertir la decisión con una sobretasa moderada y de que F1 (pesos −20 %) cambie el plan.

---

## 2.6 A5 — Graficar la envolvente

Detalle de implementación en [09-etapa-8-visualizacion.md](09-etapa-8-visualizacion.md). Especificación mínima:

- Seis rectas `c_ij(w)` para `8 ≤ w ≤ 32` t.
- **Tres paneles, uno por multiplicador** `m_f` (no un solo gráfico con las tres familias mezcladas).
- Marcar `w*_i` en cada panel.
- Trazar la **envolvente inferior** = `min` de las seis rectas: la ruta más barata para cada peso.
- Marcar la posición de cada familia sobre su propio panel.

**El rango [8, 32] no es arbitrario:** cubre las tres familias y sus versiones con 20 % más de peso (F1 llega a 28,8 t), que se analizan en F1. Un gráfico que se detenga en 24 t no sirve para la Parte F.

**Mecanismo a explicar en el texto:** por debajo de `w*` domina el cargo fijo (favorece La Guaira: `G_LG` = 300 < `G_PC` = 380 y `F_i,LG < F_i,PC`); por encima domina el costo por tonelada del acarreo terrestre y del flete variable (favorece Puerto Cabello: 160 km vs 360 km, y `v_i,PC < v_i,LG`).

---

## 2.7 A6 — Comprobar que la constante es constante

### Bloque constante

$$B = \sum_f D_f \cdot FOB_f (1+\sigma) \cdot m_f$$

| familia | `D_f` | `FOB(1+σ)` | `m_f` | aporte |
|---|---:|---:|---:|---:|
| F1 | 70 | 32.160 | 1,13 | 2.543.856 |
| F2 | 60 | 58.290 | 1,21 | 4.231.854 |
| F3 | 45 | 26.130 | 1,18 | 1.387.503 |
| | | | **total** | **8.163.213** |

Coincide **exactamente** con el valor de control de §11.

### Procedimiento

1. Resolver el modelo de la Parte B con la función objetivo `c_ijf` (A2). → `Z_tr = 837.301,40`.
2. Resolver con `c_ijf + FOB_f(1+σ)m_f` en cada celda. → `Z_cat = 9.000.514,40`.
3. Comprobar que **el plan óptimo es idéntico celda por celda** y que la diferencia es exactamente **8.163.213 USD/mes**.

**Verificado:** ambas soluciones coinciden en las 10 celdas activas; diferencia = 8.163.213,00.

### Razón formal (a incluir en el reporte)

`D_f` está fijada por la restricción de demanda: `Σ_i Σ_j x_ijf = D_f`. Por tanto `Σ_ijf FOB_f(1+σ)m_f · x_ijf = Σ_f FOB_f(1+σ)m_f · D_f` es una **constante** sobre todo el poliedro factible. Añadir una constante a una función objetivo lineal desplaza el valor óptimo pero no altera el argmin. Es demostración, no verificación empírica; el test es la confirmación.

### Costo total desembarcado y porcentaje controlable — **atención**

```
Total desembarcado = 8.163.213 + 837.301,40 = 9.000.514,40 USD/mes
Z_tr / total       =   9,30 %
```

§11 reporta «≈ 10,1 %». Esa cifra **solo** se obtiene tomando el costo integrado en el numerador:

```
Z_int / (Z_int + B) = 916.051,40 / 9.079.264,40 = 10,09 %
```

→ **Reportar ambas y explicitar la definición usada.** La lectura correcta y defendible: el 9,30 % es la fracción que decide el modelo de transporte; el 10,09 % es la fracción que decide el modelo integrado, una vez que la espera se reconoce como costo. Ver [12-apendice-cifras-verificadas.md](12-apendice-cifras-verificadas.md) §A6.

En cualquiera de las dos lecturas, el mensaje gerencial es el mismo y es el que pide el enunciado: **cerca del 90 % del desembolso es mercancía y tributo sobre mercancía; la decisión logística gobierna aproximadamente una décima parte.** Ese décimo es donde el proyecto puede generar valor.

---

## 2.8 Tests — `tests/test_costos.py`

| Test | Control |
|---|---|
| `test_costos_ejemplo` | SHA→PC/F1 = 5.422,95 y NGB→LG/F3 = 3.634,80 (±0,01) |
| `test_costos_contraejemplo` | SHA→LG/F1 = 5.703,12 y NGB→PC/F3 = 3.864,20 |
| `test_matriz_completa` | 18 filas, sin nulos, todas positivas |
| `test_estructura_lineal` | `c(w)` es afín: `c(w₁+w₂) − c(w₁) − c(w₂) + c(0)` ≈ 0 |
| `test_pesos_indiferencia_sin_arancel` | 13,83 / 15,67 / 10,33 |
| `test_pesos_indiferencia_con_arancel` | tabla completa de 9 valores de §2.5 |
| `test_arancel_desplaza_w_arriba` | `w*(m_f) > w*(1)` para los 9 pares |
| `test_coherencia_w_estrella_matriz` | el lado ganador de la matriz coincide con el lado de `w*` en los 9 casos |
| `test_terrestre_sin_multiplicador` | subir `θ` no altera `G_j + τ d_j w` |
| `test_sin_literales` | duplicar `τ` en `params` cambia el costo → prueba de A2 |
| `test_bloque_constante` | `B = 8.163.213` (±1) |

---

## 2.9 Criterios de aceptación

- [ ] `costo_total(origen, puerto, familia)` existe con la firma del enunciado.
- [ ] Los 18 costos coinciden con la tabla de §2.4.
- [ ] Los dos costos de control se reproducen con error < 0,01 USD.
- [ ] Los 9 pesos de indiferencia coinciden con §11.
- [ ] Se demuestra —y se prueba— que el arancel desplaza `w*` hacia arriba.
- [ ] `B = 8.163.213 USD/mes` y el plan es invariante a él.
- [ ] Ningún literal numérico del caso aparece dentro de `costos.py`.

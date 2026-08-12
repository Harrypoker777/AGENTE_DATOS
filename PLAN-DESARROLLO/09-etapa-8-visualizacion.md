# Etapa 8 — Visualización (A5 + gráficas de §10)

**Objetivo:** producir las tres familias de gráficas que exige §10 —envolvente `c(w)`, curva `ρ → Ws` y comparación de escenarios— de modo que cada una **demuestre un mecanismo**, no que decore un resultado.

**Depende de:** etapas 2, 4, 6, 7.
**Módulo:** `src/proyecto_or/viz/` (`envolvente.py`, `congestion.py`, `escenarios.py`).
**Entregable §10:** *«Gráficas: `c(w)` por ruta y familia con envolvente, curva `ρ → Ws`, comparación de escenarios»*.

---

## 8.0 Sistema visual común

Antes de la primera línea de código de gráfico, fijar los parámetros. Se usan **los mismos en las tres familias** para que el reporte se lea como un solo documento.

### Paleta — validada, no elegida a ojo

La identidad que el lector debe seguir en todo el reporte es **el puerto**. Dos series categóricas:

| rol | claro | oscuro |
|---|---|---|
| **La Guaira** | `#2a78d6` (azul) | `#3987e5` |
| **Puerto Cabello** | `#eb6834` (naranja) | `#d95926` |
| tercera serie (solo escenarios) | `#1baf7a` (aqua) | `#199e70` |
| envolvente / referencia | tinta primaria `#0b0b0b` | `#ffffff` |
| rejilla | `#e1e0d9` | `#2c2c2a` |
| eje / línea base | `#c3c2b7` | `#383835` |
| texto secundario | `#52514e` | `#c3c2b7` |

**Validación ejecutada** (`validate_palette.js`, ambos modos, `--pairs all`): todos los chequeos PASS. Peor par CVD ΔE 9,2 (claro) / 9,4 (oscuro); visión normal 24,0 / 20,9. Un WARN de contraste en el aqua sobre superficie clara obliga a **etiqueta directa visible** en la serie que lo use — está previsto abajo.

> El aqua se reserva para la tercera categoría de la comparación de escenarios. Nunca se usa para un tercer puerto: **no hay un tercer puerto**.

### Reglas de marca

- Líneas 2 px, marcadores ≥ 8 px, rejilla en hairline y recesiva.
- **Etiqueta directa selectiva**: nombrar la serie al final de la línea, no numerar cada punto.
- Leyenda siempre presente con ≥ 2 series; con una sola serie el título la nombra y no hay caja de leyenda.
- Texto en tinta de texto, **nunca en el color de la serie**.

### Codificación secundaria — obligatoria aquí

El gráfico A5 tiene **seis rectas**. Seis colores serían un anti-patrón. La solución correcta es **composición de canales**:

| canal | codifica | valores |
|---|---|---|
| **color** | puerto | azul = LG · naranja = PC |
| **estilo de línea** | origen | sólido = Shanghái · guiones = Ningbo · punteado = Busan |

Dos colores y tres estilos generan seis series distinguibles **sin color solo**, lo que además satisface el requisito de accesibilidad para daltonismo y para impresión en blanco y negro.

### Sin doble eje — nunca

`Z_tr` (USD) y `LT` (días) **jamás** comparten un gráfico con dos escalas verticales. Es el error de visualización más frecuente y el más engañoso: la posición relativa de las dos curvas depende de una elección arbitraria de escala. Cuando haya que mostrar ambos, usar **paneles pequeños apilados** que comparten el eje horizontal.

---

## 8.1 `viz/envolvente.py` — Actividad A5

### Especificación

| elemento | decisión |
|---|---|
| **Forma** | líneas (relación continua peso → costo) |
| **Paneles** | **tres, uno por multiplicador `m_f`** — exigido por A5, no negociable |
| Eje X | peso `w` ∈ **[8, 32] t**, compartido entre paneles |
| Eje Y | costo unitario USD/FEU, **escala compartida** entre los tres paneles |
| Series | 6 rectas por panel (3 orígenes × 2 puertos) |
| Envolvente | `min` de las seis, trazo grueso en tinta primaria por debajo de las líneas |
| Anotaciones | los 3 `w*_i` del panel, marcados con línea vertical hairline y valor etiquetado |
| Marcador | posición de la familia real de ese panel sobre su recta ganadora |

**El eje Y compartido es esencial:** con escalas independientes, los tres paneles parecen idénticos y se pierde el hecho de que F2 es la familia cara. Escalas comunes hacen visible la comparación entre paneles, que es el punto.

**El rango [8, 32] tampoco es negociable:** cubre las familias con +20 % de peso (F1 llega a 28,8 t). Un eje que termine en 24 t inutiliza el gráfico para justificar F1.

### Lo que el gráfico debe hacer evidente

1. Las rectas de La Guaira tienen **menor ordenada** y **mayor pendiente**; las de Puerto Cabello, al revés. Los cruces son los `w*`.
2. Al pasar de `m = 1,13` a `m = 1,21`, **los cruces se desplazan a la derecha**: es el mecanismo de A4 hecho imagen.
3. La envolvente inferior cambia de rama en cada `w*`: por debajo gana La Guaira (manda el cargo fijo), por encima gana Puerto Cabello (manda el costo por tonelada del acarreo).
4. **F2 desde Shanghái cae a 0,47 t de su cruce.** Anotarlo explícitamente con una llamada de texto: es el hallazgo que explica B4, F1 y F4 a la vez.

### Gráfico complementario recomendado

`w*_i(m)` como función de `m` en `[1,0 · 1,5]`, tres líneas (una por origen), con marcadores en los `m_f` del caso y una línea horizontal en `w = 16` t. La intersección de esa horizontal con la curva de Shanghái **es** la tarifa crítica de F4 (26,2 %). Un solo gráfico que conecta A4 con F4.

---

## 8.2 `viz/congestion.py` — curva `ρ → Ws`

### Especificación

| elemento | decisión |
|---|---|
| **Forma** | líneas, dos series (un puerto cada una) |
| Eje X | `ρ` ∈ [0, 0,98] — **detener antes de 1**, la asíntota no se dibuja |
| Eje Y | `Ws` en días |
| Anotaciones | punto de operación de cada puerto: `(0,792 · 2,00)` y `(0,911 · 3,75)`, con etiqueta directa |
| Referencia | banda vertical tenue en `ρ > 0,9` rotulada «zona de alta sensibilidad» |

Como cada puerto tiene su propio `μ`, son **dos curvas distintas** `Ws = 1/(μ(1−ρ))`, no una sola. Dibujarlas juntas muestra que a igual utilización, el puerto con menor `μ` sufre más.

### Segundo panel — el que explica el caso

`X_j → Ws_j` (flujo mensual en FEU contra espera en días), con:

- líneas verticales en `K_j` (90 y 100) y en `X_j^max` (450 y 300);
- puntos del plan base (75 y 100) y del plan integrado (90 y 85).

Este panel hace visible de un vistazo la conclusión de C4: **los cupos están muy lejos del límite de estabilidad**, de modo que la restricción activa es comercial. Con el eje X hasta 450 se ve que 90 y 100 son una fracción pequeña del rango físico.

### Tercer panel — el trade-off de E4

`X_PC → Z_int`, con las tres componentes en el mismo eje (todas en USD):

- `Z_tr(X_PC)` — decreciente, casi plana;
- costo de espera — creciente y convexa;
- `Z_int` — la suma, con **mínimo marcado en `X_PC` = 85**.

Es la imagen del resultado central de la Parte E: **el mínimo del total no coincide con el mínimo del flete**. Las tres curvas comparten unidad (USD), así que un solo eje es correcto — no es un caso de doble eje.

---

## 8.3 `viz/escenarios.py` — comparación

### Especificación

| elemento | decisión |
|---|---|
| **Forma** | barras horizontales agrupadas, **ordenadas por valor** (no alfabéticas) |
| Eje | uno solo por gráfico; USD y días **nunca** se mezclan |
| Estructura | **paneles pequeños apilados** que comparten el eje de categorías |
| Marcas | separación de 2 px entre barras adyacentes, extremo redondeado 4 px anclado a la línea base |
| Etiquetas | valor directo al final de cada barra; sin rejilla vertical redundante |

### Los tres paneles

| panel | métrica | series | referencia visual |
|---|---|---|---|
| 1 | `Z_int` (USD/mes) | por escenario | línea vertical en el caso base |
| 2 | Reparto `X_LG` / `X_PC` (FEU) | dos, apiladas | líneas en `K_LG` = 90 y `K_PC` = 100 |
| 3 | `LT` promedio (días) | por escenario | **línea de meta en 45 días** |

Escenarios a incluir: base · integrado E4 · integrado E5 · pesos ±20 % · demanda alta PC=120 · demanda alta LG=120 · concentrado en PC.

**El panel 3 debe usar color de estado, no color de serie:** verde `#0ca30c` si cumple, rojo `#d03b3b` si no — acompañado siempre de **icono y etiqueta**, nunca de color solo. Los escenarios F2c (47,03 días) y D3 por ruta deben destacar visualmente como incumplimiento.

### Gráfico específico para D3 — los dos criterios

Un panel de **dos métricas apiladas** para el escenario de estrés:

- barra superior: LT promedio (44,06) contra la meta (45) → **cumple**;
- barra inferior: % de FEU fuera de meta (48,6 %) → **incumple**.

Ver ambas juntas es el argumento de D3 convertido en imagen: la misma situación aprueba con un criterio y reprueba con el otro.

---

## 8.4 Implementación

```python
# viz/estilo.py — parametros compartidos
PALETA = {"LG": "#2a78d6", "PC": "#eb6834", "extra": "#1baf7a"}
ESTILO_ORIGEN = {"SHA": "-", "NGB": "--", "BUS": ":"}
TINTA, REJILLA, EJE = "#0b0b0b", "#e1e0d9", "#c3c2b7"
def aplicar_estilo(ax) -> None: ...        # rejilla recesiva, spines, tipografia

# viz/envolvente.py
def grafico_envolvente(params, rango=(8, 32), ax=None) -> Figure      # A5
def grafico_w_estrella_vs_m(params, ax=None) -> Figure

# viz/congestion.py
def grafico_rho_ws(params, ax=None) -> Figure
def grafico_flujo_ws(params, ax=None) -> Figure
def grafico_trade_off(enumeracion: pd.DataFrame, ax=None) -> Figure

# viz/escenarios.py
def grafico_comparacion(tabla: pd.DataFrame, metrica: str, ax=None) -> Figure
def grafico_criterios_d3(resumen: dict, ax=None) -> Figure
```

**Convenciones de API:**

- Toda función acepta `ax=None` y devuelve la figura → componible en el notebook y testeable.
- **Ninguna llama a `plt.show()` ni a `plt.savefig()` internamente.** El guardado se decide fuera (`docs/figuras/` o embebido en el notebook).
- Los datos entran como argumento; las funciones de `viz/` **no resuelven modelos**. Separación estricta: `models/` calcula, `viz/` dibuja.

---

## 8.5 Verificación

El validador chequea color, no geometría. Después de generar cada figura, **abrirla y mirarla**:

- [ ] etiquetas que no se solapan (los seis extremos de línea en A5 son el riesgo real);
- [ ] los tres paneles de A5 comparten escala Y y se pueden comparar entre sí;
- [ ] la curva `ρ → Ws` no dibuja la asíntota ni valores fuera de rango;
- [ ] ninguna figura tiene dos escalas verticales;
- [ ] las series son distinguibles **en escala de grises** (prueba de impresión);
- [ ] los `w*` anotados coinciden con los valores numéricos de la etapa 2.

### Tests posibles

Las gráficas no se testean por píxel, pero sí por contenido:

| Test | Comprueba |
|---|---|
| `test_envolvente_tres_paneles` | la figura tiene 3 ejes |
| `test_envolvente_seis_lineas` | cada eje tiene 6 líneas + envolvente |
| `test_envolvente_rango` | el eje X cubre [8, 32] |
| `test_envolvente_valores` | la envolvente en `w = 24` coincide con `min` de la matriz de costos |
| `test_sin_doble_eje` | ninguna figura tiene un `twinx` |

---

## 8.6 Criterios de aceptación

- [ ] A5 completo: 6 rectas, 3 paneles por `m_f`, envolvente inferior, `w*` marcados, rango [8, 32].
- [ ] El mecanismo de la envolvente está explicado en texto junto al gráfico.
- [ ] F2 desde Shanghái está anotada con su distancia de 0,47 t a la frontera.
- [ ] Curva `ρ → Ws` con los puntos de operación de ambos puertos.
- [ ] Panel `X_j → Ws_j` con `K_j` y `X_j^max` marcados.
- [ ] Panel del trade-off de E4 con el mínimo en `X_PC` = 85.
- [ ] Comparación de escenarios con la línea de meta de 45 días y color de estado + etiqueta.
- [ ] Gráfico de los dos criterios de D3.
- [ ] Color por puerto, estilo de línea por origen; sin color-solo.
- [ ] Ninguna figura con doble eje vertical.

# Etapa 1 — Datos crudos y clasificación arancelaria (Actividad A1)

**Objetivo:** dejar **todos** los parámetros del caso en `data/raw/*.csv` y construir el módulo que calcula el *ad valorem* ponderado por familia leyendo del archivo, nunca de literales.

**Depende de:** etapa 0.
**Habilita:** etapa 2 (función de costos) y, por consecuencia, todo lo demás.
**Cubre:** A1 y la exigencia transversal de §A2 y de «Sobre las tarifas arancelarias del caso».

---

## 1.1 Principio rector

> *«Parte del entregable consiste en dejar esos valores en `data/raw/` precisamente para que puedan actualizarse sin tocar el código.»* — §3, enunciado.

Esta etapa es la que permite que la Parte F se ejecute como **cambio de datos** y no como reescritura. Si un solo número del caso queda incrustado en una función, F4 (sobretasa arancelaria) y F1 (pesos ±20 %) obligan a editar lógica, y el proyecto pierde la propiedad que el enunciado premia.

---

## 1.2 Archivos a crear en `data/raw/`

### `partidas.csv` — catálogo arancelario (§2.6)

Columnas: `familia, codigo_nandina, descripcion, participacion, ad_valorem`.

| familia | codigo_nandina | descripción | participación | ad valorem |
|---|---|---|---|---|
| F1 | 7214.20.00 | Barras de hierro o acero con muescas (cabillas) | 0,30 | 0,05 |
| F1 | 7318.15.00 | Tornillos y pernos de fundición, hierro o acero | 0,30 | 0,15 |
| F1 | 8201.30.00 | Azadas, picos, rastrillos y herramientas de mano | 0,20 | 0,15 |
| F1 | 3925.90.00 | Artículos de plástico para la construcción | 0,20 | 0,15 |
| F2 | 8450.11.00 | Máquinas de lavar ropa, automáticas | 0,30 | 0,20 |
| F2 | 8516.60.00 | Hornos, cocinas y placas de cocción eléctricas | 0,30 | 0,20 |
| F2 | 7323.93.00 | Artículos de uso doméstico de acero inoxidable | 0,20 | 0,15 |
| F2 | 8414.51.00 | Ventiladores de mesa, de pie o de pared | 0,20 | 0,25 |
| F3 | 3924.10.00 | Vajilla y artículos de cocina de plástico | 0,30 | 0,20 |
| F3 | 3923.30.00 | Bombonas, botellas y frascos de plástico | 0,30 | 0,15 |
| F3 | 9603.90.00 | Escobas, cepillos y artículos similares | 0,25 | 0,20 |
| F3 | 4819.10.00 | Cajas de papel o cartón corrugado | 0,15 | 0,10 |

> Guardar participaciones y tarifas como **fracciones** (0,30 / 0,05), no como porcentajes. Elegir una convención y documentarla evita el error de un factor 100 en `m_f`.

### `familias.csv` — peso y valor por familia (§2.1, §2.6)

Columnas: `familia, descripcion, peso_feu_t, fob_feu_usd`.

| familia | descripción | `w_f` (t) | FOB/FEU (USD) |
|---|---|---|---|
| F1 | Ferretería y construcción | 24 | 32.000 |
| F2 | Hogar y electrodomésticos | 16 | 58.000 |
| F3 | Misceláneos y plásticos | 10 | 26.000 |

El seguro **no** se almacena: es `σ · FOB_f` con `σ = 0,005` y se calcula. Guardarlo como columna crearía una segunda fuente de verdad que puede desincronizarse.

### `tarifas_maritimas.csv` — flete por ruta (§2.5)

Columnas: `origen, puerto, F_fijo_usd_feu, v_usd_t`.

| origen | puerto | `F_ij` | `v_ij` |
|---|---|---|---|
| Shanghái | LG | 1.560 | 96 |
| Shanghái | PC | 1.895 | 90 |
| Ningbo | LG | 1.520 | 94 |
| Ningbo | PC | 1.910 | 88 |
| Busan | LG | 1.840 | 106 |
| Busan | PC | 2.070 | 100 |

### `puertos.csv` — cargos, distancias, cupos y colas (§2.4, §2.7, §2.8, §2.9)

Columnas: `puerto, nombre, G_usd_feu, distancia_km, cupo_feu_mes, mu_buques_dia, lambda_base_buques_dia, aduana_dias, terrestre_dias`.

| puerto | `G_j` | `d_j` | `K_j` | `μ_j` | `λ_base,j` | aduana | terrestre |
|---|---|---|---|---|---|---|---|
| LG | 300 | 360 | 90 | 2,4 | 1,8 | 4 | 1,0 |
| PC | 380 | 160 | 100 | 3,0 | 2,6 | 3 | 0,5 |

> Mantener `K_j` (FEU/mes, restricción comercial) y `μ_j` (buques/día, capacidad física) en la misma tabla es correcto, pero el código nunca debe compararlos. El enunciado insiste en esta distinción en §2.4 y en §12.

### `oferta.csv` — `S_if` (§2.2)

Columnas: `origen, familia, feu`. Nueve filas: Shanghái (40, 30, 20), Ningbo (25, 20, 15), Busan (15, 20, 15). Total 200.

### `demanda.csv` — `D_f` (§2.3)

Columnas: `familia, feu`. F1 = 70, F2 = 60, F3 = 45. Total 175.

### `transitos.csv` — tránsito marítimo (§2.9)

Columnas: `origen, puerto, transito_dias`.

| | LG | PC |
|---|---|---|
| Shanghái | 34 | 35 |
| Ningbo | 35 | 36 |
| Busan | 33 | 34 |

### `parametros_globales.csv` — escalares del caso

Columnas: `parametro, valor, unidad, referencia`.

| parámetro | valor | unidad | ref. |
|---|---|---|---|
| `theta` | 0,01 | fracción | §2.6 tasa por servicios aduaneros |
| `sigma` | 0,005 | fracción | §2.6 seguro sobre FOB |
| `tau` | 0,12 | USD/t·km | §2.7 tarifa terrestre |
| `costo_espera` | 150 | USD/FEU·día | §2.10 `C_w` |
| `feu_por_recalada` | 25 | FEU/buque | §2.8 |
| `dias_mes` | 30 | días | §2.8 |
| `meta_lead_time` | 45 | días | §1 |

> `feu_por_recalada` y `dias_mes` **deben** ser parámetros y no constantes: F3 los varía a 20 y 40 FEU. Codificar `750` a mano es el error que hace imposible la actividad F3.

---

## 1.3 Módulo `src/proyecto_or/data/loaders.py`

Responsabilidad única: leer los CSV y devolver estructuras tipadas. Sin cálculos de negocio.

Diseño propuesto:

```python
@dataclass(frozen=True)
class Parametros:
    familias: pd.DataFrame       # indexado por familia
    partidas: pd.DataFrame
    tarifas: pd.DataFrame        # indexado por (origen, puerto)
    puertos: pd.DataFrame        # indexado por puerto
    oferta: pd.DataFrame         # indexado por (origen, familia)
    demanda: pd.DataFrame
    transitos: pd.DataFrame
    escalares: dict[str, float]

    @property
    def origenes(self) -> list[str]: ...
    @property
    def puertos_id(self) -> list[str]: ...
    @property
    def familias_id(self) -> list[str]: ...

def cargar(ruta_raw: Path | None = None) -> Parametros: ...
```

Requisitos:

1. **`frozen=True`.** Los escenarios de la Parte F se construyen con `dataclasses.replace(params, familias=familias_modificadas)`, no mutando el objeto base. Así ningún escenario contamina a otro — causa clásica de resultados irreproducibles en análisis de sensibilidad.
2. **Ruta por defecto resuelta desde el paquete**, no desde el CWD: `Path(__file__).resolve().parents[3] / "data" / "raw"`. De lo contrario el notebook y `pytest` cargan cosas distintas.
3. **Validación al cargar** (falla temprano y ruidosamente):
   - Las participaciones de cada familia suman 1,0 (±1e-9).
   - Hay exactamente 6 rutas, 3 orígenes, 2 puertos, 3 familias.
   - `S_if`, `D_f`, `K_j` ≥ 0; `Σ_i S_if ≥ D_f` para toda `f`.
   - `λ_base,j < μ_j` para todo puerto (sin esto no hay estado estable ni con flujo cero).
   - Todos los escalares esperados están presentes.
4. **Sin efectos secundarios ni caché global mutable.** Si se quiere caché, `functools.lru_cache` sobre la ruta.

---

## 1.4 Módulo `src/proyecto_or/data/aranceles.py` — Actividad A1

Responsabilidad: convertir el catálogo de partidas en el *ad valorem* ponderado y el multiplicador arancelario.

```python
def ad_valorem_ponderado(params: Parametros) -> dict[str, float]:
    """alpha_f = sum_p pi_p * alpha_p, leyendo participaciones de partidas.csv."""

def multiplicador_arancelario(params: Parametros) -> dict[str, float]:
    """m_f = 1 + alpha_f + theta."""

def resumen_arancelario(params: Parametros) -> pd.DataFrame:
    """Tabla familia | alpha_f | m_f | FOB | seguro, para el reporte."""
```

### Fórmula

$$\alpha_f = \sum_{p \in f} \pi_p \cdot \alpha_p, \qquad m_f = 1 + \alpha_f + \theta$$

### Verificación aritmética (debe salir del CSV, no escribirse)

| familia | desarrollo | `α_f` | `m_f` |
|---|---|---|---|
| F1 | 0,30·5 + 0,30·15 + 0,20·15 + 0,20·15 | **12,0 %** | **1,13** |
| F2 | 0,30·20 + 0,30·20 + 0,20·15 + 0,20·25 | **20,0 %** | **1,21** |
| F3 | 0,30·20 + 0,30·15 + 0,25·20 + 0,15·10 | **17,0 %** | **1,18** |

**Confirmado numéricamente.** Estos son los valores de control de §11 y la primera comprobación que el enunciado pide hacer («Verifique primero el α_f ponderado de 2.6»).

### El seguro y el IVA

- `seguro_f = σ · FOB_f` → 160 / 290 / 130 USD. Se calcula, no se almacena.
- **El IVA se liquida pero no se costea.** Si se implementa una función `liquidacion_completa()` para el expediente aduanero, debe devolver el IVA en un campo separado y estar **ausente** de todo lo que alimente la función objetivo. Documentarlo en el docstring evita que alguien lo sume «para completar».

---

## 1.5 Tests de esta etapa — `tests/test_aranceles.py`

| Test | Qué comprueba |
|---|---|
| `test_participaciones_suman_uno` | por familia, `Σ π_p = 1` |
| `test_alpha_ponderado` | `α = (0,12; 0,20; 0,17)` con tolerancia 1e-9 |
| `test_multiplicadores` | `m = (1,13; 1,21; 1,18)` |
| `test_alpha_reacciona_al_csv` | modificar una participación en memoria cambia `α_f` → prueba que **no** hay literales |
| `test_carga_valida_estructura` | 6 rutas, 3×3 oferta, 3 demandas, 2 puertos |
| `test_estabilidad_base` | `λ_base,j < μ_j` en ambos puertos |
| `test_oferta_cubre_demanda` | `Σ_i S_if ≥ D_f` para toda familia |

`test_alpha_reacciona_al_csv` es el más importante de la etapa: es la prueba operativa de que A2 («no incorporar valores literales dentro de la función») se cumple aguas arriba.

---

## 1.6 Criterios de aceptación

- [ ] Ocho archivos CSV en `data/raw/` con los valores de §2.1–§2.9.
- [ ] `cargar()` funciona desde `tests/`, desde `notebooks/` y desde la raíz, sin tocar `sys.path`.
- [ ] `ad_valorem_ponderado()` devuelve 12,0 / 20,0 / 17,0 % **calculados desde el CSV**.
- [ ] `multiplicador_arancelario()` devuelve 1,13 / 1,21 / 1,18.
- [ ] Cambiar una participación en el CSV cambia `α_f` sin tocar código Python.
- [ ] `pytest tests/test_aranceles.py` en verde.

---

## 1.7 Puntos de atención

1. **Excedente de oferta.** `Σ S = 200` vs `Σ D = 175`: sobran 25 FEU. No es un error de datos; es la disponibilidad que se modelará con `u_if` en la etapa 3.
2. **Margen de cupo estrecho.** `K_LG + K_PC = 190` contra una demanda de 175: **solo 15 FEU de holgura**. El enunciado avisa que basta un aumento moderado de demanda para la infactibilidad (F2a lo explota).
3. **Rango de pesos.** Las tres familias cubren 10–24 t. Ese rango es el que permite que el modelo elija puertos distintos por familia; no es decorativo.
4. **Codificación.** Los CSV llevan acentos (Shanghái). Guardar en UTF-8 y leer con `encoding="utf-8"` explícito. Alternativa robusta: usar claves ASCII (`SHA`, `NGB`, `BUS`) como identificadores y dejar el nombre acentuado en una columna `descripcion` que solo se use para imprimir.

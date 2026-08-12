# Etapa 9 — Batería de pruebas e integración continua

**Objetivo:** convertir las cifras de control de §11 en pruebas automáticas, de modo que un error de implementación falle en `pytest` y no en la lectura del reporte.

**Depende de:** etapas 1–8 (los tests se escriben junto a cada etapa; aquí se consolidan).
**Entregable §10:** *«Tests: balance, `ρ < 1`, Ley de Little, costos de ejemplo, `α_f` ponderado, invariancia del bloque constante, unicidad del óptimo»* → `tests/`.

---

## 9.0 Filosofía de prueba en un proyecto de optimización

> *«Las cifras de control permiten detectar errores antes de interpretar el resultado. No sustituyen el procedimiento y tampoco deben incorporarse como constantes dentro del código.»* — §11.

La distinción es precisa y debe respetarse:

| ✅ correcto | ❌ incorrecto |
|---|---|
| El código **calcula** `α_f` desde `partidas.csv`; el **test** compara contra 0,12 | El código devuelve `0.12` porque «es el valor correcto» |
| El código resuelve el LP; el test compara `Z_tr` contra 837.301,40 | El código verifica que `Z_tr == 837301.40` y ajusta si no |

**Las cifras de control viven en los tests, nunca en `src/`.** Un test que falla señala un error real; una constante en `src/` lo oculta.

### Tres capas de prueba

| capa | qué valida | ejemplo |
|---|---|---|
| **Identidades** | relaciones que deben cumplirse siempre | Ley de Little, balance oferta = demanda + no comprada |
| **Cifras de control** | reproducción de §11 | `Z_tr`, `Ws`, `LT`, `Z_int` |
| **Propiedades** | comportamiento estructural, no numérico | `Z_int` convexa en `X_PC`; `w*` creciente en `m` |

La tercera capa es la que detecta errores que las cifras de control no ven, porque un valor puntual puede coincidir por casualidad mientras el comportamiento es incorrecto.

---

## 9.1 Infraestructura — `tests/conftest.py`

```python
@pytest.fixture(scope="session")
def params() -> Parametros:
    """Parametros del caso base cargados una sola vez."""

@pytest.fixture(scope="session")
def plan_base(params) -> ResultadoTransporte:
    """Solucion optima de la Parte B; se resuelve una vez y se reutiliza."""

@pytest.fixture(scope="session")
def colas_base(params, plan_base) -> dict[str, MetricasCola]: ...

@pytest.fixture(scope="session")
def enumeracion_base(params) -> pd.DataFrame:
    """Enumeracion de la Parte E con cupos vigentes (16 LP)."""
```

`scope="session"` importa: el modelo se resuelve unas pocas veces en toda la suite, no una por test. Sin esto, la enumeración de la Parte E (16 LP) y la verificación de unicidad (36 LP) hacen que la suite tarde minutos.

### Tolerancias

Definirlas una vez, como constantes del módulo de tests:

| magnitud | tolerancia | justificación |
|---|---|---|
| `Z_tr`, `Z_int`, costos | **±1 USD** | criterio explícito de §11 |
| costos unitarios | ±0,01 USD | se comparan contra valores con dos decimales |
| `ρ`, `Ws`, `LT` | ±0,01 | precisión de las cifras publicadas |
| Ley de Little e identidades | **1e-9** | son identidades algebraicas exactas |
| flujos (FEU) | exacto | son enteros |

> Distinguir tolerancia numérica de tolerancia de modelo: Little debe cumplirse a nivel de precisión de máquina; `Z_tr` solo hasta el redondeo de las cifras publicadas.

---

## 9.2 Inventario de tests por archivo

| archivo | tests | actividades |
|---|---:|---|
| `test_estructura.py` | 4 | §10.1 |
| `test_aranceles.py` | 7 | A1 |
| `test_costos.py` | 11 | A2, A3, A4, A6 |
| `test_transporte.py` | 12 | A6, B1–B5 |
| `test_colas.py` | 12 | C1–C5 |
| `test_leadtime.py` | 10 | D1–D3 |
| `test_integrado.py` | 13 | E1–E5 + extensión |
| `test_sensibilidad.py` | 16 | F1–F4 |
| `test_viz.py` | 5 | A5, §10 |
| **total** | **≈ 90** | |

El detalle de cada test está en el `.md` de su etapa. Aquí se listan solo los **siete tests que §10 nombra explícitamente** como entregable:

| # | test | ubicación | control |
|---|---|---|---|
| 1 | **balance** | `test_transporte.py::test_balance` | `Σ u_if = 25`, en Busan |
| 2 | **`ρ < 1`** | `test_colas.py::test_utilizaciones` + `test_sistema_inestable_lanza` | 0,7917 / 0,9111 |
| 3 | **Ley de Little** | `test_colas.py::test_ley_de_little` | tres identidades, tol 1e-9 |
| 4 | **costos de ejemplo 2.7** | `test_costos.py::test_costos_ejemplo` | 5.422,95 / 3.634,80 |
| 5 | **`α_f` ponderado** | `test_aranceles.py::test_alpha_ponderado` | 12,0 / 20,0 / 17,0 % |
| 6 | **invariancia del bloque** | `test_transporte.py::test_invariancia_bloque` | Δ = 8.163.213, mismo plan |
| 7 | **unicidad del óptimo** | `test_transporte.py::test_unicidad` | rango nulo en 18 variables |

Ninguno puede faltar: son entregable nombrado, no elección del implementador.

---

## 9.3 Tests de propiedad recomendados

Añaden robustez real por encima de la reproducción de cifras:

| propiedad | enunciado | por qué importa |
|---|---|---|
| Monotonía de `w*` | `w*_i(m)` es creciente en `m` para los tres orígenes | valida el mecanismo de A4 y F4 |
| Convexidad | `Z_int(X_PC)` es convexa en el rango admisible | garantiza que la enumeración halla el óptimo global |
| Monotonía de `Ws` | `Ws_j` es creciente en `X_j` | valida el acoplamiento de C1 |
| Consistencia `w*` ↔ matriz | el puerto ganador de cada celda coincide con el lado de `w*` | conecta A3 con A4 |
| Invariancia de escala | multiplicar todos los costos por `k > 0` no cambia el plan | detecta errores de índice en la objetivo |
| Cota de dualidad | `Z_tr(sin cupos) ≤ Z_tr(con cupos)` | relajar una restricción nunca empeora |
| Estabilidad | todo escenario reportado como factible cumple `ρ_j < 1` | evita reportar métricas de un sistema inestable |

---

## 9.4 Marcas de pytest

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-q --strict-markers"
markers = [
    "lento: resuelve muchos LP (unicidad, enumeracion, sensibilidad)",
    "control: reproduce una cifra publicada en el enunciado",
]
```

Uso: `pytest -m "not lento"` durante el desarrollo iterativo; la suite completa en CI y antes de entregar. Marcar con `@pytest.mark.control` los ~35 tests que reproducen §11 permite generar la tabla de verificación del reporte directamente desde la salida de pytest — evidencia auditable en lugar de una tabla escrita a mano.

---

## 9.5 CI — `.github/workflows/ci.yml`

Ampliar el workflow de la etapa 0:

```yaml
name: ci
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ["3.11", "3.12"]
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python-version }}
          cache: pip
      - run: pip install -e ".[dev]"
      - run: pytest --cov=proyecto_or --cov-report=term-missing
```

**Puntos de atención:**

- CBC viene empaquetado con PuLP; no requiere `apt-get install`. Si se cambia a GLPK, hay que añadir el paso de instalación.
- Matplotlib en CI necesita backend sin display: `MPLBACKEND=Agg` en el entorno del job, o `matplotlib.use("Agg")` en `conftest.py`.
- Si la suite completa supera ~5 minutos, dividir en dos jobs: rápido (`-m "not lento"`) en cada push y completo en `pull_request`.

### Cobertura

No perseguir un porcentaje. Sí verificar que **los cuatro módulos de `models/` y los dos de `data/` están cubiertos**. Un módulo de modelo sin cobertura es un modelo sin verificar.

---

## 9.6 Orden de diagnóstico cuando algo falla

§11 prescribe el orden, y conviene seguirlo literalmente: *«Sospechar del solver antes de revisar esas capas suele ocultar errores más simples.»*

```
1. α_f ponderado (A1)          → si falla, todo lo demás falla
2. Costos unitarios (A3)       → 5.422,95 y 3.634,80
3. Balance oferta/demanda (B2) → Σ u = 25
4. Z_tr y flujos (B3)          → 837.301,40 · 75 / 100
5. Conversión λ y ρ (C1)       → 1,90 / 2,7333
6. Ley de Little (C2)          → identidades exactas
7. Lead time (D2)              → 41,91
8. Z_int (E1)                  → 916.051,40
```

La suite debe ejecutarse en este orden (nombrar los archivos con prefijo numérico si hace falta) para que **el primer fallo sea el más informativo**. Un `Z_int` incorrecto con `α_f` correcto y `Z_tr` correcto apunta al módulo de colas; un `Z_int` incorrecto con `α_f` incorrecto no apunta a nada.

---

## 9.7 Criterios de aceptación

- [ ] `pytest` en verde, ~90 tests.
- [ ] Los siete tests nombrados en §10 existen con esos nombres y esas verificaciones.
- [ ] Todas las cifras de §11 alcanzables por código están cubiertas por un test marcado `control`.
- [ ] Ninguna cifra de control aparece como constante dentro de `src/`.
- [ ] Los tests de propiedad (convexidad, monotonía, invariancia de escala) están implementados.
- [ ] CI verde en GitHub Actions.
- [ ] La suite completa corre en menos de 5 minutos, o está dividida por marcas.
- [ ] Las tolerancias están centralizadas y justificadas.

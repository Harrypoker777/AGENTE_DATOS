# Etapa 4 — Congestión portuaria M/M/1 (Parte C: C1–C5)

**Objetivo:** convertir el flujo mensual en FEU a una intensidad diaria de llegadas de buques, calcular las métricas de estado estable y determinar dónde está la frontera de estabilidad de cada puerto.

**Depende de:** etapa 3.
**Habilita:** etapas 5, 6, 7.
**Módulo:** `models/colas_puertos.py`.

---

## 4.0 El punto de conexión — y la fuente de errores más común

> *«La conversión entre ambas magnitudes es el punto de conexión entre los métodos y también una fuente frecuente de errores.»* — §5.

$$X_j \xrightarrow{\ \div (25\cdot 30)\ } \lambda_j \xrightarrow{\ \text{M/M/1}\ } \rho_j,\ W\!s_j,\ L_{s,j}$$

Dos reglas no negociables:

1. **Nunca comparar `X_j` con `μ_j`.** Miden objetos distintos (FEU vs buques) en períodos distintos (mes vs día). La comparación válida es `λ_j < μ_j`.
2. **Solo los flujos reales generan recaladas.** `X_j` se construye con `x_ijf`, jamás con `u_if`. La oferta no comprada no viaja.

---

## 4.1 C1 — Convertir y validar

$$\lambda_j(X_j) = \lambda_{base,j} + \frac{X_j / 25}{30} = \lambda_{base,j} + \frac{X_j}{750} \quad \text{(buques/día)}$$

### Resultados verificados con el plan base (`X_LG = 75`, `X_PC = 100`)

| puerto | `λ_base` | `X_j` | aporte `X_j/750` | `λ_j` | `μ_j` | `ρ_j = λ/μ` | estable |
|---|---:|---:|---:|---:|---:|---:|:---:|
| La Guaira | 1,8 | 75 | 0,1000 | **1,9000** | 2,4 | **0,7917** | ✔ |
| Puerto Cabello | 2,6 | 100 | 0,1333 | **2,7333** | 3,0 | **0,9111** | ✔ |

Coinciden con §11 (`ρ_PC ≈ 0,911`, `ρ_LG ≈ 0,792`).

### Notación de Kendall

Ambos sistemas se escriben **M/M/1 : (∞ / ∞ / FIFO)** — llegadas de Poisson, servicio exponencial, un servidor (muelle equivalente), capacidad del sistema infinita, población infinita, disciplina FIFO.

### El supuesto que sostiene todo el caso

> *«Suponer que la carga de la empresa genera recaladas **adicionales** es lo que produce el efecto de congestión. Si los contenedores viajaran en espacios ya reservados de buques que de todos modos iban a recalar, `λ_j` no aumentaría y no existiría externalidad alguna. El supuesto no es un detalle de conversión de unidades: es la premisa que debe defenderse.»* — §2.8.

Documentarlo explícitamente en el docstring del módulo y en el reporte. La actividad **F3** mide cuánto dependen las conclusiones de él.

### Implementación

```python
def tasa_llegadas(X_j: float, puerto: str, params) -> float:
    """lambda_j = lambda_base_j + X_j / (feu_por_recalada * dias_mes)."""
```

`feu_por_recalada` y `dias_mes` se leen de `parametros_globales.csv`. **Codificar `750` como literal hace imposible la actividad F3.**

---

## 4.2 C2 — Métricas de estado estable

$$L_s = \frac{\lambda}{\mu-\lambda} \qquad L_q = \frac{\rho^2}{1-\rho} \qquad W\!s = \frac{1}{\mu-\lambda} \qquad W\!q = \frac{\rho}{\mu-\lambda}$$

### Resultados verificados

| métrica | La Guaira | Puerto Cabello | unidad |
|---|---:|---:|---|
| `λ` | 1,9000 | 2,7333 | buques/día |
| `ρ` | 0,7917 | 0,9111 | — |
| **`Ws`** | **2,0000** | **3,7500** | días |
| `Wq` | 1,5833 | 3,4167 | días |
| **`Ls`** | **3,8000** | **10,2500** | **buques** |
| `Lq` | 3,0083 | 9,3389 | buques |
| `Ls` en contenedores | 95,0 | 256,3 | FEU (= `Ls · 25`) |

`Ws` = 2,00 y 3,75 días; `Ls` = 3,80 y 10,25 buques — coinciden con §11.

### Guarda de estabilidad (obligatoria)

```python
class SistemaInestableError(ValueError):
    """rho >= 1: el sistema no alcanza estado estable; las formulas no aplican."""
```

Las fórmulas M/M/1 con `ρ ≥ 1` devuelven números negativos o infinitos **sin fallar**. Un `Ws` negativo propagado a un lead time produce un resultado absurdo que puede pasar inadvertido. La guarda debe lanzar excepción, no devolver `nan`. Esto es lo que hace que C5 y F2c sean diagnósticos y no accidentes.

### Ley de Little — test independiente

$$L_s = \lambda\,W\!s \qquad L_q = \lambda\,W\!q \qquad W\!s = W\!q + \frac{1}{\mu}$$

> *«Si estas identidades no se cumplen dentro de la tolerancia numérica, la implementación contiene un error.»* — §12.

Es una verificación **independiente**: si se calculan las cinco métricas desde fórmulas separadas y Little se cumple, el álgebra es correcta. Implementarlas todas derivándolas unas de otras haría el test tautológico. Calcular `Ls`, `Lq`, `Ws`, `Wq` cada una desde su propia fórmula cerrada, y usar Little solo como prueba.

### Unidades: `Ls` y `Lq` son buques

> *«Todos los FEU de una recalada heredan el tiempo de su buque. Por ello, `Ws` se interpreta también como el tiempo promedio por contenedor. Esta traducción vale para los **tiempos**, no para los inventarios: `Ls` y `Lq` siguen contando buques.»* — §2.8.

Para expresar el inventario en contenedores hay que multiplicar por 25. El módulo debe exponer ambas y nombrarlas sin ambigüedad (`Ls_buques`, `Ls_feu`).

---

## 4.3 C3 — Interpretar la no linealidad

**Verificado, Puerto Cabello:**

| | sin la carga de la empresa | con la carga | variación |
|---|---:|---:|---:|
| `λ` | 2,6000 | 2,7333 | **+5,13 %** |
| `μ − λ` | 0,4000 | 0,2667 | −33,3 % |
| `Ws` | 2,50 días | 3,75 días | **+50,0 %** |

Un aumento de llegadas **inferior al 6 %** produce un aumento de espera del **50 %**. Coincide con la referencia de §5.

### El mecanismo

`Ws = 1/(μ−λ)` no depende de `λ` sino de la **holgura** `μ−λ`. Cerca de la saturación esa holgura es pequeña, de modo que un incremento absoluto modesto de `λ` la consume en proporción alta. Formalmente:

$$\frac{d\,W\!s}{d\lambda} = \frac{1}{(\mu-\lambda)^2}$$

La sensibilidad crece con el **cuadrado** de la inversa de la holgura. En Puerto Cabello (holgura 0,267) esa derivada es ≈ 14,1 días por buque/día; en La Guaira (holgura 0,50) es ≈ 4,0. **Puerto Cabello es 3,5 veces más sensible.**

### Comparación entre puertos

`ρ_PC = 0,911` vs `ρ_LG = 0,792`: una diferencia de utilización de 12 puntos porcentuales. Pero `Ws_PC / Ws_LG = 3,75 / 2,00 = 1,875`: la espera es **87,5 % mayor**. Una diferencia moderada de utilización produce una diferencia mucho mayor de espera porque el denominador `1−ρ` se aproxima a cero de forma hiperbólica.

**Consecuencia gerencial** — este es el argumento central del caso: cargar el puerto más barato hasta cerca de su límite no es gratis, aunque el flete diga que sí. Es lo que la Parte E monetiza.

---

## 4.4 C4 — Flujo máximo admisible

$$X_j^{max} = (\mu_j - \lambda_{base,j}) \cdot 25 \cdot 30 = (\mu_j - \lambda_{base,j}) \cdot 750$$

**Verificado:**

| puerto | `μ − λ_base` | `X^max` | `K_j` | restricción activa |
|---|---:|---:|---:|---|
| La Guaira | 0,6 | **450 FEU/mes** | 90 | **comercial** (`K` es 5,0× más restrictivo) |
| Puerto Cabello | 0,4 | **300 FEU/mes** | 100 | **comercial** (`K` es 3,0× más restrictivo) |

Coincide con §11.

**Conclusión que debe escribirse:** en el escenario base, ninguno de los dos cupos se acerca al límite de estabilidad. La restricción que limita el plan es **comercial, no física**. El cuello de botella es contractual (cuánto espacio tiene contratado la empresa), no la capacidad de los muelles. Esto cambia radicalmente la recomendación gerencial: negociar cupo es viable; ampliar capacidad portuaria no es la palanca.

> `X^max` es un límite **asintótico**, no operativo: alcanzarlo implicaría `ρ → 1` y `Ws → ∞`. Es la frontera donde las fórmulas dejan de aplicarse, no un objetivo alcanzable.

---

## 4.5 C5 — Probar la frontera de estabilidad

Escenario: una naviera competidora redirige servicios y el tráfico base de Puerto Cabello sube a `λ_base,PC = 2,95` buques/día.

**Verificado:**

| resultado | valor |
|---|---|
| `X_PC^max` nuevo | `(3,0 − 2,95)·750 = 37,5` → **37 FEU/mes** (vs 300 antes: **−87,5 %**) |
| Plan base evaluado (`X_PC = 100`) | `λ_PC = 2,95 + 0,1333 = 3,0833` > `μ_PC = 3,0` → **`ρ_PC = 1,028`** |
| Diagnóstico | **no existe estado estable** |
| Cupo mínimo requerido en La Guaira | `175 − 37 = 138` → **`K_LG ≥ 138 FEU`** |

Coincide con §11.

### La interpretación exigida: no es «una cola muy larga»

Con `ρ ≥ 1` el sistema **no tiene estado estable**. `Ws = 1/(μ−λ)` da un valor negativo, matemáticamente sin sentido. Lo que ocurre físicamente es que la cola **crece sin límite con el tiempo**: no converge a ningún promedio. No existe un «tiempo de espera promedio» que reportar, porque el promedio no está definido.

Esta distinción es la razón por la que el módulo debe lanzar `SistemaInestableError` en lugar de devolver un número. Un `Ws = −12,5 días` propagado a un lead time daría 22 días y el plan parecería excelente.

### Verificación del cupo mínimo en La Guaira

Con `X_PC` limitado a 37 FEU, los 138 FEU restantes deben entrar por La Guaira. Comprobar que ese volumen es estable allí: `λ_LG = 1,8 + 138/750 = 1,984 < 2,4` → `ρ_LG = 0,827`. ✔ Factible. La Guaira absorbe el shock, pero exige renegociar el cupo de 90 a 138 FEU (**+53 %**).

---

## 4.6 Diseño del módulo

```python
@dataclass(frozen=True)
class MetricasCola:
    puerto: str; lam: float; mu: float; rho: float
    Ls: float; Lq: float; Ws: float; Wq: float      # Ls, Lq en buques
    @property
    def Ls_feu(self) -> float: ...                  # * feu_por_recalada
    @property
    def estable(self) -> bool: ...

def tasa_llegadas(X_j, puerto, params) -> float
def metricas(X_j, puerto, params) -> MetricasCola          # lanza SistemaInestableError
def metricas_plan(X: dict, params) -> dict[str, MetricasCola]
def flujo_maximo(puerto, params) -> float                   # C4
def verificar_little(m: MetricasCola, tol=1e-9) -> bool
def kendall(puerto) -> str                                  # "M/M/1 : (inf/inf/FIFO)"
```

Firmas parametrizadas por `params`, no por constantes: **C5 varía `λ_base,PC`, E3 varía `μ_PC` y F3 varía `feu_por_recalada`.** Los tres escenarios deben ejecutarse construyendo un `params` alterno.

---

## 4.7 Tests — `tests/test_colas.py`

| Test | Control |
|---|---|
| `test_conversion_lambda` | `λ_LG = 1,90`, `λ_PC = 2,7333` (C1) |
| `test_utilizaciones` | `ρ_LG = 0,7917`, `ρ_PC = 0,9111` (C1) |
| `test_metricas_base` | `Ws` = 2,00 / 3,75; `Ls` = 3,80 / 10,25 (C2) |
| `test_ley_de_little` | las tres identidades en ambos puertos, tol 1e-9 (C2) |
| `test_ls_en_contenedores` | `Ls_feu = Ls · 25` |
| `test_sistema_inestable_lanza` | `ρ ≥ 1` → `SistemaInestableError`, no `nan` |
| `test_no_linealidad` | +5,13 % en `λ_PC` → +50,0 % en `Ws_PC` (C3) |
| `test_flujo_maximo` | `X_LG^max = 450`, `X_PC^max = 300` (C4) |
| `test_cupo_no_es_binding_fisico` | `K_j < X_j^max` en ambos puertos (C4) |
| `test_shock_trafico_base` | `λ_base,PC = 2,95` → `X^max = 37`; plan base inestable (C5) |
| `test_cupo_minimo_la_guaira` | `K_LG ≥ 138` y estable con ese flujo (C5) |
| `test_u_excluida_de_X` | `X_j` ignora `u_if` |

---

## 4.8 Criterios de aceptación

- [ ] `λ_LG = 1,90`, `λ_PC = 2,7333`; `ρ_LG = 0,7917`, `ρ_PC = 0,9111`.
- [ ] `Ws` = 2,00 y 3,75 días; `Ls` = 3,80 y 10,25 **buques**.
- [ ] Ley de Little verificada por `pytest` en ambos puertos.
- [ ] `ρ ≥ 1` lanza excepción tipada.
- [ ] `X^max` = 450 y 300; se concluye que la restricción activa es comercial.
- [ ] C5 reproduce `X_PC^max = 37`, diagnostica ausencia de estado estable y calcula `K_LG ≥ 138`.
- [ ] `750` no aparece como literal en el código.
- [ ] El supuesto de recaladas adicionales está documentado en el módulo.

<!--
Universo y carteras de referencia de la skill de trading algoritmico. Los pesos
los calcula SKILLS/scripts/carteras_base.py: ninguna cifra esta escrita a mano.
Referencia, no lista cerrada. Fechado en agosto de 2026.
-->

# Carteras de referencia

Tres construcciones analíticas sobre un universo de diez instrumentos líquidos que cubre acciones, bonos, materias primas y criptomonedas.

**Qué son:** el punto de partida de la skill. Cada una aplica un método declarado a supuestos declarados, y los pesos se calculan con `SKILLS/scripts/carteras_base.py`. Cambiar un supuesto y volver a correr regenera la tabla.

**Qué no son:** recomendaciones de inversión ni asesoramiento financiero. No consideran la situación, los objetivos, el horizonte ni la tolerancia al riesgo de nadie. **Los pesos salen de volatilidades supuestas de largo plazo, no de una estimación sobre datos actuales**, y hay que reestimarlos antes de usarlos para nada.

---

## Supuestos de volatilidad

Volatilidades anualizadas típicas de largo plazo. Son el único insumo de los pesos, así que el resultado no vale más que ellas.

| Clase | Instrumentos | Vol. supuesta |
|---|---|---|
| Acciones | `VTI` 16 % · `QQQ` 22 % · `VWO` 20 % | 16–22 % |
| Bonos | `TLT` 14 % · `TIP` 6 % | 6–14 % |
| Materias primas | `GLD` 15 % · `DBC` 15 % · `SLV` 28 % | 15–28 % |
| Criptomonedas | `BTC` 65 % · `ETH` 80 % | 65–80 % |

La de cripto está anclada en la observación de que su volatilidad anualizada se movió entre el 60 % y el 80 % a finales de 2025, entre tres y diez veces la del índice de referencia de renta variable. Las demás son rangos convencionales de largo plazo, no estimaciones recientes.

**Ninguna correlación entra en el cálculo.** Es una decisión, no un olvido: estimar una matriz de covarianzas con pocos datos introduce más error del que corrige. Por eso los métodos elegidos son los que no la necesitan, y por eso la volatilidad que se reporta es una **cota superior** —la suma ponderada— y no una estimación de la volatilidad real, que será menor.

---

## A — Paridad de riesgo por volatilidad inversa

Cada activo pesa en proporción inversa a su volatilidad, con tope del 25 % por activo.

| Ticker | Instrumento | Clase | Vol. | Peso |
|---|---|---|---:|---:|
| `TIP` | Tesoro indexado a inflación | bonos | 6 % | **25,0 %** |
| `TLT` | Tesoro EE. UU. largo plazo | bonos | 14 % | **12,6 %** |
| `GLD` | Oro físico | materias | 15 % | **11,7 %** |
| `DBC` | Materias primas amplio | materias | 15 % | **11,7 %** |
| `VTI` | Renta variable EE. UU. total | acciones | 16 % | **11,0 %** |
| `VWO` | Renta variable emergente | acciones | 20 % | **8,8 %** |
| `QQQ` | Tecnología de gran capitalización | acciones | 22 % | **8,0 %** |
| `SLV` | Plata física | materias | 28 % | **6,3 %** |
| `BTC` | Bitcoin | cripto | 65 % | **2,7 %** |
| `ETH` | Ethereum | cripto | 80 % | **2,2 %** |

Reparto: bonos 37,6 % · materias 29,7 % · acciones 27,8 % · cripto 4,9 %. Cota superior de volatilidad 17,3 %.

**Lo que hay que ver aquí:** `TIP` toca el tope. Sin él se llevaría más del 30 %, porque la volatilidad inversa concentra el capital en el activo de menor volatilidad estimada —que suele ser también el peor estimado—. El tope no es cosmético: es lo que impide que el método se coma a sí mismo.

**Qué la invalida:** que las volatilidades relativas cambien de orden. Si la renta fija deja de ser el activo tranquilo, esta cartera queda concentrada justo donde no debía.

---

## B — Presupuesto de riesgo por clase

Se asigna una fracción del **riesgo** —no del capital— a cada clase: acciones 40 %, bonos 20 %, materias primas 25 %, cripto 15 %. Dentro de cada clase, volatilidad inversa. Mismo tope del 25 %.

| Ticker | Instrumento | Clase | Vol. | Peso |
|---|---|---|---:|---:|
| `TIP` | Tesoro indexado a inflación | bonos | 6 % | **25,0 %** |
| `VTI` | Renta variable EE. UU. total | acciones | 16 % | **14,1 %** |
| `TLT` | Tesoro EE. UU. largo plazo | bonos | 14 % | **12,1 %** |
| `VWO` | Renta variable emergente | acciones | 20 % | **11,3 %** |
| `QQQ` | Tecnología de gran capitalización | acciones | 22 % | **10,2 %** |
| `GLD` | Oro físico | materias | 15 % | **9,4 %** |
| `DBC` | Materias primas amplio | materias | 15 % | **9,4 %** |
| `SLV` | Plata física | materias | 28 % | **5,0 %** |
| `BTC` | Bitcoin | cripto | 65 % | **1,9 %** |
| `ETH` | Ethereum | cripto | 80 % | **1,6 %** |

Reparto: bonos 37,1 % · acciones 35,6 % · materias 23,8 % · cripto 3,5 %. Cota superior 16,7 %.

**La diferencia con A que importa:** un 15 % del *riesgo* asignado a cripto se traduce en un **3,5 % del capital**. Esa brecha entre presupuesto de riesgo y peso de capital es exactamente lo que el método hace visible, y es lo que casi nadie calcula antes de asignar.

**Qué la invalida:** que el presupuesto por clase se elija por intuición y no por un criterio declarado. Aquí es un supuesto, y por eso está escrito arriba en vez de escondido en los pesos.

---

## C — Momento con control de volatilidad

**No es una lista de pesos: es una regla.** Su cartera cambia en cada rebalanceo y se calcula sobre datos extraídos, nunca se transcribe.

- **Universo:** los mismos diez instrumentos.
- **Señal:** rendimiento de los últimos doce meses **excluyendo el más reciente**. El mes que se omite evita la reversión de corto plazo, que es lo que ensucia la señal.
- **Selección:** los cinco mejores por señal, siempre que su rendimiento sea positivo. Si menos de cinco lo son, el resto queda en liquidez: la regla admite estar parcialmente fuera del mercado, y esa es su protección.
- **Ponderación:** volatilidad inversa entre los seleccionados, con el mismo tope del 25 %.
- **Escalado:** la cartera se escala a una volatilidad objetivo del 10 % anual, estimada sobre los últimos sesenta días. Si la volatilidad estimada supera el objetivo, se reduce exposición.
- **Rebalanceo:** mensual, el primer día hábil.

**Qué la invalida:** que la persistencia deje de existir. El momento es la anomalía más estudiada y también la que más rachas largas de mal comportamiento tiene; una travesía de dos años en negativo está dentro de lo esperable y no es señal de que el modelo esté roto.

---

## Antes de usar cualquiera de las tres

1. **Reestimar las volatilidades** sobre la serie extraída, con el procedimiento de `SKILLS/trading-algoritmico.md`. Los supuestos de aquí son de largo plazo y no describen el régimen actual.
2. **Aplicar costos**: comisión, diferencial y deslizamiento. Una cartera con rebalanceo mensual y cripto dentro los paga de verdad.
3. **Comprobar el sesgo de supervivencia** del universo: estos diez existen hoy, y esa es justamente la selección que infla los resultados históricos.
4. **Reportar las tres juntas, con su dispersión.** Presentar la de mejor rendimiento como «la recomendada» es el sesgo de selección que construir por método pretendía evitar.
5. **Declarar el número de configuraciones probadas.** Si se ajustaron topes, presupuestos o ventanas hasta que el resultado gustó, el rendimiento mide la búsqueda y no la señal.

Un contexto que conviene tener presente al leer cualquier resultado: en los primeros meses de 2026 las clases se movieron en direcciones opuestas —renta variable emergente y tecnología al alza, criptomonedas y materias primas a la baja—. Un backtest que abarque solo ese tramo describirá esa rotación, no una propiedad estable de las carteras.

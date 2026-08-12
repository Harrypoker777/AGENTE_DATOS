<!--
Capacidad de dominio: extraccion de datos de mercado y construccion de carteras
candidatas. Permanece inactiva fuera de ese contexto. Lectura bajo demanda.
Objetivo: < 200 lineas de cuerpo.
-->

# Trading algorítmico y datos de mercado

---

## 1. Cuándo se activa, y cuándo no

Solo cuando el material o el encargo tratan de **mercados financieros**: series de precios, carteras, señales, backtests, criptomonedas, materias primas o acciones.

Fuera de ese contexto permanece dormida. Un proyecto de logística que menciona «costo de oportunidad» o «volatilidad de la demanda» no la activa: la señal es el activo financiero, no la palabra.

Y dentro del contexto, cede como cualquier otra: manda el encargo del usuario, después el archivo de la etapa del plan, y solo entonces esto.

---

## 2. El pool de APIs gratuitas

Límites verificados en **agosto de 2026**. Las capas gratuitas cambian sin aviso: **comprueba el límite vigente antes de diseñar la extracción sobre él**, y registra en la bitácora la fecha de la comprobación.

| Fuente | Cubre | Clave | Límite verificado |
|---|---|---|---|
| **Binance** (público) | Cripto: OHLCV, libro, trades | No | Sin límite sobre datos públicos |
| **CoinGecko** sin clave | Cripto: precios, capitalización | No | 5–15 llamadas/min, **por IP compartida** |
| **CoinGecko** plan Demo | Cripto | Gratuita | 100/min, tope de 10 000/mes |
| **Finnhub** | Acciones, noticias, calendarios | Gratuita | 60 llamadas/min |
| **Alpha Vantage** | Acciones, divisas, algunas materias primas | Gratuita | **25 llamadas/día** |
| **FRED** | Macro y series de materias primas | Gratuita | Amplio |
| **Stooq** | Acciones y futuros continuos, CSV diario | No | Descarga directa |
| **Alpaca** | Acciones | Gratuita | Amplio |

Tres avisos que ahorran una tarde:

- **El límite de Alpha Vantage es diario, no por minuto.** Un backfill de treinta símbolos agota la cuota del día en la primera pasada. Sirve para exploración, no para poblar un histórico.
- **CoinGecko sin clave cuenta por IP**, compartida con todo el que salga por esa dirección. El límite efectivo es menor que el nominal y varía sin causa aparente.
- **Yahoo Finance no tiene API oficial.** Las bibliotecas que la consumen se rompen cuando cambia el sitio. Sirve para un análisis puntual, nunca como fuente de un proceso que deba correr mañana.

Para **materias primas** no hay ninguna fuente gratuita cómoda. Las dos vías practicables son las series de FRED —diarias a anuales, con décadas de historia— y los futuros continuos de Stooq. Ambas tienen huecos y convenciones propias que hay que documentar.

---

## 3. JSON como formato primario de extracción

Lo que devuelve la API se guarda **tal cual llega**, envuelto en metadatos, en `data/raw/`. Ahí es inmutable. Todo lo demás se deriva.

```
data/raw/<fuente>/<simbolo>/<intervalo>/<AAAA-MM-DD>.json
```

Guardar la respuesta cruda es lo que permite reconstruir cualquier cifra publicada meses después, cuando el proveedor ya revisó la serie o retiró el endpoint.

### El sobre

```json
{
  "fuente": "binance",
  "endpoint": "/api/v3/klines",
  "parametros": {"symbol": "BTCUSDT", "interval": "1d"},
  "simbolo_canonico": "BTC-USDT",
  "clase_activo": "cripto",
  "intervalo": "1d",
  "zona_horaria": "UTC",
  "moneda": "USDT",
  "ajustado_por_corporativas": false,
  "extraido_en": "2026-08-12T14:03:11Z",
  "rango_solicitado": {"desde": "2024-01-01", "hasta": "2026-08-11"},
  "filas": 954,
  "datos": [{"t": "2024-01-01T00:00:00Z", "o": 42283.58, "h": 44184.0,
             "l": 42180.0, "c": 44179.55, "v": 25022.85}]
}
```

Los cinco campos que casi nadie guarda y sin los cuales el archivo es inservible al mes: `zona_horaria`, `moneda`, `ajustado_por_corporativas`, `extraido_en` y `parametros`. Sin ellos no se puede saber qué significa la serie ni reproducir la llamada.

`ajustado_por_corporativas` va explícito incluso cuando no aplica —en cripto es `false` siempre—, porque el valor `null` no distingue «no aplica» de «no lo sé».

---

## 4. Validación de la extracción

Se ejecuta al escribir el archivo. Si falla, **no se escribe**: un `raw` corrupto contamina todo lo que se derive de él.

| Comprobación | Falla si |
|---|---|
| Campos del sobre | Falta alguno de los obligatorios |
| Recuento | `filas` no coincide con la longitud de `datos` |
| Orden | Las marcas de tiempo no son estrictamente crecientes |
| Duplicados | Se repite una marca de tiempo |
| Coherencia OHLC | No se cumple `l ≤ min(o,c) ≤ max(o,c) ≤ h` |
| Volumen | Algún valor negativo |
| Nulos | Falta algún precio en una barra |
| Cobertura | El rango devuelto no cubre el solicitado, sin declarar el faltante |
| Calendario | Hay huecos que el calendario declarado no explica |

La de coherencia OHLC es la que más veces salva: una barra con `h < c` indica un error de la fuente o un desalineamiento de columnas, y el precio resultante es plausible.

**Ningún hueco se rellena en la extracción.** Interpolar o arrastrar el último valor inventa precios que después se tratan como observados. Si hay que rellenar, se hace en la capa derivada, con el método declarado y una columna que marque qué filas son imputadas.

---

## 5. Fallos silenciosos propios de los datos de mercado

Ninguno lanza excepción. Todos producen un rendimiento plausible y falso.

| Fallo | Qué produce |
|---|---|
| **Precios sin ajustar por división o dividendo** | Una caída del 50 % que fue un desdoblamiento. El retorno de ese día es ficción |
| **Sesgo de supervivencia** | Un universo con solo los que siguen cotizando infla el rendimiento histórico y esconde la ruina |
| **Anticipación** *(look-ahead)* | Decidir con el cierre del mismo día en que se opera |
| **Series macro revisadas** | Usar la versión de hoy para un backtest de hace cinco años: ese dato no existía entonces |
| **Frontera de sesión** | Cortar el día a medianoche parte la sesión americana; cripto opera 24/7 y las acciones no |
| **Arrastre de precios en activos ilíquidos** | Volatilidad subestimada y correlaciones falsamente bajas |
| **Monedas mezcladas** | Sumar activos en distintas divisas sin convertir a una base declarada |
| **Reutilización de símbolo** | Un ticker reasignado a otra empresa empalma dos series ajenas |
| **Backtest sin costos** | Comisión, diferencial y deslizamiento convierten en pérdida muchas estrategias rentables sobre el papel |
| **Búsqueda dirigida por los datos** | Probar doscientas configuraciones y reportar la mejor mide la suerte, no la señal |

Las dos últimas son las que hunden más proyectos. El costo por operación se declara como parámetro y entra en el backtest desde la primera versión, no «después». Y el número de configuraciones probadas se reporta junto al resultado: sin él, el rendimiento no es interpretable.

---

## 6. Tres carteras candidatas

Cuando el encargo pida propuestas de cartera, se construyen **tres por método distinto**, nunca tres por intuición. Cada una es un artefacto analítico con su regla explícita:

| Cartera | Método | Qué asume |
|---|---|---|
| **A — Paridad de riesgo** | Peso inverso a la volatilidad, con tope por activo | Que el orden relativo de volatilidades se mantiene |
| **B — Presupuesto de riesgo por clase** | Fracción del *riesgo* asignada a cada clase; volatilidad inversa dentro | Que el presupuesto por clase está justificado, no intuido |
| **C — Momento con control de volatilidad** | Selección por rendimiento de doce meses menos el último, escalada a volatilidad objetivo | Que la persistencia observada continúa |

**El universo, los supuestos de volatilidad y los pesos de A y B están en `SKILLS/referencias/carteras-base.md`**, calculados por `SKILLS/scripts/carteras_base.py`. Diez instrumentos que cubren acciones, bonos, materias primas y cripto. C no lleva pesos fijos porque es una regla: su cartera se calcula en cada rebalanceo.

Esa referencia es el **punto de partida, no el resultado**: sus volatilidades son supuestos de largo plazo y hay que reestimarlas sobre la serie extraída antes de usar nada.

Las tres llevan **tope máximo por activo declarado**, porque sin tope la volatilidad inversa concentra el capital en el activo de menor volatilidad estimada, que suele ser también el peor estimado.

Cada cartera se entrega con: universo y por qué esos activos, período de estimación, regla y frecuencia de rebalanceo, costo por operación aplicado, rendimiento y **volatilidad realizada**, caída máxima, y el comportamiento en el peor tramo del período.

**Lo que acompaña obligatoriamente a las tres:**

- Un backtest describe el pasado. **No es una predicción**, y decirlo no es una formalidad: es la diferencia entre un análisis y una promesa.
- La cartera es una **construcción analítica con su método declarado**, no una recomendación de inversión ni asesoramiento financiero. No considera la situación, los objetivos ni la tolerancia al riesgo de nadie.
- Las tres se reportan **juntas y con su dispersión**. Presentar la de mejor rendimiento como «la recomendada» es exactamente el sesgo de selección que la construcción por método pretendía evitar.
- Qué invalidaría cada una: el supuesto que, de romperse, la vuelve inservible.

---

## 7. Errores frecuentes

| Error | Síntoma | Corrección |
|---|---|---|
| Guardar solo los precios, sin el sobre | Al mes nadie sabe si están ajustados ni en qué moneda | Envolver con metadatos siempre |
| Rellenar huecos al extraer | Precios inventados tratados como observados | Rellenar en la capa derivada, con marca |
| Backtest sin costos | Estrategia rentable que pierde en producción | Costo como parámetro desde la primera versión |
| Universo con solo los supervivientes | Rendimiento histórico inflado | Universo reconstruido a la fecha de cada rebalanceo |
| Serie macro en su última revisión | Anticipación indetectable | Usar la versión vigente en cada fecha |
| Cripto y acciones en el mismo calendario | Correlaciones calculadas sobre días que no existen | Alinear por calendario declarado, no por índice |
| Reportar la mejor de N configuraciones | Mide la suerte | Reportar N junto al resultado |
| Presentar una cartera como recomendación | Convierte un análisis en asesoramiento | Declarar método, supuestos y límites |

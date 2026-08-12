---
name: trading-algoritmico
description: Extrae datos de mercado de APIs gratuitas con un sobre JSON validado, y construye carteras candidatas de acciones, materias primas y criptomonedas. Úsala solo cuando el contexto sea de mercados financieros: series de precios, señales, backtests o carteras.
---

Lee `SKILLS/trading-algoritmico.md` y aplícalo.

**Solo se activa en contexto de mercados financieros.** Fuera de ahí permanece dormida: un proyecto de logística que menciona «volatilidad» no la activa. Dentro, cede igual que las demás ante el encargo del usuario y ante el archivo de la etapa del plan.

Lo que más se olvida:

- **Comprueba el límite vigente de la API antes de diseñar la extracción sobre él**, y registra la fecha de la comprobación. Las capas gratuitas cambian sin aviso; el de Alpha Vantage es **por día**, no por minuto.
- **La respuesta cruda se guarda tal cual, envuelta en metadatos, en `data/raw/`**, y ahí es inmutable. Los cinco campos que nadie guarda y sin los cuales el archivo es inservible: zona horaria, moneda, si está ajustado por corporativas, cuándo se extrajo y con qué parámetros.
- **Ningún hueco se rellena al extraer.** Interpolar inventa precios que después se tratan como observados.
- **Valida al escribir**: recuento, orden estricto de marcas de tiempo, sin duplicados, y coherencia `l ≤ min(o,c) ≤ max(o,c) ≤ h`. Si falla, no se escribe.
- **Los fallos silenciosos del dominio**: precios sin ajustar por división, sesgo de supervivencia, anticipación, series macro revisadas, backtest sin costos, y reportar la mejor de N configuraciones probadas.
- **Tres carteras por método distinto** —paridad de riesgo, presupuesto de riesgo por clase, y momento con control de volatilidad—, con tope por activo, y las tres reportadas juntas con su dispersión. El universo de diez instrumentos y los pesos de partida están en `SKILLS/referencias/carteras-base.md`, calculados por `SKILLS/scripts/carteras_base.py`; hay que reestimar las volatilidades antes de usarlos.
- **Un backtest describe el pasado, no predice.** La cartera es una construcción analítica con su método declarado, no una recomendación de inversión.

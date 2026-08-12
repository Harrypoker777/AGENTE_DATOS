# Etapa 10 — Notebook de análisis y reporte final

**Objetivo:** cerrar los entregables de §10 — el notebook que recorre las Partes A–F y el reporte académico en DOCX y PDF.

**Depende de:** etapas 1–9.
**Entregables §10:** `notebooks/caso_integrador.ipynb` · `reportes/reporte_final.docx` · `reportes/reporte_final.pdf`.

---

## 10.0 Principio

> *«Una solución académica debe ser reproducible. No basta con presentar el valor de la función objetivo: el repositorio debe permitir reconstruir los costos, resolver cada modelo, verificar las identidades y explicar la recomendación.»* — §10.

El notebook es **narrativa ejecutable**: importa de `src/`, no reimplementa. Cualquier fórmula escrita en una celda del notebook y no en un módulo es lógica que ningún test protege.

**Regla operativa:** si una celda del notebook contiene un cálculo de más de dos líneas, ese cálculo pertenece a `src/`.

---

## 10.1 Estructura del notebook

| § | contenido | fuente |
|---|---|---|
| 0 | **Resumen ejecutivo** (las seis preguntas) — *al inicio, aunque se escriba al final* | síntesis |
| 1 | El problema y la cadena metodológica `x → X → λ → Ws` | §1 |
| 2 | Datos y clasificación arancelaria; `α_f` = 12/20/17 % | A1 |
| 3 | Función de costos; matriz de 18; los dos controles | A2, A3 |
| 4 | Pesos de indiferencia; el arancel desplaza `w*` | A4 |
| 5 | **Gráfico de la envolvente** (3 paneles) | A5 |
| 6 | Invariancia del bloque constante; costo desembarcado | A6 |
| 7 | Modelo de transporte; plan óptimo; `Z_tr` = 837.301,40 | B1–B3 |
| 8 | Las dos razones del reparto: peso/arancel y cupo | B4 |
| 9 | Unicidad del óptimo | B5 |
| 10 | Congestión: `λ`, `ρ`, `Ws`; Little; **curva `ρ → Ws`** | C1–C3 |
| 11 | Flujo máximo admisible; frontera de estabilidad | C4, C5 |
| 12 | Lead time por ruta y promedio; **los dos criterios de D3** | D1–D3 |
| 13 | Costo omitido; `Z_int` = 916.051,40 | E1 |
| 14 | Ampliar cupo vs ampliar servicio | E2, E3 |
| 15 | Optimización integrada; **gráfico del trade-off** | E4 |
| 16 | El cupo correcto: La Guaira, no Puerto Cabello | E5 |
| 17 | Sensibilidad al peso y a la demanda | F1, F2 |
| 18 | Sensibilidad al supuesto de recalada y a la política arancelaria | F3, F4 |
| 19 | **Tabla de verificación contra las cifras de control de §11** | §11 |
| 20 | Conclusiones y limitaciones | — |

### Reglas de ejecución

- **Determinista y ejecutable de arriba abajo.** Verificar con `jupyter nbconvert --execute --to notebook --inplace`.
- **Sin rutas absolutas.** Las rutas se resuelven desde el paquete.
- Salidas guardadas en el `.ipynb` entregado: el evaluador debe poder leerlo sin ejecutar.
- Las tablas se generan desde los modelos, no se transcriben a mano.

### La tabla de verificación (§19) — la sección que más valor aporta

Tres columnas: **métrica · valor de control (§11) · valor obtenido · Δ · estado**. Generada por código, recorriendo los resultados. Convierte «confíe en mi resultado» en «aquí está la evidencia», y es lo que permite documentar de forma defendible las **dos discrepancias del enunciado**.

---

## 10.2 El resumen ejecutivo — las seis preguntas de §10

El enunciado exige que el notebook cierre respondiendo seis preguntas. Respuestas, con las cifras ya verificadas:

### 1. ¿Qué plan se recomienda?

**Reparto `X_PC` = 85, `X_LG` = 90** (óptimo integrado con los cupos vigentes, E4), no el reparto 100/75 que sugiere el modelo de transporte puro. Estructura: F1 íntegramente por Puerto Cabello, F3 íntegramente por La Guaira, F2 dividida según origen. La oferta de Busan se compra solo parcialmente (25 FEU no adquiridos).

**Si además se puede renegociar el cupo:** `X_PC` = 70, `X_LG` = 105 (E5).

### 2. ¿Cuánto cuesta?

| concepto | USD/mes |
|---|---:|
| Costo de transporte (`Z_tr`) | 837.524 |
| Costo de espera | 72.602 |
| **Costo logístico total (`Z_int`)** | **910.125** |
| Bloque constante (mercancía + tributo sobre mercancía) | 8.163.213 |
| **Total desembarcado** | **9.073.338** |

**Distinguir siempre costo controlable de total desembarcado:** la decisión logística gobierna aproximadamente el **10 %** del desembolso. El 90 % restante es mercancía y tributo sobre mercancía, invariante al plan (A6). El plan integrado ahorra **5.926 USD/mes** frente al plan que solo minimiza flete.

### 3. ¿Qué lead time produce?

**41,72 días** promedio ponderado, contra una meta de 45 → **cumple con 3,28 días de holgura**. Ninguna ruta individual supera la meta (rango 40,0 – 43,3 días). Bajo el estrés de D3 (espera duplicada en Puerto Cabello) el promedio aún cumple (44,06 días) pero **el 49 % de los FEU llegaría tarde**: la promesa al cliente debe hacerse por ruta o por percentil, nunca por promedio.

### 4. ¿En cuál puerto conviene ampliar el cupo?

**La Guaira**, no Puerto Cabello — y este es el hallazgo contraintuitivo del caso.

| medida | efecto sobre `Z_int` |
|---|---:|
| Ampliar `K_PC` de 100 a 140 (lo que pide el modelo de flete) | **+5.227 USD/mes** ✗ |
| Ampliar `K_LG` de 90 a 105 (lo que pide el modelo integrado) | **−2.631 USD/mes** ✓ |

Valor marginal: **175 USD por FEU** de cupo adicional en La Guaira. Alternativa superior a ambas: **mejorar la tasa de servicio de Puerto Cabello** a `μ = 3,4` buques/día, que ahorra 33.750 USD/mes contra un costo de 30.000 (E3).

### 5. ¿Qué tan sensible es la recomendación?

| supuesto | efecto |
|---|---|
| **Peso −20 %** | **cambia el plan**; el cupo activo pasa a La Guaira |
| Peso +20 % | plan intacto (sostenido por la saturación de `K_PC`) |
| **Demanda +20 %** | **infactible** con los cupos actuales (déficit 20 FEU); ampliar La Guaira ahorra 10.182 USD/mes frente a ampliar Puerto Cabello |
| FEU por recalada (20–40) | cambia la **magnitud** (±2,2 %), **no la recomendación** (`X_PC*` = 85 en los tres casos) |
| **Arancel de F2 ≥ 26,2 %** | **cambia el plan** |
| Exoneración de F1 | ahorra 34.212 USD/mes, plan invariante |

**Fragilidades reales:** la proximidad de F2 desde Shanghái a su peso de indiferencia (0,47 t) y el margen de cupo de solo 15 FEU sobre la demanda actual.

### 6. ¿Qué partidas arancelarias conviene vigilar?

Las de la **familia F2 (hogar y electrodomésticos)**, cuyo `α` ponderado de 20 % está a **6,2 puntos** de la tarifa crítica que reconfigura la red:

| partida | descripción | participación | `α` actual |
|---|---|---:|---:|
| **8450.11.00** | Máquinas de lavar ropa | 30 % | 20 % |
| **8516.60.00** | Hornos y cocinas eléctricas | 30 % | 20 % |
| **8414.51.00** | Ventiladores | 20 % | **25 %** |

Una sobretasa de salvaguarda sobre cualquiera de ellas puede elevar `α_F2` por encima de 26,2 % y trasladar F2 desde Shanghái de Puerto Cabello a La Guaira. En segundo orden, **F3 desde Busan** (margen 1,31 t). Las partidas de F1 no requieren vigilancia: están a más de 7 t de su frontera.

---

## 10.3 Reporte final — `reportes/`

Documento académico independiente del notebook, en **DOCX y PDF** (ambos exigidos).

### Estructura

| sección | contenido | ext. |
|---|---|---|
| Portada | título, autor, fecha | 1 p. |
| Resumen ejecutivo | las seis preguntas, con las cifras clave | 1–2 pp. |
| 1. Planteamiento | la doble tensión: peso/puerto y congestión endógena | 1 p. |
| 2. Datos y supuestos | fuentes, `α_f`, y **los supuestos de §12 con su frontera de validez** | 2 pp. |
| 3. Función de costos | tres capas, matriz, pesos de indiferencia, envolvente | 3 pp. |
| 4. Modelo de transporte | formulación, plan óptimo, las dos razones del reparto | 3 pp. |
| 5. Congestión portuaria | M/M/1, métricas, no linealidad, frontera de estabilidad | 2 pp. |
| 6. Lead time | por ruta, promedio, los dos criterios | 2 pp. |
| 7. Modelo integrado | costo omitido, optimización, el cupo correcto | 3 pp. |
| 8. Robustez | los cuatro análisis de la Parte F | 3 pp. |
| 9. Recomendaciones | plan, cupo, servicio, vigilancia arancelaria | 1–2 pp. |
| 10. Limitaciones | qué no modela y cuándo dejaría de valer | 1 p. |
| Anexos | tabla de verificación, formulario, diccionario | — |

### Sección 10 — Limitaciones (no omitir)

Distingue un trabajo profesional de uno escolar. Contenido mínimo, tomado de §12:

- **M/M/1 con muelle equivalente.** Un puerto real tiene varios muelles: la extensión correcta es M/M/s con Erlang C. El modelo de un servidor **sobreestima la espera** cuando hay paralelismo real.
- **Estado estable.** No se modela el transitorio. Ante un shock (C5), el sistema tarda en converger, y durante ese lapso las fórmulas no describen lo que ocurre.
- **Recaladas adicionales.** El supuesto de que la carga de la empresa genera recaladas nuevas es lo que crea la externalidad. Si viajara en espacio ya reservado, la congestión desaparecería del análisis. **F3 mide esta dependencia: afecta la magnitud (±2,2 %), no la recomendación.**
- **Tráfico base exógeno.** Salvo en C5, `λ_base` no reacciona al plan de la empresa ni al comportamiento de competidores.
- **Valoración aduanera.** Método del valor de transacción sobre CIF; no se modelan ajustes por vinculación, regalías ni valores de referencia.
- **Horizonte mensual y determinista.** Sin estacionalidad, sin variabilidad de demanda, sin inventario entre períodos.
- **Tarifas didácticas.** Los códigos NANDINA son reales, pero las tarifas *ad valorem* y las participaciones están calibradas para el ejercicio. En un estudio real deben tomarse del Arancel de Aduanas vigente y de la factura comercial.

### Generación

Dos rutas admisibles:

1. **`nbconvert` + edición.** `jupyter nbconvert --to docx` (vía pandoc) y `--to pdf`. Rápido, pero el resultado suele necesitar edición manual y **no debe entregarse como volcado del notebook**: el reporte tiene otra audiencia.
2. **Documento independiente** en Word/LaTeX que importa las figuras generadas por `viz/` y las tablas exportadas a `data/processed/`. Preferible: el reporte se dirige a la gerencia; el notebook, a quien verifica el método.

En cualquier caso, **las cifras del reporte deben provenir de las salidas del código**, no de transcripción manual. Exportar las tablas clave a `data/processed/*.csv` y citarlas cierra el circuito de reproducibilidad.

---

## 10.4 `README.md` final

Completar el esqueleto de la etapa 0 con:

- Resultado principal en tres líneas (plan, costo, lead time).
- Mapa **entregable de §10 → ruta en el repositorio** (la tabla completa).
- Instrucciones de reproducción de principio a fin.
- Nota sobre las dos discrepancias documentadas frente a §11.

---

## 10.5 Criterios de aceptación

- [ ] `notebooks/caso_integrador.ipynb` ejecuta de arriba abajo sin error y sin rutas absolutas.
- [ ] Cubre las Partes A–F en orden, importando de `src/` sin reimplementar lógica.
- [ ] Incluye la tabla de verificación contra §11, **generada por código**.
- [ ] Cierra con el resumen ejecutivo que responde **las seis preguntas**.
- [ ] La segunda pregunta distingue costo controlable de total desembarcado.
- [ ] `reportes/reporte_final.docx` y `reportes/reporte_final.pdf` existen.
- [ ] El reporte incluye la sección de limitaciones con la frontera de validez de los supuestos.
- [ ] Las dos discrepancias con §11 están documentadas y resueltas.
- [ ] `README.md` mapea cada entregable de §10 a su ruta.

<!--
Formulas, derivaciones y demostraciones dentro del entregable documental.
Complementa reportes.md (compilacion) y estilo-codigo.md (nombres y unidades en
el codigo). Lectura bajo demanda. Objetivo: < 200 lineas de cuerpo.
-->

# Matemática en el documento

Se activa cuando el documento incluye una fórmula, una derivación o una demostración. La matemática mal compuesta no lanza ningún error: compila, se ve razonable y afirma algo distinto de lo que se quería decir.

---

## 1. Preámbulo

```latex
\usepackage{amsmath}     % align, equation, \text, operadores
\usepackage{amssymb}     % simbolos: \mathbb, \leq, \subseteq
\usepackage{amsthm}      % teoremas y demostraciones
\usepackage{mathtools}   % \DeclarePairedDelimiter, \coloneqq, correcciones a amsmath
\usepackage{siunitx}     % magnitudes con unidad
\sisetup{output-decimal-marker={,}}   % coma decimal, coherente con el resto

\theoremstyle{plain}
\newtheorem{teorema}{Teorema}
\newtheorem{proposicion}{Proposición}
\newtheorem{lema}{Lema}
\theoremstyle{definition}
\newtheorem{definicion}{Definición}
\theoremstyle{remark}
\newtheorem*{observacion}{Observación}
```

Con el idioma configurado en español, el entorno `proof` rotula «Demostración» y cierra con el cuadrado. No hay que escribirlo a mano.

**Comprobación previa**, antes de compilar:

```
python SKILLS/scripts/verificar_dependencias.py matematica
```

Lo que falte se instala con la autorización del usuario, según el preflight de `SKILLS/reportes.md`. Nunca se reemplaza un paquete ausente por una construcción a mano —un `\newtheorem` improvisado o un símbolo dibujado con `\mathrm`—: compila igual y descuadra la numeración o la notación sin avisar.

---

## 2. Cuándo va en línea, desplegada o numerada

| Situación | Forma |
|---|---|
| Un símbolo o una expresión corta dentro de la frase | En línea: `$\rho < 1$` |
| Una expresión que el lector debe examinar | Desplegada sin número: `\[ … \]` |
| Una expresión que se cita después | `equation` con `\label`, referenciada con `\eqref` |
| Una derivación de varios pasos | `align`, alineada por el signo de relación |

Reglas que no se negocian:

- **Nunca `$$ … $$`.** Es sintaxis de TeX plano; produce espaciado vertical incorrecto y rompe la compatibilidad con `amsmath`. Se usa `\[ … \]`.
- **Se numera solo lo que se cita.** Numerar todo obliga al lector a comprobar si cada número importa. Para no numerar dentro de `align`, `\nonumber` en esa línea, o el entorno con asterisco.
- **Las referencias a ecuaciones con `\eqref`**, que aporta los paréntesis. Con `\ref` el número aparece suelto y ambiguo.
- **La ecuación es parte de la frase.** Lleva su puntuación: coma si la oración sigue, punto si termina.

---

## 3. Notación

- **Cada símbolo se define la primera vez que aparece**, con su unidad. Un símbolo sin definir obliga a inferirlo, y una inferencia equivocada no produce ningún error visible.
- **Un símbolo, un significado, en todo el documento.** Reutilizar una letra para dos magnitudes es la causa más común de una derivación que parece correcta y no lo es.
- **Los operadores van en redonda**, no en cursiva: `\log`, `\max`, `\min`, `\exp`, `\sum`. Escribir `log x` en cursiva significa el producto de tres variables. Para un operador propio, `\DeclareMathOperator{\var}{Var}`.
- **El texto dentro de una fórmula va en `\text{}`.** Un subíndice descriptivo se escribe `x_{\text{total}}`, no `x_{total}`, que se compone como producto de cinco letras.
- **Las unidades no se escriben en cursiva ni se separan a mano.** `\SI{250}{\milli\second}` produce el espacio fino correcto y no parte la línea entre el número y su unidad.
- **La convención decimal se declara una vez** y rige en fórmulas, tablas y prosa. Mezclar coma y punto en el mismo documento es un error de factor mil esperando a ocurrir.
- **Los delimitadores se escalan.** `\left(` y `\right)`, o mejor `\DeclarePairedDelimiter`, para que el paréntesis cubra la fracción que encierra.

---

## 4. Derivaciones

Una derivación se lee siguiendo los pasos, no confiando en el resultado.

```latex
\begin{align}
  C(x) &= \sum_{i} c_i\, x_i + f \label{eq:costo} \\
       &= \bar{c}\, \lVert x \rVert_1 + f
          && \text{si } c_i = \bar{c} \text{ para todo } i .
\end{align}
```

- **Alineación por el signo de relación**, no por el margen. La columna de `=` es lo que permite seguir el paso.
- **Cada paso lleva su justificación** cuando no es aritmética elemental: la definición aplicada, el supuesto usado o la ecuación previa. Va en la tercera columna con `&&`, o en el texto inmediatamente anterior.
- **Ningún paso se salta por evidente.** «Es inmediato que» sustituye una línea de álgebra por un acto de fe. Si de verdad es inmediato, ocupa una línea y no cuesta nada.
- **Los supuestos se declaran donde se usan**, no en una lista al principio que el lector ya olvidó.
- **La derivación termina en la magnitud que interesa**, con su unidad. Una cadena que acaba en una expresión adimensional cuando debía dar un costo señala un error de dimensiones aguas arriba.

**Comprobación de dimensiones.** Antes de dar por buena una fórmula, verifica que ambos lados tienen las mismas unidades. Es la revisión más barata y la que detecta el error que ningún compilador ve.

---

## 5. Teoremas y demostraciones

```latex
\begin{proposicion}[Condición de estabilidad]
\label{prop:estabilidad}
Sea $\rho = \lambda / \mu$ con $\lambda > 0$ y $\mu > 0$. Si $\rho \geq 1$,
la magnitud agregada no converge.
\end{proposicion}

\begin{proof}
Por definición, la suma parcial vale $S_n = \sum_{k=0}^{n} \rho^{k}$.
Cuando $\rho \geq 1$ cada término cumple $\rho^{k} \geq 1$, de modo que
$S_n \geq n + 1$. Por tanto $S_n \to \infty$ y el límite no existe.
\end{proof}
```

- **El enunciado es autocontenido.** Hipótesis, cuantificadores y dominio explícitos. Un teorema que necesita leer el párrafo anterior para entenderse está mal enunciado.
- **Hipótesis y conclusión, separadas.** Lo que se supone y lo que se concluye no se mezclan en una sola frase.
- **Cada paso se apoya en algo con nombre**: una definición, un supuesto del enunciado o un resultado previo referenciado.
- **La demostración termina cuando alcanza la conclusión enunciada**, no cuando se acaban las ideas.
- **Los casos se enumeran y se cierran todos.** Una demostración por casos que deja uno sin tratar está incompleta aunque el resultado sea cierto.

### Lo que no es una demostración

Distinguirlo importa más que demostrarlo:

| Lo que hay | Cómo se presenta |
|---|---|
| Comprobación numérica en varios casos | «Verificación numérica», con el número de casos y su rango. No es prueba |
| El resultado sale de una corrida del modelo | Resultado computacional, con la semilla y la configuración |
| Se sostiene pero no hay prueba | **Conjetura**, con la evidencia que la respalda y lo que faltaría para probarla |
| Prueba completa | Teorema o proposición, con su demostración |

Presentar una verificación numérica como demostración es la falla más cara de esta sección: nadie la detecta hasta que aparece el contraejemplo.

---

## 6. Errores frecuentes

| Error | Síntoma | Corrección |
|---|---|---|
| `$$ … $$` | Espaciado vertical desigual antes y después | `\[ … \]` |
| Subíndice descriptivo sin `\text` | `x_{total}` sale como producto de letras | `x_{\text{total}}` |
| Operador en cursiva | `log x` se lee como producto | `\log x` |
| `\mathbb{1}` como función indicadora | Sale un glifo ajeno: `amssymb` solo define versalitas huecas para letras, no para dígitos | `\mathbf{1}`, o un paquete que provea el símbolo |
| Un símbolo con dos significados | La derivación cuadra y el resultado no | Un símbolo, un significado |
| Unidad escrita a mano | El número y su unidad quedan en líneas distintas | `siunitx` |
| Numerar todas las ecuaciones | El lector busca referencias que no existen | Numerar solo lo citado |
| Coma y punto decimal mezclados | Discrepancia de factor mil entre tabla y texto | Declarar la convención una vez |
| Verificación numérica presentada como prueba | Sostiene hasta el contraejemplo | Rotularla como verificación |

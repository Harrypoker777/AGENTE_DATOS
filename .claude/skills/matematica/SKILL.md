---
name: matematica
description: Compone fórmulas, derivaciones, teoremas y demostraciones en el documento con notación correcta. Úsala cuando el entregable incluya matemática: una ecuación, una deducción paso a paso, una demostración formal o notación que deba definirse.
---

Lee `SKILLS/matematica.md` y aplícalo.

Lo que más se olvida:

- **Nunca `$$ … $$`**, que es TeX plano y descuadra el espaciado vertical. Se usa `\[ … \]`, y `equation` con `\label` solo cuando la ecuación se cita después.
- **Cada símbolo se define la primera vez, con su unidad**, y no se reutiliza para otra magnitud en todo el documento.
- Operadores en redonda (`\log`, `\max`), texto dentro de fórmula con `\text{}`, unidades con `siunitx`, convención decimal declarada una vez.
- **Ningún paso de una derivación se salta por evidente.** Cada uno se apoya en una definición, un supuesto o una ecuación previa, y se alinea por el signo de relación con `align`.
- **Comprueba las dimensiones** de ambos lados antes de dar una fórmula por buena. Es la revisión que ningún compilador hace.
- **Una verificación numérica no es una demostración.** Se rotula como tal, con el número de casos y su rango. Lo que se sostiene sin prueba se presenta como conjetura.
- Si falta un paquete de LaTeX, se comprueba con `kpsewhich`, se propone la instalación y se espera confirmación. Nunca se improvisa un sustituto a mano.

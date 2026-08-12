---
name: reportes
description: Genera el entregable documental en PDF o Word compilándolo con una cadena LaTeX, e instala la cadena si no la detecta. Úsala cuando pidan un informe, un reporte, un documento formal, un PDF o un archivo de Word con los resultados del proyecto.
---

Lee `SKILLS/reportes.md` y sigue su procedimiento.

Lo que más se olvida:

- **Pregunta el autor y propón el título** antes de compilar. Ninguno de los dos se supone. Si el título propuesto no convence, se usa literalmente el que dé el usuario.
- **La salida va siempre a `reportes/`**, en la raíz del repositorio entregable.
- **Resumen e índice son obligatorios.** El índice lo genera el compilador, nunca se escribe a mano.
- **Registro de artículo de investigación: impersonal.** Sin pronombres personales, sin narrador y sin apelar al lector. Forma con «se» y construcciones nominales.
- Estructura del argumento al modo de SQLBI: definir, explicar el mecanismo, enunciar la lectura ingenua y refutarla con cifras, declarar las condiciones de validez. Nada de adjetivos de folleto ni muletillas de relleno.
- **Preflight antes de compilar.** Comprueba motor LaTeX, `latexmk` y `pandoc`. Si falta algo, di qué falta y con qué comando se instala, y espera confirmación: nunca instales en silencio. Verifica el identificador del gestor de paquetes antes de ejecutarlo.
- Tras instalar, compila un documento mínimo para confirmar que la cadena quedó completa, y registra la dependencia con su versión en la bitácora y en la configuración del proyecto.
- **Compila con `latexmk`, no con una pasada suelta.** Una pasada única produce un PDF con las referencias sin resolver, y no falla al hacerlo.
- **Ninguna cifra se escribe a mano en la prosa.** El paquete las genera y el documento las lee. Lo mismo para figuras y tablas. Prueba: borra la salida, reconstruye y comprueba que el documento vuelve idéntico.
- Si piden PDF y Word y no hay plantilla obligatoria, usa Markdown como fuente única. Si la fuente es LaTeX, declara qué pierde el DOCX antes de entregarlo.
- Reporta siempre la dispersión junto al agregado, e incluye la sección de limitaciones y la de reproducción.
- Todo se compila en la máquina local, sin servicios en línea.

<!--
Generacion del entregable documental. Cadena LaTeX para PDF y pandoc para DOCX.
Lectura bajo demanda; indexada en 00-MAPA.md. Objetivo: < 200 lineas de cuerpo.
-->

# Generación de reportes

Se activa cuando el encargo pide un informe, un reporte, un entregable en PDF o un documento de Word.

---

## 1. Una fuente, dos salidas

El documento se **compila**; no se escribe a mano en su formato final. Nadie edita el PDF ni el DOCX: se regeneran.

**La salida va siempre a `reportes/`, en la raíz del repositorio entregable.** No dentro de `docs/`, que documenta el desarrollo, ni en la carpeta desde la que se ejecutó el comando.

```
reportes/
├── fuente/       el documento en .tex o .md — lo unico que se edita
├── cifras/       valores y tablas que genera el paquete
├── figuras/      graficos que genera el paquete
├── plantilla/    preambulo, estilos, bibliografia
└── salida/       PDF y DOCX compilados
```

Dos rutas, según lo que exija el entregable:

| El entregable exige | Fuente | PDF | DOCX |
|---|---|---|---|
| Word editable por un tercero | Markdown | `pandoc --pdf-engine=xelatex` | `pandoc -o informe.docx` |
| Tipografía o plantilla formal | LaTeX | `latexmk -pdf -xelatex` | `pandoc` desde el `.tex`, con pérdidas |

Si piden ambos formatos y no hay plantilla obligatoria, elige Markdown: una sola fuente produce los dos sin que diverjan. Cuando la fuente es LaTeX, el DOCX degrada ecuaciones, flotantes y referencias cruzadas; se declara antes de entregarlo, no después.

**La figura vectorial no sirve en el DOCX.** `pandoc` incrusta el PDF tal cual y Word no sabe dibujarlo: el documento sale con un hueco donde iba la figura, y ni `pandoc` ni Word avisan. Tampoco vale omitir la extensión para que cada formato elija: `pandoc` no la resuelve y descarta la imagen entera con un aviso fácil de pasar por alto. La salida correcta es emitir los dos formatos desde la misma figura y elegir en el momento de convertir, con un filtro de dos líneas:

```lua
function Image (imagen)
  if FORMAT:match 'docx' or FORMAT:match 'odt' then
    imagen.src = imagen.src:gsub('%.pdf$', '.png')
    return imagen
  end
end
```

```
pandoc informe.tex --lua-filter=figura-raster.lua --resource-path=../figuras -o informe.docx
```

**Revisa siempre el DOCX generado**, no solo su código de salida. `pandoc` termina en 0 con la figura perdida. Comprobación rápida: el archivo es un ZIP, y `word/media/` debe contener el raster, no un PDF.

**Compila con `latexmk`, nunca con una pasada suelta.** Una sola pasada deja sin resolver las referencias cruzadas y el índice, y aun así produce un PDF: sale con `??` donde debería haber un número, o con un índice de la versión anterior. `latexmk` repite las pasadas hasta que converge.

---

## 2. Identidad del documento

Dos datos que no se suponen. Se resuelven **antes** de compilar:

- **Autor.** Se le pregunta al usuario. No se pone un nombre inferido del sistema, ni el del agente, ni se deja el campo en blanco.
- **Título.** Se propone uno derivado del problema y del método —descriptivo, sin subtítulo publicitario— y se pide aprobación. Si el usuario lo rechaza, el que él dé se usa literalmente.

La fecha se toma del sistema. Ambos datos se preguntan una sola vez y se registran en la bitácora; las recompilaciones posteriores los reutilizan sin volver a preguntar.

---

## 3. Preflight de dependencias

Antes de compilar, comprueba la cadena entera. Si falta una pieza, no falles ni improvises otro formato: informa qué falta, con qué comando se resuelve y pide confirmación.

**La comprobación está automatizada; no se hace a ojo.** El proceso vive en `SKILLS/scripts/verificar_dependencias.py` y se ejecuta antes de arrancar:

```
python SKILLS/scripts/verificar_dependencias.py reporte-pdf
python SKILLS/scripts/verificar_dependencias.py reporte-docx
```

Devuelve 0 si el grupo está completo —entonces se arranca— y 1 si falta algo, nombrando cada pieza ausente, para qué sirve y con qué comando se instala en este sistema. La bandera `--instalar` ejecuta esos comandos y **solo se usa después de que el usuario lo autorice**. Una dependencia nueva se declara añadiendo una entrada a ese archivo, no comprobándola a mano en otro sitio.

| Pieza | Para qué | Detección |
|---|---|---|
| Motor LaTeX: `xelatex`, `lualatex` o `pdflatex` | Producir el PDF | `xelatex --version` |
| `latexmk` | Repetir pasadas hasta converger | `latexmk --version` |
| `perl`, solo en Windows | `latexmk` es un script de Perl y MiKTeX no trae intérprete | `perl --version` |
| `pandoc` | Producir el DOCX y convertir Markdown | `pandoc --version` |
| Paquetes LaTeX del preámbulo | Compilar sin faltantes | Los delata el primer build |

Instalación por sistema. **Verifica el identificador antes de ejecutar** —`winget search miktex`—: un identificador supuesto instala otra cosa o falla sin más.

```
Windows   winget install --id MiKTeX.MiKTeX
          winget install --id StrawberryPerl.StrawberryPerl   (lo exige latexmk)
          winget install --id JohnMacFarlane.Pandoc
Debian    sudo apt install texlive-latex-recommended texlive-latex-extra \
                           texlive-lang-spanish latexmk pandoc
macOS     brew install --cask mactex-no-gui  &&  brew install pandoc
```

MiKTeX instala los paquetes que falten durante la compilación; conviene invocarlo con `--enable-installer` para que no se detenga a preguntar. En TeX Live conviene el perfil amplio, o instalar el paquete concreto que reclame el log.

**Si falta Perl y el usuario prefiere no instalarlo**, la salida se consigue igual con tres pasadas consecutivas de `xelatex` sobre la misma fuente. El resultado es idéntico; lo que se pierde es que alguien tiene que acordarse de repetirlas, y ahí es donde reaparece el PDF con las referencias sin resolver.

Reglas de instalación, sin excepción:

- **Nunca instalas en silencio.** Dices qué falta, qué comando lo resuelve y qué tamaño aproximado tiene la descarga. Instalas cuando el usuario acepta.
- **Verificas después de instalar**: compila un documento mínimo de tres líneas antes de dar la cadena por buena. Una instalación a medias produce el mismo error que ninguna, cinco minutos más tarde.
- **Registras la dependencia** con su versión en la bitácora y en la configuración del proyecto. Una dependencia instalada a mano y no declarada rompe la reproducibilidad en la siguiente máquina, que es justo lo que la instalación pretendía evitar.
- Las dependencias de Python van al extra correspondiente de la configuración del paquete, no a una instalación suelta desde una celda o una terminal.
- Si el usuario prefiere no instalar nada, se lo dices claro: sin cadena LaTeX no hay PDF. Nunca entregas un HTML o un texto plano en su lugar sin avisar.

---

## 4. Las cifras del reporte salen del código

Aquí vive el fallo que no lanza excepción y llega intacto hasta el entregable: **un número correcto, de una corrida vieja.**

- Ningún valor se escribe a mano en la prosa. El paquete genera un archivo de cifras y el documento lo lee: en LaTeX, con macros importadas del generador; en Markdown, por sustitución desde ese mismo archivo.
- Las figuras se regeneran desde el paquete en cada build. Nada de imágenes sueltas ni capturas de pantalla.
- Las tablas se generan; no se transcriben.
- El redondeo se decide una vez, en el generador. Dos decimales en el texto y tres en la tabla es el síntoma de que alguien copió a mano.
- **Prueba operativa:** borra las carpetas de salida y de cifras, y reconstruye. Si el documento no vuelve idéntico, hay algo escrito a mano.

Cada resultado numérico va acompañado del mecanismo que lo produce, y cada magnitud lleva su unidad tanto en la tabla como en el texto.

---

## 5. Estructura del documento

**Resumen e índice son obligatorios**, sea cual sea el esquema que imponga la especificación.

- **Resumen:** qué problema, qué método, qué resultado cuantitativo y qué se concluye. Sin citas ni remisiones a secciones. Una página como máximo.
- **Índice:** lo genera el compilador. Un índice escrito a mano se desfasa en la primera reorganización y nadie lo advierte.

Si la especificación impone un esquema, ese manda: su orden y sus títulos son entregable. Si no impone ninguno:

1. **Resumen** — qué se decidió y con qué evidencia.
2. **Problema y datos** — qué es dato y qué es decisión, con su fuente.
3. **Método** — el enfoque adoptado y la alternativa descartada.
4. **Resultados** — cifras con su dispersión, no solo el agregado.
5. **Sensibilidad** — dirección, magnitud y si cambia la recomendación.
6. **Limitaciones** — supuestos, discrepancias abiertas y qué invalidaría la conclusión.
7. **Reproducción** — los comandos exactos que regeneran cada cifra.

La sección 6 no es un trámite. Un reporte que solo enseña lo que salió bien no permite auditar nada.

---

## 6. Registro y estilo

El documento se lee como un artículo de investigación: sobrio, sin adorno y sin voz narradora.

**Voz impersonal.** No aparecen pronombres personales ni narrador: ni «yo», ni «nosotros», ni «el autor», ni apelaciones al lector. Se usa la forma impersonal con «se» y construcciones nominales. El sujeto de la oración es el objeto de estudio, nunca quien lo estudia.

| En vez de | Escribe |
|---|---|
| «Nosotros calculamos el costo…» | «El costo se calcula como…» |
| «Como puedes ver en la tabla 3…» | «La tabla 3 muestra…» |
| «Decidimos usar este método» | «Se adopta este método porque…» |
| «Creo que el resultado indica…» | «El resultado indica…» |

**Estructura del argumento.** El patrón se toma de cómo escriben Russo y Ferrari en SQLBI; el registro no, porque ahí se apela al lector en segunda persona y aquí no:

- **Definir antes de discutir.** Cada término técnico se define en una frase la primera vez que aparece.
- **El mecanismo antes que la recomendación.** Primero qué hace el sistema, después qué conviene hacer. Una recomendación sin mecanismo no se puede evaluar.
- **La lectura ingenua, explícita y refutada.** Es el patrón más característico: se enuncia lo que parece obvio, se muestra por qué produce un número plausible y equivocado, y recién entonces se presenta la formulación correcta. Sirve además para documentar los errores silenciosos del proyecto.
- **Condiciones de validez, siempre.** Cuándo deja de aplicar lo que acaba de afirmarse, y qué ocurre en la frontera.
- **Cifras en vez de calificativos.** «El tiempo baja de 3,2 s a 0,18 s» informa; «mejora notablemente» no.
- **Un ejemplo mínimo reproducible** por cada afirmación no trivial.

**Lo que no se escribe.** Los patrones de relleno delatan texto producido sin criterio y cuestan credibilidad antes que espacio:

- Aperturas de contexto general: «en el mundo actual», «en la era de los datos», «hoy en día».
- Muletillas de transición: «es importante destacar que», «cabe mencionar», «sin lugar a dudas», «como se mencionó anteriormente».
- Inflación de adjetivos: «robusto», «potente», «exhaustivo», «innovador», y «óptimo» usado como elogio en vez de como propiedad demostrada.
- Cierres que repiten lo ya dicho: «en resumen, se trata de una herramienta poderosa».
- La tríada por costumbre —tres adjetivos, tres ventajas, tres ejemplos— cuando solo uno importa.
- «No solo… sino también» como estructura por defecto.
- Secciones que terminan todas con una frase de síntesis: la simetría excesiva se nota.
- Viñetas donde corresponde un párrafo con argumento encadenado.

**Ritmo.** Frases declarativas de longitud desigual. La oración corta pesa porque las de alrededor no lo son. Un párrafo defiende una idea; cuando empieza a defender dos, se parte.

**Precisión antes que suavidad.** Un resultado adverso se escribe. Una cifra que no reproduce el control se documenta como discrepancia. Un reporte que solo afirma no permite verificar nada.

---

## 7. Paginación y separación

Lo que el compilador decide por su cuenta hay que acotarlo, o el documento acaba mezclando en una misma página cosas que pertenecen a secciones distintas.

**Ningún flotante cruza una sección.** Es el desorden más frecuente y el más dañino: una tabla declarada en «Resultados» aparece dos páginas más tarde, bajo el título de «Limitaciones», y queda asociada al texto equivocado. La barrera se pone una vez y rige en todo el documento:

```latex
\usepackage[section]{placeins}   % ningun flotante cruza un \section
\usepackage{float}               % habilita [H]: aqui, y no donde el motor prefiera
```

La tabla que debe leerse junto al párrafo que la interpreta se declara `[H]`. La que solo ilustra puede quedar `[!ht]`, que prioriza la posición escrita.

**Ningún encabezado se queda solo al pie de página.** Un título con una línea debajo y el resto en la hoja siguiente parte la idea en dos.

```latex
\usepackage{needspace}
\needspace{4\baselineskip}   % antes de un encabezado en riesgo
```

**Ni líneas viudas ni huérfanas.**

```latex
\widowpenalty=10000
\clubpenalty=10000
\displaywidowpenalty=10000
\raggedbottom
```

`\raggedbottom` permite que una página termine antes de tiempo en lugar de estirar los espacios verticales para cuadrar el margen inferior. Ese estiramiento produce separaciones desiguales entre párrafos, y una separación mayor se lee como un cambio de tema donde no lo hay.

**Las tablas largas repiten su encabezado.** Una tabla partida entre páginas que continúa sin encabezado obliga a volver atrás para saber qué significa cada columna. Con `longtable`, la fila de encabezado se declara con `\endhead`.

**Una página nueva por cada sección de primer nivel es una política, no una regla.** En un documento corto multiplica las páginas en blanco; en un informe largo con secciones independientes ayuda a leer. Se decide una vez, se declara en la plantilla y se aplica a todas por igual: nunca a unas sí y a otras no.

**La misma disciplina rige el contenido.** Cada sección responde a una pregunta. El método no se argumenta dentro de los resultados y las limitaciones no se deslizan como frases sueltas en la discusión. Un párrafo que pertenece a dos secciones pertenece a una, y en la otra se cita.

---

## 8. Build reproducible

- Un solo comando reconstruye el reporte completo desde cero.
- Los intermedios —`.aux`, `.log`, `.toc`, `.out`— se ignoran en el control de versiones. El PDF final sí se versiona: es el entregable.
- Codificación UTF-8 declarada en el preámbulo e idioma configurado. Sin eso, los acentos y la partición de palabras salen mal y nadie lo advierte hasta imprimir.
- El build corre en la máquina local, sin servicios de compilación en línea.
- Si compilar tarda, las figuras generadas se conservan y se documenta cómo regenerarlas.

---

## 9. Errores frecuentes

| Error | Síntoma | Corrección |
|---|---|---|
| Una sola pasada de compilación | `??` en las referencias, índice desfasado | `latexmk`, que repite hasta converger |
| Flotante que cruza de sección | La tabla aparece bajo un título que no le corresponde | `\usepackage[section]{placeins}` |
| Encabezado al pie de página | El título queda separado de su primera línea | `\needspace` antes del encabezado |
| Tabla partida sin repetir encabezado | La continuación no dice qué es cada columna | `longtable` con `\endhead` |
| Autor o título puestos por cuenta propia | El entregable sale firmado por quien nadie aprobó | Preguntar ambos antes de compilar |
| Índice escrito a mano | Los números de página no corresponden | Generarlo con el compilador |
| Voz narradora o apelación al lector | «Como puedes ver…» dentro de un artículo | Impersonal con «se» |
| Cifra transcrita a mano | El texto y la tabla discrepan tras recalcular | Generar las cifras desde el paquete |
| Figura vieja en la carpeta | El gráfico contradice la tabla de al lado | Regenerar las figuras en cada build |
| DOCX salido de LaTeX sin revisar | Ecuaciones y flotantes perdidos | Revisarlo, o usar Markdown como fuente |
| Figura vectorial incrustada en el DOCX | Hueco en lugar del gráfico; nadie avisa | Emitir también un raster y elegirlo con un filtro |
| Rótulos del DOCX en otro idioma | El resumen aparece como «Abstract» | Corregirlos en el DOCX, o partir de una plantilla de referencia |
| Instalar sin verificar | El log reclama todavía otro paquete | Compilar un documento mínimo tras instalar |
| Dependencia no declarada | Compila aquí y falla en la otra máquina | Registrarla en la configuración y en la bitácora |
| Editar el PDF a mano | El cambio desaparece en el siguiente build | Se cambia la fuente, nunca la salida |

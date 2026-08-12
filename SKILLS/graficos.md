<!--
Presentacion de datos en el entregable: cuando figura, cuando tabla, cuando
ambas, y como se compone cada una. Complementa reportes.md. Lectura bajo
demanda. Objetivo: < 200 lineas de cuerpo.
-->

# Figuras y tablas

Se activa al presentar datos en un documento o en un notebook. La decisión previa no es qué gráfico hacer, sino **si hace falta un gráfico**.

---

## 1. Esquema de presentación

| Lo que el lector necesita | Presentación |
|---|---|
| Uno o dos valores | Solo prosa. Ni tabla ni figura |
| Valores exactos que se citan, comparan o reproducen | **Solo tabla** |
| La forma del comportamiento: tendencia, dispersión, no linealidad, umbral | **Solo figura**, con los valores clave citados en el texto |
| Ambas cosas a la vez | **Figura y tabla**, la tabla justo después o en apéndice |
| Más de siete clases con significado | **Tabla.** Nunca más colores |

Dos reglas que resuelven casi todos los casos dudosos:

- **Si el texto cita un número que sale de la figura, la tabla es obligatoria.** En papel no hay manera de leer un valor exacto de un gráfico, y un lector que quiera reproducirlo se queda sin la cifra.
- **Si la conclusión depende de una forma que ningún número transmite** —una curva que se dispara cerca de un umbral, dos distribuciones que se cruzan—, la figura es obligatoria. Una tabla de veinte filas no comunica una forma.

Cuando van las dos, no se repiten al azar: la figura muestra la forma y la tabla da los valores. Ninguna de las dos se basta, y por eso no sobra ninguna.

---

## 2. Cómo se genera la figura

La figura la produce el paquete, igual que las cifras. Nunca se pega una imagen suelta ni una captura de pantalla.

- **Salida vectorial**, PDF o PGF. Un PNG a 150 ppp se ve borroso impreso y no se puede ampliar.
- **Si el entregable también va en Word, el mismo generador emite un raster a 300 ppp.** Word no dibuja un PDF incrustado y deja un hueco sin avisar. Los dos formatos salen de la misma figura en la misma llamada, así que no pueden discrepar; el momento de elegir es la conversión, no la generación.
- **PGF cuando la tipografía importa**: el texto de la figura lo compone LaTeX, así que la fuente y el tamaño coinciden exactamente con los del documento. Una figura cuyo texto está en otra fuente se nota de inmediato.
- **El tamaño se fija en el generador**, no escalando en el documento. Escalar con `width=0.8\textwidth` encoge también las etiquetas y deja la figura con texto más pequeño que el cuerpo.
- **Cada figura se regenera en cada build.** Una figura vieja en la carpeta contradice la tabla de al lado sin producir ningún error.

**Comprobación previa**, antes de generar:

```
python SKILLS/scripts/verificar_dependencias.py graficos
```

Si falta algo se aplica el preflight de `SKILLS/reportes.md`: informar qué falta, proponer el comando, esperar confirmación y declarar la dependencia en la configuración del paquete. Nunca se entrega el documento sin la figura ni se cambia por una tabla improvisada sin avisar.

---

## 3. Diseño sobrio

Lo que distingue una figura académica de una de presentación comercial es cuánta tinta no lleva.

- **Sin fondos, sin sombras, sin degradados, sin 3D.** Una barra en tres dimensiones hace ilegible su propia altura.
- **Rejilla y ejes en línea fina**, un tono por debajo del texto, y solo en el eje que se lee. Nunca discontinuos: el trazo discontinuo significa proyección o umbral, no rejilla.
- **Sin marco alrededor del área de trazado.** Bastan los dos ejes que llevan escala.
- **Ejes rotulados con su magnitud y su unidad.** Un eje sin unidad convierte la figura en decoración.
- **El eje de magnitud arranca en cero** cuando se comparan longitudes de barra. Truncarlo exagera diferencias; si hay que truncarlo, se declara en el pie.
- **Un solo eje vertical.** Dos escalas en un mismo gráfico fabrican una correlación que no está en los datos: la alineación entre ambas es arbitraria. Si hay dos magnitudes, son dos figuras, o se indexan ambas a una base común.
- **Etiquetas directas en vez de leyenda** cuando hay tres series o menos: el nombre junto a la línea evita el viaje de ida y vuelta a la leyenda.
- **No un número sobre cada punto.** Se rotula el extremo, el máximo o la serie que importa; el resto lo da la tabla.
- **Pie de figura autocontenido**: qué se muestra, en qué unidades y de dónde salen los datos. La figura debe entenderse sin buscar el párrafo que la cita.

---

## 4. Color

En un documento académico el color es opcional y la escala de grises es obligatoria: el documento se fotocopia, se imprime en blanco y negro y se lee en pantallas mal calibradas.

- **La figura tiene que seguir leyéndose en gris.** Cada serie se distingue además por trazo, marcador o textura, nunca por color solo.
- **Una serie, un color.** Colorear cada barra de un color distinto cuando la categoría no tiene orden gasta el único canal libre en información que la longitud ya da.
- **Magnitud: un solo tono, de claro a oscuro.** Nunca arcoíris: la secuencia de tonos no tiene orden perceptual y el lector inventa uno.
- **Polaridad: dos tonos opuestos con gris neutro en el centro.** Dos tonos fríos no se leen como opuestos.
- **Énfasis antes que paleta.** Si la conclusión es «esta serie se comporta distinto», esa va en color y el resto en gris. Es la forma más desaprovechada y casi siempre la correcta.
- **El color nunca es el único portador de significado.** Si al imprimir en gris la figura deja de entenderse, está mal construida.

---

## 5. Tablas

- **Sin líneas verticales y con tres horizontales**: encabezado arriba, bajo el encabezado y al cierre. Las verticales agregan tinta y no separan nada que el espaciado no separe.
- **Los números se alinean por la coma decimal** y llevan la misma cantidad de decimales en toda la columna. Decimales desiguales sugieren precisiones distintas.
- **La unidad va en el encabezado de la columna**, no repetida en cada celda.
- **El encabezado dice la magnitud y su unidad**, no una abreviatura que obligue a buscar la definición.
- **Una tabla que se parte entre páginas repite su encabezado.** Sin eso, la continuación no dice qué es cada columna.
- **Las tablas largas van al apéndice**, con las filas que sostienen el argumento resumidas en el cuerpo.
- **La celda vacía se distingue del cero.** Un guion corto para «no aplica», el cero solo cuando el valor medido es cero.

---

## 6. Errores frecuentes

| Error | Síntoma | Corrección |
|---|---|---|
| Figura de mapa de bits | Borrosa al imprimir o al ampliar | Salida vectorial |
| Texto de la figura en otra fuente | La figura se ve pegada, no compuesta | Backend PGF o misma familia y tamaño |
| Figura escalada en el documento | Etiquetas más pequeñas que el cuerpo | Fijar el tamaño en el generador |
| Dos ejes verticales | Sugiere una correlación inventada | Dos figuras, o indexar a base común |
| Eje truncado sin declararlo | Las diferencias parecen mayores | Empezar en cero, o declararlo en el pie |
| Color como único distintivo | Ilegible fotocopiada | Trazo, marcador o textura además |
| Un valor sobre cada punto | Ilegible, y nadie lo lee | Rotular lo que importa; el resto, en la tabla |
| Figura sin su tabla cuando el texto cita valores | El lector no puede reproducir la cifra | Añadir la tabla |
| Tabla con líneas verticales y dobles | Ruido visual | Tres líneas horizontales |

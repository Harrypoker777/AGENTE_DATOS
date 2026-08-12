<!--
Metodo de ingenieria de datos: reejecucion, cargas, tiempo, esquema y pruebas
sobre los datos. Complementa 01-perfil-ingenieria.md, que cubre contratos de
esquema, unidades y linaje. Lectura bajo demanda. Objetivo: < 200 lineas.
-->

# Calidad de datos y cargas

Se activa al construir o revisar cualquier capa que lea, transforme o escriba datos. Los defectos de esta capa no lanzan excepción: producen un conteo, un total o una fecha que parecen correctos, y viajan intactos hasta el reporte.

---

## 1. Las pruebas van también sobre los datos

Una prueba unitaria comprueba que la función hace lo que dice con la entrada que le pasas. No comprueba que el archivo de hoy trae lo que traía ayer.

Cada conjunto de entrada lleva su propia batería, que corre en cada carga:

| Qué se comprueba | Ejemplo de aserción |
|---|---|
| Volumen | El número de filas está dentro del rango histórico esperado |
| Unicidad | La clave natural no se repite |
| Nulos | Las columnas obligatorias no traen ausencias |
| Rango y dominio | Los valores caen dentro del conjunto admitido |
| Totales que deben cuadrar | La suma por categoría reproduce el total declarado |
| Cardinalidad de una relación | Cada fila de la izquierda casa con **una** de la derecha |

La aserción de volumen es la que más avisa: una carga que ayer traía cien mil filas y hoy trae doscientas no falla sola, y el promedio que salga de ahí será plausible.

**Cuando una comprobación falla, el proceso se detiene.** Continuar con los datos malos y avisar después significa que alguien ya publicó la cifra.

---

## 2. Reejecutar no puede cambiar el resultado

La propiedad se llama idempotencia y es la más barata de romper: correr dos veces la misma carga y obtener el doble de filas.

- **Se reemplaza la partición, no se anexa.** Anexar convierte cada reejecución en duplicados que ninguna excepción delata; el conteo sube, la media se mantiene y nadie lo nota.
- **La escritura es atómica.** Se escribe a un destino temporal y se renombra al final. Un proceso interrumpido a media escritura deja un archivo parcial que la siguiente etapa lee como si estuviera completo.
- **La prueba operativa:** corre la carga dos veces seguidas y compara los conteos y las sumas. Si difieren, no es idempotente.

---

## 3. Cargas incrementales, reproceso y datos tardíos

- **Declara la marca de corte** que separa lo ya cargado de lo nuevo, y de qué columna sale. Un incremental sin corte explícito reprocesa de más o se salta filas, según el orden de llegada.
- **El reproceso usa la lógica de su época o la declara.** Aplicar la regla de hoy a los datos de hace un año reescribe la historia: las cifras del reporte antiguo dejan de reproducirse y no queda rastro del cambio.
- **Los datos tardíos son la regla, no la excepción.** Si un registro puede llegar después de que su período se haya cerrado, decide y documenta: se reabre el período, se asigna a la fecha de llegada, o se descarta con un conteo visible. Elegir en silencio produce un agregado bajo y creíble.
- **Reprocesar un período borra su versión anterior por completo** antes de escribir la nueva. Un reproceso parcial deja mezcladas dos generaciones de la misma cifra.

---

## 4. El tiempo

Es el segundo origen de errores plausibles, después de las unidades.

- **Todo instante se almacena en UTC y con zona explícita.** Una marca sin zona es ambigua y las bibliotecas la interpretan de forma distinta según el sistema donde corran.
- **Distingue el instante del día natural.** Un evento ocurre en un instante; un informe diario agrupa por el día de una zona concreta. Agrupar instantes UTC como si fueran días locales desplaza registros de un día a otro en las horas extremas.
- **El cambio de horario estacional duplica una hora y elimina otra**, una vez al año cada uno. Un agregado por hora tendrá ese día un valor doble y otro vacío, ambos plausibles.
- **La fecha del sistema no se escribe como dato del registro.** Lo que se guarda es la fecha del hecho; la de proceso, si hace falta, va en una columna aparte y con otro nombre.

---

## 5. Uniones que multiplican filas

Una unión con una tabla cuya clave se repite multiplica las filas de la izquierda. La suma sube, el conteo sube, no hay error.

- **Antes de unir, verifica la cardinalidad** de la clave en la tabla derecha. Si no es única, la unión no es la operación que querías: primero agrega, después une.
- **Después de unir, compara el conteo con el de la izquierda.** Si creció, se duplicaron filas.
- **Un filtro por comparación descarta los nulos en silencio.** Una condición de mayor que excluye las filas ausentes sin decirlo. Si los nulos deben contar, se tratan aparte y de forma explícita.

---

## 6. Esquema y formato

- **El contrato de entrada se versiona.** Cuando cambia, cambia con número de versión y con la fecha desde la que rige, no editando el contrato anterior.
- **Una columna nueva llega con ausencias en los datos históricos.** Decide qué significa esa ausencia antes de agregarla; un promedio que ignora los nulos sobre una columna a medio poblar mide otra cosa.
- **Los tipos se declaran al leer, no se infieren.** La inferencia cambia con el contenido del archivo: el mismo cargador devuelve texto un mes y número al siguiente.
- **Los identificadores se leen como texto.** Un código con ceros a la izquierda leído como número los pierde y deja de casar con su tabla de referencia.
- **Elige un formato con tipos.** Un formato de texto plano obliga a reinferir en cada lectura, que es donde reaparece el problema anterior.

---

## 7. Datos sensibles

- Ningún dato personal ni credencial entra en `data/raw/` sin necesidad declarada.
- Lo que no se use para el análisis no se copia: la forma más segura de proteger un campo es no tenerlo.
- Los ejemplos de la documentación, los mensajes de error y las salidas de los cuadernos no exponen registros reales.

---

## 8. Errores frecuentes

| Error | Síntoma | Corrección |
|---|---|---|
| Anexar en vez de reemplazar | La reejecución duplica filas; la media no cambia | Reemplazar la partición |
| Escritura no atómica | Archivo parcial leído como completo | Escribir a temporal y renombrar |
| Unión con clave repetida | El total sube sin error | Verificar cardinalidad; agregar antes de unir |
| Filtro que descarta nulos | Faltan filas que nadie echa de menos | Tratar la ausencia de forma explícita |
| Marcas de tiempo sin zona | Registros desplazados de día en las horas extremas | UTC con zona explícita |
| Agregar por hora sobre el cambio estacional | Una hora doble y otra vacía | Agrupar en la zona declarada del informe |
| Tipos inferidos | El mismo cargador devuelve texto o número según el mes | Declarar el esquema al leer |
| Identificador leído como número | Pierde los ceros a la izquierda y deja de casar | Leerlo como texto |
| Reproceso con la lógica actual | Las cifras del reporte antiguo dejan de reproducirse | Declarar la versión de la lógica aplicada |
| Sin aserción de volumen | Una carga incompleta pasa inadvertida | Comprobar el rango de filas en cada carga |

<!--
Estilo obligatorio del codigo del entregable. Complementa 01-perfil-ingenieria.md
(tipado, docstrings, errores) sin repetirlo. Lectura obligatoria antes de escribir
un modulo o un notebook. Objetivo de tamano: < 200 lineas de cuerpo.
-->

# Estilo de código

El stack es **Python**, y el entregable es un sistema de análisis de datos que corre **en una sola máquina local**. Todo lo de aquí se aplica encima de los criterios de `AGENTE/01-perfil-ingenieria.md`.

---

## 1. Orientación a objetos por defecto

El código de dominio se organiza en clases. Una clase por responsabilidad, con el contrato explícito en su superficie pública.

- **El constructor recibe sus dependencias ya construidas.** No las fabrica, no las lee de disco, no consulta configuración global. Lo que la clase necesita entra por parámetro; eso es lo que permite probarla y correr escenarios con ella.
- **Los objetos de parámetros y de datos son inmutables.** `@dataclass(frozen=True)`. Un escenario alternativo se deriva con `dataclasses.replace(...)`, nunca mutando el original.
- **Los métodos de cálculo no mutan `self`.** Reciben, calculan y devuelven. Si un método necesita estado mutable, es local al método y muere con él. Sin caché global; si hace falta caché, es explícita y está ligada a la entrada.
- **Composición antes que herencia.** Se hereda solo cuando existen dos implementaciones realmente intercambiables, y entonces la base declara el contrato con `abc.ABC` y `@abstractmethod`. Heredar para reutilizar tres líneas crea un acoplamiento que nadie deshace después.
- **Nada de clases que lo hacen todo.** Si una clase carga datos, define el modelo y dibuja, son tres clases en tres módulos distintos.
- **La clase es la unidad de prueba.** Si no puedes instanciarla en un test pasándole dependencias de mentira, está mal acoplada: el defecto es de diseño, no del test.

**Cuándo *no* usar una clase.** Una transformación sin estado, sin variantes y sin dependencias es una función de módulo. Una clase con un solo método y sin atributos es una función disfrazada, y disfrazarla no la mejora.

```python
@dataclass(frozen=True)
class ParametrosDemanda:
    """Parametros del caso, en las unidades declaradas por cada campo."""
    volumen_mensual_ton: float
    costo_unitario_usd_por_ton: float


class CalculadoraDeCosto:
    """Calcula el costo del periodo a partir de parametros inyectados."""

    def __init__(self, parametros: ParametrosDemanda) -> None:
        self._parametros = parametros

    def costo_total_usd(self, factor_ajuste: float) -> float:
        """Costo del periodo en USD. `factor_ajuste` es adimensional."""
        p = self._parametros
        return p.volumen_mensual_ton * p.costo_unitario_usd_por_ton * factor_ajuste
```

---

## 2. Nombres que describen

El identificador dice **qué contiene** y, cuando haya riesgo de confusión, **en qué unidad**. Un nombre que necesita un comentario para entenderse es un nombre mal puesto.

| En vez de | Escribe |
|---|---|
| `df`, `df2`, `data` | `demanda_mensual`, `costos_por_origen` |
| `c`, `x1`, `val` | `costo_unitario_usd`, `volumen_asignado_ton` |
| `calc()`, `proc()` | `calcular_costo_total()`, `validar_esquema()` |
| `tmp`, `aux`, `res` | el nombre de lo que realmente contiene |
| `flag`, `check` | `es_factible`, `tiene_datos_faltantes` |

Convenciones:

- Clases en `CamelCase` y sustantivo; métodos y funciones en `snake_case` y verbo; constantes en `MAYUSCULAS_CON_GUION_BAJO`.
- Booleanos con prefijo `es_`, `tiene_`, `hay_`, `debe_`. Nunca en negativo: `es_valido`, no `no_es_invalido`.
- Sin acentos ni `ñ` en identificadores; sí en docstrings y en mensajes de error.
- Nombres cortos (`i`, `j`) solo dentro de un bucle de tres líneas donde el significado es evidente.
- Las abreviaturas del dominio se admiten únicamente si el material fuente las define, y el docstring las expande la primera vez que aparecen.
- El plural indica colección: `costo_unitario` es un número, `costos_unitarios` es la colección.

### Tablas, columnas y archivos de datos

- **Tabla en plural, columna en singular.** `creditos` es una colección; `monto_usd` es un valor por fila.
- **La clave lleva el nombre de su tabla en singular más `_id`**, y se llama igual en todas las tablas donde aparece: `credito_id` en `creditos` y en `pagos`. Una unión se vuelve evidente, y una unión mal hecha se ve a simple vista.
- **Distingue el día del instante en el propio nombre.** `fecha_` para día natural, `momento_` para instante con zona. Es lo que evita comparar un instante contra una fecha, que desplaza registros sin dar error.
- **La unidad va de sufijo** cuando la magnitud la tiene: `_usd`, `_dias`, `_ms`, `_pct`.
- **Un nombre no cambia de significado entre capas.** Si `monto_usd` es lo desembolsado en la capa cruda, no puede ser lo pagado en la procesada. Renombrar es más barato que rastrear después de dónde salió el número.
- **Archivos de datos con la fecha en formato ISO al final** cuando hay particiones: así el orden alfabético coincide con el cronológico.
- Nada de abreviaturas salvo las que el material fuente defina, y ninguna palabra reservada del motor de consulta como nombre de columna.

---

## 3. Python idiomático

Lo que hoy se considera correcto en el lenguaje, y por qué importa aquí.

- **Anotaciones con tipos nativos.** `from __future__ import annotations`, y `list[str]`, `dict[str, float]`, `float | None`. Las formas antiguas de `typing` sobran desde hace varias versiones.
- **`pathlib.Path` para toda ruta.** Nunca concatenar cadenas ni componer rutas a mano: es la causa de que el mismo código falle al cambiar de sistema.
- **Gestores de contexto** para todo recurso que se abre. Un archivo cerrado por el recolector de basura funciona hasta que deja de hacerlo.
- **Cadenas con f-strings.** Las otras formas de interpolación conviven mal con el formateo de números.
- **`@dataclass(frozen=True)` para contenedores de datos** y `enum.Enum` para conjuntos cerrados de valores. Una cadena suelta como estado admite errores de escritura que nadie detecta.
- **Ningún argumento por defecto mutable.** El valor se comparte entre llamadas y acumula estado de la anterior; es un fallo silencioso clásico.
- **Comprensión para transformar, bucle para efectos.** Una comprensión de tres niveles se escribe como bucle: la brevedad no compensa la relectura.
- **`enumerate` y `zip`**, nunca indexar por el rango de la longitud.
- **Excepciones específicas.** Capturar `Exception` solo en la frontera del programa, y volviendo a lanzar o registrando el error completo.
- **`logging` en el paquete, `print` solo en scripts de línea de comandos.** Un paquete que imprime no se puede usar desde otro sitio.
- **Sin estado global mutable.** La configuración se pasa por parámetro; importarla y mutarla acopla módulos que deberían ser independientes.
- **El punto de entrada es una función `main()` que devuelve el código de salida**, invocada bajo `if __name__ == "__main__":`.

### Herramientas

- **Formato y análisis estático con `ruff`** —`ruff format` y `ruff check`—, configurado en `pyproject.toml`. Reemplaza a la combinación de formateador, ordenador de importaciones y linter que se usaba por separado.
- **Verificación de tipos** con un comprobador estático sobre las funciones públicas.
- **`pytest`** para las pruebas, con comparación de flotantes por tolerancia explícita.
- **Un entorno virtual por proyecto**, y todas las dependencias declaradas en `pyproject.toml`. Nada de listas de requisitos repartidas en varios archivos.
- **Antes de dar por disponible una herramienta, compruébala** con el preflight de `SKILLS/reportes.md`. Suponer que está instalada es lo que rompe la primera ejecución en otra máquina.

---

## 4. Notebooks

`notebooks/` existe en todo proyecto y es donde vive el análisis. Nunca la lógica.

**Qué puede y qué no puede haber dentro**

- El notebook **importa del paquete instalado** y llama a sus clases. No define funciones de negocio ni clases del dominio.
- Si una celda resulta útil dos veces, migra a `src/` y el notebook la importa. La migración se hace en el momento, no «después».
- Las cifras que muestra salen de llamar al paquete, jamás de rehacer la fórmula en la celda. Dos implementaciones de un mismo cálculo divergen en la primera corrección y el notebook publica la versión vieja.
- Nada de `pip install` dentro de una celda: las dependencias se declaran en la configuración del paquete y se instalan una vez.
- Sin rutas absolutas, sin credenciales, sin salidas de miles de filas.

**Estructura fija**

1. Celda markdown de título: qué pregunta responde el notebook y qué decide quien lo lea.
2. **Una sola** celda de imports, al principio, con las dependencias agrupadas: biblioteca estándar, terceros, el paquete del proyecto.
3. Carga de datos mediante el cargador del paquete, con una línea que declare de dónde salen.
4. Una sección por pregunta, cada una encabezada por markdown.
5. Conclusión en prosa: qué se encontró y qué mecanismo lo explica. Un número sin mecanismo no es un hallazgo.

**Legible por humanos**

- Cada celda de código va precedida de markdown que dice qué pregunta responde y cómo se lee el resultado.
- Una celda hace una cosa. Una celda de cuarenta líneas se parte.
- Se entrega ejecutado en orden, de arriba abajo: `Restart & Run All` debe reproducirlo tal cual. Contadores de ejecución desordenados significan que el notebook no es reproducible, y entonces no es entregable.
- Los gráficos llevan título, ejes rotulados con su unidad y una frase que diga qué hay que mirar.

---

## 5. Consecuencias del alcance local

El sistema corre en una PC. Eso no es una limitación temporal: es la condición de diseño.

- Todo se reproduce con el entorno instalado localmente y sin red. Lo que haya que descargar se descarga una vez a `data/raw/` y desde ahí es inmutable.
- Los datos caben en memoria; si no caben, el procesamiento por lotes se diseña explícitamente y se declara, no se improvisa cuando falla.
- Sin servicios gestionados, colas remotas ni orquestadores externos para reproducir el resultado base.
- Se prefiere una dependencia madura y liviana a una que arrastre medio ecosistema. Cada dependencia nueva se pregunta antes de añadirse.
- El tiempo de una corrida completa se declara en la documentación. Si una etapa tarda más de unos minutos, se guarda su salida intermedia en `data/processed/` y se documenta cómo regenerarla.

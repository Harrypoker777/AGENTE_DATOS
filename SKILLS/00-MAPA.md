<!--
Indice de las capacidades invocables. Cada fila apunta a un protocolo de esta
carpeta. El validador exige que ninguna skill quede fuera del mapa y que ningun
protocolo del mapa apunte a un archivo inexistente.
-->

# Mapa de skills

Capacidades concretas que el agente invoca según el momento del trabajo. El protocolo completo de cada una vive en esta carpeta; `.claude/skills/` solo añade el comando en Claude Code. En las demás herramientas se piden en palabras.

`AGENTE/` es distinto: ahí está **cómo trabaja** el agente siempre —orquestación, criterios de ingeniería, bitácora, arquitectura—, no capacidades que se activen a demanda.

## Enfocar

| Skill | Cuándo se invoca | Qué produce | Comando |
|---|---|---|---|
| [metodologias.md](metodologias.md) | Hay que decidir cómo abordar un análisis y ni el encargo ni el plan prescriben método | El guion adoptado —ciencia de datos, análisis descriptivo u optimización— declarado en una línea | `/metodologias` |

Es la única skill que cede sistemáticamente: el encargo del usuario y el archivo de la etapa mandan sobre ella.

## Planificar

| Skill | Cuándo se invoca | Qué produce | Comando |
|---|---|---|---|
| [especificaciones.md](especificaciones.md) | Hay material en `CONTEXTO/` y no hay plan, o el usuario pide especificaciones | `PLAN-DESARROLLO/` completo: índice, un archivo por etapa y apéndice de cifras verificadas | `/especificaciones` |

## Construir

| Skill | Cuándo se invoca | Qué produce | Comando |
|---|---|---|---|
| [estilo-codigo.md](estilo-codigo.md) | Antes de escribir o revisar cualquier módulo, prueba o notebook | Criterio aplicado: orientación a objetos, nombres descriptivos, notebooks reproducibles | `/estilo-codigo` |

## Entregar

| Skill | Cuándo se invoca | Qué produce | Comando |
|---|---|---|---|
| [reportes.md](reportes.md) | Piden un informe, un PDF o un documento de Word con los resultados | El entregable compilado con cadena LaTeX, más la cadena instalada si faltaba | `/reportes` |
| [matematica.md](matematica.md) | El documento lleva fórmulas, derivaciones o demostraciones | Notación correcta, derivaciones justificadas paso a paso y demostraciones que no se confunden con verificaciones numéricas | `/matematica` |
| [graficos.md](graficos.md) | Hay que presentar datos, en el reporte o en un notebook | La decisión figura / tabla / ambas, y la composición sobria de cada una | `/graficos` |

## Verificar

| Skill | Cuándo se invoca | Qué produce | Comando |
|---|---|---|---|
| [calidad-datos.md](calidad-datos.md) | Se construye o revisa un cargador, una transformación o una escritura de datos | Pruebas sobre los datos, cargas idempotentes, tiempo en UTC y uniones que no multiplican filas | `/calidad-datos` |
| [evaluacion-modelos.md](evaluacion-modelos.md) | Se ajusta, compara o reporta un modelo evaluado contra datos retenidos | Evaluación sin fuga de información, con línea base y métrica acorde a la decisión | `/evaluacion-modelos` |

---

## Por dominio

Capacidades que permanecen **dormidas** salvo que el contexto sea el suyo.

| Skill | Cuándo se invoca | Qué produce | Comando |
|---|---|---|---|
| [trading-algoritmico.md](trading-algoritmico.md) | El material trata de mercados financieros: precios, señales, backtests o carteras | Extracción validada de APIs gratuitas con sobre JSON, y tres carteras candidatas por método distinto | `/trading-algoritmico` |

## Herramienta compartida

`scripts/verificar_dependencias.py` — preflight de dependencias externas. Toda capacidad que necesite algo instalado lo declara ahí y lo comprueba **antes de arrancar**, en vez de descubrir a mitad del trabajo que falta un binario, con archivos ya escritos.

```
python SKILLS/scripts/verificar_dependencias.py --listar
python SKILLS/scripts/verificar_dependencias.py <grupo>
python SKILLS/scripts/verificar_dependencias.py <grupo> --instalar
```

Sale 0 si el grupo está completo —entonces se arranca— y 1 si falta algo, nombrando cada pieza, para qué sirve y con qué comando se instala en este sistema. `--instalar` ejecuta esos comandos y verifica después que la pieza ya se detecta; se usa solo con autorización del usuario.

Una dependencia nueva es una entrada nueva en ese archivo. No se comprueba a mano en ningún otro sitio: repartir la comprobación es lo que hace que una de ellas quede sin comprobar.

## Cómo se añade una skill

Cuatro archivos, para una skill que se llamara «resumir»:

```
SKILLS/resumir.md                  el protocolo: el contenido real, aquí y solo aquí
.claude/skills/resumir/SKILL.md    el puntero que la vuelve invocable con /resumir
SKILLS/00-MAPA.md                  la fila en el grupo que corresponda
Guia-uso-agente/                   la mención para quien reciba el perfil después
```

1. **El protocolo.** Contenido completo, sin meta-comentario y sin jerga de ningún proyecto concreto. Presupuesto: 200 líneas de cuerpo.
2. **El puntero.** Frontmatter con `name` idéntico al nombre de su carpeta, una `description` que diga cuándo invocarla, y una cita al protocolo. Presupuesto: 40 líneas. Un puntero que repite las reglas en vez de apuntar a ellas se desincroniza.
3. **La fila en este mapa.** Un protocolo que no aparezca aquí ni en `AGENTS.md` queda huérfano: nadie lo abre.
4. **La mención en la guía de uso**, para quien reciba el perfil después.

Si la skill nueva necesita algo instalado, su grupo de dependencias va en `scripts/verificar_dependencias.py` y la skill lo invoca antes de arrancar.

Los tres primeros los verifica `python AGENTE/validar_configuracion.py`; el cuarto también.

Registra el presupuesto de la skill nueva en `AGENTE/validar_configuracion.py` y añade su mutación en `AGENTE/test_validador.py`.

## Qué no es una skill

- Una regla que rige **siempre**: eso va en `AGENTS.md` o en el protocolo de `AGENTE/` que corresponda.
- Un procedimiento atado a un proyecto concreto: eso va en `PLAN-DESARROLLO/` y sus reglas críticas en la bitácora.
- Un recordatorio de una sola línea: no necesita archivo propio.

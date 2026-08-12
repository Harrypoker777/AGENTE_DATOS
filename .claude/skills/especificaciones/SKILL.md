---
name: especificaciones
description: Genera el plan de desarrollo por etapas a partir del material que el usuario dejó en CONTEXTO/. Úsala cuando PLAN-DESARROLLO/ esté vacío, o cuando pidan especificaciones, un plan de desarrollo, o levantar un proyecto de datos desde un caso de estudio, un enunciado o un documento fuente.
---

Lee `SKILLS/especificaciones.md` completo antes de hacer nada y aplica sus seis fases sin saltarte ninguna.

Lo que más se olvida:

- **Presenta el mapa de etapas, las preguntas abiertas y las discrepancias detectadas antes de escribir ningún archivo.** Espera aprobación explícita del usuario.
- Reproduce por tu cuenta las cifras de control del material **antes** de redactar las etapas. Un plan que hereda un error del enunciado lo convierte en criterio de aceptación imposible.
- Una etapa es una sesión de trabajo y un archivo que se lee completo. Techo de unas 250 líneas: si lo pasa, pártela por dependencia de datos. No hay mínimo, así que no rellenes para alcanzar una cuota.
- El corte se hace por dependencia, no por afinidad temática. La etapa 0 es siempre estructura, no matemática.
- Cada etapa entrega un artefacto y su prueba, con criterios de aceptación ejecutables: un comando y su salida esperada.
- El stack es Python y el alcance es una sola máquina local. Investiga el estado del arte del tipo de sistema, pero descarta lo que exija clúster, servicios gestionados o red.
- Lo que el material no dice no se inventa: va a la lista de preguntas abiertas.

Cierra creando la bitácora desde `AGENTE/plantilla-bitacora.md` y registrando la sesión como entrada de tipo *especificación*.

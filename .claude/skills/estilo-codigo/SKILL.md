---
name: estilo-codigo
description: Estilo obligatorio del código del entregable — orientación a objetos, nombres descriptivos y notebooks limpios y reproducibles. Úsala antes de escribir o revisar cualquier módulo del paquete, cualquier prueba o cualquier notebook de análisis.
---

Lee `SKILLS/estilo-codigo.md` y aplícalo junto con los criterios de `AGENTE/01-perfil-ingenieria.md`.

Lo que más se olvida:

- **Orientación a objetos por defecto.** Una clase por responsabilidad, dependencias inyectadas por el constructor, objetos de parámetros inmutables con `@dataclass(frozen=True)`, métodos que no mutan `self`.
- Composición antes que herencia. Una clase de un solo método y sin atributos es una función disfrazada: escríbela como función.
- **Nombres que describen el contenido y su unidad.** Nada de `df`, `tmp`, `aux`, `res`, `x1`. Clases sustantivo, métodos verbo, booleanos con prefijo `es_` o `tiene_`.
- **El notebook importa del paquete y no define lógica de negocio.** Si una celda hace falta dos veces, migra a `src/` en ese momento.
- Cada celda de código va precedida de markdown que dice qué pregunta responde. `Restart & Run All` debe reproducir el notebook entero.
- Las cifras del notebook salen de llamar al paquete, nunca de rehacer la fórmula en la celda.
- Nada de `pip install` dentro de una celda, ni rutas absolutas, ni credenciales.
- Todo corre en una sola máquina local, sin red y sin servicios gestionados.

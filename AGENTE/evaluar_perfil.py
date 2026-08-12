#!/usr/bin/env python3
"""Evaluacion del perfil como artefacto de comportamiento.

Uso, desde la raiz del workspace:

    python AGENTE/evaluar_perfil.py

`validar_configuracion.py` comprueba que el perfil esta bien CABLEADO: que los
archivos existen, que las referencias resuelven, que nada quedo huerfano. Eso no
dice nada sobre si el perfil consigue que el modelo se comporte distinto.

Este script mide las propiedades que si afectan al comportamiento:

  E1  cuanto contexto cuesta el perfil en cada sesion
  E2  si dos skills se pueden confundir al enrutar una peticion
  E3  si una regla contradice a otra sin que nadie lo note
  E4  si todos los estados de arranque tienen una conducta definida
  E5  si el vocabulario de las dos disciplinas sigue cubierto
  E6  si queda algun requisito sin criterio medible

Sin dependencias externas. Codigo de salida 0 si todo pasa, 1 si algo falla.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

# Sin tokenizador local, los tokens son una estimacion declarada. Para castellano
# con marcado, entre 3,5 y 4 caracteres por token es el rango habitual; se usa el
# extremo conservador para no subestimar el costo.
CARACTERES_POR_TOKEN = 3.5

# Lo que entra en contexto en CADA sesion, se use o no.
PRESUPUESTO_SESION_CARACTERES = 20_000


def leer(rel: str) -> str:
    return (RAIZ / rel).read_text(encoding="utf-8")


def sin_comentarios(texto: str) -> str:
    """Claude Code elimina los comentarios HTML antes de inyectar el archivo."""
    return re.sub(r"<!--.*?-->", "", texto, flags=re.DOTALL)


def texto_del_perfil() -> dict[str, str]:
    """Todo el cuerpo del perfil, por archivo, tal como lo ve el modelo."""
    rutas = ["AGENTS.md", *sorted(p.relative_to(RAIZ).as_posix()
                                  for p in (RAIZ / "AGENTE").glob("*.md")),
             *sorted(p.relative_to(RAIZ).as_posix()
                     for p in (RAIZ / "SKILLS").glob("*.md"))]
    return {r: sin_comentarios(leer(r)) for r in rutas}


def descripciones_de_skills() -> dict[str, str]:
    """El campo `description` de cada skill: es lo que decide el enrutamiento."""
    salida = {}
    raiz = RAIZ / ".claude" / "skills"
    if not raiz.is_dir():
        return salida
    for carpeta in sorted(p for p in raiz.iterdir() if p.is_dir()):
        skill = carpeta / "SKILL.md"
        if not skill.is_file():
            continue
        bloque = re.match(r"---\n(.*?)\n---\n", skill.read_text(encoding="utf-8"),
                          flags=re.DOTALL)
        if bloque is None:
            continue
        desc = re.search(r"^description:\s*(.+)$", bloque.group(1),
                         flags=re.MULTILINE)
        if desc:
            salida[carpeta.name] = desc.group(1).strip()
    return salida


VACIAS = {
    "de", "la", "el", "los", "las", "un", "una", "unos", "unas", "y", "o", "que",
    "en", "con", "por", "para", "del", "al", "se", "su", "sus", "lo", "es", "son",
    "usala", "cuando", "cualquier", "como", "mas", "no", "si", "ya", "a", "e",
    "the", "and", "of", "to", "sin", "ni", "le", "les", "esa", "ese", "eso",
}


def palabras(texto: str) -> set[str]:
    crudo = re.findall(r"[a-zA-ZáéíóúñüÁÉÍÓÚÑÜ]{3,}", texto.lower())
    normal = [w.translate(str.maketrans("áéíóúü", "aeiouu")) for w in crudo]
    return {w for w in normal if w not in VACIAS}


# --------------------------------------------------------------------------- #
# E1 — Costo de contexto
# --------------------------------------------------------------------------- #

def e1_costo_de_contexto() -> list[str]:
    """Lo que se inyecta siempre compite con el trabajo del usuario.

    En cada sesion entran: AGENTS.md expandido desde CLAUDE.md, y el nombre mas
    la descripcion de cada skill disponible. El cuerpo de los protocolos y de
    las skills se lee bajo demanda y no cuenta aqui.
    """
    perfil = len(sin_comentarios(leer("AGENTS.md")))
    puntero = len(sin_comentarios(leer("CLAUDE.md")))
    descripciones = descripciones_de_skills()
    coste_skills = sum(len(n) + len(d) for n, d in descripciones.items())
    inyectado = perfil + puntero + coste_skills

    bajo_demanda = sum(
        len(sin_comentarios(p.read_text(encoding="utf-8")))
        for p in list((RAIZ / "AGENTE").glob("*.md")) + list((RAIZ / "SKILLS").glob("*.md"))
    )

    print(f"        AGENTS.md + CLAUDE.md      {perfil + puntero:>7} car.")
    print(f"        {len(descripciones)} descripciones de skills   {coste_skills:>7} car.")
    print(f"        inyectado en cada sesion   {inyectado:>7} car."
          f"  (~{inyectado / CARACTERES_POR_TOKEN:,.0f} tokens estimados)")
    print(f"        disponible bajo demanda    {bajo_demanda:>7} car."
          f"  ({bajo_demanda / inyectado:.1f}x lo inyectado)")

    fallos = []
    if inyectado > PRESUPUESTO_SESION_CARACTERES:
        fallos.append(
            f"el perfil inyecta {inyectado} caracteres por sesion, sobre el "
            f"presupuesto de {PRESUPUESTO_SESION_CARACTERES}")
    if bajo_demanda < inyectado:
        fallos.append(
            "hay mas contenido inyectado que bajo demanda: la divulgacion "
            "progresiva dejo de cumplir su funcion")
    return fallos


# --------------------------------------------------------------------------- #
# E2 — Enrutamiento
# --------------------------------------------------------------------------- #

UMBRAL_SOLAPE = 0.34


def e2_enrutamiento() -> list[str]:
    """Dos skills que se describen igual no se pueden elegir bien.

    El modelo enruta una peticion comparandola contra la descripcion de cada
    skill. Si dos descripciones comparten demasiado vocabulario, la eleccion se
    vuelve azarosa y la skill equivocada se activa en silencio.
    """
    descripciones = descripciones_de_skills()
    if len(descripciones) < 2:
        return ["hay menos de dos skills: no se puede evaluar el enrutamiento"]

    fallos = []
    for nombre, desc in descripciones.items():
        if not re.search(r"\b[Úú]sala\b", desc):
            fallos.append(f"{nombre}: la descripcion no dice cuando invocarla")
        if len(desc) < 80:
            fallos.append(f"{nombre}: descripcion demasiado corta para enrutar")

    nombres = sorted(descripciones)
    peor = ("", "", 0.0)
    for i, a in enumerate(nombres):
        for b in nombres[i + 1:]:
            pa, pb = palabras(descripciones[a]), palabras(descripciones[b])
            solape = len(pa & pb) / len(pa | pb) if pa | pb else 0.0
            if solape > peor[2]:
                peor = (a, b, solape)
            if solape > UMBRAL_SOLAPE:
                comunes = ", ".join(sorted(pa & pb)[:6])
                fallos.append(
                    f"'{a}' y '{b}' comparten {solape:.0%} del vocabulario "
                    f"({comunes}...): el enrutamiento entre ambas es ambiguo")
    print(f"        {len(descripciones)} skills; solape maximo {peor[2]:.0%} "
          f"entre '{peor[0]}' y '{peor[1]}' (umbral {UMBRAL_SOLAPE:.0%})")
    return fallos


# --------------------------------------------------------------------------- #
# E3 — Coherencia entre reglas
# --------------------------------------------------------------------------- #

# (nombre, regla que dispara, contraparte obligatoria, por que)
INVARIANTES = [
    ("ambiguedad",
     r"no abras un interrogatorio",
     r"pide el contexto que falta|[Pp]regunta antes de construir",
     "prohibir el interrogatorio sin decir cuando SI preguntar se lee como "
     "'nunca preguntes'"),
    ("objetos frente a funciones puras",
     r"[Oo]rientaci[oó]n a objetos por defecto",
     r"no mutan `self`",
     "mandar objetos sin reconciliarlo con las funciones puras del perfil "
     "deja dos reglas en conflicto"),
    ("parametros inmutables",
     r"[Oo]rientaci[oó]n a objetos por defecto",
     r"frozen=True",
     "los objetos de parametros tienen que declararse inmutables o los "
     "escenarios se contaminan entre si"),
    ("plan de solo lectura",
     r"[Ss]olo lectura, salvo en modo especificaci[oó]n",
     r"[uú]nico modo autorizado a escribir en `PLAN-DESARROLLO/`",
     "una excepcion de escritura sin un unico responsable declarado se "
     "convierte en permiso general"),
    ("bitacora sin fin",
     r"no se editan ni se borran",
     r"[Aa]rchivado",
     "un registro que solo crece y se lee en cada sesion encarece el arranque "
     "sin limite"),
    ("instalacion de dependencias",
     r"[Nn]unca instalas en silencio",
     r"--instalar",
     "prohibir la instalacion automatica sin dar un camino deja al usuario "
     "bloqueado"),
    ("fuga de informacion",
     r"[Ll][ií]nea base",
     r"[Ff]uga",
     "reportar contra una linea base no sirve si la metrica esta inflada por "
     "fuga"),
]


def e3_coherencia() -> list[str]:
    cuerpo = "\n".join(texto_del_perfil().values())
    fallos = []
    activas = 0
    # Sin IGNORECASE, una regla que empieza la frase con mayuscula no dispara su
    # invariante y la comprobacion pasa en silencio sin haber comprobado nada.
    for nombre, disparador, contraparte, motivo in INVARIANTES:
        if re.search(disparador, cuerpo, flags=re.IGNORECASE) is None:
            continue
        activas += 1
        if re.search(contraparte, cuerpo, flags=re.IGNORECASE) is None:
            fallos.append(f"{nombre}: falta la contraparte de la regla. {motivo}")
    print(f"        {activas} de {len(INVARIANTES)} invariantes activos, "
          f"{activas - len(fallos)} con su contraparte presente")
    return fallos


# --------------------------------------------------------------------------- #
# E4 — Estados de arranque
# --------------------------------------------------------------------------- #

ESTADOS = [
    ("sin plan y sin bitacora",
     r"`PLAN-DESARROLLO/` est[aá] vac[ií][oa]"),
    ("con plan y sin bitacora",
     r"cuando la bit[aá]cora no existe"),
    ("con bitacora, etapa por delante",
     r"[Pp]unto de partida"),
    ("dependencia de etapa sin cerrar",
     r"dependencias est[aá]n cerradas"),
    ("contexto agotado a mitad de etapa",
     r"contexto se agota a mitad de etapa"),
]


def e4_estados_de_arranque() -> list[str]:
    """Todo estado en que puede encontrarse el proyecto necesita una conducta.

    Un estado sin regla obliga al modelo a improvisar, y lo que improvisa no es
    reproducible entre sesiones ni entre herramientas.
    """
    cuerpo = "\n".join(texto_del_perfil().values())
    fallos = [f"sin conducta definida para el estado: {nombre}"
              for nombre, patron in ESTADOS if re.search(patron, cuerpo) is None]
    print(f"        {len(ESTADOS) - len(fallos)} de {len(ESTADOS)} estados de "
          f"arranque con conducta definida")
    return fallos


# --------------------------------------------------------------------------- #
# E5 — Cobertura de las dos disciplinas
# --------------------------------------------------------------------------- #

VOCABULARIO = {
    "ingenieria de datos": [
        "idempot", "incremental", "backfill|reproces", "huso horario|UTC",
        "cardinalidad", "at[oó]mica", "evoluci[oó]n del esquema|contrato.*versiona",
        "datos tard[ií]os", "volumen",
    ],
    "ciencia de datos": [
        "fuga", "l[ií]nea base", "partici[oó]n temporal", "validaci[oó]n cruzada",
        "desbalance", "sobreajuste", "imputa", "at[ií]pico|valor extremo",
        "[Aa]sociaci[oó]n no es causa|no autoriza a afirmar",
    ],
}


def e5_cobertura_disciplinas() -> list[str]:
    """Los conceptos que definen cada oficio no pueden desaparecer del perfil.

    Es una prueba de regresion: la ausencia de estos terminos fue un hallazgo de
    auditoria, y sin una comprobacion vuelve a colarse en la siguiente edicion.
    """
    cuerpo = "\n".join(texto_del_perfil().values())
    fallos = []
    for disciplina, terminos in VOCABULARIO.items():
        ausentes = [t for t in terminos
                    if re.search(t, cuerpo, flags=re.IGNORECASE) is None]
        print(f"        {disciplina}: {len(terminos) - len(ausentes)}/"
              f"{len(terminos)} conceptos presentes")
        fallos += [f"{disciplina}: falta el concepto '{t}'" for t in ausentes]
    return fallos


# --------------------------------------------------------------------------- #
# E6 — Requisitos sin criterio
# --------------------------------------------------------------------------- #

ADJETIVOS_VACIOS = r"\b(robusto|robusta|adecuado|adecuada|apropiado|apropiada|" \
                   r"eficiente|escalable|flexible|potente|de calidad)\b"


def e6_requisitos_sin_criterio() -> list[str]:
    """Un requisito sin criterio no restringe ninguna decision.

    Es la misma regla que el perfil impone a los informes; aplicarla al propio
    perfil evita pedir codigo 'robusto' sin decir contra que se mide.
    """
    fallos = []
    for rel, texto in texto_del_perfil().items():
        for numero, linea in enumerate(texto.splitlines(), start=1):
            # Las menciones entrecomilladas son la lista de palabras prohibidas
            # del propio perfil, no un requisito.
            limpia = re.sub(r"«[^»]*»|`[^`]*`", "", linea)
            hallado = re.search(ADJETIVOS_VACIOS, limpia, flags=re.IGNORECASE)
            if hallado:
                fallos.append(f"{rel}:{numero}: requisito sin criterio medible "
                              f"-> '{hallado.group(0)}' en: {linea.strip()[:60]}")
    print(f"        {len(fallos)} requisito(s) sin criterio medible")
    return fallos


EVALUACIONES = [
    ("E1 costo de contexto por sesion", e1_costo_de_contexto),
    ("E2 enrutamiento entre skills", e2_enrutamiento),
    ("E3 coherencia entre reglas", e3_coherencia),
    ("E4 estados de arranque cubiertos", e4_estados_de_arranque),
    ("E5 cobertura de las dos disciplinas", e5_cobertura_disciplinas),
    ("E6 requisitos sin criterio", e6_requisitos_sin_criterio),
]


def main() -> int:
    total = 0
    print(f"Evaluando el perfil en {RAIZ}\n")
    for nombre, funcion in EVALUACIONES:
        fallos = funcion()
        print(f"[{'OK  ' if not fallos else 'FALLA'}] {nombre}")
        for fallo in fallos:
            print(f"        - {fallo}")
        print()
        total += len(fallos)

    if total:
        print(f"{total} problema(s) de comportamiento.")
        return 1
    print("Perfil solido como artefacto de comportamiento.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

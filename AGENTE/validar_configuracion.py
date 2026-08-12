#!/usr/bin/env python3
"""Valida el perfil del agente arquitecto.

Uso, desde la raiz del workspace:

    python AGENTE/validar_configuracion.py

El perfil es reutilizable entre proyectos de datos: su valor depende de que siga
siendo generico. Estas comprobaciones verifican el cableado entre herramientas,
el presupuesto de contexto, la ausencia de meta-comentario y -- lo mas
importante -- que ningun archivo del perfil se haya cableado a un proyecto
concreto. Lo especifico del proyecto vive en la bitacora, no en el perfil.

Sin dependencias externas. Codigo de salida 0 si todo pasa, 1 si algo falla.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

# Presupuesto de lineas del cuerpo (sin comentarios HTML ni lineas en blanco).
# AGENTS.md se inyecta en cada sesion: Anthropic recomienda < 200 lineas y los
# analisis de GitHub y Augment convergen en 100-150. Los archivos de AGENTE/ se
# leen bajo demanda, asi que toleran mas.
PRESUPUESTO_LINEAS = {
    "AGENTS.md": 150,
    "CLAUDE.md": 20,
    "AGENTE/00-protocolo-orquestacion.md": 200,
    "AGENTE/01-perfil-ingenieria.md": 200,
    "AGENTE/02-bitacora.md": 200,
    "AGENTE/03-arquitectura-base.md": 200,
    "AGENTE/04-relevo-de-sesion.md": 200,
    "AGENTE/plantilla-bitacora.md": 100,
    # SKILLS/ guarda las capacidades invocables; AGENTE/, el metodo permanente.
    "SKILLS/00-MAPA.md": 100,
    "SKILLS/especificaciones.md": 200,
    "SKILLS/estilo-codigo.md": 200,
    "SKILLS/reportes.md": 200,
    "SKILLS/matematica.md": 200,
    "SKILLS/graficos.md": 200,
    "SKILLS/calidad-datos.md": 200,
    "SKILLS/evaluacion-modelos.md": 200,
    "SKILLS/metodologias.md": 200,
    "SKILLS/trading-algoritmico.md": 200,
    # Los punteros de .claude/ no crecen: si lo hacen, empiezan a competir con
    # el protocolo que referencian y las dos versiones divergen.
    ".claude/skills/especificaciones/SKILL.md": 40,
    ".claude/skills/estilo-codigo/SKILL.md": 40,
    ".claude/skills/reportes/SKILL.md": 40,
    ".claude/skills/matematica/SKILL.md": 40,
    ".claude/skills/graficos/SKILL.md": 40,
    ".claude/skills/calidad-datos/SKILL.md": 40,
    ".claude/skills/evaluacion-modelos/SKILL.md": 40,
    ".claude/skills/metodologias/SKILL.md": 40,
    ".claude/skills/trading-algoritmico/SKILL.md": 40,
}

MAPA_SKILLS = "SKILLS/00-MAPA.md"

ARCHIVOS_PERFIL = list(PRESUPUESTO_LINEAS)

VERIFICADOR_DEPENDENCIAS = "SKILLS/scripts/verificar_dependencias.py"

ARCHIVOS_REQUERIDOS = ARCHIVOS_PERFIL + [
    ".gemini/settings.json",
    "CONTEXTO/arquitectura-repo.txt",
    VERIFICADOR_DEPENDENCIAS,
]

CARPETAS_REQUERIDAS = ["CONTEXTO", "PLAN-DESARROLLO", "AGENTE", "SKILLS"]

# Frases que describen el archivo en vez de instruir al agente. El lugar para
# notas al mantenedor es un comentario HTML de bloque, que Claude Code elimina
# antes de inyectar el contenido en contexto.
PATRONES_META = [
    r"este archivo (es|contiene|existe|sirve)",
    r"este documento (es|contiene|existe|sirve)",
    r"lo cargan? autom[aá]ticamente",
    r"son punteros? a este",
    r"no dupliques reglas",
    r"no lo sustituye",
    r"el prop[oó]sito de este (archivo|documento)",
    r"fuente de verdad del perfil",
]

# Rutas citadas que deben existir. Se excluye la raiz del entregable porque sus
# modulos son entregables futuros que aun no existen.
PREFIJOS_VERIFICABLES = ("PLAN-DESARROLLO/", "AGENTE/", "CONTEXTO/", "SKILLS/",
                         ".claude/")

# Unico archivo de CONTEXTO que el perfil puede nombrar: es un invariante del
# modelo, no material de un proyecto concreto.
CONTEXTO_PERMITIDO = {"arquitectura-repo.txt"}

SECCIONES_BITACORA = [
    "## Identidad del proyecto",
    "## Estado por etapa",
    "## Reglas críticas del proyecto",
    "## Discrepancias abiertas",
    "## Deuda técnica acumulada",
    "## Punto de partida de la próxima sesión",
    "## Entradas",
]


def leer(rel: str) -> str:
    return (RAIZ / rel).read_text(encoding="utf-8")


def sin_comentarios_html(texto: str) -> str:
    return re.sub(r"<!--.*?-->", "", texto, flags=re.DOTALL)


def sin_bloques_codigo(texto: str) -> str:
    return re.sub(r"```.*?```", "", texto, flags=re.DOTALL)


def cuerpo(texto: str) -> str:
    """Contenido que realmente llega al contexto del agente."""
    return sin_comentarios_html(texto)


def ruta_bitacora() -> Path | None:
    """La bitacora vive en <raiz del entregable>/docs/. El nombre varia."""
    candidatos = sorted(RAIZ.glob("*/docs/bitacora_desarrollo.md"))
    directa = RAIZ / "docs" / "bitacora_desarrollo.md"
    if directa.is_file():
        candidatos.insert(0, directa)
    return candidatos[0] if candidatos else None


# --------------------------------------------------------------------------- #
# Comprobaciones
# --------------------------------------------------------------------------- #

def check_archivos_presentes() -> list[str]:
    fallos = []
    for rel in ARCHIVOS_REQUERIDOS:
        if not (RAIZ / rel).is_file():
            fallos.append(f"falta el archivo requerido: {rel}")
    for rel in CARPETAS_REQUERIDAS:
        if not (RAIZ / rel).is_dir():
            fallos.append(f"falta la carpeta invariante: {rel}/")
    if not any((RAIZ / "PLAN-DESARROLLO").glob("*.md")):
        fallos.append("PLAN-DESARROLLO/ no contiene ningun archivo .md")
    if ruta_bitacora() is None:
        fallos.append("no se encontro <entregable>/docs/bitacora_desarrollo.md")
    # GEMINI.md se sustituyo por .gemini/settings.json: en Antigravity GEMINI.md
    # tiene precedencia sobre AGENTS.md y un puntero delgado ganaria la partida.
    if (RAIZ / "GEMINI.md").exists():
        fallos.append(
            "GEMINI.md existe: en Antigravity tiene precedencia sobre AGENTS.md. "
            "Usa .gemini/settings.json o duplica el contenido completo."
        )
    return fallos


def check_presupuesto_lineas() -> list[str]:
    fallos = []
    for rel, maximo in PRESUPUESTO_LINEAS.items():
        if not (RAIZ / rel).is_file():
            continue
        lineas = [ln for ln in cuerpo(leer(rel)).splitlines() if ln.strip()]
        if len(lineas) > maximo:
            fallos.append(
                f"{rel}: {len(lineas)} lineas de cuerpo, presupuesto {maximo}"
            )
    return fallos


def check_sin_meta_comentario() -> list[str]:
    fallos = []
    for rel in ARCHIVOS_PERFIL:
        if not (RAIZ / rel).is_file():
            continue
        texto = sin_bloques_codigo(cuerpo(leer(rel)))
        for numero, linea in enumerate(texto.splitlines(), start=1):
            for patron in PATRONES_META:
                if re.search(patron, linea, flags=re.IGNORECASE):
                    fallos.append(
                        f"{rel}:{numero}: meta-comentario fuera de comentario HTML "
                        f"-> {linea.strip()[:70]}"
                    )
    return fallos


def _citado_como_ruta(linea: str, nombre: str) -> bool:
    """El nombre aparece como cita de ruta o de archivo, no como palabra suelta.

    Una carpeta del proyecto suele llamarse con una palabra corriente del
    dominio -- `datos`, `modelo`, `reportes` -- que el perfil usa en su prosa
    sin referirse a ningun proyecto. Contarla como cableado produce decenas de
    falsos positivos justo al instalar el perfil en un proyecto nuevo, que es
    cuando mas se confia en esta comprobacion.

    Solo cuenta como cita lo que esta escrito como ruta: con una barra al lado,
    o con extension de archivo.
    """
    token = re.escape(nombre)
    if "." in nombre:
        return re.search(rf"(?<![\w.\-]){token}(?![\w.\-])", linea) is not None
    return (re.search(rf"(?<![\w.\-]){token}/", linea) is not None
            or re.search(rf"/{token}(?![\w.\-])", linea) is not None)


def check_perfil_generico() -> list[str]:
    """El perfil no debe cablearse a un proyecto concreto.

    Lo especifico -- nombres de etapas, material de contexto, carpeta del
    entregable -- se descubre en tiempo de ejecucion y se registra en la
    bitacora. Si aparece en el perfil, el modelo deja de ser reutilizable.
    """
    prohibidos: dict[str, str] = {}
    for archivo in (RAIZ / "PLAN-DESARROLLO").glob("*"):
        prohibidos[archivo.name] = "archivo de PLAN-DESARROLLO (varia por proyecto)"
    for archivo in (RAIZ / "CONTEXTO").glob("*"):
        if archivo.name not in CONTEXTO_PERMITIDO:
            prohibidos[archivo.name] = "material de CONTEXTO (varia por proyecto)"
    bitacora = ruta_bitacora()
    if bitacora is not None:
        raiz_entregable = bitacora.parent.parent
        if raiz_entregable != RAIZ:
            prohibidos[raiz_entregable.name] = "carpeta del entregable (varia por proyecto)"

    fallos = []
    for rel in ARCHIVOS_PERFIL:
        if not (RAIZ / rel).is_file():
            continue
        texto = cuerpo(leer(rel))
        for numero, linea in enumerate(texto.splitlines(), start=1):
            for nombre, motivo in prohibidos.items():
                if _citado_como_ruta(linea, nombre):
                    fallos.append(
                        f"{rel}:{numero}: el perfil nombra '{nombre}' -- {motivo}. "
                        f"Muevelo a la bitacora."
                    )
    return fallos


def check_import_claude() -> list[str]:
    """Claude Code no lee AGENTS.md: necesita el import @AGENTS.md literal."""
    texto = leer("CLAUDE.md")
    primera = next((ln.strip() for ln in texto.splitlines() if ln.strip()), "")
    if primera != "@AGENTS.md":
        return [
            f"CLAUDE.md: la primera linea util debe ser exactamente '@AGENTS.md' "
            f"(encontrado: {primera!r}). En backticks el import no se expande."
        ]
    return []


def check_settings_gemini() -> list[str]:
    ruta = RAIZ / ".gemini/settings.json"
    if not ruta.is_file():
        return [".gemini/settings.json no existe"]
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f".gemini/settings.json: JSON invalido ({exc})"]
    nombres = datos.get("context", {}).get("fileName")
    if not isinstance(nombres, list) or "AGENTS.md" not in nombres:
        return [
            ".gemini/settings.json: context.fileName debe ser una lista que "
            "incluya 'AGENTS.md'"
        ]
    return []


def carpetas_de_skills() -> list[Path]:
    raiz = RAIZ / ".claude" / "skills"
    return sorted(p for p in raiz.iterdir() if p.is_dir()) if raiz.is_dir() else []


def check_skills() -> list[str]:
    """Cada skill es un puntero delgado a un protocolo de AGENTE/.

    Contrato: carpeta con SKILL.md, frontmatter cuyo `name` coincida con la
    carpeta, `description` util para enrutar, y al menos un protocolo de AGENTE/
    citado que exista. Una skill que apunta a un archivo borrado falla en
    silencio: el modelo la invoca, no encuentra el protocolo y sigue con su
    criterio propio sin avisar.
    """
    if not (RAIZ / ".claude" / "skills").is_dir():
        return [".claude/skills/ no existe: el perfil se queda sin skills invocables"]
    carpetas = carpetas_de_skills()
    if not carpetas:
        return [".claude/skills/ no contiene ninguna skill"]

    fallos = []
    for carpeta in carpetas:
        skill = carpeta / "SKILL.md"
        rel = skill.relative_to(RAIZ).as_posix()
        if not skill.is_file():
            fallos.append(f".claude/skills/{carpeta.name}/: falta SKILL.md")
            continue

        texto = skill.read_text(encoding="utf-8")
        bloque = re.match(r"---\n(.*?)\n---\n", texto, flags=re.DOTALL)
        if bloque is None:
            fallos.append(f"{rel}: sin frontmatter delimitado por '---'")
            continue

        nombre = re.search(r"^name:\s*(.+)$", bloque.group(1), flags=re.MULTILINE)
        hallado = nombre.group(1).strip() if nombre else "ausente"
        if hallado != carpeta.name:
            fallos.append(
                f"{rel}: 'name' debe coincidir con la carpeta '{carpeta.name}' "
                f"(encontrado: {hallado})"
            )

        descripcion = re.search(r"^description:\s*(.+)$", bloque.group(1),
                                flags=re.MULTILINE)
        if descripcion is None or len(descripcion.group(1).strip()) < 60:
            fallos.append(
                f"{rel}: 'description' ausente o demasiado corta para que el "
                f"modelo sepa cuando invocarla"
            )

        propio = f"SKILLS/{carpeta.name}.md"
        citados = re.findall(r"`(SKILLS/[\w.-]+\.md)`", texto)
        if not citados:
            fallos.append(
                f"{rel}: no cita ningun protocolo de SKILLS/; un puntero que "
                f"repite las reglas en vez de apuntar a ellas se desincroniza"
            )
        elif propio not in citados:
            fallos.append(f"{rel}: cita {citados[0]} en vez de su propio {propio}")
        for citado in citados:
            if not (RAIZ / citado).is_file():
                fallos.append(f"{rel}: apunta a un protocolo inexistente -> {citado}")
    return fallos


def protocolos_de_skills() -> list[Path]:
    raiz = RAIZ / "SKILLS"
    nombre_mapa = Path(MAPA_SKILLS).name
    if not raiz.is_dir():
        return []
    return sorted(p for p in raiz.glob("*.md") if p.name != nombre_mapa)


def check_mapa_de_skills() -> list[str]:
    """Ningun protocolo de SKILLS/ puede quedar sin indexar ni sin puntero.

    AGENTS.md apunta al mapa y el mapa apunta a cada capacidad. Un protocolo que
    no aparece en ninguno de los dos no lo abre nadie: los agentes no exploran
    carpetas de documentacion por su cuenta.
    """
    if not (RAIZ / MAPA_SKILLS).is_file():
        return [f"falta {MAPA_SKILLS}: las skills quedarian sin indice"]

    perfil = cuerpo(leer("AGENTS.md"))
    if MAPA_SKILLS not in perfil:
        return [f"AGENTS.md no referencia {MAPA_SKILLS}: el mapa quedaria huerfano"]

    mapa = cuerpo(leer(MAPA_SKILLS))
    fallos = []
    for protocolo in protocolos_de_skills():
        rel = protocolo.relative_to(RAIZ).as_posix()
        if protocolo.name not in mapa and rel not in perfil:
            fallos.append(
                f"{rel}: no aparece en {MAPA_SKILLS} ni en AGENTS.md; huerfano"
            )
        if not (RAIZ / ".claude/skills" / protocolo.stem / "SKILL.md").is_file():
            fallos.append(
                f"{rel}: sin puntero en .claude/skills/{protocolo.stem}/SKILL.md; "
                f"no seria invocable desde Claude Code"
            )
    return fallos


def check_verificador_dependencias() -> list[str]:
    """El preflight de dependencias tiene que existir y ejecutarse.

    Una capacidad que necesita un binario externo y no lo declara aqui descubre
    la ausencia a mitad del trabajo, cuando ya escribio archivos. El contrato es
    que toda dependencia se declare en un solo sitio y se compruebe antes de
    arrancar, no a ojo en cada skill.
    """
    ruta = RAIZ / VERIFICADOR_DEPENDENCIAS
    if not ruta.is_file():
        return [f"falta {VERIFICADOR_DEPENDENCIAS}"]

    proceso = subprocess.run(
        [sys.executable, str(ruta), "--listar"],
        capture_output=True, text=True, encoding="utf-8", cwd=RAIZ,
    )
    if proceso.returncode != 0:
        detalle = (proceso.stderr or proceso.stdout).strip().splitlines()
        ultimo = detalle[-1] if detalle else "sin salida"
        return [f"{VERIFICADOR_DEPENDENCIAS}: '--listar' fallo -> {ultimo[:110]}"]
    if "Grupos declarados" not in proceso.stdout:
        return [f"{VERIFICADOR_DEPENDENCIAS}: '--listar' no enumera ningun grupo"]
    return []


PREFIJO_ENTREGABLE = "REPOSITORIO-PROYECTO-"


def check_nombre_del_entregable() -> list[str]:
    """El entregable vive en una carpeta con nombre canonico.

    Quien abre el workspace por primera vez tiene que distinguir de un vistazo
    que carpeta es el producto y cuales son material de trabajo. Un proyecto
    puede desviarse si su especificacion lo exige, pero entonces la desviacion
    se declara en la bitacora: una excepcion sin registrar es indistinguible de
    un descuido.
    """
    ruta = ruta_bitacora()
    if ruta is None:
        return []                      # ya lo reporta check_archivos_presentes
    raiz_entregable = ruta.parent.parent
    if raiz_entregable == RAIZ:
        return []                      # bitacora en la raiz: no hay carpeta que juzgar

    nombre = raiz_entregable.name
    if nombre.startswith(PREFIJO_ENTREGABLE):
        return []
    if re.search(r"desviaci[oó]n del nombre can[oó]nico",
                 ruta.read_text(encoding="utf-8"), flags=re.IGNORECASE):
        return []
    return [
        f"la raiz del entregable se llama '{nombre}' y no empieza por "
        f"'{PREFIJO_ENTREGABLE}'. Si una especificacion lo exige asi, declara la "
        f"'desviacion del nombre canonico' en la bitacora con su motivo."
    ]


def check_rutas_citadas() -> list[str]:
    """Toda ruta de configuracion o de plan citada debe existir."""
    fallos = []
    patron_backtick = re.compile(r"`([^`\n]+?\.(?:md|txt|pdf|py|json))`")
    patron_enlace = re.compile(r"\[[^\]]*\]\(([^)]+)\)")

    for rel in ARCHIVOS_PERFIL:
        ruta_md = RAIZ / rel
        if not ruta_md.is_file():
            continue
        # Los bloques de codigo contienen plantillas y ejemplos, no afirmaciones
        # sobre archivos existentes.
        texto = sin_bloques_codigo(cuerpo(ruta_md.read_text(encoding="utf-8")))

        candidatos = set(patron_backtick.findall(texto))
        for destino in patron_enlace.findall(texto):
            if not destino.startswith(("http", "#", "mailto:")):
                candidatos.add(destino.split("#")[0])

        for candidato in sorted(candidatos):
            if not candidato.startswith(PREFIJOS_VERIFICABLES):
                continue
            if not (RAIZ / candidato).exists():
                fallos.append(f"{rel}: ruta citada inexistente -> {candidato}")
    return fallos


def check_referencias_cruzadas() -> list[str]:
    """AGENTS.md debe dirigir explicitamente a cada protocolo de AGENTE/.

    Los agentes abren carpetas de documentacion huerfanas en menos del 10 % de
    las sesiones: un protocolo que nadie referencia no se lee.
    """
    texto = cuerpo(leer("AGENTS.md"))
    fallos = []
    for rel in ARCHIVOS_PERFIL:
        if not rel.startswith("AGENTE/"):
            continue
        if rel not in texto:
            fallos.append(f"AGENTS.md no referencia {rel}: quedaria huerfano")
    return fallos


def check_bitacora() -> list[str]:
    ruta = ruta_bitacora()
    if ruta is None:
        return ["no se encontro la bitacora"]
    texto = ruta.read_text(encoding="utf-8")
    rel = ruta.relative_to(RAIZ).as_posix()

    fallos = [
        f"{rel}: falta la seccion '{seccion}'"
        for seccion in SECCIONES_BITACORA
        if seccion not in texto
    ]

    # El encabezado especifico del proyecto no puede quedar vacio: es lo que
    # sustituye al cableado que se saco del perfil.
    for seccion in ("## Identidad del proyecto", "## Reglas críticas del proyecto"):
        bloque = texto.split(seccion, 1)
        if len(bloque) < 2:
            continue
        contenido = bloque[1].split("\n## ", 1)[0]
        if len(contenido.strip()) < 120:
            fallos.append(f"{rel}: la seccion '{seccion}' esta practicamente vacia")

    filas = re.findall(r"^\|\s*(\d+)\s*\|", texto, flags=re.MULTILINE)
    if not filas:
        fallos.append(f"{rel}: la tabla de estado por etapa no tiene filas")
    elif len(filas) != len(set(filas)):
        fallos.append(f"{rel}: la tabla de estado tiene numeros de etapa repetidos")
    return fallos


def check_guia_de_uso() -> list[str]:
    """La guia para otros usuarios debe existir y nombrar archivos reales.

    Una guia que cita un archivo del perfil que ya no existe manda al usuario a
    un callejon sin salida.
    """
    guias = sorted((RAIZ / "Guia-uso-agente").glob("*.txt")) if (
        RAIZ / "Guia-uso-agente").is_dir() else []
    if not guias:
        return ["falta Guia-uso-agente/ con al menos un .txt de instrucciones"]

    fallos = []
    patron = re.compile(r"(?:AGENTE|SKILLS|\.gemini|\.claude)/[\w./-]+")
    # Cada pieza del perfil debe estar documentada, por ruta o por nombre suelto:
    # la guia lista los archivos de AGENTE/ dentro de un arbol, sin prefijo. Las
    # skills se exigen por el nombre de su carpeta, que es como se invocan.
    esperados = ARCHIVOS_PERFIL + [".gemini/settings.json",
                                   "AGENTE/validar_configuracion.py",
                                   "AGENTE/test_validador.py",
                                   "AGENTE/test_portabilidad.py",
                                   "AGENTE/evaluar_perfil.py",
                                   "AGENTE/test_evaluador.py",
                                   VERIFICADOR_DEPENDENCIAS]
    esperados += [carpeta.name for carpeta in carpetas_de_skills()]

    for guia in guias:
        rel = guia.relative_to(RAIZ).as_posix()
        texto = guia.read_text(encoding="utf-8")
        for citada in sorted({c.rstrip(".,;:") for c in patron.findall(texto)}):
            if not (RAIZ / citada).exists():
                fallos.append(f"{rel}: cita un archivo inexistente -> {citada}")
        for pieza in esperados:
            if Path(pieza).name not in texto:
                fallos.append(f"{rel}: no menciona {pieza}")
    return fallos


def check_sin_duplicacion() -> list[str]:
    """Una regla repetida literalmente en dos archivos deriva con el tiempo."""
    fallos = []
    normal = lambda s: re.sub(r"\s+", " ", s).strip().lower()
    principal = {
        normal(ln)
        for ln in sin_bloques_codigo(cuerpo(leer("AGENTS.md"))).splitlines()
        if len(normal(ln)) > 90
    }
    for rel in ARCHIVOS_PERFIL:
        if not rel.startswith("AGENTE/"):
            continue
        texto = sin_bloques_codigo(cuerpo(leer(rel)))
        for numero, linea in enumerate(texto.splitlines(), start=1):
            if normal(linea) in principal:
                fallos.append(f"{rel}:{numero}: linea duplicada literal de AGENTS.md")
    return fallos


COMPROBACIONES = [
    ("invariantes del workspace presentes", check_archivos_presentes),
    ("presupuesto de lineas", check_presupuesto_lineas),
    ("sin meta-comentario en el cuerpo", check_sin_meta_comentario),
    ("perfil generico, sin cableado al proyecto", check_perfil_generico),
    ("import @AGENTS.md en CLAUDE.md", check_import_claude),
    ("settings de Gemini CLI", check_settings_gemini),
    ("skills apuntan a protocolos existentes", check_skills),
    ("mapa de skills sin huerfanos", check_mapa_de_skills),
    ("preflight de dependencias operativo", check_verificador_dependencias),
    ("nombre canonico del entregable", check_nombre_del_entregable),
    ("rutas citadas existen", check_rutas_citadas),
    ("ningun protocolo huerfano", check_referencias_cruzadas),
    ("estructura de la bitacora", check_bitacora),
    ("guia de uso al dia", check_guia_de_uso),
    ("sin duplicacion entre archivos", check_sin_duplicacion),
]


def main() -> int:
    total_fallos = 0
    print(f"Validando perfil del agente en {RAIZ}\n")
    for nombre, funcion in COMPROBACIONES:
        fallos = funcion()
        marca = "OK  " if not fallos else "FALLA"
        print(f"[{marca}] {nombre}")
        for fallo in fallos:
            print(f"        - {fallo}")
        total_fallos += len(fallos)

    print()
    if total_fallos:
        print(f"{total_fallos} problema(s) encontrado(s).")
        return 1
    print("Perfil valido.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

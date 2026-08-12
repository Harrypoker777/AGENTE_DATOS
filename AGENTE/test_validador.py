#!/usr/bin/env python3
"""Prueba de mutacion de validar_configuracion.py.

Uso, desde la raiz del workspace:

    python AGENTE/test_validador.py

Copia el perfil a un directorio temporal, inyecta un defecto a la vez y verifica
que el validador falla senalando ese defecto. Un validador que solo sabe decir
OK no valida nada: esta prueba es la que da derecho a confiar en el.

Sin dependencias externas. Codigo de salida 0 si todas las mutaciones se
detectan, 1 si alguna pasa inadvertida.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
COPIAR = ["AGENTS.md", "CLAUDE.md", ".gemini", ".claude", "AGENTE", "SKILLS",
          "PLAN-DESARROLLO", "CONTEXTO", "Guia-uso-agente"]


def _bitacora_rel() -> str:
    candidatos = sorted(RAIZ.glob("*/docs/bitacora_desarrollo.md"))
    directa = RAIZ / "docs" / "bitacora_desarrollo.md"
    if directa.is_file():
        candidatos.insert(0, directa)
    if not candidatos:
        raise SystemExit("No se encontro <entregable>/docs/bitacora_desarrollo.md")
    return candidatos[0].relative_to(RAIZ).as_posix()


BITACORA_REL = _bitacora_rel()


def preparar(destino: Path) -> None:
    for item in COPIAR:
        src, dst = RAIZ / item, destino / item
        if src.is_dir():
            shutil.copytree(src, dst)
        else:
            shutil.copy2(src, dst)
    destino_bitacora = destino / BITACORA_REL
    destino_bitacora.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(RAIZ / BITACORA_REL, destino_bitacora)


def correr(raiz: Path) -> tuple[int, str]:
    proceso = subprocess.run(
        [sys.executable, str(raiz / "AGENTE" / "validar_configuracion.py")],
        capture_output=True, text=True, encoding="utf-8", cwd=raiz,
    )
    return proceso.returncode, proceso.stdout + proceso.stderr


def _sustituir(raiz: Path, rel: str, viejo: str, nuevo: str, veces: int = -1) -> None:
    ruta = raiz / rel
    ruta.write_text(
        ruta.read_text(encoding="utf-8").replace(viejo, nuevo, veces),
        encoding="utf-8",
    )


def _anexar(raiz: Path, rel: str, texto: str) -> None:
    ruta = raiz / rel
    ruta.write_text(ruta.read_text(encoding="utf-8") + texto, encoding="utf-8")


def _vaciar_seccion(raiz: Path, rel: str, encabezado: str) -> None:
    ruta = raiz / rel
    antes, _, resto = ruta.read_text(encoding="utf-8").partition(encabezado)
    _, _, despues = resto.partition("\n## ")
    ruta.write_text(f"{antes}{encabezado}\n\nvacio\n\n## {despues}", encoding="utf-8")


def _nombre_plan(raiz: Path) -> str:
    return sorted((raiz / "PLAN-DESARROLLO").glob("*.md"))[0].name


# (nombre, mutacion, fragmento que debe aparecer en la salida del validador)
MUTACIONES = [
    (
        "meta-comentario en el cuerpo",
        lambda r: _anexar(r, "AGENTS.md",
                          "\n\nEste archivo es la fuente de verdad del perfil.\n"),
        "meta-comentario",
    ),
    (
        "perfil cableado a un archivo del plan",
        lambda r: _anexar(r, "AGENTS.md",
                          f"\nEmpieza siempre por `PLAN-DESARROLLO/{_nombre_plan(r)}`.\n"),
        "el perfil nombra",
    ),
    (
        "perfil cableado a la carpeta del entregable",
        lambda r: _anexar(r, "AGENTE/02-bitacora.md",
                          f"\nLa bitacora vive en `{Path(BITACORA_REL).parts[0]}/docs/`.\n"),
        "carpeta del entregable",
    ),
    (
        "import de Claude neutralizado por backticks",
        lambda r: _sustituir(r, "CLAUDE.md", "@AGENTS.md", "`@AGENTS.md`", 1),
        "@AGENTS.md",
    ),
    (
        "GEMINI.md reintroducido",
        lambda r: (r / "GEMINI.md").write_text("puntero delgado\n", encoding="utf-8"),
        "precedencia sobre AGENTS.md",
    ),
    (
        "clave de Gemini CLI incorrecta",
        lambda r: (r / ".gemini/settings.json").write_text(
            '{"contextFileName": ["AGENTS.md"]}', encoding="utf-8"),
        "context.fileName",
    ),
    (
        "protocolo huerfano en AGENTE/",
        lambda r: _sustituir(r, "AGENTS.md", "AGENTE/00-protocolo-orquestacion.md",
                             "el protocolo detallado"),
        "quedaria huerfano",
    ),
    (
        "ruta citada inexistente",
        lambda r: _anexar(r, "AGENTS.md",
                          "\nConsulta `PLAN-DESARROLLO/99-inexistente.md`.\n"),
        "ruta citada inexistente",
    ),
    (
        "presupuesto de lineas excedido",
        lambda r: _anexar(r, "AGENTS.md", "\n- relleno\n" * 200),
        "presupuesto",
    ),
    (
        "arquitectura base ausente",
        lambda r: (r / "CONTEXTO/arquitectura-repo.txt").unlink(),
        "CONTEXTO/arquitectura-repo.txt",
    ),
    (
        "seccion faltante en la bitacora",
        lambda r: _sustituir(r, BITACORA_REL, "## Discrepancias abiertas", "## Notas"),
        "Discrepancias abiertas",
    ),
    (
        "skill que apunta a un protocolo inexistente",
        lambda r: _sustituir(r, ".claude/skills/especificaciones/SKILL.md",
                             "SKILLS/especificaciones.md",
                             "SKILLS/borrado.md"),
        "apunta a un protocolo inexistente",
    ),
    (
        "entregable fuera del nombre canonico, sin declarar la desviacion",
        lambda r: _sustituir(r, BITACORA_REL, "desviación del nombre canónico",
                             "nota interna", 1),
        "REPOSITORIO-PROYECTO-",
    ),
    (
        "preflight de dependencias que no arranca",
        lambda r: _sustituir(r, "SKILLS/scripts/verificar_dependencias.py",
                             "import argparse", "import argparse_inexistente", 1),
        "verificar_dependencias.py",
    ),
    (
        "protocolo de skill que nadie indexa",
        lambda r: (r / "SKILLS" / "sin-indexar.md").write_text(
            "# Capacidad nueva\n\nProtocolo que ningun indice referencia.\n",
            encoding="utf-8"),
        "huerfano",
    ),
    (
        "skill cuyo nombre no coincide con su carpeta",
        lambda r: _sustituir(r, ".claude/skills/estilo-codigo/SKILL.md",
                             "name: estilo-codigo", "name: estilo", 1),
        "debe coincidir con la carpeta",
    ),
    (
        "guia de uso que deja de documentar una pieza del perfil",
        lambda r: _sustituir(r, "Guia-uso-agente/COMO-USAR-EL-AGENTE.txt",
                             "plantilla-bitacora.md", "plantilla-vieja.md"),
        "no menciona AGENTE/plantilla-bitacora.md",
    ),
    (
        "guia de uso que cita una ruta inexistente",
        lambda r: _sustituir(r, "Guia-uso-agente/COMO-USAR-EL-AGENTE.txt",
                             "AGENTE/03-arquitectura-base.md",
                             "AGENTE/03-inexistente.md"),
        "cita un archivo inexistente",
    ),
    (
        "reglas criticas del proyecto vaciadas",
        lambda r: _vaciar_seccion(r, BITACORA_REL, "## Reglas críticas del proyecto"),
        "practicamente vacia",
    ),
]


def prueba_sin_falsos_positivos() -> bool:
    """Los nombres corrientes de carpeta no son cableado al proyecto.

    Un proyecto de datos llama `datos/` a su carpeta de fuentes y puede llamar
    `modelo/` a su entregable. Si el validador cuenta esas palabras como
    referencias al proyecto, falla decenas de veces justo al instalar el perfil
    en otro sitio, que es cuando mas se confia en el.
    """
    with tempfile.TemporaryDirectory() as tmp:
        raiz = Path(tmp) / "ws"
        raiz.mkdir()
        preparar(raiz)
        (raiz / "CONTEXTO" / "datos").mkdir(exist_ok=True)
        (raiz / "CONTEXTO" / "datos" / "clientes.csv").write_text(
            "cliente_id\n", encoding="utf-8")
        entregable = raiz / Path(BITACORA_REL).parts[0]
        renombrado = raiz / "modelo"
        if entregable.is_dir() and entregable != renombrado:
            shutil.move(str(entregable), str(renombrado))

        codigo, salida = correr(raiz)
        if codigo == 0:
            print("[OK  ] sin falsos positivos con carpetas 'datos/' y 'modelo/'")
            return True
        print("[FALLA] falsos positivos con carpetas de nombre corriente")
        print(salida)
        return False


def main() -> int:
    fallos = 0

    with tempfile.TemporaryDirectory() as tmp:
        raiz = Path(tmp) / "ws"
        raiz.mkdir()
        preparar(raiz)
        codigo, salida = correr(raiz)
        if codigo == 0:
            print("[OK  ] control: la copia intacta pasa la validacion")
        else:
            print("[FALLA] control: la copia intacta deberia pasar")
            print(salida)
            fallos += 1

    if not prueba_sin_falsos_positivos():
        fallos += 1

    for nombre, mutar, esperado in MUTACIONES:
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp) / "ws"
            raiz.mkdir()
            preparar(raiz)
            mutar(raiz)
            codigo, salida = correr(raiz)
            if codigo != 0 and esperado.lower() in salida.lower():
                print(f"[OK  ] detecta: {nombre}")
            elif codigo != 0:
                print(f"[FALLA] {nombre}: fallo, pero sin mencionar {esperado!r}")
                fallos += 1
            else:
                print(f"[FALLA] {nombre}: el validador NO detecto el defecto")
                fallos += 1

    print()
    if fallos:
        print(f"{fallos} mutacion(es) no detectada(s).")
        return 1
    print(f"Las {len(MUTACIONES)} mutaciones fueron detectadas.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

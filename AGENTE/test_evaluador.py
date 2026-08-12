#!/usr/bin/env python3
"""Prueba de mutacion de evaluar_perfil.py.

Uso, desde la raiz del workspace:

    python AGENTE/test_evaluador.py

El evaluador mide propiedades de comportamiento: cuanto contexto cuesta el
perfil, si dos skills se confunden al enrutar, si una regla contradice a otra.
Un evaluador que solo sabe decir OK no mide nada, igual que un validador que
solo sabe decir OK no valida nada.

Cada mutacion rompe una propiedad a proposito y verifica que la evaluacion
correspondiente la detecta.

Sin dependencias externas. Codigo de salida 0 si todas las mutaciones se
detectan.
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


def preparar(destino: Path) -> None:
    for item in COPIAR:
        src, dst = RAIZ / item, destino / item
        shutil.copytree(src, dst) if src.is_dir() else shutil.copy2(src, dst)


def correr(raiz: Path) -> tuple[int, str]:
    proceso = subprocess.run(
        [sys.executable, str(raiz / "AGENTE" / "evaluar_perfil.py")],
        capture_output=True, text=True, encoding="utf-8", cwd=raiz,
    )
    return proceso.returncode, proceso.stdout + proceso.stderr


def _anexar(raiz: Path, rel: str, texto: str) -> None:
    ruta = raiz / rel
    ruta.write_text(ruta.read_text(encoding="utf-8") + texto, encoding="utf-8")


def _sustituir(raiz: Path, rel: str, viejo: str, nuevo: str) -> None:
    ruta = raiz / rel
    ruta.write_text(ruta.read_text(encoding="utf-8").replace(viejo, nuevo),
                    encoding="utf-8")


def _sustituir_en_todos(raiz: Path, viejo: str, nuevo: str) -> None:
    """Sustituye en todo el cuerpo del perfil.

    Una regla suele estar enunciada en mas de un archivo. Mutar uno solo deja la
    otra copia en pie, y entonces la mutacion no prueba nada: la evaluacion pasa
    con razon y el resultado se lee como un hueco de la evaluacion.
    """
    objetivos = [raiz / "AGENTS.md",
                 *sorted((raiz / "AGENTE").glob("*.md")),
                 *sorted((raiz / "SKILLS").glob("*.md"))]
    for ruta in objetivos:
        texto = ruta.read_text(encoding="utf-8")
        if viejo in texto:
            ruta.write_text(texto.replace(viejo, nuevo), encoding="utf-8")


def _clonar_descripcion(raiz: Path) -> None:
    """Dos skills descritas igual: el enrutamiento entre ambas se vuelve azar."""
    origen = raiz / ".claude/skills/calidad-datos/SKILL.md"
    destino = raiz / ".claude/skills/evaluacion-modelos/SKILL.md"
    linea = next(l for l in origen.read_text(encoding="utf-8").splitlines()
                 if l.startswith("description:"))
    texto = destino.read_text(encoding="utf-8").splitlines()
    texto = [linea if l.startswith("description:") else l for l in texto]
    destino.write_text("\n".join(texto) + "\n", encoding="utf-8")


# (nombre, mutacion, fragmento esperado en la salida)
MUTACIONES = [
    (
        "E1 perfil inflado por encima del presupuesto de sesion",
        lambda r: _anexar(r, "AGENTS.md", "\n- relleno de contexto\n" * 900),
        "sobre el presupuesto",
    ),
    (
        "E2 dos skills con la misma descripcion",
        _clonar_descripcion,
        "enrutamiento entre ambas es ambiguo",
    ),
    (
        "E2 descripcion que no dice cuando invocar la skill",
        lambda r: _sustituir(r, ".claude/skills/graficos/SKILL.md",
                             "Úsala al presentar", "Sirve para presentar"),
        "no dice cuando invocarla",
    ),
    (
        "E3 regla sin su contraparte: se prohibe preguntar y no se dice cuando si",
        lambda r: (_sustituir(r, "AGENTS.md", "pide el contexto que falta",
                              "sigue adelante"),
                   _sustituir(r, "AGENTE/00-protocolo-orquestacion.md",
                              "Pregunta antes de construir", "Sigue adelante")),
        "falta la contraparte",
    ),
    (
        "E4 estado de arranque sin conducta definida",
        # La regla vive en dos archivos: borrarla de uno solo no la elimina.
        lambda r: _sustituir_en_todos(r, "contexto se agota a mitad de etapa",
                                      "contexto se acaba"),
        "sin conducta definida",
    ),
    (
        "E5 concepto de una disciplina borrado del perfil",
        lambda r: _sustituir_en_todos(r, "idempot", "repetibl"),
        "falta el concepto",
    ),
    (
        "E6 requisito de calidad sin criterio medible",
        lambda r: _anexar(r, "SKILLS/estilo-codigo.md",
                          "\n- El codigo debe ser robusto y eficiente.\n"),
        "sin criterio medible",
    ),
]


def main() -> int:
    fallos = 0

    with tempfile.TemporaryDirectory() as tmp:
        raiz = Path(tmp) / "ws"
        raiz.mkdir()
        preparar(raiz)
        codigo, salida = correr(raiz)
        if codigo == 0:
            print("[OK  ] control: la copia intacta pasa la evaluacion")
        else:
            print("[FALLA] control: la copia intacta deberia pasar")
            print(salida)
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
                print(f"[FALLA] {nombre}: la evaluacion NO detecto el defecto")
                fallos += 1

    print()
    if fallos:
        print(f"{fallos} mutacion(es) no detectada(s).")
        return 1
    print(f"Las {len(MUTACIONES)} mutaciones fueron detectadas.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

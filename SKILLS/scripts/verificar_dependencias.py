#!/usr/bin/env python3
"""Preflight de dependencias externas.

Comprueba que existe lo que una capacidad necesita ANTES de empezar a usarla.
Si todo esta, se arranca; si falta algo, se informa que falta y con que comando
se resuelve, y se instala solo con consentimiento explicito.

Uso, desde la raiz del workspace:

    python SKILLS/scripts/verificar_dependencias.py --listar
    python SKILLS/scripts/verificar_dependencias.py reporte-pdf
    python SKILLS/scripts/verificar_dependencias.py reporte-pdf graficos
    python SKILLS/scripts/verificar_dependencias.py --todo
    python SKILLS/scripts/verificar_dependencias.py reporte-docx --instalar

Codigo de salida 0 si el grupo esta completo, 1 si falta algo.

`--instalar` ejecuta los comandos de instalacion del sistema operativo actual.
Es una accion que el usuario debe haber autorizado: el agente no la invoca por
su cuenta. Sin la bandera, el script solo informa.

Anadir una dependencia nueva es anadir una entrada a DEPENDENCIAS. Un proyecto
que necesite otras declara sus propios grupos aqui mismo.

Sin dependencias externas: solo biblioteca estandar.
"""

from __future__ import annotations

import argparse
import importlib.util
import os
import platform
import shutil
import subprocess
import sys
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Dependencia:
    """Una pieza externa, como detectarla y como instalarla.

    Attributes:
        nombre: identificador legible que aparece en el informe.
        motivo: para que hace falta. Se muestra cuando falta, para que el
            usuario decida con informacion en vez de por obediencia.
        comando: ejecutable que debe estar en el PATH, si aplica.
        modulo: modulo de Python importable, si aplica.
        paquete_latex: archivo .sty localizable con kpsewhich, si aplica.
        instalacion: comando de instalacion por sistema; claves 'Windows',
            'Linux', 'Darwin'.
        opcional: si es cierto, su ausencia se informa pero no falla el grupo.
    """

    nombre: str
    motivo: str
    comando: str | None = None
    modulo: str | None = None
    paquete_latex: str | None = None
    instalacion: dict[str, str] = field(default_factory=dict)
    opcional: bool = False

    def presente(self) -> bool:
        if self.comando is not None:
            return shutil.which(self.comando) is not None
        if self.modulo is not None:
            return importlib.util.find_spec(self.modulo) is not None
        if self.paquete_latex is not None:
            return _kpsewhich(self.paquete_latex)
        raise ValueError(f"{self.nombre}: no declara forma de deteccion")

    def comando_instalacion(self) -> str | None:
        return self.instalacion.get(platform.system())


def _kpsewhich(archivo: str) -> bool:
    """Localiza un archivo de la distribucion de LaTeX."""
    if shutil.which("kpsewhich") is None:
        return False
    proceso = subprocess.run(["kpsewhich", archivo],
                             capture_output=True, text=True)
    return proceso.returncode == 0 and bool(proceso.stdout.strip())


MOTOR_LATEX = Dependencia(
    nombre="xelatex",
    motivo="compone el PDF y admite acentos sin configuracion adicional",
    comando="xelatex",
    instalacion={
        "Windows": "winget install --id MiKTeX.MiKTeX -e",
        "Linux": "sudo apt install texlive-xetex texlive-lang-spanish",
        "Darwin": "brew install --cask mactex-no-gui",
    },
)

DEPENDENCIAS: dict[str, list[Dependencia]] = {
    "reporte-pdf": [
        MOTOR_LATEX,
        Dependencia(
            nombre="latexmk",
            motivo="repite las pasadas hasta que referencias e indice convergen",
            comando="latexmk",
            instalacion={
                "Windows": "winget install --id MiKTeX.MiKTeX -e",
                "Linux": "sudo apt install latexmk",
                "Darwin": "brew install --cask mactex-no-gui",
            },
        ),
        Dependencia(
            nombre="perl",
            motivo="latexmk es un script de Perl; MiKTeX no trae interprete",
            comando="perl",
            instalacion={
                "Windows": "winget install --id StrawberryPerl.StrawberryPerl -e",
                "Linux": "sudo apt install perl",
                "Darwin": "# incluido en el sistema",
            },
        ),
        Dependencia(
            nombre="booktabs.sty",
            motivo="tablas de tres lineas, sin verticales",
            paquete_latex="booktabs.sty",
            instalacion={"Windows": "miktex packages install booktabs",
                         "Linux": "sudo apt install texlive-latex-extra"},
        ),
        Dependencia(
            nombre="placeins.sty",
            motivo="impide que un flotante cruce a otra seccion",
            paquete_latex="placeins.sty",
            instalacion={"Windows": "miktex packages install placeins",
                         "Linux": "sudo apt install texlive-latex-extra"},
        ),
    ],
    "reporte-docx": [
        Dependencia(
            nombre="pandoc",
            motivo="convierte la fuente a DOCX y a PDF via motor LaTeX",
            comando="pandoc",
            instalacion={
                "Windows": "winget install --id JohnMacFarlane.Pandoc -e",
                "Linux": "sudo apt install pandoc",
                "Darwin": "brew install pandoc",
            },
        ),
    ],
    "matematica": [
        Dependencia(nombre="amsmath.sty", motivo="align, equation, operadores",
                    paquete_latex="amsmath.sty",
                    instalacion={"Windows": "miktex packages install amsmath",
                                 "Linux": "sudo apt install texlive-latex-recommended"}),
        Dependencia(nombre="amsthm.sty", motivo="teoremas y demostraciones",
                    paquete_latex="amsthm.sty",
                    instalacion={"Windows": "miktex packages install amscls",
                                 "Linux": "sudo apt install texlive-latex-recommended"}),
        Dependencia(nombre="mathtools.sty", motivo="correcciones y delimitadores",
                    paquete_latex="mathtools.sty",
                    instalacion={"Windows": "miktex packages install mathtools",
                                 "Linux": "sudo apt install texlive-latex-extra"}),
        Dependencia(nombre="siunitx.sty", motivo="magnitudes con unidad y coma decimal",
                    paquete_latex="siunitx.sty",
                    instalacion={"Windows": "miktex packages install siunitx",
                                 "Linux": "sudo apt install texlive-science"}),
    ],
    "graficos": [
        Dependencia(
            nombre="matplotlib",
            motivo="genera las figuras en formato vectorial desde el paquete",
            modulo="matplotlib",
            instalacion={"Windows": "pip install matplotlib",
                         "Linux": "pip install matplotlib",
                         "Darwin": "pip install matplotlib"},
        ),
        Dependencia(
            nombre="graphicx.sty",
            motivo="incluye la figura en el documento",
            paquete_latex="graphicx.sty",
            instalacion={"Windows": "miktex packages install graphics",
                         "Linux": "sudo apt install texlive-latex-recommended"},
        ),
    ],
}


def _visible_con(comando: str, path: str) -> bool:
    return shutil.which(comando, path=path) is not None


def revisar(grupos: list[str], path_heredado: str
            ) -> tuple[list[Dependencia], list[Dependencia], list[Dependencia]]:
    """Comprueba cada grupo. Sin repetir una dependencia compartida.

    Args:
        path_heredado: el PATH con que arranco el proceso, antes de releerlo del
            registro. Sirve para distinguir lo que esta instalado pero todavia
            no ve la terminal actual.

    Returns:
        (faltantes obligatorias, faltantes opcionales, presentes que la terminal
        actual aun no ve).
    """
    obligatorias: dict[str, Dependencia] = {}
    opcionales: dict[str, Dependencia] = {}
    tras_recarga: dict[str, Dependencia] = {}

    for grupo in grupos:
        for dep in DEPENDENCIAS[grupo]:
            presente = dep.presente()
            invisible = (presente and dep.comando is not None
                         and not _visible_con(dep.comando, path_heredado))
            if not presente:
                marca = "aviso" if dep.opcional else "FALTA"
            elif invisible:
                marca = "PATH "
            else:
                marca = "OK   "
            print(f"  [{marca}] {dep.nombre:<16} {dep.motivo}")

            if not presente:
                destino = opcionales if dep.opcional else obligatorias
                destino[dep.nombre] = dep
            elif invisible:
                tras_recarga[dep.nombre] = dep

    return (list(obligatorias.values()), list(opcionales.values()),
            list(tras_recarga.values()))


def _recargar_path() -> None:
    """Relee el PATH del registro de Windows tras una instalacion.

    El instalador actualiza el PATH del sistema y del usuario, pero el proceso
    en curso conserva el que heredo al arrancar: un ejecutable recien instalado
    sigue sin detectarse hasta reiniciar la terminal. Sin esto, una instalacion
    correcta se reporta como fallida.
    """
    if platform.system() != "Windows":
        return
    try:
        import winreg
    except ImportError:
        return

    claves = (
        (winreg.HKEY_LOCAL_MACHINE,
         r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment"),
        (winreg.HKEY_CURRENT_USER, "Environment"),
    )
    partes = []
    for raiz, subclave in claves:
        try:
            with winreg.OpenKey(raiz, subclave) as clave:
                valor, _ = winreg.QueryValueEx(clave, "Path")
                partes.append(valor)
        except OSError:
            continue
    if partes:
        os.environ["PATH"] = os.pathsep.join(partes)


def instalar(faltantes: list[Dependencia]) -> int:
    sistema = platform.system()
    fallos = 0
    for dep in faltantes:
        comando = dep.comando_instalacion()
        if comando is None or comando.startswith("#"):
            print(f"  [OMITIDA] {dep.nombre}: sin comando para {sistema}")
            fallos += 1
            continue
        print(f"\n  $ {comando}")
        proceso = subprocess.run(comando, shell=True)
        if proceso.returncode != 0:
            print(f"  [FALLA] {dep.nombre}: la instalacion devolvio "
                  f"{proceso.returncode}")
            fallos += 1
            continue

        # Una instalacion que deja la pieza sin detectar no esta terminada.
        _recargar_path()
        if dep.presente():
            print(f"  [OK   ] {dep.nombre} disponible")
        else:
            print(f"  [FALLA] {dep.nombre}: instalado pero sigue sin detectarse "
                  f"ni tras releer el PATH. Revisa la instalacion o reinicia "
                  f"la terminal.")
            fallos += 1
    return fallos


def main() -> int:
    analizador = argparse.ArgumentParser(
        description="Comprueba las dependencias externas de una capacidad.")
    analizador.add_argument("grupos", nargs="*", help="grupos a comprobar")
    analizador.add_argument("--todo", action="store_true",
                            help="comprueba todos los grupos")
    analizador.add_argument("--listar", action="store_true",
                            help="enumera los grupos declarados")
    analizador.add_argument("--instalar", action="store_true",
                            help="instala lo que falte; requiere autorizacion "
                                 "previa del usuario")
    args = analizador.parse_args()

    if args.listar:
        print("Grupos declarados:")
        for grupo, deps in DEPENDENCIAS.items():
            print(f"  {grupo:<14} {', '.join(d.nombre for d in deps)}")
        return 0

    grupos = list(DEPENDENCIAS) if args.todo else args.grupos
    if not grupos:
        analizador.error("indica al menos un grupo, o usa --todo o --listar")

    desconocidos = [g for g in grupos if g not in DEPENDENCIAS]
    if desconocidos:
        analizador.error(f"grupo desconocido: {', '.join(desconocidos)}. "
                         f"Declarados: {', '.join(DEPENDENCIAS)}")

    path_heredado = os.environ.get("PATH", "")
    _recargar_path()

    print(f"Preflight en {platform.system()} — grupos: {', '.join(grupos)}\n")
    faltantes, avisos, tras_recarga = revisar(grupos, path_heredado)

    if avisos:
        print("\nOpcionales ausentes (no bloquean):")
        for dep in avisos:
            print(f"  {dep.nombre}: {dep.comando_instalacion() or 'sin comando'}")

    if tras_recarga:
        nombres = ", ".join(dep.nombre for dep in tras_recarga)
        print(f"\nInstalado pero fuera del PATH de esta terminal: {nombres}.")
        print("  Se detecta al releer el registro, no en la sesion actual. "
              "Reinicia la terminal antes de invocarlo, o el comando fallara "
              "con 'no se reconoce' pese a estar instalado.")

    if not faltantes:
        print("\nTodo presente. Se puede arrancar.")
        return 0

    print(f"\nFaltan {len(faltantes)} dependencia(s):")
    for dep in faltantes:
        comando = dep.comando_instalacion() or "sin comando para este sistema"
        print(f"  {dep.nombre:<16} {comando}")

    if not args.instalar:
        print("\nNo se instalo nada. Repite con --instalar tras autorizarlo, "
              "o instala a mano con los comandos de arriba.")
        return 1

    print("\nInstalando:")
    fallos = instalar(faltantes)
    if fallos:
        print(f"\n{fallos} instalacion(es) sin completar.")
        return 1
    print("\nTodo presente tras la instalacion. Se puede arrancar.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

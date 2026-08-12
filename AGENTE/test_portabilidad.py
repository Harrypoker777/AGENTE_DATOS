#!/usr/bin/env python3
"""Prueba de portabilidad del perfil del agente.

Uso, desde la raiz del workspace:

    python AGENTE/test_portabilidad.py

Monta un proyecto sintetico de dominio distinto -- inferencia bayesiana en vez
del proyecto actual -- con los mismos invariantes (CONTEXTO/, PLAN-DESARROLLO/,
arquitectura-repo.txt), copia el perfil SIN EDITARLO y verifica que sigue siendo
valido. Ademas comprueba que no quedo vocabulario del proyecto de origen.

Es la prueba de la afirmacion central: el perfil es un modelo de agente
reutilizable, no la configuracion de un caso.

Sin dependencias externas. Codigo de salida 0 si el perfil es portable.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PERFIL = ["AGENTS.md", "CLAUDE.md", ".gemini", ".claude", "AGENTE", "SKILLS",
          "Guia-uso-agente"]

# Vocabulario del proyecto que hospeda el perfil hoy. Si alguno reaparece en los
# archivos del perfil, el modelo dejo de ser reutilizable.
JERGA_PROYECTO_ORIGEN = [
    "FEU", "arancel", "recalada", "Barquisimeto", "M/M/1", "Z_tr",
    "proyecto_or", "caso-estudio", "PuLP", "CBC", "lead time",
]

PLAN_SINTETICO = {
    "00-indice.md": """# Plan — Modelo jerarquico bayesiano de demanda

| # | Etapa | Archivo | Depende de |
|---|---|---|---|
| 0 | Scaffolding | 01-etapa-0-scaffolding.md | — |
| 1 | Datos y priors | 02-etapa-1-datos-y-priors.md | 0 |
| 2 | Modelo jerarquico | 03-etapa-2-modelo.md | 1 |
| 3 | Diagnostico de convergencia | 04-etapa-3-diagnostico.md | 2 |

Las etapas 1 a 3 son estrictamente secuenciales.

## Convenciones

Ningun hiperparametro se escribe como literal: todos viven en data/raw/.
Las semillas son parametros y el resultado reportado indica cual se uso.

## Riesgos

R-hat por debajo de 1,01 no garantiza convergencia si el ESS es bajo.
Una media posterior dentro de meta puede esconder una cola que no lo esta.
""",
    "01-etapa-0-scaffolding.md": "# Etapa 0 — Scaffolding\n\nArbol del repositorio y CI.\n",
    "02-etapa-1-datos-y-priors.md": "# Etapa 1 — Datos y priors\n\nCarga, validacion y priors.\n",
    "03-etapa-2-modelo.md": "# Etapa 2 — Modelo jerarquico\n\nDefinicion del modelo.\n",
    "04-etapa-3-diagnostico.md": "# Etapa 3 — Diagnostico\n\nR-hat, ESS, posterior predictive.\n",
}

BITACORA_SINTETICA = {
    "<nombre del proyecto>": "Modelo jerarquico bayesiano de demanda",
    "<área: optimización, inferencia bayesiana, series de tiempo, ML, pipeline…>":
        "Inferencia bayesiana",
    "<qué se resuelve, en dos o tres líneas: qué es dato y qué es decisión>":
        "Estimar la demanda por region con agrupamiento parcial. Las observaciones "
        "historicas son dato; los hiperparametros de los priors son decision de modelado.",
    "<técnicas que el plan obliga a usar>": "Modelo jerarquico, muestreo MCMC, "
        "diagnostico de convergencia y verificacion predictiva posterior",
    "<criterio cuantitativo de éxito declarado por la especificación>":
        "R-hat < 1,01 y ESS > 400 en todos los parametros; cobertura del intervalo "
        "al 90 % dentro de 3 puntos porcentuales",
    "REPOSITORIO-PROYECTO-<NOMBRE_PROYECTO>/": "REPOSITORIO-PROYECTO-DEMANDA/",
    "<comando>": "pip install -e \".[dev]\"",
    "<solver, muestreador, backend; y dónde se configura>":
        "Muestreador NUTS, configurado en sampling/config.py",
    "<archivo de CONTEXTO que manda cuando hay contradicción>":
        "CONTEXTO/especificacion-modelo.md",
    "<archivo y secciones del plan>": "PLAN-DESARROLLO/00-indice.md, convenciones y riesgos",
    "<qué etapas son estrictamente secuenciales y cuáles pueden solaparse, según el plan>":
        "Las etapas 1 a 3 son estrictamente secuenciales.",
    "<las que declare el plan, por métrica>": "R-hat ±0,005; ESS entero",
    "<discrepancias que el plan resolvió y que no se vuelven a discutir; «ninguna» si no hay>":
        "ninguna",
}

FILAS_ETAPAS = """| 0 | Scaffolding | arbol y CI | ⬜ | — |
| 1 | Datos y priors | carga, validacion, priors | ⬜ | — |
| 2 | Modelo jerarquico | definicion del modelo | ⬜ | — |
| 3 | Diagnostico | R-hat, ESS, PPC | ⬜ | — |"""

FILAS_REGLAS = """| Fijar la semilla dentro de una funcion | La semilla es un parametro; el reporte indica cual se uso |
| Declarar convergencia solo con R-hat | R-hat < 1,01 con ESS bajo no es convergencia. Reporta ambos |
| Reportar la media posterior sola | Acompanala del intervalo y de la fraccion fuera de meta |
| Escribir un hiperparametro como literal | Todos viven en data/raw/ y se sustituyen sin tocar codigo |"""


def montar_proyecto(destino: Path) -> None:
    """Crea un workspace de otro dominio con los invariantes del modelo."""
    for item in PERFIL:
        src, dst = RAIZ / item, destino / item
        shutil.copytree(src, dst) if src.is_dir() else shutil.copy2(src, dst)

    contexto = destino / "CONTEXTO"
    contexto.mkdir()
    shutil.copy2(RAIZ / "CONTEXTO/arquitectura-repo.txt", contexto)
    (contexto / "especificacion-modelo.md").write_text(
        "# Especificacion\n\nModelo jerarquico bayesiano de demanda por region.\n",
        encoding="utf-8")

    plan = destino / "PLAN-DESARROLLO"
    plan.mkdir()
    for nombre, texto in PLAN_SINTETICO.items():
        (plan / nombre).write_text(texto, encoding="utf-8")

    # La bitacora la produce el descubrimiento del agente a partir de la
    # plantilla; aqui se simula ese resultado.
    docs = destino / "REPOSITORIO-PROYECTO-DEMANDA" / "docs"
    docs.mkdir(parents=True)
    texto = (RAIZ / "AGENTE/plantilla-bitacora.md").read_text(encoding="utf-8")
    for marcador, valor in BITACORA_SINTETICA.items():
        texto = texto.replace(marcador, valor)
    texto = texto.replace("| 0 | <título de la etapa> | <actividades o entregables> | ⬜ | — |",
                          FILAS_ETAPAS)
    texto = texto.replace(
        "| <error silencioso que el plan advierte> | <la formulación o el procedimiento correcto> |",
        FILAS_REGLAS)
    (docs / "bitacora_desarrollo.md").write_text(texto, encoding="utf-8")


def correr_validador(raiz: Path) -> tuple[int, str]:
    proceso = subprocess.run(
        [sys.executable, str(raiz / "AGENTE" / "validar_configuracion.py")],
        capture_output=True, text=True, encoding="utf-8", cwd=raiz,
    )
    return proceso.returncode, proceso.stdout + proceso.stderr


def check_sin_jerga_de_origen() -> list[str]:
    fallos = []
    archivos = [RAIZ / "AGENTS.md", RAIZ / "CLAUDE.md",
                *sorted((RAIZ / "AGENTE").glob("*.md")),
                *sorted((RAIZ / "SKILLS").glob("*.md")),
                *sorted((RAIZ / ".claude" / "skills").glob("*/SKILL.md"))]
    for ruta in archivos:
        texto = ruta.read_text(encoding="utf-8")
        for termino in JERGA_PROYECTO_ORIGEN:
            for numero, linea in enumerate(texto.splitlines(), start=1):
                if re.search(re.escape(termino), linea, flags=re.IGNORECASE):
                    rel = ruta.relative_to(RAIZ).as_posix()
                    fallos.append(f"{rel}:{numero}: jerga del proyecto de origen -> {termino!r}")
    return fallos


def main() -> int:
    fallos = 0

    jerga = check_sin_jerga_de_origen()
    if jerga:
        print("[FALLA] el perfil conserva vocabulario del proyecto de origen")
        for f in jerga:
            print(f"        - {f}")
        fallos += len(jerga)
    else:
        print("[OK  ] el perfil no conserva vocabulario del proyecto de origen")

    with tempfile.TemporaryDirectory() as tmp:
        destino = Path(tmp) / "proyecto-bayesiano"
        destino.mkdir()
        montar_proyecto(destino)
        codigo, salida = correr_validador(destino)
        if codigo == 0:
            print("[OK  ] el perfil sin editar es valido en un proyecto de otro dominio")
        else:
            print("[FALLA] el perfil no es portable a otro dominio")
            print(salida)
            fallos += 1

    print()
    if fallos:
        print(f"{fallos} problema(s) de portabilidad.")
        return 1
    print("El perfil es portable: mismo modelo de agente, proyecto distinto.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

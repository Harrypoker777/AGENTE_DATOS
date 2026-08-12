#!/usr/bin/env python3
"""Calcula los pesos de las carteras de referencia desde supuestos declarados.

Uso, desde la raiz del workspace:

    python SKILLS/scripts/carteras_base.py

Las cifras de SKILLS/referencias/carteras-base.md salen de aqui: ninguna se
escribe a mano. Cambiar un supuesto de volatilidad y volver a correr regenera
los pesos, que es la prueba de que el documento no lleva numeros transcritos.

Los supuestos son volatilidades anualizadas de largo plazo, NO estimaciones
sobre datos recientes. Antes de usar cualquier cartera hay que reestimarlos con
la serie extraida, que es lo que hace la skill de trading algoritmico.

Solo biblioteca estandar.
"""

from __future__ import annotations

from dataclasses import dataclass

TOPE_POR_ACTIVO = 0.25          # ningun activo pasa del 25 % del capital


@dataclass(frozen=True)
class Activo:
    """Un instrumento del universo.

    Attributes:
        ticker: identificador del instrumento cotizado.
        nombre: descripcion corta.
        clase: acciones | bonos | materias | cripto.
        vol_anual: volatilidad anualizada supuesta, en fraccion (0,16 = 16 %).
    """

    ticker: str
    nombre: str
    clase: str
    vol_anual: float


UNIVERSO = [
    Activo("VTI", "Renta variable EE. UU. total", "acciones", 0.16),
    Activo("QQQ", "Tecnologia de gran capitalizacion", "acciones", 0.22),
    Activo("VWO", "Renta variable emergente", "acciones", 0.20),
    Activo("TLT", "Tesoro EE. UU. largo plazo", "bonos", 0.14),
    Activo("TIP", "Tesoro indexado a inflacion", "bonos", 0.06),
    Activo("GLD", "Oro fisico", "materias", 0.15),
    Activo("DBC", "Materias primas amplio", "materias", 0.15),
    Activo("SLV", "Plata fisica", "materias", 0.28),
    Activo("BTC", "Bitcoin", "cripto", 0.65),
    Activo("ETH", "Ethereum", "cripto", 0.80),
]

# Fraccion del RIESGO total, no del capital, que se asigna a cada clase.
PRESUPUESTO_DE_RIESGO = {
    "acciones": 0.40,
    "bonos": 0.20,
    "materias": 0.25,
    "cripto": 0.15,
}


def normalizar(pesos: dict[str, float]) -> dict[str, float]:
    total = sum(pesos.values())
    return {k: v / total for k, v in pesos.items()}


def aplicar_tope(pesos: dict[str, float], tope: float) -> dict[str, float]:
    """Recorta al tope y reparte el exceso entre el resto, proporcionalmente.

    Sin tope, la volatilidad inversa concentra el capital en el activo de menor
    volatilidad estimada, que suele ser tambien el peor estimado.
    """
    ajustados = dict(pesos)
    for _ in range(10):
        excedidos = {k: v for k, v in ajustados.items() if v > tope + 1e-9}
        if not excedidos:
            break
        exceso = sum(v - tope for v in excedidos.values())
        libres = {k: v for k, v in ajustados.items() if k not in excedidos}
        base = sum(libres.values())
        for k in excedidos:
            ajustados[k] = tope
        for k, v in libres.items():
            ajustados[k] = v + exceso * (v / base)
    return ajustados


def volatilidad_inversa(activos: list[Activo]) -> dict[str, float]:
    return normalizar({a.ticker: 1.0 / a.vol_anual for a in activos})


def cartera_paridad_de_riesgo() -> dict[str, float]:
    """A — volatilidad inversa sobre todo el universo, con tope por activo.

    Es la aproximacion a paridad de riesgo que ignora las correlaciones. Se
    declara asi: la paridad de riesgo exacta necesita la matriz de covarianzas,
    y estimarla sobre pocos datos introduce mas error del que corrige.
    """
    return aplicar_tope(volatilidad_inversa(UNIVERSO), TOPE_POR_ACTIVO)


def cartera_presupuesto_por_clase() -> dict[str, float]:
    """B — presupuesto de riesgo por clase, volatilidad inversa dentro de cada una."""
    pesos: dict[str, float] = {}
    for clase, presupuesto in PRESUPUESTO_DE_RIESGO.items():
        de_la_clase = [a for a in UNIVERSO if a.clase == clase]
        dentro = volatilidad_inversa(de_la_clase)
        vol_clase = sum(dentro[a.ticker] * a.vol_anual for a in de_la_clase)
        capital_clase = presupuesto / vol_clase
        for a in de_la_clase:
            pesos[a.ticker] = capital_clase * dentro[a.ticker]
    return aplicar_tope(normalizar(pesos), TOPE_POR_ACTIVO)


def volatilidad_de_cartera(pesos: dict[str, float]) -> float:
    """Cota superior: suma ponderada de volatilidades, sin diversificacion.

    La volatilidad real sera menor porque los activos no se mueven juntos. Se
    reporta la cota, no una estimacion inventada: la real exige correlaciones.
    """
    por_ticker = {a.ticker: a.vol_anual for a in UNIVERSO}
    return sum(p * por_ticker[t] for t, p in pesos.items())


def tabla(nombre: str, pesos: dict[str, float]) -> None:
    print(f"\n### {nombre}\n")
    print("| Ticker | Instrumento | Clase | Vol. supuesta | Peso |")
    print("|---|---|---|---:|---:|")
    orden = sorted(UNIVERSO, key=lambda a: -pesos.get(a.ticker, 0))
    for a in orden:
        if a.ticker not in pesos:
            continue
        print(f"| `{a.ticker}` | {a.nombre} | {a.clase} | "
              f"{a.vol_anual:.0%} | **{pesos[a.ticker]:.1%}** |")
    print(f"\nSuma {sum(pesos.values()):.1%} · "
          f"activos {len(pesos)} · "
          f"cota superior de volatilidad {volatilidad_de_cartera(pesos):.1%}")
    por_clase: dict[str, float] = {}
    for a in UNIVERSO:
        if a.ticker in pesos:
            por_clase[a.clase] = por_clase.get(a.clase, 0) + pesos[a.ticker]
    reparto = " · ".join(f"{c} {p:.1%}" for c, p in sorted(por_clase.items()))
    print(f"Reparto por clase: {reparto}")


def main() -> int:
    print("Carteras de referencia, calculadas desde los supuestos declarados.")
    print(f"Tope por activo: {TOPE_POR_ACTIVO:.0%}")
    tabla("A — Paridad de riesgo por volatilidad inversa",
          cartera_paridad_de_riesgo())
    tabla("B — Presupuesto de riesgo por clase",
          cartera_presupuesto_por_clase())
    print("\nC — Momento con control de volatilidad: es una regla, no una lista "
          "fija.\n    Su cartera se calcula en cada rebalanceo sobre datos "
          "extraidos.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

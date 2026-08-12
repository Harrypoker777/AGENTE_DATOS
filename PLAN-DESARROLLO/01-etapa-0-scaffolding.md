# Etapa 0 — Scaffolding, entorno y contrato de estructura

**Objetivo:** dejar el repositorio en un estado donde cualquier script de corrección pueda importar `proyecto_or.models.transporte_asia_vzla` sin fricción, y donde `pytest` corra en verde con cero tests reales.

**Duración estimada:** 1 sesión corta.
**Depende de:** nada.
**Habilita:** todas las etapas.

---

## 0.1 Por qué esta etapa no es opcional

§10.1 del enunciado dice literalmente: *«Los nombres son parte del entregable: los scripts de corrección importan los módulos por ruta.»* Una estructura incorrecta hace fallar la evaluación aunque la matemática sea perfecta. Además, tres carpetas (`constraints/`, `solvers/`, `viz/`) se corrigen por existencia de su `__init__.py`, no por su contenido.

---

## 0.2 Decisión de ubicación

La carpeta `repo-caso-estudio/` ya existe en el workspace y está vacía. **Será la raíz del repositorio git**, con la estructura interna exacta de §10.1. No se crea una subcarpeta `proyecto-or/` adicional: eso duplicaría un nivel y rompería las rutas `src/proyecto_or/...` esperadas.

```
CURSO-MODELOS-OPTIMIZACION/
├── CONTEXTO/               # material fuente (no se toca)
├── PLAN-DESARROLLO/        # este plan
└── repo-caso-estudio/      # ← raíz del repo entregable
```

---

## 0.3 Tareas

### T0.1 — Crear el árbol de directorios

Crear exactamente las carpetas del árbol de [00-INDICE-Y-ARQUITECTURA.md](00-INDICE-Y-ARQUITECTURA.md) §3. Verificación: `data/raw/`, `data/processed/`, `src/proyecto_or/{data,models,constraints,solvers,viz}/`, `notebooks/`, `tests/`, `reportes/`, `docs/`, `.github/workflows/`.

### T0.2 — Sembrar los `__init__.py`

Seis archivos obligatorios:

```
src/proyecto_or/__init__.py
src/proyecto_or/data/__init__.py
src/proyecto_or/models/__init__.py
src/proyecto_or/constraints/__init__.py
src/proyecto_or/solvers/__init__.py
src/proyecto_or/viz/__init__.py
```

`src/proyecto_or/__init__.py` expone la versión y nada más. Los `__init__.py` de subpaquetes pueden reexportar la API pública de su módulo una vez que exista (etapas 1–8); en esta etapa quedan vacíos o con un docstring.

### T0.3 — `pyproject.toml`

Layout `src/`, por lo que la configuración de empaquetado debe declararlo explícitamente o el import fallará.

```toml
[project]
name = "proyecto-or"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = [
    "pulp>=2.8",
    "pandas>=2.0",
    "numpy>=1.26",
    "matplotlib>=3.8",
]

[project.optional-dependencies]
dev = ["pytest>=8.0", "pytest-cov", "jupyter", "nbconvert"]
reporte = ["python-docx", "reportlab"]

[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"

[tool.setuptools.packages.find]
where = ["src"]

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-q"
```

Instalación en modo editable: `pip install -e ".[dev]"`. Esto es lo que hace que `import proyecto_or` funcione desde `tests/` y desde `notebooks/` sin manipular `sys.path`.

> **Nota sobre el solver.** PuLP trae CBC empaquetado (`PULP_CBC_CMD`); no hace falta instalarlo aparte. Si el entorno de corrección usa otro solver, `solvers/config.py` (etapa 3) centraliza el cambio.

### T0.4 — `.gitignore`

Cubrir como mínimo: `__pycache__/`, `*.pyc`, `.pytest_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`, `.venv/`, `venv/`, `*.lp`, `*.mps`, `*.sol` (artefactos que CBC deja en el directorio de trabajo).

**No ignorar** `data/raw/` — los CSV de parámetros son parte del entregable. Sí puede ignorarse `data/processed/` si se regenera de forma determinista, pero es preferible versionar las salidas para que el reporte sea auditable.

### T0.5 — `LICENSE` y `README.md`

`LICENSE`: MIT es suficiente para un trabajo académico.

`README.md` mínimo verificable, que se completará en la etapa 10:

- Enunciado del problema en 5 líneas.
- Instalación (`pip install -e ".[dev]"`).
- Cómo reproducir el resultado base (`python -m proyecto_or.models.transporte_asia_vzla` o el notebook).
- Cómo correr los tests (`pytest`).
- Mapa de carpetas → entregable de §10.

### T0.6 — CI en `.github/workflows/ci.yml`

Un job que instale el paquete y ejecute `pytest`. En esta etapa el job pasa trivialmente; a partir de la etapa 1 se convierte en la red de seguridad del proyecto.

```yaml
name: ci
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - run: pip install -e ".[dev]"
      - run: pytest
```

### T0.7 — Test de humo de estructura

`tests/test_estructura.py`. Es el único test de esta etapa y protege contra el error más caro del proyecto:

- Los seis `__init__.py` existen.
- `import proyecto_or` funciona.
- Las carpetas `notebooks/`, `reportes/`, `docs/`, `data/raw/` existen en la raíz.

Cuando los módulos de §10.1 existan (etapas 2–6), ampliar este test para verificar que `proyecto_or.models.transporte_asia_vzla`, `.colas_puertos` e `.integrado_transporte_colas` son importables por su nombre exacto.

---

## 0.4 Criterios de aceptación

- [ ] `pip install -e ".[dev]"` termina sin error.
- [ ] `python -c "import proyecto_or; print(proyecto_or.__version__)"` imprime `0.1.0`.
- [ ] `pytest` corre en verde.
- [ ] El árbol coincide con §10.1 del enunciado, incluidos los `__init__.py` de `constraints/`, `solvers/` y `viz/`.
- [ ] `reportes/` está en la raíz, no dentro de `docs/`.

---

## 0.5 Errores frecuentes en esta etapa

| Error | Síntoma | Corrección |
|---|---|---|
| Olvidar `[tool.setuptools.packages.find] where = ["src"]` | `ModuleNotFoundError: proyecto_or` | declarar el layout `src/` |
| Anidar `proyecto-or/` dentro de `repo-caso-estudio/` | rutas de corrección no coinciden | usar `repo-caso-estudio/` como raíz |
| `constraints/` sin `__init__.py` | import silenciosamente roto en algunas versiones | crear los seis archivos |
| `reportes/` dentro de `docs/` | entregable no encontrado | mover a la raíz |

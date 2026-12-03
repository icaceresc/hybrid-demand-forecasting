"""Execute the six pipeline notebooks in order, headless.

Notebooks run with notebooks/ as working directory, so they read data/raw/ and write
data/processed/ and outputs/. Executed copies (with outputs) are saved to
outputs/executed_notebooks/; the notebooks under notebooks/ are left untouched.

Usage:
    uv run python scripts/run_pipeline.py                      # all notebooks
    uv run python scripts/run_pipeline.py --only 03 04         # a subset, by prefix
    uv run python scripts/run_pipeline.py --param maxiter=20   # override a parameter
"""

from __future__ import annotations

import argparse
import ast
import time
from pathlib import Path

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS = ROOT / "notebooks"
EXECUTED = ROOT / "outputs" / "executed_notebooks"


def inject_parameters(nb: nbformat.NotebookNode, params: dict[str, object]) -> None:
    """Insert a cell with overrides right after the cell tagged 'parameters' (papermill style)."""
    if not params:
        return
    code = "# Parámetros inyectados por scripts/run_pipeline.py\n" + "\n".join(
        f"{k} = {v!r}" for k, v in params.items())
    idx = next((i for i, c in enumerate(nb.cells) if "parameters" in c.get("metadata", {}).get("tags", [])), None)
    if idx is None:
        return
    nb.cells.insert(idx + 1, nbformat.v4.new_code_cell(code))


def parse_param(text: str) -> tuple[str, object]:
    key, _, raw = text.partition("=")
    try:
        value = ast.literal_eval(raw)
    except (ValueError, SyntaxError):
        value = raw
    return key.strip(), value


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--only", nargs="*", help="notebook prefixes to run, e.g. 01 02")
    parser.add_argument("--param", action="append", default=[], help="parameter override key=value")
    parser.add_argument("--timeout", type=int, default=7200, help="per-cell timeout in seconds")
    args = parser.parse_args()

    params = dict(parse_param(p) for p in args.param)
    EXECUTED.mkdir(parents=True, exist_ok=True)
    notebooks = sorted(NOTEBOOKS.glob("[0-9][0-9]_*.ipynb"))
    if args.only:
        notebooks = [p for p in notebooks if p.name[:2] in args.only]

    for path in notebooks:
        nb = nbformat.read(path, as_version=4)
        inject_parameters(nb, params)
        start = time.time()
        print(f"> {path.name} ...", flush=True)
        NotebookClient(nb, timeout=args.timeout, kernel_name="python3",
                       resources={"metadata": {"path": str(NOTEBOOKS)}}).execute()
        nbformat.write(nb, EXECUTED / path.name)
        print(f"  done in {time.time() - start:.0f}s -> {EXECUTED / path.name}", flush=True)


if __name__ == "__main__":
    main()

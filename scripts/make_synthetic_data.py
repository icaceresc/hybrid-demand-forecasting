"""Generate a small, fully synthetic dataset with the same layout as the private source data.

The real transactional data of the case-study company is confidential and is not part of
this repository. This script writes three dBase (.DBF) tables with the minimum columns the
pipeline reads, so every notebook can be executed end to end:

    VENTA.DBF    sales headers   (ID, FECHA_VEN)
    DVENTA.DBF   sales lines     (IDVENTA, CODI, CANTIDAD, PRE_VEN)
    in-f01.DBF   product master  (CODI, DES)

All values are random: product names are generic ("Synthetic product 001"), demand follows
simple trend / seasonal / noisy / intermittent patterns and a shock in April 2020 mimics the
pandemic. Numbers produced from this data are NOT the thesis results.

Usage:
    uv run python scripts/make_synthetic_data.py            # writes data/raw/
    uv run python scripts/make_synthetic_data.py --out DIR --products 30 --seed 42
"""

from __future__ import annotations

import argparse
import datetime as dt
import struct
from pathlib import Path

import numpy as np


# --------------------------------------------------------------------------------------
# Minimal dBase III writer (standard library only)
# --------------------------------------------------------------------------------------
def write_dbf(path: Path, fields: list[tuple[str, str, int, int]], records: list[tuple]) -> None:
    """Write a dBase III file. fields = [(name, type, length, decimals)], type in C/N/D."""
    record_len = 1 + sum(f[2] for f in fields)
    header_len = 32 + 32 * len(fields) + 1
    today = dt.date.today()
    with open(path, "wb") as fh:
        fh.write(struct.pack("<BBBBIHH20x", 0x03, today.year - 1900, today.month, today.day,
                             len(records), header_len, record_len))
        for name, ftype, length, decimals in fields:
            fh.write(struct.pack("<11sc4xBB14x", name.encode("ascii"), ftype.encode("ascii"),
                                 length, decimals))
        fh.write(b"\r")
        for rec in records:
            fh.write(b" ")
            for (name, ftype, length, decimals), value in zip(fields, rec):
                if ftype == "C":
                    raw = str(value).encode("latin-1")[:length].ljust(length)
                elif ftype == "N":
                    raw = (f"{value:.{decimals}f}" if decimals else f"{int(round(value))}")
                    raw = raw.encode("ascii").rjust(length)
                elif ftype == "D":
                    raw = value.strftime("%Y%m%d").encode("ascii")
                else:
                    raise ValueError(f"Unsupported field type {ftype}")
                if len(raw) != length:
                    raise ValueError(f"Value {value!r} does not fit field {name}")
                fh.write(raw)
        fh.write(b"\x1a")


# --------------------------------------------------------------------------------------
# Synthetic demand
# --------------------------------------------------------------------------------------
def monthly_demand(rng: np.random.Generator, months: np.ndarray, pattern: str) -> np.ndarray:
    t = np.arange(len(months), dtype=float)
    base = rng.uniform(20, 300)
    season = np.sin(2 * np.pi * (months.month.values - 1) / 12 + rng.uniform(0, 2 * np.pi))
    if pattern == "trend":
        mu = base * (1 + rng.uniform(-0.6, 1.2) * t / len(t)) + rng.normal(0, base * 0.08, len(t))
    elif pattern == "quadratic":
        c = rng.uniform(-1.5, 1.5)
        mu = base * (1 + c * ((t / len(t)) - 0.5) ** 2 * 4) + rng.normal(0, base * 0.10, len(t))
    elif pattern == "seasonal":
        mu = base * (1 + 0.5 * season) + rng.normal(0, base * 0.10, len(t))
    elif pattern == "regime":
        level = np.repeat(rng.uniform(0.4, 1.6, size=len(t) // 24 + 1), 24)[: len(t)]
        mu = base * level + rng.normal(0, base * 0.12, len(t))
    elif pattern == "noise":
        mu = base * rng.lognormal(0, 0.6, len(t))
    else:  # intermittent / slow mover
        mu = np.where(rng.random(len(t)) < 0.35, rng.uniform(1, 15, len(t)), 0)
    shock = np.where((months.year == 2020) & (months.month == 4), 0.4, 1.0)
    return np.clip(np.round(mu * shock), 0, None)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", default="data/raw", help="output directory (default: data/raw)")
    parser.add_argument("--products", type=int, default=30, help="number of products that sell")
    parser.add_argument("--catalog-extra", type=int, default=170, help="catalog items that never sell")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--start", default="2011-01")
    parser.add_argument("--end", default="2022-12")
    args = parser.parse_args()

    import pandas as pd  # imported here so --help works without the environment

    rng = np.random.default_rng(args.seed)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    months = pd.date_range(args.start, args.end, freq="MS")

    patterns = ["trend", "quadratic", "seasonal", "regime", "noise", "intermittent"]
    weights = [0.2, 0.1, 0.25, 0.15, 0.2, 0.1]

    catalog, headers, lines = [], [], []
    sale_id, line_id = 0, 0
    for p in range(1, args.products + args.catalog_extra + 1):
        code = f"{10000 + p}"
        catalog.append((code, f"SYNTHETIC PRODUCT {p:03d}"))
        if p > args.products:
            continue
        pattern = rng.choice(patterns, p=weights)
        start = rng.integers(0, 24) if rng.random() < 0.3 else 0  # some products launch later
        demand = monthly_demand(rng, months, pattern)
        demand[:start] = 0
        price = float(rng.choice([2500, 5000, 7500, 12000, 18000, 35000, 60000]))
        for month, qty in zip(months, demand):
            if qty <= 0:
                continue
            # split the month's demand into 1-4 invoices on random days
            n_tx = int(min(qty, rng.integers(1, 5)))
            parts = rng.multinomial(int(qty) - n_tx, [1 / n_tx] * n_tx) + 1
            for q in parts:
                sale_id += 1
                day = int(rng.integers(1, 28))
                headers.append((sale_id, dt.date(month.year, month.month, day)))
                line_id += 1
                lines.append((sale_id, code, float(q), price * rng.uniform(0.95, 1.05)))

    write_dbf(out / "VENTA.DBF", [("ID", "N", 10, 0), ("FECHA_VEN", "D", 8, 0)], headers)
    write_dbf(out / "DVENTA.DBF",
              [("IDVENTA", "N", 10, 0), ("CODI", "C", 10, 0), ("CANTIDAD", "N", 12, 2),
               ("PRE_VEN", "N", 14, 2)], lines)
    write_dbf(out / "in-f01.DBF", [("CODI", "C", 10, 0), ("DES", "C", 40, 0)], catalog)
    print(f"Synthetic data written to {out.resolve()}: {len(catalog)} catalog items, "
          f"{args.products} selling products, {len(headers)} sales, {len(lines)} lines.")


if __name__ == "__main__":
    main()

# Hybrid Demand Forecasting & Inventory Segmentation

<img src="docs/flags/gb.svg" width="20" alt="English"> **English** · <img src="docs/flags/py.svg" width="20" alt="Español"> [Español](README.es.md)

Which products of a hardware wholesaler can actually be forecast, and with which model? This thesis
answers that SKU by SKU: four model families compete on each product's monthly demand, judged by
out-of-sample **MASE** under rolling-origin cross-validation. The result is a decision framework that
plans purchases with a forecast where the data supports it and falls back to a reorder-point policy
where it does not.

![Key result: 792 of 2,115 relevant SKUs are forecastable; KNN wins 43.8% of them](docs/figures/key_result.png)

## Key results

Real data: 12 years (2011–2022) of sales transactions from a wholesale hardware distributor, 11,596
products in the catalog.

| | Units | Revenue |
|---|---:|---:|
| Relevant SKUs (sold in each of the last 4 years, volume filter) | 2,115 | 2,115 |
| SKUs with enough history for cross-validation | 1,044 | 1,048 |
| **Forecastable SKUs (MASE < 1)** | **792 (37.4%)** | **814 (38.5%)** |
| Winner: KNN / SARIMA / Linear / Quadratic | 347 / 214 / 198 / 33 | 350 / 196 / 225 / 43 |

- **37.4% of the relevant assortment is a "predictable core"**: a model beats the seasonal naïve
  forecast. The other 62.6% is dominated by noise, and a robust reactive policy (reorder point) is
  the better tool there.
- **No single model wins.** Adaptive KNN (43.8%) and seasonal SARIMA (27.0%) beat the linear
  projections that are common in practice, which supports a multi-model, per-SKU approach.
- The deliverable is a master list of forecastable products with the recommended model, MASE, bias
  and a risk ratio (RMSE/MAE) for each one.

Aggregate tables: [`results/summary/`](results/summary/). Thesis figures:
[`results/tesis_graficos_individuales/`](results/tesis_graficos_individuales/). Case studies with
anonymized products on a relative scale: [`results/casos_de_estudio/`](results/casos_de_estudio/).

## Method

CRISP-DM pipeline in six notebooks (code and comments in Spanish), backed by
[`utils/utils.py`](utils/utils.py):

| Notebook | Step |
|---|---|
| [`01_Preprocesamiento`](notebooks/01_Preprocesamiento.ipynb) | Join sales headers, sales lines and product master; aggregate to monthly units and revenue per SKU |
| [`02_Analisis_y_Filtrado`](notebooks/02_Analisis_y_Filtrado.ipynb) | Relevance funnel (48-month window, volume and dispersion filters), pandemic cut-off (Feb 2020), per-SKU IQR outlier filter; 8 dataset variants per target |
| [`03_Modelado`](notebooks/03_Modelado.ipynb) | Linear, quadratic, KNN and SARIMA (`pmdarima.auto_arima`, m = 12) per SKU; `TimeSeriesSplit` with up to 3 folds of 12 months; R², MAE, RMSE, MASE, ME |
| [`04_Analisis_de_Resultados`](notebooks/04_Analisis_de_Resultados.ipynb) | Winner per SKU by lowest mean CV MASE, forecastability rate, bias and risk diagnostics, thesis figures |
| [`05_Analisis_Casos_de_Estudio`](notebooks/05_Analisis_Casos_de_Estudio.ipynb) | Visual audit of successful and failed cases |
| [`06_Entregable`](notebooks/06_Entregable.ipynb) | Master list of forecastable products (Excel) |

The dataset used for the headline results is `F_48_NP`: IQR-filtered, last 48 months, pandemic
months excluded. MASE is scaled by the in-sample seasonal naïve error (m = 12), so MASE < 1 means the
model beats "same month last year".

## Reproduce

Requirements: [uv](https://docs.astral.sh/uv/). uv installs Python 3.12 and the exact versions in
[`uv.lock`](uv.lock), the same ones the thesis was run with.

```bash
git clone https://github.com/icaceresc/tesis-prediccion-demanda.git
cd tesis-prediccion-demanda
uv sync                                         # create .venv from uv.lock
uv run python scripts/make_synthetic_data.py    # synthetic data in data/raw/
uv run python scripts/run_pipeline.py           # run notebooks 01-06 headless
```

Executed notebooks go to `outputs/executed_notebooks/`, tables and figures to `outputs/`. To work
interactively instead: `uv run jupyter lab` and open `notebooks/`.

**About the data.** The company's data is confidential and is not in this repository. The script
generates a small synthetic dataset (30 selling products, 2011–2022) with the same table layout, so the whole
pipeline runs end to end, but **its numbers are not the thesis results**. The thesis results come from
the real data and are kept in [`results/`](results/). With access to the real export, put the three
`.DBF` tables in `data/raw/` and run the same commands without the synthetic data step.

Runtime on a laptop with the synthetic data: about RUNTIME_PLACEHOLDER, most of it SARIMA in notebook
03.

Regenerate the README figure and the social preview from `results/summary/`:
`uv run python scripts/make_figures.py`.

## Repository structure

```text
notebooks/      the six pipeline notebooks (outputs cleared)
utils/          loading, filtering, modelling and plotting functions
scripts/        synthetic data, headless pipeline runner, README figures
results/        thesis results: aggregate tables, figures, anonymized case studies
docs/figures/   README figure and social preview
```

## Citation

```bibtex
@thesis{caceres2025hybrid,
  author = {Cáceres Candia, Ignacio Isaias},
  title  = {Diseño de un Marco de Decisión Logística mediante Pronóstico Híbrido y Segmentación de
            Inventario: Caso de Estudio en el Sector de Distribución Ferretero},
  school = {Universidad Paraguayo Alemana},
  type   = {Undergraduate thesis, Industrial Engineering},
  year   = {2025},
  address = {San Lorenzo, Paraguay}
}
```

Machine-readable metadata: [`CITATION.cff`](CITATION.cff). Related paper (CACIC 2025):
[transactional-demand-models](https://github.com/icaceresc/transactional-demand-models).

## License

[MIT](LICENSE) for the code. The source data belongs to the case-study company and is not distributed.

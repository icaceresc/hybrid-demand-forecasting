# Pronóstico Híbrido de Demanda y Segmentación de Inventario

<img src="docs/flags/gb.svg" width="20" alt="English"> [English](README.md) · <img src="docs/flags/py.svg" width="20" alt="Español"> **Español**

¿Qué productos de un distribuidor ferretero mayorista se pueden pronosticar de verdad, y con qué
modelo? Esta tesis lo responde SKU por SKU: cuatro familias de modelos compiten sobre la demanda
mensual de cada producto y se evalúan con el **MASE** fuera de muestra bajo validación cruzada de
origen rodante. El resultado es un marco de decisión que planifica las compras con un pronóstico donde
los datos lo permiten y usa una política de punto de reorden donde no.

![Resultado principal: 792 de 2.115 SKUs relevantes son pronosticables; KNN gana el 43,8 %](docs/figures/key_result.png)

## Resultados principales

Datos reales: 12 años (2011–2022) de transacciones de venta de un distribuidor ferretero mayorista,
11.596 productos en el catálogo.

| | Unidades | Monto (Gs.) |
|---|---:|---:|
| SKUs relevantes (vendidos en cada uno de los últimos 4 años, filtro de volumen) | 2.115 | 2.115 |
| SKUs con historia suficiente para validación cruzada | 1.044 | 1.048 |
| **SKUs pronosticables (MASE < 1)** | **792 (37,4 %)** | **814 (38,5 %)** |
| Ganador: KNN / SARIMA / Lineal / Cuadrático | 347 / 214 / 198 / 33 | 350 / 196 / 225 / 43 |

- **El 37,4 % del surtido relevante es un "núcleo predecible"**: algún modelo supera al pronóstico
  ingenuo estacional. El 62,6 % restante está dominado por el ruido y ahí conviene una política
  reactiva robusta (punto de reorden).
- **Ningún modelo gana siempre.** KNN (43,8 %) y SARIMA (27,0 %) superan a las proyecciones lineales
  habituales en la práctica, lo que respalda un enfoque multimodelo por SKU.
- El entregable es una lista maestra de productos pronosticables con el modelo recomendado, el MASE,
  el sesgo y un ratio de riesgo (RMSE/MAE) para cada uno.

Tablas agregadas: [`results/summary/`](results/summary/). Figuras de la tesis:
[`results/tesis_graficos_individuales/`](results/tesis_graficos_individuales/). Casos de estudio con
productos anonimizados y en escala relativa: [`results/casos_de_estudio/`](results/casos_de_estudio/).

## Método

Pipeline CRISP-DM en seis notebooks, apoyado en [`utils/utils.py`](utils/utils.py):

| Notebook | Etapa |
|---|---|
| [`01_Preprocesamiento`](notebooks/01_Preprocesamiento.ipynb) | Une cabecera de ventas, detalle de ventas y maestro de productos; agrega unidades y monto por SKU y mes |
| [`02_Analisis_y_Filtrado`](notebooks/02_Analisis_y_Filtrado.ipynb) | Embudo de relevancia (ventana de 48 meses, filtros de volumen y dispersión), corte por pandemia (feb 2020), filtro IQR por SKU; 8 variantes de dataset por objetivo |
| [`03_Modelado`](notebooks/03_Modelado.ipynb) | Lineal, cuadrático, KNN y SARIMA (`pmdarima.auto_arima`, m = 12) por SKU; `TimeSeriesSplit` con hasta 3 folds de 12 meses; R², MAE, RMSE, MASE, ME |
| [`04_Analisis_de_Resultados`](notebooks/04_Analisis_de_Resultados.ipynb) | Ganador por SKU según el menor MASE medio de CV, tasa de previsibilidad, diagnóstico de sesgo y riesgo, figuras de la tesis |
| [`05_Analisis_Casos_de_Estudio`](notebooks/05_Analisis_Casos_de_Estudio.ipynb) | Auditoría visual de casos de éxito y de fallo |
| [`06_Entregable`](notebooks/06_Entregable.ipynb) | Lista maestra de productos predecibles (Excel) |

El dataset de los resultados principales es `F_48_NP`: con filtro IQR, últimos 48 meses y sin los
meses de pandemia. El MASE se escala con el error del ingenuo estacional dentro de la muestra
(m = 12): MASE < 1 significa que el modelo le gana a "el mismo mes del año anterior".

## Cómo reproducir

Requisito: [uv](https://docs.astral.sh/uv/). uv instala Python 3.12 y las versiones exactas de
[`uv.lock`](uv.lock), las mismas con las que se corrió la tesis.

```bash
git clone https://github.com/icaceresc/tesis-prediccion-demanda.git
cd tesis-prediccion-demanda
uv sync                                         # crea .venv desde uv.lock
uv run python scripts/make_synthetic_data.py    # datos sintéticos en data/raw/
uv run python scripts/run_pipeline.py           # ejecuta los notebooks 01-06 sin interfaz
```

Los notebooks ejecutados quedan en `outputs/executed_notebooks/` y las tablas y figuras en
`outputs/`. Para trabajar de forma interactiva: `uv run jupyter lab` y abrir `notebooks/`.

**Sobre los datos.** Los datos de la empresa son confidenciales y no están en este repositorio. El
script genera un dataset sintético chico (30 productos con ventas, 2011–2022) con la misma estructura de tablas,
así todo el pipeline corre de punta a punta, pero **sus números no son los de la tesis**. Los
resultados de la tesis salen de los datos reales y están en [`results/`](results/). Con acceso a la
exportación real, poné las tres tablas `.DBF` en `data/raw/` y corré los mismos comandos sin el paso de
datos sintéticos.

Tiempo en una notebook con los datos sintéticos: unos RUNTIME_PLACEHOLDER, casi todo SARIMA en el
notebook 03.

Para regenerar la figura del README y la imagen para redes desde `results/summary/`:
`uv run python scripts/make_figures.py`.

## Estructura

```text
notebooks/      los seis notebooks del pipeline (sin salidas)
utils/          funciones de carga, filtrado, modelado y gráficos
scripts/        datos sintéticos, ejecución sin interfaz, figuras del README
results/        resultados de la tesis: tablas agregadas, figuras, casos anonimizados
docs/figures/   figura del README e imagen para redes
```

## Cita

Ver la entrada BibTeX en el [README en inglés](README.md#citation) o [`CITATION.cff`](CITATION.cff).
Paper relacionado (CACIC 2025):
[transactional-demand-models](https://github.com/icaceresc/transactional-demand-models).

## Licencia

[MIT](LICENSE) para el código. Los datos de origen pertenecen a la empresa del caso de estudio y no se
distribuyen.

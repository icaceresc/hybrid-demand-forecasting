# Mission: academic-repos (thesis repository to showcase quality)

Objective: make this public repository understandable in a minute, reproducible with uv, and free
of identifiable client data, without changing the thesis method or results.

status: completed
commits: authorized

## Steps

- [x] Privacy audit of tree and history: no raw data files or client name; per-SKU sales figures, a monthly revenue figure and notebook outputs were exposed and reported (decision: remove, anonymize, replace history)
- [x] Remove per-SKU case-study figures and the revenue series figure; clear all notebook outputs: git grep over the final tree finds no product names or internal codes
- [x] Regenerate the 7 directed case studies per target anonymized (SKU A-G, relative scale) from the real data kept outside the repo: MASE values identical to the original figures
- [x] uv project: pyproject.toml pinned to the thesis environment versions, uv.lock, .python-version 3.12; requirements.txt removed
- [x] Synthetic data generator and headless runner; portable notebook paths and imports; parameterized, anonymized case selection
- [x] README (English) and README.es.md, CITATION.cff (validated with cffconvert), key result figure and 1280x640 social preview from results/summary
- [x] Clean-clone reproduction: uv sync, synthetic data, notebooks 01-06 executed in 15 min, figures regenerate identical
- [x] Change branch pushed and pull request opened for review
- [x] Single-commit history prepared from this tree and verified free of the removed content

Publication under the owner's GO follows this commit: main replaced by the single-commit history,
repository renamed to hybrid-demand-forecasting, description, topics, release and social preview.
A request to GitHub Support to purge the old commits from its caches stays with the owner.

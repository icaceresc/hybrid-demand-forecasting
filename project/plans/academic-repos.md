# Mission: academic-repos (thesis repository to showcase quality)

Objective: make this public repository understandable in a minute, reproducible with uv, and free
of identifiable client data, without changing the thesis method or results.

status: active
commits: authorized

Authorizations recorded in the job packet: local change branches and commits, push of the change
branch and a pull request (no merge). Not authorized without the owner's GO: merge to main, force-push,
rename, description, topics, visibility, social preview upload.

## Steps

- [x] Privacy audit of tree and history: no raw data files or client name in tree or history; per-SKU sales figures, monthly revenue figure and notebook outputs were exposed (reported at Gate 0; decision: remove, anonymize, keep history until GO)
- [x] Remove per-SKU case-study figures and the revenue series figure; clear all notebook outputs
- [x] Regenerate the 7 directed case studies per target anonymized (SKU A-G, relative scale) from the real data kept outside the repo
- [x] uv project: pyproject.toml with the versions of the thesis environment, uv.lock, .python-version; requirements.txt removed
- [x] Synthetic data generator (scripts/make_synthetic_data.py) and headless runner (scripts/run_pipeline.py); notebook paths and imports made portable
- [x] README (English) and README.es.md, CITATION.cff, key result figure and 1280x640 social preview from results/summary
- [ ] Full pipeline run on synthetic data from a clean clone (notebooks 01-06)
- [ ] Commit, push change branch, open pull request
- [ ] Prepare local clean-main branch (single commit, final tree) and verify no sensitive content in its history

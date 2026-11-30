# Installation and user guide

## Run on Windows

1. Extract the complete project ZIP.
2. Install Python 3.12 for your platform if needed. From PowerShell in the extracted project folder, run:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Open http://127.0.0.1:8765 in a browser. Keep the terminal open. Once the environment is installed, `Start-Local.cmd` starts the workbench and opens the default browser. Stop it with Ctrl+C.

## Run on macOS or Linux

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
```

If port 8765 is busy, add `--port 8766` and open the matching address. Browser databases are specific to the address and port. After dependencies are installed, local operation requires no network.

## Use the workbench

- **Single simulation** updates the model and spectrum when a geometry input changes. The first-exciton number is the center of the 1S transition and can differ from the strongest absorption in the chart. Save to keep a run in this browser. Export the full 330–1000 nm grid as CSV or the plotted graph as SVG.
- **Batch simulation** accepts 1–1,000 geometries per run. For example, leave Count at 1,000 and the random seed blank. Click **Run batch** twice, waiting for the first run to finish. Each run draws a new seed, computes fresh spectra and adds new geometries to the same database. The completion message gives the seed and how many records were added. **Export this batch (JSON)** downloads just the latest run, including its seed in every random record. To reproduce a random batch, use its seed and the same material order, model, bounds and count. Systematic sampling uses a grid. Completed rows are saved while the batch runs and remain available if you stop it.
- **Simulation database** supports case-insensitive ID, material and model search, material filtering, column sorting, individual spectra inspection and full or selected JSON export. Identical calculations share an ID in the database. Different browsers and origins maintain separate IndexedDB stores. Export before clearing browser storage.
- **Validation** gives the publication-held-out errors and plots. The Chen et al. curves are digitizations with relative intensities.

## Reproduce the results

```bash
python -m unittest discover -s tests -v
python -m batch --count 1000 --seed 2026 --output data/synthetic-cdse-cds.zip
python -m pip install -r requirements-research.txt
python validate.py
python make_report.py
```

The only fitted optical parameter is the fixed Stokes shift. Recompute it from the Jia et al. development peaks as `1239.841984 * (1/585 - 1/603)` eV. The digitization CSV is bundled. To repeat the extraction, download the 714 × 271 [source JPEG](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/02b8/3677691/b6335c44116e/nihms467025f1.jpg) and run `python digitize.py PATH_TO_JPEG`. See `docs/sources.md` for full attribution.

## Optional public hosting

The intended free service is Render configured by `render.yaml`. Once authorized, add the extracted source to a new GitHub repository, connect the repository to Render, create a Blueprint and verify that the selected instance is Free. The build runs `pip install -r requirements.txt`. The service runs `python app.py --host 0.0.0.0`, using Render's PORT environment variable and `/health`. After deploy, open the assigned URL, run two different sliders, generate a batch and check its export. The managed service has cold starts and an ephemeral server filesystem. Browser records are origin-local. Deployment was prepared and tested through the same local entry point.

The official [free tier limits](https://render.com/docs/free) include idle spin-down and a monthly allowance of 750 instance-hours. Community Cloud supports Streamlit, which would require changing the app interface. GitHub Pages serves static files, while this application runs SciPy computations in a Python process.

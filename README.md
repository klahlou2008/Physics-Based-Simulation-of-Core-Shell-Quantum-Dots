# Physics-Based Simulation of Core–Shell Quantum Dots

A local optical spectroscopy workbench built for the Iterate phase of a TKS nanotechnology project. It calculates electronic and optical energies from core/shell geometry, generates numerical spectra, and records the data needed to reproduce each simulation.

[Screenshot from the initial workbench release](results/workbench.png)

## Start locally

Use Python 3.12. From the extracted project's folder, install `requirements.txt` and run `python app.py`. Open http://127.0.0.1:8765. The [installation guide](docs/USER_GUIDE.md) has complete Windows, macOS and Linux commands. Windows users with the documented virtual environment can double-click `Start-Local.cmd`.

## Workbench

- Choose a core radius, core material, shell thickness and shell material. Drag either slider to update the physical solver and the scaled cross-section.
- Select the fixed or radius-dependent conduction-band offset. Inspect the confined gap, first-exciton absorption center and the PL peak.
- Generate up to 1,000 structures per run, as often as needed. Click **Run batch** again with the random seed blank to sample new structures. Each run adds distinct results to the same database and can be exported separately. Search, sort and filter saved results in a browser-local database. Export graphs as SVG, individual numerical spectra as CSV and one or more complete records as JSON.
- Inspect the measured-vs-predicted peaks and spectra in **Validation**. The included 1,000-configuration archive stores both spectra in NumPy format, with CSV and JSONL metadata.

Example. On the default 1.4 nm CdSe core with a 0.85 nm CdS shell, the radius-dependent model predicts the first absorption feature near 576 nm and PL near 593 nm. The corresponding sample S3 reports 576 and 590 nm.

## Evidence

| Same five CdSe/CdS holdout samples | Absorption MAPE | PL MAPE |
| --- | ---: | ---: |
| Fixed conduction offset | 3.09% | 2.52% |
| Radius-dependent offset | 0.18% | 0.49% |

The radius-dependent model improves both peak metrics in one same-core CdSe/CdS ensemble series. The fixed model is more accurate on a separate 2.2 nm-core transfer sample and is the application default. Geometry sensitivity is much larger than the smallest peak residuals. Both CdSe/ZnS and ZnSe/ZnS are exploratory. Absorption curves represent selected bound transitions, and emission uses one phenomenologically broadened line. There is no claim of single-dot line-shape, absolute intensity or quantum-yield prediction.

The baseline reconstructs a finite-barrier effective-mass model and checks a published 1S result against García-Santamaría et al. Its first-order spherical Coulomb treatment simplifies the original interface physics. The controlled extension changes only the electron band offset using independent literature values. See the [scientific report](docs/Scientific_Report.pdf), [source register](docs/sources.md) and [data dictionary](docs/DATA.md) for assumptions, residuals, benchmark and provenance.

## Example dataset

The GitHub copy contains the 1,000-simulation example in 13 parts. Run `python data/restore_example.py` once from the project folder to create `data/synthetic-cdse-cds.zip`. The script verifies its SHA-256 checksum. You can run fresh batches in the app independently of this example.

## Reproduce

```sh
python -m unittest discover -s tests -v
python -m batch --count 1000 --seed 2026
python -m pip install -r requirements-research.txt
python validate.py
python make_report.py
```

The core uses Python, NumPy and SciPy. A local web interface runs the same solver used by the validation and batch pipeline. The implementation and written materials were produced with AI assistance. The `render.yaml` file prepares a free deployment on Render. The package is a local release. The project owner can apply an MIT license to original application code if they choose open-source release. Published scientific materials retain their respective rights.

[Article draft](docs/Medium_Article.md) · [Execution record](docs/RESEARCH_LOG.md)

# Data dictionary

`holdout.csv` contains the numerical facts extracted from Purcell-Milton et al. Table 1. Fields ending in `_nm` are nanometers. The reported diameter dispersions reflect variation across particle populations. Geometry is based on TEM, and shell thickness uses the difference of the mean particle and seed diameters.

`chen-figure1c.csv` contains digitized Chen et al. Fig. 1c data. Column x positions 169 and 269 correspond to 1.5 and 3.0 eV, with 0.015 eV per pixel. The script uses the red and blue masks for emission and absorption and the median selected row for each image column, with peak-tip pixels used near the steep red crest. Missing trace pixels are NaN. Intensities are measured relative to image row 109, clipped at zero, then divided by the largest extracted value per channel. Both curves remain on the original energy-derived wavelength positions. Digitization ambiguity of about two pixels corresponds to about ±9 nm near 610 nm. Experimental and simulated curves are independently normalized and left in absolute wavelength coordinates. Source image SHA-256 is `0863c5f82cc515eccbbe05391e946feb612f13b19d6162264111c0a28b32ff33`.

From a GitHub clone, run `python data/restore_example.py` from the project root to combine the 13 archive parts and verify the original checksum.

`synthetic-cdse-cds.zip` contains the configuration summary CSV, JSONL metadata, a manifest and 64-bit NumPy arrays. All arrays share the 671-point vacuum-wavelength grid, 330 to 1000 nm inclusive. Reflective intensity and absolute cross sections are outside scope. A row in the CSV corresponds to the same row in each spectra array and each line in the JSONL file. The same identity under the same model yields the same ID. The application exports equivalent full records using JSON. Individual CSV exports contain paired spectral vectors at each wavelength.

| Field | Meaning |
| --- | --- |
| `simulation_id` | SHA-256-derived ID of version, geometry and model |
| `core_material`, `shell_material` | Material symbols |
| `core_radius_nm`, `shell_thickness_nm` | Physical dimensions in nm |
| `electronic_gap_ev` | Bulk core gap plus independent carrier confinement energies |
| `optical_transition_ev`, `binding_ev` | Lowest optical transition and first-order binding energy |
| `absorption_peak_nm` | Center of the lowest modeled bright exciton |
| `emission_peak_nm` | Vacuum wavelength at the modeled emission line center |
| `absorption`, `emission` | Dimensionless normalized spectra on the common grid |
| `transitions` | Angular momentum, quantum numbers, transition energies and overlap-based strengths |
| `radial_probability` | Radial positions and ground-state probabilities per nm |
| `metadata` | Model version, parameter set, numerical settings and validation boundary |
| `sampling` | Sampling mode and seed, where applicable |

For a future Create model, use the synthetic data to test interpolation and pipeline correctness. Group neighboring geometries when splitting synthetic data. Keep entire experimental lots or publications separate to assess transfer. The bundled spectra span geometries beyond the five-sample peak evaluation. Treat this region as a simulator domain with unmeasured bias.

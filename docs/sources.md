# Sources and model selection

## Evidence used

| Source | Portion inspected | Role |
| --- | --- | --- |
| García-Santamaría et al. (2009), [Nano Letters](https://doi.org/10.1021/nl901681d), [supporting information](https://pstorage-acs-6854636.s3.amazonaws.com/4519576/nl901681d_si_001.pdf) | Supporting information, p. 3, Table S1 and Fig. S2a | CdSe/CdS fixed-offset mass and gap values and graphical 1S benchmark. Our spherical monopole approximation and matrix differ from the authors' detailed treatment. |
| Hoffman et al. (2021), [RSC Advances](https://doi.org/10.1039/D1RA07556J) | Methods and Fig. 3 discussion | Independently inferred conduction offsets of 0.18, 0.04 and 0 eV at core radii of 1.3, 2.0 and 2.6 nm. We use linear interpolation with end clamping, keeping the remaining parameters identical for a controlled ablation. The original fit targeted radiative rates. Ligand-barrier proxies are 3.04 eV for electrons and 2.66 eV for holes relative to CdSe. |
| Jia et al. (2016), [Chemical Science](https://doi.org/10.1039/C6SC00192K) | Characterization and Fig. 1 caption | Optical-only development source. The 4.7 ML sample has tabulated-in-text peaks at 585 and 603 nm. Their separation in energy sets a common 63 meV Stokes shift. |
| Purcell-Milton et al. (2017), [ACS Nano](https://doi.org/10.1021/acsnano.7b04199) | Organic-phase characterization, Table 1 | Five independent ensemble peak pairs for S1–S5. CdSe seed diameter is 2.8 ± 0.4 nm by TEM. Shell thickness is half the difference between ensemble total and seed diameters. Table values take precedence over rounded narrative values. Numerical peak and morphology facts only are included. |
| Chen et al. (2013), [Nature Materials](https://doi.org/10.1038/nmat3539), [full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC3677691/) | Figs. 1c and 2 and accompanying text | Transfer check at 2.2 nm core radius and reported 2.4 nm CdS thickness. The PL FWHM in the paper is 67.1 meV. The compact figure is a digitization source, with article copyright retained. Its image is excluded from this package. |
| [Liu et al., EMA supplement](https://apo.ansto.gov.au/server/api/core/bitstreams/101a1a87-d000-4325-9b33-5e1ca9107619/content) | Table S1 | Static screening proxies 9.6 for CdSe and 8.9 for ZnSe. Exploratory ZnSe/ZnS uses the table's bulk gaps, [001] heavy-hole and electron masses, and band alignment. |
| [Absorption spectra of CdSe–ZnS](https://www.tifr.res.in/~sangho10/Publications/14PEam-am.pdf) | Effective-mass input parameters at 297 K | Exploratory CdSe/ZnS shell masses, perpendicular heavy-hole mass and 0.7 conduction fraction of a 2.06 eV wurtzite gap difference. Use 1.442/0.618 eV offsets. |
| Mantashian et al. (2021), [Nanomaterials](https://doi.org/10.3390/nano11051274) | §§ 2–3, equations 4–7 | Supports calculating an absorption sum over broadened exciton transitions and treating PL and ensemble averaging independently. Its smooth confinement and detailed PL occupancy differ from this implementation. |

## Method and material selection

| Approach or system | Assessment |
| --- | --- |
| Finite-barrier spherical effective mass | Selected for transparent inputs, small tridiagonal eigenproblems, radial wavefunctions and a numerical benchmark. Supports discrete transitions and relative spectra. Resolution and exterior domain can be varied. |
| Multiband k·p | Captures valence mixing and fine-structure effects. Requires more phase-sensitive material and interface parameters and a larger solver, with too few independent spectra to distinguish uncertainty in parameters from added physics. |
| Atomistic tight binding | A credible route to strain and lattice geometry. The [2025 study](https://doi.org/10.3390/ma18020283) illustrates the cost of fitting and validating transferable parameters across materials. |
| DFT, TDDFT, electron–phonon spectra | Useful when atomistic geometry and ligands matter. [First-Principles Calculations of Luminescence Spectra of Real-Scale Quantum Dots](https://doi.org/10.1021/acsmaterialsau.1c00034) reports an InP/ZnSe single-dot PL comparison with specialized first-principles input. It is harder to reproduce over 1,000 independent geometries with commodity hardware. |
| CdSe/CdS | Selected for measured TEM geometry, both peaks, an available computed benchmark and complementary evidence on band alignment. |
| CdSe/ZnS, ZnSe/ZnS | Exploratory. Published shell parameters permit useful comparisons with CdSe/CdS. This project has no optical holdout for either pairing. |
| InP/ZnS, InP/ZnSe | Surface chemistry, strain and band alignment would require a dedicated calibration and independent geometry match. Excluded from the runnable model. |

## Other screened resources

- [Jang et al., Optics Communications](https://doi.org/10.1016/j.optcom.2024.130384) trained an inverse model from calculated layer spectra. The publisher abstract identifies synthetic data, so the paper provides context for Create rather than experimental validation.
- [AIP Advances 115316](https://doi.org/10.1063/5.0127546) is an inverse-design candidate from its title/index entry. The full article was unavailable during screening.
- [Zenodo 7709445](https://zenodo.org/records/7709445) and [Digital Discovery](https://doi.org/10.1039/D3DD00033H) describe core-only CdSe. Summary-table optical sizing would risk circular validation of the absorption peak.
- [Cambridge dataset](https://doi.org/10.17863/CAM.62754) contains single-dot spectra under plasmonic trap-state conditions. Its metadata are relevant to environmental sensitivity. It does not establish general spherical shell geometry paired with band-edge absorption.
- [Build article](https://medium.com/@klahlou2008/simulating-quantum-confinement-how-quantum-dot-size-changes-light-f084d27f6475) describes CdSe diameter controls and a simplified Brus model in Streamlit. The [Build repository](https://github.com/klahlou2008/Quantum-Dot-Size-Emission) was referenced for scope. Direct retrieval did not yield a source tree in this execution environment.

All calculated values and derived figures were produced for this project with AI assistance. The included scientific sources retain their own publication and data rights.

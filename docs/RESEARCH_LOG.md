# Experiment and execution record

| Milestone | Evidence | Decision |
| --- | --- | --- |
| Data screening | The organic-phase ACS Nano series supplies paired peaks plus TEM diameters. Jia supplies a separate measured Stokes separation. Chen supplies a distinct TEM geometry and a digitizable spectrum. | Exclude optical sizing from primary evaluation. Use the ACS Nano series as primary holdout and Chen as a report-only transfer check. |
| Method selection | Published CdSe/CdS masses, offsets and a calculated 1S curve are available from García-Santamaría et al. | Reconstruct the 1S branch with interface-aligned finite volumes and a screened first-order Coulomb term. Preserve the fixed version. |
| Numerical benchmark | The 1.5 nm core / 2 nm shell benchmark differs by about 0.005 eV from the graphical target. A uniform hard-wall sphere recovers its analytical ground state. | Treat replication as a numerical checkpoint for the one published branch and geometry. |
| Physical ablation | Test literature-based CBOs at 1.3, 2.0 and 2.6 nm while holding the hole offset and optical settings fixed. | Report the controlled change and its negative transfer result. |
| Model selection | Five same-core holdout samples favor the radius-dependent variant. One independently sized larger-core example favors the fixed offset for both channels. | Keep the fixed model as the general default and retain both options. |
| Convergence | The radius-offset sensitivity example changes by about 0.09 nm between 0.02 and 0.005 nm grid steps. | Use 0.02 nm maximum spacing for interactive and batch operation. |
| Dataset and app | CPU batch/archive round-trip verified for 1,000 configurations. Actual Chromium browser test covers live updates, navigation, downloads, persistence, sorting, both sampling modes and mobile overflow. | Include full arrays, quick-start commands, test evidence, screenshots and scientific outputs. |
| Handover | Private downloadable implementation, documentation and synthetic dataset. | Public deployment is pending user review. |

## Outstanding scientific scope

A complete model-to-model replication of exciton-exciton effects and interface polarization is outside this implementation. Additional independent core radii, repeat batches, raw spectral files and uniform measurement conditions would support stronger estimates of transfer and line shape. The figure overlays show one transfer sample. Primary holdout comparisons use the tabulated peaks. Numerical stability is tested through a hard-wall limit and convergence checks. Scientific accuracy is bounded by the effective-mass approximation and material inputs.

No synthesis recipes, external accounts or paid compute were required. The selected public hosting configuration is prepared but has not been built on the provider.

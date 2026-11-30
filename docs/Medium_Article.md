# What changes when you put a shell around a quantum dot?

In my Build project, a slider changed the diameter of a CdSe quantum dot and showed how the color changed. For Iterate, I gave the dot a second layer and asked a harder question. Can a physics model predict where a real core/shell particle absorbs and emits light from its geometry?

A quantum dot confines an electron and the vacancy it leaves behind, called a hole. When the electron and hole recombine, they can emit a photon. The size of the dot determines how tightly their wavefunctions fit. Adding a shell changes the energy landscape. In a CdSe/CdS dot, the electron can extend farther into the shell while the hole remains more concentrated near the core. That changes the transition energy and the degree of overlap between the two wavefunctions.

## From geometry to spectra

I built a simulation that solves for electron and hole states in a spherical core and shell. From those states, it calculates the lowest optical transition and several higher transitions. The absorption spectrum adds broadened lines weighted by the overlap of the electron and hole states. For photoluminescence, the model lets the carriers relax to the lowest transition and applies an energy shift measured on a separate sample.

I checked the fixed-offset model against one calculation published by García-Santamaría and colleagues. At a core radius of 1.5 nm and shell thickness of 2 nm, my calculation returned 2.155 eV. The published curve reads about 2.16 eV. That check gave me one reference point before comparing to optical measurements.

## Five successes and a harder sixth comparison

To test a change in the physics, I used an observation from Hoffman and colleagues. They had inferred that the energy step an electron sees at the core/shell boundary falls as the core gets larger. I tried their radius-dependent values alongside the fixed step.

I compared both models with five samples reported by Purcell-Milton and colleagues. Their core sizes came from electron microscopy. Had I inferred the size from each sample's absorption peak, I would have fed part of the answer back into the model. The five measured samples share a core size and vary in shell thickness.

The radius-dependent version reduced mean absolute percentage error from 3.09% to 0.18% for the absorption peak and from 2.52% to 0.49% for emission. Those numbers looked encouraging within that series. On a different sample with a larger core and thicker shell, the order reversed. The fixed-offset model was closer to both peaks. That comparison changed which model I selected as the default.

The geometry measurements also matter more than the smallest reported residuals. Shifting an assumed core radius by 0.2 nm while keeping total diameter fixed can move a predicted peak by nearly 20 nm. The model and measured curves still differ in shape. For example, the calculated absorption spectrum represents discrete transitions, while the experimental curves rise again toward higher energy.

## How this carries into inverse design

The workbench can generate 1,000 pairs of absorption and emission spectra, each with the geometry and model used to produce it. That gives me a way to test a future inverse model that starts with a desired spectrum and proposes candidates. The next scientific test is whether those candidates still work across independent experimental batches and a wider range of core sizes.

Sources: [García-Santamaría et al.](https://doi.org/10.1021/nl901681d) · [Hoffman et al.](https://doi.org/10.1039/D1RA07556J) · [Jia et al.](https://doi.org/10.1039/C6SC00192K) · [Purcell-Milton et al.](https://doi.org/10.1021/acsnano.7b04199) · [Chen et al.](https://doi.org/10.1038/nmat3539)

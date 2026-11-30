"""Reproduce peak metrics, numerical sensitivity and experimental overlays."""
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from engine import HC, MODELS, simulate

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
RESULTS = ROOT / "results"
CHANNELS = ("absorption", "emission")
COLORS = {"fixed-offset": "#3972a5", "radius-offset": "#158265"}


def metrics(observed, predicted):
    delta = np.asarray(predicted) - observed
    relative = 100 * abs(delta) / observed
    return dict(n=len(delta), mae_nm=float(np.mean(abs(delta))), rmse_nm=float(np.sqrt(np.mean(delta**2))),
                mean_residual_nm=float(np.mean(delta)), mape_pct=float(np.mean(relative)),
                median_pct=float(np.median(relative)), max_pct=float(max(relative)))


def main():
    with (DATA / "holdout.csv").open() as stream:
        samples = list(csv.DictReader(stream))
    predictions, holdout, transfer, examples = [], {}, {}, {}
    curve = np.genfromtxt(DATA / "chen-figure1c.csv", delimiter=",", names=True)
    # The band-edge absorption is the first local feature, distinct from the rising blue end.
    band_edge = curve[(curve["pixel_x"] >= 199) & (curve["pixel_x"] <= 205)]
    observed_abs = float(band_edge["wavelength_nm"][np.nanargmax(band_edge["absorption_relative"])])
    observed_pl = float(curve["wavelength_nm"][np.nanargmax(curve["emission_relative"])])
    for mode in MODELS:
        rows = []
        for sample in samples:
            radius = float(sample["core_radius_nm"])
            shell = float(sample["shell_thickness_nm"])
            simulation = simulate("CdSe", radius, "CdS", shell, model=mode)
            # A common core-radius perturbation holds each measured outer diameter fixed.
            shifts = [simulate("CdSe", r, "CdS", shell + radius - r, model=mode)
                      for r in [radius - .2, radius + .2]]
            row = {"sample": sample["sample"], "model": mode, "core_radius_nm": radius,
                   "shell_thickness_nm": shell}
            for channel in CHANNELS:
                key = channel + "_peak_nm"
                row["measured_" + channel + "_nm"] = float(sample[channel + "_nm"])
                row["predicted_" + channel + "_nm"] = simulation[key]
                row["residual_" + channel + "_nm"] = simulation[key] - row["measured_" + channel + "_nm"]
                row["radius_sensitivity_" + channel + "_nm"] = max(abs(s[key] - simulation[key]) for s in shifts)
            rows.append(row)
        predictions.extend(rows)
        holdout[mode] = {ch: metrics(np.array([r["measured_" + ch + "_nm"] for r in rows]),
                                      [r["predicted_" + ch + "_nm"] for r in rows]) for ch in CHANNELS}
        example = simulate("CdSe", 2.2, "CdS", 2.4, model=mode)
        examples[mode] = example
        transfer[mode] = {
            "absorption_nm": example["absorption_peak_nm"], "emission_nm": example["emission_peak_nm"],
            "absorption_error_pct": abs(example["absorption_peak_nm"]/observed_abs - 1)*100,
            "emission_error_pct": abs(example["emission_peak_nm"]/observed_pl - 1)*100,
        }
    reference = simulate("CdSe", 1.5, "CdS", 2.0, model="fixed-offset")
    convergence = [
        dict(step_nm=step, absorption_nm=simulate("CdSe", 1.4, "CdS", .85, step_nm=step, model="radius-offset")["absorption_peak_nm"])
        for step in [.08, .04, .02, .01, .005]
    ]
    sensitivity = {ch: max(r["radius_sensitivity_" + ch + "_nm"] for r in predictions
                           if r["model"] == "radius-offset") for ch in CHANNELS}
    evidence = {
        "holdout": holdout, "transfer": transfer, "convergence": convergence,
        "transfer_measured": {"absorption_nm": observed_abs, "emission_nm": observed_pl,
                              "reading_uncertainty_nm": 9},
        "benchmark": dict(core_radius_nm=1.5, shell_nm=2., read_ev=2.16, read_uncertainty_ev=.03,
                          simulation_ev=reference["optical_transition_ev"]),
        "maximum_radius_sensitivity_nm": sensitivity,
    }
    with (RESULTS / "predictions.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(predictions[0]))
        writer.writeheader()
        writer.writerows(predictions)
    (RESULTS / "validation.json").write_text(json.dumps(evidence, indent=2) + "\n")
    make_figure(samples, predictions, curve, examples)


def make_figure(samples, predictions, curve, examples):
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.titleweight": "bold", "figure.facecolor": "white"})
    fig, axes = plt.subplots(2, 2, figsize=(9., 5.5), layout="constrained")
    shell = [float(r["shell_thickness_nm"]) for r in samples]
    for index, ch in enumerate(CHANNELS):
        axs = axes[0,index]
        axs.plot(shell, [float(r[ch+"_nm"]) for r in samples], ".-", color="#182832", label="Measured (ACS Nano)")
        for mode, color in COLORS.items():
            ys = [r["predicted_"+ch+"_nm"] for r in predictions if r["model"] == mode]
            axs.plot(shell, ys, ".--", color=color, label=mode)
        axs.set(title=ch.capitalize()+" peak · five held-out ensembles", xlabel="CdS thickness (nm)", ylabel="Peak wavelength (nm)")
        axs.grid(alpha=.2)
        if index == 0:
            axs.legend(frameon=False, fontsize=8)
        axs = axes[1,index]
        select = (curve["wavelength_nm"] >= 495) & (curve["wavelength_nm"] <= 700)
        axs.plot(curve["wavelength_nm"][select], curve[ch+"_relative"][select], ".-",
                 color="#182832", markersize=2.3, label="Chen et al. digitized")
        for mode, color in COLORS.items():
            sample = examples[mode]
            x = np.array(sample["wavelength_nm"])
            mask = (x >= 495) & (x <= 700)
            axs.plot(x[mask], np.array(sample[ch])[mask], "--", color=color, label=mode)
        axs.set(title=ch.capitalize()+" spectrum · transfer sample", xlabel="Wavelength (nm)", ylabel="Relative intensity")
        axs.grid(alpha=.2)
        if index == 0:
            axs.legend(frameon=False, fontsize=8)
    fig.savefig(RESULTS / "comparison.svg")
    fig.savefig(RESULTS / "comparison.png", dpi=190)
    plt.close(fig)


if __name__ == "__main__":
    main()

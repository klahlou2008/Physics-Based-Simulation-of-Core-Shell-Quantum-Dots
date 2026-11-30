"""Digitize panel 1c of Chen et al. (2013), 714 × 271 pixel PMC figure."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image

HC = 1239.841984
ROOT = Path(__file__).resolve().parent


def extract(path):
    image = np.asarray(Image.open(path).convert("RGB"), dtype=int)
    if image.shape != (271, 714, 3):
        raise ValueError("Use the linked 714 × 271 pixel JPEG.")
    lines = []
    rows = np.arange(29, 111)
    for column in range(171, 246):
        red, green, blue = image[rows, column].T
        blue_y = rows[(blue > red + 45) & (blue > green + 35)]
        red_y = rows[(red > green + 40) & (red > blue + 40)]
        if 200 <= column <= 205 and len(red_y):
            # Prevent the almost vertical PL crest from being averaged below its top.
            pl = min(red_y) if column in (202, 203) else np.median(red_y)
        else:
            pl = np.median(red_y) if len(red_y) else np.nan
        absorption = np.median(blue_y) if len(blue_y) else np.nan
        energy = 1.5 + (column - 169) * 1.5 / (269 - 169)
        lines.append([column, energy, HC / energy, 109 - absorption, 109 - pl])
    array = np.array(lines)
    for i in (3, 4):
        array[:, i] = np.maximum(array[:, i], 0)
        array[:, i] /= np.nanmax(array[:, i])
    return array[::-1]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    args = parser.parse_args()
    np.savetxt(ROOT / "data/chen-figure1c.csv", extract(args.image), delimiter=",", fmt="%.7g",
               header="pixel_x,energy_ev,wavelength_nm,absorption_relative,emission_relative", comments="")

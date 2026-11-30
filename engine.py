"""Spherical single-band effective-mass forward model."""
import math
from dataclasses import asdict, dataclass

import numpy as np
from scipy.linalg import eigh_tridiagonal

HC = 1239.841984
HBAR2_OVER_2M0 = 0.0380998212
COULOMB = 1.439964548
MODEL_VERSION = "dlb-ema-1.0"
WAVELENGTH = np.arange(330., 1001.)
RADIUS_RANGE = (1.2, 3.0)
SHELL_RANGE = (0., 3.)
# Static screening is an approximation. All parameters and sources are in docs/sources.md.
STOKES_EV = HC * (1 / 585 - 1 / 603)
ABS_FWHM_EV = 0.075
PL_FWHM_EV = 0.100
DEFAULT_MODEL = "fixed-offset"


@dataclass(frozen=True)
class Pair:
    bulk_gap_ev: float
    core_mass: tuple
    shell_mass: tuple
    electron_offset_ev: float
    hole_offset_ev: float
    permittivity: float


PAIRS = {
    ("CdSe", "CdS"): Pair(1.75, (.13, .45), (.21, .68), .32, .42, 9.6),
    ("CdSe", "ZnS"): Pair(1.75, (.13, .45), (.28, .49), 1.442, .618, 9.6),
    ("ZnSe", "ZnS"): Pair(2.8071, (.137, .52), (.20, .85), .4729, .53, 8.9),
}
MODELS = ("fixed-offset", "radius-offset")


def grid(layers, step):
    edges = [0.]
    for end in layers:
        if end > edges[-1]:
            edges.extend(np.linspace(edges[-1], end, 1 + math.ceil((end - edges[-1]) / step))[1:])
    edges = np.array(edges)
    return edges, (edges[1:] + edges[:-1]) * .5


def solve(edges, r, mass, potential, angular, states):
    # Finite volume of -(1/r²) d/dr (r²/m d/dr) in volume-weighted coordinates.
    volume = np.diff(edges**3) / 3
    faces = edges[1:-1]
    transport = HBAR2_OVER_2M0 * faces**2 / (
        mass[:-1] * (faces - r[:-1]) + mass[1:] * (r[1:] - faces)
    )
    diagonal = (
        (np.r_[0., transport] + np.r_[transport, HBAR2_OVER_2M0 * edges[-1]**2 /
                                       (mass[-1] * (edges[-1] - r[-1]))]) / volume
        + potential + HBAR2_OVER_2M0 * angular * (angular + 1) / (mass * r**2)
    )
    off_diagonal = -transport / np.sqrt(volume[:-1] * volume[1:])
    return eigh_tridiagonal(diagonal, off_diagonal, select="i", select_range=(0, states - 1))


def coulomb_shift(r, electron, hole, eps):
    # Spherical monopole average of the independent carrier densities.
    p, q = electron**2, hole**2
    inner = np.cumsum(q) / r
    outer = np.cumsum((q / r)[::-1])[::-1] - q / r
    return float(COULOMB / eps * (p @ (inner + outer)))


def gaussian(e, center, fwhm):
    return np.exp(-4 * np.log(2) * ((e - center) / fwhm)**2)


def simulate(core_material, core_radius_nm, shell_material, shell_thickness_nm,
             *, model=DEFAULT_MODEL, step_nm=.02, outer_padding_nm=2., stokes_ev=STOKES_EV):
    pair = PAIRS.get((core_material, shell_material))
    if pair is None:
        raise ValueError("Choose a supported core/shell combination.")
    for value, bounds, name in [(core_radius_nm, RADIUS_RANGE, "Core radius"),
                                (shell_thickness_nm, SHELL_RANGE, "Shell thickness")]:
        if type(value) not in (int, float) or not bounds[0] <= value <= bounds[1]:
            raise ValueError(f"{name} must be within {bounds[0]}–{bounds[1]} nm.")
    if model not in MODELS:
        raise ValueError("Choose a known model.")
    if not .005 <= step_nm <= .10 or not 1 <= outer_padding_nm <= 4 or not 0 <= stokes_ev <= .2:
        raise ValueError("Numerical controls or Stokes shift out of range.")
    radius = core_radius_nm
    total = radius + shell_thickness_nm
    edges, r = grid([radius, total, total + outer_padding_nm], step_nm)
    cbo = pair.electron_offset_ev
    if model == "radius-offset" and (core_material, shell_material) == ("CdSe", "CdS"):
        cbo = float(np.interp(radius, [1.3, 2.0, 2.6], [.18, .04, 0.]))
    # Isolate the change in the electron potential. Hole offset stays fixed.
    offsets = (cbo, pair.hole_offset_ev)
    exterior = (3.04, 2.66)
    e_wavelength = HC / WAVELENGTH
    absorption = np.zeros_like(e_wavelength)
    transitions = []
    ground = None
    densities = None
    for angular in range(3):
        energies, wavefunctions = [], []
        for carrier in range(2):
            mass = np.where(r < radius, pair.core_mass[carrier],
                            np.where(r < total, pair.shell_mass[carrier], 1.))
            potential = np.where(r < radius, 0., np.where(r < total, offsets[carrier], exterior[carrier]))
            energy, psi = solve(edges, r, mass, potential, angular, 3)
            energies.append(energy)
            wavefunctions.append(psi)
        for e_index, electron in enumerate(wavefunctions[0].T):
            if energies[0][e_index] >= exterior[0]:
                continue
            for h_index, hole in enumerate(wavefunctions[1].T):
                if energies[1][h_index] >= exterior[1]:
                    continue
                strength = float((2 * angular + 1) * (electron @ hole)**2)
                if strength < .002:
                    continue
                gap = float(pair.bulk_gap_ev + energies[0][e_index] + energies[1][h_index])
                binding = coulomb_shift(r, electron, hole, pair.permittivity)
                optical = gap - binding
                if angular == e_index == h_index == 0:
                    ground = (gap, optical, binding)
                    densities = {
                        "radius_nm": r.tolist(),
                        "electron_per_nm": (electron**2 / np.diff(edges)).tolist(),
                        "hole_per_nm": (hole**2 / np.diff(edges)).tolist(),
                        "electron_core_probability": float(sum(electron[r < radius]**2)),
                        "hole_core_probability": float(sum(hole[r < radius]**2)),
                    }
                if WAVELENGTH[0] <= HC / optical <= WAVELENGTH[-1]:
                    absorption += strength * gaussian(e_wavelength, optical, ABS_FWHM_EV)
                    transitions.append({"l": angular, "electron_n": e_index + 1, "hole_n": h_index + 1,
                                        "optical_ev": optical, "relative_strength": strength})
    if ground is None:
        raise ArithmeticError("No bound band-edge transition was found.")
    gap, optical, binding = ground
    pl_energy = optical - stokes_ev
    emission = gaussian(e_wavelength, pl_energy, PL_FWHM_EV)
    if max(absorption) <= 0 or max(emission) <= 0:
        raise ArithmeticError("No optical transition falls on the simulated grid.")
    return {
        "core_material": core_material, "core_radius_nm": radius,
        "shell_material": shell_material, "shell_thickness_nm": shell_thickness_nm,
        "electronic_gap_ev": gap, "optical_transition_ev": optical, "binding_ev": binding,
        "absorption_peak_nm": HC / optical, "emission_peak_nm": HC / pl_energy,
        "wavelength_nm": WAVELENGTH.tolist(), "absorption": (absorption / max(absorption)).tolist(),
        "emission": (emission / max(emission)).tolist(), "transitions": transitions,
        "radial_probability": densities,
        "metadata": {
            "data_kind": "synthetic", "model": model, "model_version": MODEL_VERSION,
            "baseline_source_doi": "10.1021/nl901681d", "parameters": asdict(pair),
            "applied_electron_offset_ev": cbo, "outer_barriers_ev": exterior,
            "max_step_nm": step_nm, "outer_padding_nm": outer_padding_nm, "temperature_k": 300,
            "linewidth_ev": {"absorption": ABS_FWHM_EV, "emission": PL_FWHM_EV},
            "stokes_ev": stokes_ev, "intensity_unit": "relative channel maximum",
            "validation_status": "evaluated on one CdSe/CdS TEM shell series" if
            (core_material, shell_material) == ("CdSe", "CdS") else "exploratory pair",
        },
    }

import io
import math
import unittest
from zipfile import ZipFile

import numpy as np

from batch import archive, record, sample
from engine import HC, HBAR2_OVER_2M0, MODELS, PAIRS, grid, simulate, solve


class Workbench(unittest.TestCase):
    def test_ground_energy_spherical_hard_wall(self):
        edges, r = grid([2.], .01)
        values, vectors = solve(edges, r, np.full_like(r, .13), np.zeros_like(r), 0, 2)
        exact = HBAR2_OVER_2M0 * (math.pi / 2)**2 / .13
        self.assertAlmostEqual(values[0], exact, delta=.0001)
        np.testing.assert_allclose(vectors.T @ vectors, np.eye(2), atol=1e-11)

    def test_spectra_and_materials(self):
        for pair in PAIRS:
            for model in MODELS:
                v = simulate(pair[0], 1.8, pair[1], .8, model=model)
                self.assertLess(v["optical_transition_ev"], v["electronic_gap_ev"])
                self.assertLess(v["absorption_peak_nm"], v["emission_peak_nm"])
                self.assertAlmostEqual(HC / v["optical_transition_ev"], v["absorption_peak_nm"])
                for ch in ("absorption", "emission"):
                    self.assertEqual(len(v[ch]), 671)
                    self.assertEqual(max(v[ch]), 1)
        a = simulate("CdSe", 1.8, "CdS", .8)
        b = simulate("CdSe", 1.8, "ZnS", .8)
        self.assertNotEqual(a["absorption_peak_nm"], b["absorption_peak_nm"])

    def test_zero_shell_and_grid_convergence(self):
        a = simulate("CdSe", 1.4, "CdS", 0)
        b = simulate("CdSe", 1.4, "ZnS", 0)
        self.assertEqual(a["absorption_peak_nm"], b["absorption_peak_nm"])
        fine = simulate("CdSe", 1.4, "CdS", .85, step_nm=.005)
        standard = simulate("CdSe", 1.4, "CdS", .85)
        self.assertLess(abs(fine["absorption_peak_nm"] - standard["absorption_peak_nm"]), .15)
        small = simulate("CdSe", 1.3, "CdS", .85)
        large = simulate("CdSe", 2.6, "CdS", .85)
        self.assertGreater(large["absorption_peak_nm"], small["absorption_peak_nm"])

    def test_reject_bad_input(self):
        with self.assertRaises(ValueError):
            simulate("CdSe", -1, "CdS", .85)
        with self.assertRaises(ValueError):
            simulate("CdSe", 1.4, "unknown", .85)
        with self.assertRaises(ValueError):
            sample(1001, list(PAIRS), (1.2,3), (0,3), "random", 0)
        with self.assertRaises(ValueError):
            sample(4, list(PAIRS), (2.,2.), (1.,1.), "systematic", 0)

    def test_sampling_and_lossless_archive(self):
        results = []
        for method in ("random", "systematic"):
            args = (37, list(PAIRS), (1.2,3), (0,3), method, 42)
            designs = sample(*args)
            self.assertEqual(designs, sample(*args))
            self.assertEqual(len(set(designs)), 37)
            results.append(record(designs[0], mode=method, seed=42))
        stream = io.BytesIO()
        archive(results, stream)
        with ZipFile(stream) as bundle:
            for ch in ("absorption","emission"):
                saved = np.load(io.BytesIO(bundle.read(ch + ".npy")), allow_pickle=False)
                np.testing.assert_array_equal(saved, [r[ch] for r in results])


if __name__ == "__main__":
    unittest.main()

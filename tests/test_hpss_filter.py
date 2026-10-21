import unittest
from unittest.mock import patch

import librosa
import numpy as np

import analyzer


class SpecializedHPSSFilterTests(unittest.TestCase):
    def spectrum(self, dtype, kind, frames):
        real_dtype = np.float32 if dtype is np.complex64 else np.float64
        rows = np.arange(64, dtype=real_dtype)[:, None]
        columns = np.arange(frames, dtype=real_dtype)[None, :]
        phase = np.exp(1j * (rows * 0.17 + columns * 0.11)).astype(dtype)
        shape = (64, frames)
        rng = np.random.default_rng(743)
        if kind == 'silence':
            return np.zeros(shape, dtype=dtype)
        if kind == 'tonal':
            magnitude = np.abs(0.5 + 0.5 * np.cos(rows * 0.23 + columns * 0.31))
            return (magnitude * phase).astype(dtype)
        if kind == 'impulsive':
            magnitude = np.zeros(shape, dtype=real_dtype)
            magnitude[0, 0] = 1
            magnitude[21, frames // 2] = 0.7
            magnitude[-1, -1] = 0.4
            return (magnitude * phase).astype(dtype)
        if kind == 'noise':
            values = (rng.standard_normal(shape) + 1j * rng.standard_normal(shape)).astype(dtype)
            return values
        raise AssertionError(kind)

    def test_components_match_librosa_in_values_bytes_dtype_and_layout(self):
        for dtype in (np.complex64, np.complex128):
            for kind in ('silence', 'tonal', 'impulsive', 'noise'):
                for frames in (30, 31, 32, 44, 127):
                    with self.subTest(dtype=dtype.__name__, kind=kind, frames=frames):
                        spectrum = self.spectrum(dtype, kind, frames)
                        before = spectrum.copy()
                        before_bytes = spectrum.tobytes(order='A')
                        expected = librosa.decompose.hpss(spectrum)
                        actual = analyzer._hpss_components(spectrum)
                        self.assertEqual(len(actual), 2)
                        self.assertEqual(len(expected), 2)
                        for got, want in zip(actual, expected):
                            self.assertEqual(got.shape, want.shape)
                            self.assertEqual(got.dtype, want.dtype)
                            self.assertEqual(got.flags.c_contiguous, want.flags.c_contiguous)
                            self.assertEqual(got.flags.f_contiguous, want.flags.f_contiguous)
                            np.testing.assert_array_equal(got, want)
                            self.assertEqual(got.tobytes(order='A'), want.tobytes(order='A'))
                        np.testing.assert_array_equal(spectrum, before)
                        self.assertEqual(spectrum.tobytes(order='A'), before_bytes)

    def test_short_spectrum_fallback_failure_propagates(self):
        spectrum = self.spectrum(np.complex64, 'noise', 30)
        failure = RuntimeError('installed HPSS failed')
        with patch.object(librosa.decompose, 'hpss', side_effect=failure) as fallback:
            with self.assertRaisesRegex(RuntimeError, 'installed HPSS failed'):
                analyzer._hpss_components(spectrum)
        fallback.assert_called_once_with(spectrum)


if __name__ == '__main__':
    unittest.main()

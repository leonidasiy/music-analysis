from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from scipy.io import wavfile

import analyzer


class VocalInstrumentTests(unittest.TestCase):
    def test_musical_voice_aliases_share_one_instrument_and_family(self):
        aliases = analyzer._vocal_aliases()
        for name in ('singing', 'male singing', 'female singing', 'child singing',
                     'synthetic singing', 'chant', 'mantra', 'rapping', 'humming',
                     'vocals singing'):
            with self.subTest(name=name):
                self.assertEqual(aliases[name], 'Vocal')
                self.assertIn(name, analyzer._instrument_whitelist())
                self.assertEqual(analyzer._family_of(name), 'Vocal')
                self.assertEqual(analyzer._report_family_map()[name], 'Vocal')
        self.assertEqual(analyzer._report_family_map()['vocal'], 'Vocal')
        self.assertEqual(analyzer._report_family_map()['choir'], 'Choir')
        for name in ('choir', 'speech', 'human voice', 'screaming', 'singing bowl', 'vocal music'):
            self.assertNotIn(name, aliases)

    def test_report_merges_sources_without_summing_subtypes_or_dropping_choir(self):
        beats = [(.7, '/m/015lz1'), (.9, '/t/dd00004'), (.6, '/m/0l14jd'),
                 (.99, '/m/09x0r')]
        eff = [(.8, 'Male singing'), (.4, 'Humming'), (.65, 'Choir'), (.5, 'Piano')]
        raw = [dict(instrument='vocals singing', score=.8)]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'tone.wav'
            wavfile.write(path, 22050, (.1 * np.sin(2 * np.pi * 220 *
                          np.arange(3 * 22050) / 22050)).astype(np.float32))
            diagnostics = {}
            with patch.object(analyzer, '_load_beats'), patch.object(analyzer, '_load_efficientat'), \
                 patch.object(analyzer, '_load_clap'), \
                 patch.object(analyzer, '_beats_scores', return_value=(beats, {n: 1. for _, n in beats})), \
                 patch.object(analyzer, '_eff_scores', return_value=(eff, {n: 1. for _, n in eff})), \
                 patch.object(analyzer, '_clap_scores', return_value=(raw, raw, {'vocals singing': 1.})), \
                 patch.object(analyzer, 'predict_chords', return_value=[]), \
                 patch.object(analyzer, '_lead_scores', return_value=[]):
                report = analyzer.analyze(str(path), instrument_diagnostics=diagnostics)
        expected = {'Vocal': .9, 'Choir': .65, 'Piano': .5}
        self.assertEqual({r['instrument']: r['score'] for r in report['global_instruments']}, expected)
        for section in report['sections']:
            self.assertEqual({r['instrument']: r['score'] for r in section['instruments']}, expected)
        self.assertEqual({g['family'] for g in report['family_groups']}, {'Vocal', 'Choir', 'Keyboards'})
        self.assertIn(dict(instrument='Female singing', score=.9, tid='/t/dd00004'), diagnostics['beats'])
        self.assertEqual(diagnostics['clap'], raw)

    def test_clap_only_vocals_join_the_same_canonical_row(self):
        raw = [dict(instrument='vocals singing', score=.8)]
        with patch.object(analyzer, '_load_beats'), patch.object(analyzer, '_load_efficientat'), \
             patch.object(analyzer, '_load_clap'), \
             patch.object(analyzer, '_beats_scores', return_value=([], {})), \
             patch.object(analyzer, '_eff_scores', return_value=([], {})), \
             patch.object(analyzer, '_clap_scores', return_value=(raw, raw, {'vocals singing': 1.})):
            rows, _, _, _ = analyzer._ensemble_instruments([], [], [])
        self.assertEqual(rows, [dict(instrument='Vocal', score=.7, coverage=1.)])

    def test_adding_vocal_does_not_displace_instrumental_articulation_evidence(self):
        wave = (.1 * np.sin(2 * np.pi * 220 * np.arange(3 * 22050) / 22050)).astype(np.float32)
        rows = [dict(instrument=name, score=.8) for name in
                ('Gong', 'Bell', 'Snare drum', 'Bass drum', 'Cymbal', 'Piano')]
        expected = analyzer._section_articulation(wave, 22050, 0, 3, rows)
        actual = analyzer._section_articulation(wave, 22050, 0, 3,
                                              [dict(instrument='Vocal', score=.9)] + rows)
        self.assertEqual(actual, expected)


if __name__ == '__main__':
    unittest.main()

import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import generate_analysis
import analyzer
import server
import numpy as np
from scipy.io import wavfile


class VocabularyTests(unittest.TestCase):
    def test_shortlist_labels_and_families(self):
        vocabulary = analyzer._load_world_instruments()
        names = [entry['name'] for entry in vocabulary]
        self.assertEqual(len(names), len(set(names)))
        labels = analyzer._build_clap_labels()
        for entry in vocabulary:
            self.assertIn('a recording of ' + entry['name'], labels)
            self.assertIn(entry['name'], analyzer._instrument_whitelist())
            self.assertIsNotNone(analyzer._family_of(entry['name']))
            self.assertEqual(analyzer._family_of(entry['name']), analyzer._family_of(entry['desc_prompt']))
        data = json.loads((Path(analyzer.APP_DIR) / 'world_instruments.json').read_text())
        self.assertEqual(set(names), {name for source in data['sources'] for name in source['instruments']})

    def test_removed_expansion_labels_are_not_scored(self):
        labels = analyzer._build_clap_labels()
        for removed in ('bonang', 'nyckelharpa', 'rebana', 'ocarina', 'bagpipe'):
            self.assertFalse(any(removed in label for label in labels), removed)
        self.assertNotIn('kendang drum', analyzer._instrument_whitelist())
        self.assertIn('piano', analyzer._instrument_whitelist())

    def test_requested_celtic_instruments_are_restored(self):
        names = {entry['name'] for entry in analyzer._load_world_instruments()}
        self.assertTrue({'tin whistle', 'celtic harp'} <= names)
        self.assertTrue(names.isdisjoint({'harp', 'bagpipe', 'bagpipes'}))
        self.assertIn('a recording of tin whistle', analyzer._build_clap_labels())
        self.assertIn('a recording of celtic harp', analyzer._build_clap_labels())
        self.assertEqual(analyzer._family_of('tin whistle'), 'Woodwinds')
        self.assertEqual(analyzer._family_of('celtic harp'), 'Plucked strings')

    def test_every_displayable_instrument_has_an_explicit_family(self):
        excluded = {name.lower() for name in analyzer._NON_INSTRUMENT | analyzer._TECHNIQUE_NAMES}
        for name in analyzer._instrument_whitelist() - excluded:
            with self.subTest(name=name):
                self.assertIsNotNone(analyzer._family_of(name))
        self.assertIsNone(analyzer._family_of('unknown horn'))
        self.assertNotIn('bass (instrument role)', analyzer._instrument_whitelist())
        self.assertNotIn('musical ensemble', analyzer._instrument_whitelist())

    def test_corrected_families_and_uncertainty_memberships(self):
        families = {
            'Plucked idiophones': ['Kalimba', 'Mbira', 'Music box'],
            'Struck strings': ['Yangqin'],
            'Free reeds': ['Accordion', 'Harmonica', 'Sheng', 'Khene', 'Hulusi', 'Bawu'],
            'Woodwinds': ['Suona', 'Zurna', 'Shehnai', 'Duduk', 'Saxophone'],
            'Brass': ['Didgeridoo', 'Shofar', 'Alphorn', 'French horn'],
            'Keyboards': ['Celesta', 'Harpsichord', 'Mellotron', 'Electronic organ'],
            'Electronic instruments': ['Theremin', 'Synthesizer', 'Sampler', 'Drum machine'],
            'Bowed strings': ['Double bass', 'Hurdy-gurdy'],
            'Friction idiophones': ['Glass harmonica', 'Musical saw'],
            'Percussion': ['Guiro', 'Maracas', 'Bicycle bell'],
        }
        for family, names in families.items():
            for name in names:
                with self.subTest(name=name):
                    self.assertEqual(analyzer._family_of(name), family)
        members = [name for group in analyzer._FAMILY_GROUP.values() for name in group]
        self.assertEqual(len(members), len(set(members)), 'uncertainty groups must not overwrite each other')
        for name in ('kalimba', 'mbira', 'yangqin'):
            self.assertNotIn(name, analyzer._FAMILY_GROUP['plucked-shimmer'])
        for name in ('suona', 'zurna', 'shehnai', 'duduk'):
            self.assertIn(name, analyzer._FAMILY_GROUP['double-reed'])

    def test_kalimba_does_not_inherit_plucked_string_corroboration(self):
        with patch.object(analyzer, '_load_beats'), patch.object(analyzer, '_load_efficientat'), \
             patch.object(analyzer, '_load_clap'), \
             patch.object(analyzer, '_beats_scores', side_effect=[
                 ([(0.8, 'Plucked string instrument')], {}), ([], {})]), \
             patch.object(analyzer, '_eff_scores', return_value=([], {})), \
             patch.object(analyzer, '_clap_scores', return_value=(
                 [{'instrument': 'kalimba', 'score': 0.7}, {'instrument': 'koto', 'score': 0.6}],
                 [{'instrument': 'kalimba', 'score': 0.7}, {'instrument': 'koto', 'score': 0.6}],
                 {'kalimba': 1, 'koto': 1})):
            rows, _, _, _ = analyzer._ensemble_instruments([], [], [])
            baseline, _, _, _ = analyzer._ensemble_instruments([], [], [])
        scores = {row['instrument']: row['score'] for row in rows}
        baseline = {row['instrument']: row['score'] for row in baseline}
        self.assertEqual(scores['kalimba'], baseline['kalimba'])
        self.assertGreater(scores['koto'], baseline['koto'])

    def test_techniques_are_not_instrument_rows(self):
        names = ['Drum roll', 'Rimshot', 'Scratching (performance technique)',
                 'Change ringing (campanology)']
        with patch.object(analyzer, '_load_beats'), patch.object(analyzer, '_load_efficientat'), \
             patch.object(analyzer, '_load_clap'), \
             patch.object(analyzer, '_beats_scores', return_value=([(0.8, name) for name in names], {})), \
             patch.object(analyzer, '_eff_scores', return_value=([], {})), \
             patch.object(analyzer, '_clap_scores', return_value=([], [], {})):
            rows, techniques, _, _ = analyzer._ensemble_instruments([], [], [])
        self.assertEqual(rows, [])
        self.assertEqual({row['technique'] for row in techniques},
                         {'drum roll', 'rimshot', 'scratching', 'change ringing'})

    def test_small_families_become_solo_headings(self):
        families = analyzer._report_family_map()
        for name in ('choir', 'kalimba', 'harmonica', 'accordion', 'yangqin',
                     'glass harmonica', 'musical saw'):
            self.assertEqual(families[name], name[0].upper() + name[1:])
        for entry in analyzer._load_world_instruments():
            self.assertEqual(families[entry['name']], families[entry['desc_prompt'].lower()])
        excluded = {name.lower() for name in analyzer._NON_INSTRUMENT | analyzer._TECHNIQUE_NAMES}
        aliases = {'violin, fiddle', 'bagpipe'} | {entry['desc_prompt'].lower()
                                               for entry in analyzer._load_world_instruments()}
        grouped = {}
        for name in analyzer._instrument_whitelist() - excluded - aliases:
            if families[name].lower() != name:
                grouped.setdefault(families[name], set()).add(name)
        self.assertTrue(grouped)
        for family, members in grouped.items():
            self.assertGreaterEqual(len(members), 3, family)
        self.assertEqual(families['theremin'], 'Electronic instruments')

    def test_three_member_boundary_does_not_count_aliases(self):
        with patch.object(analyzer, '_instrument_whitelist', return_value={'violin', 'violin, fiddle', 'cello'}):
            families = analyzer._report_family_map()
            self.assertEqual(families['violin'], 'Violin')
            self.assertEqual(families['violin, fiddle'], 'Violin')
            self.assertEqual(families['cello'], 'Cello')
        with patch.object(analyzer, '_instrument_whitelist', return_value={'violin', 'violin, fiddle', 'cello', 'erhu'}):
            self.assertEqual(analyzer._report_family_map()['violin'], 'Bowed strings')


class InstrumentDisplayTests(unittest.TestCase):
    def test_inclusive_cutoff_for_global_families_and_sections(self):
        global_rows = [dict(instrument=name, score=score) for name, score in
                       [('Piano', 0.20), ('Flute', 0.199), ('Harp', 0.8),
                        ('Kalimba', 0.6), ('Theremin', 0.5), ('Didgeridoo', 0.4)]]
        section_rows = [dict(instrument=name, score=score) for name, score in
                        [('Piano', 0.20), ('Flute', 0.9), ('Harp', 0.199), ('Violin', 0.3)]]
        with tempfile.TemporaryDirectory() as directory:
            audio = Path(directory) / 'clip.wav'
            sr = 22050
            wavfile.write(audio, sr, (0.1 * np.sin(2 * np.pi * 440 * np.arange(sr * 4) / sr)).astype(np.float32))
            with patch.object(analyzer, '_ensemble_instruments', side_effect=[
                (global_rows, [], [{'instrument': 'Banjo', 'score': 0.199}], []),
                (section_rows, [], [], []),
            ]):
                report = analyzer.analyze(str(audio))
        expected = {'Piano', 'Harp', 'Kalimba', 'Theremin', 'Didgeridoo'}
        self.assertEqual({row['instrument'] for row in report['global_instruments']}, expected)
        self.assertEqual({row['instrument'] for group in report['family_groups'] for row in group['instruments']}, expected)
        self.assertEqual({group['family']: group['instruments'][0]['instrument']
                          for group in report['family_groups']},
                         {'Keyboards': 'Piano', 'Plucked strings': 'Harp', 'Kalimba': 'Kalimba',
                          'Electronic instruments': 'Theremin', 'Brass': 'Didgeridoo'})
        self.assertEqual(len(report['sections']), 1)
        self.assertEqual(report['sections'][0]['instruments'], [{'instrument': 'Piano', 'score': 0.20}])
        self.assertAlmostEqual(sum(c['dur'] for c in report['chords']), 4)
        self.assertLessEqual(report['chords'][-1]['start'] + report['chords'][-1]['dur'], 4)
        self.assertIn('main_chord_progression', report)


class ChordProgressionTests(unittest.TestCase):
    def runs(self, labels, durations):
        starts = np.cumsum([0] + durations[:-1])
        return [dict(chord=c, start=float(s), dur=d)
                for c, s, d in zip(labels, starts, durations)]

    def test_main_cycle_preserves_order_and_averages_duration(self):
        runs = self.runs(['Dmin', 'Cmaj', 'Gmaj', 'Amin', 'Fmaj',
                         'Cmaj', 'Gmaj', 'Amin', 'Fmaj', 'Emaj'],
                        [1, 2, 4, 1, 3, 4, 6, 1, 5, 1])
        result = analyzer._main_chord_progression(runs, 28)
        self.assertEqual(result['chords'], [dict(chord=c, dur=d) for c, d in
                         [('Cmaj', 3), ('Gmaj', 5), ('Amin', 1), ('Fmaj', 4)]])
        self.assertEqual(result['repetitions'], 2)
        self.assertAlmostEqual(result['coverage'], 26 / 28)

    def test_shortest_cycle_wins_equal_coverage_and_matches_do_not_overlap(self):
        runs = self.runs(['Cmaj', 'Gmaj'] * 4, [1, 2] * 4)
        result = analyzer._main_chord_progression(runs, 12)
        self.assertEqual(len(result['chords']), 2)
        self.assertEqual(result['repetitions'], 4)
        self.assertEqual(result['coverage'], 1)
        result = analyzer._main_chord_progression(runs[:3], 4)
        self.assertEqual(result['status'], 'no_repeat')

    def test_silence_and_nonrepeating_harmony(self):
        for labels in ([], ['N'], ['Cmaj', 'Gmaj', 'Amin'],
                       ['Cmaj', 'N', 'Gmaj', 'Cmaj', 'N', 'Gmaj']):
            runs = self.runs(labels, [2] * len(labels))
            self.assertEqual(analyzer._main_chord_progression(runs, 12)['chords'], [])
        result = analyzer._main_chord_progression(self.runs(['Cmaj'], [20]), 20)
        self.assertEqual(result['chords'], [{'chord': 'Cmaj', 'dur': 20}])
        self.assertEqual(result['status'], 'sustained')


class ServerTests(unittest.TestCase):
    def upload(self):
        return server.app.test_client().post(
            "/analyze", data={"audio": (io.BytesIO(b"audio"), "clip.wav")}
        )

    def test_missing_upload(self):
        response = server.app.test_client().post("/analyze")
        self.assertEqual(response.status_code, 400)

    def test_busy_request_does_not_run_pipeline(self):
        with server.analysis_lock, patch.object(server, "analyze") as analyze:
            self.assertEqual(self.upload().status_code, 409)
            analyze.assert_not_called()

    def test_success_cleans_upload_and_releases_lock(self):
        paths = []

        def analyze(path):
            paths.append(Path(path))
            self.assertEqual(paths[-1].read_bytes(), b"audio")
            # Another client cannot enter the pipeline while this request runs.
            self.assertEqual(self.upload().status_code, 409)
            return {"duration_s": 6}

        with patch.object(server, "analyze", side_effect=analyze):
            response = self.upload()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["file"], "clip.wav")
        self.assertFalse(paths[0].exists())
        self.assertFalse(server.analysis_lock.locked())

    def test_pipeline_failure_cleans_upload_and_allows_retry(self):
        paths = []

        def fail(path):
            paths.append(Path(path))
            raise RuntimeError("decoder failed")

        with patch.object(server, "analyze", side_effect=fail), self.assertLogs(server.app.logger, "ERROR"):
            response = self.upload()
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json["error"], "decoder failed")
        self.assertFalse(paths[0].exists())
        self.assertFalse(server.analysis_lock.locked())
        with patch.object(server, "analyze", return_value={}):
            self.assertEqual(self.upload().status_code, 200)

    def test_save_failure_releases_lock(self):
        with patch("werkzeug.datastructures.FileStorage.save", side_effect=OSError("disk full")), self.assertLogs(server.app.logger, "ERROR"):
            self.assertEqual(self.upload().status_code, 500)
        self.assertFalse(server.analysis_lock.locked())


class GeneratorTests(unittest.TestCase):
    def test_output_uses_shared_pipeline_and_filename(self):
        with tempfile.TemporaryDirectory() as directory:
            audio = Path(directory) / "clip.wav"
            audio.write_bytes(b"audio")
            output = Path(directory) / "nested" / "result.json"
            with patch("sys.argv", ["generate_analysis.py", str(audio), str(output)]), patch("analyzer.analyze", return_value={"duration_s": 6}) as analyze:
                generate_analysis.main()
            analyze.assert_called_once_with(str(audio.resolve()))
            self.assertEqual(json.loads(output.read_text()), {"duration_s": 6, "file": "clip.wav"})
            self.assertEqual(list(output.parent.iterdir()), [output])

    def test_failed_write_preserves_existing_output(self):
        with tempfile.TemporaryDirectory() as directory:
            audio = Path(directory) / "clip.wav"
            audio.write_bytes(b"audio")
            output = Path(directory) / "result.json"
            output.write_text("previous result")
            with patch("sys.argv", ["generate_analysis.py", str(audio), str(output)]), patch("analyzer.analyze", return_value={"score": float("nan")}):
                with self.assertRaises(ValueError):
                    generate_analysis.main()
            self.assertEqual(output.read_text(), "previous result")
            self.assertEqual(set(output.parent.iterdir()), {audio, output})

    def test_input_cannot_be_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            audio = Path(directory) / "clip.wav"
            audio.write_bytes(b"audio")
            with patch("sys.argv", ["generate_analysis.py", str(audio), str(audio)]), patch("analyzer.analyze") as analyze:
                with self.assertRaises(SystemExit) as error:
                    generate_analysis.main()
            self.assertEqual(error.exception.code, 2)
            analyze.assert_not_called()
            self.assertEqual(audio.read_bytes(), b"audio")


if __name__ == "__main__":
    unittest.main()

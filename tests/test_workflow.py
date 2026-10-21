import io
import json
import subprocess
import sys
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


@patch.object(analyzer, 'predict_chords', new=lambda wave: [dict(chord='N', start=0., dur=len(wave)/22050)])
@patch.object(analyzer, '_lead_scores', new=lambda *args, **kwargs: [])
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
                report = analyzer.analyze(str(audio), max_duration_s=4)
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
        for labels in ([], ['N'], ['X'], ['N', 'X', 'X', 'N'], ['Cmaj', 'Gmaj', 'Amin'],
                       ['Cmaj', 'N', 'Gmaj', 'Cmaj', 'N', 'Gmaj'],
                       ['Cmaj', 'X', 'Gmaj', 'Cmaj', 'X', 'Gmaj']):
            runs = self.runs(labels, [2] * len(labels))
            self.assertEqual(analyzer._main_chord_progression(runs, 12)['chords'], [])
        result = analyzer._main_chord_progression(self.runs(['Cmaj'], [20]), 20)
        self.assertEqual(result['chords'], [{'chord': 'Cmaj', 'dur': 20}])
        self.assertEqual(result['status'], 'sustained')


    def test_later_overlapping_occurrence_can_cover_more_time(self):
        labels = ['Amin', 'Gmaj', 'Amin', 'Cmaj', 'Amin', 'Gmaj', 'Amin', 'Gmaj', 'Amin']
        durations = [4, 1, 4, 2, 1, 2, 8, 2, 2]
        for prefix in ([], ['N']):
            with self.subTest(prefix=prefix):
                runs = self.runs(prefix + labels, [2] * len(prefix) + durations)
                duration = 26 + 2 * len(prefix)
                result = analyzer._main_chord_progression(runs, duration)
                self.assertEqual(result['chords'], [
                    {'chord': 'Amin', 'dur': 6.0}, {'chord': 'Gmaj', 'dur': 1.5},
                    {'chord': 'Amin', 'dur': 3.0}])
                self.assertEqual(result['repetitions'], 2)
                self.assertAlmostEqual(result['coverage'], 21 / duration)


class ShortAudioModelTests(unittest.TestCase):
    def test_too_few_samples_fail_before_device_inference_or_cache_changes(self):
        for samples in (0, 1, 2799):
            cache = {}
            with self.subTest(samples=samples), patch.object(analyzer, '_device') as device:
                with self.assertRaisesRegex(analyzer.AudioTooShortError, '0.175 seconds'):
                    analyzer._beats_scores(None, np.ones(samples, dtype=np.float32), window_scores=cache)
                device.assert_not_called()
                self.assertEqual(cache, {})

    def test_exact_minimum_reaches_model_without_padding(self):
        class Model:
            def extract_features(self, waveform):
                self.waveform = waveform
                return (analyzer.torch.tensor([[.5]]),)
        model = Model()
        wave = np.linspace(0, 1, 2800, dtype=np.float32)
        with patch.object(analyzer, '_device', return_value='cpu'):
            analyzer._beats_scores((model, {0: '/test'}, None), wave)
        np.testing.assert_array_equal(model.waveform.numpy()[0], wave)


class ArticulationEvidenceTests(unittest.TestCase):
    def test_digital_silence_has_no_articulation_evidence(self):
        for seconds in (0.5, 3):
            wave = np.zeros(int(22050 * seconds), dtype=np.float32)
            for name in (None, "Piano", "Harp", "Flute", "Violin"):
                instruments = [] if name is None else [{"instrument": name, "score": 1.0}]
                with self.subTest(seconds=seconds, instrument=name):
                    result = analyzer._section_articulation(wave, 22050, 0, seconds, instruments)
                    self.assertEqual(result["terms"], [])
                    self.assertEqual(result["verdict"], "Articulation unavailable: digital silence.")
                    self.assertEqual(result["metrics"], {"p_h_ratio": None, "onset_rate": 0.0,
                        "median_ioi_s": None, "sustain_frac": None, "flatness": None})
                    self.assertEqual(json.loads(json.dumps(result, allow_nan=False)), result)

    def test_interval_requires_at_least_two_detected_onsets(self):
        wave = (0.2 * np.sin(2 * np.pi * 220 * np.arange(22050 * 3) / 22050)).astype(np.float32)
        for count in (0, 1, 2):
            for name in ("Harp", "Violin"):
                with self.subTest(count=count, instrument=name), patch.object(
                        analyzer.librosa.onset, "onset_detect", return_value=np.arange(count) + 0.5):
                    result = analyzer._section_articulation(wave, 22050, 0, 3,
                        [{"instrument": name, "score": 1.0}])
                self.assertEqual(result["metrics"]["median_ioi_s"], 1.0 if count == 2 else None)
                if count < 2:
                    self.assertFalse(any("note gap" in term["detail"] for term in result["terms"]))

    def test_nonzero_samples_are_not_digital_silence(self):
        wave = np.zeros(22050 * 3, dtype=np.float32)
        wave[22050] = 1e-8
        result = analyzer._section_articulation(wave, 22050, 0, 3, [])
        self.assertNotEqual(result["verdict"], "Articulation unavailable: digital silence.")
        self.assertIsNotNone(result["metrics"]["p_h_ratio"])


class SectionCoverageTests(unittest.TestCase):
    def test_early_boundaries_merge_and_valid_boundaries_retain_full_coverage(self):
        sr = 22050
        cases = [([], [(0, 10)]), ([0.5], [(0, 10)]), ([2.9], [(0, 10)]),
                 ([3.0], [(0, 3), (3, 10)]), ([6.9], [(0, 6.9), (6.9, 10)]),
                 ([7.0], [(0, 10)]), ([0.5, 5.5], [(0, 5.5), (5.5, 10)])]
        with tempfile.TemporaryDirectory() as directory:
            audio = Path(directory) / 'clip.wav'
            wavfile.write(audio, sr, np.zeros(sr * 10, dtype=np.float32))
            for boundaries, expected in cases:
                frames = np.rint(np.asarray(boundaries) * sr / 512).astype(int)
                with self.subTest(boundaries=boundaries), \
                     patch.object(analyzer.ss, 'find_peaks', return_value=(frames, {})), \
                     patch.object(analyzer, '_estimate_key', return_value={}), \
                     patch.object(analyzer, '_estimate_tempo', return_value={'tempo_bpm': None}), \
                     patch.object(analyzer, '_estimate_time_signature', return_value=None), \
                     patch.object(analyzer, '_ensemble_instruments', return_value=([], [], [], [])):
                    report = analyzer.analyze(str(audio))
                actual = [(section['start'], section['end']) for section in report['sections']]
                self.assertEqual(actual, expected)
                self.assertEqual(sum(end - start for start, end in actual), 10)

    def test_recordings_shorter_than_three_seconds_keep_existing_behavior(self):
        sr = 22050
        with tempfile.TemporaryDirectory() as directory:
            audio = Path(directory) / 'short.wav'
            wavfile.write(audio, sr, np.zeros(int(sr * 2.5), dtype=np.float32))
            with patch.object(analyzer, '_ensemble_instruments', return_value=([], [], [], [])):
                report = analyzer.analyze(str(audio))
        self.assertEqual(report['sections'], [])


class ServerTests(unittest.TestCase):
    def upload(self):
        return server.app.test_client().post(
            "/analyze", data={"audio": (io.BytesIO(b"audio"), "private-track.wav")}
        )

    def successful_worker(self, path, output):
        Path(output).write_text(json.dumps({"duration_s": 6}))

    def test_missing_upload(self):
        self.assertEqual(server.app.test_client().post("/analyze").status_code, 400)

    def test_busy_request_does_not_run_pipeline(self):
        with server.analysis_lock, patch.object(server, "run_analysis") as worker:
            self.assertEqual(self.upload().status_code, 409)
            worker.assert_not_called()

    def test_success_cleans_upload_and_releases_lock(self):
        paths = []

        def worker(path, output):
            paths.append(path)
            self.assertEqual(path.read_bytes(), b"audio")
            self.assertEqual(self.upload().status_code, 409)
            self.successful_worker(path, output)

        with patch.object(server, "run_analysis", side_effect=worker), self.assertLogs(server.app.logger, "INFO") as logs:
            response = self.upload()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["file"], "private-track.wav")
        self.assertFalse(paths[0].exists())
        self.assertFalse(server.analysis_lock.locked())
        records = [json.loads(record.getMessage()) for record in logs.records]
        self.assertEqual([r["event"] for r in records], ["accepted", "running", "completed"])
        self.assertEqual(len({r["job_id"] for r in records}), 1)
        self.assertNotIn("private-track", str(records))

    def test_failures_clean_upload_and_allow_retry(self):
        for failure, status, code in [
            (RuntimeError("private diagnostic"), 500, "server_error"),
            (subprocess.CalledProcessError(1, "worker"), 500, "analysis_failed"),
            (subprocess.CalledProcessError(3, "worker"), 422, "invalid_audio"),
            (subprocess.CalledProcessError(4, "worker"), 422, "audio_too_short"),
            (subprocess.TimeoutExpired("worker", 600), 504, "analysis_timeout"),
        ]:
            paths = []

            def fail(path, output):
                paths.append(path)
                raise failure

            with self.subTest(code=code), patch.object(server, "run_analysis", side_effect=fail), self.assertLogs(server.app.logger, "ERROR"):
                response = self.upload()
                self.assertEqual(response.status_code, status)
                self.assertEqual(response.json["error_code"], code)
                self.assertNotIn("private diagnostic", response.get_data(as_text=True))
                self.assertFalse(paths[0].exists())
                self.assertFalse(server.analysis_lock.locked())
            with patch.object(server, "run_analysis", side_effect=self.successful_worker):
                self.assertEqual(self.upload().status_code, 200)

    def test_save_failure_releases_lock(self):
        with patch("werkzeug.datastructures.FileStorage.save", side_effect=OSError("disk full")), self.assertLogs(server.app.logger, "ERROR"):
            self.assertEqual(self.upload().status_code, 500)
        self.assertFalse(server.analysis_lock.locked())

    def test_oversize_request_never_starts_worker(self):
        with patch.dict(server.app.config, MAX_CONTENT_LENGTH=100), patch.object(server, "run_analysis") as worker:
            response = self.upload()
        self.assertEqual(response.status_code, 413)
        self.assertEqual(response.json["error_code"], "upload_too_large")
        worker.assert_not_called()

    def test_timeout_kills_and_reaps_real_worker(self):
        popen = subprocess.Popen
        workers = []

        def sleeping_worker(command, **kwargs):
            worker = popen([sys.executable, "-c", "import time; time.sleep(60)"], **kwargs)
            workers.append(worker)
            return worker

        with patch.dict(server.app.config, ANALYSIS_TIMEOUT_SECONDS=0.1), patch.object(server.subprocess, "Popen", side_effect=sleeping_worker):
            with self.assertRaises(subprocess.TimeoutExpired):
                server.run_analysis("unused", "unused")
        self.assertIsNotNone(workers[0].poll())
        self.assertLess(workers[0].returncode, 0)

    def test_invalid_file_uses_real_worker_and_allows_retry(self):
        response = self.upload()
        self.assertEqual(response.status_code, 422)
        self.assertFalse(server.analysis_lock.locked())


class AudioLimitsTests(unittest.TestCase):
    def test_duration_boundary_before_models(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "audio.wav"
            for sample_rate in (8000, 16000, 44100):
                wavfile.write(path, sample_rate, np.zeros(sample_rate + 1, dtype=np.float32))
                with self.subTest(sample_rate=sample_rate), patch.object(analyzer, "_ensemble_instruments") as models:
                    with self.assertRaisesRegex(analyzer.AudioValidationError, "duration limit"):
                        analyzer.analyze(str(path), max_duration_s=1)
                    models.assert_not_called()

    def test_empty_and_invalid_samples_rejected(self):
        for samples in (np.array([], dtype=np.float32), np.array([np.nan], dtype=np.float32)):
            with patch.object(analyzer.librosa, "load", return_value=(samples, 16000)):
                with self.assertRaises(analyzer.AudioValidationError):
                    analyzer.analyze("unused", max_duration_s=300)


class GeneratorTests(unittest.TestCase):
    def test_short_audio_has_distinct_exit_and_preserves_existing_output(self):
        with tempfile.TemporaryDirectory() as directory:
            audio = Path(directory) / 'clip.wav'
            audio.write_bytes(b'audio')
            output = Path(directory) / 'result.json'
            output.write_text('previous result')
            with patch('sys.argv', ['generate_analysis.py', str(audio), str(output)]), \
                 patch('analyzer.analyze', side_effect=analyzer.AudioTooShortError('too short')), \
                 patch('sys.stderr', new_callable=io.StringIO) as stderr:
                with self.assertRaises(SystemExit) as error:
                    generate_analysis.main()
            self.assertEqual(error.exception.code, 4)
            self.assertIn('too short', stderr.getvalue())
            self.assertEqual(output.read_text(), 'previous result')
            self.assertEqual(set(output.parent.iterdir()), {audio, output})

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

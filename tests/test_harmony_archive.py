import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import analyzer
from research.benchmarks import collect_harmony


class HarmonyArchiveTests(unittest.TestCase):
    def fixture(self, directory):
        root = Path(directory)
        audio, annotation = root/'clip.wav', root/'clip.jams'
        audio.write_bytes(b'fixture audio')
        annotation.write_text(json.dumps(dict(annotations=[dict(namespace='chord'),dict(namespace='beat_position')])))
        manifest = root/'manifest.json'
        case = dict(id='comp', audio_path=str(audio), audio_sha256=hashlib.sha256(audio.read_bytes()).hexdigest(),
                    annotation_path=str(annotation), annotation_sha256=hashlib.sha256(annotation.read_bytes()).hexdigest())
        manifest.write_text(json.dumps(dict(cases=[case])))
        return manifest, root/'archive.json', audio, annotation

    def test_archives_predictions_and_original_references_without_instrument_inference(self):
        report = dict(duration_s=4, chords=[dict(chord='Cmaj',start=0,dur=4)],
                      main_chord_progression=dict(status='sustained'),time_signature=None,
                      global_instruments=['must not appear'])
        def analyze(*args, **kwargs):
            self.assertEqual(analyzer._ensemble_instruments([],[],[]), ([],[],[],[]))
            return report
        with tempfile.TemporaryDirectory() as directory:
            manifest, output, _, annotation = self.fixture(directory)
            with patch.object(analyzer, 'analyze', side_effect=analyze), \
                 patch.object(analyzer, '_load_beats') as beats:
                result = collect_harmony.collect(manifest, output)
            beats.assert_not_called()
            self.assertEqual(result['state'], 'finished')
            self.assertTrue(result['python'])
            self.assertTrue(result['packages']['soundfile'])
            case = json.loads(output.read_text())['cases'][0]
            self.assertEqual(case['annotation_text'], annotation.read_text())
            self.assertEqual(case['predictions']['chords'], report['chords'])
            self.assertIsNone(case['predictions']['time_signature'])
            self.assertNotIn('global_instruments', case['predictions'])
            self.assertEqual(output.stat().st_mode & 0o777, 0o600)
            saved = output.read_bytes()
            with patch.object(analyzer, 'analyze') as model, self.assertRaises(FileExistsError):
                collect_harmony.collect(manifest, output)
            model.assert_not_called()
            self.assertEqual(output.read_bytes(), saved)

    def test_changed_audio_or_annotations_fail_before_inference_or_artifact_creation(self):
        for field in ('audio', 'annotation'):
            with self.subTest(field=field), tempfile.TemporaryDirectory() as directory:
                manifest, output, audio, annotation = self.fixture(directory)
                (audio if field == 'audio' else annotation).write_bytes(b'changed')
                with patch.object(analyzer, 'analyze') as model, self.assertRaisesRegex(ValueError, 'Checksum mismatch'):
                    collect_harmony.collect(manifest, output)
                model.assert_not_called()
                self.assertFalse(output.exists())

    def test_failure_preserves_completed_cases_and_restores_the_ensemble(self):
        with tempfile.TemporaryDirectory() as directory:
            manifest, output, _, _ = self.fixture(directory)
            data = json.loads(manifest.read_text())
            data['cases'].append(dict(data['cases'][0], id='solo'))
            manifest.write_text(json.dumps(data))
            original = analyzer._ensemble_instruments
            with patch.object(analyzer, 'analyze', side_effect=[
                    dict(duration_s=4,chords=[],main_chord_progression={},time_signature='4/4'),
                    RuntimeError('failed DSP')]), self.assertRaisesRegex(RuntimeError, 'failed DSP'):
                collect_harmony.collect(manifest, output)
            result = json.loads(output.read_text())
            self.assertEqual(result['state'], 'interrupted')
            self.assertEqual([case['id'] for case in result['cases']], ['comp'])
            self.assertIs(analyzer._ensemble_instruments, original)

    def test_invalid_selection_is_rejected_before_inference(self):
        for invalid in ('duplicate_id','missing_annotations'):
            with self.subTest(invalid=invalid), tempfile.TemporaryDirectory() as directory:
                manifest, output, _, annotation = self.fixture(directory)
                data = json.loads(manifest.read_text())
                if invalid == 'duplicate_id':
                    data['cases'].append(data['cases'][0])
                else:
                    annotation.write_text(json.dumps(dict(annotations=[])))
                    data['cases'][0]['annotation_sha256'] = hashlib.sha256(annotation.read_bytes()).hexdigest()
                manifest.write_text(json.dumps(data))
                with patch.object(analyzer, 'analyze') as model, self.assertRaises(ValueError):
                    collect_harmony.collect(manifest, output)
                model.assert_not_called()
                self.assertFalse(output.exists())


if __name__ == '__main__':
    unittest.main()

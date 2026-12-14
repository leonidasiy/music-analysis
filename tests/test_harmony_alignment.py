import hashlib
import json
import math
from pathlib import Path
import tempfile
import unittest

from research.benchmarks import align_harmony


class HarmonyAlignmentTests(unittest.TestCase):
    def test_literal_labels_and_precise_endpoints_are_preserved(self):
        observations = [dict(time=0.,duration=2.,value='C:maj7'),
                        dict(time=2.,duration=2.05,value='G:(1,3,5)/b7')]
        predictions = [dict(start=0.,dur=1.,chord='Cmaj'),dict(start=1.,dur=3.,chord='Gmaj')]
        result = align_harmony.align_intervals(observations,predictions)
        self.assertEqual(result['matrix'],[
            dict(reference_label='C:maj7',predicted_label='Cmaj',seconds=1.),
            dict(reference_label='C:maj7',predicted_label='Gmaj',seconds=1.),
            dict(reference_label='G:(1,3,5)/b7',predicted_label='Gmaj',seconds=2.)])
        self.assertEqual(result['reference_covered_seconds'],4.05)
        self.assertEqual(result['common_covered_seconds'],4.)
        self.assertAlmostEqual(result['reference_without_prediction_seconds'],.05)

    def test_gaps_and_overlap_are_reported_without_inventing_scores_or_silence(self):
        observations = [dict(time=0,duration=2,value='C:maj'),dict(time=1,duration=2,value='C:maj')]
        predictions = [dict(start=0,dur=1,chord='N'),dict(start=2,dur=2,chord='Dmin')]
        result = align_harmony.align_intervals(observations,predictions)
        self.assertEqual(result['reference_covered_seconds'],3.)
        self.assertEqual(result['prediction_covered_seconds'],3.)
        self.assertEqual(result['common_covered_seconds'],2.)
        self.assertEqual(result['reference_without_prediction_seconds'],1.)
        self.assertEqual(result['prediction_without_reference_seconds'],1.)
        overlapping = align_harmony.align_intervals(observations,[dict(start=0,dur=3,chord='Cmaj')])
        self.assertEqual(overlapping['pair_overlap_seconds'],4.)
        self.assertEqual(overlapping['common_covered_seconds'],3.)
        empty = align_harmony.align_intervals([],predictions)
        self.assertEqual(empty['matrix'],[])
        self.assertEqual(empty['prediction_without_reference_seconds'],3.)

    def test_invalid_intervals_are_rejected(self):
        for change in (dict(start=True),dict(start=-1),dict(start=math.nan),dict(dur=0),
                       dict(dur=math.inf),dict(chord=''),dict(chord=None)):
            with self.subTest(change=change),self.assertRaises(ValueError):
                align_harmony.align_intervals([],[dict(start=0.,dur=1.,chord='Cmaj') | change])
        with self.assertRaises(ValueError):
            align_harmony.align_intervals([],[None])

    def fixture(self,directory):
        root = Path(directory)
        observations = [dict(time=0,duration=2,value='C:maj',confidence=None)]
        annotation_text = json.dumps(dict(annotations=[
            dict(namespace='chord',annotation_metadata=dict(data_source='lead sheet'),data=observations),
            dict(namespace='chord',annotation_metadata=dict(data_source='performed'),data=observations)]))
        predictions = [dict(start=0.,dur=2.,chord='Cmaj')]
        reference = dict(audio_path='missing.wav',annotation_sha256=hashlib.sha256(annotation_text.encode()).hexdigest())
        manifest = '{}'
        snapshot = dict(state='finished',manifest=dict(text=manifest,sha256=hashlib.sha256(manifest.encode()).hexdigest()),
            cases=[dict(id='example',reference=reference,annotation_text=annotation_text,predictions=dict(chords=predictions))])
        snapshot_path = root/'snapshot.json';snapshot_path.write_text(json.dumps(snapshot))
        comparison = dict(state='finished',snapshot_sha256=hashlib.sha256(snapshot_path.read_bytes()).hexdigest(),
            engines={name:dict(text=name,sha256=hashlib.sha256(name.encode()).hexdigest()) for name in ('before','after')},
            cases=[dict(id='example',reference=reference,variants={name:dict(chords=predictions) for name in ('before','after')})])
        comparison_path = root/'comparison.json';comparison_path.write_text(json.dumps(comparison))
        return snapshot_path,comparison_path,root/'alignment.json'

    def test_archive_only_workflow_and_overwrite_protection(self):
        with tempfile.TemporaryDirectory() as directory:
            snapshot,comparison,output = self.fixture(directory)
            result = align_harmony.align(snapshot,comparison,output)
            self.assertEqual(len(result['cases'][0]['chord_tracks']),2)
            self.assertEqual(output.stat().st_mode & 0o777,0o600)
            saved = output.read_bytes()
            with self.assertRaises(FileExistsError):
                align_harmony.align(snapshot,comparison,output)
            self.assertEqual(saved,output.read_bytes())
            snapshot.unlink();comparison.unlink()
            case = json.loads(saved)['cases'][0]
            for track in case['chord_tracks']:
                for name,predictions in case['predictions'].items():
                    self.assertEqual(align_harmony.align_intervals(track['annotation']['data'],predictions),track['variants'][name])

    def test_provenance_or_case_mismatch_leaves_no_artifact(self):
        for change in ('snapshot_hash','annotation_hash','baseline','duplicate','incomplete','source'):
            with self.subTest(change=change),tempfile.TemporaryDirectory() as directory:
                snapshot,comparison,output = self.fixture(directory)
                data = json.loads(comparison.read_text())
                if change=='snapshot_hash':data['snapshot_sha256']='changed'
                elif change=='annotation_hash':data['cases'][0]['reference']['annotation_sha256']='changed'
                elif change=='baseline':data['cases'][0]['variants']['before']['chords']=[]
                elif change=='duplicate':data['cases'].append(data['cases'][0])
                elif change=='incomplete':data['state']='running'
                elif change=='source':data['engines']['before']['text']='changed'
                comparison.write_text(json.dumps(data))
                with self.assertRaises(ValueError):
                    align_harmony.align(snapshot,comparison,output)
                self.assertFalse(output.exists())


if __name__=='__main__':
    unittest.main()

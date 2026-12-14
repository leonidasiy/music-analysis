from copy import deepcopy
import hashlib
import io
import json
from pathlib import Path
import tarfile
import tempfile
import unittest
from unittest.mock import patch

from research.benchmarks import select_openmic_fusion
from research.benchmarks.evaluate_clap_fusion import candidate_prompts, compare_case, validate_fresh
from research.benchmarks.prepare_openmic import prepare
from research.benchmarks.select_openmic_fusion import select


class ClapFusionTests(unittest.TestCase):
    def test_generated_selection_can_prepare_audio_from_the_research_folder(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            manifests = root / 'research/benchmarks'
            manifests.mkdir(parents=True)
            source = root / 'output/openmic/inspection'
            source.mkdir(parents=True)
            audio = b'fixture recording'
            archive = root / 'output/openmic/source.tgz'
            with tarfile.open(archive, 'w:gz') as stream:
                member = tarfile.TarInfo('audio/new.ogg')
                member.size = len(audio)
                stream.addfile(member, io.BytesIO(audio))
            files = {
                'openmic-2018-metadata.csv': 'sample_key,artist_id,track_id,license_url\nnew,artist,1,http://creativecommons.org/licenses/by/4.0/\n',
                'openmic-2018-aggregated-labels.csv': 'sample_key,instrument,relevance\nnew,guitar,1\n',
                'openmic-2018-audio.csv': f'sample_key,md5\nnew,{hashlib.md5(audio).hexdigest()}\n',
                'split01_test.csv': 'new\n',
            }
            for name, text in files.items():
                (source / name).write_text(text)
            previous = dict(cases=[], scoring='fixture', excluded_corrupted_track_ids=[],
                source_files={name: hashlib.sha256((source / name).read_bytes()).hexdigest() for name in files},
                archive=dict(path='../../output/openmic/source.tgz', sha256=hashlib.sha256(archive.read_bytes()).hexdigest()))
            (manifests / 'openmic-pilot.json').write_text(json.dumps(previous))
            output = manifests / 'openmic-fusion.json'
            with patch.object(select_openmic_fusion, 'ROOT', root), \
                 patch.object(select_openmic_fusion, 'select', return_value=['new']), \
                 patch('sys.argv', ['select_openmic_fusion.py', '--output', str(output)]):
                select_openmic_fusion.main()
            prepare(output)
            self.assertEqual((root / 'output/openmic/fusion/new.ogg').read_bytes(), audio)
            self.assertFalse((root / 'research/output').exists())

    def test_prompt_change_preserves_all_descriptions_order_and_duplicates(self):
        labels = ['a recording of an oboe', 'a recording of a violin',
                  'a recording of struck porcelain bowls filled with water',
                  'a recording of a violin']
        self.assertEqual(candidate_prompts(labels), [
            'the sound of oboe playing in music', 'the sound of violin playing in music',
            'the sound of struck porcelain bowls filled with water playing in music',
            'the sound of violin playing in music'])
        for bad in ('piano', 'a recording of '):
            with self.assertRaises(ValueError):
                candidate_prompts([bad])

    def test_fresh_admission_rejects_identity_audio_track_artist_and_partition_overlap(self):
        old = dict(id='old', sha256='old-sha', source_track='old-track',
                   metadata={'artist_id': 'old-artist'})
        fresh = dict(id='new', sha256='new-sha', source_track='new-track',
                     metadata={'artist_id': 'new-artist'}, split='evaluation', source_partition='test')
        manifest = dict(cases=[fresh], evidence=[dict(name='split01_test.csv', text='new\n')])
        validate_fresh(manifest, dict(cases=[old]))
        for field in ('id', 'sha256', 'source_track', 'metadata'):
            broken = deepcopy(manifest)
            broken['cases'][0][field] = deepcopy(old[field])
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate_fresh(broken, dict(cases=[old]))
        broken = deepcopy(manifest)
        broken['cases'][0]['source_partition'] = 'train'
        with self.assertRaises(ValueError):
            validate_fresh(broken, dict(cases=[old]))

    def test_changed_pairs_keep_sparse_disputed_and_duplicate_labels_unscored(self):
        reference = dict(observations=[dict(instrument='guitar', relevance=1),
            dict(instrument='piano', relevance=0), dict(instrument='bass', relevance=.5),
            dict(instrument='violin', relevance=1), dict(instrument='violin', relevance=1)])
        before = dict(displayed=[dict(instrument='Piano', score=.5)])
        after = dict(displayed=[dict(instrument=name, score=.5)
                               for name in ('Guitar', 'Bass guitar', 'Violin', 'oud')])
        saved = deepcopy((reference, before, after))
        comparison = compare_case(reference, before, after)
        self.assertEqual(comparison['observed_changes'], [
            dict(instrument='guitar', target=1, before=False, after=True),
            dict(instrument='piano', target=0, before=True, after=False)])
        self.assertEqual(comparison['unscored_added_names'], ['bass guitar', 'oud', 'violin'])
        self.assertEqual((reference, before, after), saved)

    def test_selection_is_deterministic_license_bounded_and_artist_disjoint(self):
        metadata = {key: dict(artist_id=artist, track_id=key,
                    license_url='http://creativecommons.org/licenses/by/4.0/')
                    for key, artist in [('a', 'one'), ('b', 'two'), ('c', 'two'),
                                        ('d', 'old'), ('e', 'five'), ('f', 'six'), ('g', 'seven')]}
        metadata['e']['license_url'] = 'http://creativecommons.org/licenses/by-nc/4.0/'
        observations = {key: [dict(instrument='guitar', relevance='1')] for key in metadata}
        old = [dict(id='old', metadata={'artist_id': 'old'}, source_track='old-track')]
        partition = {'a', 'b', 'c', 'd', 'e', 'f'}
        selected = select(metadata, observations, old, partition, {'00000f'}, 2)
        self.assertEqual(len(selected), 2)
        self.assertIn('a', selected)
        self.assertEqual(len(set(selected) & {'b', 'c'}), 1)
        self.assertEqual(selected, select(dict(reversed(list(metadata.items()))), observations,
                                         old, partition, {'00000f'}, 2))
        with self.assertRaisesRegex(ValueError, 'Insufficient'):
            select(metadata, observations, old, partition, {'00000f'}, 3)

    def test_duplicate_labels_cannot_inflate_selection_coverage(self):
        metadata = {key: dict(artist_id=key, track_id=key,
                    license_url='http://creativecommons.org/licenses/by/4.0/') for key in ('a', 'b')}
        observations = {'a': [dict(instrument='guitar', relevance=1)] * 3,
                        'b': [dict(instrument='piano', relevance=1)]}
        self.assertEqual(select(metadata, observations, [], set(metadata), set(), 1), ['b'])


if __name__ == '__main__':
    unittest.main()

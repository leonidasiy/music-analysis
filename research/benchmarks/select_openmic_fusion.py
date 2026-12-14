"""Freeze 40 fresh, artist-disjoint CC BY 4.0 OpenMIC test excerpts before inference."""
import argparse
from collections import Counter, defaultdict
from copy import deepcopy
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from research.benchmark_instruments import CLASS_LABELS


def select(metadata, observations, previous, partition, errata, count):
    excluded_ids = {case['id'] for case in previous}
    artists = {case['metadata']['artist_id'] for case in previous}
    tracks = {case['source_track'] for case in previous}
    pool = {key for key, row in metadata.items()
            if key in partition and key not in excluded_ids and row['artist_id']
            and row['artist_id'] not in artists and row['track_id'] not in tracks
            and row['track_id'].zfill(6) not in errata
            and row['license_url'] == 'http://creativecommons.org/licenses/by/4.0/'}
    pairs = {}
    for key in pool:
        groups = defaultdict(list)
        for row in observations[key]:
            groups[row['instrument']].append(float(row['relevance']))
        pairs[key] = [(label, values[0]) for label, values in groups.items()
                      if label in CLASS_LABELS and len(values) == 1 and values[0] in (0., 1.)]
    selected, coverage = [], Counter()
    while len(selected) < count:
        candidates = [key for key in pool if metadata[key]['artist_id'] not in artists]
        if not candidates:
            raise ValueError('Insufficient fresh eligible artists')
        key = max(candidates, key=lambda key: (
            sum(1 / (1 + coverage[pair]) for pair in pairs[key]),
            hashlib.sha256(key.encode()).hexdigest()))
        selected.append(key)
        artists.add(metadata[key]['artist_id'])
        coverage.update(pairs[key])
    return selected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path(__file__).with_name('openmic-fusion.json'))
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Output exists; preserve the frozen selection')
    previous_path = ROOT/'research/benchmarks/openmic-pilot.json'
    previous_bytes = previous_path.read_bytes()
    previous = json.loads(previous_bytes)
    source = ROOT/'output/openmic/inspection'
    for name in ('openmic-2018-metadata.csv', 'openmic-2018-aggregated-labels.csv',
                 'openmic-2018-audio.csv', 'split01_test.csv'):
        if hashlib.sha256((source/name).read_bytes()).hexdigest() != previous['source_files'][name]:
            raise ValueError(f'Source checksum mismatch: {name}')
    with (source/'openmic-2018-metadata.csv').open() as stream:
        metadata = {row['sample_key']: row for row in csv.DictReader(stream)}
    observations = defaultdict(list)
    with (source/'openmic-2018-aggregated-labels.csv').open() as stream:
        for row in csv.DictReader(stream):
            observations[row['sample_key']].append(row)
    with (source/'openmic-2018-audio.csv').open() as stream:
        checksums = dict(list(csv.reader(stream))[1:])
    ids = select(metadata, observations, previous['cases'],
                 set((source/'split01_test.csv').read_text().splitlines()),
                 set(previous['excluded_corrupted_track_ids']), 40)
    manifest = deepcopy({key: value for key, value in previous.items() if key != 'cases'})
    manifest.update(created_at=datetime.now(timezone.utc).isoformat(), cases=[],
        previous_selection=dict(path='openmic-pilot.json', sha256=hashlib.sha256(previous_bytes).hexdigest()),
        selection='40 original test recordings, one per artist; exclude all previously inspected IDs, source tracks, audio hashes and artists. Exact CC BY 4.0 recording grants only; exclude published corrupted tracks. Greedy coverage of unanimous nonduplicate observed nonvoice class/label pairs, sum 1/(1+already-selected pair count), highest SHA256(sample_key) tie-break. Freeze before predictions. Convenience diagnostic, not user prevalence.',
        scoring=previous['scoring'] + ' All duplicate sample/class groups, even agreeing ones, excluded.')
    archive = ROOT/'research/benchmarks'/manifest['archive']['path']
    with archive.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != manifest['archive']['sha256']:
            raise ValueError('Archive checksum mismatch')
    with tarfile.open(archive, 'r|gz') as release:
        for member in release:
            key = Path(member.name).stem
            if not member.isfile() or not member.name.endswith('.ogg') or key not in ids:
                continue
            with release.extractfile(member) as stream:
                content = stream.read()
            if hashlib.md5(content).hexdigest() != checksums[key]:
                raise ValueError(f'Publisher audio checksum mismatch: {key}')
            manifest['cases'].append(dict(id=key, split='evaluation', source_partition='test',
                source_track=metadata[key]['track_id'], archive_member=member.name,
                audio=f'../../output/openmic/fusion/{key}.ogg',
                sha256=hashlib.sha256(content).hexdigest(), publisher_audio_md5=checksums[key],
                metadata=metadata[key], observations=observations[key]))
    if len(manifest['cases']) != len(ids) or len({case['id'] for case in manifest['cases']}) != len(ids):
        raise ValueError('Missing or duplicate selected archive members')
    hashes = {case['sha256'] for case in manifest['cases']}
    if len(hashes) != len(ids) or hashes & {case['sha256'] for case in previous['cases']}:
        raise ValueError('Selected audio duplicates previous or fresh cases')
    manifest['cases'].sort(key=lambda case: case['id'])
    with args.output.open('x') as stream:
        json.dump(manifest, stream, indent=2)
    print('Frozen fresh cases:', len(ids), 'manifest SHA256:',
          hashlib.sha256(args.output.read_bytes()).hexdigest())


if __name__ == '__main__':
    main()

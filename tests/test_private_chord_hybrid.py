"""Private helper contract tests; fixtures are synthetic, not model inference."""
import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch, Mock

import numpy as np
import soundfile as sf

ROOTS = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
QUALITIES = ['min6', 'maj', 'min', 'dim', 'aug', 'sus4', 'sus2', '7', 'maj7', 'min7', 'dim7', 'hdim7', 'minmaj7', 'aug7', '7sus4', 'maj6']


def payload(audio):
    return dict(schema=1, audio_sha256=hashlib.sha256(Path(audio).read_bytes()).hexdigest(),
                duration_seconds=sf.info(audio).frames / 22050, fps=10, roots=ROOTS,
                qualities=QUALITIES, quality_ids=[[1] * 5 + [0] * 5 for _ in ROOTS])


class PrivateHybridTests(unittest.TestCase):
    def setUp(self):
        from research import private_chord_hybrid
        self.h = private_chord_hybrid
        self.audio = np.zeros(22050, dtype=np.float32)
        self.baseline = [{'start': 0.0, 'dur': 1.0, 'chord': 'D:min'}]
        self.env = dict(MUSIC_PRIVATE_CHORD_HYBRID='1', MUSIC_PRIVATE_CHORD_ACK='research-only-noncommercial',
                        MUSIC_PRIVATE_CHORD_PROVIDER=str(Path(__file__).resolve()), MUSIC_PRIVATE_CHORD_PYTHON=sys.executable)

    def invoke(self, change=None, timeout=False, baseline=None, failure=False):
        process = Mock(pid=987654321, returncode=0)
        def launch(command, **kwargs):
            self.assertEqual(command[:3], [sys.executable, '-B', str(Path(__file__).resolve())])
            self.assertFalse(kwargs['shell'])
            self.assertTrue(kwargs['start_new_session'])
            self.assertEqual(kwargs['stdout'], subprocess.DEVNULL)
            self.assertEqual(kwargs['stderr'], subprocess.DEVNULL)
            fd = int(kwargs['env']['PRIVATE_CHORD_PARENT_FD'])
            self.assertIn(fd, kwargs['pass_fds'])
            os.fstat(fd)
            audio, output = command[4], command[6]
            self.assertEqual(sf.info(audio).subtype, 'FLOAT')
            self.assertEqual(sf.info(audio).samplerate, 22050)
            data = payload(audio)
            if change:
                data = change(data)
            Path(output).write_text(data if isinstance(data, str) else json.dumps(data))
            return process
        if timeout:
            process.communicate.side_effect = subprocess.TimeoutExpired('hidden-host-path', 180)
        with patch.dict(os.environ, self.env, clear=True), patch.object(subprocess, 'Popen', side_effect=launch), patch('os.killpg') as kill:
            if failure or timeout:
                with self.assertWarnsRegex(RuntimeWarning, '^Private chord refinement unavailable; using baseline.$'):
                    result = self.h.maybe_refine_chords(self.audio, self.baseline if baseline is None else baseline)
            else:
                result = self.h.maybe_refine_chords(self.audio, self.baseline if baseline is None else baseline)
            process.communicate.assert_called_once_with(timeout=180)
            self.assertTrue(process.wait.called)
            self.assertTrue(kill.called)
            return result

    def test_default_and_no_ack_do_no_io(self):
        for env in ({}, {'MUSIC_PRIVATE_CHORD_HYBRID': '1'}, {'MUSIC_PRIVATE_CHORD_ACK': 'research-only-noncommercial'}):
            with patch.dict(os.environ, env, clear=True), patch('tempfile.TemporaryDirectory', side_effect=AssertionError('IO')), patch.object(subprocess, 'Popen', side_effect=AssertionError('process')):
                self.assertIs(self.h.maybe_refine_chords(object(), self.baseline), self.baseline)

    def test_no_tonal_events_skip(self):
        baseline = [{'start': 0, 'dur': 1, 'chord': 'N'}, {'start': 1, 'dur': 1, 'chord': 'alien'}]
        with patch.dict(os.environ, self.env, clear=True), patch.object(subprocess, 'Popen', side_effect=AssertionError('process')):
            self.assertIs(self.h.maybe_refine_chords(object(), baseline), baseline)

    def test_selects_native_order_quality_conditioned_on_root(self):
        def change(d):
            d['quality_ids'][2] = [8] * 5 + [9] * 5
            return d
        result = self.invoke(change)
        self.assertIn('private experimental', result.backend_description)
        self.assertEqual(result, [{'start': 0.0, 'dur': 0.5, 'chord': 'D:maj7'}, {'start': 0.5, 'dur': 0.5, 'chord': 'D:min7'}])

    def test_preserves_root_unknowns_and_microgaps(self):
        baseline = [{'start': 0.003, 'dur': 0.197, 'chord': 'C#:min'},
                    {'start': 0.200000000001, 'dur': 0.1, 'chord': 'C#:maj'},
                    {'start': 0.31, 'dur': 0.1, 'chord': 'N'},
                    {'start': 0.42, 'dur': 0.1, 'chord': 'X'},
                    {'start': 0.53, 'dur': 0.1, 'chord': 'C:alien'}]
        result = self.invoke(baseline=baseline)
        self.assertEqual(len(result), len(baseline))
        for before, after in zip(baseline, result):
            self.assertEqual((before['start'], before['dur']), (after['start'], after['dur']))
        self.assertEqual([x['chord'] for x in result], ['C#:maj', 'C#:maj', 'N', 'X', 'C:alien'])

    def test_malformed_protocol_falls_back_same_object(self):
        changes = [lambda d: '{', lambda d: dict(d, schema=True), lambda d: dict(d, schema=2),
                   lambda d: dict(d, audio_sha256='bad'), lambda d: dict(d, duration_seconds=float('nan')),
                   lambda d: dict(d, duration_seconds=2), lambda d: dict(d, fps=True),
                   lambda d: dict(d, roots=list(reversed(ROOTS))), lambda d: dict(d, qualities=['maj'] * 16),
                   lambda d: dict(d, quality_ids=[[True] * 10] * 12),
                   lambda d: dict(d, quality_ids=[[16] * 10] * 12),
                   lambda d: dict(d, quality_ids=[[0] * 10] * 11),
                   lambda d: dict(d, quality_ids=[[0] * 3] * 12),
                   lambda d: dict(d, quality_ids=[[]] * 12),
                   lambda d: dict(d, quality_ids=[[0] * 9] + [[0] * 10] * 11)]
        for change in changes:
            with self.subTest(change=change):
                self.assertIs(self.invoke(change, failure=True), self.baseline)

    def test_timeout_falls_back_and_reaps(self):
        self.assertIs(self.invoke(timeout=True), self.baseline)

    def test_relative_provider_and_python_refused(self):
        for key in ('MUSIC_PRIVATE_CHORD_PROVIDER', 'MUSIC_PRIVATE_CHORD_PYTHON'):
            env = dict(self.env, **{key: 'relative'})
            with patch.dict(os.environ, env, clear=True), patch.object(subprocess, 'Popen', side_effect=AssertionError('launch')), self.assertWarns(RuntimeWarning):
                self.assertIs(self.h.maybe_refine_chords(self.audio, self.baseline), self.baseline)

    def test_final_hook_without_packaged_helper(self):
        import ast
        import builtins
        source = Path(__file__).resolve().parents[1] / 'chord_model.py'
        tree = ast.parse(source.read_text())
        predict = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'predict_chords')
        last_loop = max(i for i, n in enumerate(predict.body) if isinstance(n, ast.For))
        wrapper = ast.parse('def hook(audio, result):\n    pass\n')
        wrapper.body[0].body = predict.body[last_loop + 1:]
        # This isolated AST tail exercises the quality hook with full BTC off;
        # the real callable's BTC fallback state is local and tested separately.
        scope = {'btc_failed': False}
        exec(compile(ast.fix_missing_locations(wrapper), '<final-hook>', 'exec'), scope)
        real_import = builtins.__import__
        attempts = []
        def missing(name, *args, **kwargs):
            if name == 'research.private_chord_hybrid':
                attempts.append(name)
                raise ImportError('private host path must never be reported')
            return real_import(name, *args, **kwargs)
        with patch('builtins.__import__', side_effect=missing):
            with patch.dict(os.environ, {}, clear=True):
                self.assertIs(scope['hook'](self.audio, self.baseline), self.baseline)
                self.assertFalse(attempts)
            with patch.dict(os.environ, self.env, clear=True), self.assertWarnsRegex(RuntimeWarning, '^Private chord refinement unavailable; using baseline.$'):
                self.assertIs(scope['hook'](self.audio, self.baseline), self.baseline)

    def test_real_synthetic_provider_and_parent_fd(self):
        with patch.dict(os.environ, self.env, clear=True):
            result = self.h.maybe_refine_chords(self.audio, self.baseline)
        self.assertEqual([e['chord'] for e in result], ['D:maj', 'D:min6'])


if __name__ == '__main__':
    if '--audio' in sys.argv:
        os.fstat(int(os.environ['PRIVATE_CHORD_PARENT_FD']))
        audio = sys.argv[sys.argv.index('--audio') + 1]
        output = sys.argv[sys.argv.index('--output') + 1]
        if any(p.is_symlink() for p in (Path(output), *Path(output).parents)):
            raise ValueError('owned temporary output must be canonical')
        Path(output).write_text(json.dumps(payload(audio)))
    else:
        unittest.main()

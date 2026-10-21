from pathlib import Path
import json
import tempfile
import unittest
from unittest.mock import patch

import librosa
import numpy as np
import soundfile as sf

import analyzer


@patch.object(analyzer, 'predict_chords', new=lambda wave: [dict(chord='N', start=0., dur=len(wave)/22050)])
class RelativeRMSDynamicsTests(unittest.TestCase):
    def signal(self):
        sr = 22050
        t = np.arange(sr*8)/sr
        amplitudes = np.repeat([.2,.02,.002,.0002],sr*2)
        return (amplitudes*np.sin(2*np.pi*220*t)).astype(np.float32),sr

    def test_positive_peak_normalization_matches_relative_db_oracle(self):
        rms = np.array([.1,.01,.001,.0001,0],dtype=np.float32)
        original = rms.copy()
        for gain in (1.,.01,1e-4,1e-6):
            actual = analyzer._relative_rms_db(rms*gain)
            np.testing.assert_allclose(actual,[0,-20,-40,-60,-80],rtol=0,atol=1e-4)
        np.testing.assert_array_equal(rms,original)

    def test_zero_rms_retains_existing_silence_contract(self):
        rms = np.zeros(20,dtype=np.float32)
        np.testing.assert_array_equal(analyzer._relative_rms_db(rms),
            librosa.amplitude_to_db(rms,ref=np.max))

    def test_exact_silence_has_nullable_dynamics_across_rates_and_durations(self):
        for sr in (8000,16000,22050,48000):
            for seconds in (.25,3,10):
                with self.subTest(sr=sr,seconds=seconds), tempfile.TemporaryDirectory() as directory:
                    path=Path(directory)/'silence.wav'
                    sf.write(path,np.zeros(int(sr*seconds),dtype=np.float32),sr,subtype='FLOAT')
                    with patch.object(analyzer,'_ensemble_instruments',return_value=([],[],[],[])):
                        report=analyzer.analyze(str(path),max_duration_s=300)
                self.assertEqual(report['global_dynamics'],dict(mean_db=None,range_db=None,
                    status='unavailable',reason='digital_silence'))
                self.assertTrue(report['dynamics_curve'])
                self.assertTrue(all(p['db'] is None for p in report['dynamics_curve']))
                frames=len(librosa.feature.rms(y=np.zeros(round(seconds*22050)),hop_length=512)[0])
                times=librosa.frames_to_time(np.arange(frames),sr=22050,hop_length=512)
                self.assertEqual([p['t'] for p in report['dynamics_curve']],
                    [round(float(t),1) for t in times[::max(1,frames//300)]])
                if seconds>=3:
                    self.assertTrue(report['sections'])
                for section in report['sections']:
                    self.assertEqual(section['dynamics'],dict(mean_db=None,min_db=None,max_db=None,
                        marking=None,status='unavailable',reason='digital_silence'))
                self.assertEqual(json.loads(json.dumps(report,allow_nan=False)),report)

    def test_very_quiet_nonzero_and_silent_passages_keep_numeric_dynamics(self):
        wave,sr=self.signal()
        wave[:sr]=0
        with tempfile.TemporaryDirectory() as directory:
            for gain in (1.,1e-8):
                with self.subTest(gain=gain):
                    path=Path(directory)/'quiet.wav'
                    sf.write(path,wave*gain,sr,subtype='FLOAT')
                    with patch.object(analyzer,'_ensemble_instruments',return_value=([],[],[],[])):
                        report=analyzer.analyze(str(path),max_duration_s=300)
                    self.assertEqual(set(report['global_dynamics']),{'mean_db','range_db'})
                    self.assertTrue(all(p['db'] is not None for p in report['dynamics_curve']))
                    self.assertEqual(min(p['db'] for p in report['dynamics_curve']),-80.)
                    self.assertTrue(all(s['dynamics']['marking'] is not None for s in report['sections']))

    def test_full_analysis_chart_and_global_dynamics_are_gain_invariant(self):
        wave,sr = self.signal()
        reports = []
        with tempfile.TemporaryDirectory() as directory:
            for name,gain in [('normal',1.),('quiet',1e-4)]:
                path = Path(directory)/(name+'.wav')
                sf.write(path,wave*gain,sr,subtype='FLOAT')
                with patch.object(analyzer,'_ensemble_instruments',return_value=([],[],[],[])):
                    reports.append(analyzer.analyze(str(path),max_duration_s=300))
        self.assertEqual(reports[0]['dynamics_curve'],reports[1]['dynamics_curve'])
        self.assertEqual(reports[0]['global_dynamics'],reports[1]['global_dynamics'])

    def test_section_sustain_fraction_uses_the_same_relative_measurement(self):
        wave,sr = self.signal()
        normal = analyzer._section_articulation(wave,sr,0,8,[])
        quiet = analyzer._section_articulation(wave*1e-4,sr,0,8,[])
        self.assertEqual(normal['metrics']['sustain_frac'],quiet['metrics']['sustain_frac'])


if __name__ == '__main__':
    unittest.main()

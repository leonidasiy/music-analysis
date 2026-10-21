"""Regressions for identical input reuse across DSP consumers."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import librosa
import numpy as np
import soundfile as sf

import analyzer


@patch.object(analyzer, 'predict_chords', new=lambda wave: [dict(chord='N', start=0., dur=len(wave)/22050)])
class DSPReuseTests(unittest.TestCase):
    def signal(self,seconds=4):
        y=np.zeros(int(seconds*22050),dtype=np.float32)
        for i in range(0,len(y),5512):
            length=min(200,len(y)-i)
            y[i:i+length]=np.hanning(length)
        return y

    def test_tempo_reuses_identical_onset_evidence(self):
        y=self.signal()
        onset=librosa.onset.onset_strength(y=y,sr=22050)
        expected=analyzer._estimate_tempo(y,22050)
        with patch.object(librosa.onset,'onset_strength',side_effect=AssertionError('Duplicate onset calculation')):
            self.assertEqual(analyzer._estimate_tempo(y,22050,onset=onset),expected)
        self.assertIsNone(analyzer._estimate_tempo(np.zeros(22050),22050,onset=onset)['tempo_bpm'])

    def test_meter_reuses_distinct_mean_and_median_features(self):
        y=self.signal(8)
        expected=analyzer._estimate_time_signature(y,22050)
        onsets=tuple(librosa.onset.onset_strength(y=y,sr=22050,aggregate=aggregate) for aggregate in (np.mean,np.median))
        with patch.object(librosa.onset,'onset_strength',side_effect=AssertionError('Duplicate onset calculation')):
            self.assertEqual(analyzer._estimate_time_signature(y,22050,onsets=onsets),expected)

    def test_meter_accepts_exact_precomputed_rms_without_mutating_it(self):
        y=self.signal(12)
        onsets=(np.linspace(0,1,516,dtype=np.float32),np.linspace(1,0,516,dtype=np.float32))
        rms=librosa.feature.rms(y=y,hop_length=512)[0]
        original=rms.copy()
        beat_frames=np.arange(0,240,12,dtype=int)
        with patch.object(librosa.beat,'beat_track',return_value=(120.,beat_frames)):
            expected=analyzer._estimate_time_signature(y,22050,onsets=onsets)
            with patch.object(librosa.feature,'rms',side_effect=AssertionError('Duplicate RMS calculation')):
                actual=analyzer._estimate_time_signature(y,22050,onsets=onsets,rms=rms)
        self.assertEqual(actual,expected)
        np.testing.assert_array_equal(rms,original)

    def test_key_reuses_raw_chroma_without_changing_candidates(self):
        t=np.arange(88200)/22050
        y=sum(np.sin(2*np.pi*f*t) for f in (261.6256,329.6276,391.9954)).astype(np.float32)
        expected=analyzer._estimate_key(y,22050)
        raw=librosa.feature.chroma_cqt(y=y,sr=22050,norm=None)
        with patch.object(librosa.feature,'chroma_cqt',side_effect=AssertionError('Duplicate CQT')):
            self.assertEqual(analyzer._estimate_key(y,22050,raw_chroma=raw),expected)

    def test_articulation_reuses_exact_onsets_and_preserves_flatness(self):
        y=self.signal()
        expected=analyzer._section_articulation(y,22050,0,4,[])
        onsets=librosa.onset.onset_detect(y=y,sr=22050,hop_length=256,units='time')
        with patch.object(librosa.onset,'onset_detect',side_effect=AssertionError('Duplicate onset detection')):
            self.assertEqual(analyzer._section_articulation(y,22050,0,4,[],onsets=onsets),expected)
        flatness=round(float(librosa.feature.spectral_flatness(y=y).mean()),4)
        self.assertEqual(expected['metrics']['flatness'],flatness)

    def test_articulation_reuses_exact_precomputed_rms_without_mutation(self):
        y=self.signal()
        onsets=librosa.onset.onset_detect(y=y,sr=22050,hop_length=256,units='time')
        rms=librosa.feature.rms(y=y,hop_length=512)[0]
        original=rms.copy()
        expected=analyzer._section_articulation(y,22050,0,4,[],onsets=onsets)
        with patch.object(librosa.feature,'rms',side_effect=AssertionError('Duplicate RMS calculation')), \
             patch.object(librosa.onset,'onset_detect',side_effect=AssertionError('Duplicate onset detection')):
            actual=analyzer._section_articulation(y,22050,0,4,[],onsets=onsets,rms=rms)
        self.assertEqual(actual,expected)
        np.testing.assert_array_equal(rms,original)

    def test_full_input_shares_rms_but_rounded_truncation_keeps_section_rms(self):
        original_rms=librosa.feature.rms
        original_meter=analyzer._estimate_time_signature
        original_articulation=analyzer._section_articulation
        beat_calls=[]
        def enough_beats(*,onset_envelope=None,y=None,sr=None,hop_length=None,**kwargs):
            count=len(onset_envelope) if onset_envelope is not None else len(y)//hop_length
            beat_calls.append(count)
            return 120.,np.arange(0,max(0,count-1),16,dtype=int)

        for seconds,expected_calls,section_reuses in ((6.,1,True),(6.04,2,False)):
            with self.subTest(seconds=seconds), tempfile.TemporaryDirectory() as directory:
                path=Path(directory)/'input.wav'
                sf.write(path,self.signal(seconds),22050,subtype='FLOAT')
                rms_results=[]
                def record_rms(*args,**kwargs):
                    result=original_rms(*args,**kwargs)
                    rms_results.append(result)
                    return result
                with patch.object(librosa.feature,'rms',side_effect=record_rms), \
                     patch.object(librosa.beat,'beat_track',side_effect=enough_beats), \
                     patch.object(analyzer.ss,'find_peaks',return_value=(np.array([],dtype=int),{})), \
                     patch.object(analyzer,'_estimate_time_signature',wraps=original_meter) as meter, \
                     patch.object(analyzer,'_section_articulation',wraps=original_articulation) as articulation, \
                     patch.object(analyzer,'_ensemble_instruments',return_value=([],[],[],[])):
                    report=analyzer.analyze(str(path),max_duration_s=300)
                self.assertEqual(len(report['sections']),1)
                self.assertEqual(len(rms_results),expected_calls)
                meter_rms=meter.call_args.kwargs['rms']
                np.testing.assert_array_equal(meter_rms,rms_results[0][0])
                self.assertTrue(np.shares_memory(meter_rms,rms_results[0]))
                if section_reuses:
                    articulation_rms=articulation.call_args.kwargs['rms']
                    np.testing.assert_array_equal(articulation_rms,rms_results[0][0])
                    self.assertTrue(np.shares_memory(articulation_rms,rms_results[0]))
                else:
                    self.assertIsNone(articulation.call_args.kwargs['rms'])
                    self.assertLess(int(report['sections'][0]['end']*22050),sf.info(path).frames)
        self.assertEqual(len(beat_calls),2)

    def test_subsecond_articulation_fallback_computes_rms_after_padding(self):
        y=self.signal(.5)
        original_rms=librosa.feature.rms
        observed_lengths=[]
        def record_rms(*args,**kwargs):
            observed_lengths.append(len(kwargs['y']))
            return original_rms(*args,**kwargs)
        with patch.object(librosa.feature,'rms',side_effect=record_rms):
            result=analyzer._section_articulation(y,22050,0,.5,[])
        self.assertEqual(observed_lengths,[22050])
        self.assertIsNotNone(result['metrics']['sustain_frac'])

    def test_workflow_decodes_once_and_reuses_only_unpadded_full_section_onsets(self):
        with tempfile.TemporaryDirectory() as directory:
            for seconds,expected_calls in ((3.,1),(3.14159,2),(1.,1)):
                with self.subTest(seconds=seconds):
                    path=Path(directory)/'input.wav'
                    sf.write(path,self.signal(seconds),22050,subtype='FLOAT')
                    calls=[];original=librosa.onset.onset_detect
                    def record(*args,**kwargs):
                        if 'y' in kwargs and kwargs.get('hop_length')==256:
                            calls.append(len(kwargs['y']))
                        return original(*args,**kwargs)
                    with patch.object(analyzer,'_ensemble_instruments',return_value=([],[],[],[])), \
                         patch.object(librosa,'load',wraps=librosa.load) as load, \
                         patch.object(librosa.onset,'onset_detect',side_effect=record):
                        report=analyzer.analyze(str(path),max_duration_s=300)
                    self.assertEqual(load.call_count,1)
                    self.assertIsNone(load.call_args.kwargs['sr'])
                    self.assertEqual(len(calls),expected_calls)
                    self.assertEqual(report['file'],'input.wav')


if __name__=='__main__':
    unittest.main()

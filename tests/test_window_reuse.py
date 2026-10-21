from contextlib import ExitStack
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

import numpy as np
import soundfile as sf
import torch

import analyzer


@patch.object(analyzer, 'predict_chords', new=lambda wave: [dict(chord='N', start=0., dur=len(wave)/22050)])
class WindowInstrumentReuseTests(unittest.TestCase):
    def fake_source(self, rate):
        def values(wave):
            return torch.stack((wave.mean(),wave.flatten()[-1]))
        if rate==16000:
            model=SimpleNamespace(extract_features=Mock(side_effect=lambda wave:(values(wave)[None,:],)))
            return analyzer._beats_scores,(model,{0:'/a',1:'/b'},None),model.extract_features
        if rate==32000:
            model=Mock(side_effect=lambda wave:(values(wave)[None,:],None))
            return analyzer._eff_scores,(model,lambda wave:wave,['a','b']),model
        model=Mock(side_effect=lambda input:SimpleNamespace(audio_embeds=torch.cat((values(input),torch.ones(1)))[None,:]))
        proc=lambda **kwargs:dict(input=torch.from_numpy(kwargs['audio'][0].copy())[None,:])
        return analyzer._clap_scores,(proc,None,model),model

    def patches(self):
        stack=ExitStack()
        stack.enter_context(patch.object(analyzer,'_device',return_value=torch.device('cpu')))
        stack.enter_context(patch.object(analyzer,'_clap_labels',return_value=['a recording of a piano','a recording of a flute']))
        stack.enter_context(patch.object(analyzer,'_load_world_instruments',return_value=[]))
        stack.enter_context(patch.object(analyzer,'_clap_text_embeddings',return_value=torch.tensor([[1.,0.,0.],[0.,1.,0.]])))
        return stack

    def check_source(self, rate):
        wave=np.linspace(0,1,15*rate,dtype=np.float32)
        ranges=[(0,len(wave)),(0,10*rate),(int(2.5*rate),int(12.5*rate)),
                (5*rate,15*rate),(int(1.25*rate),int(11.25*rate)),(0,10*rate-1)]
        score,pack,model=self.fake_source(rate)
        with self.patches():
            expected=[score(pack,wave[a:b]) for a,b in ranges]
            self.assertEqual(model.call_count,8)
            model.reset_mock()
            cache={}
            actual=[score(pack,wave[a:b],window_scores=cache,offset=a) for a,b in ranges]
            self.assertEqual(actual,expected)
            self.assertEqual(model.call_count,5)
            self.assertEqual(set(cache),{(rate,0,10*rate),(rate,int(2.5*rate),int(12.5*rate)),
                (rate,5*rate,15*rate),(rate,int(1.25*rate),int(11.25*rate)),(rate,0,10*rate-1)})
            self.assertTrue(all(isinstance(v,torch.Tensor) for v in cache.values()))
            if rate==48000:
                actual[1][1][0]['score']=100
                self.assertEqual(score(pack,wave[:10*rate],window_scores=cache),expected[1])
            else:
                actual[1][1].clear()
                self.assertEqual(score(pack,wave[:10*rate],window_scores=cache),expected[1])
            self.assertEqual(model.call_count,5)

    def test_beats_keeps_scores_and_coverage_for_exact_windows(self):
        self.check_source(16000)

    def test_efficientat_keeps_scores_and_coverage_for_exact_windows(self):
        self.check_source(32000)

    def test_clap_keeps_relative_scores_cosines_and_coverage_for_exact_windows(self):
        self.check_source(48000)

    def test_rate_namespaces_do_not_share_tensor_entries(self):
        cache={};models=[]
        with self.patches():
            for rate in (16000,32000,48000):
                score,pack,model=self.fake_source(rate);models.append(model)
                score(pack,np.linspace(0,1,16000,dtype=np.float32),window_scores=cache)
        self.assertEqual(set(cache),{(rate,0,16000) for rate in (16000,32000,48000)})
        self.assertEqual([model.call_count for model in models],[1,1,1])

    def test_omitting_the_cache_does_not_reuse_between_calls(self):
        with self.patches():
            for rate in (16000,32000,48000):
                score,pack,model=self.fake_source(rate)
                wave=np.zeros(15*rate,dtype=np.float32)
                score(pack,wave);score(pack,wave)
                self.assertEqual(model.call_count,6)

    def test_inference_failure_is_not_cached_and_the_error_propagates(self):
        score,pack,model=self.fake_source(16000)
        successful=model.side_effect
        model.side_effect=RuntimeError('model failed')
        cache={}
        with self.patches():
            with self.assertRaisesRegex(RuntimeError,'model failed'):
                score(pack,np.ones(16000,dtype=np.float32),window_scores=cache)
            self.assertEqual(cache,{})
            model.side_effect=successful
            score(pack,np.ones(16000,dtype=np.float32),window_scores=cache)
        self.assertEqual(model.call_count,2)
        self.assertEqual(set(cache),{(16000,0,16000)})

    def test_analyze_shares_one_recording_cache_and_supplies_original_offsets(self):
        calls=[]
        def ensemble(*args,**kwargs):
            calls.append((kwargs['window_scores'],kwargs.get('start',0),tuple(map(len,args))))
            return [],[],[],[]
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'tone.wav'
            sf.write(path,.1*np.sin(2*np.pi*220*np.arange(9*22050)/22050),22050,subtype='FLOAT')
            with patch.object(analyzer,'_ensemble_instruments',side_effect=ensemble), \
                 patch.object(analyzer,'_estimate_tempo',return_value=dict(tempo_bpm=None)), \
                 patch.object(analyzer,'_estimate_time_signature',return_value=None), \
                 patch.object(analyzer.ss,'find_peaks',return_value=(np.array([172]),{})):
                for _ in range(2):analyzer.analyze(str(path),max_duration_s=300)
        self.assertEqual([call[1] for call in calls],[0,0.,4.,0,0.,4.])
        self.assertTrue(all(call[0] is calls[0][0] for call in calls[:3]))
        self.assertTrue(all(call[0] is calls[3][0] for call in calls[3:]))
        self.assertIsNot(calls[0][0],calls[3][0])
        for call,seconds in zip(calls[1:3],(4,5)):
            self.assertEqual(call[2],tuple(seconds*rate for rate in (16000,32000,48000)))


if __name__=='__main__':
    unittest.main()

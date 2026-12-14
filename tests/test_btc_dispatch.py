"""Behavioral tests of the real app's optional full BTC dispatch, no acoustic claims."""
import os
import sys
import types
import unittest
from unittest.mock import Mock, patch
import numpy as np
import torch
import chord_model

class BTCDispatchTests(unittest.TestCase):
    def setUp(self):
        self.audio=np.full(4410,0.2,dtype=np.float32)
        self.env=patch.dict(os.environ,{'MUSIC_CHORD_BACKEND':'btc','MUSIC_PRIVATE_CHORD_ACK':'research-only-noncommercial','MUSIC_PRIVATE_CHORD_HYBRID':'0'})
        self.env.start();self.addCleanup(self.env.stop)
    def test_btc_success_bypasses_ace_and_quality_hybrid(self):
        result=type('Events',(list,),{'backend_description':'BTC-CL private noncommercial'})([{'chord':'D:min','start':0.,'dur':0.2}])
        predict=Mock(return_value=result)
        module=types.ModuleType('research.btc_chord_model');module.predict_chords=predict
        with patch.dict(sys.modules,{'research.btc_chord_model':module}),patch.object(chord_model,'_load_model',side_effect=AssertionError('ACE must not run')):
            self.assertIs(chord_model.predict_chords(self.audio),result)
        np.testing.assert_array_equal(predict.call_args.args[0],self.audio)
        predict.assert_called_once()
    def test_ack_missing_never_imports_btc(self):
        with patch.dict(os.environ,{'MUSIC_PRIVATE_CHORD_ACK':''}),patch.dict(sys.modules,{'research.btc_chord_model':None}),patch.object(chord_model,'_load_model',return_value=object()),patch.object(chord_model,'_cqt_features',return_value=torch.zeros(1)),patch.object(chord_model,'_predict_segment',return_value=(np.array([[0.,20.]]),['C:maj'])):
            with self.assertWarnsRegex(RuntimeWarning,'BTC'):
                out=chord_model.predict_chords(self.audio)
        self.assertEqual(out[0]['chord'],'C:maj')
        self.assertIn('fallback',out.backend_description)
    def test_provider_failure_warns_and_preserves_ace_output(self):
        module=types.ModuleType('research.btc_chord_model');module.predict_chords=Mock(side_effect=ValueError('invalid checkpoint'))
        with patch.dict(sys.modules,{'research.btc_chord_model':module}),patch.object(chord_model,'_load_model',return_value=object()),patch.object(chord_model,'_cqt_features',return_value=torch.zeros(1)),patch.object(chord_model,'_predict_segment',return_value=(np.array([[0.,20.]]),['C:maj'])):
            with self.assertWarnsRegex(RuntimeWarning,'BTC'):
                out=chord_model.predict_chords(self.audio)
        self.assertEqual(list(out),[{'chord':'C:maj','start':0.,'dur':0.2}])
        self.assertIn('fallback',out.backend_description.lower())
        self.assertIn('Consonance',out.backend_description)
        self.assertNotIn('invalid checkpoint',out.backend_description)
    def test_off_keeps_existing_output_without_optional_import(self):
        with patch.dict(os.environ,{'MUSIC_CHORD_BACKEND':''}),patch.dict(sys.modules,{'research.btc_chord_model':None}),patch.object(chord_model,'_load_model',return_value=object()),patch.object(chord_model,'_cqt_features',return_value=torch.zeros(1)),patch.object(chord_model,'_predict_segment',return_value=(np.array([[0.,20.]]),['C:maj'])):
            out=chord_model.predict_chords(self.audio)
        self.assertEqual(out,[{'chord':'C:maj','start':0.,'dur':0.2}])
        self.assertIs(type(out),list)
    def test_silence_preserves_no_model_path(self):
        with patch.object(chord_model,'_load_model',side_effect=AssertionError('model')):
            self.assertEqual(chord_model.predict_chords(np.zeros(4410,dtype=np.float32)),[{'chord':'N','start':0.,'dur':0.2}])

if __name__=='__main__':unittest.main()

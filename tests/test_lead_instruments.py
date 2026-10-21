from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

import numpy as np
import soundfile as sf
import torch

import analyzer


class LeadInstrumentTests(unittest.TestCase):
    def rows(self, *values):
        return [dict(instrument=str(i), similarity=value) for i, value in enumerate(values)]

    def test_absolute_cutoff_and_strict_gap_boundaries(self):
        self.assertEqual(analyzer._select_leads([]), [])
        self.assertEqual(analyzer._select_leads(self.rows(.349, .348)), [])
        self.assertEqual(analyzer._select_leads(self.rows(.35)), ['0'])
        self.assertEqual(analyzer._select_leads(self.rows(.80, .78)), ['0'])
        self.assertEqual(analyzer._select_leads(self.rows(.80, .780001)), ['0', '1'])
        self.assertEqual(analyzer._select_leads(self.rows(.36, .349)), ['0'])

    def test_compare_every_candidate_to_top_and_cap_at_three(self):
        self.assertEqual(analyzer._select_leads(self.rows(.40, .385, .37)), ['0', '1'])
        self.assertEqual(analyzer._select_leads(self.rows(.40, .40, .40, .40)), ['0', '1', '2'])
        for value in (float('nan'), float('inf'), -float('inf')):
            with self.assertRaisesRegex(ValueError, 'finite'):
                analyzer._select_leads(self.rows(value))

    def test_role_scores_reuse_audio_and_text_without_presence_scaling(self):
        prompts = []
        def processor(**kwargs):
            prompts.extend(kwargs['text'])
            return dict(input_ids=torch.arange(len(kwargs['text'])))
        vectors = torch.tensor([[.08, np.sqrt(1-.08**2)], [.07, np.sqrt(1-.07**2)],
                                [.06, np.sqrt(1-.06**2)]], dtype=torch.float32)
        tm = Mock(return_value=SimpleNamespace(text_embeds=vectors))
        am = Mock(side_effect=AssertionError('Audio embedding already cached'))
        names = [dict(instrument=name, score=1., coverage=1.) for name in ('Piano', 'Vocal', 'Choir')]
        cache={(48000, 0, 48000):torch.tensor([1., 0.]),
               (48000, 48000, 96000):torch.tensor([0., 1.])}
        texts={}
        with patch.object(analyzer, '_load_clap', return_value=(processor,tm,am)), \
             patch.object(analyzer, '_device', return_value='cpu'):
            rows=analyzer._lead_scores(np.zeros(48000), names, window_scores=cache, text_embeddings=texts)
            other=analyzer._lead_scores(np.zeros(48000), [dict(row,score=.2,coverage=.1) for row in names],
                                       window_scores=cache,text_embeddings=texts)
            section=analyzer._lead_scores(np.zeros(48000), names, window_scores=cache,
                                         offset=48000,text_embeddings=texts)
        self.assertEqual(rows,other)
        self.assertEqual(analyzer._select_leads(rows), [])
        self.assertTrue(all(row['similarity']>.9 for row in section))
        self.assertEqual(tm.call_count,1)
        am.assert_not_called()
        self.assertEqual(prompts, ['The main melody or solo in this music is performed by the piano.',
                                  'The main melody or solo in this music is performed by a singer.',
                                  'The main melody or solo in this music is performed by a choir.'])

    def test_empty_pool_skips_models_and_model_failures_propagate(self):
        with patch.object(analyzer,'_load_clap',side_effect=AssertionError('No candidates')):
            self.assertEqual(analyzer._lead_scores(np.zeros(48000),[]),[])
        proc=lambda **kwargs:dict(input_ids=torch.ones(1))
        with patch.object(analyzer,'_load_clap',return_value=(proc,Mock(side_effect=RuntimeError('encoder failed')),None)), \
             patch.object(analyzer,'_device',return_value='cpu'):
            with self.assertRaisesRegex(RuntimeError,'encoder failed'):
                analyzer._lead_scores(np.zeros(48000),[dict(instrument='Vocal')])

    def test_nonfinite_model_output_is_rejected(self):
        proc=lambda **kwargs:dict(input_ids=torch.ones(1))
        tm=lambda **kwargs:SimpleNamespace(text_embeds=torch.tensor([[float('nan'),1.]]))
        with patch.object(analyzer,'_load_clap',return_value=(proc,tm,None)), \
             patch.object(analyzer,'_device',return_value='cpu'):
            with self.assertRaisesRegex(ValueError,'finite'):
                analyzer._lead_scores(np.zeros(48000),[dict(instrument='Vocal')],
                    window_scores={(48000,0,48000):torch.tensor([1.,0.])})

    @patch.object(analyzer,'predict_chords',new=lambda wave:[])
    def test_analyze_uses_filtered_candidates_and_independent_section_audio(self):
        global_rows=[dict(instrument='Piano',score=.9),dict(instrument='Vocal',score=.8),dict(instrument='Harp',score=.19)]
        second=[dict(instrument='Piano',score=.9),dict(instrument='Flute',score=.99)]
        role_scores=[[dict(instrument='Piano',similarity=.08),dict(instrument='Vocal',similarity=.07)],
                     [dict(instrument='Vocal',similarity=.55),dict(instrument='Piano',similarity=.54)],
                     [dict(instrument='Piano',similarity=.2)]]
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'tone.wav'
            sf.write(path,.1*np.sin(2*np.pi*220*np.arange(9*22050)/22050),22050,subtype='FLOAT')
            with patch.object(analyzer,'_ensemble_instruments',side_effect=[(global_rows,[],[],[]),(global_rows,[],[],[]),(second,[],[],[])]), \
                 patch.object(analyzer,'_lead_scores',side_effect=role_scores) as role, \
                 patch.object(analyzer.ss,'find_peaks',return_value=(np.array([172]),{})):
                report=analyzer.analyze(str(path))
        self.assertEqual(report['lead_instruments'],[])
        self.assertEqual([s['lead_instruments'] for s in report['sections']],[['Vocal','Piano'],[]])
        self.assertAlmostEqual(len(role.call_args_list[0].args[0]),9*48000,delta=1)
        self.assertEqual([len(call.args[0]) for call in role.call_args_list[1:]],[4*48000,5*48000])
        self.assertEqual([[r['instrument'] for r in call.args[1]] for call in role.call_args_list],
                         [['Piano','Vocal','Piano'],['Piano','Vocal'],['Piano']])
        self.assertEqual(report['lead_analysis']['gap'],.02)
        self.assertEqual(report['lead_analysis']['threshold'],.35)
        self.assertEqual(report['global_instruments'],global_rows[:2])
        self.assertEqual(report['sections'][1]['instruments'],second[:1])


if __name__=='__main__':unittest.main()

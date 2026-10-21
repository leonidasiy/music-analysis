import unittest
from unittest.mock import patch

import numpy as np
import torch

import analyzer


class CoreDescriptionTests(unittest.TestCase):
    def test_descriptions_use_musical_families_and_keep_vocals_unmapped(self):
        with patch.object(analyzer, '_family_map', return_value={'bassoon': 'Woodwinds', 'accordion': 'Free reeds'}), \
             patch.object(analyzer, '_report_family_map', side_effect=AssertionError('Display headings are not musical families')):
            descriptions = dict(analyzer._core_clap_descriptions())
        self.assertEqual(descriptions, {
            'a recording of a bassoon, a musical instrument in the woodwinds family': 'bassoon',
            'a recording of an accordion, a musical instrument in the free reeds family': 'accordion',
        })
        self.assertNotIn('vocals singing', descriptions.values())

    def test_original_core_and_world_prompts_keep_their_order_and_content(self):
        original = list(analyzer._CLAP_CORE_LABELS)
        vocabulary = [dict(name='source instrument', desc_prompt='a source sound')]
        with patch.object(analyzer, '_family_map', return_value={'bassoon': 'Woodwinds'}), \
             patch.object(analyzer, '_load_world_instruments', return_value=vocabulary):
            labels = analyzer._build_clap_labels()
        self.assertEqual(labels, original + [
            'a recording of source instrument', 'a recording of a source sound',
            'a recording of a bassoon, a musical instrument in the woodwinds family'])
        self.assertEqual(analyzer._CLAP_CORE_LABELS, original)

    def test_core_descriptions_collapse_to_one_name_and_keep_the_stronger_evidence(self):
        labels = ['a recording of a bassoon',
                  'a recording of a bassoon, a musical instrument in the woodwinds family']
        for embeddings in (torch.tensor([[0., 1.], [1., 0.]]),
                           torch.tensor([[1., 0.], [0., 1.]])):
            with self.subTest(embeddings=embeddings.tolist()), \
                 patch.object(analyzer, '_device', return_value='cpu'), \
                 patch.object(analyzer, '_family_map', return_value={'bassoon': 'Woodwinds'}), \
                 patch.object(analyzer, '_load_world_instruments', return_value=[]), \
                 patch.object(analyzer, '_clap_labels', return_value=labels), \
                 patch.object(analyzer, '_clap_text_embeddings', return_value=embeddings):
                rows, raw, coverage = analyzer._clap_scores((None, None, None), np.ones(16),
                    window_scores={(48000, 0, 16): torch.tensor([1., 0.])})
            self.assertEqual(raw, [dict(instrument='bassoon', score=1.)])
            self.assertEqual([row['instrument'] for row in rows], ['bassoon'])
            self.assertEqual(coverage, {'bassoon': 1.})


if __name__ == '__main__':
    unittest.main()

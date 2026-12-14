import copy
import csv
from pathlib import Path
import unittest
from unittest.mock import patch

import analyzer
from research.benchmark_instruments import average_precision, project_scores, summarize


class InstrumentEvaluationTests(unittest.TestCase):
    def case(self, relevance, rows, instrument="piano"):
        return dict(split="evaluation", reference={"observations": [
            dict(instrument=instrument, relevance=str(relevance), num_responses="3")]},
            model_scores={model: copy.deepcopy(rows) for model in
                          ("beats", "efficientat", "clap", "combined", "displayed")})

    def test_partial_labels_and_disagreement_are_not_absence(self):
        cases = [self.case(1, [{"instrument": "Piano", "score": .8}]),
                 self.case(0, [{"instrument": "Piano", "score": .2}]),
                 self.case(.5, [{"instrument": "Piano", "score": .9}])]
        saved = copy.deepcopy(cases)
        summary = summarize(cases)["evaluation"]["models"]
        self.assertEqual(summary["beats"]["classes"]["piano"]["average_precision"], 1)
        self.assertEqual(summary["beats"]["classes"]["piano"]["disputed_excluded"], 1)
        self.assertEqual(summary["displayed"]["classes"]["piano"]["tp"], 1)
        self.assertEqual(summary["displayed"]["classes"]["piano"]["fp"], 1)
        self.assertEqual(summary["displayed"]["classes"]["guitar"]["negative"], 0)
        self.assertNotIn("voice", summary["displayed"]["classes"])
        self.assertEqual(cases, saved)

    def test_family_alias_mapping_does_not_turn_bass_into_guitar(self):
        mapped = project_scores([{"instrument": "Bass guitar", "score": .7},
                                 {"instrument": "Violin, fiddle", "score": .4}])
        self.assertEqual(mapped, {"bass": .7, "violin": .4})
        self.assertNotIn("guitar", mapped)
        with self.assertRaises(ValueError):
            project_scores([{"instrument": "Piano", "score": float("nan")}])

    def test_duplicate_source_rows_are_excluded_instead_of_first_row_winning(self):
        case = self.case(1, [{"instrument": "Piano", "score": .9}])
        case["reference"]["observations"].append(dict(instrument="piano", relevance="0.9", num_responses="5"))
        summary = summarize([case])["evaluation"]["models"]["displayed"]["classes"]["piano"]
        self.assertEqual(summary["duplicate_groups_excluded"], 1)
        self.assertEqual(summary["positive"], 0)
        self.assertEqual(summary["negative"], 0)

    def test_unsupported_vocabulary_excluded_but_displayed_absence_is_negative(self):
        summary = summarize([self.case(1, [], "organ")])["evaluation"]["models"]
        self.assertEqual(summary["clap"]["classes"]["organ"]["unsupported"], 1)
        self.assertIsNone(summary["clap"]["classes"]["organ"]["average_precision"])
        self.assertEqual(summary["displayed"]["classes"]["organ"]["fn"], 1)

    def test_average_precision_handles_ties_without_order_bias(self):
        self.assertEqual(average_precision([(.5, 1), (.5, 0)]), .5)
        self.assertEqual(average_precision([(.5, 0), (.5, 1)]), .5)
        self.assertEqual(average_precision([(.8, 1), (.7, 0), (.6, 1)]), (1+2/3)/2)
        self.assertIsNone(average_precision([(.8, 1)]))
        self.assertIsNone(average_precision([]))

    def test_skipped_inference_is_excluded_from_source_scores_but_keeps_display_decision(self):
        case = self.case(0, [])
        case['model_scores'] = dict(inference=dict(status='skipped', reason='digital_silence'),
                                    combined=[], displayed=[])
        summary = summarize([case])['evaluation']['models']
        for model in ('beats', 'efficientat', 'clap', 'combined'):
            self.assertEqual(summary[model]['inference_skipped'], 1)
            piano = summary[model]['classes']['piano']
            self.assertEqual((piano['positive'], piano['negative'], piano['unsupported']), (0, 0, 0))
            self.assertIsNone(piano['average_precision'])
        self.assertEqual(summary['displayed']['classes']['piano']['tn'], 1)

    def test_diagnostics_capture_unfused_sources_without_changing_predictions(self):
        with patch.object(analyzer, "_load_beats"), patch.object(analyzer, "_load_efficientat"), \
             patch.object(analyzer, "_load_clap"), \
             patch.object(analyzer, "_beats_scores", return_value=([(.8, "/m/05r5c")], {})), \
             patch.object(analyzer, "_eff_scores", return_value=([(.6, "Piano")], {})), \
             patch.object(analyzer, "_clap_scores", return_value=([], [], {})):
            original = analyzer._ensemble_instruments([], [], [])
            diagnostics = {}
            actual = analyzer._ensemble_instruments([], [], [], diagnostics=diagnostics)
        self.assertEqual(actual, original)
        self.assertEqual(diagnostics["beats"], [{"instrument": "Piano", "score": .8, "tid": "/m/05r5c"}])
        self.assertEqual(diagnostics["efficientat"], [{"instrument": "Piano", "score": .6}])
        diagnostics["beats"][0]["score"] = 0
        self.assertEqual(actual[0][0]["score"], .8)

    def test_all_audioset_ids_match_model_metadata(self):
        metadata = Path(analyzer.APP_DIR)/"efficientat_repo/metadata/class_labels_indices.csv"
        with metadata.open() as stream:
            labels = list(csv.DictReader(stream))
        self.assertEqual(len(labels), 527)
        for row in labels:
            with self.subTest(tid=row["mid"]):
                self.assertEqual(analyzer._tid_name(row["mid"]), row["display_name"])
        self.assertEqual(analyzer._tid_name("/m/07y_7"), "Violin, fiddle")
        self.assertEqual(analyzer._tid_name("/m/042v_gx"), "Acoustic guitar")
        self.assertEqual(analyzer._tid_name("/m/046dlr"), "Alarm clock")
        self.assertTrue(analyzer._tid_name("/m/missing").startswith(analyzer._UNMAPPED))


if __name__ == "__main__":
    unittest.main()

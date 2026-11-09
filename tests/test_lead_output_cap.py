"""Lead output policy tests without loading numerical model dependencies."""
import ast
from decimal import Decimal
from pathlib import Path
import unittest


SOURCE = Path(__file__).resolve().parents[1] / 'analyzer.py'


def source_selector():
    tree = ast.parse(SOURCE.read_text())
    nodes = []
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id in {'_LEAD_THRESHOLD', '_LEAD_GAP'}
            for target in node.targets
        ):
            nodes.append(node)
        elif isinstance(node, ast.FunctionDef) and node.name == '_select_leads':
            nodes.append(node)
    namespace = {'Decimal': Decimal}
    # Only fixed project-source definitions above; never user-provided code.
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(SOURCE), 'exec'), namespace)
    return namespace['_select_leads']


class LeadOutputCapTests(unittest.TestCase):
    def setUp(self):
        self.select = source_selector()

    def test_no_more_than_two_names_even_when_four_scores_tie(self):
        rows = [{'instrument': name, 'similarity': .5}
                for name in ('Piano', 'Vocal', 'Choir', 'Guitar')]
        self.assertEqual(self.select(rows), ['Piano', 'Vocal'])

    def test_ranking_is_stable_and_input_is_unchanged(self):
        rows = [{'instrument': name, 'similarity': value}
                for name, value in [('Guitar', .48), ('Vocal', .5), ('Piano', .5), ('Choir', .5)]]
        before = [dict(row) for row in rows]
        self.assertEqual(self.select(rows), ['Vocal', 'Piano'])
        self.assertEqual(rows, before)

    def test_does_not_pad_empty_uncertain_or_singleton_outputs(self):
        self.assertEqual(self.select([]), [])
        self.assertEqual(self.select([{'instrument': 'Piano', 'similarity': .349}]), [])
        self.assertEqual(self.select([{'instrument': 'Piano', 'similarity': .35}]), ['Piano'])

    def test_preserves_absolute_threshold_and_strict_gap(self):
        rows = [{'instrument': 'Piano', 'similarity': .8},
                {'instrument': 'Vocal', 'similarity': .78}]
        self.assertEqual(self.select(rows), ['Piano'])
        rows[1]['similarity'] = .780001
        self.assertEqual(self.select(rows), ['Piano', 'Vocal'])
        for bad in (float('nan'), float('inf'), -float('inf')):
            with self.assertRaises(ValueError):
                self.select([{'instrument': 'Piano', 'similarity': bad}])

    def test_report_metadata_declares_the_same_maximum_two(self):
        tree = ast.parse(SOURCE.read_text())
        values = [value.value for node in ast.walk(tree) if isinstance(node, ast.Dict)
                  for key, value in zip(node.keys, node.values)
                  if isinstance(key, ast.Constant) and key.value == 'max_leads'
                  and isinstance(value, ast.Constant)]
        self.assertEqual(values, [2])

    def test_actual_global_and_section_paths_call_this_selector(self):
        tree = ast.parse(SOURCE.read_text())
        analyze = next(node for node in tree.body
                       if isinstance(node, ast.FunctionDef) and node.name == 'analyze')
        calls = [node for node in ast.walk(analyze)
                 if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                 and node.func.id == '_select_leads']
        self.assertEqual(len(calls), 2)


if __name__ == '__main__':
    unittest.main()

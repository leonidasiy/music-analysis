import unittest

from measure_modal_cost import summarize


class ModalCostTests(unittest.TestCase):
    def test_standard_rates_and_actual_charge_stay_separate(self):
        result = summarize(dict(cpu_core_seconds=200, memory_gib_seconds=1200,
            gross_compute_charge_usd="0.006", completed_analyses=2, evidence="synthetic unit test"))
        self.assertEqual(result["calculated_standard_compute_usd"], "0.00528400")
        self.assertEqual(result["observed_gross_compute_usd_per_analysis"], "0.003")
        self.assertEqual(result["observed_minus_calculated_usd"], "0.00071600")

    def test_invalid_usage_is_not_reported_as_zero_cost(self):
        usage = dict(cpu_core_seconds=1, memory_gib_seconds=1,
            gross_compute_charge_usd=1, completed_analyses=1, evidence="unit test")
        for key, value in [("cpu_core_seconds", -1), ("memory_gib_seconds", "NaN"),
                           ("completed_analyses", 0), ("completed_analyses", True), ("evidence", "")]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                summarize({**usage, key: value})

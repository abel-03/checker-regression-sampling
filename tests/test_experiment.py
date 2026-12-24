"""Автотесты для локального прототипа сравнения версий чекера (v1 vs v2)."""

import unittest

from checkers import checker_v1, checker_v2
from run_experiment import TEST_CASES, expected_verdict, run_experiment


class CheckerUnitTests(unittest.TestCase):
    def test_v1_accepts_any_maximum(self) -> None:
        nums = [7, 1, 7]
        self.assertEqual(checker_v1.check(nums, "1"), "OK")
        self.assertEqual(checker_v1.check(nums, "3"), "OK")
        self.assertEqual(checker_v1.check(nums, "2"), "WA")

    def test_v2_accepts_only_first_maximum(self) -> None:
        nums = [7, 1, 7]
        self.assertEqual(checker_v2.check(nums, "1"), "OK")
        self.assertEqual(checker_v2.check(nums, "3"), "WA")
        self.assertEqual(checker_v2.check(nums, "2"), "WA")

    def test_invalid_and_out_of_bounds_outputs(self) -> None:
        for checker in (checker_v1, checker_v2):
            self.assertEqual(checker.check([5], "0"), "WA")
            self.assertEqual(checker.check([5], "2"), "WA")
            self.assertEqual(checker.check([5], ""), "WA")
            self.assertEqual(checker.check([5], "abc"), "WA")
            self.assertEqual(checker.check([5], "1 1"), "WA")


class ExperimentEndToEndTests(unittest.TestCase):
    def test_single_case_from_assignment(self) -> None:
        results = run_experiment(TEST_CASES[:1])
        by_solution = {r.solution: r for r in results}

        self.assertEqual(by_solution["first_max"].output, "1")
        self.assertEqual(by_solution["first_max"].expected, "OK")
        self.assertEqual(by_solution["first_max"].verdict_v1, "OK")
        self.assertEqual(by_solution["first_max"].verdict_v2, "OK")
        self.assertFalse(by_solution["first_max"].diff)

        self.assertEqual(by_solution["last_max"].output, "3")
        self.assertEqual(by_solution["last_max"].expected, "OK")
        self.assertEqual(by_solution["last_max"].verdict_v1, "OK")
        self.assertEqual(by_solution["last_max"].verdict_v2, "WA")
        self.assertTrue(by_solution["last_max"].diff)

        self.assertEqual(by_solution["always_two"].output, "2")
        self.assertEqual(by_solution["always_two"].expected, "WA")
        self.assertEqual(by_solution["always_two"].verdict_v1, "WA")
        self.assertEqual(by_solution["always_two"].verdict_v2, "WA")
        self.assertFalse(by_solution["always_two"].diff)

    def test_full_six_test_suite_matches_presentation(self) -> None:
        results = run_experiment(TEST_CASES)
        self.assertEqual(len(results), 18)

        # v1 должна совпадать с эталонным вердиктом на всех 18 прогонах
        for r in results:
            self.assertEqual(r.verdict_v1, r.expected)
            self.assertEqual(r.expected, expected_verdict(tuple(r.nums), r.output))

        diffs_by_solution = {
            name: sum(1 for r in results if r.solution == name and r.diff)
            for name in ("first_max", "last_max", "always_two")
        }
        self.assertEqual(diffs_by_solution, {"first_max": 0, "last_max": 3, "always_two": 1})
        self.assertEqual(sum(diffs_by_solution.values()), 4)


if __name__ == "__main__":
    unittest.main()

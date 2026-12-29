import unittest

from safe_api_dojo.cli import _play
from safe_api_dojo.engine import Attempt, find_scenario, score_answers, score_session, validate_catalog
from safe_api_dojo.scenarios import SCENARIOS


class EngineTests(unittest.TestCase):
    def test_catalog_is_valid(self):
        validate_catalog(SCENARIOS)

    def test_finds_scenario_by_id(self):
        self.assertEqual(find_scenario(SCENARIOS, "bola").id, "bola")

    def test_unknown_scenario_raises(self):
        with self.assertRaises(KeyError):
            find_scenario(SCENARIOS, "does-not-exist")

    def test_backward_compatible_answer_count(self):
        pairs = ((SCENARIOS[0], "a"), (SCENARIOS[1], "D"))
        self.assertEqual(score_answers(pairs), (1, 2))

    def test_catalog_ids_are_unique(self):
        with self.assertRaises(ValueError):
            validate_catalog((SCENARIOS[0], SCENARIOS[0]))

    def test_score_rewards_correct_answer_and_penalizes_hints(self):
        attempts = (
            Attempt(SCENARIOS[0], "A", 0),
            Attempt(SCENARIOS[1], "A", 2),
            Attempt(SCENARIOS[2], "B", 0),
        )
        self.assertEqual(score_session(attempts), (2, 3, 170, 300))

    def test_score_rejects_impossible_hint_count(self):
        with self.assertRaises(ValueError):
            score_session((Attempt(SCENARIOS[0], "A", 4),))

    def test_play_shows_case_and_consumes_hints(self):
        supplied = iter(("H", "H", "A"))
        output = []
        attempt = _play(SCENARIOS[0], "en", input_fn=lambda _prompt: next(supplied), output_fn=output.append)
        self.assertEqual(attempt.answer, "A")
        self.assertEqual(attempt.hints_used, 2)
        self.assertTrue(any("Fictional request:" in line for line in output))
        self.assertTrue(any("Hint 1/3:" in line for line in output))
        self.assertTrue(any("Hint 2/3:" in line for line in output))
        self.assertEqual(score_session((attempt,)), (1, 1, 70, 100))


if __name__ == "__main__":
    unittest.main()

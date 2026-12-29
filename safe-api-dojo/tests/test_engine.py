import unittest

from safe_api_dojo.engine import find_scenario, score_answers, validate_catalog
from safe_api_dojo.scenarios import SCENARIOS


class EngineTests(unittest.TestCase):
    def test_catalog_is_valid(self):
        validate_catalog(SCENARIOS)

    def test_finds_scenario_by_id(self):
        self.assertEqual(find_scenario(SCENARIOS, "bola").id, "bola")

    def test_unknown_scenario_raises(self):
        with self.assertRaises(KeyError):
            find_scenario(SCENARIOS, "does-not-exist")

    def test_score_answers(self):
        pairs = ((SCENARIOS[0], "a"), (SCENARIOS[1], "D"))
        self.assertEqual(score_answers(pairs), (1, 2))

    def test_catalog_ids_are_unique(self):
        with self.assertRaises(ValueError):
            validate_catalog((SCENARIOS[0], SCENARIOS[0]))


if __name__ == "__main__":
    unittest.main()

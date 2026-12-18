import json
import unittest
from domains import FIELDS, RULES, domain_request
from study import LABELS, SCHEMA


class DomainTest(unittest.TestCase):
    def test_blind(self):
        for domain, rules in RULES.items():
            row = dict.fromkeys(FIELDS, "example")
            row.update(domain=domain, label="hidden", evidence="hidden", source="hidden", pair_id="hidden")
            body = domain_request(row, 53)
            self.assertNotIn("hidden", json.dumps(body))
            self.assertEqual(body["seed"], 53)
            self.assertEqual(body["structured_outputs"]["json"]["properties"]["label"]["enum"], list(rules))
            self.assertEqual({a for a, _ in rules.values()}, {"flag", "review", "retain"})
        self.assertEqual(list(SCHEMA["properties"]["label"]["enum"]), list(LABELS))

    def test_scoring(self):
        from score_domains import summarize, vote
        self.assertEqual(vote(["flag", "retain", "invalid"]), "review")
        self.assertEqual(vote(["flag", "flag", "review"]), "flag")
        rows = [dict(pair_id=i, domain="math", label=l) for i, l in
                enumerate(["solution", "equivalent", "different_problem", "partial_solution"])]
        m = summarize(rows, ["flag", "invalid", "flag", "flag"])
        self.assertEqual((m["precision"], m["recall"], m["review_flagged"]), (.5, .5, 1))

import json
import unittest
from study import evaluate, majority, request, SEEDS


class TestStudy(unittest.TestCase):
    def test_blind(self):
        row = dict(training_problem="a", benchmark_problem="b", benchmark_answer="c",
                   final_label="secret", final_reason="secret", corpus="secret")
        self.assertNotIn("secret", json.dumps(request(row, 51)))

    def test_tie(self):
        self.assertEqual(majority(["equivalent", "unrelated", "uncertain"]), "no_majority")

    def test_scores(self):
        rows = [dict(pair_id=i, final_label=c) for i, c in
                enumerate(["equivalent", "unrelated", "uncertain"])]
        votes = [["invalid", "equivalent", "equivalent"], ["unrelated"]*3, ["uncertain"]*3]
        result = evaluate(rows, {(i, s): v for i, group in enumerate(votes)
                                 for s, v in zip(SEEDS, group)})
        self.assertEqual(result["valid_triplets"], 2)
        self.assertEqual(result["single"]["accuracy"], .5)
        self.assertEqual(result["majority"]["accuracy"], 1.)
        self.assertEqual(result["single"]["abstentions"], 1)

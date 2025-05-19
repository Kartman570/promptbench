import json
from pathlib import Path
import tempfile
import unittest
from promptbench.dataset import load_dataset
from promptbench.metrics import score
from promptbench.runner import evaluate
from promptbench.compare import compare


class EvaluationTests(unittest.TestCase):
    def test_dataset_and_recorded_run(self):
        cases = load_dataset('examples/basic.jsonl')
        answers = json.loads(Path('examples/answers.json').read_text())
        report = evaluate(cases, lambda case: answers[case['id']])
        self.assertEqual(report['errors'], 0)
        self.assertGreater(report['mean_score'], 0.9)

    def test_scores(self):
        self.assertEqual(score(' PARIS ', 'paris'), 1)
        self.assertEqual(score('green paint', 'green', 'contains'), 1)
        self.assertAlmostEqual(score('red red blue', 'red blue', 'tokens'), 0.8)
        self.assertEqual(score('', 'answer', 'tokens'), 0)

    def test_failures_remain_in_denominator(self):
        cases = load_dataset('examples/basic.jsonl')
        report = evaluate(cases, lambda case: {}[case['id']])
        self.assertEqual(report['errors'], 3)
        self.assertEqual(report['mean_score'], 0)

    def test_regression_and_dataset_mismatch(self):
        cases = load_dataset('examples/basic.jsonl')
        before = evaluate(cases, lambda case: case['expected'])
        after = evaluate(cases, lambda case: 'wrong')
        self.assertEqual(len(compare(before, after)['regressions']), 3)
        after['dataset_sha256'] = 'different'
        with self.assertRaises(ValueError):
            compare(before, after)

    def test_reject_duplicate_ids_and_bad_metrics(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'cases.jsonl'
            row = {'id': 'one', 'prompt': 'question', 'expected': 'answer'}
            path.write_text(json.dumps(row) + '\n' + json.dumps(row))
            with self.assertRaises(ValueError):
                load_dataset(path)
            row['metric'] = 'unknown'
            path.write_text(json.dumps(row))
            with self.assertRaises(ValueError):
                load_dataset(path)

    def test_empty_dataset(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'empty'
            path.write_text('')
            with self.assertRaises(ValueError):
                load_dataset(path)

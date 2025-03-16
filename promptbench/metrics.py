import re
from collections import Counter


def normalize(text):
    return ' '.join(text.casefold().split())


def score(answer, expected, metric='exact'):
    if not isinstance(answer, str):
        raise ValueError('Answers must be text')
    if metric == 'exact':
        return float(normalize(answer) == normalize(expected))
    if metric == 'contains':
        return float(normalize(expected) in normalize(answer))
    if metric != 'tokens':
        raise ValueError('Unknown metric: ' + metric)
    answer_tokens = Counter(re.findall(r'\w+', answer.casefold()))
    expected_tokens = Counter(re.findall(r'\w+', expected.casefold()))
    overlap = sum((answer_tokens & expected_tokens).values())
    total = sum(answer_tokens.values()) + sum(expected_tokens.values())
    return 2 * overlap / total if total else 1.0

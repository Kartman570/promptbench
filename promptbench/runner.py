import hashlib
import json
import time
from .metrics import score


def evaluate(cases, answer_for, label='recorded'):
    results = []
    for case in cases:
        started = time.monotonic()
        try:
            answer = answer_for(case)
            value = score(answer, case['expected'], case.get('metric', 'exact'))
            result = {'id': case['id'], 'answer': answer, 'score': value, 'error': None}
        except (OSError, ValueError, KeyError) as error:
            result = {'id': case['id'], 'answer': None, 'score': 0.0,
                      'error': type(error).__name__}
        result['seconds'] = round(time.monotonic() - started, 6)
        results.append(result)
    if not results:
        raise ValueError('No cases to evaluate')
    fingerprint = hashlib.sha256(json.dumps(cases, sort_keys=True).encode()).hexdigest()
    return {'label': label, 'dataset_sha256': fingerprint, 'results': results,
            'mean_score': sum(row['score'] for row in results) / len(results),
            'errors': sum(row['error'] is not None for row in results)}

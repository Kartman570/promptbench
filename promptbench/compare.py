import argparse
import json
from pathlib import Path


def compare(before, after):
    if before['dataset_sha256'] != after['dataset_sha256']:
        raise ValueError('Reports use different datasets')
    old = {row['id']: row for row in before['results']}
    new = {row['id']: row for row in after['results']}
    if old.keys() != new.keys():
        raise ValueError('Reports have different cases')
    return {'mean_delta': after['mean_score'] - before['mean_score'],
            'error_delta': after['errors'] - before['errors'],
            'regressions': [key for key in old if new[key]['score'] < old[key]['score']],
            'improvements': [key for key in old if new[key]['score'] > old[key]['score']]}


def main():
    parser = argparse.ArgumentParser(description='Compare evaluation reports')
    parser.add_argument('before')
    parser.add_argument('after')
    args = parser.parse_args()
    try:
        result = compare(json.loads(Path(args.before).read_text()),
                         json.loads(Path(args.after).read_text()))
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))
    return int(bool(result['regressions']) or result['error_delta'] > 0)


if __name__ == '__main__':
    raise SystemExit(main())

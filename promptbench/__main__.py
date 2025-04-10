import argparse
import json
import sys
from pathlib import Path
from .dataset import load_dataset
from .runner import evaluate


def main():
    parser = argparse.ArgumentParser(description='Evaluate text answers')
    parser.add_argument('dataset')
    parser.add_argument('--answers', required=True, help='JSON object keyed by case id')
    parser.add_argument('--output')
    args = parser.parse_args()
    try:
        cases = load_dataset(args.dataset)
        answers = json.loads(Path(args.answers).read_text())
        if not isinstance(answers, dict):
            raise ValueError('Answers must be a JSON object')
        report = evaluate(cases, lambda case: answers[case['id']])
        output = json.dumps(report, indent=2) + '\n'
        if args.output:
            Path(args.output).write_text(output)
        else:
            print(output, end='')
        return int(report['errors'] > 0)
    except (OSError, ValueError) as error:
        print(str(error), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())

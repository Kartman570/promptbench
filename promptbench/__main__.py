import argparse
import json
import sys
from pathlib import Path
from .dataset import load_dataset
from .runner import evaluate
from .providers import generate


def main():
    parser = argparse.ArgumentParser(description='Evaluate text answers')
    parser.add_argument('dataset')
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--answers', help='JSON object keyed by case id')
    source.add_argument('--provider', choices=['ollama', 'openai', 'anthropic'])
    parser.add_argument('--model')
    parser.add_argument('--base-url')
    parser.add_argument('--output')
    args = parser.parse_args()
    try:
        cases = load_dataset(args.dataset)
        if args.answers:
            answers = json.loads(Path(args.answers).read_text())
            if not isinstance(answers, dict):
                raise ValueError('Answers must be a JSON object')
            report = evaluate(cases, lambda case: answers[case['id']])
        else:
            if not args.model:
                raise ValueError('--model is required for a provider')
            report = evaluate(cases, lambda case: generate(
                args.provider, args.model, case['prompt'], args.base_url),
                label=args.provider + ':' + args.model)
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

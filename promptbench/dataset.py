import json
from pathlib import Path


def load_dataset(path):
    rows = []
    seen = set()
    for line_number, line in enumerate(Path(path).read_text().splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as error:
            raise ValueError('Invalid JSON at line %s' % line_number) from error
        if not isinstance(row, dict):
            raise ValueError('Dataset rows must be objects')
        for field in ['id', 'prompt', 'expected']:
            if not isinstance(row.get(field), str) or not row[field].strip():
                raise ValueError('Missing text field: ' + field)
        if row['id'] in seen:
            raise ValueError('Duplicate case id: ' + row['id'])
        if row.get('metric', 'exact') not in {'exact', 'contains', 'tokens'}:
            raise ValueError('Unknown metric')
        seen.add(row['id'])
        rows.append(row)
    if not rows:
        raise ValueError('Dataset is empty')
    return rows

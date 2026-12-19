"""Join a local control catalog to dated evidence. Not a compliance certification."""
import json
import sys
from datetime import date


def evaluate(catalog, observations, today):
    if not catalog or not observations:
        raise ValueError('Supply a catalog and observations')
    groups = {key: [] for key in catalog}
    seen = set()
    for record in observations:
        key, ref = record['control'], record['ref']
        day = date.fromisoformat(record['date'])
        if key not in groups or not ref.strip() or ref in seen or day > today:
            raise ValueError('Invalid control, reference or observation date')
        if record['result'] not in ('pass', 'fail'):
            raise ValueError('Unknown result')
        groups[key].append((day, ref, record['result']))
        seen.add(ref)
    for key, records in groups.items():
        rule = catalog[key]
        age = rule['valid_days']
        if type(age) is not int or age < 0 or not rule['owner'].strip():
            raise ValueError('Missing owner or invalid validity period')
        state, refs = 'MISSING', []
        if records:
            latest = max(records)[0]
            refs = sorted(ref for day, ref, _ in records if day == latest)
            outcomes = {value for day, _, value in records if day == latest}
            if len(outcomes) > 1:
                state = 'CONFLICT'
            elif 'fail' in outcomes:
                state = 'FAILED'
            elif (today - latest).days > age:
                state = 'STALE'
            else:
                state = 'SUPPORTED'
        yield dict(control=key, owner=rule['owner'], state=state, references=refs)


if __name__ == '__main__':
    with open(sys.argv[1] if len(sys.argv) > 1 else 'review.json', encoding='utf8') as f:
        data = json.load(f)
    rows = list(evaluate(data['catalog'], data['observations'], date.fromisoformat(data['as_of'])))
    print(json.dumps(rows, indent=2))

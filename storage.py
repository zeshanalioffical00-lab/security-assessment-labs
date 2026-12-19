"""Evaluate a fictional storage design before release. No cloud credentials."""
import json
import sys
from datetime import date

RULES = {
    'ST-01': ('public', False, 'Restrict reads to approved identities.'),
    'ST-02': ('encrypted', True, 'Require encryption at rest.'),
    'ST-03': ('audit', True, 'Enable access logging.'),
    'ST-04': ('versioned', True, 'Enable recovery of previous versions.'),
}


def assess(items, today):
    if not isinstance(items, list) or not items:
        raise ValueError('Expected a nonempty resource list')
    seen, results = set(), []
    for item in items:
        name = item['name']
        if not isinstance(name, str) or not name.strip() or name in seen:
            raise ValueError('Each resource needs a unique name')
        seen.add(name)
        exceptions = item.get('exceptions', {})
        if set(exceptions) - RULES.keys():
            raise ValueError('Unknown exception rule')
        for rule, (field, target, advice) in RULES.items():
            current = item.get(field)
            if type(current) is not bool:
                state = 'UNKNOWN'
            elif current == target:
                state = 'PASS'
            else:
                state = 'FAIL'
            ticket = exceptions.get(rule)
            if ticket and state == 'FAIL':
                if (ticket['owner'].strip() and ticket['reason'].strip()
                        and date.fromisoformat(ticket['until']) >= today):
                    state = 'EXCEPTION'
            results.append(dict(resource=name, rule=rule, state=state,
                                action={'PASS': 'None', 'UNKNOWN': 'Collect evidence',
                                        'FAIL': advice, 'EXCEPTION': 'Review before expiry'}[state],
                                exception=ticket if state == 'EXCEPTION' else None))
    return results


if __name__ == '__main__':
    with open(sys.argv[1] if len(sys.argv) > 1 else 'design.json', encoding='utf8') as f:
        spec = json.load(f)
    results = assess(spec['resources'], date.fromisoformat(spec['as_of']))
    print(json.dumps(results, indent=2))
    sys.exit(int(any(row['state'] in ('UNKNOWN', 'FAIL') for row in results)))

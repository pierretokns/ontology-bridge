#!/usr/bin/env python3
"""Repeat structural profiles over public synthetic fixtures; no model calls."""
import argparse
import json
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from ontology_bridge.table_profile import profile


def run(repeats=3):
    fixtures = json.loads((ROOT / 'examples/domain-exercises.json').read_text())
    results = []
    for scenario in fixtures['scenarios']:
        for name, text in sorted(scenario['files'].items()):
            result = {'case': scenario['case'], 'round': scenario['round'], 'file': name}
            if Path(name).suffix not in {'.json', '.jsonl', '.csv', '.tsv'}:
                result.update(status='outside-profiler-scope', reason='SQL and prose retain their existing extraction paths')
            else:
                runs = []
                for _ in range(repeats):
                    with tempfile.TemporaryDirectory() as folder:
                        source = Path(folder) / name
                        source.write_text(text)
                        runs.append(profile(source))
                if any(value != runs[0] for value in runs[1:]):
                    raise AssertionError('Non-deterministic structural profile')
                result.update(status='profiled', repeats=repeats, profile=runs[0])
            results.append(result)
    return {'scope': 'Synthetic structural coverage and repeatability; no semantic accuracy or framework speed comparison',
            'scenario_count': len(fixtures['scenarios']), 'repeats': repeats, 'files': results}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True)
    parser.add_argument('--repeats', type=int, default=3)
    args = parser.parse_args()
    if not 1 <= args.repeats <= 20:
        parser.error('repeats must be between 1 and 20')
    output = Path(args.output)
    with output.open('x') as stream:
        json.dump(run(args.repeats), stream, indent=2)
        stream.write('\n')
    print(json.dumps({'scenarios': 18, 'output': str(output)}))

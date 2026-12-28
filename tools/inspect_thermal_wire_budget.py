"""Structural opcode inventory after the frozen profile's memo-budget refusal."""
from collections import Counter
import importlib.util
import json
from pathlib import Path
import pickletools
import zipfile

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/gitt-thermal-intake-v1'
spec = importlib.util.spec_from_file_location('_gti_budget_record', STAGE/'record.py')
record = importlib.util.module_from_spec(spec)
spec.loader.exec_module(record)


def main():
    receipt = record.load(STAGE/'acquisition-browser.json')
    raw = STAGE/receipt['raw_path']
    assert record.sha(raw) == receipt['body_sha256']
    rows = []
    with zipfile.ZipFile(raw) as archive:
        for minutes in [4, 8, 10, 16, 32]:
            name = f'heat_sensor_tr_{minutes}mins.npy'
            body = archive.read(name)
            offset = 10+int.from_bytes(body[8:10], 'little')
            counts = Counter()
            memo = set()
            maximum = -1
            duplicate = False
            for opcode, arg, _ in pickletools.genops(body[offset:]):
                counts[opcode.name] += 1
                if opcode.name in ['BINPUT', 'LONG_BINPUT']:
                    duplicate |= arg in memo
                    memo.add(arg)
                    maximum = max(maximum, arg)
            rows.append({'member': name, 'operations': sum(counts.values()),
                         'maximum_memo_index': maximum, 'distinct_memo_puts': len(memo),
                         'duplicate_memo_put': duplicate, 'opcode_counts': dict(sorted(counts.items()))})
    result = {'status': 'PASS', 'reason': 'Frozen first complete attempt refused memo budget before writing results. Structural inventory only;no source callable or pickle loader.',
              'source_sha256': record.sha(raw), 'records': rows,
              'new_numeric_rows_exported': 0, 'source_code_executed': False}
    record.write(OWNER/'docs/results/2026/11-21/gitt-thermal-wire-budget.json', result)
    print(json.dumps(result))


if __name__ == '__main__':
    main()

"""Admit an already saved public browser object; never issue a request."""
from datetime import datetime, timezone
import json
from pathlib import Path

from acquire import archive_gate, sha, write

HERE = Path(__file__).resolve().parent


def main():
    plan = json.loads((HERE/'acquisition-plan.json').read_bytes())
    transport = json.loads((HERE/'acquisition-transport-v1.0.2.json').read_bytes())
    path = HERE/transport['raw_path']
    gate = archive_gate(path, plan)
    record = {
        'version': 'en02/gitt-thermal-browser-receipt/1.0.0',
        'recorded_at': datetime.now(timezone.utc).isoformat(),
        'status': 'PASS', 'raw_path': transport['raw_path'],
        'body_bytes': path.stat().st_size, 'body_sha256': sha(path),
        'dataset': plan['dataset'], 'source_url': plan['url'],
        'observed_UI': 'Public dataset page exact first file link matched registered URL. Native Chrome Save Link As saved directly into stage/raw with registered filename. Recent download history displayed nmc-complete-browser.zip 15.5 MB Done.',
        'transport': transport['transport'], 'HTTP_status_chain': None,
        'ETag': None, 'If_Match_sent': None, 'transport_headers_verified': False,
        'complete_archive_gate': gate,
        'source_code_executed': False, 'arbitrary_unpickling': False,
        'new_measurements': 0, 'physical_validation': False,
        'failed_transports_preserved': ['acquisition.json', 'acquisition-node.json'],
    }
    write(HERE/'acquisition-browser.json', record)
    print(json.dumps({'status': 'PASS', 'body_bytes': record['body_bytes'],
                      'sha256': record['body_sha256'],
                      'NPY_shapes': {e['member']: e['NPY_shape'] for e in gate['entries'] if 'NPY_shape' in e}}))


if __name__ == '__main__':
    main()

"""Admit exactly one planned public workbook; never refetch or overwrite."""
import hashlib
import json
from pathlib import Path
import zipfile

HERE = Path(__file__).resolve().parent


def main():
    plan = json.loads((HERE / 'transport-plan-v1.0.1.json').read_bytes())
    temp = Path(plan['temporary_path'])
    assert not temp.is_symlink() and temp.stat().st_size <= plan['maximum_source_bytes']
    raw = temp.read_bytes()
    assert len(raw) == plan['expected_bytes']
    git = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
    assert git == plan['git_blob_sha1'], 'exact source Git blob'
    with zipfile.ZipFile(temp) as z:
        assert len(z.namelist()) == len(set(z.namelist()))
        assert sum(i.file_size for i in z.infolist()) <= plan['maximum_uncompressed_zip_bytes']
        assert all(i.file_size <= plan['maximum_single_xml_bytes'] for i in z.infolist())
        assert z.testzip() is None
        archive_members = [{'name': i.filename, 'bytes': i.file_size, 'crc32': f'{i.CRC:08x}'} for i in z.infolist()]
    target = HERE / plan['local_path']
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('xb') as f:
        f.write(raw)
    digest = hashlib.sha256(raw).hexdigest()
    assert target.read_bytes() == raw
    result = {'status': 'GIT_BLOB_MATCH', 'source_path': plan['source_path'], 'local_path': plan['local_path'],
        'bytes': len(raw), 'sha256': digest, 'git_blob_sha1': git, 'source_commit': plan['source_commit'],
        'source_tree': plan['source_tree'], 'transport': 'GitHub connector explicit fetch_file base64 at pinned commit;bounded temporary chunk decoding',
        'fetch_url': plan['fetch_url'], 'archive_members': archive_members, 'new_primary_measurements': 0,
        'physical_source_or_signature_authenticated': False, 'IEEE_DataPort_record_verified': False,
        'temporary_transport_removed': True, 'source_refetches': 0, 'prior_text_only_fetch_failure_preserved': True}
    with (HERE / 'acquisition.json').open('x') as f:
        json.dump(result, f, sort_keys=True, indent=2)
        f.write('\n')
    temp.unlink()
    assert not temp.exists()
    print(json.dumps({'status': result['status'], 'bytes': len(raw), 'sha256': digest, 'archive_members': len(archive_members), 'temporary_removed': True}))


if __name__ == '__main__':
    main()

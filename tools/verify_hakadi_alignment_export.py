"""Replay and independently audit both Hakadi alignment studies in isolation."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

OWNER = Path(__file__).resolve().parents[1]
RECEIPT = OWNER / "docs/results/2026/11-28/hakadi-sodium-coupled-cutoff-verification.json"
PARENT = OWNER / "successors/hakadi-sodium-cutoff-skew-v1/results/export-manifest.json"
STUDIES = (OWNER / "successors/hakadi-initial-charge-v1", OWNER / "successors/hakadi-initial-charge-v1.1")

WRAPPER = r'''
import os, pathlib, runpy, socket, sys
original, entry, *args = sys.argv[1:]
root = pathlib.Path(original)
script = pathlib.Path(entry).resolve()
sys.path.insert(0, str(script.parent))

def owner_path(name):
    return isinstance(name, (str, bytes, os.PathLike)) and pathlib.Path(os.fsdecode(name)).resolve().is_relative_to(root)

def guard(event, args):
    if event.startswith('socket.') or event in ('os.system', 'subprocess.Popen', 'os.posix_spawn', 'os.fork'):
        raise PermissionError(event)
    if event in ('os.mkdir', 'os.remove', 'os.rmdir', 'os.rename', 'os.link', 'os.symlink', 'os.chmod', 'os.truncate', 'os.utime'):
        raise PermissionError(event)
    if event == 'open':
        path, _, flags = args
        if owner_path(path) or flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC):
            raise PermissionError(event)
    if event in ('os.listdir', 'os.scandir') and owner_path(args[0]):
        raise PermissionError(event)

sys.addaudithook(guard)
for probe in (lambda: socket.socket(), lambda: socket.getaddrinfo('example.invalid', 443),
              lambda: (root / 'README.md').read_bytes(), lambda: pathlib.Path('probe').write_bytes(b'x'),
              lambda: pathlib.Path('probe-dir').mkdir()):
    try:
        probe()
    except PermissionError:
        continue
    raise RuntimeError('isolation probe permitted')
sys.argv = [str(script), *args]
runpy.run_path(str(script), run_name='__main__')
'''


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def need(condition, detail):
    if not condition:
        raise ValueError(detail)


def bindings(pins):
    receipt_hash = "c643d8e110d20af691daaddec9a5cc11f8c445c7e8d9ad5fb0b6c36ecf8edebb"
    need(digest(RECEIPT) == receipt_hash and digest(PARENT) == "d69e4c6809e999adfb753d1c73b6867d575037eaf027b199bc6d8f3012adb85b",
         "pinned cutoff proof inputs")
    paths = {OWNER / p: h for p, h in json.loads(PARENT.read_text())["files_sha256"].items()}
    paths.update({OWNER / p: h for p, h in json.loads(RECEIPT.read_text())["files_sha256"].items()})
    paths[RECEIPT] = receipt_hash
    for directory, (freeze, study) in zip(STUDIES, pins, strict=True):
        method = directory / "freeze.json"
        need(digest(method) == freeze, "pinned study method")
        paths[method] = freeze
        paths[directory / "results/study.json"] = study
        mark = directory / "results/first-attempt.json"
        paths[mark] = digest(mark)
        paths.update({directory / p: h for p, h in json.loads(method.read_text())["files_sha256"].items()})
    return paths


def verify(python, pins):
    paths = bindings(pins)
    size = sum(p.stat().st_size for p in paths)
    need(size < 2 * 1024**2, "bounded hardlinked source stage")
    audited, controls = [], []
    with TemporaryDirectory(prefix="en02-hakadi-alignment-proof-", dir="/private/tmp") as name:
        stage = Path(name)
        for p, expected in paths.items():
            need(p.is_relative_to(OWNER) and p.resolve() == p and digest(p) == expected, str(p))
            linked = stage / p.relative_to(OWNER)
            linked.parent.mkdir(parents=True, exist_ok=True)
            os.link(p, linked)
            need(digest(linked) == expected, str(linked))
        need(not list(stage.rglob('.git')), "no staged Git metadata")
        for directory, (freeze, study) in zip(STUDIES, pins, strict=True):
            for action, interpreter in python.items():
                if directory == STUDIES[0]:
                    script = "run_alignment.py" if action == "replay" else "audit_alignment.py"
                    args = [action] if action == "replay" else []
                else:
                    script, args = "run_uniform.py", [action]
                cmd = [interpreter, "-I", "-S", "-B", "-c", WRAPPER, str(OWNER), str((directory / script).relative_to(OWNER)),
                       *args, "--freeze-sha256", freeze, "--study-sha256", study]
                result = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=480)
                need(result.returncode == 0, result.stderr)
                if action == "replay":
                    need(result.stdout.strip() == study, "byte-identical measured study replay")
                else:
                    audit = json.loads(result.stdout)
                    need(audit["status"] == "PASS" and audit["study_sha256"] == study, "pinned independent audit")
                    audited.append(audit)
                cmd[-3 if action == "replay" else -1] = "0" * 64
                refusal = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=20)
                need(refusal.returncode != 0 and "pinned" in refusal.stderr, "wrong hash refused")
                controls.append({"study_sha256": study, "refused": "freeze" if action == "replay" else "study"})
    need(not stage.exists() and all(digest(p) == h for p, h in paths.items()), "stage removed with original bytes retained")
    return {"status": "PASS", "independent_audits": audited, "exact_replays": [x[1] for x in pins], "logical_bytes": size,
            "payload_bytes_copied": 0, "gitless": True, "temporary_tree_removed": True, "denial_probes_per_execution": 5,
            "wrong_pin_controls": controls, "files_sha256": {str(p.relative_to(OWNER)): h for p, h in paths.items()},
            "runtimes": {k: subprocess.check_output([p, "--version"], text=True).strip() for k, p in python.items()}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay-python", required=True)
    parser.add_argument("--audit-python", default=sys.executable)
    parser.add_argument("--freeze-sha256", required=True)
    parser.add_argument("--study-sha256", required=True)
    parser.add_argument("--uniform-freeze-sha256", required=True)
    parser.add_argument("--uniform-study-sha256", required=True)
    args = parser.parse_args()
    pins = ((args.freeze_sha256, args.study_sha256), (args.uniform_freeze_sha256, args.uniform_study_sha256))
    print(json.dumps(verify({"replay": args.replay_python, "audit": args.audit_python}, pins), sort_keys=True, indent=2))

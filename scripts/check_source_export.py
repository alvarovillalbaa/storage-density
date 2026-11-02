"""Bounded source-only export, no dependency installation and automatic teardown."""

import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--contracts-repo", type=Path, required=True)
parser.add_argument("--dependency-site", type=Path, required=True)
parser.add_argument("--receipt", type=Path, required=True)
args = parser.parse_args()
archives, revisions = {}, {}
for name, repo in [("storage", ROOT), ("contracts", args.contracts_repo.resolve())]:
    revisions[name] = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()
    archives[name] = subprocess.check_output(["git", "archive", "--format=tar", "HEAD"], cwd=repo)
if sum(map(len, archives.values())) > 12_000_000:
    raise ValueError("Export exceeds bounded 12 MB source-only budget")
with tempfile.TemporaryDirectory(prefix="en02-source-export-") as td:
    for name, data in archives.items():
        target = Path(td) / name; target.mkdir()
        with tarfile.open(fileobj=io.BytesIO(data)) as archive:
            archive.extractall(target, filter="data")
    result = subprocess.run([sys.executable, "-I", "-S", str(Path(td) / "storage/scripts/isolated.py"),
        "--contracts-src", str(Path(td) / "contracts/src"), "--dependency-site", str(args.dependency_site.resolve())],
        cwd=Path(td) / "storage", text=True, capture_output=True)
    stdout, stderr = result.stdout, result.stderr
    for old, new in [(td, "<temporary-export>"), (str(ROOT), "<original-storage-repo>"),
        (str(args.contracts_repo.resolve()), "<original-contracts-repo>"),
        (str(args.dependency_site.resolve()), "<existing-validator-dependencies>"), (sys.base_prefix, "<python-base>")]:
        stdout, stderr = stdout.replace(old, new), stderr.replace(old, new)
receipt = {"status": "PASS" if result.returncode == 0 else "FAIL", "revisions": revisions,
    "archive_sha256": {k: hashlib.sha256(v).hexdigest() for k, v in archives.items()},
    "export_bytes": sum(map(len, archives.values())), "network": "denied by Python audit hook",
    "mode": "gitless source exports; existing read-only FND-01 dependencies", "fresh_installation": False,
    "temporary_resources_removed": True, "returncode": result.returncode, "stdout": stdout, "stderr": stderr}
args.receipt.parent.mkdir(parents=True, exist_ok=True)
args.receipt.write_text(json.dumps(receipt, indent=2) + "\n")
print(json.dumps({"status": receipt["status"], "receipt": str(args.receipt)}))
raise SystemExit(result.returncode)

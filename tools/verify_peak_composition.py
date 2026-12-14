"""Replay the exact composition-bound successor in a Gitless stage."""

import argparse
import json
import sys

from verify_hakadi_quarter_exact import OWNER, verify


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    cli.add_argument("--replay-python", required=True)
    cli.add_argument("--audit-python", default=sys.executable)
    args = cli.parse_args()
    report = verify(args.freeze_sha256, args.study_sha256,
                    {"replay": args.replay_python, "audit": args.audit_python},
                    study=OWNER / "successors/peak-composition-v1", runner="run_peak.py")
    print(json.dumps(report, sort_keys=True, indent=2))

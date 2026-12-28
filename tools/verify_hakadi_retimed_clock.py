"""Verify the frozen retiming study on staged sources."""

import argparse
import json

from verify_hakadi_quarter_exact import OWNER, verify


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    cli.add_argument("--replay-python", required=True)
    cli.add_argument("--audit-python", required=True)
    args = cli.parse_args()
    report = verify(args.freeze_sha256, args.study_sha256, {"replay": args.replay_python, "audit": args.audit_python},
                    study=OWNER / "successors/hakadi-charge-2c-retimed-clock-v1.1",
                    runner="run_retimed_clock.py", timeout=540)
    print(json.dumps(report, sort_keys=True, indent=2))

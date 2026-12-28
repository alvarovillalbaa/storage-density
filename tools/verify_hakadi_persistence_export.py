"""Replay the frozen cutoff-persistence study in a read-only source stage."""

import argparse
import json
import sys

import verify_hakadi_continuous_export as export


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256",required=True)
    cli.add_argument("--study-sha256",required=True)
    cli.add_argument("--replay-python",required=True)
    cli.add_argument("--audit-python",default=sys.executable)
    args = cli.parse_args()
    export.STUDY = export.OWNER/"successors/hakadi-cutoff-persistence-v1"
    receipt = export.verify(args.freeze_sha256,args.study_sha256,
                            {"replay":args.replay_python,"audit":args.audit_python})
    print(json.dumps(receipt,sort_keys=True,indent=2))

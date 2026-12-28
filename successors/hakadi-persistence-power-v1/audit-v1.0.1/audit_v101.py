"""Verify the frozen first outcome with the exact charge-match correction."""

import argparse
from bisect import bisect_left
from fractions import Fraction as Q
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent


def voltage(self,x):
    source = self.slice
    j = bisect_left(source.charge,x*AH)
    require(0<=j<len(source.charge) and x>=0,"inside native sample support")
    if source.charge[j]==x*AH:
        return (Q(self.samples[j][1],10000),)*2
    a,b = [self.samples[i][1] for i in (j-1,j)]
    left,right = Q(0),Q(1)
    for _ in range(60):
        middle = (left+right)/2
        charge,_ = source.partial(j-1,middle)
        if charge==x:
            return ((a+(b-a)*middle)/10000,)*2
        if charge<x:
            left=middle
        else:
            right=middle
    return tuple(sorted((a+(b-a)*t)/10000 for t in (left,right)))


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256",required=True)
    cli.add_argument("--study-sha256",required=True)
    args = cli.parse_args()
    sys.path.insert(0,str(STUDY))
    frozen = runpy.run_path(str(STUDY/"run_cutoff.py"))
    from audit_power import AH, LiteralTrace, audit, require
    load,digest,encode = (frozen[k] for k in ("load","digest","encoded"))
    pins = load(HERE/"protocol.json")
    require((args.freeze_sha256,args.study_sha256)==(pins["freeze_sha256"],pins["study_sha256"]),"pinned correction inputs")
    context = frozen["bind"]()
    method = context[-1]
    freeze,result = STUDY/"freeze.json", STUDY/"results/study.json"
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256}
    require(load(freeze)==method and digest(freeze)==args.freeze_sha256 and digest(result)==args.study_sha256
            and load(result.with_name("first-attempt.json"))==marker,"pinned original study")
    LiteralTrace.voltage = voltage
    report = audit(context,marker,load(result))
    print(encode(report | {"study_sha256":args.study_sha256,"audit_version":pins["version"]}).decode(),end="")

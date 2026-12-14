# EN-02 continuous oxygen metrology sensitivity v1

This successor replaces no prior result. It encloses the fixed PR oxygen
reference over entire T/P instrument-error sensitivity rectangles,where the
parent evaluated only corners. See [registration](protocol.json),
[derivation and limits](reference.md) and [source bindings](source-contract.json).

All26 source admissions remain explicit. Two exposed means produce six distinct
model boxes and14 linked original-card views. The source's5.8% error is not used
as a confidence interval;no model is fitted and no physical accuracy is inferred.

With existing Python3.11/3.12 and bytecode disabled:

```sh
python -B -m unittest discover -s successors/oxygen-metrology-v1/tests/unit
python -B successors/oxygen-metrology-v1/study.py seal
python -B successors/oxygen-metrology-v1/study.py capture --freeze-sha256 HASH
python -B successors/oxygen-metrology-v1/study.py audit --freeze-sha256 HASH --study-sha256 HASH
python -B successors/oxygen-metrology-v1/study.py replay --freeze-sha256 HASH --study-sha256 HASH
python -B successors/oxygen-metrology-v1/study.py audit-replay --freeze-sha256 HASH --study-sha256 HASH --audit-sha256 HASH
```

First writes are exclusive. Changes after freezing require a successor version.
Retain failed and indeterminate boxes. Local capture/replay supplies no source
export,fresh-install,physical qualification or publication proof.

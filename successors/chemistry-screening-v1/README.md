# Chemistry screening v1

An additive, offline reaction-charge and complete-reactant-mass screen.
Run from the repository root using both the frozen SDK and successor paths:

```sh
PYTHONPATH=src:successors/chemistry-screening-v1/src python3.12 -m unittest discover -s successors/chemistry-screening-v1/tests
```

Read the [model, example command and scientific limits](../../docs/references/chemistry-screening-v1.md).
The [retained example output](results/example-result.json) is an authored
analytic sensitivity, with zero measured specimens. The original EN-02
study's discovered source files, protocols and outcomes remain unchanged.

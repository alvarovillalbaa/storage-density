# Sources and provenance

Last updated: 2026-11-02

The four Markdown snapshots are byte-exact members of the user's supplied ZIP;
`package-provenance.json` records archive/member hashes. Its archived assertions
describe the specification date, not the current implementation state.

Primary method references inspected on 2026-11-02:

- [SAM battery storage](https://samrepo.nlr.gov/help/battery_storage.html):
  operating-condition-aware voltage, temperature and degradation models.
- [SAM battery life](https://samrepo.nlr.gov/help/battery_life.html): calendar
  versus cycling degradation and model-specific combinations. Our invented
  linear rates are not SAM's calibrated chemistry models.
- [PyBaMM 25.4.0 model catalog](https://docs.pybamm.org/en/v25.4.0/source/api/models/):
  multiple electrochemical and equivalent-circuit model families. This project
  does not install PyBaMM or claim reproduction of those models.

These references inform the hierarchy and evidence requirements. They supply
none of the included numeric parameters. No laboratory/manufacturer dataset was
ingested. `data/manifests/catalog.json` owns rights, exclusions and missing
measurement details; `docs/references/model.md` owns equations and boundaries.

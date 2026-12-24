# lblkit has moved

lblkit now lives in its own repository: **https://github.com/jgridifier/lblkit**, with its
full history, packaging, CI and docs (https://jgridifier.github.io/lblkit/).

Use it from research-lab experiments as a dependency instead of a copy:

```bash
pip install "lblkit @ git+https://github.com/jgridifier/lblkit"   # until the PyPI release
pip install lblkit                                                 # once 0.1.0 is on PyPI
```

New methods go in that repo as one module plus an eval score card (see its MODULES.md).
Experiments that are not ready for the package still start here in research-lab.

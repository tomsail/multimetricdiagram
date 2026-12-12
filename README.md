[![Available on pypi](https://img.shields.io/pypi/v/multimetricdiagram.svg)](https://pypi.org/project/multimetricdiagram/)
[![Conda Version](https://img.shields.io/conda/vn/conda-forge/multimetricdiagram.svg)](https://anaconda.org/conda-forge/multimetricdiagram)
[![Documentation](https://github.com/oceanmodeling/multimetricdiagram/actions/workflows/docs.yml/badge.svg)](https://oceanmodeling.github.io/multimetricdiagram/)
[![CI](https://github.com/oceanmodeling/multimetricdiagram/actions/workflows/run_tests.yml/badge.svg)](https://github.com/oceanmodeling/multimetricdiagram/actions/workflows/run_tests.yml)
[![Pylint](https://github.com/oceanmodeling/multimetricdiagram/actions/workflows/pylint.yml/badge.svg?branch=main)](https://github.com/oceanmodeling/multimetricdiagram/actions/workflows/pylint.yml)
[![codecov](https://codecov.io/gh/oceanmodeling/multimetricdiagram/branch/main/graph/badge.svg)](https://codecov.io/gh/oceanmodeling/multimetricdiagram)

![multimetricdiagram logo](https://raw.githubusercontent.com/oceanmodeling/multimetricdiagram/main/docs/logo.png)

# multimetricdiagram

This package enables creation of multimetric diagrams: polar plots to visualize quantified differences/similarities of paired model and observation scalar or vector arrays — including total RMSD/SDQ, bias (MB/SDQ), pattern (URMSD/SDQ), amplitude (MSD/OSD, VS), and phase (CC) — ordered by the Diagnostic Index of Agreement with Symmetry (DIAS), which rewards realistic variance (unlike Taylor diagrams ordered by Nash-Sutcliffe efficiency).

Both static publication-ready **Matplotlib** figures and optional interactive **Bokeh** HTML diagrams (with hover tooltips, zoom/pan, and click-to-hide legends) are supported, along with Taylor diagram counterparts (`multimetricdiagram.alt.taylor` and `multimetricdiagram.bokeh.taylor`).

![Definitions figure: (a) an example model and observation time series, (b) the corresponding metrics, and (c) the resulting markerstick (orange); the Pythagorean triangle (blue) relating RMSD/SDQ (total), MB/SDQ (bias) and URMSD/SDQ (pattern); and green labels marking where amplitude or phase contributions to the pattern difference are dominant.](https://raw.githubusercontent.com/oceanmodeling/multimetricdiagram/main/docs/definitions_mmd.png)

## Installation

Requires Python 3.11 or later.

```bash
# PyPI (Matplotlib backend)
pip install multimetricdiagram

# PyPI with interactive Bokeh backend
pip install "multimetricdiagram[bokeh]"

# Conda / Mamba
mamba install -c conda-forge multimetricdiagram
```

## Documentation

Full documentation is available at **[oceanmodeling.github.io/multimetricdiagram](https://oceanmodeling.github.io/multimetricdiagram/)**:

- **[Diagram Elements](https://oceanmodeling.github.io/multimetricdiagram/diagram-elements/)** — definitions and geometry of markersticks, MSD/OSD shading, CC contours, and dominant contributor sectors.
- **[Usage Examples](https://oceanmodeling.github.io/multimetricdiagram/examples/)** — side-by-side Matplotlib and interactive Bokeh examples with runnable scripts in `usage_examples/`.
- **[User Guide & Notes](https://oceanmodeling.github.io/multimetricdiagram/guide/)** — function overview, layout/DPI notes, label de-crowding, legends, and package layout.
- **[API Reference](https://oceanmodeling.github.io/multimetricdiagram/reference/python-api/)** — full public Python API for Matplotlib, Bokeh, and Taylor diagrams.

## Acknowledgments

Label placement in `adjust_markerstick_labels()` was originally built on [textalloc](https://github.com/ckjellson/textalloc) by Christoffer Kjellson.

## License

BSD 3-Clause License. See `LICENSE`.

## Citation

If you use this package, please cite:

Codiga, Daniel L., "Improved Evaluation and Communication of Model–Observation Comparisons: The Diagnostic Index of Agreement with Symmetry, and the Multimetric Diagram as an Alternative to the Taylor Diagram", submitted manuscript, 2026.

The same citation is in `CITATION.cff`, from which GitHub's "Cite this repository" button gives it in APA and BibTeX formats.

D. Codiga, with Claude agents, 11/2026

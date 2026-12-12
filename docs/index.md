![multimetricdiagram logo](logo.png)

# multimetricdiagram

This package enables creation of **multimetric diagrams** — polar plots to visualize quantified differences/similarities of paired model and observation scalar or vector arrays (e.g., an array of scalar or vector model values and an array of associated observations; can be time series, spatial data, or any index).

For each pair, a single **markerstick** on the plot conveys five metrics:

- **Total difference**: root mean square difference (`RMSD`) normalized by the model and observation standard deviations in quadrature (`SDQ`).
- **Bias component**: normalized mean bias (`MB/SDQ`).
- **Pattern component**: unbiased RMSD normalized by SDQ (`URMSD/SDQ`), decomposed into:
    - **Amplitude contribution**: strength of variability, as measured by the standard deviation or variance (`MSD/OSD`, `VS`).
    - **Phase contribution**: degree to which model and observations vary together, as measured by the correlation coefficient (`CC`).

*(Amplitude and phase are used here, for convenience, in the broad sense that does not assume periodic signals.)*

### Key properties

- **DIAS ordering**: markerstick tip-ends are ordered by `RMSD/SDQ` and hence by their values of the **Diagnostic Index of Agreement with Symmetry (DIAS)**.
- **General applicability**: framed here in terms of model-observation pairs, but equally applicable to model-model comparisons or evaluations of paired observations collected by different measurement methods.
- **Comparison with a Taylor diagram**: similar to a normalized Taylor diagram that includes bias sticks, with two main exceptions:
    1. The perfection star is co-located with the polar plot origin.
    2. Model-observation comparisons — indicated by the distance between stick-ends of the markersticks and the perfection star — are ordered by **DIAS** (not Nash-Sutcliffe efficiency, NSE) and therefore **reward realistic variance** (unlike NSE's reward for damped variance).

## At a Glance

`multimetricdiagram` provides both a **Matplotlib** backend for publication-ready static figures and an optional interactive **Bokeh** backend with hover tooltips, zoom/pan, and click-to-hide legends. See [Usage Examples](examples.md) for the full set of examples and [Diagram Elements](diagram-elements.md) for definitions.

=== "Matplotlib"

    ![Multimetric diagram showing near-surface and near-bottom temperature comparisons](assets/example4.png)

=== "Bokeh"

    <iframe
      src="assets/example_bokeh2.html"
      width="100%"
      height="780"
      style="border:none;"
      loading="lazy">
    </iframe>

## Installation

Requires Python 3.11 or later. Dependencies: `numpy` 1.26 or later, `matplotlib` 3.8 or later. For the interactive Bokeh backend, install the optional `bokeh` extra (`bokeh` 3.3 or later, `colorcet`).

=== "PyPI"

    ```bash
    pip install multimetricdiagram
    ```

    With interactive Bokeh support:

    ```bash
    pip install "multimetricdiagram[bokeh]"
    ```

=== "Conda / Mamba"

    ```bash
    mamba install -c conda-forge multimetricdiagram
    ```

=== "From source (local, editable)"

    From the repository root folder:

    ```bash
    pip install -e .
    ```

    With Bokeh support:

    ```bash
    pip install -e ".[bokeh]"
    ```

    With conda: install the dependencies from conda-forge, then the package without dependencies:

    ```bash
    conda install -c conda-forge numpy matplotlib
    pip install --no-deps -e .
    ```

The usage examples assume the package is imported as:

=== "Matplotlib"

    ```python
    import multimetricdiagram as mmd
    ```

=== "Bokeh"

    ```python
    import multimetricdiagram as mmd
    from multimetricdiagram import bokeh as mmd_bokeh
    ```

## Acknowledgments

Label placement in `adjust_markerstick_labels()` was originally built on [textalloc](https://github.com/ckjellson/textalloc) by Christoffer Kjellson.

## License

BSD 3-Clause License. See [`LICENSE`](https://github.com/oceanmodeling/multimetricdiagram/blob/main/LICENSE).

## Citation

If you use this package, please cite:

> Codiga, Daniel L., "Improved Evaluation and Communication of Model–Observation Comparisons: The Diagnostic Index of Agreement with Symmetry, and the Multimetric Diagram as an Alternative to the Taylor Diagram", submitted manuscript, 2026.

The same citation is in [`CITATION.cff`](https://github.com/oceanmodeling/multimetricdiagram/blob/main/CITATION.cff), from which GitHub's "Cite this repository" button gives it in APA and BibTeX formats.

*D. Codiga, with Claude agents, 11/2026*

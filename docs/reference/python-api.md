# Python API

This page documents the **public Python API** of `multimetricdiagram`, including the core metric calculations, the Matplotlib backend, the optional interactive Bokeh backend (`multimetricdiagram.bokeh`), and the Taylor diagram modules (`multimetricdiagram.alt.taylor` and `multimetricdiagram.bokeh.taylor`).

---

## Metrics

Compute scalar, 2-D vector, or circular model-observation comparison metrics.

::: multimetricdiagram.calculate_metrics

---

## Matplotlib Backend

Static, publication-ready polar multimetric diagrams.

::: multimetricdiagram.make_fig_axes
::: multimetricdiagram.add_markerstick
::: multimetricdiagram.markerstick.MarkerStick
::: multimetricdiagram.adjust_markerstick_labels
::: multimetricdiagram.add_labeledmarker_legend
::: multimetricdiagram.text_polar

---

## Bokeh Backend

Interactive HTML multimetric diagrams with hover tooltips, zoom/pan, colormapping, and click-to-hide legends (optional extra: `pip install "multimetricdiagram[bokeh]"`).

::: multimetricdiagram.bokeh.make_figure
::: multimetricdiagram.bokeh.add_markersticks
::: multimetricdiagram.bokeh.add_markerstick
::: multimetricdiagram.bokeh.make_colormap
::: multimetricdiagram.bokeh.save
::: multimetricdiagram.bokeh.get_polar_figure
::: multimetricdiagram.bokeh.BokehColorMap
::: multimetricdiagram.bokeh.BokehMarkerSticks

---

## Taylor Diagram (Matplotlib)

Taylor diagram with the multimetric diagram's markersticks, labels, and legend (`multimetricdiagram.alt.taylor`).

::: multimetricdiagram.alt.taylor.calculate_metrics
::: multimetricdiagram.alt.taylor.make_fig_axes
::: multimetricdiagram.alt.taylor.add_markerstick

---

## Taylor Diagram (Bokeh)

Interactive Bokeh Taylor diagram (`multimetricdiagram.bokeh.taylor`).

::: multimetricdiagram.bokeh.taylor.calculate_metrics
::: multimetricdiagram.bokeh.taylor.make_figure
::: multimetricdiagram.bokeh.taylor.add_markersticks
::: multimetricdiagram.bokeh.taylor.add_markerstick

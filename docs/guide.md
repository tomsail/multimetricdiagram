# User Guide & Notes

## Purposes of Functions

=== "Matplotlib"

    Main functions (`import multimetricdiagram as mmd`):

    `calculate_metrics()`
    : Compute metrics from model-observation pairs (scalar or vector)

    `make_fig_axes()`
    : Generate figure, main polar axes, legend container axes above

    `add_markerstick()`
    : Add markerstick to polar axes, metrics for a model-observation pair

    `adjust_markerstick_labels()`
    : Reposition markerstick labels to minimize overlap

    `add_labeledmarker_legend()`
    : Add a marker legend, optionally with text labels on markers

    The `text_polar()` helper function (see [Helper Functions](#helper-functions) below) is public on purpose, as matplotlib's `ax.text()` with rotation is unreliable on polar axes. The package draws its rotated text (markerstick labels and the text on and around the polar axes) with `text_polar()` instead. It is public so that users can add their own rotated annotations to the diagram the same way.

=== "Bokeh"

    Main functions (`from multimetricdiagram import bokeh as mmd_bokeh`):

    `calculate_metrics()` *(from top-level `multimetricdiagram`)*
    : Compute metrics from model-observation pairs (scalar or vector)

    `make_figure()`
    : Create an interactive 1:1 Bokeh multimetric diagram figure (with optional MSD/OSD grayscale bar key)

    `add_markersticks()` / `add_markerstick()`
    : Add one or a group of markersticks as a `ColumnDataSource` with hover tooltips, optional colormapping, and click-to-hide legend entry

    `make_colormap()`
    : Create a shared `BokehColorMap` to color markersticks across one or more groups with a single colorbar

    `save()`
    : Save a Bokeh multimetric diagram as a standalone HTML file

    `get_polar_figure()`
    : Return the inner polar Bokeh figure from either a figure or a `Column` layout

### Metrics & Circular Variables

`calculate_metrics(model, observation, period=None, ...)` takes arrays of shape `(n,)` for scalars or `(n, 2)` for vectors (e.g. east and north components), of equal shape and with no `NaN` or `inf` values, and returns a dict of metrics; see the [API Reference](reference/python-api.md) for the full list and definitions. Circular scalar variables such as a phase angle can be handled (for any input range e.g. -180 to 180 deg, 0 to 360 deg, 1 to 12 months) by passing the `period` (`period=360` for degrees, `2*np.pi` for radians, `24` for hour of day): observations are taken as angles from their circular mean and the model-observation differences use within-cycle distances.

### Customizing `make_fig_axes()`

`make_fig_axes(**overrides)` accepts settings that replace its defaults: `figsize_inch`, `margins_t_b_l_r_inch`, `vgap_legend_rel_polar_inch`, `fontsize`, and the dicts `grid_info` and `vdcc_info` (e.g. line widths of gridlines and CC contours). See its docstring in the [API Reference](reference/python-api.md) for the valid keys; an unknown name raises an error that lists them. With `return_artists=True` it also returns a dict of the background artists, for fine-tuning (see [Notes about the code](#notes-about-the-code)).

## Notes About the Code

### Input Data Conditioning

!!! warning "No NaN or Inf Values"
    The user must condition the incoming data to exclude `NaN` and `inf` values.

### Grayscale Background & Markerstick Colors

Background elements of the plot are all in black/white or grayscale, including the main polar axes with shading to indicate MSD/OSD values and white contours to indicate CC values, and the MSD/OSD grayscale bar key at the bottom below the polar axes. This is intentional, such that the markersticks that indicate model-observation comparisons can be colored so they are more easily distinguished against the background. Using black or gray markersticks is possible but not recommended.

### Figure Sizing, Layout & DPI (Matplotlib)

The plot layout, spacing of graphical elements, and default fontsizes are tailored to work well for the default figure size of a full 8.5×11 inch page (US standard), with 1" margins at top and bottom and 0.5" left and right margins. In order to allow for multiple model-observation pairs to be presented on the diagram such that all remain legible, the plot elements nearly always will require most of the full page, to allow the polar axes to be sufficiently large. Changing the figure size, for example making it smaller by ~50% such that more than one multimetric diagram could be arranged on a single page, may yield legible results for simple cases with few model-observation pairs; however if attempting this be aware that it will mean some background elements are less legible and/or overlap, and will require some potentially extensive fine-tuning.

The first tools for that are `make_fig_axes()`'s settings (`fontsize`, `margins_t_b_l_r_inch`, `grid_info`, `vdcc_info`). `make_fig_axes(return_artists=True)` also returns a dict of the background artists, grouped by kind (e.g. `'circular_gridlines'`, `'shading'`, `'cc_contours'`, `'markerstick_keys'`, `'grayscale_bar_ax'`; see its docstring for all keys), so they can be restyled or removed. `add_markerstick()`, `add_labeledmarker_legend()` and `text_polar()` return the artists they draw (`add_markerstick()` as a named tuple, `MarkerStick(marker, stick, labels)`, which unpacks like a 3-tuple), and `adjust_markerstick_labels()` returns the labels it moved, each with its leader line.

The layout does not depend on `dpi`. `plt.savefig()` without `dpi` uses matplotlib's default resolution (100 dpi: an 850×1100-pixel PNG at the default page size); pass `dpi=300` or more for clear images, as the usage examples do.

### Labels & De-crowding

Label text (the `'text'` in `label_info`, and legend entry labels) can be any object, such as a number; it is converted with `str()`, and `None` gives no label. Crowding of labeled markersticks can be mitigated by adjusting the label positions using the `'position'` key in `label_info`, and/or by adjusting the markerstick styles to make them more distinguishable, for example by using different colors and transparencies, marker shapes, and/or stick linestyles. Crowding can also be reduced by calling `adjust_markerstick_labels()` (see [Ex 5](examples.md#ex-5-vector-inputs-crowded-markersticks)). This function is meant to be called after all `add_markerstick()` calls are complete (calling it again starts over from the preset positions). It leaves labels that overlap nothing at their preset positions, moves each overlapping label to a nearby clear spot (preserving its stick-aligned rotation), and draws a thin leader line back to the marker wherever a label is moved. Its placement approach was originally built on [textalloc](https://github.com/ckjellson/textalloc) by Christoffer Kjellson.

### Legends

Matplotlib's own built-in legend functions (e.g. `ax.legend()`, `fig.legend()`) can be used instead of `add_labeledmarker_legend()`, and are simpler and more direct whenever the legend does not need to include text labels drawn on the markersticks themselves (e.g. all keys in the legend are unadorned markers — see [Ex 1](examples.md#ex-1-single-group-default-style)). Use `add_labeledmarker_legend()` specifically when the markersticks on the polar plot must carry their own text labels (via `add_markerstick()`'s `label_info`) and the legend needs to explain what those labels mean, annotating a representative marker's label placement/meaning within each legend entry (which is beyond what matplotlib's built-in legend functions can do — see [Ex 2](examples.md#ex-2-one-label-per-markerstick-labeled-marker-legend)–[Ex 5](examples.md#ex-5-vector-inputs-crowded-markersticks)).

## Package Layout

```text
src/multimetricdiagram/
    __init__.py      public API: the five main functions, plus text_polar()
    metrics.py       calculate_metrics()
    axes.py          make_fig_axes()
    markerstick.py   add_markerstick(), _resolve_markerstick_style()
    labels.py        adjust_markerstick_labels() and geometry helpers
    legend.py        add_labeledmarker_legend() and label-position helpers
    _geometry.py     shared polar/Taylor geometry, shading and contour helpers
    _text.py         text_polar() (helper; also public)
    _defaults.py     shared default style values
    bokeh/           optional interactive Bokeh backend (multimetricdiagram.bokeh)
    alt/             other material, including Taylor diagrams (multimetricdiagram.alt.taylor)
```

Outside `src/`, `usage_examples/` holds the runnable usage examples and `docs/` the documentation source and figures; neither is installed with the package.

## Helper Functions

Grouped by module; see [Package Layout](#package-layout).

- **`_text.py`**
    - `text_polar()` — Rotated text at a polar position, drawn as a path; public (see the note under [Purposes of Functions](#purposes-of-functions)); used by `add_markerstick`, `make_fig_axes`.
    - `_PolarTextPatch` (class) — The patch `text_polar()` returns; recomputes its transform at each draw.
- **`metrics.py`**
    - `_check_spread()` — Check that SDQ can be computed (no underflow or overflow); used by `calculate_metrics`.
- **`axes.py`**
    - `_check_axes_sizes()`, `_vd()`, `_cc()`, `_fmt_tick_k()` — Axes-size check, |VD| and CC at diagram positions, grayscale bar tick labels; used by `make_fig_axes`.
    - `_draw_polar_grid_and_reference_lines()`, `_draw_sector_text_and_cc_caption()`, `_draw_vd_shading_and_cc_contours()`, `_draw_markerstick_keys()`, `_draw_msdosd_grayscale_bar()` — Draw the diagram's background elements and MSD/OSD grayscale bar; used by `make_fig_axes`.
- **`markerstick.py`**
    - `MarkerStick` (class) — Named tuple `(marker, stick, labels)` that `add_markerstick` returns.
    - `_draw_markerstick()` — Draw a marker, its stick and its labels at given positions; used by `add_markerstick`.
    - `_resolve_markerstick_style()` — Handle defaults and overrides for markerstick styling; used by `add_markerstick`, `add_labeledmarker_legend`.
    - `_default_label_color()`, `_single_color()` — Default marker-label color (marker edge color; face color if the edge is invisible; else black); used by `add_markerstick`, `add_labeledmarker_legend`.
    - `_label_dicts()` — Check `label_info` and return it as a list of label dicts; used by `add_markerstick`, `add_labeledmarker_legend`.
    - `_marker_centroid()` — Center of a marker shape (area centroid if closed, else center of its extents); used by `add_markerstick`, `make_fig_axes`.
    - `_marker_extents_pt()`, `_edge_shift_pt()` — Marker extents in points, and label shifts measured as gaps from the marker edge; used by `add_markerstick`, `add_labeledmarker_legend`.
- **`labels.py`** *(all used by `adjust_markerstick_labels`)*
    - `_obstacles()`, `_Scene` (class), `_scene()`, `_sector_test()` — The diagram's fixed elements that labels avoid, and the plotted sector labels must stay inside.
    - `_label_quad()`, `_hits()`, `_overlaps()`, `_fewest_overlaps()`, `_clear_labels()` — A label's rotated box, overlap tests, and the labels that already overlap nothing (left in place).
    - `_candidate_shifts()`, `_ring_shifts()`, `_best_spot()` — Candidate spots for a moved label (rings around its marker, then a grid) and the choice among them.
    - `_has_leader()`, `_leader()`, `_leader_crosses()`, `_along_own_stick()`, `_exit_fraction()` — Leader lines: whether one is needed, where it starts, what it crosses, and keeping it clear of its own stick.
    - `_grown()`, `_convex_hull()`, `_convex_overlap()` — Geometry for the overlap tests.
- **`legend.py`** *(all used by `add_labeledmarker_legend`)*
    - `_resolve_legend_label_props()` — Apply label position presets.
    - `_LabeledMarkerHandler` (class), `_text_renderer()`, `_text_extent_pt()`, `_line_marker_extents_pt()`, `_marker_half_extent_pt()`, `_kwarg_or_rc()`, `_blank_title()`, `_layout_for_labels()` — Legend handler that draws each row's marker labels, text measurement without drawing, and legend spacing that fits the labels.

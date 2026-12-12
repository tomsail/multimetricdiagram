# Usage Examples

!!! tip "DPI and Interactive Output"
    For Matplotlib, save figures at `dpi=300` or more for clear images (the layout does not depend on `dpi`; matplotlib's default is 100 dpi). For interactive web output with hover tooltips, zoom/pan, and click-to-hide legends, switch to the **Bokeh** tab on any example below (switching one tab switches all tabs across the page).

The examples use these lists, one entry per station: `stnslist` (station names), `depth` (bottom depths), `TempSurfaceMod`/`TempSurfaceObs` and `TempBottomMod`/`TempBottomObs` (temperature time series, arrays of shape `(n,)`), and `CurrentSurfaceMod`/`CurrentSurfaceObs` (velocity time series, arrays of shape `(n, 2)`). Runnable versions are in the `usage_examples` folder: `example1.py` to `example6.py` for Matplotlib and `example_bokeh1.py` to `example_bokeh5.py` for Bokeh, with synthetic data from `example_data.py`. Run them from that folder, e.g. `python example1.py` or `python example_bokeh1.py`; each saves its plot there (`example1.png`, `example_bokeh1.html`, ...).

## Ex 1: Single Group, Default Style

One group of model-observation pairs; default marker style, no marker labels; legend in the legend axes above the diagram; legend by Matplotlib's built-in `ax.legend()`, simpler and more direct than `add_labeledmarker_legend()` because no marker labels are needed. In the Bokeh counterpart, hovering over any marker shows the station ID and all metrics, and clicking the legend entry above the diagram toggles visibility.

=== "Matplotlib"

    ```python
    import multimetricdiagram as mmd

    fig, ax_polar, ax_legend = mmd.make_fig_axes()
    for mod, obs in zip(TempSurfaceMod, TempSurfaceObs):
        ms = mmd.add_markerstick(ax_polar, mmd.calculate_metrics(mod, obs))
    ax_legend.legend([ms.marker], ['Near-Surface Temperature'], loc='center')
    fig.savefig('example1.png', dpi=300)
    ```

    ![Example 1: Single group of near-surface temperature markersticks, default style](assets/example1.png)

=== "Bokeh"

    ```python
    import multimetricdiagram as mmd
    from multimetricdiagram import bokeh as mmd_bokeh

    metrics = [mmd.calculate_metrics(mod, obs) for mod, obs in zip(TempSurfaceMod, TempSurfaceObs)]
    fig = mmd_bokeh.make_figure(title='Near-Surface Temperature')
    mmd_bokeh.add_markersticks(fig, metrics, labels=stnslist, group='Near-Surface Temperature')
    mmd_bokeh.save(fig, 'example_bokeh1.html', title='Multimetric Diagram - Ex 1')
    ```

    <iframe
      src="../assets/example_bokeh1.html"
      width="100%"
      height="780"
      style="border:none;"
      loading="lazy">
    </iframe>

## Ex 2: One Label per Markerstick & Labeled-Marker Legend

Same as Ex 1, but: one label per markerstick; labeledmarker legend.

=== "Matplotlib"

    ```python
    import multimetricdiagram as mmd

    fig, ax_polar, ax_legend = mmd.make_fig_axes()
    for stn, mod, obs in zip(stnslist, TempSurfaceMod, TempSurfaceObs):
        mmd.add_markerstick(ax_polar, mmd.calculate_metrics(mod, obs), label_info={'text': stn})
    legend_entry = {'label': 'Near-Surface Temperature', 'label_info': {'text': 'StnID'}}
    mmd.add_labeledmarker_legend(ax_legend, legend_entry, loc='center')
    fig.savefig('example2.png', dpi=300)
    ```

    ![Example 2: Single group with one label per markerstick and labeled-marker legend](assets/example2.png)

=== "Bokeh"

    In Bokeh, per-markerstick labels are displayed interactively via hover tooltips by passing `labels=stnslist` to `add_markersticks()` (same code and plot as Ex 1), so static text labels around markers are not needed.

    ```python
    import multimetricdiagram as mmd
    from multimetricdiagram import bokeh as mmd_bokeh

    metrics = [mmd.calculate_metrics(mod, obs) for mod, obs in zip(TempSurfaceMod, TempSurfaceObs)]
    fig = mmd_bokeh.make_figure(title='Near-Surface Temperature')
    mmd_bokeh.add_markersticks(fig, metrics, labels=stnslist, group='Near-Surface Temperature')
    mmd_bokeh.save(fig, 'example_bokeh1.html', title='Multimetric Diagram - Ex 1')
    ```

    <iframe
      src="../assets/example_bokeh1.html"
      width="100%"
      height="780"
      style="border:none;"
      loading="lazy">
    </iframe>

## Ex 3: Two Labels per Markerstick, Custom Style, Legend on Polar Axes

Same as Ex 2, but: near-bottom temperature; two labels per markerstick; custom markerstick style; legend at lower left on polar axes.

=== "Matplotlib"

    ```python
    import multimetricdiagram as mmd

    fig, ax_polar, _ = mmd.make_fig_axes()  # legend axes not used
    style = {'marker': 's', 'color': 'b'}
    for stn, z, mod, obs in zip(stnslist, depth, TempBottomMod, TempBottomObs):
        labels = [{'text': stn, 'position': 'beside'}, {'text': z, 'position': 'inside'}]
        mmd.add_markerstick(
            ax_polar, mmd.calculate_metrics(mod, obs), markerstick_style=style, label_info=labels
        )
    legend_labels = [
        {'text': 'StnID', 'position': 'beside'},
        {'text': 'Depth [m]', 'position': 'inside'},
    ]
    legend_entry = {
        'label': 'Near-Bottom Temperature',
        'markerstick_style': style,
        'label_info': legend_labels,
    }
    # legend inside the diagram: its upper-left corner at (0.02, 0.42), in fractions of ax_polar
    mmd.add_labeledmarker_legend(ax_polar, legend_entry, loc='upper left', bbox_to_anchor=(0.02, 0.42))
    fig.savefig('example3.png', dpi=300)
    ```

    ![Example 3: Near-bottom temperature with two labels per markerstick, custom style, and legend on polar axes](assets/example3.png)

=== "Bokeh"

    In Bokeh, custom markerstick styling is passed via `style={'marker': 's', 'color': 'b'}` and additional per-station fields (such as bottom depth) are shown on hover via `hover_data={'Depth [m]': depth}` — demonstrated together with the near-surface group in [Ex 4](#ex-4-two-groups-superposed-on-one-diagram) below.

## Ex 4: Two Groups Superposed on One Diagram

Groups of Ex 2 and Ex 3 superposed on one diagram; labeledmarker legend with two items (one `add_labeledmarker_legend()` call, 2-item list passed); legend at lower left on polar axes. In Bokeh, both groups are added to the same figure with custom styles, extra hover metadata (`Depth [m]`), and click-to-hide legend entries above the diagram.

=== "Matplotlib"

    ```python
    import multimetricdiagram as mmd

    fig, ax_polar, _ = mmd.make_fig_axes()  # legend axes not used
    style = {'marker': 's', 'color': 'b'}
    for i, stn in enumerate(stnslist):
        surface = mmd.calculate_metrics(TempSurfaceMod[i], TempSurfaceObs[i])
        mmd.add_markerstick(ax_polar, surface, label_info={'text': stn})
        bottom = mmd.calculate_metrics(TempBottomMod[i], TempBottomObs[i])
        labels = [{'text': stn, 'position': 'beside'}, {'text': depth[i], 'position': 'inside'}]
        mmd.add_markerstick(ax_polar, bottom, markerstick_style=style, label_info=labels)
    legend_labels = [
        {'text': 'StnID', 'position': 'beside'},
        {'text': 'Depth [m]', 'position': 'inside'},
    ]
    mmd.add_labeledmarker_legend(
        ax_polar,
        [
            {'label': 'Near-Surface Temperature', 'label_info': {'text': 'StnID'}},
            {
                'label': 'Near-Bottom Temperature',
                'markerstick_style': style,
                'label_info': legend_labels,
            },
        ],
        loc='upper left',
        bbox_to_anchor=(0.02, 0.42),
    )
    fig.savefig('example4.png', dpi=300)
    ```

    ![Example 4: Near-surface and near-bottom temperature superposed on one diagram](assets/example4.png)

=== "Bokeh"

    ```python
    import multimetricdiagram as mmd
    from multimetricdiagram import bokeh as mmd_bokeh

    surface = [mmd.calculate_metrics(mod, obs) for mod, obs in zip(TempSurfaceMod, TempSurfaceObs)]
    bottom = [mmd.calculate_metrics(mod, obs) for mod, obs in zip(TempBottomMod, TempBottomObs)]

    fig = mmd_bokeh.make_figure(title='Near-Surface and Near-Bottom Temperature')
    mmd_bokeh.add_markersticks(fig, surface, labels=stnslist, group='Near-Surface Temperature')
    mmd_bokeh.add_markersticks(
        fig,
        bottom,
        labels=stnslist,
        group='Near-Bottom Temperature',
        style={'marker': 's', 'color': 'b'},
        hover_data={'Depth [m]': depth},
    )
    mmd_bokeh.save(fig, 'example_bokeh2.html', title='Multimetric Diagram - Ex 2')
    ```

    <iframe
      src="../assets/example_bokeh2.html"
      width="100%"
      height="780"
      style="border:none;"
      loading="lazy">
    </iframe>

## Ex 5: Vector Inputs & Crowded Markersticks

Vector inputs (near-surface current); six model-observation pairs whose markersticks crowd together. In Matplotlib, labels are repositioned by `adjust_markerstick_labels()` to avoid overlap (with leader lines back to their markers). In Bokeh, interactive zoom and hover tooltips identify each markerstick without static label placement.

=== "Matplotlib"

    ```python
    import multimetricdiagram as mmd

    fig, ax_polar, _ = mmd.make_fig_axes()  # legend axes not used
    style = {'marker': '^'}
    results = []
    for stn, mod, obs in zip(stnslist, CurrentSurfaceMod, CurrentSurfaceObs):
        metrics = mmd.calculate_metrics(mod, obs)
        results.append(
            mmd.add_markerstick(ax_polar, metrics, markerstick_style=style, label_info={'text': stn})
        )
    mmd.adjust_markerstick_labels(ax_polar, results)
    legend_entry = {
        'label': 'Near-Surface Current',
        'markerstick_style': style,
        'label_info': {'text': 'StnID'},
    }
    mmd.add_labeledmarker_legend(ax_polar, legend_entry, loc='upper left', bbox_to_anchor=(0.02, 0.42))
    fig.savefig('example5.png', dpi=300)
    ```

    ![Example 5: Vector inputs with crowded markersticks repositioned by adjust_markerstick_labels()](assets/example5.png)

=== "Bokeh"

    ```python
    import multimetricdiagram as mmd
    from multimetricdiagram import bokeh as mmd_bokeh

    metrics = [
        mmd.calculate_metrics(mod, obs) for mod, obs in zip(CurrentSurfaceMod, CurrentSurfaceObs)
    ]
    fig = mmd_bokeh.make_figure(title='Near-Surface Current')
    mmd_bokeh.add_markersticks(
        fig,
        metrics,
        labels=stnslist,
        group='Near-Surface Current',
        style={'marker': '^', 'color': 'r'},
    )
    mmd_bokeh.save(fig, 'example_bokeh3.html', title='Multimetric Diagram - Ex 3')
    ```

    <iframe
      src="../assets/example_bokeh3.html"
      width="100%"
      height="780"
      style="border:none;"
      loading="lazy">
    </iframe>

## Ex 6: Taylor Diagram

Same as Ex 2, but on a Taylor diagram (`multimetricdiagram.alt.taylor` for Matplotlib, `multimetricdiagram.bokeh.taylor` for Bokeh). The metrics are passed to `make_fig_axes()` / `make_figure()` so it can choose one- or two-quadrant variant, and the outer radius. Two example figures: `patternonly=True`, bias set to zero, only markers with no bias sticks (`example6_patternonly.png` / `example_bokeh5_patternonly.html`); then default (`patternonly=False`) so bias sticks are shown (`example6.png` / `example_bokeh5.html`). In the latter, note the stations appear in different order, by distance of stick end to star, compared to Ex 2; the ordering is by NSE here and by DIAS in Ex 2.

=== "Matplotlib"

    ```python
    import multimetricdiagram as mmd

    taylor = mmd.alt.taylor
    for patternonly in (True, False):
        metrics = [
            taylor.calculate_metrics(mod, obs, patternonly=patternonly)
            for mod, obs in zip(TempSurfaceMod, TempSurfaceObs)
        ]
        fig, ax_polar, ax_legend = taylor.make_fig_axes(metrics=metrics, patternonly=patternonly)
        for stn, m in zip(stnslist, metrics):
            taylor.add_markerstick(ax_polar, m, label_info={'text': stn})
        legend_entry = {'label': 'Near-Surface Temperature', 'label_info': {'text': 'StnID'}}
        taylor.add_labeledmarker_legend(ax_legend, legend_entry, loc='center')
        fig.savefig('example6_patternonly.png' if patternonly else 'example6.png', dpi=300)
    ```

    **`patternonly=True`** (markers only, no bias sticks):

    ![Example 6 (patternonly=True): Taylor diagram without bias sticks](assets/example6_patternonly.png)

    **`patternonly=False`** (default, with bias sticks):

    ![Example 6 (patternonly=False): Taylor diagram with bias sticks](assets/example6.png)

=== "Bokeh"

    ```python
    from multimetricdiagram.bokeh import taylor

    for patternonly in (True, False):
        metrics = [
            taylor.calculate_metrics(mod, obs, patternonly=patternonly)
            for mod, obs in zip(TempSurfaceMod, TempSurfaceObs)
        ]
        title = 'Taylor Diagram — Pattern Only' if patternonly else 'Taylor Diagram — With Bias Sticks'
        fig = taylor.make_figure(metrics=metrics, patternonly=patternonly, title=title)
        taylor.add_markersticks(fig, metrics, labels=stnslist, group='Near-Surface Temperature')
        out = 'example_bokeh5_patternonly.html' if patternonly else 'example_bokeh5.html'
        taylor.save(fig, out, title=title)
    ```

    **`patternonly=True`** (markers only, no bias sticks):

    <iframe
      src="../assets/example_bokeh5_patternonly.html"
      width="100%"
      height="750"
      style="border:none;"
      loading="lazy">
    </iframe>

    **`patternonly=False`** (default, with bias sticks):

    <iframe
      src="../assets/example_bokeh5.html"
      width="100%"
      height="750"
      style="border:none;"
      loading="lazy">
    </iframe>

## Ex 7: Color Markersticks by an Additional Variable (Bokeh)

In Bokeh, markersticks can be colored by an additional variable (here, station bottom depth) using a shared colormap (`make_colormap()`) and right-hand colorbar across multiple groups (surface circles, bottom squares); legend icons stay neutral so shape encodes group and color encodes depth.

=== "Bokeh"

    ```python
    import multimetricdiagram as mmd
    from multimetricdiagram import bokeh as mmd_bokeh

    surface = [mmd.calculate_metrics(mod, obs) for mod, obs in zip(TempSurfaceMod, TempSurfaceObs)]
    bottom = [mmd.calculate_metrics(mod, obs) for mod, obs in zip(TempBottomMod, TempBottomObs)]

    fig = mmd_bokeh.make_figure(title='Temperature Colored by Station Depth')
    cmap = mmd_bokeh.make_colormap(min(depth), max(depth), palette='rainbow4', label='Depth [m]')
    mmd_bokeh.add_markersticks(
        fig,
        surface,
        labels=stnslist,
        group='Near-Surface Temperature',
        style={'marker': 'o'},
        color_by=depth,
        colormap=cmap,
    )
    mmd_bokeh.add_markersticks(
        fig,
        bottom,
        labels=stnslist,
        group='Near-Bottom Temperature',
        style={'marker': 's'},
        color_by=depth,
        colormap=cmap,
    )
    mmd_bokeh.save(fig, 'example_bokeh4.html', title='Multimetric Diagram - Ex 4')
    ```

    <iframe
      src="../assets/example_bokeh4.html"
      width="100%"
      height="780"
      style="border:none;"
      loading="lazy">
    </iframe>

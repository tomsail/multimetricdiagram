import importlib
import sys

import numpy as np
import pytest

import multimetricdiagram as mmd

OBS = np.array([1.0, 2.5, 3.0, 4.5, 6.0, 5.5, 7.0, 8.5])
MOD_A = np.array([1.5, 2.0, 3.8, 4.0, 6.5, 6.2, 6.9, 9.4])
MOD_B = 2 * OBS - MOD_A
MOD_C = 0.8 * OBS + 0.3


def test_import_without_bokeh_raises_clear_error(monkeypatch):
    monkeypatch.setattr(importlib.util, 'find_spec', lambda name, *a, **kw: None)
    saved = {k: v for k, v in sys.modules.items() if k.startswith('multimetricdiagram.bokeh')}
    for k in saved:
        sys.modules.pop(k, None)
    try:
        with pytest.raises(ImportError, match='multimetricdiagram\\[bokeh\\]'):
            importlib.import_module('multimetricdiagram.bokeh')
    finally:
        for k in list(sys.modules):
            if k.startswith('multimetricdiagram.bokeh'):
                sys.modules.pop(k, None)
        sys.modules.update(saved)


def _sample_metrics():
    return [
        mmd.calculate_metrics(MOD_A, OBS),
        mmd.calculate_metrics(MOD_B, OBS),
        mmd.calculate_metrics(MOD_C, OBS),
    ]


def test_make_figure_layouts_aspect_and_validation():
    pytest.importorskip('bokeh')
    from bokeh.layouts import Column
    from bokeh.models import HoverTool
    from bokeh.plotting import figure

    from multimetricdiagram import bokeh as mmd_bokeh

    layout = mmd_bokeh.make_figure(title='Test MMD')
    assert isinstance(layout, Column)
    assert len(layout.children) == 2
    polar = mmd_bokeh.get_polar_figure(layout)
    assert isinstance(polar, figure)
    assert mmd_bokeh.get_polar_figure(polar) is polar

    # 1:1 data-to-pixel aspect ratio regardless of legends/colorbars
    px_per_x = polar.frame_width / (polar.x_range.end - polar.x_range.start)
    px_per_y = polar.frame_height / (polar.y_range.end - polar.y_range.start)
    assert np.isclose(px_per_x, px_per_y, rtol=0.01)

    # explicit non-square width/height still preserves exact 1:1 aspect ratio
    rect = mmd_bokeh.make_figure(width=600, height=400, show_grayscale_bar=False)
    assert np.isclose(
        rect.frame_width / (rect.x_range.end - rect.x_range.start),
        rect.frame_height / (rect.y_range.end - rect.y_range.start),
        rtol=1e-6,
    )

    # CC contour hover enabled by default, opt-out via hover_cc=False
    cc_hovers = [t for t in polar.tools if isinstance(t, HoverTool)]
    assert len(cc_hovers) == 1
    assert len(cc_hovers[0].renderers) == 4  # pos, +0.98, neg, unit circle

    polar_only = mmd_bokeh.make_figure(
        show_grayscale_bar=False, show_keys=False, show_cc_caption=True, hover_cc=False
    )
    assert isinstance(polar_only, figure)
    assert not any(isinstance(t, HoverTool) for t in polar_only.tools)

    with pytest.raises(ValueError, match='width and height'):
        mmd_bokeh.make_figure(width=0)
    with pytest.raises(ValueError, match='fontsize'):
        mmd_bokeh.make_figure(fontsize=-1)
    with pytest.raises(TypeError, match='Bokeh figure or layout'):
        mmd_bokeh.get_polar_figure('not a figure')


def test_add_markersticks_batch_mapping_and_single():
    pytest.importorskip('bokeh')
    from bokeh.models import HoverTool, Legend

    from multimetricdiagram import bokeh as mmd_bokeh

    metrics = _sample_metrics()
    fig = mmd_bokeh.make_figure()
    res = mmd_bokeh.add_markersticks(
        fig,
        {'StnA': metrics[0], 'StnB': metrics[1], 'StnC': metrics[2]},
        group='Surface Temp',
        style={'marker': '^', 'color': 'b', 'linestyle': '--', 'size': 13},
        hover_data={'Depth [m]': [10, 25, 50]},
    )
    assert len(res.source.data['x0']) == 3
    assert res.source.data['label'] == ['StnA', 'StnB', 'StnC']
    assert res.markers.glyph.marker == 'triangle'
    assert res.markers.glyph.line_color == 'blue'
    assert res.sticks.glyph.line_dash == 'dashed'
    assert res.colormap is None

    single = mmd_bokeh.add_markerstick(
        fig,
        metrics[0],
        label='Single',
        group='Extra',
        style={'marker': 's', 'color': 'g'},
        hover_data={'Depth [m]': 12},
    )
    assert len(single.source.data['x0']) == 1

    polar = mmd_bokeh.get_polar_figure(fig)
    legends = [item for item in polar.above if isinstance(item, Legend)]
    assert len(legends) == 1
    assert [it.label.value for it in legends[0].items] == ['Surface Temp', 'Extra']
    assert legends[0].click_policy == 'hide'
    hovers = [t for t in polar.tools if isinstance(t, HoverTool)]
    assert len(hovers) == 3  # 1 CC contour hover + 2 markerstick group hovers


def test_color_by_shared_colormap_and_single_colorbar():
    pytest.importorskip('bokeh')
    from bokeh.models import ColorBar, Legend

    from multimetricdiagram import bokeh as mmd_bokeh

    metrics = _sample_metrics()
    fig = mmd_bokeh.make_figure()
    cmap = mmd_bokeh.make_colormap(0, 100, palette='Cividis256', label='Depth [m]')

    res1 = mmd_bokeh.add_markersticks(
        fig,
        metrics,
        labels=['S1', 'S2', 'S3'],
        group='Surface',
        style={'marker': 'o'},
        color_by=[10.0, 45.0, 90.0],
        colormap=cmap,
    )
    res2 = mmd_bokeh.add_markersticks(
        fig,
        metrics,
        labels=['S1', 'S2', 'S3'],
        group='Bottom',
        style={'marker': 's', 'filled': True},
        color_by=[20.0, 60.0, 95.0],
        colormap=cmap,
    )
    assert res1.colormap is cmap and res2.colormap is cmap

    polar = mmd_bokeh.get_polar_figure(fig)
    colorbars = [item for item in polar.right if isinstance(item, ColorBar)]
    assert len(colorbars) == 1
    assert colorbars[0].title == 'Depth [m]'

    # legend entries use neutral dark proxy renderers (not data-mapped first-point color)
    legend = next(item for item in polar.above if isinstance(item, Legend))
    assert len(legend.items) == 2
    for item in legend.items:
        assert len(item.renderers) == 2
        assert all(r.glyph.line_color == '#333333' for r in item.renderers)


def test_color_by_metric_key_and_constant_values():
    pytest.importorskip('bokeh')
    from multimetricdiagram import bokeh as mmd_bokeh

    metrics = _sample_metrics()
    fig = mmd_bokeh.make_figure(show_grayscale_bar=False)
    res = mmd_bokeh.add_markersticks(fig, metrics, color_by='DIAS')
    assert res.colormap is not None
    assert res.colormap.label == 'DIAS'

    # constant metric value ('n' == 8 for all 3) pads low/high cleanly without error
    res_const = mmd_bokeh.add_markersticks(fig, metrics, color_by='n')
    assert res_const.colormap is not None
    assert res_const.colormap.mapper.low < 8.0 < res_const.colormap.mapper.high


def test_add_markersticks_input_validation():
    pytest.importorskip('bokeh')
    from multimetricdiagram import bokeh as mmd_bokeh

    metrics = _sample_metrics()
    fig = mmd_bokeh.make_figure(show_grayscale_bar=False)

    with pytest.raises(ValueError, match='at least one'):
        mmd_bokeh.add_markersticks(fig, [])
    with pytest.raises(TypeError, match='add_markerstick\\(\\)'):
        mmd_bokeh.add_markersticks(fig, metrics[0])
    with pytest.raises(ValueError, match='labels length'):
        mmd_bokeh.add_markersticks(fig, metrics, labels=['only_one'])
    with pytest.raises(ValueError, match='color_by length'):
        mmd_bokeh.add_markersticks(fig, metrics, color_by=[1.0])
    with pytest.raises(KeyError, match='nonexistent'):
        mmd_bokeh.add_markersticks(fig, metrics, color_by='nonexistent')
    with pytest.raises(ValueError, match='hover_data'):
        mmd_bokeh.add_markersticks(fig, metrics, hover_data={'d': [1, 2]})
    with pytest.raises(ValueError, match='vmin must be <= vmax'):
        mmd_bokeh.make_colormap(10.0, 5.0)


def test_save_standalone_html(tmp_path):
    pytest.importorskip('bokeh')
    from multimetricdiagram import bokeh as mmd_bokeh

    fig = mmd_bokeh.make_figure()
    mmd_bokeh.add_markersticks(
        fig, _sample_metrics(), labels=['A', 'B', 'C'], group='Test', color_by=[1, 2, 3]
    )
    out = mmd_bokeh.save(fig, tmp_path / 'mmd.html', title='My MMD', resources='inline')
    assert out.exists()
    text = out.read_text(encoding='utf-8')
    assert '<title>My MMD</title>' in text
    assert 'Bokeh' in text

    out_cdn = mmd_bokeh.save(fig, tmp_path / 'mmd_cdn.html', resources='cdn')
    assert out_cdn.exists()
    assert len(out_cdn.read_text(encoding='utf-8')) < len(text)

    with pytest.raises(ValueError, match='inline'):
        mmd_bokeh.save(fig, tmp_path / 'bad.html', resources='bogus')


def test_bokeh_taylor_1q_2q_patternonly_and_colormap(tmp_path):
    pytest.importorskip('bokeh')
    from bokeh.models import ColorBar, HoverTool

    from multimetricdiagram.bokeh import taylor

    metrics_bias = [
        taylor.calculate_metrics(MOD_A, OBS),
        taylor.calculate_metrics(MOD_B, OBS),
        taylor.calculate_metrics(MOD_C, OBS),
    ]
    fig = taylor.make_figure(metrics=metrics_bias, title='Taylor 1Q')
    assert np.isclose(
        fig.frame_width / (fig.x_range.end - fig.x_range.start),
        fig.frame_height / (fig.y_range.end - fig.y_range.start),
        rtol=0.01,
    )
    res = taylor.add_markersticks(
        fig,
        metrics_bias,
        labels=['A', 'B', 'C'],
        group='Temp',
        color_by=[10.0, 20.0, 30.0],
        color_label='Depth [m]',
    )
    assert len(res.source.data['x0']) == 3
    assert len([c for c in fig.right if isinstance(c, ColorBar)]) == 1
    assert len([t for t in fig.tools if isinstance(t, HoverTool)]) == 4  # 3 grid + 1 markers
    out = taylor.save(fig, tmp_path / 'taylor.html')
    assert out.exists() and out.stat().st_size > 0

    # patternonly=True omits sticks (line_width == 0)
    metrics_pat = [taylor.calculate_metrics(MOD_A, OBS, patternonly=True)]
    fig_pat = taylor.make_figure(metrics=metrics_pat, patternonly=True)
    res_pat = taylor.add_markerstick(fig_pat, metrics_pat[0], label='A', group='Pat')
    assert res_pat.sticks.glyph.line_width == 0.0

    # 2-quadrant automatic choice when CC < 0
    neg_mod = -OBS + 1.0
    metrics_neg = [taylor.calculate_metrics(neg_mod, OBS)]
    fig_2q = taylor.make_figure(metrics=metrics_neg)
    assert fig_2q.x_range.start < -1.0
    taylor.add_markersticks(fig_2q, metrics_neg, labels=['Neg'])

    with pytest.raises(ValueError, match='outside a 1-quadrant'):
        fig_1q = taylor.make_figure(quadrants=1)
        taylor.add_markersticks(fig_1q, metrics_neg)
    with pytest.raises(ValueError, match='patternonly=True'):
        taylor.make_figure(metrics=metrics_bias, patternonly=True)


def test_make_colormap_palette_resolution():
    pytest.importorskip('bokeh')
    from multimetricdiagram import bokeh as mmd_bokeh

    # Bokeh built-in palette
    cm_bokeh = mmd_bokeh.make_colormap(0, 10, palette='Turbo256')
    assert cm_bokeh.palette == 'Turbo256'

    # Explicit hex sequence
    hexes = ['#000000', '#888888', '#ffffff']
    cm_seq = mmd_bokeh.make_colormap(0, 10, palette=hexes)
    assert cm_seq.palette == hexes

    # Matplotlib colormap name fallback
    cm_mpl = mmd_bokeh.make_colormap(0, 10, palette='coolwarm')
    assert isinstance(cm_mpl.palette, list) and len(cm_mpl.palette) == 256

    # Colorcet palette name (and reversed '_r') when colorcet is installed
    try:
        import colorcet  # noqa: F401
    except ImportError:
        with pytest.raises(ValueError, match='install colorcet'):
            mmd_bokeh.make_colormap(0, 10, palette='rainbow4')
    else:
        cm_cc = mmd_bokeh.make_colormap(0, 10, palette='rainbow4')
        cm_cc_r = mmd_bokeh.make_colormap(0, 10, palette='rainbow4_r')
        assert len(cm_cc.palette) == 256
        assert cm_cc_r.palette == list(reversed(cm_cc.palette))

    with pytest.raises(ValueError, match='Unknown palette'):
        mmd_bokeh.make_colormap(0, 10, palette='definitely_not_a_palette_xyz')

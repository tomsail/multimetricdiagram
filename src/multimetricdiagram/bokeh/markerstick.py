"""Markersticks, shared colormaps, hover tooltips and HTML export for Bokeh."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, NamedTuple

import numpy as np
from bokeh import palettes as bokeh_palettes  # pylint: disable=import-error
from bokeh.core.properties import value  # pylint: disable=import-error
from bokeh.embed import file_html  # pylint: disable=import-error
from bokeh.models import (  # pylint: disable=import-error
    ColorBar,
    ColumnDataSource,
    HoverTool,
    Legend,
    LegendItem,
    LinearColorMapper,
)
from bokeh.resources import CDN, INLINE  # pylint: disable=import-error

from .._defaults import ALPHA, MARKER_SIZE, STICK_LINEWIDTH
from .._geometry import markerstick_geometry
from .figure import get_polar_figure

_MPL_MARKER_MAP: dict[str, str] = {
    'o': 'circle',
    's': 'square',
    '^': 'triangle',
    'v': 'inverted_triangle',
    'd': 'diamond',
    'D': 'diamond',
    '*': 'star',
    '+': 'plus',
    'x': 'x',
    'h': 'hex',
    'H': 'hex',
}

_MPL_COLOR_MAP: dict[str, str] = {
    'r': 'red',
    'b': 'blue',
    'g': 'green',
    'k': 'black',
    'c': 'cyan',
    'm': 'magenta',
    'y': 'yellow',
    'w': 'white',
}

_MPL_DASH_MAP: dict[str, str] = {
    '-': 'solid',
    '--': 'dashed',
    ':': 'dotted',
    '-.': 'dotdash',
}

_METRIC_CDS_KEYS = (
    'DIAS',
    'RMSDonSDQ',
    'URMSDonSDQ',
    'MBonSDQ',
    'CC',
    'VS',
    'VD',
    'MSDonOSD',
    'RMSD',
    'URMSD',
    'MB',
    'MSD',
    'OSD',
    'SDQ',
    'n',
)

_DEFAULT_HOVER_METRICS = (
    ('DIAS', '@DIAS{0.000}'),
    ('RMSD/SDQ', '@RMSDonSDQ{0.000}'),
    ('URMSD/SDQ', '@URMSDonSDQ{0.000}'),
    ('MB/SDQ', '@MBonSDQ{+0.000}'),
    ('CC', '@CC{0.000}'),
    ('VS', '@VS{0.000}'),
    ('MSD/OSD', '@MSDonOSD{0.000}'),
    ('n', '@n'),
)

_NEUTRAL_LEGEND_COLOR = '#333333'


@dataclass
class BokehColorMap:
    """Shared color mapper and label for coloring markersticks across one or more groups."""

    mapper: Any
    label: str | None = None
    palette: str | Sequence[str] = 'Viridis256'


class BokehMarkerSticks(NamedTuple):
    """Bokeh objects created by add_markersticks() / add_markerstick()."""

    source: Any
    markers: Any
    sticks: Any
    colormap: BokehColorMap | None


def _resolve_palette(palette: str | Sequence[str]) -> str | list[str]:
    """Resolve a Bokeh, colorcet (including '_r' reversed), or matplotlib palette name."""
    if not isinstance(palette, str):
        return list(palette)
    if palette in bokeh_palettes.__palettes__:
        return palette

    reversed_flag = palette.endswith('_r')
    base_name = palette[:-2] if reversed_flag else palette

    try:
        import colorcet as cc  # pylint: disable=import-error,import-outside-toplevel
    except ImportError:
        cc = None
    if cc is not None:
        if palette in cc.palette:
            return list(cc.palette[palette])
        if reversed_flag and base_name in cc.palette:
            return list(reversed(cc.palette[base_name]))

    try:
        from matplotlib import colormaps  # pylint: disable=import-outside-toplevel
        from matplotlib.colors import to_hex  # pylint: disable=import-outside-toplevel
    except ImportError:
        colormaps = None
    if colormaps is not None and palette in colormaps:
        cmap = colormaps[palette]
        return [to_hex(cmap(v)) for v in np.linspace(0.0, 1.0, 256)]

    hint = ' (install colorcet for colorcet names)' if cc is None else ''
    raise ValueError(
        f'Unknown palette {palette!r}: expected a Bokeh palette name, colorcet name{hint}, '
        'matplotlib colormap name, or sequence of hex colors'
    )


def make_colormap(
    vmin: float,
    vmax: float,
    *,
    palette: str | Sequence[str] = 'Viridis256',
    label: str | None = None,
) -> BokehColorMap:
    """Create a shared LinearColorMapper wrapper for coloring markersticks by a variable."""
    low = float(vmin)
    high = float(vmax)
    if not (np.isfinite(low) and np.isfinite(high)):
        raise ValueError(f'vmin and vmax must be finite, got ({vmin!r}, {vmax!r})')
    if low > high:
        raise ValueError(f'vmin must be <= vmax, got ({vmin!r}, {vmax!r})')
    if low == high:
        pad = 1.0 if low == 0.0 else abs(low) * 0.05
        low -= pad
        high += pad
    resolved_palette = _resolve_palette(palette)
    mapper = LinearColorMapper(palette=resolved_palette, low=low, high=high)
    return BokehColorMap(mapper=mapper, label=label, palette=resolved_palette)


def _render_markersticks(
    polar: Any,
    metrics_list: list[Mapping[str, Any]],
    geoms: list[Any],
    *,
    resolved_labels: list[str],
    cds_keys: tuple[str, ...],
    metric_tooltips: Sequence[tuple[str, str]],
    group: str | None,
    style: Mapping[str, Any] | None,
    color_by: str | Sequence[float] | None,
    color_label: str | None,
    palette: str | Sequence[str],
    vmin: float | None,
    vmax: float | None,
    colormap: BokehColorMap | None,
    hover_data: Mapping[str, Sequence[Any]] | None,
    hide_sticks: bool = False,
) -> BokehMarkerSticks:
    """Shared Bokeh CDS, segment, scatter, colormap, legend and HoverTool renderer."""
    n_items = len(metrics_list)
    cds_data: dict[str, list[Any]] = {
        'x0': [g.x0 for g in geoms],
        'y0': [g.y0 for g in geoms],
        'x1': [g.x1 for g in geoms],
        'y1': [g.y1 for g in geoms],
        'angle': [float(np.deg2rad(g.rotation_deg)) for g in geoms],
        'label': resolved_labels,
        'group': [group or '' for _ in range(n_items)],
    }
    for key in cds_keys:
        if key == 'n':
            cds_data[key] = [int(m['n']) for m in metrics_list]
        else:
            cds_data[key] = [float(m.get(key, np.nan)) for m in metrics_list]

    extra_tooltips: list[tuple[str, str]] = []
    if hover_data is not None:
        for col_name, values in hover_data.items():
            val_list = list(values)
            if len(val_list) != n_items:
                raise ValueError(
                    f'hover_data[{col_name!r}] length ({len(val_list)}) '
                    f'must match metrics length ({n_items})'
                )
            safe_col = f'_extra_{len(extra_tooltips)}'
            cds_data[safe_col] = val_list
            extra_tooltips.append((str(col_name), f'@{{{safe_col}}}'))

    resolved_style = _resolve_bokeh_style(style)
    active_cmap: BokehColorMap | None = None
    color_spec: Any = resolved_style['color']

    if color_by is not None:
        color_vals, inferred_label = _extract_color_values(color_by, metrics_list)
        cds_data['_color_value'] = color_vals
        title = color_label if color_label is not None else inferred_label
        if colormap is not None:
            active_cmap = colormap
        else:
            arr = np.asarray(color_vals, dtype=float)
            finite = arr[np.isfinite(arr)]
            if len(finite) == 0:
                raise ValueError('color_by contains no finite values')
            lo = float(np.min(finite)) if vmin is None else float(vmin)
            hi = float(np.max(finite)) if vmax is None else float(vmax)
            active_cmap = make_colormap(lo, hi, palette=palette, label=title)
        _attach_colorbar(polar, active_cmap)
        color_spec = {'field': '_color_value', 'transform': active_cmap.mapper}
        if not (isinstance(color_by, str) and color_by in cds_keys):
            tip_label = active_cmap.label or 'Value'
            extra_tooltips.insert(0, (tip_label, '@_color_value{0.000}'))

    source = ColumnDataSource(cds_data)
    fill_color: Any = color_spec if resolved_style['filled'] else resolved_style['fill_color']

    sticks = polar.segment(
        'x0',
        'y0',
        'x1',
        'y1',
        source=source,
        line_color=color_spec,
        line_width=0.0 if hide_sticks else resolved_style['line_width'],
        line_dash=resolved_style['line_dash'],
        line_alpha=0.0 if hide_sticks else resolved_style['alpha'],
    )
    markers = polar.scatter(
        'x0',
        'y0',
        source=source,
        marker=resolved_style['marker'],
        size=resolved_style['size'],
        angle='angle',
        fill_color=fill_color,
        fill_alpha=resolved_style['alpha'],
        line_color=color_spec,
        line_width=resolved_style['marker_line_width'],
        line_alpha=resolved_style['alpha'],
    )

    if group is not None:
        _add_legend_entry(
            polar,
            group=group,
            markers=markers,
            sticks=sticks,
            style=resolved_style,
            colormapped=active_cmap is not None,
            hide_sticks=hide_sticks,
        )

    tooltips: list[tuple[str, str]] = []
    if any(lbl != '' for lbl in resolved_labels):
        tooltips.append(('Label', '@label'))
    if group is not None:
        tooltips.append(('Group', '@group'))
    tooltips.extend(metric_tooltips)
    tooltips.extend(extra_tooltips)
    polar.add_tools(HoverTool(renderers=[markers], tooltips=tooltips))

    return BokehMarkerSticks(source=source, markers=markers, sticks=sticks, colormap=active_cmap)


def add_markersticks(
    fig: Any,
    metrics: Sequence[Mapping[str, Any]] | Mapping[str, Mapping[str, Any]],
    *,
    labels: Sequence[Any] | None = None,
    group: str | None = None,
    style: Mapping[str, Any] | None = None,
    color_by: str | Sequence[float] | None = None,
    color_label: str | None = None,
    palette: str | Sequence[str] = 'Viridis256',
    vmin: float | None = None,
    vmax: float | None = None,
    colormap: BokehColorMap | None = None,
    hover_data: Mapping[str, Sequence[Any]] | None = None,
) -> BokehMarkerSticks:
    """Add a group of markersticks as one ColumnDataSource with hover tooltips and legend."""
    polar = get_polar_figure(fig)
    metrics_list, resolved_labels = _normalize_metrics_input(metrics, labels)
    geoms = [markerstick_geometry(m) for m in metrics_list]
    return _render_markersticks(
        polar,
        metrics_list,
        geoms,
        resolved_labels=resolved_labels,
        cds_keys=_METRIC_CDS_KEYS,
        metric_tooltips=_DEFAULT_HOVER_METRICS,
        group=group,
        style=style,
        color_by=color_by,
        color_label=color_label,
        palette=palette,
        vmin=vmin,
        vmax=vmax,
        colormap=colormap,
        hover_data=hover_data,
    )


def add_markerstick(
    fig: Any,
    metrics: Mapping[str, Any],
    *,
    label: Any | None = None,
    group: str | None = None,
    style: Mapping[str, Any] | None = None,
    hover_data: Mapping[str, Any] | None = None,
) -> BokehMarkerSticks:
    """Add a single markerstick to a Bokeh multimetric diagram."""
    if not isinstance(metrics, Mapping):
        raise TypeError(f'metrics must be a dict, got {type(metrics).__name__}')
    labels = [label] if label is not None else None
    wrapped_hover = {k: [v] for k, v in hover_data.items()} if hover_data is not None else None
    return add_markersticks(
        fig,
        [metrics],
        labels=labels,
        group=group,
        style=style,
        hover_data=wrapped_hover,
    )


def save(
    fig: Any,
    filename: str | Path,
    *,
    title: str = 'Multimetric Diagram',
    resources: str = 'inline',
) -> Path:
    """Save a Bokeh multimetric diagram as a standalone HTML file."""
    if resources == 'inline':
        res = INLINE
    elif resources == 'cdn':
        res = CDN
    else:
        raise ValueError(f"resources must be 'inline' or 'cdn', got {resources!r}")
    out_path = Path(filename)
    html = file_html(fig, res, title=title)
    out_path.write_text(html, encoding='utf-8')
    return out_path


def _normalize_metrics_input(
    metrics: Sequence[Mapping[str, Any]] | Mapping[str, Mapping[str, Any]],
    labels: Sequence[Any] | None,
) -> tuple[list[Mapping[str, Any]], list[str]]:
    """Normalize a sequence of metrics dicts or a {label: metrics} mapping."""
    if isinstance(metrics, Mapping):
        if 'RMSDonSDQ' in metrics:
            raise TypeError(
                'add_markersticks() expects a sequence of metrics dicts or a {label: metrics} '
                'mapping; use add_markerstick() for a single metrics dict'
            )
        metrics_list = list(metrics.values())
        if labels is None:
            resolved_labels = [str(k) for k in metrics]
        else:
            resolved_labels = _coerce_labels(labels, len(metrics_list))
    else:
        metrics_list = list(metrics)
        resolved_labels = (
            ['' for _ in range(len(metrics_list))]
            if labels is None
            else _coerce_labels(labels, len(metrics_list))
        )

    if len(metrics_list) == 0:
        raise ValueError('metrics must contain at least one metrics dict')
    return metrics_list, resolved_labels


def _coerce_labels(labels: Sequence[Any], expected_len: int) -> list[str]:
    label_list = list(labels)
    if len(label_list) != expected_len:
        raise ValueError(
            f'labels length ({len(label_list)}) must match metrics length ({expected_len})'
        )
    return ['' if lbl is None else str(lbl) for lbl in label_list]


def _extract_color_values(
    color_by: str | Sequence[float], metrics_list: Sequence[Mapping[str, Any]]
) -> tuple[list[float], str | None]:
    if isinstance(color_by, str):
        missing_idx = [i for i, m in enumerate(metrics_list) if color_by not in m]
        if missing_idx:
            raise KeyError(f'color_by key {color_by!r} not found in metrics[{missing_idx[0]}]')
        return [float(m[color_by]) for m in metrics_list], color_by
    vals = [float(v) for v in color_by]
    if len(vals) != len(metrics_list):
        raise ValueError(
            f'color_by length ({len(vals)}) must match metrics length ({len(metrics_list)})'
        )
    return vals, None


def _resolve_bokeh_style(style: Mapping[str, Any] | None) -> dict[str, Any]:
    raw = dict(style) if style is not None else {}
    marker_raw = str(raw.get('marker', 'circle'))
    marker = _MPL_MARKER_MAP.get(marker_raw, marker_raw)

    color_raw = raw.get('color', 'red')
    color = _MPL_COLOR_MAP.get(color_raw, color_raw) if isinstance(color_raw, str) else color_raw

    dash_raw = raw.get('line_dash', raw.get('linestyle', 'solid'))
    if isinstance(dash_raw, str):
        line_dash: Any = _MPL_DASH_MAP.get(dash_raw, dash_raw)
    else:
        line_dash = value(list(dash_raw))

    fill_raw = raw.get('fill_color', raw.get('facecolor', None))
    if isinstance(fill_raw, str):
        fill_color = None if fill_raw == 'none' else _MPL_COLOR_MAP.get(fill_raw, fill_raw)
    else:
        fill_color = fill_raw

    return {
        'marker': marker,
        'color': color,
        'size': float(raw.get('size', raw.get('markersize', MARKER_SIZE - 2))),
        'alpha': float(raw.get('alpha', ALPHA)),
        'line_width': float(raw.get('line_width', raw.get('linewidth', STICK_LINEWIDTH))),
        'marker_line_width': float(raw.get('marker_line_width', raw.get('linewidths', 1.5))),
        'line_dash': line_dash,
        'fill_color': fill_color,
        'filled': bool(raw.get('filled', False)),
    }


def _attach_colorbar(polar: Any, cmap: BokehColorMap) -> None:
    """Attach one right-hand ColorBar per unique mapper (idempotent across shared groups)."""
    for item in polar.right:
        if isinstance(item, ColorBar) and item.color_mapper is cmap.mapper:
            return
    cb = ColorBar(color_mapper=cmap.mapper, title=cmap.label or '', width=14)
    polar.add_layout(cb, 'right')


def _add_legend_entry(
    polar: Any,
    *,
    group: str,
    markers: Any,
    sticks: Any,
    style: Mapping[str, Any],
    colormapped: bool,
    hide_sticks: bool = False,
) -> None:
    """Add an interactive click-to-hide legend entry above the polar plot."""
    legend = next((item for item in polar.above if isinstance(item, Legend)), None)
    if legend is None:
        legend = Legend(
            items=[],
            orientation='horizontal',
            click_policy='hide',
            border_line_color=None,
            background_fill_alpha=0.0,
        )
        polar.add_layout(legend, 'above')

    if colormapped:
        # neutral dark proxy keeps shape=group separate from colorbar=value while toggling both;
        # a single NaN point makes Bokeh render the legend icon without drawing anything on canvas
        proxy = polar.scatter(
            [np.nan],
            [np.nan],
            marker=style['marker'],
            size=style['size'],
            fill_color=_NEUTRAL_LEGEND_COLOR if style['filled'] else None,
            line_color=_NEUTRAL_LEGEND_COLOR,
            line_width=style['marker_line_width'],
        )
        proxy.js_link('visible', markers, 'visible')
        proxy.js_link('visible', sticks, 'visible')
        if hide_sticks:
            legend.items.append(LegendItem(label=group, renderers=[proxy]))
        else:
            proxy_stick = polar.segment(
                [np.nan],
                [np.nan],
                [np.nan],
                [np.nan],
                line_color=_NEUTRAL_LEGEND_COLOR,
                line_width=style['line_width'],
                line_dash=style['line_dash'],
            )
            proxy.js_link('visible', proxy_stick, 'visible')
            legend.items.append(LegendItem(label=group, renderers=[proxy, proxy_stick]))
    else:
        renderers = [markers] if hide_sticks else [markers, sticks]
        legend.items.append(LegendItem(label=group, renderers=renderers))

"""Interactive Bokeh Taylor diagram backend (multimetricdiagram.bokeh.taylor)."""

from collections.abc import Mapping, Sequence
from numbers import Real
from typing import Any
from weakref import WeakKeyDictionary

import numpy as np
from bokeh.models import (  # pylint: disable=import-error
    ColumnDataSource,
    HoverTool,
    Label,
    Range1d,
)
from bokeh.plotting import figure  # pylint: disable=import-error

from .._geometry import (
    auto_taylor_r_max,
    nice_radius_ticks,
    taylor_markerstick_geometry,
)
from ..alt.taylor.metrics import calculate_metrics
from .figure import _compute_1to1_frame, _default_tools
from .markerstick import (
    BokehColorMap,
    BokehMarkerSticks,
    _normalize_metrics_input,
    _render_markersticks,
    make_colormap,
    save,
)

__all__ = [  # noqa: RUF022 (kept in workflow order)
    'calculate_metrics',
    'make_figure',
    'add_markersticks',
    'add_markerstick',
    'make_colormap',
    'save',
    'BokehColorMap',
    'BokehMarkerSticks',
]

_CC_TICKS = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 0.99)
_TAYLOR_OPTIONS: WeakKeyDictionary[Any, dict[str, Any]] = WeakKeyDictionary()

_TAYLOR_CDS_KEYS = (
    'MSDonOSD',
    'RMSDonOSD',
    'URMSDonOSD',
    'MBonOSD',
    'CC',
    'MSD',
    'OSD',
    'RMSD',
    'URMSD',
    'MB',
    'n',
)


def make_figure(
    *,
    metrics: Sequence[Mapping[str, Any]] | None = None,
    quadrants: int | None = None,
    normalized: bool = True,
    units: str | None = None,
    osd: float | None = None,
    r_max: float | None = None,
    patternonly: bool = False,
    width: int = 640,
    height: int | None = None,
    title: str | None = None,
    fontsize: int = 11,
    hover_grid: bool = True,
    tools: str | list[Any] | None = None,
    active_scroll: str | None = 'auto',
) -> Any:
    """Create an interactive 1:1 Bokeh Taylor diagram figure (1 or 2 quadrants)."""
    if width <= 0 or (height is not None and height <= 0):
        raise ValueError(f'width and height must be > 0, got ({width}, {height})')
    if fontsize <= 0:
        raise ValueError(f'fontsize must be > 0, got {fontsize}')
    if not isinstance(patternonly, (bool, np.bool_)):
        raise TypeError(f'patternonly must be a bool, got {patternonly!r}')
    if not isinstance(normalized, (bool, np.bool_)):
        raise TypeError(f'normalized must be a bool, got {normalized!r}')

    resolved_quads = _resolve_quadrants(quadrants, metrics)
    if patternonly and metrics:
        biased = [i for i, m in enumerate(metrics) if m.get('MBonOSD', m.get('MB', 0)) != 0]
        if biased:
            raise ValueError(
                f'patternonly=True needs zero-bias metrics, but metrics[{biased[0]}] has MB != 0; '
                'compute them with calculate_metrics(..., patternonly=True)'
            )

    star_r, resolved_r_max = _resolve_scale(normalized, units, osd, r_max, metrics)

    if resolved_quads == 1:
        x_bounds = (-0.22 * resolved_r_max, 1.18 * resolved_r_max)
        y_bounds = (-0.20 * resolved_r_max, 1.18 * resolved_r_max)
    else:
        x_bounds = (-1.18 * resolved_r_max, 1.18 * resolved_r_max)
        y_bounds = (-0.24 * resolved_r_max, 1.22 * resolved_r_max)

    frame_width, frame_height, (x_min, x_max), (y_min, y_max) = _compute_1to1_frame(
        x_bounds, y_bounds, width, height
    )
    tool_list, resolved_scroll = _default_tools(tools, active_scroll)

    p = figure(
        frame_width=frame_width,
        frame_height=frame_height,
        x_range=Range1d(x_min, x_max),
        y_range=Range1d(y_min, y_max),
        tools=tool_list,
        active_scroll=resolved_scroll,
        toolbar_location='right',
        name='mmd_taylor',
        title=title,
        min_border_left=15,
        min_border_right=15,
    )
    p.axis.visible = False
    p.grid.visible = False
    p.outline_line_color = None
    p.background_fill_color = 'white'
    p.border_fill_color = 'white'
    if title is not None:
        p.title.align = 'center'

    msd_ticks = nice_radius_ticks(resolved_r_max)
    step = float(msd_ticks[1] - msd_ticks[0]) if len(msd_ticks) > 1 else resolved_r_max / 4.0
    farthest = (
        float(np.hypot(star_r, resolved_r_max)) if resolved_quads == 1 else star_r + resolved_r_max
    )
    rmsd_radii = step * np.arange(1, int(farthest / step * (1.0 + 1e-9)) + 1)

    grid_renderers = _draw_taylor_grid(
        p,
        quadrants=resolved_quads,
        star_r=star_r,
        r_max=resolved_r_max,
        msd_ticks=msd_ticks,
        rmsd_radii=rmsd_radii,
        normalized=bool(normalized),
        patternonly=bool(patternonly),
    )
    if hover_grid:
        for renderer, tip_name in grid_renderers:
            p.add_tools(
                HoverTool(
                    renderers=[renderer],
                    tooltips=[(tip_name, '@label')],
                    line_policy='nearest',
                )
            )

    _draw_taylor_labels(
        p,
        quadrants=resolved_quads,
        normalized=bool(normalized),
        units=units,
        star_r=star_r,
        r_max=resolved_r_max,
        msd_ticks=msd_ticks,
        rmsd_radii=rmsd_radii,
        fontsize=fontsize,
        patternonly=bool(patternonly),
    )

    # observation reference star at (star_r, 0)
    p.scatter([star_r], [0.0], marker='star', size=14, fill_color='black', line_color='black')

    _TAYLOR_OPTIONS[p] = {
        'quadrants': resolved_quads,
        'normalized': bool(normalized),
        'osd': None if normalized else star_r,
        'star_r': star_r,
        'r_max': resolved_r_max,
        'patternonly': bool(patternonly),
        'units': units,
    }
    return p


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
    """Add a group of markersticks (or pattern-only markers) to a Bokeh Taylor diagram."""
    options = _TAYLOR_OPTIONS.get(fig)
    if options is None:
        raise TypeError(
            'fig must be a Bokeh figure returned by multimetricdiagram.bokeh.taylor.make_figure()'
        )

    metrics_list, resolved_labels = _normalize_metrics_input(metrics, labels)
    geoms = [
        taylor_markerstick_geometry(
            m,
            quadrants=options['quadrants'],
            normalized=options['normalized'],
            star_r=options['star_r'],
            patternonly=options['patternonly'],
        )
        for m in metrics_list
    ]
    if options['normalized']:
        metric_tooltips = [
            ('RMSD/OSD', '@RMSDonOSD{0.000}'),
            ('URMSD/OSD', '@URMSDonOSD{0.000}'),
            ('MB/OSD', '@MBonOSD{+0.000}'),
            ('MSD/OSD', '@MSDonOSD{0.000}'),
            ('CC', '@CC{0.000}'),
            ('n', '@n'),
        ]
    else:
        metric_tooltips = [
            ('RMSD', '@RMSD{0.000}'),
            ('URMSD', '@URMSD{0.000}'),
            ('MB', '@MB{+0.000}'),
            ('MSD', '@MSD{0.000}'),
            ('CC', '@CC{0.000}'),
            ('n', '@n'),
        ]
    return _render_markersticks(
        fig,
        metrics_list,
        geoms,
        resolved_labels=resolved_labels,
        cds_keys=_TAYLOR_CDS_KEYS,
        metric_tooltips=metric_tooltips,
        group=group,
        style=style,
        color_by=color_by,
        color_label=color_label,
        palette=palette,
        vmin=vmin,
        vmax=vmax,
        colormap=colormap,
        hover_data=hover_data,
        hide_sticks=options['patternonly'],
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
    """Add a single markerstick to a Bokeh Taylor diagram."""
    if not isinstance(metrics, Mapping):
        raise TypeError(f'metrics must be a dict, got {type(metrics).__name__}')
    return add_markersticks(
        fig,
        [metrics],
        labels=[label] if label is not None else None,
        group=group,
        style=style,
        hover_data={k: [v] for k, v in hover_data.items()} if hover_data is not None else None,
    )


def _resolve_quadrants(quadrants: int | None, metrics: Sequence[Mapping[str, Any]] | None) -> int:
    if metrics is not None and (
        not isinstance(metrics, (list, tuple))
        or not all(isinstance(m, Mapping) and 'CC' in m for m in metrics)
    ):
        raise ValueError("metrics must be a list of calculate_metrics() dicts (with 'CC')")
    if quadrants is None:
        return 2 if metrics and any(m['CC'] < 0 for m in metrics) else 1
    if isinstance(quadrants, bool) or quadrants not in (1, 2):
        raise ValueError(f'quadrants must be None (automatic), 1 or 2, got {quadrants!r}')
    return quadrants


def _resolve_scale(
    normalized: bool,
    units: str | None,
    osd: float | None,
    r_max: float | None,
    metrics: Sequence[Mapping[str, Any]] | None,
) -> tuple[float, float]:
    if normalized:
        given = [k for k, v in (('units', units), ('osd', osd)) if v is not None]
        if given:
            raise ValueError(f"{' and '.join(given)} apply only with normalized=False")
        star_r = 1.0
    else:
        missing = [k for k, v in (('units', units), ('osd', osd)) if v is None]
        if r_max is None and not metrics:
            missing.append('r_max (or metrics=)')
        if missing:
            raise ValueError(f"normalized=False needs {', '.join(missing)}")
        if not isinstance(units, str):
            raise ValueError(f'units must be a str, got {units!r}')
        _check_positive('osd', osd)
        star_r = float(osd)  # type: ignore[arg-type]

    if r_max is None:
        if metrics:
            key = 'MSDonOSD' if normalized else 'MSD'
            if not all(key in m for m in metrics):
                raise ValueError(f'metrics dicts must contain {key!r} to choose r_max')
            resolved_r_max = auto_taylor_r_max([float(m[key]) for m in metrics], star_r)
        else:
            resolved_r_max = 1.5
    else:
        _check_positive('r_max', r_max)
        resolved_r_max = float(r_max)

    if resolved_r_max <= star_r:
        raise ValueError(f'r_max={resolved_r_max!r} must be beyond the star (radius {star_r!r})')
    return star_r, resolved_r_max


def _check_positive(name: str, val: Any) -> None:
    if isinstance(val, bool) or not isinstance(val, Real) or not np.isfinite(val) or val <= 0:
        raise ValueError(f'{name} must be a finite number > 0, got {val!r}')


def _fmt_ticks(values: list[float]) -> list[str]:
    decimals = max(len(f'{v:.10g}'.partition('.')[2]) for v in values)
    return [f'{v:.{decimals}f}' for v in values]


def _draw_taylor_grid(
    p: Any,
    *,
    quadrants: int,
    star_r: float,
    r_max: float,
    msd_ticks: np.ndarray,
    rmsd_radii: np.ndarray,
    normalized: bool,
    patternonly: bool,
) -> list[tuple[Any, str]]:
    """Draw CC radials, MSD circles, clipped RMSD circles and solid black outer frame."""
    # 1. Dotted CC radials
    cc_vals = list(_CC_TICKS) + ([-c for c in _CC_TICKS] if quadrants == 2 else [])
    cc_xs = [[0.0, float(r_max * c)] for c in cc_vals]
    cc_ys = [[0.0, float(r_max * np.sin(np.arccos(c)))] for c in cc_vals]
    cc_cds = ColumnDataSource({'xs': cc_xs, 'ys': cc_ys, 'label': [f'{c:g}' for c in cc_vals]})
    r_cc = p.multi_line(
        'xs', 'ys', source=cc_cds, line_color='#808080', line_dash='dotted', line_width=0.9
    )

    # 2. Dashed MSD/OSD circles about the origin
    theta = np.linspace(0.0, quadrants * np.pi / 2.0, 240)
    cos_t, sin_t = np.cos(theta), np.sin(theta)
    inner_msd = [float(rho) for rho in msd_ticks if 0.0 < rho < r_max * (1.0 - 1e-9)]
    msd_xs = [rho * cos_t for rho in inner_msd]
    msd_ys = [rho * sin_t for rho in inner_msd]
    msd_labels = _fmt_ticks(inner_msd) if inner_msd else []
    msd_cds = ColumnDataSource({'xs': msd_xs, 'ys': msd_ys, 'label': msd_labels})
    r_msd = p.multi_line(
        'xs', 'ys', source=msd_cds, line_color='#808080', line_dash='dashed', line_width=0.8
    )

    # 3. Solid RMSD/URMSD circles centered on the star, analytically clipped to the sector
    rmsd_xs: list[np.ndarray] = []
    rmsd_ys: list[np.ndarray] = []
    kept_radii: list[float] = []
    for d in rmsd_radii:
        d_val = float(d)
        c_min = (r_max**2 - star_r**2 - d_val**2) / (2.0 * star_r * d_val)
        if c_min <= -1.0:
            continue
        t_min = 0.0 if c_min >= 1.0 else float(np.arccos(c_min))
        if quadrants == 1 and d_val > star_r:
            t_max = float(np.arccos(-star_r / d_val))
        else:
            t_max = float(np.pi)
        if t_max <= t_min + 1e-9:
            continue
        t = np.linspace(t_min, t_max, 240)
        rmsd_xs.append(star_r + d_val * np.cos(t))
        rmsd_ys.append(d_val * np.sin(t))
        kept_radii.append(d_val)
    rmsd_cds = ColumnDataSource(
        {
            'xs': rmsd_xs,
            'ys': rmsd_ys,
            'label': _fmt_ticks(kept_radii) if kept_radii else [],
        }
    )
    r_rmsd = p.multi_line('xs', 'ys', source=rmsd_cds, line_color='#808080', line_width=0.8)

    # 4. Outer solid black sector frame (arc + axes)
    p.line(r_max * cos_t, r_max * sin_t, line_color='black', line_width=1.6)
    x_left = 0.0 if quadrants == 1 else -r_max
    p.line([x_left, r_max], [0.0, 0.0], line_color='black', line_width=1.0)
    if quadrants == 1:
        p.line([0.0, 0.0], [0.0, r_max], line_color='black', line_width=1.0)
    else:
        p.line([0.0, 0.0], [0.0, r_max], line_color='#808080', line_dash='dotted', line_width=0.9)

    msd_tip = 'MSD/OSD' if normalized else 'MSD'
    if patternonly:
        rmsd_tip = 'URMSD/OSD' if normalized else 'URMSD'
    else:
        rmsd_tip = 'RMSD/OSD' if normalized else 'RMSD'
    return [(r_cc, 'CC'), (r_msd, msd_tip), (r_rmsd, rmsd_tip)]


def _draw_taylor_labels(
    p: Any,
    *,
    quadrants: int,
    normalized: bool,
    units: str | None,
    star_r: float,
    r_max: float,
    msd_ticks: np.ndarray,
    rmsd_radii: np.ndarray,
    fontsize: int,
    patternonly: bool,
) -> None:
    """Draw axis tick labels, CC arc labels and axis titles."""
    font_str = f'{fontsize}px'
    tol = 1e-9 * r_max
    crossings = sorted(
        [(star_r - float(d), float(d)) for d in rmsd_radii if star_r - float(d) > tol]
        + [(star_r + float(d), float(d)) for d in rmsd_radii if star_r + float(d) <= r_max + tol]
    )
    all_vals = [float(v) for v in msd_ticks] + [d for _x, d in crossings]
    all_labels = _fmt_ticks(all_vals)
    msd_labels = all_labels[: len(msd_ticks)]
    rmsd_labels = all_labels[len(msd_ticks) :]

    # horizontal RMSD ticks (right of origin)
    for (x_pos, _d), lbl in zip(crossings, rmsd_labels):
        p.add_layout(
            Label(
                x=x_pos,
                y=0.0,
                text=lbl,
                text_font_size=font_str,
                text_color='black',
                text_align='center',
                text_baseline='top',
                y_offset=-6,
            )
        )

    # MSD ticks (vertical axis for 1 quadrant, negative x-axis for 2 quadrants)
    if quadrants == 1:
        for rho, lbl in zip(msd_ticks, msd_labels):
            p.add_layout(
                Label(
                    x=0.0,
                    y=float(rho),
                    text=lbl,
                    text_font_size=font_str,
                    text_color='black',
                    text_align='right',
                    text_baseline='middle',
                    x_offset=-6,
                )
            )
    else:
        for rho, lbl in zip(msd_ticks, msd_labels):
            p.add_layout(
                Label(
                    x=-float(rho),
                    y=0.0,
                    text=lbl,
                    text_font_size=font_str,
                    text_color='black',
                    text_align='center',
                    text_baseline='top',
                    y_offset=-6,
                )
            )

    # axis titles
    if patternonly:
        solid, dashed = ('URMSD/OSD', 'MSD/OSD') if normalized else ('URMSD', 'MSD')
    elif normalized:
        solid, dashed = 'RMSD/OSD (stick tip), URMSD/OSD (marker)', 'MSD/OSD (marker)'
    else:
        solid, dashed = 'RMSD (stick tip), URMSD (marker)', 'MSD (marker)'
    suffix = '' if normalized else f' [{units}]'
    rmsd_title = f'Solid contours: {solid}{suffix}'
    msd_title = f'Dashed contours: {dashed}{suffix}'

    p.add_layout(
        Label(
            x=0.5 * r_max,
            y=-0.11 * r_max,
            text=rmsd_title,
            text_font_size=font_str,
            text_color='black',
            text_align='center',
            text_baseline='top',
        )
    )
    if quadrants == 1:
        p.add_layout(
            Label(
                x=-0.14 * r_max,
                y=0.5 * r_max,
                text=msd_title,
                angle=np.pi / 2.0,
                text_font_size=font_str,
                text_color='black',
                text_align='center',
                text_baseline='bottom',
            )
        )
    else:
        p.add_layout(
            Label(
                x=-0.55 * r_max,
                y=-0.11 * r_max,
                text=msd_title,
                text_font_size=font_str,
                text_color='black',
                text_align='center',
                text_baseline='top',
            )
        )

    # CC tick labels along the outer arc
    cc_vals: tuple[float, ...] = (0.0, *_CC_TICKS)
    if quadrants == 2:
        cc_vals += tuple(-c for c in _CC_TICKS) + (-1.0,)
    r_lbl = 1.035 * r_max
    for c in cc_vals:
        theta = float(np.arccos(c))
        deg = float(np.degrees(theta))
        if deg <= 90.0:
            angle = theta
            align = 'left'
        else:
            angle = theta - np.pi
            align = 'right'
        p.add_layout(
            Label(
                x=r_lbl * float(np.cos(theta)),
                y=r_lbl * float(np.sin(theta)),
                text=f'{c:g}',
                angle=angle,
                text_font_size=font_str,
                text_color='black',
                text_align=align,
                text_baseline='middle',
            )
        )

    # CC (marker) title outside the arc
    mid_c = 0.65 if quadrants == 1 else 0.45
    theta_t = float(np.arccos(mid_c))
    p.add_layout(
        Label(
            x=1.13 * r_max * float(np.cos(theta_t)),
            y=1.13 * r_max * float(np.sin(theta_t)),
            text='CC (marker)',
            text_font_size=font_str,
            text_color='black',
            text_align='left',
            text_baseline='middle',
        )
    )

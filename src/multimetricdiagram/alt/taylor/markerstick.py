"""Markersticks on the Taylor diagram: add_markerstick()."""

import warnings
from typing import Any

import numpy as np

from ..._geometry import taylor_markerstick_geometry, validate_taylor_metrics
from ...markerstick import MarkerStick, _draw_markerstick, _label_dicts
from .axes import _OPTIONS_ATTR


def add_markerstick(
    ax: Any,
    metrics: dict[str, float],
    *,
    markerstick_style: dict[str, Any] | None = None,
    label_info: dict[str, Any] | list[dict[str, Any]] | None = None,
) -> MarkerStick:
    """
    Add a markerstick (marker, stick, optional text labels) for one metrics dict to a Taylor
    diagram.

    The marker is at radius MSD/OSD (MSD with normalized=False) and angle arccos(CC), so its
    distance from the star is URMSD/OSD (URMSD). The stick, of length |MB/OSD| (|MB|), is
    tangent to the circle about the star through the marker: clockwise about the star if
    MB > 0 (rightward for a marker above the star), counterclockwise if MB < 0; with ddof = 0
    it ends on the circle of RMSD/OSD (RMSD). For a marker at the star (URMSD = 0) the stick
    is horizontal, rightward if MB > 0. The marker is rotated so its top points away from the
    star, and labels are rotated parallel to the stick.

    Args:
        ax: Polar axes from taylor.make_fig_axes().
        metrics: Dict returned by taylor.calculate_metrics().
        markerstick_style, label_info: As in the top-level add_markerstick() (same defaults),
            with label 'position' 'outside' (default) away from the star, 'inside' toward it
            and 'beside' opposite the stick; nonzero offsets are gaps from the marker's edge
            (presets 0.1 x fontsize).

    Returns:
        MarkerStick(marker, stick, labels): the PathCollection from ax.scatter(), the Line2D
        from ax.plot(), and a list of PathPatch labels (one per label dict). It unpacks like the
        earlier 3-tuple: marker, stick, labels = taylor.add_markerstick(...).

    Raises:
        ValueError: ax is not from taylor.make_fig_axes(); metrics lacks a required key, its
            'ddof' is not 0 or 1, or its values violate the metric identities (named in the
            message); CC < 0 on a 1-quadrant diagram (make the figure with
            make_fig_axes(quadrants=2), or with metrics= so 2 quadrants are chosen); with
            normalized=False, metrics['OSD'] differs from the diagram's osd; the diagram is
            pattern-only (make_fig_axes(patternonly=True)) but MB is not 0 (metrics not from
            calculate_metrics(patternonly=True)); a label dict has no 'text' key; or a label's
            'position' is not 'outside', 'inside' or 'beside'.
        TypeError: label_info is not None, a dict or a list, or a list item is not a dict.

    Warns:
        UserWarning: the marker's radius is beyond the diagram's r_max (it is still drawn;
            re-run make_fig_axes() with a larger r_max). Sticks may extend past the arc.
            MB is 0 on a diagram that is not pattern-only (no stick is drawn; for metrics from
            calculate_metrics(patternonly=True) use make_fig_axes(patternonly=True)).
    """
    options = getattr(ax, _OPTIONS_ATTR, None)
    if options is None:
        raise ValueError("ax must be the polar axes returned by taylor.make_fig_axes()")
    validate_taylor_metrics(metrics)
    if options['patternonly'] and metrics['MBonOSD'] != 0:
        raise ValueError(
            "the diagram is pattern-only (make_fig_axes(patternonly=True)) but metrics has "
            "MB != 0; compute them with calculate_metrics(..., patternonly=True)"
        )
    if not options['patternonly'] and metrics['MBonOSD'] == 0:
        warnings.warn(
            "metrics has MB = 0 (as from calculate_metrics(patternonly=True)), so there is no "
            "stick; for a pattern-only diagram use make_fig_axes(patternonly=True)",
            UserWarning,
            stacklevel=2,
        )
    label_dicts = _label_dicts(label_info)
    cc = metrics['CC']
    if options['quadrants'] == 1 and cc < 0:
        raise ValueError(
            f"CC={cc!r} < 0 is outside a 1-quadrant Taylor diagram; use make_fig_axes(quadrants=2)"
            " or pass the metrics to make_fig_axes(metrics=...) to choose quadrants from them"
        )
    if options['normalized']:
        r = metrics['MSDonOSD']
    else:
        if not np.isclose(metrics['OSD'], options['osd']):
            raise ValueError(
                f"metrics['OSD']={metrics['OSD']!r} differs from the diagram's "
                f"osd={options['osd']!r}"
            )
        r = metrics['MSD']
    if r > options['r_max'] * (1 + 1e-9):
        warnings.warn(
            f"marker at radius {r:.3g} is beyond r_max={options['r_max']:g}; re-run "
            "make_fig_axes() and pass a larger r_max value",
            UserWarning,
            stacklevel=2,
        )

    geom = taylor_markerstick_geometry(
        metrics,
        quadrants=options['quadrants'],
        normalized=options['normalized'],
        star_r=options['star_r'],
        patternonly=options['patternonly'],
        validate=False,
    )
    return _draw_markerstick(
        ax,
        (geom.theta, geom.r),
        (geom.theta_end, geom.r_end),
        geom.rotation_deg,
        geom.mb_negative,
        markerstick_style,
        label_dicts,
    )

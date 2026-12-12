"""Backend-agnostic geometry and validation for the multimetric diagram."""

from collections.abc import Mapping
from typing import Any, NamedTuple

import numpy as np

R_MAX = float(np.sqrt(2.0))
THETA_MIN_DEG = -45.0
THETA_MAX_DEG = 225.0

# |1 - r²| (= VS*CC) below this counts as r = 1: the marker is on the CC = 0 ring
RING_TOL = 1e-12

REQUIRED_METRICS = frozenset(
    {
        'RMSDonSDQ',
        'URMSDonSDQ',
        'MBonSDQ',
        'CC',
        'VS',
        'MSD',
        'OSD',
        'n',
        'ddof',
    }
)

DEFAULT_VD_STEPS = np.linspace(0.0, 1.0, 11) ** 2
DEFAULT_VD_GRAY_MIN = 0.5
DEFAULT_VD_GRAY_MAX = 0.95
DEFAULT_CC_POS = np.arange(0.1, 1.0, 0.1)
DEFAULT_CC_NEG = np.arange(-0.9, 0.0, 0.1)


class MarkerStickGeometry(NamedTuple):
    """Polar and Cartesian markerstick coordinates derived from a metrics dict."""

    theta: float
    r: float
    theta_end: float
    r_end: float
    x0: float
    y0: float
    x1: float
    y1: float
    rotation_deg: float
    mb_negative: bool


def validate_metrics(metrics: Mapping[str, Any]) -> None:
    """Validate that a metrics dict has required keys, valid ddof and consistent identities."""
    missing = REQUIRED_METRICS - set(metrics.keys())
    if missing:
        raise ValueError(f'Missing metrics: {set(missing)}')
    if metrics['ddof'] not in (0, 1):
        raise ValueError(f"metrics['ddof'] must be 0 or 1, got {metrics['ddof']!r}")
    f = metrics['n'] / (metrics['n'] - metrics['ddof'])
    consistency_pairs = (
        (metrics['RMSDonSDQ'] ** 2, metrics['URMSDonSDQ'] ** 2 / f + metrics['MBonSDQ'] ** 2),
        (metrics['URMSDonSDQ'] ** 2, 1 - metrics['VS'] * metrics['CC']),
        (
            metrics['VS'],
            2 * metrics['MSD'] * metrics['OSD'] / (metrics['MSD'] ** 2 + metrics['OSD'] ** 2),
        ),
    )
    if any(not np.isclose(a, b) for a, b in consistency_pairs):
        raise ValueError(
            'Inconsistent metrics: must satisfy (RMSD/SDQ)² = (URMSD/SDQ)²/f + (MB/SDQ)² '
            '(f = n/(n-ddof)), (URMSD/SDQ)² = 1 - VS*CC, and VS = 2*MSD*OSD/(MSD² + OSD²)'
        )


def markerstick_geometry(
    metrics: Mapping[str, Any], *, validate: bool = True
) -> MarkerStickGeometry:
    """Compute marker and stick-tip geometry in both polar and Cartesian coordinates."""
    if validate:
        validate_metrics(metrics)

    # marker position: r = URMSD/SDQ; theta from CC, or from VS on the CC = 0 ring (r ~ 1)
    r = float(metrics['URMSDonSDQ'])
    if np.isclose(r, 0.0):
        theta_deg = 90.0
    elif abs(1 - r * r) < RING_TOL:
        theta_deg = -45.0 + 135.0 * float(metrics['VS'])
    elif r < 1:
        theta_deg = -45.0 + 135.0 * float(np.log(metrics['CC']) / np.log(1 - r * r))
    elif r < R_MAX:
        theta_deg = -45.0 + 135.0 * float(np.log(-metrics['CC']) / np.log(r * r - 1))
    else:
        theta_deg = 90.0
    if not np.isfinite(theta_deg):
        raise ValueError(
            f"marker angle is not finite: CC={metrics['CC']!r} is inconsistent with "
            f'URMSD/SDQ={r!r} (CC must be > 0 where URMSD/SDQ < 1, and < 0 where > 1)'
        )
    if metrics['MSD'] < metrics['OSD']:  # mirror into the left half
        theta_deg = 225.0 - (theta_deg + 45.0)
    theta = float(np.deg2rad(theta_deg))
    # stick: tangent to the circle at the marker, length |MB/SDQ|, clockwise if MB/SDQ > 0
    x0 = float(r * np.cos(theta))
    y0 = float(r * np.sin(theta))
    tx = float(-np.sin(theta))
    ty = float(np.cos(theta))
    stick_len = -float(metrics['MBonSDQ'])
    x1 = x0 + stick_len * tx
    y1 = y0 + stick_len * ty
    r_end = float(np.hypot(x1, y1))
    theta_end = float(np.arctan2(y1, x1))
    return MarkerStickGeometry(
        theta=theta,
        r=r,
        theta_end=theta_end,
        r_end=r_end,
        x0=x0,
        y0=y0,
        x1=x1,
        y1=y1,
        rotation_deg=theta_deg - 90.0,
        mb_negative=bool(metrics['MBonSDQ'] < 0),
    )


def vd(theta_deg: Any, r: Any) -> Any:
    """|VD| = 1 - VS at diagram position (theta in degrees, r = URMSD/SDQ)."""
    # singular on r = 1 (CC = 0 there, so VS is not encoded); the white unit circle covers it
    alpha = np.abs((theta_deg - 90.0) / 135.0)
    base = np.abs(1 - r**2)
    return 1 - base**alpha


def cc(theta_deg: Any, r: Any) -> Any:
    """CC at diagram position (theta in degrees, r = URMSD/SDQ)."""
    base = np.abs(1 - r**2)
    alpha = np.where(theta_deg <= 90.0, (theta_deg + 45.0) / 135.0, (225.0 - theta_deg) / 135.0)
    val = base**alpha
    return np.where(r <= 1, val, -val)


def fmt_tick_k(k: float) -> str:
    """Grayscale bar tick label for MSD/OSD ratio k: '∞', or 3 - (integer digits) decimals,
    min 0."""
    if np.isinf(k):
        return '∞'

    def decimals_for(x: float) -> int:
        return max(0, 3 - max(1, len(str(int(abs(x))))))

    # count integer digits after rounding, which can add one (9.996 -> 10.0, not 10.00)
    decimals = decimals_for(round(float(k), decimals_for(k)))
    return f'{k:.{decimals}f}'


def msd_on_osd_ticks(vd_steps: np.ndarray = DEFAULT_VD_STEPS) -> tuple[np.ndarray, np.ndarray]:
    """Return (tick_x, tick_k) for the mirrored MSD/OSD grayscale bar on x in [0, 1]."""
    n_bins = len(vd_steps) - 1
    x_right = 0.5 + 0.5 * np.linspace(0.0, 1.0, n_bins + 1)
    x_left = 0.5 - 0.5 * np.linspace(0.0, 1.0, n_bins + 1)[::-1]
    vs_steps = 1.0 - np.asarray(vd_steps, dtype=float)
    with np.errstate(divide='ignore', invalid='ignore'):
        k_right = np.where(vs_steps == 0.0, np.inf, (1.0 + np.sqrt(1.0 - vs_steps**2)) / vs_steps)
    k_left = (1.0 / k_right)[::-1]
    tick_x = np.concatenate((x_left, x_right[1:]))
    tick_k = np.concatenate((k_left, k_right[1:]))
    return tick_x, tick_k


def gray_hex(level: float) -> str:
    """Convert a grayscale fraction in [0, 1] to a '#rrggbb' hex string."""
    channel = round(float(np.clip(level, 0.0, 1.0)) * 255)
    return f'#{channel:02x}{channel:02x}{channel:02x}'


def cc_contour_xy(level: float, n_half: int = 200) -> tuple[np.ndarray, np.ndarray]:
    """Analytic Cartesian (x, y) coordinates for a constant-CC contour across [-45°, 225°]."""
    if not -1.0 < level < 1.0:
        raise ValueError(f'CC contour level must be strictly between -1 and 1, got {level!r}')
    if level == 0.0:
        theta = np.deg2rad(np.linspace(THETA_MIN_DEG, THETA_MAX_DEG, 2 * n_half - 1))
        return np.cos(theta), np.sin(theta)

    # cluster points near alpha = 0 (theta = -45°) where the curve bends sharply toward r = 1
    alpha = np.linspace(0.0, 1.0, n_half) ** 2
    theta_right = np.deg2rad(THETA_MIN_DEG + 135.0 * alpha)
    r = np.empty_like(alpha)
    r[0] = 1.0
    with np.errstate(under='ignore'):
        if level > 0.0:
            r[1:] = np.sqrt(np.maximum(0.0, 1.0 - level ** (1.0 / alpha[1:])))
        else:
            r[1:] = np.sqrt(1.0 + (-level) ** (1.0 / alpha[1:]))
    x_right = r * np.cos(theta_right)
    y_right = r * np.sin(theta_right)
    # mirror across x = 0 so the contour is a single polyline from -45° to 225°
    x = np.concatenate((x_right, -x_right[-2::-1]))
    y = np.concatenate((y_right, y_right[-2::-1]))
    return x, y


def _vd_curve_right(
    v: float, inner: bool, beta: np.ndarray, theta_rad: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """Right-half constant-|VD| boundary curve from theta = 90° (beta=0) to -45° (beta=1)."""
    if v <= 0.0:
        if inner:
            return np.array([0.0, 0.0]), np.array([1.0, 0.0])
        x_arc = R_MAX * np.cos(theta_rad)
        y_arc = R_MAX * np.sin(theta_rad)
        return np.concatenate(([0.0], x_arc)), np.concatenate(([1.0], y_arc))
    if v >= 1.0:
        return np.cos(theta_rad), np.sin(theta_rad)

    s = 1.0 - v
    r = np.empty_like(beta)
    r[0] = 1.0
    with np.errstate(under='ignore'):
        power = s ** (1.0 / beta[1:])
    r[1:] = np.sqrt(np.maximum(0.0, 1.0 - power)) if inner else np.sqrt(1.0 + power)
    return r * np.cos(theta_rad), r * np.sin(theta_rad)


def vd_band_polygons(
    vd_steps: np.ndarray = DEFAULT_VD_STEPS,
    gray_min: float = DEFAULT_VD_GRAY_MIN,
    gray_max: float = DEFAULT_VD_GRAY_MAX,
    n_pts: int = 160,
) -> tuple[list[np.ndarray], list[np.ndarray], list[str]]:
    """Analytic Cartesian polygons (xs, ys, hex_colors) for the discrete |VD| gray bands."""
    steps = np.asarray(vd_steps, dtype=float)
    n_bins = len(steps) - 1
    gray_steps = np.linspace(gray_max, gray_min, n_bins)
    beta = np.linspace(0.0, 1.0, n_pts) ** 2
    theta_rad = np.deg2rad(90.0 - 135.0 * beta)

    xs_list: list[np.ndarray] = []
    ys_list: list[np.ndarray] = []
    colors: list[str] = []

    for j in range(n_bins):
        v_lo = float(steps[j])
        v_hi = float(steps[j + 1])
        color = gray_hex(float(gray_steps[j]))
        for inner in (True, False):
            x_lo, y_lo = _vd_curve_right(v_lo, inner, beta, theta_rad)
            x_hi, y_hi = _vd_curve_right(v_hi, inner, beta, theta_rad)
            x_poly = np.concatenate((x_lo, x_hi[::-1]))
            y_poly = np.concatenate((y_lo, y_hi[::-1]))
            # right half
            xs_list.append(x_poly)
            ys_list.append(y_poly)
            colors.append(color)
            # left half (mirror across x = 0)
            xs_list.append(-x_poly[::-1])
            ys_list.append(y_poly[::-1])
            colors.append(color)

    return xs_list, ys_list, colors


def nice_radius_ticks(r_max: float, max_bins: int = 6) -> np.ndarray:
    """Evenly spaced round radii from 0 up to r_max (steps 1, 2, 2.5, 5, 10)."""
    raw_step = r_max / max_bins
    mag = 10.0 ** np.floor(np.log10(raw_step))
    step = mag * 10.0
    for mult in (1.0, 2.0, 2.5, 5.0, 10.0):
        if mult * mag >= raw_step * (1.0 - 1e-9):
            step = mult * mag
            break
    n_steps = int(np.floor(r_max / step + 1e-9))
    ticks = step * np.arange(0, n_steps + 1)
    return np.round(ticks, 12)


def auto_taylor_r_max(values: list[float], star_r: float) -> float:
    """First round radius tick at or above max(1.5 * star_r, 1.05 * max(values))."""
    target = max(1.5 * star_r, 1.05 * max(values))
    raw_step = target / 6.0
    mag = 10.0 ** np.floor(np.log10(raw_step))
    step = mag * 10.0
    for mult in (1.0, 2.0, 2.5, 5.0, 10.0):
        if mult * mag >= raw_step * (1.0 - 1e-9):
            step = mult * mag
            break
    n_steps = int(np.ceil(target / step - 1e-9))
    return float(f'{n_steps * step:.12g}')


_TAYLOR_REQUIRED = frozenset(
    {
        'MSD',
        'OSD',
        'CC',
        'RMSD',
        'URMSD',
        'MB',
        'n',
        'ddof',
        'MSDonOSD',
        'RMSDonOSD',
        'URMSDonOSD',
        'MBonOSD',
    }
)


def validate_taylor_metrics(metrics: Mapping[str, Any]) -> None:
    """Validate Taylor diagram metrics keys, ddof and consistency identities."""
    missing = _TAYLOR_REQUIRED - set(metrics.keys())
    if missing:
        raise ValueError(f'Missing metrics: {set(missing)}')
    if metrics['ddof'] not in (0, 1):
        raise ValueError(f"metrics['ddof'] must be 0 or 1, got {metrics['ddof']!r}")
    f = metrics['n'] / (metrics['n'] - metrics['ddof'])
    k = metrics['MSDonOSD']
    consistency_pairs = (
        (metrics['RMSDonOSD'] ** 2, metrics['URMSDonOSD'] ** 2 / f + metrics['MBonOSD'] ** 2),
        (metrics['URMSDonOSD'] ** 2, k**2 + 1 - 2 * k * metrics['CC']),
        *(
            (metrics[f'{key}onOSD'] * metrics['OSD'], metrics[key])
            for key in ('MSD', 'RMSD', 'URMSD', 'MB')
        ),
    )
    if any(not np.isclose(a, b) for a, b in consistency_pairs):
        raise ValueError(
            'Inconsistent metrics: must satisfy (RMSD/OSD)² = (URMSD/OSD)²/f + (MB/OSD)² '
            '(f = n/(n-ddof)), (URMSD/OSD)² = (MSD/OSD)² + 1 - 2*(MSD/OSD)*CC, and '
            'XonOSD = X/OSD for X = MSD, RMSD, URMSD, MB'
        )


def taylor_markerstick_geometry(
    metrics: Mapping[str, Any],
    *,
    quadrants: int,
    normalized: bool,
    star_r: float,
    patternonly: bool = False,
    validate: bool = True,
) -> MarkerStickGeometry:
    """Validate Taylor metrics and compute Cartesian/polar markerstick coordinates."""
    if validate:
        validate_taylor_metrics(metrics)
    if patternonly and metrics['MBonOSD'] != 0:
        raise ValueError(
            'the diagram is pattern-only (make_figure(patternonly=True)) but metrics has '
            'MB != 0; compute them with calculate_metrics(..., patternonly=True)'
        )
    cc_val = float(metrics['CC'])
    if quadrants == 1 and cc_val < 0:
        raise ValueError(
            f'CC={cc_val!r} < 0 is outside a 1-quadrant Taylor diagram; use '
            'make_figure(quadrants=2) or pass metrics= to choose quadrants automatically'
        )
    if normalized:
        r = float(metrics['MSDonOSD'])
        mb = float(metrics['MBonOSD'])
    else:
        if not np.isclose(metrics['OSD'], star_r):
            raise ValueError(
                f"metrics['OSD']={metrics['OSD']!r} differs from the diagram's osd={star_r!r}"
            )
        r = float(metrics['MSD'])
        mb = float(metrics['MB'])

    theta = float(np.arccos(np.clip(cc_val, -1.0, 1.0)))
    x0 = float(r * np.cos(theta))
    y0 = float(r * np.sin(theta))
    d = float(np.hypot(x0 - star_r, y0))
    ex, ey = (0.0, 1.0) if np.isclose(d / star_r, 0.0) else ((x0 - star_r) / d, y0 / d)
    # stick: tangent to the circle about the star, clockwise about it if MB > 0
    x1 = x0 + mb * ey
    y1 = y0 - mb * ex
    r_end = float(np.hypot(x1, y1))
    theta_end = float(np.arctan2(y1, x1))
    return MarkerStickGeometry(
        theta=theta,
        r=r,
        theta_end=theta_end,
        r_end=r_end,
        x0=x0,
        y0=y0,
        x1=x1,
        y1=y1,
        rotation_deg=float(np.degrees(np.arctan2(ey, ex)) - 90.0),
        mb_negative=bool(mb < 0),
    )

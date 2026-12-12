import numpy as np
import pytest

import multimetricdiagram as mmd
from multimetricdiagram._geometry import (
    DEFAULT_CC_NEG,
    DEFAULT_CC_POS,
    DEFAULT_VD_STEPS,
    R_MAX,
    cc,
    cc_contour_xy,
    fmt_tick_k,
    gray_hex,
    markerstick_geometry,
    msd_on_osd_ticks,
    vd,
    vd_band_polygons,
)


def test_cc_contour_xy_matches_cc_formula():
    for level in (*DEFAULT_CC_POS, 0.98, *DEFAULT_CC_NEG):
        x, y = cc_contour_xy(float(level))
        r = np.hypot(x, y)
        theta_deg = np.rad2deg(np.arctan2(y, x))
        theta_deg = np.where(theta_deg < -45.0 - 1e-9, theta_deg + 360.0, theta_deg)
        # exclude exact r == 1 endpoints where CC is singular
        interior = np.abs(r - 1.0) > 1e-4
        assert np.allclose(cc(theta_deg[interior], r[interior]), level, atol=1e-6)
        # symmetric across x = 0
        assert np.allclose(x, -x[::-1], atol=1e-12)
        assert np.allclose(y, y[::-1], atol=1e-12)


def test_cc_contour_zero_is_unit_circle():
    x, y = cc_contour_xy(0.0)
    assert np.allclose(np.hypot(x, y), 1.0)
    assert np.isclose(x[0], np.cos(np.deg2rad(-45.0)))
    assert np.isclose(x[-1], np.cos(np.deg2rad(225.0)))


@pytest.mark.parametrize('bad', [-1.0, 1.0, 1.5, -2.0])
def test_cc_contour_rejects_out_of_range_level(bad):
    with pytest.raises(ValueError, match='strictly between -1 and 1'):
        cc_contour_xy(bad)


def test_vd_band_polygons_geometry_and_symmetry():
    xs, ys, colors = vd_band_polygons(DEFAULT_VD_STEPS)
    n_bins = len(DEFAULT_VD_STEPS) - 1
    assert len(xs) == len(ys) == len(colors) == n_bins * 4
    for x_arr, y_arr, col in zip(xs, ys, colors):
        assert col.startswith('#') and len(col) == 7
        assert np.all(np.isfinite(x_arr)) and np.all(np.isfinite(y_arr))
        assert np.max(np.hypot(x_arr, y_arr)) <= R_MAX + 1e-12
    # inner/outer band boundary curves satisfy vd(theta, r) == v_step away from r == 1
    inner_right_x = xs[4]
    inner_right_y = ys[4]
    r = np.hypot(inner_right_x, inner_right_y)
    theta_deg = np.rad2deg(np.arctan2(inner_right_y, inner_right_x))
    mask = (r > 1e-3) & (np.abs(r - 1.0) > 1e-3)
    vals = vd(theta_deg[mask], r[mask])
    assert np.min(vals) >= DEFAULT_VD_STEPS[1] - 1e-4
    assert np.max(vals) <= DEFAULT_VD_STEPS[2] + 1e-4


def test_markerstick_geometry_polar_cartesian_consistency():
    obs = np.array([1.0, 2.5, 3.0, 4.5, 6.0, 5.5, 7.0, 8.5])
    mod = np.array([1.5, 2.0, 3.8, 4.0, 6.5, 6.2, 6.9, 9.4])
    m = mmd.calculate_metrics(mod, obs)
    g = markerstick_geometry(m)
    assert np.isclose(g.x0, g.r * np.cos(g.theta))
    assert np.isclose(g.y0, g.r * np.sin(g.theta))
    assert np.isclose(g.x1, g.r_end * np.cos(g.theta_end))
    assert np.isclose(g.y1, g.r_end * np.sin(g.theta_end))
    # stick length equals |MB/SDQ| and tip distance equals RMSD/SDQ (ddof=0)
    assert np.isclose(np.hypot(g.x1 - g.x0, g.y1 - g.y0), abs(m['MBonSDQ']))
    assert np.isclose(g.r_end, m['RMSDonSDQ'])


def test_msd_on_osd_ticks_and_gray_hex():
    tick_x, tick_k = msd_on_osd_ticks(DEFAULT_VD_STEPS)
    assert len(tick_x) == len(tick_k) == 2 * len(DEFAULT_VD_STEPS) - 1
    assert np.isclose(tick_x[0], 0.0) and np.isclose(tick_x[-1], 1.0)
    assert np.isclose(tick_k[len(tick_k) // 2], 1.0)
    assert fmt_tick_k(tick_k[-1]) == '∞'
    assert gray_hex(0.0) == '#000000'
    assert gray_hex(1.0) == '#ffffff'

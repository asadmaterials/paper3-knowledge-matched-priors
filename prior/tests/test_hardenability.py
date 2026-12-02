"""Unit tests for prior/hardenability.py (SPEC section 3, steps 2 and 3; entries 15, 18, 19, 24)."""
import math, os, sys
import numpy as np
import pytest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import hardenability as hd


def test_e140_eq_a11():
    # E140-12b Table 1 rows (HRC: HV): 20: 238, 30: 302, 40: 392, 50: 513, 60: 697, 68: 940
    for hrc, hv in ((20, 238), (30, 302), (40, 392), (50, 513), (60, 697), (68, 940)):
        assert round(hd.hv_to_hrc(hv)) == hrc
    for hrc in (20.0, 35.5, 52.25, 65.0):
        assert abs(hd.hv_to_hrc(hd.hrc_to_hv(hrc)) - hrc) < 1e-9


def test_hybrid_reduces_to_ghp_when_fully_hardened():
    assert hd.hybrid(300.0, 55.0, 55.0, 8.0, 0.3) == (300.0, 'fully hardened')


def test_hybrid_continuous_at_r():
    Q_hv, IH, D, f = 330.0, 58.0, 9.0, 0.25
    Q = hd.hv_to_hrc(Q_hv)
    R = (Q - f * IH + D) / (1 - f)
    lo = hd.hybrid(Q_hv, IH, R - 1e-9, D, f)[0]; hi = hd.hybrid(Q_hv, IH, R + 1e-9, D, f)[0]
    assert abs(lo - hi) < 1e-5


def test_hybrid_below_hrc20_not_applicable():
    hv, status = hd.hybrid(220.0, 55.0, 40.0, 10.0, 0.3)       # Q below HRC 20
    assert hv == 220.0 and status.startswith('not applicable')
    hv2, status2 = hd.hybrid(220.0, 55.0, 40.0, 10.0, 0.3, extrapolate_e140=True)
    assert 'extrapolated' in status2


def test_f_and_D():
    assert hd.softening_factor(0.63, 1300) == 0.0               # beyond the 1300 F zero crossing
    f = hd.softening_factor(0.45, 1112)
    a, b = hd.softening_factor(0.45, 1100), hd.softening_factor(0.45, 1200)
    assert abs(f - (a + 0.12 * (b - a))) < 1e-12
    assert all(len(v) == 2 for v in hd.F_LINES.values())
    d = [hd.tempering_decrement(t) for t in (800, 1000, 1200, 1256)]
    assert all(y > x for x, y in zip(d, d[1:]))
    assert hd.tempering_decrement(1256, 'corrected', 'hold') <= hd.tempering_decrement(1256, 'corrected', 'extend')
    assert hd.tempering_decrement(800, 'corrected') == 0.0      # D = 0 below the corrected curve's first vertex


def test_zero_shifts_measured():
    assert abs(hd.FRAME_SHIFT_IN[0.0] * 16 - 0.532) < 1e-3
    assert abs(hd.FRAME_SHIFT_IN[0.5] * 16 + 0.239) < 1e-3


@pytest.mark.parametrize('H', [0.25, 0.35, 0.5, 0.9, 1.1, 1.5])
@pytest.mark.parametrize('bar', [19.0, 20.5, 21.0, 22.0, 23.0])
def test_lamont_gradient_physical(H, bar):
    j, d = hd.j_test_surface(H, bar)
    assert d['J_centre'] > d['J_half_radius']                   # the centre cools more slowly (entry 24)
    assert d['J_half_radius'] < j < d['J_centre']               # r/R 0.35 to 0.42 lies between


def test_lamont_monotonic_in_h_and_bar():
    assert hd.j_test_surface(0.25, 20.5)[0] > hd.j_test_surface(0.35, 20.5)[0] > hd.j_test_surface(0.5, 20.5)[0]
    assert hd.j_test_surface(0.35, 23.0)[0] > hd.j_test_surface(0.35, 19.0)[0]

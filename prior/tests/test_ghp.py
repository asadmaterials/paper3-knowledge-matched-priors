"""Unit tests for prior/ghp.py (step 1, GHP tempered-martensite hardness; step 2, sigma_w)."""
import math, os, sys
import numpy as np
import pytest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import ghp

G = ghp.GHP()


def test_charts_present():
    assert G.temps == [700, 800, 900, 1000, 1100, 1200, 1300]   # Figs. 11 to 17 with Fig. 7


def test_drawn_values_reproduced_at_grid_points():
    for (T, el), c in G.curves.items():
        for x, y in c[:: max(1, len(c) // 7)]:
            v, regime = G.dhv(el, x, T)
            assert regime == 'drawn' and abs(v - y) < 1e-9


def test_low_content_line():
    for (T, el), (x0, y0, x1, y1) in G.ends.items():
        assert G.dhv(el, 0.0, T)[0] == 0.0
        v, regime = G.dhv(el, x0 / 2, T)
        assert regime == 'below first point' and abs(v - y0 / 2) < 1e-12
        # continuous at the first point
        assert abs(G.dhv(el, x0, T)[0] - y0) < 1e-6


def test_rule_h_and_e_above_drawn_end():
    for (T, el), (x0, y0, x1, y1) in G.ends.items():
        h, rh = G.dhv(el, 2 * x1, T, 'H')
        e, re_ = G.dhv(el, 2 * x1, T, 'E')
        assert rh == 'rule H' and h == y1
        assert re_ == 'rule E' and e >= y1                       # slope floored at 0
        s = G.rule_e_slope(T, el)
        assert abs(e - (y1 + s * math.log10(2))) < 1e-9
        # both continuous at x_max
        assert abs(G.dhv(el, x1, T, 'H')[0] - y1) < 1e-6 and abs(G.dhv(el, x1, T, 'E')[0] - y1) < 1e-6


def test_ni_line_and_cu():
    for T in G.temps:
        assert G.dhv('Ni', 1.5, T)[0] == 10.0
        assert abs(G.dhv('Ni', 2.7, T)[0] - 18.0) < 1e-12
        assert G.dhv('Cu', 0.3, T)[0] == 0.0


def test_temperature_interpolation():
    comp = dict(C=0.45, Mn=0.75, P=0.015, Si=0.25, Ni=0.05, Cr=1.0, Mo=0.2, Cu=0.1)
    # 600 C = 1112 F: 12 % of the way from the 1100 F to the 1200 F chart
    hv, d = G.hv(comp, 600)
    a = G.hv_chart(comp, 1100)[0]; b = G.hv_chart(comp, 1200)[0]
    assert d['charts'] == (1100, 1200)
    assert abs(hv - (a + (b - a) * (1112 - 1100) / 100)) < 1e-9
    # 537.78 C is exactly 1000 F: one chart only
    hv2, d2 = G.hv(comp, (1000 - 32) * 5 / 9)
    assert d2['charts'] == (1000,) and abs(hv2 - G.hv_chart(comp, 1000)[0]) < 1e-9


def test_rule_applied_per_chart_before_interpolation():
    # Mn 1.5 % is above the 1300 F drawn end (about 1.20) but drawn at 1200 F: the rule acts on 1300 F only
    comp = dict(C=0.40, Mn=1.5)
    hv_h = G.hv(comp, 680, 'H')[0]; hv_e = G.hv(comp, 680, 'E')[0]
    assert G.dhv('Mn', 1.5, 1200, 'H')[1] == 'drawn' and G.dhv('Mn', 1.5, 1300, 'H')[1] == 'rule H'
    assert hv_e >= hv_h


def test_hardness_falls_with_temperature_for_plain_carbon():
    comp = dict(C=0.45, Mn=0.75, Si=0.25, P=0.015)
    hvs = [G.hv(comp, t)[0] for t in (550, 600, 650, 680)]
    assert all(b < a for a, b in zip(hvs, hvs[1:]))


def test_outside_charts_raises():
    with pytest.raises(ValueError):
        G.hv(dict(C=0.45), 360)          # 680 F, below the 700 F chart


def test_sigma_w():
    assert ghp.sigma_w(300) == 480.0
    assert ghp.sigma_w(450) == 720.0 and ghp.sigma_w_flat400(450) == 640.0

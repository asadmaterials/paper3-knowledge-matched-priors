"""Step 1 of the codified prior: tempered-martensite hardness by Grange, Hribal and Porter (1977).

SPEC section 3, step 1. HV(T) = HV_FeC(C, T) (Fig. 7) + sum of dHV_i(x_i, T) for Mn, P, Si, Ni, Cr, Mo
(Figs. 11 to 17), on the combined digitized curves in prior/digitized/combined/ (DECISION_LOG entry 17).
- Element curves are interpolated linearly in log10 content between digitized points (the charts' axis).
- Below a curve's first readable point: linear from (0, 0) to that point (entry 17).
- Above the drawn end x_max: rule H (hold) or rule E (extend in log content with the least-squares slope
  over the last 0.3 decade of the drawn curve, floored at 0), per chart, before temperature interpolation.
- Ni: GHP's line, dHV = 10 * Ni / 1.5 at every temperature and content (p. 1781), under both rules.
- Cu: no GHP curve; contributes 0 (entry 17). V: not reported in NIMS; not used.
- Temperature: each chart is evaluated at the bracketing 100 F steps and the result interpolated linearly
  in T (F). All QT rows are 1 h tempers (asserted in data/clean_nims.py), so no time correction.
"""
import csv, math, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
COMBINED = os.path.join(HERE, 'digitized', 'combined')
DIGITIZED_ELEMENTS = ('Mn', 'P', 'Si', 'Cr', 'Mo')
TABLE_I_MAX = {'C': 0.98, 'Mn': 1.95, 'P': 0.28, 'Si': 0.85, 'Ni': 1.55, 'Cr': 0.63, 'Mo': 0.41}  # GHP Table I
RULE_E_WINDOW = 0.3  # decades


def _rows(path):
    with open(path) as f:
        return [r for r in csv.DictReader(line for line in f if not line.startswith('#'))]


class GHP:
    def __init__(self, combined_dir=COMBINED):
        self.fig7 = {}
        for r in _rows(os.path.join(combined_dir, 'ghp1977_fig7_combined.csv')):
            self.fig7.setdefault(int(r['T_F']), []).append((float(r['C_wt']), float(r['HV'])))
        self.fig7 = {T: np.array(sorted(v)) for T, v in self.fig7.items()}
        cur = {}
        for r in _rows(os.path.join(combined_dir, 'ghp1977_figs11-17_combined.csv')):
            cur.setdefault((int(r['T_F']), r['element']), []).append((float(r['content_wt']), float(r['dHV'])))
        self.curves = {k: np.array(sorted(v)) for k, v in cur.items()}
        self.ends = {}
        for r in _rows(os.path.join(combined_dir, 'ghp1977_figs11-17_combined_ends.csv')):
            self.ends[(int(r['T_F']), r['element'])] = (float(r['x_first']), float(r['dHV_first']),
                                                        float(r['x_max']), float(r['dHV_at_x_max']))
        for k, (x0, y0, x1, y1) in self.ends.items():
            c = self.curves[k]
            assert abs(c[0, 0] - x0) < 1e-6 and abs(c[-1, 0] - x1) < 1e-6, k
        self.temps = sorted(T for T in self.fig7 if any((T, e) in self.curves for e in DIGITIZED_ELEMENTS))

    # ---- single chart
    def hv_fec(self, c, T):
        a = self.fig7[T]
        if not a[0, 0] <= c <= a[-1, 0]:
            raise ValueError(f'C {c} outside Fig. 7 digitized range at {T} F')
        return float(np.interp(c, a[:, 0], a[:, 1]))

    def rule_e_slope(self, T, el):
        """Least-squares slope of dHV against log10 x over the last 0.3 decade of the drawn curve, >= 0."""
        c = self.curves[(T, el)]
        x_max = c[-1, 0]
        w = c[c[:, 0] >= x_max / 10 ** RULE_E_WINDOW]
        if len(w) < 2:
            w = c
        s = np.polyfit(np.log10(w[:, 0]), w[:, 1], 1)[0]
        return max(float(s), 0.0)

    def dhv(self, el, x, T, rule='H'):
        """dHV for element el at content x (wt%) on the chart for T (F). Returns (dHV, regime)."""
        if x < 0:
            raise ValueError('negative content')
        if el == 'Ni':
            return 10.0 * x / 1.5, 'Ni line' + (' (extrapolated above 1.5)' if x > 1.5 else '')
        if el == 'Cu':
            return 0.0, 'Cu: no curve'
        x0, y0, x1, y1 = self.ends[(T, el)]
        if x == 0:
            return 0.0, 'zero'
        if x < x0:
            return y0 * x / x0, 'below first point'
        if x <= x1:
            c = self.curves[(T, el)]
            return float(np.interp(math.log10(x), np.log10(c[:, 0]), c[:, 1])), 'drawn'
        if rule == 'H':
            return y1, 'rule H'
        if rule == 'E':
            return y1 + self.rule_e_slope(T, el) * (math.log10(x) - math.log10(x1)), 'rule E'
        raise ValueError(f'rule {rule}')

    def hv_chart(self, comp, T, rule='H'):
        """HV on one chart: Fig. 7 base plus the element sum. Returns (HV, {el: (dHV, regime)})."""
        parts = {el: self.dhv(el, comp.get(el, 0.0), T, rule) for el in DIGITIZED_ELEMENTS + ('Ni', 'Cu')}
        return self.hv_fec(comp['C'], T) + sum(v for v, _ in parts.values()), parts

    # ---- row
    def hv(self, comp, tt_c, rule='H'):
        """Tempered hardness (HV) for a 1 h temper at tt_c (C). Returns (HV, details)."""
        tf = tt_c * 9 / 5 + 32
        lo = 100 * math.floor(tf / 100)
        hi = lo if abs(tf - lo) < 1e-9 else lo + 100
        if lo not in self.temps or hi not in self.temps:
            raise ValueError(f'{tt_c} C ({tf:.0f} F) outside the digitized charts {self.temps[0]} to {self.temps[-1]} F')
        h_lo, p_lo = self.hv_chart(comp, lo, rule)
        if hi == lo:
            return h_lo, {'T_F': tf, 'charts': (lo,), 'parts': {lo: p_lo}}
        h_hi, p_hi = self.hv_chart(comp, hi, rule)
        w = (tf - lo) / 100
        return (1 - w) * h_lo + w * h_hi, {'T_F': tf, 'charts': (lo, hi), 'parts': {lo: p_lo, hi: p_hi}}

    def flags(self, comp):
        """Elements above GHP's Table I tested levels (inputs only; reported per SPEC step 1)."""
        return [el for el, m in TABLE_I_MAX.items() if comp.get(el, 0.0) > m]


def sigma_w(hv):
    """Step 2: sigma_w = 1.6 HV (MPa), Murakami Eq. (1.2), no plateau (SPEC, output and range handling)."""
    return 1.6 * hv


def sigma_w_flat400(hv):
    """BO sensitivity analysis only: sigma_w held at 1.6 x 400 = 640 MPa above 400 HV."""
    return 1.6 * min(hv, 400.0)

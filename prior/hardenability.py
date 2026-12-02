"""Hardenability rule at the fatigue test surface (SPEC section 3, steps 1 to 4; DECISION_LOG entries 15 to 24).

Chain, per steel and tempering temperature:
  1. D_I (in.) from composition, ASTM A255-10 Table 11 equations, grain size 7 (prior/a255.py).
  2. Equivalent Jominy distance at the test surface r = 4 mm of a round bar of diameter D_bar quenched at
     severity H: J interpolated linearly in r/R between r/R = 0 and r/R = 0.5, both from Lamont's charts as
     redrawn in Totten Figs. 5.49 and 5.50 (pass C, exact vector reading). Zero rule (entry 24): J = 0 where the
     chart's printed scale puts it; where its printed features conflict, the zero that gives a physically possible
     centre-to-half-radius gradient. Fig. 5.49: frame (3.13 pt left of the gridline lattice the pass C file
     uses, so its J are shifted by +3.13/94.0 in.); Fig. 5.50: lattice, as in the file. At both ends, at fixed J,
     bar diameter is interpolated linearly in H between the bracketing curves, then J is found for the steel's
     bar diameter (entry 24). Sensitivities: ASM Table 12 at the centre; frame zero on both charts.
  3. RQ = IH / DF(J, D_I): IH from A255 Table 7 (prior/refs.py), DF from the Table 15 equations, linear in J.
  4. Athavale and Van Aken hybrid (HRC): S = Q - f IH; R = (Q - f IH + D)/(1 - f); RT = RQ - D if RQ < R,
     else f RQ + S, with Q the GHP hardness converted by E140 Eq. (A1.1). Fully hardened (DF = 1.00): RT = Q.
     If Q, IH or RQ is below HRC 20 the hybrid is not applicable: RT = Q, flagged (entry 15).
  D (Crafts and Lamont Fig. 2) and f (Fig. 4): mean of all four readings, two passes x two renditions
  (entry 24); f lines clamped to [0, 1] at the row's carbon, then interpolated linearly in temperature (entry 18).
"""
import csv, glob, math, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DIG = os.path.join(HERE, 'digitized')
R_TEST_MM = 4.0  # 8 mm test section (NRIM SR-93-02 Fig. 2a)

# NRIM SR-93-02 section 2.2 bar-diameter ranges (mm) by grade; midpoint primary (entry 24)
BAR_RANGE_MM = {'S35C': (19, 22), 'S45C': (19, 22), 'S55C': (19, 22), 'SCr440': (19, 22), 'SCM435/440': (19, 22),
                'SNC631': (19, 22), 'SNCM439': (19, 22), 'SNCM447': (19, 20), 'SMn438/443': (19, 23)}
# Quench severity H by medium (entry 15): (low, central, high)
H_RANGE = {24: (0.9, 1.1, 1.5), 8: (0.25, 0.35, 0.5)}   # THQCr 24 = water, 8 = oil

# --------------------------------------------------------------- E140 Eq. (A1.1)

def hv_to_hrc(hv):
    """ASTM E140-12b Eq. (A1.1): HRC from HV. Defined for HRC 20 to 68 (HV 238 to 940)."""
    return 31.49 + 7.96683e-02 * hv - 3.55432e-05 * hv ** 2 - 6.72816e+03 / hv

def hrc_to_hv(hrc):
    """Inverse of Eq. (A1.1) by bisection on HV in [100, 1200] (the function is increasing there)."""
    lo, hi = 100.0, 1200.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if hv_to_hrc(mid) < hrc:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2

# --------------------------------------------------------------- digitized D and f

def _pts(p):
    return np.array(sorted([list(map(float, r)) for r in csv.reader(open(p)) if r and not r[0].startswith('#')]))

def _rows(p):
    with open(p) as f:
        return list(csv.DictReader(l for l in f if not l.startswith('#')))

def _load_D():
    c = {}
    for r in _rows(os.path.join(DIG, 'pass_claude', 'crafts_lamont_D.csv')):
        c.setdefault(r['curve'], []).append((float(r['T_F']), float(r['D_HRC'])))
    a = lambda n: _pts(os.path.join(DIG, 'pass_asad_hardenability', f'passA_PaperI_{n}.csv'))
    original = [np.array(sorted(c['original (Paper I Fig. 4)'])), np.array(sorted(c['original (Paper I Fig. 9)'])),
                a('Fig4_D_original'), a('Fig9_D_original')]
    corrected = [np.array(sorted(c['corrected (Paper I Fig. 9)'])), a('Fig9_D_corrected')]
    return original, corrected

def _load_f():
    """{T_F: (slope, intercept)}: mean over the four readings; pass A points fitted by least squares,
    as pass C's lines were (each line is straight in the source)."""
    lines = {}
    for r in _rows(os.path.join(DIG, 'pass_claude', 'crafts_lamont_f.csv')):
        lines.setdefault(int(r['T_F']), []).append((float(r['slope_per_wt']), float(r['intercept'])))
    for p in glob.glob(os.path.join(DIG, 'pass_asad_hardenability', 'passA_Paper*_f_*F.csv')):
        T = int(os.path.basename(p).split('_')[-1][:-5])
        x = _pts(p)
        x = x[(x[:, 1] > 0.0) & (x[:, 1] < 1.0)]  # points on the cut at f = 1 or the axis at f = 0 are not on the line
        s, i = np.polyfit(x[:, 0], x[:, 1], 1)
        lines[T].append((float(s), float(i)))
    assert all(len(v) == 4 for v in lines.values()), {k: len(v) for k, v in lines.items()}
    return {T: (float(np.mean([s for s, _ in v])), float(np.mean([i for _, i in v]))) for T, v in lines.items()}

D_ORIGINAL, D_CORRECTED = _load_D()
F_LINES = _load_f()

def tempering_decrement(T_F, curve='original', corrected_beyond='extend'):
    """D (HRC) at T_F: mean of the readings, each a polyline. Corrected curve (sensitivity): D = 0 below its
    first vertex; beyond the common drawn end, the last segment of the mean is extended (or held: the bound)."""
    reads = D_ORIGINAL if curve == 'original' else D_CORRECTED
    end = min(r[-1, 0] for r in reads)
    if curve == 'original':
        if not max(r[0, 0] for r in reads) <= T_F <= end:
            raise ValueError(f'{T_F} F outside the drawn D range')
        return float(np.mean([np.interp(T_F, r[:, 0], r[:, 1]) for r in reads]))
    mean_at = lambda t: float(np.mean([np.interp(t, r[:, 0], r[:, 1], left=0.0) for r in reads]))
    if T_F <= end:
        return mean_at(T_F)
    if corrected_beyond == 'hold':
        return mean_at(end)
    knee = max(r[-2, 0] for r in reads)  # start of the last straight segment
    return mean_at(end) + (mean_at(end) - mean_at(knee)) / (end - knee) * (T_F - end)

def softening_factor(c, T_F):
    """f: each 100 F line clamped to [0, 1] at carbon c, then linear in temperature (entry 18)."""
    lo = 100 * math.floor(T_F / 100)
    hi = lo if abs(T_F - lo) < 1e-9 else lo + 100
    f = lambda T: min(1.0, max(0.0, F_LINES[T][0] * c + F_LINES[T][1]))
    if hi == lo:
        return f(lo)
    w = (T_F - lo) / 100
    return (1 - w) * f(lo) + w * f(hi)

# --------------------------------------------------------------- Lamont interpolation

# Zero offsets measured on the PDF vector data (entry 24), in inches of J to add to the pass C (lattice) values.
LATTICE_X0 = {0.0: 223.52, 0.5: 238.41}      # pass C calibration (prior/digitize/lamont_vector.py)
FRAME_X0 = {0.0: 220.394, 0.5: 239.61}       # left frame of each chart
PT_PER_IN = {0.0: 94.0, 0.5: 80.40}
FRAME_SHIFT_IN = {r: (LATTICE_X0[r] - FRAME_X0[r]) / PT_PER_IN[r] for r in LATTICE_X0}  # +0.0333, -0.0149
ZERO_PRIMARY = {0.0: 'frame', 0.5: 'lattice'}

def _totten(rR):
    cur = {}
    for r in _rows(os.path.join(DIG, 'pass_claude', 'lamont_rR0_rR05.csv')):
        if float(r['r_over_R']) == rR and math.isfinite(float(r['H'])):
            cur.setdefault(float(r['H']), []).append((float(r['J_in']) * 16, float(r['D_in'])))
    return {H: np.array(sorted(v)) for H, v in cur.items()}

TOTTEN = {0.0: _totten(0.0), 0.5: _totten(0.5)}
TOTTEN05 = TOTTEN[0.5]

def _j_for_diameter(J, Dcol, d_in):
    """J (1/16 in.) at which the (non-decreasing in J) diameter column reaches d_in, linear between points."""
    if not Dcol[0] <= d_in <= Dcol[-1]:
        raise ValueError(f'bar diameter {d_in:.3f} in. outside the chart column ({Dcol[0]} to {Dcol[-1]})')
    k = int(np.searchsorted(Dcol, d_in))
    if Dcol[k] == d_in:
        return float(J[k])
    return float(J[k - 1] + (J[k] - J[k - 1]) * (d_in - Dcol[k - 1]) / (Dcol[k] - Dcol[k - 1]))

def j_centre(H, d_in, table12):
    """r/R = 0 from ASM Table 12: diameter linear in H at each 1/16 in. row, then J for d_in (entry 19)."""
    J, cols = table12
    Hs = [0.25, 0.45, 1.0, 1.5, 2.0]
    if not Hs[0] <= H <= Hs[-1]:
        raise ValueError(f'H {H} outside Table 12 columns')
    Dcol = np.array([np.interp(H, Hs, [cols[h][k] for h in Hs]) for k in range(len(J))])
    return _j_for_diameter(np.array(J, float), Dcol, d_in)

def j_totten(rR, H, d_in, zero=None, grid_step=0.01):
    """Totten Fig. 5.49 (rR = 0) or 5.50 (rR = 0.5), in the Table 12 order: at fixed J, diameter linear in H
    between the bracketing curves, then J for d_in. zero: 'frame' or 'lattice' (default: the primary rule)."""
    cur = TOTTEN[rR]
    Hs = sorted(cur)
    if not Hs[0] <= H <= Hs[-1]:
        raise ValueError(f'H {H} outside Totten curves')
    k = int(np.searchsorted(Hs, H))
    h0, h1 = (Hs[k], Hs[k]) if Hs[k] == H else (Hs[k - 1], Hs[k])
    c0, c1 = cur[h0], cur[h1]
    J = np.arange(max(c0[0, 0], c1[0, 0]), min(c0[-1, 0], c1[-1, 0]), grid_step)
    w = 0.0 if h1 == h0 else (H - h0) / (h1 - h0)
    Dcol = (1 - w) * np.interp(J, c0[:, 0], c0[:, 1]) + w * np.interp(J, c1[:, 0], c1[:, 1])
    Dcol = np.maximum.accumulate(Dcol)
    j = _j_for_diameter(J, Dcol, d_in)
    if (zero or ZERO_PRIMARY[rR]) == 'frame':
        j += FRAME_SHIFT_IN[rR] * 16
    return j

def j_half_radius(H, d_in, zero=None):
    return j_totten(0.5, H, d_in, zero)

def j_test_surface(H, bar_mm, table12=None, centre='totten', zeros=None):
    """Equivalent Jominy distance (1/16 in.) at r = 4 mm: linear in r/R between the centre and half radius.
    centre: 'totten' (primary) or 'table12' (sensitivity). zeros: None (primary rule) or 'frame' on both charts."""
    d_in = bar_mm / 25.4
    rR = R_TEST_MM / (bar_mm / 2)
    j0 = j_centre(H, d_in, table12) if centre == 'table12' else j_totten(0.0, H, d_in, zeros)
    j5 = j_totten(0.5, H, d_in, zeros)
    return j0 + (j5 - j0) * rR / 0.5, {'r_over_R': rR, 'J_centre': j0, 'J_half_radius': j5}

# --------------------------------------------------------------- hybrid

def hybrid(Q_hv, IH, RQ, D, f, extrapolate_e140=False):
    """Returns (RT in HV, status). Q_hv from GHP; IH, RQ, D in HRC."""
    if RQ >= IH - 1e-12:
        return Q_hv, 'fully hardened'
    Q = hv_to_hrc(Q_hv)
    if min(Q, IH, RQ) < 20 and not extrapolate_e140:
        return Q_hv, 'not applicable (below HRC 20)'
    if f >= 1.0:
        raise ValueError('f = 1: R undefined')
    S = Q - f * IH
    R = (Q - f * IH + D) / (1 - f)
    RT = RQ - D if RQ < R else f * RQ + S
    return hrc_to_hv(RT), 'hybrid' + (' (E140 extrapolated)' if min(Q, IH, RQ) < 20 else '')

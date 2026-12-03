"""The codified prior s(x) for a QT row (SPEC section 3): GHP hardness, the hardenability rule, sigma_w = 1.6 HV.

Inputs only: composition, tempering temperature (1 h), quench code THQCr and grade (data/processed/nims_inputs.csv).
Switches, all pre-stated (SPEC sections 3 and 8.5):
  rule      'H' (primary) or 'E': GHP behaviour above a curve's drawn end (entry 17)
  case      'primary' (central H, midpoint bar), 'slow' (low H, largest bar), 'fast' (high H, smallest bar) (entry 24);
            or a dict by quench code, e.g. {24: 'slow', 8: 'fast'}, for each medium's end separately (entry 27)
  D_curve   'original' (primary) or 'corrected' (sensitivity; 'corrected_hold' for the bound at 680 C)
  centre    'totten' (primary) or 'table12' (sensitivity); zeros None (primary rule) or 'frame' (sensitivity)
  extrapolate_e140  False (primary: hybrid not applicable below HRC 20) or True (sensitivity)
  sigma     'linear' (primary, 1.6 HV) or 'flat400' (BO sensitivity only)
Spring steels (SUP7, SUP9A, SUP12): hardenability not applicable until NIMS sheets 59, 60 and 63 arrive
(step 4(a)); full martensite assumed, RT = Q.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import a255, refs
import ghp as ghp_mod
import hardenability as hd

_G = None
_T7 = None

def _init():
    global _G, _T7
    if _G is None:
        _G = ghp_mod.GHP()
        _T7 = refs.a255_table7()

COMP = ('C', 'Si', 'Mn', 'P', 'Ni', 'Cr', 'Cu', 'Mo')

def score(row, rule='H', case='primary', D_curve='original', centre='totten', zeros=None,
          extrapolate_e140=False, sigma='linear'):
    """Returns (sigma_w in MPa, details). row: mapping with COMP, TT (C), THQCr and grade."""
    _init()
    comp = {k: float(row[k]) for k in COMP}
    Q_hv, _ = _G.hv(comp, float(row['TT']), rule)
    det = {'Q_HV': Q_hv}
    grade = row['grade']
    if grade not in hd.BAR_RANGE_MM:
        det['status'] = 'not applicable (4a: inputs not sourced)'
        RT_hv = Q_hv
    else:
        lo_b, hi_b = hd.BAR_RANGE_MM[grade]
        hl, hc, hh = hd.H_RANGE[int(row['THQCr'])]
        c = case[int(row['THQCr'])] if isinstance(case, dict) else case
        H, bar = {'primary': (hc, (lo_b + hi_b) / 2), 'slow': (hl, hi_b), 'fast': (hh, lo_b)}[c]
        t12 = refs.asm_table12() if centre == 'table12' else None
        J = hd.j_test_surface(H, bar, t12, centre, zeros)[0]
        DI = a255.di_inch(comp)
        DF = a255.df_inch_interp(J, DI)
        IH = _T7[f"{comp['C']:.2f}"][0]
        RQ = IH / DF
        T_F = float(row['TT']) * 9 / 5 + 32
        if D_curve == 'original':
            D = hd.tempering_decrement(T_F)
        else:
            D = hd.tempering_decrement(T_F, 'corrected', 'hold' if D_curve == 'corrected_hold' else 'extend')
        f = hd.softening_factor(comp['C'], T_F)
        RT_hv, status = hd.hybrid(Q_hv, IH, RQ, D, f, extrapolate_e140)
        det.update(H=H, bar_mm=bar, J=J, DI=DI, DF=DF, IH=IH, RQ=RQ, D=D, f=f, status=status)
    det['RT_HV'] = RT_hv
    s = ghp_mod.sigma_w(RT_hv) if sigma == 'linear' else ghp_mod.sigma_w_flat400(RT_hv)
    return s, det

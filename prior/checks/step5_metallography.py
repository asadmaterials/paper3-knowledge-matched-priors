"""SPEC section 3, steps 4(b) and 5: the "not applicable" test and the metallography check (DECISION_LOG entry 24).

Inputs only (data/processed/nims_inputs.csv: composition, quench code, grade). For each of the 120 confirmatory
structural steels, at the test surface r = 4 mm:
  D_I (A255 Table 11), J (Totten Figs. 5.49 and 5.50, zero rule of entry 24), DF (Table 15, linear in J),
  IH and the 50 % martensite hardness M50 (A255 Table 7), RQ = IH / DF.
Reported as found (no pass/fail; disagreement changes no rule):
  step 4(b): whether every steel is fully hardened (DF = 1.00), in which case the rule changes nothing;
  step 5: per flag, the 2 x 2 counts against the named set (S35C, S45C, SMn438/443; NRIM SR-93-02 section 2.2):
    primary flag RQ < M50; beside it, "not fully hardened" (DF > 1);
    and the AUC of RQ/IH for separating the named steels (low RQ/IH) from the other 78, with a steel-level
    bootstrap 95 % interval (seed 20261214, 10,000 resamples).
  Computed at the primary inputs (midpoint bar, central H) and at the two Gate A bounds
  (slow: low H with the largest bar; fast: high H with the smallest bar).
Usage: python -I prior/checks/step5_metallography.py [OUT_CSV]   (per-steel table; keep it out of git)
"""
import os, sys
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import a255, refs
import hardenability as hd

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
NAMED = {'S35C', 'S45C', 'SMn438/443'}
COLS = ['steel_id', 'route', 'grade', 'confirmatory', 'THQCr', 'C', 'Si', 'Mn', 'Ni', 'Cr', 'Cu', 'Mo']
SEED, NBOOT = 20261214, 10_000

def auc(score_named, score_other):
    """P(named steel has lower RQ/IH than another steel), ties counted half."""
    a = np.asarray(score_named)[:, None]; b = np.asarray(score_other)[None, :]
    return float(((a < b).sum() + 0.5 * (a == b).sum()) / (a.size * b.size))

def main(out_csv=None):
    d = pd.read_csv(os.path.join(ROOT, 'data', 'processed', 'nims_inputs.csv'), usecols=COLS)
    s = d[(d.route == 'QT') & d.confirmatory].drop_duplicates('steel_id').reset_index(drop=True)
    assert len(s) == 120 and set(s.grade) <= set(hd.BAR_RANGE_MM)
    t7 = refs.a255_table7()
    s['named'] = s.grade.isin(NAMED)
    s['DI_in'] = [a255.di_inch(r) for r in s.to_dict('records')]
    s['IH'] = [t7[f'{c:.2f}'][0] for c in s.C]
    s['M50'] = [t7[f'{c:.2f}'][1] for c in s.C]
    cases = {}
    for case in ('primary', 'slow', 'fast'):
        J, DF = [], []
        for r in s.itertuples():
            lo_b, hi_b = hd.BAR_RANGE_MM[r.grade]
            hl, hc, hh = hd.H_RANGE[r.THQCr]
            H, bar = {'primary': (hc, (lo_b + hi_b) / 2), 'slow': (hl, hi_b), 'fast': (hh, lo_b)}[case]
            j = hd.j_test_surface(H, bar)[0]
            J.append(j); DF.append(a255.df_inch_interp(j, r.DI_in))
        s[f'J_{case}'] = J; s[f'DF_{case}'] = DF
        s[f'RQ_{case}'] = s.IH / s[f'DF_{case}']
        s[f'ratio_{case}'] = 1 / s[f'DF_{case}']
        cases[case] = s
    rng = np.random.default_rng(SEED)
    print('step 4(b): not applicable if every steel is fully hardened (DF = 1.00)')
    for case in ('primary', 'slow', 'fast'):
        nfh = int((s[f'DF_{case}'] > 1 + 1e-12).sum())
        print(f'  {case}: {nfh} of 120 steels not fully hardened ->', 'rule applies' if nfh else 'NOT APPLICABLE (4b)')
    print('step 5 (named = S35C, S45C, SMn438/443: 42 steels; other: 78)')
    for case in ('primary', 'slow', 'fast'):
        print(f'  [{case}]  J at test surface {s[f"J_{case}"].min():.2f} to {s[f"J_{case}"].max():.2f} sixteenths')
        for name, flag in (('RQ < M50 (primary flag)', s[f'RQ_{case}'] < s.M50),
                           ('not fully hardened (DF > 1)', s[f'DF_{case}'] > 1 + 1e-12)):
            tp = int((flag & s.named).sum()); fp = int((flag & ~s.named).sum())
            fn = int((~flag & s.named).sum()); tn = int((~flag & ~s.named).sum())
            print(f'    {name:30s} flagged named {tp:2d}, flagged other {fp:2d}, unflagged named {fn:2d}, unflagged other {tn:2d}')
            if case == 'primary':
                print('      flagged by grade:', dict(s[flag].grade.value_counts().sort_index()))
        x = s[f'ratio_{case}'].to_numpy(); m = s.named.to_numpy()
        a = auc(x[m], x[~m])
        bs = []
        for _ in range(NBOOT):
            i = rng.integers(0, len(s), len(s))
            xi, mi = x[i], m[i]
            bs.append(auc(xi[mi], xi[~mi]))
        lo, hi = np.percentile(bs, [2.5, 97.5])
        print(f'    AUC of RQ/IH (named lower) {a:.3f}, 95 % steel-level bootstrap [{lo:.3f}, {hi:.3f}]')
    by = s.groupby('grade').agg(n=('steel_id', 'size'), DI=('DI_in', 'median'), J=('J_primary', 'median'),
                                RQ_IH=('ratio_primary', 'median'), M50_IH=('M50', 'median'))
    by['M50_IH'] = (s.M50 / s.IH).groupby(s.grade).median()
    print('  medians by grade (primary):'); print(by.round(3).to_string())
    if out_csv:
        s.to_csv(out_csv, index=False)

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else None)

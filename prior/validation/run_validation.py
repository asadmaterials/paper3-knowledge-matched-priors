"""Non-NIMS tempering validation of step 1 (GHP) on the rows that passed screening (SPEC 8.1; entries 29 and 30).

Usage: python -I prior/validation/run_validation.py "PATH/IMMI Tempered Martensitic Steel DATASET.csv"
The Murdoch et al. (2023) file stays local (no licence stated). Only Athavale's rows passed the source checks.
Compositions are Athavale's Table 1 (measured by optical emission); hardness is Murdoch's HV, which is the tempered
J1 Rockwell C hardness converted by E140 (entry 30, spot-check). Error = GHP prediction - measured, HV.
"""
import os, sys
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import ghp

SEED, NBOOT = 20261214, 10_000
TABLE1 = {  # Athavale dissertation, Paper I, Table 1 (mass %)
    'SAE 1045': dict(C=0.46, Mn=0.74, Si=0.19, P=0.021, Cr=0.11, Ni=0.058, Mo=0.007, Cu=0.16),
    'SAE 8620': dict(C=0.21, Mn=0.73, Si=0.20, P=0.006, Cr=0.44, Ni=0.44, Mo=0.17, Cu=0.19),
    'SAE 4130': dict(C=0.29, Mn=0.51, Si=0.24, P=0.023, Cr=0.86, Ni=0.15, Mo=0.18, Cu=0.14),
    'SAE 4142': dict(C=0.39, Mn=0.87, Si=0.25, P=0.008, Cr=0.86, Ni=0.085, Mo=0.14, Cu=0.16),
    'SAE 5160': dict(C=0.55, Mn=0.75, Si=0.23, P=0.011, Cr=0.65, Ni=0.085, Mo=0.022, Cu=0.19)}
STRICT = {'SAE 1045', 'SAE 8620'}  # inside GHP Table I; the others exceed GHP's tested Cr (0.63 %)

def main(path):
    d = pd.read_csv(path)
    a = d[(d.dataset == 'Athavale') & (d['Time [s]'] == 3600)].copy()
    a['T_C'] = a['T [K]'] - 273.15
    a = a[a.T_C.between(371, 704.5)].copy()
    by_c = {v['C']: k for k, v in TABLE1.items()}
    a['steel'] = a.C.map(by_c)
    for s, g in a.groupby('steel'):
        for k, v in TABLE1[s].items():
            if k in g.columns:  # the file has no P column; GHP uses Table 1's P
                assert abs(g[k].iloc[0] - v) <= 0.005, (s, k)
    G = ghp.GHP()
    for rule in 'HE':
        a[f'pred_{rule}'] = [G.hv(TABLE1[s], t, rule)[0] for s, t in zip(a.steel, a.T_C)]
    a['meas'] = a['Hardness [HV]']
    a['group'] = np.where(a.steel.isin(STRICT), 'strict', 'beyond')
    for grp in ('strict', 'beyond'):
        g = a[a.group == grp]
        for rule in 'HE':
            e = g[f'pred_{rule}'] - g.meas
            rng = np.random.default_rng(SEED)
            steels = g.steel.unique(); parts = {k: x for k, x in g.groupby('steel')}
            bs = []
            for _ in range(NBOOT):
                b = pd.concat([parts[k] for k in rng.choice(steels, len(steels))])
                bs.append(float((b[f'pred_{rule}'] - b.meas).mean()))
            lo, hi = np.percentile(bs, [2.5, 97.5])
            print(f'{grp:7s} rule {rule}: n {len(g)}, alloys {len(steels)}, mean signed error {e.mean():+.1f} HV '
                  f'[{lo:+.1f}, {hi:+.1f}], MAE {e.abs().mean():.1f}, RMSE {np.sqrt((e ** 2).mean()):.1f}')
        sub = g[g.T_C >= 537.5]; e = sub.pred_H - sub.meas
        print(f'   538 to 704 C, rule H: n {len(sub)}, mean signed error {e.mean():+.1f}, MAE {e.abs().mean():.1f}')
        for s, x in g.groupby('steel'):
            e = x.pred_H - x.meas
            print(f'   {s}: n {len(x)}, mean signed error {e.mean():+.1f}, MAE {e.abs().mean():.1f}, '
                  f'rho {spearmanr(x.pred_H, x.meas).statistic:.2f}')
    print(f'Spearman rho within the source (all rows, rule H): {spearmanr(a.pred_H, a.meas).statistic:.3f}')

if __name__ == '__main__':
    main(sys.argv[1])

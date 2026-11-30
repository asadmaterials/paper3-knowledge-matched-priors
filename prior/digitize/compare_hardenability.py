"""Compare pass A with pass C for the hardenability charts (DECISION_LOG entries 18 and 19).

Usage: python -I prior/digitize/compare_hardenability.py PASS_A_DIR PASS_C_DIR TOTTEN_PDF ASM_TABLE12_TXT OUT
  PASS_A_DIR: prior/digitized/pass_asad_hardenability   PASS_C_DIR: prior/digitized/pass_claude
  TOTTEN_PDF: the 4-page Totten excerpt (vector charts)  ASM_TABLE12_TXT: `pdftotext -layout` of ASM Handbook Vol. 4
Differences are pass A minus pass C (or the named source minus another). Lamont: Jominy distance in mm at
bar diameters 19, 20, 21, 22 and 23 mm; Table 12: bar diameter in inches at Table 12's own 1/16 in. distances,
over the first inch (the range our bars use) and over the full 2 in.
"""
import os, sys, csv, glob, re
import numpy as np
A_DIR, C_DIR, PDF, ASM, OUT = sys.argv[1:6]
sys.argv = [sys.argv[0], PDF, OUT]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lamont_vector as lv
os.makedirs(OUT, exist_ok=True)
INF = float('inf')

def rd(p):
    return np.array(sorted([list(map(float, x)) for x in csv.reader(open(p)) if x and not x[0].startswith('#')]))
def rows(p):
    return [r for r in csv.reader(open(p)) if r and not r[0].startswith('#')]
def j_at_d(J, D, d):
    o = np.argsort(D)
    return float(np.interp(d, D[o], J[o])) if D.min() <= d <= D.max() else np.nan
def d_at_j(J, D, j):
    o = np.argsort(J)
    return float(np.interp(j, J[o], D[o])) if J.min() <= j <= J.max() else np.nan

out = []
# --- f lines
F = rows(f'{C_DIR}/crafts_lamont_f.csv')[1:]
lines = {(r[0], int(r[1])): (float(r[2]), float(r[3])) for r in F}
for src, tag in (('Paper II Fig. 3', 'PaperII_Fig3'), ('Paper I Fig. 5', 'PaperI_Fig5')):
    for T in range(400, 1301, 100):
        a = rd(f'{A_DIR}/passA_{tag}_f_{T}F.csv'); s, b = lines[(src, T)]
        d = a[:, 1] - (s * a[:, 0] + b)
        out.append(('f', src, T, '', len(d), round(float(np.abs(d).max()), 4), round(float(d.mean()), 4), 'f units'))
# --- D curves
D = rows(f'{C_DIR}/crafts_lamont_D.csv')[1:]
curves = {}
for r in D: curves.setdefault(r[0], []).append((float(r[2]), float(r[3])))
for name, fn in (('original (Paper I Fig. 4)', 'PaperI_Fig4_D_original'), ('original (Paper I Fig. 9)', 'PaperI_Fig9_D_original'),
                 ('corrected (Paper I Fig. 9)', 'PaperI_Fig9_D_corrected')):
    a = rd(f'{A_DIR}/passA_{fn}.csv'); v = np.array(curves[name])
    d = a[:, 1] - np.interp(a[:, 0], v[:, 0], v[:, 1])
    out.append(('D', name, '', '', len(d), round(float(np.abs(d).max()), 3), round(float(d.mean()), 3), 'HRC'))
# --- Lamont: Fig. 41 (pass A) minus Totten (pass C) at 19 to 23 mm bars
tot = lv.curves()
for rR, tag in ((0.0, 'fig41a_rR0'), (0.5, 'fig41b_rR05')):
    for Hs in ('0.20', '0.35', '0.50', '0.70', '1.0', '1.5', '2.0'):
        a = rd(f'{A_DIR}/passA_{tag}_H{Hs}.csv'); Ja, Da = a[:, 0] / 25.4, a[:, 1]
        Jc, Dc, _ = tot[(rR, float(Hs))]
        diffs = [(j_at_d(Ja, Da, dmm / 25.4) - j_at_d(Jc, Dc, dmm / 25.4)) * 25.4 for dmm in (19, 20, 21, 22, 23)]
        ok = [x for x in diffs if x == x]
        out.append(('Lamont J at 19-23 mm', f'Fig. 41 minus Totten, r/R = {rR}', '', Hs, len(ok),
                    round(float(max(ok, key=abs)), 2) if ok else '', round(float(np.mean(ok)), 2) if ok else '',
                    'mm of J; pass A starts at D = %.2f in. (J = %.1f mm)' % (Da[np.argmin(Ja)], Ja.min() * 25.4)))
# --- Table 12 (centre): bar diameter at Table 12's distances
t = open(ASM).read().splitlines(); n = [i for i, l in enumerate(t) if 'Table 12 Effect of end-quench distance' in l][0]
T12 = []
for l in t[n:n + 200]:
    fl = [float(x) for x in re.findall(r'\d+\.\d+', l)]
    if len(fl) >= 6 and len(T12) < 32: T12.append(fl[-6:])
T12 = np.array(T12); J12 = (np.arange(len(T12)) + 1) / 16
cols = {0.25: 0, 0.45: 1, 1.0: 2, 1.5: 3, 2.0: 4, INF: 5}
for H, Hs in ((1.0, '1.0'), (1.5, '1.5'), (2.0, '2.0'), (INF, 'inf')):
    a = rd(f'{A_DIR}/passA_fig41a_rR0_H{Hs}.csv'); Ja, Da = a[:, 0] / 25.4, a[:, 1]
    Jc, Dc, _ = tot[(0.0, H)]
    for lab, (JJ, DD) in (('Fig. 41 minus Table 12', (Ja, Da)), ('Totten minus Table 12', (Jc, Dc))):
        for nrow, rng in ((16, 'J 1/16 to 1 in.'), (32, 'J 1/16 to 2 in.')):
            d = [d_at_j(JJ, DD, j) - v for j, v in zip(J12[:nrow], T12[:nrow, cols[H]])]; d = [x for x in d if x == x]
            out.append(('Table 12 check (centre)', lab, '', Hs, len(d), round(float(max(d, key=abs)), 3), round(float(np.mean(d)), 3),
                        f'in. of bar diameter at Table 12 distances, {rng}'))
with open(f'{OUT}/hardenability_passA_vs_passC.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['quantity', 'comparison', 'T_F', 'H', 'n', 'largest_diff', 'mean_diff', 'units_note']); w.writerows(out)
for r in out: print(r)

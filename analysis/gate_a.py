"""Gate A (SPEC section 8.3 to 8.5; DECISION_LOG entries 21 and 26).

Two modes:
  synthetic  targets drawn by synthetic_targets() from the inputs and random noise, never from NIMS fatigue values.
             Used to test and freeze this script. Default.
  real       reads data/processed/nims_targets.csv. Runs only if (entry 27): the hash computed at run time equals
             the value committed in analysis/gate_a.frozen; git reports no uncommitted change to any hashed file;
             and --nboot is the pre-stated 10,000. The output prints the commit SHA and library versions.
Only Gate A statistics are printed; no target value is printed or saved.

Quantities, on the 360-row confirmatory pool (and reported on the 378-row secondary pool):
  overall Spearman rho of the unfitted prior with fatigue;
  paired steel-level bootstrap of rho_prior - rho(-TT), same rows;
  within-TT rho for the 100-steel cohort (mean of rho at 550, 600, 650 C), and for the 20-steel cohort
  (mean over 580, 630, 680 C; reported, not gating); subgroups Cr <= 0.5 and > 0.5 in the 100-steel cohort (not gating).
  Intervals: 95 % percentile bootstrap resampling steels, 10,000 resamples, each statistic with a fresh
  numpy default_rng(20261214), so every combination sees the same resamples.
Robustness combinations (entry 27): rule H or E x water end (slow or fast) x oil end (slow or fast) = 8; each
medium's bar-range end stays paired with its H end (entry 24). Decision: the least favourable outcome over all
combinations (entry 27): GO only if every combination meets all GO criteria (overall rho >= 0.4; lower bound of
rho_prior - rho(-TT) > 0; 100-steel within-TT rho >= 0.2 with lower bound > 0); Reframe if overall rho < 0.2
under any combination; otherwise Adjust.
"""
import argparse, hashlib, json, os, subprocess, sys
import numpy as np
import pandas as pd
from scipy.stats import rankdata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
sys.path.insert(0, os.path.join(ROOT, 'prior'))
import codified  # noqa: E402

SEED, NBOOT = 20261214, 10_000
COMBOS = [(rule, w, o) for rule in ('H', 'E') for w in ('slow', 'fast') for o in ('slow', 'fast')]  # (rule, water, oil)
INPUT_COLS = ['row_id', 'steel_id', 'route', 'grade', 'confirmatory', 'C', 'Si', 'Mn', 'P', 'Ni', 'Cr', 'Cu',
              'Mo', 'TT', 'THQCr']
FROZEN_FILE = os.path.join(HERE, 'gate_a.frozen')
FROZEN_FILES = ['analysis/gate_a.py', 'data/clean_nims.py', 'data/sentinels.py', 'prior/codified.py', 'prior/ghp.py', 'prior/hardenability.py', 'prior/a255.py',
                'prior/refs.py', 'prior/digitized/combined/ghp1977_fig7_combined.csv',
                'prior/digitized/combined/ghp1977_figs11-17_combined.csv',
                'prior/digitized/combined/ghp1977_figs11-17_combined_ends.csv',
                'prior/digitized/pass_claude/crafts_lamont_D.csv', 'prior/digitized/pass_claude/crafts_lamont_f.csv',
                'prior/digitized/pass_claude/lamont_rR0_rR05.csv']

def inputs_digest():
    """SHA-256 of the inputs file's values (read as numbers, floats rounded to 9 significant digits, sorted by
    row_id), not its bytes, so the same data written by another pandas version gives the same digest."""
    d = pd.read_csv(os.path.join(ROOT, 'data', 'processed', 'nims_inputs.csv')).sort_values('row_id')
    rows = [[f'{v:.9g}' if isinstance(v, float) else str(v) for v in r] for r in d.itertuples(index=False)]
    return hashlib.sha256(json.dumps([list(d.columns), rows]).encode()).hexdigest()

def hashed_files():
    return FROZEN_FILES + sorted(os.path.relpath(os.path.join(dp, f), ROOT)
                                 for dp, _, fs in os.walk(os.path.join(ROOT, 'prior', 'digitized', 'pass_asad_hardenability'))
                                 for f in fs)

def code_hash():
    """SHA-256 over the Gate A script, the cleaning code, the prior's code, every digitized input it reads and the
    values of the local inputs file. The A255 and ASM table values are covered by the checksums in prior/refs.py."""
    h = hashlib.sha256()
    for f in hashed_files():
        h.update(f.encode()); h.update(open(os.path.join(ROOT, f), 'rb').read())
    h.update(b'nims_inputs.csv values'); h.update(inputs_digest().encode())
    return h.hexdigest()

def git(*args):
    return subprocess.run(['git', '-C', ROOT, *args], capture_output=True, text=True)

# ------------------------------------------------------------------ statistics

def spearman(x, y):
    """Spearman rho with average ranks for ties (Pearson correlation of the ranks)."""
    rx, ry = rankdata(x), rankdata(y)
    rx = rx - rx.mean(); ry = ry - ry.mean()
    den = np.sqrt((rx * rx).sum() * (ry * ry).sum())
    return float((rx * ry).sum() / den) if den > 0 else float('nan')

def matrices(df, s):
    """Steels x 3 arrays (rows sorted by TT within each steel): score, target, TT. Every confirmatory steel has
    exactly three rows, one per tempering temperature of its cohort."""
    g = df.sort_values(['steel_id', 'TT'])
    n = g.steel_id.nunique()
    assert len(g) == 3 * n and (g.groupby('steel_id').size() == 3).all()
    return (g[s].to_numpy().reshape(n, 3), g.y.to_numpy().reshape(n, 3), g.TT.to_numpy().reshape(n, 3))

def within_tt(S, Y):
    """Mean over the three TT columns of the across-steel Spearman rho (cohort matrices, columns = TT)."""
    return float(np.mean([spearman(S[:, k], Y[:, k]) for k in range(3)]))

def boot(stat, n, nboot=NBOOT):
    """Percentile 95 % interval of stat(index array of resampled steels); fresh rng(SEED) per statistic."""
    rng = np.random.default_rng(SEED)
    vals = [stat(rng.integers(0, n, n)) for _ in range(nboot)]
    return tuple(float(v) for v in np.nanpercentile(vals, [2.5, 97.5]))

# ------------------------------------------------------------------ data

def load_inputs():
    d = pd.read_csv(os.path.join(ROOT, 'data', 'processed', 'nims_inputs.csv'), usecols=INPUT_COLS)
    q = d[d.route == 'QT'].copy()
    assert len(q) == 378 and q.confirmatory.sum() == 360
    return q

def add_priors(q):
    rows = q.to_dict('records')
    for rule in ('H', 'E'):
        q[f's_{rule}_primary'] = [codified.score(r, rule=rule)[0] for r in rows]
        for w in ('slow', 'fast'):
            for o in ('slow', 'fast'):
                q[f's_{rule}_{w}_{o}'] = [codified.score(r, rule=rule, case={24: w, 8: o})[0] for r in rows]
    q['s_negTT'] = -q.TT
    q['s_C700'] = q.C * (700 - q.TT)
    return q

def synthetic_targets(q, kind, seed=1):
    """Targets for testing only; built from inputs and noise, never from NIMS fatigue values.
    kind: 'prior' (driven by the primary prior plus steel effects and noise), 'tt' (by -TT only), 'noise'."""
    rng = np.random.default_rng(seed)
    steel_eff = {k: rng.normal(0, 15) for k in q.steel_id.unique()}
    e = np.array([steel_eff[k] for k in q.steel_id]) + rng.normal(0, 10, len(q))
    if kind == 'prior':
        return 0.9 * q['s_H_primary'].to_numpy() + e
    if kind == 'tt':
        return -1.5 * q.TT.to_numpy() + e
    if kind == 'noise':
        return 500 + 40 * rng.normal(size=len(q))
    raise ValueError(kind)

def load_real_targets(q):
    t = pd.read_csv(os.path.join(ROOT, 'data', 'processed', 'nims_targets.csv'))
    m = q[['row_id', 'steel_id']].merge(t, on=['row_id', 'steel_id'], how='left', validate='one_to_one')
    assert m.Fatigue.notna().all() and (m.row_id.to_numpy() == q.row_id.to_numpy()).all()
    return m.Fatigue.to_numpy()

# ------------------------------------------------------------------ gate

def cohorts(df):
    tts = df.groupby('steel_id').TT.apply(lambda s: tuple(sorted(s)))
    c100 = set(tts[tts == (550, 600, 650)].index); c20 = set(tts[tts == (580, 630, 680)].index)
    return c100, c20

def evaluate(conf, s, nboot=NBOOT):
    c100, _ = cohorts(conf)
    S, Y, _ = matrices(conf, s)
    T, _, _ = matrices(conf, 's_negTT')
    rho = spearman(S.ravel(), Y.ravel())
    diff = rho - spearman(T.ravel(), Y.ravel())
    diff_ci = boot(lambda i: spearman(S[i].ravel(), Y[i].ravel()) - spearman(T[i].ravel(), Y[i].ravel()), len(S), nboot)
    S1, Y1, TT1 = matrices(conf[conf.steel_id.isin(c100)], s)
    assert (TT1 == np.array([550, 600, 650])).all()
    w = within_tt(S1, Y1)
    w_ci = boot(lambda i: within_tt(S1[i], Y1[i]), len(S1), nboot)
    go = rho >= 0.4 and diff_ci[0] > 0 and w >= 0.2 and w_ci[0] > 0
    return dict(rho=rho, diff=diff, diff_ci=diff_ci, within100=w, within100_ci=w_ci, go=go)

def decide(results):
    """Least favourable outcome over all combinations (entry 27): GO only if every combination is GO;
    Reframe if overall rho < 0.2 under any combination; otherwise Adjust."""
    if any(r['rho'] < 0.2 for r in results.values()):
        return 'Reframe'
    if all(r['go'] for r in results.values()):
        return 'GO'
    return 'Adjust'

def run(q, y, nboot=NBOOT, out=print):
    q = q.assign(y=y)
    conf = q[q.confirmatory]
    res = {c: evaluate(conf, f's_{c[0]}_{c[1]}_{c[2]}', nboot) for c in COMBOS}
    for c, r in res.items():
        out(f'  rule {c[0]}, water {c[1]:4s}, oil {c[2]:4s}: rho {r["rho"]:.3f}; rho - rho(-TT) {r["diff"]:+.3f} '
            f'[{r["diff_ci"][0]:+.3f}, {r["diff_ci"][1]:+.3f}]; within-TT (100) {r["within100"]:.3f} '
            f'[{r["within100_ci"][0]:.3f}, {r["within100_ci"][1]:.3f}]; GO {r["go"]}')
    dec = decide(res)
    out(f'  Gate A decision: {dec}')
    r = evaluate(conf, 's_H_primary', nboot)  # primary inputs (central H, midpoint bar): reported, not a GO combination
    out(f'  reported, primary inputs (rule H): rho {r["rho"]:.3f}; rho - rho(-TT) {r["diff"]:+.3f} '
        f'[{r["diff_ci"][0]:+.3f}, {r["diff_ci"][1]:+.3f}]; within-TT (100) {r["within100"]:.3f} '
        f'[{r["within100_ci"][0]:.3f}, {r["within100_ci"][1]:.3f}]; GO criteria met {r["go"]}')
    # reported, not gating
    c100, c20 = cohorts(conf)
    d100, d20 = conf[conf.steel_id.isin(c100)], conf[conf.steel_id.isin(c20)]
    p = 's_H_primary'
    W = lambda d: within_tt(*matrices(d, p)[:2])
    rep = {'primary rho': spearman(conf[p], conf.y), 'rho(-TT)': spearman(conf.s_negTT, conf.y),
           'rho(C(700-TT))': spearman(conf.s_C700, conf.y),
           'within-TT 100-steel, primary inputs': W(d100),
           'within-TT 20-steel (not gating)': W(d20),
           'within-TT 100, Cr <= 0.5 (not gating)': W(d100[d100.Cr <= 0.5]),
           'within-TT 100, Cr > 0.5 (not gating)': W(d100[d100.Cr > 0.5]),
           'secondary pool rho (378 rows)': spearman(q[p], q.y)}
    for k, v in rep.items():
        out(f'  {k}: {v:.3f}')
    return dec, res, rep

def versions():
    import scipy
    return f'Python {sys.version.split()[0]}, NumPy {np.__version__}, SciPy {scipy.__version__}, pandas {pd.__version__}'

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--hash', action='store_true')
    ap.add_argument('--synthetic', choices=['prior', 'tt', 'noise'], default='prior')
    ap.add_argument('--real', action='store_true')
    ap.add_argument('--nboot', type=int, default=NBOOT)
    a = ap.parse_args()
    h = code_hash()
    if a.hash:
        print(h); return
    if a.real:
        frozen = open(FROZEN_FILE).read().split()[0] if os.path.exists(FROZEN_FILE) else ''
        if h != frozen:
            sys.exit(f'refused: code hash {h} does not equal the committed analysis/gate_a.frozen ({frozen or "missing"})')
        st = git('status', '--porcelain', '--', *hashed_files(), 'analysis/gate_a.frozen')
        if st.returncode != 0 or st.stdout.strip():
            sys.exit('refused: not a git checkout, or a hashed file has uncommitted changes:\n' + (st.stdout or st.stderr))
        if a.nboot != NBOOT:
            sys.exit('refused: the real run uses the pre-stated 10,000 resamples')
        commit = git('rev-parse', 'HEAD').stdout.strip()
        print(f'Gate A, REAL targets; code hash {h}; commit {commit}; {versions()}')
        q = add_priors(load_inputs())
        run(q, load_real_targets(q))
    else:
        print(f'Gate A, SYNTHETIC targets ({a.synthetic}); code hash {h}; {versions()}')
        q = add_priors(load_inputs())
        run(q, synthetic_targets(q, a.synthetic), a.nboot)

if __name__ == '__main__':
    main()

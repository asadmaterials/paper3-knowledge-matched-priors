"""Tests for analysis/gate_a.py on synthetic targets only (no NIMS fatigue values)."""
import os, subprocess, sys
import numpy as np
import pytest
from scipy.stats import spearmanr
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import gate_a

ROOT = os.path.join(HERE, '..', '..')
have_inputs = os.path.exists(os.path.join(ROOT, 'data', 'processed', 'nims_inputs.csv'))
need = pytest.mark.skipif(not have_inputs, reason='no local inputs file')


def test_spearman_matches_scipy_with_ties():
    rng = np.random.default_rng(0)
    x = rng.integers(0, 5, 200).astype(float); y = x + rng.normal(0, 2, 200)
    assert abs(gate_a.spearman(x, y) - spearmanr(x, y).statistic) < 1e-12


def test_decide():
    g = dict(rho=0.5, go=True); a = dict(rho=0.5, go=False); low = dict(rho=0.1, go=False)
    # least favourable outcome over all combinations (entry 27)
    assert gate_a.decide({1: g, 2: g}) == 'GO'
    assert gate_a.decide({1: g, 2: a}) == 'Adjust'
    assert gate_a.decide({1: a, 2: a}) == 'Adjust'
    assert gate_a.decide({1: low, 2: low}) == 'Reframe'
    assert gate_a.decide({1: g, 2: low}) == 'Reframe'
    assert len(gate_a.COMBOS) == 8


def test_boot_reproducible():
    x = np.arange(50.0)
    f = lambda i: float(np.mean(x[i]))
    assert gate_a.boot(f, 50, 500) == gate_a.boot(f, 50, 500)


@need
@pytest.mark.parametrize('kind,expected', [('prior', 'GO'), ('tt', 'Adjust'), ('noise', 'Reframe')])
def test_synthetic_decisions(kind, expected):
    q = gate_a.add_priors(gate_a.load_inputs())
    dec, _, _ = gate_a.run(q, gate_a.synthetic_targets(q, kind), nboot=300, out=lambda *a: None)
    assert dec == expected


@need
def test_real_mode_refused_unless_frozen_hash_matches():
    # Refused before the targets file is opened: here gate_a.frozen is absent or holds another hash.
    if os.path.exists(gate_a.FROZEN_FILE) and open(gate_a.FROZEN_FILE).read().split()[0] == gate_a.code_hash():
        pytest.skip('frozen hash matches this checkout; the refusal path is not exercised after the freeze')
    p = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'analysis', 'gate_a.py'), '--real'],
                       capture_output=True, text=True)
    assert p.returncode != 0 and 'refused' in p.stderr


@need
def test_inputs_digest_ignores_float_formatting(tmp_path, monkeypatch):
    import pandas as pd
    src = pd.read_csv(os.path.join(ROOT, 'data', 'processed', 'nims_inputs.csv'))
    a = gate_a.inputs_digest()
    d = tmp_path / 'data' / 'processed'; d.mkdir(parents=True)
    src.sample(frac=1, random_state=0).to_csv(d / 'nims_inputs.csv', index=False, float_format='%.12g')
    monkeypatch.setattr(gate_a, 'ROOT', str(tmp_path))
    assert gate_a.inputs_digest() == a

"""Unit tests for prior/codified.py; synthetic rows only (no NIMS data)."""
import os, sys, pytest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import codified, ghp, refs

need = pytest.mark.skipif(not os.path.exists(os.path.join(refs.REFS, 'astm_a255_10.txt')), reason='no A255 extract')
BASE = dict(C=0.40, Si=0.25, Mn=0.75, P=0.015, Ni=0.05, Cr=1.0, Cu=0.10, Mo=0.20, TT=600, THQCr=8)

@need
def test_reduces_to_ghp_when_fully_hardened():
    row = dict(BASE, Ni=1.8, Cr=0.8, Mo=0.20, Mn=0.75, grade='SNCM439')   # high D_I: DF = 1.00
    s, d = codified.score(row)
    assert d['status'] == 'fully hardened' and d['DF'] == 1.0
    assert s == ghp.sigma_w(d['Q_HV'])

@need
def test_hybrid_never_raises_hardness():
    for C, Mn, grade, q in ((0.35, 0.75, 'S35C', 24), (0.45, 0.75, 'S45C', 24), (0.40, 1.5, 'SMn438/443', 8)):
        for TT in (550, 600, 650, 680):
            for case in ('primary', 'slow', 'fast'):
                row = dict(BASE, C=C, Mn=Mn, Cr=0.1, Mo=0.0, Ni=0.05, TT=TT, THQCr=q, grade=grade)
                s, d = codified.score(row, case=case)
                assert d['RT_HV'] <= d['Q_HV'] + 1e-9
                assert d['status'] in ('fully hardened', 'hybrid', 'not applicable (below HRC 20)')

@need
def test_spring_steel_not_applicable():
    s, d = codified.score(dict(BASE, C=0.55, Si=1.5, TT=480, grade='SUP7'))
    assert d['status'].startswith('not applicable (4a') and d['RT_HV'] == d['Q_HV']

@need
def test_slower_case_never_harder():
    row = dict(BASE, C=0.45, Cr=0.1, Mo=0.0, grade='S45C', THQCr=24, TT=600)
    a = codified.score(row, case='slow')[0]; b = codified.score(row, case='primary')[0]; c = codified.score(row, case='fast')[0]
    assert a <= b <= c

@need
def test_case_per_medium():
    water = dict(BASE, C=0.45, Cr=0.1, Mo=0.0, grade='S45C', THQCr=24)
    oil = dict(BASE, C=0.40, Mn=1.5, Cr=0.1, Mo=0.0, grade='SMn438/443', THQCr=8)
    mix = {24: 'slow', 8: 'fast'}
    assert codified.score(water, case=mix) == codified.score(water, case='slow')
    assert codified.score(oil, case=mix) == codified.score(oil, case='fast')

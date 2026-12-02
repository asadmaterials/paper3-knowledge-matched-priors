"""Tests for prior/refs.py; skipped when the local extracts in refs/ are absent (they are not in git)."""
import os, sys, pytest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import refs

need_a255 = pytest.mark.skipif(not os.path.exists(os.path.join(refs.REFS, 'astm_a255_10.txt')), reason='no A255 extract')
need_asm = pytest.mark.skipif(not os.path.exists(os.path.join(refs.REFS, 'asm_vol4.txt')), reason='no ASM Vol. 4 extract')

@need_a255
def test_table7_worked_example():
    t = refs.a255_table7()                      # also verifies the stored checksum
    assert refs.ih_hrc(0.22, t) == 45           # A255-10 section 10.5.1
    with pytest.raises(ValueError):
        refs.ih_hrc(0.225, t)

@need_asm
def test_table12_shape():
    J, d = refs.asm_table12()                   # also verifies the stored checksum
    assert J[0] == 1 and J[-1] == 32 and len(d) == 6

def test_checksum_mismatch_raises():
    with pytest.raises(RuntimeError):
        refs._check({'a': 1}, '0' * 64, 'dummy')

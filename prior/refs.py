"""Printed tables the prior needs but the repo does not reproduce (DECISION_LOG entry 21).

The tables are read at run time from local text extracts (`pdftotext -layout`) of the user's own copies:
  refs/astm_a255_10.txt  ASTM A255-10 (reapproved 2018), Table 7 (IH and 50 % martensite hardness, HRC)
  refs/asm_vol4.txt      ASM Handbook Vol. 4 (1991), "Quenching of Steel", Table 12 (bar diameter at the
                         centre against end-quench distance, for H = 0.25, 0.45, 1.0, 1.5, 2.0 and infinity)
`refs/` is gitignored. After parsing, the values (not the raw text, whose layout depends on the
pdftotext version) are hashed and compared with the SHA-256 stored below; a mismatch raises, so a
differing extract fails loudly instead of silently changing the prior.
"""
import hashlib, json, math, os, re

REFS = os.environ.get('PAPER3_REFS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'refs'))
# Values parsed 2 Dec 2026 and checked against the PDFs the same day (DECISION_LOG entry 21): all values
# matched an independent parse by the reviewing chat; the checksums matched its own pdftotext 24.02 extracts.
SHA_A255_TABLE7 = 'e6a7092fe76ce1216ad641704ad9776eef7adf83cb0e8f1ea703bf2e387f995e'
SHA_ASM_TABLE12 = '5b2b3076318e6c865d2d860a3961629ee230204652f52a0ad3950c5a459a7cae'
INF = math.inf

def _sha(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()

def _check(obj, stored, name):
    h = _sha(obj)
    if stored is not None and h != stored:
        raise RuntimeError(f'{name}: parsed values do not match the stored checksum ({h} != {stored}). '
                           'Check the extract against the printed table (README, section "Reference tables").')
    return h

def a255_table7(path=None):
    """{%C (2 dp): (IH, M50)} in HRC, from ASTM A255-10 Table 7."""
    L = open(path or os.path.join(REFS, 'astm_a255_10.txt')).read().splitlines()
    i = next(k for k, l in enumerate(L) if 'TABLE 7 Carbon Content' in l)
    j = next(k for k in range(i + 1, len(L)) if 'TABLE 8 Jominy' in L[k])
    t = {}
    for l in L[i:j]:
        nums = re.findall(r'\d+\.\d\d|\b\d\d\b', l)
        if not nums or len(nums) % 3 or '.' not in nums[0]:
            continue
        for k in range(0, len(nums), 3):
            t[f'{float(nums[k]):.2f}'] = (int(nums[k + 1]), int(nums[k + 2]))
    if len(t) != 60 or min(t) != '0.10' or max(t) != '0.69':
        raise RuntimeError(f'A255 Table 7: parsed {len(t)} rows, {min(t)} to {max(t)}; expected 60, 0.10 to 0.69')
    _check(t, SHA_A255_TABLE7, 'A255 Table 7')
    return t

def asm_table12(path=None):
    """(J in 1/16 in. as a list 1..32, {H: list of bar diameters in in.}) from ASM Vol. 4 Table 12."""
    L = open(path or os.path.join(REFS, 'asm_vol4.txt')).read().splitlines()
    n = next(i for i, l in enumerate(L) if 'Table 12 Effect of end-quench distance' in l)
    rows = []
    for l in L[n:n + 200]:
        fl = [float(x) for x in re.findall(r'\d+\.\d+', l)]
        if len(fl) >= 6 and len(rows) < 32:
            rows.append(fl[-6:])
    if len(rows) != 32:
        raise RuntimeError(f'ASM Table 12: parsed {len(rows)} rows; expected 32')
    cols = (0.25, 0.45, 1.0, 1.5, 2.0, INF)
    d = {h: [r[k] for r in rows] for k, h in enumerate(cols)}
    for h, v in d.items():
        if any(b < a for a, b in zip(v, v[1:])):
            raise RuntimeError(f'ASM Table 12: column H={h} is not non-decreasing in J')
    _check({str(h): v for h, v in d.items()}, SHA_ASM_TABLE12, 'ASM Table 12')
    return list(range(1, 33)), d

def ih_hrc(c, table7=None):
    """IH (HRC) by direct lookup in A255 Table 7 at the steel's carbon content (0.01 % steps)."""
    t = table7 or a255_table7()
    key = f'{c:.2f}'
    if abs(c * 100 - round(c * 100)) > 1e-6 or key not in t:
        raise ValueError(f'C {c} is not a Table 7 row (0.10 to 0.69 in 0.01 steps)')
    return t[key][0]

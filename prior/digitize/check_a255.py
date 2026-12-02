"""Check the transcribed A255-10 equations (prior/a255.py) against the printed Tables 6, 7, 2 and 3.

Usage: python -I prior/digitize/check_a255.py A255_TXT OUT_DIR
  A255_TXT: `pdftotext -layout` of ASTM A255-10 (2018). The standard is not committed; this script reads
  the printed tables from the local text at run time and writes only the differences (DECISION_LOG entry 21).
"""
import csv, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import a255

TXT, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
L = open(TXT).read().splitlines()

def block(title, stop):
    i = next(k for k, l in enumerate(L) if title in l)
    j = next(k for k in range(i + 1, len(L)) if stop in L[k])
    return L[i:j]

rows = []
# --- Table 6: multiplying factors, columns % | C | Mn | Si | Ni | Cr | Mo | Cu | V | Zr ('...' = blank)
t6 = block('TABLE 6 Multiplying Factors, in.', 'TABLE 7 Carbon Content')
cols = ['C', 'Mn', 'Si', 'Ni', 'Cr', 'Mo', 'Cu', 'V', 'Zr']
fn = {'C': a255.mf_carbon_gs7, 'Mn': a255.mf_mn, 'Si': a255.mf_si, 'Ni': a255.mf_ni, 'Cr': a255.mf_cr,
      'Mo': a255.mf_mo, 'Cu': a255.mf_cu, 'V': a255.mf_v, 'Zr': a255.mf_zr}
n6 = 0
for l in t6:
    tok = l.split()
    if len(tok) < 2 or not re.fullmatch(r'\d\.\d\d', tok[0]):
        continue
    x = float(tok[0]); vals = tok[1:]
    # Rows past some columns' ends print fewer values; they are left-aligned, so map by column position.
    if len(vals) != len(cols):
        # Use character positions of the header row's columns.
        continue
    for c, v in zip(cols, vals):
        if v in ('...', '…'):
            continue
        try:
            calc = fn[c](x)
        except ValueError:
            continue
        nd = len(v.split('.')[1])
        rows.append(('Table 6', c, x, '', float(v), round(calc, nd), round(round(calc, nd) - float(v), nd)))
    n6 += 1

# --- Table 7: %C | IH | 50 % in three column groups
t7 = block('TABLE 7 Carbon Content', 'TABLE 8 Jominy')
for l in t7:
    nums = re.findall(r'\d+\.\d\d|\b\d\d\b', l)
    if len(nums) % 3 or not nums or '.' not in nums[0]:
        continue
    for k in range(0, len(nums), 3):
        x, ih, m50 = float(nums[k]), float(nums[k + 1]), float(nums[k + 2])
        rows.append(('Table 7', 'IH', x, '', ih, round(a255.ih_hrc(x)), round(a255.ih_hrc(x)) - ih))
        rows.append(('Table 7', 'M50', x, '', m50, round(a255.m50_hrc(x)), round(a255.m50_hrc(x)) - m50))

# --- Table 2 (in.) and Table 3 (mm): blank cells are at the right end of each row
def dftable(title, stop, positions, f, conv):
    t = block(title, stop)
    for l in t:
        tok = l.split()
        if len(tok) < 2:
            continue
        try:
            di = float(tok[0]); vals = [float(v) for v in tok[1:]]
        except ValueError:
            continue
        if len(vals) > len(positions):
            continue
        for p, v in zip(positions, vals):
            try:
                calc = f(p, conv(di))
            except ValueError:
                continue
            rows.append((title.split()[0] + ' ' + title.split()[1], 'DF', di, p, v, round(calc, 2), round(round(calc, 2) - v, 2)))

dftable('TABLE 2 Distance Hardness Dividing Factors for Non-Boron Steels, in.', 'TABLE 3 Distance',
        [2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 16, 18, 20, 24, 28, 32], a255.df_inch, lambda d: d)
dftable('TABLE 3 Distance Hardness Dividing Factors for Non-Boron Steels, mm', 'TABLE 4 Distance',
        [3.0, 5.0, 7.0, 9.0, 11.0, 13.0, 15.0, 20.0, 25.0, 30.0, 35.0, 40.0, 45.0, 50.0], a255.df_mm, lambda d: d)

with open(f'{OUT}/a255_equations_vs_tables.csv', 'w', newline='') as fh:
    fh.write('# ASTM A255-10 (2018): transcribed generating equations (prior/a255.py) minus the printed table value,\n'
             '# equation rounded to the table\'s printed precision. Differences only; the tables are not reproduced here.\n')
    w = csv.writer(fh); w.writerow(['table', 'quantity', 'x', 'J', 'diff'])
    w.writerows([(r[0], r[1], r[2], r[3], r[6]) for r in rows])
import collections
s = collections.defaultdict(list)
for r in rows:
    s[(r[0], r[1])].append(abs(r[6]))
for k, v in sorted(s.items()):
    print(k, 'n', len(v), 'max |diff|', max(v), 'n nonzero', sum(1 for x in v if x > 1e-9))

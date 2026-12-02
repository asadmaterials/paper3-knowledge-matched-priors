"""ASTM A255-10 (reapproved 2018) generating equations, transcribed for the codified prior.

Source: ASTM A255-10 (2018), Standard Test Methods for Determining Hardenability of Steel.
  Table 11: multiplying factors (generates Table 6), carbon at grain size 7.
  Table 12: initial hardness IH (100 % martensite) and 50 % martensite hardness, HRC, from %C (generates Table 7).
  Table 15: distance hardness dividing factors, non-boron steels, J in 1/16 in., DI in in. (generates Table 2).
  Table 16: the same in mm (generates Table 3).
Transcribed 2 Dec 2026 from the text layer of the PDF; checked against Tables 6, 7, 2 and 3 by
prior/digitize/check_a255.py (DECISION_LOG entry 21). Coefficients are as printed; nothing is refitted.
Upper limits are the "to ... incl" limits printed in Table 11; above them a ValueError is raised.
"""
import math

# ---------------------------------------------------------------- Table 11 (multiplying factors)

def mf_carbon_gs7(c):
    """Carbon multiplying factor, grain size 7 (Table 11)."""
    if c < 0:
        raise ValueError('negative C')
    if c <= 0.39:
        return 0.54 * c
    if c <= 0.55:
        return 0.171 + 0.001 * c + 0.265 * c ** 2
    if c <= 0.65:
        return 0.115 + 0.268 * c - 0.038 * c ** 2
    if c <= 0.75:
        return 0.143 + 0.2 * c
    if c <= 0.90:
        return 0.062 + 0.409 * c - 0.135 * c ** 2
    raise ValueError(f'C {c} above 0.90 (Table 11)')

def mf_mn(x):
    if x <= 1.20:
        return 3.3333 * x + 1.00
    if x <= 1.95:
        return 5.10 * x - 1.12
    raise ValueError(f'Mn {x} above 1.95')

def mf_si(x):
    if x > 2.00:
        raise ValueError(f'Si {x} above 2.00')
    return 1.00 + 0.7 * x

def mf_ni(x):
    if x <= 1.50:
        return 1.00 + 0.363 * x
    if x <= 3.5:
        return 0.3211 + 1.4501 * x - 0.6119 * x ** 2 + 0.1253 * x ** 3
    raise ValueError(f'Ni {x} above 3.5')

def mf_cr(x):
    if x > 2.50:
        raise ValueError(f'Cr {x} above 2.50')
    return 1.00 + 2.16 * x

def mf_mo(x):
    if x > 0.55:
        raise ValueError(f'Mo {x} above 0.55')
    return 1.00 + 3.00 * x

def mf_cu(x):
    if x > 0.55:
        raise ValueError(f'Cu {x} above 0.55')
    return 1.00 + 0.365 * x

def mf_v(x):
    if x > 0.20:
        raise ValueError(f'V {x} above 0.20')
    return 1.00 + 1.73 * x

def mf_zr(x):
    if x > 0.25:
        raise ValueError(f'Zr {x} above 0.25')
    return 1.00 + 2.5 * x

# The SPEC's D_I uses C, Mn, Si, Ni, Cr, Mo and Cu (SPEC section 3, hardenability rule step 1).
ELEMENTS = {'Mn': mf_mn, 'Si': mf_si, 'Ni': mf_ni, 'Cr': mf_cr, 'Mo': mf_mo, 'Cu': mf_cu}

def di_inch(comp):
    """Ideal critical diameter D_I in inches: product of the multiplying factors (section 10).
    comp: dict with C and the ELEMENTS keys in wt%; a missing element counts as 0 (factor 1)."""
    d = mf_carbon_gs7(comp['C'])
    for el, f in ELEMENTS.items():
        d *= f(comp.get(el, 0.0))
    return d

# ---------------------------------------------------------------- Table 12 (IH and 50 % martensite)

def ih_hrc(c):
    """Initial hardness (100 % martensite), HRC, from %C (Table 12)."""
    x = c
    return 33.087 + 50.723 * x + 33.662 * x ** 2 - 2.7048 * x ** 3 - 107.02 * x ** 4 + 43.523 * x ** 5

def m50_hrc(c):
    """50 % martensite hardness, HRC, from %C (Table 12)."""
    x = c
    return 21.93 + 27.153 * x + 226.89 * x ** 2 - 717.17 * x ** 3 + 958.62 * x ** 4 - 491.25 * x ** 5

# ---------------------------------------------------------------- Table 15 (dividing factors, in.)
# J in 1/16 in. -> (DI limit in in. above which DF = 1.00, or None; coefficients a0..a5 in DI)
DF_INCH = {
    2:  (2.1, (4.68961, -11.00832, 13.83314, -8.80283, 2.78698, -0.34880)),
    3:  (3.1, (2.34904, -0.28254, -1.42995, 1.16697, -0.33813, 0.03403)),
    4:  (4.1, (5.66795, -6.14648, 3.52874, -1.06026, 0.16301, -0.01015)),
    5:  (4.4, (4.52902, -2.90739, 0.986508, -0.163586, 0.012095, -0.000257202)),
    6:  (5.0, (4.39436, -2.16072, 0.56027, -0.08145, 0.00840, -0.000530827)),
    7:  (5.3, (4.15002, -1.43154, 0.00235893, 0.112947, -0.0237546, 0.00150903)),
    8:  (5.6, (4.44473, -1.79085, 0.24617, 0.03378, -0.01189, 0.000841843)),
    9:  (5.8, (4.95421, -2.43521, 0.62983, -0.07914, 0.00399154, -0.0000120363)),
    10: (6.1, (5.31610, -2.80977, 0.84183, -0.141781, 0.0130138, -0.000512388)),
    12: (6.6, (5.63649, -2.89264, 0.90309, -0.17297, 0.01881, -0.00086593)),
    14: (None, (5.83176, -2.99646, 0.94088, -0.17734, 0.0183885, -0.000790018)),
    16: (None, (6.06952, -3.15198, 0.99297, -0.18010, 0.0172029, -0.000664079)),
    18: (None, (7.32018, -4.60605, 1.68442, -0.338443, 0.0345114, -0.00138927)),
    20: (None, (7.81382, -5.10022, 1.921410, -0.394591, 0.040784, -0.00165327)),
    24: (None, (9.18138, -6.69048, 2.75891, -0.611613, 0.0677165, -0.002930700)),
    28: (None, (9.27904, -6.21461, 2.33158, -0.46972, 0.0472654, -0.00186035)),
    32: (None, (8.62857, -5.16125, 1.81214, -0.35489, 0.035687, -0.001434)),
}
DI_MAX_INCH = 7.0  # Table 15 footnote A

# ---------------------------------------------------------------- Table 16 (dividing factors, mm)
DF_MM = {
    3.0:  (52.5, (0.170547, 0.173925, -0.0109281, 3.13863e-04, -4.32086e-06, 2.31674e-08)),
    5.0:  (105.0, (3.03987, -0.0855161, 0.00138048, -9.98717e-06, 2.64963e-08, 5.46044e-12)),
    7.0:  (122.5, (4.32366, -0.134451, 0.00228151, -1.96250e-05, 8.35338e-08, -1.38456e-10)),
    9.0:  (135.0, (4.46324, -0.0992003, 0.00119387, -7.40686e-06, 2.26087e-08, -2.46815e-11)),
    11.0: (140.0, (4.40915, -0.0792024, 6.74319e-04, -1.97223e-06, -3.21758e-09, 2.08025e-11)),
    13.0: (147.5, (4.60261, -0.0820023, 7.18416e-04, -2.52800e-06, 2.30089e-10, 1.25368e-11)),
    15.0: (155.0, (5.01595, -0.0957696, 9.56240e-04, -4.62213e-06, 8.92787e-09, -8.74859e-13)),
    20.0: (172.5, (5.51133, -0.104310, 1.15299e-03, -7.51801e-06, 2.75126e-08, -4.3110e-11)),
    25.0: (None, (6.15369, -0.127486, 1.57885e-03, -1.12233e-05, 4.21359e-08, -6.42460e-11)),
    30.0: (None, (7.16001, -0.171328, 2.42820e-03, -1.91259e-05, 7.67320e-08, -1.21571e-10)),
    35.0: (None, (8.46964, -0.229424, 3.54915e-03, -2.97166e-05, 1.24831e-07, -2.0543e-10)),
    40.0: (None, (9.13657, -0.252296, 3.94419e-03, -3.33383e-05, 1.41462e-07, -2.35541e-10)),
    45.0: (None, (8.84696, -0.223317, 3.25787e-03, -2.62930e-05, 1.08190e-07, -1.76244e-10)),
    50.0: (None, (8.10202, -0.171039, 2.12643e-03, -1.52754e-05, 5.78179e-08, -8.79890e-11)),
}
DI_MAX_MM = 177.5  # Table 16 footnote A

def _poly(a, x):
    return sum(c * x ** i for i, c in enumerate(a))

def df_inch(j16, di):
    """Dividing factor at a tabulated Jominy position j16 (1/16 in.) for D_I in in. (Table 15)."""
    lim, a = DF_INCH[j16]
    # "Over <lim>: 1.00" (Table 15) is applied before the 7.0 in. ceiling: above the limit the factor is
    # constant, so no polynomial is extrapolated (entry 24). Above 7.0 in. with no limit, it raises.
    if lim is not None and di > lim:
        return 1.00
    if di > DI_MAX_INCH:
        raise ValueError(f'DI {di} above {DI_MAX_INCH} in.')
    return _poly(a, di)

def df_mm(jmm, di_mm):
    """Dividing factor at a tabulated Jominy position (mm) for D_I in mm (Table 16)."""
    lim, a = DF_MM[jmm]
    if di_mm > DI_MAX_MM:
        raise ValueError(f'DI {di_mm} above {DI_MAX_MM} mm')
    if lim is not None and di_mm > lim:
        return 1.00
    return _poly(a, di_mm)


# ---------------------------------------------------------------- between tabulated distances (entry 21)

J_INCH = sorted(DF_INCH)  # 2..10, 12, 14, ..., 32 sixteenths

def df_inch_interp(j16, di):
    """Dividing factor at any J from 1/16 to 32/16 in., linear in J between tabulated positions.
    At J = 1/16 in. the factor is 1.00 by definition (IH is the hardness at 1/16 in.); between 1/16 and
    2/16 it runs linearly from 1.00 to the 2/16 value (DECISION_LOG entry 21, rule 4)."""
    if not 1.0 <= j16 <= J_INCH[-1]:
        raise ValueError(f'J {j16}/16 in. outside 1 to {J_INCH[-1]}')
    pts = [(1, 1.00)] + [(j, None) for j in J_INCH]
    for (j0, _), (j1, _) in zip(pts, pts[1:]):
        if j0 <= j16 <= j1:
            f0 = 1.00 if j0 == 1 else df_inch(j0, di)
            f1 = df_inch(j1, di)
            return f0 + (f1 - f0) * (j16 - j0) / (j1 - j0)

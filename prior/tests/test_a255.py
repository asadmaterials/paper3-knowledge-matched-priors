"""Unit tests for prior/a255.py against values printed in ASTM A255-10 (2018) itself."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import a255


def test_worked_example_di():
    # Section 10.3: SAE 4118 modified; DI = 0.119 x 3.667 x 1.126 x 1.036 x 1.929 x 1.75 x 1.04 x 1.09 = 1.95 in.
    comp = dict(C=0.22, Mn=0.80, Si=0.18, Ni=0.10, Cr=0.43, Mo=0.25, Cu=0.10)
    printed = {'C': 0.119, 'Mn': 3.667, 'Si': 1.126, 'Ni': 1.036, 'Cr': 1.929, 'Mo': 1.75, 'Cu': 1.04}
    assert round(a255.mf_carbon_gs7(0.22), 3) == printed['C']
    for el, v in printed.items():
        if el != 'C':
            nd = len(str(v).split('.')[1])
            assert round(a255.ELEMENTS[el](comp[el]), nd) == v, el
    assert round(a255.mf_v(0.05), 2) == 1.09
    # The example multiplies factors rounded as printed, giving 1.95 in.; that product is reproduced here.
    prod = 1.0
    for el, v in printed.items():
        prod *= v
    assert round(prod * 1.09, 2) == 1.95
    # Unrounded factors (what the prior uses; DECISION_LOG entry 21) give 1.93 in. with V. The prior's
    # D_I has no V term (SPEC section 3; NIMS reports no V).
    assert round(a255.di_inch(comp) * a255.mf_v(0.05), 2) == 1.93


def test_df_limits_and_printed_cells():
    # Table 2 cells (DI 1.0, J 2 = 1.15; DI 2.0, J 6 = 1.78; DI 4.0, J 10 = 1.28; DI 7.0, J 32 = 1.15)
    assert round(a255.df_inch(2, 1.0), 2) == 1.15
    assert round(a255.df_inch(6, 2.0), 2) == 1.78
    assert round(a255.df_inch(10, 4.0), 2) == 1.28
    assert round(a255.df_inch(32, 7.0), 2) == 1.15
    assert a255.df_inch(2, 2.2) == 1.00          # over 2.1 in.
    assert a255.df_inch(4, 8.7) == 1.00          # over 4.1 in.: constant region, above the 7.0 in. ceiling
    try:
        a255.df_inch(14, 7.1); assert False      # no limit at J 14: the polynomial would be extrapolated
    except ValueError:
        pass


def test_limits_raise():
    for f, x in ((a255.mf_si, 2.05), (a255.mf_mo, 0.56), (a255.mf_carbon_gs7, 0.91)):
        try:
            f(x); assert False
        except ValueError:
            pass


def test_df_interp():
    di = 1.5
    for j in a255.J_INCH:
        assert abs(a255.df_inch_interp(j, di) - a255.df_inch(j, di)) < 1e-12
    assert a255.df_inch_interp(1, di) == 1.00
    mid = a255.df_inch_interp(1.5, di)          # halfway from 1.00 to the 2/16 value: no jump at 2/16
    assert abs(mid - (1.00 + a255.df_inch(2, di)) / 2) < 1e-12
    assert abs(a255.df_inch_interp(11, di) - (a255.df_inch(10, di) + a255.df_inch(12, di)) / 2) < 1e-12

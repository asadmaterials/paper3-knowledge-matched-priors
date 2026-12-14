# Non-NIMS tempering validation: search log (SPEC 8.1; DECISION_LOG entries 21 and 28)

Criteria (fixed 2 Dec 2026, before searching): carbon and low-alloy steels inside GHP's composition ranges (GHP Table I); fully hardened before tempering (stated, or as-quenched hardness reported); a single 1 h temper (2 h only as a separate rough check, time-corrected); measured, not nominal, composition; hardness method stated; not from NIMS or NRIM, not GHP's own data and not redrawn from it. Cut-off 9 Dec 2026: every source found by then that meets the criteria is used; none is dropped after its fit is seen; a shortfall is reported as a limitation. Screening uses composition, temperature, time and source only; no hardness value is opened before the screening rules are logged.

## Searches (3 Dec 2026)

| Query (tool) | Leads |
|---|---|
| tempered hardness dataset low alloy steel 1 hour tempering measured composition table martensite (web, extended) | Kang and Lee 2014; Murdoch et al. 2023; Kaggle "Tempering data for carbon and low alloy steels" |
| Hollomon Jaffe 1945 time-temperature relations in tempering of steel data (web) | Hollomon and Jaffe 1945 (Trans. AIME 162), paywalled |
| "tempered martensite" hardness prediction model validation data "1 h" Vickers (web, extended) | no new primary source |
| Gerschütz Sauer tempering data carbon low alloy steels dataset (web) | Murdoch et al. 2023 (IMMI 12:301-320); Jeon et al. 2021 (Metals 11:1159) |
| Materials Commons dataset tempered hardness martensitic alloy steels Murdoch 2023 (web) | dataset page not found by search; obtained by Asad |
| Bethlehem Steel "Modern Steels and Their Properties" 1952 (web) | HathiTrust search-only; USS Carilloy Steels 1938 (AISC, public) |

## Sources screened

| Source | Status | Reason |
|---|---|---|
| Murdoch et al. 2023, IMMI 12:301-320; Materials Commons 10.13011/m3-0pcb-2x35 ("IMMI Tempered Martensitic Steel DATASET.csv", 2,224 rows, and README; obtained by Asad 3 Dec 2026; no licence stated; kept local, out of git) | **Screening in progress (below)** | Per-row source only as a short label in column `dataset`; labels mapped to the paper's reference list (NSF PAR full text). No flag for an assumed temper time: every "handbook" and "Grange" row has 3600 s, consistent with the paper's assumed 1 h default, so 3600 s alone does not show that a 1 h temper was reported. |
| Kang and Lee 2014, Mater. Trans. 55:1069-1072 (PDF obtained by Asad) | Excluded as a data source; kept as a pointer | No data table (1,926 compiled points, not published); the compilation includes GHP 1977 (its ref. 11) and Grange and Baughman 1956 (ref. 5). Primary sources it cites, to check: Speich 1969; Speich and Leslie 1972; Murphy and Woodhead 1972; Caron and Krauss 1972; Materkowski and Krauss 1979; Semiatin et al. 1985; Wan et al. 2005; Janjušević et al. 2009; Mukherjee et al. 2012. |
| Athavale dissertation (Missouri S&T 2019), Paper I | In Murdoch's dataset as "Athavale" (Murdoch ref. 25) | Measured composition (optical emission), 1 h tempers 204 to 649 °C, as-quenched (J1) hardness reported. In the dissertation the data are only in figures; Murdoch's rows give them as values. |
| Jeon et al. 2021, Metals 11:1159 | Excluded | Compiled data not published. |
| Kaggle "Tempering data for carbon and low alloy steels" | Not used | No source or licence visible; Murdoch's dataset covers the same ground with sources. |
| USS Carilloy Steels (1938) | Excluded | Only carbon given ("0.43 % carbon steel"; "about .45 % carbon and about .90 % manganese"); no tempering time. |
| Bethlehem, Modern Steels and Their Properties (1952) | Not used | HathiTrust search-only; in Murdoch's dataset only within the "handbook" rows, which fail the measured-composition criterion. |
| Hollomon and Jaffe 1945 | Not 1 h | In Murdoch's dataset ("Hollomon", 44 rows), none at 3600 s. |

## Murdoch dataset: labels, references and screening by inputs (3 Dec 2026; no hardness values opened)

Excluded outright: "handbook" (923 rows; README: compositions are medians of grade ranges averaged across handbooks: not measured, not traceable to one source); "Grange" (379 rows; GHP 1977, Murdoch ref. 53).

Rows at 3600 s from the other labels: 200. Composition, temperature and row counts per label (inputs only):

| Label | Reference (Murdoch) | 1 h rows | Alloys | T (°C) | Composition (wt%) |
|---|---|---|---|---|---|
| Tanino | 48: Tanino and Nishida 1968, Trans. JIM 9:103 (vanadium steels) | 43 | 5 | 150-700 | C 0.15-0.19, V 0-0.53 |
| Athavale | 25: Athavale 2019, dissertation | 36 | 5 | 204-649 | C 0.21-0.55, Cr to 0.86, Ni to 0.44, Mo to 0.18 |
| Speich | 41: Speich 1969, Trans. TMS-AIME 245:2553 (Fe-C) | 33 | 5 | 100-700 | C 0.03-0.39, no other element given |
| Shen2019 | 21: an ML modelling paper, not in the data-source list | 23 | 5 | 350-620 | Ni 4.3-18.9, Cr to 16.4, Co to 12.3 (maraging and stainless) |
| Kwon | 42: Kwon et al. 1997, MMTA 28:775 | 21 | 5 | 400-650 | Mo to 4.25, W to 5.47, Cr to 2.44; Mn and Si given as 0 |
| Dhua | 38: Dhua et al. 2001, MSEA 318:197 (HSLA-100) | 9 | 1 | 300-700 | Cu 1.77, Ni 3.54 |
| Zhang | 40: Zhang et al. 2004, MSEA 380:222 | 8 | 1 | 100-700 | C 0.56, Ni 1.70, Cr 1.00, Mo 0.50, V 0.10 |
| Nishimura | 49: Nishimura 1967, Tetsu-to-Hagane 53:116 (hot-work tool steels; not NRIM) | 7 | 1 | 400-700 | W 9.39, Cr 2.32 |
| Mukherjee | 24: Mukherjee et al. 2012, an empirical model paper | 6 | 1 | 450-700 | C 0.23, Mn 0.99, Cr 0.16 |
| Euser | 46: Euser et al. 2022, JOM 74:2386 (4340) | 5 | 1 | 200-400 | C 0.41, Ni 1.76, Cr 0.75, V 0.05 |
| Chi | 39: Chi et al. 1989, MSEA 114:105 (4340 VAR) | 3 | 1 | 200-425 | C 0.42, Ni 1.74, Cr 0.89 |
| Goodall | 51: Goodall 2020, dissertation, Birmingham | 3 | 3 | 600 | C 0.17, Mn 1.20, Si to 1.24, Cr to 0.80, Mo to 0.50 |
| Taghizadeh | 15: an ML study of AISI 1045, not in the data-source list | 3 | 1 | 200-500 | C 0.41, Mn 0.75; Si given as 0 |

Rows under the screening rules of DECISION_LOG entry 29 (inputs only; first drafted 3 Dec with the A255 10.1.1 limits as the beyond-range bound, replaced as entry 29 records):

| Filter | Rows |
|---|---|
| 1 h, not handbook or Grange | 200 |
| tempering temperature inside GHP's charts (371 to 704 °C) | 147 |
| no element the prior does not model above a residual level (V ≤ 0.05, W = 0, Co = 0, Cu ≤ 0.55, Ti ≤ 0.05, B ≤ 0.005, Al ≤ 0.1) | 69 |
| strict: inside GHP Table I (C 0.05 to 0.98, Mn ≤ 1.95, Si ≤ 0.85, Ni ≤ 1.55, Cr ≤ 0.63, Mo ≤ 0.41) | 39 rows, 10 alloys (Speich 16, Athavale 8, Tanino 7, Mukherjee 6, Goodall 1, Taghizadeh 1) |
| carbon below 0.05 % (outside the digitized Fig. 7) | 2 rows removed (Speich) |
| beyond-range group: above GHP Table I, up to the NIMS QT maxima (Mn 1.95, Si 2.05, Ni 2.78, Cr 1.12, Mo 0.41), rule H | 17 rows, 5 alloys (Athavale 15, Chi 1, Euser 1) |
| outside both groups | 11 rows (Kwon 9: Mo 2.10 and 4.25 %; Goodall 2: Mo 0.50 %) |
| 538 to 704 °C subgroup | strict 20, beyond-range 9 |

Still to check in each original source before any row is used: a 1 h temper reported (not assumed), measured composition (whether zeros mean "not present" or "not reported"), fully hardened, and the source's own hardness method.

## Outcome (14 Dec 2026; DECISION_LOG entry 30)

Strict carbon floor set to 0.12 % (GHP's lowest tested Fe-C alloy): strict group 31 rows, 8 alloys before the source checks. Search closed 9 Dec 2026. Checked in the original and used: Athavale (8 strict, 15 beyond-range rows; tempered J1 hardness, converted by Murdoch with E140). Found but not checked by the cut-off, so listed and not used: Speich 1969, Tanino and Nishida 1968, Mukherjee et al. 2012, Taghizadeh et al. 2013, Goodall 2020 (eTheses bot protection blocked the working chat), Chi et al., Euser et al. 2022. Results in DECISION_LOG entry 30.

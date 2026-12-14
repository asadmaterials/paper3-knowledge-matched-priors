# Knowledge-matched priors for LLM-guided steel optimization

Paper 3 of the research line on reliable LLM-guided materials optimization. The study asks whether an explicit, validated metallurgical prior gives the same Bayesian-optimization speed-up as an LLM-derived prior on the NIMS steel fatigue data.

## Layout

```
data/       download, cleaning, data card (raw files are not committed)
prior/      codified prior: frozen spec, implementation, tests, validation
llm/        prompts, schema, elicitation scripts, cached scores and formulas
bo/         BO loop, prior interface, arm configs
analysis/   estimand, bootstrap, figures
prereg/     preregistration and frozen config
env/        pinned requirements
```

## Reproduce the data

```
pip install -r env/requirements.txt
python -m data.fetch_nims
python -m data.clean_nims
```

Run all scripts from the repo root with `python -m`, so that `data`, `prior`, `llm`, `bo` and `analysis` import as packages. Requirements use lower bounds for now; exact versions are pinned at the preregistration freeze.

## Reference tables

The prior needs two printed tables that this repo does not reproduce (copyright): ASTM A255-10 (reapproved 2018), Table 7 (initial hardness against carbon), and ASM Handbook Vol. 4 (1991), "Quenching of Steel", Table 12 (bar diameter at the centre against end-quench distance and H). From your own copies, make text extracts with `pdftotext -layout` and save them as `refs/astm_a255_10.txt` and `refs/asm_vol4.txt` (or point `PAPER3_REFS` at another folder). `prior/refs.py` parses the tables and checks the parsed values against stored SHA-256 checksums, so an extract that reads differently fails with an error. The A255 equation coefficients (Tables 11, 12, 15 and 16) are transcribed in `prior/a255.py`. Tests: `python -m pytest prior/tests`.

## Status

- Week 1 (3 to 9 Nov 2026): data obtained, checksummed, cleaned; data card written.
- 3 Nov 2026: primary pool set to the 378 QT rows (all top-1% and top-5% rows of the full pool are carburized). Codified prior spec v0.1 drafted in `prior/SPEC.md`; coefficients pending the original GHP 1977 source.
- 12 Nov 2026: review rounds 1 and 2 addressed; spec v0.2 (direct GHP table lookup at 1 h, plateau instead of cap, Gate A against heuristic references and within-TT skill); decision log started in `prior/DECISION_LOG.md`.
- 16 Nov 2026: confirmatory pool set to the 360 QT rows tempered at 550 °C or above (120 steels, column `confirmatory`); the 378 QT rows are secondary.
- 17 Nov 2026: hardenability and fatigue-relation sources checked (A255-10, E140-12b, ASM Vol. 4, Lamont charts, Murakami); grain size 7, quench severity ranges, Lamont interpolation, HRC 20 rule and linear σw = 1.6 HV recorded (DECISION_LOG entry 15).
- 17 Nov 2026: Cr extension rule H for the BO arms, initial design from 10 distinct steels, and four LLM models (Claude Opus 5.5, GPT-6.1 Sol, gpt-oss-120b, gpt-oss-20b) recorded (DECISION_LOG entry 16).
- 17 Nov 2026: GHP 1977 Fig. 7 and Figs. 11 to 17 digitized, pass C (Claude): `prior/digitized/pass_claude/`, scripts and reading notes in `prior/digitize/`. Pass A (WebPlotDigitizer) pending.
- 23 Nov 2026: pass A (WebPlotDigitizer) of Fig. 7 at 1000 to 1300 °F and Figs. 14 to 17 added and compared with pass C (largest difference 2.0 HV); Fig. 17 patch readings and the low-content rule recorded (DECISION_LOG entry 17).
- 25 Nov 2026: combined GHP curves (mean of passes A and C, single pass flagged) in `prior/digitized/combined/`; low-content rule, rule H for every element, Cu = 0 and the secondary-pool second pass recorded (DECISION_LOG entry 17).
- 25 Nov 2026: Crafts and Lamont D and f (dissertation reproductions) and Lamont r/R = 0 and 0.5 charts (Totten vector paths) digitized, pass C; pass A pending.
- 25 Nov 2026: Lamont chart source (Totten primary, ASM Table 12 as sensitivity; pass A on ASM Fig. 41), corrected-D extension and f clamped to [0, 1] recorded (DECISION_LOG entry 18).
- 27 Nov 2026: hardenability pass A (ASM Fig. 41; Athavale D and f) added and compared with pass C; Totten's centre chart found inconsistent with ASM Fig. 41 and Table 12 (DECISION_LOG entry 19); source for the r/R = 0 end open.
- 30 Nov 2026: ASM Table 12 made the primary source for the Lamont centre chart, interpolated linearly in H and J; Totten Fig. 5.49 as sensitivity with both axis zeros (DECISION_LOG entry 19).
- 30 Nov 2026: Gate A moved to 14 Dec 2026, Gate B to 21 Dec, Gate C (preregistration) to 28 Dec (DECISION_LOG entry 20).
- 2 Dec 2026: A255-10 equations transcribed (`prior/a255.py`) and checked against the printed tables; Table 7 and ASM Table 12 read at run time with checksums (`prior/refs.py`); unit tests in `prior/tests/`; A3 and A4 to complete after Gate A; gpt-oss on Colab, one 80 GB A100 (DECISION_LOG entry 21).
- 2 Dec 2026: step 1 (GHP) and step 2 (σw) implemented in `prior/ghp.py` with tests; end-rounding fix in the combined GHP curves (DECISION_LOG entry 22).
- 2 Dec 2026: cleaned data split into `nims_inputs.csv` and `nims_targets.csv`; only the inputs file is read before Gate A (DECISION_LOG entry 23).
- 2 Dec 2026: hardenability chain implemented (`prior/hardenability.py`); Lamont charts from Totten at both ends with a stated zero rule; step 4(b) passed (the rule applies) and step 5 metallography check reported (AUC 0.964; primary flag 21 of 42 named, 0 of 78 others) (DECISION_LOG entry 24).
- 2 Dec 2026: full codified prior assembled per row (`prior/codified.py`) with tests (DECISION_LOG entry 25).
- 2 Dec 2026: Gate A script `analysis/gate_a.py` written and tested on synthetic targets; not yet frozen (DECISION_LOG entry 26).
- 3 Dec 2026: Gate A freeze round: 8 robustness combinations, least-favourable decision rule, frozen hash committed in `analysis/gate_a.frozen` with a clean-tree check (DECISION_LOG entry 27).
- 3 Dec 2026: Gate A frozen at `2e423a7` (hash cross-checked); the real run waits for the LLM pipeline freeze and smoke run and for the validation search to close (DECISION_LOG entry 28).
- 3 Dec 2026: screening rules for the non-NIMS tempering validation fixed before any hardness value was opened (DECISION_LOG entry 29; `prior/validation/SEARCH_LOG.md`).
- 14 Dec 2026: non-NIMS validation closed: 23 Athavale rows; no clear bias on plain and low-Cr steels (−1.5 HV, 2 alloys), too hard on Cr steels at 538 to 704 °C (+34 HV, 3 alloys) (DECISION_LOG entry 30).
- 14 Dec 2026: Gate A moved to 4 Jan 2027, Gate B to 11 Jan, Gate C (preregistration) to 18 Jan 2027 (DECISION_LOG entry 31).

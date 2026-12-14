# Decision log

Every design decision, with the date and what had been seen of the QT fatigue targets at the time. The QT targets are also the confirmatory data, so anything learned from them before the preregistration is recorded here.

## Entry 1, 3 Nov 2026: primary pool is QT

- Decision: the 378 QT rows are the confirmatory pool; the full 437-row pool is secondary.
- Reason: every row in the top 1% and top 5% of the full pool is carburized, so the full pool mainly tests route identification.
- Seen on 3 Nov, in the data profiling for this decision: route counts and fatigue ranges per route; Spearman of TT with fatigue on QT (−0.51, reported to Asad in chat on 3 Nov); Spearman of C with fatigue on QT (computed; value not retained); the 10 highest-fatigue QT rows with their composition, through-hardening and tempering conditions; the count of QT rows with Si above 1.0 wt% (12); the QT composition and TT ranges in SPEC section 2.

## Entry 2, 12 Nov 2026: what the QT targets show (review round 2, N1)

Seen, and checked independently in this repo:

- 18 of 378 QT rows are tempered at 500 °C or below (TT 420, 430, 490, 500). They are 18 of the top 19 rows and include all 4 top-1% rows. 12 of the 18 are silicon spring steels (Si ≥ 1.31 wt%, 9 distinct compositions).
- The next tempering temperature is 550 °C, where the maximum fatigue is 638 MPa. The maximum over TT ≥ 550 °C is 643 MPa, at 580 °C.
- Heuristic priors on QT: s = −TT gives ρ = 0.51; s = C·(700 − TT) gives ρ = 0.46. Both pass the original Gate A GO threshold of 0.4.
- With n₀ = 10, P(the initial design contains at least one TT ≤ 500 °C row) = 0.39.
- Within each tempering temperature with 100 rows (550, 600, 650 °C): ρ(Cr, fatigue) ≈ 0.83, ρ(Mo, fatigue) 0.66 to 0.72, ρ(Mn + Ni + Cr + Mo, fatigue) 0.76 to 0.82, ρ(C, fatigue) −0.08 to −0.14. C and total alloy content (Mn + Ni + Cr + Mo, wt%) are anticorrelated: Spearman ρ = −0.42 within the 100-steel cohort at any one of its tempering temperatures, −0.37 at steel level, −0.34 on all QT rows (corrected 12 Nov; first recorded without the subset). Across all six tempering temperatures with at least 20 rows, ρ(C, fatigue) ranges from −0.06 to −0.23.

Consequences:

- Gate A criteria in SPEC section 8 now require the codified prior to beat the heuristic references and to show within-TT skill.
- The within-TT pattern is consistent with a hardenability effect (alloy steels fully hardened, plain carbon steels not) but has not been tested. It may also reflect cleanliness or grade. Any hardenability term must be chosen and sourced on metallurgical grounds, not tuned to these numbers, and this entry must be cited in the paper as prior exposure.

## Entry 3, decided 16 Nov 2026: confirmatory pool and initial design

**Decision (Asad, 16 Nov 2026): option 2.** The confirmatory pool is TT ≥ 550 °C (120 steels, 360 rows; column `confirmatory` in the cleaned data, asserted in `clean_nims.py`). The full QT pool (132 steels, 378 rows) is the secondary analysis, with spring-steel hardenability "not applicable (inputs not sourced)". Reasons (a) to (d) below; (b) is target-informed, (a), (c) and (d) are from inputs only. The initial-design choice (stratified or not) is still open. Decided 17 Nov 2026: not stratified, 10 distinct steels (entry 16).

To decide before the preregistration (14 Dec 2026), among:

1. Full QT pool (378 rows), with a TT ≥ 550 °C sensitivity analysis (360 rows).
2. TT ≥ 550 °C as the confirmatory pool.
3. Full QT pool with the initial design stratified by tempering temperature.

Whichever is chosen, report per seed whether D₀ contains a TT ≤ 500 °C row, and break results down by it.

Added 12 Nov (review round 3, R1): the 18 low-temper rows are 12 steels that appear at no tempering temperature of 550 °C or above, a separate sub-campaign from the 100-steel and 20-steel designs. This strengthens option 2: TT ≥ 550 °C is a clean 120-steel design with three tempering temperatures per steel. Whichever option is chosen, report a steel-level success measure as secondary (a hit is any row of a top-k steel), and state in the paper that one query is informative about a steel's other rows.

Added 16 Nov (pool reasons, inputs or targets marked). Option 2 (TT ≥ 550 °C, 120 steels, 360 rows) is recommended by the reviewing chat and by this chat; awaiting Asad's decision:
- (a) clean 120-steel × 3-temperature design (inputs only; R1);
- (b) the 12 low-temper steels are a separate campaign that dominates the top of the QT pool (target-informed; seen 12 Nov, entry 2);
- (c) the low-temper steels are exactly the 12 spring steels (SUP7, SUP9A, SUP12), whose hardenability inputs cannot be sourced without MatNavi access (inputs only; entry 11);
- (d) the spring steels are the only QT steels above GHP's tested Si level, so excluding them removes the Si extension rule from the confirmatory analysis (inputs only).
If option 2 is chosen, the full QT pool (132 steels) is the secondary analysis, with spring-steel hardenability "not applicable (inputs not sourced)". The top-1% and top-5% thresholds of the 360-row pool are computed only after the decision, and that computation is logged as target exposure of the endpoint thresholds.

## Entry 4, 12 Nov 2026: THQCr in the LLM arms

- Decision: both LLM arms (A3, A4) receive THQCr as a unitless code ("cooling-rate code 8" or "24"), since its unit is not stated in any source found and it varies in the QT pool. Omitting it would give the GP an input the LLM arms lack.
- Reversible until the preregistration. The exact prompt string will live in `llm/prompts/` so the preregistration can point to it.
- Added 15 Nov (review round 7, R15): the wording for the spring steels (SUP7, SUP9A, SUP12), "oil quench", is provisional. If sheets 59, 60 and 63 show another medium, the wording changes for all arms; before the preregistration this is an update, after it a reported deviation.
- Updated 12 Nov (review round 4, R6): all arms get the same wording for THQCr. Until the NIMS sheets confirm what it encodes, the LLM arms see "cooling-rate code 8" or "24" and the codified prior does not use it. If the sheets confirm a quench medium, every arm sees that medium by name (for example "oil quench", "water quench"), and the codified prior may use it for quench severity.

## Entry 5, 12 Nov 2026: unequal exposure to the targets (review round 3, R2)

- The designer of the codified prior has now seen QT target statistics (entries 1 and 2), including that Cr and Mo drive fatigue within a tempering temperature. The LLM arms have not. This could favour the codified prior (A2) over the LLM arms (A3, A4).
- Mitigations: the hardenability rule family and its source are written into SPEC section 3 before any codified-prior correlation is computed; the non-NIMS validation (SPEC section 8.1) is the main evidence that the rule is right; in the paper, the Gate A correlations are described as unblinded, only the BO comparison is confirmatory, and this exposure and its likely direction are stated.

## Entry 6, 12 Nov 2026: THQCr and steel type (inputs only, review round 4, R6)

- Seen, from inputs only (no target values): THQCr is constant within every QT steel. Of the 132 QT steels, all 34 with THQCr = 24 are plain carbon (Cr < 0.3, Mo < 0.05 and Ni < 0.3 wt%); THQCr = 8 covers 76 alloy steels and 22 plain-carbon steels.
- Hypothesis, not confirmed: 24 and 8 encode water and oil quenching, matching common practice. To be checked against the NIMS fatigue data sheets.
- Closed 15 Nov 2026: confirmed for the structural steels by NRIM SR-93-02 Table 3 (entry 8).
- Adds no exposure to the targets.

## Entry 7, 13 Nov 2026: grades, source ranges and SNCM447 molybdenum (inputs only)

- Seen, from inputs only (no target values): the inferred JIS grade of each QT steel (data/DATA_CARD.md); THQCr = 24 in exactly the 34 plain-carbon S-C steels and 8 in all 98 alloy and spring steels; the 6 SNCM447 steels have Mo = 0.00; counts of QT steels above the GHP tested composition levels (Si 9, Ni 30, Cr 75; 79 steels in all) and outside the A255 calculation range (40 steels).
- Verified from the original GHP paper: the method is graphical (Fig. 7 and Figs. 8 to 17), hardness is HV, and the tempering-parameter form in SPEC section 3 is correct.
- Adds no exposure to the targets.

## Entry 8, 15 Nov 2026: NRIM SR-93-02 used for inputs only

- Source: Nishijima, "Basic Fatigue Properties of JIS Steels for Machine Structural Use", NRIM Special Report No. 93-02 (1993), from NIMS MDR. In copyright; the PDF is not committed.
- Read (in review round 6, by the reviewing chat, and again on 15 Nov 2026 in this repo's working chat to check it): PDF pages 5 to 9 only, printed pp. 2 to 6: Tables 1 to 3, sections 1 to 2.4, Figs. 1 and 2. The fatigue-result figures (printed p. 9 onwards) were not opened by either reader, and are not to be opened before Gate A.
- Taken from it: heat counts per grade (Table 1); SNCM447 Mo 0.17 to 0.21 wt% (Table 2); quench medium, hardening and tempering temperatures and cooling (Table 3); bar diameters 19 to 22 mm, heat treatment of about 200 mm bar pieces in salt baths, austenitic grain size number about 8 to 10, and the metallography of S35C, S45C, SMn438 and SMn443 (section 2.2); rotating-bending specimen with 8 mm test-section diameter (Fig. 2a).
- Cross-checked against the data file (inputs only): the water-quench hardening temperatures 865, 845 and 825 °C split the carbon steels 12, 11 and 11, matching the Table 1 heat counts; all other grade counts match. One discrepancy, confirmed on rereading: SNC631 is quenched from 850 °C in Table 3 but recorded as 845 °C in the file. All other NT and THT values match Table 3. File value kept (see data card).
- Consequence for entry 4: the quench medium is confirmed for the structural steels, so all arms see "water quench" or "oil quench" by name (`data/sentinels.py`, `QUENCH_MEDIUM`), and the codified prior may use quench severity. The spring steels are assumed oil-quenched (code 8) pending their sheets.
- The metallography is a microstructure observation, not fatigue data, but it does say which steels are likely softer at depth. It is used only as the pre-stated check and fallback in SPEC section 3 (hardenability, steps 5 and 6).
- Adds no exposure to the targets.

## Entry 9, 15 Nov 2026: SNCM447 molybdenum corrected for all arms

- The 6 SNCM447 steels (18 rows) have Mo = 0.00 in the source file; NRIM SR-93-02 Table 2 gives 0.17 to 0.21 wt%. Corrected in `clean_nims.py` to 0.19 (midpoint), flagged in column `mo_imputed`, before any arm uses the data, so every arm sees the same value.
- Per-heat values requested from NIMS (sheet 26, email to datasht@nims.go.jp). If they arrive before the preregistration, they replace the midpoint; after it, the change is reported as a deviation.
- The correction raises the codified prior for these steels, since GHP's Mo increment is largest at high tempering temperatures (580 to 680 °C here). Decided without reference to any target value.

## Entry 10, 15 Nov 2026: no NIMS strength data before Gate A (adopted 15 Nov, review round 7, R13)

- NRIM SR-93-02 section 2.3.1 says Vickers hardness (196 N) was measured on the Charpy specimens of every material condition, so the NIMS data sheets almost certainly carry hardness per heat and tempering temperature. Not seen.
- With σw ≈ 1.6 HV, measured hardness is close to a proxy for the target. Looking at it would be exposure to the targets in all but name, and would make an excellent but unblinded check of GHP step 1.
- Rule (adopted): no NIMS measured hardness, tensile strength, proof stress, elongation, impact energy or other mechanical-property data, from the data sheets or from NRIM SR-93-02 beyond PDF page 9, is opened before Gate A. Fatigue limit is about 0.5 times tensile strength, so strength is at least as target-adjacent as hardness. The independent check of GHP step 1 uses non-NIMS published tempering data (SPEC section 8.1). After Gate A, these data may be used for diagnosis, reported as post hoc.
- Also not opened before Gate A (added 17 Nov 2026, review round 8, M23): Murakami, *Metal Fatigue*, 2nd ed., Fig. 1.7 (Nishijima 1980, hardness against fatigue limit for NRIM normalized and QT steels), which is NIMS fatigue data. Not viewed.
- Reading protocol for NIMS data sheets before Gate A (sheets 26, 59, 60, 63 and any other): read only the material, chemical composition, heat-treatment and specimen sections. Do not view any results table or figure. Record in this log, as a new entry, the sheet, the pages read and what was taken from them, as in entry 8. If a page mixes inputs and results, record that and what was visible.

## Entry 11, 16 Nov 2026: NIMS data sheets unavailable

- NIMS will not supply data sheets by email; MatNavi needs a DICE account with a registered institutional email domain (ID Workflow guide). Sheets 59, 60, 63 (SUP7, SUP9A, SUP12) and 26 (SNCM447 per-heat Mo) are unavailable for now.
- Consequences: SNCM447 keeps Mo = 0.19 (entry 9); spring-steel hardenability is "not applicable (inputs not sourced)" (SPEC section 3, step 4(a)); the spring steels' "oil quench" wording stays provisional (entry 4). Every structural steel's inputs are sourced from NRIM SR-93-02.
- Route if needed later: an HMC email address, with HMC registering its domain with DICE.

## Entry 12, 16 Nov 2026: published expectation about high-Cr steels, recorded before any codified-prior correlation

- Source, read in text 16 Nov 2026: Athavale and Van Aken (2017), Paper I of Athavale's dissertation (2019). Above 482 °C their GHP-based hybrid "had difficulty predicting hardness for steels with greater than 0.5 mass% chromium"; at 593 °C it over-estimated the tempered hardness of SAE 4142 (Q too large, D too small); above 538 °C predicted hardness exceeded measured hardness in general. GHP's own prediction for SAE 6145 (0.92% Cr) erred by up to 7 HRC at 649 °C (GHP Fig. 20). The authors conclude that predicting tempering response from chemistry alone "may not be possible, since contribution to hardening from each element may not be additive". GHP tested Cr only from 0.10 to 0.63%.
- QT steels concerned (inputs only): 47 of the 100 main-cohort steels have Cr > 0.5% (SCM 29, SNC631 10, SCr440 8), tempered at 550 to 650 °C; the 20 SNCM steels (Cr 0.68 to 0.96%) are tempered at 580 to 680 °C.
- Expectation, stated now: the codified prior's absolute hardness, and so its σw, will be least accurate, most likely too high, for these steels at these temperatures. This is a statement about accuracy. It does not predict the within-TT criterion's result, because a uniform overestimate for the Cr steels changes their rank against the other steels only if it differs between steels; and since entry 2 already shows that Cr steels have higher fatigue within a tempering temperature, an overestimate for them would not by itself lower the rank correlation. The stronger reading proposed in review ("weakest where Gate A tests it") is therefore not adopted as a prediction.
- Pre-stated report: within-TT ρ separately for Cr ≤ 0.5 and Cr > 0.5 (SPEC section 8.5).

## Entry 13, 16 Nov 2026: composition check against NRIM SR-93-02 Table 2 (inputs only)

- Every structural QT steel's composition was compared with the tested-material ranges (ladle analysis) in Table 2, with a tolerance of 0.005 wt%. 48 values in 42 steels fall outside, nearly all by 0.01 to 0.08 wt%, consistent with the file holding check or product analyses rather than the report's ladle analyses.
- One clear outlier: steel 37 (S55C) has Mn 0.37 wt%, against 0.67 to 0.84 tested and a JIS minimum of 0.60. Probably a data error, but there is no source for the true value without data sheet 4. Kept as is for all arms; the codified prior is reported with this steel's Mn set to the S55C median as a sensitivity check. Mn affects both the GHP increment and the A255 hardenability of this water-quenched steel.

## Entry 14, 16 Nov 2026: endpoint thresholds on the confirmatory pool (target exposure, logged)

- Computed after the decision in entry 3, and only these quantities: for the 360-row pool, top 1% = ceil(0.01 × 360) = 4 rows, threshold 634 MPa, next value below 631 MPa; top 5% = ceil(0.05 × 360) = 18 rows, threshold 604 MPa, next value below 603 MPa. No ties at either cutoff. Each top-k set contains one row per steel (4 and 18 steels).
- Rule, fixed now: the top-k set is the k highest rows; if a later data change creates a tie at the cutoff, all tied rows are included and the rule is reported.
- Exposure: these two thresholds and the fact that each set has one row per steel. Nothing else about the targets on this pool was computed.


## Entry 15, 17 Nov 2026: hardenability inputs and the fatigue relation (review round 8; inputs and sources only)

- Sources checked 16 and 17 Nov 2026: ASTM A255-10 (2018), full; A255-20a, 4-page preview; A255-02, superseded; ASTM E140-12b (2019); ASM Handbook Vol. 4 (1991); Totten (2006) section 5.5.1; Murakami, *Metal Fatigue*, 2nd ed. (2019). None is committed to the repo.
- Grain size: 7, as A255-10 section 10.3 assumes. Bias stated: NRIM reports 8 to 10, so D_I is overstated and fewer steels are flagged. Grain size 8 to 10 only as a sensitivity analysis, if sourced carbon factors are obtained.
- A255 validity: 31 of the 120 confirmatory steels are outside the main composition range of section 10.1, within the factor-only ranges of 10.1.1. Computed with the 10.1.1 factors and flagged; sensitivity analysis treats them as fully hardened.
- Below HRC 20: hybrid not applicable where Q, IH or RQ is below HRC 20 (E140 forbids converting outside its range); RT = Q, flagged and counted; extrapolated Eq. (A1.1) as sensitivity analysis.
- Lamont position: equivalent Jominy distance interpolated linearly in r/R between the r/R = 0 and 0.5 charts at each steel's r/R; the two charts alone as bounds.
- Quench severity: water 0.9 to 1.5 (central 1.1), oil 0.25 to 0.5 (central 0.35), from no agitation to good agitation.
- Fatigue relation: σw = 1.6 HV at all hardness, no plateau, described as Murakami's ideal upper bound; flat hold at 640 MPa above 400 HV as a BO sensitivity analysis only. Spearman ρ, and so Gate A, is unchanged by any strictly increasing σw(HV).
- Withdrawn argument: in the 16 Nov source check, the plateau was said to matter little because the confirmatory pool's top row (643 MPa) is about 400 HV. That used a measured target (already logged in entry 2) and is withdrawn as a reason; what matters is the prior's predicted HV, not yet computed. The choice above does not depend on it.
- Exposure: nothing new about the targets was seen. Murakami Fig. 1.7 (NRIM data) was not viewed (entry 10).

## Entry 16, 17 Nov 2026: Cr extension rule, initial design, LLM models (decided by Asad)

**1. Cr extension rule in the BO arms: rule H.** Above the end of the drawn GHP curve x_max(Cr, T), ΔHV_Cr is held at its value at x_max; between GHP's tested level (0.63 wt%) and x_max the chart is read as drawn. Rule E is a sensitivity analysis. Gate A evaluates both, as before (SPEC 8.5).
- Affected: 67 of the 120 confirmatory steels are above 0.63% Cr (47 of the 100 main-design steels and all 20 SNCM steels). How many are above x_max is known only after digitizing.
- Reasons (sources only): GHP give no assurance for extrapolation beyond the curves drawn in their Figs. 8 to 17, and rule H adds nothing they did not draw, while rule E adds a slope they did not measure. Athavale and Van Aken (Athavale, PhD dissertation, Missouri S&T, 2019) report GHP-based predictions that are too high above 538 °C for SAE 4130 and 4142 (0.86% Cr) and 5160 (0.65% Cr). That error is present at or near GHP's tested range, so it is not caused by extrapolation and rule H does not fix it; rule H only avoids adding to it (rule E gives values at least as high as H, since its slope is floored at 0).
- Not used as evidence: GHP Fig. 20 (SAE 6145, 0.92% Cr, errors up to 7 HRC above 538 °C), because GHP attribute that error to undissolved vanadium carbides, and the NIMS steels report no V.
- Not a reason: the within-TT Cr pattern in the targets (entry 2). Disclosure: rule H flattens the ranking among Cr steels, which runs against that pattern, so the choice was not tuned toward the targets.
- Si: no confirmatory steel exceeds GHP's tested Si level (maximum 0.35%); the 9 QT steels above 0.85% are all SUP7 and SUP12. Rule H for Si in the secondary pool, with E as sensitivity. Mn, Mo and C are within GHP's tested levels in the confirmatory pool.

**2. Initial design D₀.** n₀ = 10 rows, drawn uniformly at random subject to coming from 10 distinct steels (`steel_id`), not stratified by TT, shared across all arms for a seed. Sampler: draw 10 rows uniformly without replacement and redraw the whole set if any steel repeats (rejection sampling, uniform over valid sets). On the confirmatory pool every steel has 3 rows, so this equals 10 random steels with 1 random row each; on the secondary pool (1 to 3 rows per steel) the two differ, and the rejection sampler is the rule. Reason (inputs only): with plain random draws, 22.8% of seeds would contain two rows of one steel (1 − Π_{i=0..9} (360 − 3i)/(360 − i)).

**3. LLM models: four, none to be dropped.**

| Role | Model | ID or weights |
| --- | --- | --- |
| Frontier, Anthropic | Claude Opus 5.5 | `claude-opus-5-5` |
| Frontier, OpenAI | GPT-6.1 Sol | `gpt-6.1-sol` |
| Large open weights | gpt-oss-120b | Hugging Face weights, Apache 2.0 |
| Small open weights | gpt-oss-20b | Hugging Face weights, Apache 2.0; replaces the plan's ~8B model |

- Option (a) adopted: both open-weights models from one family, for a clean size comparison. Stated limitation: three of the four models are from OpenAI, so results may not generalize beyond these two vendors.
- Claude Opus 5.5 rather than Fable: Fable access was suspended from 12 June to 1 July 2026 under US export controls, and a preregistered study needs a model that stays reachable for reruns.
- API only, no chat apps; no tools or browsing; identical prompts for every model.
- Sampling: all four are reasoning models. Pre-stated: reasoning effort medium for GPT-6.1 Sol (checked: options low to max, default medium) and for both gpt-oss models; the Claude thinking setting is fixed in the preregistration; temperature is set only where the API allows it. Reproducibility comes from caching every output and from the repeat elicitations, not from temperature 0. (The research plan's "temperature 0" line is to be updated.)
- Version records: GPT-6.1 Sol has no dated snapshots (checked on the OpenAI model page, 17 Nov 2026; knowledge cutoff 30 April 2026), so its run dates are recorded and all elicitations run in a short window. For Claude, the model ID and run dates. For gpt-oss: Hugging Face commit hash, inference engine and version, quantization and hardware. Exact reruns are claimed only for local runs of the open weights; if a hosted provider serves gpt-oss-120b, the provider is recorded and the claim is dropped for that model. Colab's GPU memory is to be checked before planning the 120b there (it needs about 80 GB).
- Memorization: every model's training data postdate 2014, so all four are assumed to have seen the NIMS data; the memorization controls apply to all four.
- Disclosure in the paper: Claude assisted with the code and prompts; no prompt was tuned against model outputs on the targets.

## Entry 17, 23 Nov 2026: digitizing pass A, comparison with pass C, and the Fig. 17 patch (inputs only)

- **Pass A** (Asad, WebPlotDigitizer) received 23 Nov 2026: Fig. 7 at 1000 to 1300 °F and Figs. 14 to 17 (Mn, Si, Cr, Mo, P), stored in `prior/digitized/pass_asad/` with source headers added and values unchanged. The WebPlotDigitizer project files contain the figures and are not committed.
- **Independence disclosure:**
  - Asad saw the pass C overlay PDF and the values quoted in the pass C message before starting pass A.
  - During pass A, the reviewing chat helped with calibration and curve identification, using only the chart images, never the pass C files.
  - Curve identification is therefore not fully independent between the passes. The point readings in pass A are Asad's own.
  - Pass C recorded its own reading of the Fig. 17 patch before opening any pass A file.
- **Comparison** (`prior/digitize/compare.py`, results in `prior/digitized/comparison/`; differences are pass A minus pass C):
  - Fig. 7 at 1000 to 1300 °F: largest difference 1.4 to 2.0 HV, mean +0.1 to +0.6 HV.
  - Cr at 1000 to 1300 °F: largest 0.7 to 1.2 HV, mean −0.3 to +0.1 HV.
  - All 20 element curves: largest 1.8 HV, mean absolute difference 0.1 to 0.6 HV.
  - No curve where the passes followed different lines.
  - Drawn ends agree within 4% of content, except Mn at 1300 °F (pass A 1.20%, pass C 1.10%).
  - The ΔHV at the drawn end, which rule H holds, differs by at most 0.9 HV.
- **Fig. 7 calibration:** the "100" label is printed beside the bottom frame, but 100 HV is the heavy gridline 13 px above it. Both passes use the gridline.
- **Fig. 17 patch:** confirmed as an inverted region, with gridlines and curves white on black.
  - The one steep white mark that pass C read before opening pass A (0.129%, 3.0 HV) matches pass A's Cr within 0.1 HV, assigned to the same curve.
  - The three shallow marks match pass A's Mo within 0.3 HV, but only on a pixel measurement made after opening pass A. Pass C's blind reading by eye was 0.7 to 0.9 HV higher.
  - Decisions:
    - **Cr at 1300 °F:** pass A's patch readings are primary below 0.15%. They agree with the blind pass C mark.
    - **Mo at 1300 °F:** the Mo curve is extended down to 0.113% using the Mo dashes above the patch, which both passes saw. No row needs Mo below 0.113% (Mo in the data is 0 or 0.15 to 0.24%), so the shallow marks inside the patch decide nothing.
    - **Mn and Si inside the patch:** pass A only. No row needs them (Si at least 0.16%, Mn at least 0.37%).
- **Low contents (as stated by Asad, 23 Nov 2026, in the pass A note):** below the first readable point of a curve, ΔHV is a straight line in content from zero at zero content to that point. This applies to P below 0.02% on every chart, Cr at the 1000 to 1300 °F lower ends, and anything below pass A's first patch reading at 1300 °F. As a sensitivity analysis, pass A's patch readings are replaced by this line.
- **Decisions (Asad, 23 Nov 2026):**
  1. Low-content rule confirmed: below a curve's first readable point, ΔHV is linear from (0, 0) to that point.
  2. Combining passes: the mean of pass A and pass C where both cover a content; the single available pass where only one covers it, flagged per row in the combined file. Rule H holds at the later drawn end, since ink beyond the earlier end was confirmed on the image (for example Mn at 1300 °F, 1.10 to 1.20%).
  3. Rule H applies to every digitized element (Mn, Si, Cr, Mo, P), per chart at that chart's own drawn end, before interpolation in temperature; rule E as sensitivity analysis, in the same scope and order. Gate A's robustness check therefore switches H and E for all elements together.
  4. Cu contributes 0 to the GHP sum (no GHP curve); listed as a limitation.
  5. Second pass for the secondary pool: only the charts the spring steels (420 to 500 °C, 788 to 932 °F) need. Fig. 7 at 1000 °F and Fig. 14 already have both passes, so what remains is Fig. 7 at 700 to 900 °F and Figs. 11 to 13. Either done before Gate A, or secondary-pool results are labelled "single digitizing pass".
- **Combined files** (`prior/digitize/combine.py`, output in `prior/digitized/combined/`): Fig. 7 on C = 0.04 to 1.00% in 0.01 steps; Figs. 11 to 17 on a 0.01-decade content grid plus each curve's two end points, with columns for the combined value, its source (both, A or C) and each pass's value; and a table of each curve's first readable point and x_max. Pass A element readings at or below 0 HV (9 points on Fig. 14 Cr and Si, which pass A's note identifies as axis ink) are dropped. Below 0.18% (pass C's first reading) the 1300 °F Mo curve comes from pass A alone, flagged A. From 0.113 to 0.18% it rests on the Mo dashes above the patch, which pass C saw but left out; its candidate readings (0.113%, 5.9 HV) and (0.144%, 10.8 HV) agree with pass A within 0.8 HV (0.15 and 0.77 HV). 28 confirmatory rows (Mo 0.15 to 0.18% at 650 and 680 °C: 23 SCM at 650 °C, 5 SNCM439 at 680 °C) use this range. Below 0.113% the curve is pass A's patch readings, which no row uses.

## Entry 18, 25 Nov 2026: Lamont chart source, corrected D beyond its drawn end, clamping f (decided by Asad; inputs only)

1. **Lamont charts.** Totten Figs. 5.49 and 5.50, read exactly from their vector paths, are primary. At 19 to 23 mm bars, Totten's centre chart gives a Jominy distance 1.1 to 1.5 mm shorter than ASM Vol. 4 Table 12 for H = 1.0 to 2.0; this gap is recorded. Table 12 is run as a pre-stated, non-gating sensitivity analysis. Table 12 has no half-radius values, so in that analysis only the r/R = 0 end of the interpolation changes.
   - Table 12 checked 25 Nov 2026 (ASM Vol. 4 PDF pp. 214 to 217). Footnote (a): the table lets the user estimate the hardness "at the centers of quenched round bars of different diameters ... For each successive 1/16 in. position, the hardness obtained in the end-quench test would be found at the center of the bar size shown." So it is the bar centre. The table cites no source; the neighbouring Fig. 41 cites Refs. 30 and 50.
2. **Pass A of the Lamont charts** is read on ASM Vol. 4 Fig. 41, an independent rendition of Lamont 1943, not on Totten. It checks curve identification and calibration, and shows whether Totten or Table 12 departs from Lamont. It is reported as pass A minus pass C in mm of Jominy distance at 19 to 23 mm bars, for each H from 0.2 to 2.0 at both r/R, and logged as a comparison of renditions, not a repeat reading.
   - Limitation, noted 25 Nov 2026: Fig. 41 is a 466 × 198 px, 75 ppi JPEG holding both panels, about 0.4 mm of Jominy distance per pixel, and the 19 to 23 mm bars span only about 3 px of its bar-diameter axis. Its reading error is therefore of the same order as the 1.1 to 1.5 mm gap. Its top inch axis also prints "0.025" where 0.25 is meant.
3. **Corrected D beyond its drawn end** (about 1220 °F): the last straight segment is extended linearly to 1256 °F (680 °C); holding the value at the drawn end is the bound. This applies only to the corrected-D sensitivity analysis.
4. **f is clamped to [0, 1]:** f = 0 beyond the zero crossing (the 1200 and 1300 °F lines), and f = 1 where a line is cut at 1.0.
5. **Temperature (decided 25 Nov 2026):** D is evaluated directly at the row's tempering temperature in °F, since it is one continuous curve of two straight segments. For f, each 100 °F line is first clamped to [0, 1] at the row's carbon content, then f is interpolated linearly in temperature between the two lines bracketing the tempering temperature (for example 1200 and 1300 °F for the 650 and 680 °C rows). This is the same order as for GHP: rule first, then interpolation in temperature.
   - Where the order matters: only where the lower-temperature line is still positive and the higher one has passed zero. Clamping first then gives a slightly higher f than interpolating first. Where both lines have passed zero, both orders give f = 0. Counted from inputs on 25 Nov 2026: 2 confirmatory rows at 650 or 680 °C have carbon between the 1300 °F and 1200 °F zero crossings; none is beyond both.

## Entry 19, 27 Nov 2026: hardenability pass A, comparison with pass C, and Totten's centre chart (inputs only)

- **Pass A** (Asad, WebPlotDigitizer) received 27 Nov 2026: 41 CSVs, stored in `prior/digitized/pass_asad_hardenability/` with source headers added and values unchanged.
  - ASM Vol. 4 Fig. 41, both panels, all 9 H curves each (18 files).
  - Athavale D: Paper I Figs. 4 and 9, original and corrected (3 files).
  - Athavale f: Paper I Fig. 5 and Paper II Fig. 3, all ten lines each (20 files). Fig. 5's dashed lines were identified by their order, matched to Paper II Fig. 3.
- **Independence:** the reviewing chat checked pass A by overlay on the images only, found every curve on its ink and correctly identified, and declared pass A final. Pass C's values were kept out of the chat until then. The Lamont comparison is a comparison of renditions (Fig. 41 against Totten), not a repeat reading (entry 18).
- **Comparison** (`prior/digitize/compare_hardenability.py`, results in `prior/digitized/comparison/hardenability_passA_vs_passC.csv`):
  - **f:** all 20 lines within 0.0043 of pass C.
  - **D:** within 0.13 HRC of pass C, on both figures and both curves.
  - **Lamont r/R = 0.5:** Fig. 41 minus Totten Fig. 5.50 is −0.57 to +0.29 mm of Jominy distance at 19 to 23 mm bars for H 0.2 to 1.0, and −0.30 mm for H 1.5 where Fig. 41 covers it. This is agreement within Fig. 41's resolution (about 0.4 mm per pixel).
  - **Lamont r/R = 0:** Fig. 41 minus Totten Fig. 5.49 is +0.85 to +1.46 mm at 19 to 23 mm bars for H 0.2 to 1.5 (means per H +0.85 to +1.43 mm), and +0.45 mm for H 2.0 where Fig. 41 covers it. The difference has the same sign on every curve, so it is systematic.
  - **Against ASM Table 12** (bar diameter at Table 12's distances, J up to 1 in.; H 1.0, 1.5, 2.0, ∞): Fig. 41 minus Table 12 has mean −0.07 to +0.01 in., while Totten minus Table 12 has mean +0.10 to +0.20 in. Over the full 2 in. the means are +0.01 to +0.05 in. and +0.08 to +0.11 in.
  - **Conclusion:** the two ASM sources agree with each other at the centre, and Totten's centre chart is the outlier, by about the 1.1 to 1.5 mm gap logged in entry 18.
- **Totten Fig. 5.49 calibration rechecked:** the chart's abscissa has two inconsistent zeros.
  - The frame (x = 220.4 pt), the printed "0" label (centred at about 219.6 pt) and the zero of the top mm scale (about 220.6 pt) all put J = 0 at the frame.
  - The 1/8 in. gridlines and their ¼, ½, ¾ and 1 labels form a lattice whose zero is at 223.5 pt, 3.1 pt (0.84 mm of J) to the right. Pass C used the lattice.
  - If the curves were drawn with J = 0 at the frame, every Totten centre J is 0.84 mm longer. Then, at 19 to 23 mm bars, Fig. 41 minus Totten becomes −0.35 to +0.50 mm, and Table 12 minus Totten becomes +0.23 to +0.70 mm for H 1.0 to 2.0.
  - So most of the gap is this zero ambiguity in Totten's redraw, and the rest (up to about 0.7 mm) is plausibly shape: each Totten curve is a single cubic Bezier.
  - At r/R = 0.5 the frame and the lattice zero differ by 1.2 pt (0.38 mm) in the opposite direction, within Fig. 41's resolution, which is consistent with the agreement there.
  - Choosing a Totten zero because it matches the other sources would be circular, so neither zero is adopted here.
- **Fig. 41 drawn start:** Fig. 41's curves begin at a Jominy distance of about 2.4 to 3.3 mm. Some high-H curves therefore start above the smallest bars: at r/R = 0, H 2.0 starts at 0.86 in. (21.8 mm); at r/R = 0.5, H 1.5 starts at 0.83 in. (21.1 mm) and H 2.0 at 0.92 in. (23.4 mm).
- **Decisions (Asad, 30 Nov 2026):**
  1. **The r/R = 0 end of the Lamont interpolation** is ASM Vol. 4 Table 12, the bar centre (footnote (a)). ASM Fig. 41 (pass A) is its check. Totten Fig. 5.49 is a sensitivity analysis, read with each of its two candidate zeros as bounds: the gridline lattice (223.5 pt) and the frame (220.4 pt). This replaces entry 18 item 1 for the centre. r/R = 0.5 stays Totten Fig. 5.50. The interpolation therefore mixes two sources at its two ends, stated as a limitation; where the sources can be compared, they agree (Fig. 41 against Table 12 at the centre, Fig. 41 against Totten at half-radius).
  2. **Table 12 in H:** linear interpolation in H between the columns 0.25, 0.45, 1.0, 1.5 and 2.0. All pre-stated H values (oil 0.25 to 0.5, water 0.9 to 1.5) lie inside the columns, so there is no extrapolation. The weakness is that no column lies between 0.45 and 1.0.
     - Check, recomputed for this entry against Fig. 41 pass A at H 0.35, 0.5 and 0.7, which Table 12 lacks: at 19, 21 and 23 mm bars, Table 12 interpolated linearly in H gives a Jominy distance 0.2 to 1.0 mm shorter than Fig. 41 (mean absolute difference 0.70 mm); interpolated in log H, 0.4 to 1.2 mm shorter (0.87 mm). Linear is the closer of the two at our bar sizes.
     - The reviewing chat's figures for this check measure something different: the range of row-by-row differences in bar diameter (Table 12 minus Fig. 41) at Table 12's distances up to 1/2 in., which cover our bars (2/16 to 7/16 in. for H 0.25 to 1.5). Recomputed (corrected 30 Nov 2026, entry 20), that range is −0.02 to +0.16 in. for linear (the reviewer's lower end of 0.01 was slightly off: one H 0.7 row is −0.02) and +0.02 to +0.19 in. for log. Over distances up to 1 in., the per-H mean differences are −0.06 to +0.07 in. (linear) and 0.00 to +0.10 in. (log). All three measures agree: at our bars, linear in H runs slightly on the hardened side of Fig. 41, and closer to it than log H. The choice between the two rules still matters little.
  3. **Table 12 in J:** the equivalent Jominy distance for a bar diameter is found by linear interpolation between Table 12's 1/16 in. rows, after interpolating in H.
  4. **Supporting note for the record, not used to choose:**
     - Totten's "2" label sits at the frame's right edge (408.9 pt), not on the gridline lattice (411.5 pt).
     - On Fig. 5.49, five of the nine curves (H 0.2, 0.35, 0.5, 2.0 and 5.0) begin at 226.3 to 226.5 pt, about 1/16 in. from the frame zero, which is the first Jominy position. The other four begin further right, where the chart cuts them at a bar diameter of 0.5 or 1.0 in.
     - On Fig. 5.50, however, the curves begin at 242.4 to 243.0 pt, which is 0.035 to 0.043 in. from its frame and 0.050 to 0.057 in. from its lattice zero, so there the lattice is nearer to 1/16 in.
     - The start-point argument therefore points different ways on the two charts and settles nothing.
- **Fixes in this round:** SPEC section 9's Crafts and Lamont item no longer says "pass A pending" or lists the two questions entry 18 decided; the older Table 12 paragraph in `prior/digitize/README.md` now points to entries 18 and 19.

## Entry 20, 30 Nov 2026: Gate A moved to 14 Dec 2026 (decided by Asad; no data seen)

- **Slip logged:** Gate A was due 30 Nov 2026 (research plan). It was not held. Still to do before it:
  - transcribe the A255-10 factors;
  - implement the prior, with unit tests for each stage;
  - assemble the non-NIMS validation data (SPEC section 8.1);
  - build the LLM pipeline and run A3 and A4 on all four models (entry 16);
  - run the Gate A computations (SPEC section 8.5).
- **Decision (Asad, 30 Nov 2026):** Gate A is on **14 Dec 2026**. The SPEC is frozen before it. The later dates move by the same two weeks: Gate B (pilot) 21 Dec 2026; Gate C (preregistration on Zenodo) 28 Dec 2026; confirmatory runs 29 Dec 2026 to 18 Jan 2027. The research plan is updated to match.
- **Why the slip:** thoroughness was put first on 16 Nov 2026 (no arm or model dropped). The two-pass digitizing of the GHP and hardenability charts and the Lamont source question (entries 17 to 19) took the time.
- **What has been seen:** nothing new. No NIMS fatigue, strength or hardness data have been opened (entry 10); the order of work is unchanged, so the move does not change what is known when Gate A is computed.
- **Correction in entry 19, decision 2:** the sentence on the reviewing chat's H-interpolation figures said they "were not reproduced". They were a different measure (row-by-row range up to 1/2 in.) and reproduce, except a lower end of 0.01 that should be −0.02 in. The sentence is corrected in place and marked.

## Entry 21, 2 Dec 2026: LLM runs after Gate A, gpt-oss hosting, A255-10 transcription and rules (decided by Asad; inputs only)

- **Seen:** composition columns of the QT rows (C 0.28 to 0.63 wt%, all at 0.01 precision; Si up to 2.05 in SUP7, a spring steel, steel 133). No fatigue, strength or hardness data.
- **Naming:** "Table 12" below is ASM Vol. 4 Table 12 (Lamont centre, entry 19) unless written "A255 Table 12" (the polynomial for A255 Table 7).

**1. A3 and A4 complete after Gate A (Asad, 2 Dec 2026).**
- SPEC section 8.5 tests only the codified prior against s = −TT, so Gate A needs the LLM priors fixed, not computed. Before Gate A: prompts, schema, model settings and pipeline code frozen by commit hash, plus a smoke run of about 10 rows on each of the four models, so a pipeline fault is found before the targets are opened. The research plan's older line about computing A3 and A4 for Gate A is superseded by SPEC 8.5.
- The runs remain on Gate B's path (the pilot needs A3 and A4 scores).
- The data-terms check (third-party APIs and the rented GPU) is done before the smoke run, since the smoke run already sends NIMS input rows (`data/DATA_CARD.md`, open items).
- Prompts, cached responses and logs contain NIMS inputs: kept in gitignored folders (`llm/cache/`, `data/raw/`); API keys in a gitignored `.env`.

**2. gpt-oss hosting (Asad, 2 Dec 2026).**
- Hosted endpoints were checked and not chosen: Together removed gpt-oss-20b from serverless inference on 15 Sep 2026 and schedules gpt-oss-120b for removal on 9 Dec 2026 (docs.together.ai/docs/deprecations, read 2 Dec 2026); DigitalOcean removed 20b on 10 Nov 2026. A host dropping a model mid-study would force a change of provider, which pinning is meant to prevent.
- Decision: gpt-oss-120b and gpt-oss-20b run on one rented 80 GB GPU on Google Colab (Pay As You Go or Pro), A100 80 GB primary. vLLM's gpt-oss recipe states Ampere support (Triton attention, Marlin MXFP4 MoE) and that 120b fits a single A100 80 GB, and also that Ampere support is still being worked on; the smoke run confirms it with the pinned version, and the H100 (Colab Pro+) is used only if it fails. The notebook checks the GPU's memory and stops unless it is 80 GB (Colab also assigns a 40 GB A100, on which 120b does not fit).
- Pinned and logged on every run: GPU type, inference engine version, weights by Hugging Face commit hash, reasoning effort medium (entry 16), date. Both models in the same session. Every response cached to persistent storage as it arrives, so an interrupted session resumes without repeating calls.
- Fallback if no 80 GB GPU is available: Azure Foundry managed compute for both models (GPU quota requested early). Not yet checked in detail.
- Compute estimate, to be replaced by measured throughput after the smoke run: about 640 calls per model in Phase 1 (A3 on the 378 QT rows, 5 × 50 repeats, 5 A4 formulas, 10 smoke rows); about 0.6 to 1.9 million output tokens per model at medium reasoning; 2 to 4 GPU hours with setup, budget 10. Phase 2 (four H2 conditions) adds about 3,000 calls per model.
- GPT-6.1 Sol has no dated snapshots (entry 16): each call logs the date and the returned model and system metadata.

**3. Gate A procedure (agreed 2 Dec 2026; review of 30 Nov).**
- Gate A script tested on synthetic targets only, drawn without any NIMS fatigue values. Permuting the real targets was proposed and rejected: it means loading them. Script frozen by commit hash, then run once on the real targets (SPEC 8.5).
- Bootstrap seed 20261214 (NumPy `default_rng`), 10,000 resamples (SPEC 8.3).
- Added to the end of implementation step 2, before any correlation: the metallography check (SPEC section 3, step 5: the rule at r = 4 mm should flag S35C, S45C and the SMn steels, 42 steels, and no other) and the "not applicable" test (step 4(b)). Inputs only.
- Tests use published worked examples where they exist: A255-10 section 10 (below); Athavale's validation cases are figures, so they become an approximate test after a digitizing pass and are also checked as candidate non-NIMS tempering data (SPEC 8.1).
- Non-NIMS tempering data: inclusion criteria written into SPEC 8.1 before searching; search cut-off 9 Dec 2026; a shortfall is reported as a limitation.

**4. A255-10 transcription (2 Dec 2026).**
- `prior/a255.py`: the generating equations of A255-10 Tables 11 (multiplying factors), A255 Table 12 (IH and 50 % martensite polynomials), 15 and 16 (dividing factors, in. and mm), transcribed from the PDF's text layer.
- Check against the printed tables (`prior/digitize/check_a255.py`; differences only in `prior/digitized/comparison/a255_equations_vs_tables.csv`): Table 2 exact on all 1,010 cells; Table 3 one cell of 837 off by 0.01; Table 6 (C, Mn, Si, Ni, Cr, Mo, Cu, V) 7 cells off by 0.001 to 0.002, all at rounding edges (for example Ni 0.50 gives 1.1815); Table 7 against the A255 Table 12 polynomials: up to 1.3 HRC (IH mean +0.27), because section 10.7 says the polynomial is "a least squares polynomial fit of the data contained in Table 7" while Tables 2 to 6 "are calculated from the equations".
- Worked example (section 10.3, SAE 4118 modified): the printed factors are rounded (Cu 1.04 for 1.0365, V 1.09 for 1.0865) and their product is 1.95 in.; the unrounded equations give 1.93 in. Both are unit tests (`prior/tests/test_a255.py`). IH at 0.22 % C is 45 HRC from Table 7 (section 10.5.1), also a test.

**5. Rules for the A255 calculation (Asad, 2 Dec 2026; SPEC section 3, step 2).**
  1. IH: the printed Table 7 value, looked up at the steel's carbon content (0.01 % steps, all QT rows inside 0.10 to 0.69). The A255 Table 12 polynomial is not used.
  2. D_I: unrounded, from the Table 11 equations. Section 10.6's rounding to 0.1 in. is for reading printed tables.
  3. The inch equations (Table 15) are primary, matching ASM Table 12's 1/16 in. rows; the mm equations (Table 16) are a cross-check.
  4. Between tabulated Jominy positions the dividing factor is linear in J. At 1/16 in. it is 1.00 (IH is defined there), and between 1/16 and 2/16 in. it runs linearly from 1.00 to the 2/16 value. (Corrected by Asad from the first proposal, "1.00 below 2/16", which would put a jump at 2/16.) Our bars map to about 2.3 to 6.5 sixteenths, so this matters only in sensitivity cases with J below 2/16 (r/R = 0.5, water at H 1.5).
  5. Printed tables (A255 Table 7, ASM Table 12) stay out of git: the copy in hand carries another institution's licence stamp and "No further reproductions authorized". They are read at run time from local `pdftotext -layout` extracts in gitignored `refs/` (`prior/refs.py`), and the parsed values, not the raw text (whose layout depends on the pdftotext version), are checked against stored SHA-256 checksums; a mismatch raises. The equation coefficients the code needs are committed. README section "Reference tables" names the editions and tables needed.
- **Second check (2 Dec 2026), done by the reviewing chat as a full machine comparison, not a sample,** on its own `pdftotext` 24.02 extracts of Asad's PDFs; Asad also verified the numbers. No differences:
  - A255-10 Table 11: all 15 equations (coefficients and range limits), including the carbon ranges and the Ni cubic above 1.50 %.
  - A255 Table 12: all 12 polynomial coefficients.
  - Table 15: all 17 J rows, the "To ... incl" limits and the 7.0 in. maximum. Table 16: all 14 J rows, limits and the 177.5 mm maximum.
  - Table 7: all 60 rows (IH and 50 % martensite) returned by `prior/refs.py`, against an independent parse. ASM Table 12: all 32 rows × 6 H columns, likewise. The stored value checksums matched these independently made extracts, so they are not tied to one extraction.
  - `check_a255.py` output reproduced byte for byte.
- **Gap in the checker:** it skips Table 6 rows whose printed entry count differs from 9. The 0.26 % row prints 8 (V has a placeholder after 0.20 %; Zr ends at 0.25 %), so it was skipped in every column. Checked by hand by the reviewing chat and confirmed against the equations here: 0.140, 1.867, 1.182, 1.094, 1.562, 1.78, 1.09 (C, Mn, Si, Ni, Cr, Mo, Cu), all matching.
- **Out of range:** Si 2.05 (SUP7, secondary pool) is above Table 11's 2.00 limit; the code raises there. The spring steels are "not applicable" (step 4(a)) until NIMS sheets 59, 60 and 63 arrive, so this does not affect the confirmatory pool (Si at most 0.35).
- **Also in this round:** SPEC section 9's Lamont digitizing item ticked (decided in entry 19).

## Entry 22, 2 Dec 2026: step 1 implemented (GHP); end-rounding fix in the combined curves (inputs only)

- **Implemented:** `prior/ghp.py`, SPEC section 3 step 1 and step 2 as written: Fig. 7 base linear in C; element curves linear in log10 content; the low-content line below the first readable point; rules H and E per chart at the chart's drawn end, before linear interpolation in °F between the bracketing 100 °F charts; Ni by GHP's line (10 HV per 1.5 %) under both rules; Cu 0; σw = 1.6 HV, and the 640 MPa flat hold as the BO sensitivity analysis. Unit tests in `prior/tests/test_ghp.py` (10 tests; 17 in `prior/tests/` in all).
- **Bug found and fixed in `prior/digitize/combine.py` (entry 17's combination):** each curve's first point and drawn end were rounded to 4 decimals to nearest. Where that rounded outward (for example pass A's 1000 °F P curve ends at 0.25118864, rounded to 0.2512), the end fell just outside the passes' data and was dropped from the combined curve, while `ghp1977_figs11-17_combined_ends.csv` paired the rounded x_max with the value at the previous grid point. 8 of 35 curves had a mismatched end. Fix: ends rounded inward (first point up, drawn end down), with an assertion that each combined curve starts and ends at its recorded ends. Regenerated; Fig. 7 unchanged; 13 rows of the ends file changed. Largest changes: held value at x_max +0.63 HV (1000 °F P, 44.30 to 44.93) and +0.48 HV (1100 °F Mn); first-point values up to −0.43 HV (1000 °F Mo, 3.06 to 2.63, now the two-pass mean). No rule changes; found because `prior/ghp.py` asserts that each curve's ends match the ends file.
- **Run on the QT inputs (composition and tempering temperature only; summary printed, nothing saved):**
  - Table I flags per steel reproduce the SPEC's counts: Cr 75, Ni 30, Si 9.
  - Confirmatory pool (360 rows): predicted HV 203 to 372; no row above 400 HV; rules H and E differ by at most 3.4 HV. All 378 QT rows: 9 rows above 400 HV (the spring steels), H and E differ by up to 11.4 HV.
  - Rule H or E is used on Cr at 1000 to 1300 °F, Mn at 1300 °F and Si at 800 to 1000 °F (the spring steels); the Ni line is extrapolated above 1.5 % for the 30 SNC631 and SNCM steels.
- **Next:** the hardenability chain (A255 D_I, Lamont interpolation, Athavale and Van Aken hybrid with Crafts and Lamont D and f, E140), then the metallography check and the "not applicable" test.

## Entry 23, 2 Dec 2026: inputs and targets split into separate files (reviewer note; no fatigue values seen)

- **Reviewer note (2 Dec 2026):** `data/processed/nims_fatigue_clean.csv` carried the `Fatigue` column beside the inputs. Several of the reviewing chat's checks loaded the whole file into memory; fatigue values were never printed, summarised or used (only column names, compositions and predicted HV were printed).
- **Same check on this repo's working chat:** one whole-file read on 2 Dec 2026, which printed only the column names; every other read this session used `usecols` restricted to inputs. Earlier sessions' reads were not re-audited; what was seen of the targets before 12 Nov is recorded in entries 2 and 5.
- **Change (option (b) of the note, the safer one):** `data/clean_nims.py` now writes `data/processed/nims_inputs.csv` (no target column; asserted) and `data/processed/nims_targets.csv` (`row_id`, `steel_id`, `Fatigue`), and deletes the combined file. Rerun 2 Dec 2026; it printed only the row counts by route and the two files' headers. Before Gate A, every script reads only the inputs file; the targets file is opened only by the frozen Gate A script, and after Gate A by analysis. This makes the exposure rule of entry 10 mechanical rather than a matter of care.

## Entry 24, 2 Dec 2026: hardenability inputs fixed before any steel is computed; Lamont source and zero rule; step 5 flags (decided by Asad; inputs only)

Decisions (Asad, 2 Dec 2026), recorded before the step 4(b) test and the step 5 check were run:

1. **Bar diameter:** the midpoint of each grade's NRIM SR-93-02 range is primary (20.5 mm; SMn438/443 21 mm; SNCM447 19.5 mm). The range ends are folded into the Gate A quench-severity bounds: slow end = low H with the largest bar, fast end = high H with the smallest bar. Both effects act the same way (a larger bar cools more slowly and also puts r = 4 mm at a smaller r/R, nearer the centre), so each end is a true bound and the grid stays the same size. Each robustness end is therefore slightly more extreme than before; stated, since GO requires every combination (SPEC 8.5).
2. **D and f:** the mean of all four readings, both passes and both renditions (D: Athavale Paper I Figs. 4 and 9; f: Paper I Fig. 5 and Paper II Fig. 3). The corrected D (Fig. 9 only) is the mean of the two passes on Fig. 9. Pass A's points are used as polylines for D and fitted by least squares for f, as pass C's lines were (each f line is straight in the source; points on the cut at f = 1 or on the axis at f = 0 are excluded from the fit). The readings agree within 6 °F and 0.13 HRC for D and 0.004 for f (entry 19).
3. **Lamont charts, primary (replaces entry 19 item 1 and entry 18 item 1):** Totten Figs. 5.49 (r/R = 0) and 5.50 (r/R = 0.5) at both ends, read exactly from their vector paths (pass C). ASM Fig. 41 (pass A) is the check.
   - **Why the change:** with the entry 19 rule (ASM Table 12 at the centre, Totten at the half radius), the half radius came out with a longer J than the centre at H 0.25 (5.88 to 6.90 against 5.74 to 6.53 sixteenths at 19 to 23 mm bars) and about equal at H 0.35: a centre cooling as fast as or faster than the half radius, which is impossible. Reviewer finding, reproduced: entry 19's agreement of Table 12 with Fig. 41 at the centre was tested only at H 1.0 to ∞; at Table 12's own oil columns its centre J is 0.6 to 1.3 sixteenths shorter than Fig. 41's (H 0.25: 0.96 to 1.30; H 0.45: 0.62 to 0.75 here; the reviewer's Fig. 41 values differ from these by up to 0.2 sixteenth, from the order of interpolation; the sign of every comparison is the same). The reviewer's table omitted Totten's centre chart.
   - **Zero rule (one rule for both charts):** J = 0 where the chart's own printed scale puts it; where its printed features conflict, the zero that gives a physically possible centre-to-half-radius gradient. Not chosen by agreement with Fig. 41 or Table 12.
     - Fig. 5.49 (r/R = 0): **frame** (x = 220.394 pt). Its features conflict: the printed "0", the "2", the mm scale's zero and the curves' common start 1/16 in. from it sit on the frame; the ¼ to 1 labels sit on the gridline lattice 3.13 pt to the right (entry 19). Only the frame gives the centre a slower cooling than the half radius at every H and bar size; the lattice gives none or an inverted gradient (at H 0.35 centre 4.58 to 5.56 against half radius 4.66 to 5.52; at H 1.1, 1.81 to 2.37 against 1.86 to 2.42). Every pass C centre J (lattice) is shifted by +3.126 / 94.0 in. = +0.532 sixteenth.
     - Fig. 5.50 (r/R = 0.5): **lattice** (x = 238.40 pt), as in the pass C file. Measured on the PDF vector data 2 Dec 2026: ¼ in. gridlines 20.10 pt apart (258.50 to 379.11); the "½", "1" and "1½" labels centred 0.08 to 0.67 pt right of their gridlines; the "2" label (399.0) on the right frame (399.28), which coincides with 2.0 in. on the lattice (399.21); the left frame at 239.61, 1.20 pt inside the scale; the "0" label (centre 233.3) is a corner label that marks neither. Nothing on Fig. 5.50 conflicts with the lattice, so its left frame is treated as a drawing offset, not a zero.
     - Correction for the record: the reviewing chat's first estimate for Fig. 5.50 ("about 0.3 pt") came from label offsets, not the frame-to-lattice distance (exactly 1.20 pt), and its first wording, "frame on both charts", did not fit Fig. 5.50.
   - **Primary gradient** (centre minus half-radius J) at 19 to 23 mm bars, H 0.25 to 1.5: 0.39 to 0.76 sixteenth, positive everywhere (unit-tested).
   - **Pre-stated, non-gating sensitivity analyses:** (a) frame zero on both charts (every half-radius J −0.239 sixteenth, −0.38 mm; gradient 0.62 to 1.00); (b) ASM Fig. 41 at both ends (pass A only, labelled a single reading); (c) ASM Table 12 at the centre with Totten Fig. 5.50 at the half radius (Table 12's oil columns are 0.6 to 1.3 sixteenths shorter than Fig. 41 at the centre; stated); (d) Totten Fig. 5.49 on the lattice zero, labelled physically inconsistent.
4. **Interpolation in H at both ends in the Table 12 order:** at fixed J, bar diameter linear in H between the two bracketing curves, then the J that gives the steel's bar diameter.
5. **Step 5 metallography check, fixed before any steel is computed:**
   - Primary flag: RQ at the test-surface J below the A255-10 Table 7 50 % martensite hardness for the steel's carbon (A255's own threshold; D_I is defined at 50 % martensite).
   - Reported beside it: "not fully hardened" (DF > 1 at the test-surface J, RQ < IH), noting that the SPEC expects most steels to meet it.
   - Threshold-free: RQ/IH at the test surface for every steel (it depends only on composition, bar size and H, so once per steel), and the AUC of that ranking for separating the 42 named steels (S35C, S45C, SMn438/443) from the other 78 confirmatory structural steels, with a steel-level bootstrap 95 % interval (seed 20261214, 10,000 resamples).
   - Reported as found: per flag the 2 × 2 counts against the named set, and the AUC. No pass/fail threshold; a disagreement is a Gate A finding and changes no rule. Computed at the primary inputs and repeated at the two Gate A bounds.
6. **Also recorded:**
   - Quench media: the inputs give THQCr 8 (oil) for SMn438/443 and every alloy steel, and 24 (water) only for S35C, S45C and S55C; the report's phrase "even after rapid water quenching" fits S35C and S45C. This does not change the check.
   - Corrected D at 680 °C (1256 °F; sensitivity only): extended 14.6 HRC, held at the drawn end 13.5 HRC (entry 18 rule).
   - A255 dividing factors above the 7.0 in. ceiling: SNCM439 reaches D_I = 8.74 in. At every distance with a "To ... incl" limit (J up to 12 sixteenths, limits up to 6.6 in.) the factor is 1.00 above the limit, so the "over the limit" rule is applied before the ceiling and no polynomial is extrapolated; above 7.0 in. at a distance with no limit (J 14 and beyond) the code raises.
- **Implementation:** `prior/hardenability.py`, `prior/checks/step5_metallography.py`; tests in `prior/tests/test_hardenability.py` (54 tests in `prior/tests/` in all).
- **Results (2 Dec 2026, inputs only; `python -I prior/checks/step5_metallography.py`; per-steel table in gitignored `work/`):**
  - **Step 4(b):** the rule applies. Steels not fully hardened at the test surface: 97 of 120 at the primary inputs, 103 at the slow bound, 79 at the fast bound. It is never the case that every steel is fully hardened.
  - **J at the test surface:** 2.18 to 5.22 sixteenths at the primary inputs (water-quenched plain carbon steels 2.18; oil-quenched alloy steels about 4.9 to 5.2); 2.69 to 7.13 at the slow bound; 1.59 to 3.43 at the fast bound.
  - **Step 5, counts against the named set (42 named, 78 other):**

    | Inputs | Flag | Named flagged | Other flagged | Named unflagged | Other unflagged |
    |---|---|---|---|---|---|
    | primary | RQ < M50 (primary flag) | 21 | 0 | 21 | 78 |
    | primary | DF > 1 | 42 | 55 | 0 | 23 |
    | slow bound | RQ < M50 | 37 | 7 | 5 | 71 |
    | slow bound | DF > 1 | 42 | 61 | 0 | 17 |
    | fast bound | RQ < M50 | 0 | 0 | 42 | 78 |
    | fast bound | DF > 1 | 42 | 37 | 0 | 41 |

    At the primary inputs the primary flag catches S35C 5 of 12 and SMn438/443 16 of 19, and no S45C (0 of 11).
  - **AUC of RQ/IH** (named steels lower), 95 % steel-level bootstrap: primary 0.964 (0.933 to 0.987); slow 0.962 (0.930 to 0.986); fast 0.976 (0.951 to 0.994).
  - **Median RQ/IH by grade at the primary inputs:** SMn438/443 0.693, S35C 0.773, SCr440 0.836, S45C 0.863, S55C 0.887, SNC631 0.891, SCM435/440 0.985, SNCM439 and SNCM447 1.000. The median M50/IH is 0.745 to 0.774 for every grade, so the primary flag sits at about RQ/IH 0.76.
  - **Reading, as found (no rule changes):** the ranking agrees closely with the metallography: the named grades sit at the bottom, with SMn lowest. The primary flag has no false positives but catches only half the named set, missing every S45C, so at the primary inputs the 50 % martensite threshold sits below where the report's "partly ferritic or bainitic" lies for S45C. Whether that reflects the threshold or the inputs (H, bar size) cannot be told from this check. DF > 1 catches every named steel but also 55 others, as the SPEC expected. S55C, which the report calls fully martensitic, ranks next to S45C (0.887 against 0.863), and SCr440 (0.836) ranks above S45C. Gate A finding; the prior uses the A255 result as specified.

## Entry 25, 2 Dec 2026: full prior assembled per row; round zips exclude data (inputs only)

- **Implemented:** `prior/codified.py`, the codified prior s(x) for a QT row: GHP hardness Q (step 1), the hardenability rule at the test surface and the Athavale and Van Aken hybrid (steps 2 and 3), σw = 1.6 HV. Every pre-stated switch is an argument (rule H or E; primary, slow or fast inputs; D original or corrected, extended or held; Totten or Table 12 centre; zero rule or frame on both charts; E140 extrapolation below HRC 20; σw linear or flat above 400 HV). Spring steels: step 4(a), RT = Q. Tests in `prior/tests/test_codified.py` on synthetic rows only: the prior reduces exactly to GHP for a fully hardened steel; the hybrid never raises hardness above GHP (RT is continuous and non-decreasing in RQ, equal to Q at RQ = IH); the slow bound never gives a harder steel than the primary, nor the primary than the fast bound. 58 tests in `prior/tests/` in all.
- **Run on the 378 QT rows (inputs only; summaries printed, nothing saved to git):**
  - Status at the primary inputs: hybrid 266 rows, fully hardened 69, not applicable below HRC 20 25, step 4(a) 18 (spring steels). Slow bound: 284, 51, 25, 18. Fast bound: 212, 123, 25, 18. Rule H and rule E give the same counts.
  - The 25 rows below HRC 20 are all confirmatory plain carbon steels: S35C at 600 °C (3) and 650 °C (12), S45C at 650 °C (9), S55C at 650 °C (1). The SPEC anticipated this (step 3, HRC 20 rule): these rows stay at GHP in the primary rule, and the E140-extrapolated sensitivity shows the effect.
  - Hardness reduction Q − RT on the confirmatory rows at the primary inputs, median (maximum) by grade, HV: SMn438/443 31.6 (55.1), S35C 18.2 (34.0), SCr440 16.2 (28.0), SNC631 14.8 (23.3), S45C 11.1 (20.9), S55C 5.2 (12.1), SCM435/440 2.1 (19.0), SNCM439 and SNCM447 0.0. Maximum over the confirmatory rows: 55.1 HV primary, 63.2 slow, 29.1 fast.
  - Predicted σw on the confirmatory pool: 324 to 595 MPa under every rule and bound.
- **Round zips (reviewer note, 2 Dec 2026):** the entry 24 zip contained `data/raw/Fatigue-Dataset.csv`, which holds the fatigue values; the reviewing chat did not stage or open it, and deleted the zip's copy. From this round, zips sent for review leave out `data/raw/`, `data/processed/`, `refs/` and `work/` entirely.
- **Next:** the Gate A script (SPEC 8.5), written and tested on synthetic targets only, then frozen; the non-NIMS tempering validation (SPEC 8.1, search cut-off 9 Dec 2026); the LLM pipeline (entries 16 and 21).

## Entry 26, 2 Dec 2026: Gate A script written and tested on synthetic targets (not yet frozen; no fatigue values seen)

- **Script:** `analysis/gate_a.py`, SPEC 8.3 to 8.5 as written. On the 360-row confirmatory pool: overall Spearman ρ (average ranks for ties); the paired steel-level bootstrap of ρ_prior − ρ(−TT); the 100-steel within-TT ρ (mean of ρ at 550, 600 and 650 °C) with its bootstrap interval; GO, Adjust or Reframe under every robustness combination (GO only if GO under all; GO under some counts as Adjust). Reported, not gating: the primary inputs (central H, midpoint bar), ρ of s = −TT and s = C(700 − TT), the 20-steel within-TT ρ, the 100-steel Cr ≤ 0.5 and > 0.5 subgroups, and ρ on the 378-row secondary pool.
- **Bootstrap:** 95 % percentile intervals, resampling steels (all three rows of a steel together; every confirmatory steel has exactly three rows, asserted), 10,000 resamples, each statistic with a fresh NumPy `default_rng(20261214)`, so every combination is evaluated on the same resamples.
- **Exposure guard:** the script reads only `nims_inputs.csv` unless run with `--real`, and `--real` runs only when `--frozen` equals the SHA-256 printed by `python -I analysis/gate_a.py --hash`. The hash covers the script, the prior's code (`prior/codified.py`, `ghp.py`, `hardenability.py`, `a255.py`, `refs.py`) and every digitized input it reads. The real run also refuses any resample count other than 10,000. Only Gate A statistics are printed; no target value is printed or saved.
- **Synthetic tests (targets built from the inputs and random noise, never from NIMS fatigue values; `analysis/tests/test_gate_a.py`):** targets driven by the prior give GO under every combination (ρ about 0.95, ρ − ρ(−TT) about +0.65, within-TT about 0.92); targets driven by −TT alone give Adjust (ρ 0.24 to 0.39, ρ − ρ(−TT) about −0.6, within-TT about −0.05); pure noise gives Reframe (ρ about −0.02). Also tested: the ρ function against SciPy with ties, the decision logic, reproducibility of the bootstrap, and that `--real` is refused without the frozen hash (the refusal comes before the targets file is opened). 65 tests in `prior/tests/` and `analysis/tests/` in all. Run time about 7 s per mode.
- **Open, for Asad before the freeze:** how the robustness combinations treat the two quench media (below). The script currently uses rule H or E × the slow and fast ends applied to every steel together (4 combinations).
- **Freeze:** after review, the code hash is recorded in this log with the commit, and the real run is made once with it.

## Entry 27, 3 Dec 2026: Gate A freeze round (decided by Asad; no fatigue values seen)

Decisions (Asad, 3 Dec 2026), before the freeze:
1. **Robustness combinations:** each quench medium's end varied independently: water slow or fast × oil slow or fast × rule H or E = 8 combinations. This is the literal reading of SPEC 8.5 ("for each quench medium"): the mixed cases shift the water-quenched plain carbon steels against the oil-quenched alloy steels in the overall ranking, which joint ends never test. Each medium's bar-range end stays paired with its H end (entry 24). Replaces the 4 joint combinations of entry 26.
2. **Decision across combinations, stated in SPEC 8.5:** the least favourable outcome. GO only if every combination meets all GO criteria; Reframe if overall ρ < 0.2 under any combination; otherwise Adjust. Replaces the coded "Adjust (overall rho below 0.2 under some combinations)", which the SPEC did not state.
3. **Binding guard (reviewer finding):** in entry 26, `--real` compared `--frozen` with the hash computed at run time, so code edited after the freeze would print a new hash and be accepted. Now: the frozen hash is committed in `analysis/gate_a.frozen`; `--real` runs only if the computed hash equals that file's value and `git status` shows no uncommitted change to any hashed file or to `gate_a.frozen`; the output prints the commit SHA and the Python, NumPy, SciPy and pandas versions. The `--frozen` argument is removed.
4. **Hash scope (reviewer finding):** `data/clean_nims.py`, `data/sentinels.py` and the values of the local `data/processed/nims_inputs.csv` are added. The inputs are hashed by value (read as numbers, floats to 9 significant digits, rows sorted by `row_id`), not by bytes, so the same data written by another pandas version gives the same hash (tested by rewriting the file shuffled and with a different float format). The A255 Table 7 and ASM Table 12 values are covered by the checksums in `prior/refs.py`.
- **Reviewer note for the record:** the reviewing chat's attempt to exercise the `--real` resample-count refusal with the then-current hash was blocked by its environment before execution; nothing ran and the targets file was not opened. `--real` is not exercised before the freeze. The test of the refusal path (`analysis/tests/test_gate_a.py`) runs only while the committed frozen hash does not match the checkout, and is skipped after the freeze.
- **Implementation:** `prior/codified.py` accepts a per-medium case (`{24: 'slow', 8: 'fast'}`); `analysis/gate_a.py` evaluates the 8 combinations. Synthetic run (targets driven by the prior): GO under all 8; the mixed combinations differ from the joint ones as intended (ρ 0.942 for water slow with oil fast, 0.951 for water fast with oil slow, against 0.962 and 0.952 for the joint ends). 67 tests pass.
- **Freeze:** `analysis/gate_a.frozen` holds the code hash computed on 3 Dec 2026 in the working chat's environment. Before the push that freezes it, the reviewing chat recomputes `python -I analysis/gate_a.py --hash` on its own checkout and local inputs; the two must match. The real run is then made once, from a clean checkout of that commit, with `python -I analysis/gate_a.py --real`, under the conditions in entry 28.

## Entry 28, 3 Dec 2026: Gate A frozen at 2e423a7; conditions for the real run (no fatigue values seen)

- **Freeze:** pushed as commit `2e423a7`. Reviewer cross-check (3 Dec 2026): `python -I analysis/gate_a.py --hash` on the reviewing chat's own checkout, with `nims_inputs.csv` regenerated independently from the raw data, prints `d68a2a2243f42f50e30cbeede3e655b346464c50aadefd4c91f415a716cafc43`, equal to `analysis/gate_a.frozen`; the working chat's copy gives the same. 66 tests pass, 1 skipped (the refusal-path test, as designed after the freeze). `--real` has not been run by either chat.
- **Conditions for the real run (Asad, 3 Dec 2026; follows from entry 21):** `python -I analysis/gate_a.py --real` is run once, on or before 14 Dec 2026, and only after:
  1. the LLM pipeline (prompts, JSON schema, model settings, pipeline code) is frozen by commit hash and smoke-tested on about 10 rows per model, after the data-terms check (entry 21; `data/DATA_CARD.md`);
  2. the non-NIMS tempering validation search has closed (cut-off 9 Dec 2026, SPEC 8.1).
  The reason: once the real Gate A has run, it is known how well the codified prior ranks fatigue, and any later choice of prompts or of validation sources could be influenced by that, even unintentionally. Replaces the working chat's statement of 3 Dec that the timing was Asad's call; it was not, given entry 21.
- The freeze is unaffected by this entry: `prior/SPEC.md`, `prior/DECISION_LOG.md` and `README.md` are not among the hashed files.

## Entry 29, 3 Dec 2026: screening rules for the non-NIMS tempering validation (SPEC 8.1), fixed before any hardness value in the Murdoch files is opened (decided by Asad)

- **Material:** Murdoch et al. 2023 dataset (Materials Commons 10.13011/m3-0pcb-2x35; 2,224 rows; obtained by Asad 3 Dec 2026; kept local) and Kang and Lee 2014 (excluded as a data source). Screening so far used composition, temperature, time and source labels only; details and counts in `prior/validation/SEARCH_LOG.md`.
- **Decisions (Asad, 3 Dec 2026):**
  1. **Scope:** strict group (inside GHP Table I: C 0.05 to 0.98, Mn ≤ 1.95, Si ≤ 0.85, Ni ≤ 1.55, Cr ≤ 0.63, Mo ≤ 0.41 wt%) is primary. A beyond-range group, under rule H with rule E beside it, is reported separately. Results are given per group; no headline is pooled across the two.
     - **Bound of the beyond-range group (defined 3 Dec 2026 by the working chat, from compositions only, to replace the A255 10.1.1 limits first used; this validation does not use the hardenability chain):** each element up to the larger of GHP's Table I level and the maximum in the 378-row NIMS QT pool (Mn 1.95, Si 2.05, Ni 2.78, Cr 1.12, Mo 0.41), so the group covers the compositions the prior is actually applied to. NIMS QT maxima from `nims_inputs.csv`: C 0.63, Mn 1.60, Si 2.05, Ni 2.78, Cr 1.12, Mo 0.24, Cu 0.26.
  2. **Unmodelled elements:** rows above V 0.05, W 0, Co 0, Cu 0.55, Ti 0.05, B 0.005 or Al 0.1 wt% are excluded. Cu's limit rests on GHP having no Cu curve (Cu = 0 in the prior). The limits were set after viewing compositions only, before any hardness value.
  3. **Domain:** tempering temperature 371 to 704 °C (GHP's charts, 700 to 1300 °F) and carbon 0.05 to 0.98 % (the digitized Fig. 7 starts at 0.05 %); nothing is extrapolated. Also reported: the subgroup at 538 to 704 °C (1000 to 1300 °F), the charts the confirmatory pool uses.
  4. **Traceability:** a row is used only if its original source confirms a reported 1 h temper (not assumed: every "handbook" and "Grange" row in the file carries 3600 s, Murdoch's stated default), a measured composition (with 0 resolved as absent or not reported), full hardening, and the hardness method. Hardness converted from HRC or HB uses E140 and is flagged. Sources not checkable by 9 Dec 2026 and compilations (Shen2019, Mukherjee, Taghizadeh, unless they cite a checkable primary source) are listed, not used.
  5. **Values:** Murdoch's HV, spot-checked against the original where readable; a difference above 5 HV on a spot-check means that source's values are taken from the original.
  6. **Metrics (no pass/fail):** per row, GHP prediction minus measured (rule H primary, rule E beside it); per source and per group, mean signed error, mean absolute error and RMSE in HV, with counts; group intervals by alloy-level bootstrap (seed 20261214, 10,000 resamples); Spearman ρ within each source that has three or more temperatures. Duplicates removed against sources already in SPEC 8.1 (Athavale; ASM Fig. 9 if a source overlaps). This validates step 1 (GHP, fully hardened) only.
  7. The Murdoch files stay local, out of git (no licence stated); only screening counts and results are committed.
- **Row accounting from inputs (1 h, not "handbook" or "Grange": 200 rows):** 147 inside 371 to 704 °C; 69 after the unmodelled-element rule; of these, 2 below 0.05 % C (Speich), 39 strict (10 alloys: Speich 16, Athavale 8, Tanino 7, Mukherjee 6, Goodall 1, Taghizadeh 1), 17 beyond-range (5 alloys: Athavale 15, Chi 1, Euser 1), and 11 outside both groups (Kwon 9, Mo 2.10 and 4.25 %; Goodall 2, Mo 0.50 %). In the 538 to 704 °C subgroup: 20 strict, 9 beyond-range. These counts precede the traceability checks, which can only remove rows. The reviewing chat's note that the first counts (69 → 39 + 58) did not add up was correct: 58 was strict plus beyond under the A255 bound, and the 11 rows were not named.
- **Also (3 Dec 2026):** after a workspace reset the NIMS data were re-fetched and re-cleaned (`fetch_nims.py`: raw SHA-256 b7438823…1fda4, as recorded); `python -I analysis/gate_a.py --hash` on the regenerated inputs again gives the frozen `d68a2a22…cafc43`.

## Entry 30, 14 Dec 2026: strict carbon floor; the validation search closed; source checks (screening written before any hardness value was opened)

- **Strict carbon floor (Asad, 14 Dec 2026):** the strict group's carbon range starts at 0.12 %, GHP's lowest tested iron-carbon alloy ("Results for iron-carbon alloys with carbon content ranging from 0.12 to 0.97 pct", GHP p. 1776; Table I), not at 0.05 %, where the digitized Fig. 7 starts. The 0.05 % figure in entry 29 came from the digitized curve, not from what GHP tested. Speich's 0.057 and 0.097 % C alloys (8 rows) leave the strict group and are outside both groups (they are also far below the lowest NIMS carbon, 0.28 %). Strict group before source checks: 31 rows, 8 alloys.
- **Independence of Speich 1969 from GHP Fig. 7 (reviewer's request, 3 Dec 2026):** GHP's Fe-C base comes from GHP's own alloys ("The measured hardness of each specimen is represented by a point", Fig. 1, charted as Fig. 7). GHP cites Speich only as ref. 6, Speich and Leslie 1972, for the epsilon-carbide to cementite change near 600 °F, a mechanism, not data. The point is moot for this round: Speich 1969 was not checked (below).
- **Search closed 9 Dec 2026 (SPEC 8.1; entry 29, rule 4).** No PDF was obtained for any paywalled or blocked source by the cut-off. Sources found but not checked are listed and not used:
  - Speich 1969 (strict 8 rows after the floor; OneMine, paid), Tanino and Nishida 1968 (strict 7; J-STAGE free access, but the PDF is blocked to the working chat and was not supplied), Mukherjee et al. 2012 (strict 6; Elsevier; possibly a compilation), Taghizadeh et al. 2013 (strict 1; Elsevier; an ANN study whose 18 points may be the authors' own), Goodall 2020 (strict 1; the Birmingham eTheses PDF is open, but its bot protection blocked the working chat on 14 Dec), Chi et al. (beyond 1; DTIC report ADA201606 blocked), Euser et al. 2022 (beyond 1; Springer subscription).
- **Athavale (Missouri S&T dissertation, Paper I; Murdoch ref. 25), checked in the original:**
  - Composition measured: "Steel chemistry was measured by optical emission spectroscopy performed by Nucor Steel Arkansas" (Table 1: SAE 1045, 8620, 4130, 4142, 5160, with C, Mn, Si, P, Cr, Ni, Mo, V, Cu). The five alloys in Murdoch's "Athavale" rows have the Table 1 carbon contents (0.21, 0.29, 0.39, 0.46, 0.55).
  - 1 h temper reported: "Subsequent tempering was performed for one hour at various temperatures between 204°C (400°F) and 649°C (1200°F) inclusive."
  - Fully hardened: Jominy end-quench bars (ASTM A255-10); the initial hardness IH is the measured as-quenched J1 hardness. Athavale's experimental Q is "the maximum measured tempered hardness observed at (J1, J2, or J3)", one value per steel and temperature, which matches the structure of Murdoch's rows (one per alloy and temperature). Stated limitation: J2 and J3 are near the quenched end but not guaranteed fully martensitic in every steel.
  - Hardness method: Rockwell C on ground faces, the average of two opposing faces. Murdoch's values are in HV, so a conversion was applied by Murdoch with an unstated method: the rows are flagged as converted (entry 29, rule 4).
  - Correction for the record: the working chat's 3 Dec note that "8620 was not tempered" was wrong; Fig. 11(b) shows SAE 8620 tempered results.
  - The dissertation prints no table of Q values; they appear only inside three Jominy-profile figures: Fig. 7(a) SAE 1045 at 427 °C, Fig. 7(b) SAE 4142 at 593 °C, Fig. 10 SAE 5160 at 593 °C (J3 used for Q). These are the readable spot-check points (entry 29, rule 5).
- **Rows to be used (Athavale only):** strict 8 (SAE 1045 and 8620 at 371, 427, 482 and 538 °C); beyond-range 15 (SAE 4130, 4142 and 5160; Cr 0.86, 0.86 and 0.65 %). Fewer than the 31 strict rows available before the source checks; the shortfall is the pre-stated limitation. ASM Fig. 9 (SPEC 8.1) is handled separately and is not part of this round.
- **Spot-check (entry 29, rule 5), after the screening above was written; the first hardness values opened:** Murdoch's HV converts back to HRC exactly by E140 Eq. (A1.1), so Murdoch used E140. Against the three readable figures (read to about ±0.5 HRC on the 1 HRC grid):
  - SAE 1045, 427 °C (Fig. 7(a)): Murdoch 391.0 HV = 40.0 HRC; figure J1 40.0 HRC (J2 39.6, J3 32). Difference 0.0 HV.
  - SAE 4142, 593 °C (Fig. 7(b)): Murdoch 287.1 HV = 28.0 HRC; figure J1 28.0, J2 27.8, J3 28.5 HRC.
  - SAE 5160, 593 °C (Fig. 10(a)): Murdoch 287.1 HV = 28.0 HRC; figure J1 28.0, J2 28.2, J3 29.8 HRC.
  - So Murdoch's values are the **tempered J1 hardness**, not Athavale's Q (the maximum over J1 to J3; for 5160 that is J3, 13.2 HV higher). Read as J1 values, all three agree within reading precision, so the 5 HV rule does not trigger. J1 is the position whose as-quenched hardness is the measured IH (fully martensitic), which fits "fully hardened" better than Q; the rows are used as J1 values and the limitation above (J2, J3) no longer applies. As-quenched J1 hardness in the figures: 1045 59, 4142 55, 5160 61 HRC.
- **Results (14 Dec 2026; `prior/validation/`; step 1, GHP, on Athavale's Table 1 compositions, which Murdoch's match within 0.005 % for every element the file gives (it has no P column; P is taken from Table 1); rules H and E identical, since no element exceeds a curve's drawn end here). Error = GHP prediction − measured, HV:**

  | Group | Rows (alloys) | Mean signed error [alloy bootstrap 95 %] | MAE | RMSE | 538 to 704 °C: rows, mean signed error |
  |---|---|---|---|---|---|
  | Strict (SAE 1045, 8620) | 8 (2) | −1.5 [−13.1, +10.1] | 18.3 | 21.0 | 2, −5.8 |
  | Beyond-range (SAE 4130, 4142, 5160; Cr 0.65 to 0.86 %) | 15 (3) | +21.8 [+10.6, +31.6] | 27.9 | 30.6 | 9, +33.6 |

  Per steel, mean signed error (MAE), HV: 1045 −13.1 (17.5); 8620 +10.1 (19.1); 4130 +24.7 (32.6); 4142 +31.6 (31.6); 5160 +10.6 (19.3). Spearman ρ within each steel (3 to 6 temperatures): 1.00 for every steel except 8620 (0.80); within the source (23 rows), 0.893. The alloy-level bootstrap has only 2 and 3 alloys per group, so its intervals are rough.
- **Reading, as found (no rule changes):** in the strict group GHP is close to unbiased, with a typical error of about 20 HV (about 2 HRC). For the chromium steels beyond GHP's tested Cr (0.63 %) it predicts too hard, increasingly so at high temperature: +34 HV on average at 538 to 704 °C, about +54 MPa in σw. Athavale reports the same difficulty ("Difficulty predicting 649°C (1200°F) tempered hardness of chromium steels was also apparent in 'complex' steels", dissertation p. 34). For Gate A this is the relevant caution: 67 of the 120 confirmatory steels have Cr above 0.63 % (SCM435/440 29, SNCM439 14, SNC631 10, SCr440 8, SNCM447 6; 75 of all 132 QT steels; corrected 14 Dec 2026, entry 31), so the codified prior may rank Cr steels too high against plain carbon steels at the same tempering temperature, which would weaken the within-TT ρ. This is evidence about the prior's likely error, recorded before Gate A; under SPEC 8 the validation is a check, not a fitting set, and nothing in the prior is changed in response to it.

## Entry 31, 14 Dec 2026: corrections to entry 30 (reviewer); Gate A moved to 4 Jan 2027

- **Count:** entry 30's reading said "75 of the 120 confirmatory steels have Cr above 0.63 %". 75 is the count over all 132 QT steels; in the 120 confirmatory steels it is 67 (SCM435/440 29, SNCM439 14, SNC631 10, SCr440 8, SNCM447 6; checked on `nims_inputs.csv`). Corrected in place and marked.
- **Wording:** the README status line and the entry 30 commit message (`2e0f166`) call GHP "unbiased" on the plain and low-Cr steels. That rests on 2 alloys and 8 rows with an interval of −13.1 to +10.1 HV; "no clear bias" is what the data support. The README line is corrected; the commit message cannot be changed and is superseded by this entry.
- **Gate A date (Asad, 14 Dec 2026):** Gate A moves from 14 Dec 2026 to **4 Jan 2027**, and every later date by the same three weeks: Gate B (pilot) 11 Jan 2027; Gate C (preregistration on Zenodo) 18 Jan 2027; confirmatory runs 19 Jan to 8 Feb 2027; Phase 2 9 Feb to 1 Mar 2027; extensions and preprint 2 to 29 Mar 2027. Reason: on 14 Dec the conditions of entry 28 were not met: the data-terms check and the LLM pipeline freeze and smoke run were not done, after a pause in work of about eleven days. The validation search (condition 2) closed on 9 Dec and is reported in entry 30. Nothing about the targets has been seen; the order of work is unchanged. The research plan is updated to match.


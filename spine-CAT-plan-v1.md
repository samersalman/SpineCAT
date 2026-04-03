╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌
 SpineCAT: Spine-Specific Physical Function Computer Adaptive Test

 Context

 You need a patient-reported outcome questionnaire for your spine clinic that
 measures physical function pre- and post-operatively. PROMIS-PF does this
 well but is copyrighted and requires licensing for electronic clinical use.
 Your research (PROMIS-Methods.md) establishes that building an independent
 instrument using the same psychometric methods (IRT/GRM/CAT) with original
 items is legally clear. No open-access, IRT-calibrated spine-specific
 physical function item bank currently exists — this fills a genuine gap.

 Deliverable: Pure Python CAT engine + 50 original questionnaire items +
 simulated IRT parameters. No web framework, no database, no UI — just the
 core logic you can run locally and eventually wrap in any interface.

 Cost: $0. All tools are free and open-source.

 ---
 What We're Building

 1. Item Bank: 50 Original Items (item_bank/items_v1.json)

 50 independently written items across 9 subdomains, each with a 5-point
 response scale ("Without any difficulty" → "Unable to do"). All items use
 capability-based stems ("Are you able to...") with no time-bound recall
 period — matching PROMIS convention.

 Subdomains and item counts:

 ┌───────────────────────┬───────┬────────────────────────────────────────┐
 │       Subdomain       │ Items │                  Why                   │
 ├───────────────────────┼───────┼────────────────────────────────────────┤
 │ Mobility / Lower      │ 12    │ Core physical function (walking,       │
 │ Extremity             │       │ stairs, distance)                      │
 ├───────────────────────┼───────┼────────────────────────────────────────┤
 │ Self-Care / Daily     │ 8     │ ADLs (dressing, bathing, household     │
 │ Activities            │       │ tasks)                                 │
 ├───────────────────────┼───────┼────────────────────────────────────────┤
 │ Upper Extremity       │ 5     │ Reaching, gripping — cervical spine    │
 │ Function              │       │ relevance                              │
 ├───────────────────────┼───────┼────────────────────────────────────────┤
 │ Sitting Tolerance     │ 5     │ PROMIS gap — critical for disc         │
 │                       │       │ patients                               │
 ├───────────────────────┼───────┼────────────────────────────────────────┤
 │ Standing Tolerance    │ 5     │ PROMIS gap — critical for stenosis     │
 │                       │       │ patients                               │
 ├───────────────────────┼───────┼────────────────────────────────────────┤
 │ Bending / Twisting /  │ 5     │ Spine-specific axial loading           │
 │ Lifting               │       │ activities                             │
 ├───────────────────────┼───────┼────────────────────────────────────────┤
 │ Sleep & Positioning   │ 3     │ Night pain, finding comfortable        │
 │                       │       │ position                               │
 ├───────────────────────┼───────┼────────────────────────────────────────┤
 │ Positional            │ 3     │ Flexion vs. extension — distinguishes  │
 │ Sensitivity           │       │ pathology types                        │
 ├───────────────────────┼───────┼────────────────────────────────────────┤
 │ Transitional          │ 4     │ Sit-to-stand, rolling in bed, getting  │
 │ Movements             │       │ in/out of car                          │
 └───────────────────────┴───────┴────────────────────────────────────────┘

 Each item gets simulated IRT parameters (discrimination a and four thresholds
  b1–b4) derived from published PROMIS-PF parameter distributions, assigned by
  clinical difficulty tier.

 2. CAT Engine (Python, ~400 lines of core math)

 Five modules implementing the exact same algorithm PROMIS uses:

 cat_engine/grm.py — Graded Response Model probability functions
 - Computes P(response = k | theta) for all 5 categories
 - Samejima's GRM: boundary curves → category probabilities by differencing

 cat_engine/scoring.py — EAP theta estimation
 - Expected A Posteriori with standard normal prior
 - 81 quadrature points from θ = -4.0 to +4.0 (step 0.1)
 - Returns theta estimate + standard error after each response
 - Log-sum-exp trick for numerical stability

 cat_engine/information.py — Fisher Information
 - Item-level and test-level information at any theta
 - Used by MFI item selection to pick the most informative next item

 cat_engine/selection.py — Item selection
 - Maximum Fisher Information (MFI): pick the unadministered item with highest
  information at current theta
 - First item: highest information at θ = 0 (population mean)
 - Optional content balancing across subdomains

 cat_engine/stopping.py — Stopping rules
 - Minimum: 4 items
 - Maximum: 12 items
 - Precision threshold: stop when SE < 0.30 (reliability ≈ 0.91)

 cat_engine/session.py — Session orchestrator
 - Ties everything together into a stateful test session
 - Tracks administered items, current theta, SE
 - Produces final T-score: T = 10θ + 50 (50 = population mean, SD = 10)

 3. Simulated IRT Parameters (scripts/generate_params.py)

 Since we don't have calibration data yet, parameters are generated from
 published distributions:
 - Discrimination a: sampled from truncated Normal(mean=2.8, SD=0.6,
 bounds=[1.5, 4.5])
 - Thresholds assigned by difficulty tier (easy/moderate/hard/very hard) with
 minimum 0.4 spacing
 - All scores labeled "provisional" until real calibration replaces them

 4. Runner Script (run_cat.py)

 A simple command-line script to run the CAT interactively:
 - Presents one question at a time in the terminal
 - Shows current theta/T-score after each response
 - Displays final score report with confidence interval
 - Stores all responses to a JSON file for future calibration data collection

 5. Scoring & Comparison (scoring/)

 - T-score transformation with 95% confidence intervals
 - Pre/post change score computation
 - MCID flagging (using provisional 5 T-score point threshold)

 ---
 File Structure

 PROMs-survey/
 ├── PROMIS-Methods.md              # Your existing research (unchanged)
 ├── item_bank/
 │   ├── items_v1.json              # 50 items + simulated IRT parameters
 │   └── schema.json                # JSON Schema for validation
 ├── cat_engine/
 │   ├── __init__.py
 │   ├── grm.py                     # GRM probability functions
 │   ├── scoring.py                 # EAP theta estimation
 │   ├── information.py             # Fisher Information calculations
 │   ├── selection.py               # MFI item selection
 │   ├── stopping.py                # Stopping rules
 │   ├── session.py                 # CAT session orchestrator
 │   └── item_bank.py               # Item bank loader
 ├── scoring/
 │   ├── __init__.py
 │   ├── t_score.py                 # T-score transformation
 │   └── change_score.py            # Pre/post comparison, MCID
 ├── scripts/
 │   └── generate_params.py         # Generate simulated IRT parameters
 ├── tests/
 │   ├── test_grm.py                # Verify GRM math
 │   ├── test_scoring.py            # Verify EAP against known values
 │   ├── test_session.py            # Full CAT simulation tests
 │   └── fixtures/
 │       └── reference_values.json  # Known-answer test data
 ├── data/
 │   └── responses/                 # Stored patient responses (for future
 calibration)
 ├── run_cat.py                     # Interactive CLI to run the questionnaire
 ├── requirements.txt               # numpy, scipy
 └── README.md                      # Setup and usage instructions

 ---
 Implementation Order

 Step 1: GRM Math + EAP Scoring

 Build grm.py and scoring.py. Verify EAP estimates against known-answer test
 cases. This is the mathematical foundation — everything depends on it being
 correct.

 Files: cat_engine/grm.py, cat_engine/scoring.py, tests/test_grm.py,
 tests/test_scoring.py

 Step 2: Fisher Information + Item Selection + Stopping

 Build the remaining CAT algorithm modules.

 Files: cat_engine/information.py, cat_engine/selection.py,
 cat_engine/stopping.py

 Step 3: Item Bank

 Write 50 original items organized by subdomain and difficulty tier. Generate
 simulated IRT parameters. Store as versioned JSON.

 Files: item_bank/items_v1.json, item_bank/schema.json,
 scripts/generate_params.py, cat_engine/item_bank.py

 Step 4: Session Orchestrator + Runner

 Tie everything together. Build the interactive CLI runner.

 Files: cat_engine/session.py, run_cat.py

 Step 5: Scoring & Reporting

 T-score transformation, change scores, MCID comparison.

 Files: scoring/t_score.py, scoring/change_score.py

 Step 6: Validation

 Run Monte Carlo simulation with 1,000 simulated respondents. Verify:
 - Median test length: 4–6 items
 - Mean SE < 0.35
 - Theta recovery correlation > 0.90
 - No items with extreme exposure rates (>0.40)

 ---
 Verification Plan

 1. Unit tests: GRM probabilities sum to 1.0 for all theta values; EAP with
 uniform responses returns theta ≈ 0; Fisher information is positive and peaks
  near threshold midpoints
 2. Known-answer tests: Pre-compute EAP estimates for specific response
 patterns with known item parameters; verify Python matches to 4+ decimal
 places
 3. Monte Carlo simulation: 1,000 simulated respondents at known theta values
 → verify recovery accuracy, test length distribution, and SE distribution
 4. Clinical face validity: You review all 50 items for clinical relevance,
 clarity, and appropriate difficulty ordering
 5. Interactive test: Run through the CLI yourself as a "patient" at different
  severity levels — verify the CAT selects sensible items and produces
 reasonable T-scores

 ---
 Dependencies

 Only two Python packages needed (both free):
 - numpy — array math, quadrature grid
 - scipy — normal distribution PDF for prior weights

 That's it. No frameworks, no databases, no servers.

 ---
 Important Notes

 - All scores are provisional until you collect 750+ patient responses and run
  real IRT calibration
 - Item provenance: Every item is independently written. None are copied or
 adapted from PROMIS. You should document your review/refinement process for
 legal safety
 - Future calibration path: The data/responses/ directory collects response
 data. When you have enough data, you can calibrate real IRT parameters using
 the R mirt package (free) or Python's girth package (free) and swap them into
  a new items_v2.json
 - The items I draft are starting points — you should refine them based on
 your clinical expertise and ideally run them past colleagues and patients
 before clinical use
╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌

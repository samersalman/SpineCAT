# Building an open-source alternative to PROMIS Physical Function for spine surgery

**An independently developed, IRT-calibrated Computer Adaptive Test can legally replicate PROMIS-PF's measurement efficiency while filling critical content gaps for spine surgery patients — and no such instrument exists yet.** The PROMIS Physical Function item bank, despite NIH funding, is copyrighted by the PROMIS Health Organization with restrictions on modification and commercial electronic deployment. However, copyright law protects only specific item wording, not the underlying construct of physical function or the psychometric methods used. The complete development pipeline — from qualitative item generation through IRT calibration to CAT deployment — can be executed with open-source tools (R packages mirt, catR, lordif) and deployed on the open-source Concerto platform. With **750–1,000 spine surgery patients** for IRT calibration and a well-designed item bank of 40–60 items, a new instrument can match PROMIS-PF's 4-question, 40-second administration while adding spine-specific content (sitting tolerance, positional sensitivity, bending/twisting) that PROMIS-PF conspicuously lacks.

---

## How PROMIS-PF was built: from 1,860 candidate items to a 4-question adaptive test

The PROMIS Physical Function item bank emerged from one of the most methodologically rigorous psychometric development programs in healthcare. Funded through the NIH Roadmap Initiative via cooperative agreements with NIAMS, the project was led by David Cella at Northwestern University (Statistical Coordinating Center) and James Fries at Stanford (Physical Function domain lead), with six primary research sites contributing.

**The item generation pipeline was exhaustive.** Researchers identified **329 assessment instruments** containing physical function content across multiple clinical specialties, extracting approximately **1,860 candidate items** from 165 relevant instruments. Through a "binning and winnowing" process, 1,560 items were eliminated as redundant, condition-specific, or vague. Surviving items were rewritten to standardized present-tense stems ("Are you able to...") with uniform 5-point response scales. Expert panels reviewed items across four subdomains: instrumental activities of daily living, mobility/lower extremity function, back and neck (central) function, and upper extremity function. Cognitive interviews assessed clarity and relevance, and all items were targeted at a sixth-grade reading level using the Lexile Analyzer.

**Field testing administered 168 physical function items** plus 30 legacy items (10 from the SF-36 PF-10, 20 from the HAQ-DI) to the Wave 1 calibration sample. After excluding items with skewness problems, unidimensionality violations, and poor fit statistics, **124 items survived into the final PROMIS-PF v1.0 bank** through seven iterative rounds of IRT model fitting. The current v2.0 bank contains **165 items**, expanded with 35 items from the PASTOR project (including "elite" physical function items like running ten miles) and 8 re-introduced items.

### The Graded Response Model and its parameters

PROMIS-PF uses **Samejima's Graded Response Model (GRM)**, a two-parameter logistic IRT model for ordered polytomous responses. Each item yields a discrimination parameter (*a*) and four threshold parameters (*b₁* through *b₄*) corresponding to the boundaries between the five response categories. The bank's mean discrimination is remarkably high at **a = 3.17 (SD = 0.70)**, reflecting the quality of item development and unidirectional keying. Item thresholds span approximately T-score 10 to 57, with most items providing maximum information around T-score 30 (two standard deviations below the population mean). The most informative item — "Do chores such as vacuuming or yard work" — has *a* = 4.72 and maximum information of 5.58.

Calibration used **MULTILOG Version 7** with marginal maximum likelihood estimation. Item fit was evaluated using the S-G² statistic computed via the SAS macro IRTFIT, with items flagged for misfit if test statistics were significant in at least two of three sub-samples. Additional retention criteria required factor loadings ≥ 0.70 in one-factor CFA, correlation ≥ 0.50 with a global physical function item, and residual correlations < 0.25 for local independence.

### CAT implementation achieves reliability of 0.91 in four questions

The PROMIS CAT uses **Maximum Fisher Information (MFI)** for item selection, evaluated at the current Expected A Posteriori (EAP) theta estimate. Scoring employs EAP estimation with a standard normal prior (μ = 0, σ = 1), using 81 quadrature points bounded from θ = −4 to +4 in 0.1 increments. The posterior mean provides the theta estimate, and the posterior standard deviation provides the standard error. Scores are transformed to the T-score metric: **T = 10θ + 50**, where T = 50 and SD = 10 represent the US general population mean.

**Standard stopping rules** require a minimum of **4 items**, a maximum of **12 items**, and terminate when the posterior standard error falls below **0.30** (equivalent to reliability ≈ 0.91 on the theta metric, or SE < 3.0 on the T-score metric). A 10-item CAT achieves precision comparable to **α = 0.95** across more than four standard deviations of the measurement range, correlating r = 0.98 with the full item bank IRT score. The median administration is approximately **4–6 items in 40–44 seconds** — a 75% reduction from the ODI's 169 seconds.

### Calibration on 21,133 adults anchored to the US population

The Wave 1 calibration study (July 2006–March 2007) enrolled **21,133 adults**, with 16,065 answering at least two physical function items (15,817 after excluding inattentive respondents). Each item was administered to more than 2,200 respondents. The sampling used a two-arm design: a full-bank arm (7,005 persons answering 56 items each) and a block arm (14,128 persons answering randomly selected 7-item blocks). The primary recruitment channel was the **Polimetrix/YouGov Internet Panel** (19,601 subjects), with 54.7% from the general population and 45.3% oversampled from chronically ill populations, matched to 2000 US Census distributions for gender, age, race/ethnicity, and education. An additional **1,532 subjects** were enrolled at four clinical research sites.

---

## The IP landscape: what PROMIS protects and what it cannot

Understanding PROMIS intellectual property is essential for determining the legal boundaries of building an independent instrument. The copyright, trademark, and licensing structures are layered across multiple entities.

**The PROMIS Health Organization (PHO)**, a 501(c)(3) non-profit formed in 2008 by PROMIS principal investigators, holds copyright over "tests, test protocols, test items, norms, norms tables, scoring programs, scoring keys (including scoring algorithms, scale definitions, scale membership, and scoring directions), score reports, software, and other PROMIS-related materials." The **US Department of Health and Human Services** owns the registered trademarks PROMIS® and Patient-Reported Outcomes Measurement Information System®. Northwestern University's Department of Medical Social Sciences serves as the operational provider through HealthMeasures, distributing instruments and managing the Assessment Center API.

**Free uses require no permission:** paper administration of English measures for any purpose, and electronic administration for non-commercial research studies. **Permission (HEAP — HealthMeasures Electronic Administration Permission) is required** for programming PROMIS into digital platforms for registries, routine clinical outcome measurement, or quality measurement — even for non-commercial users. **All commercial electronic use** requires written licensing, with fees determined by quote based on purpose, server count, and language. Epic integration carries annual license fees based on institution size. The terms explicitly prohibit adapting, altering, modifying, or creating derivative works without written permission.

### What copyright cannot protect

Despite the breadth of PHO's copyright claims, fundamental principles of copyright law create clear space for independent instrument development:

- **Constructs are ideas, not expression.** Under 17 U.S.C. § 102(b), copyright cannot protect ideas, concepts, procedures, systems, or methods of operation. "Physical function" is a construct — anyone can measure it.
- **IRT item parameters are factual data.** Under *Feist v. Rural Telephone* (1991), facts are not copyrightable. Published discrimination and threshold values are empirical findings, not creative expression.
- **Mathematical methods are unprotectable.** The EAP scoring algorithm, T-score transformation (T = 10θ + 50), and Maximum Fisher Information item selection are mathematical procedures freely usable by anyone. Only specific software code implementations receive copyright protection.
- **The scènes à faire doctrine** holds that when certain expressions are standard or necessary to convey an idea — such as asking about difficulty walking to measure physical function — they are not protectable.
- **The merger doctrine** applies when an idea can only be expressed in limited ways. For simple health status questions, there may be few meaningfully different ways to ask about certain activities.
- **Independent creation is a complete defense.** If items are developed through an independent process — documented qualitative research, patient interviews, literature review — even substantial similarity does not constitute infringement.

**The critical safeguard:** never start from PROMIS items and modify them. Instead, conduct independent qualitative research and write wholly original items. Document this process meticulously. The MMSE/PAR dispute — where Psychological Assessment Resources aggressively enforced copyright on the Mini-Mental State Examination — provides the most instructive precedent. PAR's enforcement led to widespread adoption of independently developed alternatives (MoCA, SLUMS, Mini-Cog), and **no reported case has successfully prevented someone from independently developing a new instrument measuring the same construct with different wording.**

NIH funding does **not** create public domain rights for copyrightable works. Under NIH grants policy (Section 8.2.1), recipients may copyright works developed under grants without NIH approval. The Bayh-Dole Act applies only to patentable inventions, not copyrighted works. While some scholars have argued that NIH-funded instruments should be freely available, this remains a recommendation rather than law.

---

## The open-access instrument landscape reveals a significant gap

A thorough survey of existing physical function instruments reveals that **no open-access, IRT-calibrated item bank for spine-specific physical function currently exists** — making this a genuine unmet need.

### Truly public domain instruments

Only two widely used physical function instruments are genuinely public domain. The **RAND-36** (identical items to the SF-36, maintained by the RAND Corporation) is freely available without charge or permission, with IRT-based scoring available through the RAND-36 Health Status Inventory. The **Roland-Morris Disability Questionnaire** (RMDQ) is completely public domain with no permissions required, covering low back pain disability in 24 items. The **SRS-22r** (Scoliosis Research Society) is free without licensing requirements. The **FAAM** (Foot and Ankle Ability Measure) is nonproprietary and was developed using IRT.

### Commonly assumed "free" instruments that are actually restricted

The **Oswestry Disability Index** is copyrighted by Jeremy Fairbank and managed through the Mapi Research Trust — free for individual clinical use and unfunded research, but requiring fees for funded research and commercial deployment. The **NDI** has similar restrictions through Mapi. The **DASH/QuickDASH** is owned by the Institute for Work & Health (Toronto) with commercial licenses costing CAD $1,250–$1,500 annually. The **SF-36v2** requires paid licensing from QualityMetric/IQVIA. **KOOS/HOOS** require permission from Mapi even for academic use, though the short forms **KOOS-JR and HOOS-JR** are nonproprietary. The **EQ-5D** commercial license for 20+ languages costs €127,000. The **NIH Toolbox** is classified as trade secret material with iPad app subscriptions starting at $599.99/year.

### Open-source CAT deployment platforms

**Concerto** (University of Cambridge Psychometrics Centre) is the most accessible free option — a fully open-source, R-based CAT platform with MySQL backend, supporting GRM and other IRT models, deployable on HIPAA-capable AWS infrastructure. R packages **catR** and **mirtCAT** provide complete CAT simulation and real-time administration capabilities, with mirtCAT offering a Shiny GUI for web deployment. Custom R Shiny applications offer maximum flexibility for CAT deployment with mirt/catR as backend engines.

---

## The complete pipeline for building a de novo spine-specific CAT

Building a psychometrically rigorous IRT-based CAT instrument requires a systematic 10-phase development pipeline, achievable with entirely open-source tools and a total sample of approximately **2,000–3,000 patients** across all phases over **3–5 years**.

### Phase 1–4: Qualitative foundation (months 1–12)

**Construct definition** should operationalize physical function for spine surgery patients using the ICF framework, explicitly including subdomains that PROMIS-PF undercovers: positional tolerance (sitting, standing), axial loading activities (bending, twisting, lifting), transitional movements (sit-to-stand, bed mobility), sleep positioning, and prolonged posture tolerance. The construct should be defined broadly enough to cover cervical, thoracic, and lumbar pathologies.

**Item generation** combines literature review of existing spine instruments (ODI, NDI, COMI, Quebec Back Pain Disability Scale, Spine Functional Index), semi-structured patient interviews (**n = 20–30** across the severity spectrum), focus groups (**4–6 groups, n = 40–65 total** including clinician groups), and expert panel input. Target **100–150 candidate items** for a desired final bank of 40–60 items — generating approximately 2–3× the intended bank size.

**Expert panel review** requires **6–10 experts** (spine surgeons, physiatrists, physical therapists, outcomes researchers) rating each item on a 4-point relevance scale. Retain items with Item-level Content Validity Index (I-CVI) ≥ 0.78 and target Scale-level CVI ≥ 0.90. Experts also assess clarity, simplicity, and content balance across subdomains.

**Cognitive interviewing** uses think-aloud and verbal probing techniques across **2–3 iterative rounds of 8–10 participants each** (total n = 15–30). Each item should be reviewed by at least 5 participants. Focus on comprehension of item stems, appropriateness of response options, and relevance of the recall period.

### Phase 5–6: Quantitative calibration (months 12–24)

**Pilot field testing** with **n = 200–300** participants provides initial classical test theory screening: item-total correlations (retain ≥ 0.30), Cronbach's alpha (target ≥ 0.90), floor/ceiling effects (< 15% at extremes), and exploratory factor analysis (items loading < 0.40 flagged). This phase identifies problematic items before the expensive IRT calibration study.

**IRT calibration** is the most resource-intensive phase, requiring **N = 750–1,000 spine patients** for Graded Response Model fitting. Simulation evidence consistently shows N = 500 as the minimum for adequate GRM parameter recovery, with N ≥ 1,000 providing excellent stability. For a 50-item bank with 5 response categories (250 total parameters), the 10:1 respondent-to-parameter ratio suggests N = 2,500, but empirical simulations demonstrate this is unnecessarily conservative.

The R package **mirt** is the recommended calibration tool:

```r
library(mirt)
fit <- mirt(data = item_responses, model = 1, itemtype = "graded", SE = TRUE)
coefs <- coef(fit, IRTpars = TRUE, simplify = TRUE)  # a, b1, b2, b3, b4
M2(fit)                    # Model fit: RMSEA ≤0.06, CFI ≥0.95
itemfit(fit, method = "S_X2")  # Item fit statistics
```

**Dimensionality** should be assessed with confirmatory factor analysis (single-factor model in lavaan) and bifactor modeling. The ratio of eigenvalue 1 to eigenvalue 2 should exceed 4:1 for essential unidimensionality. **Local independence** is evaluated via Yen's Q3 statistic, with |Q3| > 0.20 indicating problematic local dependence. **Item fit** uses the S-X² statistic with RMSEA.S-X² < 0.06 as the adequacy threshold.

### Phase 7–8: DIF analysis and CAT simulation (months 24–30)

**Differential Item Functioning analysis** requires minimum **N = 200 per group** (500+ preferred) to detect meaningful DIF across sex, age, race/ethnicity, education, surgical status (pre- vs. post-operative), and diagnosis type. The R package **lordif** implements iterative hybrid OLR/IRT DIF detection:

```r
library(lordif)
dif_result <- lordif(resp.data = item_responses, group = demographics$sex,
                     criterion = "R2", R2.change = 0.02, model = "GRM")
```

Items with ΔR² ≥ 0.02 (McFadden pseudo-R²) should be removed or retained with group-specific parameters.

**CAT simulation** uses Monte Carlo methods with **1,000–10,000 simulated respondents** at known theta values. The R package **catR** implements the complete simulation:

```r
library(catR)
stop <- list(rule = c("precision", "length"), thr = c(0.3, 12))
test <- list(method = "EAP", itemSelect = "MFI", priorDist = "norm", priorPar = c(0, 1))
sim <- simulateRespondents(thetas = rnorm(1000), itemBank = bank, model = "GRM",
                           start = start, test = test, stop = stop, final = final)
```

Key metrics include median test length (target: 4–6 items), mean SE, correlation of true versus estimated theta (target: ≥ 0.95), bias, RMSE, and item exposure rates. **Content balancing** can be implemented via constrained CAT (Kingsbury & Zara method) to ensure proportional representation across subdomains (mobility, self-care, upper extremity, axial function).

### Phase 9–10: Validation and responsiveness (months 30–48)

Validation requires **N = 300–500** with concurrent administration of PROMIS-PF (expected r ≥ 0.75–0.90), ODI/NDI (expected r = 0.65–0.80, negatively signed), and SF-36 PF (expected r = 0.70–0.85). Known-groups validity should demonstrate medium-to-large effect sizes (d = 0.5–1.0) between preoperative and 3-month postoperative patients, and between disability severity groups. Test-retest reliability requires ICC ≥ 0.85 in stable patients assessed 2–4 weeks apart (n ≥ 50).

**MCID estimation** should use both anchor-based methods (patient global impression of change as primary anchor, requiring anchor-outcome correlation ≥ 0.30) and distribution-based methods (0.5 SD of baseline scores, 1 SEM). For context, PROMIS-PF MCID in spine surgery populations ranges from **3.5 to 8 T-score points**, with ~5 points most commonly used.

### Response scale design recommendations

Use **5 response categories** (the PROMIS standard for physical function), providing four threshold parameters per item in the GRM. Capability-based stems ("Are you able to...") with anchors "Without any difficulty" / "With a little difficulty" / "With some difficulty" / "With much difficulty" / "Unable to do" are well-established. The recall period should be capability-based (frameless: "Are you able to...") rather than time-bound for physical function items, consistent with PROMIS-PF convention. Include items spanning the full difficulty spectrum — from basic ADLs (getting out of bed, using the toilet) through vigorous activities (running, heavy lifting) — to minimize floor and ceiling effects.

---

## Why spine patients need more than generic physical function measurement

PROMIS-PF has been validated in spine surgery populations with generally favorable psychometric properties across studies enrolling more than **10,000 combined spine patients**. Brodke et al. (2017, n = 1,607) showed PROMIS-PF CAT floor effects of just 3.86% versus the ODI's catastrophic **44.24%** floor effect. Completion time averaged 44 seconds versus 169 seconds for the ODI. Hung et al. (2014, n = 438) confirmed essential unidimensionality in spine patients with item reliability of 1.00. Khalifeh et al. (2019, n = 2,770) — the largest surgical cohort — found mean preoperative PF scores of 34.9 (15.1 points below population mean) with **+5.7 point improvement** at late follow-up.

### The responsiveness problem is real

Despite strong cross-sectional psychometric properties, PROMIS-PF shows **consistently lower responsiveness than the ODI** in decompression patients, with standardized response means of 0.03 (early) to 0.68 (late) for PROMIS-PF versus stronger effects for PROMIS Pain Interference (SRM −0.52 to −0.87). Vaishnav et al. (2020, n = 421 MIS lumbar patients) found PROMIS-PF responsiveness lower than ODI at all time points in decompression cohorts, though equivalent in fusion cohorts. This responsiveness gap is the most frequently cited limitation and likely stems from content gaps — PROMIS-PF simply does not ask about the activities that change most after spine surgery.

### Critical content gaps drive the case for a spine-specific bank

The most significant gap is **sitting tolerance**. The ODI directly measures sitting endurance on a 6-point scale; PROMIS-PF has no dedicated sitting items. For lumbar disc patients, sitting tolerance is often the most disabling limitation and among the first functions to improve after decompression. Similarly, **standing tolerance**, **bending and twisting**, **sleep positioning**, **driving tolerance**, and **positional sensitivity** (the differential impact of flexion versus extension on symptoms — crucial for distinguishing stenosis from disc pathology) are either absent or poorly represented. For deformity patients, **self-image** (captured by SRS-22 but not PROMIS-PF) is a critical outcome domain.

Correlations between PROMIS-PF and legacy spine instruments are strong but imperfect: r = −0.72 to −0.89 with ODI (strengthening over time), r = −0.60 to −0.72 with NDI, and r = 0.57–0.76 with SF-12 PCS. These correlations confirm convergent validity but also indicate meaningful non-overlapping variance — the instruments are measuring related but not identical constructs.

**No IRT-calibrated item bank specifically designed for spine-related physical function in degenerative spine conditions currently exists.** The SCI-QOL/SCI-FI banks cover spinal cord injury but not degenerative surgical populations. SpineTango uses the COMI (a brief classical measure) rather than an IRT item bank. This represents a genuine unmet need in spine outcomes measurement.

---

## Licensing your instrument for maximum clinical impact

The optimal licensing strategy depends on prioritizing adoption over revenue. The MMSE case — where aggressive copyright enforcement paradoxically accelerated adoption of free alternatives — provides a cautionary tale against restriction.

**Creative Commons CC-BY 4.0** is the recommended license for the instrument items, scoring instructions, and IRT parameters. This permits any use, including commercial deployment, requiring only attribution. For the CAT software engine, **MIT or Apache 2.0 open-source licenses** provide analogous freedom for code. Publishing all item parameters and calibration data as open-access factual data (which are not copyrightable regardless) maximizes reproducibility. Registering the instrument name as a **trademark** prevents misuse and brand confusion while keeping all content open.

For quality control, a contributor license agreement for translations and adaptations maintains psychometric integrity. This approach — open content, protected name — mirrors successful open-source software models and aligns with recommendations from Newman and Feldman (Stanford Technology Law Review, 2013), who argued that publicly funded medical tools should use copyleft or similar licenses to guarantee freedom of distribution.

### The complete recommended technology stack

All primary tools are free and open-source:

| Component | Tool | Cost |
|-----------|------|------|
| IRT calibration | **mirt** (R package) | Free |
| DIF analysis | **lordif** (R package) | Free |
| CAT simulation | **catR** (R package) | Free |
| CFA/dimensionality | **lavaan** (R package) | Free |
| CAT deployment | **Concerto** (Cambridge) or **mirtCAT** (R Shiny) | Free |
| Data collection | **REDCap** (institutional license, widely available) | Free at most institutions |

---

## Conclusion: a clear path forward with no legal barriers

The path to an independent, open-source, spine-specific physical function CAT is legally clear and methodologically well-defined. **Copyright protects PROMIS's specific item wording but cannot prevent measurement of the same construct with independently developed items.** The psychometric methods — GRM calibration, EAP scoring, MFI item selection — are mathematical procedures freely available to anyone. IRT item parameters are empirical facts that cannot be copyrighted. The complete development pipeline can be executed with open-source software at approximately **2,000–3,000 patient encounters** across all phases.

Three design decisions will most influence the new instrument's clinical value. First, **including spine-specific content domains** (sitting tolerance, positional sensitivity, bending/twisting, sleep positioning) should directly address PROMIS-PF's responsiveness deficit by measuring the activities that change most after surgical intervention. Second, **calibrating on a diverse spine surgery population** — across cervical, thoracic, and lumbar pathologies, decompression and fusion procedures, and multiple demographic groups — will support broad applicability. Third, **including a subset of PROMIS-PF items verbatim** (with appropriate permission) during calibration enables IRT linking to place scores on the PROMIS metric, allowing direct comparability with the vast existing PROMIS literature while adding spine-specific precision. If PROMIS items cannot be co-administered, equipercentile linking via concurrent administration of PROMIS short forms provides an alternative bridge. The result would be the first IRT-calibrated, adaptive physical function measure designed specifically for the spine surgery population — filling a gap that the field's two largest systematic reviews have identified but that no existing instrument addresses.
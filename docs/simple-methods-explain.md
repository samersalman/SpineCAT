# SpineCAT & PROMIS — Methods Explained Simply

---

## Part 1: What is PROMIS Physical Function?

### What is it?

PROMIS stands for **Patient-Reported Outcomes Measurement Information System**. It's a set of questionnaires that ask patients how they're doing — not through blood tests or X-rays, but through their own words.

**PROMIS-PF** is the Physical Function piece. It measures one thing: **how well can you do everyday physical activities?** Walking, climbing stairs, getting dressed, carrying groceries — that kind of stuff.

### Who built it?

The **US National Institutes of Health (NIH)** funded it. David Cella at Northwestern University and James Fries at Stanford led the work, with six research sites helping. They tested it on **21,133 adults** to make sure it worked. It took years and millions of dollars.

Even though taxpayers funded it, the **PROMIS Health Organization** (a nonprofit formed by the researchers) holds the copyright. You can use it on paper for free, but if you want to put it in an app or electronic health record for clinical use, you need permission and sometimes have to pay.

### What does it actually look like?

A patient sits down and sees a question like:

> **Are you able to walk for 15 minutes?**
>
> - 5 — Without any difficulty
> - 4 — With a little difficulty
> - 3 — With some difficulty
> - 2 — With much difficulty
> - 1 — Unable to do

That's it. Every question follows that same pattern:
- **"Are you able to..."** (the stem)
- **Five choices** from "no problem" to "can't do it"

The patient answers, and then... here's the clever part.

### The smart part: it picks the next question based on your last answer

This is what makes it a **Computer Adaptive Test (CAT)**, not just a regular survey.

Imagine a teacher giving a math test. If a student gets an easy problem right, the teacher gives a harder one. If they get it wrong, the teacher gives an easier one. The teacher zeros in on exactly what level the student is at — fast.

PROMIS-PF does the same thing. If you say walking 15 minutes is easy, it might ask about running. If you say walking is hard, it might ask about getting out of a chair. It **adapts to you**.

The result: most patients only answer **4 to 6 questions** and it takes about **40 seconds**. But it's as accurate as if they'd answered all 165 questions. That's the magic of the math behind it (called Item Response Theory, or IRT).

### The big item bank

Behind the scenes, PROMIS-PF has a bank of **165 questions** (they call them "items"). The computer picks from this bank. They started with 1,860 candidate questions, threw out duplicates and bad ones, tested 168, and kept 124 in version 1. Version 2 expanded to 165.

Not every patient sees the same questions. The computer picks the best ones for each person.

### The four subdomains

The 165 items cover four areas of physical function:

| Subdomain | What it covers | Examples |
|---|---|---|
| **Mobility / Lower Extremity** | Walking, stairs, balance | "Walk a block on a flat surface" |
| **Upper Extremity** | Arms, hands, grip | "Open a jar that has been tightly closed" |
| **Instrumental Activities of Daily Living** | Household tasks, errands | "Do chores such as vacuuming or yard work" |
| **Central (Back & Neck)** | Core body function | "Reach into a high cupboard" |

### The score

Your answers get turned into a **T-score**:
- **50** = average US adult
- Every **10 points** = one standard deviation
- A score of **40** means you're doing worse than average
- A score of **60** means you're doing better than average

Typical spine surgery patients score around **35 before surgery** (well below average) and improve about **5-6 points** after surgery.

### The different forms

PROMIS-PF comes in a few flavors:

| Form | What it is |
|---|---|
| **CAT** | The adaptive version — computer picks questions (4-12 items). Most efficient. |
| **Short Forms** (SF) | Fixed sets of 4, 6, 8, 10, or 20 pre-chosen items. No computer needed — works on paper. Less precise than CAT. |
| **Full Item Bank** | All 165 items. Used for research, never for clinical practice (way too long). |

### Why it matters — and why it's not enough for spine

PROMIS-PF is excellent for general physical function. But it has blind spots for spine patients:

- **No sitting tolerance questions** — huge for disc patients
- **No standing tolerance questions** — huge for stenosis patients
- **No bending/twisting/lifting** — the core spine activities
- **No sleep positioning** — common complaint
- **No positional sensitivity** — whether bending forward vs. backward makes it worse (which tells you what kind of spine problem someone has)

That's why SpineCAT exists: it uses the **exact same math and methods** as PROMIS-PF but with original questions written specifically for spine patients, filling those gaps.

---

## Part 2: How Computer Adaptive Testing Works

### The basic idea

Think of a really good teacher giving a spelling test.

If the student spells "cat" correctly, the teacher doesn't waste time on "dog." She jumps to "elephant." If the student gets "elephant" right, she tries "surveillance." If the student misses that, she tries something in between — maybe "restaurant."

After just 4 or 5 words, the teacher knows almost exactly what level the student is at. She didn't need to give all 200 words on her list.

A CAT does the same thing, but with math instead of a teacher's intuition.

---

### The three parts that make a CAT work

Every CAT has three moving parts working together, like gears in a clock:

**1. The Item Bank — the shelf of all possible questions**

This is the full list of questions the computer can choose from. Each question has been pre-measured so the computer knows two things about it:

- **How hard is it?** (called the *difficulty* or *thresholds*) — "Walk on a flat surface" is easy. "Run two miles" is hard.
- **How good is it at telling people apart?** (called *discrimination*) — Some questions are sharp: they cleanly separate people who are doing well from people who aren't. Other questions are blurry: everyone answers them about the same way regardless of ability. Sharp questions are more valuable.

These two properties — difficulty and discrimination — are the **IRT parameters**. They're like a fingerprint for each question. More on how you get them in a moment.

**2. The Scoring Engine — the brain that estimates where you are**

After each answer, the computer recalculates its best guess of your ability level. This is called **theta** — just a number on a scale, usually from about -4 (very low function) to +4 (very high function).

The method PROMIS uses is called **Expected A Posteriori (EAP)**. Here's what it does in plain terms:

> Imagine a number line from -4 to +4, with 81 evenly spaced dots. Each dot is a possible "true ability" you might have. Before any questions, the computer thinks all dots near the middle are most likely (it assumes you're probably average — that's the "prior").
>
> After you answer a question, some dots become more likely and others less likely. If you said walking is easy, dots on the low end get dimmer. Dots on the higher end get brighter.
>
> After each new answer, the computer updates all 81 dots again. Your estimated theta is the **weighted average** of where the bright dots are. The **spread** of the bright dots tells the computer how sure it is — a tight cluster means high confidence, a wide spread means it's still uncertain.

That spread is the **Standard Error (SE)**. It shrinks with every question answered.

**3. The Item Selector — the picker that chooses what to ask next**

After updating its estimate, the computer looks at every unused question in the bank and asks: *"Which question would teach me the most about this person right now?"*

The method is called **Maximum Fisher Information (MFI)**. The intuition:

> Each question is most informative at a certain ability level. A question about running two miles tells you a lot if you're testing an athlete, but tells you nothing about someone who can't stand up — they'll obviously say "unable to do" and you learn nothing new.
>
> So the computer finds the question whose "sweet spot" is closest to where it currently thinks you are. That question will shrink the uncertainty the most.

**Then the loop repeats:** ask the question, record the answer, re-estimate theta, pick the next best question.

**4. The Stopping Rule — when to quit**

The loop stops when one of these happens:
- The computer is **confident enough** (SE drops below a threshold)
- A **minimum** number of questions have been asked (so it doesn't stop after just 1)
- A **maximum** number has been reached (so the patient isn't stuck forever)

---

### How PROMIS tuned these dials

PROMIS-PF made specific choices for each part:

| Component | PROMIS-PF's choice |
|---|---|
| Item bank | 165 items, each with 5 response categories |
| IRT model | Samejima's Graded Response Model (GRM) — handles 5-point scales |
| Parameters per item | 1 discrimination (*a*) + 4 thresholds (*b1–b4*) = 5 numbers per item |
| Scoring | EAP with 81 quadrature points from -4 to +4, standard normal prior |
| Item selection | Maximum Fisher Information |
| Minimum items | 4 |
| Maximum items | 12 |
| SE threshold | 0.30 on the theta scale (= reliability of ~0.91) |
| Score reporting | T-score: multiply theta by 10, add 50. So theta = 0 becomes T = 50 (average American) |

**How they got the parameters (the "weights"):**

This is the expensive part. They gave all 165 questions to **21,133 real people** — a mix of healthy adults and people with chronic conditions, matched to the US Census. Then they used statistical software (MULTILOG) to fit the Graded Response Model. The software finds the *a* and *b* values that best explain the pattern of real answers. Items that didn't fit well — where the math's predictions didn't match reality — were thrown out. Seven rounds of this.

The result: each surviving item has an *a* value (average 3.17, which is high — meaning PROMIS items are very sharp) and four *b* values that tell the computer exactly where on the ability scale that item is most useful.

---

### Where SpineCAT stands right now

SpineCAT uses **identical methods** to PROMIS. Same model, same scoring, same selection algorithm, same stopping rules. Here's the direct comparison:

| | PROMIS-PF | SpineCAT (current) |
|---|---|---|
| IRT model | GRM | GRM |
| Scoring | EAP, 81 points, N(0,1) prior | EAP, 81 points, N(0,1) prior |
| Item selection | MFI | MFI (with optional content balancing) |
| Stopping | min 4, max 12, SE < 0.30 | min 4, max 12, SE < 0.30 |
| T-score formula | T = 10*theta + 50 | T = 10*theta + 50 |
| Item bank | 165 items, 4 subdomains | 50 items, 9 subdomains |
| **Parameters** | **From 21,133 real people** | **Simulated (not real yet)** |

That last row is the critical difference.

### How the current parameters were generated

Since we don't have real patient data yet, the parameters were **simulated** using a script (`scripts/generate_params.py`, seed=42). Here's what it does:

- Each item has a **difficulty tier** (easy, moderate, hard, very hard) assigned by hand based on clinical judgment about how challenging the activity is
- The script samples a discrimination *a* from a range matching that tier (e.g., easy items: *a* between 2.0–2.8, hard items: 2.8–3.8)
- Thresholds are anchored to tier-specific locations on the theta scale and then jittered randomly by +-0.2
- Minimum spacing of 0.4 between consecutive thresholds is enforced so categories don't collapse

These simulated parameters are **plausible** — they're in the right ballpark based on what real PROMIS items look like — but they don't reflect how actual spine patients would respond. The Monte Carlo validation (`scripts/monte_carlo_validation.py`) confirms the engine works correctly with these parameters, but "works correctly with fake data" is not the same as "measures real patients accurately."

### The plan to get real parameters

From `spine-CAT-plan-v1.md` and `PROMIS-Methods.md`, the roadmap is:

1. **Pilot field test (n = 200–300 spine patients)** — Give all 50 items to every patient. Classical screening: throw out items with poor item-total correlations (< 0.30), floor/ceiling effects (> 15%), or low factor loadings (< 0.40).

2. **IRT calibration (n = 750–1,000 spine patients)** — Fit the GRM to real response data using the R package `mirt`. This replaces every simulated *a* and *b* with values derived from how real patients actually answered. Items that don't fit the model get removed.

3. **DIF analysis** — Check that the items measure the same way across groups (male vs. female, young vs. old, pre-op vs. post-op). Items that behave differently for different groups get flagged or removed.

4. **CAT simulation with real parameters** — Re-run the Monte Carlo validation with the real calibrated parameters to confirm 4–6 items still reach the SE < 0.30 target.

5. **Validation (n = 300–500)** — Give SpineCAT alongside PROMIS-PF and the ODI to the same patients. Check that scores correlate as expected and that SpineCAT detects surgical improvement (responsiveness).

6. **MCID estimation** — Determine how many T-score points of change actually matter to patients (currently provisional at 5 points).

Until step 2 is done, the T-scores SpineCAT produces are **internally consistent but not clinically meaningful** — they measure a real construct using sound math, but the ruler hasn't been calibrated against real patients yet.

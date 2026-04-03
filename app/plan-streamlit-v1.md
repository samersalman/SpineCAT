╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌
 SpineCAT Streamlit Web App — Implementation Plan
                                                          
 Context                                                
                                                         
 SpineCAT is a working spine-specific Computer Adaptive
 Test (CLI-only today). The goal: create a polished,
 patient-facing web app on Streamlit Community Cloud
 (free), backed by a public GitHub repo. The app wraps
 the existing CATSession API — no engine changes needed.

 Key decisions:
 - Audience: Patients (simple UX, large touch targets,
 minimal jargon)
 - Data: Download-only (JSON) — no server-side storage
 - Results: Show T-score + confidence interval +
 plain-language interpretation
 - Repo: Public (required for free Streamlit Cloud)

 ---
 Step 1: Create .gitignore

 Standard Python + macOS + Streamlit ignores. Exclude
 data/responses/ (local session files), __pycache__,
 .DS_Store, venv/, .env.

 ---
 Step 2: Create .streamlit/config.toml

 Streamlit theme matching our clinical blue palette:
 - Primary color: #2563eb
 - Background: #ffffff
 - Secondary background: #f8fafc
 - Text color: #1e293b
 - Font: monospace (Streamlit's built-in monospace
 option, supplemented by JetBrains Mono via CSS)

 ---
 Step 3: Create app.py (~300 lines)

 Single-file Streamlit app with 3 phases managed via
 st.session_state.phase:

 Phase 1 — Welcome Screen

 - SpineCAT logo/title in JetBrains Mono
 - Brief description: "A spine-specific assessment of
 physical function"
 - What to expect: "4-12 questions, about 2 minutes"
 - Response scale explanation (1-5 with labels)
 - Large "Begin Assessment" button
 - on_click callback initializes CATSession in
 session_state

 Phase 2 — Assessment (one question per screen)

 - "Question N of 4–12" header
 - Progress bar: n_items / max_items
 - Item stem displayed large and clear
 - Subdomain shown as a subtle badge (e.g., "Mobility /
 Lower Extremity")
 - 5 large, full-width buttons for responses (not radio
 buttons — one tap, immediate advance)
   - Styled tall (60px+) for mobile touch targets
   - Labels: "1 — Unable to do" through "5 — Without any
 difficulty"
   - Each button's on_click calls
 session.record_response(), checks completion, advances
 or transitions to results
 - No back button (CAT item selection depends on prior
 responses — going back would invalidate the adaptive
 sequence)

 Phase 3 — Results Dashboard

 - T-Score displayed large (e.g., "Your Score: 62.4")
 - Plain-language interpretation based on T-score range:
   - < 30: "Well below average — significant limitations"
   - 30-40: "Below average — notable limitations"
   - 40-45: "Slightly below average"
   - 45-55: "Average physical function"
   - 55-60: "Above average"
   - 60-70: "Well above average"
   ▎ 70: "Excellent physical function"
 - 95% Confidence Interval — visual bar on a 20-80 scale
 with point estimate marker
 - Reliability shown as percentage (e.g., "Reliability:
 92%")
 - Assessment details: items administered, stop reason
 - Expandable section: list of all questions + responses
 - Download Results button (st.download_button → JSON)
 - "Start Over" button → resets session_state

 Styling (CSS injection via st.markdown)

 - Font: JetBrains Mono via Google Fonts @import
 - Color palette: Clinical blue (#2563eb), white
 background, dark slate text (#1e293b), light gray
 surfaces (#f8fafc)
 - Layout: Centered narrow column, generous whitespace
 - Hide defaults: Streamlit header, footer, hamburger
 menu hidden via CSS
 - Mobile-first: Large buttons (60px+), readable font
 sizes, no tiny click targets
 - Custom cards: Results displayed in styled div cards,
 not default st.metric

 Session State Keys

 phase: "welcome" | "assessment" | "results"
 session: CATSession instance
 current_item: dict (current item to display)
 item_number: int (question counter)

 Critical Pattern

 All state mutations in on_click callbacks (not inline
 after st.button()). This avoids Streamlit's rerun timing
  bug where the UI renders before the state update.

 ---
 Step 4: Update requirements.txt

 Add streamlit>=1.32 (needed for st.radio index=None
 support and modern features). Keep existing numpy>=1.20
 and scipy>=1.7.

 ---
 Step 5: Create README.md

 Brief, professional README for the public GitHub repo:
 - What SpineCAT is (1-2 sentences)
 - Live demo link (Streamlit Cloud URL — added after
 deployment)
 - How to run locally (pip install -r requirements.txt &&
  streamlit run app.py)
 - CLI usage (python run_cat.py)
 - Project structure overview
 - License note / disclaimer (research prototype, not
 FDA-cleared)

 ---
 Step 6: Initialize Git + Push to GitHub

 1. git init
 2. git add relevant files (excluding data/responses/)
 3. Initial commit
 4. gh repo create SpineCAT --public --source=. --push

 ---
 Step 7: Deploy to Streamlit Community Cloud

 - User connects GitHub account at share.streamlit.io
 - Points to repo, branch main, entry point app.py
 - App goes live at
 https://<username>-spinecat.streamlit.app

 ---
 Files Modified / Created

 ┌────────────────────────┬────────┬─────────┐
 │          File          │ Action │  Lines  │
 ├────────────────────────┼────────┼─────────┤
 │ app.py                 │ Create │ ~300    │
 ├────────────────────────┼────────┼─────────┤
 │ .streamlit/config.toml │ Create │ ~10     │
 ├────────────────────────┼────────┼─────────┤
 │ .gitignore             │ Create │ ~25     │
 ├────────────────────────┼────────┼─────────┤
 │ README.md              │ Create │ ~40     │
 ├────────────────────────┼────────┼─────────┤
 │ requirements.txt       │ Modify │ +1 line │
 └────────────────────────┴────────┴─────────┘

 No changes to any existing engine code (cat_engine/,
 scoring/, item_bank/, tests/, scripts/).

 ---
 Verification

 - streamlit run app.py launches locally
 - Complete assessment flow: welcome → 4-12 questions →
 results
 - T-score, CI, reliability, interpretation all display
 correctly
 - Download JSON produces valid results file matching
 engine output
 - "Start Over" resets to welcome screen cleanly
 - Mobile responsive (Chrome DevTools mobile view)
 - python -m pytest still passes (no engine regressions)
 - git push to GitHub succeeds
 - Streamlit Cloud app loads and runs
╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌
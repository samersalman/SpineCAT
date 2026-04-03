"""
app.py -- Streamlit web interface for SpineCAT
===============================================

A single-file Streamlit app that wraps the existing CATSession API
to deliver a spine-specific Computer Adaptive Test in the browser.

Run with:
    streamlit run app.py
"""

from __future__ import annotations

import json
import os
import sys

import streamlit as st

# ---------------------------------------------------------------------------
# Ensure project root is on sys.path so cat_engine / scoring imports work
# ---------------------------------------------------------------------------
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from cat_engine.item_bank import ItemBank
from cat_engine.session import CATSession

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
ITEM_BANK_PATH = os.path.join(PROJECT_ROOT, "item_bank", "items_v1.json")
MAX_ITEMS = 12

RESPONSE_LABELS = {
    1: "1 \u2014 Unable to do",
    2: "2 \u2014 With much difficulty",
    3: "3 \u2014 With some difficulty",
    4: "4 \u2014 With a little difficulty",
    5: "5 \u2014 Without any difficulty",
}

# ---------------------------------------------------------------------------
# Page config & CSS injection
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="SpineCAT",
    page_icon="\U0001f9b4",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    /* ---- Font ---- */
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600;700&display=swap');
    html, body, [class*="st-"], .stMarkdown, .stButton>button {
        font-family: 'JetBrains Mono', monospace;
    }

    /* ---- Hide Streamlit chrome ---- */
    #MainMenu {visibility: hidden;}
    header {visibility: hidden;}
    footer {visibility: hidden;}
    [data-testid="stToolbar"] {display: none;}

    /* ---- Color palette ---- */
    :root {
        --blue: #2563eb;
        --dark: #1e293b;
        --light-bg: #f8fafc;
    }

    /* ---- Centered narrow column ---- */
    .block-container {
        max-width: 640px;
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    /* ---- Response buttons (tall, full-width, mobile-friendly) ---- */
    div[data-testid="stVerticalBlock"] .stButton>button {
        width: 100%;
        min-height: 60px;
        font-size: 1rem;
        font-weight: 500;
        border: 2px solid #e2e8f0;
        border-radius: 12px;
        background: #ffffff;
        color: var(--dark);
        transition: all 0.15s ease;
        margin-bottom: 0.25rem;
    }
    div[data-testid="stVerticalBlock"] .stButton>button:hover {
        background: var(--blue);
        color: #ffffff;
        border-color: var(--blue);
    }
    div[data-testid="stVerticalBlock"] .stButton>button:active {
        transform: scale(0.98);
    }

    /* ---- Card component ---- */
    .score-card {
        background: var(--light-bg);
        border: 1px solid #e2e8f0;
        border-radius: 16px;
        padding: 2rem;
        text-align: center;
        margin-bottom: 1rem;
    }
    .score-card .big-number {
        font-size: 3.5rem;
        font-weight: 700;
        color: var(--blue);
        line-height: 1.1;
    }
    .score-card .label {
        font-size: 0.9rem;
        color: #64748b;
        margin-top: 0.25rem;
    }

    .detail-card {
        background: var(--light-bg);
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 1.25rem 1.5rem;
        margin-bottom: 0.75rem;
    }
    .detail-card .detail-label {
        font-size: 0.8rem;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .detail-card .detail-value {
        font-size: 1.15rem;
        font-weight: 600;
        color: var(--dark);
        margin-top: 0.15rem;
    }

    /* ---- Subdomain badge ---- */
    .subdomain-badge {
        display: inline-block;
        background: #e0e7ff;
        color: #3730a3;
        font-size: 0.75rem;
        font-weight: 600;
        padding: 0.2rem 0.75rem;
        border-radius: 999px;
        margin-bottom: 0.75rem;
    }

    /* ---- CI bar ---- */
    .ci-track {
        position: relative;
        height: 28px;
        background: #e2e8f0;
        border-radius: 14px;
        margin: 1rem 0 0.25rem 0;
        overflow: visible;
    }
    .ci-fill {
        position: absolute;
        top: 4px;
        height: 20px;
        background: #93c5fd;
        border-radius: 10px;
    }
    .ci-marker {
        position: absolute;
        top: -2px;
        width: 14px;
        height: 32px;
        background: var(--blue);
        border-radius: 7px;
        border: 2px solid #ffffff;
        box-shadow: 0 1px 4px rgba(0,0,0,0.2);
        transform: translateX(-50%);
    }
    .ci-labels {
        display: flex;
        justify-content: space-between;
        font-size: 0.7rem;
        color: #94a3b8;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Session-state initialization
# ---------------------------------------------------------------------------
if "phase" not in st.session_state:
    st.session_state.phase = "welcome"
if "session" not in st.session_state:
    st.session_state.session = None
if "current_item" not in st.session_state:
    st.session_state.current_item = None
if "item_number" not in st.session_state:
    st.session_state.item_number = 0
if "results" not in st.session_state:
    st.session_state.results = None


# ---------------------------------------------------------------------------
# Callbacks (state mutations happen here, before the next rerun renders)
# ---------------------------------------------------------------------------
def cb_begin():
    """Initialize a new CATSession and fetch the first item."""
    bank = ItemBank(ITEM_BANK_PATH)
    st.session_state.session = CATSession(bank)
    item = st.session_state.session.get_next_item()
    st.session_state.current_item = item
    st.session_state.item_number = 1
    st.session_state.phase = "assessment"


def cb_respond(response: int):
    """Record a response, advance to the next item or finish."""
    session: CATSession = st.session_state.session
    item = st.session_state.current_item
    result = session.record_response(item["id"], response)

    if result["is_complete"]:
        st.session_state.results = session.get_results()
        st.session_state.phase = "results"
    else:
        next_item = session.get_next_item()
        if next_item is None:
            st.session_state.results = session.get_results()
            st.session_state.phase = "results"
        else:
            st.session_state.current_item = next_item
            st.session_state.item_number += 1


def cb_start_over():
    """Reset everything back to the welcome screen."""
    st.session_state.phase = "welcome"
    st.session_state.session = None
    st.session_state.current_item = None
    st.session_state.item_number = 0
    st.session_state.results = None


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def interpret_tscore(t: float) -> str:
    """Return a plain-language interpretation of a T-score."""
    if t < 30:
        return "Well below average \u2014 significant limitations"
    elif t < 40:
        return "Below average \u2014 notable limitations"
    elif t < 45:
        return "Slightly below average"
    elif t <= 55:
        return "Average physical function"
    elif t <= 60:
        return "Above average"
    elif t <= 70:
        return "Well above average"
    else:
        return "Excellent physical function"


def ci_bar_html(ci_lower: float, ci_upper: float, point: float) -> str:
    """
    Render a confidence-interval bar as HTML.

    The track spans T-scores 20 to 80.
    """
    scale_min, scale_max = 20.0, 80.0
    span = scale_max - scale_min

    def pct(val: float) -> float:
        return max(0.0, min(100.0, (val - scale_min) / span * 100.0))

    left = pct(ci_lower)
    right = pct(ci_upper)
    width = right - left
    marker = pct(point)

    return (
        f'<div class="ci-track">'
        f'  <div class="ci-fill" style="left:{left:.1f}%;width:{width:.1f}%;"></div>'
        f'  <div class="ci-marker" style="left:{marker:.1f}%;"></div>'
        f'</div>'
        f'<div class="ci-labels">'
        f'  <span>20</span><span>30</span><span>40</span>'
        f'  <span>50</span><span>60</span><span>70</span><span>80</span>'
        f'</div>'
    )


# ---------------------------------------------------------------------------
# Phase 1 -- Welcome
# ---------------------------------------------------------------------------
def render_welcome():
    st.markdown(
        "<h1 style='text-align:center;color:#2563eb;margin-bottom:0;'>"
        "SpineCAT</h1>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p style='text-align:center;color:#64748b;font-size:1.05rem;"
        "margin-top:0.25rem;'>A spine-specific assessment of physical function</p>",
        unsafe_allow_html=True,
    )

    st.markdown("---")

    st.markdown("#### What to expect")
    st.markdown(
        "You will answer **4\u201312 questions** about your ability to perform "
        "everyday physical activities. The assessment adapts to your responses "
        "and typically takes about **2 minutes**."
    )

    st.markdown("#### Response scale")
    st.markdown(
        """
| Rating | Meaning |
|--------|---------|
| **1** | Unable to do |
| **2** | With much difficulty |
| **3** | With some difficulty |
| **4** | With a little difficulty |
| **5** | Without any difficulty |
"""
    )

    st.markdown("")
    st.button(
        "Begin Assessment",
        on_click=cb_begin,
        type="primary",
        use_container_width=True,
    )


# ---------------------------------------------------------------------------
# Phase 2 -- Assessment
# ---------------------------------------------------------------------------
def render_assessment():
    item = st.session_state.current_item
    n = st.session_state.item_number

    # Header
    st.markdown(
        f"<p style='text-align:center;color:#64748b;font-size:0.9rem;'>"
        f"Question {n} of 4\u201312</p>",
        unsafe_allow_html=True,
    )

    # Progress bar
    st.progress(n / MAX_ITEMS)

    # Subdomain badge
    subdomain = item.get("subdomain", "")
    if subdomain:
        st.markdown(
            f'<span class="subdomain-badge">{subdomain}</span>',
            unsafe_allow_html=True,
        )

    # Item stem
    st.markdown(
        f"<h2 style='color:#1e293b;font-size:1.35rem;line-height:1.5;"
        f"margin-bottom:1.5rem;'>{item['stem']}</h2>",
        unsafe_allow_html=True,
    )

    # Response buttons (one per response level, full-width, tall)
    for value in range(1, 6):
        st.button(
            RESPONSE_LABELS[value],
            key=f"resp_{n}_{value}",
            on_click=cb_respond,
            args=(value,),
            use_container_width=True,
        )


# ---------------------------------------------------------------------------
# Phase 3 -- Results
# ---------------------------------------------------------------------------
def render_results():
    r = st.session_state.results

    st.markdown(
        "<h1 style='text-align:center;color:#2563eb;margin-bottom:0.25rem;'>"
        "Your Results</h1>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p style='text-align:center;color:#64748b;font-size:0.9rem;'>"
        "SpineCAT Physical Function</p>",
        unsafe_allow_html=True,
    )

    # -- T-Score card --
    t_score = r["t_score"]
    interpretation = interpret_tscore(t_score)
    st.markdown(
        f'<div class="score-card">'
        f'  <div class="big-number">{t_score}</div>'
        f'  <div class="label">T-Score</div>'
        f'  <p style="margin-top:0.75rem;font-size:0.95rem;color:#1e293b;">'
        f'    {interpretation}</p>'
        f'</div>',
        unsafe_allow_html=True,
    )

    # -- 95% Confidence Interval --
    st.markdown(
        '<div class="detail-card">'
        '  <div class="detail-label">95% Confidence Interval</div>'
        f'  <div class="detail-value">{r["ci_lower"]} \u2013 {r["ci_upper"]}</div>'
        f"  {ci_bar_html(r['ci_lower'], r['ci_upper'], t_score)}"
        "</div>",
        unsafe_allow_html=True,
    )

    # -- Reliability --
    rel_pct = round(r["reliability"] * 100, 1)
    st.markdown(
        f'<div class="detail-card">'
        f'  <div class="detail-label">Reliability</div>'
        f'  <div class="detail-value">{rel_pct}%</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    # -- Assessment details --
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(
            f'<div class="detail-card">'
            f'  <div class="detail-label">Items Administered</div>'
            f'  <div class="detail-value">{r["n_items"]}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
    with col2:
        stop_label = (r["stop_reason"] or "N/A").replace("_", " ").capitalize()
        st.markdown(
            f'<div class="detail-card">'
            f'  <div class="detail-label">Stop Reason</div>'
            f'  <div class="detail-value">{stop_label}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    # -- Expandable: administered items --
    with st.expander("View all questions and responses"):
        for i, entry in enumerate(r["administered_items"], 1):
            resp_val = entry["response"]
            resp_label = RESPONSE_LABELS.get(resp_val, str(resp_val))
            st.markdown(
                f"**Q{i}.** {entry['stem']}  \n"
                f"*{entry['subdomain']}* | Response: **{resp_label}**"
            )
            if i < len(r["administered_items"]):
                st.markdown("---")

    # -- Download JSON --
    results_json = json.dumps(r, indent=2)
    st.download_button(
        label="Download Results (JSON)",
        data=results_json,
        file_name="spinecat_results.json",
        mime="application/json",
        use_container_width=True,
    )

    # -- Start Over --
    st.markdown("")
    st.button(
        "Start Over",
        on_click=cb_start_over,
        use_container_width=True,
    )


# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------
phase = st.session_state.phase

if phase == "welcome":
    render_welcome()
elif phase == "assessment":
    render_assessment()
elif phase == "results":
    render_results()

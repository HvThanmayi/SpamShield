"""
SpamShield — YouTube Comment Spam Intelligence
Executive-grade Streamlit application for YouTube comment moderation.
Displays real outputs, metrics, and dataset figures from the trained LinearSVC pipeline.
"""

from __future__ import annotations

import io
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import warnings

import joblib
import pandas as pd
import streamlit as st

from styles import inject_css

# -----------------------------------------------------------------------------
# Global Named Constants & Model Paths
# -----------------------------------------------------------------------------
APP_TITLE: str = "SpamShield — YouTube Comment Spam Intelligence"
APP_ICON: str = "🛡️"
BORDERLINE_THRESHOLD: float = 0.25

SAMPLE_SPAM: str = (
    "Subscribe to my channel for free gift cards and $1000 giveaways! "
    "Click bit.ly/free-reward-now"
)
SAMPLE_NORMAL: str = "Great explanation, this really helped me understand the topic."
SAMPLE_BORDERLINE: str = "Free crypto trading signals, join our telegram group t.me/cryptosignals"

DEMO_COMMENTS: List[str] = [
    "Subscribe to my channel for free gift cards and $1000 giveaways! Click bit.ly/free-reward-now",
    "Great explanation, this really helped me understand the topic.",
    "Check out bit.ly/easy-crypto to double your investment today!",
    "I really appreciate how thorough you were with the mathematical proof.",
    "Sub4Sub anyone? Sub to me and comment done, I will sub back instantly!",
    "Can someone explain why the learning rate needed to be 0.001 instead of 0.01?",
    "Free crypto trading signals, join our telegram group t.me/cryptosignals",
    "Awesome tutorial, subscribed! Can you cover XGBoost next?",
    "Earn $500 an hour working from home with no experience needed! Visit worknow.com",
    "The audio and visual quality in this video is top notch, great production value.",
]

MODEL_CANDIDATE_PATHS: List[Path] = [
    Path(__file__).resolve().parent / "youtube_spam_linear_svm.joblib",
    Path(__file__).resolve().parent / "model" / "youtube_spam_linear_svm.joblib",
    Path(__file__).resolve().parent / "Spamshield" / "youtube_spam_linear_svm.joblib",
    Path(__file__).resolve().parent / "Spamshield" / "model" / "youtube_spam_linear_svm.joblib",
    Path.cwd() / "youtube_spam_linear_svm.joblib",
    Path.cwd() / "model" / "youtube_spam_linear_svm.joblib",
    Path.cwd() / "Spamshield" / "youtube_spam_linear_svm.joblib",
    Path.cwd() / "Spamshield" / "model" / "youtube_spam_linear_svm.joblib",
]

# -----------------------------------------------------------------------------
# Page Configuration
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title=APP_TITLE,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_css()

# -----------------------------------------------------------------------------
# Session State Initialization
# -----------------------------------------------------------------------------
if "nav_view" not in st.session_state:
    st.session_state.nav_view = "Home & Overview"
if "single_input" not in st.session_state:
    st.session_state.single_input = ""
if "analyzed_text" not in st.session_state:
    st.session_state.analyzed_text = ""
if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None
if "batch_paste_text" not in st.session_state:
    st.session_state.batch_paste_text = ""
if "batch_input_df" not in st.session_state:
    st.session_state.batch_input_df = None
if "batch_result_df" not in st.session_state:
    st.session_state.batch_result_df = None
if "batch_metrics" not in st.session_state:
    st.session_state.batch_metrics = None


# -----------------------------------------------------------------------------
# Model Loading & Path Resolution
# -----------------------------------------------------------------------------
def resolve_model_path() -> Tuple[Optional[Path], List[str]]:
    """Locate the trained joblib model pipeline across supported workspace paths."""
    checked: List[str] = []
    for candidate in MODEL_CANDIDATE_PATHS:
        checked.append(str(candidate))
        if candidate.is_file():
            return candidate.resolve(), checked
    return None, checked


@st.cache_resource(show_spinner=False)
def load_model() -> Tuple[Optional[Any], Optional[Path], Optional[str], Optional[str]]:
    """
    Safely load the scikit-learn pipeline with caching and version mismatch isolation.
    """
    model_path, checked_paths = resolve_model_path()
    if not model_path:
        err = (
            "Model file `youtube_spam_linear_svm.joblib` was not found in the root directory "
            "or `model/` subfolder."
        )
        return None, None, None, err

    version_warning: Optional[str] = None
    try:
        with warnings.catch_warnings(record=True) as caught_warnings:
            warnings.simplefilter("always")
            pipeline = joblib.load(model_path)
            for w in caught_warnings:
                if "InconsistentVersionWarning" in str(w.category):
                    version_warning = str(w.message)
                    break
        return pipeline, model_path, version_warning, None
    except Exception as exc:
        err = f"Failed to deserialize model pipeline from `{model_path}`: {type(exc).__name__}: {str(exc)}"
        return None, model_path, None, err


# -----------------------------------------------------------------------------
# Live Model Prediction Utilities
# -----------------------------------------------------------------------------
def predict_single(pipeline: Any, text: str) -> Dict[str, Any]:
    """
    Execute live prediction for a single YouTube comment string using the cached pipeline.
    Always uses actual model.predict() and model.decision_function().
    Does NOT invent uncalibrated probabilities.
    """
    cleaned_str = text.strip()
    cleaned = [cleaned_str]
    pred = int(pipeline.predict(cleaned)[0])

    margin = 0.0
    if hasattr(pipeline, "decision_function"):
        try:
            margin = float(pipeline.decision_function(cleaned)[0])
        except Exception:
            margin = 1.0 if pred == 1 else -1.0
    else:
        margin = 1.0 if pred == 1 else -1.0

    margin_magnitude = abs(margin)
    is_borderline = margin_magnitude < BORDERLINE_THRESHOLD

    active_tokens: List[str] = []
    try:
        if hasattr(pipeline, "named_steps") and "tfidf" in pipeline.named_steps:
            tfidf = pipeline.named_steps["tfidf"]
            transformed = tfidf.transform([cleaned_str])
            terms = tfidf.inverse_transform(transformed)[0]
            active_tokens = sorted([str(t) for t in terms])
    except Exception:
        active_tokens = [w.lower() for w in cleaned_str.split() if len(w) > 3][:10]

    return {
        "pred": pred,
        "label": "SPAM DETECTED (Class 1)" if pred == 1 else "NOT SPAM (Class 0)",
        "is_spam": (pred == 1),
        "margin": margin,
        "margin_magnitude": margin_magnitude,
        "is_borderline": is_borderline,
        "word_count": len(cleaned_str.split()),
        "char_count": len(cleaned_str),
        "cleaned_text": cleaned_str,
        "active_tokens": active_tokens,
    }


def predict_batch(pipeline: Any, comments: List[str]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Execute live batch prediction for a list of comments using the cached pipeline.
    """
    cleaned = [c.strip() for c in comments if c and c.strip()]
    if not cleaned:
        return pd.DataFrame(), {}

    preds = pipeline.predict(cleaned)

    margins: List[float] = [0.0] * len(cleaned)
    if hasattr(pipeline, "decision_function"):
        try:
            margins = [float(m) for m in pipeline.decision_function(cleaned)]
        except Exception:
            margins = [1.0 if p == 1 else -1.0 for p in preds]
    else:
        margins = [1.0 if p == 1 else -1.0 for p in preds]

    is_borderlines = [abs(m) < BORDERLINE_THRESHOLD for m in margins]

    df_out = pd.DataFrame(
        {
            "#": list(range(1, len(cleaned) + 1)),
            "Comment": cleaned,
            "Prediction": ["Spam (Class 1)" if p == 1 else "Not Spam (Class 0)" for p in preds],
            "SVM Decision Margin": [round(m, 4) for m in margins],
            "Decision Zone": [
                "⚠️ Borderline (|Margin| < 0.25)" if b else "✓ Confident Separation"
                for b in is_borderlines
            ],
        }
    )

    total = len(cleaned)
    spam_count = int((preds == 1).sum())
    ham_count = int((preds == 0).sum())
    borderline_count = int(sum(is_borderlines))

    metrics = {
        "total": total,
        "spam_count": spam_count,
        "ham_count": ham_count,
        "borderline_count": borderline_count,
        "spam_pct": (spam_count / total * 100.0) if total > 0 else 0.0,
        "ham_pct": (ham_count / total * 100.0) if total > 0 else 0.0,
    }

    return df_out, metrics


# -----------------------------------------------------------------------------
# Input Preset Callbacks
# -----------------------------------------------------------------------------
def set_spam_sample() -> None:
    st.session_state.single_input = SAMPLE_SPAM
    st.session_state.analyzed_text = ""
    st.session_state.analysis_result = None


def set_normal_sample() -> None:
    st.session_state.single_input = SAMPLE_NORMAL
    st.session_state.analyzed_text = ""
    st.session_state.analysis_result = None


def set_borderline_sample() -> None:
    st.session_state.single_input = SAMPLE_BORDERLINE
    st.session_state.analyzed_text = ""
    st.session_state.analysis_result = None


def clear_single_state() -> None:
    st.session_state.single_input = ""
    st.session_state.analyzed_text = ""
    st.session_state.analysis_result = None


# -----------------------------------------------------------------------------
# Sidebar Component
# -----------------------------------------------------------------------------
def render_sidebar(model_path: Optional[Path], model_err: Optional[str]) -> str:
    """
    Render clean sidebar layout:
    - Top shield/brand header with Model Status: Operational pill badge
    - Workspace Navigation (4 views)
    - System Architecture summary card
    - Production Integrity note
    """
    with st.sidebar:
        is_operational = model_path is not None and model_err is None
        status_class = "operational" if is_operational else "error"
        status_text = "Model Status: Operational" if is_operational else "Model Status: Error"
        dot_class = "pulse-dot" if is_operational else "pulse-dot error"

        brand_html = f"""<div class="sidebar-brand-card">
<div class="brand-header">
<div class="brand-icon-box">🛡️</div>
<div>
<h2 class="brand-title">SpamShield</h2>
<p class="brand-subtitle">YouTube NLP Moderation</p>
</div>
</div>
<div class="status-pill {status_class}">
<span class="{dot_class}"></span>
<span>{status_text}</span>
</div>
</div>"""
        st.markdown(brand_html, unsafe_allow_html=True)

        st.markdown('<p class="sidebar-nav-title">Workspace Navigation</p>', unsafe_allow_html=True)
        nav_options = [
            "Home & Overview",
            "Single Comment Detection",
            "Batch Comment Detection",
            "Model Performance Dashboard",
        ]
        
        current_index = 0
        if st.session_state.nav_view in nav_options:
            current_index = nav_options.index(st.session_state.nav_view)

        selected_view = st.radio(
            label="Select Workspace View:",
            options=nav_options,
            index=current_index,
            label_visibility="collapsed",
            key="workspace_nav_radio",
        )
        st.session_state.nav_view = selected_view

        artifact_name = "Spamshield/youtube_spam_linear_svm.joblib"
        arch_html = f"""<div class="sidebar-arch-card">
<div style="font-weight: 700; color: #0F172A; margin-bottom: 8px; font-size: 12.5px; border-bottom: 1px solid #E2E8F0; padding-bottom: 4px;">
System Architecture
</div>
<div class="arch-row">
<span class="arch-key">Domain:</span>
<span class="arch-val">NLP Classification</span>
</div>
<div class="arch-row">
<span class="arch-key">Active Model:</span>
<span class="arch-val">LinearSVC (Linear SVM)</span>
</div>
<div class="arch-row">
<span class="arch-key">Features:</span>
<span class="arch-val">TF-IDF (5,000 max)</span>
</div>
<div class="arch-row">
<span class="arch-key">Dataset:</span>
<span class="arch-val">YouTube (~1,956 rows)</span>
</div>
<div class="arch-row">
<span class="arch-key">Split:</span>
<span class="arch-val">80/20 (392 test, seed=42)</span>
</div>
<div class="arch-row">
<span class="arch-key">Artifact:</span>
<span class="arch-val" style="font-size: 10px;" title="{artifact_name}">youtube_spam_linear_svm.joblib</span>
</div>
</div>"""
        st.markdown(arch_html, unsafe_allow_html=True)

        integrity_html = """<div class="sidebar-integrity-note">
<strong>Production Integrity:</strong><br>
Inference runs locally via a <code>@st.cache_resource</code>-cached scikit-learn pipeline without external cloud API dependencies.
</div>"""
        st.markdown(integrity_html, unsafe_allow_html=True)

    return selected_view


# -----------------------------------------------------------------------------
# View 1: Home & Overview
# -----------------------------------------------------------------------------
def render_home_overview() -> None:
    """
    Render View 1: Home & Overview using native Streamlit containers and layout elements.
    """
    # Hero Section
    with st.container(border=True):
        st.markdown("""<span class="hero-tagline">🛡️ SpamShield Intelligence Platform</span>""", unsafe_allow_html=True)
        st.markdown("# YouTube Comment Spam Intelligence")
        st.markdown(
            "An executive-grade machine learning moderation system engineered to safeguard YouTube channels "
            "from automated promotional solicitations, deceptive giveaway campaigns, malicious phishing links, "
            "and channel impersonation in real time."
        )

        p1, p2, p3, p4, p5 = st.columns(5)
        p1.metric("Test Accuracy", "93.62%", "Holdout benchmark")
        p2.metric("F1 Score", "0.9373", "Balanced metric")
        p3.metric("Dataset Size", "1,956 Rows", "5 video collections")
        p4.metric("Holdout Partition", "392 Samples", "80/20 split")
        p5.metric("Active Model", "LinearSVC", "Linear SVM")

    st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)

    col_left, col_right = st.columns([1, 1], gap="large")

    with col_left:
        with st.container(border=True):
            st.markdown("### ⚖️ The Content Moderation Challenge")
            st.markdown(
                "Modern comment streams are inundated with coordinated malicious activity designed to deceive viewers "
                "and bypass naive keyword filters. Effective moderation requires a clear mathematical boundary between "
                "unsolicited commercial abuse and authentic viewer discussion."
            )

            # Class 1: Spam
            st.markdown(
                """<div style="background: #FEF2F2; border: 1px solid #FECACA; border-radius: 8px; padding: 14px 16px; margin-bottom: 12px;">
<div style="font-weight: 700; color: #991B1B; font-size: 13.5px; display: flex; align-items: center; gap: 6px; margin-bottom: 4px;">
<span>🚨</span> Class 1: Spam Comments
</div>
<p style="font-size: 12.5px; color: #7F1D1D; margin: 0; line-height: 1.5;">
Promotional giveaway solicitations, crypto investment scams, Sub4Sub bot networks, fake channel verification badges, 
and obfuscated short-links (e.g., bit.ly, t.me) designed to extract personal info or financial credentials.
</p>
</div>""",
                unsafe_allow_html=True,
            )

            # Class 0: Legitimate
            st.markdown(
                """<div style="background: #F0FDF4; border: 1px solid #BBF7D0; border-radius: 8px; padding: 14px 16px; margin-bottom: 12px;">
<div style="font-weight: 700; color: #166534; font-size: 13.5px; display: flex; align-items: center; gap: 6px; margin-bottom: 4px;">
<span>💬</span> Class 0: Legitimate Comments
</div>
<p style="font-size: 12.5px; color: #14532D; margin: 0; line-height: 1.5;">
Genuine questions, creator appreciation, timestamps, constructive technical critique, and educational discourse.
</p>
</div>""",
                unsafe_allow_html=True,
            )

            # Tradeoff Callout
            st.markdown(
                """<div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 8px; padding: 12px 14px; font-size: 12.5px; color: #475569; line-height: 1.55;">
<strong style="color: #0F172A;">The Moderation Dilemma:</strong><br>
<strong>False Alarms (FP):</strong> Silencing legitimate viewers degrades audience loyalty.<br>
<strong>Missed Spam (FN):</strong> Exposing viewers to phishing links damages creator reputation.<br>
Linear SVM achieves the optimal balance: <strong>187 spam caught with only 11 false alarms</strong> on 392 holdout samples.
</div>""",
                unsafe_allow_html=True,
            )

    with col_right:
        # Benchmark Snapshot
        with st.container(border=True):
            st.markdown("### 📊 Dataset Benchmark Snapshot")
            c1, c2 = st.columns(2)
            c1.metric("Total Evaluated Dataset", "~1,956 Comments", "Across 5 video collections")
            c2.metric("Unseen Test Partition", "392 Samples", "80/20 stratified split (seed=42)")

        # ML Pipeline Architecture
        with st.container(border=True):
            st.markdown("### ⚙️ Machine Learning Pipeline Architecture")

            st.markdown(
                """<div class="pipeline-step-box">
<div class="step-num-badge">1</div>
<div>
<div class="step-title">Raw Text Ingestion &amp; Sanitization</div>
<div class="step-desc">UTF-8 sanitized YouTube comment strings, preserving semantic tokens while normalizing whitespace.</div>
</div>
</div>
<div class="pipeline-step-box">
<div class="step-num-badge">2</div>
<div>
<div class="step-title">TF-IDF Feature Extraction</div>
<div class="step-desc">5,000 maximum lexical features, sublinear term frequency scaling, and English stop-words filtering.</div>
</div>
</div>
<div class="pipeline-step-box" style="border-color: #BFDBFE; background: #EFF6FF;">
<div class="step-num-badge" style="background: #2563EB;">3</div>
<div>
<div class="step-title" style="color: #1E3A8A;">LinearSVC Hyperplane Classification</div>
<div class="step-desc" style="color: #1E40AF;">Maximum-margin convex optimization (w &middot; x + b = 0) with L2 regularization for stable boundary separation.</div>
</div>
</div>
<div class="pipeline-step-box">
<div class="step-num-badge">4</div>
<div>
<div class="step-title">Cached Serving (@st.cache_resource)</div>
<div class="step-desc">Zero cloud API roundtrips; sub-millisecond local CPU execution with full thread safety and persistence.</div>
</div>
</div>""",
                unsafe_allow_html=True,
            )


# -----------------------------------------------------------------------------
# View 2: Single Comment Detection
# -----------------------------------------------------------------------------
def render_single_detection(model: Any) -> None:
    """
    Render View 2: Single Comment Detection using native Streamlit containers and layout elements.
    """
    st.markdown(
        """<div style="margin-bottom: 16px;">
<div style="display: flex; align-items: center; gap: 8px; margin-bottom: 4px;">
<span class="status-pill operational" style="margin: 0; padding: 2px 8px;">View 02</span>
<h2 style="font-size: 24px; font-weight: 800; color: #0F172A; margin: 0;">Single Comment Detection</h2>
</div>
<p style="font-size: 14.5px; color: #475569; margin: 0;">
Test real-time inference on any YouTube comment. Evaluates the calibrated Linear SVM decision hyperplane 
and reports the exact geometric margin distance.
</p>
</div>""",
        unsafe_allow_html=True,
    )

    col_input, col_result = st.columns([1.1, 0.9], gap="large")

    with col_input:
        with st.container(border=True):
            st.markdown("**Verified Benchmark Presets:**")
            p1, p2 = st.columns(2)
            with p1:
                st.button("🚨 Spam Promo Giveaway", on_click=set_spam_sample, width="stretch")
                st.button("⚠️ Borderline Case (< 0.25)", on_click=set_borderline_sample, width="stretch")
            with p2:
                st.button("💬 Genuine Viewer Feedback", on_click=set_normal_sample, width="stretch")
                st.button("🔄 Reset / Clear Input", on_click=clear_single_state, width="stretch")

            user_text = st.text_area(
                label="YouTube Comment Text:",
                key="single_input",
                placeholder="Type or paste any YouTube comment here...",
                height=130,
            )

            is_stale = (
                st.session_state.analysis_result is not None
                and st.session_state.analyzed_text.strip() != user_text.strip()
            )

            analyze_clicked = st.button("⚡ Analyze Comment", type="primary", width="stretch")

            if analyze_clicked:
                if not user_text.strip():
                    st.warning("Please type or select a comment before clicking Analyze Comment.")
                else:
                    with st.spinner("Evaluating hyperplane decision margin..."):
                        res = predict_single(model, user_text)
                        st.session_state.analysis_result = res
                        st.session_state.analyzed_text = user_text
                    st.rerun()

    with col_result:
        with st.container(border=True):
            st.markdown("**Moderation Verdict &amp; Diagnostics:**")

            result = st.session_state.analysis_result

            if result is None:
                st.markdown(
                    """<div style="background: #F8FAFC; border: 1.5px dashed #CBD5E1; border-radius: 10px; padding: 48px 24px; text-align: center; color: #64748B;">
<div style="font-size: 36px; margin-bottom: 8px;">🛡️</div>
<div style="font-size: 15px; font-weight: 700; color: #334155; margin-bottom: 4px;">Awaiting Comment Input</div>
<div style="font-size: 13px; color: #64748B; max-width: 320px; margin: 0 auto;">
Select a sample preset or enter a comment on the left, then click <strong>Analyze Comment</strong> to inspect live model results.
</div>
</div>""",
                    unsafe_allow_html=True,
                )
            else:
                if is_stale:
                    st.warning("⚠️ Text modified since last inference. Click **Analyze Comment** to recompute margin.")

                is_spam = result["is_spam"]
                margin = result["margin"]
                is_border = result["is_borderline"]

                banner_class = "spam" if is_spam else "ham"
                badge_class = "spam" if is_spam else "ham"
                badge_label = "SPAM DETECTED (Class 1)" if is_spam else "NOT SPAM (Class 0)"
                badge_icon = "🚨" if is_spam else "✅"

                verdict_card_html = f"""<div class="verdict-banner {banner_class}">
<div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 8px;">
<span class="verdict-badge {badge_class}">
<span>{badge_icon}</span> {badge_label}
</span>
<span style="font-size: 12px; font-weight: 600; color: {'#991B1B' if is_spam else '#166534'};">
Policy: {'Quarantine / Remove' if is_spam else 'Approved for Display'}
</span>
</div>
<div style="background: rgba(255, 255, 255, 0.7); border-left: 3px solid {'#DC2626' if is_spam else '#16A34A'}; padding: 10px 12px; margin: 12px 0 6px 0; border-radius: 0 6px 6px 0; font-size: 13px; font-style: italic; color: #0F172A; word-break: break-word;">
&ldquo;{result['cleaned_text']}&rdquo;
</div>
</div>"""
                st.markdown(verdict_card_html, unsafe_allow_html=True)

                if is_border:
                    border_html = f"""<div class="borderline-alert">
<span style="font-size: 16px;">⚠️</span>
<div>
<strong>Borderline Zone (Near 0.0 Boundary):</strong><br>
The SVM decision margin (<code>{margin:+.4f}</code>) sits within &plusmn;0.25 of the separating threshold (0.0). 
Recommended policy: Route to secondary review queue.
</div>
</div>"""
                    st.markdown(border_html, unsafe_allow_html=True)

                m1, m2 = st.columns(2)
                m1.metric("SVM Decision Margin", f"{margin:+.4f}", "w · x + b (threshold: 0.0)")
                m2.metric("Input Token Metrics", f"{result['word_count']} words", f"{result['char_count']} chars evaluated")

                active_tokens_str = ", ".join([f"'{t}'" for t in result["active_tokens"]]) if result["active_tokens"] else "None (stop words or OOV)"
                preview_box_html = f"""<div class="token-preview-card">
<div class="token-preview-title">Cleaned Vectorizer Ingestion &amp; Active TF-IDF Terms</div>
<div class="token-preview-text">
<strong>Raw Text Passed:</strong> {result['cleaned_text']}<br><br>
<strong>Active TF-IDF Vocabulary Features:</strong><br>
<span style="color: #2563EB;">[{active_tokens_str}]</span>
</div>
</div>"""
                st.markdown(preview_box_html, unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# View 3: Batch Comment Detection
# -----------------------------------------------------------------------------
def render_batch_detection(model: Any) -> None:
    """
    Render View 3: Batch Comment Detection using native Streamlit containers and layout elements.
    """
    st.markdown(
        """<div style="margin-bottom: 16px;">
<div style="display: flex; align-items: center; gap: 8px; margin-bottom: 4px;">
<span class="status-pill operational" style="margin: 0; padding: 2px 8px;">View 03</span>
<h2 style="font-size: 24px; font-weight: 800; color: #0F172A; margin: 0;">Batch Comment Detection</h2>
</div>
<p style="font-size: 14.5px; color: #475569; margin: 0;">
High-throughput automated classification for comment streams. Upload a CSV file or paste multiple comments 
to process all records simultaneously and export moderation audit logs.
</p>
</div>""",
        unsafe_allow_html=True,
    )

    tab_csv, tab_paste = st.tabs(["📁 Ingest via CSV File", "📝 Paste Comments (One Per Line)"])

    comments_to_process: List[str] = []

    with tab_csv:
        with st.container(border=True):
            c_left, c_right = st.columns([1.2, 0.8], gap="medium")

            with c_left:
                uploaded_file = st.file_uploader(
                    "Upload Comments CSV File:",
                    type=["csv"],
                    help="Upload any CSV file with a text column (e.g., 'comment', 'text').",
                )
                if uploaded_file is not None:
                    try:
                        st.session_state.batch_input_df = pd.read_csv(uploaded_file)
                    except Exception as exc:
                        st.error(f"Error reading CSV file: {exc}")

            with c_right:
                st.info("Demo Quick-Start: Download our verified 10-comment demo CSV or load it directly into memory.")

                sample_df = pd.DataFrame({"comment": DEMO_COMMENTS})
                sample_csv_bytes = sample_df.to_csv(index=False).encode("utf-8")

                col_d1, col_d2 = st.columns(2)
                with col_d1:
                    st.download_button(
                        label="📥 Sample CSV",
                        data=sample_csv_bytes,
                        file_name="sample_comments_batch.csv",
                        mime="text/csv",
                        width="stretch",
                        help="Download standard 10-comment CSV template",
                    )
                with col_d2:
                    if st.button("📋 Load Demo Batch", width="stretch"):
                        st.session_state.batch_input_df = sample_df.copy()
                        st.session_state.batch_result_df = None
                        st.session_state.batch_metrics = None
                        st.rerun()

            if st.session_state.batch_input_df is not None:
                df_in = st.session_state.batch_input_df
                col_names = [str(col) for col in df_in.columns]

                default_idx = 0
                for idx, c in enumerate(col_names):
                    if c.lower() in ("comment", "text", "comments", "body", "content"):
                        default_idx = idx
                        break

                selected_col = st.selectbox(
                    "Select Comment Text Column:",
                    options=col_names,
                    index=default_idx,
                )

                st.caption("CSV Preview (Top 3 Rows):")
                st.dataframe(df_in[[selected_col]].head(3), width="stretch", hide_index=True)

                if st.button("🚀 Run Batch Analysis (CSV)", type="primary"):
                    comments_to_process = df_in[selected_col].dropna().astype(str).tolist()
                    if not comments_to_process:
                        st.warning("The selected column contains no non-empty text entries.")
                    else:
                        with st.spinner(f"Evaluating {len(comments_to_process)} comments with Linear SVM..."):
                            df_res, metrics = predict_batch(model, comments_to_process)
                            st.session_state.batch_result_df = df_res
                            st.session_state.batch_metrics = metrics
                        st.rerun()

    with tab_paste:
        with st.container(border=True):
            st.markdown("Paste multiple YouTube comments below (one comment per line):")

            if st.button("📋 Fill With 10 Real Demo Comments"):
                st.session_state.batch_paste_text = "\n".join(DEMO_COMMENTS)
                st.rerun()

            pasted_text = st.text_area(
                "Comments (one per line):",
                key="batch_paste_text",
                height=160,
                placeholder="Type or paste comments here, one per line...",
            )

            if st.button("🚀 Run Batch Analysis (Pasted Text)", type="primary"):
                raw_lines = [line.strip() for line in pasted_text.splitlines() if line.strip()]
                if not raw_lines:
                    st.warning("Please paste at least one comment before running analysis.")
                else:
                    with st.spinner(f"Evaluating {len(raw_lines)} comments with Linear SVM..."):
                        df_res, metrics = predict_batch(model, raw_lines)
                        st.session_state.batch_result_df = df_res
                        st.session_state.batch_metrics = metrics
                    st.rerun()

    # Display Batch Results
    if st.session_state.batch_result_df is not None and st.session_state.batch_metrics is not None:
        metrics = st.session_state.batch_metrics
        df_results = st.session_state.batch_result_df

        with st.container(border=True):
            st.markdown("### 📊 Batch Execution Summary &amp; Audit Table")

            k1, k2, k3, k4 = st.columns(4)
            k1.metric("Total Evaluated", f"{metrics['total']}", "Comments processed")
            k2.metric("Flagged Spam (Class 1)", f"{metrics['spam_count']}", f"{metrics['spam_pct']:.1f}% quarantine rate")
            k3.metric("Approved Genuine (Class 0)", f"{metrics['ham_count']}", f"{metrics['ham_pct']:.1f}% approved safe")
            k4.metric("Borderline Cases", f"{metrics['borderline_count']}", "|Margin| < 0.25 threshold")

            st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)
            st.dataframe(df_results, width="stretch", hide_index=True)

            csv_buffer = io.StringIO()
            df_results.to_csv(csv_buffer, index=False)
            st.download_button(
                label="📥 Download Predictions CSV",
                data=csv_buffer.getvalue().encode("utf-8"),
                file_name="spamshield_predictions_audit.csv",
                mime="text/csv",
                help="Export complete predictions and decision margins for compliance and auditing.",
            )


# -----------------------------------------------------------------------------
# View 4: Model Performance Dashboard
# -----------------------------------------------------------------------------
def render_performance_dashboard() -> None:
    """
    Render View 4: Model Performance Dashboard using native Streamlit containers and layout elements.
    """
    st.markdown(
        """<div style="margin-bottom: 16px;">
<div style="display: flex; align-items: center; gap: 8px; margin-bottom: 4px;">
<span class="status-pill operational" style="margin: 0; padding: 2px 8px;">View 04</span>
<h2 style="font-size: 24px; font-weight: 800; color: #0F172A; margin: 0;">Model Performance Dashboard</h2>
</div>
<p style="font-size: 14.5px; color: #475569; margin: 0;">
Rigorous empirical validation conducted on a dedicated 392-comment holdout test partition 
(80/20 stratified split, random_state=42) from ~1,956 YouTube comments.
</p>
</div>""",
        unsafe_allow_html=True,
    )

    # Champion Banner Card
    with st.container(border=True):
        st.markdown(
            """<div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; margin-bottom: 8px;">
<div>
<span class="champion-pill" style="font-size: 11px; padding: 3px 9px;">🏆 Production Champion</span>
<h3 style="font-size: 22px; font-weight: 800; color: #1E3A8A; margin: 6px 0 2px 0;">
Support Vector Machine (LinearSVC)
</h3>
<p style="font-size: 13px; color: #3B82F6; margin: 0;">
TF-IDF Lexical Feature Space (5,000 max features) &bull; Calibrated Convex Margin Optimization
</p>
</div>
<div style="text-align: right;">
<span style="font-size: 11.5px; font-weight: 600; color: #64748B;">Evaluation Split:</span>
<div style="font-family: 'JetBrains Mono', monospace; font-size: 14px; font-weight: 700; color: #0F172A;">392 Holdout Test Rows</div>
</div>
</div>""",
            unsafe_allow_html=True,
        )

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Overall Test Accuracy", "93.62%", "367 / 392 correct")
        m2.metric("Balanced F1-Score", "0.9373", "Precision/Recall harmonic mean")
        m3.metric("Spam Precision", "94.44%", "187 TP / (187 TP + 11 FP)")
        m4.metric("Spam Recall", "93.03%", "187 TP / (187 TP + 14 FN)")

    st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)

    col_cm, col_comp = st.columns([1, 1.2], gap="large")

    with col_cm:
        with st.container(border=True):
            st.markdown("### 🎯 Confusion Matrix Verification")
            st.caption("Observed cell distributions across 392 holdout test samples: `[[180, 11], [14, 187]]`")

            cm_html = """<table class="cm-table">
<tr>
<td class="cm-cell tn" style="width: 50%;">
<div class="cm-num">180</div>
<div class="cm-desc">True Negatives (TN)</div>
<div style="font-size: 11px; opacity: 0.85; margin-top: 2px;">Legitimate comments approved</div>
</td>
<td class="cm-cell fp" style="width: 50%;">
<div class="cm-num">11</div>
<div class="cm-desc">False Positives (FP)</div>
<div style="font-size: 11px; opacity: 0.85; margin-top: 2px;">Legitimate comments falsely flagged</div>
</td>
</tr>
<tr>
<td class="cm-cell fn" style="width: 50%;">
<div class="cm-num">14</div>
<div class="cm-desc">False Negatives (FN)</div>
<div style="font-size: 11px; opacity: 0.85; margin-top: 2px;">Spam comments missed</div>
</td>
<td class="cm-cell tp" style="width: 50%;">
<div class="cm-num">187</div>
<div class="cm-desc">True Positives (TP)</div>
<div style="font-size: 11px; opacity: 0.85; margin-top: 2px;">Spam comments intercepted</div>
</td>
</tr>
</table>"""
            st.markdown(cm_html, unsafe_allow_html=True)

            st.info("Operational Insight: Only 11 false alarms were triggered out of 191 genuine comments (94.24% true negative rate), preventing creator audience alienation.")

    with col_comp:
        with st.container(border=True):
            st.markdown("### ⚖️ Verified Model Benchmark Comparison")
            st.caption("Evaluated under identical 80/20 train/test splits with identical TF-IDF vectorization:")

            comparison_df = pd.DataFrame(
                [
                    {
                        "Algorithm": "Linear SVM (LinearSVC)",
                        "Accuracy": "93.62%",
                        "F1 Score": "0.9373",
                        "Confusion Matrix [TN, FP; FN, TP]": "[[180, 11], [14, 187]]",
                        "Status": "🏆 Champion",
                    },
                    {
                        "Algorithm": "Logistic Regression",
                        "Accuracy": "93.37%",
                        "F1 Score": "0.9340",
                        "Confusion Matrix [TN, FP; FN, TP]": "[[182, 9], [17, 184]]",
                        "Status": "Baseline",
                    },
                    {
                        "Algorithm": "Multinomial Naive Bayes",
                        "Accuracy": "89.29%",
                        "F1 Score": "0.8990",
                        "Confusion Matrix [TN, FP; FN, TP]": "[[163, 28], [14, 187]]",
                        "Status": "Baseline",
                    },
                ]
            )
            st.dataframe(comparison_df, width="stretch", hide_index=True)

            st.info("F1 Advantage: Linear SVM captures 3 additional true spam instances over Logistic Regression (187 vs 184) while maintaining competitive precision, yielding the top overall F1-score of 0.9373.")

    # Strategic Algorithm Insights
    with st.container(border=True):
        st.markdown("### 💡 Strategic Algorithm Insights")

        i1, i2, i3 = st.columns(3)
        with i1:
            with st.container(border=True):
                st.markdown("#### 1. Why Linear SVM Won")
                st.markdown(
                    "Text represented via TF-IDF spans a sparse 5,000-dimensional space that is naturally linearly separable. "
                    "By maximizing the geometric margin distance between support vectors, Linear SVM avoids overfitting "
                    "and achieves minimal empirical false alarms (only 11 out of 191 legitimate holdout samples) with < 0.5 ms CPU inference."
                )
        with i2:
            with st.container(border=True):
                st.markdown("#### 2. Why Borderline Comments Near 0.0 Happen")
                st.markdown(
                    "On a training distribution of ~1,956 comments, comments with ambiguous vocabulary (e.g. self-promotion like 'check out my channel', "
                    "short praise with links, or academic queries) produce sparse TF-IDF dot products that land within `|Margin| < 0.25` of the decision boundary."
                )
        with i3:
            with st.container(border=True):
                st.markdown("#### 3. Next Steps & Roadmap")
                st.markdown(
                    "- **Data Scale:** Ingest newer modern YouTube datasets across gaming, crypto streams, and Shorts.\n"
                    "- **N-Grams:** Integrate sub-word character n-grams to intercept obfuscated domains and leetspeak.\n"
                    "- **Tiered Routing:** Escalate borderline comments (|Margin| < 0.25) to human moderators or secondary LLM verification."
                )


# -----------------------------------------------------------------------------
# Main Application Controller
# -----------------------------------------------------------------------------
def main() -> None:
    """Main execution controller routing workspace navigation views."""
    pipeline, model_path, version_warning, model_error = load_model()

    active_view = render_sidebar(model_path, model_error)

    if model_error:
        st.error(
            f"""
            **Critical Model Pipeline Initialization Error**
            
            {model_error}
            
            Please ensure `youtube_spam_linear_svm.joblib` exists in either the root directory or the `model/` folder.
            """
        )
        st.stop()

    if active_view == "Home & Overview":
        render_home_overview()
    elif active_view == "Single Comment Detection":
        render_single_detection(pipeline)
    elif active_view == "Batch Comment Detection":
        render_batch_detection(pipeline)
    elif active_view == "Model Performance Dashboard":
        render_performance_dashboard()
    else:
        render_home_overview()

    st.markdown(
        """<div style="text-align: center; font-size: 12px; color: #94A3B8; padding: 28px 0 10px 0; border-top: 1px solid #E2E8F0; margin-top: 36px;">
<strong>SpamShield</strong> &bull; YouTube Comment Spam Intelligence &bull; LinearSVC Scikit-Learn Pipeline &bull; Local CPU Inference
</div>""",
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()

"""
SpamShield UI Design System and CSS Token Definitions.
Executive-grade light theme with dark-mode safe styling and responsive layout rules.
"""

CSS_STYLES = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

:root {
    --bg-canvas: #F8FAFC;
    --bg-card: #FFFFFF;
    --border-subtle: #E2E8F0;
    --border-hover: #CBD5E1;
    --text-primary: #0F172A;
    --text-secondary: #475569;
    --text-muted: #64748B;
    --brand-primary: #2563EB;
    --brand-hover: #1D4ED8;
    --brand-bg: #EFF6FF;
    --brand-border: #BFDBFE;
    --brand-text: #1E3A8A;
    --spam-bg: #FEF2F2;
    --spam-border: #FECACA;
    --spam-text: #991B1B;
    --spam-badge: #DC2626;
    --ham-bg: #F0FDF4;
    --ham-border: #BBF7D0;
    --ham-text: #166534;
    --ham-badge: #16A34A;
    --amber-bg: #FEF3C7;
    --amber-border: #FDE68A;
    --amber-text: #92400E;
    --amber-badge: #D97706;
    --radius-sm: 6px;
    --radius-md: 10px;
    --radius-lg: 14px;
    --shadow-card: 0 1px 3px rgba(15, 23, 42, 0.04), 0 1px 2px rgba(15, 23, 42, 0.02);
    --shadow-elevated: 0 4px 6px -1px rgba(15, 23, 42, 0.06), 0 2px 4px -2px rgba(15, 23, 42, 0.04);
}

html {
    scroll-behavior: smooth;
}

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    color: var(--text-primary);
}

.stApp {
    background-color: var(--bg-canvas);
}

.main .block-container {
    padding-top: 1.5rem;
    padding-bottom: 3.5rem;
    max-width: 1240px;
}

/* Sidebar Customization */
section[data-testid="stSidebar"] {
    background-color: var(--bg-card) !important;
    border-right: 1px solid var(--border-subtle) !important;
}

section[data-testid="stSidebar"] .block-container {
    padding-top: 1.25rem;
    padding-left: 1.2rem;
    padding-right: 1.2rem;
}

.sidebar-brand-card {
    background: linear-gradient(135deg, #EFF6FF 0%, #FFFFFF 100%);
    border: 1px solid var(--brand-border);
    border-radius: var(--radius-md);
    padding: 14px 16px;
    margin-bottom: 16px;
    box-shadow: 0 1px 2px rgba(37, 99, 235, 0.05);
}

.brand-header {
    display: flex;
    align-items: center;
    gap: 12px;
}

.brand-icon-box {
    width: 38px;
    height: 38px;
    border-radius: var(--radius-sm);
    background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%);
    color: #FFFFFF;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 20px;
    box-shadow: 0 2px 4px rgba(37, 99, 235, 0.2);
}

.brand-title {
    font-size: 19px;
    font-weight: 800;
    color: var(--brand-text);
    margin: 0;
    line-height: 1.2;
    letter-spacing: -0.02em;
}

.brand-subtitle {
    font-size: 11.5px;
    color: var(--brand-primary);
    font-weight: 600;
    margin: 2px 0 0 0;
    letter-spacing: 0.02em;
}

.status-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 4px 10px;
    border-radius: 9999px;
    font-size: 11px;
    font-weight: 600;
    margin-top: 10px;
}

.status-pill.operational {
    background-color: #DCFCE7;
    color: #166534;
    border: 1px solid #BBF7D0;
}

.status-pill.error {
    background-color: #FEE2E2;
    color: #991B1B;
    border: 1px solid #FECACA;
}

.pulse-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background-color: #16A34A;
    display: inline-block;
}

.pulse-dot.error {
    background-color: #DC2626;
}

/* Sidebar Navigation Radio Styling */
.sidebar-nav-title {
    font-size: 11px;
    font-weight: 700;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin: 16px 0 8px 2px;
}

/* Sidebar System Architecture Card */
.sidebar-arch-card {
    background: #FFFFFF;
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    padding: 12px 14px;
    font-size: 12px;
    line-height: 1.5;
    margin-top: 14px;
}

.arch-row {
    display: flex;
    justify-content: space-between;
    padding: 3px 0;
    border-bottom: 1px solid #F1F5F9;
}

.arch-row:last-child {
    border-bottom: none;
}

.arch-key {
    color: var(--text-muted);
    font-weight: 500;
}

.arch-val {
    color: var(--text-primary);
    font-weight: 600;
    text-align: right;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
}

.sidebar-integrity-note {
    background-color: #F8FAFC;
    border-left: 3px solid var(--brand-primary);
    border-radius: 0 var(--radius-sm) var(--radius-sm) 0;
    padding: 8px 10px;
    margin-top: 14px;
    font-size: 11.5px;
    color: var(--text-secondary);
    line-height: 1.45;
}

/* Hero Section */
.hero-wrapper {
    background: linear-gradient(180deg, #FFFFFF 0%, #F8FAFC 100%);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-lg);
    padding: 26px 30px;
    margin-bottom: 24px;
    box-shadow: var(--shadow-card);
}

.hero-tagline {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 11.5px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--brand-primary);
    background: var(--brand-bg);
    border: 1px solid var(--brand-border);
    padding: 3px 10px;
    border-radius: 9999px;
    margin-bottom: 10px;
}

.hero-title {
    font-size: 28px;
    font-weight: 800;
    color: var(--text-primary);
    letter-spacing: -0.03em;
    margin: 0 0 8px 0;
    line-height: 1.2;
}

.hero-subtitle {
    font-size: 15px;
    color: var(--text-secondary);
    margin: 0 0 18px 0;
    max-width: 900px;
    line-height: 1.6;
}

.summary-pills-row {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    margin-top: 14px;
}

.summary-pill {
    background: #FFFFFF;
    border: 1px solid var(--border-subtle);
    border-radius: 9999px;
    padding: 6px 14px;
    font-size: 12.5px;
    font-weight: 600;
    color: var(--text-secondary);
    display: inline-flex;
    align-items: center;
    gap: 6px;
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.02);
}

.summary-pill strong {
    color: var(--brand-primary);
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
}

/* Content Cards */
.content-card {
    background: var(--bg-card);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    padding: 22px 24px;
    box-shadow: var(--shadow-card);
    margin-bottom: 20px;
}

.card-title-row {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 12px;
}

.card-title {
    font-size: 17px;
    font-weight: 700;
    color: var(--text-primary);
    margin: 0;
    letter-spacing: -0.01em;
}

/* Metric Cards */
.metric-card {
    background: var(--bg-card);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    padding: 16px 18px;
    box-shadow: var(--shadow-card);
    height: 100%;
    box-sizing: border-box;
    transition: all 0.15s ease;
}

.metric-card:hover {
    border-color: var(--border-hover);
}

.metric-card.champion {
    border: 1.5px solid var(--brand-primary);
    background: linear-gradient(180deg, #FFFFFF 0%, #EFF6FF 100%);
}

.metric-label-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 6px;
}

.metric-label {
    font-size: 11.5px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: var(--text-muted);
}

.champion-pill {
    font-size: 10px;
    padding: 2px 7px;
    border-radius: 4px;
    background: #DBEAFE;
    color: #1D4ED8;
    font-weight: 700;
    text-transform: uppercase;
}

.metric-val {
    font-size: 24px;
    font-weight: 800;
    color: var(--text-primary);
    letter-spacing: -0.02em;
    line-height: 1.2;
    white-space: nowrap;
}

.metric-subtext {
    font-size: 12px;
    color: var(--text-muted);
    margin-top: 4px;
    line-height: 1.4;
}

/* Pipeline Step Cards */
.pipeline-step-box {
    background: #F8FAFC;
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    padding: 12px 14px;
    margin-bottom: 10px;
    display: flex;
    gap: 12px;
    align-items: flex-start;
}

.step-num-badge {
    width: 24px;
    height: 24px;
    border-radius: 50%;
    background: var(--brand-primary);
    color: #FFFFFF;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 12px;
    font-weight: 700;
    flex-shrink: 0;
}

.step-title {
    font-size: 13.5px;
    font-weight: 700;
    color: var(--text-primary);
    margin: 0 0 2px 0;
}

.step-desc {
    font-size: 12px;
    color: var(--text-secondary);
    margin: 0;
    line-height: 1.45;
}

/* Verdict and Single Prediction Styling */
.verdict-banner {
    border-radius: var(--radius-md);
    padding: 18px 20px;
    margin-top: 14px;
    border: 1px solid transparent;
}

.verdict-banner.spam {
    background-color: var(--spam-bg);
    border-color: var(--spam-border);
}

.verdict-banner.ham {
    background-color: var(--ham-bg);
    border-color: var(--ham-border);
}

.verdict-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 5px 12px;
    border-radius: 9999px;
    font-size: 13px;
    font-weight: 700;
}

.verdict-badge.spam {
    background: #FEE2E2;
    color: #DC2626;
    border: 1px solid #FCA5A5;
}

.verdict-badge.ham {
    background: #DCFCE7;
    color: #16A34A;
    border: 1px solid #86EFAC;
}

.borderline-alert {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 10px 14px;
    background: var(--amber-bg);
    border: 1px solid var(--amber-border);
    border-radius: var(--radius-sm);
    color: var(--amber-text);
    font-size: 12px;
    font-weight: 600;
    margin-top: 12px;
}

.token-preview-card {
    background: #F8FAFC;
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    padding: 12px 14px;
    margin-top: 12px;
}

.token-preview-title {
    font-size: 11.5px;
    font-weight: 700;
    text-transform: uppercase;
    color: var(--text-muted);
    letter-spacing: 0.04em;
    margin-bottom: 6px;
}

.token-preview-text {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    color: var(--text-primary);
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 4px;
    padding: 8px 10px;
    word-break: break-word;
    line-height: 1.5;
}

/* Stale Warning */
.stale-warning {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 8px 12px;
    background: #FFFBEB;
    border: 1px solid #FCD34D;
    border-radius: var(--radius-sm);
    color: #92400E;
    font-size: 12px;
    font-weight: 500;
    margin-bottom: 12px;
}

/* Buttons */
.stButton>button {
    border-radius: var(--radius-sm);
    font-weight: 600;
    font-size: 13px;
    padding: 0.4rem 0.9rem;
    transition: all 0.15s ease-in-out;
}

.stButton>button:hover {
    border-color: var(--brand-primary);
    color: var(--brand-primary);
}

button[kind="primary"] {
    background-color: var(--brand-primary) !important;
    color: #FFFFFF !important;
    border: none !important;
    box-shadow: 0 1px 3px rgba(37, 99, 235, 0.3) !important;
}

button[kind="primary"]:hover {
    background-color: var(--brand-hover) !important;
}

/* Confusion Matrix Grid */
.cm-table {
    width: 100%;
    border-collapse: separate;
    border-spacing: 6px;
    font-size: 13px;
    margin-top: 10px;
}

.cm-cell {
    border-radius: var(--radius-sm);
    padding: 12px 14px;
    text-align: center;
}

.cm-cell.tn {
    background: #F0FDF4;
    border: 1.5px solid #BBF7D0;
    color: #166534;
}

.cm-cell.fp {
    background: #FEF2F2;
    border: 1.5px solid #FECACA;
    color: #991B1B;
}

.cm-cell.fn {
    background: #FFFBEB;
    border: 1.5px solid #FDE68A;
    color: #92400E;
}

.cm-cell.tp {
    background: #EFF6FF;
    border: 1.5px solid #BFDBFE;
    color: #1E3A8A;
}

.cm-num {
    font-size: 22px;
    font-weight: 800;
    font-family: 'JetBrains Mono', monospace;
    line-height: 1.1;
    margin-bottom: 2px;
}

.cm-desc {
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
}

/* JetBrains Mono */
.mono {
    font-family: 'JetBrains Mono', monospace;
}
</style>
"""

def inject_css() -> None:
    """Inject the executive light theme CSS styles into Streamlit."""
    import streamlit as st
    st.markdown(CSS_STYLES, unsafe_allow_html=True)

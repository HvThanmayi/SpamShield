# SpamShield — YouTube Comment Spam Intelligence

**SpamShield** is an executive-grade text classification application designed for automated YouTube comment moderation. SpamShield provides real-time detection of promotional scam links, subscription-bot solicitations, phishing campaigns, and channel impersonation with sub-millisecond local CPU inference.

The application is powered by a high-performance scikit-learn pipeline featuring a **TF-IDF Vectorizer (5,000 max features, English stop-words)** paired with a **Linear Support Vector Classifier (LinearSVC)**.

---

## 📊 Benchmark & Evaluation Overview

The model was evaluated on an 80/20 stratified split (~1,956 total YouTube comments across 5 representative collections) with a dedicated **392-sample test partition** (`random_state=42`).

| Algorithm | Test Accuracy | Test F1-Score | Confusion Matrix `[TN, FP; FN, TP]` | Status |
| :--- | :---: | :---: | :---: | :---: |
| **Linear SVM (LinearSVC)** | **93.62%** (0.9362) | **0.9373** | `[[180, 11], [14, 187]]` | 🏆 **Champion** |
| Logistic Regression | 93.37% (0.9337) | 0.9340 | `[[182, 9], [17, 184]]` | Baseline Alternative |
| Multinomial Naive Bayes | 89.29% (0.8929) | 0.8990 | `[[163, 28], [14, 187]]` | Baseline Alternative |

### Why Linear SVM Was Selected
- **High-Dimensional Geometry:** Sparse TF-IDF feature spaces (5,000 dimensions) are naturally linearly separable.
- **Structural Risk Minimization:** Linear SVM maximizes the margin between legitimate viewer discussion and spam vectors, reducing false alarms to just 11 comments out of 191 negative test samples (94.24% true negative rate).
- **Sub-Millisecond Inference:** Dual-formulation dot product on standard CPU (< 0.5 ms per comment) enables high-throughput streaming with zero GPU dependencies.
- **Honest Margin Reporting:** Transparently outputs the signed geometric distance to the separating hyperplane ($w \cdot x + b$, threshold: `0.0`) with explicit borderline zone flagging ($|Margin| < 0.25$) rather than fabricated uncalibrated probabilities.

---

## 📁 Project Directory Structure

```text
Spamshield/
├── youtube_spam_linear_svm.joblib   # Champion Pipeline (TF-IDF 5000 + LinearSVC)
├── app.py                           # Executive Streamlit multi-view application
├── styles.py                        # Light theme CSS design system tokens
├── sample_comments_batch.csv        # Pre-staged 10-comment demo test dataset
├── requirements.txt                 # Dependencies: streamlit, scikit-learn, joblib, pandas
├── README.md                        # Documentation & setup guide
└── .streamlit/
    └── config.toml                  # Streamlit light theme configuration
```

> **Model Path Resolution:** The application automatically resolves `youtube_spam_linear_svm.joblib` from the project root (`Spamshield/youtube_spam_linear_svm.joblib`) or a `model/` subfolder (`Spamshield/model/youtube_spam_linear_svm.joblib`) with scikit-learn version mismatch tolerance and `@st.cache_resource` caching.

---

## 🚀 Setup & Launch Instructions

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Start the Streamlit Application
```bash
streamlit run app.py
```
Open your browser to `http://localhost:8501`.

---

## 🖥️ Application Workspace Views

SpamShield features a clean, light-themed sidebar navigation with four dedicated workspace views:

### 1. Home & Overview
- **Hero Section:** **YouTube Comment Spam Intelligence** with concise summary pills (`93.62% Test Accuracy`, `0.9373 F1 Score`, `1,956 Dataset Rows`, `392 Test Samples`).
- **Two-Column Layout:**
  - **The Content Moderation Challenge:** Semantic breakdown of Class 1: Spam vs. Class 0: Legitimate comments and the tradeoff between false alarms and missed spam.
  - **Dataset Benchmark Snapshot & ML Pipeline Architecture:** 4-stage pipeline visualization from raw text ingestion to cached `@st.cache_resource` serving.

### 2. Single Comment Detection
- **Preset Quick-Fill Buttons:**
  - `🚨 Spam Promo`: Pre-fills a representative giveaway scam comment.
  - `💬 Normal Feedback`: Pre-fills authentic viewer technical feedback (`"Great explanation, this really helped me understand the topic."`).
  - `⚠️ Borderline Sample`: Pre-fills an ambiguous comment near the `0.0` threshold.
  - `Clear`: Resets input and moderation verdict.
- **Interactive Execution:** Button-gated inference via **⚡ Analyze Comment**.
- **Results Card:** Semantic verdict badge (**SPAM DETECTED (Class 1)** vs **NOT SPAM (Class 0)**), raw **SVM Decision Margin** (`threshold: 0.0`), **Borderline Zone** alert when $|Margin| < 0.25$, word/character counts, and a clean **Token Preview Card** displaying the active TF-IDF vocabulary features.

### 3. Batch Comment Detection
- **Dual Ingestion Modes:**
  - **CSV Upload:** Ingest any comments CSV with column selector, top-3 row preview, and standard template download.
  - **Pasted Text:** Ingest multiple comments simultaneously (one per line) with a 10-comment demo fill button.
- **Execution & Audit Report:** Summary KPI cards (Total Evaluated, Flagged Spam, Approved Genuine, Borderline Cases), interactive audit table, and a **Download Predictions CSV** button.

### 4. Model Performance Dashboard
- **Champion Banner:** Linear SVM (LinearSVC) metrics banner displaying Overall Accuracy (`93.62%`), F1-Score (`0.9373`), Spam Precision (`94.44%`), and Spam Recall (`93.03%`).
- **Visual Confusion Matrix (2x2 Grid):** Displays observed holdout distributions (`[[180, 11], [14, 187]]`).
- **Benchmark Comparison Table:** Direct comparison of `LinearSVC`, `Logistic Regression`, and `Multinomial Naive Bayes` on the identical 392-row split.
- **Strategic Algorithm Insights:** Explains geometric margin maximization, borderline comment mechanics on ~1,956 rows, and roadmap next steps (dataset expansion, character n-grams, borderline routing queue).

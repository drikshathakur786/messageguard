# MessageGuard

A machine learning project to detect SMS spam messages using TF-IDF and classical classification models (Naive Bayes & Logistic Regression).

Built to demonstrate end-to-end ML workflow: data exploration, text preprocessing, feature extraction, model comparison, and deployment with Streamlit.

![MessageGuard Demo](assets/demo.gif)

## Overview

The model is trained on the SMS Spam Collection dataset (5,574 messages: 4,827 ham, 747 spam).

Key dataset observations:
- Heavy class imbalance (~86.6% ham vs ~13.4% spam).
- Spam messages average 149 characters (near the 160 SMS limit) vs 52 characters for legitimate messages.
- Currency symbols appear in ~44% of spam messages vs 9% of ham.
- Web links appear in ~18% of spam messages vs 0.3% of ham.

## Project Structure

```
messageguard/
├── data/raw/              # Raw dataset
├── src/
│   ├── data_loader.py     # Dataset ingestion and validation
│   ├── eda.py             # Dataset statistics and exploration
│   ├── preprocessor.py    # Text cleaning and tokenization
│   ├── train.py           # Model training and evaluation
│   ├── predict.py         # Inference module
│   └── explainer.py       # Model explainability signals
├── app/                   # Streamlit web app
├── tests/                 # Unit tests
├── models/                # Saved model pipelines
└── requirements.txt
```

## Model Benchmark

Evaluated on an out-of-sample stratified test set (1,032 messages: 904 ham, 128 spam):

| Model | Accuracy | Precision (Spam) | Recall (Spam) | F1-Score | False Positives |
|---|---|---|---|---|---|
| Multinomial Naive Bayes | 98.26% | 97.41% | 88.28% | 0.9262 | 3 |
| **Logistic Regression (Selected)** | **98.45%** | **99.12%** | **88.28%** | **0.9339** | **1** |

Key takeaway: Logistic Regression achieved 99.12% precision with only 1 false positive out of 904 legitimate messages, making it the safer choice for user inboxes.

## Quick Start

1. Create and activate a virtual environment:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run tests, EDA, and model training:
```bash
pytest tests/
python -m src.eda
python -m src.train
```

4. Launch the web app:
```bash
streamlit run app/app.py
```

## Deployment (Streamlit Community Cloud)

The app is ready for zero-config deployment on [Streamlit Community Cloud](https://share.streamlit.io/):
- Repository: `drikshathakur786/messageguard`
- Branch: `main`
- Main file path: `app/app.py`

On first startup in a fresh container, if `models/best_model_pipeline.joblib` is not present on disk, the app automatically downloads the UCI SMS Spam Collection dataset and trains the TF-IDF + Logistic Regression pipeline locally so there are no cross-version pickle mismatches.

## Status

- [x] Phase 1: Dataset setup, unit tests, and EDA
- [x] Phase 2: Text preprocessing & TF-IDF vectorization
- [x] Phase 3: Model training and evaluation (Naive Bayes vs Logistic Regression)
- [x] Phase 4: Inference engine and token-level explainability
- [x] Phase 5: Streamlit application
- [x] Phase 6: CI workflow and cloud deployment readiness

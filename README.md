# MessageGuard

An SMS spam detection pipeline and web application built with TF-IDF and Logistic Regression.

**Live App:** [messageguard.streamlit.app](https://messageguard.streamlit.app/)

![MessageGuard Demo](assets/demo.gif)

## Overview

Trained on the UCI SMS Spam Collection dataset (5,574 messages: 4,827 ham, 747 spam).

Key dataset observations:
- Class imbalance: 86.6% legitimate vs 13.4% spam.
- Length disparity: spam messages have a median of 149 characters (near the 160-char SMS limit) vs 52 characters for legitimate messages.
- Currency symbols appear in 43.8% of spam messages vs 9.2% of ham.
- Web links appear in 18.6% of spam messages vs 0.3% of ham.

## Model Benchmark

Evaluated on a deduplicated, stratified holdout test set (1,032 messages: 904 ham, 128 spam):

| Model | Accuracy | Precision (Spam) | Recall (Spam) | F1-Score | False Positives |
|---|---|---|---|---|---|
| Multinomial Naive Bayes | 98.26% | 97.41% | 88.28% | 0.9262 | 3 |
| **Logistic Regression (Selected)** | **98.45%** | **99.12%** | **88.28%** | **0.9339** | **1** |

Logistic Regression was selected for achieving 99.12% precision with only 1 false positive out of 904 legitimate messages.

## Project Structure

```
messageguard/
├── app/
│   ├── app.py             # Streamlit application
│   ├── components.py      # UI cards and signal rendering
│   └── feedback.py        # User feedback CSV logger
├── assets/                # Brand icon and demo animation
├── data/raw/              # Raw SMS dataset
├── models/                # Saved model artifacts and evaluation metrics
├── src/
│   ├── data_loader.py     # Dataset ingestion, download, and validation
│   ├── eda.py             # Exploratory data analysis
│   ├── preprocessor.py    # Domain-aware text normalization
│   ├── train.py           # Training pipeline and benchmarking
│   ├── predict.py         # Inference engine
│   └── explainer.py       # Token-level weight attribution
├── tests/                 # Unit and Streamlit integration tests
└── requirements.txt
```

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

pytest tests/ -v
python -m src.train
streamlit run app/app.py
```

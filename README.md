# MessageGuard

A machine learning project to detect SMS spam messages using TF-IDF and classical classification models (Naive Bayes & Logistic Regression).

Built to demonstrate end-to-end ML workflow: data exploration, text preprocessing, feature extraction, model comparison, and deployment with Streamlit.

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

3. Run tests and exploratory data analysis:
```bash
pytest tests/
python -m src.eda
```

## Status

- [x] Phase 1: Dataset setup, unit tests, and EDA
- [ ] Phase 2: Text preprocessing & TF-IDF vectorization
- [ ] Phase 3: Model training and evaluation (Naive Bayes vs Logistic Regression)
- [ ] Phase 4: Inference and explainability
- [ ] Phase 5: Streamlit application

# MessageGuard: AI-Powered SMS Spam Detection

MessageGuard is a machine learning pipeline and upcoming web application designed to classify SMS messages as **Ham (Legitimate)** or **Spam**, providing probabilistic confidence scores and transparent feature-level explanations.

Built from scratch using Python, Pandas, and Scikit-Learn to bridge classical machine learning theory with production-grade engineering.

---

## 📌 Project Architecture

```
messageguard/
├── data/
│   └── raw/                   # Raw SMS Spam Collection (UCI Repository)
├── src/
│   ├── data_loader.py         # Ingestion, validation, and label mapping
│   ├── eda.py                 # Exploratory data analysis & statistical profiling
│   ├── preprocessor.py        # Domain-aware text normalization (Phase 2)
│   ├── train.py               # Model training & pipeline serialization (Phase 3)
│   ├── predict.py             # Inference engine with probability calibration (Phase 4)
│   └── explainer.py           # Feature importance & token-level explanations (Phase 4)
├── app/                       # Streamlit interactive application (Phase 5)
├── tests/                     # Automated unit testing suite
├── models/                    # Serialized model artifacts (.joblib)
├── requirements.txt           # Project dependencies
└── README.md
```

---

## 📊 Exploratory Data Analysis Insights

Key findings from our statistical analysis of the 5,574 messages in the SMS Spam Collection:

* **Class Imbalance:** 86.6% Ham (4,827 messages) vs 13.4% Spam (747 messages).
* **Length Disparity:** Spam messages have a median length of **149 characters** (clustering around the 160-character SMS limit), compared to **52 characters** for legitimate messages.
* **Structural Indicators:**
  * **Currency Symbols (`$`, `£`, `€`):** Present in **43.8%** of spam messages vs 9.2% of ham messages.
  * **URLs / Web Links:** Present in **18.6%** of spam messages vs 0.3% of ham messages.
  * **Digits / Phone Numbers:** Spam messages contain a median of **16 digits** vs 0 digits for ham.

---

## 🚀 Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/drikshathakur786/messageguard.git
cd messageguard
```

### 2. Create and activate a virtual environment
```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run tests and exploratory data analysis
```bash
# Run unit tests
pytest tests/

# Run EDA script
python src/eda.py
```

---

## 🗺️ Roadmap

- [x] **Phase 1:** Environment setup, data loader, automated unit tests, and comprehensive EDA.
- [ ] **Phase 2:** Domain-aware text preprocessing & TF-IDF feature extraction pipeline.
- [ ] **Phase 3:** Model training & comparison (Multinomial Naive Bayes vs. Logistic Regression).
- [ ] **Phase 4:** Inference engine with calibrated probabilities and feature-level explainability.
- [ ] **Phase 5:** Interactive Streamlit web interface and user feedback collection.
- [ ] **Phase 6:** End-to-end evaluation, documentation, and cloud deployment.

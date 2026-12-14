# CatchThePhish

An AI-powered phishing website detection system built with Python, Streamlit, and an XGBoost classifier to evaluate URL features and identify malicious websites in real time.

## Repository Structure

```text
├── Phishing_Recognition/
│   ├── app.py                        # Primary application interface
│   ├── mainapp.py                    # Application entry point
│   ├── backend/
│   │   ├── __init__.py
│   │   ├── db.py                     # SQLite database operations
│   │   ├── feature_extraction.py     # URL feature extraction pipeline
│   │   └── predictor.py              # XGBoost inference & prediction logic
│   ├── model/
│   │   └── xgboost_final_model.pkl   # Trained XGBoost classification model
│   ├── model_columns.pkl             # Feature schema expected by the model
│   ├── catchthephish.db              # Application SQLite database
│   └── phishing.db                   # Phishing logs / records database
├── phishing+websites/
│   ├── dataset1.csv                  # Processed phishing websites dataset
│   ├── Phishing.arff                 # UCI phishing websites dataset (ARFF)
│   ├── .old.arff                     # Previous ARFF dataset version
│   └── Phishing Websites Features.docx # Feature documentation
└── Project_Report_H.pdf              # Comprehensive project documentation & report

```

## Key Features

* **Real-Time URL Analysis:** Extracts structural, domain, and security indicators from submitted URLs via `backend/feature_extraction.py`.
* **XGBoost Classification:** Uses a trained XGBoost model (`xgboost_final_model.pkl`) aligned with `model_columns.pkl` for phishing probability scoring.
* **Persistent Logging:** Stores scan history and results locally in SQLite (`catchthephish.db` / `phishing.db`).
* **Interactive UI:** Provides a clean web interface for testing URLs and reviewing detection outcomes.

## Getting Started

1. **Clone the repository:**
```bash
git clone [https://github.com/hasyareddy-1122/CatchThePhish.git](https://github.com/hasyareddy-1122/CatchThePhish.git)
cd CatchThePhish/Phishing_Recognition

```


2. **Create and activate a virtual environment:**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1

```


3. **Install dependencies:**
```bash
pip install streamlit xgboost scikit-learn pandas numpy joblib requests beautifulsoup4 tldextract

```


4. **Run the application:**
```bash
streamlit run mainapp.py

```


*(Alternatively, run `streamlit run app.py` depending on your entry point.)*

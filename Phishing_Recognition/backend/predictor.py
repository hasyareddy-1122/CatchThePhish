import pickle
import os
import joblib
from backend.feature_extraction import extract_features

# Dynamically find the path to the model and columns file
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, 'model', 'xgboost_final_model.pkl')
COLUMNS_PATH = os.path.join(BASE_DIR, 'model_columns.pkl')

xgb_model = None
model_columns = None

try:
    # Load the trained XGBoost model
    with open(MODEL_PATH, "rb") as f:
        xgb_model = pickle.load(f)

    # Load the specific column order used during training
    if os.path.exists(COLUMNS_PATH):
        model_columns = joblib.load(COLUMNS_PATH)
    else:
        print("⚠️ Warning: model_columns.pkl not found.")

except Exception as e:
    print("❌ Loading failed:", e)
    xgb_model = None


def predict_url(url):
    if xgb_model is None:
        return "Model Missing"

    # Extract raw features from the URL
    features_df = extract_features(url)

    # REORDER: Ensure columns match the training set exactly
    if model_columns is not None:
        features_df = features_df[model_columns]

    # Predict (0 = Phishing, 1 = Legitimate)
    prediction = xgb_model.predict(features_df)[0]

    return "Phishing" if prediction == 0 else "Legitimate"
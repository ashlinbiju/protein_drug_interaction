import joblib
import pandas as pd

# Load trained ML models
model_dx = joblib.load("rf_offset_delta_x.joblib")
model_dy = joblib.load("rf_offset_delta_y.joblib")
model_dz = joblib.load("rf_offset_delta_z.joblib")

def predict_offsets(pocket_features: dict):
    """
    pocket_features: dict of fpocket descriptors
    returns: (dx, dy, dz)
    """
    X = pd.DataFrame([pocket_features])

    dx = model_dx.predict(X)[0]
    dy = model_dy.predict(X)[0]
    dz = model_dz.predict(X)[0]

    return dx, dy, dz

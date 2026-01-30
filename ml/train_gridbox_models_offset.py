import pandas as pd
import joblib
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error

# Load offset-based dataset
df = pd.read_csv("training_dataset_offset.csv")

# Input features (X)
X = df.drop(columns=[
    "delta_x", "delta_y", "delta_z",
    "size_x", "size_y", "size_z"
])

# Targets (y)
targets = {
    "delta_x": df["delta_x"],
    "delta_y": df["delta_y"],
    "delta_z": df["delta_z"],
    "size_x": df["size_x"],
    "size_y": df["size_y"],
    "size_z": df["size_z"]
}

print("\n[INFO] Training offset-based Random Forest models\n")

for name, y in targets.items():
    print(f"Training model for {name}")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = RandomForestRegressor(
        n_estimators=300,
        random_state=42
    )

    model.fit(X_train, y_train)

    preds = model.predict(X_test)

    r2 = r2_score(y_test, preds)
    mae = mean_absolute_error(y_test, preds)

    print(f"  R² score : {r2:.3f}")
    print(f"  MAE      : {mae:.3f}\n")

    joblib.dump(model, f"rf_offset_{name}.joblib")

print("[FINAL] Offset-based models trained and saved")

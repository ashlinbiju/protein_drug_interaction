import pandas as pd
import joblib
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error

# Load dataset
df = pd.read_csv("training_dataset.csv")

# Input features (X)
X = df.drop(columns=[
    "center_x", "center_y", "center_z",
    "size_x", "size_y", "size_z"
])

# Output labels
targets = {
    "center_x": df["center_x"],
    "center_y": df["center_y"],
    "center_z": df["center_z"],
    "size_x": df["size_x"],
    "size_y": df["size_y"],
    "size_z": df["size_z"]
}

models = {}

print("\nTraining Random Forest models...\n")

for target_name, y in targets.items():
    print(f"Training model for {target_name}")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = RandomForestRegressor(
        n_estimators=200,
        random_state=42
    )

    model.fit(X_train, y_train)

    preds = model.predict(X_test)

    r2 = r2_score(y_test, preds)
    mae = mean_absolute_error(y_test, preds)

    print(f"  R² score: {r2:.3f}")
    print(f"  MAE: {mae:.3f}\n")

    joblib.dump(model, f"rf_{target_name}.joblib")
    models[target_name] = model

print("[FINAL] All models trained and saved.")

import pandas as pd
# Load pocket features
pocket_df = pd.read_csv("pocket_features.csv")

# Select the best pocket (highest druggability score)
best_pocket = pocket_df.loc[pocket_df["druggability_score"].idxmax()]
# Grid box labels (from ligand computation)
grid_labels = {
    "center_x": 15.664,
    "center_y": 53.212,
    "center_z": 15.545,
    "size_x": 14.664,
    "size_y": 22.739,
    "size_z": 19.526
}
# Convert best pocket to dictionary
training_sample = best_pocket.to_dict()

# Add grid labels
training_sample.update(grid_labels)

# Convert to DataFrame
training_df = pd.DataFrame([training_sample])

# Save training sample
training_df.to_csv("training_dataset.csv", index=False)

print("[OK] Training dataset created: training_dataset.csv")

import re
import pandas as pd

# Path to fpocket output file
INPUT_FILE = "../data/protein/protein_out/protein_info.txt"
OUTPUT_FILE = "pocket_features.csv"

# Storage
pockets = []
current = {}

# Regex patterns
patterns = {
    "score": r"Score\s*:\s*([-\d.]+)",
    "druggability_score": r"Druggability Score\s*:\s*([-\d.]+)",
    "num_alpha_spheres": r"Number of Alpha Spheres\s*:\s*(\d+)",
    "total_sasa": r"Total SASA\s*:\s*([-\d.]+)",
    "polar_sasa": r"Polar SASA\s*:\s*([-\d.]+)",
    "apolar_sasa": r"Apolar SASA\s*:\s*([-\d.]+)",
    "volume": r"Volume\s*:\s*([-\d.]+)",
    "hydrophobic_density": r"Mean local hydrophobic density\s*:\s*([-\d.]+)",
    "mean_sphere_radius": r"Mean alpha sphere radius\s*:\s*([-\d.]+)",
    "solvent_access": r"Mean alp\. sph\. solvent access\s*:\s*([-\d.]+)",
    "apolar_sphere_ratio": r"Apolar alpha sphere proportion\s*:\s*([-\d.]+)",
    "hydrophobicity_score": r"Hydrophobicity score\s*:\s*([-\d.]+)",
    "volume_score": r"Volume score\s*:\s*([-\d.]+)",
    "polarity_score": r"Polarity score\s*:\s*([-\d.]+)",
    "charge_score": r"Charge score\s*:\s*([-\d.]+)",
    "polar_atom_ratio": r"Proportion of polar atoms\s*:\s*([-\d.]+)",
    "alpha_sphere_density": r"Alpha sphere density\s*:\s*([-\d.]+)",
    "max_dist": r"Cent\. of mass - Alpha Sphere max dist\s*:\s*([-\d.]+)",
    "flexibility": r"Flexibility\s*:\s*([-\d.]+)"
}

with open(INPUT_FILE, "r") as f:
    for line in f:
        line = line.strip()

        # New pocket starts
        if line.startswith("Pocket"):
            if current:
                pockets.append(current)
                current = {}
            continue

        # Extract features
        for key, pattern in patterns.items():
            match = re.search(pattern, line)
            if match:
                current[key] = float(match.group(1))

    # Append last pocket
    if current:
        pockets.append(current)

# Convert to DataFrame
df = pd.DataFrame(pockets)

# Save CSV
df.to_csv(OUTPUT_FILE, index=False)

print(f"[OK] Extracted {len(df)} pockets")
print(f"[OK] Saved to {OUTPUT_FILE}")

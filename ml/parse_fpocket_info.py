import re

def parse_fpocket_info(info_file):
    features = {}

    with open(info_file, "r") as f:
        lines = f.readlines()

    for line in lines:
        if "Druggability Score" in line:
            features["druggability_score"] = float(line.split(":")[1])
        elif "Volume :" in line:
            features["volume"] = float(line.split(":")[1])
        elif "Number of Alpha Spheres" in line:
            features["num_alpha_spheres"] = float(line.split(":")[1])
        elif "Total SASA" in line:
            features["total_sasa"] = float(line.split(":")[1])
        elif "Polar SASA" in line:
            features["polar_sasa"] = float(line.split(":")[1])
        elif "Apolar SASA" in line:
            features["apolar_sasa"] = float(line.split(":")[1])
        elif "Hydrophobicity score" in line:
            features["hydrophobicity_score"] = float(line.split(":")[1])
        elif "Polarity score" in line:
            features["polarity_score"] = float(line.split(":")[1])
        elif "Flexibility" in line:
            features["flexibility"] = float(line.split(":")[1])

    return features

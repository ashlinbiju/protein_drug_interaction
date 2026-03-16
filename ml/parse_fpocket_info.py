import re

def parse_fpocket_info(info_file, pocket_num=None):
    """
    Parse fpocket info file.
    If pocket_num is given, return features only for that specific pocket.
    Otherwise return the first pocket's features (backward-compatible default).
    """
    all_pockets = {}
    current_pocket = None
    current_features = {}

    with open(info_file, "r") as f:
        lines = f.readlines()

    for line in lines:
        line_stripped = line.strip()

        m = re.match(r"Pocket\s+(\d+)\s*:", line_stripped)
        if m:
            if current_pocket is not None:
                all_pockets[current_pocket] = current_features
            current_pocket = int(m.group(1))
            current_features = {}
            continue

        if current_pocket is None:
            continue

        if "Druggability Score" in line:
            current_features["druggability_score"] = float(line.split(":")[1])
        elif "Volume :" in line:
            current_features["volume"] = float(line.split(":")[1])
        elif "Number of Alpha Spheres" in line:
            current_features["num_alpha_spheres"] = float(line.split(":")[1])
        elif "Total SASA" in line:
            current_features["total_sasa"] = float(line.split(":")[1])
        elif "Polar SASA" in line:
            current_features["polar_sasa"] = float(line.split(":")[1])
        elif "Apolar SASA" in line:
            current_features["apolar_sasa"] = float(line.split(":")[1])
        elif "Hydrophobicity score" in line:
            current_features["hydrophobicity_score"] = float(line.split(":")[1])
        elif "Polarity score" in line:
            current_features["polarity_score"] = float(line.split(":")[1])
        elif "Flexibility" in line:
            current_features["flexibility"] = float(line.split(":")[1])

    if current_pocket is not None:
        all_pockets[current_pocket] = current_features

    if pocket_num is not None:
        return all_pockets.get(pocket_num, {})

    # Default: return first pocket's features
    if all_pockets:
        return all_pockets[min(all_pockets)]
    return {}

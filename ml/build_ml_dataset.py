import os
import pandas as pd

from parse_fpocket_info import parse_fpocket_info
from compute_grid_from_ligand import (
    read_ligand_coordinates,
    compute_centroid,
    compute_grid_size
)
from compute_pocket_centroid import compute_pocket_centroid

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

PROTEIN_DIR = os.path.join(BASE_DIR, "../datasets/pdbbind/proteins_clean")
LIGAND_DIR = os.path.join(BASE_DIR, "../datasets/pdbbind/ligands")
OUTPUT_CSV = "training_dataset_offset.csv"

rows = []

for pdb_file in os.listdir(PROTEIN_DIR):
    if not pdb_file.endswith(".pdb"):
        continue

    pdb_id = pdb_file.replace(".pdb", "")
    print(f"[INFO] Processing {pdb_id}")

    info_file = os.path.join(PROTEIN_DIR, f"{pdb_id}_out", f"{pdb_id}_info.txt")
    pocket_pqr = os.path.join(
        PROTEIN_DIR, f"{pdb_id}_out", "pockets", "pocket1_vert.pqr"
    )
    ligand_file = os.path.join(LIGAND_DIR, f"{pdb_id}_ligand.pdb")

    if not (os.path.exists(info_file) and os.path.exists(pocket_pqr) and os.path.exists(ligand_file)):
        print(f"[SKIP] Missing files for {pdb_id}")
        continue

    # Pocket features
    pocket_features = parse_fpocket_info(info_file)

    # Pocket centroid
    pocket_cx, pocket_cy, pocket_cz = compute_pocket_centroid(pocket_pqr)

    # Ligand center and grid size
    coords = read_ligand_coordinates(ligand_file)
    lig_cx, lig_cy, lig_cz = compute_centroid(coords)
    size_x, size_y, size_z = compute_grid_size(coords)

    # Offset labels
    pocket_features.update({
        "delta_x": lig_cx - pocket_cx,
        "delta_y": lig_cy - pocket_cy,
        "delta_z": lig_cz - pocket_cz,
        "size_x": size_x,
        "size_y": size_y,
        "size_z": size_z
    })

    rows.append(pocket_features)
    print(f"[OK] Added offset-based sample for {pdb_id}")

df = pd.DataFrame(rows)
df.to_csv(OUTPUT_CSV, index=False)

print(f"\n[FINAL] Offset-based dataset created with {len(df)} samples")

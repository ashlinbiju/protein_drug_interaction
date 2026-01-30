import os
import subprocess
from select_best_pocket import get_best_pocket_number
from parse_fpocket_info import parse_fpocket_info
from compute_pocket_centroid import compute_pocket_centroid
from compute_grid_from_ligand import read_ligand_coordinates, compute_grid_size
from generate_gridbox import generate_grid_center
from write_vina_config import write_vina_config
from generate_html_visualization import generate_html_visualization

# Paths (adjust if needed)
PROTEIN_PDB = "../data/protein/protein.pdb"
PROTEIN_PDBQT = "../data/protein/protein.pdbqt"
LIGAND_PDBQT = "../data/ligand/ligand.pdbqt"

# 1. Run fpocket
print("[STEP 1] Running fpocket...")
subprocess.run(["fpocket", "-f", PROTEIN_PDB], check=True)

OUT_DIR = "../data/protein/protein_out"

# 2. Parse pocket features
info_file = os.path.join(OUT_DIR, "protein_info.txt")

pocket_features = parse_fpocket_info(info_file)

# 3. Compute pocket centroid
pocket_pqr = os.path.join(OUT_DIR, "pockets", "pocket1_vert.pqr")
pocket_centroid = compute_pocket_centroid(pocket_pqr)

# ---- Select best pocket using druggability score ----
info_file = "../data/protein/protein_out/protein_info.txt"
pockets_dir = "../data/protein/protein_out/pockets"

best_pocket_num, best_score = get_best_pocket_number(info_file)

best_pocket_file = os.path.join(
    pockets_dir, f"pocket{best_pocket_num}_vert.pqr"
)

print(f"[INFO] Best pocket: Pocket {best_pocket_num} (Druggability = {best_score:.3f})")


# 4. ML-based grid center
grid_center = generate_grid_center(pocket_features, pocket_centroid)

# 5. Grid size (rule-based, safe)
coords = read_ligand_coordinates(LIGAND_PDBQT)
grid_size = compute_grid_size(coords, margin=8.0)

# 6. Write Vina config
print("[STEP 2] Generating AutoDock Vina config...")
write_vina_config(
    receptor_pdbqt=PROTEIN_PDBQT,
    ligand_pdbqt=LIGAND_PDBQT,
    center=grid_center,
    size=grid_size,
    output_file="config.txt"
)

# 7. Run AutoDock Vina
print("[STEP 3] Running AutoDock Vina...")
subprocess.run(
    ["vina", "--config", "config.txt", "--out", "output.pdbqt"],
    check=True
)



print("Docking completed successfully.")
print("[STEP 4] Generating step-by-step HTML visualization...")

affinity = None
with open("output.pdbqt") as f:
    for line in f:
        if line.startswith("REMARK VINA RESULT"):
            affinity = float(line.split()[3])
            break

generate_html_visualization(
    protein_file="../data/protein/protein.pdb",
    ligand_file="../data/ligand/ligand.pdbqt",
    pocket_file=best_pocket_file,
    docked_file="output.pdbqt",
    grid_center=grid_center,
    grid_size=grid_size,
    best_pocket_num=best_pocket_num,
    drug_score=best_score,
    output_html="../visualization/pipeline_view.html"
)

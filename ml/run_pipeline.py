import os
import subprocess
from select_best_pocket import get_best_pocket_number
from parse_fpocket_info import parse_fpocket_info
from compute_grid_from_ligand import read_ligand_coordinates, compute_grid_size
from compute_pocket_centroid import compute_pocket_centroid, compute_pocket_grid_size
from write_vina_config import write_vina_config
from generate_html_visualization import generate_html_visualization
from normalize_ligand_pdbqt import main as normalize_ligand_pdbqt

# Paths (adjust if needed)
PROTEIN_PDB = "../data/protein/protein.pdb"
PROTEIN_PDBQT = "../data/protein/protein_receptor_only.pdbqt"
LIGAND_PDBQT = "../data/ligand/ligand_fixed.pdbqt"


def sanitize_receptor_pdbqt(pdbqt_path):
    """Remove ligand/flex-only tags so file is valid as a rigid receptor."""
    bad_tags = ("ROOT", "ENDROOT", "BRANCH", "ENDBRANCH", "TORSDOF", "MODEL", "ENDMDL")
    cleaned = []
    removed = 0

    with open(pdbqt_path, "r") as f:
        for line in f:
            stripped = line.strip()
            if any(stripped.startswith(tag) for tag in bad_tags):
                removed += 1
                continue
            cleaned.append(line)

    if removed > 0:
        with open(pdbqt_path, "w") as f:
            f.writelines(cleaned)
        print(f"[STEP 0] Sanitized receptor PDBQT: removed {removed} invalid rigid-receptor tags.")


print("[STEP 0] Preparing receptor input...")
sanitize_receptor_pdbqt(PROTEIN_PDBQT)

print("[STEP 0] Normalizing ligand input...")
normalize_ligand_pdbqt()

# 1. Run fpocket
print("[STEP 1] Checking/Running fpocket...")
OUT_DIR = "../data/protein/protein_out"
pockets_dir = os.path.join(OUT_DIR, "pockets")
if os.path.exists(pockets_dir) and len(os.listdir(pockets_dir)) > 0:
    print(f"[INFO] Found existing fpocket output in {OUT_DIR}, skipping execution.")
else:
    # Try running fpocket, use wsl if needed
    try:
        subprocess.run(["fpocket", "-f", PROTEIN_PDB], check=True)
    except FileNotFoundError:
        print("[WARN] fpocket not found in PATH, trying wsl...")
        subprocess.run(["wsl", "fpocket", "-f", PROTEIN_PDB], check=True)

# 2. Parse pocket features
info_file = os.path.join(OUT_DIR, "protein_info.txt")

# Select best pocket first so we use its features & centroid for grid generation
best_pocket_num, best_score = get_best_pocket_number(info_file)
print(f"[INFO] Best pocket: Pocket {best_pocket_num} (Druggability = {best_score:.3f})")

best_pocket_file = os.path.join(pockets_dir, f"pocket{best_pocket_num}_vert.pqr")
if not os.path.exists(best_pocket_file):
    best_pocket_file = os.path.join(pockets_dir, f"pocket{best_pocket_num}_atm.pdb")

# 3. Parse features for the best pocket specifically
pocket_features = parse_fpocket_info(info_file, pocket_num=best_pocket_num)

# 4. Compute centroid of the best pocket
pocket_centroid = compute_pocket_centroid(best_pocket_file)


# 4. Grid center = best pocket centroid (ensures pocket is inside the box)
grid_center = pocket_centroid
print(f"[INFO] Grid center (pocket centroid): X={grid_center[0]:.3f}  Y={grid_center[1]:.3f}  Z={grid_center[2]:.3f}")

# 5. Grid size from pocket bounding box + generous margin (covers full pocket)
pocket_size = compute_pocket_grid_size(best_pocket_file, margin=10.0)
# Also check ligand-based size and take the max in each dimension (for safety)
ligand_coords = read_ligand_coordinates(LIGAND_PDBQT)
ligand_size = compute_grid_size(ligand_coords, margin=8.0)
grid_size = tuple(max(p, l) for p, l in zip(pocket_size, ligand_size))
print(f"[INFO] Grid size: X={grid_size[0]:.3f}  Y={grid_size[1]:.3f}  Z={grid_size[2]:.3f}")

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
try:
    subprocess.run(
        ["vina", "--config", "config.txt", "--out", "output.pdbqt"],
        check=True
    )
except FileNotFoundError:
    print("[WARN] vina not found in PATH, trying wsl...")
    subprocess.run(
        ["wsl", "vina", "--config", "config.txt", "--out", "output.pdbqt"],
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

# Collect one file per pocket number (prefer _vert.pqr, fallback to _atm.pdb)
all_pockets_map = {}
if os.path.exists(pockets_dir):
    for f in os.listdir(pockets_dir):
        if not (f.endswith("_vert.pqr") or f.endswith("_atm.pdb")):
            continue

        pocket_num = int(f.replace("pocket", "").split("_")[0])
        full_path = os.path.join(pockets_dir, f)

        if f.endswith("_vert.pqr"):
            # Always prefer vertex file when available.
            all_pockets_map[pocket_num] = full_path
        elif pocket_num not in all_pockets_map:
            all_pockets_map[pocket_num] = full_path

all_pockets = [all_pockets_map[k] for k in sorted(all_pockets_map)]

print(f"[INFO] Found {len(all_pockets)} unique pockets for visualization.")

generate_html_visualization(
    protein_file=PROTEIN_PDB,
    ligand_file=LIGAND_PDBQT,
    pocket_file=best_pocket_file,
    all_pockets_files=all_pockets,
    docked_file="output.pdbqt",
    grid_center=grid_center,
    grid_size=grid_size,
    best_pocket_num=best_pocket_num,
    drug_score=best_score,
    output_html="../visualization/pipeline_view.html",
)

import os

# Input and output folders
PROTEIN_DIR = "../datasets/pdbbind/proteins"
LIGAND_DIR = "../datasets/pdbbind/ligands"

os.makedirs(LIGAND_DIR, exist_ok=True)

# Things we do NOT want as ligands
EXCLUDE_RESNAMES = {
    "HOH", "WAT", "NA", "CL", "K", "CA",
    "MG", "ZN", "FE", "MN", "CU", "AU"
}

def extract_ligand(pdb_path, output_path):
    het_atoms = {}
    
    with open(pdb_path, "r") as f:
        for line in f:
            if line.startswith("HETATM"):
                resname = line[17:20].strip()
                
                if resname in EXCLUDE_RESNAMES:
                    continue
                
                het_atoms.setdefault(resname, []).append(line)

    if not het_atoms:
        return False

    # Pick the ligand with the most atoms
    ligand_name = max(het_atoms, key=lambda k: len(het_atoms[k]))
    ligand_atoms = het_atoms[ligand_name]

    # Require minimum size (drug-like)
    if len(ligand_atoms) < 10:
        return False

    with open(output_path, "w") as out:
        out.writelines(ligand_atoms)

    return True


# Run extraction for all proteins
for pdb_file in os.listdir(PROTEIN_DIR):
    if not pdb_file.endswith(".pdb"):
        continue

    pdb_id = pdb_file.replace(".pdb", "")
    protein_path = os.path.join(PROTEIN_DIR, pdb_file)
    ligand_path = os.path.join(LIGAND_DIR, f"{pdb_id}_ligand.pdb")

    if extract_ligand(protein_path, ligand_path):
        print(f"[OK] Ligand extracted for {pdb_id}")
    else:
        print(f"[SKIP] No valid ligand for {pdb_id}")


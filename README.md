# Protein-Drug Interaction Pipeline (WSL)

This project runs an end-to-end docking workflow:
- Pocket detection with fpocket
- Grid selection from best pocket
- Docking with AutoDock Vina
- HTML visualization generation

## 1. Prerequisites

Use WSL (Ubuntu recommended).

Install system tools:

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip fpocket autodock-vina openbabel
```

Verify tools:

```bash
which python3
which fpocket
which vina
which obabel
```

## 2. Python Environment

From project root:

```bash
cd /mnt/d/Code/protein_drug_interaction
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install numpy pandas joblib scikit-learn
```

## 3. Required Input Files

Place inputs under `data/`:

- Protein PDB: `data/protein/protein.pdb`
- Receptor PDBQT: `data/protein/protein_receptor_only.pdbqt`
- Ligand source PDBQT: `data/ligand/ligand.pdbqt`

Generated during run:

- Normalized ligand: `data/ligand/ligand_fixed.pdbqt`
- fpocket output: `data/protein/protein_out/`
- Vina output: `ml/output.pdbqt`
- Visualization: `visualization/pipeline_view.html`

## 4. Converting Inputs (if you start from PDB)

From project root:

```bash
obabel data/protein/protein.pdb -O data/protein/protein_receptor_only.pdbqt -xr
obabel data/ligand/ligand.pdb -O data/ligand/ligand.pdbqt
```

Notes:
- `-xr` makes receptor rigid (important for Vina receptor parsing).
- Ligand is normalized by the script below.

## 5. Normalization and Run

From `ml/`:

```bash
cd /mnt/d/Code/protein_drug_interaction/ml
source ../.venv/bin/activate
python3 normalize_ligand_pdbqt.py
python3 run_pipeline.py
```

## 6. What `run_pipeline.py` does

1. Sanitizes receptor PDBQT by removing ligand-only tags (`ROOT`, `BRANCH`, `TORSDOF`, etc.).
2. Runs fpocket (or reuses existing `protein_out` if present).
3. Selects best pocket by druggability score.
4. Computes grid center and size.
5. Writes Vina config and runs docking.
6. Generates step-by-step HTML animation.

## 7. View Results

Open:

- `visualization/pipeline_view.html`

The animation includes keyboard controls:
- Space: play/pause
- Left/Right arrows: previous/next step

## 8. Common Errors and Fixes

### Error: Unknown or inappropriate tag found in rigid receptor (`ROOT`)
Cause: receptor PDBQT was generated with ligand/flexible tags.
Fix:

```bash
obabel data/protein/protein.pdb -O data/protein/protein_receptor_only.pdbqt -xr
python3 run_pipeline.py
```

### Error: ligand normalization fails
Cause: malformed ligand PDBQT.
Fix:

```bash
obabel data/ligand/ligand.pdb -O data/ligand/ligand.pdbqt
python3 normalize_ligand_pdbqt.py
```

### `python` command not found in WSL
Use `python3`, or install alias:

```bash
sudo apt install -y python-is-python3
```

## 9. Recommended Test Pair

Use this known pair from dataset:

- Protein: `datasets/pdbbind/proteins/3ERT.pdb`
- Ligand: `datasets/pdbbind/ligands/3ERT_ligand.pdb`

Quick copy:

```bash
cp datasets/pdbbind/proteins/3ERT.pdb data/protein/protein.pdb
cp datasets/pdbbind/ligands/3ERT_ligand.pdb data/ligand/ligand.pdb
```

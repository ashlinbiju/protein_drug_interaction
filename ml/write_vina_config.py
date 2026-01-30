def write_vina_config(
    receptor_pdbqt,
    ligand_pdbqt,
    center,
    size,
    output_file="config.txt"
):
    cx, cy, cz = center
    sx, sy, sz = size

    with open(output_file, "w") as f:
        f.write(f"receptor = {receptor_pdbqt}\n")
        f.write(f"ligand = {ligand_pdbqt}\n\n")

        f.write(f"center_x = {cx:.3f}\n")
        f.write(f"center_y = {cy:.3f}\n")
        f.write(f"center_z = {cz:.3f}\n\n")

        f.write(f"size_x = {sx:.3f}\n")
        f.write(f"size_y = {sy:.3f}\n")
        f.write(f"size_z = {sz:.3f}\n\n")

        f.write("exhaustiveness = 8\n")
        f.write("num_modes = 9\n")

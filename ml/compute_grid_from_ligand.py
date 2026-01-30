# compute_grid_from_ligand.py

def read_ligand_coordinates(pdbqt_file):
    coordinates = []

    with open(pdbqt_file, "r") as f:
        for line in f:
            if line.startswith("ATOM") or line.startswith("HETATM"):
                x = float(line[30:38])
                y = float(line[38:46])
                z = float(line[46:54])
                coordinates.append((x, y, z))

    return coordinates

def compute_centroid(coords):
    x_vals = [c[0] for c in coords]
    y_vals = [c[1] for c in coords]
    z_vals = [c[2] for c in coords]

    center_x = sum(x_vals) / len(x_vals)
    center_y = sum(y_vals) / len(y_vals)
    center_z = sum(z_vals) / len(z_vals)

    return center_x, center_y, center_z

def compute_grid_size(coords, margin=6.0):
    x_vals = [c[0] for c in coords]
    y_vals = [c[1] for c in coords]
    z_vals = [c[2] for c in coords]

    size_x = (max(x_vals) - min(x_vals)) + margin
    size_y = (max(y_vals) - min(y_vals)) + margin
    size_z = (max(z_vals) - min(z_vals)) + margin

    return size_x, size_y, size_z

if __name__ == "__main__":
    ligand_file = "../data/ligand/ligand.pdbqt"

    coords = read_ligand_coordinates(ligand_file)

    center_x, center_y, center_z = compute_centroid(coords)
    size_x, size_y, size_z = compute_grid_size(coords)

    print("Grid Center:")
    print(f"center_x = {center_x:.3f}")
    print(f"center_y = {center_y:.3f}")
    print(f"center_z = {center_z:.3f}")

    print("\nGrid Size:")
    print(f"size_x = {size_x:.3f}")
    print(f"size_y = {size_y:.3f}")
    print(f"size_z = {size_z:.3f}")

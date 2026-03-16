def _read_pocket_coords(pocket_file):
    xs, ys, zs = [], [], []
    with open(pocket_file, "r") as f:
        for line in f:
            if line.startswith("ATOM") or line.startswith("HETATM"):
                try:
                    xs.append(float(line[30:38]))
                    ys.append(float(line[38:46]))
                    zs.append(float(line[46:54]))
                except ValueError:
                    pass
    if not xs:
        raise ValueError(f"No atoms found in pocket file: {pocket_file}")
    return xs, ys, zs


def compute_pocket_centroid(pocket_file):
    xs, ys, zs = _read_pocket_coords(pocket_file)
    return (
        sum(xs) / len(xs),
        sum(ys) / len(ys),
        sum(zs) / len(zs),
    )


def compute_pocket_grid_size(pocket_file, margin=10.0):
    """Return (size_x, size_y, size_z) covering the full pocket extent + margin."""
    xs, ys, zs = _read_pocket_coords(pocket_file)
    size_x = (max(xs) - min(xs)) + margin
    size_y = (max(ys) - min(ys)) + margin
    size_z = (max(zs) - min(zs)) + margin
    return size_x, size_y, size_z

def compute_pocket_centroid(pqr_file):
    xs, ys, zs = [], [], []

    with open(pqr_file, "r") as f:
        for line in f:
            if line.startswith("ATOM"):
                xs.append(float(line[30:38]))
                ys.append(float(line[38:46]))
                zs.append(float(line[46:54]))

    if not xs:
        raise ValueError("No atoms found in pocket PQR file")

    return (
        sum(xs) / len(xs),
        sum(ys) / len(ys),
        sum(zs) / len(zs)
    )

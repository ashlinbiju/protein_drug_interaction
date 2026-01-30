from predict_gridbox import predict_offsets

def generate_grid_center(pocket_features, pocket_centroid):
    """
    pocket_centroid = (px, py, pz)
    """
    dx, dy, dz = predict_offsets(pocket_features)

    px, py, pz = pocket_centroid

    center_x = px + dx
    center_y = py + dy
    center_z = pz + dz

    return center_x, center_y, center_z

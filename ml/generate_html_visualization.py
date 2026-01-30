import py3Dmol


def read_file(p):
    with open(p) as f:
        return f.read()


def make_view(models, styles, extras=None):
    v = py3Dmol.view(width=900, height=500)
    v.setBackgroundColor("black")

    for data, fmt in models:
        v.addModel(data, fmt)

    for sel, style in styles:
        v.setStyle(sel, style)

    if extras:
        for e in extras:
            v.addBox(e)

    v.zoomTo()
    return v._make_html()


def generate_html_visualization(
    protein_file,
    ligand_file,
    pocket_file,
    docked_file,
    grid_center,
    grid_size,
    best_pocket_num,
    drug_score,
    output_html
):

    protein = read_file(protein_file)
    ligand = read_file(ligand_file)
    pocket = read_file(pocket_file)
    docked = read_file(docked_file)

    cx, cy, cz = grid_center
    sx, sy, sz = grid_size

    sections = []

    # ------------------ 1. Protein ------------------
    v1 = make_view(
        models=[(protein, "pdb")],
        styles=[({"model": 0}, {"cartoon": {"color": "gray"}})]
    )
    sections.append(("<h2>1. Protein Structure</h2>", v1))

    # ------------------ 2. Ligand Only ------------------
    v2 = make_view(
        models=[(ligand, "pdbqt")],
        styles=[
            ({"model": 0}, {"stick": {"colorscheme": "yellowCarbon"}}),
        ],
    )
    sections.append(("<h2>2. Ligand Structure (Isolated)</h2>", v2))

    # ------------------ 3. Best Pocket ------------------
    v3 = make_view(
        models=[(protein, "pdb"), (pocket, "pqr")],
        styles=[
            ({"model": 0}, {"cartoon": {"color": "gray"}}),
            ({"model": 1}, {"sphere": {"color": "cyan", "radius": 0.6}}),
        ],
    )
    sections.append((
        f"<h2>3. Best Pocket Detected "
        f"(Pocket {best_pocket_num}, Druggability = {drug_score:.3f})</h2>",
        v3
    ))

    # ------------------ 4. Grid Box ------------------
    v4 = make_view(
        models=[(protein, "pdb"), (pocket, "pqr")],
        styles=[
            ({"model": 0}, {"cartoon": {"color": "gray"}}),
            ({"model": 1}, {"sphere": {"color": "cyan", "radius": 0.6}}),
        ],
        extras=[{
            "center": {"x": cx, "y": cy, "z": cz},
            "dimensions": {"w": sx, "h": sy, "d": sz},
            "color": "red",
            "opacity": 0.35
        }]
    )

    sections.append((
        f"<h2>4. Predicted Grid Box</h2>"
        f"<p>Center = ({cx:.2f}, {cy:.2f}, {cz:.2f}) | "
        f"Size = ({sx:.2f}, {sy:.2f}, {sz:.2f})</p>",
        v4
    ))

    # ------------------ 5. Docked Pose ------------------
    v5 = make_view(
        models=[(protein, "pdb"), (docked, "pdbqt")],
        styles=[
            ({"model": 0}, {"cartoon": {"color": "gray"}}),
            ({"model": 1}, {"stick": {"colorscheme": "greenCarbon"}}),
        ],
    )
    sections.append(("<h2>5. Final Docked Pose</h2>", v5))

    # ------------------ HTML Layout ------------------
    html = """
    <html>
    <head>
        <title>Protein-Ligand Docking Visualization</title>
        <style>
            body { background:black; color:white; font-family:Arial; text-align:center; }
            .section { margin-bottom:60px; }
            h2 { color: #00e5ff; }
            p { font-size: 14px; }
        </style>
    </head>
    <body>
        <h1>ML-Based Grid Prediction and Docking Pipeline Visualization</h1>
    """

    for title, view_html in sections:
        html += f"<div class='section'>{title}{view_html}</div>"

    html += "</body></html>"

    with open(output_html, "w") as f:
        f.write(html)

    print(f"[OK] Step-by-step visualization saved to: {output_html}")

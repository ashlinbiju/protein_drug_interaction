import py3Dmol
import json

def read_file(p):
    with open(p) as f:
        return f.read()

def generate_html_visualization(
    protein_file,
    ligand_file,
    pocket_file,
    all_pockets_files,
    docked_file,
    grid_center,
    grid_size,
    best_pocket_num,
    drug_score,
    output_html
):
    # Read file contents
    protein_data = read_file(protein_file)
    ligand_data = read_file(ligand_file)
    docked_data = read_file(docked_file)
    
    # Read all pockets
    pockets_data = [] # List of (pocket_name, pocket_format, pocket_content)
    for p_file in all_pockets_files:
        # Extract pocket number for sorting/display
        fname = p_file.replace("\\", "/").split("/")[-1]
        
        # Determine format
        if fname.endswith(".pqr"):
            fmt = "pqr"
            p_name = fname.replace("_vert.pqr", "").replace(".pqr", "")
        else:
            fmt = "pdb"
            p_name = fname.replace("_atm.pdb", "").replace(".pdb", "")

        p_content = read_file(p_file)
        pockets_data.append({"name": p_name, "format": fmt, "data": p_content})

    cx, cy, cz = grid_center
    sx, sy, sz = grid_size

    # We will construct a single HTML file with embedded JS data and animation logic.
    # Using a 3Dmol.js instance.

    html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Protein-Ligand Interaction Animation</title>
    <script src="https://3Dmol.org/build/3Dmol-min.js"></script>
    <style>
        body {{ margin: 0; padding: 0; background-color: black; color: white; font-family: sans-serif; overflow: hidden; }}
        #container {{ width: 100vw; height: 100vh; position: relative; }}
        #overlay {{
            position: absolute;
            top: 20px;
            left: 20px;
            background: rgba(0, 0, 0, 0.7);
            padding: 15px;
            border-radius: 8px;
            pointer-events: none;
            max-width: 400px;
        }}
        h1 {{ margin: 0 0 10px 0; font-size: 20px; color: #00e5ff; }}
        p {{ margin: 5px 0; font-size: 16px; }}
        #status {{ color: #ffff00; font-weight: bold; }}
    </style>
</head>
<body>
    <div id="container"></div>
    <div id="overlay">
        <h1>Interaction Simulation</h1>
        <p id="status">Initializing...</p>
        <p id="details"></p>
    </div>

    <script>
        // Data embedded from Python
        const proteinData = `{protein_data.replace("`", "")}`;
        const ligandData = `{ligand_data.replace("`", "")}`;
        const dockedData = `{docked_data.replace("`", "")}`;
        const pockets = {json.dumps(pockets_data)};
        const bestPocketName = "pocket{best_pocket_num}";
        const gridBox = {{
            center: {{x: {cx}, y: {cy}, z: {cz}}},
            dimensions: {{w: {sx}, h: {sy}, d: {sz}}}
        }};

        // Viewer Element
        const element = document.getElementById('container');
        const config = {{ backgroundColor: 'black' }};
        const viewer = $3Dmol.createViewer(element, config);

        // Helper to clear and render
        function updateStatus(text, details="") {{
            document.getElementById('status').innerText = text;
            document.getElementById('details').innerText = details;
        }}

        // Animation Sequence
        // 1. Protein appears
        // 2. Ligand appears
        // 3. Both fade
        // 4. Pockets appear one by one
        // 5. Best pocket highlighted
        // 6. Others fade
        // 7. Grid box generated
        // 8. Ligand appears in grid box (docked?) -> "ligand appears in the grid box", then "final docked complex"
        //    Interpreting: 
        //    - Ligand in grid box: Input ligand positioned at center? Or just docked pose? 
        //    - "Final docked complex": Docked pose.
        //    Let's align: 
        //      7. Grid Box. 
        //      8. Ligand appears in Grid Box (maybe just show docked pose here).
        //      9. Final docked complex (Protein + Docked Ligand).

        async function runAnimation() {{
            
            // --- Step 1: Ligand Intro (Large & Rotating) ---
            updateStatus("Step 1: Input Ligand Structure");
            viewer.removeAllModels();
            viewer.addModel(ligandData, "pdbqt");
            viewer.setStyle({{model: -1}}, {{stick: {{colorscheme: 'yellowCarbon'}}}});
            viewer.zoomTo();
            viewer.rotate(90, "x"); 
            viewer.render();
            
            // Spin effect
            for(let i=0; i<30; i++) {{
                viewer.rotate(5, "y");
                viewer.render();
                await wait(80);
            }}
            await wait(1500);
            
            // Fade out
            viewer.removeAllModels();
            viewer.render();
            await wait(500);

            // --- Step 2: Protein Appears ---
            updateStatus("Step 2: Protein Structure");
            
            viewer.addModel(proteinData, "pdb");
            viewer.setStyle({{cartoon: {{color: 'gray', opacity: 1.0}}}}); // Opaque
            viewer.zoomTo();
            viewer.render();
            await wait(1000);
            
            // Spin effect for protein (now rotating like ligand)
            viewer.rotate(90, "x");
            for(let i=0; i<30; i++) {{
                viewer.rotate(5, "y");
                viewer.render();
                await wait(80);
            }}
            await wait(1500);

            // --- Step 3: Pockets Animation ---
            updateStatus("Step 3: Analyzing Pockets...");
            
            for (let i = 0; i < pockets.length; i++) {{
                let p = pockets[i];
                updateStatus(`Scanning Pockets...`, `${{p.name}}`);
                
                // Add current pocket
                let fmt = p.format || "pqr";
                let m = viewer.addModel(p.data, fmt);
                viewer.setStyle({{model: -1}}, {{sphere: {{color: 'red', radius: 0.5, opacity: 0.8}}}});
                viewer.render();
                
                await wait(2000);
                
                // Remove the pocket model we just added
                // The last model added has index -1 or explicit removal
                viewer.removeModel(m);
                viewer.render();
            }}

            // --- Step 4: Best Pocket ---
            updateStatus("Step 4: Best Pocket Identified", "Best: " + bestPocketName);
            
            // Protein is already there (opaque/gray).
            // Add Best Pocket
            let bestPocket = pockets.find(p => p.name === bestPocketName);
            if (bestPocket) {{
                let fmt = bestPocket.format || "pqr";
                viewer.addModel(bestPocket.data, fmt);
                viewer.setStyle({{model: -1}}, {{sphere: {{color: 'cyan', radius: 0.7, opacity: 1.0}}}});
            }}
            viewer.zoomTo(); // Ensure centered
            viewer.render();
            
            // NO ROTATION requested.
            await wait(3000);

            // --- Step 5: Grid Box ---
            updateStatus("Step 5: Generating Search Grid");
            viewer.addBox({{
                center: gridBox.center,
                dimensions: gridBox.dimensions,
                color: 'red',
                opacity: 0.5
            }});
            viewer.render();
            await wait(3000);

            // --- Step 6: Docking (Ligand Floats In) ---
            updateStatus("Step 6: Docking Ligand");
            
            // Strategy: Instead of translate (which may not work reliably),
            // we'll use opacity animation to simulate "appearing" effect
            // Combined with a simple rotation to show movement
            
            // Add docked ligand at final position with MUCH LARGER size
            let dockedModelStep6 = viewer.addModel(dockedData, "pdbqt");
            
            // Start with low opacity (barely visible) but MUCH LARGER size
            viewer.setStyle({{model: dockedModelStep6}}, {{
                stick: {{colorscheme: 'greenCarbon', radius: 0.8, opacity: 0.1}}
            }});
            viewer.render();
            await wait(500);
            
            // Gradually increase opacity to simulate "floating in" with MUCH LARGER, MORE VISIBLE ligand
            for(let i = 1; i <= 10; i++) {{
                let opacity = i / 10;
                viewer.setStyle({{model: dockedModelStep6}}, {{
                    stick: {{colorscheme: 'greenCarbon', radius: 0.8, opacity: opacity}}
                }});
                viewer.render();
                await wait(200);
            }}
            
            await wait(2000);
            
            // --- Step 7: Final Docked Complex ---
            updateStatus("Step 7: Final Docked Complex");
            await wait(500);

            // Clear everything to ensure a clean final state
            viewer.removeAllModels();
            viewer.removeAllShapes(); 
            
            // Re-add Protein
            viewer.addModel(proteinData, "pdb");
            viewer.setStyle({{cartoon: {{color: 'gray', opacity: 1.0}}}});
            
            // Re-add Best Pocket (Optional)
             let bestPocketFinal = pockets.find(p => p.name === bestPocketName);
            if (bestPocketFinal) {{
                let fmt = bestPocketFinal.format || "pqr";
                viewer.addModel(bestPocketFinal.data, fmt);
                viewer.setStyle({{model: -1}}, {{sphere: {{color: 'cyan', radius: 0.5, opacity: 0.3}}}});
            }}

            // Re-add Docked Ligand with prominent style - MUCH LARGER and MORE VISIBLE (Stick only)
            let dockedModel = viewer.addModel(dockedData, "pdbqt");
            viewer.setStyle({{model: dockedModel}}, {{stick: {{colorscheme: 'greenCarbon', radius: 0.8}}}});

            // Ensure view is good: Zoom to ALL visible models (Protein + Ligand)
            // This guarantees nothing is clipped or out of frame.
            viewer.zoomTo();
            
            viewer.render();
        }}

        function wait(ms) {{
            return new Promise(resolve => setTimeout(resolve, ms));
        }}

        // Start
        runAnimation();

    </script>
</body>
</html>
    """
    
    with open(output_html, "w") as f:
        f.write(html_content)
    
    print(f"[OK] Animation saved to: {output_html}")

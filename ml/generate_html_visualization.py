import json

def read_file(p):
    with open(p) as f:
        return f.read()


def pdbqt_to_pdb_atoms(text, first_model_only=False):
    """Return ATOM/HETATM records; optionally restrict to MODEL 1 only."""
    atom_lines = []
    in_model_block = not first_model_only
    seen_first_model = False

    for line in text.splitlines():
        if line.startswith("MODEL"):
            if first_model_only:
                model_no = line.split()[1] if len(line.split()) > 1 else ""
                if model_no == "1" and not seen_first_model:
                    in_model_block = True
                    seen_first_model = True
                else:
                    in_model_block = False
            continue

        if line.startswith("ENDMDL"):
            if first_model_only and seen_first_model:
                break
            continue

        if not in_model_block:
            continue

        if line.startswith("ATOM") or line.startswith("HETATM"):
            atom_lines.append(line)
    return "\n".join(atom_lines) + ("\n" if atom_lines else "")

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
    ligand_data = pdbqt_to_pdb_atoms(read_file(ligand_file))
    # Vina writes multiple MODEL blocks; render only MODEL 1 (best affinity).
    docked_data = pdbqt_to_pdb_atoms(read_file(docked_file), first_model_only=True)
    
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
        #controls {{
            position: absolute;
            right: 20px;
            bottom: 20px;
            background: rgba(0, 0, 0, 0.75);
            border: 1px solid #2f2f2f;
            border-radius: 8px;
            padding: 10px 12px;
            display: flex;
            gap: 8px;
            align-items: center;
            pointer-events: auto;
        }}
        #controls button {{
            background: #121212;
            color: #f5f5f5;
            border: 1px solid #3a3a3a;
            border-radius: 6px;
            padding: 6px 10px;
            cursor: pointer;
            font-size: 13px;
        }}
        #controls button:hover {{
            border-color: #00e5ff;
            color: #00e5ff;
        }}
        #hint {{
            font-size: 12px;
            color: #bbbbbb;
            margin-left: 6px;
            white-space: nowrap;
        }}
        #legend {{
            margin-top: 10px;
            border-top: 1px solid #2f2f2f;
            padding-top: 8px;
        }}
        #legendTitle {{
            margin: 0 0 6px 0;
            font-size: 13px;
            color: #e6e6e6;
            font-weight: bold;
        }}
        .legendRow {{
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 12px;
            color: #d0d0d0;
            margin: 3px 0;
        }}
        .swatch {{
            width: 10px;
            height: 10px;
            border-radius: 2px;
            border: 1px solid #444;
            display: inline-block;
            flex: 0 0 auto;
        }}

    </style>
</head>
<body>
    <div id="container"></div>
    <div id="overlay">
        <h1>Interaction Simulation</h1>
        <p id="status">Initializing...</p>
        <p id="details"></p>
        <div id="legend">
            <p id="legendTitle">Color Legend</p>
            <div class="legendRow"><span class="swatch" style="background:#00c853"></span>Ligand carbon (docked)</div>
            <div class="legendRow"><span class="swatch" style="background:#cddc39"></span>Ligand carbon (input)</div>
            <div class="legendRow"><span class="swatch" style="background:#ff3d00"></span>Ligand oxygen</div>
            <div class="legendRow"><span class="swatch" style="background:#2979ff"></span>Ligand nitrogen</div>
            <div class="legendRow"><span class="swatch" style="background:#b388ff"></span>Ligand phosphorus/halogen</div>
            <div class="legendRow"><span class="swatch" style="background:#00e5ff"></span>Best pocket</div>
            <div class="legendRow"><span class="swatch" style="background:#ef5350"></span>Grid box</div>
            <div class="legendRow"><span class="swatch" style="background:#9e9e9e"></span>Protein cartoon</div>
        </div>
    </div>
    <div id="controls">
        <button id="pauseBtn" type="button">Pause</button>
        <button id="restartBtn" type="button">Restart</button>
        <span id="hint">Space: Play/Pause, Left/Right: Prev/Next Step</span>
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

        // Playback controls
        let isPaused = false;
        let skipRequested = false;
        let restartRequested = false;
        let runToken = 0;
        let currentStep = 1;
        let targetStep = null;
        let pauseAtStep = null;

        const pauseBtn = document.getElementById('pauseBtn');
        const restartBtn = document.getElementById('restartBtn');

        function refreshPauseButton() {{
            pauseBtn.innerText = isPaused ? 'Play' : 'Pause';
        }}

        pauseBtn.addEventListener('click', () => {{
            isPaused = !isPaused;
            refreshPauseButton();
        }});

        restartBtn.addEventListener('click', () => {{
            targetStep = null;
            pauseAtStep = null;
            restartRequested = true;
            isPaused = false;
            refreshPauseButton();
        }});

        window.addEventListener('keydown', (e) => {{
            if (e.code === 'Space') {{
                e.preventDefault();
                isPaused = !isPaused;
                refreshPauseButton();
            }} else if (e.code === 'ArrowRight') {{
                e.preventDefault();
                pauseAtStep = Math.min(7, currentStep + 1);
                skipRequested = true;
                isPaused = false;
                refreshPauseButton();
            }} else if (e.code === 'ArrowLeft') {{
                e.preventDefault();
                targetStep = Math.max(1, currentStep - 1);
                restartRequested = true;
                skipRequested = true;
                isPaused = false;
                refreshPauseButton();
            }}
        }});

        function sleep(ms) {{
            return new Promise(resolve => setTimeout(resolve, ms));
        }}

        async function checkpoint(step, token) {{
            currentStep = step;

            if (targetStep !== null) {{
                if (step < targetStep) return;
                if (step === targetStep) {{
                    targetStep = null;
                    isPaused = true;
                    refreshPauseButton();
                }}
            }}

            if (pauseAtStep !== null && step >= pauseAtStep) {{
                pauseAtStep = null;
                isPaused = true;
                refreshPauseButton();
            }}

            while (isPaused) {{
                if (token !== runToken) throw new Error('cancelled');
                if (restartRequested) throw new Error('restart');
                await sleep(80);
            }}
        }}

        function getCentroid(model) {{
            const atoms = model ? model.selectedAtoms({{}}) : [];
            if (!atoms || atoms.length === 0) return null;
            let sx = 0, sy = 0, sz = 0;
            for (const a of atoms) {{
                sx += a.x; sy += a.y; sz += a.z;
            }}
            return {{x: sx / atoms.length, y: sy / atoms.length, z: sz / atoms.length}};
        }}

        function addArrowLabel(text, color, target, offset) {{
            const start = {{
                x: target.x + (offset?.x || 0),
                y: target.y + (offset?.y || 0),
                z: target.z + (offset?.z || 0)
            }};

            viewer.addArrow({{
                start: start,
                end: target,
                radius: 0.2,
                color: color,
                fromCap: 1,
                toCap: 2
            }});

            viewer.addLabel(text, {{
                position: start,
                backgroundColor: 'black',
                backgroundOpacity: 0.7,
                fontColor: color,
                fontSize: 12,
                showBackground: true,
                alignment: 'center'
            }});
        }}

        function pointInGridBox(point, box) {{
            return (
                Math.abs(point.x - box.center.x) <= box.dimensions.w / 2 &&
                Math.abs(point.y - box.center.y) <= box.dimensions.h / 2 &&
                Math.abs(point.z - box.center.z) <= box.dimensions.d / 2
            );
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
            const myToken = ++runToken;
            let bestPocketModelGlobal = null;
            
            // --- Step 1: Ligand Intro (Large & Rotating) ---
            updateStatus("Step 1: Input Ligand Structure");
            viewer.removeAllModels();
            let ligandModel = viewer.addModel(ligandData, "pdb");
            ligandModel.setStyle({{}}, {{stick: {{colorscheme: 'yellowCarbon'}}}});
            viewer.zoomTo();
            viewer.rotate(90, "x"); 
            viewer.render();
            await checkpoint(1, myToken);
            
            // Spin effect
            for(let i=0; i<30; i++) {{
                viewer.rotate(5, "y");
                viewer.render();
                await wait(80, myToken);
            }}
            await wait(1500, myToken);
            
            // Fade out
            viewer.removeAllModels();
            viewer.render();
            await wait(500, myToken);

            // --- Step 2: Protein Appears ---
            updateStatus("Step 2: Protein Structure");
            
            viewer.addModel(proteinData, "pdb");
            viewer.setStyle({{cartoon: {{color: 'gray', opacity: 1.0}}}}); // Opaque
            viewer.zoomTo();
            viewer.render();
            await checkpoint(2, myToken);
            await wait(1000, myToken);
            
            // Spin effect for protein (now rotating like ligand)
            viewer.rotate(90, "x");
            for(let i=0; i<30; i++) {{
                viewer.rotate(5, "y");
                viewer.render();
                await wait(80, myToken);
            }}
            await wait(1500, myToken);

            // --- Step 3: Pockets Animation ---
            updateStatus("Step 3: Analyzing Pockets...");
            await checkpoint(3, myToken);
            
            for (let i = 0; i < pockets.length; i++) {{
                let p = pockets[i];
                updateStatus(`Scanning Pockets...`, `${{p.name}}`);
                
                // Add current pocket
                let fmt = p.format || "pqr";
                let m = viewer.addModel(p.data, fmt);
                m.setStyle({{}}, {{sphere: {{color: 'red', radius: 0.5, opacity: 0.8}}}});
                viewer.render();
                
                await wait(2000, myToken);
                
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
                let bestPocketModel = viewer.addModel(bestPocket.data, fmt);
                bestPocketModel.setStyle({{}}, {{sphere: {{color: 'cyan', radius: 0.7, opacity: 1.0}}}});
                bestPocketModelGlobal = bestPocketModel;
                viewer.zoomTo(); // Ensure centered
                viewer.render();
            }}
            await checkpoint(4, myToken);
            
            // NO ROTATION requested.
            await wait(3000, myToken);

            // --- Step 5: Grid Box ---
            updateStatus("Step 5: Generating Search Grid");
            viewer.addBox({{
                center: gridBox.center,
                dimensions: gridBox.dimensions,
                color: 'red',
                opacity: 0.5
            }});
            viewer.render();
            await checkpoint(5, myToken);
            await wait(3000, myToken);

            // --- Step 6: Docking (Ligand Floats In) ---
            updateStatus("Step 6: Docking Ligand");
            
            // Strategy: Instead of translate (which may not work reliably),
            // we'll use opacity animation to simulate "appearing" effect
            // Combined with a simple rotation to show movement
            
            // Add docked ligand at final position with MUCH LARGER size
            let dockedModelStep6 = viewer.addModel(dockedData, "pdb");
            
            // Start with low opacity (barely visible) but MUCH LARGER size
            dockedModelStep6.setStyle({{}}, {{stick: {{colorscheme: 'greenCarbon', radius: 0.8, opacity: 0.1}}}});
            viewer.render();
            await checkpoint(6, myToken);
            await wait(500, myToken);
            
            // Gradually increase opacity to simulate "floating in" with MUCH LARGER, MORE VISIBLE ligand
            for(let i = 1; i <= 10; i++) {{
                let opacity = i / 10;
                dockedModelStep6.setStyle({{}}, {{stick: {{colorscheme: 'greenCarbon', radius: 0.8, opacity: opacity}}}});
                viewer.render();
                await wait(200, myToken);
            }}

            // Step 6 callouts: show where best pocket and grid box are.
            const pocketCenterStep6 = getCentroid(bestPocketModelGlobal);
            if (pocketCenterStep6) {{
                const inside = pointInGridBox(pocketCenterStep6, gridBox);
                updateStatus(
                    "Step 6: Docking Ligand",
                    `Best pocket in grid box: ${{inside ? 'YES' : 'NO'}}`
                );
                addArrowLabel('Best Pocket', '#00ffff', pocketCenterStep6, {{x: 10, y: 6, z: 10}});
            }}
            addArrowLabel('Grid Box Center', '#ff4d4d', gridBox.center, {{x: 0, y: 16, z: 12}});
            
            await wait(2000, myToken);
            
            // --- Step 7: Final Docked Complex ---
            updateStatus("Step 7: Final Docked Complex");
            await wait(500, myToken);

            // Clear everything to ensure a clean final state
            viewer.removeAllModels();
            viewer.removeAllShapes();
            viewer.removeAllLabels();
            
            // Re-add Protein
            let proteinModel = viewer.addModel(proteinData, "pdb");
            viewer.setStyle({{cartoon: {{color: 'gray', opacity: 1.0}}}});
            
            // Re-add Best Pocket (Optional)
            let bestPocketFinal = pockets.find(p => p.name === bestPocketName);
            let bestPocketFinalModel = null;
            if (bestPocketFinal) {{
                let fmt = bestPocketFinal.format || "pqr";
                bestPocketFinalModel = viewer.addModel(bestPocketFinal.data, fmt);
                bestPocketFinalModel.setStyle({{}}, {{sphere: {{color: 'cyan', radius: 0.5, opacity: 0.3}}}});
            }}

            // Re-add Docked Ligand with prominent style - MUCH LARGER and MORE VISIBLE (Stick only)
            let dockedModel = viewer.addModel(dockedData, "pdb");
            dockedModel.setStyle({{}}, {{stick: {{colorscheme: 'greenCarbon', radius: 0.8}}}});

            // Step 7 callouts with arrows (instead of plain listing)
            const proteinCenter = getCentroid(proteinModel);
            const pocketCenter = getCentroid(bestPocketFinalModel);
            const dockedCenter = getCentroid(dockedModel);

            if (proteinCenter) addArrowLabel('Protein', '#b0b0b0', proteinCenter, {{x: -20, y: 18, z: 10}});
            if (dockedCenter) addArrowLabel('Docked Ligand', '#00c853', dockedCenter, {{x: 14, y: -6, z: 8}});

            // Ensure view is good: Zoom to ALL visible models (Protein + Ligand)
            // This guarantees nothing is clipped or out of frame.
            viewer.zoomTo();
            
            viewer.render();
            await checkpoint(7, myToken);
        }}

        async function startAnimationLoop() {{
            while (true) {{
                try {{
                    restartRequested = false;
                    skipRequested = false;
                    await runAnimation();
                    return;
                }} catch (err) {{
                    if (err && err.message === 'restart') {{
                        continue;
                    }}
                    if (err && err.message === 'cancelled') {{
                        continue;
                    }}
                    throw err;
                }}
            }}
        }}

        async function wait(ms, token) {{
            let elapsed = 0;
            const chunk = 50;
            while (elapsed < ms) {{
                if (token !== runToken) throw new Error('cancelled');
                if (restartRequested) throw new Error('restart');
                if (targetStep !== null || pauseAtStep !== null) return;
                if (skipRequested) {{
                    skipRequested = false;
                    return;
                }}
                if (isPaused) {{
                    await sleep(80);
                    continue;
                }}
                const step = Math.min(chunk, ms - elapsed);
                await sleep(step);
                elapsed += step;
            }}
        }}

        // Start
        refreshPauseButton();
        startAnimationLoop();

    </script>
</body>
</html>
    """
    
    with open(output_html, "w") as f:
        f.write(html_content)
    
    print(f"[OK] Animation saved to: {output_html}")

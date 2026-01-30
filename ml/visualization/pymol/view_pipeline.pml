reinitialize
bg_color white
load ../data/protein/protein.pdbqt, protein
show cartoon, protein
color slate, protein
load ../data/ligand/ligand.pdbqt, ligand
show sticks, ligand
color yellow, ligand
load ../data/protein/protein_out/pockets/pocket1_vert.pqr, pocket1
show spheres, pocket1
color grey70, pocket1
set sphere_scale, 0.3, pocket1
load ../data/protein/protein_out/pockets/pocket2_vert.pqr, pocket2
show spheres, pocket2
color grey70, pocket2
set sphere_scale, 0.3, pocket2
load ../data/protein/protein_out/pockets/pocket3_vert.pqr, pocket3
show spheres, pocket3
color grey70, pocket3
set sphere_scale, 0.3, pocket3
load ../data/protein/protein_out/pockets/pocket4_vert.pqr, pocket4
show spheres, pocket4
color grey70, pocket4
set sphere_scale, 0.3, pocket4
load ../data/protein/protein_out/pockets/pocket5_vert.pqr, pocket5
show spheres, pocket5
color grey70, pocket5
set sphere_scale, 0.3, pocket5
load ../data/protein/protein_out/pockets/pocket6_vert.pqr, pocket6
show spheres, pocket6
color grey70, pocket6
set sphere_scale, 0.3, pocket6
load ../data/protein/protein_out/pockets/pocket1_vert.pqr, best_pocket
show spheres, best_pocket
color red, best_pocket
set sphere_scale, 0.4, best_pocket
load ../docking/output.pdbqt, docked
show sticks, docked
color green, docked
zoom protein

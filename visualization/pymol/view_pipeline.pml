reinitialize

load ..\data\protein\protein.pdbqt, protein
show cartoon, protein
color gray70, protein

load ..\data\ligand\ligand.pdbqt, ligand
show sticks, ligand
color yellow, ligand

load ..\data\protein\protein_out\pockets\pocket1_vert.pqr, pocket1
show spheres, pocket1
color cyan, pocket1

load ..\data\protein\protein_out\pockets\pocket2_vert.pqr, pocket2
show spheres, pocket2
color cyan, pocket2

load ..\data\protein\protein_out\pockets\pocket3_vert.pqr, pocket3
show spheres, pocket3
color cyan, pocket3

load ..\data\protein\protein_out\pockets\pocket4_vert.pqr, pocket4
show spheres, pocket4
color cyan, pocket4

load ..\data\protein\protein_out\pockets\pocket5_vert.pqr, pocket5
show spheres, pocket5
color cyan, pocket5

load ..\data\protein\protein_out\pockets\pocket6_vert.pqr, pocket6
show spheres, pocket6
color cyan, pocket6

color red, pocket1

load output.pdbqt, docked
show sticks, docked
color green, docked

zoom all
orient

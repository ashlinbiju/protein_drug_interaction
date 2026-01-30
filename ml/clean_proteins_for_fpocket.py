import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

INPUT_DIR = os.path.join(BASE_DIR, "../datasets/pdbbind/proteins")
OUTPUT_DIR = os.path.join(BASE_DIR, "../datasets/pdbbind/proteins_clean")

print("[DEBUG] INPUT_DIR =", INPUT_DIR)
print("[DEBUG] OUTPUT_DIR =", OUTPUT_DIR)

os.makedirs(OUTPUT_DIR, exist_ok=True)

files = os.listdir(INPUT_DIR)
print(f"[DEBUG] Found {len(files)} files in input directory")

for pdb_file in files:
    if not pdb_file.endswith(".pdb"):
        continue

    input_path = os.path.join(INPUT_DIR, pdb_file)
    output_path = os.path.join(OUTPUT_DIR, pdb_file)

    with open(input_path) as fin, open(output_path, "w") as fout:
        current_chain = None

        for line in fin:
            if line.startswith("ATOM"):
                chain_id = line[21]

                # keep only the first chain
                if current_chain is None:
                    current_chain = chain_id

                if chain_id == current_chain:
                    fout.write(line)

            elif line.startswith("TER"):
                fout.write(line)
                break

    print(f"[OK] Cleaned {pdb_file}")

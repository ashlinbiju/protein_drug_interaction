import re


def get_best_pocket_number(info_file):
    best_pocket = None
    best_score = -1

    current_pocket = None

    with open(info_file, "r") as f:
        for line in f:
            line = line.strip()

            # Pocket X :
            if line.startswith("Pocket"):
                m = re.search(r"Pocket\s+(\d+)", line)
                if m:
                    current_pocket = int(m.group(1))

            # Druggability Score
            elif "Druggability Score" in line:
                score = float(line.split(":")[1].strip())

                if score > best_score:
                    best_score = score
                    best_pocket = current_pocket

    return best_pocket, best_score

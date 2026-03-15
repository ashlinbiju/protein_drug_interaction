import re
from pathlib import Path

SRC = Path("../data/ligand/ligand.pdbqt")
DST = Path("../data/ligand/ligand_fixed.pdbqt")


def normalize_atom_line(line: str) -> str:
    parts = re.split(r"\s+", line.strip())
    if len(parts) < 12:
        raise ValueError(f"Unexpected PDBQT atom line: {line}")

    rec = parts[0]
    serial = int(parts[1])
    atom = parts[2]
    res = parts[3]
    chain = parts[4]
    resid = int(parts[5])
    x = float(parts[6])
    y = float(parts[7])
    z = float(parts[8])
    # Input occupancy/B-factor are not required by Vina parser; emit canonical 0.00 fields.
    _occ = float(parts[9])
    _bfac = float(parts[10])
    charge = float(parts[11])
    atype = parts[12] if len(parts) > 12 else atom[0]

    # Emit Vina-friendly PDBQT atom records with signed charge and explicit atom type.
    return (
        f"{rec:<6}{serial:>5} {atom:<4} {res:>3} {chain:1}{resid:>4}    "
        f"{x:>8.3f}{y:>8.3f}{z:>8.3f}"
        f"{0.0:>6.2f}{0.0:>6.2f}{charge:+10.3f} {atype:<2}\n"
    )


def main() -> None:
    out_lines = []
    has_torsdof = False
    for raw in SRC.read_text().splitlines(keepends=False):
        stripped = raw.strip()
        if stripped.startswith("ATOM") or stripped.startswith("HETATM"):
            out_lines.append(normalize_atom_line(raw))
        elif stripped.startswith("TORSDOF"):
            out_lines.append(stripped + "\n")
            has_torsdof = True
        elif stripped in {"ROOT", "ENDROOT", "BRANCH", "ENDBRANCH"}:
            out_lines.append(stripped + "\n")
        elif stripped == "END":
            continue
        else:
            # Keep any non-empty metadata/comment lines as-is.
            if stripped:
                out_lines.append(raw.rstrip("\n") + "\n")

    if not has_torsdof:
        out_lines.append("TORSDOF 0\n")

    DST.write_text("".join(out_lines))
    print(f"Wrote normalized ligand to {DST}")


if __name__ == "__main__":
    main()

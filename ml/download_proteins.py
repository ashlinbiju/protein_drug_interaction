import os
import requests

PDB_IDS = [
    "1HVR","1HVH","1D4H","1EBZ","1EBY","1QBS","1XL2","1XL5","1XL6","3PHV",
    "1ATP","1QCF","1UWH","2HCK","2SRC","3LCK","3PP0","4EK3","4EJN","4I22",
    "1AZM","1CA2","1BN1","1G54","1HCB","1KYT","1QRM","2CBA","3CAJ","3HS4",
    "1PPH","1TPO","1HRT","1ETS","1TBZ","2GDE","2HNT","3B9F","3K65","4BAH",
    "1ERE","1A52","1FM6","2YDO","3ERT","3EML","4K6J","4M48","5CXV","6CM4"
]

OUT_DIR = "../datasets/pdbbind/proteins"
os.makedirs(OUT_DIR, exist_ok=True)

for pdb_id in PDB_IDS:
    url = f"https://files.rcsb.org/download/{pdb_id}.pdb"
    out_file = os.path.join(OUT_DIR, f"{pdb_id}.pdb")

    r = requests.get(url)
    if r.status_code == 200:
        with open(out_file, "w") as f:
            f.write(r.text)
        print(f"[OK] Downloaded {pdb_id}")
    else:
        print(f"[FAIL] {pdb_id}")

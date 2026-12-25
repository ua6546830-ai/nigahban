"""Writes original held-out photographs and the pipeline's probabilities for src/paritytest.js.

    python src/parity_export.py test_probs.npz parquet_dir out_dir [n]
"""
import json
import pathlib
import sys

import numpy as np
import pyarrow.parquet as pq

z, folder, out = np.load(sys.argv[1]), pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)
total = len(z["y"])
n = int(sys.argv[4]) if len(sys.argv) > 4 else total
keep, i, meta = set(np.random.default_rng(7).choice(total, n, replace=False).tolist()), 0, []
for f in sorted(folder.glob("test-*.parquet")):
    for b in pq.ParquetFile(f).iter_batches(batch_size=200, columns=["image"]):
        for raw in b.column(0).field("bytes"):
            if i in keep:
                (out / f"{i}.jpg").write_bytes(raw.as_py())
                meta.append({"i": i, "y": int(z["y"][i]), "p": [float(v) for v in z["p"][i]]})
            i += 1
(out / "m.json").write_text(json.dumps(meta))
print(len(meta), "eyes")

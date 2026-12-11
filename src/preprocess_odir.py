"""ODIR-5K ocular-disease set -> the same 256px cache format as EyePACS.

Split by PATIENT, not by image: both eyes of one person must never straddle
train and test, or the test score is inflated.
"""
import io, os, sys, numpy as np, pyarrow.parquet as pq
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(__file__))
from preprocess import process_one, SIZE

SRC = "/tmp/claude-0/s/453496263570/scratchpad/data/odir/odir.parquet"
OUT = "/tmp/claude-0/s/453496263570/scratchpad/data/cache"
CLASSES = ["normal", "diabetes", "glaucoma", "cataract",
           "age_related_macular_degeneration", "hypertension",
           "pathological_myopia", "other_diseases_abnormalities"]


def main():
    meta = pq.read_table(SRC, columns=["patient_id", "age", "sex", "label_code"]).to_pydict()
    pids = np.asarray(meta["patient_id"])
    y = np.asarray(meta["label_code"], dtype=np.int64)
    age = np.asarray(meta["age"], dtype=np.float32)
    sex = np.asarray([1.0 if s == "male" else 0.0 for s in meta["sex"]], dtype=np.float32)

    uniq = np.unique(pids)
    rng = np.random.default_rng(13); rng.shuffle(uniq)
    n = len(uniq)
    groups = {"train": set(uniq[: int(.70 * n)]),
              "val":   set(uniq[int(.70 * n): int(.82 * n)]),
              "test":  set(uniq[int(.82 * n):])}
    idx = {k: np.array([i for i, p in enumerate(pids) if p in g]) for k, g in groups.items()}
    for k, v in idx.items():
        print(f"{k}: {len(v)} images, {len(groups[k])} patients, "
              f"dist {np.bincount(y[v], minlength=8).tolist()}", flush=True)

    arrs = {k: np.lib.format.open_memmap(f"{OUT}/odir_{k}_x.npy", mode="w+",
                                         dtype=np.uint8, shape=(len(v), SIZE, SIZE, 3))
            for k, v in idx.items()}
    for k, v in idx.items():
        np.save(f"{OUT}/odir_{k}_y.npy", y[v])
        np.save(f"{OUT}/odir_{k}_ctx.npy", np.stack([age[v] / 100.0, sex[v]], 1).astype(np.float32))

    pos = {k: 0 for k in idx}
    where = {}
    for k, v in idx.items():
        for slot, i in enumerate(v):
            where[int(i)] = (k, slot)

    pf = pq.ParquetFile(SRC)
    row = 0
    with ProcessPoolExecutor(max_workers=4) as ex:
        for rg in range(pf.num_row_groups):
            blobs = [c["bytes"] for c in pf.read_row_group(rg, columns=["image"]).to_pydict()["image"]]
            for out in ex.map(process_one, blobs, chunksize=16):
                k, slot = where[row]
                arrs[k][slot] = out
                row += 1
            print(f"  {row}/{len(pids)}", flush=True)
    for a in arrs.values():
        a.flush()
    print("done", {k: int(len(v)) for k, v in idx.items()})


if __name__ == "__main__":
    main()

"""Decode EyePACS parquet -> retina-cropped, resized uint8 memmap cache.

Preprocessing is deliberately simple and *exactly* reproducible in JavaScript so
the browser demo runs the identical pipeline as training:
  1. threshold-crop the black letterbox down to the retina disc bounding box
  2. pad to square (retina stays centred, aspect ratio preserved)
  3. resize to SIZE x SIZE bilinear
"""
import io, os, sys, numpy as np, pyarrow.parquet as pq
from PIL import Image
from concurrent.futures import ProcessPoolExecutor

SIZE = 256
RAW = "/tmp/claude-0/s/453496263570/scratchpad/data/raw"
OUT = "/tmp/claude-0/s/453496263570/scratchpad/data/cache"
os.makedirs(OUT, exist_ok=True)


def crop_retina(img: Image.Image, tol: int = 12) -> Image.Image:
    """Crop the black surround so the retina disc fills the frame."""
    g = np.asarray(img.convert("L"))
    mask = g > tol
    if mask.sum() < 100:
        return img
    rows, cols = np.any(mask, axis=1), np.any(mask, axis=0)
    y0, y1 = np.where(rows)[0][[0, -1]]
    x0, x1 = np.where(cols)[0][[0, -1]]
    if (y1 - y0) < 32 or (x1 - x0) < 32:
        return img
    return img.crop((int(x0), int(y0), int(x1) + 1, int(y1) + 1))


def square_pad(img: Image.Image) -> Image.Image:
    w, h = img.size
    s = max(w, h)
    canvas = Image.new("RGB", (s, s), (0, 0, 0))
    canvas.paste(img, ((s - w) // 2, (s - h) // 2))
    return canvas


def process_one(raw_bytes: bytes) -> np.ndarray:
    img = Image.open(io.BytesIO(raw_bytes)).convert("RGB")
    img = square_pad(crop_retina(img)).resize((SIZE, SIZE), Image.BILINEAR)
    return np.asarray(img, dtype=np.uint8)


def build(split: str, files: list[str]) -> None:
    labels: list[int] = []
    for f in files:
        labels += pq.read_table(f"{RAW}/{f}", columns=["label"]).column("label").to_pylist()
    n = len(labels)
    arr = np.lib.format.open_memmap(f"{OUT}/{split}_x.npy", mode="w+",
                                    dtype=np.uint8, shape=(n, SIZE, SIZE, 3))
    np.save(f"{OUT}/{split}_y.npy", np.asarray(labels, dtype=np.int64))

    i = 0
    with ProcessPoolExecutor(max_workers=4) as ex:
        for f in files:
            pf = pq.ParquetFile(f"{RAW}/{f}")
            for rg in range(pf.num_row_groups):
                chunk = pf.read_row_group(rg, columns=["image"]).to_pydict()["image"]
                blobs = [c["bytes"] for c in chunk]
                for out in ex.map(process_one, blobs, chunksize=16):
                    arr[i] = out
                    i += 1
                print(f"  {split} {i}/{n}", flush=True)
    arr.flush()
    print(f"{split}: {n} images -> {OUT}/{split}_x.npy")


if __name__ == "__main__":
    build("val",   ["validation-00000-of-00001.parquet"])
    build("test",  ["test-00000-of-00001.parquet"])
    build("train", [f"train-0000{i}-of-00003.parquet" for i in range(3)])
